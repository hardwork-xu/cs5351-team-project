"""Render maintained course Markdown as IEEEtran LaTeX and an offline HTML deck.

Run from any directory. Requires the project's markdown-it-py dependency.
Compile REPORT.tex with XeLaTeX (IEEEtran, fontspec, xeCJK, tabularx, hyperref).
Generated material preserves explicit incomplete-team-evidence notices.
"""
from __future__ import annotations

import argparse
import html
from pathlib import Path
import re

from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parents[2]


def tex(text):
    mapping = {"\\": r"\textbackslash{}", "{": r"\{", "}": r"\}",
               "$": r"\$", "&": r"\&", "#": r"\#", "%": r"\%",
               "_": r"\_", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}
    return "".join(mapping.get(c, c) for c in text)


def inline(token):
    result = []
    for child in token.children or []:
        kind = child.type
        if kind == "text":
            result.append(tex(child.content))
        elif kind == "code_inline":
            # Permit wrapping long source paths in narrow journal columns.
            code = tex(child.content).replace("/", r"/\allowbreak{}").replace("-", r"-\allowbreak{}")
            if re.fullmatch(r"[0-9a-f]{40,64}", child.content):
                code = r"\allowbreak{}".join(child.content[i:i+8] for i in range(0, len(child.content), 8))
            result.append(r"\texttt{" + code + "}")
        elif kind == "strong_open": result.append(r"\textbf{")
        elif kind == "em_open": result.append(r"\emph{")
        elif kind in {"strong_close", "em_close"}: result.append("}")
        elif kind in {"softbreak", "hardbreak"}: result.append(" ")
        elif kind == "link_open":
            url = child.attrGet("href") or ""
            if not re.match(r"https?://", url):
                url = "https://github.com/hardwork-xu/cs5351-team-project/blob/feature/complete-course-submission/docs/final/" + url
            result.append(r"\href{" + tex(url) + "}{")
        elif kind == "link_close": result.append("}")
    return "".join(result)


def render_report(source: Path):
    parser = MarkdownIt("commonmark").enable("table")
    raw = source.read_text(encoding="utf-8")
    abstract = re.search(r"(?s)## Abstract\s*\n(.*?)(?=\n\*\*Index terms:)", raw).group(1).strip()
    main_text = raw[raw.index("## 1. Introduction"):]
    tokens = parser.parse(main_text)
    body = []
    skip_title = False
    table_cols = 0
    row_cells = 0
    for index, token in enumerate(tokens):
        kind = token.type
        if kind == "heading_open":
            title = tokens[index + 1].content
            if token.tag == "h1":
                skip_title = True
            else:
                title = re.sub(r"^\d+(?:\.\d+)*[.)]?\s+", "", title)
                command = "section" if token.tag == "h2" else "subsection" if token.tag == "h3" else "subsubsection"
                body.append("\\" + command + "{" + tex(title) + "}\n")
        elif kind == "inline":
            if index and tokens[index - 1].type == "heading_open":
                continue
            body.append(inline(token))
        elif kind == "heading_close": skip_title = False
        elif kind == "paragraph_close": body.append("\n\n")
        elif kind == "bullet_list_open": body.append("\\begin{itemize}\n")
        elif kind == "bullet_list_close": body.append("\\end{itemize}\n")
        elif kind == "ordered_list_open": body.append("\\begin{enumerate}\n")
        elif kind == "ordered_list_close": body.append("\\end{enumerate}\n")
        elif kind == "list_item_open": body.append("\\item ")
        elif kind == "fence":
            body.append("\\begin{quote}\\small\\ttfamily\\raggedright\n" +
                        "\\\\\n".join(tex(line).replace("/", r"/\allowbreak{}") for line in token.content.splitlines()) +
                        "\n\\end{quote}\n")
        elif kind == "blockquote_open": body.append("\\begin{quote}\n")
        elif kind == "blockquote_close": body.append("\\end{quote}\n")
        elif kind == "table_open":
            table_cols = sum(t.type == "th_open" for t in tokens[index + 1:next(i for i in range(index + 1, len(tokens)) if tokens[i].type == "thead_close")])
            body.append("\n\\par\\smallskip\\noindent{\\footnotesize\n\\begin{tabularx}{\\columnwidth}{" + "@{}" + "X" * table_cols + "@{}}\n\\hline\n")
        elif kind == "tr_open": row_cells = 0
        elif kind in {"th_open", "td_open"}:
            if row_cells: body.append(" & ")
            row_cells += 1
        elif kind == "tr_close": body.append(" \\\\\n")
        elif kind == "thead_close": body.append("\\hline\n")
        elif kind == "table_close": body.append("\\hline\n\\end{tabularx}}\\par\\smallskip\n")
    preamble = r"""\documentclass[10pt,journal,compsoc]{IEEEtran}
\usepackage{fontspec}
\setmainfont{Times New Roman}
\setsansfont{Arial}
\setmonofont[Scale=0.80]{Consolas}
\usepackage{xeCJK}
\setCJKmainfont{Microsoft YaHei}
\usepackage{tabularx,array}
\usepackage[hidelinks,breaklinks=true]{hyperref}
\usepackage{xurl}
\setlength{\emergencystretch}{2em}
\renewcommand{\arraystretch}{1.15}
\title{ContextForge: A Task-Aware Agent Instruction Compiler}
\author{Xu Yixian, Zheng Shitao, Li Sihan, Ou Ziran, Chang Ming, and Liu Bo}
\markboth{CS5351 Technical Report --- Team Evidence Supplement Pending}{ContextForge}
\begin{document}
\raggedbottom
\maketitle
"""
    preamble += "\\begin{abstract}\n" + tex(abstract) + "\n\\end{abstract}\n"
    preamble += "\\begin{IEEEkeywords}Software engineering tools, coding agents, repository instructions, conservative analysis, reproducible evaluation.\\end{IEEEkeywords}\n"
    preamble += "\\noindent\\textbf{Submission status.} Technical manuscript; participant-owned contribution statements, reflections, biographies and missing sprint records remain to be supplied. Student identifiers belong only on the private course cover. Historical and fresh measurements are identified separately.\n\n"
    destination = source.with_suffix(".tex")
    destination.write_text(preamble + "".join(body) + "\n\\end{document}\n", encoding="utf-8")
    return destination


