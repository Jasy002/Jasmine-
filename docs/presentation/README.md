# Dissertation presentation (Beamer)

12-slide, 16:9 IEEE-style academic Beamer deck for Jasmine Sultana's
M.Tech dissertation, *Joint Logical Decisions in Bivariate Bicycle Blocks*
(Vidyasagar University). The deck follows the IEEE-style sequence
title, introduction, literature review and gap, motivation and research
questions, proposed framework, theoretical and experimental results,
conclusion, references and closing thanks, with VU palette and logo.

- `main.tex` — slide source (exactly 12 frames, 16:9, VU palette + logo).
- `main.pdf` — compiled deck (12 pages).
- `main.pptx` — PowerPoint version of the same 12-slide deck (16:9). Each slide is a 400-DPI
  render of `main.pdf` for exact visual fidelity, with the slide text included in the speaker
  notes. Edit `main.tex` and rebuild the PDF first if the content changes.
- `slide_blog.tex` / `slide_blog.pdf` — slide-by-slide technical
  companion for reading and presenting the deck (5-page A4 PDF, built
  from the LaTeX source).
- `speaker_script.md` — full word-for-word speaking script for all 12
  slides (about 16–18 minutes), with timing cues, stage directions and
  the key numbers checked against the committed results.
- `speaker_script_bn.md` — slide-by-slide Bengali speaking script and
  key takeaways for the same 12 slides.
- `make_talk_figs.py` — regenerates the presentation-optimised figures from
  the committed `results/*.json`.
- `figs/` — generated vector PDFs used in the slides: `talk_rq1`,
  `talk_rulec`, `talk_calibration`, `talk_spacetime`.

## Build

```sh
cd docs/presentation
tectonic main.tex
tectonic slide_blog.tex
```

Regenerate the figures from the repository root:

```sh
python3 docs/presentation/make_talk_figs.py
```

## Slide outline

1. Title
2. I. Introduction to the Problem
3. II. Literature Review and Research Gap
4. III. Motivation and Research Questions
5. IV. Proposed Framework for Solving the Questions
6. V. Theoretical Results and Analysis: Decision-Rule Optimality
7. V-A. Experimental Results and Analysis: Failure Bursts
8. V-B. Experimental Results and Analysis: Rule C Evaluation
9. V-C. Experimental Results and Analysis: Calibration and Escalation
10. V-D. Experimental Results and Analysis: Repeated Rounds
11. VI. Conclusion and Future Work
12. References and Acknowledgements (selected references and Thank You / Q&A)
