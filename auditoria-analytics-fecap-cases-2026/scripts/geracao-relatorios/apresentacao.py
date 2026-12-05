"""Apresentação institucional (15 slides) em PPTX e PDF, a partir do consolidado.json."""
from __future__ import annotations

import html
import sys
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Emu, Inches, Pt

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import RAIZ_AUDITORIA, configurar_log  # noqa: E402
import blocos as B  # noqa: E402
import textos as T  # noqa: E402
from relatorios import LOGO, PNG, contexto, d, n  # noqa: E402

NAVY, TINTA, LARANJA, AZUL, LIME, PAPEL, CINZA = "073775", "062F68", "FF4B23", "392BFA", "C8FF00", "FAF9F6", "5B6477"
log = configurar_log("apresentacao")


def slides(x) -> list[dict]:
    c, m, k = x["c"], x["m"], x["k"]
    pg, b = c["paginas"], c["blog"]
    return [
        {"tipo": "capa", "titulo": "Relatório de Resultados Digitais", "sub": "FECAP Cases 2026 — Direções",
         "rodape": f"NúcleoTech FECAP · Núcleo de Tecnologia · {x['gerado'][:10]}"},
        {"titulo": "Contextualização", "itens": [f"Site oficial do FECAP Cases 2026, no ar desde {x['lanc']} em fecapcases.com.br.",
                                                  "Desenvolvido e mantido pelo NúcleoTech FECAP em parceria com a organização estudantil FECAP Cases.",
                                                  "Página inicial, 7 páginas sobre o evento, blog e uma área de gestão para a equipe atualizar o conteúdo.",
                                                  f"Evento realizado de {x['evento']}."]},
        {"titulo": "Objetivos da plataforma", "itens": ["Apresentar o evento, a programação e os patrocinadores.", "Direcionar o público para a compra de ingressos.",
                                                        "Publicar notícias e cobertura no blog.", "Permitir que a organização estudantil atualize o site sozinha."]},
        {"titulo": "Como os números foram obtidos", "itens": ["Ferramenta de medição de audiência do próprio site: anônima, sem identificar ninguém.",
                                            "Lista de artigos publicados no blog do site.",
                                            "Somente números reais e conferidos; os acessos da equipe à área de gestão foram retirados.",
                                            f"A ferramenta guarda os números por apenas 31 dias: só há dados de {x['periodo']}, depois do evento."],
         "alerta": "Os números da divulgação e da semana do evento já foram apagados pela ferramenta."},
        {"titulo": "Indicadores gerais", "kpis": [("Páginas visualizadas", n(k["visualizacoes_paginas_publicas"])), ("Visitantes", n(k["visitantes_unicos_paginas_publicas"])),
                                                   ("Média diária", n(k["media_diaria_visualizacoes"], 1)), ("Páginas por visitante", n(k["visualizacoes_por_visitante"], 1)),
                                                   ("Países", n(k["paises_distintos"])), ("Artigos publicados", n(b["artigos_publicados"]))],
         "nota": f"Período: {x['periodo']} (30 dias). Somente visitas do público."},
        {"titulo": "Visitas ao longo do tempo", "img": "01-visualizacoes-diarias", "nota": f"Dia mais movimentado: {d(k['dia_maior_visualizacao']['data'])}, {k['dia_maior_visualizacao']['visualizacoes']} visualizações."},
        {"titulo": "Páginas mais visitadas", "img": "05-ranking-paginas", "nota": f"Página inicial: {n(pg[0]['participacao_pct'],1)}% das visualizações."},
        {"titulo": "Origem dos visitantes", "img": "07-canais-aquisicao", "nota": f"Buscas no Google e outros: {n(x['busca']['participacao_pct'],1)}%. Links abertos no WhatsApp e no Instagram aparecem sem origem."},
        {"titulo": "Aparelhos utilizados", "img": "08-dispositivos", "nota": f"Computador {n(x['desktop']['participacao_pct'],1)}% · celular {n(x['mobile']['participacao_pct'],1)}%."},
        {"titulo": "De onde acessaram", "img": "11-paises", "nota": f"Brasil: {n(x['br']['participacao_pct'],1)}% das visualizações; {k['paises_distintos']} países no total."},
        {"titulo": "Resultados durante o evento", "img": "12-cobertura-fases-evento",
         "nota": "As visitas da divulgação e do evento aconteceram, mas seus números foram apagados após 31 dias."},
        {"titulo": "Desempenho do blog", "img": "06-ranking-artigos",
         "nota": f"O blog recebeu {n(b['participacao_blog_no_trafego_pct'],1)}% das visitas; {b['artigos_com_visualizacao_na_janela']} de {b['artigos_publicados']} artigos lidos no período."},
        {"titulo": "Resultados comprovados", "itens": [f"Site oficial publicado em {x['lanc']} e mantido no ar com domínio próprio.",
                                                          "Área de gestão própria: a organização estudantil atualiza o site com autonomia.",
                                                          f"{b['artigos_publicados']} artigos publicados cobrindo o evento.",
                                                          f"{n(k['visualizacoes_paginas_publicas'])} visualizações e {n(k['visitantes_unicos_paginas_publicas'])} visitantes em 30 dias após o evento.",
                                                          "Visitas medidas sem identificar ninguém; dados sigilosos protegidos."]},
        {"titulo": "Recomendações", "itens": ["Salvar os números do site todo mês (eles são apagados após 31 dias).", "Usar links de campanha em todas as divulgações e QR Codes.",
                                                           "Contar os cliques em ingressos, contato e patrocinadores.", "Avaliar um plano institucional da ferramenta para a próxima edição.",
                                                           "Verificar se o Google guarda dados de busca do site (até 16 meses)."]},
        {"tipo": "capa", "titulo": "Considerações finais", "sub": "Site entregue, no ar e recebendo visitas mesmo após o evento. Próximo passo: guardar os números desde o primeiro dia de divulgação.",
         "rodape": "NúcleoTech FECAP · Centro Universitário FECAP"},
    ]


