"""
Print Markdown tables from examples/benchmark/results/*.json.

    python examples/benchmark/summarize.py
"""
import glob
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ORDER = ["host", "docker-unlimited", "laptop-4e", "lowend-2e", "old-1lp", "minimal-half-lp"]


def load():
    runs = {}
    for path in glob.glob(os.path.join(HERE, "results", "*.json")):
        with open(path) as f:
            d = json.load(f)
        runs[d["profile"]] = d
    return [runs[p] for p in ORDER if p in runs] + [r for p, r in sorted(runs.items()) if p not in ORDER]


def fmt(v, digits=2):
    return "–" if v is None else f"{v:.{digits}f}"


def main():
    runs = load()
    sizes = sorted({r["rows"] for run in runs for r in run["results"]})

    print("### Profiles\n")
    print("| Profile | Description | Usable CPUs | DuckDB threads | Memory limit |")
    print("|---|---|---:|---:|---:|")
    for run in runs:
        m = run["machine"]
        mem = m.get("cgroup_memory_max")
        mem = "none" if mem in (None, "max") else f"{int(mem) / 2**30:.0f} GB"
        quota = m.get("cgroup_cpu_max") or ""
        cpus = str(m["usable_cpus"])
        if quota and not quota.startswith("max"):
            q, period = quota.split()
            cpus += f" (quota {int(q) / int(period):.1f} CPU)"
        print(f"| `{run['profile']}` | {run['description']} | {cpus} | {m.get('duckdb_threads_used', m.get('duckdb_threads'))} | {mem} |")

    for mode, title in (("lib", "Full profiling, library call (median of warm runs, seconds)"),
                        ("web", "Upload through the web app (median of warm runs, seconds)")):
        print(f"\n### {title}\n")
        print("| Profile | " + " | ".join(f"{n:,}" for n in sizes) + " |")
        print("|---|" + "---:|" * len(sizes))
        for run in runs:
            by = {r["rows"]: r for r in run["results"] if r["mode"] == mode}
            print(f"| `{run['profile']}` | " + " | ".join(fmt(by.get(n, {}).get("warm_median_total")) for n in sizes) + " |")

    print("\n### CSV read step only (library call, seconds, as logged by the tool)\n")
    print("| Profile | " + " | ".join(f"{n:,}" for n in sizes) + " |")
    print("|---|" + "---:|" * len(sizes))
    for run in runs:
        by = {r["rows"]: r for r in run["results"] if r["mode"] == "lib"}
        print(f"| `{run['profile']}` | " + " | ".join(fmt(by.get(n, {}).get("warm_median_read")) for n in sizes) + " |")

    print("\n### Peak memory of the process (library call, MB)\n")
    print("| Profile | " + " | ".join(f"{n:,}" for n in sizes) + " |")
    print("|---|" + "---:|" * len(sizes))
    for run in runs:
        by = {r["rows"]: r for r in run["results"] if r["mode"] == "lib"}
        print(f"| `{run['profile']}` | " + " | ".join(str(by.get(n, {}).get("rss_peak_mb", "–")) for n in sizes) + " |")


if __name__ == "__main__":
    main()
