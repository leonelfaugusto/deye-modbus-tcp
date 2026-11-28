from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import DeyeModbusCoordinator
from .inverter_def import SelectRegisterDef


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: DeyeModbusCoordinator = hass.data[DOMAIN][entry.entry_id]
    inv = coordinator.inverter
    if not inv.select_registers:
        return

    if not coordinator.advanced_enabled:
        ent_reg = er.async_get(hass)
        for reg in inv.select_registers:
            if reg.advanced:
                uid = f"{entry.entry_id}_select_{reg.name.lower().replace(' ', '_')}"
                if entity_id := ent_reg.async_get_entity_id("select", DOMAIN, uid):
                    ent_reg.async_remove(entity_id)

    async_add_entities(
        DeyeModbusSelect(coordinator, entry, reg)
        for reg in inv.select_registers
        if not reg.advanced or coordinator.advanced_enabled
    )


class DeyeModbusSelect(CoordinatorEntity[DeyeModbusCoordinator], SelectEntity):
    def __init__(
        self,
        coordinator: DeyeModbusCoordinator,
        entry: ConfigEntry,
        reg: SelectRegisterDef,
    ) -> None:
        super().__init__(coordinator)
        inv = coordinator.inverter

        self._reg = reg
        self._reverse_options = {label: raw for raw, label in reg.options.items()}
        self._attr_name = f"Deye {reg.name}"
        self._attr_unique_id = f"{entry.entry_id}_select_{reg.name.lower().replace(' ', '_')}"
        self._attr_options = list(reg.options.values())
        self._attr_icon = reg.icon
        self._attr_entity_category = EntityCategory.CONFIG
        self._attr_device_info = coordinator.get_device_info(entry.entry_id, reg.advanced)

    @property
    def current_option(self) -> str | None:
        if self.coordinator.data is None:
            return None
        return self.coordinator.data.get(self._reg.name)

    async def async_select_option(self, option: str) -> None:
        raw = self._reverse_options.get(option)
        if raw is None:
            raise ValueError(f"Invalid option '{option}' for {self._reg.name}")
        await self.coordinator.async_write_register(self._reg.address, raw)