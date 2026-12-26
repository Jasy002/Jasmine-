/-
Copyright 2026 Sarfaraj Khan

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    https://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
-/
module

public import JasmineQEC

/-!
# Axiom audit for the headline theorems

Run with `lake env lean CheckAxioms.lean`. Every declaration below must
depend only on the standard axioms (`propext`, `Classical.choice`,
`Quot.sound`) and in particular must not depend on `sorryAx`.
CI fails if `sorryAx` appears in the output.
-/

#print axioms JasmineQEC.Hamming.HG_transpose_zero
#print axioms JasmineQEC.Hamming.hamming_single_error_correct
#print axioms JasmineQEC.Checker.verifyCandidate_sound
#print axioms JasmineQEC.Checker.verifyCandidate_complete
#print axioms JasmineQEC.Checker.filtered_output_consistent
#print axioms JasmineQEC.steane
#print axioms JasmineQEC.BB.bb72
#print axioms JasmineQEC.BB.hx72_eq_spec
#print axioms JasmineQEC.BB.hz72_eq_spec
#print axioms JasmineQEC.BB.hx72_row_weight
#print axioms JasmineQEC.Bridge.mulVec_bridge
#print axioms JasmineQEC.BB.bb144
#print axioms JasmineQEC.BB.hx144_row_weight
