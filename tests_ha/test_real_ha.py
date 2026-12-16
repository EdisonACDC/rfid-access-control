"""RFID Access Control on a real Home Assistant: services, permissions, MQTT, options."""
import asyncio
import json

import pytest
import voluptuous as vol
from homeassistant.core import Context, HomeAssistant
from homeassistant.exceptions import ServiceValidationError, Unauthorized
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_fire_mqtt_message

DOMAIN = "rfid_access_control"
TOPIC = "zigbee2mqtt/tastierino_test"
SENSOR = "sensor.rfid_users_test"


async def _setup(hass: HomeAssistant) -> MockConfigEntry:
    entry = MockConfigEntry(domain=DOMAIN, data={"device_id": "test", "mqtt_topic": TOPIC}, title="test")
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def _ctx(hass: HomeAssistant, group: str) -> Context:
    user = await hass.auth.async_create_user(group, group_ids=[group])
    return Context(user_id=user.id)


async def _call(hass, service, data, ctx, response=False):
    return await hass.services.async_call(DOMAIN, service, data, blocking=True, context=ctx, return_response=response)


async def _with_pins(hass) -> Context:
    admin = await _ctx(hass, "system-admin")
    await _call(hass, "set_admin_pin", {"new_pin": "8264"}, admin)
    await _call(hass, "set_operator_pin", {"new_pin": "5307"}, admin)
    return admin


async def test_admin_services_accept_their_fields(hass: HomeAssistant, mqtt_mock) -> None:
    await _setup(hass)
    admin = await _with_pins(hass)
    await _call(hass, "add_user", {"user_id": "anna", "user_name": "Anna", "user_pin": "4711", "user_rfid": "+0A1B2C3D",
                                   "valid_from": "", "valid_until": "", "max_uses": 0}, admin)
    await _call(hass, "update_user", {"user_id": "anna", "enabled": True}, admin)
    resp = await _call(hass, "get_user_pin", {"admin_pin": "8264", "user_id": "anna"}, admin, response=True)
    assert resp["pin"] == "4711"
    resp = await _call(hass, "test_access_code", {"operator_pin": "5307", "code": "4711"}, admin, response=True)
    assert resp["found"] is True
    await _call(hass, "set_installer_mode", {"pin": "5307", "minutes": 15}, admin)
    await _call(hass, "set_installer_mode", {"pin": "5307", "minutes": 0}, admin)
    resp = await _call(hass, "verify_admin_pin", {"pin": "8264"}, None, response=True)
    assert resp["valid"] is True


async def test_unknown_field_is_refused(hass: HomeAssistant, mqtt_mock) -> None:
    await _setup(hass)
    admin = await _with_pins(hass)
    with pytest.raises(vol.Invalid):
        await _call(hass, "add_user", {"user_id": "b", "user_name": "B", "unknown_field": 1}, admin)


async def test_non_admin_is_refused(hass: HomeAssistant, mqtt_mock) -> None:
    await _setup(hass)
    await _with_pins(hass)
    guest = await _ctx(hass, "system-users")
    for service, data in (("add_user", {"user_id": "x", "user_name": "X", "user_pin": "5555"}),
                          ("add_action", {"user_id": "x", "action_name": "x", "action_service": "lock.unlock", "action_entity": "lock.x"}),
                          ("set_admin_pin", {"new_pin": "1111", "current_pin": "8264"}),
                          ("read_card", {"timeout": 1})):
        with pytest.raises(Unauthorized):
            await _call(hass, service, data, guest, response=service == "read_card")


@pytest.mark.parametrize("service", ["automation.trigger", "scene.turn_on", "script.turn_on", "lock.unlock", "light.turn_on",
                                     "switch.turn_on", "cover.open_cover", "alarm_control_panel.alarm_disarm", "siren.turn_on"])
async def test_allowed_action_domains(hass: HomeAssistant, mqtt_mock, service: str) -> None:
    await _setup(hass)
    admin = await _with_pins(hass)
    await _call(hass, "add_user", {"user_id": "anna", "user_name": "Anna", "user_pin": "4711"}, admin)
    entity = service.split(".")[0] + ".prova"
    await _call(hass, "add_action", {"user_id": "anna", "action_name": service, "action_service": service,
                                     "action_entity": entity, "keypad_action": "any"}, admin)


