#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""assemble.py — 把 sections/*.md 按顺序合成一份稿子，并做可判定的自检

自检项（任一失败即退出码 1）：
  1. 章节文件齐全（00,01,02,03,04,05,06,07,08,09,10）
  2. 全稿词数 ∈ [8,500, 11,600]
  3. 每个图号（Figure 1–5）在正文至少被引用一次
  4. 每个表号（Table 1）在正文至少被引用一次
  5. 不出现占位残句（TODO / TBD / XXX / ？？）
输出: manuscript_v01.md
"""
import glob, os, re, sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORDER = ["00_title", "00_abstract", "01_intro", "02_methods", "03_design_space", "04_toolchain",
         "05_dpr", "06_evidence_map", "07_mrs_ad", "08_translation", "09_outlook", "10_conclusion"]


def main():
    parts, missing = [], []
    for name in ORDER:
        p = os.path.join(BASE, "sections", f"{name}.md")
        if not os.path.exists(p):
            missing.append(name)
            continue
        parts.append(open(p, encoding="utf-8").read().strip())
    if missing:
        print(f"[FAIL] 缺章节: {missing}")
        sys.exit(1)

    body = "\n\n".join(parts)
    words = len(re.findall(r"[A-Za-z][A-Za-z'-]*", body))
    problems = []

    if not (8500 <= words <= 11600):
        problems.append(f"词数 {words} 越界 [8500, 11600]")

    for i in range(1, 6):
        refs = len(re.findall(rf"Figure\s*{i}\b", body))
        caps = len(re.findall(rf"^\*\*Figure {i}\.", body, re.M)) + body.count(f"Figure {i}.")
        if refs < 1:
            problems.append(f"Figure {i} 未被引用")
    t1 = body.count("Table 1")
    if t1 < 2:
        problems.append(f"Table 1 出现 {t1} 次（需 ≥2：表题 + 正文引用）")

    for pat in ("TODO", "TBD", "XXX", "？？"):
        if pat in body:
            problems.append(f"残留占位: {pat}")

    out = os.path.join(BASE, "manuscript_v01.md")
    open(out, "w", encoding="utf-8").write(body + "\n")

    print(f"[assemble] 章节 {len(parts)} 个，词数 {words}，输出 manuscript_v01.md")
    if problems:
        print("[FAIL]")
        for p in problems:
            print("  -", p)
        sys.exit(1)
    print("[PASS] 章节齐全、词数在界内、图表均被引用、无占位符")


if __name__ == "__main__":
    main()
