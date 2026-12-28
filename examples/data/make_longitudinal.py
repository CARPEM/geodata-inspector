"""
Build the longitudinal example: pupil numbers per primary school and school
year (2009 to 2025), with each school's location.

Source of the yearly numbers: "Effectifs d'élèves par école" (DEPP, Ministère
chargé de l'éducation nationale, Licence Ouverte v2.0), dataset
fr-en-ecoles-effectifs-nb_classes on data.education.gouv.fr. It has no
coordinates, so latitude/longitude are joined from the register sample
annuaire_education_500.csv through the school ID (UAI = numero_ecole).

    python examples/data/make_longitudinal.py

Output: ecoles_effectifs_2009_2025.csv (one row per school and school year).
"""
import csv
import gzip
import io
import os
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
REGISTER = os.path.join(HERE, "annuaire_education_500.csv")
OUT = os.path.join(HERE, "ecoles_effectifs_2009_2025.csv")
API = "https://data.education.gouv.fr/api/explore/v2.1/catalog/datasets/fr-en-ecoles-effectifs-nb_classes/exports/csv?"

COLUMNS = [
    "date_rentree", "rentree_scolaire", "numero_ecole", "denomination_principale", "patronyme",
    "secteur", "code_departement", "code_commune_insee", "commune", "latitude", "longitude",
    "nombre_total_classes", "nombre_total_eleves",
    "nombre_eleves_preelementaire_hors_ulis", "nombre_eleves_elementaire_hors_ulis",
]
COUNTS = COLUMNS[11:]


def main():
    with open(REGISTER, encoding="utf-8-sig", newline="") as f:
        schools = {r["identifiant_de_l_etablissement"]: r for r in csv.DictReader(f, delimiter=";")
                   if r["type_etablissement"] == "Ecole"}
    where = "numero_ecole IN (" + ",".join(f'"{uai}"' for uai in sorted(schools)) + ")"
    req = urllib.request.Request(API + urllib.parse.urlencode({"where": where, "delimiter": ";"}),
                                 headers={"Accept-Encoding": "gzip"})
    with urllib.request.urlopen(req, timeout=300) as r:
        data = r.read()
    if data[:2] == b"\x1f\x8b":
        data = gzip.decompress(data)
    records = list(csv.DictReader(io.StringIO(data.decode("utf-8-sig")), delimiter=";"))

    out_rows = []
    for rec in records:
        school = schools[rec["numero_ecole"]]
        year = int(rec["rentree_scolaire"][:4])
        row = {c: rec.get(c, "") for c in COLUMNS}
        row["rentree_scolaire"] = year
        row["date_rentree"] = f"{year}-09-01"  # school years start in September
        row["latitude"], row["longitude"] = school["latitude"], school["longitude"]
        for c in COUNTS:  # the API returns counts as floats ("147.0")
            row[c] = int(float(row[c])) if row[c] not in ("", None) else ""
        out_rows.append(row)
    out_rows.sort(key=lambda r: (r["numero_ecole"], r["rentree_scolaire"]))

    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, delimiter=";")
        w.writeheader()
        w.writerows(out_rows)
    years = sorted({r["rentree_scolaire"] for r in out_rows})
    print(f"wrote {OUT}: {len(out_rows)} rows, {len({r['numero_ecole'] for r in out_rows})} schools, "
          f"school years {years[0]}-{years[-1]}")


if __name__ == "__main__":
    main()
