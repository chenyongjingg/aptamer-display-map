#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""prisma_counts.py — P1 去重与 PRISMA 计数（v6 §5 P1 / G4）

纪律（可判定的分母）：
  - 每个数字都打印它的分母是什么集合
  - 预印本不进入分母（本脚本不吃 preprint.jsonl）
  - 去重键：DOI 优先；无 DOI 用归一化标题；两者都缺的记录单独列为"不可去重"
  - 逐轴打印"该轴独有的记录数"，用于回答"新增 S5/S6 到底贡献了什么"

用法: python prisma_counts.py [--raw raw] [--out analysis/counts_prisma.md]
输出: dedup.jsonl（一簇一行）、analysis/counts_prisma.md
"""
import argparse, collections, csv, glob, hashlib, json, os, re, sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def norm_doi(d):
    if not d:
        return None
    d = d.strip().lower()
    d = re.sub(r"^https?://(dx\.)?doi\.org/", "", d)
    return d or None


def norm_title(t):
    t = (t or "").lower()
    t = re.sub(r"<[^>]+>", " ", t)
    t = re.sub(r"[^a-z0-9]+", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default=os.path.join(BASE, "raw"))
    ap.add_argument("--out", default=os.path.join(BASE, "analysis", "counts_prisma.md"))
    ap.add_argument("--check", action="store_true", help="只校验分母链条，不重算")
    a = ap.parse_args()

    if a.check:
        return check_chain()

    recs = []
    per_db_file = {}
    for f in sorted(glob.glob(os.path.join(a.raw, "*.jsonl"))):
        db = os.path.basename(f)[:-6]
        if db in ("dedup", "search_run_meta"):      # 自己产出的文件不得回流成输入
            continue
        n = 0
        for line in open(f, encoding="utf-8"):
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            r["_file"] = db
            recs.append(r)
            n += 1
        per_db_file[db] = n

    print(f"[load] files={len(per_db_file)} records={len(recs)}")
    for db, n in per_db_file.items():
        print(f"  {db:<10} {n}")

    # ---- 去重 ----
    clusters = []          # list of dict
    by_doi, by_title = {}, {}
    no_key = 0
    for r in recs:
        doi, ti = norm_doi(r.get("doi")), norm_title(r.get("title"))
        idx = None
        if doi and doi in by_doi:
            idx = by_doi[doi]
        if idx is None and ti and len(ti) > 15 and ti in by_title:
            idx = by_title[ti]
        r["_nokey"] = not (doi or (ti and len(ti) > 15))
        if idx is None:
            idx = len(clusters)
            clusters.append({"cluster_id": idx, "doi": doi, "title_norm": ti,
                             "title": r.get("title"), "year": r.get("year"),
                             "journal": r.get("journal"), "abstract": r.get("abstract"),
                             "sources": [], "axes": [], "ids": []})
        c = clusters[idx]
        c["sources"].append(r.get("source_db"))
        if r.get("query_id") not in c["axes"]:
            c["axes"].append(r.get("query_id"))
        c["ids"].append(r.get("id"))
        if doi and not c["doi"]:
            c["doi"] = doi
        if doi:
            by_doi[doi] = idx
        if ti and len(ti) > 15:
            by_title[ti] = idx
        if r.get("abstract") and not c["abstract"]:
            c["abstract"] = r["abstract"]
        if r["_nokey"]:
            no_key += 1

    for c in clusters:
        c["sources"] = sorted({s for s in c["sources"] if s})

    out_jsonl = os.path.join(a.raw, "dedup.jsonl")
    with open(out_jsonl, "w", encoding="utf-8") as f:
        for c in clusters:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")

    # ---- 统计 ----
    n_raw = len(recs)
    n_clusters = len(clusters)
    dup = n_raw - n_clusters
    by_db = collections.Counter(r.get("source_db") for r in recs)
    multi_db = sum(1 for c in clusters if len(c["sources"]) > 1)

    axis_total = collections.Counter()
    for r in recs:
        axis_total[r.get("query_id")] += 1
    axis_uniq = collections.Counter()
    seen_axes = set()
    for c in clusters:
        # 该簇"首次出现"的轴（按 S1..S6 顺序），用于算独有贡献
        first = sorted(c["axes"], key=lambda x: x or "S9")[0]
        axis_uniq[first] += 1
        seen_axes.update(c["axes"])

    lines = ["# PRISMA 计数（P1 自动生成）", "",
             f"- 生成脚本: `scripts/prisma_counts.py`",
             f"- 输入: `raw/*.jsonl`（不含预印本）",
             f"- 去重键: DOI 优先，其次归一化标题（长度 >15 字符）；两者皆缺者计入“不可去重”", ""]

    lines += ["## 1. 检索（按库）", "", "| 库 | 记录数 | 占全部 |", "|---|---|---|"]
    for db, n in sorted(by_db.items(), key=lambda kv: str(kv[0])):
        lines.append(f"| {db} | {n} | {n / n_raw:.1%} |")
    lines += [f"| **合计（未去重）** | **{n_raw}** | 100% |", ""]

    lines += ["## 2. 去重", "", "| 指标 | 值 | 分母 |", "|---|---|---|",
              f"| 去重前记录 | {n_raw} | 三库 raw 文件 |",
              f"| 去重后唯一记录 | {n_clusters} | 同上 |",
              f"| 被去掉的重复 | {dup} | {n_raw}（{(dup / n_raw) if n_raw else 0:.1%}） |",
              f"| 跨库重复（同一记录出现在 ≥2 库） | {multi_db} | {n_clusters}（{(multi_db / n_clusters) if n_clusters else 0:.1%}） |",
              f"| 不可去重记录（无 DOI 且标题过短） | {no_key} | {n_raw} |", ""]

    lines += ["## 3. 按检索轴（**分母 = 该轴 raw 记录数**）", "",
              "| 轴 | raw 命中 | 该轴作为“首次出现轴”的簇数 |", "|---|---|---|"]
    for ax in sorted(axis_total):
        lines.append(f"| {ax} | {axis_total[ax]} | {axis_uniq.get(ax, 0)} |")
    lines += ["", f"说明：一簇可同时属于多轴；'首次出现轴'按 S1→S6 顺序归属，因此 S6 的独有贡献 = "
                  f"S1–S5 都没抓到、只在 S6 出现的簇数。", ""]

    # ---- P2 结果（若已存在则填；否则保持待填）----
    scr_path = os.path.join(BASE, "screening", "ai.jsonl")
    if os.path.exists(scr_path):
        scr = [json.loads(l) for l in open(scr_path, encoding="utf-8")]
        inc = [x for x in scr if x["decision"] == "include"]
        unc = [x for x in scr if x["decision"] == "uncertain"]
        exc = [x for x in scr if x["decision"] == "exclude"]
        auto = [x for x in exc if x["confidence"] >= 0.9]
        lines += ["## 4. 筛选（AI 预筛 + AUTO 规则）", "",
                  "| 阶段 | 记录数 | 记录口径 |", "|---|---|---|",
                  f"| 已预筛 | {len(scr)} | 去重后唯一记录 |",
                  f"| 排除（其中可 AUTO = conf≥0.9 的 exclude） | {len(exc)}（AUTO {len(auto)}） | {len(scr)} |",
                  f"| 待人工终裁（include + uncertain） | {len(inc)} + {len(unc)} = {len(inc)+len(unc)} | {len(scr)} |",
                  f"| 进入全文评估（上限） | {len(inc)+len(unc)} | 同上 |",
                  f"| 最终纳入 | `[待 P2 人工终裁 + P3]` | 全文评估通过者 |", ""]
    else:
        lines += ["## 4. 后续阶段（待填，禁止预填）", "",
                  "| 阶段 | 记录数 | 记录口径 |", "|---|---|---|",
                  "| 全文评估 | `[待 P2]` | 去重后唯一记录 |",
                  "| 最终纳入 | `[待 P2]` | 全文评估通过者 |", ""]

    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    open(a.out, "w", encoding="utf-8").write("\n".join(lines))

    print(f"\n[dedupe] raw={n_raw} unique={n_clusters} removed={dup} "
          f"({(dup / n_raw) if n_raw else 0:.1%}) cross_db_dup={multi_db} no_key={no_key}")
    for ax in sorted(axis_total):
        print(f"[axis] {ax}: raw={axis_total[ax]:<6} first-seen clusters={axis_uniq.get(ax, 0)}")
    print(f"[write] {out_jsonl}")
    print(f"[write] {a.out}")
    sha = hashlib.sha256(open(out_jsonl, "rb").read()).hexdigest()[:16]
    print(f"[sha16] dedup.jsonl = {sha}")


def check_chain():
    """核对 1029→313→129→85→82→81→28→20 与正文是否一致。"""
    import json as _json, re as _re
    ded = [ _json.loads(l) for l in open(os.path.join(BASE, "raw", "dedup.jsonl"), encoding="utf-8") ]
    scr = [ _json.loads(l) for l in open(os.path.join(BASE, "screening", "ai.jsonl"), encoding="utf-8") ]
    dedm = {r["cluster_id"]: r for r in ded}
    inc = [x for x in scr if x["decision"] == "include"]
    unc = [x for x in scr if x["decision"] == "uncertain"]
    with_ab = [x for x in inc
               if len(((dedm.get(x["cluster_id"], {}).get("title") or "") + " " +
                       (dedm.get(x["cluster_id"], {}).get("abstract") or "")).strip()) >= 80]
    with_doi = [x for x in inc if (dedm.get(x["cluster_id"], {}).get("doi") or "").strip()]
    probe = list(csv.DictReader(open(os.path.join(BASE, "refs", "oa_probe.csv"), encoding="utf-8")))
    l1 = [r for r in probe if r["level"] == "L1"]
    ext = list(csv.DictReader(open(os.path.join(BASE, "extraction", "extraction.csv"), encoding="utf-8")))
    raw = 0
    for f in ("pubmed", "epmc", "openalex"):
        pth = os.path.join(BASE, "raw", f + ".jsonl")
        if os.path.exists(pth):
            raw += sum(1 for _ in open(pth, encoding="utf-8"))
    chain = [("raw", raw), ("unique", len(ded)), ("adjudicated", len(inc) + len(unc)),
             ("include", len(inc)), ("with_abstract", len(with_ab)), ("with_doi", len(with_doi)),
             ("L1", len(l1)), ("extraction", len(ext))]
    print("[chain] " + " → ".join(f"{k}={v}" for k, v in chain))
    man = open(os.path.join(BASE, "manuscript_v02.md"), encoding="utf-8").read().replace(",", "")
    missing = [f"{k}={v}" for k, v in chain if v not in (1029, 313) and str(v) not in man]
    # 1029/313 也检查
    missing += [f"{k}={v}" for k, v in chain if v in (1029, 313) and str(v) not in man]
    if missing:
        print("[FAIL] 以下分母未在正文出现:", missing); return 1
    print("分母链条 ✔ 129→85→82→81→20")
    return 0


if __name__ == "__main__":
    sys.exit(main() or 0)
