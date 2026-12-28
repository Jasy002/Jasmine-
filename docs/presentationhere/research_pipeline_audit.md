# Research Pipeline Audit

**Repository:** `Jasy002/Jasmine-`  
**Commit audited:** `fe870f5a11e8b6fd176320e5e9620e43ccd96c80`  
**Audit date:** 2026-12-28  
**Scope:** repository evidence in `code/`, `results/`, `lean/`, `docs/thesis/`, and `docs/presentation/`. This audit does not modify source code, results, or the manuscript. It records what the repository actually implements, evaluates, proves, and leaves open, and flags statements that need correction or scoping.

> **Read this first — claim boundary.** The empirical work is **phenomenological, per-sector bit-flip noise** with an **own** normalised Min-Sum BP + Gaussian-elimination fill / reliability-ordered OSD-0 implementation. It is **not** circuit-level noise, does **not** use `stim` or `ldpc`, and does **not** establish a code distance or a total hardware-qubit count. Rule B and Rule C are **approximations** to the exact Bayes rules; no result claims that implemented Rule C computes an exact posterior. The Lean layer verifies algebraic/checker facts, **not** decoders, noise, or statistics. Details and line-level evidence follow.

---

## 1. Evidence base and audit method

### 1.1 Inspected artefacts

- All 11 Python files in `code/`: `bb_check.py`, `alpha_test.py`, `bb_joint_research.py`, `osd_subset.py`, `decomposition_basis_holdout.py`, `burst_fix_experiment.py`, `selective_routing.py`, `canonical_selective_ruleC.py`, `rulec_scale.py`, `converged_overlap.py`, `space_time_phenomenological.py`.
- All 9 committed JSON result files in `results/` and the 6 committed PNG figures.
- `README.md`, `NEXT_PLAN.md`, `docs/Study_Definitions_Equations_JointLogical.md`, `docs/Colleague_Proposal_v2_JointLogical_BB_Decoding.md`, `docs/Consistency_vs_formal-quantum-computation.md`.
- Thesis source `docs/thesis/chapters/ch1.tex`–`ch8.tex`, `summary.tex`, `appA.tex`–`appC.tex`, `docs/thesis/README.md`.
- Presentation source `docs/presentation/main.tex`, `docs/presentation/README.md`, and the prior PowerPoint builder.
- Lean sources `lean/JasmineQEC/{GF2,Hamming,Checker,CSSCode,BB,Bridge}.lean`, `lean/JasmineQEC.lean`, `lean/CheckAxioms.lean`, `lean/README.md`, and `.github/workflows/qec-lean-ci.yml`.

### 1.2 Checks actually executed during this audit

| Check | Result |
|---|---|
| `python code/bb_check.py` | Passed: BB72 `n=72, rankX=rankZ=30, k=12, orth=True, row wt 6`; BB144 `n=144, rankX=rankZ=66, k=12, orth=True, row wt 6`; also prints BB(6,12) and BB(12,12) (`k=12` and `k=16`). |
| `python code/alpha_test.py` | Initially failed only because the local Python lacks `matplotlib` and the script imports `bb_joint_research.py`'s prelude. Re-run without changing the repository, using a temporary stub `matplotlib` on `PYTHONPATH`: α=1.0 gives BP-converged 0.775 / block failure 0.2250 at p=0.03 and 0.359 / 0.6400 at p=0.05; α=0.875 gives 0.991 / 0.0070 and 0.887 / 0.1100. Other α values are printed in Section 7.4. |
| Monte Carlo reruns | **Not rerun** during this audit. All quoted experiment numbers were checked against the committed JSON. |
| Lean rebuild / axiom check | **Not rerun** (no `.lake/build` artefacts were present). Statements about Lean are checked against source declarations and `CheckAxioms.lean`; the thesis reports a local build/audit. |
| Automated test suite | **None exists in the repository.** Only runtime `assert`s in scripts, `bb_check.py`, and the Lean CI are present. |

The committed results were generated on a machine where `matplotlib` was available; `bb_joint_research.py` imports it at module import time (`code/bb_joint_research.py:11-13`) and uses it for six PNGs. README/appendix wording “NumPy/SciPy” is therefore shorthand; the main script also requires Matplotlib.

---

## 2. Claim-boundary terminology (what is and is not asserted)

| Object | Repository meaning | Evidence |
|---|---|---|
| Physical error `e` | `n`-bit binary vector in one CSS sector; sampled i.i.d. `Bernoulli(p)` per physical data bit. | `run_code` (`e = (rng.random((F,n)) < p)`), `bb_joint_research.py:291`. |
| Syndrome `s` | `s = P e mod 2`, where `P` is the detecting matrix: X-sector uses `P=H_Z`, Z-sector uses `P=H_X`. | `Sector` setup `bb_joint_research.py:247`; `run_code` line 292. Syndrome bits are not physical-error bits. |
| Logical class `c` | 12 bits from dual pairings, `c = e D^T mod 2`; `D` satisfies `D r_i = e_i` against sector representatives. | `Sector` + `dual_matrix` `bb_joint_research.py:140-194, 251-262`; asserts `D @ r_i = I` and `estA` syndrome consistency at lines 259 and 295. |
| Failure vector `F` | 12 bits per sector-shot, `F_j = 1[c_hat_j != c_j]`. It is not a physical-error or syndrome vector. | `run_code` lines 306-307; all `lift_stats` helpers. |
| Block failure / Ew | `P(any of the 12 logical bits wrong)` and `E[number of wrong logical bits]`. No independence assumption is made for either quantity. | `run_code` lines 399-400; `lift_stats`; thesis Ch. 3. |
| Independence null | Poisson-binomial distribution generated from the **observed per-logical rates** `p_j`; used only as a baseline for burst comparison. | `poisson_binomial_pmf` `bb_joint_research.py:235-239`; line 365. |
| Code size `n` | Number of **data qubits** in the BB block: 72 or 144. Not the total hardware qubit count (no ancilla/routing/architecture count exists in the repo). | `build_bb`; `results_joint.json` code metadata. |
| Code distance `d=6,12` | Cited from Bravyi et al.; **not computed or proved** in the repository. `bb_check.py` verifies ranks, `k`, orthogonality, row weight; `four_cycles` is computed in the main run; neither computes distance. | `README.md:54`; `lean/README.md:48-53`; `bb_check.py:40-51`; `run_code` line 271. |
| Exact Bayes rule vs implemented rule | The thesis proves optimality of exact Rule B (expected Hamming loss) and exact Rule C (block 0–1 loss). Implemented Rule B is a BP-LLR product approximation; implemented Rule C aggregates only a finite candidate list and is not an exact posterior. | Thesis Ch. 4 Theorems 4.1–4.2 + remark lines 92–98; `bb_joint_research.py:299-343`; `rulec_scale.py:106-129`. |
| Physical candidate vs physical MAP | Rule A is the GE-filled BP hard decision, not a proved physical-MAP decoder. | `run_code` lines 293-295; thesis Def. 4.1. |
| Noise model | Single-round: independent per-sector physical bit flips. Repeated rounds: phenomenological data-fault + measurement-fault detector proxy with a block matrix and BP+GE fill; explicitly **not** circuit-level. | `space_time_phenomenological.py:1-11`; thesis Ch. 6; no `stim` import anywhere. |
| Lean scope | GF(2)/Hamming/checker/CSS algebra, BB72/BB144 algebraic orthogonality and row weights, BB72 spec parity, and the Bool↔ZMod2 `mulVec` bridge. Ranks/`k`, distances, logical quotient, decoders, noise, and all statistics are outside Lean. | `lean/README.md:46-62`; `lean/JasmineQEC/*.lean`; `CheckAxioms.lean`. |

