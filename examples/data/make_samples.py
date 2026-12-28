"""
Build the school-register samples used by the benchmark.

Downloads the French national register of schools and education
establishments ("Annuaire de l'éducation", Licence Ouverte v2.0) and writes
random samples of 50, 500, 5,000 and 10,000 establishments, keeping the
original format (UTF-8 with BOM, ';' separator, CRLF line endings).

    python examples/data/make_samples.py                    # download, then sample
    python examples/data/make_samples.py --input full.csv   # sample an existing export

The register is updated daily, so a new download gives different rows. The
committed samples come from the export of 2026-12-23 (68,549 records).
"""
import argparse
import gzip
import os
import random
import urllib.request

URL = ("https://data.education.gouv.fr/api/explore/v2.1/catalog/datasets/"
       "fr-en-annuaire-education/exports/csv?delimiter=%3B")
SIZES = (50, 500, 5000, 10000)
SEED = 42
HERE = os.path.dirname(os.path.abspath(__file__))


def download(dest):
    req = urllib.request.Request(URL, headers={"Accept-Encoding": "gzip"})
    with urllib.request.urlopen(req, timeout=300) as r:
        data = r.read()
    if data[:2] == b"\x1f\x8b":  # the server sends gzip
        data = gzip.decompress(data)
    with open(dest, "wb") as f:
        f.write(data)
    return dest


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input", help="full register CSV (skips the download)")
    ap.add_argument("--outdir", default=HERE)
    args = ap.parse_args()

    src = args.input or download(os.path.join(args.outdir, "annuaire_education_full.csv"))
    with open(src, "rb") as f:
        lines = f.read().split(b"\r\n")
    header, body = lines[0], [l for l in lines[1:] if l]  # one record per line in this export
    print(f"{len(body):,} records in {src}")

    for n in SIZES:
        sample = random.Random(SEED).sample(body, n)
        out = os.path.join(args.outdir, f"annuaire_education_{n}.csv")
        with open(out, "wb") as f:
            f.write(b"\r\n".join([header] + sample) + b"\r\n")
        print(f"wrote {out}")


if __name__ == "__main__":
    main()
