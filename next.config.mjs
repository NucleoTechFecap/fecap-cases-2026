import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));

/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  outputFileTracingRoot: __dirname,
  // Os relatórios da auditoria são lidos do disco pela rota protegida do painel.
  outputFileTracingIncludes: {
    "/admin/relatorios/*": [
      "./auditoria-analytics-fecap-cases-2026/relatorios/*.{pdf,docx}",
      "./auditoria-analytics-fecap-cases-2026/apresentacao/*.{pdf,pptx}",
      "./auditoria-analytics-fecap-cases-2026/planilhas/*.xlsx",
    ],
  },
  // A leitura com caminho montado em tempo de execução faria o rastreador levar a pasta inteira.
  outputFileTracingExcludes: {
    "/admin/relatorios/*": [
      "./auditoria-analytics-fecap-cases-2026/{dados,graficos,scripts,logs,evidencias,consultas,importacoes,dashboard,documentacao}/**/*",
      "./auditoria-analytics-fecap-cases-2026/*.{md,json}",
      "./auditoria-analytics-fecap-cases-2026/relatorios/*.{md,html}",
    ],
  },
};

export default nextConfig;
