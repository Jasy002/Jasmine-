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
public import JasmineQEC.GF2
public import JasmineQEC.CSSCode

/-!
# Bridge: Bool GF(2) kernel ↔ `ZMod 2` matrices

The executable Bool kernel (`JasmineQEC.GF2`, lists of `Bool`) and
the Mathlib formulation (`Matrix (Fin m) (Fin n) (ZMod 2)`, as in
`JasmineQEC.CSSCode`) use different representations of GF(2). This
module proves they compute the same syndrome: for entrywise
`decide (· = 1)` translations `boolMat`/`boolVec`,

`GF2.mulVec (boolMat H) (boolVec v) = boolVec (H *ᵥ v)`.

In particular the CSS sector syndromes computed by the Bool kernel
agree with `CSSCode.syndromeX/Z`. This closes the representation
gap for matrix--vector multiplication (the ``Phase 2b'' future work
noted in `CSSCode.lean`); matrix--matrix products via `mulVec` on
basis vectors follow by the same entry lemma.
-/

@[expose] public section

open scoped Matrix

namespace JasmineQEC.Bridge

/-- Embed a boolean into `ZMod 2`: `true ↦ 1`, `false ↦ 0`. -/
def toZMod (b : Bool) : ZMod 2 := if b then 1 else 0

/-- XOR is addition in `ZMod 2`. -/
lemma toZMod_xor (a b : Bool) : toZMod (a != b) = toZMod a + toZMod b := by
  cases a <;> cases b <;> rfl

/-- AND is multiplication in `ZMod 2`. -/
lemma toZMod_and (a b : Bool) : toZMod (a && b) = toZMod a * toZMod b := by
  cases a <;> cases b <;> rfl

/-- Every element of `ZMod 2` is the embedding of its `= 1` decision. -/
lemma toZMod_decide_eq (x : ZMod 2) : toZMod (decide (x = 1)) = x := by
  fin_cases x <;> rfl

/-- The embedding is injective. -/
lemma toZMod_injective : Function.Injective toZMod := by
  intro a b h
  cases a <;> cases b <;> simp_all [toZMod]

/-- Parity (XOR fold) embeds as a `ZMod 2` list sum. -/
lemma toZMod_parity (bs : List Bool) :
    toZMod (JasmineQEC.GF2.parity bs) = (bs.map toZMod).sum := by
  have h : ∀ (l : List Bool) (acc : Bool),
      toZMod (l.foldl (fun a x => a != x) acc) = toZMod acc + (l.map toZMod).sum := by
    intro l
    induction l with
    | nil => intro acc; simp
    | cons b bs ih =>
      intro acc
      simp only [List.foldl_cons, List.map_cons, List.sum_cons]
      rw [ih (acc != b), toZMod_xor, add_assoc]
  calc toZMod (JasmineQEC.GF2.parity bs)
      = toZMod (bs.foldl (fun a x => a != x) false) := rfl
    _ = toZMod false + (bs.map toZMod).sum := h bs false
    _ = (bs.map toZMod).sum := by simp [toZMod]

/-- `zipWith (&&)` over two maps of the same list. -/
lemma zipWith_map_same_and {α : Type*} (l : List α) (f g : α → Bool) :
    List.zipWith (fun x y => x && y) (l.map f) (l.map g) = l.map (fun x => f x && g x) := by
  induction l with
  | nil => rfl
  | cons a l ih => simp [ih]

/-- List sum over `finRange` is the finite sum over `Fin n`. -/
lemma sum_finRange_eq {n : ℕ} (f : Fin n → ZMod 2) :
    ((List.finRange n).map f).sum = ∑ j, f j := by
  simp [Finset.sum, Finset.val_univ_fin]

/-- Boolean vector of a `ZMod 2` vector, entrywise `decide (· = 1)`. -/
def boolVec {n : ℕ} (v : Fin n → ZMod 2) : JasmineQEC.GF2.Vec :=
  (List.finRange n).map fun j => decide (v j = 1)

/-- Boolean matrix of a `ZMod 2` matrix, entrywise `decide (· = 1)`. -/
def boolMat {m n : ℕ} (H : Matrix (Fin m) (Fin n) (ZMod 2)) : JasmineQEC.GF2.Mat :=
  (List.finRange m).map fun i => (List.finRange n).map fun j => decide (H i j = 1)

/-- Entry-level bridge: a Bool row dot product is the `ZMod 2` dot product. -/
lemma rowDot_bridge {n : ℕ} (h : Fin n → ZMod 2) (v : Fin n → ZMod 2) :
    JasmineQEC.GF2.rowDot ((List.finRange n).map fun j => decide (h j = 1)) (boolVec v)
      = decide ((∑ j, h j * v j) = 1) := by
  apply toZMod_injective
  rw [toZMod_decide_eq]
  unfold JasmineQEC.GF2.rowDot boolVec
  rw [zipWith_map_same_and, toZMod_parity, List.map_map, sum_finRange_eq]
  apply Finset.sum_congr rfl
  intro j _
  simp only [Function.comp_apply]
  rw [toZMod_and, toZMod_decide_eq, toZMod_decide_eq]

/-- **Bridge theorem.** Bool-kernel matrix--vector multiplication agrees
with Mathlib `Matrix.mulVec` over `ZMod 2` under the entrywise translations. -/
lemma mulVec_bridge {m n : ℕ} (H : Matrix (Fin m) (Fin n) (ZMod 2)) (v : Fin n → ZMod 2) :
    JasmineQEC.GF2.mulVec (boolMat H) (boolVec v) = boolVec (H *ᵥ v) := by
  unfold JasmineQEC.GF2.mulVec boolMat boolVec
  rw [List.map_map]
  apply List.map_congr_left
  intro i _
  have hi : (H *ᵥ v) i = ∑ j, H i j * v j := by
    simp [Matrix.mulVec, dotProduct]
  rw [hi]
  exact rowDot_bridge (H i) v

/-- CSS X-sector syndromes agree between the Bool kernel and `ZMod 2`. -/
lemma syndromeX_bridge (C : JasmineQEC.CSSCode) (e : JasmineQEC.BitAssignment C.n) :
    JasmineQEC.GF2.mulVec (boolMat C.HZ) (boolVec e) = boolVec (C.syndromeX e) :=
  mulVec_bridge C.HZ e

/-- CSS Z-sector syndromes agree between the Bool kernel and `ZMod 2`. -/
lemma syndromeZ_bridge (C : JasmineQEC.CSSCode) (e : JasmineQEC.BitAssignment C.n) :
    JasmineQEC.GF2.mulVec (boolMat C.HX) (boolVec e) = boolVec (C.syndromeZ e) :=
  mulVec_bridge C.HX e

end JasmineQEC.Bridge
