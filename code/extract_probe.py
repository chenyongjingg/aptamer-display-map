#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""extract_probe.py — P3 抽取探针（不是最终抽取表）

对 refs/fulltext/*.txt 做**正则指示物扫描**，回答三个问题：
  1) 这篇全文里有没有"价态/连接臂/尺寸"的可比梯度（A-1/A-2/A-3 的可比性前提）
  2) 有没有 Kd、%ID/g、t½、抑瘤率、摄取倍数这些药理学读出
  3) 报告得有多完整（MRS-AD 条目的代理）

⚠ 这是**指示物**，不是抽取值。任何进入正文的数字必须回到原文逐字核验（G3′）。
输出: extraction/probe.csv（每篇一行）+ 终端合计（分母 = 全文数）
"""
import argparse, csv, os, re, sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PATS = {
    # 设计参数
    "valency_num":     r"(\d+)\s*(?:-|\s)?(?:aptamers?|apt)\b",
    "valency_word":    r"\b(monovalent|bivalent|trivalent|tetravalent|pentavalent|hexavalent|polyvalent|multivalent)\b",
    "valency_term":    r"\bvalency\b|\bvalence\b",
    "ligand_spacing":  r"ligand\s+spacing|nanospacing|inter[- ]?ligand\s+distance|spatial\s+(?:pattern|arrangement|distribution)",
    "linker_term":     r"\blinker\b|\bspacer\b",
    "linker_len":      r"(\d+)\s*(?:-|\s)?(?:nt|bp|nucleotide)\s*(?:linker|spacer)",
    "size_nm":         r"(\d+(?:\.\d+)?)\s*(?:nm|nanomet(?:er|re)s?)",
    "shape_term":      r"\b(tetrahedr\w+|octahedr\w+|prism|tube|nanotube|origami|tile|polyhedr\w+|wireframe|nanocage|nanobox)\b",
    # 药理学读出
    "kd":              r"\bK\s?[dD]\b[^.]{0,40}?(\d+(?:\.\d+)?)\s*(nM|pM|uM|μM|fM)",
    "uptake_fold":     r"(\d+(?:\.\d+)?)\s*(?:-|\s)?fold",
    "tumor_inhib":     r"(?:tumou?r\s+inhibit\w*|inhibition\s+rate)[^.]{0,40}?(\d+(?:\.\d+)?)\s*%",
    "pk_id_g":         r"%\s?ID\s?/\s?g",
    "half_life":       r"half[- ]life|t\s?1/2|t½",
    "biodistribution": r"biodistribution|clearance",
    "serum_stab":      r"serum\s+stabilit|nuclease\s+(?:resistan|stabilit)|degradation\s+half",
    "immune":          r"\bCpG\b|immunostimul\w*|immunogenic\w*",
    # 对照/统计
    "control_arm":     r"(?:compared?\s+(?:with|to)|versus|vs\.?)\s+(?:the\s+)?(?:monovalent|single|free|unmodified|unconjugated)",
    "replicate_n":     r"\bn\s*=\s*(\d+)",
    "coi":             r"conflict[s]?\s+of\s+interest|competing\s+interests",
    "data_avail":      r"data\s+availability",
}


def scan(text):
    out = {}
    for k, p in PATS.items():
        m = re.findall(p, text, re.I)
        if k in ("valency_num", "size_nm", "kd", "uptake_fold", "tumor_inhib", "linker_len", "replicate_n"):
            out[k] = len(m)
            out[k + "_vals"] = ";".join(str(x[0] if isinstance(x, tuple) else x) for x in m[:6])
        else:
            out[k] = len(m)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=os.path.join(BASE, "refs", "fulltext"))
    ap.add_argument("--out", default=os.path.join(BASE, "extraction", "probe.csv"))
    a = ap.parse_args()

    files = sorted(f for f in os.listdir(a.dir) if f.endswith(".txt"))
    if not files:
        print("[NOT-RUN] 没有全文文件", flush=True)
        sys.exit(2)

    rows = []
    for f in files:
        t = open(os.path.join(a.dir, f), encoding="utf-8", errors="replace").read()
        r = {"cluster_id": f[:-4], "chars": len(t)}
        r.update(scan(t))
        rows.append(r)

    keys = ["cluster_id", "chars"] + [k for k in PATS if k + "_vals" not in PATS] + \
           [k + "_vals" for k in PATS if k + "_vals" in PATS]
    seen, cols = set(), []
    for k in keys:
        if k not in seen:
            seen.add(k); cols.append(k)
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    with open(a.out, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader(); w.writerows(rows)

    n = len(rows)
    print(f"[probe] 全文 {n} 篇（分母）")
    for k in ("valency_term", "valency_word", "valency_num", "ligand_spacing", "linker_term",
              "size_nm", "kd", "uptake_fold", "tumor_inhib", "pk_id_g", "half_life",
              "biodistribution", "serum_stab", "control_arm", "coi", "data_avail"):
        c = sum(1 for r in rows if r.get(k, 0) > 0)
        print(f"  {k:<16} {c}/{n} = {c/n:.0%}")
    print(f"[write] {a.out}")


if __name__ == "__main__":
    main()
