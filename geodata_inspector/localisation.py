"""
localisation.py — Country registry shared by the library and the web app
=========================================================================
Each entry: reference filename, metric CRS EPSG code, display name,
WGS84 bounds and geographic key patterns.
"""

import os

# ---------------------------------------------------------------------------
# Localisation registry
# Each entry: reference filename, metric CRS EPSG code, display name
# ---------------------------------------------------------------------------

LOCALISATIONS = {
    "france": {
        "reference_file": "fr_regions.geojson",
        "metric_crs": 2154,
        "label": "France (Lambert 93)",
        "wgs84_bounds": [-5.5, 41.0, 10.0, 51.5],
        "geo_keys": [
            {"label": "Code INSEE commune",   "patterns": ["code_insee", "insee_com", "codgeo",'insee','commune'],  "value_format": r"^\d{5}$"},
            {"label": "Code postal",          "patterns": ["code_postal", "codepostal", "cp", "postal"], "value_format": r"^\d{5}$"},
            {"label": "Code département",     "patterns": ["code_dep", "num_dep", "departement", "département","dep"], "value_format": r"^(\d{2,3}|2[AB])$"},
            {"label": "Code région",          "patterns": ["code_reg", "num_reg", "region",'reg'],       "value_format": r"^\d{2}$"},
            {"label": "Code IRIS",            "patterns": ["code_iris", "iris"],                         "value_format": r"^\d{9}$"},
            {"label": "Code EPCI",            "patterns": ["code_epci", "epci", "siren_epci"],           "value_format": r"^\d{9}$"},
        ],
    },
    "uk": {
        "reference_file": "uk_regions.geojson",
        "metric_crs": 27700,
        "label": "United Kingdom (British National Grid)",
        "wgs84_bounds": [-8.5, 49.5, 2.0, 61.0],
        "geo_keys": [
            {"label": "Postcode",             "patterns": ["postcode", "post_code", "pcd"],              "value_format": r"^[A-Z]{1,2}\d[A-Z\d]? ?\d[A-Z]{2}$"},
            {"label": "ONS area code",        "patterns": ["ons_code", "area_code", "geo_code"],         "value_format": r"^[EWS]\d{8}$"},
            {"label": "Local Authority code", "patterns": ["lad_code", "lad21cd", "local_authority"],    "value_format": None},
            {"label": "LSOA code",            "patterns": ["lsoa_code", "lsoa11cd", "lsoa"],             "value_format": None},
            {"label": "MSOA code",            "patterns": ["msoa_code", "msoa11cd", "msoa"],             "value_format": None},
        ],
    },
    "germany": {
        "reference_file": "germany_states.geojson",
        "metric_crs": 25832,
        "label": "Germany (UTM Zone 32N)",
        "wgs84_bounds": [5.9, 47.3, 15.0, 55.1],
        "geo_keys": [
            {"label": "Postleitzahl (PLZ)",   "patterns": ["plz", "postleitzahl", "postcode","post"],    "value_format": r"^\d{5}$"},
            {"label": "Gemeindeschlüssel",    "patterns": ["ags", "gemeinde", "gemeindeschluessel"],     "value_format": r"^\d{8}$"},
            {"label": "Kreisschlüssel",       "patterns": ["kreis", "landkreis", "krs"],                 "value_format": r"^\d{5}$"},
            {"label": "Bundesland code",      "patterns": ["bundesland", "land_code", "bland"],          "value_format": r"^\d{2}$"},
            {"label": "NUTS code",            "patterns": ["nuts", "nuts_code", "nuts3"],                "value_format": r"^DE\w+$"},
        ],
    },
    "italy": {
        "reference_file": "italy_regions.geojson",
        "metric_crs": 25832,
        "label": "Italy (UTM Zone 32N)",
        "wgs84_bounds": [6.6, 36.6, 18.5, 47.1],
        "geo_keys": [
            {"label": "CAP (codice postale)", "patterns": ["cap", "codice_postale", "postal"],           "value_format": r"^\d{5}$"},
            {"label": "Codice ISTAT comune",  "patterns": ["istat", "cod_istat", "pro_com"],             "value_format": r"^\d{6}$"},
            {"label": "Codice provincia",     "patterns": ["cod_prov", "provincia", "sigla_prov"],       "value_format": r"^\d{3}$"},
            {"label": "Codice regione",       "patterns": ["cod_reg", "regione"],                        "value_format": r"^\d{2}$"},
            {"label": "NUTS code",            "patterns": ["nuts", "nuts_code"],                         "value_format": r"^IT\w+$"},
        ],
    },
    "spain": {
        "reference_file": "spain_regions.geojson",
        "metric_crs": 2062,
        "label": "Spain (Madrid 1870)",
        "wgs84_bounds": [-9.3, 35.9, 4.3, 43.8],
        "geo_keys": [
            {"label": "Código postal",        "patterns": ["cod_postal", "codigo_postal", "postal,""cp"],"value_format": r"^\d{5}$"},
            {"label": "Código INE municipio", "patterns": ["cod_ine", "codigo_ine", "cusec"],            "value_format": r"^\d{5}$"},
            {"label": "Código provincia",     "patterns": ["cod_prov", "provincia"],                     "value_format": r"^\d{2}$"},
            {"label": "Código comunidad",     "patterns": ["cod_ccaa", "comunidad", "ccaa"],             "value_format": r"^\d{2}$"},
            {"label": "NUTS code",            "patterns": ["nuts", "nuts_code"],                         "value_format": r"^ES\w+$"},
        ],
    },
    "usa": {
        "reference_file": "usa_states.geojson",
        "metric_crs": 4326,
        "label": "World Geodetic System 1984",
        "wgs84_bounds": [-125.0, 24.0, -66.0, 50.0],
        "geo_keys": [
            {"label": "ZIP code",             "patterns": ["zip", "zip_code", "zipcode", "postal"],      "value_format": r"^\d{5}(-\d{4})?$"},
            {"label": "FIPS state code",      "patterns": ["fips", "state_fips", "statefp"],             "value_format": r"^\d{2}$"},
            {"label": "FIPS county code",     "patterns": ["county_fips", "countyfp", "fips_county"],   "value_format": r"^\d{5}$"},
            {"label": "Census tract",         "patterns": ["tract", "census_tract", "tractce"],          "value_format": None},
            {"label": "State abbreviation",   "patterns": ["state_abbr", "state_code", "stusps"],        "value_format": r"^[A-Z]{2}$"},
        ],
    },
    "europe": {
        "reference_file": "europe_geographic.geojson",
        "metric_crs": 3035,
        "label": "Europe (ETRS89-LAEA)",
        "wgs84_bounds": [-25.0, 34.0, 45.0, 72.0],
        "geo_keys": [
            {"label": "NUTS 0 (country)",     "patterns": ["nuts0", "country_code", "cntr_code"],        "value_format": r"^[A-Z]{2}$"},
            {"label": "NUTS 1",               "patterns": ["nuts1", "nuts_1"],                           "value_format": r"^[A-Z]{2}\d$"},
            {"label": "NUTS 2",               "patterns": ["nuts2", "nuts_2"],                           "value_format": r"^[A-Z]{2}\d{2}$"},
            {"label": "NUTS 3",               "patterns": ["nuts3", "nuts_3"],                           "value_format": r"^[A-Z]{2}\d{3}$"},
            {"label": "LAU code",             "patterns": ["lau", "lau_code", "lau_id"],                 "value_format": None},
        ],
    },
}

