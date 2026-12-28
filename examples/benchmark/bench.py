"""
Time one file through Geodata Inspector and print one JSON line.

    python bench.py <file> <lib|web> <repeats>

lib : geodata_inspector.core.inspect_file with the France localisation
      (what MetadataExtractor(country="france") runs), reference layer preloaded.
web : POST /upload through the Flask app (test client, no network), which also
      builds the map preview and the JSON response.

The first call is reported as "cold"; then <repeats> "warm" calls follow in
the same process. Phase times (CSV read, geometry) come from the tool's log.
Set GEODATA_REPO to the repository root if this file has been moved.
"""
import io
import json
import os
import re
import resource
import statistics
import sys
import time
from contextlib import redirect_stdout

REPO = os.environ.get("GEODATA_REPO") or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [REPO, os.path.join(REPO, "web_app")]

path, mode, reps = sys.argv[1], sys.argv[2], int(sys.argv[3])

# DuckDB sizes its thread pool from the host's core count and ignores Docker's
# --cpuset-cpus restriction. On a real machine with N cores it would use N
# threads, so pass the number of CPUs this process may actually run on.
# Outside a restricted container this equals DuckDB's default.
import duckdb  # noqa: E402

USABLE_CPUS = len(os.sched_getaffinity(0))
_connect = duckdb.connect


def _connect_with_usable_cpus(database=":memory:", *args, **kwargs):
    config = dict(kwargs.pop("config", None) or {})
    config.setdefault("threads", USABLE_CPUS)
    return _connect(database, *args, config=config, **kwargs)


duckdb.connect = _connect_with_usable_cpus


def _phase(pattern, log):
    m = re.search(pattern, log)
    return float(m.group(1)) if m else None


with redirect_stdout(io.StringIO()):
    import geodata_inspector.core as core
    from geodata_inspector.localisation import LOCALISATIONS
    if mode == "web":
        from web_app.app import app
        client = app.test_client()
    else:
        import geopandas as gpd
        loc = LOCALISATIONS["france"]
        ref = gpd.read_file(os.path.join(REPO, "reference_file", loc["reference_file"])).to_crs(loc["metric_crs"])
rss_base_mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024


def run():
    log = io.StringIO()
    with redirect_stdout(log):
        t0 = time.perf_counter()
        if mode == "web":
            with open(path, "rb") as f:
                r = client.post("/upload", data={"file": (f, os.path.basename(path))},
                                content_type="multipart/form-data")
            body = r.get_json(silent=True) or {}
            if r.status_code != 200 or "error" in body:
                raise RuntimeError(f"upload failed: {r.status_code} {str(body)[:300]}")
            summary = dict(body.get("summary", []))
        else:
            core.summary_rows.clear()
            core.last_gdf = None
            core.inspect_file(path, ref, geo_key_patterns=loc["geo_keys"],
                              wgs84_bounds=loc["wgs84_bounds"], metric_crs=loc["metric_crs"])
            summary = core.summary_rows[-1]
        total = time.perf_counter() - t0
    text = log.getvalue()
    return {"total": total,
            "read": _phase(r"CSV read in ([0-9.]+)s", text),
            "geom": _phase(r"Geometry processing done in ([0-9.]+)s", text),
            "rows": summary.get("Nb lignes"), "crs": summary.get("CRS")}


cold = run()
warm = [run() for _ in range(reps)]


def med(key):
    vals = [w[key] for w in warm if w[key] is not None]
    return statistics.median(vals) if vals else None


print(json.dumps({
    "file": os.path.basename(path), "mode": mode, "repeats": reps,
    "rows": cold["rows"], "crs": cold["crs"],
    "cold_total": cold["total"],
    "warm_median_total": med("total"), "warm_min_total": min(w["total"] for w in warm),
    "warm_max_total": max(w["total"] for w in warm),
    "warm_median_read": med("read"), "warm_median_geom": med("geom"),
    "rss_base_mb": round(rss_base_mb), "rss_peak_mb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024),
}))
