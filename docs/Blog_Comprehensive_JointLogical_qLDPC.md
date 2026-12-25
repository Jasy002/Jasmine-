# Twelve Logicals, One Syndrome: A Naive-to-Expert Guide to the Layer Above the Decoder

*Why the next important question in quantum error correction is not "what physical error happened?" but "how should twelve logical qubits be decided, trusted, and scheduled — together?" Every term defined at three levels: everyday analogy, physical intuition, and the formal statement.*

---

## 1. The one-paragraph version

A quantum computer stores information in fragile physical qubits. An error-correcting code spreads each logical qubit across many physical ones and repeatedly measures **syndromes** — clues about what went wrong, without looking at the data. A **decoder** reads the clues and guesses the error. Modern **qLDPC** codes (especially **Bivariate Bicycle** codes) pack **12 logical qubits into one block of 144 physical qubits**. Almost all decoder research stops at the physical guess and scores itself by one number: did *any* of the twelve logicals get corrupted ("block failure")?

This blog is about the layer nobody benchmarks: **joint decision-making over the 12 logicals, and whether their failures are correlated.** Naive picture, physical picture, formal picture — then why it matters, then how it grows into a PhD.

## 2. The vocabulary, level by level

### 2.1 Qubit, physical error, logical qubit

- **Naive:** A classical bit is a coin that is heads or tails. A qubit is a coin spinning in the air — it carries both possibilities at once, which is exactly why it's powerful and exactly why it breaks.
- **Physical intuition:** A physical qubit undergoes random Pauli flips (bit-flip X, phase-flip Z, or both Y) from gate faults, measurement faults, idle decoherence, crosstalk. One flip on one physical qubit destroys *unprotected* quantum information.
- **Formal:** A physical error is a tensor product of Paulis, equivalently (in stabilizer formalism) a binary symplectic vector. Up to phase, errors live in 𝔽₂²ⁿ.

A **logical qubit** is not a device; it is a *pattern* across many physical qubits, chosen so that any error of weight below the code distance d is in principle correctable, and no error of weight < d acts as a nontrivial logical operator.

### 2.2 Syndrome and stabilisers

- **Naive:** Inspectors who may look at *relationships* between coins but are forbidden from looking at the coin itself. If an inspector's relationship is violated, you learn *something* went wrong — never the secret you're protecting.
- **Physical intuition:** Each stabiliser is a multi-qubit parity that should return +1 (even) in the absence of errors. Measuring all stabilisers gives the **syndrome**: a bitstring of violated checks. A single-qubit error flips exactly the checks that anticommute with it — its "footprint."
- **Formal:** For a CSS code, syndrome s = (H_X·e_Z , H_Z·e_X) over 𝔽₂, with H_X H_Zᵀ = 0. Measurement outcomes reveal the error's coset-relevant information while revealing nothing about the encoded logical state (that's the Knill–Laflamme condition in action).

### 2.3 Code parameters [[n, k, d]] and qLDPC / BB codes

- **Naive:** [[144,12,12]] reads: **144** physical coins protect **12** secret messages, and any vandal who flips fewer than **12** coins cannot silently rewrite a secret undetectably; fewer than 6 flips are always fixable in principle.
- **Physical intuition:** n = block size (hardware cost), k = logicals per block (throughput — why high-rate codes win), d = distance (error suppression per added qubit). qLDPC = each check touches only a few qubits (*low-density*), so syndrome extraction stays local-ish and decoders stay fast. BB codes are built from polynomials over 𝔽₂[x,y]/(xˡ−1, yᵐ−1); the +1 in "weight-6 checks" and the quotient-ring structure give them translation symmetry (**automorphisms**) — a symmetry we will test predictions against later.
- **Formal:** An [[n,k,d]] stabiliser code has 2^(n−k) syndromes for 2^k logical classes per sector. Distance = min weight of a Pauli commuting with all stabilisers but acting nontrivially on the logical space.

### 2.4 Decoder, belief propagation (BP), OSD, degeneracy

