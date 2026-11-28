from __future__ import annotations

from ..inverter_def import (
    ComputedRegisterDef,
    InverterDef,
    NumberRegisterDef,
    RegisterDef,
    SelectRegisterDef,
    SwitchRegisterDef,
    TimeRegisterDef,
)

INVERTER = InverterDef(
    key="deye_sun6k_sg05lp1",
    name="Deye SUN-6K-SG05LP1 (Single Phase)",
    manufacturer="Deye",
    model="SUN-6K-SG05LP1",
    temp_registers={90},  # Температура DC
    registers=[
        # Справжні LP1-регістри для однофазників Deye:
        RegisterDef(
            "Inverter Temperature", 90, "°C", 0.1, "int16", "temperature", "measurement", "mdi:thermometer"
        ),
        RegisterDef("Battery Voltage", 183, "V", 0.01, "uint16", "voltage", "measurement", "mdi:flash"),
        RegisterDef("Battery SOC", 184, "%", 1, "uint16", "battery", "measurement", "mdi:battery"),
        RegisterDef("Battery Power", 190, "W", 1, "int16", "power", "measurement", "mdi:battery-charging"),
        RegisterDef("Battery Current", 191, "A", 0.01, "int16", "current", "measurement", "mdi:current-dc"),
        RegisterDef("Grid Voltage L1", 150, "V", 0.1, "uint16", "voltage", "measurement", "mdi:flash"),
        RegisterDef("Grid Frequency", 79, "Hz", 0.01, "uint16", "frequency", "measurement", "mdi:sine-wave"),
        RegisterDef("Grid Power", 169, "W", 1, "int16", "power", "measurement", "mdi:transmission-tower"),
        RegisterDef("Grid CT Power", 172, "W", 1, "int16", "power", "measurement", "mdi:transmission-tower"),
        RegisterDef("Load Power", 178, "W", 1, "uint16", "power", "measurement", "mdi:home-lightning-bolt"),
        RegisterDef("PV1 Power", 186, "W", 1, "uint16", "power", "measurement", "mdi:solar-power"),
        RegisterDef("PV2 Power", 187, "W", 1, "uint16", "power", "measurement", "mdi:solar-power"),
        RegisterDef("PV1 Voltage", 109, "V", 0.1, "uint16", "voltage", "measurement", "mdi:flash"),
        RegisterDef("PV2 Voltage", 111, "V", 0.1, "uint16", "voltage", "measurement", "mdi:flash"),
        RegisterDef(
            "Daily PV Energy",
            108,
            "kWh",
            0.1,
            "uint16",
            "energy",
            "total_increasing",
            "mdi:solar-power-variant",
        ),
        RegisterDef(
            "Daily Grid Import",
            76,
            "kWh",
            0.1,
            "uint16",
            "energy",
            "total_increasing",
            "mdi:transmission-tower-import",
        ),
        RegisterDef(
            "Daily Grid Export",
            77,
            "kWh",
            0.1,
            "uint16",
            "energy",
            "total_increasing",
            "mdi:transmission-tower-export",
        ),
        RegisterDef(
            "Daily Battery Charge",
            70,
            "kWh",
            0.1,
            "uint16",
            "energy",
            "total_increasing",
            "mdi:battery-arrow-up",
        ),
        RegisterDef(
            "Daily Battery Discharge",
            71,
            "kWh",
            0.1,
            "uint16",
            "energy",
            "total_increasing",
            "mdi:battery-arrow-down",
        ),
        RegisterDef(
            "Daily Load Energy",
            84,
            "kWh",
            0.1,
            "uint16",
            "energy",
            "total_increasing",
            "mdi:home-lightning-bolt",
        ),
    ],
    computed_registers=[
        ComputedRegisterDef(
            name="PV Total Power",
            unit="W",
            device_class="power",
            state_class="measurement",
            icon="mdi:solar-power",
            sources=["PV1 Power", "PV2 Power"],
        ),
    ],
    number_registers=[
        NumberRegisterDef("Battery Equalization Voltage", 201, "V", 0.01, "uint16", 38.0, 63.0, 0.01, "voltage", "mdi:battery-charging-100", advanced=True),
        NumberRegisterDef("Battery Absorption Voltage", 202, "V", 0.01, "uint16", 38.0, 63.0, 0.01, "voltage", "mdi:battery-charging-90", advanced=True),
        NumberRegisterDef("Battery Float Voltage", 203, "V", 0.01, "uint16", 38.0, 63.0, 0.01, "voltage", "mdi:battery-charging-80", advanced=True),
        NumberRegisterDef("Battery Empty Voltage", 205, "V", 0.01, "uint16", 38.0, 63.0, 0.01, "voltage", "mdi:battery-outline", advanced=True),
        NumberRegisterDef("Max Charge Current", 210, "A", 1, "uint16", 0, 135, 1, "current", "mdi:battery-plus", advanced=True),
        NumberRegisterDef("Max Discharge Current", 211, "A", 1, "uint16", 0, 135, 1, "current", "mdi:battery-minus", advanced=True),
        NumberRegisterDef("Battery Shutdown SOC", 217, "%", 1, "uint16", 5, 50, 1, "battery", "mdi:battery-off", advanced=True),
        NumberRegisterDef("Battery Restart SOC", 218, "%", 1, "uint16", 10, 80, 1, "battery", "mdi:battery-sync", advanced=True),
        NumberRegisterDef("Battery Low SOC", 219, "%", 1, "uint16", 5, 50, 1, "battery", "mdi:battery-alert", advanced=True),
        NumberRegisterDef("Battery Shutdown Voltage", 220, "V", 0.01, "uint16", 38.0, 63.0, 0.01, "voltage", "mdi:battery-off-outline", advanced=True),
        NumberRegisterDef("Battery Restart Voltage", 221, "V", 0.01, "uint16", 38.0, 63.0, 0.01, "voltage", "mdi:battery-sync", advanced=True),
        NumberRegisterDef("Battery Low Voltage", 222, "V", 0.01, "uint16", 38.0, 63.0, 0.01, "voltage", "mdi:battery-alert-variant-outline", advanced=True),
        NumberRegisterDef("Grid Charge Current", 230, "A", 1, "uint16", 0, 135, 1, "current", "mdi:transmission-tower-import"),
        NumberRegisterDef("Max Sell Power", 247, "W", 1, "uint16", 0, 6600, 50, "power", "mdi:transmission-tower-export", advanced=True),
        NumberRegisterDef("TOU Program 1 Power", 256, "W", 1, "uint16", 0, 6000, 50, "power", "mdi:flash"),
        NumberRegisterDef("TOU Program 2 Power", 257, "W", 1, "uint16", 0, 6000, 50, "power", "mdi:flash"),
        NumberRegisterDef("TOU Program 3 Power", 258, "W", 1, "uint16", 0, 6000, 50, "power", "mdi:flash"),
        NumberRegisterDef("TOU Program 4 Power", 259, "W", 1, "uint16", 0, 6000, 50, "power", "mdi:flash"),
        NumberRegisterDef("TOU Program 5 Power", 260, "W", 1, "uint16", 0, 6000, 50, "power", "mdi:flash"),
        NumberRegisterDef("TOU Program 6 Power", 261, "W", 1, "uint16", 0, 6000, 50, "power", "mdi:flash"),
        NumberRegisterDef("TOU Program 1 Target Voltage", 262, "V", 0.01, "uint16", 38.0, 63.0, 0.01, "voltage", "mdi:battery-charging", advanced=True),
        NumberRegisterDef("TOU Program 2 Target Voltage", 263, "V", 0.01, "uint16", 38.0, 63.0, 0.01, "voltage", "mdi:battery-charging", advanced=True),
        NumberRegisterDef("TOU Program 3 Target Voltage", 264, "V", 0.01, "uint16", 38.0, 63.0, 0.01, "voltage", "mdi:battery-charging", advanced=True),
        NumberRegisterDef("TOU Program 4 Target Voltage", 265, "V", 0.01, "uint16", 38.0, 63.0, 0.01, "voltage", "mdi:battery-charging", advanced=True),
        NumberRegisterDef("TOU Program 5 Target Voltage", 266, "V", 0.01, "uint16", 38.0, 63.0, 0.01, "voltage", "mdi:battery-charging", advanced=True),
        NumberRegisterDef("TOU Program 6 Target Voltage", 267, "V", 0.01, "uint16", 38.0, 63.0, 0.01, "voltage", "mdi:battery-charging", advanced=True),
        NumberRegisterDef("TOU Program 1 Target SOC", 268, "%", 1, "uint16", 10, 100, 1, "battery", "mdi:battery-charging-high"),
        NumberRegisterDef("TOU Program 2 Target SOC", 269, "%", 1, "uint16", 10, 100, 1, "battery", "mdi:battery-charging-high"),
        NumberRegisterDef("TOU Program 3 Target SOC", 270, "%", 1, "uint16", 10, 100, 1, "battery", "mdi:battery-charging-high"),
        NumberRegisterDef("TOU Program 4 Target SOC", 271, "%", 1, "uint16", 10, 100, 1, "battery", "mdi:battery-charging-high"),
        NumberRegisterDef("TOU Program 5 Target SOC", 272, "%", 1, "uint16", 10, 100, 1, "battery", "mdi:battery-charging-high"),
        NumberRegisterDef("TOU Program 6 Target SOC", 273, "%", 1, "uint16", 10, 100, 1, "battery", "mdi:battery-charging-high"),
    ],
    switch_registers=[
        SwitchRegisterDef("Grid Charge", 232, "mdi:transmission-tower-import"),
        SwitchRegisterDef("Solar Sell", 245, "mdi:solar-power", advanced=True),
        SwitchRegisterDef("Time of Use", 248, "mdi:clock-outline", bit_mask=1),
        SwitchRegisterDef("TOU Program 1 Grid Charge", 274, "mdi:transmission-tower-import", bit_mask=1),
        SwitchRegisterDef("TOU Program 2 Grid Charge", 275, "mdi:transmission-tower-import", bit_mask=1),
        SwitchRegisterDef("TOU Program 3 Grid Charge", 276, "mdi:transmission-tower-import", bit_mask=1),
        SwitchRegisterDef("TOU Program 4 Grid Charge", 277, "mdi:transmission-tower-import", bit_mask=1),
        SwitchRegisterDef("TOU Program 5 Grid Charge", 278, "mdi:transmission-tower-import", bit_mask=1),
        SwitchRegisterDef("TOU Program 6 Grid Charge", 279, "mdi:transmission-tower-import", bit_mask=1),
    ],
    select_registers=[
        SelectRegisterDef(
            "Energy Pattern",
            243,
            {0: "Battery First", 1: "Load First"},
            "mdi:lightning-bolt-circle",
            advanced=True,
        ),
        SelectRegisterDef(
            "Work Mode",
            244,
            {0: "Selling First", 1: "Zero Export to Load", 2: "Zero Export to CT"},
            "mdi:cog",
            advanced=True,
        ),
    ],
    time_registers=[
        TimeRegisterDef("TOU Program 1 Start Time", 250, "mdi:clock-start"),
        TimeRegisterDef("TOU Program 2 Start Time", 251, "mdi:clock-start"),
        TimeRegisterDef("TOU Program 3 Start Time", 252, "mdi:clock-start"),
        TimeRegisterDef("TOU Program 4 Start Time", 253, "mdi:clock-start"),
        TimeRegisterDef("TOU Program 5 Start Time", 254, "mdi:clock-start"),
        TimeRegisterDef("TOU Program 6 Start Time", 255, "mdi:clock-start"),
    ],
    # Блоки читання для діапазону 0-299
    read_blocks=[
        (70, 2),  # Заряд та Розряд АКБ за сьогодні (70, 71)
        (76, 4),  # Імпорт/Експорт мережі (76, 77) та Частота мережі (79)
        (84, 1),  # Споживання будинку за сьогодні
        (90, 1),
        (108, 1),  # Генерація за сьогодні
        (109, 3),
        (150, 1),  # Grid Voltage L1 (150)
        (169, 4),
        (178, 1),
        (183, 2),
        (186, 2),
        (190, 2),
        (201, 5),  # Battery Equalization / Absorption / Float / Empty Voltage (201-205)
        (210, 2),  # Max Charge / Discharge Current (210, 211)
        (217, 6),  # Battery Shutdown / Restart / Low SOC (217-219) та Voltage (220-222)
        (230, 3),  # Grid Charge Current (230) та Grid Charge (232)
        (243, 6),  # Energy Pattern, Work Mode, Solar Sell, Max Sell Power, TOU (243-248)
        (250, 6),  # TOU Program 1-6 Start Time (250-255)
        (256, 6),  # TOU Program 1-6 Power (256-261)
        (262, 6),  # TOU Program 1-6 Target Voltage (262-267)
        (268, 12),  # TOU Program 1-6 Target SOC та Grid Charge (268-279)
    ],
)
