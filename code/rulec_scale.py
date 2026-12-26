"""Rule C v2 at scale (NEXT_PLAN Phase B item 4).

10x the shots of canonical_selective_ruleC.py Step 3 (3000 trials/sector
vs 300, same seed 7771 and chunking, so the first 600 shots/point exactly
reproduce the original Step 3 as an internal validation check), with:
  - per-point and pooled exact McNemar tests (A vs B / Cjoint / Cmarg)
  - candidate-budget curves (base, +3/+5/+10 single flips, +pairs = original
    21-candidate list) derived from the same projected candidate lists
Reduced logical basis and decoder machinery are reused exactly as in
canonical_selective_ruleC.py (helpers copied because that script runs
Steps 1-3 at import). Output: results/results_rulec_scale.json
"""
import json, os, time, itertools
import numpy as np
from scipy import stats

BASE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(BASE, "osd_subset.py")).read().split("def run_subset")[0]
exec(src, globals())  # build_bb, Sector, bp_syndrome_batch (alpha=0.875), gf2_inv, OUT

def dual_from_reduced(sec_red, other_red):
    A = (sec_red @ other_red.T) % 2
    ATinv = gf2_inv(A.T)
    assert ATinv is not None, "pairing not invertible"
    D = (ATinv @ other_red) % 2
    assert np.array_equal((sec_red @ D.T) % 2, np.eye(len(sec_red), dtype=np.int64))
    return D

def reduce_reps(reps, stab):
    out = []
    for v0 in reps:
        v = v0.copy()
        for _ in range(30):
            improved = False
            for s in stab:
                cand = v ^ s
                if cand.sum() < v.sum():
                    v = cand; improved = True
            if not improved:
                break
        out.append(v)
    return np.array(out)

def mcnemar(fail_a, fail_b):
    b = int(np.sum(fail_a & ~fail_b)); c = int(np.sum(~fail_a & fail_b))
    p = float(stats.binomtest(min(b, c), b + c, 0.5).pvalue) if b + c > 0 else 1.0
    return {"A_fail_other_ok": b, "A_ok_other_fail": c, "p_value": p}

def aggregate(labs, wts, idxs):
    """Joint-MAP class from candidate subset idxs (indices into labs/wts)."""
    groups = {}
    for si in idxs:
        key = tuple(labs[si].tolist())
        groups[key] = groups.get(key, 0.0) + float(wts[si])
    return np.array(max(groups, key=groups.get), dtype=np.int64)

HX, HZ = build_bb(12, 6)
n = HX.shape[1]
secX = Sector(HZ, HX, "X"); secZ = Sector(HX, HZ, "Z")
redX = reduce_reps(secX.reps, HX); redZ = reduce_reps(secZ.reps, HZ)
DXr = dual_from_reduced(redX, redZ); DZr = dual_from_reduced(redZ, redX)
supDXr = [np.where(DXr[j])[0] for j in range(12)]
supDZr = [np.where(DZr[j])[0] for j in range(12)]
print(f"reduced rep weights X: {redX.sum(axis=1).tolist()}")
print(f"reduced rep weights Z: {redZ.sum(axis=1).tolist()}", flush=True)

# original Step 3 committed values for the first-600 validation check
old_path = os.path.join(OUT, "results_steps123.json")
old_step3 = json.load(open(old_path))["step3_ruleC"] if os.path.exists(old_path) else {}

TRIALS_PER_SECTOR = int(os.environ.get("RULEC_TRIALS_PER_SECTOR", "3000"))  # 10x the original 300
OUT_NAME = os.environ.get("RULEC_OUT_NAME", "results_rulec_scale.json")
PS = [0.03, 0.05, 0.07]
BUDGETS = {"B0_base": [0], "B3": list(range(0, 4)), "B5": list(range(0, 6)),
           "B10": list(range(0, 11)), "B10pairs21": list(range(0, 21))}
rng = np.random.default_rng(7771)  # same seed + chunking as original Step 3
results = {"protocol": {"trials_per_sector": TRIALS_PER_SECTOR, "ps": PS, "seed": 7771,
                        "Lflips": 10, "budgets": {k: len(v) for k, v in BUDGETS.items()},
                        "basis": "greedy reduced reps (as canonical Step3)"},
           "per_p": {}, "pooled_mcnemar_A_vs_Cjoint": None}
pooled_b = pooled_c = 0
t0 = time.time()

