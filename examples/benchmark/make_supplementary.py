"""
Build the supplementary material from examples/benchmark/results/*.json:

  supplementary/table_S1_benchmark.csv   one row per profile, file and mode, plus
                                         start-up times (mode "start-up ...")
  supplementary/figure_S1_benchmark.svg  profiling time vs file size, per profile

    python examples/benchmark/make_supplementary.py

Standard library only, so it runs in any environment.
"""
import csv
import glob
import json
import math
import os
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "supplementary")

# Profiles in the figure, from most to least powerful. docker-unlimited is left
# out of the figure (it overlaps "host") but kept in the table.
FIGURE_PROFILES = [
    ("host", "Test machine (22 threads)"),
    ("laptop-4e", "4 cores, 8 GB"),
    ("lowend-2e", "2 cores, 4 GB"),
    ("old-1lp", "1 low-power core, 2 GB"),
    ("minimal-half-lp", "½ low-power core, 2 GB"),
]
TABLE_ORDER = ["host", "docker-unlimited", "laptop-4e", "lowend-2e", "old-1lp", "minimal-half-lp"]
# Ordinal blue ramp (light = most powerful), validated: one hue, monotone
# lightness, lightest step >= 2:1 on white.
RAMP = ["#84b9f3", "#519ced", "#257de0", "#1b64be", "#0e3d7e"]
TEXT, TEXT_2, GRID, SURFACE = "#191919", "#666666", "#e6e6e6", "#ffffff"


def load():
    runs = {}
    for path in glob.glob(os.path.join(HERE, "results", "*.json")):
        with open(path) as f:
            d = json.load(f)
        runs[d["profile"]] = d
    return runs


