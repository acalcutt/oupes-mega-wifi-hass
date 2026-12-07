"""Metadata HACS and Home Assistant read: one display name, and strings that match their translation."""
from __future__ import annotations

import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _load import COMPONENT, ROOT, run  # noqa: E402


def _json(path: pathlib.Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def test_one_name_everywhere():
    """HACS shows hacs.json's name, HA shows the manifest's: they say the same thing."""
    assert _json(ROOT / "hacs.json")["name"] == _json(COMPONENT / "manifest.json")["name"]


def test_manifest_basics():
    manifest = _json(COMPONENT / "manifest.json")
    assert manifest["domain"] == "oupes_mega_wifi"
    assert manifest.get("codeowners") and manifest.get("version")
    assert manifest.get("integration_type") and manifest.get("config_flow") is True


def test_strings_and_english_translation_agree():
    def keys(node, prefix=""):
        if isinstance(node, dict):
            for k, v in node.items():
                yield from keys(v, f"{prefix}.{k}")
        else:
            yield prefix
    strings = set(keys(_json(COMPONENT / "strings.json")))
    english = set(keys(_json(COMPONENT / "translations" / "en.json")))
    assert strings == english, f"only in strings.json: {sorted(strings - english)[:5]}; only in en.json: {sorted(english - strings)[:5]}"


if __name__ == "__main__":
    run(globals())