- **Naive:** A detective who sees footprints (syndrome) and must name the burglar (error). Some burglar patterns are *equivalent* — different culprits with identical footprints and identical effect on the secret. The detective only needs the right equivalence class.
- **Physical intuition:** **BP** is gossip on the Tanner graph: variable nodes (suspect qubits) and check nodes (inspectors) pass probabilities back and forth, each check enforcing parity. It is fast and linear-time, but quantum Tanner graphs have unavoidable short cycles, and **degeneracy** — many errors, same syndrome, same logical effect — splits probability mass and can stall BP in **trapping sets** (local configurations where messages oscillate and never converge).
- **Formal:** BP approximates marginals P(e_i | s) under a tree-like factor-graph approximation. **OSD** (ordered statistics decoding) rescues stalled cases: rank variables by BP reliability, Gaussian-eliminate the most reliable basis over 𝔽₂, enumerate flips, pick the most likely syndrome-consistent error. Cost grows ~O(n³) in elimination — the latency problem Sarfaraj Khan's thesis attacks.

**Degeneracy, formally:** errors e and e′ are degenerate if e+e′ is a stabiliser (in the stabiliser group). They produce identical syndromes and identical logical action. The decoder's real target is never e itself — it is the **coset** e·S (all errors equivalent to e modulo stabilisers), here called the **logical class**.

### 2.5 Logical operators, supports, cosets — the three objects this blog is about

- **Naive:** The secret message has twelve digits. A *logical operator* is a recipe that reads (or flips) one digit using many physical coins. Two errors are in the same **coset** if they flip exactly the same digits.
- **Physical intuition:** Each logical qubit j has representative operators L̄_j^X, L̄_j^Z with **supports** supp(L_j) ⊆ {1..n} (the physical qubits they act on). Supports of different logicals *overlap* — they share physical qubits and checks. That overlap is the seed of correlation (§2.7).
- **Formal:** Logical classes form the quotient vector space 𝔽₂^(2k) (k bits for X-sector, k for Z). A syndrome s defines a posterior over these 2^k classes: P(class | s). Everything below is about how to *decide* from that posterior, and how failures of its coordinates co-vary.

### 2.6 Three decision rules, three different losses

This is the optimisation heart of the matter, and it's a pure decision-theory point disguised as quantum engineering.