def write_table(runs):
    path = os.path.join(OUT, "table_S1_benchmark.csv")
    cols = ["profile", "description", "usable_cpus", "cpu_quota", "memory_limit_gb", "duckdb_threads",
            "file", "establishments", "mode", "cold_s", "warm_median_s", "warm_min_s", "warm_max_s",
            "warm_median_csv_read_s", "warm_median_geometry_s", "peak_memory_mb", "repeats"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for name in TABLE_ORDER + sorted(set(runs) - set(TABLE_ORDER)):
            if name not in runs:
                continue
            run, m = runs[name], runs[name]["machine"]
            quota = m.get("cgroup_cpu_max") or "max"
            quota = "" if quota.startswith("max") else f"{int(quota.split()[0]) / int(quota.split()[1]):.2f}"
            mem = m.get("cgroup_memory_max")
            mem = "" if mem in (None, "max") else f"{int(mem) / 2**30:.0f}"
            for r in sorted(run["results"], key=lambda r: (r["rows"], r["mode"])):
                w.writerow([name, run["description"], m["usable_cpus"], quota, mem,
                            m.get("duckdb_threads_used", m.get("duckdb_threads")),
                            r["file"], r["rows"], "library" if r["mode"] == "lib" else "web upload",
                            f"{r['cold_total']:.3f}", f"{r['warm_median_total']:.3f}",
                            f"{r['warm_min_total']:.3f}", f"{r['warm_max_total']:.3f}",
                            "" if r["warm_median_read"] is None else f"{r['warm_median_read']:.2f}",
                            "" if r["warm_median_geom"] is None else f"{r['warm_median_geom']:.2f}",
                            r["rss_peak_mb"], r["repeats"]])
            for mode, label in (("lib", "start-up (library)"), ("web", "start-up (web app)")):
                st = (run.get("startup") or {}).get(mode)
                if st:
                    w.writerow([name, run["description"], m["usable_cpus"], quota, mem,
                                m.get("duckdb_threads_used", m.get("duckdb_threads")),
                                "", "", label, f"{st['cold_s']:.3f}", f"{st['warm_median_s']:.3f}",
                                f"{st['warm_min_s']:.3f}", f"{st['warm_max_s']:.3f}", "", "", "", st["repeats"]])
    return path


def write_figure(runs):
    W, H = 760, 460
    left, right, top, bottom = 70, 200, 56, 64
    pw, ph = W - left - right, H - top - bottom
    series = []
    for (name, label), color in zip(FIGURE_PROFILES, RAMP):
        if name in runs:
            pts = sorted((r["rows"], r["warm_median_total"]) for r in runs[name]["results"] if r["mode"] == "lib")
            series.append((label, color, pts))
    sizes = sorted({x for _, _, pts in series for x, _ in pts})
    ymax = math.ceil(max(y for _, _, pts in series for _, y in pts) + 0.4)
    lx0, lx1 = math.log10(sizes[0]), math.log10(sizes[-1])
    X = lambda v: left + (math.log10(v) - lx0) / (lx1 - lx0) * pw
    Y = lambda v: top + ph - v / ymax * ph

    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
         f'font-family="Helvetica, Arial, sans-serif">',
         f'<rect width="{W}" height="{H}" fill="{SURFACE}"/>',
         f'<text x="{left}" y="24" font-size="15" font-weight="bold" fill="{TEXT}">'
         'Time to profile a CSV of French schools, by computer profile</text>',
         f'<text x="{left}" y="42" font-size="12" fill="{TEXT_2}">'
         'Full inspection, library call; median of 7 runs. Lower is faster.</text>']
    step = 1 if ymax <= 8 else 2
    for v in range(0, ymax + 1, step):  # recessive horizontal grid + y labels
        o.append(f'<line x1="{left}" x2="{left + pw}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="{GRID}" stroke-width="1"/>')
        o.append(f'<text x="{left - 8}" y="{Y(v) + 4:.1f}" font-size="11" fill="{TEXT_2}" text-anchor="end">{v}</text>')
    for s in sizes:  # x ticks at the measured sizes
        o.append(f'<line x1="{X(s):.1f}" x2="{X(s):.1f}" y1="{top + ph}" y2="{top + ph + 4}" stroke="{TEXT_2}"/>')
        o.append(f'<text x="{X(s):.1f}" y="{top + ph + 18}" font-size="11" fill="{TEXT_2}" text-anchor="middle">{s:,}</text>')
    o.append(f'<line x1="{left}" x2="{left + pw}" y1="{top + ph}" y2="{top + ph}" stroke="{TEXT_2}" stroke-width="1"/>')
    o.append(f'<text x="{left + pw / 2}" y="{H - 18}" font-size="12" fill="{TEXT_2}" text-anchor="middle">'
             'Establishments in the file (log scale)</text>')
    o.append(f'<text transform="translate(20 {top + ph / 2}) rotate(-90)" font-size="12" fill="{TEXT_2}" '
             'text-anchor="middle">Seconds</text>')

    for label, color, pts in series:  # 2px lines, 8px markers with a 2px surface ring
        path = " ".join(f"{'M' if i == 0 else 'L'}{X(x):.1f},{Y(y):.1f}" for i, (x, y) in enumerate(pts))
        o.append(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="2" stroke-linejoin="round"/>')
        for x, y in pts:
            o.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="4" fill="{color}" stroke="{SURFACE}" stroke-width="2"/>')

    # Direct labels at the line ends (name + value), nudged apart to avoid overlap
    ends = sorted(((Y(pts[-1][1]), label, color, pts[-1][1]) for label, color, pts in series), reverse=True)
    placed, min_gap = [], 30
    for y, label, color, val in ends:
        y_lab = y if not placed or placed[-1] - y >= min_gap else placed[-1] - min_gap
        placed.append(y_lab)
        x0 = left + pw + 12
        o.append(f'<line x1="{x0}" x2="{x0 + 14}" y1="{y_lab:.1f}" y2="{y_lab:.1f}" stroke="{color}" stroke-width="3"/>')
        o.append(f'<text x="{x0 + 20}" y="{y_lab - 2:.1f}" font-size="11.5" fill="{TEXT}">{escape(label)}</text>')
        o.append(f'<text x="{x0 + 20}" y="{y_lab + 12:.1f}" font-size="11" fill="{TEXT_2}">{val:.2f} s</text>')
    o.append("</svg>")
    path = os.path.join(OUT, "figure_S1_benchmark.svg")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(o))
    return path


def main():
    os.makedirs(OUT, exist_ok=True)
    runs = load()
    print(write_table(runs))
    print(write_figure(runs))


if __name__ == "__main__":
    main()
