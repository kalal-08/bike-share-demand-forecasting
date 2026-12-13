"""Serve only the accepted Explore review files on the loopback interface."""
import argparse
import hashlib
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
PREVIEW = "data/v2/stage7/preview/"
PACKS = "data/v2/stage7/history_full_v1/web/"
MAP_PACKS = "data/v2/stage7/coordinate_expansion_v1/web/"
EVIDENCE = {
    "README.md", "docs/BIKE_V2_MASTER_IMPLEMENTATION_PLAN.md",
    "artifacts/v2/stage4/completion_report.md", "artifacts/v2/stage6/batch3_report.md",
    "artifacts/v2/stage6/stage7_analytical_contract.md",
}


def handler_for(port):
    manifest_bytes = (ROOT / PACKS / "manifest.json").read_bytes()
    manifest = json.loads(manifest_bytes)
    budget = json.loads((ROOT / PACKS).parent.joinpath("budget.json").read_text())
    if manifest["status"] != "ACCEPTED" or budget["status"] != "PASS_LOCAL_DATA_EXPORT":
        raise ValueError("accepted packs required")
    allowed = {PACKS + "manifest.json", *EVIDENCE}
    allowed.update(PACKS + name for name in manifest["packs"])
    allowed.update(PREVIEW + name for name in ("index.html", "overview.html", "explore.html", "explore-candidate.html",
                                               "nyc-borough-outline.json"))

    map_manifest_path = ROOT / MAP_PACKS / "manifest.json"
    if map_manifest_path.is_file():
        coordinate_bytes = map_manifest_path.read_bytes()
        coordinates = json.loads(coordinate_bytes)
        coordinate_budget = json.loads(map_manifest_path.parent.parent.joinpath("budget.json").read_bytes())
        if (coordinates["status"] == coordinate_budget["status"] == "PASS_LOCAL_COORDINATE_CATALOG"
                and coordinates["history_catalog_sha256"] == manifest["packs"]["catalog.json"]["sha256"]):
            allowed.add(MAP_PACKS + "manifest.json")
            allowed.update(MAP_PACKS + name for name in coordinates["packs"]
                           if re.fullmatch(r"[0-9]{4}-(0[1-9]|1[0-2])\.json", name))

            hints = PREVIEW + "busy-hints/"
            try:
                sources = json.loads((ROOT / hints / "sources.json").read_bytes())
            except (OSError, ValueError):
                sources = {}
            if (sources.get("history_manifest_sha256") == hashlib.sha256(manifest_bytes).hexdigest()
                    and sources.get("coordinate_manifest_sha256") == hashlib.sha256(coordinate_bytes).hexdigest()):
                allowed.add(hints + "map.json")
                allowed.update(hints + f"stations-{bucket}.json" for bucket in range(8))

    class ReviewHandler(SimpleHTTPRequestHandler):
        def send_head(self):
            path = urlsplit(self.path).path.lstrip("/")
            if self.headers.get("Host") != f"127.0.0.1:{port}":
                self.send_error(403)
                return None
            if path not in allowed:
                self.send_error(404)
                return None
            return super().send_head()

        def translate_path(self, path):
            return str(ROOT / urlsplit(path).path.lstrip("/"))

        def end_headers(self):
            self.send_header("Cross-Origin-Resource-Policy", "same-origin")
            self.send_header("X-Content-Type-Options", "nosniff")
            super().end_headers()

    return ReviewHandler


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765)
    port = parser.parse_args().port
    with ThreadingHTTPServer(("127.0.0.1", port), handler_for(port)) as server:
        server.serve_forever()


if __name__ == "__main__":
    main()
