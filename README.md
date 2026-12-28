# Geodata Inspector

A high-performance geodata inspection tool using DuckDB for fast processing and comprehensive spatial analysis. Supports tabular, vector, and raster geospatial files. Available as a web application and a Python library.

## Features

- **Multi-format Support**: CSV, TXT, Excel (.xlsx), GeoJSON, Shapefile, GeoPackage, ZIP (vector/tabular) — GeoTIFF, ERDAS Imagine, JPEG 2000, Arc ASCII Grid, SRTM HGT, NetCDF (raster)
- **Automatic Geometry Detection**: Points, LineStrings, Polygons, WKT, GeoJSON, native geometry columns, lat/lon pairs
- **Raster Inspection**: Per-band statistics (min/max/mean/std/fill), cell resolution, WGS84 extent, thumbnail preview, NetCDF subdataset handling
- **CRS Detection**: Automatically detects coordinate reference systems; area and density always computed in km² regardless of source CRS; manual CRS override available on the map
- **Multi-country Support**: Built-in reference files and geographic key patterns for France, UK, Germany, Italy, Spain, USA, and Europe (NUTS)
- **Spatial Metrics**: Area, density, coverage, complexity, duplicates, fill rate
- **Temporal Analysis**: Automatic detection of date columns with interactive occupancy curves and histograms; filter by date range, column selection, and granularity (year/month/day)
- **Bilingual Interface**: French/English with hover tooltips (ⓘ) explaining each metric
- **Batch Processing**: Process directories or ZIP archives via the web UI or library; both ZIP upload and folder picker supported; stop button to interrupt
- **Advanced Export**: GeoJSON, GeoPackage, Shapefile, GeoParquet, CSV+WKT (vector) — GeoTIFF, NetCDF, JPEG 2000, ERDAS Imagine, ASCII Grid (raster); with column selection, value filters, temporal filter, and spatial filter (buffer or drawn polygon)
- **Data Preview**: 10-row data preview, with optional spatial filter applied

Sample data (random extracts of the French school register) are in [examples/data](examples/data/), and a reproducible performance benchmark with results is in [examples/benchmark](examples/benchmark/).

## Installation

### Option 1 — Docker (recommended for deployment)

```bash
git clone https://github.com/CARPEM/geodata-inspector.git
cd geodata-inspector
docker compose up --build
```

The app is served by gunicorn on `0.0.0.0:5050` inside the container. The `HOST` and `PORT` environment variables change the bind address and port (with Compose, `PORT=8080 docker compose up` also changes the published port). The image installs the exact versions in `requirements.lock`, runs as a non-root user and works offline (the DuckDB spatial extension is preinstalled).

Set `SECRET_KEY` in production, for example in a `.env` file next to `docker-compose.yml`. When it is not set, the app generates a random key at each start and logs a warning.

### Option 2 — Conda

```bash
git clone https://github.com/CARPEM/geodata-inspector.git
# Create and populate the environment (Python 3.11, includes gunicorn)
conda env create -f environment.yml

# Activate it
conda activate geodata_env
```

To update an existing environment after changes to `environment.yml`:

```bash
conda env update -f environment.yml --prune
```

### Option 3 — pip only

```bash
pip install -r requirements.txt     # web app + library, version ranges
# or, for the exact versions used by the Docker image (Python 3.11, Linux):
pip install -r requirements.lock

# Library only (editable). Add extras as needed: [web] for the Flask app and
# gunicorn, [spatial] for Moran's I, [dev] for the test suite.
pip install -e ".[web]"
```

Dependencies are declared once in `pyproject.toml`; `requirements.txt` mirrors them and `tests/test_packaging.py` checks the two stay in sync. A regular (non-editable) `pip install .` ships only the `geodata_inspector` package: the web app and `reference_file/` are not included, so set `GEODATA_REFERENCE_DIR` to a copy of `reference_file/` (or pass `reference_file=`) to get coverage metrics.

Run the tests with `pytest` after `pip install -e ".[web,dev]"`.

### Offline use

