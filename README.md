# aptamer-display-map

Data, code and analysis record for the scoping review **“Display Design and Pharmacology of
Aptamer-Functionalized DNA Nanostructures for Cancer Therapy”**.

The review asks how the display of an aptamer on a DNA nanostructure — valency, spacing and
orientation, linker, size — relates to pharmacological readouts, and how completely those parameters
are reported.

## Numbers

| Stage | Count |
|---|---|
| Records retrieved (PubMed, Europe PMC, OpenAlex) | 1,029 |
| Unique records screened | 313 |
| Carried into adjudication (include + uncertain) | 129 |
| Meeting the inclusion criteria | 85 |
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
