# Speaker Script — Joint Logical Decisions in Bivariate Bicycle Blocks

**Jasmine Sultana · M.Tech dissertation defense · 12 slides**

This is a full spoken script for the deck in `main.pdf` / `main.pptx` — about 2,300
words, which runs **16–18 minutes** at a calm pace of roughly 130–140 words per minute.
The bracketed notes in italics are stage directions for you, not lines to read aloud.
Slide 6 is the longest section. If your slot is 15 minutes, shorten the literature
lists on slides 3 and 5 and the degeneracy example on slide 6 — do not cut the
results on slides 7–9.

---

## Slide 1 — Title

**Time:** ~0:45 · **Cue:** *Joint logical decisions, not another threshold number.*

> Good morning, respected members of the examination board. My name is Jasmine Sultana,
> and this is my M.Tech dissertation defense. My dissertation is titled *Joint Logical
> Decisions in Bivariate Bicycle Blocks: Failure Bursts, Decision Rules, Calibration, and
> a Formally Verified F₂ Layer.* My supervisor is Dr. Soamdeep Singha, Department of
> Computer Science, Vidyasagar University.
>
> In this work I study not only whether a quantum memory block fails, but how its logical
> failures occur together, and how the decoder should decide when it is given a syndrome.
> I will present four research questions and the evidence that answers them.

---

## Slide 2 — I. Introduction to the Problem

**Time:** ~1:30 · **Cue:** *One pass/fail bit hides twelve logical qubits.*

> Let me begin with the problem. The two codes in this study are BB72, with parameters
> 72 physical qubits, 12 logical qubits and distance 6, and BB144, with 144 physical,
> 12 logical and distance 12. Both are bivariate bicycle codes and are leading candidates
> for low-overhead quantum memory. Each block stores twelve logical qubits.
>
> But a conventional evaluation records a shot as one bit: block failure — did at least
> one logical qubit come out wrong? Look at the example on the left. In this illustrative
> shot, four logical qubits are wrong: M equals 4. Yet the standard evaluation records
> only one bit, failure — the same as if M were 1. What that bit hides is M, the number
> of wrong logicals; the individual failure indicators F-j; and pairwise lift, which
> compares how often two logical failures occur together with what independence predicts.
>
> That hidden joint structure matters for reliability estimates, for trusting decoder
> posteriors, for decoder design, and for where we spend extra decoding effort. So the
> research problem is this: how do the twelve logical failures of a BB block co-occur,
> why do they occur, and how should a decoder turn syndrome evidence into a joint logical
> decision?

---

## Slide 3 — II. Literature Review and Research Gap

**Time:** ~1:10 · **Cue:** *Codes and decoders exist; joint logical evaluation is missing.*

> Prior work falls into three strands. First, quantum LDPC codes: Bravyi and colleagues
> introduced BB72 and BB144 with high thresholds and low overhead, and Panteleev and
> Kalachev showed asymptotically good qLDPC constructions. These establish the codes.
> Second, practical qLDPC decoders: belief propagation with ordered-statistics decoding,
> soft-information decoding, the `ldpc` toolkit, localized statistics decoding, and Stim
> simulation. These establish how decoders are built and tested. Third, calibration
> analysis and formal methods: probabilistic calibration, Lean 4, and Mathlib; Lean lets
> us machine-check finite algebraic statements.
>
> Putting these strands together leaves four gaps. G1: block pass/fail hides joint failure
> structure. G2: the physical, marginal and joint-MAP rules have not been compared under
> matching losses. G3: calibration of per-logical posteriors for selective routing is
> untested. And G4: repeated-round persistence on BB codes and a machine-checked checker
> layer are both missing. These four gaps become the four research questions.

---

## Slide 4 — III. Motivation and Research Questions

**Time:** ~1:10 · **Cue:** *Different losses demand different rules.*

> Why do these questions matter? For three reasons. Reliability: if logical failures are
> correlated, independent-failure models can understate block risk. Decision quality:
> block loss and expected wrong logicals are different objectives, and they demand
> different decision rules. Efficiency: if the per-logical posteriors are trustworthy, we
> can send expensive OSD-0 decoding only to the shots that need it.
>
> The scope is BB72 and BB144 under per-sector bit-flip noise at p equal to 0.03, 0.05,
> 0.07 and 0.09, with a fixed-seed reproducible pipeline. This gives four questions.
> RQ1: do the twelve logical failures co-occur beyond independence, and what is the
> mechanism? RQ2: which final rule — physical candidate A, marginal B, or joint class
> MAP C — is optimal, and under which loss? RQ3: are per-logical posteriors calibrated
> enough to predict failure and route effort selectively? RQ4: does this joint failure
> structure survive repeated syndrome rounds with measurement errors?

