"""Generate presentation-optimised figures from committed results/*.json.

Run from the repository root:
    python3 docs/presentation/make_talk_figs.py

Outputs vector PDFs to docs/presentation/figs/.
"""
import json
import os

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RES = os.path.join(ROOT, "results")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figs")
os.makedirs(OUT, exist_ok=True)

BLUE = "#101574"
GOLD = "#C07A12"
TEAL = "#1F7A6B"
GRAY = "#6F7890"
LIGHT = "#C9CFDD"

plt.rcParams.update({
    "font.family": "serif",
    "mathtext.fontset": "stix",
    "font.size": 13,
    "axes.titlesize": 13,
    "axes.labelsize": 13,
    "xtick.labelsize": 12,
    "ytick.labelsize": 12,
    "legend.fontsize": 12,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "grid.linewidth": 0.6,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.dpi": 200,
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.03,
})


def load(name):
    with open(os.path.join(RES, name)) as fh:
        return json.load(fh)


joint = load("results_joint.json")
scale = load("results_rulec_scale.json")
conv = load("results_converged_overlap.json")["A2_converged_counts"]
spacetime = load("results_spacetime.json")

# --- Burst distribution: BB144 p=0.03, observed vs independence null ---
pp = joint["codes"]["BB144"]["per_p"][0]
obs = np.array(pp["burst_obs"])[:10]
null = np.array(pp["burst_null_indep"])[:10]
m = np.arange(10)
fig, ax = plt.subplots(figsize=(6.2, 2.55))
w = 0.38
ax.bar(m - w / 2, obs, width=w, color=BLUE, label="observed")
ax.bar(m + w / 2, null, width=w, color=LIGHT, edgecolor=GRAY, linewidth=0.5,
       label="independence null")
ax.set_yscale("log")
ax.set_ylim(1e-5, 3)
ax.set_xlabel("number of wrong logicals $M$ per shot")
ax.set_ylabel("probability (log scale)")
ax.set_xticks(m)
ax.legend(loc="upper right", frameon=False)
ax.set_title("BB144 · $p=0.03$ · 6,000 sector-shots")
fig.savefig(os.path.join(OUT, "talk_burst.pdf"))
plt.close(fig)

# --- Decomposition: share of double-failure events from BP-unconverged shots ---
xlabels = ["BB144\n$p=.03$\n32 conv.", "BB144\n$p=.04$\n35 conv.",
           "BB144\n$p=.05$\n40 conv.", "BB72\n$p=.03$\n95 conv.",
           "BB72\n$p=.05$\n440 conv."]
keys = ["BB144_p0.03", "BB144_p0.04", "BB144_p0.05", "BB72_p0.03", "BB72_p0.05"]
shares = 100 * np.array([conv[k]["share_doubleplus_from_unconverged"] for k in keys])
dblc = [conv[k]["n_doubleplus_converged"] for k in keys]
fig, ax = plt.subplots(figsize=(6.2, 2.65))
colors = [BLUE, BLUE, BLUE, LIGHT, LIGHT]
bars = ax.bar(xlabels, shares, color=colors, width=0.62,
              edgecolor=[BLUE, BLUE, BLUE, GRAY, GRAY], linewidth=0.6)
for b, s in zip(bars, shares):
    ax.text(b.get_x() + b.get_width() / 2, s + 2.5, f"{s:.1f}%",
            ha="center", va="bottom", fontsize=11, color=BLUE, fontweight="bold")
ax.set_ylim(0, 108)
ax.tick_params(axis="x", labelsize=9.6)
ax.set_ylabel("unconverged-origin share (%)")
ax.set_title("Where double failures originate")
fig.savefig(os.path.join(OUT, "talk_decomp.pdf"))
plt.close(fig)

# --- Rule C at 10x scale: block failure and candidate-budget curve ---
fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.55),
                         gridspec_kw={"width_ratios": [1.25, 1.0]})
