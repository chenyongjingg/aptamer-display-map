#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""fulltext_fetch.py — 抓 Europe PMC 开放全文 XML 并转纯文本（P3 的 L1 通道之一）

输入: refs/oa_probe.csv 中 level==L1 且 source==epmc 的行
输出: refs/fulltext/<cluster_id>.txt（纯文本，保留段落）
纪律: 只抓 OA；拿不到就记 NOT_FETCHED，**不得用摘要冒充全文**（L2 就是 L2）
"""
import argparse, csv, json, os, re, sys, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def get(url, proxy, timeout=15):
    op = urllib.request.build_opener(
        urllib.request.ProxyHandler({"http": proxy, "https": proxy} if proxy else {}))
    req = urllib.request.Request(url, headers={"User-Agent": "v6-plan-check/1.0"})
    with op.open(req, timeout=timeout) as r:
        return r.read()


def epmc_xml(doi, proxy):
    q = urllib.parse.quote(f'DOI:"{doi}"')
    j = json.loads(get(f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?query={q}"
                       f"&format=json&resultType=core&pageSize=1", proxy))
    res = j.get("resultList", {}).get("result", [])
    if not res:
        return None, "no_record"
    r = res[0]
    pmcid = r.get("pmcid")
    if pmcid:
        try:
            return get(f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/fullTextXML", proxy), pmcid
        except Exception as e:
            return None, f"xml_err:{type(e).__name__}"
    src = r.get("source")
    if src and r.get("id"):
        try:
            return get(f"https://www.ebi.ac.uk/europepmc/webservices/rest/{src}/{r['id']}/fullTextXML", proxy), f"{src}:{r['id']}"
        except Exception as e:
            return None, f"xml_err2:{type(e).__name__}"
    return None, "no_pmcid"


def xml_to_text(xml_bytes):
    root = ET.fromstring(xml_bytes)
    parts = []
    for el in root.iter():
        if el.tag in ("title", "p", "caption", "td", "th", "abstract"):
            t = "".join(el.itertext())
            t = re.sub(r"\s+", " ", t).strip()
            if len(t) > 3:
                parts.append(t)
    return "\n".join(parts)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--probe", default=os.path.join(BASE, "refs", "oa_probe.csv"))
    ap.add_argument("--outdir", default=os.path.join(BASE, "refs", "fulltext"))
    ap.add_argument("--proxy", default=os.environ.get("HTTPS_PROXY") or None)
    ap.add_argument("--only-epmc", action="store_true", default=True)
    a = ap.parse_args()

    rows = [r for r in csv.DictReader(open(a.probe, encoding="utf-8")) if r["level"] == "L1"]
    os.makedirs(a.outdir, exist_ok=True)
    ok = fail = 0
    for r in rows:
        cid, doi = r["cluster_id"], r["doi"]
        out = os.path.join(a.outdir, f"{cid}.txt")
        if os.path.exists(out) and os.path.getsize(out) > 2000:
            ok += 1
            continue
        try:
            xml, tag = epmc_xml(doi, a.proxy)
        except Exception as e:
            xml, tag = None, f"err:{type(e).__name__}"
        if xml:
            try:
                txt = xml_to_text(xml)
            except Exception as e:
                txt, tag = "", f"parse_err:{type(e).__name__}"
            if len(txt) > 2000:
                open(out, "w", encoding="utf-8").write(txt)
                ok += 1
                print(f"[ok] {cid} {doi} <- {tag} chars={len(txt)}", flush=True)
                time.sleep(0.3)
                continue
        fail += 1
        print(f"[skip] {cid} {doi} <- {tag}", flush=True)
        time.sleep(0.3)
    print(f"\n[fetched] {ok} ok / {fail} failed / {len(rows)} L1  (分母 = oa_probe 中 level==L1 的行)")
    print("注意：source==openalex 的 L1 多为出版商 PDF，本脚本不处理；它们的实际可读性需另行核验。")


if __name__ == "__main__":
    main()
