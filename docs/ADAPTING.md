# Adapting Geodata Inspector to another territory

Geodata Inspector ships with settings for France, the United Kingdom, Germany,
Italy, Spain, the USA and Europe (NUTS). This guide explains what to change to:

1. [use your own reference layer without changing any code](#1-use-your-own-reference-layer-no-code-change),
2. [adjust an existing country to local needs](#2-local-adaptations-of-an-existing-country),
3. [add a new country permanently](#3-add-a-new-country-to-the-registry),
4. [add a user-interface language](#4-add-a-user-interface-language).

## What a localisation controls

The selected localisation sets four things. Every metric that depends on a
territory comes from them.

| Setting | Used for | Defined in |
|---|---|---|
| **Reference layer**: polygons of the territory (regions, states, …) | *Couverture territoriale (%)*: share of the territory covered by the data's bounding envelope | a file in `reference_file/` (or any path) |
| **Metric CRS**: EPSG code of a projected CRS in metres | areas, densities and coverage are measured in it; it is also preferred when guessing the CRS of projected coordinates | registry entry or `config.yaml` |
| **WGS84 bounds** `[min_lon, min_lat, max_lon, max_lat]` | points and features outside are left out of the spatial metrics | registry entry or `config.yaml` |
| **Geographic key patterns** | detection of join keys such as postcodes or municipality codes (*Clés géographiques*) | registry entry or `config.yaml` |

The registry of built-in countries is `LOCALISATIONS` in
[`geodata_inspector/localisation.py`](../geodata_inspector/localisation.py).
The web app and the Python library (`MetadataExtractor`) both resolve the
localisation with `resolve_localisation()` in the same file, so a change
applies to both.

Settings are read from `web_app/config.yaml`. Put machine-specific values in
`web_app/config.local.yaml` (git-ignored, merged on top), or point
`GEODATA_CONFIG` to another file. After any change, restart the web app: the
reference layer is loaded at start-up. The start-up banner shows the active
localisation (`Localisation : …`).

## 1. Use your own reference layer (no code change)

Set `country: custom` in `web_app/config.yaml`:

```yaml
localisation:
  country: custom
  custom_reference_path: /data/references/switzerland_cantons.gpkg
  custom_metric_crs: 2056        # optional
  # wgs84_bounds: [5.9, 45.8, 10.5, 47.8]   # optional
  # extra_geo_keys: [...]                     # optional, see section 2
```

| Key | Required | Default when omitted |
|---|---|---|
| `custom_reference_path` | yes | – (coverage is disabled if the file is missing) |
| `custom_metric_crs` | no | the reference file's CRS if it is projected in metres, otherwise EPSG:6933 (equal-area world projection) |
| `wgs84_bounds` | no | the extent of the reference file |
| `extra_geo_keys` | no | no geographic key patterns |

The reference file can be in any format GeoPandas reads (GeoJSON, GeoPackage,
Shapefile, …) and in any CRS, as long as the CRS is declared in the file.
Only the outline of the polygons matters: they are merged into one shape. To
keep inspections fast, simplify detailed boundaries (a few MB is plenty), for
example with `gdf.simplify(100)` in a metric CRS or with mapshaper.

**Python library**: pass the same information as arguments.

```python
from geodata_inspector import MetadataExtractor

extractor = MetadataExtractor(country="custom",
                              reference_file="/data/references/switzerland_cantons.gpkg",
                              metric_crs=2056)          # optional
```

**Docker**: mount the reference file and the config file into the container.

```yaml
# docker-compose.yml
    volumes:
      - ./web_app/config.yaml:/app/web_app/config.yaml:ro
      - /data/references:/data/references:ro
```

## 2. Local adaptations of an existing country

These keys go in the `localisation` section next to `country`. They apply to
built-in countries and to `custom`.

### Change the bounds (`wgs84_bounds`)

Each country's bounds decide which points count in the spatial metrics. The
French bounds cover mainland France and Corsica only, so overseas points are
left out. To include them, widen the bounds:

```yaml
localisation:
  country: france
  wgs84_bounds: [-180, -90, 180, 90]   # keep every point
```

Effects to expect: the bounding envelope then spans the globe, so area and
density describe a much larger box, and the coverage of the French reference
layer (which includes the overseas regions) approaches 100%. Choose bounds
that match the question you are asking of the data.

### Add geographic key patterns (`extra_geo_keys`)

Patterns are added to the country's own. Example for French school
identifiers (UAI):

```yaml
localisation:
  country: france
  extra_geo_keys:
    - label: "Code UAI (établissement)"
      patterns: ["uai", "numero_ecole", "identifiant_de_l_etablissement"]
      value_format: "^\\d{7}[A-Z]$"
```

How a column is recognised:

- `patterns`: lowercase substrings searched in the lowercase column name. Short
  patterns match many names (`"dep"` also matches `code_departement`), so
  prefer specific ones.
- `value_format`: a regular expression (Python `re.match`) checked on up to
  100 non-empty values of the column. At least 50% must match. Use `null` to
  skip the check. In YAML, double the backslashes inside quotes (`"^\\d{5}$"`).
- `label`: the name shown in the results.

### Use another reference layer for the same country

To measure coverage against départements instead of regions, for example, keep
the country (so its bounds and key patterns still apply) and replace the file:
either point `GEODATA_REFERENCE_DIR` to a folder containing your own file with
the registry's file name (`fr_regions.geojson` for France), or edit the
`reference_file` of the registry entry (section 3).

## 3. Add a new country to the registry

Use this to ship a new country with the tool, selectable by name.

1. **Add the reference file** to `reference_file/` (for example
   `switzerland_cantons.geojson`). Same requirements as in section 1.

2. **Add an entry to `LOCALISATIONS`** in
   [`geodata_inspector/localisation.py`](../geodata_inspector/localisation.py):

   ```python
   "switzerland": {
       "reference_file": "switzerland_cantons.geojson",   # file name in reference_file/
       "metric_crs": 2056,                                 # CH1903+ / LV95
       "label": "Switzerland (LV95)",                      # shown in the UI and logs
       "wgs84_bounds": [5.9, 45.8, 10.5, 47.8],            # [min_lon, min_lat, max_lon, max_lat]
       "geo_keys": [
           {"label": "Postal code (NPA)", "patterns": ["npa", "plz", "postal"], "value_format": r"^\d{4}$"},
           {"label": "BFS municipality number", "patterns": ["bfs", "gemeinde_nr", "ofs"], "value_format": r"^\d{1,4}$"},
       ],
   },
   ```

   - `metric_crs` must be a projected CRS in metres that covers the territory.
     It is used for areas, and it is preferred when projected coordinates are
     ambiguous (Swiss LV95 values also look like Web Mercator metres).
   - The key, here `switzerland`, is what users write in `config.yaml`.

3. **Select it** in `web_app/config.yaml`: `country: switzerland`, or in Python
   `MetadataExtractor(country="switzerland")`.

4. **Check it**: start the app, confirm the banner shows the new label, then
   inspect a file with coordinates from that country and check *CRS*,
   *Couverture territoriale (%)* and *Clés géographiques*. Run `pytest` to make
   sure nothing else broke; `tests/test_localisation.py` shows how to test a
   localisation.

5. **Document it**: add a row to the *Supported Countries* tables in
   `README.md` and `README_LIBRARY.md`.

What you do **not** need to change:

- CRS detection: the country's `metric_crs` is added to the detection
  candidates automatically, with its area of use taken from the PROJ database.
  Edit `_CANDIDATE_CRS` in `geodata_inspector/core.py` only if files from this
  country should also be recognised when *another* country is selected.
- Area calculations: any projected CRS in metres is recognised through PROJ.
- Docker: `reference_file/` is copied into the image; rebuild it
  (`docker compose up --build`).

## 4. Add a user-interface language

The interface is available in French and English. To add a language, for
example German (`de`):

1. `web_app/config.py`: add `"de"` to `SUPPORTED_LANGUAGES`.
2. `web_app/config.py`, `get_ui_labels()`: add a `"de"` dictionary with the
   same keys as `"en"` (interface texts and the `glossary`).
3. `web_app/config.py`, `get_result_key_translations()`: add a `"de"`
   dictionary translating the result names.
4. `web_app/templates/index.html`: add `<option value="de">DE</option>` to the
   language selector.

A partial translation still works: missing interface texts are shown in
English, and untranslated result names in French. Internally, and in the Python library, result names
stay in French (`Nb lignes`, `Couverture territoriale (%)`, …), whatever the
interface language.

## Quick reference

| I want to… | Change |
|---|---|
| use my own boundary file | `config.yaml`: `country: custom`, `custom_reference_path` |
| keep overseas / out-of-bounds points | `config.yaml`: `wgs84_bounds` |
| detect a local identifier as a geographic key | `config.yaml`: `extra_geo_keys` |
| keep reference files outside the repository | environment: `GEODATA_REFERENCE_DIR` |
| keep my settings out of git | `web_app/config.local.yaml`, or `GEODATA_CONFIG` |
| ship a new country with the tool | `reference_file/` + `LOCALISATIONS` in `geodata_inspector/localisation.py` |
| add an interface language | `web_app/config.py` (3 places) + `index.html` |
