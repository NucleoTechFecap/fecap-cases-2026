"""Coletas complementares (somente leitura): GitHub, Supabase (dados públicos), repositório e Vercel (projeto).

* GitHub: `gh` CLI já autenticada. Tráfego nativo cobre apenas os últimos 14 dias.
* Supabase: API REST pública (PostgREST) com a chave *anon* — a mesma que o site entrega a
  qualquer navegador. Só lê o que o RLS libera ao público (publicações no ar e conteúdo publicado).
  A chave é lida do arquivo de ambiente em memória e nunca é gravada ou impressa.
* Repositório: git log, rotas do App Router e varredura de integrações de analytics.
* Vercel: metadados do projeto, domínios e deployments pela Vercel CLI.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comum import RAIZ_AUDITORIA, RAIZ_PROJETO, agora_utc, configurar_log, executar, iso, salvar_json  # noqa: E402

REPO = "NucleoTechFecap/fecap-cases-2026"
SAIDA = RAIZ_AUDITORIA / "dados" / "brutos-sanitizados"
log = configurar_log("coleta.complementar")


# ----------------------------------------------------------------------------- GitHub
def coletar_github() -> dict:
    out: dict = {"coletado_em": iso(agora_utc()), "repositorio": REPO}
    def gh(*args):
        rc, so, se = executar(["gh", *args])
        if rc != 0:
            return {"erro": se.strip()[-300:]}
        try:
            return json.loads(so)
        except json.JSONDecodeError:
            return so.strip()
    out["repo"] = gh("repo", "view", REPO, "--json",
                     "name,url,createdAt,updatedAt,pushedAt,homepageUrl,defaultBranchRef,visibility,stargazerCount,forkCount,watchers,diskUsage")
    for ep in ("views", "clones", "popular/referrers", "popular/paths"):
        out[f"trafego_{ep.replace('/', '_')}"] = gh("api", f"repos/{REPO}/traffic/{ep}")
    out["pull_requests"] = gh("pr", "list", "-R", REPO, "--state", "all", "--json", "number,title,createdAt,mergedAt,state")
    contrib = gh("api", f"repos/{REPO}/contributors")
    out["contribuidores_quantidade"] = len(contrib) if isinstance(contrib, list) else None
    out["contribuidores_commits"] = [c.get("contributions") for c in contrib] if isinstance(contrib, list) else None
    commits = gh("api", f"repos/{REPO}/commits?per_page=100&sha=main")
    out["commits_main"] = [{"sha": c["sha"][:7], "data": c["commit"]["author"]["date"],
                            "mensagem": c["commit"]["message"].splitlines()[0]} for c in commits] if isinstance(commits, list) else commits
    out["linguagens"] = gh("api", f"repos/{REPO}/languages")
    salvar_json(SAIDA / "github" / "github.json", out)
    log.info("GitHub: ok")
    return out


# ----------------------------------------------------------------------------- Supabase público
def _ler_env(caminho: Path) -> dict:
    env = {}
    if caminho.exists():
        for linha in caminho.read_text(encoding="utf-8").splitlines():
            if "=" in linha and not linha.lstrip().startswith("#"):
                k, v = linha.split("=", 1)
                env[k.strip()] = v.strip()
    return env


def coletar_supabase_publico() -> dict:
    env = {**_ler_env(RAIZ_PROJETO / ".env.example"), **{k: v for k, v in os.environ.items() if k.startswith("AUDITORIA_SUPABASE_")}}
    url = env.get("AUDITORIA_SUPABASE_URL") or env.get("NEXT_PUBLIC_SUPABASE_URL", "")
    chave = env.get("AUDITORIA_SUPABASE_ANON_KEY") or env.get("NEXT_PUBLIC_SUPABASE_ANON_KEY", "")
    out: dict = {"coletado_em": iso(agora_utc()), "projeto_ref": re.sub(r"https://([^.]+)\..*", r"\1", url),
                 "metodo": "PostgREST público com chave anon (somente o que o RLS libera a visitantes)"}
    if not url or not chave or "127.0.0.1" in url or "localhost" in url:
        out["erro"] = "URL/chave pública de produção não encontrada"
        salvar_json(SAIDA / "supabase" / "supabase_publico.json", out)
        return out

    def req(caminho: str, metodo="GET", corpo=None):
        r = urllib.request.Request(f"{url}/rest/v1/{caminho}", method=metodo, data=corpo,
                                   headers={"apikey": chave, "Authorization": f"Bearer {chave}",
                                            "Content-Type": "application/json", "Prefer": "count=exact"})
        try:
            with urllib.request.urlopen(r, timeout=30) as f:
                return f.status, f.headers.get("content-range"), json.load(f)
        except urllib.error.HTTPError as e:
            return e.code, None, None

    st, cr, posts = req("blog_posts?select=slug,title,status,published_at,reading_minutes,is_featured,category_id&order=published_at.asc")
    out["blog_posts_publicos"] = {"http": st, "content_range": cr, "itens": posts}
    st, cr, cats = req("blog_categories?select=name,slug")
    out["blog_categorias_publicas"] = {"http": st, "content_range": cr, "quantidade": len(cats or [])}
    st, cr, tags = req("blog_tags?select=name,slug")
    out["blog_tags_publicas"] = {"http": st, "content_range": cr, "quantidade": len(tags or [])}
    st, cr, pt = req("blog_post_tags?select=post_id")
    out["blog_post_tags_publicas"] = {"http": st, "quantidade": len(pt or [])}
    # Confirmação de que dados restritos NÃO são acessíveis ao público (evidência de RLS/GRANT).
    out["tabelas_restritas"] = {t: req(f"{t}?select=id&limit=1")[0] for t in
                                ("contact_submissions", "profiles", "landing_audit_logs", "landing_versions", "landing_pages", "landing_assets")}
    st, _, landing = req("rpc/get_published_landing", "POST", json.dumps({"p_slug": "home"}).encode())
    evento = {}
    if isinstance(landing, dict):
        texto = json.dumps(landing, ensure_ascii=False)
        for campo in ("startDate", "endDate", "timezone", "location", "targetDate", "targetTime"):
            m = re.search(rf'"{campo}": "([^"]*)"', texto)
            if m:
                evento[campo] = m.group(1)
    out["evento_conteudo_publicado"] = {"http": st, **evento}
    salvar_json(SAIDA / "supabase" / "supabase_publico.json", out)
    log.info(f"Supabase público: {len(posts or [])} publicações; restritas={out['tabelas_restritas']}")
    return out


# ----------------------------------------------------------------------------- Repositório
PADROES_ANALYTICS = r"@vercel/analytics|@vercel/speed-insights|gtag|GTM-|googletagmanager|google-analytics|clarity\.ms|plausible|umami|posthog|matomo|track\(|page_view|pageview|view_count|click_count|utm_|access_logs|event_logs|analytics_events"


def coletar_repositorio() -> dict:
    out: dict = {"coletado_em": iso(agora_utc())}
    _, so, _ = executar(["git", "rev-parse", "HEAD"]); out["commit_head"] = so.strip()
    _, so, _ = executar(["git", "rev-parse", "--abbrev-ref", "HEAD"]); out["branch"] = so.strip()
    _, so, _ = executar(["git", "status", "--short"]); out["alteracoes_locais"] = [l for l in so.splitlines() if "auditoria-analytics" not in l]
    _, so, _ = executar(["git", "log", "--all", "--format=%h|%aI|%s"])
    out["commits"] = [dict(zip(("sha", "data", "mensagem"), l.split("|", 2))) for l in so.splitlines()]
    _, so, _ = executar(["git", "log", "--all", "--format=%h|%aI|%s", "-S", "@vercel/analytics"])
    out["commits_que_tocam_vercel_analytics"] = [dict(zip(("sha", "data", "mensagem"), l.split("|", 2))) for l in so.splitlines()]
    _, so, _ = executar(["git", "grep", "-nE", PADROES_ANALYTICS, "--", "app", "components", "lib", "data", "proxy.ts", "package.json", "next.config.mjs"])
    out["ocorrencias_analytics"] = so.splitlines()
    rotas = sorted(str(p.relative_to(RAIZ_PROJETO)) for p in (RAIZ_PROJETO / "app").rglob("*")
                   if p.name in {"page.tsx", "route.ts", "sitemap.ts", "robots.ts", "not-found.tsx"})
    out["arquivos_de_rota"] = rotas
    pkg = json.loads((RAIZ_PROJETO / "package.json").read_text())
    out["dependencias"] = pkg.get("dependencies", {})
    _, so, _ = executar(["git", "ls-files"])
    out["arquivos_env_versionados"] = [l for l in so.splitlines() if re.search(r"(^|/)\.env", l)]
    out["migrations"] = sorted(p.name for p in (RAIZ_PROJETO / "supabase" / "migrations").glob("*.sql"))
    tabelas = set()
    for p in (RAIZ_PROJETO / "supabase" / "migrations").glob("*.sql"):
        tabelas |= set(re.findall(r"create table (?:if not exists )?public\.([a-z_]+)", p.read_text()))
    out["tabelas_public"] = sorted(tabelas)
    salvar_json(SAIDA / "repositorio" / "repositorio.json", out)
    log.info(f"Repositório: HEAD {out['commit_head'][:7]} em {out['branch']}")
    return out


# ----------------------------------------------------------------------------- Vercel (projeto)
def coletar_vercel_projeto() -> dict:
    out: dict = {"coletado_em": iso(agora_utc())}
    proj = json.loads((RAIZ_PROJETO / ".vercel" / "repo.json").read_text())["projects"][0]
    out["projeto"] = {"nome": proj["name"], "project_id": proj["id"], "team_id": proj["orgId"]}
    rc, so, _ = executar(["vercel", "list", "--json", "--non-interactive"])
    try:
        deps = json.loads(so[so.index("{"):])["deployments"]
        out["deployments"] = [{"id": d["uid"] if "uid" in d else d.get("id"), "alvo": d.get("target") or "preview",
                               "estado": d.get("state") or d.get("readyState"), "criado_em_ms": d.get("createdAt"),
                               "url": d.get("url"), "commit": (d.get("meta") or {}).get("githubCommitSha", "")[:7],
                               "branch": (d.get("meta") or {}).get("githubCommitRef")} for d in deps]
    except (ValueError, KeyError) as e:
        out["deployments"] = {"erro": str(e)}
    rc, so, _ = executar(["vercel", "project", "inspect", proj["name"], "--non-interactive"])
    out["project_inspect"] = [l.strip() for l in so.splitlines() if l.strip()]
    rc, so, se = executar(["vercel", "domains", "inspect", "fecapcases.com.br", "--non-interactive"])
    out["dominio_inspect"] = [l.strip() for l in (so + se).splitlines() if l.strip() and "Vercel CLI" not in l]
    salvar_json(SAIDA / "vercel" / "projeto_vercel.json", out)
    log.info(f"Vercel projeto: {len(out['deployments']) if isinstance(out['deployments'], list) else 'erro'} deployments")
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--fontes", default="github,supabase,repositorio,vercel_projeto")
    a = ap.parse_args()
    fontes = set(a.fontes.split(","))
    if "github" in fontes: coletar_github()
    if "supabase" in fontes: coletar_supabase_publico()
    if "repositorio" in fontes: coletar_repositorio()
    if "vercel_projeto" in fontes: coletar_vercel_projeto()


if __name__ == "__main__":
    main()
