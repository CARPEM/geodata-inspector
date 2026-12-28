# Benchmark

Times Geodata Inspector on samples of the French school register
([examples/data](../data/)) on the test machine and on simulated slower
computers. Results and the supplementary material for the paper are included.

| File | Purpose |
|---|---|
| `bench.py` | times one file (library call or web upload) and prints one JSON line |
| `bench_startup.py` | times how long the library and the web app take to start |
| `run_benchmark.py` | runs `bench.py` on every sample and saves `results/<profile>.json` with machine details |
| `run_docker_profiles.sh` | runs the benchmark in the Docker image under CPU and memory limits (simulated computers) |
| `summarize.py` | prints Markdown tables from `results/` |
| `make_supplementary.py` | builds `supplementary/table_S1_benchmark.csv` and `figure_S1_benchmark.svg` |
| `results/` | raw results of the run used in the paper (2026-12-23) |
| `supplementary/` | Supplementary Note S1 (`SUPPLEMENTARY.md`), Table S1 (CSV) and Figure S1 (SVG, PNG, PDF) |

```bash
python examples/benchmark/run_benchmark.py --profile host
examples/benchmark/run_docker_profiles.sh            # needs Docker; adapt core numbers to your CPU
python examples/benchmark/make_supplementary.py
```

The full register (68,549 rows) is not stored in the repository; pass it with
`--extra` (host) or as the first argument of `run_docker_profiles.sh`. See
`supplementary/SUPPLEMENTARY.md` for the method and its limitations.
