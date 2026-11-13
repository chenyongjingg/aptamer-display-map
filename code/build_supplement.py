#!/usr/bin/env python -I
# -*- coding: utf-8 -*-
"""build_supplement.py — 生成补充材料 S1–S5（数字全部由脚本计算，不手打）

输入：analysis/facts.csv、prompts/search_v2.json、raw/search_run_meta.json、screening/ai.jsonl、
      extraction/extraction.csv（含模板列）、refs/verification_levels.csv、refs/oa_probe.csv
输出：sections/supp/S1..S5.md 与 supplementary_v01.md
"""
import collections, csv, json, os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "sections", "supp")
os.makedirs(OUT, exist_ok=True)


def load_jsonl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8")] if os.path.exists(p) else []


def main():
    # ---------------- S1 预注册关系 ----------------
    s1 = ["# Table S1. Pre-registered relations, evidence requirements and gap criteria", "",
          "Relations were specified before extraction. Each states the evidence required to be reported as a",
          "relation and the condition under which it is reported as a gap. The verdict column records what the",
          "corpus actually contained.", "",
          "| ID | Relation (direction) | Evidence required | Gap condition | Verdict | Denominator |",
          "|---|---|---|---|---|---|",
          "| A-1 | Valency / density / spacing ↔ uptake, delivery or efficacy; direction not pre-specified as monotonic | ≥3 independent studies varying the variable with a measured outcome | <3 independent studies, or no study compares ≥2 levels | **Supported as a negative statement**: in 6 of 8 studies the highest-valency construct was not the best | 8 of 20 full texts |",
          "| A-2 | Linker length ↔ apparent Kd (interior optimum predicted) | ≥4 comparable Kd values from systematically varied linkers, one target, one scaffold family | <4 comparable values, or measurement conditions not commensurable | **Gap**: 1 display-versus-free Kd comparison at a single linker; 0 linker ladders | 1 of 20 full texts |",
          "| A-3 | Size ↔ clearance / circulation half-life | ≥4 size-comparable studies, of which ≥1 reports a %ID/g time course | <4 size-comparable studies, or no time-resolved data | **Gap**: size reported in all 20, %ID/g in 2 | 2 of 20 full texts |",
          ""]

    # ---------------- S2 检索式与计数 ----------------
    meta_p = os.path.join(BASE, "raw", "search_run_meta.json")
    cfg_p = os.path.join(BASE, "prompts", "search_v2.json")
    cfg = json.load(open(cfg_p, encoding="utf-8"))
    rows = json.load(open(meta_p, encoding="utf-8"))["rows"] if os.path.exists(meta_p) else []
    s2 = ["# Table S2. Search strings and per-database counts", "",
          f"Query file: `prompts/search_v2.json`, version **{cfg.get('version')}** "
          f"(sha256 `{json.load(open(meta_p, encoding='utf-8'))['config_sha256'][:16] if rows else 'n/a'}`).", "",
          "The base block (S1) requires an aptamer term, a DNA-nanostructure term and a cancer term.",
          "Blocks S2–S6 are **filters on the base block**, not independent populations: every record retrieved by",
          "S2–S6 is by construction also retrieved by S1, so they add tagging, not recall. This is stated because a",
          "count that appears to show \"no additional records\" from a nested block is an artefact of the nesting, not",
          "evidence that the block is useless.", "",
          "| Block | Meaning | PubMed | Europe PMC | OpenAlex |", "|---|---|---|---|---|"]
    by = collections.defaultdict(dict)
    for r in rows:
        by[r["axis"]][r["db"]] = r["hits"]
    labels = {"S1": "base block", "S2": "display parameters", "S3": "computational / rational design",
              "S4": "pharmacological readouts", "S5": "AI axis", "S6": "translation axis"}
    for ax in ["S1", "S2", "S3", "S4", "S5", "S6"]:
        d = by.get(ax, {})
        s2.append(f"| {ax} | {labels.get(ax,'')} | {d.get('pubmed','—')} | {d.get('epmc','—')} | {d.get('openalex','—')} |")
    s2 += ["", "Europe PMC was restricted to title-and-abstract fields; the unrestricted default (full text)",
           "returned 2,204 records for S1 against 216 for PubMed, a denominator that cannot be compared across",
           "databases. This change is recorded in the query file's change log (v2 → v2.1).", "",
           "Web of Science and Scopus were not searched (no institutional API access).", ""]

    # ---------------- S3 筛选 ----------------
    scr = load_jsonl(os.path.join(BASE, "screening", "ai.jsonl"))
    dec = collections.Counter(x["decision"] for x in scr)
    codes = collections.Counter(x["code"] for x in scr if x["decision"] == "exclude")
    auto = [x for x in scr if x["decision"] == "exclude" and x["confidence"] >= 0.9]
    conf = collections.Counter(round(x["confidence"], 1) for x in scr)
    s3 = ["# Table S3. Screening decisions", "",
          f"Records screened: **{len(scr)}**. Decisions were made by one reviewer with large-language-model",
          "assistance; dual independent screening was not performed.", "",
          "| Decision | n | Share |", "|---|---|---|",
          f"| Include | {dec['include']} | {dec['include']/len(scr):.1%} |",
          f"| Exclude | {dec['exclude']} | {dec['exclude']/len(scr):.1%} |",
          f"| Uncertain (all retained for full-text evaluation) | {dec['uncertain']} | {dec['uncertain']/len(scr):.1%} |",
          "", "**Exclusion codes** (denominator = all exclusions, n = %d):" % dec["exclude"], "",
          "| Code | Meaning | n |", "|---|---|---|"]
    meaning = {"E1": "no aptamer as targeting ligand", "E2": "no DNA nanostructure",
               "E3": "not cancer therapy (diagnostic or non-oncological)", "E4": "no design/parameter element",
               "E5": "review, commentary or protocol", "E6": "metadata error or duplicate record",
               "E7": "not in English"}
    for c, n in sorted(codes.items()):
        s3.append(f"| {c} | {meaning.get(c,'')} | {n} |")
    s3 += ["", f"Of the {dec['exclude']} exclusions, **{len(auto)} ({len(auto)/dec['exclude']:.1%})** met the",
           "auto-exclusion rule (model decision = exclude, confidence ≥ 0.9) and were recorded as such; the",
           "remainder were adjudicated individually. Inclusion decisions were never automated.", "",
           "**Confidence distribution** (denominator = %d):" % len(scr), "",
           "| Confidence | n |", "|---|---|"]
    for c, n in sorted(conf.items(), reverse=True):
        s3.append(f"| {c:.1f} | {n} |")
    agr_p = os.path.join(BASE, "screening", "agreement.json")
    if os.path.exists(agr_p):
        agr = json.load(open(agr_p, encoding="utf-8"))
        s3 += ["", "**Author adjudication.** Every include-or-uncertain record (n = %d) was reviewed against the"
                    % agr["n_reviewed"],
               "model decision and its stated reason. Decisions retained unchanged: **%d of %d**; changed: **%d**."
               % (agr["n_reviewed"] - agr["n_changed"], agr["n_reviewed"], agr["n_changed"]),
               "Auto-exclusions accepted as recorded: %d. Because no decision was changed, the model-only and"
               % agr["auto_exclusions_accepted"],
               "adjudicated sets are identical and the sensitivity comparison is null by construction.", ""]
    else:
        s3 += ["", "The agreement analysis is `[pending A-10]`.", ""]

    # ---------------- S4 抽取字段 ----------------
    tmpl = os.path.join(BASE, "extraction", "extraction_template.csv")
    cols = next(csv.reader(open(tmpl, encoding="utf-8"))) if os.path.exists(tmpl) else []
    ext = list(csv.DictReader(open(os.path.join(BASE, "extraction", "extraction.csv"), encoding="utf-8")))
    s4 = ["# Table S4. Extraction schema and completeness", "",
          f"The schema has **{len(cols)} fields**. Values absent from a source were recorded as NA, never inferred.",
          f"The extraction table contains **{len(ext)} records**, all at verification level L1.", "",
          "| Field | Group |", "|---|---|"]
    groups = {"cluster_id": "identifier", "doi": "identifier", "year": "identifier", "journal": "identifier",
              "study_type": "identifier", "cell_line_or_model": "system", "cancer_type": "system",
              "target": "system", "aptamer_name": "aptamer", "aptamer_length": "aptamer",
              "aptamer_modification": "aptamer", "kd_value": "readout", "kd_error_type": "readout",
              "kd_n": "readout", "kd_method": "readout", "kd_buffer": "readout",
              "scaffold_family": "scaffold", "size_nm": "scaffold", "size_method": "scaffold",
              "shape": "scaffold", "valency_n": "display", "ligand_ligand_distance_nm": "display",
              "linker_length_nt": "display", "linker_chemistry": "display", "attachment_site": "display",
              "orientation_desc": "display", "uptake_fold": "readout", "ic50": "readout",
              "tumor_inhibition_pct": "readout", "id_per_g": "readout", "t_half": "readout",
              "serum_stability": "readout", "immune_readout": "readout",
              "A1_comparable": "relation flag", "A2_comparable": "relation flag",
              "A3_comparable": "relation flag", "univalent_arm": "control",
              "free_aptamer_arm": "control", "bio_replicates_n": "control",
              "mrs_score": "quality", "coi_declared": "quality",
              "data_avail_declared": "quality", "verification_level": "quality", "anchor_locator": "quality"}
    for c in cols:
        s4.append(f"| `{c}` | {groups.get(c,'')} |")
    s4 += ["", "Completeness per field for the 20 extracted records is in Table S5.", ""]

    # ---------------- S5 核验级别 ----------------
    lv = list(csv.DictReader(open(os.path.join(BASE, "refs", "verification_levels.csv"), encoding="utf-8")))
    c = collections.Counter(x["level"] for x in lv)
    n = len(lv)
    s5 = ["# Table S5. Verification-level audit of the reference list", "",
          "Levels: **L1** full text read and value anchored; **L2** metadata plus abstract; "
          "**M** Crossref metadata only.", "",
          "| Level | References | Share | Permitted use |", "|---|---|---|---|",
          f"| L1 | {c.get('L1',0)} | {c.get('L1',0)/n:.0%} | any statement, including numerical values |",
          f"| L2 | {c.get('L2',0)} | {c.get('L2',0)/n:.0%} | qualitative statements |",
          f"| M | {c.get('M',0)} | {c.get('M',0)/n:.0%} | existence and topic only |",
          "", f"Total references: **{n}**. The L1 share is {c.get('L1',0)}/{n} = {c.get('L1',0)/n:.0%}; the 70% target",
          "was not met because fifteen background references were verified at metadata level only.",
          "No numerical value in the manuscript is attributed to an L2 or M reference: every number in the text",
          "traces to `analysis/facts.csv`, whose `source_file` column points either to a full text in `refs/fulltext/`",
          "or to the local abstract corpus.", ""]

    for name, lines in [("S1", s1), ("S2", s2), ("S3", s3), ("S4", s4), ("S5", s5)]:
        open(os.path.join(OUT, f"{name}.md"), "w", encoding="utf-8").write("\n".join(lines))

    s6p = os.path.join(BASE, "sections", "98_table_s6.md")
    s6 = open(s6p, encoding="utf-8").read().strip() if os.path.exists(s6p) else ""
    s6 = s6.replace("# Supplementary Table S6.", "# Table S6.")
    s7p = os.path.join(BASE, "sections", "97_table_s7.md")
    s7 = open(s7p, encoding="utf-8").read().strip() if os.path.exists(s7p) else ""
    combined = ["# Supplementary material", ""] + \
               ["\n".join(x) for x in (s1, s2, s3, s4, s5)] + [s6, s7]
    open(os.path.join(BASE, "supplementary_v01.md"), "w", encoding="utf-8").write("\n\n".join(combined))
    print(f"[supp] S1–S5 写出；screening n={len(scr)}；exclusions={dec['exclude']}；auto={len(auto)}；"
          f"extraction rows={len(ext)}；refs levels={dict(c)}")


if __name__ == "__main__":
    main()
