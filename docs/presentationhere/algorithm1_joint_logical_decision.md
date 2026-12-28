# Algorithm 1: End-to-End Joint Logical Decision and Evaluation Pipeline

**Source-aligned specification for `Jasy002/Jasmine-` at commit `fe870f5a11e8b6fd176320e5e9620e43ccd96c80`.**  
The LaTeX version is `algorithm1_joint_logical_decision.tex` (standalone, one-page algorithm plus scope notes). This Markdown version mirrors that algorithm and records the exact implementation variants and claim boundary.

> **Claim boundary.** The pipeline is a **phenomenological, per-sector bit-flip** study with an own normalised Min-Sum BP + GE-fill/OSD-0 implementation. Rule B and Rule C are **approximations** to the exact Bayes rules; exact optimality applies only to the exact coset posterior. No circuit-level DEM, no `ldpc` reference decoder, and no distance computation is part of this algorithm. `n = 72/144` counts data qubits per block, not total hardware qubits.

## Inputs

| Symbol | Meaning | Repository value / evidence |
|---|---|---|
| `(ℓ, m)` | BB torus dimensions | `(6,6)` for BB72; `(12,6)` for BB144 (`build_bb`). |
| `A, B` | Gross-code polynomials over `F₂` | `A = x³ + y + y²`, `B = y³ + x + x²`. |
| `H_X, H_Z` | CSS check matrices | `H_X = [A | B]`, `H_Z = [Bᵀ | Aᵀ]`; `n = 2ℓm ∈ {72,144}`, `k = 12`. |
| `p` | Per-physical-bit flip probability | Main grid `{0.03, 0.05, 0.07, 0.09}`; several ablations use `.03/.05` or `.03/.05/.07`. |
| `N` | Simulated shots per sector and rate | Main study `3000` per sector (`6000` pooled X+Z); other scripts use `3000`, `800`, `500`, etc. |
| `seed` | NumPy RNG seed | Main `20261224`; holdout `777`; Rule C v2 `7771`; burst-fix `31415`; selective `555`; OSD subset `999`; space–time `60606`; α sweep `4242`. |
| `Σ` | Sector set | `{X, Z}`. For sector `σ`, detecting matrix `P_σ = H_{\barσ}`, opposite `Q_σ = H_σ` (`P_X = H_Z`, `P_Z = H_X`). |
| `R_σ, D_σ` | Greedy logical representatives and duals | `R_σ` in `ker P_σ` modulo `rowspan Q_σ`; `D_σ` satisfies `R_σ D_σᵀ = I_k`; logical class `c(e) = e D_σᵀ ∈ F₂^k`. |
| `R̃_σ, D̃_σ` | Optional greedy-reduced representatives and paired duals | `reduce_reps` + `dual_from_reduced` in `rulec_scale.py`/`canonical_selective_ruleC.py`; used for Rule C v2 and Step 1–3, **not** the published Bravyi canonical basis. |

## Parameters

| Parameter | Value | Meaning |
|---|---|---|
| BP iterations `I` | `30` | Fixed number of normalised Min-Sum iterations; no early stopping. |
| Normalisation `α` | `0.875` | Check-to-variable Min-Sum scaling. |
| Channel LLR `L0` | `log((1-p)/p)` | Prior LLR for physical bit flips. |
| BP hard decision | `T_i < 0` | Bit is 1 if total LLR is negative. |
| BP convergence `conv_t` | `1[P_σ h_t = s_t]` | Hard decision already syndrome-consistent; **not** message-change convergence. |
| Rule B clip `C` | `30` | `q_t = sigmoid(clip(T_t, -30, 30))`; `v_t = 1 - 2q_t`. |
| Threshold `τ` | `1/2` | Rule B bit label and Rule C marginal majority threshold. |
| Rule C v2 list | `L1 = 10`, `L2 = 5`, `|L_t| = 1 + 10 + C(5,2) = 21` | Base + single flips of 10 least-reliable variables + all pairs among 5 least-reliable variables. |
| Legacy sampled Rule C | `S = 48` | Main script at `p = 0.05` only; candidates sampled from `Bernoulli(q_t)`, not the 21-candidate flip list. |
| Calibration bins | `B_cal = 10` | Equal-width bins on `[0,1]`; last bin closed; pooled X/Z sectors and 12 logical coordinates. |
| Uncertainty interval | `(τ_lo, τ_hi) = (0.1, 0.9)` | P3 bit-hybrid trigger and Step 2 uncertain-logical trigger. |
| Budget prefixes | `1, 4, 6, 11, 21` candidates | `B0_base`, `B3`, `B5`, `B10`, `B10pairs21` in `rulec_scale.py` (`B10` is base + 10 single flips = 11 candidates; the full list adds all 10 pairs = 21). |