---

## Slide 5 — IV. Proposed Framework for Solving the Questions

**Time:** ~1:35 · **Cue:** *Three claim types: theorem, exact computation, empirical finding.*

> Here is the framework used to answer all four questions. The X and Z sectors are
> decoded independently under per-sector bit-flip noise. The decoder has four stages.
> First, syndrome belief propagation: normalised min-sum, with alpha equal to 0.875 and
> 30 iterations. Second, Gaussian-elimination fill, which always returns a
> syndrome-consistent error estimate. Third, logical readout, mapping that estimate to a
> logical class in F-two-to-the-twelve through the dual supports. Fourth, an optional
> OSD-0 fallback: a stronger re-solve, used either always or only when BP does not
> converge.
>
> I also want to stress the evidence discipline. Every claim is one of three types: a
> theorem, with a full proof in the thesis; an exact finite computation, reproducible and
> certified by the Lean kernel; or an empirical finding, fixed-seed, exactly rerunnable,
> and scoped to its model and operating point. The main runs use 3,000 trials per sector
> per point; the decomposition runs use 2,500; the converged-only analysis reaches 75,000
> shots; and the Rule C evaluation uses 6,000 shots per point with a 21-candidate OSD
> list. Seeds are 20261224 for the main runs and 777 for the holdout. The Lean layer is
> `JasmineQEC` on Lean with Mathlib v4.35.0.

---

## Slide 6 — V. Theoretical Results and Analysis: Decision-Rule Optimality

**Time:** ~2:25 · **Cue:** *Rule B for expected wrong, Rule C for block loss, Rule A can differ through degeneracy.*

> Now to the theory. Every decoder produces a logical class, c-hat, in F-two-to-the-twelve,
> but there are three ways to turn decoder evidence into that class.
>
> Rule A, the physical candidate, takes the GE-filled BP hard decision and reads its
> logical class. It is optimal for the physical representative loss — is the error
> estimate itself right? — but it ignores degeneracy: many physical errors belong to the
> same logical class.
>
> Rule B chooses each logical bit from its marginal: bit j is one if and only if the
> probability that c-j is one given the syndrome is greater than one half. Because the
> expected number of wrong logicals is a sum over coordinates, the problem decouples, and
> Rule B is Bayes-optimal for expected wrong logicals.
>
> Rule C chooses the logical class with the largest joint posterior — the class MAP rule.
> It is Bayes-optimal for block loss, and we implement it by summing candidate posteriors
> over the OSD list, grouped by logical class.
>
> *[Point to the degeneracy box.]* Why can A and C differ? Here is a small example. With
> one logical qubit and p = 0.3, class zero contains one weight-one error, while class
> one contains three weight-two errors. Each weight-two error has posterior p times
> one-minus-p, so class one has posterior ratio 3p over one-minus-p, which is 1.29,
> greater than one. So Rule C chooses class one, while physical MAP chooses the single
> weight-one error in class zero.
>
> Two caveats. First, the optimality theorems assume the exact posterior; in practice we
> use BP and OSD approximations, so approximation quality can bind — and for Rule B we
> will see exactly that. Second, the Lean library `JasmineQEC` checks the GF(2),
> Hamming(7,4,3), sound-and-complete checker, CSS and Steane, and BB-orthogonality
> algebra, with no `sorry` and no extra axioms. It does not formalise noise, posteriors,
> statistics, ranks or distances.

---

## Slide 7 — V-A. Experimental Results and Analysis: Failure Bursts

**Time:** ~2:00 · **Cue:** *Bursts are real; 96.9% of doubles come from the 1.9% unconverged shots.*

