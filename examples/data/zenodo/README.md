# Zenodo deposit of the evaluation datasets

Everything needed to archive the evaluation data on [Zenodo](https://zenodo.org)
and cite it with a DOI.

| File | Role |
|---|---|
| `metadata.json` | Deposit metadata (title, authors, description, license, keywords, related links), in the format of the Zenodo deposit API |
| `DEPOSIT_README.md` | README of the deposit: files, provenance, processing, license, citation. Uploaded as `README.md` |
| `data_dictionary.csv` | One row per column of every data file (71 register columns, 15 panel columns) |
| `build_deposit.py` | Checks the data and assembles the files to upload in `upload/` |
| `upload_to_zenodo.py` | Creates a Zenodo draft with those files and the metadata. Never publishes |

## What the deposit contains

The full register export (68,549 establishments, 40.5 MB, not in git), the four
samples, the 2009–2025 pupil panel, the data dictionary, the two scripts that
made the samples and the panel, and the benchmark results (Table S1, Figure S1,
raw JSON in a zip). About 51 MB in 15 files. Use `--no-benchmark` to leave the
benchmark out.

The full export matters: the register changes daily, so the samples can only
be checked and regenerated from that exact export.

## Steps

1. **Fill in the TODOs.** In `metadata.json`: the authors (`"Family, Given"`,
   affiliation, ORCID; add one object per author, in author order) and the DOI
   of the paper, or delete that entry if there is none yet. In
   `DEPOSIT_README.md`: the contact. `build_deposit.py` lists what is left.
2. **Check the license id.** `metadata.json` uses `etalab-2.0`, the SPDX id
   of the Licence Ouverte v2.0. Search for "Etalab" in the license field of
   the Zenodo upload form to confirm it is offered. If it is not, choose
   `cc-by-4.0`, which Etalab declares compatible, and keep the sentence on the
   Licence Ouverte in the description.
3. **Build the folder.**

   ```bash
   python examples/data/zenodo/build_deposit.py
   ```

   It stops if the full export is missing or is not the evaluated one
   (SHA-256), or if a sample does not match the export. It writes `upload/`
   (git-ignored) with checksums.
4. **Try it on the sandbox.** Create an account and a token on
   <https://sandbox.zenodo.org> (Applications > Personal access tokens,
   scopes `deposit:write` and `deposit:actions`), then

   ```bash
   export ZENODO_TOKEN=<sandbox token>
   python examples/data/zenodo/upload_to_zenodo.py --sandbox
   ```

   Open the printed address and check the page.
5. **Upload for real.** Same with a token from <https://zenodo.org> and without
   `--sandbox`. The script stops at a draft; review it and press *Publish*
   yourself. Publishing is final: files cannot be changed afterwards, only
   replaced by a new version.

   Without the script: create a new upload on zenodo.org, drag in the files of
   `upload/` and copy the fields of `metadata.json` into the form.
6. **Cite the DOI** in the paper's data availability statement, in
   `examples/data/README.md`, in the main `README.md` and in
   `examples/benchmark/supplementary/SUPPLEMENTARY.md`.

## Updating the deposit

To change files after publishing, create a *New version* of the record on
Zenodo, raise `version` in `metadata.json`, rebuild and upload. Each version
gets its own DOI; the "concept" DOI always points to the latest.
