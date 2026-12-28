"""Regression tests: declared CRS of vector files, and exports of uploaded files.

- the CRS declared in a vector file is the one reported, not a guess
- exports use the CRS entered in the Reprojection panel
- uploaded Shapefiles (with sidecars or zipped) can be exported
"""
import io
import zipfile

import geopandas as gpd
import pytest
from pyproj import Transformer
from shapely.geometry import Point

from geodata_inspector import MetadataExtractor

PARIS = (2.35, 48.86)
POINTS = [PARIS, (3.06, 50.63), (-1.47, 43.49), (7.75, 48.58), (5.37, 43.30)] * 4
SIDECARS = (".shx", ".dbf", ".prj", ".cpg")
AROUND_PARIS = {"type": "buffer", "lat": PARIS[1], "lon": PARIS[0], "radius_km": 25}


def _points(epsg, declared=None):
    """French points in *epsg*, optionally labelled with another (wrong) CRS."""
    gdf = gpd.GeoDataFrame({"id": range(len(POINTS))}, geometry=[Point(p) for p in POINTS], crs=4326)
    gdf = gdf.to_crs(epsg)
    return gdf.set_crs(declared, allow_override=True) if declared else gdf


# ── Declared CRS ────────────────────────────────────────────────────────────

@pytest.fixture(scope="module")
def extractor():
    return MetadataExtractor(country="france")


@pytest.mark.parametrize("epsg", [4326, 4171, 2154, 27572, 32631, 3035, 3857])
def test_declared_crs_is_reported(tmp_path, extractor, epsg):
    path = tmp_path / "pts.gpkg"
    _points(epsg).to_file(path)
    m = extractor.extract(str(path)).metadata
    assert m["CRS"] == f"EPSG:{epsg}"
    assert m["Couverture territoriale (%)"] > 40


def test_out_of_bounds_points_excluded_for_any_geographic_crs(tmp_path, extractor):
    areas = []
    for epsg in (4326, 4171):
        gdf = _points(4326)
        gdf.loc[0, "geometry"] = Point(55.45, -20.88)  # La Réunion
        path = tmp_path / f"pts{epsg}.gpkg"
        gdf.set_crs(epsg, allow_override=True).to_file(path)
        areas.append(extractor.extract(str(path)).metadata["Emprise estimée (km2)"])
    assert areas[1] == pytest.approx(areas[0], rel=0.01)
    assert areas[0] < 1_400_000


def test_undeclared_crs_is_still_inferred(tmp_path, extractor):
    path = tmp_path / "pts.shp"
    _points(2154).to_file(path)
    path.with_suffix(".prj").unlink()
    result = extractor.extract(str(path), include_geodataframe=True)
    assert result.metadata["CRS"] == "EPSG:2154"
    assert result.metadata["_geodataframe"].crs.to_epsg() == 2154


def test_geojson_in_metres_is_not_read_as_degrees(tmp_path, extractor):
    """GeoJSON without a crs member is WGS84 by default, but files in metres exist."""
    features = ",".join(
        f'{{"type":"Feature","properties":{{"id":{i}}},"geometry":{{"type":"Point","coordinates":[{p.x},{p.y}]}}}}'
        for i, p in enumerate(_points(2154).geometry))
    path = tmp_path / "metres.geojson"
    path.write_text(f'{{"type":"FeatureCollection","features":[{features}]}}', encoding="utf-8")
    result = extractor.extract(str(path), include_geodataframe=True)
    assert result.metadata["CRS"] == "EPSG:2154"
    assert result.metadata["_geodataframe"].crs.to_epsg() == 2154


# ── Exports ─────────────────────────────────────────────────────────────────

@pytest.fixture(scope="module")
def client():
    from web_app.app import app
    app.config["TESTING"] = True
    return app.test_client()


def _upload(client, path, sidecars=()):
    data = {"file": (io.BytesIO(path.read_bytes()), path.name),
            "sidecars": [(io.BytesIO(s.read_bytes()), s.name) for s in sidecars]}
    r = client.post("/upload", data=data, content_type="multipart/form-data")
    assert r.status_code == 200, r.get_json()
    return dict(r.get_json()["summary"])


def _export(client, fmt="geojson", **body):
    r = client.post("/export_filtered", json={"format": fmt, **body})
    assert r.status_code == 200, r.get_json()
    return r.data


def _assert_in_france(gdf, n=len(POINTS)):
    assert len(gdf) == n
    minx, miny, maxx, maxy = gdf.to_crs(4326).total_bounds
    assert -2 < minx and maxx < 8 and 43 < miny and maxy < 51


def _shapefile(tmp_path, gdf, name="pts"):
    shp = tmp_path / f"{name}.shp"
    gdf.to_file(shp)
    return shp, [shp.with_suffix(e) for e in SIDECARS if shp.with_suffix(e).exists()]


def _zip(shp, sidecars, folder=""):
    path = shp.with_suffix(".zip")
    with zipfile.ZipFile(path, "w") as zf:
        for f in [shp, *sidecars]:
            zf.write(f, folder + f.name)
    return path


