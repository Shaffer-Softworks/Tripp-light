"""Shared device registry info for SRCOOL entities."""
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.device_registry import CONNECTION_NETWORK_MAC
from homeassistant.helpers.entity import DeviceInfo

from .const import DOMAIN, ENTITY_UNIQUE_SUFFIXES


def _manufacturer(vendor: str | None) -> str | None:
    if not vendor:
        return None
    if vendor.lower().replace(" ", "") == "tripplite":
        return "Tripp Lite"
    return vendor


def _sw_version(data: dict) -> str | None:
    for key in ("driver_version", "engine_version"):
        version = data.get(key)
        if version:
            return version
    return None


def _serial_number(data: dict) -> str | None:
    serial = data.get("serial_number")
    if not serial or not serial.strip("0"):
        return None
    return serial


def _device_name(data: dict) -> str:
    name = data.get("device_name")
    product = data.get("product")
    if name and not name.startswith("Device "):
        return name
    if product:
        return product
    return "Tripp Lite SRCOOL"


def entity_id_base(coordinator) -> str:
    """Return the unique_id prefix frozen at setup.

    ``async_setup_entry`` sets ``srcool_unique_id_base`` from the entity
    registry so a later poll that gains or loses ``port_name`` cannot
    create a second set of entities. If setup has not frozen a prefix,
    prefer ``port_name``, otherwise the config entry id. Never a
    sentinel like ``unknown_port``.
    """
    frozen = getattr(coordinator, "srcool_unique_id_base", None)
    if isinstance(frozen, str) and frozen:
        return frozen
    data = coordinator.data or {}
    return data.get("port_name") or coordinator.config_entry.entry_id


def unique_id_prefix(unique_id: str | None) -> str | None:
    """Return the prefix of a platform unique_id with a known suffix."""
    if not unique_id:
        return None
    for suffix in sorted(ENTITY_UNIQUE_SUFFIXES, key=len, reverse=True):
        token = f"_{suffix}"
        if unique_id.endswith(token) and len(unique_id) > len(token):
            return unique_id[: -len(token)]
    return None


def choose_entity_id_base(
    entry_id: str,
    port_name: str | None,
    existing_prefixes: set[str],
) -> str:
    """Pick one unique_id prefix and keep it.

    An existing port-based prefix wins over the config entry id. Using
    the entry id whenever ``port_name`` was missing created a second
    entity set beside the original ``/com/1_*`` entities.
    """
    if port_name and port_name in existing_prefixes:
        return port_name
    others = existing_prefixes - {entry_id}
    if len(others) == 1:
        return next(iter(others))
    if entry_id in existing_prefixes:
        return entry_id
    if port_name:
        return port_name
    return entry_id


def registry_unique_id_prefixes(hass, entry_id: str) -> set[str]:
    """Prefixes already registered for this config entry."""
    registry = er.async_get(hass)
    prefixes: set[str] = set()
    for entity in registry.entities.values():
        if entity.config_entry_id != entry_id:
            continue
        if entity.platform != DOMAIN:
            continue
        prefix = unique_id_prefix(entity.unique_id)
        if prefix:
            prefixes.add(prefix)
    return prefixes


def prune_duplicate_entities(hass, entry_id: str, chosen: str) -> list[str]:
    """Remove registry rows whose unique_id prefix is not ``chosen``."""
    registry = er.async_get(hass)
    removed: list[str] = []
    for entity in list(registry.entities.values()):
        if entity.config_entry_id != entry_id:
            continue
        if entity.platform != DOMAIN:
            continue
        prefix = unique_id_prefix(entity.unique_id)
        if prefix is None or prefix == chosen:
            continue
        registry.async_remove(entity.entity_id)
        removed.append(entity.entity_id)
    return removed


def build_device_info(coordinator) -> DeviceInfo:
    """Build DeviceInfo from coordinator data and config entry.

    Device identifiers always use the config entry id so the registry
    identity does not change when telnet fields (e.g. port_name) appear
    after the first poll. MAC is attached as a connection so HA can merge
    older devices that used port-based identifiers.
    """
    data = coordinator.data or {}
    entry = coordinator.config_entry

    connections: set[tuple[str, str]] = set()
    mac = data.get("mac_address")
    if mac:
        connections.add((CONNECTION_NETWORK_MAC, mac.upper()))

    host = entry.data.get("host")
    config_url = f"http://{host}" if host else None

    return DeviceInfo(
        identifiers={(DOMAIN, entry.entry_id)},
        name=_device_name(data),
        manufacturer=_manufacturer(data.get("vendor")),
        model=data.get("product"),
        sw_version=_sw_version(data),
        serial_number=_serial_number(data),
        configuration_url=config_url,
        connections=connections or None,
    )
