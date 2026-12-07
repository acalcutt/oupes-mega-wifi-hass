"""Value rules for cmd=10 telemetry, shared with the BLE integration (oupes-mega-ble-hass).

Standard library only, so the tests can load it without Home Assistant. Each rule was found on a
live station over Bluetooth; the station's JSON carries the same attribute ids and values.
"""
from __future__ import annotations

# Attributes that can be negative. Grid input (22) goes negative while a Mega 2 Pro exports in EPS
# mode: it arrived as 4,294,967,196 (2^32 - 100, i.e. -100 W). Total input (21) and solar (23) stay
# unsigned on purpose: a value near 4.29e9 there would be a different bug worth seeing.
SIGNED_ATTRS: frozenset[int] = frozenset({22})

# Expansion-pack slots are numbered 1-8. The firmware sends dpid 101 = 0 before any pack answers,
# which used to create a whole "External Battery 0" entity set that never had data.
PACK_SLOTS = range(1, 9)


def signed_value(attr: int, value: int) -> int:
    """The attribute's value, sign-extended from 32 bits for the attributes that can go negative."""
    if attr in SIGNED_ATTRS and 0x80000000 <= value <= 0xFFFFFFFF:
        return value - 0x100000000
    return value


def valid_pack_slot(value: int) -> bool:
    """Whether a dpid 101 value names a real expansion-pack slot."""
    return value in PACK_SLOTS


def sane_expansion_count(raw) -> int | None:
    """dpid 51 when it is a possible pack count (0-8), else None.

    A Guardian V2 sent 167772160 (0x0A000000, field-layout garbage); the count falls back to the
    packs that reported instead of showing that.
    """
    if isinstance(raw, bool) or not isinstance(raw, int):
        return None
    return raw if 0 <= raw <= 8 else None


def reporting_pack_count(ext_batteries: dict | None) -> int | None:
    """How many pack slots have carried data, or None when none has."""
    if not ext_batteries:
        return None
    count = sum(1 for slot, values in ext_batteries.items() if valid_pack_slot(slot) and values)
    return count or None
