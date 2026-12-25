# Is Jasmine consistent with `formal-quantum-computation` (Lean)?

*Analysis date: 2026-12-25. Repos compared:*
- *Jasmine (Python): `sarfaraj8927/Jasmine-`, `main` @ `8e4d8aa` — bivariate-bicycle (BB) joint-logical decoding study.*
- *Google DeepMind Lean library: `sarfaraj8927/formal-quantum-computation` fork (upstream `google-deepmind/formal-quantum-computation`), `main` @ `489edc7` ("Publish the QuantumComputation library and specs"), Lean/Mathlib/Physlib **v4.35.0**.*
- *Your Lean additions: branch `qec-gf2-logical-decoding` @ `9ffb43d` (6 commits: `QuantumComputation/QEC/{GF2,Hamming,Checker,CSSCode}.lean` only, +399 lines, + dedicated CI workflow).*

*Method: read both codebases, cross-grep, compare definitions equation-by-equation. Jasmine scripts were rerun and reproduce committed `results/*.json` exactly (timing fields aside). The Lean build was **not** rerun for this analysis (elan toolchain v4.35.0 check passed; no `lake build`), so Lean theorem statements are assessed as written, not as freshly compiled.*

## Verdict

**Consistent at the CSS/GF(2) algebra layer; not yet consistent as a unified formalization.** Where both sides define the same thing — CSS orthogonality, sector/syndrome convention, syndrome equation, GF(2) arithmetic — the definitions agree exactly, in a few cases verbatim. But each side contains the other's central objects not at all: Lean has no BB code, no logical-quotient layer, no noise/BP/statistics; Jasmine has no Lean link, no Hamming/Steane instance, and its claims remain empirical. The two repos are compatible foundations, not yet one development.

## What agrees (evidence)

| Concept | Jasmine (Python) | Lean — your `qec` branch | Match? |
|---|---|---|---|
| CSS orthogonality | `orth = (HX @ HZ.T) % 2 == 0` (`code/bb_joint_research.py:245`, `code/bb_check.py:45`) | `CSSCode.orth : HX * HZᵀ = 0` (`QEC/CSSCode.lean`) | ✅ same equation |
| Sector convention | `secX = Sector(HZ, HX)`, `secZ = Sector(HX, HZ)` (`bb_joint_research.py:247`): X-errors detected by HZ | `syndromeX e = HZ.mulVec e`, `syndromeZ e = HX.mulVec e` (`CSSCode.lean`) | ✅ identical convention |
| Syndrome equation | `syn = (e @ P.T) % 2` (`:292`); decoder output asserted consistent: `assert (estA @ P.T) % 2 == syn` (`:295`) | `verifyCandidate H e s := decide (mulVec H e = s)` + soundness/completeness (`QEC/Checker.lean`) | ✅ same predicate; Jasmine checks it by runtime assert, Lean proves `∀ H e s` |
| GF(2) arithmetic | NumPy `int64`, all ops `% 2` | `QEC/GF2.lean`: `Bool` lists, XOR `!=`, AND `&&`, `parity`/`rowDot`/`mulVec` | ✅ same algebra, different representation |
| Hamming parity matrix | — (no Hamming code) | Bool `Hmat` (`QEC/Hamming.lean`) and ZMod-2 `hammingParity` (`CSSCode.lean`) are entrywise identical: `0001111 / 0110011 / 1010101` | ✅ internally consistent |
| Nullspace construction | `nullspace_basis(P)` (`:67`), reps = ker(P) basis mod rowspan(Other) (`:152-162`) | Hamming `Gmat` rows "computed from the GF(2) nullspace of H", `H * Gᵀ = 0` by `decide` (T2) | ✅ same construction, Lean only at Hamming instance |
| House style (Lean side) | — | `CSSCode` uses the library's own `BitAssignment n := Fin n → ZMod 2` (`QuantumComputation/Maths/Basis.lean:31`), `module` system, `QuantumComputation.QEC.*` namespace, root imports in `QuantumComputation.lean`, docstring lint fixes | ✅ follows Google library conventions |
| Decoder-agnostic framing | BP/GE/OSD heuristics produce candidates; scoring is separate | `GF2.lean` docstring: "any decoder heuristic (belief propagation, OSD, clustering) is wrapped by `verifyCandidate`… the heuristic search itself remains unverified" | ✅ exactly Jasmine's architecture |