---

## 3. Pipeline as actually implemented

### 3.1 Main per-code / per-rate loop (`code/bb_joint_research.py`)

Order in `run_code(l,m,label,ps,trials,...)`:

1. **Construct code and sectors** (`run_code`, lines 243–249): `HX,HZ=build_bb(l,m)`; `secX=Sector(HZ,HX,"X")`, `secZ=Sector(HX,HZ,"Z")`; assert `k==12` for both.
2. **Create dual matrices** `DX,DZ` by inverting the cross-sector representative pairing `A = reps_sector @ reps_other.T` (`dual_matrix`, lines 251–262); assert `D @ reps = I`.
3. **For each p and each sector** (lines 279–344), in chunks of at most 500 shots:
   - sample `e ~ Bernoulli(p)` independently per physical bit;
   - form `syn = (e @ P.T) % 2`;
   - run `bp_syndrome_batch(P, syn, p, iters=30, alpha=0.875)` -> `(hard, tot)`;
   - `estA = sector.project_batch(syn, hard)` (GE fill) and assert `P estA = syn`;
   - true label `true_lab = e @ D.T`; Rule A label `labA = estA @ D.T`;
   - Rule B: `q = sigmoid(clip(tot,-30,30))`, `tvals=1-2q`, `probsB[:,j] = (1 - prod_{i in supp(d_j)} tvals[:,i])/2`, `labB = probsB > 0.5`;
   - failure bits `fA = labA != true_lab`, `fB = labB != true_lab`;
   - Rule C only when `p` equals the designated `t_ruleC_p` (0.05 in the committed main run): per chunk, take `min(ruleC_shots, F)` shots (`ruleC_shots=150` in source, yielding 150 × 6 chunks = 900 shots/sector = 1,800 pooled), sample 48 candidates `samp ~ Bernoulli(q)` per shot, project each by GE fill, label, weight by `exp(w(e) log(p/(1-p)))` with max shift, and group by logical class. This is a **sampled candidate-list** Rule C variant, not the 21-candidate flip list used later.
4. **Pool sectors and compute** (lines 345–414):
   - per-logical rates `pj=fAall.mean(axis=0)`, joint `fAall.T @ fAall / N`, lift `joint / outer(pj,pj)` off-diagonal (finite values only);
   - empirical mutual information `MI` in bits from the 2×2 per-pair empirical joint;
   - burst PMF `np.bincount(F.sum(axis=1)) / N`; Poisson-binomial null from `pj` via `np.convolve`;
   - calibration: ten equal-width bins over `[0,1]` (last bin includes 1), pooling all 12 logicals and both sectors; `ECE = sum (mask.mean() * |truths.mean() - probs.mean()|)`;
   - AUC: score `-|probs - 0.5|`; failure label `((probs > 0.5) != truths)`; Mann–Whitney rank formula;
   - correlation of log lift with rep-support overlap (Pearson/Spearman).
5. **Rule C summary** for p=0.05: pooled block error and expected wrong for A/B/Cjoint/Cmarg (lines 415–427).
6. **Write JSON + figures** (lines 431–466): `results_joint.json`; six PNGs from the `p=0.05` record.

Key defaults (`run_code` and caller): `ps=[0.03,0.05,0.07,0.09]`, main `trials=3000` per sector (pooled 6,000), seed `20261224`, Rule C `t_ruleC_p=0.05`, `ruleC_S=48` in source. Because Rule C runs inside each chunk, committed `ruleC.n_shots=1800` (both sectors pooled), not 300.

### 3.2 BP and syndrome-completion routines

- **BP** (`bp_syndrome_batch`, `bb_joint_research.py:196-224`): 30 iterations; channel LLR `L0=log((1-p)/p)`; variable-to-check messages `tot - c2v`; check-to-variable is normalised Min-Sum with `alpha=0.875` (smallest magnitude excluded; parity sign from syndrome); total LLR reset to `L0 + sum c2v`; hard decision `tot < 0`.
- **Convergence** (in every analysis script that uses it, e.g. `decomposition_basis_holdout.py:54`, `selective_routing.py:51`): `conv = np.all((hard @ P.T) % 2 == syn, axis=1)` — i.e. hard decision is already syndrome-consistent. It is **not** a check on message-change convergence. No early stopping: BP always runs all 30 iterations.
- **GE fill** (`Sector.project_batch`, lines 186–194): `R=EP` from RREF with rank `r`; `e[free]=X0[free]`; `e[pivots] = (E s)_top + R_top,free X0_free` mod 2. It always returns a syndrome-consistent vector for syndromes in the image; runtime assert in `run_code:295`.
- **OSD-0** (`osd0_solve`, `osd_subset.py:17-75`): sort variables by ascending `|total LLR|` (least reliable first); greedily select a column basis of size `rank` from that order as pivots; set all non-pivot variables to the BP hard decision; solve the pivot subsystem by RREF using the original syndrome. It is a syndrome-consistent candidate (`assert np.all((P @ est) % 2 == syn[t])` in `osd_subset.py:120`). The code calls this “OSD-0”; it is an own implementation, not the `ldpc` library implementation. The thesis phrase “most-reliable basis” should be read alongside this exact ordering rule.

### 3.3 Other experiment scripts

