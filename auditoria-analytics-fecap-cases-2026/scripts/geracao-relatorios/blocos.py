"""Modelo de documento em blocos com três saídas: Markdown, HTML (→ PDF via Chrome headless) e DOCX.

Blocos: ("h1"|"h2"|"h3", texto) · ("p", texto) · ("ul", [itens]) · ("ol", [itens])
        ("tabela", cabecalho, linhas[, legenda]) · ("img", caminho_png, legenda) · ("nota", texto)
        ("kpis", [(rotulo, valor, detalhe)]) · ("quebra",) · ("codigo", texto)
Texto aceita **negrito** simples.
"""
from __future__ import annotations

import base64
import html
import re
import shutil
import subprocess
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

TINTA, AZUL, LARANJA, PAPEL = "#062f68", "#392bfa", "#ff4b23", "#faf9f6"


def _neg_html(t: str) -> str:
    t = html.escape(str(t))
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    return re.sub(r"`(.+?)`", r"<code>\1</code>", t)


def _ancora(t: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")


# ----------------------------------------------------------------------------- Markdown
def para_markdown(blocos: list, base_img: Path | None = None) -> str:
    out = []
    for b in blocos:
        k = b[0]
        if k in ("h1", "h2", "h3"):
            out.append("#" * int(k[1]) + " " + b[1])
        elif k == "p":
            out.append(b[1])
        elif k == "nota":
            out.append("> " + b[1])
        elif k == "ul":
            out.append("\n".join(f"- {i}" for i in b[1]))
        elif k == "ol":
            out.append("\n".join(f"{n}. {i}" for n, i in enumerate(b[1], 1)))
        elif k == "tabela":
            cab, linhas = b[1], b[2]
            esc = lambda v: ("—" if v is None else str(v)).replace("|", "\\|").replace("\n", " ")
            t = ["| " + " | ".join(cab) + " |", "|" + "|".join("---" for _ in cab) + "|"]
            t += ["| " + " | ".join(esc(v) for v in l) + " |" for l in linhas]
            if len(b) > 3 and b[3]:
                t.append(f"\n*{b[3]}*")
            out.append("\n".join(t))
        elif k == "img":
            p = Path(b[1])
            rel = Path("..") / "graficos" / "png" / p.name
            out.append(f"![{b[2]}]({rel.as_posix()})\n\n*{b[2]}*")
        elif k == "kpis":
            out.append("\n".join(f"- **{r}:** {v}" + (f" — {d}" if d else "") for r, v, d in b[1]))
        elif k == "codigo":
            out.append("```\n" + b[1] + "\n```")
    return "\n\n".join(out) + "\n"


# ----------------------------------------------------------------------------- HTML
CSS = f"""
@page {{ size: A4; margin: 18mm 16mm 18mm 16mm; }}
body {{ font-family: "Segoe UI", Roboto, "DejaVu Sans", Arial, sans-serif; color: #1d2433; font-size: 10.5pt; line-height: 1.5; margin: 0; }}
h1 {{ color: {TINTA}; font-size: 20pt; margin: 22px 0 8px; border-bottom: 3px solid {LARANJA}; padding-bottom: 4px; page-break-after: avoid; }}
h2 {{ color: {TINTA}; font-size: 14pt; margin: 18px 0 6px; page-break-after: avoid; }}
h3 {{ color: {AZUL}; font-size: 11.5pt; margin: 14px 0 4px; page-break-after: avoid; }}
p {{ margin: 6px 0; text-align: justify; }}
table {{ width: 100%; border-collapse: collapse; margin: 8px 0 4px; font-size: 9pt; page-break-inside: auto; }}
th {{ background: {TINTA}; color: #fff; text-align: left; padding: 5px 6px; }}
td {{ border-bottom: 1px solid #e3e6ee; padding: 4px 6px; vertical-align: top; }}
tr {{ page-break-inside: avoid; }}
.legenda {{ font-size: 8.5pt; color: #5b6477; font-style: italic; margin: 2px 0 10px; }}
figure {{ margin: 10px 0 14px; page-break-inside: avoid; text-align: center; }}
figure img {{ width: 100%; }}
figcaption {{ font-size: 8.5pt; color: #5b6477; font-style: italic; }}
.nota {{ border-left: 4px solid {LARANJA}; background: #fff6f3; padding: 8px 12px; margin: 10px 0; page-break-inside: avoid; }}
.kpis {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin: 10px 0; }}
.kpi {{ border: 1px solid #e3e6ee; border-top: 4px solid {AZUL}; border-radius: 6px; padding: 8px 10px; page-break-inside: avoid; }}
.kpi .r {{ font-size: 8pt; text-transform: uppercase; color: #5b6477; font-weight: 700; letter-spacing: .03em; }}
.kpi .v {{ font-size: 18pt; font-weight: 800; color: {TINTA}; line-height: 1.15; }}
.kpi .d {{ font-size: 8pt; color: #5b6477; }}
code, pre {{ font-family: "DejaVu Sans Mono", monospace; font-size: 8.5pt; background: #f3f4f8; }}
pre {{ padding: 8px; white-space: pre-wrap; page-break-inside: avoid; }}
.quebra {{ page-break-after: always; }}
.capa {{ height: 255mm; display: flex; flex-direction: column; justify-content: space-between; background: #073775; color: #fff; padding: 22mm 18mm; margin: -18mm -16mm 0; page-break-after: always; border-bottom: 10px solid {LARANJA}; }}
.capa h1 {{ color: #fff; border: 0; font-size: 30pt; line-height: 1.1; margin: 0; }}
.capa .k {{ color: #c8ff00; font-weight: 800; letter-spacing: .08em; text-transform: uppercase; font-size: 10pt; }}
.capa .s {{ font-size: 13pt; color: rgba(255,255,255,.85); margin-top: 12px; }}
.capa img {{ width: 60mm; }}
.capa table td {{ color: #fff; border-color: rgba(255,255,255,.2); font-size: 10pt; }}
.sumario a {{ color: {TINTA}; text-decoration: none; }}
.sumario li {{ margin: 2px 0; }}
"""


def _img_data_uri(caminho: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(Path(caminho).read_bytes()).decode()


def para_html(blocos: list, titulo: str, capa: dict | None = None, logo: Path | None = None, sumario: bool = True) -> str:
    corpo = []
    if capa:
        linhas = "".join(f"<tr><td style='width:42%'><strong>{html.escape(a)}</strong></td><td>{html.escape(b)}</td></tr>" for a, b in capa["tabela"])
        logo_html = f"<img src='{_img_data_uri(logo)}' alt='FECAP Cases'>" if logo else ""
        corpo.append(f"<section class='capa'><div>{logo_html}<p class='k'>{html.escape(capa['kicker'])}</p><h1>{html.escape(capa['titulo'])}</h1>"
                     f"<p class='s'>{html.escape(capa['subtitulo'])}</p></div><table>{linhas}</table></section>")
    if sumario:
        itens = [b[1] for b in blocos if b[0] == "h1"]
        corpo.append("<h1>Sumário</h1><ol class='sumario'>" + "".join(f"<li><a href='#{_ancora(i)}'>{html.escape(i)}</a></li>" for i in itens) + "</ol><div class='quebra'></div>")
    for b in blocos:
        k = b[0]
        if k in ("h1", "h2", "h3"):
            corpo.append(f"<{k} id='{_ancora(b[1])}'>{_neg_html(b[1])}</{k}>")
        elif k == "p":
            corpo.append(f"<p>{_neg_html(b[1])}</p>")
        elif k == "nota":
            corpo.append(f"<div class='nota'>{_neg_html(b[1])}</div>")
        elif k in ("ul", "ol"):
            corpo.append(f"<{k}>" + "".join(f"<li>{_neg_html(i)}</li>" for i in b[1]) + f"</{k}>")
        elif k == "tabela":
            cab = "".join(f"<th>{html.escape(str(c))}</th>" for c in b[1])
            lin = "".join("<tr>" + "".join(f"<td>{_neg_html('—' if v is None else v)}</td>" for v in l) + "</tr>" for l in b[2])
            corpo.append(f"<table><thead><tr>{cab}</tr></thead><tbody>{lin}</tbody></table>")
            if len(b) > 3 and b[3]:
                corpo.append(f"<p class='legenda'>{_neg_html(b[3])}</p>")
        elif k == "img":
            corpo.append(f"<figure><img src='{_img_data_uri(b[1])}' alt='{html.escape(b[2])}'><figcaption>{html.escape(b[2])}</figcaption></figure>")
        elif k == "kpis":
            corpo.append("<div class='kpis'>" + "".join(f"<div class='kpi'><div class='r'>{html.escape(r)}</div><div class='v'>{html.escape(str(v))}</div><div class='d'>{html.escape(d or '')}</div></div>" for r, v, d in b[1]) + "</div>")
        elif k == "quebra":
            corpo.append("<div class='quebra'></div>")
        elif k == "codigo":
            corpo.append(f"<pre>{html.escape(b[1])}</pre>")
    return f"<!DOCTYPE html><html lang='pt-BR'><head><meta charset='utf-8'><title>{html.escape(titulo)}</title><style>{CSS}</style></head><body>{''.join(corpo)}</body></html>"


def html_para_pdf(html_path: Path, pdf_path: Path) -> bool:
    chrome = shutil.which("google-chrome") or shutil.which("chromium")
    if not chrome:
        return False
    cmd = [chrome, "--headless=new", "--disable-gpu", "--no-sandbox", "--no-pdf-header-footer",
           f"--print-to-pdf={pdf_path}", html_path.resolve().as_uri()]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    return r.returncode == 0 and pdf_path.exists() and pdf_path.stat().st_size > 1000


# ----------------------------------------------------------------------------- DOCX
def _hex(c: str) -> RGBColor:
    return RGBColor.from_string(c.lstrip("#").upper())


def _runs(par, texto: str, cor=None, tamanho=None):
    for parte in re.split(r"(\*\*.+?\*\*)", str(texto)):
        if not parte:
            continue
        neg = parte.startswith("**") and parte.endswith("**")
        r = par.add_run(parte[2:-2] if neg else parte)
        r.bold = neg or None
        if cor:
            r.font.color.rgb = _hex(cor)
        if tamanho:
            r.font.size = Pt(tamanho)


def _sombrear(celula, cor):
    tcPr = celula._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd"); shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), cor.lstrip("#"))
    tcPr.append(shd)


def para_docx(blocos: list, destino: Path, capa: dict | None = None, logo: Path | None = None) -> None:
    doc = Document()
    sec = doc.sections[0]
    sec.page_height, sec.page_width = Cm(29.7), Cm(21)
    sec.left_margin = sec.right_margin = Cm(2); sec.top_margin = sec.bottom_margin = Cm(2)
    est = doc.styles["Normal"]; est.font.name = "Calibri"; est.font.size = Pt(10.5)
    for nome, tam, cor in (("Heading 1", 18, TINTA), ("Heading 2", 14, TINTA), ("Heading 3", 12, AZUL)):
        s = doc.styles[nome]; s.font.size = Pt(tam); s.font.color.rgb = _hex(cor); s.font.name = "Calibri"
    if capa:
        if logo:
            doc.add_picture(str(logo), width=Cm(6))
        p = doc.add_paragraph(); _runs(p, capa["kicker"].upper(), cor=LARANJA, tamanho=10)
        p = doc.add_paragraph(); r = p.add_run(capa["titulo"]); r.bold = True; r.font.size = Pt(26); r.font.color.rgb = _hex(TINTA)
        p = doc.add_paragraph(); _runs(p, capa["subtitulo"], cor="#5b6477", tamanho=13)
        t = doc.add_table(rows=0, cols=2); t.style = "Table Grid"
        for a, b in capa["tabela"]:
            c = t.add_row().cells; c[0].text = a; c[1].text = b
            c[0].paragraphs[0].runs[0].bold = True
        doc.add_page_break()
        doc.add_heading("Sumário", level=1)
        for i, h in enumerate([b[1] for b in blocos if b[0] == "h1"], 1):
            doc.add_paragraph(f"{i}. {h}")
        doc.add_page_break()
    for b in blocos:
        k = b[0]
        if k in ("h1", "h2", "h3"):
            doc.add_heading(b[1], level=int(k[1]))
        elif k == "p":
            _runs(doc.add_paragraph(), b[1])
        elif k == "nota":
            p = doc.add_paragraph(); p.paragraph_format.left_indent = Cm(0.6); _runs(p, b[1], cor="#9d2a12")
        elif k in ("ul", "ol"):
            for i in b[1]:
                _runs(doc.add_paragraph(style="List Bullet" if k == "ul" else "List Number"), i)
        elif k == "tabela":
            cab, linhas = b[1], b[2]
            t = doc.add_table(rows=1, cols=len(cab)); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
            for j, c in enumerate(cab):
                cel = t.rows[0].cells[j]; cel.text = ""; _runs(cel.paragraphs[0], f"**{c}**", cor="#FFFFFF", tamanho=9); _sombrear(cel, TINTA)
            for l in linhas:
                cells = t.add_row().cells
                for j, v in enumerate(l):
                    cells[j].text = ""; _runs(cells[j].paragraphs[0], "—" if v is None else v, tamanho=9)
            if len(b) > 3 and b[3]:
                p = doc.add_paragraph(); _runs(p, b[3], cor="#5b6477", tamanho=8.5)
        elif k == "img":
            doc.add_picture(str(b[1]), width=Cm(16.5))
            doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
            p = doc.add_paragraph(); _runs(p, b[2], cor="#5b6477", tamanho=8.5); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif k == "kpis":
            t = doc.add_table(rows=0, cols=3); t.style = "Table Grid"
            for n in range(0, len(b[1]), 3):
                cells = t.add_row().cells
                for j, (r, v, d) in enumerate(b[1][n:n + 3]):
                    cells[j].text = ""
                    _runs(cells[j].paragraphs[0], r.upper(), cor="#5b6477", tamanho=8)
                    p = cells[j].add_paragraph(); rr = p.add_run(str(v)); rr.bold = True; rr.font.size = Pt(16); rr.font.color.rgb = _hex(TINTA)
                    if d:
                        _runs(cells[j].add_paragraph(), d, cor="#5b6477", tamanho=8)
        elif k == "quebra":
            doc.add_page_break()
        elif k == "codigo":
            p = doc.add_paragraph(); r = p.add_run(b[1]); r.font.name = "Consolas"; r.font.size = Pt(8.5)
    destino.parent.mkdir(parents=True, exist_ok=True)
    doc.save(destino)
