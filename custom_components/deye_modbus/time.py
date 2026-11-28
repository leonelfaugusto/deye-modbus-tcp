from __future__ import annotations

from datetime import time

from homeassistant.components.time import TimeEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import DeyeModbusCoordinator
from .inverter_def import TimeRegisterDef


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: DeyeModbusCoordinator = hass.data[DOMAIN][entry.entry_id]
    inv = coordinator.inverter
    if not inv.time_registers:
        return

    if not coordinator.advanced_enabled:
        ent_reg = er.async_get(hass)
        for reg in inv.time_registers:
            if reg.advanced:
                uid = f"{entry.entry_id}_time_{reg.name.lower().replace(' ', '_')}"
                if entity_id := ent_reg.async_get_entity_id("time", DOMAIN, uid):
                    ent_reg.async_remove(entity_id)

    async_add_entities(
        DeyeModbusTime(coordinator, entry, reg)
        for reg in inv.time_registers
        if not reg.advanced or coordinator.advanced_enabled
    )


class DeyeModbusTime(CoordinatorEntity[DeyeModbusCoordinator], TimeEntity):
    def __init__(
        self,
        coordinator: DeyeModbusCoordinator,
        entry: ConfigEntry,
        reg: TimeRegisterDef,
    ) -> None:
        super().__init__(coordinator)
        inv = coordinator.inverter

        self._reg = reg
        self._attr_name = f"Deye {reg.name}"
        self._attr_unique_id = f"{entry.entry_id}_time_{reg.name.lower().replace(' ', '_')}"
        self._attr_icon = reg.icon
        self._attr_entity_category = EntityCategory.CONFIG
        self._attr_device_info = coordinator.get_device_info(entry.entry_id, reg.advanced)

    @property
    def native_value(self) -> time | None:
        if self.coordinator.data is None:
            return None
        return self.coordinator.data.get(self._reg.name)

    async def async_set_value(self, value: time) -> None:
        raw = value.hour * 100 + value.minute
        await self.coordinator.async_write_register(self._reg.address, raw)