# Paper (IEEE journal format)

`main.tex` is the paper in IEEEtran journal format (12 pages), `refs.bib` its references and `main.pdf` the compiled version.
It covers all experiments in this repository (1-16) plus the sensing-cost study (Experiment 17) and the
hidden-defect study (Experiment 18, PR #14), and the learned plan critic (Experiments 19 and 20, PR #16; `figures/rl_multi.png` is copied from that branch).

Values printed in **red** in the PDF (the `\TBD{}` command) are placeholders for the final Experiment 17
sensing results, which are still running. Search `main.tex` for `\TBD` to find them.

Build:

```
python paper/figures/make_figures.py      # figures from the result files
cd paper && latexmk -pdf main.tex
```

Needs a TeX Live installation with the IEEEtran class (`texlive-publishers` on Ubuntu).
`draft.md` is the earlier Markdown draft of Experiments 7-14.
