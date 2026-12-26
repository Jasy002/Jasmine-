# Next Plan — Jasmine's Joint-Logical BB Research

*Independent direction (no dependency on any other thesis). Ordered by value/feasibility. Items 1–3 are executable now or on a desktop; item 4 is the publication gate.*

## Phase A — Canonical basis & robustness closure (now, NumPy)
1. **Bravyi canonical logical operators:** extract published logical operator basis for [[144,12,12]] from Bravyi et al. supplement; rerun headline per-logical stats (rates, lift, burst) in that basis. *Gate: per-logical claims invariant in sign/magnitude vs greedy-reduced basis, or explicitly basis-scoped.*
2. **Converged-only correlation table with counts:** report lift/burst separately for converged-wrong shots with raw double-event counts (current low-p converged subsets are count-starved — increase trials at p=0.03–0.04 until ≥30 converged double events, or state bound). **DONE 2026-12-26 (`code/converged_overlap.py`): BB144 p=0.03 reached 32 converged doubles at 75,000 shots (share from unconverged 96.7%; 32/35 converged failures multi-logical — converged lift values ill-conditioned at rates ~2e-4, report counts); p=0.04: 35 @25k; p=0.05: 40 @10k.**
3. **Overlap predictor held-out test:** fit lift ~ overlap on BB72, predict BB144 (and reverse); report out-of-sample r. *Gate: predictor survives transfer or is dropped to "weak/no predictor" claim.* **DONE 2026-12-26: gate FAILED — held-out R²=-16.6 (72→144) and -70.6 (144→72); BB144 Spearman 0.07. Predictor dropped to weak/no-predictor. Results: `results/results_converged_overlap.json`.**

## Phase B — Decision-rule validation at scale (now, NumPy)
4. **Rule C v2 at 10× trials:** OSD-list joint aggregation, multi-p (0.03/0.05/0.07), paired McNemar per p + pooled, candidate-count vs accuracy curves. *Gate: Cjoint/Cmarg beats A on its declared loss with p<0.05 at ≥2 points, at matched candidate budget.* **DONE 2026-12-26 (`code/rulec_scale.py`, 3,000/sector, seed 7771; 300/sector equivalence run reproduces original Step 3 exactly): gate passed at all 3 points — Cjoint McNemar p=1.5e-05 / 1.2e-19 / 2.7e-19, pooled p≈1.6e-42; budget curves monotone, B0≡A exactly. Results: `results/results_rulec_scale.json`; thesis Ch.4 updated.**
5. **True per-logical selective solver v2:** replace support-union clusters (currently ~95/144 vars — barely local) with LSD-style region growing seeded by uncertain logicals; measure subproblem size + accuracy. *Gate: mean subproblem ≤40% of global at ≥90% of OSD gain, or honest negative result.*
6. **Exact small-k ground truth:** small HGP/surface control where coset posterior is enumerable — validate Rule C estimator calibration against exact.
7. **Lean BB formalisation:** BB72 instance as `CSSCode` (algebraic orth via convolution commutation, entrywise Python-spec parity, row weights) **DONE 2026-12-26 (`lean/JasmineQEC/BB.lean`, axioms standard-only)**. **BB144 instance + Bool↔ZMod 2 `mulVec` bridge lemma DONE 2026-12-26 (`BB.bb144`: algebraic orth + row weights, generic lemmas reused; `JasmineQEC.Bridge.mulVec_bridge` for all matrices/vectors; BB144 spec-parity theorem omitted for compile time).** Remaining: rank/k theorems, logical reps/duals in Lean, BB144 spec parity.

## Phase C — Circuit-level (desktop, critical path)
7. **Stim DEM pipeline:** BB144 memory circuits (R rounds), DEM sampling → same logical framework (DEM parity/logical matrices). Rerun: decomposition, lift/burst, A/B/C headlines. Add hook-hyperedge attribution: fraction of bursts whose fault mechanisms flip ≥2 logical observables.
8. **Reference decoders:** `ldpc` BP+OSD-0/1 and BP+LSD on desktop; matched-budget tables (single-call median/p99 latency + op counts). *Stim/ldpc have no Termux/aarch64 builds (verified) — desktop only.*

## Phase D — Paper assembly
9. **Draft from existing results** (structure in `docs/Colleague_Proposal_v2...md` §8): formalism + loss definitions → decomposition finding → decision rules → calibration → space-time proxy → circuit extension.
10. **Venue targeting:** workshop/short paper after Phase B; Q1 journal (*Quantum* / *PRX Quantum* / *Nature Communications*) only after Phase C circuit data + LSD comparator. Re-run novelty searches (Frontier, PPPS, adaptive escalation preprints) before submission and date-stamp the search.

## Risks & fallbacks (pre-agreed)
- Rule C gain evaporates at scale → paper becomes decomposition + negative-result decision-rule study (still publishable as evaluation science).
- Circuit DEMs show no burst persistence → RQ4 answered negatively with CIs; phenomenological claims scoped accordingly.
- Canonical basis changes per-logical rankings → report basis-invariant quantities (block failure, burst existence, posterior entropy) as headlines, per-logical as basis-scoped.
