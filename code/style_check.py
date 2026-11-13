#!/usr/bin/env python -I
# -*- coding: utf-8 -*-
"""style_check.py — G9 语言与术语闸（禁用短语 / 拼写一致 / 长句 / 小节首句）＋ --ai-tone 扫描

判据：
  1. 禁用短语零命中（AI 腔与销售话术）
  2. 英式/美式拼写不得混用（tumour vs tumor 等），以首次出现为准
  3. 句长 > 50 词的句子数 ≤ 3% 的句子数
  4. §5 每个小节的第一句必须含数字或 "gap"（v6 §5 的写作硬约束）

--ai-tone：只报告四类风格特征与词汇频率，不做断言
"""
import argparse, os, re, sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEC = os.path.join(BASE, "sections")

BANNED = [
    "it is important to note", "it is worth noting", "delve into", "pivotal", "crucial",
    "underscores", "sheds light", "paradigm shift", "rapidly evolving", "in the realm of",
    "plays a vital role", "plays a key role", "a testament to", "game-changer",
    "cutting-edge", "state-of-the-art", "unprecedented", "seamless", "robust framework",
    "综上所述", "重要意义",
]
SPELL = [("tumour", "tumor"), ("labelled", "labeled"), ("organisation", "organization"),
         ("characterisation", "characterization"), ("analyse", "analyze"),
         ("behaviour", "behavior"), ("modelling", "modeling"), ("favourable", "favorable")]

AI_WORDS = ["moreover", "furthermore", "notably", "crucially", "underscore",
            "landscape", "delve", "pivotal"]
APHORISMS = [
    r"that distinction is what makes",
    r"it is not whether [^.;]{5,60}; they do",
    r"the result is not portable as a number",
    r"that is the result, not a missing analysis",
    r"what survives .{0,40}is",
]
TRIADS = [r"\bnot [\w-]+,\s*not [\w-]+", r"\bthe [\w-]+, the [\w-]+, and the [\w-]+"]


def prose_only(text):
    """去掉表格行、标题行与斜体草稿注，避免把整张表当成一句话。"""
    # 草稿注已在终检中删除；不再用 DOTALL 正则（会误吞大段正文）
    out = []
    for line in text.splitlines():
        st = line.strip()
        if "draft v0.1" in st or st.startswith("*(") or st.endswith(")*"):
            continue
        if not st or st.startswith("|") or st.startswith("#"):
            continue
        out.append(st)
    return " ".join(out)


def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", prose_only(text)) if len(s.split()) > 3]


def ai_tone(text):
    out = {}
    out["em_dash_total"] = text.count("—")
    out["em_dash_pairs"] = len(re.findall("—[^—]{1,140}—", text))
    out["triads"] = sum(len(re.findall(p, text, re.I)) for p in TRIADS)
    out["aphorisms"] = sum(len(re.findall(p, text, re.I)) for p in APHORISMS)
    dense = 0
    for para in re.split(r"\n\s*\n", text):
        if len(re.findall(r"\([^)]*\d+/\d+[^)]*\)", para)) >= 3:
            dense += 1
    out["dense_paren_paras"] = dense
    out["lexical"] = {w: len(re.findall(rf"\b{w}\w*", text, re.I)) for w in AI_WORDS}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ai-tone", action="store_true")
    a = ap.parse_args()

    files = sorted(f for f in os.listdir(SEC)
                   if f.endswith(".md") and not f.startswith(("97", "98", "99")))
    text = "\n".join(open(os.path.join(SEC, f), encoding="utf-8").read() for f in files)

    if a.ai_tone:
        r = ai_tone(text)
        print("== AI-tone 特征 ==")
        for k in ("em_dash_total", "em_dash_pairs", "triads", "aphorisms", "dense_paren_paras"):
            print(f"  {k}: {r[k]}")
        print("  lexical:", {k: v for k, v in r["lexical"].items()})
        print("  超限词:", [w for w, c in r["lexical"].items() if c > 2] or "无")
        sys.exit(0)

    problems = []
    low = text.lower()
    hits = [(b, low.count(b)) for b in BANNED if b in low]
    if hits:
        problems.append("禁用短语: " + "; ".join(f"{b}×{c}" for b, c in hits))

    mixed = []
    for x, y in SPELL:
        cx = len(re.findall(rf"\b{x}\w*", text, re.I))
        cy = len(re.findall(rf"\b{y}\w*", text, re.I))
        if cx and cy:
            mixed.append(f"{x}={cx} vs {y}={cy}")
    if mixed:
        problems.append("拼写混用: " + "; ".join(mixed))

    sents = sentences(text)
    longs = [s for s in sents if len(s.split()) > 50]
    if sents and len(longs) / len(sents) > 0.03:
        problems.append(f"长句(>50词) {len(longs)}/{len(sents)} = {len(longs)/len(sents):.1%} > 3%")

    p5 = os.path.join(SEC, "05_dpr.md")
    if os.path.exists(p5):
        body = open(p5, encoding="utf-8").read()
        for m in re.finditer(r"## (5\.\d[^\n]*)\n\n(.{0,400}?)(?:\n\n|$)", body, re.S):
            head, para = m.group(1).strip(), m.group(2).strip()
            first = sentences(para)[0] if sentences(para) else ""
            if not (re.search(r"\d", first) or re.search(r"\bgap\b", first, re.I)):
                problems.append(f"{head} 首句不含数字或 gap: {first[:80]!r}")

    print(f"[style] 章节 {len(files)} 个；句子 {len(sents)} 句；长句 {len(longs)}")
    if problems:
        print("[FAIL]")
        for p in problems:
            print("  -", p)
        sys.exit(1)
    print("[PASS] 无禁用短语、无拼写混用、长句比例合规、§5 首句均含数字或 gap")


if __name__ == "__main__":
    main()
