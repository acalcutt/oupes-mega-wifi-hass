"""The model catalog: names match oupes-mega-ble-hass, and every series has its settings set."""
from __future__ import annotations

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _load import load, run  # noqa: E402

C = load("const")


def test_ltqmdj_is_the_mega_2_pro():
    """The app's catalog lists it as "HP2500 (MEGA2PRO)"; owners know it as the Mega 2 Pro."""
    assert C.MODEL_CATALOG["LtQmdj"] == ("Mega 2 Pro", "guardian")


def test_every_series_has_settings():
    series = {s for _, s in C.MODEL_CATALOG.values()}
    assert series <= set(C.SERIES_SETTINGS), series - set(C.SERIES_SETTINGS)


def test_product_ids_from_the_app_are_known():
    for pid in ("ZQMTK5", "6DTHtk", "xieIXN", "mix0yI", "MM6KoE", "Zr1sys", "l3UwNs", "n7xO5X",
                "FpDHkX", "TmkCKn"):
        assert pid in C.MODEL_CATALOG, pid


def test_unknown_product_falls_back():
    assert C.model_name_from_product_id("nope") == "Power Station"
    assert C.series_from_product_id(None) == "unknown"


if __name__ == "__main__":
    run(globals())
