"""Generate thesis figures from committed results/*.json (run from repo root:
python3 docs/thesis/make_figs.py). Outputs vector PDFs in docs/thesis/figs/."""
import json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RES = os.path.join(ROOT, "results")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figs")
os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({"font.family": "serif", "font.size": 10, "axes.grid": True,
                     "grid.alpha": 0.3, "figure.dpi": 200})

def load(name):
    return json.load(open(os.path.join(RES, name)))

joint = load("results_joint.json")
scale = load("results_rulec_scale.json")
conv = load("results_converged_overlap.json")["A2_converged_counts"]
spacetime = load("results_spacetime.json")

# --- Fig: block failure vs p (both codes, Rules A/B) ---
fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.0), sharey=True)
for ax, code in zip(axes, ["BB72", "BB144"]):
    pp = joint["codes"][code]["per_p"]
    ps = [x["p"] for x in pp]
    ax.plot(ps, [x["block_LER_A"] for x in pp], "o-", label="Rule A")
    ax.plot(ps, [x["block_LER_B"] for x in pp], "s--", label="Rule B")
    ax.set_xlabel("physical error rate $p$"); ax.set_title(code); ax.legend()
axes[0].set_ylabel("block failure probability")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig_block_vs_p.pdf")); plt.close(fig)

# --- Fig: burst distribution observed vs independence null (BB144, p=0.03) ---
pp = joint["codes"]["BB144"]["per_p"][0]
obs, null = np.array(pp["burst_obs"]), np.array(pp["burst_null_indep"])
m = np.arange(0, 10)
fig, ax = plt.subplots(figsize=(7.2, 3.2))
w = 0.38
ax.bar(m - w/2, obs[:10], width=w, label="observed")
ax.bar(m + w/2, null[:10], width=w, label="independence null")
ax.set_yscale("log"); ax.set_xlabel("number of wrong logicals $M$ per shot")
ax.set_ylabel("probability (log scale)"); ax.set_title("BB144 at $p=0.03$: burst distribution vs independence null")
ax.legend(); fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig_burst_null.pdf")); plt.close(fig)

# --- Fig: lift heatmap BB144 p=0.03 ---
lift = np.array(pp["lift_matrix"], dtype=float)
np.fill_diagonal(lift, np.nan)
fig, ax = plt.subplots(figsize=(4.6, 4.0))
im = ax.imshow(np.log10(lift), cmap="viridis")
ax.set_xticks(range(12)); ax.set_yticks(range(12))
ax.set_xlabel("logical $j$"); ax.set_ylabel("logical $i$")
ax.set_title("BB144 ($p=0.03$): $\\log_{10}$ lift matrix")
fig.colorbar(im, ax=ax, shrink=0.85)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig_lift_heatmap.pdf")); plt.close(fig)

# --- Fig: calibration reliability (BB144 p=0.03 and p=0.05) ---
fig, ax = plt.subplots(figsize=(4.8, 4.2))
ax.plot([0, 1], [0, 1], "k--", lw=1, label="perfect calibration")
for idx, lab in [(0, "p=0.03"), (1, "p=0.05")]:
    bins = joint["codes"]["BB144"]["per_p"][idx]["calibration_bins_conf_acc_n"]
    conf = [b[0] for b in bins]; acc = [b[1] for b in bins]; n = [b[2] for b in bins]
    ax.scatter(conf, acc, s=np.sqrt(np.array(n))/3, alpha=0.75, label=lab)
ax.set_xlabel("mean predicted probability (confidence)")
ax.set_ylabel("empirical accuracy"); ax.set_title(r"BB144 reliability diagram (marker size $\propto\sqrt{n}$)")
ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.legend()
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig_calibration.pdf")); plt.close(fig)

# --- Fig: Rule C at scale (block vs p; budget curve at p=0.05) ---
fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.0))
ps = [0.03, 0.05, 0.07]
A = [scale["per_p"][f"p={p}"]["A"]["block"] for p in ps]
C = [scale["per_p"][f"p={p}"]["Cjoint"]["block"] for p in ps]
B = [scale["per_p"][f"p={p}"]["B"]["block"] for p in ps]
axes[0].plot(ps, A, "o-", label="Rule A"); axes[0].plot(ps, B, "s--", label="Rule B")
axes[0].plot(ps, C, "^-", label="Rule C$_{\\mathrm{joint}}$")
axes[0].set_xlabel("physical error rate $p$"); axes[0].set_ylabel("block failure")
axes[0].legend(); axes[0].set_title("10$\\times$ scale, 6000 shots/point")
bud = scale["per_p"]["p=0.05"]["budgets_Cjoint"]
xs = [bud[k]["n_candidates"] for k in ["B0_base", "B3", "B5", "B10", "B10pairs21"]]
ys = [bud[k]["block"] for k in ["B0_base", "B3", "B5", "B10", "B10pairs21"]]
axes[1].plot(xs, ys, "o-"); axes[1].set_xlabel("candidate list size"); axes[1].set_ylabel("block failure")
axes[1].set_title("budget curve at $p=0.05$ (1 candidate $=$ Rule A)")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig_rulec_scale.pdf")); plt.close(fig)

# --- Fig: decomposition shares + converged doubles ---
labels = ["BB144\np=0.03", "BB144\np=0.04", "BB144\np=0.05", "BB72\np=0.03", "BB72\np=0.05"]
shares = [conv[k]["share_doubleplus_from_unconverged"] for k in
          ["BB144_p0.03", "BB144_p0.04", "BB144_p0.05", "BB72_p0.03", "BB72_p0.05"]]
dblc = [conv[k]["n_doubleplus_converged"] for k in
        ["BB144_p0.03", "BB144_p0.04", "BB144_p0.05", "BB72_p0.03", "BB72_p0.05"]]
fig, ax = plt.subplots(figsize=(7.2, 3.2))
bars = ax.bar(labels, np.array(shares) * 100)
for b, c in zip(bars, dblc):
    b.set_label(None)
ax.set_ylabel("doubles from unconverged shots (%)")
ax.set_title("Burst decomposition (labels: converged double-events) ")
for b, c in zip(bars, dblc):
    ax.annotate(str(c), (b.get_x() + b.get_width()/2, b.get_height() + 1),
                ha="center", fontsize=9)
ax.set_ylim(0, 112)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig_decomp.pdf")); plt.close(fig)

# --- Fig: space-time block failure vs error rate ---
fig, ax = plt.subplots(figsize=(5.4, 3.4))
for code, key in [("BB72 ($R=6$)", "BB72_R6"), ("BB144 ($R=4$)", "BB144_R4")]:
    rows = spacetime[key]
    ax.plot([r["pd"] for r in rows], [r["block"] for r in rows], "o-", label=code)
    ax.plot([r["pd"] for r in rows], [r["BP_converged_frac"] for r in rows], "x--", alpha=0.6)
ax.set_xlabel("data/meas. error rate $p_d=p_m$"); ax.set_ylabel("block failure (lines) / BP converged (x)")
ax.legend(); ax.set_title("Space--time phenomenology (proxy, Ch.6)")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig_spacetime.pdf")); plt.close(fig)

print("figures written to", OUT, os.listdir(OUT))
