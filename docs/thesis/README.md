# Thesis manuscript

LaTeX source of the dissertation *Joint Logical Decisions in Bivariate
Bicycle Blocks* (Sarfaraj Khan), prepared for submission to
Vidyasagar University.

## Format reconciliation

- **Vidyasagar University order/structure:** title page, supervisor
  certificate, author declaration, acknowledgements, abstract,
  contents/lists of figures and tables, numbered chapters,
  appendices, bibliography. A4, 12pt, one-and-a-half spacing,
  1.5in spine margin.
- **MIT-standard elements adopted within that order:** abstract that
  states problem/method/results/limits in one page, explicit research
  questions and contribution list in Chapter 1, theorem/proof
  discipline (every numbered Theorem, Lemma, Proposition and
  Corollary carries a conventional mathematical proof in the text),
  and a reproducibility appendix.

## Placeholders to complete before submission

Candidate details (Jasmine Sultana; Roll VU/PG/100/25/40/05-IIIS-0010;
Registration 0000966 of 2023-2024; M.Tech. Computer Science with
Artificial Intelligence) and supervisor (Dr Soamdeep Singha) are taken
from the candidate's Vidyasagar University admit card / supervisor
information provided 2026-12-26. Examination identifiers from the
admit card (USIN, ABC ID) are intentionally omitted from the thesis.
Still to complete from the department (do not submit with brackets):

- Head of Department name/designation (Certificate page)
- Any university-prescribed certificate/declaration wording that
  supersedes the generic text used here (obtain the current template
  from the department / Controller of Examinations)

## Scientific scope of this manuscript

This PDF reflects only work verified and committed up to the
Bridge/BB144 bundle (6000-shot Rule C scale study, converged-count
and overlap-holdout analyses, Lean GF(2)/Hamming/checker/CSS/Steane/
BB72/BB144/Bridge layers with axiom audits). Rank-certificate Lean
work (`lean/JasmineQEC/Rank72.lean`, in progress, build not yet
green) is deliberately **not** claimed in this manuscript.

## Build

Requires a TeX installation (developed with MiKTeX `pdflatex`):

```bash
cd docs/thesis
pdflatex -interaction=nonstopmode main.tex
bibtex main
pdflatex -interaction=nonstopmode main.tex
pdflatex -interaction=nonstopmode main.tex
# or, where Perl is available: latexmk -pdf main.tex
```

Output: `main.pdf` (57 pages incl. 85 references and 11 figures, included
in this repository; figures regenerable via `make_figs.py`).
Front matter is roman-numbered; chapters arabic. Intermediate
build files are git-ignored in this directory.

## How Lean is treated

Chapter 7 (`chapters/ch7.tex`) is the contract: every Lean theorem is
first proved conventionally in Chapters 2–5, then mapped to its Lean
statement (`JasmineQEC.*`), proof method (`decide` = finite exhaustive
check, stated as such), and axiom audit result. Empirical findings
(RQ1–RQ4 statistics) are explicitly *not* claimed as Lean theorems.
No bibliographic entry or administrative detail has been invented:
the Bravyi et al. reference was verified against the publisher/arXiv
record (Nature 627, 778–782, 2024; arXiv:2308.07915).