> RQ1 asks whether logical failures burst. The headline is BB144 at p = 0.03. The mean
> pairwise lift is 78.6 — independence would give 1. The probability of two or more wrong
> logicals is 1.28%, against 0.21% under the independence null, about a sixfold excess. A
> failed sector averages about 4.7 wrong logicals, and the observed tail reaches nine.
>
> *[Point to the first panel.]* The first panel shows the burst distribution against the
> independence null. *[Point to the second panel.]* The second panel shows the
> decomposition, which gives the mechanism: 96.9% of double failures come from the 1.9%
> of shots where BP does not converge. At p = 0.05 the same pattern holds: 95.2% of
> doubles come from the 10.4% unconverged shots. A larger 75,000-shot run, sized to
> accumulate 30 converged double events, confirms the unconverged share at 96.7%.
>
> I want to be precise here: converged shots can also fail jointly — in that 75,000-shot
> run, 32 of the 35 converged failures at p = 0.03 were multi-logical — but unconvergence
> mainly determines how often failure occurs. The effect is robust. With random
> GL(12, F) label mixing, the mean lift is 71.4 and the double-failure rate is 1.40%. A
> held-out seed agrees. An overlap-based geometry predictor failed to transfer, with
> R-squared of minus 16.6 and minus 70.6, so we dropped it. OSD rescue recovers 50.7% at
> p = 0.03 and 33.8% at p = 0.05 of GE-failed unconverged shots — and yet 92 to 100% of
> doubles remain unconverged-origin. Escalation reduces damage, but it does not abolish
> the burst mechanism.

---

## Slide 8 — V-B. Experimental Results and Analysis: Rule C Evaluation

**Time:** ~1:40 · **Cue:** *Small absolute gain, statistically established; Rule B's approximation is what binds.*

> RQ2 asks whether we can do better than Rule A. The figure shows block failure on BB144
> at ten times the main scale — 6,000 shots per point, with a 21-candidate OSD list.
> Moving from Rule A to joint-class Rule C, block failure falls from 0.0165 to 0.0137 at
> p = 0.03; from 0.0990 to 0.0877 at p = 0.05; and from 0.3462 to 0.3332 at p = 0.07.
>
> McNemar's test is significant at every point, with the smallest p-value around
> 1.5 times 10 to the minus 5. Pooled across points, 169 discordant pairs favour C and
> only 6 favour A, giving a p-value of about 1.6 times 10 to the minus 42.
>
> *[Point to the candidate-budget curve.]* The candidate-budget curve at p = 0.05 is
> monotone: block failure falls from 0.0990 with one candidate, to 0.0942 at four, 0.0922
> at six, 0.0895 at eleven, and 0.0877 at twenty-one candidates. The one-candidate point
> reproduces Rule A exactly, which is a useful implementation check.
>
> Two honest qualifications. First, the absolute gain is small; the largest lever is
> still the hard shots. Second, Rule B did not beat Rule A on expected wrong logicals in
> the good regime. That does not contradict Theorem B: the theorem is about the exact
> posterior, and here the factorised BP marginal approximation is the binding constraint,
> not the optimality statement.

---

## Slide 9 — V-C. Experimental Results and Analysis: Calibration and Escalation

**Time:** ~1:40 · **Cue:** *Calibrated posteriors let us route OSD only to non-converged shots.*

> RQ3 asks whether the posteriors are trustworthy enough to route work. On BB144, the
> Rule B per-logical posteriors are well calibrated and strongly failure-predictive. ECE
> and AUC are 0.002 and 0.993 at p = 0.03; 0.004 and 0.966 at p = 0.05; and 0.009 and
> 0.900 at p = 0.07. So in this routing regime, a predicted 90% is wrong about 10% of the
> time — that is what the reliability diagram shows. On BB72 at p = 0.03, calibration is
> weaker, 0.011 and 0.795, and we report that as it is.
>
> *[Point to the table.]* The table compares three policies. P0 runs GE only. P1 runs
> OSD-0 always. P2 runs OSD-0 only on BP-unconverged shots, and matches always-OSD P1 on
> both block failure and expected wrong logicals at every point. The cost is small:
> escalation is needed on only 1.8% of shots at p = 0.03, 10.1% at p = 0.05, and 33.1%
> at p = 0.07. A logical-level policy, P3, matched expected wrong at p = 0.05 — 0.307
> against 0.333 — but its subproblems average about 95 of 144 variables, so it is not yet
> a genuinely local solver.
>
> Finally, the remedy bound: OSD rescues 50.7% and 33.8% of GE failures at p = 0.03 and
> 0.05, yet 92 to 100% of doubles remain unconverged-origin. Escalation reduces the
> damage; it does not abolish bursts.

