# Study Checklist — Definitions & Equations for Joint-Logical qLDPC Research

*How to use: Tier 1 = must master before coding. Tier 2 = needed to implement the proposal. Tier 3 = PhD depth. Each item: simple meaning → equation → where you use it.*

---

## TIER 1 — Cannot skip (Weeks 1–3)

### A. Linear algebra over 𝔽₂ (the code's language)

| Term | Simple meaning | Key equation | Used for |
|---|---|---|---|
| Field 𝔽₂ | Arithmetic with only 0,1; addition = XOR | 1+1=0 (mod 2) | Everything |
| Matrix–vector over 𝔽₂ | Parity = XOR of selected bits | (He)_i = Σ_j H_ij·e_j mod 2 | Syndrome computation |
| Rank, kernel, image | #independent rows; all vectors mapped to zero; all outputs reachable | k = n − rank(H) (CSS: n − rank H_X − rank H_Z) | Counting logicals |
| Nullspace / kernel | Error patterns with zero syndrome (undetectable) | ker H = {e : He = 0} | Logical operators live here |
| Gaussian elimination / RREF | Solving linear systems; puts H in standard form | — | OSD step, logical basis extraction |
| Row/column space, orthogonality | When rows are perpendicular mod 2 | H_X · H_Zᵀ = 0 (mod 2) | CSS validity: X and Z checks must commute |
| Symplectic inner product | Test: do two Paulis commute? | ⟨u,v⟩_s = u_X·v_Z ⊕ u_Z·v_X (mod 2); commute iff = 0 | Stabiliser formalism |

### B. Probability core (the decision's language)