ps = [0.03, 0.05, 0.07]
A = [scale["per_p"][f"p={p}"]["A"]["block"] for p in ps]
B = [scale["per_p"][f"p={p}"]["B"]["block"] for p in ps]
C = [scale["per_p"][f"p={p}"]["Cjoint"]["block"] for p in ps]
axes[0].plot(ps, A, "o-", color=BLUE, lw=1.8, ms=6, label="Rule A")
axes[0].plot(ps, B, "s--", color=GRAY, lw=1.5, ms=5, label="Rule B")
axes[0].plot(ps, C, "^-", color=GOLD, lw=1.8, ms=7, label=r"Rule C$_{\mathrm{joint}}$")
axes[0].set_xlabel("physical error rate $p$")
axes[0].set_ylabel("block failure")
axes[0].set_xticks(ps)
axes[0].legend(loc="lower right", frameon=False)
axes[0].set_title("10× scale · 6,000 shots/point")
bud = scale["per_p"]["p=0.05"]["budgets_Cjoint"]
bk = ["B0_base", "B3", "B5", "B10", "B10pairs21"]
xs = [bud[k]["n_candidates"] for k in bk]
ys = [bud[k]["block"] for k in bk]
axes[1].plot(xs, ys, "o-", color=GOLD, lw=1.8, ms=6)
axes[1].set_xlabel("candidate list size")
axes[1].set_ylabel("block failure")
axes[1].set_xticks(xs)
axes[1].set_title("Monotone candidate-budget curve")
fig.tight_layout(w_pad=1.6)
fig.savefig(os.path.join(OUT, "talk_rulec.pdf"))
plt.close(fig)

# --- Calibration reliability diagram (BB144) ---
fig, ax = plt.subplots(figsize=(4.7, 3.4))
ax.plot([0, 1], [0, 1], "k--", lw=1.0, alpha=0.7, label="perfect calibration")
for idx, lab, col, mk in [(0, "$p=0.03$", BLUE, "o"),
                          (1, "$p=0.05$", GOLD, "s")]:
    bins = joint["codes"]["BB144"]["per_p"][idx]["calibration_bins_conf_acc_n"]
    conf = [b[0] for b in bins]
    acc = [b[1] for b in bins]
    n = np.array([b[2] for b in bins], dtype=float)
    size = 22 + 28 * np.sqrt(n / n.max())
    ax.scatter(conf, acc, s=size * 2.2, alpha=0.75, color=col, marker=mk,
               edgecolor="white", linewidth=0.6, label=lab)
ax.set_xlabel("mean predicted probability")
ax.set_ylabel("empirical accuracy")
ax.set_xlim(-0.02, 1.02)
ax.set_ylim(-0.02, 1.02)
ax.legend(loc="upper left", frameon=False, fontsize=11.5)
ax.set_title("BB144 reliability diagram")
fig.savefig(os.path.join(OUT, "talk_calibration.pdf"))
plt.close(fig)

# --- Space-time phenomenological proxy: block failure and BP convergence ---
fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.55))
for code, key, col, mk in [("BB144 ($R=4$)", "BB144_R4", BLUE, "o"),
                           ("BB72 ($R=6$)", "BB72_R6", GOLD, "s")]:
    rows = spacetime[key]
    pd = [r["pd"] for r in rows]
    axes[0].plot(pd, [r["block"] for r in rows], marker=mk, color=col,
                 lw=1.8, ms=6, label=code)
    axes[1].plot(pd, [r["BP_converged_frac"] for r in rows], marker=mk,
                 color=col, lw=1.8, ms=6, label=code)
for ax, ylab, title in [(axes[0], "block failure", "Block failure"),
                        (axes[1], "converged fraction", "BP convergence")]:
    ax.set_xlabel("$p_d = p_m$")
    ax.set_ylabel(ylab)
    ax.set_xticks([0.01, 0.02])
    ax.set_title(title)
axes[1].set_ylim(0.6, 1.0)
handles, labs = axes[0].get_legend_handles_labels()
fig.legend(handles, labs, loc="upper center", bbox_to_anchor=(0.5, 1.15),
           ncol=2, frameon=False, fontsize=12.5)
fig.tight_layout(w_pad=1.6)
fig.savefig(os.path.join(OUT, "talk_spacetime.pdf"))
plt.close(fig)

print("talk figures written to", OUT)
