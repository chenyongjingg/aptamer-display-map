#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""rt_snapshot.py — P0 专刊快照（v6 §5 P0 / G1 / R11）

把 RT 83095 的 Articles 页签解析成 JSON，并打印可用于断言的分母。
纪律：只认 Articles 页签里的 CardArticle 卡片；文章页侧栏的 "Research Topic" 推荐卡
是模板，出现在所有文章页上，不能用来判断归属。

用法:
    python rt_snapshot.py [--proxy http://127.0.0.1:7897] [--out _baseline] [--debug]
退出码: 0 = 通过全部断言；2 = 断言失败（不得当作"暂无文章"处理）
"""
import argparse, hashlib, json, os, re, sys, urllib.request, datetime

RT_ID = "83095"
SLUG = "aptamer-based-targeted-cancer-therapy-from-target-discovery-to-therapeutic-application"
URL = f"https://www.frontiersin.org/research-topics/{RT_ID}/{SLUG}/articles"

CARD_RE = re.compile(r'<article class="CardArticle[^"]*">(.*?)</article>', re.S)
TYPE_RE = re.compile(r'CardArticle__type">\s*([A-Za-z ]+?)\s*</p>')
DATE_RE = re.compile(r'CardArticle__date">\s*(Published|Accepted) on\s*([0-9]{1,2} [A-Za-z]{3} [0-9]{4})')
TITLE_RE = re.compile(r'<h3 class="CardArticle__title">(.*?)</h3>', re.S)
HREF_RE = re.compile(r'href="https://www\.frontiersin\.org/journals/([a-z-]+)/articles/(10\.3389/[^/"]+)/full"')
VIEWS_RE = re.compile(r'<strong>([0-9,]+)</strong>\s*views')


def fetch(url, proxy=None, timeout=90):
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36",
        "Accept-Language": "en-US,en;q=0.9",
    })
    handlers = [urllib.request.ProxyHandler({"http": proxy, "https": proxy} if proxy else {})]
    opener = urllib.request.build_opener(*handlers)
    with opener.open(req, timeout=timeout) as r:
        raw = r.read()
        return r.getcode(), raw


def strip_tags(s):
    s = re.sub(r"<[^>]+>", "", s)
    return re.sub(r"\s+", " ", s).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--proxy", default=os.environ.get("HTTP_PROXY") or None)
    ap.add_argument("--out", default="_baseline")
    ap.add_argument("--debug", action="store_true")
    a = ap.parse_args()

    code, raw = fetch(URL, a.proxy)
    html = raw.decode("utf-8", "replace")
    print(f"[fetch] HTTP={code} bytes={len(raw)} url={URL}")

    # 只在 Articles 页签区域内解析（页签区以 id="Articles" 开始）
    start = html.find('id="Articles"')
    if start < 0:
        print("[FAIL] 找不到 Articles 页签容器 —— 页面结构变了，判解析器失效")
        sys.exit(2)
    region = html[start:]
    if a.debug:
        print(f"[debug] region bytes={len(region)} cards_in_region={len(CARD_RE.findall(region))}")

    cards, dois_seen, dup = [], set(), 0
    for block in CARD_RE.findall(region):
        h = HREF_RE.search(block)
        t = TITLE_RE.search(block)
        if not (h and t):
            continue
        journal, doi = h.group(1), h.group(2)
        if doi in dois_seen:
            dup += 1
            continue
        dois_seen.add(doi)
        d = DATE_RE.search(block)
        st = TYPE_RE.search(block)
        v = VIEWS_RE.search(block)
        cards.append({
            "doi": doi,
            "journal": journal,
            "title": strip_tags(t.group(1)),
            "type": st.group(1) if st else None,
            "status": d.group(1) if d else None,
            "date": datetime.datetime.strptime(d.group(2), "%d %b %Y").strftime("%Y-%m-%d") if d else None,
            "views": int(v.group(1).replace(",", "")) if v else None,
        })

    out = {
        "rt_id": RT_ID,
        "url": URL,
        "fetched_at_utc": datetime.datetime.utcnow().isoformat(timespec="seconds") + "Z",
        "http_status": code,
        "html_bytes": len(raw),
        "html_sha256": hashlib.sha256(raw).hexdigest(),
        "n_cards": len(cards),
        "n_duplicate_cards_skipped": dup,
        "articles": cards,
    }

    print(f"[count] 卡片数={len(cards)} 去重跳过={dup} 唯一 DOI 数={len(dois_seen)}")
    print(f"[count] 按类型: " + ", ".join(
        f"{k}={sum(1 for c in cards if c['type'] == k)}" for k in sorted({c['type'] for c in cards})))
    print(f"[count] 按状态: " + ", ".join(
        f"{k}={sum(1 for c in cards if c['status'] == k)}" for k in sorted({c['status'] for c in cards})))

    os.makedirs(a.out, exist_ok=True)
    stamp = datetime.date.today().strftime("%Y%m%d")
    path = os.path.join(a.out, f"rt_snapshot_{stamp}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"[write] {path}")

    # ---- 断言（任一失败即退出码 2）----
    ok = True
    if len(cards) == 0:
        print("[FAIL] 卡片数为 0：解析器失效，不能解释为'暂无文章'")
        ok = False
    if any(c["doi"] is None or c["type"] is None or c["date"] is None for c in cards):
        bad = [c["doi"] for c in cards if None in (c["type"], c["date"])]
        print(f"[FAIL] 字段缺失的卡片: {bad}")
        ok = False
    if len(cards) != len(dois_seen):
        print("[FAIL] 卡片数 != 唯一 DOI 数")
        ok = False
    print(f"[assert] n_cards={len(cards)} == n_unique_doi={len(dois_seen)} -> {len(cards) == len(dois_seen)}")
    sys.exit(0 if ok else 2)


if __name__ == "__main__":
    main()