- **Rule A — Physical MAP (what BP+OSD does today).** Output the single most likely physical error ê = argmax_e P(e|s); read off its logical class. *Naive:* name the single most likely burglar. *Loss it (implicitly) optimises:* probability that the *entire* physical guess is exactly right — a loss nobody actually cares about, because degenerate equivalents are fine.
- **Rule B — Per-logical marginal MAP.** For each logical j separately, output 1 iff P(class_j = 1 | s) > ½. *Naive:* vote on each secret digit separately. *Optimises:* expected number of wrong logicals, E[#wrong] (Hamming loss) — the right loss when the 12 logicals are used as independent resources.
- **Rule C — Joint logical MAP.** Output ĉ = argmax_c P(class = c | s), summing probability over all physical errors in each coset. *Naive:* name the most likely *pattern of all twelve digits* (equivalence-aware). *Optimises:* block success probability, P(all 12 correct) (0–1 loss) — the right loss when an algorithm needs the whole block correct.

**They genuinely disagree.** Tiny example, k=2: P(00)=0.30, P(01)=0.05, P(10)=0.29, P(11)=0.36. Joint MAP = 11 (36% block success). Marginals: bit 1 is 1 with prob 0.65, bit 2 is 1 with prob 0.41 → marginal rule outputs **10**, giving higher expected correct logicals but lower block-success probability (29%). Neither is "wrong" — they answer different questions. *Today's field mostly doesn't ask the question.*

- **Physical intuition:** degeneracy is why physical-MAP ≠ logical-MAP: the single most likely physical error may sit in a coset whose *total* mass is small (one fat error vs. many thin equivalents).
- **Formal:** Rules A/B/C are Bayes estimators under 0–1-on-e, Hamming, and 0–1-on-c losses respectively. Computing C exactly costs a sum over 2^k classes × coset sizes — feasible truncated via candidate lists for k=12, an open problem at k=60+ (Thrust 2 of the PhD roadmap).

### 2.7 Correlation, lift, mutual information, bursts

- **Naive:** If two secret digits are usually corrupted one at a time, failures are independent. If they tend to be corrupted *together*, running both at once is riskier than the individual rates suggest.
- **Physical intuition:** Logical supports overlap (§2.5). A weight-w fault pattern concentrated on supp(L_i) ∩ supp(L_j) can flip both logicals while leaving others intact; a trapping set straddling shared checks does the same at decoder level. Translation symmetry (automorphisms) maps some logical pairs onto others, so correlations should come in *equal orbits* — a sharp, testable prediction.
- **Formal:** Let F_j ∈ {0,1} be failure of logical j in a shot. Independence: P(F_i=F_j=1) = P(F_i)P(F_j). **Lift** = P(F_j|F_i)/P(F_j) (1 = independent; 10 = tenfold enrichment). **Mutual information** I(F_i;F_j) in bits. **Burst distribution** P(m) = P(exactly m of k logicals fail), compared against the independent-binomial null. The scientific claim to test: lift_ij is predicted by overlap features — |supp L_i ∩ supp L_j|, shared-check counts, orbit membership.

Worked intuition: per-logical failure rate 1% each. Independence predicts double failures at 0.01% (1 in 10,000 shots). If you measure 0.1% (1 in 1,000) for a specific pair, lift = 10 — that pair must never be assumed independent in a parallel workload.

### 2.8 Noise models: phenomenological vs circuit-level, DEMs, hook errors

- **Phenomenological:** errors strike data qubits and measurements independently, with a tidy per-round rate p. *Naive:* rain falls uniformly on the whole city.
- **Circuit-level:** errors strike *gates* during syndrome extraction. A faulty ancilla halfway through measuring a weight-6 check spreads a correlated multi-qubit error onto data — a **hook error** — whose shape depends on CNOT ordering. Faults become **hyperedges**: one mechanism flipping several detectors and logicals at once.
- **Formal:** Stim compiles a circuit + noise model into a **detector error model (DEM)**: a list of fault mechanisms, each with probability, a detector-flip pattern, and a logical-observable-flip pattern. Decoding a DEM shot = matching its detector pattern to mechanisms. Hook hyperedges are precisely the mechanisms that can flip *two logicals coherently* — a candidate physical origin for RQ1 correlations, and the reason RQ4 (does correlation survive circuit noise?) is a real question, not a formality.

### 2.9 Soft output, calibration, post-selection

- **Soft output** = the decoder returns probabilities, not just a hard guess. *Naive:* "I'm 90% sure digit 3 is safe" vs. "digit 3 is safe."
- **Calibration** = when it says 90%, it's right 90% of the time (reliability curve on the diagonal). An uncalibrated 90% is decoration.
- **AUC** (for failure prediction): probability the decoder ranks a failed logical above a successful one. 0.5 = coin flip; 1.0 = perfect triage.
- **Post-selection, whole-shot (PPPS, 2026):** estimate the *logical gap* (posterior margin between best and runner-up classes among 2^k); reject the entire shot if margin is small. Effective — 50–75× LER reduction at ~1% rejection on BB codes — but discards 11 confident logicals because one is doubtful.
- **Per-logical partial acceptance (the proposal's systems idea):** keep confident logicals, replay/re-decode only flagged ones. Finer granularity, less waste — unstudied because per-logical posteriors for qLDPC were, until recently, unavailable.

### 2.10 Scaling: why k = 12 → 60 → 195 changes everything

- **Naive:** Deciding 12 coin flips jointly = 4,096 possibilities — enumerable. 60 flips = 10¹⁸ — hopeless exactly.
- **Physical intuition:** High-rate codes (BB gross, two-gross, mitten family) exist precisely to hold *many* logicals per block. Every proposed joint method must degrade gracefully: truncated candidate lists, sampled coset masses, per-logical approximations with measured error.
- **Formal:** Exact joint posterior = partition sums over cosets (tensor-network contraction / DP as in the Frontier decoder). The PhD-level problem: approximation schemes with *certifiable* error in the logical posterior, and decision rules whose loss guarantees survive truncation.

## 3. Why this direction is important — five concrete consequences

1. **Benchmarks may be answering the wrong question.** Block-LER assumes all-or-nothing use. Parallel logical workloads (magic-state factories, multiple data registers, parallel algorithms) lose value *per wrong logical*. A decoder optimal for block-LER can be suboptimal for expected-wrong-logicals at *identical* physical cost — free accuracy left on the table by changing only the final aggregation.
2. **Independence assumptions leak into resource estimates.** Every business-plan-style estimate ("10⁶ logical gates at 10⁻⁹ per gate needs X physical qubits") multiplies per-logical rates as if independent. If bursts exist, tail risk is understated — the classical analogue is correlated defaults in finance. Measuring lift/burst structure is measuring that tail.
3. **Degeneracy is the defining quantum feature — and it's currently wasted.** Classical coding has no degeneracy; quantum decoders that output a single physical MAP error ignore coset mass entirely. Logical-class aggregation is the principled fix, and k=12 blocks are the first practical regime where it can be measured exactly enough to matter.
4. **Granularity saves real compute.** Per-logical escalation (extra post-processing only where posterior is uncertain) attacks the same latency problem as Sarfaraj-style fast post-processing, from the opposite end: not cheaper per call, but *fewer expensive calls*, routed per logical.
5. **It scales in importance.** At k=1 (surface patch) none of this exists. At k=12 it's measurable. At k=195 it is the difference between knowing and guessing your machine's joint failure risk. Research programmes whose importance grows with the hardware roadmap are the ones worth a PhD.

## 4. The honest obstacles

- **Logical labelling correctness.** X/Z bases, observable ordering, stim DEM logical columns — a silent permutation bug invalidates everything. Hence Phase 1 unit tests, not hope.
- **Truncation honesty.** Rule C from candidate lists is an approximation; report list-size sensitivity, compare against exact small-k controls.
- **A closing window.** Frontier (coset DP), PPPS (logical-gap post-selection), soft-output surface decoders, per-shot adaptive escalation all appeared in 2024–2026. The defensible core is what none of them does: *pairwise correlation science + decision-rule loss comparison + per-logical granularity.* Re-verify novelty before submission; this field preprints monthly.
- **Scale.** Year-1 laptop work (k=12) is feasible; k=60+ needs GPU-class simulation and, ideally, a group with qLDPC infrastructure.

## 5. From Master's pilot to PhD programme

**Year 1 — Science:** correlation map + overlap predictor; A/B/C decision comparison; calibration. (The M.Tech proposal, complete on its own.)
**Year 2 — Algorithms:** scalable calibrated joint/per-logical soft decoding for large k, with approximation guarantees.
**Year 3 — Systems:** partial post-selection, correlation-aware scheduling of simultaneous logicals, corrected resource estimation.
**Year 4 — Co-design:** logical placement/partitioning that minimises burst risk; validation at scale and against hardware data.

Four thrusts, three to four papers, one thesis: *logical-level inference for high-rate qLDPC blocks.*

## 6. The one-sentence version

Physical decoders tell you which physical error most likely happened; **this direction asks what a machine with twelve logical qubits should actually believe, decide, and risk — and measures whether those twelve fail together.**

---

*Companions in the same folder: proposal v2 PDF ("Joint Logical-Coset Decision-Making and Inter-Logical Failure Correlations…"), the 24-paper Q1 Excel bibliography with DOI links, and the earlier short blog. Claim-check your novelty searches before submission — §8 of the proposal lists the live boundary papers.*