## What does not line up (gaps)

1. **No BB code in Lean.** Grep over `QuantumComputation/` (main + your branch): zero hits for bivariate/bicycle/BB72/BB144/gross-code. No circulant/polynomial-matrix construction (the only `Kronecker` uses are unitary register embeddings in `Registers/Embed.lean`). Jasmine's central object — `A = x³+y+y²`, `B = y³+x+x²`, `poly_mat`/`build_bb` (`bb_joint_research.py:119-138`), BB72=(6,6), BB144=(12,6) (`:433-434`) — exists only in Python.
2. **No logical layer in Lean CSS.** `CSSCode` is only `{n, mX, mZ, HX, HZ, orth}` + syndromes. There is no kernel/quotient, no logical representatives, no dual pairing, no `k`, no rank, no distance. Jasmine's `Sector` reps, `quotient_coords`, and `dual_matrix` (with its `D @ reps = I` self-check, `:251-259`) and the `k == 12` assert (`:249`) have no Lean counterpart. The Steane instance is *named* `[[7,1,3]]` but the file proves only `orth` (by `decide`); `k=1` and `d=3` are never stated as theorems.
3. **Distance is unverified on both sides (symmetric weakness).** Jasmine's `bb_check.py` verifies ranks, `k=12`, orthogonality, row-weight 6, and 4-cycles=0 — not distance 6/12; the `[[72,12,6]]`/`[[144,12,12]]` labels are cited from Bravyi et al. Lean similarly names Steane `[[7,1,3]]` without a distance proof. Consistent, but in both repos the distance claim traces to literature/naming, not computation or proof.
4. **Three GF(2) representations, no bridges.** Jasmine: NumPy `int64` mod 2. Lean branch: `Bool` lists (`GF2.lean`) *and* `ZMod 2` matrices (`CSSCode.lean`). `CSSCode.lean` itself admits: "bridging lemmas between list `mulVec` and Mathlib `Matrix.mulVec` are future work (Phase 2b)." Entrywise the Hamming instances coincide, but there is no proved Bool↔ZMod2 map, and no Lean↔Python representation link at all.
5. **No noise, BP, or statistics in Lean.** Jasmine's iid per-sector bit-flips (`rng.random < p`, `:291`), normalised Min-Sum BP (α=0.875, 30 iters, `:196`), Rules A/B/C, lift/burst/ECE/AUC, and the space-time proxy have no Lean counterpart — the branch mentions BP/OSD only in docstrings. Google's main library is also a different concern: quantum Hoare logic (weakest preconditions/expectation), circuits/registers, and gate/resource counting over *programs* (`formalization.yaml:11-14`), plus `QuantumComputationSpecs` cost challenges (Grover, P450, THC, …) — none of which is a decoding/noise specification. There is no Specs entry or ChallengeJson for syndrome decoding.
6. **Zero cross-references.** Jasmine greps clean for Lean/ZMod/CSSCode/verifyCandidate (only "Hamming loss" hits). Your Lean branch greps clean for BB/Bravyi/Jasmine. Two silos: a reader of either repo cannot discover the other.
7. **Scale mismatch for porting.** The Bool/`decide` kernel works at Hamming scale (128 cases). Jasmine operates at BB144 scale (144 qubits, 3,000 trials/sector/point, bitset-int echelon). A BB144 `decide` over Bool lists is not viable; the `ZMod 2`/`CSSCode` form is the scalable Lean representation, but it is precisely the form not yet bridged to the executable checker.
8. **Asymmetric verification strength.** Jasmine `assert`s (orth, syndrome, rep coordinates) are runtime checks on sampled instances with fixed seed `20261224` — excellent reproducibility (rerun-exact), zero universality. Lean `Checker` theorems are universal but shallow (`of_decide_eq_true`). Neither validates the other's headline claims: the Lean checker cannot certify Jasmine's burst/calibration statistics, and Python asserts cannot certify Lean theorems beyond instances.

## Consistency matrix

