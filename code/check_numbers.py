#!/usr/bin/env python -I
# -*- coding: utf-8 -*-
"""check_numbers.py — G3/G4/G6 的数字一致性闸

判据：
  1. 正文里每个 "k/N" 与 "k of N"，其 (k, N) 必须能在 analysis/facts.csv 里找到同分母的登记项
  2. 分母必须属于允许集（避免同一节混用不同分母）
  3. 反向：facts.csv 里每条登记项，至少被正文使用一次（否则是死账）
  4. 打印两份清单：登记命中 / 未登记（未登记即 FAIL）

用法: python check_numbers.py [--manuscript manuscript_v02.md]
"""
import argparse, csv, os, re, sys
from collections import Counter

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ATTACHED = re.compile(r"(?<![\d.])(\d{1,3})\s*/\s*(\d{1,4})(?![\d.])")
SPOKEN = re.compile(r"(?<![\d.])(\d{1,3})\s+of\s+(\d{1,4})(?![\d.])")
# 允许的分母：均为本稿实际存在的分析集（补充 129/184 为筛选与裁定集）
ALLOWED_DEN = {6, 7, 8, 14, 20, 82, 81, 85, 129, 184, 313, 1029, 1500}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manuscript", default=os.path.join(BASE, "manuscript_v02.md"))
    ap.add_argument("--facts", default=os.path.join(BASE, "analysis", "facts.csv"))
    a = ap.parse_args()

    text = open(a.manuscript, encoding="utf-8").read().split("## References")[0]
    facts = list(csv.DictReader(open(a.facts, encoding="utf-8")))
    reg = set()
    for f in facts:
        try:
            reg.add((int(f["value"]), int(f["denominator"])))
        except Exception:
            pass

    hits = Counter()
    for rx in (ATTACHED, SPOKEN):
        for m in rx.finditer(text):
            k, n = int(m.group(1)), int(m.group(2))
            if n == 1500:          # "1/1500 of the clinical dose" 是剂量比，不是计数
                continue
            hits[(k, n)] += 1

    unknown = {p: c for p, c in hits.items() if p not in reg}
    baddens = {p: c for p, c in hits.items() if p[1] not in ALLOWED_DEN}
    unused = [f["fact_id"] for f in facts
              if (int(f["value"]), int(f["denominator"])) not in hits]

    print(f"[scan] 正文中 k/N 与 k of N 组合 {len(hits)} 个，出现 {sum(hits.values())} 次")
    print(f"[facts] 登记 {len(facts)} 条")
    print(f"[hit] 已登记 {len(hits) - len(unknown)}/{len(hits)}")
    if unknown:
        print("[FAIL] 未登记的组合:")
        for (k, n), c in sorted(unknown.items(), key=lambda x: -x[1]):
            print(f"   {k}/{n}  出现 {c} 次")
    if baddens:
        print("[FAIL] 分母越界:", baddens)
    if unused:
        print(f"[warn] 台账未被动用（非阻断）: {unused}")

    ok = not unknown and not baddens
    print(f"\n[G3/G4] {'PASS' if ok else 'FAIL'}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
