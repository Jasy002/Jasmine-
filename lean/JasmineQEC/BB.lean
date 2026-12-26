/-
Copyright 2026 Sarfaraj Khan

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a `License` at

    https://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
-/
module

public import Mathlib.LinearAlgebra.Matrix.Notation
public import Mathlib.Data.ZMod.Basic
public import Mathlib.Tactic.FinCases
public import JasmineQEC.CSSCode

/-!
# Bivariate bicycle codes over `ZMod 2`

Circulant (convolution) matrices on a finite abelian torus group
`G`: for `f : G → ZMod 2`, `matf f` is the matrix with entries
`f (j - i)`. Convolution matrices commute (the twisted product
`s ↦ ∑ t, f t * g (s - t)` is commutative), which is the algebraic
content of CSS orthogonality for BB codes: with
`HX = [A | B]`, `HZ = [Bᵀ | Aᵀ]` one has
`HX * HZᵀ = A * B + B * A = 0` in characteristic two.

Instantiated at `G = ZMod 6 × ZMod 6` with the Bravyi polynomials
`A = x³ + y + y²`, `B = y³ + x + x²`, transported to
`Fin 36 × Fin 72` indices to form the BB72 `CSSCode` instance
`bb72`. Entrywise equality with the explicit Fin-arithmetic
specification (the same formula the Python `build_bb` implements)
is proved by finite case analysis (`hx72_eq_spec`, `hz72_eq_spec`),
and every row of `HX72`/`HZ72` has weight 6.

Not proved here (documented limits, cf. `lean/README.md`):
ranks/`k = 12`, distances, and the BB144 instance. The general
convolution lemmas are stated for an arbitrary finite additive
commutative group so the BB144 instance reuses them unchanged.
-/

@[expose] public section

open scoped Matrix

namespace JasmineQEC.BB

section Generic

variable {G : Type*} [AddCommGroup G] [Fintype G]

/-- Convolution (circulant) matrix of `f : G → ZMod 2`, entries `f (j - i)`. -/
def matf (f : G → ZMod 2) : Matrix G G (ZMod 2) :=
  Matrix.of fun i j => f (j - i)

/-- Product of convolution matrices is convolution of the twisted product. -/
lemma matf_mul (f g : G → ZMod 2) :
    matf f * matf g = matf (fun s => ∑ t, f t * g (s - t)) := by
  ext i j
  simp only [Matrix.mul_apply, matf, Matrix.of_apply]
  exact (Fintype.sum_equiv (Equiv.addLeft i)
    (fun t => f t * g (j - i - t)) (fun k => f (k - i) * g (j - k))
    (fun t => by simp [Equiv.addLeft, sub_sub])).symm

/-- Twisted convolution on an additive commutative group is commutative. -/
lemma conv_comm (f g : G → ZMod 2) :
    (fun s => ∑ t, f t * g (s - t)) = (fun s => ∑ t, g t * f (s - t)) := by
  funext s
  have hinv : Function.Involutive (fun t : G => s - t) := by
    intro t
    simp
  apply Fintype.sum_bijective (fun t => s - t) hinv.bijective
  intro t
  have ht : s - (s - t) = t := hinv t
  rw [ht]
  exact mul_comm _ _

/-- Convolution matrices commute. -/
lemma matf_comm (f g : G → ZMod 2) : matf f * matf g = matf g * matf f := by
  rw [matf_mul, matf_mul, conv_comm]

end Generic

/-- Cells of the BB72 torus. -/
abbrev Cell72 := ZMod 6 × ZMod 6

/-- Polynomial `A = x³ + y + y²` as a function on the torus. -/
def fA72 : Cell72 → ZMod 2 := fun t =>
  if t = (3, 0) ∨ t = (0, 1) ∨ t = (0, 2) then 1 else 0

/-- Polynomial `B = y³ + x + x²` as a function on the torus. -/
def fB72 : Cell72 → ZMod 2 := fun t =>
  if t = (0, 3) ∨ t = (1, 0) ∨ t = (2, 0) then 1 else 0

/-- Circulant matrix of A on the torus. -/
def A72 : Matrix Cell72 Cell72 (ZMod 2) := matf fA72

/-- Circulant matrix of B on the torus. -/
def B72 : Matrix Cell72 Cell72 (ZMod 2) := matf fB72

/-- BB72 X-sector matrix `[A | B]` over torus-indexed columns. -/
def HXG72 : Matrix Cell72 (Cell72 ⊕ Cell72) (ZMod 2) :=
  Matrix.of fun i c => match c with | .inl k => A72 i k | .inr k => B72 i k

/-- BB72 Z-sector matrix `[Bᵀ | Aᵀ]` over torus-indexed columns. -/
def HZG72 : Matrix Cell72 (Cell72 ⊕ Cell72) (ZMod 2) :=
  Matrix.of fun i c => match c with | .inl k => B72ᵀ i k | .inr k => A72ᵀ i k

/-- Orthogonality of BB72 before transport to `Fin` indices:
`A * B + B * A = 0` by commutation in characteristic two. -/
lemma orthG72 : HXG72 * HZG72ᵀ = 0 := by
  ext i j
  simp only [Matrix.mul_apply, Matrix.zero_apply]
  rw [Fintype.sum_sum_type]
  have h1 : (∑ k, HXG72 i (Sum.inl k) * HZG72ᵀ (Sum.inl k) j) = (A72 * B72) i j := by
    rw [Matrix.mul_apply]
    apply Finset.sum_congr rfl
    intro k _
    simp [HXG72, HZG72]
  have h2 : (∑ k, HXG72 i (Sum.inr k) * HZG72ᵀ (Sum.inr k) j) = (B72 * A72) i j := by
    rw [Matrix.mul_apply]
    apply Finset.sum_congr rfl
    intro k _
    simp [HXG72, HZG72]
  rw [h1, h2, show B72 * A72 = A72 * B72 from matf_comm fB72 fA72]
  exact CharTwo.add_self_eq_zero _

