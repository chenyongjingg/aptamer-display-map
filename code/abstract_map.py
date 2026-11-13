#!/usr/bin/env python -I
# -*- coding: utf-8 -*-
"""abstract_map.py — 双层证据测量（L2 摘要层 + L1 全文层）+ OA 偏倚检验

为什么这么做（替代"向作者索取全文"）：
  拿不到全文时，有两种诚实的做法——
  (1) 把"报告完整性"这一测量对象定义在**摘要层**：摘要本身就是被测量的对象，
      所以从摘要抽"有没有报价态/Kd/%ID"是完全可核验的，不需要全文；
  (2) 检验 OA 子集（有全文）与付费墙子集（只有摘要）在摘要层指标上是否系统性不同。
      若相近，则用 L1 子集做定量抽取不引入方向性偏倚；若不同，必须显式报告偏倚。

输出: analysis/abstract_map.md
"""
import argparse, csv, json, os, re, sys
from collections import Counter

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

IND = {
    "valency":     r"\bvalenc\w*|\b(?:mono|bi|tri|tetra|penta|hexa|poly|multi)valent\b|number of aptamers?|aptamer (?:copy|number)",
    "spacing":     r"ligand\s+spacing|nanospacing|spatial\s+(?:arrangement|distribution|pattern|organization)|inter[- ]?ligand",
    "linker":      r"\blinker\b|\bspacer\b",
    "size_nm":     r"\d+(?:\.\d+)?\s*nm",
    "kd":          r"\bK\s?[dD]\b|dissociation constant",
    "uptake":      r"cellular uptake|internaliz|cell(?:ular)? (?:binding|association)",
    "fold":        r"\d+(?:\.\d+)?\s*(?:-|\s)?fold",
    "id_g":        r"%\s?ID",
    "halflife":    r"half[- ]life|\bt\s?1/2\b|pharmacokinetic|clearance",
    "biodist":     r"biodistribution|accumulat\w+ (?:in|at) (?:the )?tumou?r|tumou?r (?:accumulation|retention)",
    "serum":       r"serum\s+stabilit|nuclease\s+(?:resistan|stabilit)|degradation",
    "immune":      r"\bCpG\b|immunostimul|immunogenic|immune (?:response|activation)",
    "control_arm": r"compared?\s+(?:with|to)|versus|\bvs\.?\b",
    "computational": r"molecular dynamics|in silico|docking|machine learning|coarse[- ]grained|simulation",
}


