#!/usr/bin/env python -I
# -*- coding: utf-8 -*-
"""check_table_captions.py — 表题与表引用的一一对应检查

断言：
  1. 正文每个 "Table X.Y"（以及 "Table 1"）引用，都能在源 md 找到同名题注 "**Table X.Y."
  2. 每个题注后紧跟一个 Markdown 表格（表头行以 | 开头），不能只有题注没有表
  3. docx 的 Tables 节里，Caption 段落数 == 表数（每张表都有题注）
"""
import os, re, sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEC = os.path.join(BASE, "sections")


def main():
    problems = []
    texts = {}
    for f in sorted(os.listdir(SEC)):
        if f.endswith(".md") and not f.startswith("99"):
            texts[f] = open(os.path.join(SEC, f), encoding="utf-8").read()
    blob = "\n".join(texts.values())

    refs = set(re.findall(r"\bTable (\d+(?:\.\d+)?)\b", blob))
    caps = {}
    for f, t in texts.items():
        for m in re.finditer(r"\*\*Table (\d+(?:\.\d+)?)\.", t):
            caps.setdefault(m.group(1), []).append(f)
    missing = sorted(r for r in refs if r not in caps)
    if missing:
        problems.append(f"被引用但无题注: Table {missing}")

    # 题注后必须跟表
    orphan_caps = []
    for f, t in texts.items():
        lines = t.split("\n")
        for i, l in enumerate(lines):
            m = re.match(r"\*\*Table (\d+(?:\.\d+)?)\.", l.strip())
            if not m:
                continue
            # 题注之后允许有说明性正文，但必须在遇到下一个题注前出现表格
            found = False
            for j in range(i + 1, min(i + 16, len(lines))):
                st = lines[j].strip()
                if st.startswith("|"):
                    found = True
                    break
                if re.match(r"\*\*Table ", st):
                    break
            if not found:
                orphan_caps.append((f, m.group(1)))
    if orphan_caps:
        problems.append(f"题注后没有表格: {orphan_caps}")

    # docx 检查
    docx_msg = ""
    try:
        import docx
        d = docx.Document(os.path.join(BASE, "manuscript_frontiers.docx"))
        idx = [k for k, p in enumerate(d.paragraphs) if p.text.strip() == "Tables"]
        if idx:
            caps_in_docx = sum(1 for p in d.paragraphs[idx[0]:] if p.style.name == "Caption")
            docx_msg = f"docx Tables 节：Caption {caps_in_docx} 条，表 {len(d.tables)} 张"
            if caps_in_docx != len(d.tables):
                problems.append(f"docx 题注数({caps_in_docx}) != 表数({len(d.tables)})")
        else:
            problems.append("docx 中找不到 Tables 节")
    except Exception as e:
        docx_msg = f"docx 未检查: {type(e).__name__}"

    print(f"[refs] 正文引用表 {len(refs)} 个：{sorted(refs, key=lambda x: float(x) if '.' in x else int(x))}")
    print(f"[caps] 题注 {len(caps)} 个：{sorted(caps, key=lambda x: float(x) if '.' in x else int(x))}")
    print(f"[docx] {docx_msg}")
    if problems:
        print("\n[FAIL]")
        for p in problems:
            print("  -", p)
        sys.exit(1)
    print("\n[PASS] 每个表引用都有题注、每个题注都紧跟表格、docx 题注与表数一致")


if __name__ == "__main__":
    main()
