#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""g13_claims.py — G13 锋利性闸（v6 §8；修订提案见 AMENDMENTS A-2）

两种口径都算，分别报结论：
  strict   —— v6 原文：abstract+intro 中 ≥3 条带数字的药理学断言，其中 ≥2 条来自不同"关系轴"
               （需要 claims.csv 有 axis 列；没有 axis 就判 FAIL——缺输入不能算 PASS）
  g13prime —— 提议：≥3 条带数字断言，覆盖 ≥2 "证据类别"（R 效应关系 / G 报告缺口 / T 工具验证）

每条断言必须引用 analysis/facts.csv 的 fact_id；台账 value 必须出现在 effect_value 中，
台账 source_file 必须存在，分母必须 > 0。数字与文件因此绑在一起。

用法: python g13_claims.py [--mode strict|g13prime]
"""
import argparse, csv, os, re, sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLASSES = {"R": "效应关系", "G": "报告缺口", "T": "工具验证"}
WORDS = ("one two three four five six seven eight nine ten eleven twelve twenty thirty "
         "forty fifty hundred thousand none zero").split()
NUM_RE = re.compile(r"[0-9]")
WORD_RE = re.compile(r"\b(" + "|".join(WORDS) + r")\b", re.I)


def has_number(sentence):
    return bool(NUM_RE.search(sentence or "")) or bool(WORD_RE.search(sentence or ""))


def load_csv(p):
    if not os.path.exists(p):
        return None
    return list(csv.DictReader(open(p, encoding="utf-8")))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--claims", default=os.path.join(BASE, "claims.csv"))
    ap.add_argument("--facts", default=os.path.join(BASE, "analysis", "facts.csv"))
    ap.add_argument("--mode", default="g13prime", choices=["strict", "g13prime"])
    ap.add_argument("--min", type=int, default=3)
    a = ap.parse_args()

    claims, facts = load_csv(a.claims), load_csv(a.facts)
    print("== 输入检查 ==")
    print(f"  claims.csv : {'缺失' if claims is None else str(len(claims)) + ' 条'}")
    print(f"  facts.csv  : {'缺失' if facts is None else str(len(facts)) + ' 条'}")
    if not claims or not facts:
        print("\n[G13] NOT-RUN：缺 claims.csv 或 facts.csv。这不是 PASS。")
        sys.exit(2)

    F = {f["fact_id"]: f for f in facts}
    ok, bad = [], []
    for c in claims:
        cid = c.get("claim_id", "?")
        problems = []
        f = F.get((c.get("fact_id") or "").strip())
        if f is None:
            problems.append(f"fact_id {c.get('fact_id')} 不在台账中")
        else:
            if not os.path.exists(os.path.join(BASE, f["source_file"])):
                problems.append(f"台账来源文件缺失: {f['source_file']}")
            try:
                if int(f["denominator"]) <= 0:
                    problems.append("分母为 0")
            except Exception:
                problems.append("分母不可解析")
            if str(f["value"]) not in (c.get("effect_value") or ""):
                problems.append(f"断言数值与台账不符（台账 {f['value']}）")
        if not has_number(c.get("sentence", "")):
            problems.append("句子不含数字（阿拉伯数字或英文数词）")
        (bad if problems else ok).append((cid, c, problems))

    n_ok = len(ok)
    classes = {c.get("evidence_class", "?").strip().upper() for _, c, _ in ok}
    n_class = len(classes & set(CLASSES))

    print(f"\n== 计数（分母 = claims.csv 全部 {len(claims)} 条）==")
    print(f"  通过核验: {n_ok}/{len(claims)}")
    for cid, c, pr in bad:
        print(f"    - {cid}: {'; '.join(pr)}")
    print(f"  证据类别: {sorted(classes)}（可计 {n_class} 类）")

    if a.mode == "strict":
        has_axis = any((c.get("axis") or "").strip() for c in claims)
        if not has_axis:
            print("\n[G13 strict] **FAIL（判据不可执行）**：claims.csv 无 axis 列，"
                  "无法判定是否满足「≥2 个不同关系轴」。缺输入不得判 PASS。")
            print("  诊断：语料中 A-2（连接臂）与 A-3（尺寸）已判 gap，只有 A-1 有证据，"
                  "原文判据结构性不可满足 → 见 AMENDMENTS A-2 的 G13′。")
            sys.exit(1)
        axes = {(c.get("axis") or "").strip().upper() for _, c, _ in ok} - {"", "NA"}
        ok_all = n_ok >= a.min and len(axes) >= 2
        print(f"\n[G13 strict] {'PASS' if ok_all else 'FAIL'}"
              f"（≥{a.min} 条、≥2 个不同关系轴；实测轴 = {sorted(axes)}）")
        sys.exit(0 if ok_all else 1)

    ok_all = n_ok >= a.min and n_class >= 2
    print(f"\n[G13′] {'PASS' if ok_all else 'FAIL'}"
          f"（≥{a.min} 条、≥2 个证据类别；实测 {sorted(classes & set(CLASSES))}）")
    sys.exit(0 if ok_all else 1)


if __name__ == "__main__":
    main()
