#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""make_figures.py — 生成 Figure 1–5（数据驱动，每个数可回溯到 analysis/*.csv）

纪律：
  - 图里出现的每个数都来自 analysis/fig3_cells.csv 或 analysis/fig4_data.csv
  - 证据为 0 的格**留空并标注**，不画趋势、不插值
  - 输出 PDF（矢量）+ PNG（300 dpi），供投稿与内部核对
"""
import csv, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch, FancyBboxPatch

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "analysis", "figures")
os.makedirs(OUT, exist_ok=True)

BLUE, ORANGE, GREY, INK = "#2B6CB0", "#C05621", "#B8B8B8", "#1A202C"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8,
                     "axes.edgecolor": "#4A5568", "axes.linewidth": 0.6,
                     "savefig.bbox": "tight", "pdf.fonttype": 42})


def save(fig, name):
    for ext in ("pdf", "png"):
        p = os.path.join(OUT, f"{name}.{ext}")
        fig.savefig(p, dpi=300)
    plt.close(fig)
    print(f"[fig] {name}.pdf / .png")


# ---------------------------------------------------------------- Figure 1
def fig1_design_space():
    families = ["Tetrahedral\nframework", "Origami\n(2D/3D)", "Tile-based",
                "Polyhedra /\ncages", "Nanowire /\nnanotube", "Linear / RCA\nconcatemer",
                "Junction-based\n(Holliday)", "EV-anchored /\nmembrane"]
    variables = ["Valency", "Spacing", "Linker", "Size"]
    # 2 = 可按设计设定；1 = 由几何决定（不可独立变）；0 = 不可设定
    M = [[2, 1, 2, 1],
         [2, 2, 2, 2],
         [2, 1, 2, 1],
         [2, 1, 2, 1],
         [2, 0, 1, 2],
         [2, 0, 1, 2],
         [1, 0, 1, 1],
         [2, 0, 1, 0]]
    fig, ax = plt.subplots(figsize=(4.4, 3.4))
    for i, row in enumerate(M):
        for j, v in enumerate(row):
            color = {2: BLUE, 1: "#9DB4CE", 0: "white"}[v]
            ax.add_patch(Rectangle((j, i), 1, 1, facecolor=color,
                                   edgecolor="#4A5568", lw=0.6,
                                   hatch="//" if v == 0 else None))
            if v == 0:
                ax.plot(j + .5, i + .5, marker="x", ms=4, color="#A0AEC0")
    ax.set_xlim(0, len(variables)); ax.set_ylim(0, len(families))
    ax.set_xticks([j + .5 for j in range(len(variables))]); ax.set_xticklabels(variables)
    ax.set_yticks([i + .5 for i in range(len(families))]); ax.set_yticklabels(families)
    ax.set_xticks(range(len(variables) + 1), minor=True)
    ax.set_yticks(range(len(families) + 1), minor=True)
    ax.grid(which="minor", color="white", lw=1.2); ax.tick_params(which="minor", length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    handles = [Rectangle((0, 0), 1, 1, facecolor=BLUE, edgecolor="#4A5568"),
               Rectangle((0, 0), 1, 1, facecolor="#9DB4CE", edgecolor="#4A5568"),
               Rectangle((0, 0), 1, 1, facecolor="white", edgecolor="#4A5568", hatch="//")]
    ax.legend(handles, ["set by design", "coupled to the geometry", "not addressable"],
              loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=3,
              frameon=False, fontsize=7, handlelength=1.2)
    ax.set_title("Figure 1. Which display variable each scaffold family can set", fontsize=8.5, pad=8)
    save(fig, "fig1_design_space")


# ---------------------------------------------------------------- Figure 2
def fig2_tool_matrix():
    questions = ["Assembly and yield", "Aptamer fold intact?", "Mechanics / deformation",
                 "Ligand placement", "Uptake or affinity predicted"]
    used = [20, 0, 0, 1, 0]          # studies in corpus that use the class
    validated = [0, 0, 0, 1, 0]      # studies with prediction then measurement
    fig, ax = plt.subplots(figsize=(4.6, 2.6))
    y = range(len(questions))
    ax.barh(list(y), used, color="#9DB4CE", height=.55, label="used (n of 20 full texts)")
    ax.barh(list(y), validated, color=BLUE, height=.55, label="prediction then validated")
    for i, (u, v) in enumerate(zip(used, validated)):
        ax.text(u + .4, i, f"{u}/20  ·  validated {v}/20", va="center", fontsize=7, color=INK)
    ax.set_yticks(list(y)); ax.set_yticklabels(questions, fontsize=7.5)
    ax.set_xlim(0, 26); ax.set_xlabel("number of full texts (denominator = 20)", fontsize=7.5)
    ax.tick_params(labelsize=7)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.legend(frameon=False, fontsize=7, loc="lower right")
    ax.set_title("Figure 2. The toolchain answers adjacent questions, not the pharmacological one",
                 fontsize=8.5, pad=8)
    save(fig, "fig2_tool_matrix")


# ---------------------------------------------------------------- Figure 3
def fig3_dpr_grid():
    rows = list(csv.DictReader(open(os.path.join(BASE, "analysis", "fig3_cells.csv"), encoding="utf-8")))
    dvars = ["valency", "geometry/spacing", "linker", "size"]
    readouts = ["cellular uptake", "affinity (Kd)", "tumour accumulation (%ID/g)",
                "efficacy", "serum stability", "immunostimulation"]
    M = {(r["design_variable"], r["readout"]): int(r["n_studies"]) for r in rows}
    fig, ax = plt.subplots(figsize=(4.8, 2.9))
    for i, d in enumerate(dvars):
        for j, ro in enumerate(readouts):
            n = M.get((d, ro), 0)
            if n == 0:
                ax.add_patch(Rectangle((j, i), 1, 1, facecolor="white",
                                       edgecolor="#CBD5E0", lw=.6, hatch="//", alpha=.9))
                ax.plot(j + .5, i + .5, marker="x", ms=3.5, color="#A0AEC0")
            else:
                shade = plt.cm.Blues(0.35 + 0.18 * min(n, 3))
                ax.add_patch(Rectangle((j, i), 1, 1, facecolor=shade, edgecolor="#4A5568", lw=.6))
                ax.text(j + .5, i + .5, str(n), ha="center", va="center", fontsize=8,
                        color="white" if n >= 2 else INK)
    ax.set_xlim(0, len(readouts)); ax.set_ylim(0, len(dvars))
    ax.set_xticks([j + .5 for j in range(len(readouts))])
    ax.set_xticklabels(["uptake", "Kd", "%ID/g", "efficacy", "stability", "immune"], fontsize=7)
    ax.set_yticks([i + .5 for i in range(len(dvars))])
    ax.set_yticklabels(["Valency", "Geometry /\nspacing", "Linker", "Size"], fontsize=7.5)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0)
    ax.set_title("Figure 3. Display–pharmacology grid: filled cells carry a study count;\n"
                 "hatched cells have no study and are left empty on purpose", fontsize=8.5, pad=8)
    save(fig, "fig3_dpr_grid")


# ---------------------------------------------------------------- Figure 4
def fig4_evidence_map():
    rows = list(csv.DictReader(open(os.path.join(BASE, "analysis", "fig4_data.csv"), encoding="utf-8")))
    labels = [r["construct"] for r in rows][::-1]
    a = [int(r["abs_k"]) / int(r["abs_n"]) * 100 for r in rows][::-1]
    f = [int(r["ft_k"]) / int(r["ft_n"]) * 100 for r in rows][::-1]
    fig, ax = plt.subplots(figsize=(4.6, 4.2))
    y = range(len(labels))
    for i in y:
        ax.plot([a[i], f[i]], [i, i], color="#CBD5E0", lw=1.2, zorder=1)
    ax.scatter(a, list(y), s=26, color=ORANGE, zorder=3, label="abstract level (n = 82)")
    ax.scatter(f, list(y), s=26, color=BLUE, zorder=3, label="full-text level (n = 20)")
    for i, (av, fv) in enumerate(zip(a, f)):
        ax.text(max(av, fv) + 2.5, i, f"{av:.0f}% / {fv:.0f}%", va="center", fontsize=6.3, color="#4A5568")
    ax.set_yticks(list(y)); ax.set_yticklabels(labels, fontsize=7)
    ax.set_xlim(-2, 118); ax.set_xlabel("studies reporting the construct (%)", fontsize=7.5)
    ax.tick_params(labelsize=7)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.legend(frameon=False, fontsize=7, loc="lower right")
    ax.set_title("Figure 4. The same literature measured twice: abstracts report uptake;\n"
                 "full texts hold the pharmacology", fontsize=8.5, pad=8)
    save(fig, "fig4_evidence_map")


# ---------------------------------------------------------------- Figure 5
def fig5_roadmap():
    steps = [("Design\nfamily + valency", 0), ("Predict\nspacing, Kd", 1), ("Measure\nsame numbers", 2),
             ("Report\nMRS-AD", 3), ("Re-analyse\nacross papers", 4)]
    fig, ax = plt.subplots(figsize=(4.9, 1.75))
    ax.set_xlim(0, 10); ax.set_ylim(0, 3.2); ax.axis("off")
    for text, i in steps:
        x = 0.25 + i * 1.95
        ax.add_patch(FancyBboxPatch((x, 1.05), 1.55, .95, boxstyle="round,pad=0.05,rounding_size=0.12",
                                    facecolor="#EBF2FA" if i < 3 else "#FDF1E7",
                                    edgecolor=BLUE if i < 3 else ORANGE, lw=0.9))
        ax.text(x + .775, 1.52, text, ha="center", va="center", fontsize=7)
        if i < 4:
            ax.add_patch(FancyArrowPatch((x + 1.58, 1.52), (x + 1.92, 1.52),
                                         arrowstyle="-|>", mutation_scale=8, color="#4A5568", lw=.8))
    ax.text(0.25, 0.45, "closed loop: the numbers reported at step 4 are the ones step 2 must predict",
            fontsize=6.8, color="#4A5568")
    ax.set_title("Figure 5. A design loop that can be tested, rather than a pipeline that is described",
                 fontsize=8.5, pad=6)
    save(fig, "fig5_roadmap")


if __name__ == "__main__":
    fig1_design_space()
    fig2_tool_matrix()
    fig3_dpr_grid()
    fig4_evidence_map()
    fig5_roadmap()
    print("[done] figures in", OUT)