# ----------------------------------------------------------------------------- PPTX
def _rgb(h): return RGBColor.from_string(h)


def _texto(slide, x, y, w, h, texto, tam=18, cor=TINTA, negrito=False, alinhar=None):
    tb = slide.shapes.add_textbox(x, y, w, h); tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]; r = p.add_run(); r.text = texto; r.font.size = Pt(tam); r.font.bold = negrito; r.font.color.rgb = _rgb(cor)
    if alinhar: p.alignment = alinhar
    return tb


def gerar_pptx(lista, destino: Path):
    prs = Presentation(); prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    W, H = prs.slide_width, prs.slide_height
    vazio = prs.slide_layouts[6]
    for i, s in enumerate(lista, 1):
        sl = prs.slides.add_slide(vazio)
        if s.get("tipo") == "capa":
            bg = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, W, H); bg.fill.solid(); bg.fill.fore_color.rgb = _rgb(NAVY); bg.line.fill.background()
            faixa = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, H - Inches(0.25), W, Inches(0.25)); faixa.fill.solid(); faixa.fill.fore_color.rgb = _rgb(LARANJA); faixa.line.fill.background()
            sl.shapes.add_picture(str(LOGO), Inches(0.8), Inches(0.7), height=Inches(1.6))
            _texto(sl, Inches(0.8), Inches(2.9), Inches(11.5), Inches(1.4), s["titulo"], 44, "FFFFFF", True)
            _texto(sl, Inches(0.8), Inches(4.3), Inches(11.5), Inches(1.4), s["sub"], 22, LIME)
            _texto(sl, Inches(0.8), Inches(6.4), Inches(11.5), Inches(0.5), s["rodape"], 14, "DDDDDD")
            continue
        topo = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, W, Inches(0.12)); topo.fill.solid(); topo.fill.fore_color.rgb = _rgb(LARANJA); topo.line.fill.background()
        _texto(sl, Inches(0.6), Inches(0.35), Inches(12), Inches(0.9), s["titulo"], 32, TINTA, True)
        _texto(sl, Inches(0.6), H - Inches(0.5), Inches(9), Inches(0.4), "NúcleoTech FECAP · Resultados do site do FECAP Cases 2026", 10, CINZA)
        _texto(sl, W - Inches(1.2), H - Inches(0.5), Inches(0.8), Inches(0.4), str(i), 10, CINZA, alinhar=PP_ALIGN.RIGHT)
        if "itens" in s:
            tb = sl.shapes.add_textbox(Inches(0.8), Inches(1.5), Inches(11.6), Inches(4.6)); tf = tb.text_frame; tf.word_wrap = True
            for j, it in enumerate(s["itens"]):
                p = tf.paragraphs[0] if j == 0 else tf.add_paragraph()
                r = p.add_run(); r.text = "▸  " + it; r.font.size = Pt(22); r.font.color.rgb = _rgb("1D2433"); p.space_after = Pt(14)
        if "kpis" in s:
            for j, (rot, val) in enumerate(s["kpis"]):
                cx, cy = Inches(0.8 + (j % 3) * 4.0), Inches(1.6 + (j // 3) * 2.2)
                card = sl.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx, cy, Inches(3.7), Inches(1.9)); card.fill.solid(); card.fill.fore_color.rgb = _rgb("FFFFFF")
                card.line.color.rgb = _rgb("E3E6EE"); card.adjustments[0] = 0.06
                barra = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, cx, cy, Inches(3.7), Inches(0.09)); barra.fill.solid(); barra.fill.fore_color.rgb = _rgb(AZUL); barra.line.fill.background()
                _texto(sl, cx + Inches(0.25), cy + Inches(0.25), Inches(3.3), Inches(0.4), rot.upper(), 13, CINZA, True)
                _texto(sl, cx + Inches(0.25), cy + Inches(0.7), Inches(3.3), Inches(1.0), val, 44, TINTA, True)
        if "img" in s and (PNG / f"{s['img']}.png").exists():
            from PIL import Image
            iw, ih = Image.open(PNG / f"{s['img']}.png").size
            maxw, maxh = Inches(11.8), Inches(4.9)
            esc = min(maxw / iw, maxh / ih)
            pw, ph = int(iw * esc), int(ih * esc)
            sl.shapes.add_picture(str(PNG / f"{s['img']}.png"), int((W - pw) / 2), Inches(1.25), pw, ph)
        if s.get("alerta"):
            bx = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(5.9), Inches(11.7), Inches(0.7)); bx.fill.solid(); bx.fill.fore_color.rgb = _rgb("FFF1EC"); bx.line.color.rgb = _rgb(LARANJA)
            tf = bx.text_frame; tf.paragraphs[0].text = s["alerta"]; tf.paragraphs[0].runs[0].font.size = Pt(18); tf.paragraphs[0].runs[0].font.color.rgb = _rgb("9D2A12"); tf.paragraphs[0].runs[0].font.bold = True
        if s.get("nota"):
            _texto(sl, Inches(0.8), Inches(6.25), Inches(11.7), Inches(0.6), s["nota"], 16, TINTA, True)
    prs.save(destino)


