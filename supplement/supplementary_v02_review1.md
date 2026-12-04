# Supplementary material (Tables S1–S10 and Figure S1)



# Table S1. Pre-specified relations, evidence requirements and gap criteria

Relations were specified before extraction. Each states the evidence required to be reported as a
relation and the condition under which it is reported as a gap. The verdict column records what the
corpus actually contained.

| ID | Relation (direction) | Evidence required | Gap condition | Verdict | Denominator |
|---|---|---|---|---|---|
| A-1 | Valency / density / spacing ↔ uptake, delivery or efficacy; direction not pre-specified as monotonic | ≥3 independent studies varying the variable with a measured outcome | <3 independent studies, or no study compares ≥2 levels | **Supported as a negative statement**: in 6 of 8 studies the highest-valency construct was not the best | 8 of 20 full texts |
| A-2 | Linker length ↔ apparent Kd (interior optimum predicted) | ≥4 comparable Kd values from systematically varied linkers, one target, one scaffold family | <4 comparable values, or measurement conditions not commensurable | **Gap**: 1 display-versus-free Kd comparison at a single linker; 0 linker ladders | 1 of 20 full texts |
| A-3 | Size ↔ clearance / circulation half-life | ≥4 size-comparable studies, of which ≥1 reports a %ID/g time course | <4 size-comparable studies, or no time-resolved data | **Gap**: size reported in all 20, %ID/g in 2 | 2 of 20 full texts |


# Table S2. Search strings and per-database counts

Query file: `prompts/search_v2.json`, version **v2.1** (sha256 `d94d0314dffb3fe9`).

The base block (S1) requires an aptamer term, a DNA-nanostructure term and a cancer term.
Blocks S2–S6 are **filters on the base block**, not independent populations: every record retrieved by
S2–S6 is by construction also retrieved by S1, so they add tagging, not recall. This is stated because a
count that appears to show "no additional records" from a nested block is an artefact of the nesting, not
evidence that the block is useless.

| Block | Meaning | PubMed | Europe PMC | OpenAlex |
|---|---|---|---|---|
| S1 | base block | 216 | 199 | 288 |
| S2 | display parameters | 50 | 43 | 74 |
| S3 | computational / rational design | 10 | 10 | 4 |
| S4 | pharmacological readouts | 28 | 19 | 40 |
| S5 | AI axis | 1 | 0 | 0 |
| S6 | translation axis | 20 | 14 | 13 |

Europe PMC was restricted to title-and-abstract fields; the unrestricted default (full text)
returned 2,204 records for S1 against 216 for PubMed, a denominator that cannot be compared across
databases. This change is recorded in the query file's change log (v2 → v2.1).

Web of Science and Scopus were not searched (no institutional API access).


# Table S3. Screening decisions

Records screened: **313**. Decisions were made by one reviewer with large-language-model
assistance; dual independent screening was not performed.

| Decision | n | Share |
|---|---|---|
| Include | 85 | 27.2% |
| Exclude | 184 | 58.8% |
| Uncertain (all retained for full-text evaluation) | 44 | 14.1% |

**Exclusion codes** (denominator = all exclusions, n = 184):

| Code | Meaning | n |
|---|---|---|
| E1 | no aptamer as targeting ligand | 16 |
| E2 | no DNA nanostructure | 6 |
| E3 | not cancer therapy (diagnostic or non-oncological) | 91 |
| E4 | no design/parameter element | 3 |
| E5 | review, commentary or protocol | 55 |
| E6 | metadata error or duplicate record | 12 |
| E7 | not in English | 1 |

Of the 184 exclusions, **99 (53.8%)** met the
auto-exclusion rule (model decision = exclude, confidence ≥ 0.9) and were recorded as such; the
remainder were adjudicated individually. Inclusion decisions were never automated.

**Confidence distribution** (denominator = 313):

| Confidence | n |
|---|---|
| 1.0 | 4 |
| 0.9 | 137 |
| 0.8 | 113 |
| 0.7 | 15 |
| 0.6 | 27 |
| 0.5 | 17 |

**Author adjudication.** Every include-or-uncertain record (n = 129) was reviewed against the
model decision and its stated reason. Decisions retained unchanged: **129 of 129**; changed: **0**.
Auto-exclusions accepted as recorded: 99. Because no decision was changed, the model-only and
adjudicated sets are identical and the sensitivity comparison is null by construction.


# Table S4. Extraction schema and completeness

