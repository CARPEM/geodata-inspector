"""Create a Zenodo draft with the files of upload/ and the metadata of metadata.json.

    export ZENODO_TOKEN=...            # personal token, scopes deposit:write (+ deposit:actions)
    python examples/data/zenodo/upload_to_zenodo.py --sandbox   # test on sandbox.zenodo.org first
    python examples/data/zenodo/upload_to_zenodo.py             # real deposit

The script never publishes. It creates a draft, uploads the files, sets the
metadata and prints the draft's address: check it on the website, then press
"Publish" yourself. Publishing is final: files of a published record cannot be
changed, only replaced by a new version.

Sandbox and production need separate accounts and tokens
(https://sandbox.zenodo.org/account/settings/applications/ and
https://zenodo.org/account/settings/applications/).

Run build_deposit.py first. Standard library only.
"""

import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
HOSTS = {False: "https://zenodo.org", True: "https://sandbox.zenodo.org"}


def call(method, url, token, body=None, data_file=None):
    headers = {"Authorization": f"Bearer {token}"}
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    elif data_file is not None:
        data = open(data_file, "rb")
        headers["Content-Type"] = "application/octet-stream"
        headers["Content-Length"] = str(data_file.stat().st_size)
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=3600) as r:
            text = r.read().decode()
    except urllib.error.HTTPError as e:
        sys.exit(f"{method} {url} failed: HTTP {e.code}\n{e.read().decode(errors='replace')}")
    finally:
        if data_file is not None:
            data.close()
    return json.loads(text) if text else {}


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--sandbox", action="store_true", help="use sandbox.zenodo.org")
    p.add_argument("--dir", type=Path, default=HERE / "upload")
    p.add_argument("--metadata", type=Path, default=HERE / "metadata.json")
    args = p.parse_args()

    token = os.environ.get("ZENODO_TOKEN")
    if not token:
        sys.exit("Set ZENODO_TOKEN to a Zenodo personal access token.")

    meta_text = args.metadata.read_text(encoding="utf-8")
    readme = args.dir / "README.md"
    for path, text in ((args.metadata, meta_text),
                       (readme, readme.read_text(encoding="utf-8") if readme.exists() else "")):
        if "TODO" in text:
            sys.exit(f"{path} still contains TODO: fill it in (and rerun "
                     "build_deposit.py if you edited DEPOSIT_README.md).")
    metadata = json.loads(meta_text)

    files = sorted(f for f in args.dir.iterdir() if f.is_file()) if args.dir.exists() else []
    if not files:
        sys.exit(f"No files in {args.dir}: run build_deposit.py first.")

    api = HOSTS[args.sandbox] + "/api"
    print(f"Creating a draft on {HOSTS[args.sandbox]} ...")
    dep = call("POST", f"{api}/deposit/depositions", token, body={})
    bucket = dep["links"]["bucket"]

    for f in files:
        print(f"  uploading {f.name} ({f.stat().st_size / 1e6:.1f} MB)")
        call("PUT", f"{bucket}/{urllib.parse.quote(f.name)}", token, data_file=f)

    call("PUT", f"{api}/deposit/depositions/{dep['id']}", token, body=metadata)

    print("\nDraft ready, NOT published.")
    print(f"  Review it: {dep['links']['html']}")
    print("  Check the files, the license and the authors, then press Publish.")
    doi = dep.get("metadata", {}).get("prereserve_doi", {}).get("doi")
    if doi:
        print(f"  Reserved DOI (valid once published): {doi}")


if __name__ == "__main__":
    main()
