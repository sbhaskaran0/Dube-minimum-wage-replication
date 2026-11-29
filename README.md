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
| `notebooks/01_descriptives.ipynb` | Paper summary, assumptions and decision log; variable construction; data checks; descriptive statistics; comparison with Dube's reported numbers |
| `notebooks/02_estimation.ipynb` | Re-estimates Tables 1, 2 and C1 and Figures 2-3 (event-study DD/DDD, synthetic DiD, Ferman-Pinto SEs); code validated on the Prop 99 example |
| `notebooks/03_critique.ipynb` | Tests five of Dube's decisions (timeline/COVID, SDID intercept, pre-trends vs DDD, inference, weights) plus the ghost-gun regression checks |
| `outputs/figures/` | Saved figures |

## Reproduce

```
python -P scripts/pull_data.py qcew     # ~2 min
python -P scripts/pull_data.py pop
python -P scripts/pull_data.py qwi      # ~45 min; set QWI_DOWNLOAD_DIR to choose where the big .csv.gz files go
python -P scripts/pull_data.py qwi_fs   # California firm-size file, ~6 min
python -P scripts/pull_data.py covid    # OxCGRT state COVID stringency index (notebook 3)
python -P scripts/pull_data.py validation   # Prop 99 panel used to check the SDID code (notebook 2)
python -P scripts/make_nb2.py && python -P scripts/make_nb3.py   # regenerate notebooks 2 and 3
```

Then run the notebooks in order (03 takes about 2 minutes) (Python 3.14, pandas 3.0, statsmodels 0.15, seaborn 0.13, scipy 1.18).