Once installed, Geodata Inspector analyses files without internet access, **with one exception: the OpenStreetMap basemap**. Its map tiles are downloaded from `tile.openstreetmap.org` each time a map is displayed, and they are not included in the software.

| Feature | Offline |
|---|---|
| File analysis, metrics, temporal analysis, exports, batch processing | ✅ works |
| Interactive map: your data (points, lines, polygons, raster preview), zoom, pan | ✅ works |
| Drawing and buffer tools of the spatial filter | ✅ works |
| **OpenStreetMap basemap** (streets, place names, borders behind your data) | ❌ **not available** |

**What you see offline:** your data is drawn on a plain grey background, with the note *"Basemap unavailable (offline) — your data is still shown"* in the corner of the map. Without the basemap there are no streets, place names or borders, so placing the data geographically, or drawing a spatial filter around a specific place, is harder. Areas already viewed while online may still appear from the browser's cache. The map works normally again as soon as a connection is available.

**When online,** your browser requests the tiles directly from the OpenStreetMap servers. Your data is never sent, but the OpenStreetMap servers receive your IP address and the coordinates of the requested tiles, which reveal the area being viewed. OpenStreetMap's [tile usage policy](https://operations.osmfoundation.org/policies/tiles/) also rules out heavy use. For confidential data or an institutional deployment, use your own or your organisation's tile server: replace the tile URL in `addBasemap()` in `web_app/templates/index.html`.

Everything else is served locally:

- **Web UI**: the front-end libraries (Leaflet, Leaflet.draw, Turf, flatpickr) are served from `web_app/static/vendor/` (versions and licenses in `VERSIONS.txt`).
- **Analysis**: DuckDB loads its spatial extension from a local cache. The Docker image includes it. For conda and pip installs, DuckDB downloads it the first time the app runs, so run the app once while online, or preinstall it with `python -c "import duckdb; duckdb.connect().execute('INSTALL spatial')"`.

## Project Structure

```
geodata_inspector/
├── README.md                          # This file
├── README_LIBRARY.md                  # Complete library documentation
├── LIBRARY_SUMMARY.md                 # Library quick start guide
├── setup.py                           # Legacy shim; metadata lives in pyproject.toml
├── requirements.txt                   # Mirrors pyproject.toml dependencies
├── requirements.lock                  # Exact versions (used by the Docker image)
├── environment.yml                    # Conda environment
├── Dockerfile / docker-compose.yml
├── pyproject.toml
├── MANIFEST.in
├── LICENSE
├── examples/
│   ├── example_usage.py               # Usage examples
│   ├── data/                          # French school register samples (50 to 10,000 rows)
│   └── benchmark/                     # Performance benchmark scripts, results and report
├── geodata_inspector/                 # Core Python package
│   ├── __init__.py
│   ├── core.py                        # Core inspection logic (DuckDB-optimized)
│   ├── localisation.py                # LOCALISATIONS country registry
│   ├── metadata.py                    # MetadataExtractor library
│   ├── raster.py                      # Raster file inspection (rasterio-based)
│   └── spatial.py                     # Spatial analysis functions
├── tests/                             # pytest regression tests
├── docs/
│   └── ADAPTING.md                    # Guide: other territories, new countries, languages
├── reference_file/                    # Reference boundary files (one per country)
│   ├── fr_regions.geojson
│   ├── uk_regions.geojson
│   ├── germany_states.geojson
│   ├── italy_regions.geojson
│   ├── spain_regions.geojson
│   ├── usa_states.geojson
│   └── europe_geographic.geojson
└── web_app/                           # Flask web application
    ├── app.py
    ├── config.py                      # Configuration loader
    ├── config.yaml                    # User configuration (language, country, server)
    └── templates/
        └── index.html                 # Web UI template
```

## Configuration

All settings are stored in `web_app/config.yaml`:

```yaml
language: fr          # fr or en
localisation:
  country: france     # see supported countries below
  custom_reference_path: ''
  custom_metric_crs: 2154
server:
  host: localhost
  port: 5050
  debug: false
  max_upload_size_mb: null   # null = no limit; set an integer to cap uploads
```

