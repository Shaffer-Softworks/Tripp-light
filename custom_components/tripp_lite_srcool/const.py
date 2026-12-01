DOMAIN = 'tripp_lite_srcool'
DEFAULT_PORT = 23
SCAN_INTERVAL = 60
DIAGNOSTICS_REFRESH_INTERVAL = 3600

# Fetched from telnet menu 5; preserved between hourly refreshes.
DIAGNOSTIC_KEYS = frozenset({
    'os',
    'agent_type',
    'mac_address',
    'card_serial_number',
    'driver_version',
    'engine_version',
    'driver_file_status',
})

# Redundant with the Dehumidify Mode switch; hidden unless diagnostics shown.
DIAGNOSTIC_ENTITY_KEYS = frozenset({
    'dehumidifying_status',
})

# Suffix of each platform unique_id ({prefix}_{suffix}). Longest match
# wins so port_mode is not read as mode, and device_type is not read as type.
ENTITY_UNIQUE_SUFFIXES = frozenset({
    'device_name',
    'location',
    'region',
    'vendor',
    'product',
    'protocol',
    'date_installed',
    'state',
    'type',
    'port_mode',
    'port_name',
    'serial_number',
    'asset_tag',
    'water_status',
    'quiet_mode',
    'auto_fan',
    'fan',
    'mode',
    'current_temp',
    'target_temp',
    'dehumidifying_status',
    'units',
    'os',
    'agent_type',
    'mac_address',
    'card_serial_number',
    'driver_version',
    'engine_version',
    'driver_file_status',
    'water_full',
    'dehumidifying',
})
