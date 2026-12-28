# Supplementary Note S1 — Performance of Geodata Inspector on the French school register

## Summary

Profiling a CSV file of French schools took **0.23 s for 50 establishments and
0.35 s for 5,000** on a recent laptop processor, and **1.04 s for the full
register of 68,549 establishments**. On simulated low-end computers, the same
files took up to 10.8 times longer: **3.1 s for 5,000 establishments** on half
of one low-power core. Most of the time on small files is a fixed cost of about
0.2 s per file, so the time grows much more slowly than the number of rows.
Peak memory stayed **below 360 MB up to 10,000 establishments** and below
700 MB for the full register. Starting the tool, a one-time cost when it is
launched, took **0.4 s on the test machine and 3.9 s on half of one low-power
core** for the web application.

## Data

Random samples of 50, 500, 5,000 and 10,000 establishments (seed 42) from the
French national register of schools and education establishments (*Annuaire de
l'éducation*, Ministère de l'Éducation nationale, Licence Ouverte v2.0),
exported on 2026-12-23 (68,549 records, 71 columns, 40 MB), plus the full
export. The files are unmodified rows of the export: `;`-separated UTF-8 text
with latitude/longitude in WGS84. About 5% of establishments are overseas and
0.6% have no coordinates. The samples are distributed with the software
(`examples/data/`); the full export can be downloaded with
`examples/data/make_samples.py`, but the register changes daily.

## Method

- **What is timed.** The complete inspection of one file with the France
  localisation: reading, column profiling, completeness, date and geographic
  key detection, CRS detection, geometry construction and spatial metrics
  (extent, density, coverage of the French territory, duplicates). The
  reference territory is loaded once beforehand, as the web application does
  at start-up. A second mode times the same file uploaded through the web
  application (Flask test client, no network), which also prepares the map
  preview.
- **Repetitions.** Each file and mode ran in a fresh process: one first
  ("cold") run, then 7 runs whose median is reported. The cold run was at most
  0.04 s slower than the median on the test machine.
- **Start-up time.** Measured separately: the time from launching a new Python
  process until the tool is ready to inspect a file. For the web application,
  this covers loading the libraries, loading and reprojecting the reference
  territory and setting up the application (what happens before the first
  request is served); for the library, creating
  `MetadataExtractor(country="france")`. One first run, then the median of 5.
- **Test machine.** Intel Core Ultra 9 185H (6 performance, 8 efficiency and
  2 low-power efficiency cores; 22 threads), 62 GB RAM, NVMe SSD, Ubuntu 22.04
  (Linux 6.8). Software: DuckDB 2.0.1, GeoPandas 1.2.1, pandas 3.1.2,
  Shapely 2.2.0, pyproj 3.7.2, NumPy 2.4.6; Python 3.12.9 on the host and
  3.11.18 in the Docker image (pinned versions in `requirements.lock`).
- **Simulated computers.** The Docker image of the software was run with
  Linux control-group limits, restricting it to specific cores of the test
  machine and capping its memory (Table S2). DuckDB's thread count was set to
  the number of usable cores, as it would be on a machine with that many cores.

**Table S2. Computer profiles.**

| Profile | Cores available | Memory limit |
|---|---|---|
| Test machine | 22 threads (6 P + 8 E + 2 LP-E cores), up to 5.1 GHz | none (62 GB) |
| 4 cores | 4 efficiency cores, up to 3.8 GHz | 8 GB |
| 2 cores | 2 efficiency cores, up to 3.8 GHz | 4 GB |
| 1 low-power core | 1 low-power efficiency core, up to 2.5 GHz | 2 GB |
| ½ low-power core | 50% CPU-time quota on 1 low-power core | 2 GB |

## Results

**Table S3. Time to profile one file (seconds; median of 7 runs, library call).**

| Profile | 50 | 500 | 5,000 | 10,000 | 68,549 |
|---|---:|---:|---:|---:|---:|
| Test machine | 0.23 | 0.27 | 0.35 | 0.41 | 1.04 |
| 4 cores, 8 GB | 0.38 | 0.45 | 0.57 | 0.66 | 1.62 |
| 2 cores, 4 GB | 0.62 | 0.66 | 0.78 | 0.88 | 1.87 |
| 1 low-power core, 2 GB | 1.14 | 1.21 | 1.37 | 1.51 | 2.80 |
| ½ low-power core, 2 GB | 2.50 | 2.71 | 3.09 | 3.37 | 6.40 |

