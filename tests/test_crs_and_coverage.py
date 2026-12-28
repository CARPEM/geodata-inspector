"""Regression tests: CRS detection, territorial coverage and areas.

- national datasets with overseas territories are still detected as WGS84
- Lambert 93 coordinates are not mistaken for Web Mercator (configured-CRS tie-break)
- coverage is computed for WGS84 data against a Lambert 93 reference
- areas of degree data are measured in an equal-area/metric CRS, not Web Mercator
"""
import json

import numpy as np
import pytest

import geodata_inspector.core as core
from geodata_inspector import MetadataExtractor

MAINLAND = [  # (lon, lat): Paris, Lille, Brest, Strasbourg, Marseille, Bayonne, Ajaccio
    (2.35, 48.86), (3.06, 50.63), (-4.49, 48.39), (7.75, 48.58),
    (5.37, 43.30), (-1.47, 43.49), (8.74, 41.93),
]
OVERSEAS = [(-61.53, 16.24), (55.45, -20.88), (166.45, -22.27), (-149.57, -17.53)]


def test_degrees_detected_with_overseas_points():
    pts = MAINLAND * 20 + OVERSEAS
    xs, ys = np.array([p[0] for p in pts]), np.array([p[1] for p in pts])
    assert core.guess_crs_from_xy(xs, ys)[0] == 4326


def test_projected_metres_not_taken_for_degrees():
    xs, ys = np.array([652000.0, 704000.0, 145000.0]), np.array([6862000.0, 7059000.0, 6838000.0])
    assert core.guess_crs_from_xy(xs, ys)[0] != 4326


@pytest.fixture(scope="module")
def extractor():
    return MetadataExtractor(country="france")


def _write_csv(path, header, rows):
    path.write_text(";".join(header) + "\n" + "\n".join(";".join(map(str, r)) for r in rows) + "\n",
                    encoding="utf-8")
    return str(path)


def test_wgs84_points_get_coverage_and_realistic_area(tmp_path, extractor):
    rows = [(i, f"site{i}", lat, lon) for i, (lon, lat) in enumerate(MAINLAND * 10 + OVERSEAS)]
    m = extractor.extract(_write_csv(tmp_path / "pts.csv", ["id", "nom", "latitude", "longitude"], rows)).metadata
    assert m["CRS"] == "EPSG:4326"
    # Envelope of mainland France (Corsica to Lille, Brest to Strasbourg)
    assert 900_000 < m["Emprise estimée (km2)"] < 1_400_000      # Web Mercator would give ~2.5M
    assert 60 < m["Couverture territoriale (%)"] <= 100          # was always 0 before


def test_lambert93_points_detected_as_2154(tmp_path, extractor):
    from pyproj import Transformer
    t = Transformer.from_crs(4326, 2154, always_xy=True)
    rows = [(i, f"site{i}", *(round(v, 1) for v in t.transform(lon, lat)))
            for i, (lon, lat) in enumerate(MAINLAND * 10)]
    m = extractor.extract(_write_csv(tmp_path / "l93.csv", ["id", "nom", "x", "y"], rows)).metadata
    assert m["CRS"] == "EPSG:2154"
    assert m["Couverture territoriale (%)"] > 60


def test_wgs84_polygon_area_in_km2(tmp_path, extractor):
    # 0.6° x 0.5° box south of Paris: about 44 km x 55.6 km = ~2450 km²
    fc = {"type": "FeatureCollection", "features": [{"type": "Feature", "properties": {"name": "A"},
          "geometry": {"type": "Polygon", "coordinates": [[[2.0, 48.5], [2.6, 48.5], [2.6, 49.0],
                                                           [2.0, 49.0], [2.0, 48.5]]]}}]}
    p = tmp_path / "box.geojson"
    p.write_text(json.dumps(fc), encoding="utf-8")
    m = extractor.extract(str(p)).metadata
    assert m["Emprise estimée (km2)"] == pytest.approx(2450, rel=0.03)   # was ~0 (degrees²)
    assert m["Couverture territoriale (%)"] == pytest.approx(2450 / 698_561 * 100, rel=0.05)
