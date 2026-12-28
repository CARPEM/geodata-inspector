"""Web app start-up checks (report issues #2, #3, #5)."""
import os

import pytest
import yaml

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG = os.path.join(REPO_ROOT, "web_app", "config.yaml")


def test_shipped_config_binds_localhost():
    with open(CONFIG, encoding="utf-8") as f:
        assert yaml.safe_load(f)["server"]["host"] in ("localhost", "127.0.0.1")


@pytest.fixture(scope="module")
def client(tmp_path_factory, monkeypatch_module):
    preview = tmp_path_factory.mktemp("preview")
    monkeypatch_module.setenv("GEODATA_PREVIEW_DIR", str(preview))
    # Same import path gunicorn uses: `gunicorn web_app.app:app`
    from web_app.app import app
    app.config["TESTING"] = True
    return app.test_client(), preview


@pytest.fixture(scope="module")
def monkeypatch_module():
    mp = pytest.MonkeyPatch()
    yield mp
    mp.undo()


def test_index(client):
    c, _ = client
    assert c.get("/").status_code == 200


def test_set_language_does_not_touch_config(client):
    c, preview = client
    with open(CONFIG, "rb") as f:
        before = f.read()
    r = c.post("/set_language/en")
    assert r.status_code == 200 and r.get_json()["ok"]
    with open(CONFIG, "rb") as f:
        assert f.read() == before
    assert (preview / "language.txt").read_text() == "en"
    c.post("/set_language/fr")


def test_ui_has_no_cdn_dependencies(client):
    """The page must not load scripts/styles from the internet (offline use).
    Only OpenStreetMap basemap tiles may be remote; they degrade gracefully."""
    import re
    c, _ = client
    html = c.get("/").get_data(as_text=True)
    remote = re.findall(r'<(?:script|link)[^>]+(?:src|href)="(https?://[^"]+)"', html)
    assert remote == []
    local = re.findall(r'<(?:script|link)[^>]+(?:src|href)="(/static/vendor/[^"]+)"', html)
    assert len(local) == 7  # leaflet, leaflet-draw, flatpickr css + leaflet, leaflet-draw, turf, flatpickr js
    for url in local:
        assert c.get(url).status_code == 200, url