| Script | What it actually does | Seed / trials / outputs |
|---|---|---|
| `alpha_test.py` | Re-implements the same BP loop with parameter `alpha`, checks normalised Min-Sum sensitivity for α ∈ {1.0,0.875,0.75,0.625,0.5} at p ∈ {0.03,0.05}; applies GE fill; prints convergence and block failure. | Seed 4242; 500 shots/sector = 1,000 pooled per (α,p). **No JSON/figures written**; results are stdout only. |
| `osd_subset.py` | `run_subset`: compares GE-fixed, OSD-0, and Rule B on BB144 at p=0.03/0.05; reports block, Ewrong, lift, OSD ms/call. | Seed 999; 500 triples/sector = 1,000 pooled. Writes `results_osd_subset.json`. |
| `decomposition_basis_holdout.py` | `collect` computes Rule A/B failures and convergence; `lift_stats`; splits converged vs unconverged; random `GL(12,2)` label mixing (seed 31337) tests basis sensitivity; holdout seed 777 at BB144 p=0.05, 3,000/sector. | For BB144/BB72, p=.03/.05: 2,500/sector = 5,000 pooled, seed 20261224. Writes `results_decomposition.json`. |
| `burst_fix_experiment.py` | On unconverged shots only, applies OSD-0 (`OSDsel`) or a single-flip list (`base + flips of 12 least reliable` projected, pick min Hamming weight, `OSDlist`); counts rescue/broken and source share of doubles. | Seed 31415; 3,000/sector = 6,000 pooled per p. Writes `results_burst_fix.json`. |
| `selective_routing.py` | P0 GE always; P1 OSD-0 always; P2 OSD-0 only if BP-unconverged; P3 GE label with coordinates where `0.1 < probsB < 0.9` replaced by OSD-0 label. Records escalation fractions and OSD ms/call. | Seed 555; 800/sector = 1,600 pooled per p (p=.03/.05/.07). Writes `results_selective.json`. |
| `canonical_selective_ruleC.py` | **Step 1:** greedy stabiliser weight reduction of BB144 reps (`reduce_reps`), new duals, headline rerun (2,500/sector, seed 20261224, p=.03/.05). **Step 2:** restricted solver for uncertain logicals (support union of reduced reps + supports of unsatisfied check rows; solve on submatrix with OSD-0; fallback to GE count; 800/sector, seed 555, p=.03/.05/.07). **Step 3:** Rule C v2 OSD-list-style 21-candidate flip/projection list (300/sector, seed 7771, p=.03/.05/.07, exact McNemar vs A). | Writes `results_steps123.json`. Also attempts to write `results/reduced_reps_BB144.npz` but this file is **not committed** (and is absent from `results/`). |
| `rulec_scale.py` | Same reduced basis + Rule C v2 list at 3,000/sector (6,000 pooled per p, seed 7771), candidates: base + single flips of 10 least-reliable variables + all pairs among 5 least reliable = 21; each projected by RREF; class weights `exp(w log(p/(1-p)))` after max shift; budget curves B0/B3/B5/B10/B10pairs21; exact McNemar A vs B/Cjoint/Cmarg + pooled A vs Cjoint. | Writes `results_rulec_scale.json`; p=.03/.05/.07. |
| `converged_overlap.py` | A2: adaptively collects blocks (2,500/sector per block, seed 20261224 per rate) until ≥30 converged double-failure events or 40 blocks, for BB144 p=.03/.04/.05, BB72 p=.03/.05. A3: fit `lift ~ overlap` on one code (p=.05 first block, 132 sector-pairs) and predict the other both ways; report R² etc. | Writes `results_converged_overlap.json`. |
| `space_time_phenomenological.py` | Builds block space-time detector parity matrix `S_t` for R rounds: data fault in round r uses block-diagonal P in that round; measurement fault flips detector r and r+1 (only r at last). Simulates independent data faults rate `pd` and measurement faults rate `pm` in the fault vector; BP on `S_t` (α=.875, 30 iters) + GE fill; logical failure judged on XOR-over-rounds accumulated data error. | Seed 60606; BB72 R=6, BB144 R=4; `(pd,pm)=(0.01,0.01)` and `(0.02,0.02)`; 800/sector=1,600 pooled for BB72, 600/sector=1,200 pooled for BB144. Writes `results_spacetime.json`. Comment: “Stim unavailable on this platform”. |

### 3.4 Code structure / coupling caveats

- Several scripts obtain shared helpers by reading another script and `exec`-ing its prelude before a function definition: `alpha_test.py`, `osd_subset.py`, `decomposition_basis_holdout.py`, `burst_fix_experiment.py`, `selective_routing.py`, `converged_overlap.py`, `space_time_phenomenological.py` read `bb_joint_research.py`; `canonical_selective_ruleC.py` and `rulec_scale.py` read `osd_subset.py`; `space_time_phenomenological.py` then reads `osd_subset.py`. Consequences: importing `bb_joint_research` pulls in Matplotlib; moving functions or renaming the split markers breaks downstream scripts; no shared package/tests.
- `rulec_scale.py` has an optional 300/sector equivalence branch (`validation_first600`) intended to compare with committed Step 3; the committed `results_rulec_scale.json` is the 3,000/sector run and contains no `validation_first600` field. The thesis/README repeated claim “seed-equivalence verified exactly” is a code-supported protocol claim, not a field in the committed scale JSON; it was not independently rerun in this audit.
- `osd_subset.py`'s `run_subset` calls `time.perf_counter` per OSD call inside the loop; timings are machine-dependent.
- `bb_joint_research.py` line 389 has a dead conditional `ovX[off] if label == "BB144" else ovX[off]` (both branches same). Not result-affecting, but shows the overlap correlation in the main study always uses X-sector reps for both codes; the dedicated A3 test later handles sectors separately.
- No `pytest`/unittest suite, no Python CI workflow, no frozen environment file beyond README `pip install`; only the Lean workflow exists.

---

## 4. Parameters and seeds at a glance

