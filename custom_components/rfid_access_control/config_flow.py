"""Config flow for RFID Access Control."""
import logging
from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.data_entry_flow import FlowResult

from .const import DOMAIN, CONF_ALARM, CONF_ALARM_ACCEPT, CONF_DEVICE_ID, CONF_MQTT_TOPIC, CONF_TAMPER_DELAY, DEFAULT_TAMPER_DELAY

_LOGGER = logging.getLogger(__name__)


class RFIDAccessControlConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for RFID Access Control."""

    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        """Return the options flow handler."""
        return RFIDAccessControlOptionsFlow()

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle the initial step - ask for device ID and MQTT topic."""
        errors: dict[str, str] = {}

        if user_input is not None:
            device_id = user_input.get(CONF_DEVICE_ID, "").strip()
            mqtt_topic = user_input.get(CONF_MQTT_TOPIC, "").strip()

            if not device_id:
                errors["base"] = "no_device_id"
            elif not mqtt_topic:
                errors["base"] = "no_mqtt_topic"
            elif "/" not in mqtt_topic:
                errors[CONF_MQTT_TOPIC] = "invalid_mqtt_topic"
            else:
                await self.async_set_unique_id(device_id)
                self._abort_if_unique_id_configured()

                return self.async_create_entry(
                    title=f"RFID Access Control - {device_id}",
                    data={
                        CONF_DEVICE_ID: device_id,
                        CONF_MQTT_TOPIC: mqtt_topic,
                    },
                )

        schema = vol.Schema({
            vol.Required(CONF_DEVICE_ID, default="tastierino_portoncino"): str,
            vol.Required(CONF_MQTT_TOPIC, default="zigbee2mqtt/tastierino_portoncino"): str,
        })

        return self.async_show_form(
            step_id="user",
            data_schema=schema,
            errors=errors,
        )

    async def async_step_import(self, import_data: dict[str, Any]) -> FlowResult:
        """Handle import from configuration.yaml."""
        return await self.async_step_user(import_data)


class RFIDAccessControlOptionsFlow(config_entries.OptionsFlow):
    """Handle options for RFID Access Control (MQTT topic and tamper delay)."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Manage the options."""
        errors: dict[str, str] = {}

        current_topic = self.config_entry.options.get(
            CONF_MQTT_TOPIC,
            self.config_entry.data.get(CONF_MQTT_TOPIC, ""),
        )
        current_delay = self.config_entry.options.get(CONF_TAMPER_DELAY, DEFAULT_TAMPER_DELAY)
        current_alarm = bool(self.config_entry.options.get(CONF_ALARM, False))
        accepted = bool(self.config_entry.options.get(CONF_ALARM_ACCEPT, False)) or current_alarm

        if user_input is not None:
            mqtt_topic = user_input.get(CONF_MQTT_TOPIC, "").strip()
            delay = int(user_input.get(CONF_TAMPER_DELAY, DEFAULT_TAMPER_DELAY))
            alarm_on = bool(user_input.get(CONF_ALARM, False))
            accept = accepted or bool(user_input.get(CONF_ALARM_ACCEPT, False))
            if not mqtt_topic:
                errors[CONF_MQTT_TOPIC] = "no_mqtt_topic"
            elif "/" not in mqtt_topic:
                errors[CONF_MQTT_TOPIC] = "invalid_mqtt_topic"
            elif alarm_on and not accept:
                # Il modulo allarme si accende solo dopo aver accettato l'esclusione di responsabilità
                errors[CONF_ALARM_ACCEPT] = "alarm_accept_required"
            else:
                data = {
                    CONF_MQTT_TOPIC: mqtt_topic,
                    CONF_TAMPER_DELAY: delay,
                    CONF_ALARM: alarm_on,
                }
                if alarm_on or accept:
                    data[CONF_ALARM_ACCEPT] = accept
                return self.async_create_entry(title="", data=data)

        schema = vol.Schema({
            vol.Required(CONF_MQTT_TOPIC, default=current_topic): str,
            vol.Required(CONF_TAMPER_DELAY, default=current_delay): vol.All(
                vol.Coerce(int), vol.Range(min=0, max=60),
            ),
            vol.Optional(CONF_ALARM, default=current_alarm): bool,
            vol.Optional(CONF_ALARM_ACCEPT, default=accepted): bool,
        })

        return self.async_show_form(
            step_id="init",
            data_schema=schema,
            errors=errors,
        )
