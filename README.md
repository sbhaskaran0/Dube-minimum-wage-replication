# Econ 430 Project 2: replication of Dube (2026), California's $20 fast-food minimum wage

Paper: Arindrajit Dube (2026), "Labor Market Effects of California's $20 Fast-Food Minimum Wage," NBER Working Paper 35171.

## Layout

| Path | What |
|---|---|
| `scripts/pull_data.py` | Downloads QCEW (BLS API), QWI (LEHD bulk files) and Census population; writes tidy extracts to `data/raw/` |
| `scripts/fetch.py` | Parallel byte-range downloader (the LEHD server is slow per connection) |
| `data/raw/SOURCES.md` | URLs, vintages, filters and checksums |
| `notebooks/01_descriptives.ipynb` | Paper summary, assumptions and decision log; variable construction; data checks; descriptive statistics; comparison with Dube's reported numbers |
| `outputs/figures/` | Saved figures |

## Reproduce

```
python -P scripts/pull_data.py qcew     # ~2 min
python -P scripts/pull_data.py pop
python -P scripts/pull_data.py qwi      # ~45 min; set QWI_DOWNLOAD_DIR to choose where the big .csv.gz files go
python -P scripts/pull_data.py qwi_fs   # California firm-size file, ~6 min
```

Then run `notebooks/01_descriptives.ipynb` top to bottom (Python 3.14, pandas 3.0, statsmodels 0.15, seaborn 0.13, scipy 1.18).
