# Slide-by-Slide Technical Companion

*Joint Logical Decisions in Bivariate Bicycle Blocks* — a reading guide for Jasmine Sultana's M.Tech dissertation presentation.

## The argument in one minute

A bivariate bicycle (BB) code block stores 12 logical qubits, but decoder evaluations usually record only whether the block passed or failed. This thesis asks what that single bit hides: whether logical failures occur together, why they occur, which decision rule is optimal under which loss, whether soft posteriors can route decoding effort, and whether the phenomena survive repeated noisy syndrome rounds. The answer combines conventional optimality theorems, large fixed-seed simulations, and a Lean 4 layer that machine-checks the algebraic checker foundation.

## Key vocabulary

- **BB72 / BB144:** qLDPC codes with parameters $[[72,12,6]]$ and $[[144,12,12]]$; each block encodes $k=12$ logical qubits with weight-6 checks.
- **Logical failure vector $F$:** $F_j=1$ if logical qubit $j$ is decoded incorrectly; $M=\sum_j F_j$ is the number of wrong logicals in a shot. Block failure means $M\ge1$.
- **Lift:** $\mathrm{lift}_{ij}=\Pr(F_i=F_j=1)/(p_i p_j)$. Independence gives lift $1$; larger values indicate co-occurring failures.
- **Rules A/B/C:** three ways to turn decoder evidence into a logical decision — physical candidate (A), per-logical marginal (B), and joint logical-class MAP (C).

---

## Slide 1 — Title

**Message:** The dissertation is about *joint* logical decisions in BB blocks, not another threshold number.

**What to explain:** The four themes on the title slide map to the four research questions: failure bursts, decision rules, calibration and selective escalation, and repeated rounds plus a formally verified $\mathbb{F}_2$ layer. Keep the opening short: introduce the candidate, supervisor, department, and the question behind the work.

**Transition:** “A BB block carries 12 logical qubits; conventional evaluation compresses that to one pass/fail bit. That compression is where the problem starts.”

---

## Slide 2 — I. Introduction to the Problem

**Message:** Block-level pass/fail hides the joint structure of logical failures.

**Technical readout:** One BB block contains 12 logical qubits. In an illustrative failed shot with $M=4$, conventional evaluation records only $\text{block failure}=[M\ge1]$. The hidden objects are $M$, the per-logical indicators $\{F_j\}$, and pairwise lift, which measures whether failures co-occur more often than independence predicts.

The codes studied are BB72 $[[72,12,6]]$ and BB144 $[[144,12,12]]$ [1]. Joint structure matters for reliability estimates, posterior trust, decoder design, and where extra decoding effort is spent. The slide closes with the research problem: how do the 12 logical failures co-occur, why, and how should a decoder decide jointly?

**Transition:** “Before answering that, it helps to see what the literature already gives us and what it leaves open.”

---

## Slide 3 — II. Literature Review and Research Gap

**Message:** BB codes and practical qLDPC decoders are established; joint logical-level evaluation is the missing layer.

**Technical readout:** Three strands frame the work:

1. **Quantum LDPC and BB codes:** Bravyi *et al.* introduced BB72/BB144 with high thresholds and low overhead [1]; Panteleev–Kalachev developed asymptotically good qLDPC constructions [2].
2. **Practical decoders:** BP with ordered-statistics decoding [3], soft-information decoding [4], the `ldpc` toolkit [5], localized statistics decoding [6], and Stim simulation [7] show how decoders are built and tested.
3. **Calibration and formal methods:** probabilistic calibration analysis [8], Lean 4 [9], and Mathlib [10] supply evaluation and verification tools.

The gap box connects the literature to the four research questions: block pass/fail hides joint failures (G1/RQ1); the physical, marginal, and joint-MAP rules have not been compared under matching losses (G2/RQ2); posterior calibration for selective routing is untested (G3/RQ3); repeated-round persistence and a machine-checked checker layer are missing (G4/RQ4 and Lean).

**Transition:** “Those gaps become four concrete questions and a single reproducible framework.”

---

## Slide 4 — III. Motivation and Research Questions

**Message:** If logical failures are correlated, independent models are unsafe and the decision rule must match the loss.

**Technical readout:** The motivation has three parts: reliability (independent-failure models may understate block risk), decision quality (block loss and expected wrong logicals demand different rules), and efficiency (calibrated posteriors might route OSD-0 only to hard shots). The scope is BB72/BB144 under per-sector bit-flip noise at $p\in\{0.03,0.05,0.07,0.09\}$, with a fixed-seed reproducible pipeline.

State the four questions cleanly:

- **RQ1 — bursts:** Do the 12 logical failures co-occur beyond independence, and what is the mechanism?
- **RQ2 — decision rules:** Which rule — A, B, or C — is optimal under which loss?
- **RQ3 — calibration and routing:** Are per-logical posteriors calibrated enough to route decoding effort?
- **RQ4 — repeated rounds:** Does the structure survive repeated syndrome rounds with measurement errors?

**Transition:** “Here is the pipeline used to answer all four.”

---

## Slide 5 — IV. Proposed Framework for Solving the Questions

