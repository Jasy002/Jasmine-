# Dissertation presentation (Beamer)

12-slide, 16:9 Beamer deck for Jasmine Sultana's M.Tech dissertation,
*Joint Logical Decisions in Bivariate Bicycle Blocks* (Vidyasagar University).

- `main.tex` — slide source (exactly 12 frames, 16:9, VU palette + logo).
- `main.pdf` — compiled deck (12 pages).
- `make_talk_figs.py` — regenerates the presentation-optimised figures from
  the committed `results/*.json`.
- `figs/` — generated vector PDFs used in the slides: `talk_burst`,
  `talk_decomp`, `talk_rulec`, `talk_calibration`, `talk_spacetime`.

## Build

```sh
cd docs/presentation
tectonic main.tex
```

Regenerate the figures from the repository root:

```sh
python3 docs/presentation/make_talk_figs.py
```

## Slide outline

1. Title
2. Why joint logical decisions? (RQ1–RQ4)
3. System, decoder, and evidence standard
4. RQ1 — Logical failures burst strongly
5. RQ1 — Mechanism: BP non-convergence manufactures bursts
6. RQ2 — Three decision rules, three losses
7. RQ2 — Rule C: small but statistically established gain
8. RQ3 — Posteriors are calibrated and failure-predictive
9. RQ3 — Selective escalation captures the OSD gain cheaply
10. RQ4 — Bursts persist with repeated noisy rounds
11. Formal layer — Lean 4 library `JasmineQEC`
12. Conclusions and next steps