| Parameter | Value / source |
|---|---|
| BB polynomials | `A=x^3+y+y^2`, `B=y^3+x+x^2` (`Aterms=[(3,0),(0,1),(0,2)]`, `Bterms=[(0,3),(1,0),(2,0)]`), `bb_joint_research.py:131-132`, `bb_check.py:36-38`. |
| BB instances | BB72: `(l,m)=(6,6)`; BB144: `(12,6)`; `H_X=[A|B]`, `H_Z=[B^T|A^T]`; `n=72/144`; both `k=12`; ranks 30/66. |
| Noise | I.i.d. per-physical-bit flips per sector, `p ∈ {0.03,0.05,0.07,0.09}` in main; p=.03/.05 in several ablations; p=.03/.05/.07 in selective/Rule C v2. |
| BP | Normalised Min-Sum, `iters=30`, `alpha=0.875`, `L0=log((1-p)/p)`, clip total LLR to `[-30,30]` for Rule B q; hard decision `tot < 0`. |
| GE fill | Fixed-pivot RREF completion used for Rule A / all list candidates. |
| OSD-0 | Reliability order by ascending `|tot|`; greedy independent pivot columns; nonpivots fixed to hard decision; RREF solve. |
| Rule B | `q_i=sigmoid(clip(tot_i))`, `t=1-2q`, `p_Bj=(1 - prod_{i in supp(d_j)} t_i)/2`, threshold `>0.5`. |
| Rule C v2 | 21 candidates: base + single flips of 10 least-reliable vars + all C(5,2)=10 pairs among 5 least-reliable; each GE-projected; list weights by Hamming weight; class aggregation; Cmarg uses marginal majority over list; reduced greedy basis in `rulec_scale` and Step 3. |
| Rule C initial | 48 i.i.d. candidates sampled from `Bernoulli(q)` per shot, GE-projected, weight aggregation; only at p=0.05 in main run; 1,800 pooled shots. |
| Calibration | 10 equal-width bins over `[0,1]` (last bin closed); pooled X/Z sectors and 12 logicals; ECE as bin-mass-weighted absolute gap; AUC on `-|p_B-0.5|` versus Rule-B failure. |
| Escalation thresholds | P2 trigger: `not conv`; P3 uncertain logical: `0.1 < p_B < 0.9`; canonical Step 2 uses same interval; o`
sD-list rescue flips 12 least reliable.
| Seeds | 20261224 main & decomposition & converged A2; 777 holdout; 7771 Rule C v2; 31415 burst-fix; 555 selective/Step2; 60606 spacetime; 999 osd_subset; 4242 alpha; 31337 random GL basis matrix. |

---

## 5. Evidence ledger (committed results)

All values below are copied from the committed JSON unless marked stdout. “Pooled shots” means X+Z sector shots.

### 5.1 Main study — `results_joint.json` (3,000/sector = 6,000 pooled per p; seed 20261224)

| Code | p | Block A | Block B | Ew A | Ew B | mean lift | max lift | P(M≥2) obs / indep null | ECE | AUC (uncertainty score) |
|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| BB72 | 0.03 | 0.0455 | 0.0445 | 0.2295 | 0.2562 | 23.716 | 32.219 | 0.04267 / 0.02123 | 0.0106 | 0.7946 |
| BB72 | 0.05 | 0.1840 | 0.1847 | 1.0088 | 1.0847 | 5.668 | 6.934 | 0.17783 / 0.26739 | 0.0437 | 0.7493 |
| BB144 | 0.03 | 0.0145 | 0.0153 | 0.0687 | 0.0785 | 78.214 | 110.345 | 0.01283 / 0.00207 | 0.00166 | 0.9927 |
| BB144 | 0.05 | 0.0995 | 0.0987 | 0.4892 | 0.5163 | 10.962 | 13.086 | ~0.0922 / 0.0724 (P≥2) | 0.00401 | 0.9660 |

- For BB144 p=.03, `block_LER_A=0.0145`; observed P(M≥2)=1.2833% vs null 0.207% (about 6.2×); `lift_offdiag_max=110.3448`; `expected_wrong_A=0.06867`.
- The identical main-study table in thesis Ch. 3 shows rounded values; note thesis Ch. 3 quotes mean lift 78.6, which is the 5,000-shot decomposition run (78.626), not the 6,000-shot main record (78.214). Both are consistent within sampling, but source labels should be explicit.
- BB144 p=.07/.09 exist in JSON (block A .3173/.6335) but are not in thesis Ch. 3 table.
- Rule C initial subset at p=.05 (`ruleC.n_shots=1800`, sampled 48 candidates, original reps):

| Code | Block A | Block B | Block Cjoint | Block Cmarg | Ew A | Ew B | Ew Cjoint | Ew Cmarg |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| BB72 | 0.19056 | 0.19111 | 0.18167 | 0.18222 | 1.02889 | 1.15444 | 1.01000 | 1.01667 |
| BB144 | 0.10889 | 0.10611 | 0.09389 | 0.09389 | 0.55278 | 0.55222 | 0.46389 | 0.46056 |

No McNemar test or multi-p evaluation is attached to this initial sampled Rule C table.

### 5.2 Rule C v2 at scale — `results_rulec_scale.json` (3,000/sector = 6,000 pooled; seed 7771; reduced basis; 21 candidates)

| p | A block / Ew | B block / Ew | Cjoint block / Ew | Cmarg block / Ew | McNemar A vs Cjoint (b, c, exact p) | Budget curve (block, 1→4→6→11→21 candidates) |
|---:|---|---|---|---|---|---|
| 0.03 | 0.0165 / 0.08583 | 0.01767 / 0.09117 | 0.01367 / 0.07133 | 0.01367 / 0.07117 | 17, 0, 1.5259e-5 | .01650→.01533→.01483→.01417→.01367 |
| 0.05 | 0.0990 / 0.50967 | 0.1005 / 0.54083 | 0.08767 / 0.45483 | 0.08767 / 0.45567 | 69, 1, 1.2028e-19 | .09900→.09417→.09217→.08950→.08767 |
| 0.07 | 0.34617 / 1.9190 | 0.34833 / 1.95367 | 0.33317 / 1.83467 | 0.33300 / 1.83967 | 83, 5, 2.6897e-19 | .34617→.33883→.33717→.33533→.33317 |

- Pooled A vs Cjoint: `b=169`, `c=6`, exact p=`1.5833e-42`.
- A vs B exact McNemar p: .2810 (p=.03), .3742 (p=.05), .2229 (p=.07); B is worse than A in Ew at every point and block B ≥ block A in these records.
- `B0_base` (1 candidate) numerically reproduces A at all points, as expected from both procedures using the same base projection.
- Note the `p=.03` exact p is `1.52587890625e-5`, i.e. **just above** `1.5e-5`; say `p < 1.53e-5` or `p ≤ 1.53e-5`, not `p ≤ 1.5e-5`.

### 5.3 Step 1–3 canonical/reduced-basis checks — `results_steps123.json`

- **Step 1 (reduced basis, 2,500/sector=5,000 pooled, p=.03/.05):** weights `origX [12,12,12,12,12,12,12,12,14,12,14,14]` → `redX [12,12,12,12,12,12,12,12,12,12,14,12]`; `origZ [12,12,12,12,12,12,24,12,36,34,28,38]` → `redZ [12,12,12,12,12,12,24,12,32,24,16,24]`. Reduced-basis headlines: p=.03 block .0142, Ew .0666, mean lift 78.626, P(M≥2) .0128; p=.05 block .0974, Ew .492, mean lift 10.955, P(M≥2) .0914. (Different trial count from main; same seed protocol as decomposition.)
- **Step 2 (restricted logical solver, 1,600 pooled, seed 555):**

| p | GE block/Ew | OSDall block/Ew | SelShot block/Ew | SelLogical block/Ew | mean cluster vars / rows | fallback rate |
|---:|---|---|---|---|---|---|
| 0.03 | .015625/.084375 | .010625/.05875 | .010625/.05875 | .00875/.050625 | 87.58 / 66.58 | 0 |
| 0.05 | .0975/.49375 | .0575/.3325 | .0575/.3325 | .056875/.3075 | 95.36 / 68.84 | 0.000625 |
| 0.07 | .331875/1.79625 | .250625/1.386875 | .250625/1.386875 | .255625/1.42875 | 103.72 / 70.79 | 0 |

  The “local” cluster averages 61–72% of 144 variables; the authors themselves call it barely local. `SelLogical` beats OSDall on Ew at p=.03/.05 in this 1,600-shot run but loses at p=.07.

- **Step 3 (Rule C v2 first run, 300/sector=600 pooled, seed 7771):** p=.03 A block .015 / Cjoint .01333, b=1, c=0, p=1.0; p=.05 A .1000 / Cjoint .09333, b=5, c=1, p=.21875; p=.07 A .28667 / Cjoint .27833, b=5, c=0, p=.0625. This is the “underpowered 600-shot” run referred to in the thesis.

### 5.4 Decomposition, basis sensitivity, holdout — `results_decomposition.json` (5,000 pooled; seed 20261224 unless stated)

| Code / p | frac unconverged | Block A | Ewrong A | Share of doubles from unconverged | Converged-only n_failed / n_doubleplus | Mean lift (all) |
|---|---:|---:|---:|---:|---|---:|
| BB144 .03 | 0.0192 | 0.0142 | 0.0666 | 0.96875 | 3 / 2 | 78.626 |
| BB144 .05 | 0.1044 | 0.0984 | 0.4986 | 0.95207 | 24 / 22 | 10.922 |
| BB72 .03 | 0.0272 | 0.0466 | 0.2372 | 0.56019 | 102 / 95 | 23.173 |
| BB72 .05 | 0.0902 | 0.1776 | 0.9500 | 0.48538 | 455 / 440 | 5.948 |

- Basis sensitivity: one random `GL(12,2)` mixing per code/p; block invariance asserted. BB144 p=.03 mean lift 71.37, mixed P(M≥2) .0140, mixed Ew .0826; BB144 p=.05 mean lift 10.255, mixed P(M≥2) .0982, mixed Ew .5872. Block failure unchanged by construction.
- Holdout seed 777 (BB144 p=.05, 3,000/sector=6,000 pooled): block A .10433, Ew A .533, block B .1000, Ew B .53733, mean lift 10.264, P(M≥2) .09733, unconverged .10917.

### 5.5 Converged-only counts and overlap holdout — `results_converged_overlap.json`

| Setting | Blocks / pooled shots | frac unconv | converged failed / converged double+ | unconverged share of all double+ | converged mean lift (ill-conditioned) |
|---|---:|---:|---:|---:|---:|
| BB144 p=.03 | 15 / 75,000 | .01832 | 35 / 32 | .9668 | 2446.0 (rates ~2e-4) |
| BB144 p=.04 | 5 / 25,000 | .04764 | 38 / 35 | .96335 | 740.46 |
| BB144 p=.05 | 2 / 10,000 | .1038 | 44 / 40 | .95633 | 246.73 |
| BB72 p=.03 | 1 / 5,000 | .0272 | 102 / 95 | .56019 | 51.96 |
| BB72 p=.05 | 1 / 5,000 | .0902 | 455 / 440 | .48538 | 10.57 |

- Gate target (“≥30 converged double events”) reached at BB144 .03/.04/.05; converged-only double share is 91–92% of converged failed shots (32/35, 35/38, 40/44).
- Overlap predictor A3 (`p=.05`, first block, 132 sector-pairs per code): within BB72 Pearson .6093, R² .3713; within BB144 Pearson .3038, R² .0923, Spearman .06524; held-out BB72→BB144 R² = **−16.639**, BB144→BB72 R² = **−70.559**; gate failed. Reported predictor Pearson/Spearman values in JSON reuse the training/test correlation structure; the deciding held-out diagnostic is R² < 0 in both directions plus near-zero BB144 rank correlation.

### 5.6 Burst-fix rescue — `results_burst_fix.json` (3,000/sector=6,000 pooled; seed 31415)

| p | frac unconv | GE block / P(M≥2) | OSDsel block / P(M≥2) | OSDlist block / P(M≥2) | Rescue OSDsel (rescued/broken/of GE-failed unconv) | Rescue OSDlist | Share of doubles from unconv (GE → OSDsel → OSDlist) |
|---:|---:|---|---|---|---|---|---|
| 0.03 | .01633 | .01183 / .0100 | .0070 / .0070 | .00933 / .0085 | 36 / 7 / 71 (50.7%) | 15 / 0 / 71 (21.1%) | 1.000 → 1.000 → 1.000 |
| 0.05 | .10283 | .09867 / .09417 | .06833 / .0675 | .08983 / .08583 | 189 / 7 / 559 (33.8%) | 53 / 0 / 559 (9.48%) | .9416 → .9185 → .9359 |

The OSDsel policy rescues some failed unconverged shots but also breaks 7 previously correct shots in each point; doubles remain overwhelmingly unconverged-origin under every policy.

### 5.7 Selective policies and OSD-subset — `results_selective.json`, `results_osd_subset.json`

| p (BB144) | P0 GE block/Ew | P1 OSDall | P2 selshot | P3 sellogical hybrid | esc shot frac | esc logical frac | OSD ms/call |
|---:|---|---|---|---|---:|---:|---:|
| 0.03 | .015625/.084375 | .010625/.05875 | .010625/.05875 | .01625/.063125 | .018125 | .01276 | 2.399 |
| 0.05 | .0975/.49375 | .0575/.3325 | .0575/.3325 | .07375/.370625 | .10125 | .08698 | 2.505 |
| 0.07 | .331875/1.79625 | .250625/1.386875 | .250625/1.386875 | .266875/1.42375 | .33125 | .31771 | 2.279 |

- P2 equals P1 exactly in block/Ew at all three p values, at 1.8%, 10.1%, and 33.1% shot escalation. The 33.1% is omitted by thesis Ch. 3/5/8 and existing slide subtitles/conclusions when they say “1.8–10.1%”; the existing slide table itself does list 33.1%.
- P3 in this table is the **bit-level hybrid** (`np.where(uncertain, labOSD, labGE)`), not the Step 2 restricted cluster solver. Its block failure is slightly worse than P0 at p=.03 while Ew is lower; it is not a local-cluster result.

`results_osd_subset.json` (BB144, 500/sector=1,000 pooled, seed 999): p=.03 GE block .010 / Ew .045; OSD0 .006 / .034; Rule B .012 / .062; p=.05 GE .119 / .582; OSD0 .077 / .397; Rule B .115 / .593; OSD ms 2.10 and 2.18. These differ from main at p=.03 (main block A .0145) due to seed/trial count; no inconsistency, but not directly comparable as identical samples.

### 5.8 Space–time phenomenological proxy — `results_spacetime.json`

| Code / R | pd=pm | pooled shots | BP converged | block | Ew | mean lift | P(M≥2) |
|---|---:|---:|---:|---:|---:|---:|---:|
| BB72 / 6 | .01 | 1,600 | .95375 | .04375 | .2406 | 23.969 | .0425 |
| BB72 / 6 | .02 | 1,600 | .820625 | .195625 | 1.046875 | 5.348 | .1875 |
| BB144 / 4 | .01 | 1,200 | .9175 | .0775 | .410 | 13.745 | .0725 |
| BB144 / 4 | .02 | 1,200 | .72 | .26833 | 1.47083 | 3.960 | .25667 |

The script is a repeated-round **phenomenological detector proxy** (data faults + measurement faults, linear detector transition matrix); it does not include circuit-level CNOT/hook/correlated error mechanisms. Its top docstring and thesis Ch. 6 say so.

### 5.9 Alpha sweep (stdout only, rerun in audit)

α=1.0: p=.03 conv .775, block .2250; p=.05 conv .359, block .6400.  
α=.875: .991/.0070; .887/.1100.  
α=.75: .989/.0090; .897/.0900.  
α=.625: .973/.0200; .872/.1120.  
α=.5: .950/.0440; .713/.2590.  
1,000 pooled shots per (α,p), seed 4242. The sweep supports using a normalised factor and shows α=1 is unsafe, but α=.75 is slightly better than .875 at p=.05 in this small run; the choice α=.875 is a reasonable prespecified operating point, not the unique optimum of that sweep.

---

## 6. Lean formal layer (source audit; not rebuilt here)

| Module | Declarations verified in source | Scope / evidence |
|---|---|---|
| `JasmineQEC/GF2.lean` | Definitions: `Vec`, `Mat`, `parity`, `rowDot`, `mulVec`, `transpose`, `mulMat`, `zeroMat`, `weight`, `xorVec` | Mathlib-free Bool kernel; definitions only. |
| `JasmineQEC/Hamming.lean` | `Hmat`, `Gmat`, `syndrome`, `decode`, ...; **theorems** `HG_transpose_zero` (T2), `hamming_single_error_correct` (T3; 16 codewords × 8 errors = 128 cases via `decide`) | Finite kernel proofs. |
| `JasmineQEC/Checker.lean` | `verifyCandidate H e s := decide (mulVec H e = s)`; **theorems** `verifyCandidate_sound` (T4a), `verifyCandidate_complete` (T4b), `filtered_output_consistent` | Universal checker statements, not a decoder. |
| `JasmineQEC/CSSCode.lean` | `CSSCode` structure with `orth : HX * HZᵀ = 0`; `syndromeX`, `syndromeZ`; `hammingParity`; `steane` (orth by `decide`) | `k=1,d=3` for Steane are names, not theorems. |
| `JasmineQEC/BB.lean` | Generic `matf`, `matf_mul`, `conv_comm`, `matf_comm`; `orthG72`, `orth72`, `HX72`, `HZ72`; `hx72_eq_spec`, `hz72_eq_spec`, `hx72_row_weight`, `hz72_row_weight`, `bb72`; `orthG144`, `orth144`, `HX144`, `HZ144`; `hx144_row_weight`, `hz144_row_weight`, `bb144` | Algebraic orthogonality via commuting convolution matrices; row weights 6; BB72 entrywise spec parity. No BB144 spec-parity theorem (omitted for compile time), no rank/k/distance. |
| `JasmineQEC/Bridge.lean` | `toZMod`, `boolVec`, `boolMat`, `toZMod_xor`, `toZMod_and`, `toZMod_decide_eq`, `toZMod_injective`, `toZMod_parity`; `rowDot_bridge`, `mulVec_bridge`, `syndromeX_bridge`, `syndromeZ_bridge` | Bool kernel ↔ ZMod2 relation for all matrices/vectors; matrix–matrix products not separately bridged. |
| `lean/CheckAxioms.lean` + CI | `#print axioms` for selected theorems; workflow fails if `sorryAx` appears; README states no `sorry`/`admit`, warnings-as-errors | The audit did not run `lake build`; no `.lake/build` artifacts. The reported local audit output is in thesis Ch. 7. |