| Term | Simple meaning | Key equation | Used for |
|---|---|---|---|
| Random variable / Bernoulli | One shot = one coin flip outcome | F ∈ {0,1}, P(F=1)=p | Failure indicator per logical |
| Joint / marginal / conditional | All-together vs one-alone vs given-another | P(A∩B), P(A), P(A\|B)=P(A∩B)/P(B) | Correlation analysis |
| Bayes' theorem | Update belief with evidence | P(e\|s) = P(s\|e)P(e)/P(s) | Decoder posterior |
| Independence | One event tells nothing about another | P(A∩B)=P(A)P(B) | Null hypothesis (RQ1) |
| Expectation / variance | Average; spread around average | E[X]=Σ x·P(x); Var(X)=E[X²]−E[X]² | Rates, E[#wrong logicals] |
| Binomial / Poisson-binomial | #successes in k independent trials (equal / unequal p) | P(m)=C(k,m)p^m(1−p)^(k−m) | Burst null distribution |

### C. The 12 equations that ARE this project (master these first)

**E1. Syndrome**
`s = H·e (mod 2)` — checks the error triggers. Splits by sector: s_X = H_Z·e_X, s_Z = H_X·e_Z for CSS.

**E2. Error prior (independent noise)**
`P(e) = ∏ᵢ pᵢ^(eᵢ) (1−pᵢ)^(1−eᵢ)` — probability of a physical error pattern. For DEM: product over fault mechanisms.

**E3. Physical-error posterior**
`P(e|s) ∝ P(e) · [He = s]` — syndrome is deterministic given e, so posterior ∝ prior over syndrome-consistent errors only.

**E4. Coset (logical-class) posterior — the central object**
`P(c|s) = Σ_{e : He=s, logical(e)=c} P(e)` — sum the prior over *all* physical errors giving logical class c. This is degeneracy made quantitative. Frontier/PPPS approximate exactly this.

**E5. Per-logical marginal**
`P(c_j = 1 | s) = Σ_{c : c_j=1} P(c|s)` — marginalise the joint over all classes with logical j flipped. Rule B lives here.

**E6. Joint MAP (Rule C)**
`ĉ = argmax_c P(c|s)` — minimises block-failure probability (0–1 loss on the whole class).

**E7. Marginal MAP (Rule B)**
`ĉ_j = 1 iff P(c_j=1|s) > 1/2` — minimises expected number of wrong logicals (Hamming loss). Note: assembled vector need not equal E6's argmax.

**E8. Physical MAP (Rule A, current BP+OSD)**
`ê = argmax_e P(e|s)`, then read off logical(e). Minimises P(whole physical guess wrong) — a loss nobody needs, because degenerate partners are acceptable.

**Loss comparison (memorise the intuition):** E6 protects "all 12 correct"; E7 protects "as many as possible correct." Same posterior, different decision. RQ2 measures the gap.

**E9. BP messages (Sum-Product, LLR form)**
Variable→check: `L_{i→a} = L_i + Σ_{a'∈N(i)\{a}} L_{a'→i}` · Check→variable: `L_{a→i} = 2·atanh( ∏_{i'∈N(a)\{i}} tanh(L_{i'→a}/2) )` · Min-Sum approx: replace tanh product with signed minimum. LLR itself: `L_i = log[ P(e_i=0|s) / P(e_i=1|s) ]`. This is Sarfaraj's Phase-2 decoder — you consume its LLRs, you don't reinvent it.

**E10. Logical parity from a candidate**
`logical_j(ê) = ⊕_{i∈supp(L_j)} ê_i` (XOR over the support) — how any physical candidate maps to a 12-bit logical label. Basis alignment is validated with this.

**E11. Correlation triplet (RQ1)**
`p_j = P(F_j=1)` · **Lift:** `lift_ij = P(F_i=F_j=1)/(p_i·p_j)` (=1 iff independent) · **Covariance:** `Cov(F_i,F_j)=E[F_iF_j]−p_i p_j` · **Mutual information:** `I(F_i;F_j)= Σ_{a,b∈{0,1}} P(a,b)·log[ P(a,b)/(P(a)P(b)) ]`

**E12. Burst null**
Independent with unequal rates: P(m failures) = Poisson-binomial from {p_1..p_k}. Compare measured P(m) against it — excess at large m = burstiness.

### D. Statistics you must not fudge (RQ1 + RQ3)

| Term | Simple meaning | Equation | Trap it avoids |
|---|---|---|---|
| Wilson interval | Honest error bar for a proportion, works at small counts | centre=(p̂+z²/2n)/(1+z²/n), half-width ∝ √[p̂(1−p̂)/n + z²/4n²]/(1+z²/n) | Claiming LER differences smaller than noise |
| Bootstrap CI | Re-sample your shots 1000×, watch the statistic wiggle | percentile of resampled lift/MI | Fake-significant correlations |
| Multiple comparisons | 66 logical pairs = 66 chances to fool yourself | Bonferroni: test at α/66 (or FDR) | "Discovering" random pairs |
| Calibration / ECE | Does 90% confidence mean 90% correct? | ECE = Σ_bins (n_bin/N)·\|accuracy_bin − confidence_bin\| | Trusting soft outputs blindly |
| Brier score / log-loss | One-number honesty scores for probabilities | E[(q−y)²] ; −E[y·log q + (1−y)·log(1−q)] | Comparing Rule B variants fairly |
| AUC | P(failed logical ranked above successful one) | Mann–Whitney rank definition | "Our posterior predicts failures" — prove it |

### E. Overlap predictor (the RQ1 mechanism)

- **Support:** supp(L_j) = set of physical qubits in logical operator j.
- **Overlap count:** o_ij = |supp(L_i) ∩ supp(L_j)|. **Jaccard:** J_ij = o_ij / |supp(L_i) ∪ supp(L_j)|.
- **Shared checks:** # stabiliser checks anticommuting with both L_i, L_j patterns (via H rows).
- **Automorphism orbit:** logicals mapped to each other by code symmetries (BB translations x→x+1, y→y+1) — prediction: equal lift within an orbit.
- **Test:** Pearson/Spearman correlation between lift_ij and o_ij; linear regression lift ≈ a + b·o_ij with CI on b. Pearson: r = Cov(X,Y)/(σ_X σ_Y).

---

## TIER 2 — Needed to implement (Weeks 4–8)

| Term | Why you personally need it |
|---|---|
| Chain complex & homology (CSS view) | H_X, H_Z as boundary maps ∂; logicals = cycles modulo boundaries: k = dim ker ∂₁ − dim im ∂₂. Where logical bases in code-capacity runs come from. |
| BB polynomial formulation | A(x,y)=Σ x^{aᵢ}y^{bᵢ}, B likewise; H_X=[A\|B], H_Z=[Bᵀ\|Aᵀ] over 𝔽₂[x,y]/(xˡ−1,yᵐ−1). How [[72,12,6]]/[[144,12,12]] matrices are built in `ldpc`. |
| DEM fault mechanism | Each mechanism: probability p_m, detector pattern D_m, logical pattern Λ_m. Shot syndrome = ⊕ of active D_m; true logical flip = ⊕ active Λ_m. Circuit-level runs are DEM sampling + decoding. |
| XOR-combining probabilities | Two independent flips on same detector: p_eff = p₁(1−p₂)+p₂(1−p₁). How hook hyperedges combine at a detector. |
| OSD mechanics | Reliability ordering → most-reliable basis (Gaussian elimination) → flip patterns of order-0/1/2 → candidate weights by E2. Your Rule-C candidate list comes from here. |
| Hamming (0–1 vs Hamming) loss, Bayes estimator | argmin over decisions of E[loss]. The one-line theory behind E6/E7. |
| Importance / truncated sums | Rule C approximates E4 by summing only listed candidates: error = omitted mass. Report list-size vs. accuracy curve. |
| Entropy of posterior | H(C\|s) = −Σ_c P(c\|s) log P(c\|s); top-two gap Δ = log P(top1) − log P(top2) (logical gap à la PPPS). Uncertainty signals for routing. |

## TIER 3 — PhD depth (later, don't block Year 1 on these)

- Exact coset partition sums: tensor-network contraction, DP over syndrome/logical frontier (Frontier decoder), complexity vs. treewidth of Tanner graph.
- KL divergence D_KL(P_exact ‖ P_approx) for bounding truncated-list error in E4.
- Poisson-binomial FFT / generating functions for burst nulls at general k.
- Selective inference & conformal prediction for per-logical acceptance sets with coverage guarantees.
- Chernoff / large-deviation bounds for burst tails (resource-estimation corrections).

---

## Study order (matches proposal phases)

1. **Weeks 1–2:** 𝔽₂ algebra (A) + syndrome/CSS equations E1, E10. *Build:* toy H matrix, compute syndromes by hand then in numpy.
2. **Weeks 2–3:** Probability (B) + E2–E8 on paper with 2-logical toy examples (compute all three rules by hand — the k=2 example in the blog, plus one where all rules agree).
3. **Weeks 3–4:** BP/OSD mechanics (E9, Tier 2 OSD) — read Sarfaraj's Phase-2 output, don't re-derive BP from scratch.
4. **Weeks 4–6:** Statistics (D) + E11/E12 — simulate independent Bernoulli logicals in python, verify your lift/MI/bootstrap pipeline returns lift≈1, bursts≈binomial. *This null test is your Phase-1 deliverable's best friend.*
5. **Weeks 6–8:** DEMs + BB construction (Tier 2) → per-logical harness on [[72,12,6]] phenomenological.
6. **Ongoing (Tier 3):** one paper/week from the Q1 list, Frontier + PPPS when you reach Rule C.

**Books/tools already in Sarfaraj's proposal:** Axler (linear algebra), Ling & Xing (coding theory), MacKay Ch. on factor graphs (BP), Nielsen & Chuang Ch.10 (stabiliser/CSS). Add Avis–... nothing exotic: a probability textbook chapter on conditioning/MI and a stats reference for Wilson/bootstrap suffice.

**The one-line summary to remember:** this project is 𝔽₂ linear algebra (what the code is) × Bayes decision theory (what to output, E4–E8) × honest statistics (whether correlations/calibration are real, E11–E12/D). Master those three, in that order.
