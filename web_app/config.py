"""
config.py — Configuration loader for Geodata Inspector
=======================================================
Reads config.yaml from the web_app directory (or falls back to defaults).

Usage in app.py:
    from config import get_config, get_reference_info
    cfg = get_config()
"""

import os
import sys
import yaml

# The country registry lives in the library so both share one definition.
# Make the repository root importable when this module is loaded on its own.
_REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

from geodata_inspector.localisation import LOCALISATIONS, resolve_localisation  # noqa: E402,F401

SUPPORTED_LANGUAGES = {"fr", "en"}

# ---------------------------------------------------------------------------
# Defaults (used when config.yaml is absent or a key is missing)
# ---------------------------------------------------------------------------
DEFAULTS = {
    "server": {
        "host": "localhost",
        "port": 5050,
        "debug": False,
        "max_upload_size_mb": None,   # None = no limit
    },
    "localisation": {
        "country": "france",
        "custom_reference_path": "",
        "custom_metric_crs": None,
    },
    "language": "fr",
}


def _deep_merge(base: dict, override: dict) -> dict:
    """Recursively merge override into base, returning a new dict."""
    result = dict(base)
    for k, v in override.items():
        if k in result and isinstance(result[k], dict) and isinstance(v, dict):
            result[k] = _deep_merge(result[k], v)
        else:
            result[k] = v
    return result


def get_config(config_path: str = None) -> dict:
    """
    Load and return the merged configuration.

    Args:
        config_path: Optional explicit path to config.yaml.
                     Defaults to web_app/config.yaml (same dir as this file).

    Returns:
        dict with keys: server, localisation, language
    """
    if config_path is None:
        config_path = os.environ.get("GEODATA_CONFIG") or \
                      os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.yaml")

    cfg = dict(DEFAULTS)

    if os.path.exists(config_path):
        with open(config_path, "r", encoding="utf-8") as f:
            user_cfg = yaml.safe_load(f) or {}
        cfg = _deep_merge(cfg, user_cfg)
        print(f"[Config] Loaded from {config_path}")
    else:
        print(f"[Config] config.yaml not found at {config_path}, using defaults.")

    # Optional, untracked site-specific overrides (e.g. a server's bind IP)
    local_path = os.path.join(os.path.dirname(os.path.abspath(config_path)), "config.local.yaml")
    if os.path.exists(local_path):
        with open(local_path, "r", encoding="utf-8") as f:
            cfg = _deep_merge(cfg, yaml.safe_load(f) or {})
        print(f"[Config] Local overrides loaded from {local_path}")

    # Validate language
    lang = cfg.get("language", "fr")
    if lang not in SUPPORTED_LANGUAGES:
        print(f"[Config] Unknown language '{lang}', falling back to 'fr'.")
        cfg["language"] = "fr"

    return cfg


def get_reference_info(cfg: dict, reference_dir: str = None) -> dict:
    """
    Resolve the reference file path and metric CRS from config.

    Args:
        cfg: config dict from get_config()
        reference_dir: directory holding the reference files
                       (default: $GEODATA_REFERENCE_DIR or <repo>/reference_file)

    Returns:
        dict with:
          - path: absolute path to the reference geojson
          - metric_crs: EPSG int for area calculations
          - label: human-readable country/region name
          - available: bool — whether the file actually exists on disk
          - country: resolved country key
    """
    loc = resolve_localisation(cfg.get("localisation", {}), reference_dir)
    return {
        "path":       loc["reference_path"],
        "metric_crs": loc["metric_crs"],
        "label":      loc["label"],
        "available":  loc["reference_available"],
        "country":    loc["country"],
    }


