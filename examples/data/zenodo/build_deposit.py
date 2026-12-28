"""Assemble the files of the Zenodo deposit into examples/data/zenodo/upload/.

    python examples/data/zenodo/build_deposit.py
    python examples/data/zenodo/build_deposit.py --full path/to/export.csv

The full register export is not in git: by default it is read from
examples/data/annuaire_education_full.csv. Its SHA-256 must match the export
used in the evaluation, and the four samples are re-drawn from it and compared
with the committed files, so the deposit is consistent with the paper.

The upload folder is flat (Zenodo has no folders) and git-ignored. Nothing is
sent anywhere: see upload_to_zenodo.py for that step.
"""

import argparse
import hashlib
import json
import random
import shutil
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent
BENCH = DATA.parent / "benchmark"

FULL_SHA256 = "3850a6e802fd2722d4f4b630b9f785b74e20021fceec0b560af1675968113199"
SAMPLE_SIZES = (50, 500, 5000, 10000)
SEED = 42


def digest(path: Path, algo: str) -> str:
    h = hashlib.new(algo)
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def check_samples(full: Path) -> None:
    """Re-draw the samples as make_samples.py does and compare bytes."""
    lines = full.read_bytes().split(b"\r\n")
    header, rows = lines[0], [line for line in lines[1:] if line]
    for n in SAMPLE_SIZES:
        sample = random.Random(SEED).sample(rows, n)
        expected = b"\r\n".join([header] + sample) + b"\r\n"
        committed = (DATA / f"annuaire_education_{n}.csv").read_bytes()
        if expected != committed:
            sys.exit(f"annuaire_education_{n}.csv does not match a sample "
                     f"drawn from {full.name}")
    print(f"samples: all {len(SAMPLE_SIZES)} re-drawn from the export and identical")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--full", type=Path, default=DATA / "annuaire_education_full.csv",
                   help="full register export (default: %(default)s)")
    p.add_argument("--out", type=Path, default=HERE / "upload")
    p.add_argument("--no-benchmark", action="store_true",
                   help="leave out the benchmark table, figure and raw results")
    args = p.parse_args()

    if not args.full.exists():
        sys.exit(f"{args.full} not found. Download it with "
                 "examples/data/make_samples.py or pass --full.")
    sha = digest(args.full, "sha256")
    if sha != FULL_SHA256:
        sys.exit(f"{args.full} has SHA-256 {sha}, expected {FULL_SHA256}: "
                 "it is not the export used in the evaluation.")
    print(f"full export: SHA-256 matches ({args.full.stat().st_size / 1e6:.1f} MB)")
    check_samples(args.full)

    json.loads((HERE / "metadata.json").read_text(encoding="utf-8"))

    files = {
        "README.md": HERE / "DEPOSIT_README.md",
        "data_dictionary.csv": HERE / "data_dictionary.csv",
        "annuaire_education_full.csv": args.full,
        **{f"annuaire_education_{n}.csv": DATA / f"annuaire_education_{n}.csv"
           for n in SAMPLE_SIZES},
        "ecoles_effectifs_2009_2025.csv": DATA / "ecoles_effectifs_2009_2025.csv",
        "make_samples.py": DATA / "make_samples.py",
        "make_longitudinal.py": DATA / "make_longitudinal.py",
    }
    if not args.no_benchmark:
        files["benchmark_table_S1.csv"] = BENCH / "supplementary" / "table_S1_benchmark.csv"
        files["benchmark_figure_S1.pdf"] = BENCH / "supplementary" / "figure_S1_benchmark.pdf"

    if args.out.exists():
        shutil.rmtree(args.out)
    args.out.mkdir(parents=True)
    for name, src in files.items():
        shutil.copyfile(src, args.out / name)

    if not args.no_benchmark:
        # Fixed timestamps so the zip is identical from one build to the next.
        with zipfile.ZipFile(args.out / "benchmark_results.zip", "w",
                             zipfile.ZIP_DEFLATED) as z:
            for src in sorted((BENCH / "results").glob("*.json")):
                info = zipfile.ZipInfo(f"benchmark_results/{src.name}",
                                       date_time=(2026, 12, 23, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                z.writestr(info, src.read_bytes())

    names = sorted(p.name for p in args.out.iterdir())
    for algo in ("sha256", "md5"):
        lines = [f"{digest(args.out / n, algo)}  {n}\n" for n in names]
        (args.out / f"checksums_{algo}.txt").write_text("".join(lines))

    total = 0
    print(f"\n{args.out}:")
    for path in sorted(args.out.iterdir()):
        size = path.stat().st_size
        total += size
        print(f"  {path.name:34s} {size / 1e6:8.2f} MB")
    print(f"  {'total':34s} {total / 1e6:8.2f} MB")

    todo = [line for line in (HERE / "metadata.json").read_text().splitlines()
            if "TODO" in line]
    todo += [line for line in (HERE / "DEPOSIT_README.md").read_text().splitlines()
             if "TODO" in line]
    if todo:
        print(f"\n{len(todo)} TODO left in metadata.json / DEPOSIT_README.md "
              "(upload_to_zenodo.py refuses to run until they are filled):")
        for line in todo:
            print("  " + line.strip())


if __name__ == "__main__":
    main()
