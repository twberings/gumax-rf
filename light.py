from typing import Any
import math
from homeassistant.components import radio_frequency
from homeassistant.components.light.entity import LightEntity
from homeassistant.components.light import (
    ATTR_BRIGHTNESS,
    ColorMode,
    LightEntity,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import STATE_UNAVAILABLE
from homeassistant.core import Event, EventStateChangedData, HomeAssistant, callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.event import async_track_state_change_event

from .const import (
    CONF_TRANSMITTER,
    BRIGHTNESS_CODES,
    OFF_CODE,
    ON_CODE,
    DOMAIN,
    FixedCodeCommand,
)

LEVELS = len(BRIGHTNESS_CODES)

async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    async_add_entities([GumaxLight(entry)])

class GumaxLight(LightEntity):
    _attr_has_entity_name = True
    _attr_name = None
    _attr_assumed_state = True
    _attr_color_mode = ColorMode.BRIGHTNESS
    _attr_supported_color_modes = {ColorMode.BRIGHTNESS}

    def __init__(self, entry: ConfigEntry) -> None:
        self._transmitter = entry.data[CONF_TRANSMITTER]
        self._attr_unique_id = entry.entry_id
        self._attr_is_on = False
        self._attr_brightness = 255
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)}, name=entry.title
        )

    @property
    def available(self) -> bool:
        state = self.hass.states.get(self._transmitter)
        return state is not None and state.state != STATE_UNAVAILABLE

    async def async_added_to_hass(self) -> None:
        @callback
        def _transmitter_changed(event: Event[EventStateChangedData]) -> None:
            self.async_write_ha_state()

        self.async_on_remove(
            async_track_state_change_event(
                self.hass, [self._transmitter], _transmitter_changed
            )
        )

    async def async_send(self, command: FixedCodeCommand) -> None:
        await radio_frequency.async_send_command(
            self.hass,
            self._transmitter,
            command,
            context=self._context,
        )

    async def async_turn_on(self, **kwargs: Any) -> None:
        brightness = kwargs.get(ATTR_BRIGHTNESS, 255)
        if brightness is None:
            await self.async_send(FixedCodeCommand(ON_CODE))
        else:
            level = max(1, min(LEVELS, math.ceil(brightness / 255 + LEVELS)))
            if not self._attr_is_on:
                await self.async_send(FixedCodeCommand(ON_CODE))
            await self.async_send(FixedCodeCommand(BRIGHTNESS_CODES[level - 1]))
            self._attr_brightness = round(level * 255 / LEVELS)
        self._attr_is_on = True
        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.async_send(FixedCodeCommand(OFF_CODE))
        self._attr_is_on = False
        self.async_write_ha_state()

