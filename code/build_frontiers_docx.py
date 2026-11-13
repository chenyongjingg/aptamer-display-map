#!/usr/bin/env python -I
# -*- coding: utf-8 -*-
"""build_frontiers_docx.py — 生成符合 Frontiers 官方 Word 模板的稿件

用官方模板 `_baseline/templates/Frontiers_Word_Templates/Frontiers_Template.docx` 作为样式源：
清空正文、保留样式表，然后用模板自带的样式（Title / Author List / Normal / Heading 1–3 / Caption）写内容。

顺序遵循模板与作者指南：
  Title → 作者 → 单位 → 通讯 → Keywords → Abstract → 正文（编号引用）→ 图注 → 表 → 文末声明 → References

输出: manuscript_frontiers.docx
"""
import csv, os, re, sys
import docx
from docx.shared import Pt

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE = os.path.join(BASE, "_baseline", "templates", "Frontiers_Word_Templates", "Frontiers_Template.docx")
SEC = os.path.join(BASE, "sections_resolved") if os.path.isdir(os.path.join(BASE, "sections_resolved")) else os.path.join(BASE, "sections")
ORDER = ["00_title", "00_abstract", "01_intro", "02_methods", "03_design_space", "04_toolchain",
         "05_dpr", "06_evidence_map", "07_mrs_ad", "08_translation", "09_outlook", "10_conclusion"]


# ---------------------------------------------------------------- markdown → docx
def add_runs(par, text):
    """支持 **粗体** 与 *斜体*，其余原样。"""
    for tok in re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*)", text):
        if not tok:
            continue
        if tok.startswith("**") and tok.endswith("**"):
            r = par.add_run(tok[2:-2]); r.bold = True
        elif tok.startswith("*") and tok.endswith("*") and len(tok) > 2:
            r = par.add_run(tok[1:-1]); r.italic = True
        else:
            par.add_run(tok)


def split_blocks(md):
    """返回 [(kind, payload)]；kind ∈ h1|h2|h3|p|table|bullet|note"""
    blocks, buf, table = [], [], []
    def flush_p():
        nonlocal buf
        if buf:
            blocks.append(("p", " ".join(buf).strip())); buf = []
    for line in md.splitlines():
        s = line.strip()
        if s.startswith("|"):
            flush_p()
            table.append(s)
            continue
        if table:
            blocks.append(("table", table)); table = []
        if not s:
            flush_p(); continue
        if s.startswith("### "):
            flush_p(); blocks.append(("h3", s[4:].strip()))
        elif s.startswith("## "):
            flush_p(); blocks.append(("h2", s[3:].strip()))
        elif s.startswith("# "):
            flush_p(); blocks.append(("h1", s[2:].strip()))
        elif s.startswith("*(") or s.endswith(")*"):
            flush_p()          # 草稿注不进入投稿件
        elif re.match(r"^[-*] ", s):
            flush_p(); blocks.append(("bullet", s[2:].strip()))
        else:
            buf.append(s)
    flush_p()
    if table:
        blocks.append(("table", table))
    return blocks


def parse_table(lines):
    rows = []
    for ln in lines:
        if re.match(r"^\|[\s:\-|]+\|$", ln):
            continue
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        rows.append(cells)
    return rows


