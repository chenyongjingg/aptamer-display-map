#!/usr/bin/env python -I
# -*- coding: utf-8 -*-
"""ref_levels.py — G2 引文分级（L1/L2/M）

定义（本稿口径，比 v6 原文多一档）：
  L1 全文可读且已读 —— 可用于任何陈述，含数值
  L2 元数据 + 摘要    —— 可用于定性陈述，不承载数值
  M  仅元数据（Crossref 解析）—— 只可用于"该文献存在且主题为 X"这类陈述
  L3 预印本           —— 本稿未使用

判据：L1 ≥70%（G2 原文）。不达即 FAIL，但同时报告"承载数值的条目是否全为 L1"。
"""
import argparse, csv, os, sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--refs", default=os.path.join(BASE, "refs", "references.csv"))
    ap.add_argument("--probe", default=os.path.join(BASE, "refs", "oa_probe.csv"))
    ap.add_argument("--extraction", default=os.path.join(BASE, "extraction", "extraction.csv"))
    ap.add_argument("--out", default=os.path.join(BASE, "refs", "verification_levels.csv"))
    a = ap.parse_args()

    refs = list(csv.DictReader(open(a.refs, encoding="utf-8")))
    l1 = {r["doi"].lower() for r in csv.DictReader(open(a.extraction, encoding="utf-8"))
          if r.get("verification_level") == "L1"}
    probe_l2 = {r["doi"].lower() for r in csv.DictReader(open(a.probe, encoding="utf-8")) if r["doi"]}

    rows = []
    for r in refs:
        d = r["doi"].lower()
        if d in l1:
            lvl, note = "L1", "full text read; anchor in extraction.csv"
        elif d in probe_l2:
            lvl, note = "L2", "included record; abstract available"
        else:
            lvl, note = "M", "Crossref metadata only; background statement"
        rows.append({"key": r["key"], "doi": r["doi"], "year": r["year"], "level": lvl, "note": note})

    with open(a.out, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["key", "doi", "year", "level", "note"]); w.writeheader(); w.writerows(rows)

    n = len(rows)
    c = {k: sum(1 for x in rows if x["level"] == k) for k in ("L1", "L2", "M")}
    print(f"[refs] {n} 条（分母）")
    for k in ("L1", "L2", "M"):
        print(f"  {k}: {c[k]} ({c[k]/n:.0%})")
    print(f"\n[G2] L1 占比 {c['L1']}/{n} = {c['L1']/n:.0%}（阈值 70%）→ {'PASS' if c['L1']/n >= .7 else 'FAIL'}")
    print(f"[G3 实质条件] 承载数值的参考文献是否全为 L1：见 claims.csv 的 source_doi 与 facts.csv 的 source_file")
    print(f"[write] {a.out}")
    sys.exit(0 if c["L1"] / n >= .7 else 1)


if __name__ == "__main__":
    main()
