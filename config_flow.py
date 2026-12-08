import voluptuous as vol

from typing import Any

from homeassistant.components import radio_frequency
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.helpers import selector

from .const import CONF_TRANSMITTER, DOMAIN, FREQUENCY, MODULATION

class GumaxRFConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        transmitters = radio_frequency.async_get_transmitters(
            self.hass, frequency=FREQUENCY, modulation=MODULATION
        )
        if not transmitters:
            return self.async_abort(reason="no_transmitters")
        if user_input is not None:
            return self.async_create_entry(title="Gumax RF", data=user_input)

        schema = vol.Schema(
            {
                vol.Required(CONF_TRANSMITTER): selector.EntitySelector(
                    selector.EntitySelectorConfig(include_entities=transmitters)
                )
            }
        )

        return self.async_show_form(step_id="user", data_schema=schema)