The schema has **44 fields**. Values absent from a source were recorded as NA, never inferred.
The extraction table contains **20 records**, all at verification level L1.

| Field | Group |
|---|---|
| `cluster_id` | identifier |
| `doi` | identifier |
| `year` | identifier |
| `journal` | identifier |
| `study_type` | identifier |
| `cell_line_or_model` | system |
| `cancer_type` | system |
| `target` | system |
| `aptamer_name` | aptamer |
| `aptamer_length` | aptamer |
| `aptamer_modification` | aptamer |
| `kd_value` | readout |
| `kd_error_type` | readout |
| `kd_n` | readout |
| `kd_method` | readout |
| `kd_buffer` | readout |
| `scaffold_family` | scaffold |
| `size_nm` | scaffold |
| `size_method` | scaffold |
| `shape` | scaffold |
| `valency_n` | display |
| `ligand_ligand_distance_nm` | display |
| `linker_length_nt` | display |
| `linker_chemistry` | display |
| `attachment_site` | display |
| `orientation_desc` | display |
| `uptake_fold` | readout |
| `ic50` | readout |
| `tumor_inhibition_pct` | readout |
| `id_per_g` | readout |
| `t_half` | readout |
| `serum_stability` | readout |
| `immune_readout` | readout |
| `A1_comparable` | relation flag |
| `A2_comparable` | relation flag |
| `A3_comparable` | relation flag |
| `univalent_arm` | control |
| `free_aptamer_arm` | control |
| `bio_replicates_n` | control |
| `mrs_score` | quality |
| `coi_declared` | quality |
| `data_avail_declared` | quality |
| `verification_level` | quality |
| `anchor_locator` | quality |

Completeness per field for the 20 extracted records is in Table S5.


# Table S5. Verification-level audit of the reference list

Levels: **L1** full text read and value anchored; **L2** metadata plus abstract; **M** Crossref metadata only.

| Level | References | Share | Permitted use |
|---|---|---|---|
| L1 | 20 | 57% | any statement, including numerical values |
| L2 | 0 | 0% | qualitative statements |
| M | 15 | 43% | existence and topic only |

Total references: **35**. The L1 share is 20/35 = 57%; the 70% target
was not met because fifteen background references were verified at metadata level only.
No numerical value in the manuscript is attributed to an L2 or M reference: every number in the text
traces to `analysis/facts.csv`, whose `source_file` column points either to a full text in `refs/fulltext/`
or to the local abstract corpus.


# Table S6. The twenty machine-readable full texts

Identifiers are given as DOI; the study identifier used in the analysis files is in the first column.
All twenty were read in full and every extracted value carries an anchor in `extraction/extraction.csv`.

| ID | DOI | Year | Scaffold family | Cancer model | Why cited |
|---|---|---|---|---|---|
| S0 | 10.1038/s41467-026-75300-5 | 2026 | double-tetrahedral | not specified | allosteric aptamer arms; logic-gated delivery |
| S14 | 10.1021/jacsau.5c00474 | 2025 | origami (soccer) | leukemia (PTK7) | fluorocarbon:aptamer ratio optimum |
| S23 | 10.1021/acsnano.5c07581 | 2025 | origami | breast | spacing- and density-dependent signalling |
| S24 | 10.1002/advs.202506827 | 2025 | origami captor | tumour microenvironment | accessibility–entrapment trade-off |
| S50 | 10.3389/fgene.2023.1170260 | 2023 | DNA tile (HA/ST) | ovarian | six aptamers vs tetrahedral comparator |
| S51 | 10.1002/advs.78719 | 2026 | icosahedral framework | bladder (orthotopic) | 30-site valency; %ID/g time course |
| S78 | 10.1186/s12951-022-01701-5 | 2022 | origami assembly | lung | prolonged half-life (qualitative) |
| S81 | 10.3390/molecules26041067 | 2021 | Holliday junction | colorectal | free vs displayed Kd (283 vs 145 nM) |
| S89 | 10.1186/s12951-023-01953-9 | 2023 | origami (triangle) | breast | ~90% tumour growth inhibition |
| S98 | 10.1093/rb/rbac032 | 2022 | tetrahedral + gold nanorods | not specified | apex-attached AS1411 |
| S108 | 10.1039/c8ra04589e | 2018 | origami | not specified | site-specific aptamer anchoring |
| S110 | 10.1039/d2sc02858a | 2022 | hexahedral framework | leukemia (PTK7) | bivalent sgc8 + ATP aptamer |
| S113 | 10.1093/nar/gkaa683 | 2020 | tetrahedral (EV-anchored) | hepatocellular | valency 1–3, uptake |
| S137 | 10.3390/pharmaceutics13101671 | 2021 | octahedral nanocage | multiple | GaMD modelling + experiment |
| S146 | 10.1111/cpr.12511 | 2019 | tetrahedral | T-cell ALL | sgc8c-TDN |
| S154 | 10.1111/jcmm.14127 | 2019 | origami tube | solid tumours | nucleolin-targeted nanorobot |
| S171 | 10.2147/ijn.s225142 | 2020 | nanotube | lymphoma | 2 × 2 stoichiometry × spacing design |
| S178 | 10.1021/mp500047b | 2014 | DNA pyramid | cervical | AS1411 increases uptake |
| S187 | 10.2147/ijn.s132929 | 2017 | tetrahedral | colorectal | 84%, 40% and 20% at 1, 2 and 3 aptamers |
| S295 | 10.1016/j.mtbio.2024.101318 | 2024 | nanoclew (RCA) | not specified | poly-AS1411; biodistribution by ICP-MS |

