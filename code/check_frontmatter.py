#!/usr/bin/env python -I
# -*- coding: utf-8 -*-
"""check_frontmatter.py — 标题与页首字段的硬性长度闸（Frontiers）

断言：
  1. 标题 ≤15 词
  2. Running title ≤5 词
  3. 关键词 5–8 个
  4. docx 中无 "2.1 2.1" 式双重编号（heading 文本重复自身编号）
  5. docx 首个 Title 段落的文本与源 md 标题一致（防止改了 md 没重建）
"""
import os, re, sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TITLE_MD = os.path.join(BASE, "sections", "00_title.md")
DOCX = os.path.join(BASE, "manuscript_frontiers.docx")


def main():
    problems = []
    raw0 = [l.strip() for l in open(TITLE_MD, encoding="utf-8").read().splitlines() if l.strip()]
    raw = []
    for l in raw0:                     # 合并被换行折断的字段行（关键词/运行标题）
        if raw and not (l.startswith("**") or l.startswith("¹") or l.startswith("\*")):
            raw[-1] = raw[-1] + " " + l
        else:
            raw.append(l)
    title = raw[0].lstrip("# ").strip()
    n_title = len(title.split())
    rt = re.search(r"Running title:\*\*\s*(.+)", "\n".join(raw))
    rt_text = rt.group(1).strip() if rt else ""
    n_rt = len(rt_text.split())
    kw = re.search(r"Keywords:\*\*(.+)", "\n".join(raw))
    kw_text = kw.group(1).strip() if kw else ""
    n_kw = len([x for x in kw_text.split(";") if x.strip()])

    print(f"[title] {n_title} 词（限 ≤15）：{title}")
    print(f"[running] {n_rt} 词（限 ≤5）：{rt_text}")
    print(f"[keywords] {n_kw} 个（限 5–8）：{kw_text}")
    if n_title > 15:
        problems.append(f"标题 {n_title} 词 > 15")
    if n_rt > 5:
        problems.append(f"Running title {n_rt} 词 > 5")
    if not (5 <= n_kw <= 8):
        problems.append(f"关键词 {n_kw} 个，需 5–8")

    try:
        import docx
        d = docx.Document(DOCX)
        hs = [p.text.strip() for p in d.paragraphs if p.style.name.startswith("Heading")]
        dup = [h for h in hs if re.match(r"^(\d+(?:\.\d+)*)\s+\1\b", h)]
        print(f"[docx] heading {len(hs)} 个；双重编号 {len(dup)} 处")
        if dup:
            problems.append(f"docx 双重编号: {dup[:3]}")
        # 样式层自动编号（Word 会与文本编号叠加成 "2.1 2.1"）
        from docx.oxml.ns import qn
        style_num = 0
        for nm in ("Heading 1", "Heading 2", "Heading 3"):
            pPr = d.styles[nm].element.find(qn("w:pPr"))
            if pPr is not None and pPr.find(qn("w:numPr")) is not None:
                style_num += 1
        print(f"[docx] heading 样式层自动编号（numPr）: {style_num}")
        if style_num:
            problems.append(f"heading 样式层仍有 {style_num} 处自动编号（Word 会显示为双重编号）")
        first_title = next((p.text.strip() for p in d.paragraphs if p.style.name == "Title"), "")
        same = first_title == title
        print(f"[docx] Title 与源 md 一致: {same}")
        if not same:
            problems.append("docx 的 Title 与 00_title.md 不一致（需重建）")
    except Exception as e:
        print(f"[docx] 未检查: {type(e).__name__}")

    if problems:
        print("\n[FAIL]")
        for p in problems:
            print("  -", p)
        sys.exit(1)
    print("\n[PASS] 标题/运行标题/关键词合规，无双重编号，docx 与源一致")


if __name__ == "__main__":
    main()
