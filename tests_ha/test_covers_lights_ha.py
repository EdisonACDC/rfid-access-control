"""Quando scatta l'allarme: tapparelle giù e luci accese; al disinserimento le luci tornano spente."""
import pytest
from homeassistant.exceptions import HomeAssistantError
from pytest_homeassistant_custom_component.common import async_mock_service

from test_alarm_ha import KITCHEN, PANEL, _admin, _call, _configured, _panel, _setup


async def _ready(hass):
    await _setup(hass)
    async_mock_service(hass, "siren", "turn_on")
    async_mock_service(hass, "siren", "turn_off")
    async_mock_service(hass, "notify", "telefono")
    covers = async_mock_service(hass, "cover", "close_cover")
    on = async_mock_service(hass, "light", "turn_on")
    off = async_mock_service(hass, "light", "turn_off")
    hass.states.async_set("cover.tapparella_sala", "open")
    hass.states.async_set("cover.tapparella_cucina", "open")
    hass.states.async_set("light.esterno", "off")
    hass.states.async_set("light.ingresso", "on")  # già accesa prima dell'allarme
    await _configured(hass)
    admin = await _admin(hass)
    await _call(hass, "alarm_settings", {"covers": ["cover.tapparella_sala", "cover.tapparella_cucina"],
                                         "lights": ["light.esterno", "light.ingresso"]}, admin)
    return admin, covers, on, off


async def test_covers_down_and_lights_on_then_back_off(hass, mqtt_mock) -> None:
    _, covers, on, off = await _ready(hass)
    state = hass.states.get(PANEL)
    assert state.attributes["options"]["covers"] == ["cover.tapparella_sala", "cover.tapparella_cucina"]
    await _panel(hass, "alarm_arm_away", code="4711")
    hass.states.async_set(KITCHEN, "on", {"device_class": "window"})
    await hass.async_block_till_done()
    assert hass.states.get(PANEL).state == "triggered"
    assert covers and set(covers[-1].data["entity_id"]) == {"cover.tapparella_sala", "cover.tapparella_cucina"}
    assert {c.data["entity_id"] for c in on} == {"light.esterno", "light.ingresso"}
    hass.states.async_set("light.esterno", "on")
    await _panel(hass, "alarm_disarm", code="4711")
    # Si spegne solo la luce che era spenta prima dell'allarme
    assert [c.data["entity_id"] for c in off] == ["light.esterno"]


async def test_lights_stay_on_when_option_off(hass, mqtt_mock) -> None:
    admin, _, _, off = await _ready(hass)
    await _call(hass, "alarm_settings", {"lights_off_on_disarm": False}, admin)
    await _panel(hass, "alarm_arm_away", code="4711")
    hass.states.async_set(KITCHEN, "on", {"device_class": "window"})
    await hass.async_block_till_done()
    await _panel(hass, "alarm_disarm", code="4711")
    assert not off


async def test_covers_stay_up_with_smoke(hass, mqtt_mock) -> None:
    _, covers, on, _ = await _ready(hass)
    hass.states.async_set("binary_sensor.fumo_cucina", "on", {"device_class": "smoke"})
    await _panel(hass, "alarm_arm_away", code="4711")
    hass.states.async_set(KITCHEN, "on", {"device_class": "window"})
    await hass.async_block_till_done()
    assert hass.states.get(PANEL).state == "triggered"
    assert not covers
    assert on  # le luci si accendono comunque


async def test_wrong_entities_refused(hass, mqtt_mock) -> None:
    admin, *_ = await _ready(hass)
    with pytest.raises(HomeAssistantError):
        await _call(hass, "alarm_settings", {"covers": ["light.esterno"]}, admin)
    with pytest.raises(HomeAssistantError):
        await _call(hass, "alarm_settings", {"lights": ["cover.tapparella_sala"]}, admin)
