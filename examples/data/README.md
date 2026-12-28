# Example data: French schools

Two kinds of open data on French schools, used by the examples and the
[benchmark](../benchmark/):

- **Register samples** (`annuaire_education_*.csv`): one row per
  establishment, a snapshot of the national register.
- **Longitudinal panel** (`ecoles_effectifs_2009_2025.csv`): pupil numbers per
  primary school and school year, 2009 to 2025.

## Register samples

Random samples of the French national register of schools and education
establishments.

| File | Establishments | Size |
|---|---:|---:|
| `annuaire_education_50.csv` | 50 | 30 KB |
| `annuaire_education_500.csv` | 500 | 295 KB |
| `annuaire_education_5000.csv` | 5,000 | 2.9 MB |
| `annuaire_education_10000.csv` | 10,000 | 5.9 MB |

### Source and license

- Dataset: *Annuaire de l'éducation*, published by the DNE, Ministère de
  l'Éducation nationale, on
  [data.education.gouv.fr](https://data.education.gouv.fr/explore/dataset/fr-en-annuaire-education/)
  (dataset id `fr-en-annuaire-education`).
- License: [Licence Ouverte v2.0 (Etalab)](https://www.etalab.gouv.fr/wp-content/uploads/2017/04/ETALAB-Licence-Ouverte-v2.0.pdf).
  Reuse is free provided the source and the date of the last update are cited.
- Export used: downloaded on 2026-12-23, last updated by the publisher on
  2026-12-23 06:01 UTC, 68,549 records, 71 columns
  (SHA-256 `3850a6e802fd2722d4f4b630b9f785b74e20021fceec0b560af1675968113199`).
  The full export (40 MB) is not stored in the repository.

The files are unmodified rows of that export: UTF-8 with BOM, `;` separator,
CRLF line endings. Rows were drawn at random with `random.Random(42).sample`.
The register mixes schools (`Ecole`, 70%), collèges, lycées and other
establishments; about 5% are in overseas territories, and about 0.6% have no
coordinates.

### Regenerating

```bash
python examples/data/make_samples.py                  # downloads the current register
python examples/data/make_samples.py --input full.csv # or samples an existing export
```

The register is updated daily, so a new download gives different rows. With
the export above, the script reproduces the committed files byte for byte.

The register has only one date per establishment that describes it
(`date_ouverture`, the opening date); `date_maj_ligne` is the export date. It
lists open establishments only, so it is not a time series.

## Longitudinal panel: pupil numbers per school, 2009–2025

`ecoles_effectifs_2009_2025.csv` (5,854 rows, 820 KB) follows the 361 primary
schools (`Ecole`) of `annuaire_education_500.csv` over 17 school years. 353 of
them appear in the source: 336 in all 17 years, 17 with shorter series. For
schools present throughout, the pupil count changes by −68% to +194% between
2009 and 2025 (median −6%).

| Column | Content |
|---|---|
| `date_rentree` | start of the school year as a date (`2015-09-01` for 2015–2016) |
| `rentree_scolaire` | school year, as published (`2015`) |
| `numero_ecole` | school ID (UAI), the same as `identifiant_de_l_etablissement` in the register |
| `denomination_principale`, `patronyme`, `secteur` | school type, name, public/private |
| `code_departement`, `code_commune_insee`, `commune` | location codes |
| `latitude`, `longitude` | WGS84 location, joined from the register sample (empty for 14 rows) |
| `nombre_total_classes`, `nombre_total_eleves` | classes and pupils that year |
| `nombre_eleves_preelementaire_hors_ulis`, `nombre_eleves_elementaire_hors_ulis` | pupils in nursery and elementary classes (empty in some early years) |

### Source and license

- Yearly numbers: *Effectifs d'élèves par école*, published by the DEPP,
  Ministère chargé de l'éducation nationale, on
  [data.education.gouv.fr](https://data.education.gouv.fr/explore/dataset/fr-en-ecoles-effectifs-nb_classes/)
  (dataset id `fr-en-ecoles-effectifs-nb_classes`), Licence Ouverte v2.0
  (Etalab). Downloaded on 2026-12-23; last updated by the publisher on
  2026-08-27 (school years 2009 to 2025).
- Coordinates: the register sample above (same source and license).
- Changes from the sources: rows restricted to the sample's schools, a subset
  of columns, counts written as integers, and the added `date_rentree`,
  `latitude` and `longitude` columns.

### What Geodata Inspector shows on it

- `date_rentree` is detected as a date column, with a histogram of records per
  school year.
- Each school's location repeats every year, so *Part des geometries
  dupliquees* is about 94%: a high duplicate share on point data is typical of
  a panel.
- The tool describes when records occur; it does not analyse how a value
  (here pupil numbers) changes over time.

### Regenerating

```bash
python examples/data/make_longitudinal.py
```

It downloads the current yearly numbers for the schools of
`annuaire_education_500.csv` and rebuilds the file. Later updates of the source
add school years.

## Archive on Zenodo

[`zenodo/`](zenodo/) holds what is needed to archive these files, the full
register export and the benchmark results on Zenodo: deposit metadata, a
README for the deposit, a data dictionary of every column, and scripts to
assemble and upload the files. See [zenodo/README.md](zenodo/README.md).
