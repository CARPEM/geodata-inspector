#!/usr/bin/env bash
# Simulate less powerful computers by running the benchmark in the Docker image
# with Linux cgroup limits: fewer / slower CPU cores (--cpuset-cpus), a CPU-time
# quota (--cpus) and a memory cap (--memory).
#
#   examples/benchmark/run_docker_profiles.sh [extra.csv]
#   examples/benchmark/run_docker_profiles.sh --only-startup   # add start-up times to existing results
#
# The CPU numbers below match the test machine (Intel Core Ultra 9 185H):
#   0-11  performance cores (P, up to 5.1 GHz, 2 threads per core)
#   12-19 efficiency cores (E, up to 3.8 GHz)
#   20-21 low-power efficiency cores (LP-E, up to 2.5 GHz)
# Check yours with `lscpu -e=CPU,CORE,MAXMHZ` and adapt the profiles.
set -euo pipefail
cd "$(dirname "$0")/../.."
IMAGE=geodata-inspector:benchmark
docker build -q -t "$IMAGE" . >/dev/null

EXTRA_MOUNT=(); EXTRA_ARG=()
if [[ ${1:-} == --only-startup ]]; then
  EXTRA_ARG=(--only-startup)
elif [[ $# -ge 1 ]]; then
  EXTRA_MOUNT=(-v "$(realpath "$1"):/extra/$(basename "$1"):ro"); EXTRA_ARG=(--extra "/extra/$(basename "$1")")
fi

mkdir -p examples/benchmark/results
run() {  # name, description, docker limits...
  local name=$1 desc=$2; shift 2
  # The container writes its results to /tmp and prints them; progress goes to stderr.
  docker run --rm --network none "$@" \
    -e GEODATA_REPO=/app \
    -v "$PWD/examples/data:/examples/data:ro" \
    -v "$PWD/examples/benchmark:/examples/benchmark:ro" \
    "${EXTRA_MOUNT[@]}" "$IMAGE" \
    sh -c 'python /examples/benchmark/run_benchmark.py --out /tmp/results "$@" >&2 && cat /tmp/results/*.json' \
    sh --profile "$name" --description "$desc" "${EXTRA_ARG[@]}" \
    > "examples/benchmark/results/$name.json.tmp"
  mv "examples/benchmark/results/$name.json.tmp" "examples/benchmark/results/$name.json"
}

run docker-unlimited "Docker image, no limits (22 logical CPUs, 62 GB)"
run laptop-4e        "4 efficiency cores (3.8 GHz), 8 GB RAM"     --cpuset-cpus=12-15 --memory=8g
run lowend-2e        "2 efficiency cores (3.8 GHz), 4 GB RAM"     --cpuset-cpus=12,13 --memory=4g
run old-1lp          "1 low-power core (2.5 GHz), 2 GB RAM"       --cpuset-cpus=20    --memory=2g
run minimal-half-lp  "50% of 1 low-power core (2.5 GHz), 2 GB RAM" --cpuset-cpus=20   --cpus=0.5 --memory=2g