async def test_other_domains_are_refused(hass: HomeAssistant, mqtt_mock) -> None:
    await _setup(hass)
    admin = await _with_pins(hass)
    await _call(hass, "add_user", {"user_id": "anna", "user_name": "Anna", "user_pin": "4711"}, admin)
    with pytest.raises(ServiceValidationError):
        await _call(hass, "add_action", {"user_id": "anna", "action_name": "x", "action_service": "homeassistant.restart",
                                         "action_entity": ""}, admin)


async def test_rfid_codes_stay_private(hass: HomeAssistant, mqtt_mock) -> None:
    await _setup(hass)
    admin = await _with_pins(hass)
    events = []
    hass.bus.async_listen("rfid_code_received", lambda e: events.append(e.data))
    await _call(hass, "add_user", {"user_id": "anna", "user_name": "Anna", "user_pin": "4711", "user_rfid": "+0A1B2C3D"}, admin)
    async_fire_mqtt_message(hass, TOPIC, json.dumps({"action": "disarm", "action_code": "+0A1B2C3D"}))
    await hass.async_block_till_done()
    attrs = json.dumps(dict(hass.states.get(SENSOR).attributes))
    assert "0A1B2C3D" not in attrs and "4711" not in attrs
    assert all("0A1B2C3D" not in json.dumps(e) for e in events)


async def test_read_card_returns_code_without_access(hass: HomeAssistant, mqtt_mock) -> None:
    await _setup(hass)
    admin = await _with_pins(hass)
    granted = []
    hass.bus.async_listen("rfid_access_granted", lambda e: granted.append(e.data))
    task = hass.async_create_task(_call(hass, "read_card", {"timeout": 5}, admin, response=True))
    await asyncio.sleep(0.1)
    async_fire_mqtt_message(hass, TOPIC, json.dumps({"action": "disarm", "action_code": "+0A1B2C3D"}))
    assert (await task) == {"rfid": "+0A1B2C3D"}
    await hass.async_block_till_done()
    assert granted == []


async def test_pin_from_keypad_grants_access(hass: HomeAssistant, mqtt_mock) -> None:
    await _setup(hass)
    admin = await _with_pins(hass)
    granted = []
    hass.bus.async_listen("rfid_access_granted", lambda e: granted.append(e.data))
    await _call(hass, "add_user", {"user_id": "anna", "user_name": "Anna", "user_pin": "4711"}, admin)
    async_fire_mqtt_message(hass, TOPIC, json.dumps({"action": "disarm", "action_code": "4711"}))
    await hass.async_block_till_done()
    assert [g["user_name"] for g in granted] == ["Anna"]


async def test_options_flow_opens_and_saves(hass: HomeAssistant, mqtt_mock) -> None:
    entry = await _setup(hass)
    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] == "form"
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"mqtt_topic": "zigbee2mqtt/altro", "tamper_delay": 5})
    await hass.async_block_till_done()
    assert result["type"] == "create_entry"
    assert entry.options["tamper_delay"] == 5


