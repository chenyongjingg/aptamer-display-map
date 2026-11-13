#!/usr/bin/env python -I
# -*- coding: utf-8 -*-
"""build_repo.py — 组装公开仓库内容（不含出版商摘要原文）

约束：
  - **不复制** raw/*.jsonl、dedup.jsonl（含摘要正文，再分发有版权风险）
  - screening 只保留判定字段（id/decision/code/confidence/reason/doi/year），不含摘要
  - 其余为汇总数字、抽取结果、脚本与图件

用法: python build_repo.py --out <repo_dir>
"""
import argparse, csv, json, os, shutil, subprocess, sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(text)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    R = a.out

    # ---------- data ----------
    scr = [json.loads(l) for l in open(os.path.join(BASE, "screening", "ai.jsonl"), encoding="utf-8")]
    keep = []
    for x in scr:
        keep.append({k: x.get(k) for k in
                     ("cluster_id", "decision", "code", "confidence", "reason",
                      "param_hit", "year", "doi", "title")})
    w(os.path.join(R, "data", "screening.jsonl"),
      "\n".join(json.dumps(x, ensure_ascii=False) for x in keep) + "\n")

    for src, dst in [
        (os.path.join(BASE, "screening", "A10_adjudicate.csv"), "data/adjudication.csv"),
        (os.path.join(BASE, "screening", "agreement.json"), "data/agreement.json"),
        (os.path.join(BASE, "extraction", "extraction.csv"), "data/extraction.csv"),
        (os.path.join(BASE, "analysis", "facts.csv"), "data/facts.csv"),
        (os.path.join(BASE, "claims.csv"), "data/claims.csv"),
        (os.path.join(BASE, "refs", "references.csv"), "data/references.csv"),
        (os.path.join(BASE, "analysis", "fig3_cells.csv"), "data/fig3_cells.csv"),
        (os.path.join(BASE, "analysis", "fig4_data.csv"), "data/fig4_data.csv"),
        (os.path.join(BASE, "refs", "oa_probe.csv"), "data/fulltext_availability.csv"),
        (os.path.join(BASE, "prompts", "search_v2.json"), "code/search_v2.json"),
    ]:
        if os.path.exists(src):
            os.makedirs(os.path.dirname(os.path.join(R, dst)), exist_ok=True)
            shutil.copy(src, os.path.join(R, dst))

    # ---------- code ----------
    sd = os.path.join(BASE, "scripts")
    for f in sorted(os.listdir(sd)):
        if f.endswith(".py"):
            shutil.copy(os.path.join(sd, f), os.path.join(R, "code", f))

    # ---------- figures / supplement ----------
    for sub in ("analysis/figures",):
        src = os.path.join(BASE, sub)
        dst = os.path.join(R, "figures")
        os.makedirs(dst, exist_ok=True)
        for f in sorted(os.listdir(src)):
            shutil.copy(os.path.join(src, f), os.path.join(dst, f))
    os.makedirs(os.path.join(R, "supplement"), exist_ok=True)
    for f in ("supplementary_v01.md", "supplementary_v01.docx"):
        p = os.path.join(BASE, f)
        if os.path.exists(p):
            shutil.copy(p, os.path.join(R, "supplement", f))

    # ---------- README ----------
    n_scr = len(keep)
    n_inc = sum(1 for x in keep if x["decision"] == "include")
    n_unc = sum(1 for x in keep if x["decision"] == "uncertain")
    readme = f"""# aptamer-display-map

Data, code and analysis record for the scoping review **“Display Design and Pharmacology of
Aptamer-Functionalized DNA Nanostructures for Cancer Therapy”**.

The review asks how the display of an aptamer on a DNA nanostructure — valency, spacing and
orientation, linker, size — relates to pharmacological readouts, and how completely those parameters
are reported.

## Numbers

| Stage | Count |
|---|---|
| Records retrieved (PubMed, Europe PMC, OpenAlex) | 1,029 |
| Unique records screened | {n_scr} |
| Carried into adjudication (include + uncertain) | {n_inc + n_unc} |
| Meeting the inclusion criteria | {n_inc} |
| With an abstract usable for abstract-level measurement | 82 |
| With a DOI | 81 |
| With open-access full text | 28 |
| Machine-readable full texts used for value extraction | 20 |

## What is here

```
data/      screening decisions, adjudication, extraction table, facts and claims registers,
           reference list, figure data, full-text availability
code/      16 scripts: retrieval, de-duplication, screening counts, extraction checks,
           consistency gates, figure generation, manuscript assembly
figures/   six figures, PDF (vector) and PNG (300 dpi)
supplement/ supplementary tables S1–S7 and the study-flow diagram
```

## Reproducing

```bash
python code/search_run.py --proxy http://127.0.0.1:7897      # re-retrieve from three databases
python code/prisma_counts.py --dedupe                        # de-duplicate and count
python code/prisma_counts.py --check                         # verify the denominator chain
python code/verify_refs.py                                   # citation resolution
python code/check_numbers.py                                 # every number traces to facts.csv
python code/make_figures.py                                  # regenerate figures
```

The retrieval step writes publisher metadata to `raw/` locally. **That directory is intentionally not
in this repository**: it contains abstract text, whose redistribution is governed by the publishers'
terms. Re-running the retrieval scripts regenerates it.

## Scope of the claim

Nothing in this repository is a re-analysis of the primary studies. The review reports directions
and reporting-completeness rates; it does not pool effect sizes, and `data/facts.csv` exists to keep
that distinction auditable — every numeric statement in the manuscript points to a row in that file.

## Licence

Code: MIT (`LICENSE`). Data and figures: CC BY 4.0 (`LICENSE-data`).

## Citation

See `CITATION.cff`. A versioned DOI will be minted through Zenodo on the first release; until then
cite the repository URL.
"""
    w(os.path.join(R, "README.md"), readme)

    w(os.path.join(R, "CITATION.cff"), """cff-version: 1.2.0
message: "If you use this dataset or code, please cite the review and this repository."
title: "aptamer-display-map: data and code for a scoping review of aptamer display on DNA nanostructures"
authors:
  - family-names: Xue
    given-names: Ziying
    affiliation: "People's Public Security University of China, Beijing 100038, China"
  - family-names: Chen
    given-names: Yongjin
    affiliation: "People's Public Security University of China, Beijing 100038, China"
  - family-names: Zhu
    given-names: Songze
    affiliation: "People's Public Security University of China, Beijing 100038, China"
version: 1.0.0
date-released: 2026-11-13
license: MIT
""")

    w(os.path.join(R, ".zenodo.json"), json.dumps({
        "title": "aptamer-display-map: data and code for a scoping review of aptamer display on DNA nanostructures",
        "upload_type": "dataset",
        "description": ("Screening decisions, extraction table, numeric fact register and analysis code for a "
                        "scoping review of aptamer display parameters (valency, spacing, linker, size) on DNA "
                        "nanostructures and their pharmacological readouts. Includes the figure-generation "
                        "and consistency-check scripts used in the review."),
        "creators": [
            {"name": "Xue, Ziying", "affiliation": "People's Public Security University of China"},
            {"name": "Chen, Yongjin", "affiliation": "People's Public Security University of China"},
            {"name": "Zhu, Songze", "affiliation": "People's Public Security University of China"},
        ],
        "keywords": ["aptamer", "DNA nanostructure", "ligand spacing", "valency",
                     "systematic map", "scoping review", "cancer therapy"],
        "license": "MIT",
        "access_right": "open",
    }, ensure_ascii=False, indent=2) + "\n")

    w(os.path.join(R, "LICENSE"), """MIT License

Copyright (c) 2026 Ziying Xue, Yongjin Chen, Songze Zhu

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
""")

    w(os.path.join(R, "LICENSE-data"), """CC BY 4.0

The data files in `data/`, the figures in `figures/` and the supplementary tables in `supplement/`
are licensed under the Creative Commons Attribution 4.0 International License.

You are free to share and adapt the material for any purpose, provided you give appropriate credit,
link to the licence, and indicate whether changes were made.

Full text: https://creativecommons.org/licenses/by/4.0/
""")

    w(os.path.join(R, ".gitignore"), """raw/
__pycache__/
*.pyc
.DS_Store
~$*
""")

    print(f"[repo] {R}")
    for root, _, files in os.walk(R):
        if ".git" in root:
            continue
        rel = os.path.relpath(root, R)
        if files:
            print(f"  {rel}: {len(files)} files")


if __name__ == "__main__":
    main()
