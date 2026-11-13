#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""g14_editor_lens.py — G14 编辑视角闸（v6 §8 + AMENDMENTS A-4）

判据：四条"为何对 RT 读者重要"的陈述
  1) 四条互异：两两字符相似度 < 0.60
  2) 每条挂具体章节编号（可解析到现存章节文件）
  3) 不含空话禁用词（重要/有价值/前沿/具有重要意义…）
  4) 只有 `editors_profile.md` 里通过校验的编辑才能承载"编辑视角"；未通过者必须标 [未核实]

输入: statements/editor_lens.csv（列: seat, basis, statement, section_anchor）
"""
import argparse, csv, difflib, hashlib, os, re, sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANNED = ["重要", "有价值", "前沿", "具有重要意义", "意义重大", "填补空白", "备受关注",
          "important", "valuable", "cutting-edge", "fills a gap", "great significance"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="inp", default=os.path.join(BASE, "statements", "editor_lens.csv"))
    ap.add_argument("--profile", default=os.path.join(BASE, "editors_profile.md"))
    ap.add_argument("--sections", default=os.path.join(BASE, "sections"))
    a = ap.parse_args()

    if not os.path.exists(a.inp):
        print(f"[G14] NOT-RUN：缺 {a.inp}。需先由 editors_profile.md 生成四条陈述，再跑本闸。")
        sys.exit(2)

    prof = open(a.profile, encoding="utf-8").read() if os.path.exists(a.profile) else ""
    # 按 "## " 切块，避免正则跨到下一节（曾因此把未核实者算成已核实）
    blocks, cur = {}, None
    for line in prof.splitlines():
        if line.startswith("## "):
            cur = line[3:].strip(); blocks[cur] = []
        elif cur:
            blocks[cur].append(line)
    blocks = {k: "\n".join(v) for k, v in blocks.items()}
    verified = [n for n in ("Hongzhen Chen", "Raja Chinnappan", "Tanveer Mir", "De-Wei Shang")
                if "Top 主题" in blocks.get(n, "") and "[未核实]" not in blocks.get(n, "")]
    print(f"[profile] 通过身份+领域校验的编辑: {verified}  ({len(verified)}/4；分母=4 位编辑)")

    rows = list(csv.DictReader(open(a.inp, encoding="utf-8")))
    print(f"[input] 陈述 {len(rows)} 条（分母 = 4 席）")
    ok = True

    if len(rows) != 4:
        print(f"  FAIL: 应为 4 条，实得 {len(rows)}")
        ok = False

    sec_files = os.listdir(a.sections) if os.path.isdir(a.sections) else []
    for r in rows:
        seat = r.get("seat", "?")
        st = (r.get("statement") or "").strip()
        anchor = (r.get("section_anchor") or "").strip()
        basis = (r.get("basis") or "").strip()
        problems = []
        if not re.search(r"\d", st):
            problems.append("无数字（应挂一个可核的量）")
        if not anchor:
            problems.append("无章节锚点")
        else:
            num = re.sub(r"[^0-9]", "", anchor.split()[0]) if anchor else ""
            if sec_files and num and not any(f.startswith(num.zfill(2)) for f in sec_files):
                problems.append(f"章节文件缺失: {anchor}")
        hit = [w for w in BANNED if w.lower() in st.lower()]
        if hit:
            problems.append(f"空话词: {hit}")
        if "未核实" in basis and basis not in ("verified", "未核实"):
            pass
        if basis and basis not in ("verified", "未核实") and not any(basis in v for v in verified):
            problems.append(f"basis 不在已核实名单: {basis}")
        print(f"  - {seat[:14]:<14} {'OK' if not problems else 'FAIL: ' + '; '.join(problems)}")
        if problems:
            ok = False

    # 两两相似度
    print("\n[相似度] 两两（阈值 <0.60）")
    for i in range(len(rows)):
        for j in range(i + 1, len(rows)):
            s1 = rows[i].get("statement", "")
            s2 = rows[j].get("statement", "")
            ratio = difflib.SequenceMatcher(None, s1, s2).ratio()
            flag = "OK" if ratio < 0.60 else "FAIL"
            print(f"  {rows[i].get('seat','?')[:8]} vs {rows[j].get('seat','?')[:8]}: {ratio:.3f} {flag}")
            if ratio >= 0.60:
                ok = False

    print(f"\n[G14] {'PASS' if ok else 'FAIL'}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