DEFAULT_COUNTRY = "france"

# Directory holding the reference GeoJSON files. Override with the
# GEODATA_REFERENCE_DIR environment variable; defaults to the repository's
# reference_file/ folder (present in a source checkout or editable install).
DEFAULT_REFERENCE_DIR = os.environ.get(
    "GEODATA_REFERENCE_DIR",
    os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "reference_file"),
)


def get_localisation(country):
    """Return the registry entry for *country*, falling back to France."""
    country = (country or DEFAULT_COUNTRY).lower()
    if country not in LOCALISATIONS:
        print(f"[Config] Unknown country '{country}', falling back to '{DEFAULT_COUNTRY}'.")
        country = DEFAULT_COUNTRY
    return country, LOCALISATIONS[country]


def _reference_extent(path):
    """(WGS84 bounds, EPSG of the file if projected in metres) of a reference file."""
    import geopandas as gpd
    gdf = gpd.read_file(path)
    bounds = [round(float(v), 4) for v in gdf.to_crs(epsg=4326).total_bounds]
    epsg = gdf.crs.to_epsg() if gdf.crs is not None else None
    projected_m = (gdf.crs is not None and gdf.crs.is_projected
                   and all(a.unit_name in ("metre", "meter") for a in gdf.crs.axis_info))
    return bounds, (epsg if projected_m and epsg != 3857 else None)


def resolve_localisation(loc_cfg=None, reference_dir=None):
    """
    Resolve the `localisation` section of config.yaml into the parameters used
    by the inspector. Shared by the web app and MetadataExtractor.

    Keys of loc_cfg (all optional):
      country                one of LOCALISATIONS, or "custom" (default "france")
      custom_reference_path  reference GeoJSON/GPKG/SHP for country "custom"
      custom_metric_crs      metric EPSG for "custom" (default: the reference
                             file's CRS if projected in metres, else EPSG:6933)
      wgs84_bounds           [min_lon, min_lat, max_lon, max_lat] overriding the
                             country's bounds (default for "custom": the
                             reference file's extent)
      extra_geo_keys         list of geo key patterns added to the country's own
                             (same format as LOCALISATIONS[...]["geo_keys"])

    Returns a dict: country, label, reference_path, reference_available,
    metric_crs, wgs84_bounds, geo_keys.
    """
    loc_cfg = loc_cfg or {}
    reference_dir = reference_dir or DEFAULT_REFERENCE_DIR
    country = (loc_cfg.get("country") or DEFAULT_COUNTRY).lower()

    if country == "custom":
        path = loc_cfg.get("custom_reference_path") or ""
        label = f"Custom ({path})"
        metric_crs = loc_cfg.get("custom_metric_crs")
        bounds = loc_cfg.get("wgs84_bounds")
        geo_keys = []
        if path and os.path.exists(path) and (bounds is None or metric_crs is None):
            ref_bounds, ref_epsg = _reference_extent(path)
            bounds = bounds or ref_bounds
            metric_crs = metric_crs or ref_epsg
        metric_crs = int(metric_crs) if metric_crs else 6933  # equal-area world CRS
    else:
        country, info = get_localisation(country)
        path = os.path.join(reference_dir, info["reference_file"])
        label = info["label"]
        metric_crs = int(info["metric_crs"])
        bounds = loc_cfg.get("wgs84_bounds") or info.get("wgs84_bounds")
        geo_keys = list(info.get("geo_keys", []))

    geo_keys += list(loc_cfg.get("extra_geo_keys") or [])
    available = bool(path) and os.path.exists(path)
    if not available:
        print(f"[Config] WARNING: Reference file not found: {path or '(none)'}")
    return {
        "country": country, "label": label,
        "reference_path": path, "reference_available": available,
        "metric_crs": metric_crs, "wgs84_bounds": list(bounds) if bounds else None,
        "geo_keys": geo_keys,
    }
