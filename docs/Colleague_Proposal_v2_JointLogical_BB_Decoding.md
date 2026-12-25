# Research Proposal v2 (Colleague — NEW direction, supersedes sliding-window draft)

## Joint Logical-Coset Decision-Making and Inter-Logical Failure Correlations in Multi-Logical Bivariate Bicycle Blocks

**Proposed for:** [Colleague Name], M.Tech, Department of Computer Science, Vidyasagar University (supervisor to be confirmed)
**Interrelation with Sarfaraj Khan's thesis:** Same BB/HGP codes, Stim DEMs, `ldpc` BP+OSD baseline and laptop Monte Carlo harness. Sarfaraj improves *generation of the physical error candidate* (faster than BP+OSD post-processing, phenomenological-first). This proposal changes what happens *after* a physical candidate exists: how the 12 logical qubits in one BB block are jointly decided, and whether their failures are correlated. Shared repo, disjoint research questions (§7).

### Abstract

Bivariate Bicycle blocks encode k=12 logical qubits in one block ([[72,12,6]], [[144,12,12]]), yet decoders are almost universally scored by a single number — block failure (any logical wrong) — and deliver one hard physical-error estimate per shot. Two questions are then hidden. **(1) Decision rule:** BP+OSD returns the most likely *physical* error; the most likely *logical class* (coset-summed, degeneracy-aware) and the per-logical *marginal* decisions are different outputs that can disagree, and they optimise different losses (block success vs. expected number of wrong logicals). Which rule should a machine that uses the 12 logicals *independently* actually use? **(2) Correlation:** Are the 12 logical failures independent, or do they burst together on specific logical pairs — predictable from logical-operator support overlap / code automorphisms? If failures are correlated, block-LER-only benchmarking misstates the risk of running logical qubits in parallel; if per-logical posteriors are calibrated, extra decoding effort can be routed *per logical qubit* rather than per shot. Searches of arXiv (Dec 2026) for "joint logical", "correlated logical", "simultaneous logical" and "logical failure correlation" in decoding returned no relevant prior work; soft-output *surface-code* decoders (Meister et al. 2024), whole-shot logical-gap post-selection for BB codes (PPPS, Nov 2026), and Frontier-decoder coset-posterior approximations (Jun 2026) are the nearest neighbours and are treated as boundaries, not claimed territory (§8). This project delivers: (i) the first pairwise/burst correlation map of logical failures for BB blocks under phenomenological and circuit-level DEM noise, tested against a logical-overlap predictor; (ii) a controlled comparison of physical-MAP vs per-logical-marginal vs joint-logical-MAP decision rules at *identical* physical decoding cost; (iii) per-logical posterior calibration and a selective-escalation policy. All on a laptop via Stim/`ldpc`.

## 1. Problem Statement

A [[144,12,12]] block is not one logical qubit; it is twelve, sharing one syndrome, one decoder call, and overlapping logical-operator supports. Current benchmarking collapses this to "block failed / block succeeded." That hides three practically important effects:

1. **Loss mismatch.** A decoder returning the single most probable physical error (BP+OSD) implicitly optimises joint block success. A workload using the 12 logicals as independent resources (e.g. parallel magic-state factories, independent logical data registers) cares about the *expected count* of wrong logicals and per-logical marginals — a different Bayes decision rule. Degeneracy (many physical errors per logical class) makes physical-MAP ≠ logical-MAP in general.
2. **Correlation risk.** If logical failures co-occur in bursts on specific pairs, then P(at least one failure) cannot be inferred from per-logical rates by independence, and *simultaneous* use of correlated logical pairs carries hidden joint risk. No published failure-covariance map exists for BB blocks.
3. **Granularity of effort.** Escalation policies in the literature re-decode whole shots. A per-logical posterior would allow spending extra OSD/post-processing budget only on the logicals that are actually uncertain in that shot.

## 2. Research Questions