**Not proved / not represented in Lean:** ranks (`30/66`), `k=12`, distances `6/12` (or Steane `d=3`), logical kernel/quotient, representatives/duals, GE-fill theorem as a Lean theorem, OSD-0, BP, noise model, logical failure vectors, lift/MI/burst/calibration/escalation/Rule C statistics, and total hardware qubit counts. The thesis Ch. 7/Lean README state these limits; older `docs/Consistency_vs_formal-quantum-computation.md` (dated 2026-12-25) predates the BB/Bridge additions and is stale on those points.

---

## 7. Mismatch register (claim/implementation discrepancies)

Severity: **H** = could change the meaning of a claim if left uncorrected; **M** = needs scoping/wording; **L** = presentation/rounding/maintenance.

| ID | Severity | Location | Finding and correction |
|---|---|---|---|
| M1 | H | Thesis Ch. 5 calibration definition vs `bb_joint_research.py:374-384` | The AUC in JSON is **not** `P(q_failed > q_successful)` for posterior q; it is a Mann–Whitney AUC of the **uncertainty score** `−|p_B−0.5|` against **Rule-B failure** `(p_B>0.5)!=truth`. State this explicitly; the current thesis Def. 5.1 wording and slide summary “AUC for failure prediction” should name the score and event. |
| M2 | H | Thesis Ch. 5, existing slide 9, `results_selective.json` vs `results_steps123.json` | There are **two different P3s**: `selective_routing.py` P3 is a global OSD label bit-replacement with Ew .063/.371/1.424; `canonical_selective_ruleC.py` Step 2 “SelLogical” is the restricted support-union cluster solver with Ew .0506/.3075/1.4288 and cluster sizes 87.6/95.4/103.7 vars. Thesis Ch. 5 text and slide 9's “P3 subset” card conflate them (the card's 0.307 vs 0.333 is Step 2, not `selective_routing` P3). Rename one policy and report separately. |
| M3 | H | Thesis Ch. 5/8, `summary.tex`, existing slide 9 subtitle & slide 11 | Escalation claims say “1.8–10.1%” while the table and JSON also contain **33.1% at p=.07**. Either scope the claim to p≤.05 or report 1.8/10.1/33.1%. Also, saying P2 “recovers full OSD” over all points includes the 33.1% point; at p=.07 P2 still equals P1 in block/Ew in the committed 1,600-shot run, but at high escalation fraction. |
| M4 | H | `summary.tex` / Ch. 8 RQ answer table; slide 9 subtitle | `AUC ≥ 0.97` is not true at BB144 p=.05: committed `AUC_failure=0.9660` (thesis Ch. 5 itself reports .966). Say `AUC 0.966–0.993 at p=.03–.05` or `≥0.96`. ECE ≤0.004 holds (.00166/.00401). |
| M5 | H | Ch. 4 Theorem/Def. + implementation; README / slide 8 language | Exact Rule B/C optimality is for the **exact posterior**. Implemented Rule B is a BP-LLR product approximation; implemented Rule C v2 is a 21-candidate projected flip-list surrogate in a greedy-reduced basis; initial Rule C is 48 sampled candidates. Do not write as if Rule C computes exact `P(c|s)`. The thesis remark mostly says this; keep it in every summary/slide and in the gap file. |
| M6 | H | Main thesis Ch. 3 basis wording vs `bb_joint_research.py:151-163` | Main study uses raw greedy independent reps from `Sector` (no stabiliser weight reduction); the **reduced** greedy basis is only used in `canonical_selective_ruleC.py` Step 1/2 and `rulec_scale.py`. Thesis Ch. 3 “Logical labels use the greedy weight-reduced representatives” and “scoped to greedy reduced basis” are inaccurate for the main table; say original greedy reps for main, reduced greedy reps for Step 1–3/Rule C v2. Neither is Bravyi’s published canonical basis. |
| M7 | H | Thesis Ch. 3 methodology vs `code/` grep | Ch. 3 claims “uncertainty quantification uses Wilson intervals, bootstrap resampling, and Bonferroni/Holm ... where applicable”; **none of these is implemented** in any script. Only exact McNemar is implemented (Rule C A vs C/B/Cmarg). Either implement or remove the claim; currently no CIs are reported in result JSONs. |
| M8 | H | Thesis Ch. 7 limitations, Ch. 8 limitations/future, `README`/`NEXT_PLAN` | Stale statements: Ch. 7/8 say Lean covers only Hamming/Steane/checker (omits BB72/BB144 orth/row weights/bridge); Ch. 8 F5 lists “BB instances ... bridge” as future though they exist in `lean/JasmineQEC/BB.lean` and `Bridge.lean`; `docs/Consistency_vs_formal-quantum-computation.md` still says “No BB code in Lean” / “no bridges”. Update to current scope: **present** BB instances/orth/row weights/BB72 spec/Bridge; **missing** rank/k, logical quotient, BB144 spec parity, decoders/noise/stats. |
| M9 | H | Ch. 3, Ch. 8, slide 7/11 causal wording | “caused by BP non-convergence”, “decoder-made”, “manufactures” overstate an observational decomposition. Evidence: high share of doubles in unconverged shots, rescue interventions reduce but do not eliminate doubles, and share remains 92–100% after rescue. Use “associated with / overwhelmingly originate from BP-unconverged shots” and “consistent with a common-cause decoder mechanism”; do not claim proven causation without an intervention isolating convergence. |
| M10 | H | Ch. 3 rank/4-cycle proof text vs `bb_check.py` | Ch. 2 says `bb_check.py` performs ranks, weights, and 4-cycle count. `bb_check.py` prints ranks, k, orth, row weights; the 4-cycle count is computed in `bb_joint_research.py:226-233` and stored in `results_joint.json` (`four_cycles_* = 0`). It is reproducible, but the claim about which script does it needs adjustment. |
| M11 | M | Thesis Ch. 5, slide 9 “P2 subset ~95/144” | Mean cluster sizes are 87.58/95.36/103.72 **variables** and 66.58/68.84/70.79 **rows** (of 144 variables; m=72 checks per sector) at p=.03/.05/.07. “~95/144” is only the p=.05 number; not local at any point (61–72% of variables). Fallback rates are 0, 0.000625, 0. |
| M12 | M | Ch. 5 “~2.7 ms/call”; slide 8/9 timings | Committed JSON timings are 2.10/2.18 ms (osd_subset) and 2.3987/2.5047/2.2786 ms (selective_routing) depending on run/p; no committed record of 2.7 ms. Timing is hardware/load-dependent; report range from the cited result file and machine, or omit single-point precision. |
| M13 | M | Slide 8 statistic | `p ≤ 1.5×10⁻⁵` is false by rounding at p=.03: exact `1.52587890625×10⁻⁵` is greater than `1.5×10⁻⁵`. Use `≤1.53×10⁻⁵` or `<1.6×10⁻⁵`; pooled p≈`1.58×10⁻⁴²`. |
| M14 | M | Slide 10 & thesis repeated-round comparisons | Mean lift 13.745 rounds to 13.7 at one decimal (not 13.8); committed values are 13.745 (BB144 R=4, .01) and 23.969 (BB72 R=6, .01). Slide 10 states 13.8/24.0, which mis-rounds 13.745. Use exact 13.745/23.969 or 13.7/24.0; no material claim change. |
| M15 | M | Ch. 5 P3 table / slide 9 | `selective_routing` P3 block failure at p=.03 is .01625 vs P0 .015625 (worse), Ew .063125 vs .084375 (better); at p=.05 block .07375 vs P0 .0975, Ew .370625 vs .49375, P1 .0575/.3325. Do not describe P3 as matching P1 on block; only Step 2 SelLogical matches/improves Ew at p=.05 in a separate run. |
| M16 | M | Ch. 7/Lean docs “six modules”; `CheckAxioms` coverage | There are six `JasmineQEC` modules plus root `JasmineQEC.lean`; `CheckAxioms.lean` does not print axioms for every lemma (e.g. some bridge corollaries and `hz144_row_weight`). The README wording “headline declarations” is accurate; “complete Lean theorem index” appendix should be checked against source if claiming exhaustive coverage. |
| M17 | M | Ch. 6 `BP convergence falls to 0.72–0.92` | Committed converged fractions range .95375 (BB72 R6 .01) down to .72 (BB144 R4 .02); the 0.72–0.92 range omits the BB72 .01 value .954 (and .9175 at BB144 .01 is just below .92). Say .72–.954 or list the four points. |
| M18 | M | Ch. 8 RQ2 summary `B ≤ A` | In the table `B ≤ A` is ambiguous/wrong for Ew where **A is better** (B Ew .079 vs A .069 at BB144 .03; .516 vs .489 at .05; .541 vs .510 at Rule C scale). Write “implemented Rule B does not beat Rule A on Ew” or `Ew_B ≥ Ew_A`. |
| M19 | L | README/proposal vs code | README says “NumPy/SciPy only” in some places and “NumPy/SciPy/Matplotlib” in others; `bb_joint_research.py` needs matplotlib. Proposal mentions Stim/`ldpc` and Wilson/bootstrap; those are future/not implemented. Keep “proposed” vs “implemented” separate. |
| M20 | L | `bb_joint_research.py:389` | Dead conditional `ovX[off] if label == "BB144" else ovX[off]`; main-study overlap correlation always uses X-sector overlap. The dedicated A3 holdout computes sector-specific pairs; document this difference. |
| M21 | L | `Consistency` date and README statuses | Consistency doc dated 2026-12-25 is stale for BB/Bridge and still says no Lean link; README status for Rule C v2 says “underpowered” while `NEXT_PLAN` and `results_rulec_scale` show the scale gate passed. Update status tables together, or cite dated snapshots. |
| M22 | M | `results_rulec_scale` validation statement | README/thesis say seed-equivalence at 300/sector was verified exactly; no `validation_first600` field is in committed `results_rulec_scale.json`. The code path exists for `RULEC_TRIALS_PER_SECTOR=300`; if this is to be cited as evidence, commit the validation output or rerun/record it. |
| M23 | M | Ch. 5 calibration table vs implementation | Ch. 5 text says “Rule B outputs per-logical probabilities q_j” but code's `q_i=sigmoid(tot_i)` are physical-bit pseudo-posteriors; logical `probsB` are the product formula. Distinguish `q_i` (physical) from `p_{B,j}` (logical) to avoid implying `q_j` is directly calibrated logical posterior. |
| M24 | M | Existing slide 4 / thesis contribution scoping | Slide 4 and README credit “Lean kernel checks” under “Exact computation” broadly; Lean checks are algebraic/checker only. Keep “Lean kernel checks” scoped to Hamming/Steane/BB checks, not to experiments. |
| M25 | L | `space_time_phenomenological.py:123` printing | Print uses `pd={pm}` (typo) while JSON stores `pd` and `pm` correctly; console output labels pd with pm value when they differ. Current runs use pd=pm so no numerical effect, but fix if reusing with asymmetric rates. |

