"""I timer girano nel loop di Home Assistant (non in un thread): la sirena si ferma da sola, la IA ha tempo."""
from pytest_homeassistant_custom_component.common import async_mock_service

from test_alarm_ha import KITCHEN, PANEL, _configured, _panel, _pass_time, _setup


async def test_siren_stops_by_itself_after_siren_seconds(hass, mqtt_mock) -> None:
    await _setup(hass)
    async_mock_service(hass, "siren", "turn_on")
    off = async_mock_service(hass, "siren", "turn_off")
    async_mock_service(hass, "notify", "telefono")
    await _configured(hass)
    await _panel(hass, "alarm_arm_away", code="4711")
    hass.states.async_set(KITCHEN, "on", {"device_class": "window"})
    await hass.async_block_till_done()
    assert hass.states.get(PANEL).state == "triggered"
    off.clear()
    await _pass_time(hass, 61)
    assert off, "la sirena non si è fermata da sola dopo siren_seconds"


async def test_old_ai_timeout_8_becomes_20(hass, mqtt_mock) -> None:
    await _setup(hass)
    await _configured(hass, ai_timeout=8)
    assert hass.data  # integrazione carica
    from custom_components.rfid_access_control.const import DOMAIN

    runtime = next(rt["alarm"] for rt in hass.data[DOMAIN].values() if isinstance(rt, dict) and rt.get("alarm"))
    assert runtime.config.settings.ai_timeout == 20