def ztest(k1, n1, k2, n2):
    """两比例差的近似 z（不引入 scipy 依赖）；返回 (diff, z)。"""
    if not n1 or not n2:
        return None, None
    p1, p2 = k1 / n1, k2 / n2
    p = (k1 + k2) / (n1 + n2)
    se = (p * (1 - p) * (1 / n1 + 1 / n2)) ** 0.5
    return p1 - p2, (None if se == 0 else (p1 - p2) / se)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--screening", default=os.path.join(BASE, "screening", "ai.jsonl"))
    ap.add_argument("--dedup", default=os.path.join(BASE, "raw", "dedup.jsonl"))
    ap.add_argument("--probe", default=os.path.join(BASE, "refs", "oa_probe.csv"))
    ap.add_argument("--out", default=os.path.join(BASE, "analysis", "abstract_map.md"))
    a = ap.parse_args()

    scr = [json.loads(l) for l in open(a.screening, encoding="utf-8")]
    ded = {json.loads(l)["cluster_id"]: json.loads(l) for l in open(a.dedup, encoding="utf-8")}
    lvl = {r["cluster_id"]: r["level"] for r in csv.DictReader(open(a.probe, encoding="utf-8"))}

    # 三个集：A = 全部 include 且有摘要；B = L1 子集；C = L2 子集
    pool = []
    for s in scr:
        if s["decision"] != "include":
            continue
        d = ded.get(s["cluster_id"], {})
        text = f'{d.get("title","")} {d.get("abstract","")}'.strip()
        if len(text) < 80:
            continue
        pool.append({"cluster_id": s["cluster_id"], "text": text,
                     "level": lvl.get(str(s["cluster_id"]), "NA")})
    A = pool
    B = [x for x in pool if x["level"] == "L1"]
    C = [x for x in pool if x["level"] == "L2"]

    def rates(rows):
        return {k: sum(1 for r in rows if re.search(p, r["text"], re.I)) for k, p in IND.items()}

    rA, rB, rC = rates(A), rates(B), rates(C)
    lines = ["# 双层证据地图（摘要层 + 全文层）", "",
             "> 生成：`scripts/abstract_map.py`。**摘要层统计的对象是摘要本身**（它报了什么），",
             "> 因此不需要全文即可核验；全文层只用于抽取具体数值（L1）。", "",
             "## 1. 三个分母", "",
             "| 集 | 定义 | n |", "|---|---|---|",
             f"| A | include 且有摘要 | {len(A)} |",
             f"| B | A 中有 OA 全文（L1） | {len(B)} |",
             f"| C | A 中仅摘要（L2） | {len(C)} |", ""]

    lines += ["## 2. 指标出现率（分母分别是 |B| 与 |C|）", "",
              "| 指标 | B：L1 (n=%d) | C：L2 (n=%d) | 差 | z | 判读 |" % (len(B), len(C)),
              "|---|---|---|---|---|---|"]
    flagged = []
    for k in IND:
        kb, kc = rB[k], rC[k]
        diff, z = ztest(kb, len(B), kc, len(C))
        if diff is None or z is None:
            judge = "n/a"
        elif abs(z) >= 1.96:
            judge = "**差异显著**"
            flagged.append((k, diff, z))
        else:
            judge = "无显著差异"
        ds = "n/a" if diff is None else f"{diff:+.3f}"
        zs = "n/a" if z is None else f"{z:+.2f}"
        lines.append(f"| {k} | {kb} ({kb/len(B):.0%}) | {kc} ({kc/len(C):.0%}) | "
                     f"{ds} | {zs} | {judge} |")
    lines += ["", f"显著项：{len(flagged)}/{len(IND)}（|z| ≥ 1.96，两比例 z 检验，未做多重比较校正）"]

    lines += ["", "## 3. 全样本（A）的摘要层报告率", "",
              "| 指标 | 出现 | 占比 |", "|---|---|---|"]
    for k in IND:
        lines.append(f"| {k} | {rA[k]} | {rA[k]/len(A):.0%} |")

    if flagged:
        lines += ["", "## 4. OA 偏倚的判读", "",
                  "存在显著项，**不能**把 L1 子集当作无偏样本直接外推。处置：",
                  ""] + [f"- `{k}`：L1 {rB[k]/len(B):.0%} vs L2 {rC[k]/len(C):.0%}（z={z:+.2f}）" for k, _, z in flagged] + [
                  "", "写法：正文明确报两张表（全样本摘要层 / L1 全文层），并说明差异方向。"]
    else:
        lines += ["", "## 4. OA 偏倚的判读", "",
                  f"**未检出显著差异（0/{len(IND)}）**。在此前提下，用 L1 子集做定量抽取、",
                  "用全样本做报告完整性统计，是可辩护的两层设计。仍须在 Limitations 声明：",
                  "L1 子集是 OA 可得者，不构成随机样本；检测力受 n 限制（|B|=%d）。" % len(B)]

    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    open(a.out, "w", encoding="utf-8").write("\n".join(lines))
    print(f"[A] include+abstract = {len(A)}   [B] L1 = {len(B)}   [C] L2 = {len(C)}")
    for k in IND:
        print(f"  {k:<13} L1 {rB[k]:>2}/{len(B)} ({rB[k]/len(B):.0%})  "
              f"L2 {rC[k]:>2}/{len(C)} ({rC[k]/len(C):.0%})")
    print(f"[flagged] {len(flagged)}/{len(IND)} |z|>=1.96")
    print(f"[write] {a.out}")


if __name__ == "__main__":
    main()