def get_ui_labels(cfg):
    lang = cfg.get("language", "fr")
    labels = {
        "fr": {
            "page_title":              "Geodata Inspector",
            "html_lang":               "fr",
            "drop_prompt":             "Glissez-déposez un fichier ici",
            "browse_btn":              "Parcourir",
            "clear_btn":               "Effacer",
            "formats_single":          "Formats : CSV, TXT, XLSX, GeoJSON, JSON, SHP, GPKG, ZIP · GeoTIFF, IMG, JP2, ASC, HGT, NetCDF",
            "raster_section_title":    "Raster",
            "raster_bands_label":      "Bandes",
            "raster_extent_label":     "Étendue (WGS84)",
            "raster_resolution_label": "Résolution des cellules (m)",
            "raster_fill_label":       "Taux de remplissage (%)",
            "raster_map_hint":         "Emprise du raster — cliquez sur la carte pour explorer",
            "batch_desc":              "Analyse tous les fichiers d'un dossier et génère un tableur csv récapitulatif",
            "batch_zip_btn":           "📦 ZIP",
            "batch_dir_btn":           "📂 Dossier",
            "batch_waiting":           "En attente...",
            "batch_download_csv":      "⬇ Télécharger en CSV",
            "batch_download_excel":    "⬇ Télécharger en Excel",
            "formats_batch":           "Formats : dossier ou un ZIP de plusieurs fichiers",
            "show_logs":               "Afficher les logs",
            "hide_logs":               "Masquer les logs",
            "results_title":           "Résultats",
            "preview_btn":             "👁 Aperçu des données (10 lignes)",
            "preview_loading":         "⏳ Chargement...",
            "sfilt_toggle":            "Filtre spatial",
            "sfilt_title":             "Filtre spatial",
            "sfilt_clear":             "Effacer",
            "sfilt_buffer":            "Zone tampon",
            "sfilt_polygon":           "Polygone",
            "sfilt_radius":            "Rayon",
            "sfilt_buf_hint":          "Cliquez sur la carte pour définir le centre du tampon",
            "sfilt_poly_hint":         "Utilisez les outils de dessin sur la carte",
            "sfilt_rows_match":        "lignes sélectionnées",
            "export_open_btn":         "⬇ Exporter",
            "export_modal_title":      "Options d'export",
            "export_fmt_section":      "Format d'export",
            "export_col_section":      "Colonnes à exporter",
            "export_band_section":     "Bandes à exporter",
            "export_col_all":          "Toutes les colonnes",
            "export_val_section":      "Filtre par valeur de colonne",
            "export_val_add":          "+ Ajouter un filtre",
            "export_val_col_ph":       "Colonne…",
            "export_val_val_ph":       "Valeur…",
            "export_time_section":     "Filtre temporel",
            "export_time_col":         "Colonne de date",
            "export_time_from":        "Du",
            "export_time_to":          "Au",
            "export_spatial_section":  "Filtre géographique",
            "export_spatial_buffer":   "Zone tampon (point + rayon)",
            "export_spatial_polygon":  "Polygone dessiné à la main",
            "export_spatial_radius":   "Rayon (km)",
            "export_spatial_click":    "Cliquez sur la carte pour définir le centre",
            "export_spatial_draw":     "Utilisez les outils de dessin sur la carte",
            "export_cancel":           "Annuler",
            "export_run":              "Exporter",
            "export_running":          "⏳ Export en cours…",
            "export_label":            "⬇ Exporter le dataset complet en données géographiques :",
            "export_loading":          "⏳ Re-lecture et conversion du fichier complet, merci de patienter...",
            "export_done":             "✓ Export {fmt} téléchargé.",
            "export_no_geo":           "Aucune donnée géographique détectée",
            "map_title":               "Carte",
            "no_geo_data":             "Pas de données géographiques",
            "map_note":                "ℹ️ Aperçu cartographique limité à 1 000 enregistrements. Utilisez l'export pour obtenir le dataset complet.",
            "crs_inferred":            "inféré",
            "crs_invalid_epsg":        "Code EPSG invalide.",
            "crs_reprojecting":        "Reprojection en cours…",
            "crs_remap_error":         "Erreur lors de la reprojection.",
            "fp_first_date":            "Première date du jeu de données",
            "fp_last_date":             "Dernière date du jeu de données",
            "crs_remap_title":          "Reprojection",
            "crs_override_hint":       "⚠️ Carte incorrecte ? Corriger le SCR :",
            "crs_input_placeholder":   "ex. 27700",
            "crs_apply_btn":           "Appliquer",
            "crs_common_codes":        "Codes courants : 4326 (WGS84) · 2154 (France) · 27700 (UK) · 25832 (Allemagne/Italie UTM) · 3035 (Europe) · 2062 (Espagne)",
            "status_analysing":        "Analyse en cours...",
            "status_large_file":       "Fichier volumineux ({size} MB) - analyse en cours, peut prendre jusqu'à une minute...",
            "progress_uploading":      "Envoi...",
            "progress_processing":     "Traitement en cours...",
            "log_file_selected":       "Fichier sélectionné: {name} ({size} Ko)",
            "log_sending":             "Envoi du fichier au serveur...",
            "log_receiving":           "Réception de la réponse...",
            "log_error":               "Erreur: {msg}",
            "log_success":             "Analyse terminée avec succès",
            "log_lines":               "Lignes: {rows}, Colonnes: {cols}",
            "log_map_generating":      "Génération de la carte...",
            "log_no_map":              "Pas de données géographiques pour la carte",
            "map_basemap_offline":     "Fond de carte indisponible (hors ligne) — les données restent affichées",
            "log_conn_error":          "Erreur de connexion: {msg}",
            "status_conn_error":       "Erreur de connexion : {msg}",
            "batch_sending":           "Envoi en cours...",
            "batch_started":           "Démarré : {total} fichiers à traiter...",
            "batch_error":             "Erreur : {msg}",
            "batch_processing":        "Traitement : {done}/{total} — {current}",
            "batch_finished":          "✓ Terminé : {done} fichiers traités",
            "batch_no_files":          "Aucun fichier compatible trouvé dans ce dossier.",
            "batch_detected":          "{count} fichier(s) détecté(s), envoi en cours...",
            "batch_poll_error":        "Erreur de polling : {msg}",
            "batch_errors_header":     "⚠ Erreurs :",
            "batch_nav_counter":       "{current} / {total}",
            "batch_nav_counter_live":  "{current} / {total} (en cours...)",
            "no_data":                 "Aucune donnée",
            "stop_btn":                "⏹ Arrêter",
            "clear_batch_btn":         "✕ Effacer",
            "glossary": {
                "CRS": "Système de référence de coordonnées détecté dans les données.",
                "Types de géométrie": "Type(s) de géométrie présents : Point, LineString, Polygon, etc.",
                "Emprise estimée (km2)": "Surface de l'enveloppe convexe des géométries, en km².",
                "Densité (obj/km2)": "Nombre d'objets géographiques par km² dans l'emprise estimée.",
                "Taux de remplissage géométrique (%)": "Ratio entre l'emprise réelle des géométries et leur boîte englobante.",
                "Complexité moyenne des géométries": "Nombre moyen de sommets par géométrie. 'None : POINT' pour les points.",
                "Part des geometries dupliquees (%)": "Pourcentage de géométries dont les coordonnées sont identiques à une autre.",
                "Couverture territoriale (%)": "Part du territoire de référence (ex: France hexagonale) couverte par les données.",
                "Score de complétude géographique": "Part des géométries présentes et valides topologiquement.",
                "Score de complétude des clés géographique": "Taux de remplissage moyen et écart-type calculés sur l'ensemble des colonnes identifiées comme clés géographiques.",
                "Score de complétude global": "Taux de remplissage moyen et écart-type calculés sur l'ensemble des colonnes du fichier.",
                "Clés géographiques": "Colonnes identifiées comme des référentiels géographiques joinables (ex: code INSEE, code département, code région).",
                "Transformation géographique": "Type de transformation géographique détectée à appliquer : géométrie native, coordonnées x/y, géocodage requis, ou jointure spatiale.",
            },
            "dt_section_title":   "Données temporelles",
            "dt_occupancy_label": "Courbe de charge",
            "dt_histogram_label": "Distribution",
            "dt_coverage":        "Couverture",
            "dt_days":            "jours",
            "dt_median_duration": "Durée médiane des intervalles",
            "dt_detected_cols":   "Colonnes date détectées",
            "dt_no_data":         "Aucune colonne date détectée",
            "dt_y_label_intervals": "intervalles actifs",
            "dt_y_label_count":     "nb lignes",
            "dt_occupancy_section":  "Occupation du jeu de données",
            "dt_value_section":      "Distribution des valeurs",
            "dt_date_col_label":     "Date / Période",
            "dt_interval_prefix":    "Période",
            "dt_presence_col_label": "Présence de la colonne",
            "dt_all_rows_option":    "Toutes les lignes",
            "dt_value_col_label":    "Colonne (axe Y)",
            "dt_agg_label":          "Agrégation",
            "dt_agg_mean":           "Moyenne",
            "dt_agg_sum":            "Somme",
            "dt_agg_min":            "Minimum",
            "dt_agg_max":            "Maximum",
            "dt_y_label_occupancy":  "Enregristrements actifs",
            "dt_y_label_presence":   "nb lignes présentes",
            "dt_y_label_count":      "nb lignes",
            "dt_y_label_value":      "valeur",
            "dt_from_label":         "Du",
            "dt_to_label":           "Au",
            "dt_gran_label":         "Granularité",
            "dt_gran_year":          "Année",
            "dt_gran_month":         "Mois",
            "dt_gran_day":           "Jour",
            "dt_gran_auto":          "Auto",
            "dt_apply_btn":          "Appliquer",
            "dt_reset_btn":          "Réinitialiser",
            "dt_click_hint":         "Cliquez sur une barre pour zoomer sur cette période",
        },
        "en": {
            "page_title":              "Geodata Inspector",
            "html_lang":               "en",
            "drop_prompt":             "Drag and drop a file here",
            "browse_btn":              "Browse",
            "clear_btn":               "Clear",
            "formats_single":          "Formats: CSV, TXT, XLSX, GeoJSON, JSON, SHP, GPKG, ZIP · GeoTIFF, IMG, JP2, ASC, HGT",
            "raster_section_title":    "Raster",
            "raster_bands_label":      "Bands",
            "raster_extent_label":     "Extent (WGS84)",
            "raster_resolution_label": "Cell resolution (m)",
            "raster_fill_label":       "Fill rate (%)",
            "raster_map_hint":         "Raster extent — explore on the map",
            "batch_desc":              "Analyse all files in a folder and generate a summary CSV spreadsheet",
            "batch_zip_btn":           "📦 ZIP",
            "batch_dir_btn":           "📂 Folder",
            "batch_waiting":           "Waiting...",
            "batch_download_csv":      "⬇ Download as CSV",
            "batch_download_excel":    "⬇ Download as Excel",
            "formats_batch":           "Formats: folder or a multi-file ZIP",
            "show_logs":               "Show logs",
            "hide_logs":               "Hide logs",
            "results_title":           "Results",
            "preview_btn":             "👁 Data preview (10 rows)",
            "preview_loading":         "⏳ Loading...",
            "sfilt_toggle":            "Spatial filter",
            "sfilt_title":             "Spatial filter",
            "sfilt_clear":             "Clear",
            "sfilt_buffer":            "Buffer zone",
            "sfilt_polygon":           "Polygon",
            "sfilt_radius":            "Radius",
            "sfilt_buf_hint":          "Click on the map to set the buffer centre",
            "sfilt_poly_hint":         "Use the drawing tools on the map",
            "sfilt_rows_match":        "rows selected",
            "export_open_btn":         "⬇ Export",
            "export_modal_title":      "Export options",
            "export_fmt_section":      "Export format",
            "export_col_section":      "Columns to export",
            "export_band_section":     "Bands to export",
            "export_col_all":          "All columns",
            "export_val_section":      "Filter by column value",
            "export_val_add":          "+ Add filter",
            "export_val_col_ph":       "Column…",
            "export_val_val_ph":       "Value…",
            "export_time_section":     "Temporal filter",
            "export_time_col":         "Date column",
            "export_time_from":        "From",
            "export_time_to":          "To",
            "export_spatial_section":  "Geographic filter",
            "export_spatial_buffer":   "Buffer zone (point + radius)",
            "export_spatial_polygon":  "Hand-drawn polygon",
            "export_spatial_radius":   "Radius (km)",
            "export_spatial_click":    "Click on the map to set the center",
            "export_spatial_draw":     "Use the drawing tools on the map",
            "export_cancel":           "Cancel",
            "export_run":              "Export",
            "export_running":          "⏳ Exporting…",
            "export_label":            "⬇ Export full dataset as geospatial file:",
            "export_loading":          "⏳ Reading and converting full file, please wait...",
            "export_done":             "✓ {fmt} export downloaded.",
            "export_no_geo":           "No geographic data detected",
            "map_title":               "Map",
            "no_geo_data":             "No geographic data",
            "map_note":                "ℹ️ Map preview limited to 1,000 records. Use export to get the full dataset.",
            "crs_inferred":            "inferred",
            "crs_invalid_epsg":        "Invalid EPSG code.",
            "crs_reprojecting":        "Reprojecting…",
            "crs_remap_error":         "Reprojection error.",
            "fp_first_date":            "First date in dataset",
            "fp_last_date":             "Last date in dataset",
            "crs_remap_title":          "Reprojection",
            "crs_override_hint":       "⚠️ Map looks wrong? Override the CRS:",
            "crs_input_placeholder":   "e.g. 27700",
            "crs_apply_btn":           "Apply",
            "crs_common_codes":        "Common codes: 4326 (WGS84) · 2154 (France) · 27700 (UK) · 25832 (Germany/Italy UTM) · 3035 (Europe) · 2062 (Spain)",
            "status_analysing":        "Analysing...",
            "status_large_file":       "Large file ({size} MB) - analysis in progress, may take up to a minute...",
            "progress_uploading":      "Uploading...",
            "progress_processing":     "Processing...",
            "log_file_selected":       "File selected: {name} ({size} KB)",
            "log_sending":             "Sending file to server...",
            "log_receiving":           "Receiving response...",
            "log_error":               "Error: {msg}",
            "log_success":             "Analysis completed successfully",
            "log_lines":               "Rows: {rows}, Columns: {cols}",
            "log_map_generating":      "Generating map...",
            "log_no_map":              "No geographic data for the map",
            "map_basemap_offline":     "Basemap unavailable (offline) — your data is still shown",
            "log_conn_error":          "Connection error: {msg}",
            "status_conn_error":       "Connection error: {msg}",
            "batch_sending":           "Sending...",
            "batch_started":           "Started: {total} files to process...",
            "batch_error":             "Error: {msg}",
            "batch_processing":        "Processing: {done}/{total} — {current}",
            "batch_finished":          "✓ Done: {done} files processed",
            "batch_no_files":          "No compatible files found in this folder.",
            "batch_detected":          "{count} file(s) detected, sending...",
            "batch_poll_error":        "Polling error: {msg}",
            "batch_errors_header":     "⚠ Errors:",
            "batch_nav_counter":       "{current} / {total}",
            "batch_nav_counter_live":  "{current} / {total} (in progress...)",
            "no_data":                 "No data",
            "stop_btn":                "⏹ Stop",
            "clear_batch_btn":         "✕ Clear",
            "glossary": {
                "CRS": "Coordinate Reference System detected in the data.",
                "Geometry types": "Geometry type(s) present: Point, LineString, Polygon, etc.",
                "Estimated extent (km2)": "Area of the convex hull of all geometries, in km².",
                "Density (obj/km2)": "Number of geographic objects per km² within the estimated extent.",
                "Geometric fill rate (%)": "Ratio between the actual geometry extent and their bounding box.",
                "Average geometry complexity": "Average number of vertices per geometry. 'None : POINT' for points.",
                "Duplicate geometries (%)": "Percentage of geometries whose coordinates are identical to another.",
                "Territorial coverage (%)": "Share of the reference territory (e.g. mainland France) covered by the data.",
                "Geographic completeness score": "Share of geometries that are present and topologically valid.",
                "Geographic key completeness score": "Fill rate of columns identified as geographic join keys.",
                "Geographic completeness score": "Average fill rate and standard deviation computed across all columns in the file.",
                "Geographic keys": "Columns identified as joinable geographic references (e.g. INSEE code, department code, region code).",
                "Geographic transformation": "Type of detected geographical transformation to be applied : native geometry, x/y points coordinates, geocoding required, or spatial join.",
            },
            # EN
            "dt_section_title":   "Temporal Data",
            "dt_occupancy_label": "Occupancy curve",
            "dt_histogram_label": "Distribution",
            "dt_coverage":        "Coverage",
            "dt_days":            "days",
            "dt_median_duration": "Median interval duration",
            "dt_detected_cols":   "Detected date columns",
            "dt_no_data":         "No date column detected",
            "dt_y_label_intervals": "active intervals",
            "dt_y_label_count":     "row count",
            "dt_occupancy_section":  "Dataset occupancy",
            "dt_value_section":      "Value distribution",
            "dt_date_col_label":     "Date / Period",
            "dt_interval_prefix":    "Period",
            "dt_presence_col_label": "Column presence",
            "dt_all_rows_option":    "All rows",
            "dt_value_col_label":    "Column (Y axis)",
            "dt_agg_label":          "Aggregation",
            "dt_agg_mean":           "Mean",
            "dt_agg_sum":            "Sum",
            "dt_agg_min":            "Min",
            "dt_agg_max":            "Max",
            "dt_y_label_occupancy":  "Active records",
            "dt_y_label_presence":   "rows present",
            "dt_y_label_count":      "row count",
            "dt_y_label_value":      "value",
            "dt_from_label":         "From",
            "dt_to_label":           "To",
            "dt_gran_label":         "Granularity",
            "dt_gran_year":          "Year",
            "dt_gran_month":         "Month",
            "dt_gran_day":           "Day",
            "dt_gran_auto":          "Auto",
            "dt_apply_btn":          "Apply",
            "dt_reset_btn":          "Reset",
            "dt_click_hint":         "Click a bar to zoom into that period",
        },
    }
    # A partial translation falls back to English for its missing keys
    return {**labels["en"], **labels.get(lang, labels["fr"])}


