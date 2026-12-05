# Econ 430 Project 2: replication of Dube (2026), California's $20 fast-food minimum wage

Paper: Arindrajit Dube (2026), "Labor Market Effects of California's $20 Fast-Food Minimum Wage," NBER Working Paper 35171.

## Layout

| Path | What |
|---|---|
| `scripts/pull_data.py` | Downloads QCEW (BLS API), QWI (LEHD bulk files) and Census population; writes tidy extracts to `data/raw/` |
| `scripts/fetch.py` | Parallel byte-range downloader (the LEHD server is slow per connection) |
| `data/raw/SOURCES.md` | URLs, vintages, filters and checksums |
| `scripts/ab1228.py` | Shared module: data loading, seasonal adjustment, DD and synthetic DiD estimators, Ferman-Pinto placebos, critique helpers |
| `scripts/make_nb*.py`, `scripts/nb_text*.py` | Generate the notebooks (code cells in `make_nb*`, markdown in `nb_text*`) |
| `notebooks/00_master.ipynb` | **The write-up.** One notebook combining the project document, Ketan's rewrite of notebook 2 and notebooks 01-04: the paper, data, replication, criticism and interpretation. Edited by hand; this is the version to read |
| `notebooks/01_descriptives.ipynb` | Paper summary, assumptions and decision log; variable construction; data checks; descriptive statistics; comparison with Dube's reported numbers |
| `notebooks/02_estimation.ipynb` | Re-estimates Tables 1, 2 and C1 and Figures 2-3 (event-study DD/DDD, synthetic DiD, Ferman-Pinto SEs); code validated on the Prop 99 example |
| `notebooks/03_critique.ipynb` | Tests five of Dube's decisions (timeline/COVID, SDID intercept, pre-trends vs DDD, inference, weights) plus the ghost-gun regression checks |
| `notebooks/04_paper_exhibits.ipynb` | Dube's Tables 1, 2, C1 and Figures 1-3 rebuilt in his format, each next to his original; California vs its DD and SDID counterfactuals (with and without the SDID intercept) |
| `scripts/make_master.py` | Built the first draft of `00_master.ipynb` from the sources. The notebook has been edited by hand since, so the script refuses to overwrite it without `--force` |
| `scripts/exhibits.py`, `scripts/dube_published.py` | Dube-style LaTeX/HTML tables and figure helpers; Dube's published numbers |
| `outputs/tables/` | LaTeX tables (`replication_tables.tex` compiles on its own; needs booktabs and threeparttable) |
| `outputs/figures/` | Saved figures (`dube_original/` holds his figures cropped from the PDF, for comparison) |

## Reproduce

```
python -P scripts/pull_data.py qcew     # ~2 min
python -P scripts/pull_data.py pop
python -P scripts/pull_data.py qwi      # ~45 min; set QWI_DOWNLOAD_DIR to choose where the big .csv.gz files go
python -P scripts/pull_data.py qwi_fs   # California firm-size file, ~6 min
python -P scripts/pull_data.py covid    # OxCGRT state COVID stringency index (notebook 3)
python -P scripts/pull_data.py validation   # Prop 99 panel used to check the SDID code (notebook 2)
python -P scripts/pull_data.py paper        # the NBER PDF, used by notebook 4 to crop Dube's figures (not committed)
python -P scripts/make_nb2.py && python -P scripts/make_nb3.py && python -P scripts/make_nb4.py   # regenerate notebooks 2-4
```

Then run the notebooks in order (03 takes about 2 minutes) (Python 3.14, pandas 3.0, statsmodels 0.15, seaborn 0.13, scipy 1.18).