## Outputs

Per code and per rate `p`, the evaluation record contains:

- logical labels and failure vectors for each computed rule (`A`, `B`, `C_joint`, `C_marg`, optional `OSD`, `P2`, `P3`);
- per-logical failure rates, block failure, and expected wrong logicals (`Ew`);
- off-diagonal joint/lift matrix, empirical mutual-information matrix, observed burst PMF, and Poisson-binomial independence null;
- calibration diagnostics (`ECE` and the implemented uncertainty-score `AUC`);
- paired exact McNemar tests versus Rule A (per point and pooled where implemented) and candidate-budget curves;
- selective-escalation fractions and timings (for the selective/OSD scripts);
- metadata: rate, pooled shot count, seed, basis tag, convergence counts, and scope identifiers.

## Algorithm (source-aligned pseudocode)

```text
 1: for each BB instance (ℓ, m) in {(6,6), (12,6)} do
 2:     Build H_X, H_Z over F₂ with H_X H_Zᵀ = 0; verify
         k = n − rank(H_X) − rank(H_Z) = 12, row weight 6, four-cycle count 0
         (finite checks only; distances 6/12 are literature-cited, not computed).
 3:     for σ in {X, Z} do
 4:         P_σ ← H_{\barσ}; Q_σ ← H_σ          (P_X = H_Z, P_Z = H_X)
           R_σ ← greedy representatives in ker(P_σ) modulo rowspan(Q_σ)
           D_σ ← dual matrix with R_σ D_σᵀ = I_k;  c(e) ← e D_σᵀ ∈ F₂^k
 5:         Optional reduced basis:
           R̃_σ ← ReduceReps(R_σ, rows(Q_σ)); rebuild paired duals D̃_σ;
           tag every per-logical result with the chosen basis.
 6:     end for
 7:     for each p in P do
 8:         Initialise empty pooled collections F^r, P^B, C for rules
           r ∈ {A, B, C_joint, C_marg, ...}.
 9:         for σ in Σ do
10:             for t = 1, ..., N do
11:                 e_t ~ Bernoulli(p)^⊗n;  s_t ← P_σ e_t mod 2;  c_t ← e_t D_σᵀ
                   (physical error, syndrome, true logical class).
12:                 (h_t, T_t) ← BP(P_σ, s_t, p; I=30, α=0.875)
                   conv_t ← 1[P_σ h_t = s_t]
                   (hard decision and total LLRs; convergence = syndrome consistency).
13:                 ê^A_t ← GE-Fill(P_σ, s_t, h_t);  c^A_t ← ê^A_t D_σᵀ
                   (RREF completion with free bits from h_t; always syndrome-consistent).
14:                 q_t ← sigmoid(clip(T_t, -C, C));  v_t ← 1 − 2 q_t
15:                 for j = 1, ..., k do
16:                     p^B_{t,j} ← ½ (1 − ∏_{i ∈ supp(d_{σ,j})} v_{t,i})
                       c^B_{t,j} ← 1[p^B_{t,j} > τ]
                       (Rule B approximation; d_{σ,j} is row j of D_σ).
17:                 end for
18:                 if OSD-0 or an escalation/burst-rescue policy is enabled then
19:                     ê^OSD_t ← OSD0(P_σ, s_t, h_t, T_t);  c^OSD_t ← ê^OSD_t D_σᵀ
                       c^P2_t ← c^OSD_t if ¬conv_t, else c^A_t
                       (OSD-0: greedy independent pivot columns in ascending |T_t|;
                        non-pivots remain h_t. P1 uses c^OSD_t always.)
20:                 end if
21:                 if Rule C v2 is enabled (BB144, reduced basis) then
22:                     o_t ← ArgsortAscending(|T_t|)
                       L_t ← {h_t}
                             ∪ {h_t ⊕ e_i : i ∈ o_t[1:L1]}
                             ∪ {h_t ⊕ e_i ⊕ e_j : 1 ≤ i < j ≤ L2}
                       (least-reliable variables first; h_t is unprojected base; |L_t| = 21)
23:                     for each u in L_t do
24:                         û ← GE-Fill(P_σ, s_t, u);  ℓ_t(u) ← û D_σᵀ
                           ω_t(u) ← |û| log(p/(1−p))
25:                         w_t(u) ← exp(ω_t(u) − max_{u' ∈ L_t} ω_t(u'))
26:                     end for
27:                     W_t(c) ← Σ_{u ∈ L_t : ℓ_t(u)=c} w_t(u)
                       c^Cjoint_t ← argmax_c W_t(c)
28:                     (c^Cmarg_t)_j ← 1[Σ_u w_t(u) ℓ_t(u)_j > τ Σ_u w_t(u)]
                       for j = 1, ..., k
                 else if legacy sampled Rule C is enabled (main study, p = 0.05) then
                     Draw S = 48 candidates u^(s) ~ Bernoulli(q_t), GE-project and
                       label each; apply the same max-shifted weights and
                       C_joint / C_marg aggregation
                       (sampled finite-list approximation)
                 end if
29:                 if P3 bit-hybrid diagnostic is enabled then
30:                     (c^P3_t)_j ← (c^OSD_t)_j if τ_lo < p^B_{t,j} < τ_hi,
                       else (c^A_t)_j
                       (global OSD bits; not a local re-solve; no syndrome check on hybrid)
31:                 end if
32:                 For each computed rule r:
                       f^r_t ← 1[c^r_t ≠ c_t] ∈ {0,1}^k
                       append f^r_t to F^r and (p^B_t, c_t) to (P^B, C)
                       (logical failure vector; never assume its coordinates are independent)
33:             end for
34:         end for
35:         Pool X and Z records: F^r ∈ {0,1}^{N_tot × k},
           P^B ∈ [0,1]^{N_tot × k}, truths C; for full runs N_tot = 2N.
36:         for each computed rule r do
37:             p̂_j ← (1/N_tot) Σ_t F^r_{t,j}
               L̂_blk ← (1/N_tot) Σ_t 1[∃j : F^r_{t,j} = 1]
               Êw ← (1/N_tot) Σ_t Σ_j F^r_{t,j}
38:         end for
39:         For Rule A failure vectors:
               J_ij ← (1/N_tot) Σ_t F^A_{t,i} F^A_{t,j}
               λ_ij ← J_ij / (p̂^A_i p̂^A_j) for i ≠ j
               I_ij ← Σ_{a,b ∈ {0,1}} P̂_ij(a,b) log₂(P̂_ij(a,b)/(P̂_i(a) P̂_j(b)))
               (off-diagonal lift; empirical MI in bits per pair)
               M_t ← Σ_j F^A_{t,j}
               P̂_obs(m) ← (1/N_tot) Σ_t 1[M_t = m]
               P̂_null ← PoissonBinomial(p̂^A_1, ..., p̂^A_k)
               (independence baseline only)
40:         Bin pooled Rule B probabilities P^B_{t,j} and truths into B_cal = 10
             equal-width bins B_b on [0,1] (last bin closed):
               acc_b ← mean_{B_b} C_{t,j};  conf_b ← mean_{B_b} P^B_{t,j}
41:             ECE ← Σ_b (|B_b|/(N_tot k)) |acc_b − conf_b|
               s_{t,j} ← −|P^B_{t,j} − τ|
               y_{t,j} ← 1[(P^B_{t,j} > τ) ≠ C_{t,j}]
               AUC ← Mann–Whitney AUC of scores s against events y = 1
                      (ties contribute ½)
               (Rule-B failure, not a generic posterior-failure AUC)
42:         for each comparator r in {B, C_joint, C_marg} do
43:             b_r ← #{t : block_A(t) = 1, block_r(t) = 0}
               c_r ← #{t : block_A(t) = 0, block_r(t) = 1}
               p^McN_r ← two-sided exact McNemar/binomial p-value on the
                           b_r + c_r discordant shots
               (Rule C v2 budget curves reuse nested prefixes:
                1, 4, 6, 11, 21 candidates)
44:         end for
45:         esc_shot ← (1/N_tot) Σ_t 1[¬conv_t]
           esc_logical ← (1/(N_tot k)) Σ_{t,j} 1[τ_lo < P^B_{t,j} < τ_hi]
46:         Emit JSON record for this code and p with all rules, per-logical rates,
           matrices, burst PMFs, calibration, tests, escalation fractions, and timing.
47:     end for
48: end for
```

