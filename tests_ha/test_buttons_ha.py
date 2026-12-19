"""Pulsanti dell'allarme per l'orologio (app Home Assistant), su Home Assistant vero."""
import pytest
from homeassistant.core import Context
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import area_registry as ar, device_registry as dr, entity_registry as er
from pytest_homeassistant_custom_component.common import async_mock_service

from custom_components.rfid_access_control.const import DOMAIN
from test_alarm_ha import PANEL, _call, _configured, _setup


async def _ready(hass):
    await _setup(hass)
    async_mock_service(hass, "notify", "telefono")
    admin = await _configured(hass)
    await hass.async_block_till_done()
    return admin


def _buttons(hass):
    registry = er.async_get(hass)
    return {e.unique_id.split("_button_", 1)[1]: e.entity_id for e in registry.entities.values()
            if e.platform == DOMAIN and e.domain == "button"}


async def _press(hass, entity_id, ctx):
    await hass.services.async_call("button", "press", {"entity_id": entity_id}, blocking=True, context=ctx)
    await hass.async_block_till_done()


def _active(hass):
    state = hass.states.get(PANEL)
    return set(state.attributes.get("active_zones") or []) if state.state != "disarmed" else set()


async def test_buttons_created_in_alarm_area(hass, mqtt_mock) -> None:
    await _ready(hass)
    buttons = _buttons(hass)
    assert {"away", "night", "disarm", "silence", "zone_garage", "zone_piano_terra", "zone_esterno"} <= set(buttons)
    assert hass.states.get(buttons["away"]).attributes["friendly_name"] == "Allarme casa Fuori casa"
    assert hass.states.get(buttons["zone_garage"]).attributes["friendly_name"] == "Allarme casa Garage"
    entity = er.async_get(hass).async_get(buttons["away"])
    device = dr.async_get(hass).async_get(entity.device_id)
    area = ar.async_get(hass).async_get_area(device.area_id)
    assert area is not None and area.name == "Allarme"
    # Anche il pannello sta nello stesso dispositivo (sull'orologio si vede lo stato)
    assert er.async_get(hass).async_get(PANEL).device_id == entity.device_id


async def test_admin_presses_buttons(hass, mqtt_mock) -> None:
    admin = await _ready(hass)
    buttons = _buttons(hass)
    await _press(hass, buttons["zone_garage"], admin)
    assert _active(hass) == {"garage"}
    assert hass.states.get(buttons["zone_garage"]).attributes["icon"] == "mdi:shield-lock"
    await _press(hass, buttons["zone_garage"], admin)
    assert hass.states.get(PANEL).state == "disarmed"
    await _press(hass, buttons["away"], admin)
    assert hass.states.get(PANEL).state == "armed_away"
    await _press(hass, buttons["disarm"], admin)
    assert hass.states.get(PANEL).state == "disarmed"
    await _press(hass, buttons["night"], admin)
    assert hass.states.get(PANEL).state == "armed_night"


async def test_new_and_removed_zones_follow(hass, mqtt_mock) -> None:
    admin = await _ready(hass)
    await _call(hass, "alarm_zone_save", {"name": "Primo piano"}, admin)
    await hass.async_block_till_done()
    buttons = _buttons(hass)
    new = [k for k in buttons if k.startswith("zone_") and k not in ("zone_garage", "zone_piano_terra", "zone_esterno")]
    assert len(new) == 1
    assert hass.states.get(buttons[new[0]]).attributes["friendly_name"] == "Allarme casa Primo piano"
    await _call(hass, "alarm_zone_remove", {"zone": new[0][5:]}, admin)
    await hass.async_block_till_done()
    assert new[0] not in _buttons(hass)


async def test_simple_user_linked_by_name_and_unlinked_refused(hass, mqtt_mock) -> None:
    await _ready(hass)
    buttons = _buttons(hass)
    mario = await hass.auth.async_create_user("Mario", group_ids=["system-users"])
    ctx = Context(user_id=mario.id)
    # Mario (ospite) ha solo il garage
    await _press(hass, buttons["zone_garage"], ctx)
    assert _active(hass) == {"garage"}
    with pytest.raises(HomeAssistantError):
        await _press(hass, buttons["zone_piano_terra"], ctx)
    await _press(hass, buttons["disarm"], ctx)
    assert hass.states.get(PANEL).state == "disarmed"

    stranger = await hass.auth.async_create_user("Tablet", group_ids=["system-users"])
    with pytest.raises(HomeAssistantError):
        await _press(hass, buttons["away"], Context(user_id=stranger.id))
    assert hass.states.get(PANEL).state == "disarmed"