**Message:** The framework separates proofs, exact computation, and empirical findings, and fixes the simulation protocol.

**Technical readout:** Each sector sees independent bit-flip noise. Decoding uses normalised Min-Sum BP ($\alpha=0.875$, 30 iterations), Gaussian-elimination (GE) fill to obtain a syndrome-consistent error, logical readout $\hat c\in\mathbb F_2^{12}$ through dual supports, and OSD-0 as a stronger re-solve used either always or selectively.

The evidence discipline is important: conventional theorems are proved in the thesis; exact finite computations are reproducible certificates checked by the Lean kernel; empirical findings are scoped to fixed seeds and stated operating points. Main runs use 3,000 trials per sector per point, decomposition runs 2,500, converged-only analysis reaches 75,000 shots, and Rule C uses 6,000 shots per point with a 21-candidate OSD list. Seeds are 20261224 (main) and 777 (holdout); the Lean layer is `JasmineQEC` on Lean/Mathlib v4.35.0.

**Transition:** “The first output is a clean theoretical statement of which rule is optimal under which loss.”

---

## Slide 6 — V. Theoretical Results and Analysis: Decision-Rule Optimality

**Message:** Optimality is loss-specific: Rule B for expected wrong, Rule C for block loss; Rule A can differ through degeneracy.

**Technical readout:** Every decoder produces a logical class $\hat c\in\mathbb F_2^{12}$, but different losses are possible:

- **Rule A (physical candidate):** take the GE-filled BP hard decision $\hat e_A$ and read its logical class. It targets a physical representative loss $[\hat e\ne e]$ and ignores that many physical errors can lie in the same logical class.
- **Rule B (marginal):** choose each logical bit by its marginal, $\hat c_{B,j}=1\iff\Pr(c_j=1\mid s)>\tfrac12$. This minimises expected Hamming loss, $\mathrm{Ew}=\mathbb E\sum_j[\hat c_j\ne c_j]$.
- **Rule C (joint class MAP):** choose $\hat c_C=\arg\max_c\Pr(c\mid s)$, which minimises block loss $[\hat c\ne c]$.

The degeneracy example makes A and C differ: for $k=1$ and $p=0.3$, let logical class 0 contain one weight-1 error and class 1 contain three weight-2 errors. Then class 1 has posterior ratio $3p/(1-p)=1.29>1$, so Rule C selects class 1, while physical MAP selects the single weight-1 representative in class 0.

Two caveats belong on the slide: the optimality theorems assume the **exact** posterior; practical rules use BP/OSD approximations, so approximation quality may bind. Separately, the Lean layer checks the GF(2), Hamming(7,4,3), sound/complete checker, CSS/Steane, and BB-orthogonality algebra with no `sorryAx`; it does **not** formalise noise, posteriors, statistics, ranks, or distances.

**Transition:** “Theory tells us the rules; the experiments now test the code and the approximations.”

---

## Slide 7 — V-A. Experimental Results and Analysis: Failure Bursts

**Message:** BB144 failures burst strongly, and most doubles come from a small BP-unconverged minority.

**Technical readout:** At $p=0.03$ on BB144, the mean pairwise lift is 78.6, $\Pr(M\ge2)$ is 1.28% against 0.21% under the independence null, and a failed sector averages about 4.6 wrong logicals. The decomposition identifies the mechanism: 96.9% of double failures come from the 1.9% of shots where BP does not converge (95.2% at $p=0.05$). A 75,000-shot converged-only count confirms 96.7%. Conditional on failure, even converged shots can be multi-logical (32 of 35 at $p=0.03$), but unconvergence mainly determines how often failure occurs.

Robustness checks include random $\mathrm{GL}(12,\mathbb F)$ label mixing (lift 71.4, $\Pr(M\ge2)=1.40\%$) and a held-out seed; the observed tail reaches $M=9$. The overlap-based geometry predictor failed held-out transfer ($R^2=-16.6$ and $-70.6$) and was dropped. OSD rescue on unconverged shots recovers 50.7% / 33.8% of GE failures at $p=0.03$ / $0.05$, yet 92–100% of doubles remain unconverged-origin: escalation reduces damage but does not abolish the burst mechanism.

**Transition:** “If bursts are common-cause failures, the next question is whether the final decision rule itself can be improved.”

---

## Slide 8 — V-B. Experimental Results and Analysis: Rule C Evaluation

**Message:** Joint-class Rule C gives a small but statistically established block-failure gain; Rule B’s BP approximation is the binding issue, not its theorem.

**Technical readout:** At $10\times$ scale (6,000 shots per point, 21-candidate OSD list), BB144 block failure under A $\to$ C$_{\mathrm{joint}}$ falls from 0.0165 to 0.0137 at $p=0.03$, from 0.0990 to 0.0877 at $p=0.05$, and from 0.3462 to 0.3332 at $p=0.07$. McNemar tests are significant at every point ($p\le1.5\times10^{-5}$); pooled across points, $b=169$, $c=6$, $p\approx1.6\times10^{-42}$.