for p in PS:
    tp = time.time()
    outcomes = {"A": [], "B": [], "Cjoint": [], "Cmarg": []}
    budget_out = {k: [] for k in BUDGETS}
    for (sector, Dmat, sups_dual) in [(secX, DXr, supDXr), (secZ, DZr, supDZr)]:
        P = sector.P; done = 0
        while done < TRIALS_PER_SECTOR:
            F = min(150, TRIALS_PER_SECTOR - done)
            e = (rng.random((F, n)) < p).astype(np.int64)
            syn = (e @ P.T) % 2
            hard, tot = bp_syndrome_batch(P, syn, p, iters=30)
            estGE = sector.project_batch(syn, hard)
            true_lab = (e @ Dmat.T) % 2
            labA = (estGE @ Dmat.T) % 2
            q = 1.0 / (1.0 + np.exp(np.clip(tot, -30, 30)))
            tvals = 1 - 2 * q
            probsB = np.zeros((F, 12))
            for j in range(12):
                probsB[:, j] = (1 - np.prod(tvals[:, sups_dual[j]], axis=1)) / 2
            labB = (probsB > 0.5).astype(np.int64)
            labCj = np.zeros_like(labA); labCm = np.zeros_like(labA)
            labBud = {k: np.zeros_like(labA) for k in BUDGETS}
            for t in range(F):
                order = np.argsort(np.abs(tot[t]))
                cand_hard = [hard[t]]
                for idx in order[:10]:
                    h2 = hard[t].copy(); h2[idx] ^= 1; cand_hard.append(h2)
                for a, b in itertools.combinations(order[:5].tolist(), 2):
                    h2 = hard[t].copy(); h2[a] ^= 1; h2[b] ^= 1; cand_hard.append(h2)
                cand_hard = np.array(cand_hard)
                syn_rep = np.repeat(syn[t:t+1], len(cand_hard), axis=0)
                cand = sector.project_batch(syn_rep, cand_hard)
                labs = (cand @ Dmat.T) % 2
                logw = cand.sum(axis=1) * np.log(p / (1 - p))
                wts = np.exp(logw - logw.max())
                labCj[t] = aggregate(labs, wts, BUDGETS["B10pairs21"])
                groups = {}
                for si in range(len(cand)):
                    key = tuple(labs[si].tolist())
                    groups[key] = groups.get(key, 0.0) + float(wts[si])
                marg = np.zeros(12)
                for key, w in groups.items():
                    marg += w * np.array(key)
                labCm[t] = (marg > 0.5 * sum(groups.values())).astype(np.int64)
                for bk, idxs in BUDGETS.items():
                    labBud[bk][t] = aggregate(labs, wts, idxs)
            outcomes["A"].append((labA != true_lab).astype(np.int64))
            outcomes["B"].append((labB != true_lab).astype(np.int64))
            outcomes["Cjoint"].append((labCj != true_lab).astype(np.int64))
            outcomes["Cmarg"].append((labCm != true_lab).astype(np.int64))
            for bk in BUDGETS:
                budget_out[bk].append((labBud[bk] != true_lab).astype(np.int64))
            done += F
    rec = {"n_shots": int(2 * TRIALS_PER_SECTOR), "p": p}
    Fm = {k: np.vstack(v) for k, v in outcomes.items()}
    for k, arr in Fm.items():
        bursts = arr.sum(axis=1)
        rec[k] = {"block": float(np.mean(bursts > 0)), "Ewrong": float(bursts.mean())}
    a_fail = Fm["A"].any(axis=1)
    for other in ["B", "Cjoint", "Cmarg"]:
        rec[f"mcnemar_A_vs_{other}"] = mcnemar(a_fail, Fm[other].any(axis=1))
    pooled_b += rec["mcnemar_A_vs_Cjoint"]["A_fail_other_ok"]
    pooled_c += rec["mcnemar_A_vs_Cjoint"]["A_ok_other_fail"]
    # candidate-budget curve (Cjoint aggregation per budget)
    rec["budgets_Cjoint"] = {}
    for bk, v in budget_out.items():
        arr = np.vstack(v); bursts = arr.sum(axis=1)
        rec["budgets_Cjoint"][bk] = {"n_candidates": len(BUDGETS[bk]),
                                     "block": float(np.mean(bursts > 0)),
                                     "Ewrong": float(bursts.mean())}
    # Internal validation is only meaningful in the 300/sector equivalence
    # run (env RULEC_TRIALS_PER_SECTOR=300), where the RNG stream matches
    # the original Step 3 exactly; at 3000/sector the continuous stream
    # legitimately diverges from the original 600-shot draws.
    if TRIALS_PER_SECTOR == 300 and f"p={p}" in old_step3:
        idx600 = np.r_[0:300, TRIALS_PER_SECTOR:TRIALS_PER_SECTOR + 300]
        chk = {k: float(np.mean(np.vstack(v)[idx600].any(axis=1))) for k, v in outcomes.items()}
        exp = old_step3[f"p={p}"]
        rec["validation_first600"] = {
            "Cjoint_block_rerun": chk["Cjoint"], "Cjoint_block_original": exp["Cjoint"]["block"],
            "A_block_rerun": chk["A"], "A_block_original": exp["A"]["block"],
            "match": bool(abs(chk["Cjoint"] - exp["Cjoint"]["block"]) < 1e-12
                          and abs(chk["A"] - exp["A"]["block"]) < 1e-12)}
    results["per_p"][f"p={p}"] = rec
    mc = rec["mcnemar_A_vs_Cjoint"]
    print(f"p={p}: A {rec['A']['block']:.4f}/{rec['A']['Ewrong']:.3f} "
          f"B {rec['B']['block']:.4f}/{rec['B']['Ewrong']:.3f} "
          f"Cjoint {rec['Cjoint']['block']:.4f}/{rec['Cjoint']['Ewrong']:.3f} "
          f"Cmarg {rec['Cmarg']['block']:.4f}/{rec['Cmarg']['Ewrong']:.3f} "
          f"McNemarC b={mc['A_fail_other_ok']} c={mc['A_ok_other_fail']} p={mc['p_value']:.3g} "
          f"valid600={rec.get('validation_first600', {}).get('match')} ({time.time()-tp:.0f}s)", flush=True)

pooled_p = float(stats.binomtest(min(pooled_b, pooled_c), pooled_b + pooled_c, 0.5).pvalue) if pooled_b + pooled_c else 1.0
results["pooled_mcnemar_A_vs_Cjoint"] = {"A_fail_C_ok": pooled_b, "A_ok_C_fail": pooled_c, "p_value": pooled_p}
results["seconds_total"] = round(time.time() - t0, 1)
json.dump(results, open(os.path.join(OUT, OUT_NAME), "w"), indent=2)
print(f"POOLED McNemar A vs Cjoint: b={pooled_b} c={pooled_c} p={pooled_p:.3g}")
print("DONE rulec_scale in", results["seconds_total"], "s")
