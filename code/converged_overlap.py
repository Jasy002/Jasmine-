"""NEXT_PLAN Phase A items 2-3:
A2) Converged-only correlation table with raw counts: lift/burst stats
    separately for BP-converged shots, adaptively collecting blocks
    (2500 trials/sector, seed 20261224 continuing stream) until
    >=30 converged double-failure events or a 40-block cap. Targets:
    BB144 p=0.03/0.04/0.05 (adaptive), BB72 p=0.03/0.05 (single block,
    already count-rich). First block of each run replicates the
    decomposition_basis_holdout.py protocol exactly.
A3) Overlap predictor held-out test at p=0.05 (first block, per sector):
    predictor = same-sector logical-rep support overlap count o_ij,
    outcome = lift_ij. Fit lift ~ a + b*o on one code, predict the
    other (both directions); report held-out Pearson/Spearman r and R2.
    Gate (NEXT_PLAN): survives transfer, else dropped to weak/no-predictor.
Output: results/results_converged_overlap.json
"""
import json, os, time
import numpy as np
from scipy import stats

BASE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(BASE, "bb_joint_research.py")).read().split("def run_code")[0]
exec(src, globals())

def dual_matrix(sector, other):
    A = (sector.reps @ other.reps.T) % 2
    ATinv = gf2_inv(A.T)
    assert ATinv is not None
    return (ATinv @ other.reps) % 2

def lift_stats(F):
    pj = F.mean(axis=0)
    joint = (F.T.astype(float) @ F) / F.shape[0]
    with np.errstate(divide='ignore', invalid='ignore'):
        lift = joint / np.outer(pj, pj)
    off = ~np.eye(F.shape[1], dtype=bool)
    lo = lift[off]; lo = lo[np.isfinite(lo)]
    bursts = F.sum(axis=1)
    return {"mean_lift": float(np.mean(lo)) if len(lo) else None,
            "max_lift": float(np.max(lo)) if len(lo) else None,
            "P0": float(np.mean(bursts == 0)), "Pge2": float(np.mean(bursts >= 2)),
            "Ewrong": float(bursts.mean()),
            "Ewrong_given_failed": float(bursts[bursts > 0].mean()) if np.any(bursts > 0) else None,
            "n_failed": int(np.sum(bursts > 0)), "n_doubleplus": int(np.sum(bursts >= 2)),
            "lift_matrix": [[(None if not np.isfinite(x) else float(x)) for x in row] for row in lift],
            "per_logical": [float(x) for x in pj]}

_CODES = {}
def code_sectors(l, m):
    if (l, m) not in _CODES:
        HX, HZ = build_bb(l, m)
        secX = Sector(HZ, HX, "X"); secZ = Sector(HX, HZ, "Z")
        DX = dual_matrix(secX, secZ); DZ = dual_matrix(secZ, secX)
        _CODES[(l, m)] = (HX.shape[1], [(secX, DX), (secZ, DZ)])
    return _CODES[(l, m)]

def collect_block(l, m, p, trials_per_sector, rng):
    """One block: sector X chunks then sector Z chunks (decomposition protocol).
    Returns list [(FA, conv), (FA, conv)] aligned with [(secX,DX),(secZ,DZ)]."""
    n, sectors = code_sectors(l, m)
    out = []
    for (sector, Dmat) in sectors:
        P = sector.P; FA = []; conv_all = []; done = 0
        while done < trials_per_sector:
            F = min(500, trials_per_sector - done)
            e = (rng.random((F, n)) < p).astype(np.int64)
            syn = (e @ P.T) % 2
            hard, tot = bp_syndrome_batch(P, syn, p, iters=30)
            conv = np.all((hard @ P.T) % 2 == syn, axis=1)
            estA = sector.project_batch(syn, hard)
            FA.append((((estA @ Dmat.T) % 2) != ((e @ Dmat.T) % 2)).astype(np.int64))
            conv_all.append(conv); done += F
        out.append((np.vstack(FA), np.concatenate(conv_all)))
    return out

def stacked(blocks_per_sector):
    FA = np.vstack([b[0] for pair in blocks_per_sector for b in pair])
    conv = np.concatenate([b[1] for pair in blocks_per_sector for b in pair])
    return FA, conv

def spearman(x, y):
    return float(stats.spearmanr(x, y).statistic)

results = {"A2_converged_counts": {}, "A3_overlap_holdout": {}}
t0 = time.time()
TARGET_DBL_CONV = 30
MAX_BLOCKS = 40
first_block_p05 = {}   # (l,m) -> per-sector [(FA,conv),(FA,conv)] at p=0.05, for A3

plan = [("BB144", 12, 6, 0.03, True), ("BB144", 12, 6, 0.04, True),
        ("BB144", 12, 6, 0.05, True), ("BB72", 6, 6, 0.03, False),
        ("BB72", 6, 6, 0.05, False)]
