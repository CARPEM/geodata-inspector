"""requirements.txt must list exactly pyproject's dependencies + [web] + [spatial]."""
import os
import re

try:
    import tomllib
except ModuleNotFoundError:  # Python < 3.11
    import tomli as tomllib

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _name(req):
    return re.split(r"[<>=!~\[ ;]", req.strip(), maxsplit=1)[0].lower().replace("_", "-")


def test_requirements_match_pyproject():
    with open(os.path.join(REPO_ROOT, "pyproject.toml"), "rb") as f:
        project = tomllib.load(f)["project"]
    declared = {_name(r) for r in project["dependencies"]}
    for extra in ("web", "spatial"):
        declared |= {_name(r) for r in project["optional-dependencies"][extra]}

    with open(os.path.join(REPO_ROOT, "requirements.txt"), encoding="utf-8") as f:
        listed = {_name(line.split("#")[0]) for line in f if line.split("#")[0].strip()}

    assert listed == declared
