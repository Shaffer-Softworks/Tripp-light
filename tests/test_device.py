"""Tests for stable device identifiers and entity unique_id base."""
from types import SimpleNamespace

from custom_components.tripp_lite_srcool.const import DOMAIN
from custom_components.tripp_lite_srcool.device import (build_device_info,
                                                        choose_entity_id_base,
                                                        entity_id_base,
                                                        unique_id_prefix)


def _coordinator(data: dict | None, entry_id: str = "entry123"):
    entry = SimpleNamespace(entry_id=entry_id, data={"host": "10.10.0.61"})
    return SimpleNamespace(data=data, config_entry=entry)


def test_entity_id_base_prefers_port_name():
    coordinator = _coordinator({"port_name": "/com/1"})
    assert entity_id_base(coordinator) == "/com/1"


def test_entity_id_base_falls_back_to_entry_id():
    coordinator = _coordinator({})
    assert entity_id_base(coordinator) == "entry123"


def test_entity_id_base_never_unknown_port():
    coordinator = _coordinator(None)
    assert entity_id_base(coordinator) == "entry123"
    assert "unknown" not in entity_id_base(coordinator)


def test_device_info_identifier_stable_when_port_appears():
    empty = _coordinator({})
    filled = _coordinator(
        {
            "port_name": "/com/1",
            "product": "SR(X)COOL12K",
            "vendor": "TrippLite",
            "mac_address": "00:40:9d:43:35:97",
        }
    )
    assert build_device_info(empty)["identifiers"] == {(DOMAIN, "entry123")}
    assert build_device_info(filled)["identifiers"] == {(DOMAIN, "entry123")}


def test_device_info_adds_mac_connection():
    coordinator = _coordinator({"mac_address": "00:40:9d:43:35:97"})
    info = build_device_info(coordinator)
    assert ("mac", "00:40:9D:43:35:97") in info["connections"]


def test_entity_id_base_frozen_semantics():
    """A prefix stored at setup wins over a later port_name."""
    coordinator = _coordinator({"port_name": "/com/1"})
    coordinator.srcool_unique_id_base = "entry123"
    assert entity_id_base(coordinator) == "entry123"


def test_unique_id_prefix_keeps_compound_suffixes():
    entry = "01KV8XEFF3P8V6248X7CAHHVB8"
    assert unique_id_prefix("/com/1_port_mode") == "/com/1"
    assert unique_id_prefix("/com/1_type") == "/com/1"
    assert unique_id_prefix("/com/1_agent_type") == "/com/1"
    assert unique_id_prefix("/com/1_mode") == "/com/1"
    assert unique_id_prefix("/com/1_quiet_mode") == "/com/1"
    assert unique_id_prefix("/com/1_dehumidifying_status") == "/com/1"
    assert unique_id_prefix("/com/1_dehumidifying") == "/com/1"
    assert unique_id_prefix(f"{entry}_fan") == entry
    assert unique_id_prefix(f"{entry}_port_mode") == entry
    assert unique_id_prefix(f"tripp_lite_srcool_{entry}") is None


def test_choose_entity_id_base_keeps_port_when_both_exist():
    entry = "entry123"
    prefixes = {"/com/1", entry}
    assert choose_entity_id_base(entry, "/com/1", prefixes) == "/com/1"
    assert choose_entity_id_base(entry, None, prefixes) == "/com/1"


def test_choose_entity_id_base_does_not_fork_entry_id_entities():
    entry = "entry123"
    assert choose_entity_id_base(entry, "/com/1", {entry}) == entry
    assert choose_entity_id_base(entry, None, {"/com/1"}) == "/com/1"
    assert choose_entity_id_base(entry, "/com/1", set()) == "/com/1"
    assert choose_entity_id_base(entry, None, set()) == entry