async def test_forgotten_pin_reset_with_phone_code(hass: HomeAssistant, mqtt_mock) -> None:
    """PIN dimenticato: codice di 6 cifre sul telefono dell'account (2 fattori), poi nuovo PIN."""
    import re

    from pytest_homeassistant_custom_component.common import async_mock_service

    await _setup(hass)
    admin = await _with_pins(hass)
    no_phone = await _call(hass, "verify_operator_pin", {"pin": "5307"}, None, response=True)
    assert no_phone["valid"] is True
    with pytest.raises(Exception, match="telefono|phone"):
        await _call(hass, "pin_reset_request", {"which": "operator"}, admin, response=True)
    phone = async_mock_service(hass, "notify", "mobile_app_telefono_luca")
    MockConfigEntry(domain="mobile_app", data={"user_id": admin.user_id, "device_name": "Telefono Luca"}).add_to_hass(hass)
    sent = await _call(hass, "pin_reset_request", {"which": "operator"}, admin, response=True)
    assert sent["sent_to"] == 1 and sent["expires_in"] == 600
    assert sent["devices"] == ["Telefono Luca"] and sent["failed"] == []
    code = re.search(r"\b(\d{6})\b", phone[-1].data["title"]).group(1)
    assert code not in str(hass.states.get(SENSOR).attributes)
    with pytest.raises(Exception, match="4"):
        await _call(hass, "pin_reset_confirm", {"which": "operator", "code": "000000" if code != "000000" else "111111",
                                                 "new_pin": "9182"}, admin)
    # un altro account non può usare il codice
    other = await _ctx(hass, "system-admin")
    with pytest.raises(Exception):
        await _call(hass, "pin_reset_confirm", {"which": "operator", "code": code, "new_pin": "9182"}, other)
    await _call(hass, "pin_reset_confirm", {"which": "operator", "code": code, "new_pin": "9182"}, admin)
    assert (await _call(hass, "verify_operator_pin", {"pin": "9182"}, None, response=True))["valid"] is True
    assert (await _call(hass, "verify_operator_pin", {"pin": "5307"}, None, response=True))["valid"] is False
    # il codice vale una volta sola
    with pytest.raises(Exception):
        await _call(hass, "pin_reset_confirm", {"which": "operator", "code": code, "new_pin": "6655"}, admin)
    # admin: nuovo PIN uguale all'operatore = rifiutato
    await _call(hass, "pin_reset_request", {"which": "admin"}, admin, response=True)
    code = re.search(r"\b(\d{6})\b", phone[-1].data["title"]).group(1)
    with pytest.raises(Exception):
        await _call(hass, "pin_reset_confirm", {"which": "admin", "code": code, "new_pin": "9182"}, admin)
    await _call(hass, "pin_reset_confirm", {"which": "admin", "code": code, "new_pin": "7341"}, admin)
    assert (await _call(hass, "verify_admin_pin", {"pin": "7341"}, None, response=True))["valid"] is True
    # utenti normali non possono chiedere il codice
    user = await _ctx(hass, "system-users")
    with pytest.raises(Unauthorized):
        await _call(hass, "pin_reset_request", {"which": "admin"}, user, response=True)


async def test_reset_code_locks_after_five_wrong(hass: HomeAssistant, mqtt_mock) -> None:
    import re

    from pytest_homeassistant_custom_component.common import async_mock_service

    await _setup(hass)
    admin = await _with_pins(hass)
    phone = async_mock_service(hass, "notify", "mobile_app_telefono_luca")
    MockConfigEntry(domain="mobile_app", data={"user_id": admin.user_id, "device_name": "Telefono Luca"}).add_to_hass(hass)
    await _call(hass, "pin_reset_request", {"which": "operator"}, admin, response=True)
    code = re.search(r"\b(\d{6})\b", phone[-1].data["title"]).group(1)
    wrong = "000000" if code != "000000" else "111111"
    for _ in range(5):
        with pytest.raises(Exception):
            await _call(hass, "pin_reset_confirm", {"which": "operator", "code": wrong, "new_pin": "9182"}, admin)
    with pytest.raises(Exception):
        await _call(hass, "pin_reset_confirm", {"which": "operator", "code": code, "new_pin": "9182"}, admin)


async def test_reset_code_reports_when_no_device_gets_it(hass: HomeAssistant, mqtt_mock) -> None:
    """Il dispositivo dell'account non riceve: la card lo dice invece di aspettare un codice che non arriva."""
    from homeassistant.exceptions import HomeAssistantError

    await _setup(hass)
    admin = await _with_pins(hass)

    async def broken(call):
        raise HomeAssistantError("Error sending notification")

    hass.services.async_register("notify", "mobile_app_galaxy_watch4", broken)
    MockConfigEntry(domain="mobile_app", data={"user_id": admin.user_id, "device_name": "Galaxy Watch4"}).add_to_hass(hass)
    with pytest.raises(Exception, match="Galaxy Watch4"):
        await _call(hass, "pin_reset_request", {"which": "operator"}, admin, response=True)