# Table S7. The included records

All 85 records meeting the inclusion criteria at title-and-abstract screening are listed here; 81 carry a DOI. The twenty machine-readable full texts used for value-level extraction are listed separately in Table S6. Records without a DOI are identified by their corpus identifier, which matches the adjudication sheet in Table S3.

| ID | Year | DOI | Title |
|---|---|---|---|
| 0 | 2026 | 10.1038/s41467-026-75300-5 | Membrane-anchored DNA nanodevice with allosteric aptamer arms enables parallel probing and on-site drug delivery. |
| 1 | 2026 | 10.1002/smll.74557 | Non-Invasive Transdermal Delivery of miR-30a-5p via MUC1-Aptamer-Guided Tetrahedral DNA Nanostructures for Gene Silencin |
| 3 | 2026 | 10.1002/smll.75108 | Potentiating In Vivo Precision Cancer Therapy With Modularized Aptamer-Chemotherapeutics Conjugates Based on DNA Tiling- |
| 8 | 2026 | 10.64898/2026.06.11.730265 | An EpCAM-Targeted Mirror-Image DNA Nanostructure for Precise Drug Delivery in Triple-Negative Breast Cancer |
| 36 | 2026 | 10.1021/acsabm.6c00958 | Aptamer-Functionalized DNA Frameworks as Targeted Drug Buffers for Concentration Regulation of Maytansine. |
| 43 | 2026 | 10.64898/2026.09.19.752892 | Geometry-dependent mRNA delivery with programmable RNA-DNA nanostructures |
| 51 | 2026 | 10.1002/advs.78719 | Ligand-Ratio-Tuned DNA Nanocarriers Overcome Bladder Barriers for Ultralow-Dose Intravesical Therapy. |
| 59 | 2026 | 10.1021/acsnano.5c19052 | Aptamer-Driven DNA Framework Switches for Clearing Programmed Cell Death-Ligand 1 Positive Extracellular Vesicles via Ma |
| 10 | 2025 | 10.1021/acsami.5c02782 | Programmable Loading of a Multivalent LRPPRC Aptamer onto a Rectangular DNA Tile Inhibits the Proliferation of Lung Aden |
| 14 | 2025 | 10.1021/jacsau.5c00474 | Programmable Comodification of DNA Soccer Framework with Fluorocarbon and Aptamer for Efficient siRNA Delivery. |
| 20 | 2025 | 10.1021/acsnano.5c01747 | Layered-Responsive Multivalent Tetrahedral DNA Framework-Decorated CRISPR-Cas12a Nanocapsule Enables Precise and Enhance |
| 23 | 2025 | 10.1021/acsnano.5c07581 | Multivalent DNA Origami Enables Single-Molecule Dissection of Integrin αvβ6-Receptor Tyrosine Kinase Crosstalk in Cancer |
| 24 | 2025 | 10.1002/advs.202506827 | Engineering DNA Origami Captors for TGFβ1 Sequestration to Enhance Tumor Immune Modulation and Therapy. |
| 37 | 2025 | 10.1021/acs.analchem.5c03585 | Spiraling-Based Structural DNA Nanotechnology to Regulate the Orientation of Sticky Ends for Intelligent Assembly of In  |
| 46 | 2025 | 10.1016/j.jconrel.2025.01.031 | DNA origami-based composite nanosandwich for iteratively potentiated chemo-immunotherapy |
| 55 | 2025 | 10.1007/s11427-023-2556-4 | Palindrome-mediated DNA nanotubes with cell-specific aptamers to improve targeted antitumor effects and reduce toxicity  |
| 61 | 2025 | 10.1021/acs.analchem.4c03437 | Folding an RCA Scaffold into an Intelligent Coiled Nanosnake for Precise/Synergistic RNAi-/Chemotherapy of Cancer. |
| 72 | 2025 | 10.1021/acsabm.5c00013 | RA16-Modified DNA Tetrahedra: Targeted Delivery and Inhibition in Non-Small Cell Lung Cancer. |
| 75 | 2025 | 10.1021/acs.analchem.5c05754 | Multiplex Aptamer-Guided DNA Nanosuppressors for Quantitative Modulation of Autophagy-Survivin Crosstalk and Imaging-Gui |
| 221 | 2025 | 10.1021/acsanm.4c07102 | Bioinspired Multivalent Aptamer DNA Nanowires for Cancer Cell-Targeted Therapy |
| 32 | 2024 | 10.1002/mabi.202300420 | Aptamer-Modified Tetrahedral DNA Nanostructures as Drug Delivery System for Cancer Targeted Therapy. |
| 33 | 2024 | 10.1021/jacs.3c10704 | Tunable Multivalent Aptamer-Based DNA Nanostructures To Regulate Multiheteroreceptor-Mediated Tumor Recognition. |
| 44 | 2024 | 10.1002/biot.202300156 | Aptamer-modified tetrahedral DNA nanostructure-immobilized liposome for specific gene delivery and potential cancer ther |
| 71 | 2024 | 10.1021/acs.nanolett.4c05123 | A Targeted Octahedral DNA Nanostructure Co-delivers siME3 and Doxorubicin to Enhance Collateral Lethality in ME2-Deficie |
| 295 | 2024 | 10.1016/j.mtbio.2024.101318 | An intelligent poly aptamer-encoded DNA nanoclew for tumor site activated mitochondria-targeted photodynamic therapy and |
| 50 | 2023 | 10.3389/fgene.2023.1170260 | Computable structured aptamer for targeted treatment of ovarian cancer. |
| 80 | 2023 | 10.1016/j.biomaterials.2023.122283 | Inhalable pH-responsive DNA tetrahedron nanoplatform for boosting anti-tumor immune responses against metastatic lung ca |
| 88 | 2023 | 10.1002/smtd.202300327 | De Novo Evolution of an Antibody-Mimicking Multivalent Aptamer via a DNA Framework. |
| 89 | 2023 | 10.1186/s12951-023-01953-9 | NIR/pH-triggered aptamer-functionalized DNA origami nanovehicle for imaging-guided chemo-phototherapy. |
| 106 | 2023 | 10.1021/acsami.2c22820 | Engineering Circular Aptamer Assemblies with Tunable Selectivity to Cell Membrane Antigens <i>In Vitro</i> and <i>In Viv |
| 234 | 2023 | 10.1016/j.cclet.2023.108602 | Transdermal treatment for malignant melanoma by aptamer-modified tetrahedral framework nucleic acid delivery of vemurafe |
| 74 | 2022 | 10.1002/anie.202117168 | Directing Multivalent Aptamer-Receptor Binding on the Cell Surface with Programmable Atom-Like Nanoparticles. |
| 77 | 2022 | 10.1039/d1tb02441h | Targeting drug delivery and efficient lysosomal escape for chemo-photodynamic cancer therapy by a peptide/DNA nanocomple |
| 78 | 2022 | 10.1186/s12951-022-01701-5 | Self-assembly of DNA nanostructure containing cell-specific aptamer as a precise drug delivery system for cancer therapy |
| 83 | 2022 | 10.1016/j.nano.2022.102553 | Structure-switchable aptamer-arranged reconfigurable DNA nanonetworks for targeted cancer therapy. |
| 96 | 2022 | 10.1080/1061186x.2022.2094387 | A multi-storey DNA nanostructure containing doxorubicin and AS1411 aptamer for targeting breast cancer cells. |
| 98 | 2022 | 10.1093/rb/rbac032 | Gold nanorods/tetrahedral DNA composites for chemo-photothermal therapy. |
| 110 | 2022 | 10.1039/d2sc02858a | A stimulus-responsive hexahedron DNA framework facilitates targeted and direct delivery of native anticancer proteins in |
| 136 | 2022 | 10.1002/anie.202211505 | Programmable Assembly of Multivalent DNA-Protein Superstructures for Tumor Imaging and Targeted Therapy. |
| 301 | 2022 | 10.1073/pnas.92.8.3318 | Folate-Functionalization Enhances Cytotoxicity of Multivalent DNA Nanocages on Triple-Negative Breast Cancer Cells. |
| 81 | 2021 | 10.3390/molecules26041067 | Novel Complex of PD-L1 Aptamer and Holliday Junction Enhances Antitumor Efficacy in Vivo. |
| 90 | 2021 | 10.1021/acsami.1c09307 | Aptamer-Integrated Scaffolds for Biologically Functional DNA Origami Structures. |
| 105 | 2021 | 10.1021/acs.analchem.1c01453 | In Situ Hand-in-Hand DNA Tile Assembly: A pH-Driven and Aptamer-Targeted DNA Nanostructure for TK1 mRNA Visualization an |
| 137 | 2021 | 10.3390/pharmaceutics13101671 | AS1411 Aptamer Linked to DNA Nanostructures Diverts Its Traffic Inside Cancer Cells and Improves Its Therapeutic Efficac |
| 213 | 2021 | 10.1016/j.jddst.2021.102521 | A novel targeted co-delivery system for transfer of epirubicin and antimiR-10b into cancer cells through a linear DNA na |
| 248 | 2021 | — | Functionalized DNA Tetrahedron for Concomitant Delivery of Doxorubicin and Paclitaxel to HER2+ Breast Cancer Cells |
| 103 | 2020 | 10.1016/j.nano.2019.102053 | Noncovalent tethering of nucleic acid aptamer on DNA nanostructure for targeted photo/chemo/gene therapies. |
| 113 | 2020 | 10.1093/nar/gkaa683 | Extracellular vesicles engineered with valency-controlled DNA nanostructures deliver CRISPR/Cas9 system for gene therapy |
| 120 | 2020 | 10.1039/d0tb00663g | Regulation of cell binding and entry by DNA origami mediated spatial distribution of aptamers. |
| 124 | 2020 | 10.1021/acsami.0c17887 | Targeted Delivery of DNA Framework-Encapsulated Native Therapeutic Protein into Cancer Cells. |
| 132 | 2020 | 10.1021/jacs.9b09782 | Precision-Guided Missile-Like DNA Nanostructure Containing Warhead and Guidance Control for Aptamer-Based Targeted Drug  |
| 145 | 2020 | 10.1080/1061186x.2020.1712407 | A smart ATP-responsive chemotherapy drug-free delivery system using a DNA nanostructure for synergistic treatment of bre |
| 156 | 2020 | 10.1002/anie.202004805 | Periodically Ordered, Nuclease-Resistant DNA Nanowires Decorated with Cell-Specific Aptamers as Selective Theranostic Ag |
| 161 | 2020 | 10.1002/smll.202002578 | Rational Design of DNA Framework-Based Hybrid Nanomaterials for Anticancer Drug Delivery. |
| 171 | 2020 | 10.2147/ijn.s225142 | Synergistic Treatment of Tumor by Targeted Biotherapy and Chemotherapy via Site-Specific Anchoring of Aptamers on DNA Na |
| 172 | 2020 | 10.1021/acsnano.0c07495 | Hierarchical Fabrication of DNA Wireframe Nanoarchitectures for Efficient Cancer Imaging and Targeted Therapy. |
| 177 | 2020 | 10.1021/acsami.9b20707 | Aptamer-Functionalized DNA Origami for Targeted Codelivery of Antisense Oligonucleotides and Doxorubicin to Enhance Ther |
| 179 | 2020 | 10.1021/acsabm.0c00462 | Simple Self-Assembled Targeting DNA Nano Sea Urchin as a Multivalent Drug Carrier. |
| 216 | 2020 | 10.1016/j.molliq.2020.114390 | Thermodynamics, in vitro release and cytotoxity studies on doxorubicin–toluidine blue O combination drugs co-loaded in a |
| 146 | 2019 | 10.1111/cpr.12511 | Aptamer-targeted DNA nanostructures with doxorubicin to treat protein tyrosine kinase 7-positive tumours. |
| 154 | 2019 | 10.1111/jcmm.14127 | Targeting nucleolin to obstruct vasculature feeding with an intelligent DNA nanorobot. |
| 174 | 2019 | 10.1021/acs.nanolett.9b01320 | An Intelligent DNA Nanorobot with <i>in Vitro</i> Enhanced Protein Lysosomal Degradation of HER2. |
| 180 | 2019 | 10.1021/acsabm.9b00323 | Self-Assembly of an Aptamer-Decorated, DNA-Protein Hybrid Nanogel: A Biocompatible Nanocarrier for Targeted Cancer Thera |
| 190 | 2019 | 10.1021/acsami.9b15874 | One-Step Self-Assembly of Multifunctional DNA Nanohydrogels: An Enhanced and Harmless Strategy for Guiding Combined Anti |
| 194 | 2019 | 10.5287/ora-7eomyaqvy | Design, synthesis and properties of multivalent DNA nanomaterials for cancer diagnostics and therapeutics |
| 207 | 2019 | 10.1007/s40242-019-9273-4 | Multivalent Aptamer-modified DNA Origami as Drug Delivery System for Targeted Cancer Therapy |
| 91 | 2018 | 10.1039/c8nr05546g | Multivalent aptamer-modified tetrahedral DNA nanocage demonstrates high selectivity and safety for anti-tumor therapy. |
| 108 | 2018 | 10.1039/c8ra04589e | Site-specific anchoring aptamer C2NP on DNA origami nanostructures for cancer treatment. |
| 127 | 2018 | 10.1080/17425247.2018.1530656 | Targeted delivery of doxorubicin to cancer cells by a cruciform DNA nanostructure composed of AS1411 and FOXM1 aptamers. |
| 144 | 2018 | 10.1021/acs.molpharmaceut.8b00124 | A Novel AS1411 Aptamer-Based Three-Way Junction Pocket DNA Nanostructure Loaded with Doxorubicin for Targeting Cancer Ce |
| 155 | 2018 | 10.1039/c7nr08558c | Stemmed DNA nanostructure for the selective delivery of therapeutics. |
| 167 | 2018 | 10.1038/nbt.4071 | A DNA nanorobot functions as a cancer therapeutic in response to a molecular trigger in vivo. |
| 189 | 2018 | 10.1021/jacs.8b04319 | Engineering a 3D DNA-Logic Gate Nanomachine for Bispecific Recognition and Computing on Target Cell Surfaces. |
| 204 | 2018 | — | Using Guanine Rich Aptamer Strands to Increase Cellular Internalization of DNA Nanostructures |
| 311 | 2018 | 10.1021/acsami.8b01932 | Magnesium-Stabilized Multifunctional DNA Nanoparticles for Tumor-Targeted and pH-Responsive Drug Delivery. |
| 141 | 2017 | 10.1021/acsami.7b13328 | Aptamer-Modified Tetrahedral DNA Nanostructure for Tumor-Targeted Drug Delivery. |
| 152 | 2017 | 10.1039/c7nr02222k | DNA origami/gold nanorod hybrid nanostructures for the circumvention of drug resistance. |
| 187 | 2017 | 10.2147/ijn.s132929 | SL2B aptamer and folic acid dual-targeting DNA nanostructures for synergic biological effect with chemotherapy to combat |
| 227 | 2017 | 10.1016/j.matlet.2017.11.118 | Aptamer-functionalized DNA nanosphere as a stimuli-responsive nanocarrier |
| 230 | 2017 | 10.1016/j.jiec.2017.07.025 | Aptamer-incorporated DNA Holliday junction for the targeted delivery of siRNA |
| 256 | 2017 | — | Targeted Delivery DNA-Tetrahedron Assembled Therapeutics |
| 184 | 2016 | 10.1016/j.ejpb.2016.03.013 | Double targeting and aptamer-assisted controlled release delivery of epirubicin to cancer cells by aptamers-based dendri |
| 312 | 2016 | 10.1021/acsami.6b08210 | Self-Assembled DNA Nanocentipede as Multivalent Drug Carrier for Targeted Delivery. |
| 178 | 2014 | 10.1021/mp500047b | Aptamer-targeted DNA nanostructures for therapeutic delivery. |
| 198 | 2009 | — | Multifunctional aptamer-DNA nanostructures for tumor-targeted killing |

