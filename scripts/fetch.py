"""Robust downloader for slow public servers (LEHD caps each connection at ~50-100 KB/s).

Splits a file into byte ranges, fetches the ranges in parallel threads with retries,
and stitches them together. Used by pull_data.py; can also be run directly:

    python fetch.py URL OUTFILE
"""
import sys
import time
import concurrent.futures as cf
from pathlib import Path

import requests

CHUNK = 2 * 1024 * 1024      # 2 MB per range request
HEADERS = {"User-Agent": "econ430-replication-script"}


def _get_range(url, start, end, tries=8):
    for k in range(tries):
        try:
            r = requests.get(url, headers={**HEADERS, "Range": f"bytes={start}-{end}"}, timeout=60)
            if r.status_code in (200, 206) and len(r.content) == end - start + 1:
                return r.content
        except requests.RequestException:
            pass
        time.sleep(2 * (k + 1))
    raise RuntimeError(f"range {start}-{end} failed for {url}")


def fetch(url, out, workers=12):
    """Download url to out with parallel range requests. Skips files already complete."""
    out = Path(out)
    head = requests.head(url, headers=HEADERS, timeout=60, allow_redirects=True)
    head.raise_for_status()
    size = int(head.headers["Content-Length"])
    if out.exists() and out.stat().st_size == size:
        return out
    ranges = [(s, min(s + CHUNK, size) - 1) for s in range(0, size, CHUNK)]
    with cf.ThreadPoolExecutor(workers) as ex:
        parts = list(ex.map(lambda r: _get_range(url, *r), ranges))
    tmp = out.with_suffix(out.suffix + ".part")
    tmp.write_bytes(b"".join(parts))
    assert tmp.stat().st_size == size
    tmp.replace(out)
    return out


if __name__ == "__main__":
    t = time.time()
    p = fetch(sys.argv[1], sys.argv[2])
    print(p, p.stat().st_size, f"{time.time() - t:.0f}s")
