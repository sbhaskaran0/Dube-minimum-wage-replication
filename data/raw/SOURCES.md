# Raw data sources

All files were pulled on 2026-11-23 by `scripts/pull_data.py`. Nothing in `data/raw/` is edited by hand.

## QCEW (BLS Quarterly Census of Employment and Wages)

- **File:** `qcew/qcew_state_private_2015_2025.csv` (md5 `a74ae0b1e11ff364e3a7a17de6791b04`)
- **Source:** BLS QCEW open-data API, industry slices: `https://data.bls.gov/cew/data/api/{year}/{qtr}/industry/{code}.csv`
- **Slices:** NAICS 722513 (limited-service restaurants), 722511 (full-service restaurants), 72 (accommodation and food services), 56 (administrative and waste services), supersector 1021 (trade, transportation and utilities), 10 (total, all industries); 2015Q1–2025Q4.
- **Rows kept:** state-level rows (`area_fips` = `SS000`), private ownership (`own_code` = 5), all 50 states + DC + PR + VI. Columns: `area_fips, own_code, industry_code, agglvl_code, size_code, year, qtr, disclosure_code, qtrly_estabs, month1-3_emplvl, total_qtrly_wages, avg_wkly_wage`.
- **Suppression:** `disclosure_code = N` marks a suppressed cell (employment and wages published as 0). In this pull only NAICS 72 in 2025Q1 for AK, DC, ND, VT and WY is suppressed.

## QWI (Census LEHD Quarterly Workforce Indicators)

- **Release:** R2026Q2 (files dated 2026-06-04 for CA; `version_qwi.txt`: QWI_F 1991:3–2025:3, QWI_FS 1991:3–2025:2). Dube (2026) used R2026Q1; the R2026Q1 archive on the LEHD server now contains only Arkansas.
- **Source:** `https://lehd.ces.census.gov/data/qwi/R2026Q2/{st}/qwi_{st}_{file}.csv.gz` for CA + the 20 control states.
  - `se_f_gs_n6_op_u`: state, 6-digit NAICS, private ownership (A05), not seasonally adjusted, all firm sizes and ages.
  - `se_f_gs_ns_op_u`: same, NAICS sectors (incl. `00` = all private industries).
  - `se_fs_gs_n6_op_u`: same as n6, by firm size (California only).
- **Rows kept:** all workers (`sex` = 0, `education` = E0); industries 722513 and 722511 from the n6 files; `00, 72, 22, 42, 44-45, 48-49, 56` from the sector files. Columns: keys + `Emp, EmpEnd, EmpS, HirA, Sep, TurnOvrS, EarnBeg, EarnS, Payroll` and their status flags.
- **Files:** `qwi/qwi_state_722513_722511.csv`, `qwi/qwi_state_sectors.csv`, `qwi/qwi_ca_firmsize_722513_722511.csv`. MD5s of the source `.csv.gz` files are in `qwi/qwi_source_md5.csv` and `qwi/qwi_fs_source_md5.csv`.
- **Status flags** (LEHD `label_flags.csv`): -2 no data, -1 cannot compute, 1 OK, 5 suppressed, 6/7 derived from other measures, 9 distorted (fuzzed) value released, 10/12 aggregates, 11 aggregate not released.
- **Why bulk files:** Dube pulled through the Census API, which now requires a key. The bulk files contain the same tabulations.

## Population (Census Bureau population estimates)

- `census_pop/sc-est2020int-alldata6.csv` (md5 `8474352f5668e52b4d3547dd119e9a39`): 2010–2020 intercensal state estimates by age, sex, race (six mutually exclusive groups) and Hispanic origin. `https://www2.census.gov/programs-surveys/popest/datasets/2010-2020/intercensal/state/asrh/sc-est2020int-alldata6.csv`. Totals = sum over race and age for `SEX = 0`, `ORIGIN = 0`. (The `alldata5` file uses overlapping "alone or in combination" race groups and overstates totals by ~7%.)
- `census_pop/NST-EST2025-ALLDATA.csv` (md5 `e8cc8ac590ffe5708a2341aea654a115`): Vintage 2025 state totals, 2020–2025. `https://www2.census.gov/programs-surveys/popest/datasets/2020-2025/state/totals/NST-EST2025-ALLDATA.csv`.

## COVID policy stringency (notebook 3)

- **File:** `covid/oxcgrt_state_quarter.csv` (pulled 2026-11-28): quarterly mean of the daily `StringencyIndex` (0-100), state-wide jurisdiction rows, CA + 20 controls, 2020Q1-2022Q4. Treated as 0 outside that range.
- **Source:** Oxford COVID-19 Government Response Tracker, US states: `https://raw.githubusercontent.com/OxCGRT/USA-covid-policy/master/data/OxCGRT_US_latest.csv` (source md5 in `covid/oxcgrt_source_md5.csv`).

## SDID validation data (notebook 2)

- **File:** `validation/california_prop99.csv` (md5 `76ab9d2395c9bc223f5942a37b09c4c6`): the California Prop 99 cigarette panel from the `synthdid` package, `https://raw.githubusercontent.com/synth-inference/synthdid/master/data/california_prop99.csv`. Arkhangelsky et al. (2021) report an SDID estimate of -15.6; our code returns -15.61.

## Non-increaser control states (notebook 3, Section 8)

No data file. The four states added to Dube's 20 (Arkansas, Massachusetts, New Mexico, West Virginia) have the same basic minimum wage on January 1, 2023 (or earlier), on January 1, 2024, and on the current list. Sources:
- U.S. DOL, "Changes in Basic Minimum Wages in Non-Farm Employment Under State Law: Selected Years 1968 to 2024", https://www.dol.gov/agencies/whd/state/minimum-wage/history (January 1 rates; revised January 2025);
- U.S. DOL, "State Minimum Wage Laws", https://www.dol.gov/agencies/whd/minimum-wage/state (updated November 5, 2026).

Both were read on 2026-11-28. Florida and Virginia were also flat on January 1, 2023 and 2024 but are higher on the current list, so they are excluded.