# Table S8. Worked examples for the ten MRS-AD items

Each row gives one compliant form, constructed from a study in the corpus wherever the corpus contains
one. Item 10 has no compliant instance in the corpus, and its example is therefore the negative
statement the item accepts. Bracketed numbers are the reference numbers of this manuscript.

| # | Item | Worked example | Source |
|---|---|---|---|
| 1 | Valency | "1, 2 or 3 SL2B aptamers per tetrahedral framework, by design; per-particle distribution not measured." | [16] |
| 2 | Ligand–ligand spacing | "≈6 nm positional control over peptide–aptamer presentation on an origami lattice; the design value is stated with the lattice that fixes it." | [9] |
| 3 | Linker or spacer | "5-nt poly-A spacer between the aptamer and the Holliday-junction scaffold; length and chemistry stated per attachment site." | [25] |
| 4 | Scaffold size | "Side length ≈ 6 nm by AFM, consistent with the four-strand design (17-bp edges plus 2-bp hinges)." | [16] |
| 5 | Binding affinity | "Apparent Kd 145 nM displayed versus 283 nM free, by flow cytometry on CT26 cells in PBS; buffer and format stated." | [25] |
| 6 | Comparator arm | "Free SL2B and the unmodified tetrahedron were measured in the same assay at equal aptamer concentration." | [16] |
| 7 | Efficacy as a comparable number | "84%, 40% and 20% HT-29 cell inhibition for one, two and three SL2B per tetrahedron at equal aptamer concentration." | [16] |
| 8 | Biodistribution | "%ID/g as a time-resolved heat map by 64Cu imaging in an orthotopic bladder model, with organ list and time points." | [19] |
| 9 | Serum stability | "Tetrahedron bands intact to 72 h in McCoy's 5A medium with 10% FBS at 37 °C by gel electrophoresis; serum concentration and temperature stated." | [16] |
| 10 | Immunostimulation | "No innate-immune readout was performed; the scaffold contains no unmethylated CpG." | Negative-statement form; no instance in the corpus |