def render_deck(source: Path):
    """Preserve the authored timing/notes; one H2 slide section per screen."""
    raw = source.read_text(encoding="utf-8")
    sections = re.split(r"(?m)(?=^## )", raw)
    parser = MarkdownIt("commonmark").enable("table")
    slides = []
    for section in sections:
        if not section.startswith("## Slide "):
            continue
        # Keep authored notes available without putting dense narration on-screen.
        match = re.search(r"(?im)^(?:###?\s+|\*\*)(?:Speaker|Script|Narration|Talk|讲稿)", section)
        content, notes = (section[:match.start()], section[match.start():]) if match else (section, "")
        slides.append('<section class="slide">' + parser.render(content) +
                      ('<details><summary>Speaker notes</summary>' + parser.render(notes) + '</details>' if notes else '') + '</section>')
    document = """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ContextForge — CS5351 Presentation</title><style>
*{box-sizing:border-box}body{margin:0;background:#101b2b;color:#14243a;font:22px/1.45 system-ui,Arial}.slide{display:none;min-height:100vh;background:#f7f8fa;padding:6vh 7vw 9vh;border-top:10px solid #087f8c}.slide.active{display:block}h2{font-size:clamp(30px,4vw,54px);line-height:1.12;margin:0 0 28px;max-width:1100px}h3{font-size:25px;color:#087783}p,li{max-width:1100px}li{margin:12px 0}code{font:0.74em Consolas,monospace;overflow-wrap:anywhere}pre{white-space:pre-wrap;background:#e6ebef;padding:18px;border-radius:8px}table{border-collapse:collapse;font-size:18px}td,th{padding:8px;border-bottom:1px solid #bac7cf}a{color:#05667a}details{font-size:17px;border-top:1px solid #b3c4ca;padding-top:15px;margin-top:28px}nav{position:fixed;bottom:0;background:#101b2b;color:white;width:100%;padding:12px 5vw;display:flex;gap:20px;align-items:center}button{border:0;padding:8px 18px;border-radius:4px;cursor:pointer;background:#e1f4f3;font-size:16px}#count{margin-left:auto}@media(max-width:500px){body{font-size:17px}.slide{padding:4vh 6vw 90px}h2{font-size:30px}h3{font-size:20px}}@media print{nav,details{display:none}.slide{display:block;page-break-after:always;min-height:95vh}}
</style>""" + "".join(slides) + """<nav><button id="prev">Previous</button><button id="next">Next</button><span>ContextForge · CS5351</span><span id="count"></span></nav><script>
const slides=[...document.querySelectorAll('.slide')];let current=0;function show(n){current=Math.max(0,Math.min(slides.length-1,n));slides.forEach((s,i)=>s.classList.toggle('active',i===current));document.querySelector('#count').textContent=(current+1)+' / '+slides.length;window.scrollTo(0,0)}document.querySelector('#prev').onclick=()=>show(current-1);document.querySelector('#next').onclick=()=>show(current+1);document.addEventListener('keydown',e=>{if(e.key==='ArrowRight'||e.key==='PageDown'){e.preventDefault();show(current+1)}if(e.key==='ArrowLeft'||e.key==='PageUp'){e.preventDefault();show(current-1)}});show(0);
</script></html>"""
    destination = source.with_suffix(".html")
    destination.write_text(document, encoding="utf-8")
    return destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, default=ROOT / "docs/final/REPORT.md")
    parser.add_argument("--presentation", type=Path, default=ROOT / "docs/final/PRESENTATION.md")
    args = parser.parse_args()
    print(render_report(args.report))
    print(render_deck(args.presentation))


if __name__ == "__main__":
    main()
