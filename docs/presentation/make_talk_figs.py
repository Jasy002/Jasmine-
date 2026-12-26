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

# --- RQ1 combined: burst distribution + unconverged-origin share ---
pp = joint["codes"]["BB144"]["per_p"][0]
obs = np.array(pp["burst_obs"])[:10]
null = np.array(pp["burst_null_indep"])[:10]
m = np.arange(10)
keys = ["BB144_p0.03", "BB144_p0.04", "BB144_p0.05", "BB72_p0.03", "BB72_p0.05"]
shares = 100 * np.array([conv[k]["share_doubleplus_from_unconverged"] for k in keys])
colors = [BLUE, BLUE, BLUE, LIGHT, LIGHT]


fig, axes = plt.subplots(1, 2, figsize=(8.2, 2.45),
                         gridspec_kw={"width_ratios": [1.15, 1.0]})

ax = axes[0]
w = 0.38
ax.bar(m - w / 2, obs, width=w, color=BLUE, label="observed")
ax.bar(m + w / 2, null, width=w, color=LIGHT, edgecolor=GRAY, linewidth=0.5,
       label="independence null")
ax.set_yscale("log")
ax.set_ylim(1e-5, 3)
ax.set_xlabel("wrong logicals $M$ per shot")
ax.set_ylabel("probability (log scale)")
ax.set_xticks(m)
ax.legend(loc="upper right", frameon=False, fontsize=9.8)
ax.set_title("(a) BB144 · $p=0.03$", fontsize=12.5)

ax = axes[1]
xlabels2 = ["144\n.03", "144\n.04", "144\n.05", "72\n.03", "72\n.05"]
bars = ax.bar(xlabels2, shares, color=colors, width=0.64,
              edgecolor=[BLUE, BLUE, BLUE, GRAY, GRAY], linewidth=0.6)
for b, s in zip(bars, shares):
    ax.text(b.get_x() + b.get_width() / 2, s + 2.5, f"{s:.1f}%",
            ha="center", va="bottom", fontsize=9.4, color=BLUE,
            fontweight="bold")
ax.set_ylim(0, 112)
ax.tick_params(axis="x", labelsize=10.0)
ax.set_ylabel("share (%)")
ax.set_title("(b) Double-failure origin", fontsize=12.5)

fig.tight_layout(w_pad=1.4)
fig.savefig(os.path.join(OUT, "talk_rq1.pdf"))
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
fig, ax = plt.subplots(figsize=(4.0, 2.7))
ax.plot([0, 1], [0, 1], "k--", lw=1.0, alpha=0.7, label="perfect")
for idx, lab, col, mk in [(0, "$p=0.03$", BLUE, "o"),
                          (1, "$p=0.05$", GOLD, "s")]:
    bins = joint["codes"]["BB144"]["per_p"][idx]["calibration_bins_conf_acc_n"]
    conf = [b[0] for b in bins]
    acc = [b[1] for b in bins]
    n = np.array([b[2] for b in bins], dtype=float)
    size = 22 + 28 * np.sqrt(n / n.max())
    ax.scatter(conf, acc, s=size * 2.2, alpha=0.75, color=col, marker=mk,
               edgecolor="white", linewidth=0.6, label=lab)
ax.set_xlabel("mean predicted probability", fontsize=12.5)
ax.set_ylabel("empirical accuracy", fontsize=12.5)
ax.tick_params(labelsize=11.0)
ax.set_xlim(-0.02, 1.02)
ax.set_ylim(-0.02, 1.02)
ax.legend(loc="upper left", frameon=False, fontsize=10.2)
fig.tight_layout()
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