The `HOST` and `PORT` environment variables override the `server.host` and `server.port` config values at runtime (useful for Docker deployments).

Keep machine-specific settings, such as a server's bind IP, out of the tracked file: put them in `web_app/config.local.yaml` (git-ignored), which is merged on top of `config.yaml`. Set `GEODATA_CONFIG` to load a config file from another path.

The language chosen in the UI is kept in memory and never written to `config.yaml` (which may be mounted read-only). When `GEODATA_PREVIEW_DIR` points to a persistent directory, as in Docker, the choice is also saved there and survives restarts.

### Supported Countries

The `country` key selects the reference file, metric CRS, geographic bounds, and geographic key patterns automatically.

| `country` | Reference file | Metric CRS | Geographic keys detected |
|---|---|---|---|
| `france` | `fr_regions.geojson` | EPSG:2154 (Lambert 93) | INSEE commune, postal, département, région, IRIS, EPCI |
| `uk` | `uk_regions.geojson` | EPSG:27700 (BNG) | Postcode, ONS area code, LSOA, MSOA, Local Authority |
| `germany` | `germany_states.geojson` | EPSG:25832 (UTM 32N) | PLZ, Gemeindeschlüssel, Kreisschlüssel, Bundesland, NUTS |
| `italy` | `italy_regions.geojson` | EPSG:25832 (UTM 32N) | CAP, ISTAT comune, provincia, regione, NUTS |
| `spain` | `spain_regions.geojson` | EPSG:2062 (Madrid 1870) | Código postal, INE municipio, provincia, comunidad, NUTS |
| `usa` | `usa_states.geojson` | EPSG:4326 (WGS84) | ZIP code, FIPS state/county, Census tract, state abbreviation |
| `europe` | `europe_geographic.geojson` | EPSG:3035 (ETRS89-LAEA) | NUTS 0–3, LAU code |
| `custom` | `custom_reference_path` | `custom_metric_crs` | None (fallback heuristics) |

### Custom Reference File

```yaml
localisation:
  country: custom
  custom_reference_path: /path/to/my_reference.geojson
  custom_metric_crs: 2154   # optional: defaults to the file's CRS if projected in metres
```

With `custom`, the bounds default to the reference file's extent. Any localisation can also be adapted in `config.yaml`: `wgs84_bounds` overrides the country's bounds and `extra_geo_keys` adds geographic key patterns.

