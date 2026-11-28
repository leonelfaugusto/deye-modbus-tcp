from __future__ import annotations

from homeassistant.components.number import NumberDeviceClass, NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import DeyeModbusCoordinator
from .inverter_def import NumberRegisterDef

_NUMBER_DEVICE_CLASS_MAP = {
    "current": NumberDeviceClass.CURRENT,
    "power": NumberDeviceClass.POWER,
    "battery": NumberDeviceClass.BATTERY,
    "voltage": NumberDeviceClass.VOLTAGE,
}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: DeyeModbusCoordinator = hass.data[DOMAIN][entry.entry_id]
    inv = coordinator.inverter
    if not inv.number_registers:
        return

    if not coordinator.advanced_enabled:
        ent_reg = er.async_get(hass)
        for reg in inv.number_registers:
            if reg.advanced:
                uid = f"{entry.entry_id}_number_{reg.name.lower().replace(' ', '_')}"
                if entity_id := ent_reg.async_get_entity_id("number", DOMAIN, uid):
                    ent_reg.async_remove(entity_id)

    async_add_entities(
        DeyeModbusNumber(coordinator, entry, reg)
        for reg in inv.number_registers
        if not reg.advanced or coordinator.advanced_enabled
    )


class DeyeModbusNumber(CoordinatorEntity[DeyeModbusCoordinator], NumberEntity):
    def __init__(
        self,
        coordinator: DeyeModbusCoordinator,
        entry: ConfigEntry,
        reg: NumberRegisterDef,
    ) -> None:
        super().__init__(coordinator)

        self._reg = reg
        self._attr_name = f"Deye {reg.name}"
        self._attr_unique_id = f"{entry.entry_id}_number_{reg.name.lower().replace(' ', '_')}"
        self._attr_native_unit_of_measurement = reg.unit or None
        self._attr_native_min_value = reg.min_value
        self._attr_native_max_value = reg.max_value
        self._attr_native_step = reg.step
        self._attr_mode = NumberMode.BOX
        self._attr_icon = reg.icon
        self._attr_entity_category = EntityCategory.CONFIG
        self._attr_device_class = (
            _NUMBER_DEVICE_CLASS_MAP.get(reg.device_class) if reg.device_class else None
        )
        self._attr_device_info = coordinator.get_device_info(entry.entry_id, reg.advanced)

    @property
    def native_value(self):
        if self.coordinator.data is None:
            return None
        return self.coordinator.data.get(self._reg.name)

    async def async_set_native_value(self, value: float) -> None:
        raw = round(value / self._reg.scale)
        if self._reg.dtype == "int16" and raw < 0:
            raw &= 0xFFFF
        await self.coordinator.async_write_register(self._reg.address, raw)
