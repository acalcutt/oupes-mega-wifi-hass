"""Load one of the integration's standard-library-only modules without Home Assistant.

The package's __init__ imports homeassistant, so `import custom_components.oupes_mega_wifi.x`
needs HA installed. const.py and telemetry.py don't, so the tests load those files directly.
"""
from __future__ import annotations

import importlib.util
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
COMPONENT = ROOT / "custom_components" / "oupes_mega_wifi"


def load(name: str):
    spec = importlib.util.spec_from_file_location(f"oupes_mega_wifi_{name}", COMPONENT / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def source(name: str) -> str:
    return (COMPONENT / f"{name}.py").read_text(encoding="utf-8")


def run(namespace: dict) -> None:
    """The standalone runner: every test_* in the module, PASS/FAIL, exit 1 on a failure."""
    import sys

    failed = 0
    for name, fn in sorted(namespace.items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print(f"  PASS  {name}")
            except AssertionError as exc:
                failed += 1
                print("  FAIL  " + name + chr(10) + "        " + str(exc))
    print("some tests failed" if failed else "all tests passed")
    sys.exit(1 if failed else 0)
