# JasmineQEC — Lean formal layer for Jasmine

`lean/` is the formally verified algebraic layer beneath the Python
decoding experiments in `../code/`. It proves properties of the GF(2)
syndrome algebra and of a proof-carrying syndrome checker that any
decoder heuristic (belief propagation, OSD, clustering) can be wrapped
by. The heuristic search itself — and all statistical claims of the
study (bursts, lift, calibration) — remain empirical and are **not**
claimed as theorems.

## Build

Requires [elan](https://leanprover-community.github.io/get_started.html)
(provides `lean`/`lake`). Versions are pinned in `lean-toolchain`
(Lean **v4.35.0**) and `lakefile.toml` (Mathlib **v4.35.0**);
`lake-manifest.json` is committed for exact reproducibility.

```bash
cd lean
lake exe cache get   # precompiled Mathlib (downstream-of-Mathlib cache)
lake build           # builds the JasmineQEC library
lake env lean CheckAxioms.lean   # headline theorems must not use sorryAx
```

> Windows note: `lake exe cache get` needs `curl` ≥ 7.84 on `PATH`
> (otherwise Mathlib's cache tool fails trying to call `uname`).
> Git for Windows ships a suitable curl at
> `C:\Program Files\Git\mingw64\bin\curl.exe` — prepend that directory
> to `PATH` for the local build. Linux/macOS CI is unaffected.

## Contents and what is proved

| File | Contents | Key results |
|---|---|---|
| `JasmineQEC/GF2.lean` | GF(2) vectors/matrices over `Bool` (xor/and): parity, dot product, `mulVec`, transpose, weight. Mathlib-free, so finite instances reduce by kernel computation (`decide`). | definitions only |
| `JasmineQEC/Hamming.lean` | Classical (7,4,3) Hamming code: parity-check `Hmat`, generator `Gmat` from the GF(2) nullspace of `H`, syndrome lookup decoder. | **T2** `HG_transpose_zero`: `H * Gᵀ = 0` · **T3** `hamming_single_error_correct`: all 16 codewords × all weight-≤1 errors (128 cases) decode correctly |
| `JasmineQEC/Checker.lean` | Proof-carrying checker `verifyCandidate H e s := decide (H *ᵥ e = s)`. | **T4a** `verifyCandidate_sound` · **T4b** `verifyCandidate_complete` · pipeline corollary `filtered_output_consistent` |
| `JasmineQEC/CSSCode.lean` | CSS codes over `ZMod 2` in Mathlib form: `CSSCode {n, mX, mZ, HX, HZ, orth : HX * HZᵀ = 0}`, sector syndromes (`syndromeX = HZ *ᵥ ·`, `syndromeZ = HX *ᵥ ·`), Hamming parity matrix, Steane `[[7,1,3]]` instance (orthogonality by `decide`). `BitAssignment n := Fin n → ZMod 2` is inlined, identical to the upstream library definition. | Steane `orth` (k=1, d=3 are naming, not theorems) |
| `JasmineQEC/BB.lean` | Bivariate bicycle codes: convolution matrices `matf f` on a torus group (commuting, since twisted convolution commutes), BB72 instance `bb72` and BB144 instance `bb144` with `A = x³+y+y²`, `B = y³+x+x²` transported to `Fin 36 × Fin 72` / `Fin 72 × Fin 144`, entrywise equality with the Fin-arithmetic specification implemented by Python `build_bb` for BB72 (`hx72_eq_spec`/`hz72_eq_spec`), and row weights = 6 for both codes. | `orth72`/`orth144` (algebraic, no `decide` at n=72/144), BB72 spec parity (2592-entry `fin_cases`), row weights |
| `JasmineQEC/Bridge.lean` | Bridge between representations: entrywise `decide (· = 1)` translations `boolMat`/`boolVec`; parity-as-ZMod-2-sum lemmas. | `mulVec_bridge`: `GF2.mulVec (boolMat H) (boolVec v) = boolVec (H *ᵥ v)` for all H, v; CSS syndrome corollaries |

`CheckAxioms.lean` prints the axioms depended on by T2–T4 and the
Steane instance; CI fails if `sorryAx` appears. There are no `sorry`s
in this library (warnings are errors under `lake build --wfail`).

## Scope and limitations (read before citing)

- **Ranks/`k`/distances not formalized.** BB72 and BB144 exist as
  `CSSCode` instances with orthogonality and row weights proved, but
  `k = 12` (via ranks 30/66) and distances 6/12 are parameter names,
  not Lean theorems. The BB144 entrywise spec-parity theorem is
  omitted for compile time (10,368-entry `fin_cases`); BB72's spec
  theorem establishes the same transport pattern.
- **No logical-quotient layer.** `CSSCode` has no kernel/representative/
  dual machinery and no rank/`k`/distance theorems. The Steane
  parameters `[[7,1,3]]` are a name, not proved statements.
- **Representations bridged for `mulVec`** (`Bridge.mulVec_bridge`,
  all matrices/vectors). Matrix--matrix products are not separately
  bridged; they reduce to `mulVec` on basis vectors.
- **Decoders and noise are not formalized.** BP/OSD execution, the
  phenomenological noise model, and all burst/calibration statistics
  live in the Python experiments and are empirical results.

## Provenance

Adapted from the `qec-gf2-logical-decoding` branch of
[`sarfaraj8927/formal-quantum-computation`](https://github.com/sarfaraj8927/formal-quantum-computation)
(a fork of `google-deepmind/formal-quantum-computation`), where the
same four modules lived as `QuantumComputation.QEC.*` integrated into
Google's Lean library. Changes for this standalone subproject:
namespace `QuantumComputation.QEC → JasmineQEC`; `BitAssignment`
inlined from `QuantumComputation.Maths.Basis` (identical definition);
the unused `QuantumComputation.Maths.Matrix` import dropped. The fork
branch remains the upstream-integration mirror; this directory is the
canonical research artifact cited from the paper.

## License

Apache-2.0 (see `../LICENSE`). Copyright 2026 Sarfaraj Khan.
