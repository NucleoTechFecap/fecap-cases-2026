import { readFile } from "node:fs/promises";
import path from "node:path";
import { RELATORIOS, type NomeRelatorio } from "@/lib/analytics/acessos";
import { requirePanelAccess } from "@/lib/landing/auth";

const PASTA = path.join(process.cwd(), "auditoria-analytics-fecap-cases-2026");

// Relatórios da auditoria de acessos: só para quem pode ver o painel.
// Lista fechada de arquivos — o nome da URL nunca vira caminho no disco.
export async function GET(_request: Request, { params }: { params: Promise<{ arquivo: string }> }) {
  await requirePanelAccess();
  const { arquivo } = await params;
  if (!Object.hasOwn(RELATORIOS, arquivo)) return new Response("Arquivo não encontrado.", { status: 404 });

  const item = RELATORIOS[arquivo as NomeRelatorio];
  let conteudo: Buffer;
  try {
    conteudo = await readFile(path.join(PASTA, item.caminho));
  } catch {
    return new Response("Arquivo indisponível neste ambiente.", { status: 404 });
  }

  const nomeDownload = `FECAP-Cases-2026-${arquivo}`;
  return new Response(new Uint8Array(conteudo), {
    headers: {
      "Content-Type": item.tipo,
      "Content-Disposition": `${item.abrir ? "inline" : "attachment"}; filename="${nomeDownload}"`,
      "Cache-Control": "private, no-store",
      "X-Content-Type-Options": "nosniff",
    },
  });
}