| Concept | Jasmine | Lean main (Google) | Lean `qec` branch | Verdict |
|---|---|---|---|---|
| CSS orth `HX·HZᵀ=0` | ✅ checked | — | ✅ structure field | consistent |
| Syndrome/sector convention | ✅ `secX↔HZ` | — | ✅ `syndromeX↔HZ` | consistent |
| Syndrome checker | ✅ assert `:295` | — | ✅ proved T4a/T4b | consistent |
| GF(2) arithmetic | ✅ int64 mod 2 | (Mathlib `ZMod 2` exists) | ✅ Bool + ZMod 2 | consistent algebra, unbridged reps |
| BB72/BB144 construction | ✅ Bravyi polys | ❌ | ❌ | **missing in Lean** |
| Logical reps / duals / k=12 | ✅ `Sector`, `dual_matrix` | ❌ | ❌ | **missing in Lean** |
| Distance 6 / 12 | ⚠️ cited, not computed | ❌ | ⚠️ Steane named only | unverified both sides |
| Hamming(7,4,3) / Steane | ❌ | ❌ | ✅ T2/T3 by `decide` | **missing in Jasmine** |
| BP / OSD decoder | ✅ α=0.875 Min-Sum | ❌ | docstring only | **missing in Lean** |
| Noise model / trials | ✅ phenomenological | ❌ (Hoare/resource only) | ❌ | **missing in Lean** |
| Rules A/B/C, lift, calibration | ✅ RQ1–RQ3 | ❌ | ❌ | **missing in Lean** |
| Gate/program resource counting | ❌ (trial counts only) | ✅ core framework | ❌ | **missing in Jasmine** |
| Specs / ChallengeJson | ❌ | ✅ Grover/P450/THC… | ❌ | no decoding spec anywhere |

## What would make them consistent (ordered)

1. **Add a BB instance to `CSSCode` (ZMod 2 form):** define circulant-shift polynomial matrices for `A = x³+y+y²`, `B = y³+x+x²` at (6,6) and (12,6); prove `orth` — algebraically from the polynomial commutation relation if possible, not `decide` at n=144. State ranks/k as theorems (`rank HX = 30/66`, `k = 12`), closing gap 2 partially.
2. **Prove the Phase-2b bridge:** `GF2.mulVec` (Bool) ↔ `Matrix.mulVec` (ZMod 2) under the entrywise embedding. This is already acknowledged future work in `CSSCode.lean` and is the keystone for everything else.
3. **Add the logical layer in Lean:** kernel-quotient reps + dual pairing with the `D @ reps = I` property (Jasmine `:251-259` is the blueprint), over `ZMod 2` so it scales.
4. **Wire the checker to the decoder specs:** Jasmine's GE-fill assertion (`:295`) is the proof obligation; a Lean theorem "RREF/GE-fill output satisfies `verifyCandidate`" would make the Python assert a corollary of a proved statement about the same construction.
5. **Add a decoding Spec/challenge:** a small exact instance first (Hamming/Steane scale — exactly Jasmine `NEXT_PLAN.md` Phase B item 6, "exact small-k ground truth"), registered as a `QuantumComputationSpecs` challenge with JSON, in Google's format. This is the natural joint artifact of the two repos.
6. **Cross-link the repos:** Jasmine README/docs cite the Lean branch files; Lean QEC docstrings cite Bravyi polynomials + Jasmine repo once BB lands. Scope distance claims explicitly ("literature-cited, unverified" for 6/12; likewise Steane) until computed/proved.
7. **Keep the boundary honest:** noise/BP/statistics stay empirical Python by design — your own `GF2.lean` docstring already sets the right contract ("heuristic unverified, checker proved"). The Lean side should claim algebraic/checker properties only; Jasmine should not borrow "verified" language for statistical findings.

## Bottom line

Your Lean branch is a faithful, convention-aligned GF(2)/CSS foundation **underneath** Jasmine — same equations, same sector convention, same checker predicate, even the same design philosophy (unverified heuristic, verified checker). But Jasmine's actual subject matter — BB144's 12 logicals, their bursts, their posteriors — is not yet formalized anywhere in the Lean repo, and Jasmine does not reference Lean at all. Steps 1–5 above would turn two consistent-but-separate silos into one development.