@pytest.mark.parametrize("fmt", ["geojson", "gpkg", "geoparquet"])
def test_export_uses_corrected_crs(tmp_path, client, fmt):
    path = tmp_path / "wrong.gpkg"
    _points(27561, declared=2154).to_file(path)
    _upload(client, path)
    assert client.post("/remap", json={"epsg": 27561}).status_code == 200
    data = io.BytesIO(_export(client, fmt))
    _assert_in_france(gpd.read_parquet(data) if fmt == "geoparquet" else gpd.read_file(data))
    near_paris = gpd.read_file(io.BytesIO(_export(client, spatial_filter=AROUND_PARIS)))
    assert len(near_paris) == POINTS.count(PARIS)
    preview = client.post("/preview_filtered", json={"spatial_filter": AROUND_PARIS}).get_json()
    assert preview["total_filtered"] == POINTS.count(PARIS)


def test_corrected_crs_applies_to_csv(tmp_path, client):
    """Coordinates inferred as Lambert 93, then reinterpreted in the CRS entered by the user."""
    pts = _points(2154)
    path = tmp_path / "pts.csv"
    path.write_text("id;x;y\n" + "".join(f"{i};{p.x};{p.y}\n" for i, p in enumerate(pts.geometry)), encoding="utf-8")
    _upload(client, path)
    _assert_in_france(gpd.read_file(io.BytesIO(_export(client))))
    assert client.post("/remap", json={"epsg": 3857}).status_code == 200
    out = gpd.read_file(io.BytesIO(_export(client)))
    expected = pts.set_crs(3857, allow_override=True).to_crs(4326)
    assert out.total_bounds == pytest.approx(expected.total_bounds, abs=1e-6)


def test_corrected_crs_is_forgotten_at_next_upload(tmp_path, client):
    wrong, right = tmp_path / "wrong.gpkg", tmp_path / "right.gpkg"
    _points(27561, declared=2154).to_file(wrong)
    _points(2154).to_file(right)
    _upload(client, wrong)
    client.post("/remap", json={"epsg": 27561})
    _upload(client, right)
    _assert_in_france(gpd.read_file(io.BytesIO(_export(client))))


def test_rejected_correction_is_not_kept(tmp_path, client):
    path = tmp_path / "right.gpkg"
    _points(2154).to_file(path)
    _upload(client, path)
    assert client.post("/remap", json={"epsg": 999999}).status_code >= 400
    _assert_in_france(gpd.read_file(io.BytesIO(_export(client))))


@pytest.mark.parametrize("mode", ["sidecars", "zip", "zip-folder"])
@pytest.mark.parametrize("fmt", ["geojson", "shp"])
def test_shapefile_export(tmp_path, client, mode, fmt):
    shp, sidecars = _shapefile(tmp_path, _points(2154), "Écoles été 2026")
    if mode == "sidecars":
        _upload(client, shp, sidecars)
    else:
        _upload(client, _zip(shp, sidecars, "data/" if mode == "zip-folder" else ""))
    data = _export(client, fmt)
    if fmt == "shp":
        zipfile.ZipFile(io.BytesIO(data)).extractall(tmp_path / "out")
        gdf = gpd.read_file(next((tmp_path / "out").glob("*.shp")))
    else:
        gdf = gpd.read_file(io.BytesIO(data))
    _assert_in_france(gdf)
    assert "id" in gdf.columns  # attributes come from the .dbf
    assert client.get("/preview").status_code == 200


def test_misdeclared_shapefile_corrected_then_exported(tmp_path, client):
    shp, sidecars = _shapefile(tmp_path, _points(27561, declared=2154))
    _upload(client, shp, sidecars)
    client.post("/remap", json={"epsg": 27561})
    _assert_in_france(gpd.read_file(io.BytesIO(_export(client))))


def test_sidecars_of_a_previous_upload_are_not_reused(tmp_path, client):
    """Same file name, no .prj this time: the old .prj must not be picked up."""
    shp, sidecars = _shapefile(tmp_path, _points(32631))
    _upload(client, shp, sidecars)
    shp, sidecars = _shapefile(tmp_path, _points(2154))
    _upload(client, shp, [s for s in sidecars if s.suffix != ".prj"])
    _assert_in_france(gpd.read_file(io.BytesIO(_export(client))))


def test_raster_export_uses_corrected_crs(tmp_path, client):
    import numpy as np
    import rasterio
    from rasterio.transform import from_origin
    x, y = Transformer.from_crs(4326, 27561, always_xy=True).transform(*PARIS)
    path = tmp_path / "r.tif"
    with rasterio.open(path, "w", driver="GTiff", width=100, height=100, count=1, dtype="float32",
                       crs="EPSG:2154", transform=from_origin(x - 50_000, y + 50_000, 1000, 1000)) as dst:
        dst.write(np.ones((1, 100, 100), dtype="float32"))
    _upload(client, path)
    assert client.post("/raster_remap", json={"epsg": 27561}).status_code == 200
    out = tmp_path / "out.tif"
    out.write_bytes(_export(client, "tif", spatial_filter={**AROUND_PARIS, "radius_km": 10}))
    with rasterio.open(out) as src:
        assert src.crs.to_epsg() == 27561
        assert 18 <= src.width <= 22
