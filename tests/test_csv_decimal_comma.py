"""Regression test: ';'-separated CSV with French decimal commas (report issue #4)."""
import os

import geopandas as gpd
import pytest

import geodata_inspector.core as inspector

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FR_REF = os.path.join(REPO_ROOT, "reference_file", "fr_regions.geojson")

FRENCH_CSV = (
    "id;nom;latitude;longitude;valeur\n"
    "1;Paris;48,8566;2,3522;10,5\n"
    "2;Lyon;45,7640;4,8357;7,2\n"
    "3;Marseille;43,2965;5,3698;3,1\n"
    "4;Lille;50,6292;3,0573;8,0\n"
)
DOT_CSV = (
    "id,name,lat,lon,val\n"
    "1,Paris,48.8566,2.3522,10.5\n"
    "2,Lyon,45.764,4.8357,7.2\n"
    "3,Marseille,43.2965,5.3698,3.1\n"
)


@pytest.fixture(scope="module")
def gdf_reference():
    return gpd.read_file(FR_REF).to_crs(epsg=2154)


@pytest.mark.parametrize("content", [FRENCH_CSV, DOT_CSV], ids=["decimal-comma", "decimal-dot"])
def test_point_csv_is_inspected(tmp_path, gdf_reference, content):
    path = tmp_path / "points.csv"
    path.write_text(content, encoding="utf-8")

    inspector.summary_rows.clear()
    inspector.last_gdf = None
    inspector.inspect_file(str(path), gdf_reference)

    assert inspector.summary_rows, "no summary produced"
    summary = inspector.summary_rows[-1]
    assert summary["CRS"] == "EPSG:4326"
    assert summary["Types de géométrie"] == "Point"
    n_points = content.count("\n") - 1
    assert inspector.last_gdf is not None and len(inspector.last_gdf) == n_points
