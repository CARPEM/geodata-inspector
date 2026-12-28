import os
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

import pytest


@pytest.fixture(scope="session")
def web_client(tmp_path_factory):
    """Flask test client and its preview folder, shared by every test file.

    web_app.app reads GEODATA_PREVIEW_DIR once, when it is first imported, so
    the variable is set here before the only import of the app.
    """
    preview = tmp_path_factory.mktemp("preview")
    mp = pytest.MonkeyPatch()
    mp.setenv("GEODATA_PREVIEW_DIR", str(preview))
    # Same import path gunicorn uses: `gunicorn web_app.app:app`
    from web_app.app import app
    app.config["TESTING"] = True
    yield app.test_client(), preview
    mp.undo()