def get_result_key_translations(cfg):
    """
    Returns a dict mapping French result keys -> translated keys
    for the configured language. If language is 'fr', returns identity mapping.
    """
    lang = cfg.get("language", "fr")

    if lang == "fr":
        return {}  # no translation needed

    translations = {
        "en": {
            # File metadata
            "Nom du fichier":                           "File name",
            "Taille (Ko)":                              "Size (KB)",
            "Date de création du fichier (Y-M-D)":     "File creation date (Y-M-D)",
            "Type de fichier":                          "File type",
            # Basic data info
            "Nb lignes":                                "Nb rows",
            "Nb colonnes":                              "Nb columns",
            "Colonnes":                                 "Columns",
            "Score de complétude global":               "Global completeness score",
            # Geographic info
            "Clés géographiques":                       "Geographic keys",
            "Géotransformation":                        "Geotransformation",
            "Score de complétude des clés géographique": "Geographic key completeness score",
            "Score de complétude géographique":         "Geographic completeness score",

            "Score de complétude moyen": "Mean completeness score" ,  
            "Score de complétude std": "Completeness std score",       
            "Score de complétude moyen (%)": "Mean completeness score (%)",
            "Score de complétude std (%)": "Completeness std score (%)",
            
            # Spatial metrics : 
            "CRS":                                      "CRS",
            "Types de géométrie":                       "Geometry types",
            "Emprise estimée (km2)":                    "Estimated extent (km2)",
            "Densité (obj/km2)":                        "Density (obj/km2)",
            "Taux de remplissage géométrique (%)":      "Geometric fill rate (%)",
            "Complexite moyenne":                       "Average complexity",
            "Geometries dupliquees (%)":                "Duplicate geometries (%)",
            "Couverture territoriale (%)":              "Territorial coverage (%)",
            "Clé identifiée":                           "Identified key",
            "Aire de référence" :                       "Reference area",
            "Coordonnées des points géographiques (x,y)":              "Coordinates of geographical points (x,y)",
            "Coordonnées de lignes géographiques (x1,y1), (x2,y2)":    "Coordinates of geographical lines (x1,y1), (x2,y2)", 
            "Jointure spatiale à l'aide de clés géographiques" :       "Spatial join using geographic keys",
            "Géométrie native" : "Native geometry", 
            "Géocodage requis": "Geocoding required",
            "Aucune géométrie" : "No geometry", 
            "Granularité" : "Granularity",
            "Complexité moyenne des géométries" : "Average complexity of geometries",
            "Part des geometries dupliquees (%)" : "Percentage of duplicate geometries (%)",
            
            # Nested column table headers
            "Colonne":                                  "Column",
            "Exemple":                                  "Example",
            "Type":                                     "Type",
            "Valeurs manquantes":                       "Missing values",
            "Présentes (%)" :                           "Presence (%)",
            "Valides (%)" :                             "Valid (%)",
            "No geometry":                              "No geometry",
            "Geometry present":                         "Geometry present",
            "Separate geometry (x,y)":                  "Separate geometry (x,y)",
            "Multiple geometry columns (x1,y1), (x2,y2)": "Multiple geometry columns (x1,y1), (x2,y2)",
            "Données géographiques" : "Geographic data"

        }
    }

    return translations.get(lang, {})

def get_geo_key_patterns(cfg):
    """Return the geo key patterns for the configured localisation (incl. extra_geo_keys)."""
    return resolve_localisation(cfg.get("localisation", {}))["geo_keys"]


def get_localisation_params(cfg):
    """Return wgs84_bounds and metric_crs for the configured localisation."""
    loc = resolve_localisation(cfg.get("localisation", {}))
    return {"wgs84_bounds": loc["wgs84_bounds"], "metric_crs": loc["metric_crs"]}