for (label, l, m, p, adaptive) in plan:
    rng = np.random.default_rng(20261224)
    blocks = []
    max_blocks = MAX_BLOCKS if adaptive else 1
    n_dbl_conv = 0
    for bi in range(1, max_blocks + 1):
        blk = collect_block(l, m, p, 2500, rng)
        blocks.append(blk)
        if adaptive and p == 0.05 and len(blocks) == 1:
            first_block_p05[(l, m)] = blk
        if not adaptive and p == 0.05 and len(blocks) == 1:
            first_block_p05[(l, m)] = blk
        FA, conv = stacked(blocks)
        bursts = FA.sum(axis=1)
        n_dbl_conv = int(np.sum(conv & (bursts >= 2)))
        print(f"[{label} p={p}] block {bi}: shots={FA.shape[0]} converged_double_events={n_dbl_conv} "
              f"elapsed={time.time()-t0:.0f}s", flush=True)
        if adaptive and n_dbl_conv >= TARGET_DBL_CONV:
            break
    FA, conv = stacked(blocks)
    bursts = FA.sum(axis=1); dbl = bursts >= 2; failed = bursts > 0
    rec = {"n_blocks": len(blocks), "n_shots": int(FA.shape[0]),
           "n_converged": int(conv.sum()), "frac_unconverged": float(np.mean(~conv)),
           "target_converged_doubles_reached": bool(n_dbl_conv >= TARGET_DBL_CONV),
           "overall": lift_stats(FA),
           "converged_only": lift_stats(FA[conv]) if conv.sum() > 50 else None,
           "unconverged_only": lift_stats(FA[~conv]) if (~conv).sum() > 50 else None,
           "n_doubleplus_converged": int(np.sum(conv & dbl)),
           "n_doubleplus_unconverged": int(np.sum((~conv) & dbl)),
           "n_failed_converged": int(np.sum(conv & failed)),
           "share_doubleplus_from_unconverged": float(np.mean(~conv[dbl])) if dbl.sum() else None}
    # lift matrices not needed downstream in JSON size; drop from subsets copies
    for sub in ["converged_only", "unconverged_only"]:
        if rec[sub] is not None:
            rec[sub].pop("lift_matrix", None)
    rec["overall"].pop("lift_matrix", None)
    rec["overall"]["Pge2"] = float(np.mean(bursts >= 2))
    results["A2_converged_counts"][f"{label}_p{p}"] = rec
    co = rec["converged_only"]
    print(f"[{label} p={p}] DONE blocks={len(blocks)} dbl_conv={rec['n_doubleplus_converged']} "
          f"conv_mean_lift={co['mean_lift'] if co else None} conv_Pge2={co['Pge2'] if co else None}", flush=True)

# ---------------- A3: overlap predictor holdout (p=0.05, first block) ----------------
def pair_obs(l, m):
    """Per-sector (overlap, lift) observations for i<j pairs, first block p=0.05."""
    n, sectors = code_sectors(l, m)
    blk = first_block_p05[(l, m)]
    obs = []
    for si, (sector, Dmat) in enumerate(sectors):
        FA = blk[si][0]
        pj = FA.mean(axis=0)
        joint = (FA.T.astype(float) @ FA) / FA.shape[0]
        with np.errstate(divide='ignore', invalid='ignore'):
            lift = joint / np.outer(pj, pj)
        ov = (sector.reps @ sector.reps.T).astype(float)
        for i in range(12):
            for j in range(i + 1, 12):
                if np.isfinite(lift[i, j]):
                    obs.append({"sector": sector.name, "i": i, "j": j,
                                "overlap": float(ov[i, j]), "lift": float(lift[i, j])})
    return obs

def fit_predict(train_obs, test_obs):
    x = np.array([o["overlap"] for o in train_obs]); y = np.array([o["lift"] for o in train_obs])
    b, a = np.polyfit(x, y, 1)  # y ~ a + b*x  (polyfit returns slope, intercept)
    xt = np.array([o["overlap"] for o in test_obs]); yt = np.array([o["lift"] for o in test_obs])
    pred = a + b * xt
    r = float(np.corrcoef(pred, yt)[0, 1]) if np.std(pred) > 0 else 0.0
    r2 = float(1 - np.sum((yt - pred) ** 2) / np.sum((yt - yt.mean()) ** 2))
    return {"slope": float(b), "intercept": float(a), "pearson_r": r,
            "spearman_r": spearman(pred, yt), "R2": r2, "n_pairs": int(len(test_obs))}

obs72 = pair_obs(6, 6); obs144 = pair_obs(12, 6)
a3 = {"n_obs_BB72": len(obs72), "n_obs_BB144": len(obs144),
      "within_BB72": fit_predict(obs72, obs72),
      "within_BB144": fit_predict(obs144, obs144),
      "holdout_BB72_to_BB144": fit_predict(obs72, obs144),
      "holdout_BB144_to_BB72": fit_predict(obs144, obs72),
      "obs_BB72": obs72, "obs_BB144": obs144,
      "gate_threshold_note": "Transfer judged on held-out Pearson r both directions; |r|<0.3 with R2<=0 treated as weak/no predictor (thesis Ch.3/8)."}
results["A3_overlap_holdout"] = a3
for kk in ["within_BB72", "within_BB144", "holdout_BB72_to_BB144", "holdout_BB144_to_BB72"]:
    v = a3[kk]
    print(f"[A3] {kk}: slope={v['slope']:.3f} r={v['pearson_r']:.3f} spearman={v['spearman_r']:.3f} R2={v['R2']:.3f} n={v['n_pairs']}", flush=True)

results["seconds_total"] = round(time.time() - t0, 1)
json.dump(results, open(os.path.join(OUT, "results_converged_overlap.json"), "w"), indent=2)
print("DONE converged_overlap in", results["seconds_total"], "s")
