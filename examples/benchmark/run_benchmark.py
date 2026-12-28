"""
Run bench.py on every sample (one fresh process per file and mode) and save
the results with a description of the machine.

    python examples/benchmark/run_benchmark.py --profile host
    python examples/benchmark/run_benchmark.py --profile host --extra /path/to/full_register.csv

Results go to examples/benchmark/results/<profile>.json.
"""
import argparse
import glob
import json
import os
import platform
import subprocess
import sys
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")


def _read(path):
    try:
        with open(path) as f:
            return f.read().strip()
    except OSError:
        return None


def machine_info():
    cpu = None
    for line in (_read("/proc/cpuinfo") or "").splitlines():
        if line.startswith("model name"):
            cpu = line.split(":", 1)[1].strip()
            break
    mem_total = None
    for line in (_read("/proc/meminfo") or "").splitlines():
        if line.startswith("MemTotal"):
            mem_total = round(int(line.split()[1]) / 1024 / 1024, 1)
    import duckdb
    import geopandas
    import pandas
    return {
        "cpu_model": cpu,
        "usable_cpus": len(os.sched_getaffinity(0)),
        "cpuset": _read("/sys/fs/cgroup/cpuset.cpus.effective"),
        "cgroup_cpu_max": _read("/sys/fs/cgroup/cpu.max"),
        "cgroup_memory_max": _read("/sys/fs/cgroup/memory.max"),
        "host_memory_gb": mem_total,
        "duckdb_default_threads": duckdb.connect().execute("SELECT current_setting('threads')").fetchone()[0],
        "duckdb_threads_used": len(os.sched_getaffinity(0)),  # set by bench.py
        "os": platform.platform(), "python": platform.python_version(),
        "duckdb": duckdb.__version__, "geopandas": geopandas.__version__, "pandas": pandas.__version__,
    }


def measure_startup(repeats):
    out = subprocess.run([sys.executable, os.path.join(HERE, "bench_startup.py"), str(repeats)],
                         capture_output=True, text=True)
    if out.returncode != 0:
        sys.exit(f"bench_startup.py failed:\n{out.stderr[-2000:]}")
    return json.loads(out.stdout.strip().splitlines()[-1])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--profile", required=True, help="label for this machine / simulated machine")
    ap.add_argument("--description", default="")
    ap.add_argument("--repeats", type=int, default=7)
    ap.add_argument("--modes", default="lib,web")
    ap.add_argument("--extra", nargs="*", default=[], help="additional files, e.g. the full register")
    ap.add_argument("--out", default=os.path.join(HERE, "results"))
    ap.add_argument("--startup-repeats", type=int, default=5)
    ap.add_argument("--only-startup", action="store_true",
                    help="only measure start-up time and add it to the existing results/<profile>.json")
    args = ap.parse_args()

    startup = measure_startup(args.startup_repeats)
    print(f"{args.profile:>14} start-up: library {startup['lib']['warm_median_s']:.2f}s, "
          f"web app {startup['web']['warm_median_s']:.2f}s (median of {args.startup_repeats})", flush=True)
    if args.only_startup:
        with open(os.path.join(HERE, "results", f"{args.profile}.json")) as f:
            existing = json.load(f)
        existing["startup"] = startup
        os.makedirs(args.out, exist_ok=True)
        with open(os.path.join(args.out, f"{args.profile}.json"), "w") as f:
            json.dump(existing, f, indent=1)
        return

    files = sorted(glob.glob(os.path.join(DATA, "annuaire_education_[0-9]*.csv")),
                   key=lambda p: int(p.rsplit("_", 1)[1].split(".")[0])) + args.extra
    results = []
    for path in files:
        for mode in args.modes.split(","):
            out = subprocess.run([sys.executable, os.path.join(HERE, "bench.py"), path, mode, str(args.repeats)],
                                 capture_output=True, text=True, env={**os.environ, "SECRET_KEY": "benchmark"})
            if out.returncode != 0:
                sys.exit(f"bench.py failed on {path} ({mode}):\n{out.stderr[-2000:]}")
            r = json.loads(out.stdout.strip().splitlines()[-1])
            results.append(r)
            print(f"{args.profile:>14} {r['file']:<32} {mode:<3} rows={r['rows']:<6} "
                  f"warm={r['warm_median_total']:.3f}s cold={r['cold_total']:.3f}s rss={r['rss_peak_mb']}MB", flush=True)

    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, f"{args.profile}.json"), "w") as f:
        json.dump({"profile": args.profile, "description": args.description,
                   "date": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                   "machine": machine_info(), "startup": startup, "results": results}, f, indent=1)


if __name__ == "__main__":
    main()