To use another territory, adapt a country to local needs or add a new country, see [Local Adaptation](#local-adaptation) below.

## Local Adaptation

Everything territory-specific in Geodata Inspector comes from the selected **localisation**, made of four settings:

| Setting | Used for |
|---|---|
| **Reference layer**: polygons of the territory (regions, states…) | *Couverture territoriale (%)*, the share of the territory covered by the data's bounding envelope |
| **Metric CRS**: a projected CRS in metres | areas, densities and coverage; also preferred when the CRS of projected coordinates is ambiguous |
| **WGS84 bounds** `[min_lon, min_lat, max_lon, max_lat]` | points and features outside are left out of the spatial metrics |
| **Geographic key patterns** | detection of join keys such as postcodes or municipality codes (*Clés géographiques*) |

The web app and the Python library resolve them the same way, so a change applies to both. Restart the web app after a change: the start-up banner shows the active localisation.

### What to change

| I want to… | Change |
|---|---|
| use my own boundary file, no code change | `config.yaml`: `country: custom` and `custom_reference_path` |
| keep overseas or out-of-bounds points in the metrics | `config.yaml`: `wgs84_bounds` |
| detect a local identifier as a geographic key | `config.yaml`: `extra_geo_keys` |
| keep reference files outside the repository | environment variable `GEODATA_REFERENCE_DIR` |
| keep site-specific settings out of git | `web_app/config.local.yaml` (git-ignored), or `GEODATA_CONFIG` |
| ship a new country with the tool | a file in `reference_file/` + an entry in `LOCALISATIONS` (`geodata_inspector/localisation.py`) |
| add an interface language | `web_app/config.py` (3 places) + the language selector in `web_app/templates/index.html` |

### Configuration-only adaptation

```yaml
# web_app/config.yaml (or web_app/config.local.yaml)
localisation:
  country: custom
  custom_reference_path: /data/references/my_territory.gpkg   # any format GeoPandas reads, CRS declared
  custom_metric_crs: 2056          # optional: default is the file's CRS if projected in metres
  wgs84_bounds: [5.9, 45.8, 10.5, 47.8]   # optional: default is the file's extent
  extra_geo_keys:                  # optional: added to the country's own patterns
    - label: "Postal code"
      patterns: ["npa", "plz"]     # lowercase substrings of the column name
      value_format: "^\\d{4}$"     # regex that >= 50% of sampled values must match (null = no check)
```

`wgs84_bounds` and `extra_geo_keys` also work with a built-in country, for example `country: france` with `wgs84_bounds: [-180, -90, 180, 90]` to keep overseas schools. In Python, pass the same information as arguments: `MetadataExtractor(country="custom", reference_file="my_territory.gpkg")`. With Docker, mount the reference file and the config file into the container.

### Adding a country permanently

1. Add the reference file to `reference_file/`.
2. Add an entry to `LOCALISATIONS` in [`geodata_inspector/localisation.py`](geodata_inspector/localisation.py) with `reference_file`, `metric_crs`, `label`, `wgs84_bounds` and `geo_keys`.
3. Select it with `country: <key>` in `web_app/config.yaml`, or `MetadataExtractor(country="<key>")`.

No other code change is needed: the country's metric CRS joins CRS detection automatically, and areas are measured in it. Rebuild the Docker image to include the new reference file.

**[docs/ADAPTING.md](docs/ADAPTING.md)** is the full guide: a worked example (Switzerland), the format of every field, how geographic key patterns are matched, the effect of changing the bounds, and the steps to add an interface language.

## Usage

### 1. Web Application

```bash
python ./web_app/app.py

# or with the production server
gunicorn --bind localhost:5050 --workers 1 --timeout 300 web_app.app:app
```

Keep a single worker: batch and preview state is held in process memory.

Open the URL shown in the terminal (default: `http://localhost:5050`).

#### Single file inspection

Upload one file via drag-and-drop or the Browse button. Supported formats:

- **Tabular / Vector**: CSV, TXT, XLSX, GeoJSON, JSON, SHP (+ sidecars .shx/.dbf/.prj), GPKG, ZIP
- **Raster**: GeoTIFF (.tif/.tiff), ERDAS Imagine (.img), JPEG 2000 (.jp2), Arc ASCII Grid (.asc), SRTM HGT (.hgt), NetCDF (.nc)

After inspection, the UI shows:
- Metadata and quality metrics
- Interactive map preview (up to 1 000 records; raster files show the extent rectangle with a thumbnail overlay)
- Temporal analysis section when date columns are detected
- 10-row data preview button
- CRS override widget if the map positioning looks wrong

#### Batch processing

Two modes are available:
- **ZIP upload**: upload a ZIP archive containing multiple data files; the inspector processes each file and generates a summary CSV/Excel
- **Folder picker**: select a local folder directly from the browser (uses `webkitdirectory`); all supported files are detected and processed automatically

Both modes show a live progress bar and a **Stop** button to interrupt processing early. Results can be downloaded as CSV or Excel once complete.

#### Export

The **Export** button opens a modal with the following options:

| Option | Description |
|---|---|
| **Format** | Vector: GeoJSON, GeoPackage, Shapefile (.zip), GeoParquet, CSV+WKT — Raster: GeoTIFF, NetCDF, JPEG 2000, ERDAS Imagine, ASCII Grid |
| **Columns** | Select which columns to include (vector only) |
| **Bands** | Select which bands to include (raster only) |
| **Value filter** | Filter rows by column value with operators: `=`, `≠`, `<`, `≤`, `>`, `≥`, `contains` |
| **Temporal filter** | Restrict rows to a date range on a chosen date column |
| **Spatial filter** | Clip to a buffer zone (click on map + radius) or a hand-drawn polygon |

> Note: Shapefile export automatically sanitises column names to DBF limits (10 chars, ASCII) and includes a `_field_names.csv` mapping file.

#### Spatial filter (preview)

A **Spatial filter** panel is available on the map: draw a buffer zone or a polygon to preview which rows fall within it before exporting.

#### CRS override

If the map shows data in the wrong location, use the **Reprojection** widget below the map to enter the correct EPSG code. For raster files, a dedicated `/raster_remap` endpoint re-inspects with the overridden CRS. Exports and the filtered preview then use the corrected CRS, until another file is uploaded. The metrics in the report are not recomputed.

### 2. Python Library

```python
from geodata_inspector.metadata import MetadataExtractor

# Country and reference file resolved automatically from web_app/config.yaml
# (falls back to France when no config is found)
extractor = MetadataExtractor()

# Or override country at runtime, or give an explicit reference file / metric CRS
extractor = MetadataExtractor(country="uk")
extractor = MetadataExtractor(reference_file="my_regions.geojson", metric_crs=2154)

result = extractor.extract("data/your_file.csv")
if result.success:
    m = result.metadata
    print(f"Rows: {m['Nb lignes']}")
    print(f"CRS: {m['CRS']}")
    print(f"Area: {m['Emprise estimée (km2)']} km²")
    print(f"Density: {m['Densité (obj/km2)']} obj/km²")

# Batch processing
results = extractor.extract_batch(["file1.csv", "file2.geojson"])
extractor.to_csv(results, "metadata.csv")
extractor.to_excel(results, "metadata.xlsx")
```

See [README_LIBRARY.md](README_LIBRARY.md) for the full library API reference.

### 3. Direct Core API

```python
import geodata_inspector.core as inspector
from web_app.config import get_config, get_reference_info, get_geo_key_patterns, get_localisation_params
import geopandas as gpd
import os

cfg = get_config()
reference_dir = os.path.join(os.path.dirname(__file__), "reference_file")
ref_info = get_reference_info(cfg, reference_dir)
gdf_reference = gpd.read_file(ref_info["path"]).to_crs(epsg=ref_info["metric_crs"])

inspector.summary_rows.clear()
inspector.inspect_file(
    "path/to/your/file.csv",
    gdf_reference,
    geo_key_patterns=get_geo_key_patterns(cfg),
    wgs84_bounds=get_localisation_params(cfg)["wgs84_bounds"],
    metric_crs=get_localisation_params(cfg)["metric_crs"],
)

if inspector.summary_rows:
    summary = inspector.summary_rows[0]
    print(f"CRS: {summary['CRS']}")
    print(f"Rows: {summary['Nb lignes']}")
```

### 4. Raster inspection (direct API)

```python
from geodata_inspector.raster import inspect_raster
import geopandas as gpd

gdf_reference = gpd.read_file("reference_file/fr_regions.geojson").to_crs(epsg=2154)

result = inspect_raster(
    "path/to/your/file.tif",
    gdf_reference=gdf_reference,
    metric_crs=2154,
    wgs84_bounds=[-5.5, 41.0, 10.0, 51.5],
    inferred_label="inferred",
)

summary = result["summary"]
print(f"CRS: {summary['CRS']}")
print(f"Bands: {summary['Nb bandes']}")
print(f"Resolution: {summary['Résolution des cellules (m)']}")
print(f"Area: {summary['Emprise estimée (km2)']} km²")

# Per-band statistics
for band in summary["Bandes"]["data"]:
    print(f"  {band['Bande']}: fill={band['Remplissage (%)']}%, mean={band['Moyenne']}")
```

## Temporal Analysis

When date or timestamp columns are detected in a file, the web UI shows an interactive **Temporal analysis** section below the spatial metrics.

### Chart types

| Detected pattern | Chart |
|---|---|
| A pair of columns matching start/end keywords (e.g. `date_debut` / `date_fin`) | **Occupancy curve** — count of active intervals at each time point |
| Any other date column | **Distribution histogram** — row count per time period |

The granularity (year / month / day) is chosen automatically based on the data's time span, but can be overridden manually.

### Interactive filters

| Control | Effect |
|---|---|
| **Column checkboxes** | Show or hide individual date column charts |
| **From / To date inputs** | Restrict the displayed period |
| **Granularity buttons** | Force year / month / day aggregation (Auto = adaptive) |
| **Apply** | Re-compute charts with the current filter settings |
| **Reset** | Restore original charts and clear all filters |
| **Click a bar** | Instantly zoom into that year, month, or day |

Filters call the `/temporal_filter` endpoint, which re-aggregates the cached fine-grained data without re-reading the source file.

## Metrics Reference

### Vector / Tabular metrics

All spatial metrics are computed in km² regardless of source CRS.

| Metric | Description |
|--------|-------------|
| `Score de complétude global` | Mean fill rate (%) and std across all columns |
| `Clés géographiques` | Columns identified as geographic join keys — patterns are country-specific |
| `Géotransformation` | Geometry representation detected (native, x/y, geocoding, spatial join) |
| `Score de complétude géographique` | % of geometries present and topologically valid |
| `CRS` | Detected coordinate reference system |
| `Types de géométrie` | Point, LineString, Polygon, etc. |
| `Emprise estimée (km2)` | Bounding envelope area in km² |
| `Densité (obj/km2)` | Objects per km² within estimated extent |
| `Taux de remplissage géométrique (%)` | Ratio of geometry area to bounding box area |
| `Complexité moyenne des géométries` | Average vertex count per geometry |
| `Part des geometries dupliquees (%)` | % of geometries with identical coordinates |
| `Couverture territoriale (%)` | Share of the configured reference territory covered |
| `Granularité` | Inferred spatial granularity (country-specific codes or geometry type) |

### Raster metrics

| Metric | Description |
|--------|-------------|
| `CRS` | Detected coordinate reference system (may be inferred from bounds) |
| `Nb bandes` | Number of raster bands |
| `Nb colonnes (pixels)` / `Nb lignes (pixels)` | Pixel dimensions |
| `Bandes` | Per-band table: type, nodata value, min, max, mean, std, fill rate (%) |
| `Résolution des cellules (m)` | Pixel width × height in metres |
| `Étendue (WGS84)` | Four-corner coordinates (SW, NW, SE, NE) in WGS84 |
| `Emprise estimée (km2)` | Bounding-box area in km² (haversine approximation) |
| `Taux de remplissage (%)` | Mean fill rate across all bands (non-nodata pixels) |
| `Couverture territoriale (%)` | Share of the configured reference territory covered |
| `Variables NetCDF disponibles` | For NetCDF files: list of available data variables (skips coordinate axes) |

The web UI shows a hover tooltip (ⓘ) next to each spatial metric, available in FR and EN.

## Performance and Benchmarking

Geodata Inspector was benchmarked on random samples of the French national register of schools (50 to 10,000 establishments, plus the full register of 68,549), on a recent laptop processor and on simulated slower computers (Docker with CPU and memory limits).

**Time to profile one CSV file** (complete inspection, library call, median of 7 runs, seconds):

| Computer profile | 50 | 5,000 | 68,549 | Start-up (web app) |
|---|---:|---:|---:|---:|
| Test machine (Intel Core Ultra 9 185H, 22 threads) | 0.23 | 0.35 | 1.04 | 0.44 |
| 4 cores, 8 GB | 0.38 | 0.57 | 1.62 | 1.01 |
| 2 cores, 4 GB | 0.62 | 0.78 | 1.87 | 1.01 |
| 1 low-power core, 2 GB | 1.14 | 1.37 | 2.80 | 1.82 |
| ½ low-power core, 2 GB | 2.50 | 3.09 | 6.40 | 3.92 |

- About 0.2 s per file is a fixed cost, so a file 200 times larger (50 → 10,000 rows) takes less than twice as long.
- Uploading through the web app adds 1–12% to these times.
- Peak memory stays below 360 MB up to 10,000 rows and below 700 MB for the full register, on every profile and in both modes.
- Start-up is paid once, when the tool is launched; it is not included in the per-file times.

Full results, method and limitations are in the [Supplementary Note S1](examples/benchmark/supplementary/SUPPLEMENTARY.md), with every measurement in [Table S1](examples/benchmark/supplementary/table_S1_benchmark.csv).

### Running the benchmark

```bash
python examples/benchmark/run_benchmark.py --profile host   # this machine
examples/benchmark/run_docker_profiles.sh                   # simulated computers (needs Docker)
python examples/benchmark/summarize.py                      # Markdown tables from results/
python examples/benchmark/make_supplementary.py             # Table S1 and Figure S1
```

The samples are in [examples/data](examples/data/) (Licence Ouverte v2.0); `examples/data/make_samples.py` rebuilds them from a new export of the register, and the full register can be added with `--extra` (host) or as the first argument of `run_docker_profiles.sh`. The Docker profiles pin the benchmark to specific cores of the test machine: adapt the core numbers in `run_docker_profiles.sh` to your processor (`lscpu -e`). Results are written to `examples/benchmark/results/<profile>.json`; see [examples/benchmark/README.md](examples/benchmark/README.md) for the scripts.

For comparable numbers, run the benchmark on an otherwise idle machine: background load also slows the cores the benchmark runs on.

## Troubleshooting

### DuckDB Spatial Extension

```python
import duckdb
conn = duckdb.connect(':memory:')
conn.execute("INSTALL spatial; LOAD spatial;")
```

### Rasterio / PROJ conflict

If rasterio raises a PROJ database error alongside a PostgreSQL/PostGIS installation, the app automatically sets `PROJ_DATA` and `PROJ_LIB` to the conda environment's PROJ directory at startup.

### Reference File Not Found

If the reference file for the configured country is missing from `reference_file/`, coverage metrics are disabled but all other metrics still compute.

### Shapefile Upload

Select all components together (`.shp`, `.shx`, `.dbf`, `.prj`) in the upload panel.

### CRS Detection

The CRS declared in a vector file (Shapefile `.prj`, GeoPackage or GeoJSON metadata) is reported as is. It is inferred from the coordinates, as described below, for tabular files, for files that declare none, and for files that declare degrees but hold coordinates in metres.

Coordinates that all lie within ±180° / ±90° are read as WGS84 longitude/latitude (EPSG:4326), even when the data spans distant territories such as the French overseas departments. Projected coordinates are matched against known national CRSs; when several fit about equally well (Lambert 93 values also look like Web Mercator or UTM metres), the configured country's metric CRS is chosen, so French Lambert 93 data is detected as EPSG:2154. Use the **Reprojection** widget on the map to override the detected CRS manually.

Areas, densities and territorial coverage are computed in metres: data in degrees is reprojected to the reference layer's CRS (EPSG:2154 for France), or to an equal-area world projection (EPSG:6933) when there is no reference. Coverage is the share of the reference territory covered by the data's bounding envelope. Points outside the configured country's bounds are left out of the spatial metrics: with `country: france`, overseas points are excluded, while the French reference layer includes the overseas regions (21% of its area), so mainland-only data reaches at most about 79% coverage.

If the CRS cannot be determined, coordinates are assumed to be in the reference layer's CRS.

### Upload Size Limit

Set `max_upload_size_mb` in `web_app/config.yaml` to cap file upload size. Set to `null` (the default) for no limit.

## Contributing

To add support for a new country, see [Adding a country permanently](#adding-a-country-permanently) and [docs/ADAPTING.md](docs/ADAPTING.md). Run `pytest` before submitting a change.

## License

- DuckDB: MIT License
- GeoPandas: BSD License
- Flask: BSD License
- Rasterio: BSD License

## Credits

Developed for the GeoCancer project for efficient geodata quality assessment in cancer research data analysis.
