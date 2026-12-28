"""Localisation: custom references, config overrides and new national CRSs."""
import geopandas as gpd
import pytest
from shapely.geometry import box

from geodata_inspector import MetadataExtractor
from geodata_inspector.localisation import resolve_localisation

# Swiss cities (lon, lat) and their LV95 (EPSG:2056) coordinates
SWISS = [(7.4474, 46.9480), (8.5417, 47.3769), (6.1432, 46.2044), (8.9511, 46.0037), (7.5886, 47.5596)]


@pytest.fixture()
def swiss_reference(tmp_path):
    """A rough 'Switzerland' reference polygon stored in LV95 (EPSG:2056)."""
    gdf = gpd.GeoDataFrame({"name": ["CH"]}, geometry=[box(5.96, 45.82, 10.49, 47.81)], crs=4326).to_crs(2056)
    path = tmp_path / "switzerland.geojson"
    gdf.to_file(path, driver="GeoJSON")
    return str(path)


def test_custom_derives_bounds_and_crs_from_reference(swiss_reference):
    loc = resolve_localisation({"country": "custom", "custom_reference_path": swiss_reference,
                                "custom_metric_crs": None})       # null in YAML used to crash
    assert loc["metric_crs"] == 2056
    assert loc["wgs84_bounds"] == pytest.approx([5.96, 45.82, 10.49, 47.81], abs=0.05)
    assert loc["reference_available"]


def test_overrides_bounds_and_extra_keys():
    extra = {"label": "Code UAI", "patterns": ["uai"], "value_format": r"^\d{7}[A-Z]$"}
    loc = resolve_localisation({"country": "france", "wgs84_bounds": [-180, -90, 180, 90],
                                "extra_geo_keys": [extra]})
    assert loc["wgs84_bounds"] == [-180, -90, 180, 90]
    assert loc["geo_keys"][-1] == extra and len(loc["geo_keys"]) > 1


def test_country_argument_ignores_config_overrides(monkeypatch, tmp_path):
    cfg = tmp_path / "config.yaml"
    cfg.write_text("localisation:\n  country: france\n  wgs84_bounds: [-180, -90, 180, 90]\n")
    monkeypatch.setenv("GEODATA_CONFIG", str(cfg))
    assert MetadataExtractor().wgs84_bounds == [-180, -90, 180, 90]
    assert MetadataExtractor(country="uk").wgs84_bounds != [-180, -90, 180, 90]


def test_new_national_crs_detected_without_code_change(tmp_path, swiss_reference):
    from pyproj import Transformer
    t = Transformer.from_crs(4326, 2056, always_xy=True)
    rows = "\n".join(f"{i};site{i};{x:.1f};{y:.1f}" for i, (x, y) in
                     enumerate(t.transform(lon, lat) for lon, lat in SWISS * 10))
    csv = tmp_path / "ch.csv"
    csv.write_text("id;nom;x;y\n" + rows + "\n", encoding="utf-8")

    ex = MetadataExtractor(country="custom", reference_file=swiss_reference)
    assert ex.metric_crs == 2056
    m = ex.extract(str(csv)).metadata
    assert m["CRS"] == "EPSG:2056"                       # 2056 is not in _CANDIDATE_CRS
    assert m["Couverture territoriale (%)"] > 20
