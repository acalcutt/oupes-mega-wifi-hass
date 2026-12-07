"""Telemetry rules found over Bluetooth in oupes-mega-ble-hass, which apply to the same attributes here.

* Grid input (22) is signed: a Mega 2 Pro exporting in EPS mode sent 4,294,967,196 (-100 W).
* dpid 101 = 0 arrives before any pack answers; it made an "External Battery 0" entity set.
* A pack's entities appear once that slot carries data, not when dpid 101 merely names it.
* dpid 51 arrived as 167772160 on a Guardian V2; the count falls back to the packs that reported.
"""
from __future__ import annotations

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _load import load, run, source  # noqa: E402

T = load("telemetry")


def test_grid_input_is_signed():
    assert T.signed_value(22, 4_294_967_196) == -100
    assert T.signed_value(22, 250) == 250


def test_other_inputs_stay_unsigned():
    assert T.signed_value(21, 4_294_967_196) == 4_294_967_196
    assert T.signed_value(23, 4_294_967_196) == 4_294_967_196


def test_pack_slots_are_one_to_eight():
    assert [s for s in range(-1, 11) if T.valid_pack_slot(s)] == list(range(1, 9))


def test_expansion_count_only_when_possible():
    assert T.sane_expansion_count(2) == 2
    assert T.sane_expansion_count(0) == 0
    assert T.sane_expansion_count(167_772_160) is None
    assert T.sane_expansion_count(None) is None
    assert T.sane_expansion_count(True) is None


def test_reporting_pack_count():
    assert T.reporting_pack_count({1: {79: 90}, 2: {79: 88}}) == 2
    assert T.reporting_pack_count({1: {79: 90}, 2: {}}) == 1
    assert T.reporting_pack_count({0: {79: 90}}) is None
    assert T.reporting_pack_count({}) is None


def test_the_coordinator_uses_the_rules():
    src = source("coordinator")
    assert "valid_pack_slot(val)" in src and "signed_value(attr, val)" in src
    assert "self._ext_batteries[val] = {}" not in src, "dpid 101 alone must not create a pack slot"


def test_the_pack_count_sensor_uses_the_rules():
    src = source("sensor")
    assert "sane_expansion_count(raw)" in src and "reporting_pack_count(" in src


if __name__ == "__main__":
    run(globals())
