#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""editors_profile.py — P0 编辑画像（v6 §5 P0，G14 的前置）

目的：G14 要用四位编辑的视角写四条"为何对 RT 读者重要"的陈述。凭机构名推测关注领域属于编造。
本脚本只取 OpenAlex 公开元数据，并且**先认身份、再看领域**：

  1) 用机构名解析 institution id；
  2) 在该机构的作者里按姓名匹配（宁可匹配不到，不可张冠李戴）；
  3) 拉该作者 2020 年以来的 works，统计主题；
  4) 做领域相关性检查：works 中命中 RT 相关词（aptamer/nucleic acid/delivery/cancer/...）的比例；
     比例为 0 → 判"身份或领域不匹配"，一律标 [未核实]，不得用于 G14。

背景（为什么这么写）：直接 `authors?search=<name>` 会把同名的另一位学者排在前面。
实测第一版就把 "Hongzhen Chen" 匹配成浙江大学的有机光伏学者（works 791），
若不查领域，G14 会写出"编辑关注有机光伏"这种彻底错误的陈述。

用法: python editors_profile.py [--proxy URL] [--mailto ADDR] [--out FILE]
退出码: 0 = 四人都通过身份+领域检查；3 = 有人未通过（G14 缩小范围或阻断）
"""
import argparse, collections, json, os, re, sys, time, urllib.parse, urllib.request

MAILTO_DEFAULT = "v6-plan-check@example.com"
EDITORS = [
    {"name": "Hongzhen Chen",   "inst_hint": "Hong Kong Baptist University", "surname": "chen"},
    {"name": "Raja Chinnappan", "inst_hint": "Alfaisal University",          "surname": "chinnappan"},
    {"name": "Tanveer Mir",     "inst_hint": "King Faisal Specialist Hospital", "surname": "mir"},
    {"name": "De-Wei Shang",    "inst_hint": "Guangzhou Medical University", "surname": "shang"},
]
DOMAIN_RE = re.compile(
    r"aptamer|nucleic acid|oligonucleotide|dna nanostructure|dna origami|selex|"
    r"drug delivery|nanoparticle|nanomedicine|targeted therapy|cancer|tumor|tumour|"
    r"oncology|chemotherapy|immunotherapy|biosensor|diagnos",
    re.I)


def get(url, proxy=None, timeout=60, retries=3):
    for i in range(retries):
        try:
            handlers = [urllib.request.ProxyHandler({"http": proxy, "https": proxy} if proxy else {})]
            op = urllib.request.build_opener(*handlers)
            req = urllib.request.Request(url, headers={"User-Agent": "v6-plan-check/1.0"})
            with op.open(req, timeout=timeout) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception:
            if i == retries - 1:
                raise
            time.sleep(1.5 * (i + 1))


def norm(s):
    return re.sub(r"[^a-z]", "", (s or "").lower())


def resolve_institution(hint, mailto, proxy):
    q = urllib.parse.quote(hint)
    r = get(f"https://api.openalex.org/institutions?search={q}&per-page=5&mailto={mailto}", proxy)
    best, best_score = None, 0
    for it in r.get("results", []):
        nm = it.get("display_name", "")
        score = len(set(norm(hint).split()) & set(norm(nm).split())) if False else \
            len([w for w in hint.lower().split() if w in nm.lower()])
        if score > best_score:
            best, best_score = it, score
    return best


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--proxy", default=os.environ.get("HTTPS_PROXY") or None)
    ap.add_argument("--mailto", default=MAILTO_DEFAULT)
    ap.add_argument("--out", default="editors_profile.md")
    a = ap.parse_args()

    L = ["# 编辑画像（OpenAlex 公开元数据）", "",
         "- 生成脚本: `scripts/editors_profile.py`（身份优先 + 领域校验）",
         f"- mailto 标识: `{a.mailto}`（非真人邮箱，仅用于 OpenAlex polite pool 限流识别）",
         "- **纪律**：未通过本文件核实的关注领域，不得写进 G14 的四条陈述。", ""]
    passed = 0

    for e in EDITORS:
        L.append(f"## {e['name']}")
        inst = resolve_institution(e["inst_hint"], a.mailto, a.proxy)
        if not inst:
            L += [f"- **状态**: [未核实] 机构 `{e['inst_hint']}` 未解析到 OpenAlex institution id", ""]
            print(f"[inst] {e['name']}: NOT FOUND for '{e['inst_hint']}'")
            continue
        iid = inst["id"].rsplit("/", 1)[-1]
        print(f"[inst] {e['name']}: {inst['display_name']} ({iid})")

        # 姓名检索 + 机构过滤的合取（单用机构列 200 人会翻页截断，单用姓名会张冠李戴）
        qn = urllib.parse.quote(e["name"])
        au = get(f"https://api.openalex.org/authors?search={qn}"
                 f"&filter=affiliations.institution.id:{iid}&per-page=25"
                 f"&select=id,display_name,works_count&mailto={a.mailto}", a.proxy)
        raw_c = au.get("results", [])
        exact = [x for x in raw_c if norm(x.get("display_name")) == norm(e["name"])]
        cands = exact if exact else [x for x in raw_c
                                     if e["surname"] in norm(x.get("display_name"))]
        print(f"[author] {e['name']}: institution-filtered name hits={len(raw_c)} exact={len(exact)} used={len(cands)}")
        if len(cands) != 1:
            L += [f"- 机构: {inst['display_name']} (`{iid}`)",
                  f"- **状态**: [未核实] 该机构下同姓作者 {len(cands)} 位，无法唯一认定",
                  "- 候选: " + (", ".join(f"{c['display_name']}({c['id'].rsplit('/',1)[-1]}, works={c['works_count']})"
                                          for c in cands) or "无"), ""]
            continue

        au0 = cands[0]
        aid = au0["id"].rsplit("/", 1)[-1]
        w = get(f"https://api.openalex.org/works?filter=author.id:{aid},from_publication_date:2020-01-01"
                f"&per-page=100&sort=publication_date:desc"
                f"&select=id,doi,title,publication_year,primary_location,topics&mailto={a.mailto}", a.proxy)
        works = w.get("results", [])
        n = len(works)
        dom = sum(1 for it in works if DOMAIN_RE.search((it.get("title") or "") + " " +
                 " ".join(t.get("display_name", "") for t in (it.get("topics") or []))))
        frac = (dom / n) if n else 0.0
        topics = collections.Counter()
        for it in works:
            for t in (it.get("topics") or []):
                if t.get("display_name"):
                    topics[t["display_name"]] += 1

        L += [f"- 机构: {inst['display_name']} (`{iid}`)",
              f"- OpenAlex author: `{aid}` · {au0['display_name']} · works_count={au0['works_count']}",
              f"- 2020+ works 取回: **{n}**",
              f"- 领域命中（aptamer/核酸/递送/肿瘤等）: **{dom}/{n} = {frac:.1%}**"]
        print(f"[works] {e['name']}: n={n} domain_hits={dom} frac={frac:.2f}")

        reasons = []
        if n < 5:
            reasons.append("works < 5")
        if frac < 0.30:
            reasons.append(f"领域命中率 {frac:.0%} < 30%")
        if reasons:
            L += [f"- **状态**: [未核实] " + "；".join(reasons) + " —— 不得用于 G14", ""]
            print(f"[warn] {e['name']} 未通过: {'; '.join(reasons)}")
            continue

        passed += 1
        L += ["", "Top 主题（出现次数 / 分母 = 取回 works 数）:", ""]
        for nm, c in topics.most_common(12):
            L.append(f"- {nm} — {c}/{n}")
        L += ["", "最近 10 篇:", ""]
        for it in works[:10]:
            jr = ((it.get("primary_location") or {}).get("source") or {}).get("display_name") or "—"
            L.append(f"- {it.get('publication_year')} · {jr} · {(it.get('title') or '')[:150]}")
        L.append("")

    L += ["---", "",
          f"**通过身份+领域校验: {passed}/4**",
          "G14 的规则：只有通过校验的编辑才能承载观点陈述；未通过者必须标 `[未核实]` 并从四条中移除，"
          "或改用\"栏目分工视角\"并显式写明依据不足。"]
    open(a.out, "w", encoding="utf-8").write("\n".join(L))
    print(f"[write] {a.out}  passed {passed}/4")
    sys.exit(0 if passed == 4 else 3)


if __name__ == "__main__":
    main()
