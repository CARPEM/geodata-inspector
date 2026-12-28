"""
Time how long Geodata Inspector takes to start, and print one JSON line.

    python bench_startup.py <repeats>

Each run launches a new Python process and times it from launch until the tool
is ready, then exits:

lib : `MetadataExtractor(country="france")` (imports + reference territory loaded)
web : `import web_app.app` (imports, reference territory, Flask app set up),
      which is what `python web_app/app.py` or a gunicorn worker does before
      serving its first request

The first run is reported as "cold", the median of the next <repeats> as "warm".
Set GEODATA_REPO to the repository root if this file has been moved.
"""
import json
import os
import statistics
import subprocess
import sys
import time

REPO = os.environ.get("GEODATA_REPO") or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
reps = int(sys.argv[1]) if len(sys.argv) > 1 else 5

PRELUDE = (f"import sys, io, contextlib; sys.path[:0] = [{REPO!r}, {os.path.join(REPO, 'web_app')!r}]\n"
           "with contextlib.redirect_stdout(io.StringIO()):\n")
CODE = {
    "lib": PRELUDE + "    from geodata_inspector import MetadataExtractor; MetadataExtractor(country='france')\n",
    "web": PRELUDE + "    import web_app.app\n",
}
env = {**os.environ, "SECRET_KEY": "benchmark"}


def launch(code):
    t0 = time.perf_counter()
    subprocess.run([sys.executable, "-c", code], check=True, env=env,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return time.perf_counter() - t0


out = {}
for mode, code in CODE.items():
    times = [launch(code) for _ in range(reps + 1)]
    out[mode] = {"cold_s": times[0], "warm_median_s": statistics.median(times[1:]),
                 "warm_min_s": min(times[1:]), "warm_max_s": max(times[1:]), "repeats": reps}
print(json.dumps(out))
