#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""search_run.py — P1 检索（v6 §5 P1）

三个免费源：PubMed E-utilities、Europe PMC REST、OpenAlex。WoS/Scopus 需机构 key（v6 §13 A-6），
未提供时降级为三库并在 Methods 如实写"未检索 WoS/Scopus"。

纪律：
  - 每轴每库的命中数**分列打印**（R1：<20 或 >3000 触发检索式诊断）
  - 预印本不进入分母（本脚本不抓预印本）
  - 原始记录逐条留存 raw/<db>.jsonl，含 query_id，便于复算

用法: python search_run.py [--proxy URL] [--mailto ADDR] [--axes S1,S2,...] [--max N]
"""
import argparse, hashlib, json, os, sys, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"


def opener(proxy):
    h = [urllib.request.ProxyHandler({"http": proxy, "https": proxy} if proxy else {})]
    return urllib.request.build_opener(*h)


def fetch(url, op, timeout=120):
    req = urllib.request.Request(url, headers={"User-Agent": "v6-plan-check/1.0"})
    with op.open(req, timeout=timeout) as r:
        return r.read()


def pubmed(axis, op, mailto, maxn):
    q = urllib.parse.quote(axis["pubmed"])
    ids = []
    retstart = 0
    while True:
        u = f"{EUTILS}/esearch.fcgi?db=pubmed&retmode=json&retmax=500&retstart={retstart}&term={q}&tool=v6plan&email={mailto}"
        j = json.loads(fetch(u, op))
        res = j["esearchresult"]
        total = int(res["count"])
        batch = res.get("idlist", [])
        ids += batch
        retstart += len(batch)
        if not batch or retstart >= min(total, maxn):
            break
        time.sleep(0.4)
    ids = ids[:maxn]
    out = []
    for i in range(0, len(ids), 200):
        chunk = ids[i:i + 200]
        u = f"{EUTILS}/efetch.fcgi?db=pubmed&retmode=xml&id={','.join(chunk)}&tool=v6plan&email={mailto}"
        root = ET.fromstring(fetch(u, op))
        for art in root.findall(".//PubmedArticle"):
            pmid = art.findtext(".//PMID")
            title = "".join(art.find(".//ArticleTitle").itertext()) if art.find(".//ArticleTitle") is not None else ""
            abst = " ".join("".join(a.itertext()) for a in art.findall(".//AbstractText"))
            year = art.findtext(".//JournalIssue/PubDate/Year") or art.findtext(".//JournalIssue/PubDate/MedlineDate") or ""
            jour = art.findtext(".//Journal/Title") or ""
            doi = ""
            for aid in art.findall(".//ArticleId"):
                if aid.get("IdType") == "doi":
                    doi = (aid.text or "").strip()
            auths = []
            for au in art.findall(".//Author"):
                ln, fn = au.findtext("LastName"), au.findtext("ForeName")
                if ln:
                    auths.append(f"{ln} {fn or ''}".strip())
            out.append({"source_db": "pubmed", "query_id": axis["id"], "id": f"PMID:{pmid}",
                        "doi": doi.lower() or None, "title": title.strip(), "abstract": abst.strip(),
                        "year": year, "journal": jour, "authors": auths})
        time.sleep(0.4)
    return total, out


def epmc(axis, op, maxn):
    q = urllib.parse.quote(axis["epmc"])
    total, out, cursor = None, [], "*"
    while True:
        u = (f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?query={q}"
             f"&format=json&pageSize=1000&cursorMark={urllib.parse.quote(cursor)}&resultType=core")
        j = json.loads(fetch(u, op))
        total = j.get("hitCount", 0)
        res = j.get("resultList", {}).get("result", [])
        for r in res:
            out.append({"source_db": "epmc", "query_id": axis["id"],
                        "id": f"{r.get('source','')}:{r.get('id','')}",
                        "doi": (r.get("doi") or "").lower() or None,
                        "title": (r.get("title") or "").strip(),
                        "abstract": (r.get("abstractText") or "").strip(),
                        "year": str(r.get("pubYear") or ""),
                        "journal": ((r.get("journalInfo") or {}).get("journal") or {}).get("title") or r.get("bookOrReportDetails", {}).get("publisher") or "",
                        "authors": r.get("authorString") or ""})
        nc = j.get("nextCursorMark")
        if not nc or nc == cursor or len(out) >= min(total, maxn):
            break
        cursor = nc
    return total, out[:maxn]


def openalex(axis, op, mailto, maxn):
    q = urllib.parse.quote(axis["openalex"])
    out, total, page = [], None, 1
    while True:
        u = (f"https://api.openalex.org/works?filter=title_and_abstract.search:{q}"
             f"&per-page=200&page={page}&mailto={mailto}"
             f"&select=id,doi,title,publication_year,primary_location,abstract_inverted_index,authorships")
        j = json.loads(fetch(u, op))
        total = j.get("meta", {}).get("count", 0)
        for w in j.get("results", []):
            inv = w.get("abstract_inverted_index") or {}
            if inv:
                pos = {}
                for word, idxs in inv.items():
                    for i in idxs:
                        pos[i] = word
                abst = " ".join(pos[i] for i in sorted(pos))
            else:
                abst = ""
            out.append({"source_db": "openalex", "query_id": axis["id"],
                        "id": w.get("id", "").rsplit("/", 1)[-1],
                        "doi": (w.get("doi") or "").replace("https://doi.org/", "").lower() or None,
                        "title": (w.get("title") or "").strip(), "abstract": abst,
                        "year": str(w.get("publication_year") or ""),
                        "journal": ((w.get("primary_location") or {}).get("source") or {}).get("display_name") or "",
                        "authors": "; ".join(a.get("author", {}).get("display_name", "")
                                             for a in (w.get("authorships") or [])[:20])})
        if len(out) >= min(total, maxn) or not j.get("results"):
            break
        page += 1
        time.sleep(0.3)
    return total, out[:maxn]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--proxy", default=os.environ.get("HTTPS_PROXY") or None)
    ap.add_argument("--mailto", default="v6-plan-check@example.com")
    ap.add_argument("--config", default=os.path.join(BASE, "prompts", "search_v2.json"))
    ap.add_argument("--dbs", default="pubmed,epmc,openalex")
    ap.add_argument("--axes", default="all")
    ap.add_argument("--max", type=int, default=3000)
    a = ap.parse_args()

    cfg = json.load(open(a.config, encoding="utf-8"))
    want = [x.strip() for x in a.axes.split(",")] if a.axes != "all" else [x["id"] for x in cfg["axes"]]
    dbs = [x.strip() for x in a.dbs.split(",")]
    op = opener(a.proxy)
    rows = []
    os.makedirs(os.path.join(BASE, "raw"), exist_ok=True)

    for axis in cfg["axes"]:
        if axis["id"] not in want:
            continue
        for db in dbs:
            try:
                if db == "pubmed":
                    total, recs = pubmed(axis, op, a.mailto, a.max)
                elif db == "epmc":
                    total, recs = epmc(axis, op, a.max)
                elif db == "openalex":
                    total, recs = openalex(axis, op, a.mailto, a.max)
                else:
                    continue
            except Exception as e:
                print(f"[ERROR] {axis['id']}/{db}: {type(e).__name__}: {e}")
                rows.append({"axis": axis["id"], "db": db, "hits": None, "fetched": 0, "error": str(e)[:120]})
                continue
            rows.append({"axis": axis["id"], "db": db, "hits": total, "fetched": len(recs)})
            print(f"[hit] {axis['id']:<3} {db:<9} hits={total:<6} fetched={len(recs)}")
            path = os.path.join(BASE, "raw", f"{db}.jsonl")
            with open(path, "a", encoding="utf-8") as f:
                for r in recs:
                    f.write(json.dumps(r, ensure_ascii=False) + "\n")
            time.sleep(0.4)

    meta = {"config": a.config,
            "config_sha256": hashlib.sha256(open(a.config, "rb").read()).hexdigest(),
            "version": cfg.get("version"), "ran_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
            "rows": rows}
    json.dump(meta, open(os.path.join(BASE, "raw", "search_run_meta.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)

    print("\n[denominator] 每轴每库命中数（原始，未去重）")
    for r in rows:
        print(f"  {r['axis']:<3} {r['db']:<9} {r['hits'] if r['hits'] is not None else 'ERR'}")
    # R1 诊断
    for r in rows:
        if r["hits"] is not None and (r["hits"] < 20 or r["hits"] > 3000):
            print(f"[R1] {r['axis']}/{r['db']} hits={r['hits']} 越界（<20 或 >3000）→ 需检索式诊断")


if __name__ == "__main__":
    main()