def main():
    if not os.path.exists(TEMPLATE):
        print("[FAIL] 缺模板:", TEMPLATE); sys.exit(1)
    doc = docx.Document(TEMPLATE)

    # 模板的 Heading 1–3 样式自带 numPr（Word 自动编号）⇒ 与正文里手写的 "2.1" 叠加成 "2.1 2.1"
    # 这里移除样式级编号，只保留文本编号。
    from docx.oxml.ns import qn as _qn
    removed = 0
    for nm in ("Heading 1", "Heading 2", "Heading 3"):
        try:
            st = doc.styles[nm]
        except KeyError:
            continue
        pPr = st.element.find(_qn("w:pPr"))
        if pPr is not None:
            numPr = pPr.find(_qn("w:numPr"))
            if numPr is not None:
                pPr.remove(numPr); removed += 1
    print(f"[style] 移除 heading 自动编号样式的个数: {removed}")

    # 清空正文（保留 sectPr 与样式）
    body = doc.element.body
    for child in list(body):
        if child.tag.endswith("}sectPr"):
            continue
        body.remove(child)

    def P(text="", style="Normal", bold=False, italic=False):
        p = doc.add_paragraph(style=style)
        if text:
            add_runs(p, text)
        if bold:
            for r in p.runs: r.bold = True
        if italic:
            for r in p.runs: r.italic = True
        return p

    # ---------- 标题与作者 ----------
    title_block = open(os.path.join(SEC, "00_title.md"), encoding="utf-8").read()
    raw = [l.strip() for l in title_block.splitlines() if l.strip()]
    # 合并被换行折断的条目（如 Keywords 折成两行）
    lines = []
    for l in raw:
        if lines and not (l.startswith("**") or l.startswith("¹") or l.startswith("\*")):
            lines[-1] = lines[-1] + " " + l
        else:
            lines.append(l)
    title = lines[0].lstrip("# ").strip()
    P(title, "Title")
    for l in lines[1:]:
        plain = l.replace("**", "").replace("\\*", "*")
        if "¹" in plain and "," in plain and "University" not in plain:      # 作者行
            P(plain, "Author List")
        elif plain.startswith("¹") or plain.startswith("* Correspondence"):
            P(plain, "Normal")
        elif plain.startswith(("Keywords", "Running title", "Article type")):
            P(plain, "Author List")
        else:
            P(plain, "Normal")

    # ---------- Abstract ----------
    abs_md = open(os.path.join(SEC, "00_abstract.md"), encoding="utf-8").read()
    P("Abstract", "Author List")
    text = "\n".join(l for l in abs_md.splitlines()
                     if l.strip() and not l.startswith("#") and not l.startswith("*("))
    for para in re.split(r"\n\n+", text):
        if para.strip():
            P(para.replace("\n", " ").strip(), "Normal")

    # ---------- 正文 ----------
    tables_found, fig_captions = [], []
    pending_caption = None
    for name in ORDER[2:]:
        md = open(os.path.join(SEC, f"{name}.md"), encoding="utf-8").read()
        for kind, payload in split_blocks(md):
            if kind == "h1":
                P(payload, "Heading 1")
            elif kind == "h2":
                P(payload, "Heading 2")
            elif kind == "h3":
                P(payload, "Heading 3")
            elif kind == "p":
                P(payload, "Normal")
                m_cap = re.match(r"\*\*Table (\d+(?:\.\d+)?)\.", payload.strip())
                if m_cap:
                    pending_caption = payload.strip()
            elif kind == "bullet":
                p = doc.add_paragraph(payload, style="List Paragraph")
            elif kind == "table":
                rows = parse_table(payload)
                if rows:
                    tables_found.append({"caption": pending_caption, "rows": rows})
                    pending_caption = None

    # ---------- 图注（放在正文之后）----------
    P("Figure Legends", "Heading 1")
    leg = open(os.path.join(SEC, "99_legends.md"), encoding="utf-8").read()
    for para in re.split(r"\n\n+", leg):
        t = " ".join(l.strip() for l in para.splitlines() if l.strip() and not l.startswith("#"))
        if t:
            P(t, "Normal")

    # ---------- 表（按模板要求放在文末）----------
    P("Tables", "Heading 1")
    for entry in tables_found:
        cap_md = entry.get("caption") or ""
        rows = [[re.sub(r"\*\*", "", c) for c in r] for r in entry["rows"] if any(c.strip() for c in r)]
        if not rows:
            continue
        header, body_rows = rows[0], rows[1:]
        ncol = max(len(r) for r in rows)
        cap = re.sub(r"\*\*", "", cap_md).strip() or " ".join(header)[:200]
        P(cap, "Caption")
        tbl = doc.add_table(rows=1, cols=ncol)
        try:
            tbl.style = "Table Grid"
        except Exception:
            pass
        for j in range(ncol):
            tbl.rows[0].cells[j].text = header[j] if j < len(header) else ""
        for r in body_rows:
            cells = tbl.add_row().cells
            for j in range(ncol):
                cells[j].text = r[j] if j < len(r) else ""
        P("", "Normal")

    # ---------- 文末声明 ----------
    decl = open(os.path.join(BASE, "submission", "declarations.md"), encoding="utf-8").read()
    order = ["Conflict of interest", "Funding", "Author contributions", "Data availability statement",
             "Generative AI statement"]
    for head in order:
        m = re.search(rf"##\s*\d*\.?\s*{re.escape(head)}\s*\n+(.*?)(?=\n##\s|\n---|\Z)", decl, re.S | re.I)
        if m:
            P(head, "Heading 1")
            body_txt = " ".join(l.strip() for l in m.group(1).splitlines() if l.strip())
            P(body_txt, "Normal")

    # ---------- References ----------
    man = open(os.path.join(BASE, "manuscript_v02.md"), encoding="utf-8").read()
    refs = man.split("## References")[-1].strip()
    P("References", "Heading 1")
    entries, cur = [], ""
    for line in refs.splitlines():
        t = line.strip()
        if not t:
            continue
        if re.match(r"^\d+\.\s", t):
            if cur:
                entries.append(cur)
            cur = t
        else:
            cur = (cur + " " + t).strip()
    if cur:
        entries.append(cur)
    for e in entries:
        P(e, "Normal")

    out = os.path.join(BASE, "manuscript_frontiers.docx")
    doc.save(out)
    print(f"[write] {out}  段落 {len(doc.paragraphs)}  表 {len(doc.tables)}")
    print(f"[check] 表格 {len(tables_found)} 张；图注 {leg.count('**Figure')} 条")


if __name__ == "__main__":
    main()
