"""The release pipeline, as in oupes-mega-ble-hass: a merged bump PR releases, and nothing ships unrecorded.

HACS offers GitHub *releases* as versions, and a bare tag isn't one (the BLE repo shipped v1.4.6 and
v1.4.7 as tags nobody got). release.yml makes the tag and the release together when a bump PR is
merged. The checks below keep that wiring in place, keep CHANGELOG.md and the tags in step, and refuse
integration code that changed after the newest tag with nothing under '## master' to release it.
"""
from __future__ import annotations

import json
import pathlib
import re
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _load import ROOT, run  # noqa: E402

WORKFLOWS = ROOT / ".github" / "workflows"
CHANGELOG = ROOT / "CHANGELOG.md"
MANIFEST = ROOT / "custom_components" / "oupes_mega_wifi" / "manifest.json"


def _git(*args: str) -> str | None:
    try:
        out = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.SubprocessError):
        return None
    return out.stdout.strip() if out.returncode == 0 else None


def _version() -> str:
    return json.loads(MANIFEST.read_text(encoding="utf-8"))["version"]


def _master_entries() -> list[str]:
    text = CHANGELOG.read_text(encoding="utf-8")
    section = text.split("\n## master", 1)
    if len(section) < 2:
        return []
    body = section[1].split("\n## ", 1)[0]
    return [line for line in body.splitlines()
            if line.lstrip().startswith(("*", "-")) and "Add new stuff here" not in line]


def test_release_workflow_runs_on_main_and_makes_the_tag():
    text = (WORKFLOWS / "release.yml").read_text(encoding="utf-8")
    assert re.search(r"^\s*branches:\s*\[\s*main\s*\]", text, re.M)
    assert "tag: v" in text and "/releases/tags/" in text, "it must make the tag, and skip an existing release"
    assert re.search(r"^\s*contents:\s*write\s*$", text, re.M)


def test_bump_workflow_opens_the_pull_request():
    text = (WORKFLOWS / "bump-version.yml").read_text(encoding="utf-8")
    assert "bump_version.py" in text and "create-pull-request" in text


def test_the_manifest_version_has_a_changelog_section():
    version = _version()
    assert re.search(rf"^## {re.escape(version)}( -|$)", CHANGELOG.read_text(encoding="utf-8"), re.M), (
        f"manifest says {version} but CHANGELOG.md has no '## {version}' section"
    )


def test_changelog_and_tags_agree():
    """Every tag has a section, and every section but the manifest's own (waiting for its merge) has a tag."""
    out = _git("tag", "--list", "v*")
    if out is None:
        return  # no git here
    entries = set(re.findall(r"^## (\d+\.\d+\.\d+)(?: -|$)", CHANGELOG.read_text(encoding="utf-8"), re.M))
    tags = {t.removeprefix("v") for t in out.split() if re.fullmatch(r"v\d+\.\d+\.\d+", t)}
    here = tuple(int(p) for p in _version().split("."))
    entries = {e for e in entries if tuple(int(p) for p in e.split(".")) <= here}
    tags = {t for t in tags if tuple(int(p) for p in t.split(".")) <= here}
    assert not tags - entries, f"tags with no CHANGELOG section: {sorted(tags - entries)}"
    assert not entries - tags - {_version()}, f"sections never released: {sorted(entries - tags - {_version()})}"


def test_changed_code_is_recorded_for_the_next_release():
    newest = _git("describe", "--tags", "--abbrev=0")
    if not newest:
        return  # no tags yet: nothing to compare against
    changed = [p for p in (_git("diff", "--name-only", f"{newest}..HEAD", "--", "custom_components") or "").splitlines()
               if p.strip() and not p.lower().endswith(".md")]
    if not changed:
        return
    assert _version() != newest.lstrip("v") or _master_entries(), (
        f"{len(changed)} file(s) under custom_components/ changed after {newest} with nothing under "
        f"'## master' in CHANGELOG.md. Add a line for the change. Changed: {', '.join(changed[:5])}"
    )


if __name__ == "__main__":
    run(globals())