/-- Torus cells as `Fin 36` indices (row-major). -/
def e72 : Cell72 ≃ Fin 36 :=
  (Equiv.prodCongr (ZMod.finEquiv 6).symm (ZMod.finEquiv 6).symm).trans
    (finProdFinEquiv (m := 6) (n := 6))

/-- Columns `(Cell72 ⊕ Cell72)` as `Fin 72` indices (first block A/B, second B/A pattern). -/
def eCol72 : (Cell72 ⊕ Cell72) ≃ Fin 72 :=
  (Equiv.sumCongr e72 e72).trans finSumFinEquiv

/-- BB72 X-sector parity-check matrix `[A | B]`, 36×72 over `ZMod 2`. -/
def HX72 : Matrix (Fin 36) (Fin 72) (ZMod 2) := HXG72.reindex e72 eCol72

/-- BB72 Z-sector parity-check matrix `[Bᵀ | Aᵀ]`, 36×72 over `ZMod 2`. -/
def HZ72 : Matrix (Fin 36) (Fin 72) (ZMod 2) := HZG72.reindex e72 eCol72

/-- BB72 orthogonality after transport: `HX72 * HZ72ᵀ = 0`. -/
lemma orth72 : HX72 * HZ72ᵀ = 0 := by
  ext i j
  have h := congr_fun (congr_fun orthG72 (e72.symm i)) (e72.symm j)
  simp only [Matrix.zero_apply] at h ⊢
  rw [Matrix.mul_apply] at h ⊢
  rw [← h]
  exact (Fintype.sum_equiv eCol72
    (fun c => HXG72 (e72.symm i) c * HZG72ᵀ c (e72.symm j))
    (fun k => HX72 i k * HZ72ᵀ k j)
    (fun c => by simp [HX72, HZ72, Matrix.reindex_apply])).symm

/-- x-coordinate of a `Fin 36` cell index (row-major). -/
def cellX (i : Fin 36) : Fin 6 := ⟨i.val / 6, by omega⟩

/-- y-coordinate of a `Fin 36` cell index (row-major). -/
def cellY (i : Fin 36) : Fin 6 := ⟨i.val % 6, by omega⟩

/-- Entrywise specification of the A block in Fin arithmetic. -/
def specA (i j : Fin 36) : ZMod 2 :=
  if (cellX j = cellX i + 3 ∧ cellY j = cellY i) ∨
     (cellX j = cellX i ∧ cellY j = cellY i + 1) ∨
     (cellX j = cellX i ∧ cellY j = cellY i + 2) then 1 else 0

/-- Entrywise specification of the B block in Fin arithmetic. -/
def specB (i j : Fin 36) : ZMod 2 :=
  if (cellX j = cellX i ∧ cellY j = cellY i + 3) ∨
     (cellX j = cellX i + 1 ∧ cellY j = cellY i) ∨
     (cellX j = cellX i + 2 ∧ cellY j = cellY i) then 1 else 0

/-- Entrywise specification of `HX72 = [A | B]` (the Python `build_bb` formula). -/
def specHX (i : Fin 36) (k : Fin 72) : ZMod 2 :=
  if h : k.val < 36 then specA i ⟨k.val, h⟩
  else specB i ⟨k.val - 36, by have hk := k.isLt; omega⟩

/-- Entrywise specification of `HZ72 = [Bᵀ | Aᵀ]`. -/
def specHZ (i : Fin 36) (k : Fin 72) : ZMod 2 :=
  if h : k.val < 36 then specB ⟨k.val, h⟩ i
  else specA ⟨k.val - 36, by have hk := k.isLt; omega⟩ i

set_option maxHeartbeats 0 in
-- fin_cases enumerates all 36x72 entries; each closes by kernel rfl
/-- `HX72` agrees entrywise with its Fin-arithmetic specification
(the formula implemented by Python `build_bb(6, 6)`). -/
theorem hx72_eq_spec : ∀ i k, HX72 i k = specHX i k := by
  intro i k
  fin_cases i <;> fin_cases k <;> rfl

set_option maxHeartbeats 0 in
-- fin_cases enumerates all 36x72 entries; each closes by kernel rfl
/-- `HZ72` agrees entrywise with its Fin-arithmetic specification. -/
theorem hz72_eq_spec : ∀ i k, HZ72 i k = specHZ i k := by
  intro i k
  fin_cases i <;> fin_cases k <;> rfl

set_option maxHeartbeats 0 in
-- fin_cases over 36 rows; each row filter/card computation by kernel rfl
/-- Every row of `HX72` has weight 6 (3 from A, 3 from B). -/
theorem hx72_row_weight : ∀ i, (Finset.univ.filter (fun k => HX72 i k ≠ 0)).card = 6 := by
  intro i
  fin_cases i <;> rfl

set_option maxHeartbeats 0 in
-- fin_cases over 36 rows; each row filter/card computation by kernel rfl
/-- Every row of `HZ72` has weight 6. -/
theorem hz72_row_weight : ∀ i, (Finset.univ.filter (fun k => HZ72 i k ≠ 0)).card = 6 := by
  intro i
  fin_cases i <;> rfl

/-- The BB72 [[72,12,6]] code as a `CSSCode` (orthogonality proved;
`k = 12` and distance 6 are the standard parameter names, not
theorems of this file). -/
def bb72 : JasmineQEC.CSSCode where
  n := 72
  mX := 36
  mZ := 36
  HX := HX72
  HZ := HZ72
  orth := orth72

end JasmineQEC.BB