Uploading through the web application added 1–12% to these times (for example
0.37 s instead of 0.35 s for 5,000 establishments on the test machine, and
3.28 s instead of 3.09 s on half a low-power core). Running inside the Docker
image without limits gave the same times as the host (within 0.02 s).

Reading the CSV file accounted for 0.12 s of the 0.35 s needed for 5,000
establishments on the test machine (0.49 s of 1.04 s for the full register);
the rest is profiling and spatial analysis.

![Figure S1](figure_S1_benchmark.png)

**Figure S1. Time to profile a CSV file of French schools, by computer
profile.** Median of 7 runs of the complete inspection (library call) for
files of 50 to 68,549 establishments (log scale). Profiles from the test
machine (lightest line) to half of one low-power core (darkest line). The
Docker image without limits, not shown, overlaps the test machine.

Key observations:

- **Fixed cost per file.** About 0.2 s on the test machine is spent regardless
  of size (opening the database engine and running each profiling step), so a
  file 200 times larger (50 → 10,000 establishments) takes less than twice as
  long.
- **Slower computers.** Relative to the test machine, the simulated profiles
  were 1.6 times (4 cores), 1.8–2.7 times (2 cores), 2.7–4.9 times (1 low-power
  core) and 6.1–10.8 times (½ low-power core) slower; the gap is largest for
  small files, where the fixed cost dominates.
- **Memory.** Peak memory of the process, including about 170 MB taken by the
  libraries before any file is read, was 254–316 MB up to 10,000
  establishments and 454–621 MB for the full register (library call; at most
  354 MB and 676 MB through the web application), well within the 2 GB limit
  of the smallest profile.
- **Reproducibility.** Between two complete runs of the benchmark, medians
  differed by 1% (median over all measurements; at most 11%, on the throttled
  half-core profile). Within a run, the 7 repetitions spread by 6% around the
  median (median over all measurements).

### Start-up time

**Table S4. Time to start the tool (seconds; median of 5 launches).**

| Profile | Library | Web application |
|---|---:|---:|
| Test machine | 0.37 | 0.44 |
| Docker image, no limits | 0.58 | 0.69 |
| 4 cores, 8 GB | 0.83 | 1.01 |
| 2 cores, 4 GB | 0.82 | 1.01 |
| 1 low-power core, 2 GB | 1.52 | 1.82 |
| ½ low-power core, 2 GB | 3.20 | 3.92 |

Start-up is paid once per session, before the first file; it is not included
in the times of Table S3. On half of one low-power core, a user therefore
waits about 4 s for the application to start, then 2.5–6.4 s per file. The
simulated profiles run in the Docker image, which starts 0.2 s more slowly than
the host installation even without limits, so they compare best with the
"Docker image, no limits" row.
Start-up depends little on the number of cores (4 and 2 cores give the same
time): it is mostly single-threaded loading of Python libraries. The 5
launches of each profile varied by at most 8% (0.03 s).

## Limitations

The simulated profiles reduce the number and speed of cores and the memory
available, but they share the test machine's cache, memory bandwidth and SSD.
They approximate a slower computer rather than reproduce a specific one. The
half-core profile uses a CPU-time quota, which pauses the process
periodically rather than running it on a slower processor. Only CSV point data
was measured; other formats (Excel, GeoPackage, Shapefile) and polygon data
were not. Start-up times were measured with the software's files already in
the operating system's file cache, as after a previous launch; the first
launch after a reboot is slower, by an amount that depends on the disk. The
time Docker takes to create a container is not included.

## Reproducing

From the software repository:

```bash
python examples/benchmark/run_benchmark.py --profile host     # test machine
examples/benchmark/run_docker_profiles.sh                       # simulated computers
python examples/benchmark/make_supplementary.py                 # Table S1, Figure S1
```

Both runners also measure start-up time (`bench_startup.py`); add
`--only-startup` to measure it alone and add it to existing results.
`run_docker_profiles.sh` lists the core numbers used for each profile; adapt
them to the processor at hand (`lscpu -e`). Table S1
(`table_S1_benchmark.csv`) contains every measurement: cold and median times,
minimum and maximum of the 7 runs, time of the CSV read and geometry steps, and
peak memory, for each profile, file and mode, followed by the start-up times
(rows "start-up (library)" and "start-up (web app)").