No mismatch above invalidates the core empirical artifacts, but M1–M9 should be fixed in any manuscript/slide text before it is presented as final. This audit preserves the repository files untouched and records these corrections for the new deliverables.

---

## 8. What the repository supports, and what it does not

**Supported (with the caveats above):**

- BB72/BB144 are constructed from the stated polynomials; ranks 30/66, `k=12`, orthogonality, row weight 6, and 4-cycle count 0 are reproducible finite checks.
- Under i.i.d. per-sector bit-flip noise, with own BP+GE/OSD decoding and the selected logical basis, failures are strongly correlated: BB144 p=.03 main mean lift 78.2 (max 110.3), P(M≥2)=1.28% vs 0.21% independence null; most double-failure events are in BP-unconverged shots (96.9% in 5,000 shots; 96.7% in the 75,000-shot converged-count run).
- OSD-0 on unconverged shots reduces block failure and rescues 50.7%/33.8% of GE-failed unconverged shots at p=.03/.05, while the share of doubles remaining unconverged-origin stays ≥92%; this is an intervention consistent with the decomposition, not proof of sole causation.
- Rule C v2 (21-candidate projected flip list, reduced basis) lowers BB144 block failure relative to Rule A at p=.03/.05/.07 in 6,000 pooled shots per point, with exact paired McNemar p = 1.53e-5, 1.20e-19, 2.69e-19; the absolute gain is small. Rule A/the 1-candidate point equals the A baseline by construction.
- Rule B's approximate per-logical probabilities have low ECE and high failure-prediction AUC on BB144 at p=.03/.05 (ECE .0017/.0040, AUC .9927/.9660 on the uncertainty score); that supports shot-level routing on BP non-convergence (P2) at p≤.05 (1.8%/10.1% escalation), not an exact-posterior claim.
- Repeated-round phenomenological proxy results exist for BB72 R=6 and BB144 R=4 at two rates; bursts persist within that proxy.
- Lean source contains the listed algebraic/checker proofs, with the stated scope limits; no Lean proof covers experiments.

**Not supported / not present:**

- No circuit-level DEM, hook-error, or hardware-calibrated claim; no `stim`/`ldpc` execution; no total hardware qubit estimate.
- No code-distance computation/proof; no canonical Bravyi logical basis; no reference-decoder latency/accuracy comparison; no exact Rule C posterior; no certified truncation error.
- No Wilson/bootstrap CIs or multiple-comparison corrections; no Brier/log-loss; no automated Python tests or result-diff regression.
- No formalization of ranks/k, logical quotient/duals, BB144 spec parity, decoder/noise, or statistical claims in Lean.

These limits, and the prioritized programme in `NEXT_PLAN.md` / thesis Ch. 8, are mapped to the six completion categories in `completion_and_future_work.md`.
