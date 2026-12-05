"""Pull the public data behind Dube (2026), "Labor Market Effects of California's $20
Fast-Food Minimum Wage" (NBER WP 35171), and save tidy raw extracts.

    python -P scripts/pull_data.py qcew      # BLS QCEW open-data API, ~1 min
    python -P scripts/pull_data.py pop       # Census population estimates
    python -P scripts/pull_data.py qwi       # LEHD QWI bulk files, ~20 min (slow server)
    python -P scripts/pull_data.py qwi_fs    # QWI firm-size file, California only

Outputs go to data/raw/{qcew,qwi,census_pop}/. Full QWI .csv.gz files are downloaded to a
temporary folder (DOWNLOAD_DIR), filtered to the rows we need, then deleted.
"""
import io
import os
import sys
import time
import hashlib
import concurrent.futures as cf
from pathlib import Path

import pandas as pd
import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fetch import fetch   # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
DOWNLOAD_DIR = Path(os.environ.get("QWI_DOWNLOAD_DIR", ROOT / "_downloads"))

# California plus Dube's 20 federal-$7.25 control states (Section 2.2)
STATES = "ca al ga ia id in ks ky la ms nc nd nh ok pa sc tn tx ut wi wy".split()

# ---------------------------------------------------------------- QCEW
QCEW_INDUSTRIES = ["722513", "722511", "72", "1021", "56", "10"]
QCEW_YEARS = range(2015, 2026)
QCEW_KEEP = ["area_fips", "own_code", "industry_code", "agglvl_code", "size_code", "year", "qtr",
             "disclosure_code", "qtrly_estabs", "month1_emplvl", "month2_emplvl", "month3_emplvl",
             "total_qtrly_wages", "avg_wkly_wage"]


def _qcew_slice(year, qtr, ind, tries=6):
    url = f"https://data.bls.gov/cew/data/api/{year}/{qtr}/industry/{ind}.csv"
    for k in range(tries):
        try:
            r = requests.get(url, timeout=120, headers={"User-Agent": "Mozilla/5.0 (econ430 replication)"})
            break
        except requests.RequestException:
            time.sleep(3 * (k + 1))
    else:
        raise RuntimeError(f"failed: {url}")
    if r.status_code == 404:
        return None
    r.raise_for_status()
    d = pd.read_csv(io.StringIO(r.text), dtype=str)
    # state rows ("06000"), private ownership (own_code 5); all 50 states + DC are kept
    d = d[d["area_fips"].str.match(r"^\d\d000$") & (d["own_code"] == "5")]
    return d[QCEW_KEEP]


def pull_qcew():
    jobs = [(y, q, i) for y in QCEW_YEARS for q in range(1, 5) for i in QCEW_INDUSTRIES]
    with cf.ThreadPoolExecutor(3) as ex:
        parts = list(ex.map(lambda a: _qcew_slice(*a), jobs))
    missing = [j for j, p in zip(jobs, parts) if p is None]
    out = pd.concat([p for p in parts if p is not None], ignore_index=True)
    path = RAW / "qcew" / "qcew_state_private_2015_2025.csv"
    out.to_csv(path, index=False)
    print(path, out.shape, "| slices not yet published:", sorted({(y, q) for y, q, _ in missing}))


# ---------------------------------------------------------------- Population
POP_URLS = {
    # alldata6 = six mutually exclusive race groups, so summing over race gives the total population
    # (alldata5 uses overlapping "alone or in combination" groups and would double count)
    "sc-est2020int-alldata6.csv":
        "https://www2.census.gov/programs-surveys/popest/datasets/2010-2020/intercensal/state/asrh/sc-est2020int-alldata6.csv",
    "NST-EST2025-ALLDATA.csv":
        "https://www2.census.gov/programs-surveys/popest/datasets/2020-2025/state/totals/NST-EST2025-ALLDATA.csv",
}


def pull_pop():
    for name, url in POP_URLS.items():
        p = fetch(url, RAW / "census_pop" / name, workers=4)
        print(p, p.stat().st_size)


# ---------------------------------------------------------------- QWI
QWI_RELEASE = "R2026Q2"   # closest complete release to Dube's R2026Q1 (only AR survives in that archive)
QWI_BASE = f"https://lehd.ces.census.gov/data/qwi/{QWI_RELEASE}"
QWI_VARS = ["Emp", "EmpEnd", "EmpS", "HirA", "Sep", "TurnOvrS", "EarnBeg", "EarnS", "Payroll"]
QWI_KEEP = (["geography", "ind_level", "industry", "ownercode", "firmsize", "year", "quarter"]
            + QWI_VARS + ["s" + v for v in QWI_VARS])
SECTORS = ["00", "72", "22", "42", "44-45", "48-49", "56"]   # all private, plus the low-wage composite pieces