## Scope and implementation notes

1. **Rules B and C are approximations.** The Bayes-optimality statements for Rule B (expected Hamming loss) and Rule C (block 0–1 loss) in the thesis require the **exact coset posterior**. Implemented Rule B is a BP-total-LLR product; implemented Rule C v2 aggregates only the 21 projected candidates in the selected greedy-reduced basis. The legacy main-study Rule C instead samples `S = 48` candidates from `Bernoulli(q_t)`, GE-projects them, and applies the same max-shifted weighting; it is evaluated only at `p = 0.05` in 1,800 pooled shots, with no McNemar test or multi-rate evaluation.
2. **`n` is not total hardware qubits.** `n = 72` and `n = 144` are data qubits per BB code block. Code distances `6` and `12` are literature-cited and are not computed or proved in the repository; total ancilla/routing/hardware qubit counts are not modelled.
3. **Convergence definition.** `converged` means the BP hard decision already satisfies the syndrome equations; it is not a check that BP messages stopped changing. The BP always runs 30 iterations.
4. **Failure vectors are not independent.** `F^r_t` has 12 logical coordinates and is neither a physical-error vector nor a syndrome vector. No step assumes the 12 logical failures are independent; the Poisson-binomial law appears only as an independence null baseline.
5. **OSD-0, P2, and P3 are policy variants.** OSD-0 is optional and is not part of every Rule A/B run. P2 escalates to OSD-0 only when `¬conv_t`. P3 is a global-bit hybrid and is **not** a localized solve; the hybrid label is not syndrome-checked. Step 2's `SelLogical` restricted cluster solver is a separate pilot, not P3, and is not genuinely local (61–72% of variables).
6. **Metrics not implemented.** The thesis prose defines a Brier score, but no script computes it. Wilson intervals, bootstrap resampling, and Bonferroni/Holm multiple-comparison control are described in the thesis methodology but are absent from `code/`. Only the exact paired McNemar test is implemented, in `rulec_scale.py:mcnemar` (and pilot Step 3).
7. **No circuit-level or reference-decoder claim.** This algorithm specifies a phenomenological, per-sector bit-flip model. It does not use `stim`, `ldpc`, or `pymatching`; the repeated-round script is a phenomenological detector proxy, not circuit-level simulation.