- **RQ1 (Correlation):** In BB blocks, are per-logical failures independent? Measure pairwise lift P(fail_j | fail_i)/P(fail_j), mutual information, and burst-size distribution P(m simultaneous failures). Is pairwise correlation predicted by logical-operator support overlap |supp(L_i) ∩ supp(L_j)|, shared-check structure, or automorphism orbits?
- **RQ2 (Decision rule):** At identical physical-candidate generation cost, how do (A) BP+OSD hard candidate, (B) per-logical marginal MAP (from BP LLRs aggregated along logical supports), and (C) joint logical-class MAP (candidate-list coset aggregation, §4) differ in per-logical LER, block LER, and E[#wrong logicals]? How often do they disagree, and who is right when they do?
- **RQ3 (Calibration & routing):** Are per-logical posteriors calibrated (reliability curves, AUC for failure prediction)? Can a per-logical selective-escalation policy (extra OSD order / Sarfaraj's local heuristic triggered only for logicals with posterior in an uncertainty band) recover most of the higher-order-OSD gain at a fraction of its mean cost?
- **RQ4 (Noise-model transfer):** Do correlation structure and rule rankings persist from phenomenological noise to circuit-level Stim DEMs (hook/correlated faults), or is correlation a circuit artefact?

## 3. Objectives

1. **Per-logical benchmark harness.** Extend the shared Stim/`ldpc` repo to record, per shot, the full k-bit logical failure vector (not just block failure) for BB [[72,12,6]] and [[144,12,12]] (X and Z bases separately), phenomenological first, circuit-level DEM second. Validate against published block-level curves (Bravyi et al. 2024).
2. **Correlation map + overlap predictor.** Compute pairwise lift/MI and burst distributions with bootstrap CIs; regress correlation on logical-support overlap features; test on HGP codes with smaller k as a structural control.
3. **Decision-rule comparison (A/B guaranteed, C stretch).** Implement rules A and B on identical BP runs; implement C via candidate-list coset aggregation (OSD-order-1 candidate enumeration in code-capacity runs; perturbed-BP candidate diversity in DEM runs), with truncation error reported. Report the three loss metrics above under both use-models (all-12-needed vs independent use).
4. **Calibration and per-logical routing.** Reliability/AUC per logical; selective escalation policy; mean extra cost vs. accuracy recovered, relative to whole-shot escalation (the published granularity).
5. **Joint-pipeline stretch (with Sarfaraj).** Feed Sarfaraj's lightweight post-processor candidates into rule C aggregation; report combined latency–accuracy. Contingent on both Phase-4 baselines.

## 4. Methodology

- **Codes/data:** BB [[72,12,6]], [[144,12,12]] (k=12 both — the multi-logical regime); one small-k HGP control from Sarfaraj's baseline set. Logical observables/supports extracted from code matrices (Stim DEM logical columns for circuit runs; explicit logical operator basis in code-capacity runs). Basis alignment between decoder logicals and true observables verified by noiseless-shot unit tests (mandatory first milestone — logical labelling bugs are the main correctness risk).
- **Physical decoding (shared, unchanged):** `ldpc` BP (LLR Min-Sum/Sum-Product per repo config) + OSD-0 as rule-A candidate generator. This project adds *no* new physical decoder.
- **Rule B (marginal):** For each logical observable L (support S, parity = XOR of corrected bits on S), combine BP posterior LLRs on S under a stated independence approximation to get P(logical flip); threshold 0.5. Approximation error is measured, not hidden (calibration, RQ3).
- **Rule C (joint, stretch):** Build a candidate list (OSD flips / perturbed BP restarts), weight each candidate by its DEM/code-capacity prior log-probability, group candidates by 12-bit logical label, sum weights per label (truncated coset mass), take argmax label (joint) or per-bit weighted majority (marginal-from-list). Report list-size vs. accuracy; fall back to A/B comparison if list quality is insufficient — stated as a pre-registered fallback, not a failure mode discovered post hoc.
- **Statistics:** Per-logical and block LER with Wilson CIs; pairwise lift with bootstrap CIs and multiple-comparison control across the 66 pairs; burst distribution vs. independent-binomial null; trial counts sized for the *per-logical* rates (smaller than block rate — more failures = better statistics than block-only studies at same cost).
- **Feasibility guardrails:** Phenomenological [[72,12,6]] first (guaranteed deliverable); [[144,12,12]] circuit-DEM only if DEM size × trials fits laptop memory/time measured in Phase 1; sample counts and CIs reported honestly.

## 5. Phased 12-Month Plan

| Phase | Months | Core milestones | Deliverable |
|---|---|---|---|
| 1. Per-logical harness | 1–3 | Logical labelling unit tests; per-shot failure-vector recording; reproduce Bravyi block curves | Validated harness (shared repo) |
| 2. Correlation science | 4–6 | Pairwise lift/MI, burst distribution, overlap regression; HGP control | Correlation map (RQ1) — thesis core result 1 |
| 3. Decision rules | 7–9 | Rules A/B on identical runs; disagreement analysis; rule C prototype | Rule comparison under both use-models (RQ2) — core result 2 |
| 4. Calibration & routing | 10–11 | Reliability/AUC; per-logical selective escalation vs whole-shot | Routing policy + cost accounting (RQ3, RQ4 circuit runs) |
| 5. Joint pipeline + thesis | 12+ | Sarfaraj candidates into rule C (stretch) | Dissertation; joint note if results warrant |

## 6. Expected Outcomes and Limitations

**Expected:** (i) a reproducible per-logical failure dataset + correlation map for BB blocks (either clustered pairs with a structural predictor, or a well-measured independence/negative result — both are findings); (ii) quantified loss-mismatch between physical-MAP and logical decision rules, with guidance for independent-logical workloads; (iii) calibrated per-logical posteriors and a routing policy with measured cost saving. **Limitations:** laptop scale (small/medium BB instances, moderate trial counts); rule C is list-truncated (not exact coset sums — Frontier-style exact DP is cited, not reimplemented); independence approximation in rule B measured via calibration; logical-labelling correctness is verified by unit tests but remains the top implementation risk; novelty is scoped per §8 and must be re-checked against late-2026 preprints before submission.

## 7. Non-overlap with Sarfaraj Khan's Thesis

| Dimension | Sarfaraj | Colleague (this proposal) |
|---|---|---|
| Layer | Physical candidate generation (faster post-BP processing) | Logical decision/aggregation above the physical candidate |
| Output scored | Block FER of the physical decoder | Per-logical LER, E[#wrong], burst distribution, pairwise lift |
| BP/OSD changes | Yes — new post-processing heuristic | ✦ None — BP+OSD frozen as shared baseline |
| Noise emphasis | Phenomenological primary | Phenomenological → circuit DEM transfer (RQ4) |
| Neural | Quantized neural BP (exploratory) | ✦ None |
| Joint artifact | His candidates feed rule C (stretch, Obj. 5) | His correlation-aware routing uses her posteriors (stretch) |

## 8. Novelty Position (searched Dec 2026, arXiv API)

**Claimed new:** pairwise/burst inter-logical failure-correlation analysis for multi-logical BB blocks and its structural predictor (logical-support overlap); head-to-head physical-MAP vs marginal vs joint-logical decision rules under explicit loss models at fixed physical cost; per-logical (not per-shot) selective escalation using logical posteriors.
**Nearest prior art (explicitly not claimed):** Meister, Pattison & Preskill 2024 — soft-output decoders for the *surface* code (k=1 patch, no inter-logical structure); Kim et al. 2025/26 PPPS — whole-shot logical-gap post-selection on BB codes (reject shot, does not compare decision rules or analyse pairwise failures); Leverrier & Urbanke 2026 Frontier decoder — approximate coset-posterior DP for decoding accuracy (tool/citation, not reimplemented); Wang & Coveney 2026 — per-shot adaptive OSD escalation by decoder disagreement (routing granularity = shot, not logical).
**Pre-submission duty:** re-run these searches (incl. Scopus/Scholar) — this area produced multiple deeply relevant preprints in Oct–Dec 2026 alone.

## 9. Q1 Literature

1. Bravyi et al. 2024, "High-threshold and low-overhead fault-tolerant quantum memory," *Nature* — BB codes, circuit-level benchmarks.
2. Breuckmann & Eberhardt 2021, "Quantum Low-Density Parity-Check Codes," *PRX Quantum* 2, 040101 — review, logical-operator formalism.
3. Panteleev & Kalachev 2021, "Degenerate Quantum LDPC Codes With Good Finite Length Performance," *Quantum* 5, 585 — degeneracy + BP+OSD (shared baseline).
4. Hillmann et al. 2025, "Localized statistics decoding…," *Nature Communications* 16, 8214 — LSD (candidate diversity source).
5. Higgott et al. 2023, "Improved decoding of circuit noise…," *Physical Review X* 13, 031007 — circuit-noise decoding standards.
6. Gidney 2021, "Stim: a fast stabilizer circuit simulator," *Quantum* 5, 497 — DEM/logical-observable generation.
7. Raveendran & Vasić 2021, "Trapping Sets of Quantum LDPC Codes," *Quantum* 5, 562 — failure-mode taxonomy (physical level; this project is the logical level).

## 10. Extensions (post-thesis)

- Per-logical post-selection integrated with whole-shot PPPS-style rejection (partial acceptance: keep confident logicals, replay/retry only flagged ones in a factory setting).
- Correlation-aware scheduling of simultaneous logical operations on correlated pairs.
- Exact small-k coset enumeration on HGP controls to validate list-truncated rule C.

## 11. Institutional Alignment

Complements Sarfaraj's proposal under the National Quantum Mission decoding theme: his thesis makes one physical decoding call cheaper; this one makes the *logical interpretation* of that call correct for multi-logical workloads. Transferable skills: statistical inference over structured (homological) outputs, calibration, and reproducible simulation science.
