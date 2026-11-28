from __future__ import annotations

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo, EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import DeyeModbusCoordinator
from .inverter_def import SwitchRegisterDef


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: DeyeModbusCoordinator = hass.data[DOMAIN][entry.entry_id]
    inv = coordinator.inverter
    if not inv.switch_registers:
        return
    async_add_entities(
        DeyeModbusSwitch(coordinator, entry, reg) for reg in inv.switch_registers
    )


class DeyeModbusSwitch(CoordinatorEntity[DeyeModbusCoordinator], SwitchEntity):
    def __init__(
        self,
        coordinator: DeyeModbusCoordinator,
        entry: ConfigEntry,
        reg: SwitchRegisterDef,
    ) -> None:
        super().__init__(coordinator)
        inv = coordinator.inverter

        self._reg = reg
        self._attr_name = f"Deye {reg.name}"
        self._attr_unique_id = f"{entry.entry_id}_switch_{reg.name.lower().replace(' ', '_')}"
        self._attr_icon = reg.icon
        self._attr_entity_category = EntityCategory.CONFIG
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=f"{inv.manufacturer} Inverter",
            manufacturer=inv.manufacturer,
            model=inv.model,
            configuration_url=f"http://{coordinator.host}",
        )

    @property
    def is_on(self) -> bool | None:
        if self.coordinator.data is None:
            return None
        return self.coordinator.data.get(self._reg.name)

    async def async_turn_on(self, **kwargs) -> None:
        if self._reg.bit_mask is not None:
            await self.coordinator.async_write_bit(self._reg.address, self._reg.bit_mask, True)
        else:
            await self.coordinator.async_write_register(self._reg.address, self._reg.on_value)

    async def async_turn_off(self, **kwargs) -> None:
        if self._reg.bit_mask is not None:
            await self.coordinator.async_write_bit(self._reg.address, self._reg.bit_mask, False)
        else:
            await self.coordinator.async_write_register(self._reg.address, self._reg.off_value)