## Mapping to repository evidence

| Algorithm part | Implementation evidence |
|---|---|
| BB construction, sectors, duals | `code/bb_joint_research.py`: `build_bb`, `Sector`, `gf2_rref_transform`, `dual_matrix`; `code/bb_check.py`. |
| BP, GE fill, Rule A/B, initial sampled Rule C | `code/bb_joint_research.py`: `bp_syndrome_batch`, `Sector.project_batch`, `run_code`; results in `results/results_joint.json`. |
| OSD-0 | `code/osd_subset.py`: `osd0_solve`, `run_subset`. |
| Rule C v2, budgets, McNemar | `code/rulec_scale.py`: `reduce_reps`, `dual_from_reduced`, `aggregate`, `mcnemar`; results in `results/results_rulec_scale.json`. |
| Selective P0–P3 | `code/selective_routing.py`; results in `results/results_selective.json`. |
| Step 2 restricted cluster | `code/canonical_selective_ruleC.py`: `solve_restricted`; results in `results/results_steps123.json`. |
| Burst-fix interventions | `code/burst_fix_experiment.py`; results in `results/results_burst_fix.json`. |
| Repeated-round proxy | `code/space_time_phenomenological.py`: `build_spacetime`, `bp_st_batch`; results in `results/results_spacetime.json`. |
| Formal layer (separate) | `lean/JasmineQEC/*.lean` and `lean/CheckAxioms.lean`; algebraic/checker properties only, no decoder/noise/statistics theorems. |