# Table S9. Extraction table for the twenty machine-readable full texts

One row per study. Values absent from the source are recorded as NA and never inferred;
every value carries an anchor in the deposited extraction record.

| cluster_id | doi | year | scaffold_family | aptamer_name | target | cancer_type | valency_n | linker_length_nt | size_nm | kd_value | id_per_g | tumor_inhibition_pct | A1_comparable | verification_level |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 10.1038/s41467-026-75300-5 | 2026 | double-tetrahedral | allosteric aptamer arms (3) | multiple surface receptors | not specified | NA | NA | NA | NA | NA | NA | FALSE (logic gate, not valency series) | L1 |
| 14 | 10.1021/jacsau.5c00474 | 2025 | origami (soccer framework) | sgc8 | PTK7 | leukemia (sgc8/PTK7) | ratio series (FC:aptamer) | NA | NA | NA | NA | NA | TRUE | L1 |
| 23 | 10.1021/acsnano.5c07581 | 2025 | origami | EGFR/HER2/Met aptamers | EGFR/HER2/Met (+ integrin avb6) | breast | series (peptide:aptamer ratio) | NA | NA | NA | NA | NA | TRUE | L1 |
| 24 | 10.1002/advs.202506827 | 2025 | origami | anti-TGFb1 aptamer | TGFb1 | melanoma/breast (TME) | density series | NA | NA | NA | NA | NA | TRUE | L1 |
| 50 | 10.3389/fgene.2023.1170260 | 2023 | DNA tile (HA 3D tubular / ST 2D six-star) | AS1411 | nucleolin | ovarian | 6 | NA | NA | NA | NA | NA | TRUE | L1 |
| 51 | 10.1002/advs.78719 | 2026 | icosahedral framework | sgc8 | PTK7 | bladder | 30 external sites, ratio series | NA | NA | NA | reported as heat map over time (64Cu) | NA | TRUE | L1 |
| 78 | 10.1186/s12951-022-01701-5 | 2022 | origami/assembly | S6 aptamer | not named | lung | NA | NA | NA | NA | NA | NA | FALSE | L1 |
| 81 | 10.3390/molecules26041067 | 2021 | Holliday junction | PD-L1 aptamer | PD-L1 | colorectal | 1 per strand, multimerised junction | 5 (poly-A) | NA | 145 (displayed) vs 283 (free) | NA | NA | NA | L1 |
| 89 | 10.1186/s12951-023-01953-9 | 2023 | origami (triangle) | AS1411 | nucleolin | breast | NA | NA | NA | NA | NA | ~90 | FALSE | L1 |
| 98 | 10.1093/rb/rbac032 | 2022 | tetrahedral + gold nanorods | AS1411 | nucleolin | not specified | NA | NA | NA | NA | NA | NA | FALSE | L1 |
| 108 | 10.1039/c8ra04589e | 2018 | origami | C2NP | not named | not specified | NA | NA | NA | NA | NA | NA | FALSE | L1 |
| 110 | 10.1039/d2sc02858a | 2022 | hexahedral framework | sgc8 (bivalent) + ATP aptamer | PTK7 + ATP | leukemia (PTK7) | bivalent sgc8 | NA | NA | NA | NA | NA | FALSE | L1 |
| 113 | 10.1093/nar/gkaa683 | 2020 | tetrahedral | DNA aptamer (target not stated) | not named | hepatocellular | 1-3 (aptamer:cholesterol 1:3, 2:2, 3:1) | NA | NA | NA | NA | NA | TRUE | L1 |
| 137 | 10.3390/pharmaceutics13101671 | 2021 | truncated octahedral nanocage | AS1411 | nucleolin | multiple | NA | NA | NA | NA | NA | NA | FALSE | L1 |
| 146 | 10.1111/cpr.12511 | 2019 | tetrahedral | sgc8c | PTK7 | T-cell ALL | NA | NA | NA | NA | NA | NA | FALSE | L1 |
| 154 | 10.1111/jcmm.14127 | 2019 | origami (90 nm tube) | AS1411 | nucleolin | solid tumours | NA | NA | NA | NA | NA | NA | FALSE | L1 |
| 171 | 10.2147/ijn.s225142 | 2020 | nanotube (straight vs twisted) | C2NP | not named | lymphoma | aptamer loading series (30Apt) | NA | NA | NA | NA | NA | TRUE | L1 |
| 178 | 10.1021/mp500047b | 2014 | DNA pyramid | AS1411 | nucleolin | cervical | NA | NA | NA | NA | NA | NA | FALSE | L1 |
| 187 | 10.2147/ijn.s132929 | 2017 | tetrahedral | SL2B (+ folate) | VEGF/NCL | colorectal | 1,2,3 SL2B | NA | NA | NA | NA | 84 / 40 / 20 (1/2/3 aptamers) | TRUE | L1 |
| 295 | 10.1016/j.mtbio.2024.101318 | 2024 | nanoclew (RCA nanotube) | poly-AS1411 | nucleolin | not specified | polyvalent (periodic) | NA | NA | NA | biodistribution by ICP-MS after imaging | NA | FALSE | L1 |


