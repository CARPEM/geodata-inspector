# Evaluation datasets for Geodata Inspector

French school register samples and a school-level pupil panel (2009–2025),
used to evaluate [Geodata Inspector](https://github.com/josephinebocquet/geodata-inspector).

Version 1.0.0. Data downloaded on 2026-12-23.

## Citation

If you use these files, cite this deposit (DOI on its Zenodo page) and the
original publishers:

> Ministère de l'Éducation nationale (DNE). *Annuaire de l'éducation*.
> data.education.gouv.fr, dataset `fr-en-annuaire-education`, export of
> 2026-12-23. Licence Ouverte v2.0.
>
> Ministère chargé de l'éducation nationale (DEPP). *Effectifs d'élèves par
> école*. data.education.gouv.fr, dataset `fr-en-ecoles-effectifs-nb_classes`,
> last updated 2026-08-27. Licence Ouverte v2.0.

## Files

| File | Rows | Content |
|---|---:|---|
| `annuaire_education_full.csv` | 68,549 | Full export of the national register of schools and education establishments |
| `annuaire_education_10000.csv` | 10,000 | Random sample of the register |
| `annuaire_education_5000.csv` | 5,000 | Random sample of the register |
| `annuaire_education_500.csv` | 500 | Random sample of the register |
| `annuaire_education_50.csv` | 50 | Random sample of the register |
| `ecoles_effectifs_2009_2025.csv` | 5,854 | Pupils and classes per primary school and school year, 2009–2025 |
| `data_dictionary.csv` | 86 | One row per column of the files above |
| `make_samples.py` | | Script that draws the register samples |
| `make_longitudinal.py` | | Script that builds the panel |
| `benchmark_table_S1.csv` | | Benchmark summary (Supplementary Table S1 of the paper) |
| `benchmark_figure_S1.pdf` | | Benchmark figure (Supplementary Figure S1) |
| `benchmark_results.zip` | | Raw benchmark results, one JSON file per machine profile |
| `checksums_sha256.txt`, `checksums_md5.txt` | | Checksums of every file |

Rows are data rows; each CSV also has a header row.

## Format

All data files are CSV, UTF-8, separated by `;`. Column names and values are
in French, as published. The register files are unmodified rows of the
export: UTF-8 with BOM, CRLF line endings, 71 columns. Coordinates are WGS84
(`latitude`, `longitude`); the register also gives projected coordinates
(`coordx_origine`, `coordy_origine`) in the local system named in `epsg_origine`.
See `data_dictionary.csv` for every column.

## Register: full export and samples

- Source: *Annuaire de l'éducation*, DNE, Ministère de l'Éducation nationale,
  <https://data.education.gouv.fr/explore/dataset/fr-en-annuaire-education/>.
- Export: downloaded on 2026-12-23, last updated by the publisher on
  2026-12-23 06:01 UTC. SHA-256 of `annuaire_education_full.csv`:
  `3850a6e802fd2722d4f4b630b9f785b74e20021fceec0b560af1675968113199`.
- Samples: rows drawn without replacement with Python's
  `random.Random(42).sample` over the data rows of the export, kept in their
  original form. `python make_samples.py --input annuaire_education_full.csv`
  reproduces the four sample files byte for byte.
- Content: schools (`Ecole`, 70%), collèges, lycées and other establishments,
  public and private, in metropolitan France and overseas (about 5%). About
  0.6% of rows have no coordinates.
- Limitations: the register is updated daily and lists open establishments
  only. It is a snapshot, not a history: `date_ouverture` is the opening date
  and `date_maj_ligne` the export date.

## Longitudinal panel

- Content: the 361 primary schools of `annuaire_education_500.csv` followed
  over 17 school years (2009 to 2025). 353 appear in the source: 336 in all 17
  years, 17 with shorter series.
- Source of the yearly numbers: *Effectifs d'élèves par école*, DEPP,
  <https://data.education.gouv.fr/explore/dataset/fr-en-ecoles-effectifs-nb_classes/>,
  downloaded on 2026-12-23, last updated by the publisher on 2026-08-27.
- Processing (`make_longitudinal.py`): rows restricted to the sample's schools,
  a subset of columns kept, counts written as integers, and three columns
  added: `date_rentree` (start of the school year as a date, `2015-09-01` for
  2015–2016), and `latitude`/`longitude` joined from the register sample on the
  school ID (empty for 14 rows).
- Limitations: nursery and elementary counts are empty in some early years.
  The script downloads the current source, so a later run may add school years.

## Benchmark results

Time and peak memory to load and profile each register file with Geodata
Inspector, as a Python library and through the web application, on one
laptop (Intel Core Ultra 9 185H, 22 logical CPUs) and on five Docker profiles
that limit CPUs and memory to simulate slower computers (down to half of one
low-power core and 2 GB). Each value is the median of 7 warm runs; start-up
times are given separately. The code that produced them is in the
`examples/benchmark` folder of the software repository.

## License

The source datasets are published under the Licence Ouverte / Open Licence
v2.0 (Etalab), <https://www.etalab.gouv.fr/licence-ouverte-open-licence/>.
This deposit is distributed under the same licence. Reuse, including
commercial reuse, is free provided you cite the source and the date of its
last update, as in *Citation* above.

The two scripts are part of the Geodata Inspector software and are distributed under its MIT licence.

## Contact

TODO: name and e-mail of the corresponding author.
