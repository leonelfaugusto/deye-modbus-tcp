from __future__ import annotations

import asyncio
from datetime import time, timedelta
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from pymodbus.client import AsyncModbusTcpClient
from pymodbus.exceptions import ModbusException

from .const import (
    CONF_ADVANCED,
    CONF_HOST,
    CONF_INVERTER,
    CONF_PORT,
    CONF_SCAN_INTERVAL,
    CONF_SLAVE,
    DEFAULT_ADVANCED,
    DEFAULT_INVERTER,
    DOMAIN,
)
from .inverter_def import InverterDef
from .inverters import INVERTERS

_LOGGER = logging.getLogger(__name__)

# Delay between consecutive block reads — gives the Waveshare bridge time to
# forward the RTU response before the next TCP request arrives.
_BLOCK_DELAY = 0.3

_DEVICE_GROUP_LABELS = {
    "battery": "Battery",
}


class DeyeModbusCoordinator(DataUpdateCoordinator):
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        # options override data — allows settings changes without re-creating entities
        opts = {**entry.data, **entry.options}
        self._host: str = opts[CONF_HOST]
        self._port: int = opts[CONF_PORT]
        self._slave: int = opts[CONF_SLAVE]
        self._inverter: InverterDef = INVERTERS[opts.get(CONF_INVERTER, DEFAULT_INVERTER)]
        self._advanced: bool = bool(opts.get(CONF_ADVANCED, DEFAULT_ADVANCED))
        self._lock = asyncio.Lock()

        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=opts[CONF_SCAN_INTERVAL]),
        )

    @property
    def inverter(self) -> InverterDef:
        return self._inverter

    @property
    def host(self) -> str:
        return self._host

    @property
    def advanced_enabled(self) -> bool:
        return self._advanced

    def get_device_info(
        self,
        entry_id: str,
        advanced: bool = False,
        device_group: str | None = None,
    ) -> DeviceInfo:
        inv = self._inverter
        if advanced:
            return DeviceInfo(
                identifiers={(DOMAIN, f"{entry_id}_advanced")},
                name=f"{inv.manufacturer} Inverter (Advanced)",
                manufacturer=inv.manufacturer,
                model=inv.model,
                via_device=(DOMAIN, entry_id),
                configuration_url=f"http://{self._host}",
            )
        if device_group:
            label = _DEVICE_GROUP_LABELS.get(device_group, device_group.replace("_", " ").title())
            return DeviceInfo(
                identifiers={(DOMAIN, f"{entry_id}_{device_group}")},
                name=f"{inv.manufacturer} {label}",
                manufacturer=inv.manufacturer,
                model=inv.model,
                via_device=(DOMAIN, entry_id),
                configuration_url=f"http://{self._host}",
            )
        return DeviceInfo(
            identifiers={(DOMAIN, entry_id)},
            name=f"{inv.manufacturer} Inverter",
            manufacturer=inv.manufacturer,
            model=inv.model,
            configuration_url=f"http://{self._host}",
        )

    async def _async_update_data(self) -> dict:
        # Fresh TCP connection every poll cycle — avoids accumulated state in
        # the Waveshare bridge and transaction-ID conflicts between cycles.
        async with self._lock:
            client = AsyncModbusTcpClient(self._host, port=self._port)
            try:
                connected = await client.connect()
                if not connected:
                    raise UpdateFailed("Could not connect to inverter")
                return await self._read_all_blocks(client)
            except UpdateFailed:
                raise
            except Exception as err:
                raise UpdateFailed(f"Unexpected error: {err}") from err
            finally:
                client.close()

    async def async_write_register(self, address: int, value: int) -> None:
        """Write a single holding register using Modbus function 0x10."""
        async with self._lock:
            client = AsyncModbusTcpClient(self._host, port=self._port)
            try:
                connected = await client.connect()
                if not connected:
                    raise HomeAssistantError(f"Could not connect to inverter at {self._host}:{self._port}")
                result = await client.write_registers(address, [value])
                if result.isError():
                    raise HomeAssistantError(f"Failed to write register {address} (value={value}): {result}")
                await asyncio.sleep(_BLOCK_DELAY)
            except HomeAssistantError:
                raise
            except ModbusException as err:
                raise HomeAssistantError(f"Modbus error writing register {address}: {err}") from err
            finally:
                client.close()

        await self.async_request_refresh()

    async def async_write_bit(self, address: int, bit_mask: int, enabled: bool) -> None:
        """Read-modify-write a bitmask holding register using Modbus function 0x10."""
        async with self._lock:
            client = AsyncModbusTcpClient(self._host, port=self._port)
            try:
                connected = await client.connect()
                if not connected:
                    raise HomeAssistantError(f"Could not connect to inverter at {self._host}:{self._port}")
                read_res = await client.read_holding_registers(address, count=1)
                if read_res.isError():
                    raise HomeAssistantError(
                        f"Failed to read register {address} before bit update: {read_res}"
                    )
                current = read_res.registers[0]
                new_value = (current | bit_mask) if enabled else (current & ~bit_mask)
                await asyncio.sleep(_BLOCK_DELAY)

                write_res = await client.write_registers(address, [new_value])
                if write_res.isError():
                    raise HomeAssistantError(
                        f"Failed to write register {address} (value={new_value}): {write_res}"
                    )
                await asyncio.sleep(_BLOCK_DELAY)
            except HomeAssistantError:
                raise
            except ModbusException as err:
                raise HomeAssistantError(f"Modbus error updating bit on register {address}: {err}") from err
            finally:
                client.close()

        await self.async_request_refresh()

    async def _read_all_blocks(self, client: AsyncModbusTcpClient) -> dict:
        inv = self._inverter
        block_results: list = [None] * len(inv.read_blocks)

        for idx, (start, count) in enumerate(inv.read_blocks):
            try:
                result = await client.read_holding_registers(start, count=count)
                if result.isError():
                    _LOGGER.warning("Error reading block addr=%s count=%s", start, count)
                else:
                    block_results[idx] = result
            except ModbusException as err:
                _LOGGER.warning("Modbus exception on block addr=%s: %s", start, err)
            except Exception as err:
                _LOGGER.error("Unexpected error on block addr=%s: %s", start, err)
            await asyncio.sleep(_BLOCK_DELAY)

        data: dict = {}
        for reg in inv.registers:
            block_info = inv.addr_map.get(reg.address)
            if block_info is None:
                data[reg.name] = None
                continue
            block_idx, offset = block_info
            result = block_results[block_idx]
            if result is None:
                data[reg.name] = None
                continue
            raw = result.registers[offset]
            if reg.dtype == "int16" and raw > 32767:
                raw -= 65536
            if reg.address in inv.temp_registers:
                data[reg.name] = round((raw - 1000) * reg.scale, 1)
            else:
                data[reg.name] = round(raw * reg.scale, 3)

        # Computed (derived) sensors — calculated after all Modbus reads
        for computed in inv.computed_registers:
            values = [data[src] for src in computed.sources if data.get(src) is not None]
            data[computed.name] = round(sum(values), 3) if values else None

        # Writable control registers
        for num_reg in inv.number_registers:
            block_info = inv.addr_map.get(num_reg.address)
            if block_info is None:
                data[num_reg.name] = None
                continue
            block_idx, offset = block_info
            result = block_results[block_idx]
            if result is None:
                data[num_reg.name] = None
                continue
            raw = result.registers[offset]
            if num_reg.dtype == "int16" and raw > 32767:
                raw -= 65536
            data[num_reg.name] = round(raw * num_reg.scale, 3)

        for sw_reg in inv.switch_registers:
            block_info = inv.addr_map.get(sw_reg.address)
            if block_info is None:
                data[sw_reg.name] = None
                continue
            block_idx, offset = block_info
            result = block_results[block_idx]
            if result is None:
                data[sw_reg.name] = None
                continue
            raw = result.registers[offset]
            if sw_reg.bit_mask is not None:
                data[sw_reg.name] = bool(raw & sw_reg.bit_mask)
            else:
                data[sw_reg.name] = raw == sw_reg.on_value

        for sel_reg in inv.select_registers:
            block_info = inv.addr_map.get(sel_reg.address)
            if block_info is None:
                data[sel_reg.name] = None
                continue
            block_idx, offset = block_info
            result = block_results[block_idx]
            if result is None:
                data[sel_reg.name] = None
                continue
            raw = result.registers[offset]
            data[sel_reg.name] = sel_reg.options.get(raw)

        for time_reg in inv.time_registers:
            block_info = inv.addr_map.get(time_reg.address)
            if block_info is None:
                data[time_reg.name] = None
                continue
            block_idx, offset = block_info
            result = block_results[block_idx]
            if result is None:
                data[time_reg.name] = None
                continue
            raw = result.registers[offset]
            hour, minute = divmod(raw, 100)
            if 0 <= hour <= 23 and 0 <= minute <= 59:
                data[time_reg.name] = time(hour, minute)
            else:
                data[time_reg.name] = None

        return data
