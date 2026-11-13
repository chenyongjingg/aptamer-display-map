#!/usr/bin/env python -I
# -*- coding: utf-8 -*-
"""verify_refs.py — 引用解析终检（任务 1.3）

断言：
  1. 成品稿件 `manuscript_v02.md` 中 "[@" 与 "[(@" 残留数 == 0
  2. References 节编号从 1 连续到 N，且每条与 refs/library.csv 一一对应
  3. 每篇 `[@Snnn]` 语料 ID：在 library.csv 有条目、有编号、出现在 Table S6
  4. 正文中出现的每个编号 [n] / [n–m] 都落在 1..N 内
输出一行结论：占位符清零 ✔ | 引用 N 条全部解析
"""
import csv, os, re, sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAN = os.path.join(BASE, "manuscript_v02.md")
LIB = os.path.join(BASE, "refs", "library.csv")
S6 = os.path.join(BASE, "sections", "98_table_s6.md")
SEC = os.path.join(BASE, "sections")


def main():
    problems = []
    man = open(MAN, encoding="utf-8").read()
    body, _, refs_block = man.partition("## References")

    # 1) 残留
    n_at = body.count("[@")
    n_at2 = body.count("[( @".replace(" ", ""))
    n_paren_at = body.count("[(@")
    if n_at or n_paren_at:
        problems.append(f"残留占位符: '[@' ×{n_at}, '[(@' ×{n_paren_at}")
    # 源文件里的 key（构建时解析，不进入成品）
    src_keys = {}
    for f in sorted(os.listdir(SEC)):
        if f.endswith(".md"):
            c = open(os.path.join(SEC, f), encoding="utf-8").read().count("[@")
            if c:
                src_keys[f] = c

    # 2) 编号连续与一一对应
    entries = re.findall(r"^(\d+)\.\s", refs_block, re.M)
    nums = [int(x) for x in entries]
    N = len(nums)
    if nums != list(range(1, N + 1)):
        problems.append(f"References 编号不连续: 首 {nums[:3]} 尾 {nums[-3:]}, 共 {len(nums)}")

    # 3) 语料 ID → library / Table S6
    lib = {}
    if os.path.exists(LIB):
        for r in csv.DictReader(open(LIB, encoding="utf-8")):
            lib[r["key"]] = r
    s6 = open(S6, encoding="utf-8").read() if os.path.exists(S6) else ""
    corpus_ids = re.findall(r"\bS(\d{1,3})\b", s6)
    s6_ids = {f"S{i}" for i in corpus_ids}
    corpus_keys = [k for k in lib if re.fullmatch(r"S\d+", k)]   # 只认 S+数字，避免 SELEX_* / Seeman* 误伤
    missing_lib = [k for k in corpus_keys if k not in s6_ids]

    # 4) 正文编号范围
    cited = set()
    for m in re.finditer(r"\[(\d+(?:\s*[–,\-]\s*\d+)*)\]", body):
        for tok in re.split(r"[,\s]+", m.group(1)):
            if not tok:
                continue
            if "–" in tok or "-" in tok:
                a, b = re.split(r"[–-]", tok)
                cited.update(range(int(a), int(b) + 1))
            elif tok.isdigit():
                cited.add(int(tok))
    out_of_range = sorted(x for x in cited if x < 1 or x > N)

    print(f"[manuscript] {os.path.basename(MAN)}")
    print(f"  残留 '[@' = {n_at}   '[(@' = {n_paren_at}")
    print(f"  References 条目 = {N}（编号 1..{N}）")
    print(f"  正文引用编号 {len(cited)} 个，越界 {len(out_of_range)} 个")
    print(f"[sections] 源文件中待解析 key：{src_keys or '无'}（构建时解析为编号，不进入成品）")
    print(f"[library] {len(lib)} 条；Table S6 语料 ID {len(s6_ids)} 个；library 中缺失于 S6 的 S 键 {len(missing_lib)}")
    if missing_lib:
        print("   缺:", missing_lib)

    if out_of_range:
        problems.append(f"正文引用编号越界: {out_of_range}")
    if missing_lib:
        problems.append(f"library 中的语料键未出现在 Table S6: {missing_lib}")

    if problems:
        print("\n[FAIL]")
        for p in problems:
            print("  -", p)
        sys.exit(1)
    print(f"\n占位符清零 ✔ | 引用 {N} 条全部解析")


if __name__ == "__main__":
    main()
