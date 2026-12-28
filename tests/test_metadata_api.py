"""Library API matches the README (report issue #7)."""
from geodata_inspector import MetadataExtractor


def test_country_argument():
    ex = MetadataExtractor(country="uk")
    assert ex.country == "uk"
    assert ex.metric_crs == 27700
    assert ex.gdf_reference is not None


def test_raster_rejected_with_hint(tmp_path):
    p = tmp_path / "x.tif"
    p.write_bytes(b"")
    res = MetadataExtractor().extract(str(p))
    assert not res.success and "inspect_raster" in res.error
