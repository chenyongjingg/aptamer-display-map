#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""oa_probe.py — P3 前置：全文可得性探测（对应 v6 §8.1 L1/L2/L3）

只探测"能不能拿到全文"，不下载。判据：
  L1 候选 = Europe PMC 有 OA 全文链接，或 OpenAlex best_oa_location 给出 pdf_url
  L2      = 有元数据/摘要但无 OA 全文（需机构登录或付费）
  无 DOI  = 单独计数，不并入 L2（分母要干净）

用法: python oa_probe.py [--in screening/ai.jsonl] [--decision include] [--proxy URL]
输出: refs/oa_probe.csv + 终端打印 L1 占比（分母 = 纳入且有 DOI 的记录）
"""
import argparse, csv, json, os, time, urllib.parse, urllib.request

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def opener(proxy):
    return urllib.request.build_opener(
        urllib.request.ProxyHandler({"http": proxy, "https": proxy} if proxy else {}))


def get_json(url, op, timeout=20, retries=1):
    last = None
    for i in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "v6-plan-check/1.0"})
            with op.open(req, timeout=timeout) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:
            last = e
            time.sleep(1.2 * (i + 1))
    raise last


def epmc_oa(doi, op):
    q = urllib.parse.quote(f'DOI:"{doi}"')
    u = (f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?query={q}"
         f"&format=json&resultType=core&pageSize=1")
    j = get_json(u, op)
    res = j.get("resultList", {}).get("result", [])
    if not res:
        return None, None, None
    r = res[0]
    ft = r.get("fullTextUrlList", {}).get("fullTextUrl", []) or []
    oa_urls = [x.get("url") for x in ft if str(x.get("availabilityCode", "")).upper() in ("OA", "F")]
    return r.get("id"), (r.get("isOpenAccess") == "Y"), oa_urls[0] if oa_urls else None


def openalex_oa(doi, op, mailto):
    q = urllib.parse.quote(f"doi:{doi}")
    u = (f"https://api.openalex.org/works?filter=doi:{q}&per-page=1&mailto={mailto}"
         f"&select=id,open_access,best_oa_location,type")
    j = get_json(u, op)
    res = j.get("results", [])
    if not res:
        return None, None, None
    w = res[0]
    bo = w.get("best_oa_location") or {}
    return w.get("id", "").rsplit("/", 1)[-1], (bo.get("pdf_url") or bo.get("landing_page_url")), w.get("type")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="inp", default=os.path.join(BASE, "screening", "ai.jsonl"))
    ap.add_argument("--decision", default="include")
    ap.add_argument("--proxy", default=os.environ.get("HTTPS_PROXY") or None)
    ap.add_argument("--mailto", default="v6-plan-check@example.com")
    ap.add_argument("--out", default=os.path.join(BASE, "refs", "oa_probe.csv"))
    a = ap.parse_args()

    recs = [json.loads(l) for l in open(a.inp, encoding="utf-8")]
    sel = [r for r in recs if r["decision"] == a.decision]
    print(f"[load] {a.inp}: total={len(recs)} decision={a.decision} -> {len(sel)}")

    op = opener(a.proxy)
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    rows, n_doi = [], 0
    for i, r in enumerate(sel, 1):
        cid, doi = r["cluster_id"], (r.get("doi") or "").strip()
        if not doi:
            rows.append({"cluster_id": cid, "doi": "", "level": "NO_DOI", "source": "",
                         "evidence": "", "epmc_id": "", "oa_url": ""})
            continue
        n_doi += 1
        lvl, src, ev, eid, url = "L2", "", "", "", ""
        try:
            eid, eoa, eurl = epmc_oa(doi, op)
            if eoa and eurl:
                lvl, src, ev, url = "L1", "epmc", "isOpenAccess=Y", eurl
        except Exception as e:
            ev = f"epmc_err:{type(e).__name__}"
        if lvl != "L1":
            try:
                oid, ourl, otype = openalex_oa(doi, op, a.mailto)
                if ourl:
                    lvl, src, ev, url = "L1", "openalex", f"best_oa:{otype}", ourl
            except Exception as e:
                ev += f"; oa_err:{type(e).__name__}"
        rows.append({"cluster_id": cid, "doi": doi, "level": lvl, "source": src,
                     "evidence": ev, "epmc_id": eid, "oa_url": url})
        if i % 10 == 0:
            print(f"  ..{i}/{len(sel)}", flush=True)
        time.sleep(0.2)

    with open(a.out, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["cluster_id", "doi", "level", "source", "evidence", "epmc_id", "oa_url"])
        w.writeheader()
        for r in rows:
            w.writerow(r)
            f.flush()

    from collections import Counter
    c = Counter(r["level"] for r in rows)
    print(f"\n[level] 分母 = {len(rows)} 条 include（其中有 DOI 的 {n_doi} 条）")
    for k in ("L1", "L2", "NO_DOI"):
        print(f"  {k}: {c.get(k,0)}  ({c.get(k,0)/len(rows):.1%})")
    if n_doi:
        l1 = c.get("L1", 0)
        print(f"[G2 前置] L1 占'有 DOI'的比例 = {l1}/{n_doi} = {l1/n_doi:.1%}（阈值 70%）")
    print(f"[write] {a.out}")


if __name__ == "__main__":
    main()
