#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""build_references.py — 把正文里的 [@KEY] 变成编号引用，并生成 References

规则（可判定）：
  1. 编号按**首次出现顺序**分配（正文顺序）
  2. 连续编号合并成区间：[3–6]
  3. 每个 [@KEY] 必须在 refs/references.csv 里；反之每条 references.csv 必须被引用（孤儿即 FAIL）
  4. 每条参考文献必须能在 Crossref 元数据里对齐（title 非空、DOI 非空、year 非空）
  5. 输出 manuscript_v02.md（含 References 节）

用法: python build_references.py [--check-only]
"""
import csv, os, re, sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEC = os.path.join(BASE, "sections")
ORDER = ["00_title", "00_abstract", "01_intro", "02_methods", "03_design_space", "04_toolchain",
         "05_dpr", "06_evidence_map", "07_mrs_ad", "08_translation", "09_outlook", "10_conclusion",
         "98_table_s6", "99_legends"]
KEY_RE = re.compile(r"\[@([A-Za-z0-9_@;\s]+)\]")


def clean(s):
    s = s.replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&")
    return re.sub(r"<[^>]+>", "", s).strip()


def fmt(r):
    au = clean(r["authors"]) or "Anonymous"
    if au and not au.endswith("."):
        au += ", et al." if len(au.split(",")) >= 6 else ""
    ti = clean(r["title"]).rstrip(".")
    jr = clean(r["journal"])
    bits = f"{au.rstrip('.')}. {ti}. {jr}"
    if r["year"]:
        bits += f". {r['year']}"
    if r["volume"]:
        bits += f";{r['volume']}"
    if r["page"]:
        bits += f":{r['page']}"
    bits += f". doi:{r['doi']}"
    return bits


def main():
    refs = list(csv.DictReader(open(os.path.join(BASE, "refs", "references.csv"), encoding="utf-8")))
    bykey = {r["key"]: r for r in refs}

    parts = {}
    for name in ORDER:
        p = os.path.join(SEC, f"{name}.md")
        if os.path.exists(p):
            parts[name] = open(p, encoding="utf-8").read()

    # 分配编号
    order, num = [], {}
    for name in ORDER:
        for m in KEY_RE.finditer(parts.get(name, "")):
            for k in [x.strip().lstrip("@") for x in m.group(1).split(";") if x.strip()]:
                if k not in num:
                    num[k] = len(order) + 1
                    order.append(k)

    problems = []
    missing = [k for k in num if k not in bykey]
    if missing:
        problems.append(f"正文引用但台账缺失: {missing}")
    orphans = [r["key"] for r in refs if r["key"] not in num]
    if orphans:
        problems.append(f"台账里有但正文未引用（孤儿）: {orphans}")
    bad = [r["key"] for r in refs if not (r["doi"] and r["year"] and r["title"] and r["title"] != "RESOLVE_FAILED")]
    if bad:
        problems.append(f"元数据不完整: {bad}")

    # 替换成 [n] 或 [n–m]
    def fmt_nums(keys):
        ns = sorted(num[k] for k in keys if k in num)
        if not ns:
            return ""
        runs, start, prev = [], ns[0], ns[0]
        for x in ns[1:]:
            if x == prev + 1:
                prev = x
                continue
            runs.append((start, prev)); start = prev = x
        runs.append((start, prev))
        return ", ".join(str(a) if a == b else f"{a}–{b}" for a, b in runs)

    for name in list(parts):
        def rep(m):
            keys = [x.strip().lstrip("@") for x in m.group(1).split(";") if x.strip()]
            return "[" + fmt_nums(keys) + "]"
        parts[name] = KEY_RE.sub(rep, parts[name])

    # 把已解析为编号的版本写进 sections_resolved/，供 docx 构建使用（sections/ 保持作者源不动）
    res_dir = os.path.join(BASE, "sections_resolved")
    os.makedirs(res_dir, exist_ok=True)
    for n_, txt in parts.items():
        open(os.path.join(res_dir, f"{n_}.md"), "w", encoding="utf-8").write(txt)

    body = "\n\n".join(parts[n].strip() for n in ORDER if n in parts)
    refblock = ["## References", ""]
    for k in order:
        r = bykey.get(k, {"authors": "", "title": "MISSING", "journal": "", "year": "", "volume": "", "page": "", "doi": ""})
        refblock.append(f"{num[k]}. {fmt(r)}")
    out = body + "\n\n" + "\n".join(refblock) + "\n"
    p = os.path.join(BASE, "manuscript_v02.md")
    open(p, "w", encoding="utf-8").write(out)

    words = len(re.findall(r"[A-Za-z][A-Za-z'-]*", body.split("## References")[0]))
    print(f"[refs] 引用 {len(order)} 条；编号 1–{len(order)}")
    print(f"[refs] 台账 {len(refs)} 条；孤儿 {len(orphans)}；缺元数据 {len(bad)}")
    print(f"[body] 词数（不含参考文献与图注）{words}")
    print(f"[write] manuscript_v02.md")
    if problems:
        print("[FAIL]")
        for x in problems:
            print("  -", x)
        sys.exit(1)
    print("[PASS] 每个标记都有条目、每条都有引用、元数据完整")


if __name__ == "__main__":
    main()