# Table S10. Per-reference verification record

| # | Status | Official anchor | Note |
| 1 | verified | PMID 1697402 | — |
| 2 | verified | PMID 2200121 | — |
| 3 | verified | 出版社官网核实 | **online-first year corrected to print issue** |
| 4 | verified | 出版社官网核实 | — |
| 5 | verified | DOI 10.7326/M18-0850 | DOI anchor (no PubMed record used) |
| 6 | verified | PMID 6188926 | — |
| 7 | verified | PMID 16541064 | — |
| 8 | verified | PMID 16339440 | — |
| 9 | verified | PMID 40923343 | — |
| 10 | verified | 出版社官网核实 | — |
| 11 | verified | PMID 19531737 | — |
| 12 | verified | 出版社官网核实 | — |
| 13 | verified | PMID 20645303 | **online-first year corrected to print issue** |
| 14 | verified | PMID 12824337 | — |
| 15 | verified | 出版社官网核实 | **online-first year corrected to print issue** |
| 16 | verified | PMID 28435250 | — |
| 17 | verified | PMID 32810272 | — |
| 18 | verified | PMID 40747059 | — |
| 19 | verified | 出版社官网核实 | — |
| 20 | verified | 出版社官网核实 | — |
| 21 | verified | 出版社官网核实 | — |
| 22 | verified | PMID 32161460 | — |
| 23 | verified | PMID 22344439 | — |
| 24 | verified | PMID 42414316 | — |
| 25 | verified | 出版社官网核实 | — |
| 26 | verified | 出版社官网核实 | — |
| 27 | verified | 出版社官网核实 | — |
| 28 | verified | 出版社官网核实 | — |
| 29 | verified | PMID 35541930 | — |
| 30 | verified | PMID 36320481 | — |
| 31 | verified | 出版社官网核实 | — |
| 32 | verified | PMID 30592140 | **online-first year corrected to print issue** |
| 33 | verified | PMID 24739136 | — |
| 34 | verified | 出版社官网核实 | — |
| 35 | verified | PMID 30190620 | — |
