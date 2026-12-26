# Jasmine's Research — Joint Logical Decisions in Bivariate Bicycle Blocks

**Question:** BB blocks pack 12 logical qubits into one block ([[72,12,6]], [[144,12,12]]), yet decoders are scored only by "block failed / succeeded." This project asks: **(RQ1)** Do the 12 logical failures come in bursts, and why? **(RQ2)** Which final decision rule — physical-MAP, per-logical marginal, or joint logical-class MAP — should be used, under which loss? **(RQ3)** Are per-logical posteriors calibrated enough to route extra decoding effort per logical? **(RQ4)** Does any of this survive circuit-level noise?

## What has been built (all numbers reproducible from `code/`)

| Component | File | Status |
|---|---|---|
| BB codes from Bravyi et al. polynomials (A=x³+y+y², B=y³+x+x²), rank/orthogonality verified | `code/bb_check.py` | ✅ [[72,12,6]], [[144,12,12]] |
| Main study: batched syndrome BP (normalised Min-Sum α=0.875), Rules A/B/C, lift/MI/burst, calibration | `code/bb_joint_research.py` | ✅ 3,000 trials/sector/point |
| Reliability-ordered OSD-0 subset (bitset GE) | `code/osd_subset.py` | ✅ robustness vs GE-fill |
| Min-Sum α sweep (α=1.0 is 30× worse — methodology warning) | `code/alpha_test.py` | ✅ α=0.875 selected |
| Converged/unconverged burst decomposition + basis sensitivity + holdout | `code/decomposition_basis_holdout.py` | ✅ see findings |
| Selective escalation policies (shot- and logical-level) | `code/selective_routing.py`, `code/canonical_selective_ruleC.py` | ✅ Step 2/3 experiments |
| Weight-reduced logical basis + headline rerun | `code/canonical_selective_ruleC.py` | ✅ headlines basis-robust |
| Rule C v2 (OSD-list joint aggregation, McNemar) | `code/canonical_selective_ruleC.py` | ⚠️ trend +, underpowered |
| Repeated-rounds space-time (data+measurement errors) | `code/space_time_phenomenological.py` | ✅ proxy for RQ4 |
| Burst-fix test (OSD/OSD-list on unconverged shots) | `code/burst_fix_experiment.py` | ✅ bursts shrink, don't vanish |

## Headline findings (phenomenological, per-sector bit-flip)

- **Failures burst:** BB144 @p=0.03 — mean lift 78, P(≥2 logical failures) 1.28% vs 0.21% independent null; a failed sector averages ~5 wrong logicals.
- **Cause decomposed:** 96.9% of double-failure events come from the 1.9% of shots where BP doesn't converge (confirmed at 75k-shot scale: 96.7%, with 32 converged double-events; 91% of converged failures are themselves multi-logical). Bursts are mostly common-cause decoder failures, not code geometry — the overlap predictor fails held-out transfer both ways (R²<0) and is dropped (`code/converged_overlap.py`).
- **Fixing hard shots helps but doesn't eliminate bursts:** OSD-0 on unconverged shots rescues 51% (@p=0.03) / 34% (@p=0.05) of GE-failed shots; share of doubles from unconverged-origin shots stays 92–100%.
- **Decision rules:** per-logical marginal (B) does *not* beat the physical candidate (A) on expected-wrong in the good regime (McNemar n.s.); joint OSD-list Rule C gain is now statistically established at 10× scale (6,000 shots/point: BB144 @p=0.05 block 0.099→0.088, pooled McNemar p≈1.6e-42; `code/rulec_scale.py`).
- **Calibration:** per-logical posteriors are honest (ECE 0.002–0.004 at low p, failure-prediction AUC ≈0.97).
- **Repeated rounds hurt:** with measurement errors (R=4–6), block failure rises sharply vs code-capacity; burst structure persists.

## Repository layout
- `code/` — all experiment scripts (NumPy/SciPy only; seeds fixed)
- `lean/` — Lean 4 formal layer (`JasmineQEC`): GF(2) kernel, Hamming(7,4,3), proof-carrying syndrome checker, CSS/Steane over `ZMod 2` (see `lean/README.md` for scope)
- `results/` — JSON results + figures (lift heatmaps, burst vs null, calibration, rule comparisons)
- `docs/` — research proposal (md + pdf), simple & comprehensive blogs, study checklist (definitions/equations), consistency analysis vs the upstream Lean library, and `thesis/` (M.Tech dissertation manuscript: LaTeX source + compiled PDF, Vidyasagar University format)
- `NEXT_PLAN.md` — prioritised next steps
- `CITATION.cff`, `LICENSE` (Apache-2.0) — citation metadata for paper referral

## Run
```bash
pip install numpy scipy matplotlib
python3 code/bb_joint_research.py          # main study (~3 min)
python3 code/decomposition_basis_holdout.py
python3 code/burst_fix_experiment.py
```
Key methodology note: **normalised Min-Sum α=0.875 is essential** — unnormalised BP (α=1) inflates BB144 block failure ~30× at p=0.03 (`code/alpha_test.py`).

## Formal layer (Lean 4)

`lean/` (library `JasmineQEC`, Lean/Mathlib v4.35.0 pinned) contains the verified GF(2) algebra beneath the Python decoders: Bool-list GF(2) kernel, Hamming(7,4,3) with kernel-checked single-error correction (T2/T3), a proof-carrying syndrome checker (`verifyCandidate`, sound + complete, T4) that any BP/OSD/clustering heuristic can be wrapped by, and CSS codes over `ZMod 2` with the Steane [[7,1,3]] instance (orthogonality proved) plus the BB72/BB144 instances themselves (`JasmineQEC.BB`: algebraic orthogonality via convolution commutation, entrywise parity with the Python `build_bb` specification for BB72, row weights 6) and the Bool↔`ZMod 2` `mulVec` bridge theorem (`JasmineQEC.Bridge`). Build and audit:

```bash
cd lean && lake exe cache get && lake build && lake env lean CheckAxioms.lean
```

Scope limits are stated in `lean/README.md`: ranks/`k`, the logical quotient layer, decoders, noise, and all statistical findings are **not** formalized there — the Lean results are algebraic/checker properties only, and code distances `[[72,12,6]]`/`[[144,12,12]]` are literature-cited (Bravyi et al.), not computed or proved in either codebase. Consistency with the upstream `google-deepmind/formal-quantum-computation` library is analysed in `docs/Consistency_vs_formal-quantum-computation.md`.

## Status & limitations
Phenomenological noise only so far; own BP+GE/OSD-0 implementations (not yet `ldpc` reference decoders); logical basis is a greedy weight-reduced basis (Bravyi canonical basis pending). Circuit-level Stim DEMs are the next step — see `NEXT_PLAN.md`. The Python tables above are empirical (fixed seeds; rerun-exact against committed `results/`), not theorems — the Lean layer proves only the GF(2)/checker/CSS properties listed under `lean/`.