# ----------------------------------------------------------------------------- PDF (HTML 16:9)
def gerar_pdf(lista, destino: Path):
    css = f"""@page{{size:1280px 720px;margin:0}}body{{margin:0;font-family:"Segoe UI",Roboto,"DejaVu Sans",Arial,sans-serif}}
    .s{{width:1280px;height:720px;position:relative;overflow:hidden;page-break-after:always;background:#fff;box-sizing:border-box;padding:40px 60px;border-top:12px solid #{LARANJA}}}
    .s h2{{margin:0 0 22px;color:#{TINTA};font-size:40px}} .s li{{font-size:26px;margin:0 0 16px;color:#1d2433}}
    .capa{{background:#{NAVY};color:#fff;border-top:0;border-bottom:24px solid #{LARANJA};padding:70px 80px}} .capa h1{{font-size:56px;margin:40px 0 10px}} .capa p{{font-size:26px;color:#{LIME};max-width:1050px}}
    .capa .r{{position:absolute;bottom:50px;font-size:16px;color:#ddd}} .capa img{{height:150px}}
    .img{{text-align:center}} .img img{{max-width:1160px;max-height:480px}}
    .nota{{position:absolute;left:60px;right:60px;bottom:58px;font-size:20px;font-weight:700;color:#{TINTA}}}
    .alerta{{margin-top:20px;padding:14px 18px;border:2px solid #{LARANJA};background:#fff1ec;color:#9d2a12;font-weight:700;font-size:22px}}
    .kp{{display:grid;grid-template-columns:repeat(3,1fr);gap:26px}} .k{{border:1px solid #e3e6ee;border-top:8px solid #{AZUL};border-radius:10px;padding:20px 24px}}
    .k .r{{font-size:16px;font-weight:700;color:#{CINZA};text-transform:uppercase}} .k .v{{font-size:58px;font-weight:800;color:#{TINTA}}}
    .pe{{position:absolute;bottom:16px;left:60px;right:60px;font-size:13px;color:#{CINZA};display:flex;justify-content:space-between}}"""
    partes = []
    for i, s in enumerate(lista, 1):
        if s.get("tipo") == "capa":
            partes.append(f"<section class='s capa'><img src='{B._img_data_uri(LOGO)}'><h1>{html.escape(s['titulo'])}</h1><p>{html.escape(s['sub'])}</p><div class='r'>{html.escape(s['rodape'])}</div></section>")
            continue
        corpo = ""
        if "itens" in s:
            corpo += "<ul>" + "".join(f"<li>{html.escape(t)}</li>" for t in s["itens"]) + "</ul>"
        if "kpis" in s:
            corpo += "<div class='kp'>" + "".join(f"<div class='k'><div class='r'>{html.escape(r)}</div><div class='v'>{html.escape(v)}</div></div>" for r, v in s["kpis"]) + "</div>"
        if "img" in s and (PNG / f"{s['img']}.png").exists():
            corpo += f"<div class='img'><img src='{B._img_data_uri(PNG / (s['img'] + '.png'))}'></div>"
        if s.get("alerta"):
            corpo += f"<div class='alerta'>{html.escape(s['alerta'])}</div>"
        nota = f"<div class='nota'>{html.escape(s['nota'])}</div>" if s.get("nota") else ""
        partes.append(f"<section class='s'><h2>{html.escape(s['titulo'])}</h2>{corpo}{nota}<div class='pe'><span>NúcleoTech FECAP · Resultados do site do FECAP Cases 2026</span><span>{i}</span></div></section>")
    h = destino.with_suffix(".html")
    h.write_text(f"<!DOCTYPE html><html lang='pt-BR'><head><meta charset='utf-8'><style>{css}</style></head><body>{''.join(partes)}</body></html>", encoding="utf-8")
    ok = B.html_para_pdf(h, destino)
    h.unlink()
    return ok


def gerar():
    x = contexto()
    lista = slides(x)
    pasta = RAIZ_AUDITORIA / "apresentacao"; pasta.mkdir(parents=True, exist_ok=True)
    gerar_pptx(lista, pasta / "resultados-fecap-cases.pptx")
    ok = gerar_pdf(lista, pasta / "resultados-fecap-cases.pdf")
    log.info(f"Apresentação: {len(lista)} slides (PPTX ok, PDF {'ok' if ok else 'falhou'})")


if __name__ == "__main__":
    gerar()