def _qwi_file(st, kind, industries):
    """Download one bulk QWI file, keep all-worker rows (sex 0, education E0) for chosen industries."""
    name = f"qwi_{st}_{kind}_op_u.csv.gz"
    gz = fetch(f"{QWI_BASE}/{st}/{name}", DOWNLOAD_DIR / name, workers=16)
    keep = []
    for chunk in pd.read_csv(gz, dtype=str, chunksize=500_000):
        keep.append(chunk[(chunk["sex"] == "0") & (chunk["education"] == "E0")
                          & chunk["industry"].isin(industries)][QWI_KEEP])
    out = pd.concat(keep, ignore_index=True)
    md5 = hashlib.md5(gz.read_bytes()).hexdigest()
    gz.unlink()
    print(f"{name}: {len(out)} rows kept, md5 {md5}", flush=True)
    return out, (name, md5)


def pull_qwi():
    DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)
    n6, ns, sums = [], [], []
    for st in STATES:
        a, s1 = _qwi_file(st, "se_f_gs_n6", ["722513", "722511"])
        b, s2 = _qwi_file(st, "se_f_gs_ns", SECTORS)
        n6.append(a); ns.append(b); sums += [s1, s2]
    pd.concat(n6).to_csv(RAW / "qwi" / "qwi_state_722513_722511.csv", index=False)
    pd.concat(ns).to_csv(RAW / "qwi" / "qwi_state_sectors.csv", index=False)
    pd.DataFrame(sums, columns=["file", "md5"]).to_csv(RAW / "qwi" / "qwi_source_md5.csv", index=False)


def pull_qwi_fs():
    DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)
    a, s = _qwi_file("ca", "se_fs_gs_n6", ["722513", "722511"])
    a.to_csv(RAW / "qwi" / "qwi_ca_firmsize_722513_722511.csv", index=False)
    pd.DataFrame([s], columns=["file", "md5"]).to_csv(RAW / "qwi" / "qwi_fs_source_md5.csv", index=False)


# ---------------------------------------------------------------- GitHub-hosted files
def _get(url, out):
    """Plain download (GitHub raw serves gzip-encoded bodies, so byte ranges in fetch() do not line up)."""
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    r = requests.get(url, timeout=600, headers={"User-Agent": "econ430-replication-script"})
    r.raise_for_status()
    out.write_bytes(r.content)
    return out


# ---------------------------------------------------------------- COVID policy stringency (critique notebook)
OXCGRT_URL = "https://raw.githubusercontent.com/OxCGRT/USA-covid-policy/master/data/OxCGRT_US_latest.csv"


def pull_covid():
    """OxCGRT US state stringency index (0-100), daily -> state x quarter mean, CA + 20 controls."""
    DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)
    raw = _get(OXCGRT_URL, DOWNLOAD_DIR / "OxCGRT_US_latest.csv")
    md5 = hashlib.md5(raw.read_bytes()).hexdigest()
    d = pd.read_csv(raw, dtype={"RegionCode": str, "Date": str, "Jurisdiction": str}, low_memory=False)
    col = next(c for c in ["StringencyIndex_Average", "StringencyIndex", "StringencyIndexForDisplay"] if c in d)
    if "Jurisdiction" in d:
        d = d[d["Jurisdiction"] == "STATE_WIDE"]
    d = d[d["RegionCode"].str.lower().isin([f"us_{s}" for s in STATES])].copy()
    d["state"] = d["RegionCode"].str[-2:]
    d["yq"] = pd.PeriodIndex(pd.to_datetime(d["Date"], format="%Y%m%d"), freq="Q").astype(str)
    out = (d.groupby(["state", "yq"])[col].mean().rename("stringency").reset_index())
    (RAW / "covid").mkdir(parents=True, exist_ok=True)
    out.to_csv(RAW / "covid" / "oxcgrt_state_quarter.csv", index=False)
    pd.DataFrame([["OxCGRT_US_latest.csv", md5, col]], columns=["file", "md5", "column"]).to_csv(
        RAW / "covid" / "oxcgrt_source_md5.csv", index=False)
    raw.unlink()
    print(out.shape, out["yq"].min(), "to", out["yq"].max(), "| column:", col, "| md5", md5)


# ---------------------------------------------------------------- SDID validation data
PROP99_URL = "https://raw.githubusercontent.com/synth-inference/synthdid/master/data/california_prop99.csv"


def pull_validation():
    """California Prop 99 cigarette panel used by Arkhangelsky et al. (2021); checks our SDID code."""
    p = _get(PROP99_URL, RAW / "validation" / "california_prop99.csv")
    print(p, p.stat().st_size, hashlib.md5(p.read_bytes()).hexdigest())


# ---------------------------------------------------------------- the paper itself (notebook 4 crops its figures)
PAPER_URL = "https://www.nber.org/system/files/working_papers/w35171/w35171.pdf"


def pull_paper():
    out = RAW / "paper" / "w35171.pdf"
    out.parent.mkdir(parents=True, exist_ok=True)
    r = requests.get(PAPER_URL, timeout=300, headers={"User-Agent": "Mozilla/5.0"})
    r.raise_for_status()
    out.write_bytes(r.content)
    print(out, len(r.content), hashlib.md5(r.content).hexdigest())


if __name__ == "__main__":
    {"qcew": pull_qcew, "pop": pull_pop, "qwi": pull_qwi, "qwi_fs": pull_qwi_fs,
     "covid": pull_covid, "validation": pull_validation, "paper": pull_paper}[sys.argv[1]]()
