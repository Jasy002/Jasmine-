# Thesis manuscript

LaTeX source of the M.Tech dissertation *Joint Logical Decisions in
Bivariate Bicycle Blocks: Failure Bursts, Decision Rules, Calibration,
and a Formally Verified $\mathbb{F}_2$ Layer* by **Jasmine Sultana**,
submitted to the Department of Computer Science, Vidyasagar University,
Midnapore, in partial fulfilment of the requirements for the degree of
Master of Technology in Computer Science with Artificial Intelligence.
Supervisor: **Dr. Soamdeep Singha**, Assistant Professor, Department of
Computer Science.

## Vidyasagar University structure and format

The manuscript was restructured from the earlier MIT-style layout to
follow the Vidyasagar University (VU) format, using these official
sources:

- **VU Ph.D. Regulations 2022**, format clause 13.14 (A4, 12 pt Times
  New Roman, 1.5 line spacing, author-year references in APA/Chicago/
  Harvard style) and cover clause 13.5 (title, researcher, supervisor,
  department, university, year).
- **Vidyasagar University Doctoral Committee (VUDC)** thesis component
  order.
- **M.Tech CSE-AI syllabus** (`LINKID=718`) for the programme name.

Implemented order:

Title $\rightarrow$ Certificate $\rightarrow$ Abstract $\rightarrow$
Declaration $\rightarrow$ Acknowledgement $\rightarrow$ Contents
$\rightarrow$ List of Tables $\rightarrow$ List of Figures
$\rightarrow$ List of Abbreviations and Symbols $\rightarrow$ Chapters
1--8 $\rightarrow$ Summary $\rightarrow$ Appendices A--C
$\rightarrow$ Bibliography.

Typography and layout:

- A4, 12 pt Times-style type, one-and-a-half line spacing.
- Left/spine margin 1.5 in; top, bottom and right margins 1 in.
- Centred page numbers at the bottom; no running heads.
- Chapter openings centred as **CHAPTER X** above the chapter title.
- Official Vidyasagar University logo on the cover.
- Front matter in roman numerals (title page unnumbered but counted as
  page i; certificate is page ii through abbreviations page xi);
  chapters restart at Arabic page 1.
- References use author--year `natbib` (`authoryear,round`) with
  `\bibliographystyle{apalike}`, and citations use `\citep`/`\citet`.

**Font note.** The local Termux/Tectonic toolchain does not provide the
literal Times New Roman font file. The body therefore uses the
metric-compatible Times clone TeX Gyre Termes via `newtxtext` and
`newtxmath` at 12 pt. If the department requires the literal Times New
Roman font, compile on a system where it is installed and map it
explicitly. `newtxtext,newtxmath` must be loaded after
`amsmath,amssymb,amsthm,mathtools`; loading `newtxmath` earlier fails
with `Command '\Bbbk' already defined`.

## Administrative details to verify before submission

Candidate details used in the title page, certificate and declaration:
Jasmine Sultana; Roll No. `VU/PG/100/25/40/05-IIIS-0010`; Registration
No. `0000966 of 2023-2024`; M.Tech in Computer Science with Artificial
Intelligence. Place: Midnapore. Date: December 2026. Examination
identifiers from the admit card (USIN, ABC ID) are intentionally
omitted.

- **Head of Department (certificate):** the certificate currently names
  `Prof. (Dr.) Biswapati Jana`, compiled from public Vidyasagar
  University pages and third-party pages. **Verify this name and
  designation with the department before submission**, and update
  `main.tex` if it differs. Do not submit with an unverified name.
- **Signatures:** supervisor, Head of Department and External Examiner
  signature lines are left blank for signing.
- **Date and place:** update `December 2026` and `Midnapore` in
  `main.tex` if the submission date changes.
- **Certificate/declaration wording:** if the university supplies a
  current prescribed template superseding the wording used here,
  substitute it.

## Changes and scientific scope

Scientific content, claims, data and Lean material are preserved from
the original manuscript. Changes are limited to VU formatting,
front/back-matter structure, citation presentation, and typographic
wrapping:

- Added the VU cover, supervisor certificate, declaration,
  acknowledgement, abstract (trimmed to fit one page), list of
  abbreviations and symbols (one page), and a Summary chapter placed
  after Chapter 8 before the appendices.
- Reordered front matter and lists to the VU sequence; set chapter
  headings, margins, spacing, page numbering, hyperlinks and font.
- Converted citations to author--year `\citep`/`\citet` form without
  changing references or claims.
- Set code verbatim blocks in Appendix B and the Chapter 7 axiom-audit
  listing in `\footnotesize`. The audit listing places each declaration
  and its axiom list on two lines to fit the page width, with a visible
  note disclosing this; the audit output is otherwise verbatim.

The 54-page PDF contains 11 figures, 9 tables and 85 references.
Chapter 7 (`chapters/ch7.tex`) remains the Lean contract: every Lean
theorem maps to a conventional proof in the text, with proof method and
axiom audit stated. Empirical findings (RQ1--RQ4 statistics) are
explicitly not claimed as Lean theorems, and the in-progress
rank-certificate Lean work (`lean/JasmineQEC/Rank72.lean`) is not
claimed. The Bravyi et al. reference was verified against the
publisher/arXiv record (Nature 627, 778--782, 2024; arXiv:2308.07915).

## Build

With Tectonic (developed with Tectonic 0.16.9):

```bash
cd docs/thesis
tectonic --keep-logs main.tex
```

Tectonic fetches packages on demand and runs BibTeX automatically.
The alternative with a TeX Live/MiKTeX installation is:

```bash
cd docs/thesis
pdflatex -interaction=nonstopmode main.tex
bibtex main
pdflatex -interaction=nonstopmode main.tex
pdflatex -interaction=nonstopmode main.tex
```

Output: `main.pdf` (54 pages). Intermediate build files are git-ignored
in this directory. Figures are regenerated from committed
`results/*.json` by running `python3 docs/thesis/make_figs.py` from the
repository root (NumPy, SciPy and Matplotlib required).