The candidate-budget curve is monotone at $p=0.05$: 0.0990 at 1 candidate, 0.0942 at 4, 0.0922 at 6, 0.0895 at 11, and 0.0877 at 21. The 1-candidate point reproduces Rule A exactly, which is a useful implementation check. The absolute gain is modest, and Rule B does not beat Rule A on expected wrong in the good regime because the BP factorised marginal approximation—not Theorem B—is binding.

**Transition:** “Posteriors are approximate, but are they calibrated enough to route extra decoding effort?”

---

## Slide 9 — V-C. Experimental Results and Analysis: Calibration and Escalation

**Message:** On BB144 in the routing regime, posteriors are calibrated and failure-predictive; triggering OSD-0 on BP non-convergence captures the always-OSD gain cheaply.

**Technical readout:** Rule B posteriors on BB144 have ECE/AUC of $0.002/0.993$ at $p=0.03$, $0.004/0.966$ at $p=0.05$, and $0.009/0.900$ at $p=0.07$. Thus a predicted 90% is wrong about 10% of the time in the routing regime, and failure ranking is near-perfect. BB72 at $p=0.03$ calibrates less well ($0.011/0.795$) and is reported as-is.

The escalation policies are: P0 = GE fill always; P1 = OSD-0 always; P2 = OSD-0 only on BP-unconverged shots. P2 matches P1 on block failure and expected wrong at every point while escalating only 1.8%, 10.1%, and 33.1% of shots at $p=0.03,0.05,0.07$. The logical-level P3 subset matches expected wrong at $p=0.05$ (0.307 vs 0.333) but its subproblems average about 95 of 144 variables, so it is not yet a genuinely local solver. The remedy-bound box repeats the key limit: OSD rescue halves GE damage at low $p$, but bursts still remain.

**Transition:** “All of this used single-round syndrome extraction. Does the phenomenon survive noisy measurements across rounds?”

---

## Slide 10 — V-D. Experimental Results and Analysis: Repeated Rounds

**Message:** In a space–time phenomenological proxy, repeated noisy rounds raise failure and lower BP convergence, while burst structure persists.

**Technical readout:** The model is deliberately a proxy: $R=4$–$6$ rounds, fresh data errors at rate $p_d$, and measurement flips at rate $p_m$, with detectors built from consecutive measurement differences. For BB144 ($R=4$), accumulated block failure rises from 0.0775 to 0.2683 when $p_d=p_m$ goes from 0.01 to 0.02, while BP convergence falls from 0.917 to 0.720; mean lift remains 13.8 at 0.01. For BB72 ($R=6$), block failure rises from 0.0437 to 0.1956 and BP convergence falls from 0.954 to 0.821; lift is 24.0.

The scope statement matters: this is **not** a circuit-level result. Stim detector error models with hook errors and correlated fault mechanisms are future work, and no circuit-level claim is made from these numbers.

**Transition:** “That completes the four research questions; the conclusion separates what is established from what remains next.”

---

## Slide 11 — VI. Conclusion and Future Work

**Message:** Evaluate BB decoders on joint logical statistics, match the rule to the loss, and escalate on BP non-convergence.

**Technical readout:** The four answers are: (RQ1) bursts are real and largely decoder-made — 96.9% of BB144 doubles at $p=0.03$ come from the 1.9% unconverged shots; (RQ2) B is Bayes-optimal for expected wrong and C for block loss, with C’s gain small but established at $10\times$ scale; (RQ3) calibration supports cheap shot-level routing at 1.8–10.1% escalation; (RQ4 and Lean) bursts persist in the noisy-round proxy, and `JasmineQEC` checks the GF(2)/Hamming/checker/CSS/BB algebra with no `sorryAx`, while excluding noise, ranks, and distances.

Priorities are: circuit-level validation with Stim DEMs; canonical basis and reference `ldpc` decoder comparisons at matched budgets/latency; a genuinely local selective solver targeting $\le40\%$ subproblem size at $\ge90\%$ of OSD gain (or an honest negative); and Lean extensions for ranks/$k$, logical quotients/duals, and a small-$k$ decoding specification.

**Transition:** “The references on the final slide give the selected literature behind these claims.”

---

## Slide 12 — References and Acknowledgements

**Message:** Close on the sources and the people.

**Technical readout:** The slide lists ten selected references, grouped implicitly by the three literature strands: BB/qLDPC codes [1–2], practical decoding and simulation [3–7], and calibration/formal methods [8–10]. The full bibliography is in the dissertation. The closing panel says **Thank You** and invites questions and discussion.

---

## Three points to keep straight while presenting

1. **Theorem vs implementation:** Rule B is Bayes-optimal only for the exact posterior; with BP-approximated marginals it does not beat Rule A on expected wrong in the tested regime. Say this explicitly when discussing RQ2.
2. **Scope of the burst number:** 96.9% of doubles from 1.9% unconverged shots is the BB144 $p=0.03$ result; BB72 has a larger converged component, and $p=0.05$ gives 10.4% unconverged shots. Do not generalise the number without its setting.
3. **Scope of RQ4 and Lean:** RQ4 is a phenomenological space–time proxy, not a circuit-level result; `JasmineQEC` formalises the algebraic checker layer, not noise, posteriors, statistics, ranks, or distances.