---

## Slide 10 — V-D. Experimental Results and Analysis: Repeated Rounds

**Time:** ~1:15 · **Cue:** *A proxy, not a circuit-level result — and say so explicitly.*

> RQ4 asks whether the structure survives repeated rounds. We deliberately use a
> space–time phenomenological proxy: four rounds for BB144 and six for BB72, fresh data
> errors at rate p-d, measurement flips at rate p-m, and detectors formed from consecutive
> measurement differences.
>
> As expected, the problem becomes harder. For BB144 with four rounds, as p-d equals p-m
> goes from 0.01 to 0.02, accumulated block failure rises from 0.0775 to 0.2683, while BP
> convergence falls from 0.917 to 0.720. The mean lift at the lower point is 13.8. For
> BB72 with six rounds, block failure rises from 0.0437 to 0.1956 and convergence falls
> from 0.954 to 0.821; its mean lift is 24.0. So the joint failure structure persists, and
> BP becomes less reliable.
>
> The scope matters: this is not a circuit-level result. We have not simulated hook errors
> or correlated circuit faults; Stim detector error models for those are future work, and
> no circuit-level claim is made from these numbers.

---

## Slide 11 — VI. Conclusion and Future Work

**Time:** ~1:45 · **Cue:** *Four answers, then four next steps.*

> To conclude, the thesis gives four answers. First, bursts are real and largely
> decoder-made: 96.9% of BB144 double failures at p = 0.03 come from the 1.9% unconverged
> shots, so independent-failure models are unsafe. Second, the optimal rule depends on
> the loss: Rule B is Bayes-optimal for expected wrong logicals and Rule C for block
> loss; Rule C's gain is small but statistically established at ten times the main
> scale, with pooled p about 1.6 times 10 to the minus 42. Third, calibration supports
> cheap shot-level routing: escalating on BP non-convergence matches always-OSD,
> triggering on only 1.8% and 10.1% of shots at p = 0.03 and 0.05, and 33.1% at
> p = 0.07. Fourth, the burst structure persists in the noisy-round proxy, and
> `JasmineQEC` machine-checks the GF(2), Hamming, checker, CSS and BB algebra with no
> `sorry` and no extra axioms — though not noise, ranks or distances.
>
> The next steps follow from the limits: circuit-level validation with Stim detector
> error models, including hook errors and correlated faults; comparison with
> canonical-basis and reference `ldpc` BP+OSD and LSD decoders at matched budgets and
> latency; a genuinely local selective solver targeting at most 40% subproblem size for
> at least 90% of the OSD gain — or an honest negative; and Lean extensions for ranks and
> k, logical quotients and duals, and a small-k decoding specification.

---

## Slide 12 — References and Acknowledgements

**Time:** ~0:30 · **Cue:** *Thank the people, then invite questions.*

> These are ten selected references behind the work, grouped into the qLDPC codes,
> practical decoders, and calibration and formal-methods tools. The full bibliography is
> in the dissertation. I sincerely thank my supervisor, Dr. Soamdeep Singha, the
> Department of Computer Science at Vidyasagar University, and the examination board for
> their time.
>
> Thank you — I would be happy to take your questions.

---

## Before you present: three wording points

The script follows the committed data where the slide text is slightly looser:

1. **Slide 8:** the slide says `p ≤ 1.5×10⁻⁵`; the smallest McNemar p-value is actually
   about `1.53×10⁻⁵`. The script says "around 1.5 × 10⁻⁵". Consider changing the slide
   badge to `p ≤ 1.6×10⁻⁵` for strict accuracy.
2. **Slide 9 and Slide 11:** "1.8–10.1%" is the escalation range for p = 0.03–0.05 only;
   at p = 0.07 the rate is 33.1%. The script names all three. Consider adding
   "(33.1% at p = 0.07)" to the slide wording.
3. **Slide 10:** mean lift at BB144, R = 4 is 13.745 in `results_spacetime.json`, which
   rounds to 13.7 at one decimal; the slide shows 13.8. Either value is close enough
   for speech, but the slide could be corrected to 13.7 or "≈14".
