"""Modulo allarme su un Home Assistant vero: pannello, sensori, sirena, web app, IA."""
import asyncio
import time
from unittest.mock import patch

import pytest
from homeassistant.core import Context, HomeAssistant, ServiceCall, SupportsResponse
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from datetime import timedelta

from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_fire_time_changed, async_mock_service

DOMAIN = "rfid_access_control"
TOPIC = "zigbee2mqtt/tastierino_casa"
PANEL = "alarm_control_panel.allarme_casa"
KITCHEN = "binary_sensor.finestra_cucina"
FRONT = "binary_sensor.portoncino"
GARAGE = "binary_sensor.portone_garage"
PERSON = "binary_sensor.ingresso_persona"


async def _setup(hass: HomeAssistant, alarm: bool = True) -> MockConfigEntry:
    entry = MockConfigEntry(domain=DOMAIN, data={"device_id": "casa", "mqtt_topic": TOPIC}, title="casa",
                            options={"mqtt_topic": TOPIC, "tamper_delay": 3, "alarm_enabled": alarm})
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def _admin(hass) -> Context:
    user = await hass.auth.async_create_user("Admin", group_ids=["system-admin"])
    return Context(user_id=user.id)


async def _call(hass, service, data, ctx, response=False):
    return await hass.services.async_call(DOMAIN, service, data, blocking=True, context=ctx, return_response=response)


async def _configured(hass, exit_delay=0, entry_delay=0, **extra):
    """Allarme con 3 sensori, una telecamera, una sirena e due utenti (Paolo e l'ospite Mario)."""
    hass.states.async_set(KITCHEN, "off", {"device_class": "window", "friendly_name": "Finestra cucina"})
    hass.states.async_set(FRONT, "off", {"device_class": "door", "friendly_name": "Portoncino"})
    hass.states.async_set(GARAGE, "off", {"device_class": "garage_door", "friendly_name": "Portone garage"})
    hass.states.async_set(PERSON, "off", {"friendly_name": "Ingresso persona"})
    admin = await _admin(hass)
    await _call(hass, "set_admin_pin", {"new_pin": "8264"}, admin)
    await _call(hass, "set_operator_pin", {"new_pin": "5307"}, admin)
    await _call(hass, "alarm_settings", {"exit_delay": exit_delay, "entry_delay": entry_delay, "sirens": ["siren.sirena"],
                                         "notify": ["notify.telefono"], "siren_seconds": 60, **extra}, admin)
    await _call(hass, "alarm_set_sensor", {"entity_id": KITCHEN, "zone": "piano_terra"}, admin)
    await _call(hass, "alarm_set_sensor", {"entity_id": FRONT, "zone": "piano_terra", "entry_delay": True}, admin)
    await _call(hass, "alarm_set_sensor", {"entity_id": GARAGE, "zone": "garage", "entry_delay": True}, admin)
    await _call(hass, "alarm_set_camera", {"person_entity": PERSON, "camera_entity": "camera.ingresso", "zone": "esterno"}, admin)
    await _call(hass, "add_user", {"user_id": "paolo", "user_name": "Paolo", "user_pin": "4711"}, admin)
    await _call(hass, "alarm_set_user", {"user_id": "paolo", "alarm_arm": True, "alarm_disarm": True}, admin)
    await _call(hass, "add_user", {"user_id": "mario", "user_name": "Mario", "user_pin": "2580"}, admin)
    await _call(hass, "alarm_set_user", {"user_id": "mario", "alarm_arm": True, "alarm_disarm": True,
                                         "alarm_zones": ["garage"]}, admin)
    await hass.async_block_till_done()
    return admin


async def _panel(hass, service, code=None, ctx=None):
    data = {"entity_id": PANEL}
    if code is not None:
        data["code"] = code
    await hass.services.async_call("alarm_control_panel", service, data, blocking=True, context=ctx or Context())
    await hass.async_block_till_done()


async def test_no_panel_without_option(hass: HomeAssistant, mqtt_mock) -> None:
    await _setup(hass, alarm=False)
    assert hass.states.get(PANEL) is None
    admin = await _admin(hass)
    with pytest.raises(Exception):
        await _call(hass, "alarm_discover_sensors", {}, admin, response=True)


async def test_discover_and_configure(hass: HomeAssistant, mqtt_mock) -> None:
    await _setup(hass)
    hass.states.async_set("binary_sensor.finestra_camera", "off", {"device_class": "window", "friendly_name": "Finestra camera"})
    hass.states.async_set("binary_sensor.fumo", "off", {"device_class": "smoke"})
    admin = await _configured(hass)
    found = await _call(hass, "alarm_discover_sensors", {}, admin, response=True)
    assert [s["entity_id"] for s in found["sensors"]] == ["binary_sensor.finestra_camera"]
    state = hass.states.get(PANEL)
    assert state.state == "disarmed"
    assert {s["entity_id"] for s in state.attributes["sensors"]} == {KITCHEN, FRONT, GARAGE}
    with pytest.raises(HomeAssistantError):
        await _call(hass, "alarm_set_sensor", {"entity_id": KITCHEN, "zone": "soffitta"}, admin)


async def test_discover_skips_camera_sensors(hass: HomeAssistant, mqtt_mock) -> None:
    """I sensori movimento/persona/animale di una telecamera non sono proposti come sensori."""
    from homeassistant.helpers import device_registry as dr, entity_registry as er

    entry = await _setup(hass)
    admin = await _configured(hass)
    devices = dr.async_get(hass)
    entities = er.async_get(hass)
    cam_device = devices.async_get_or_create(config_entry_id=entry.entry_id, identifiers={("test", "cam1")}, name="Garage")
    entities.async_get_or_create("camera", "test", "cam1", device_id=cam_device.id, suggested_object_id="garage_cam")
    animal = entities.async_get_or_create("binary_sensor", "test", "cam1_animal", device_id=cam_device.id,
                                          suggested_object_id="garage_animale")
    hass.states.async_set(animal.entity_id, "off", {"device_class": "motion", "friendly_name": "Garage Animale"})
    hass.states.async_set("binary_sensor.finestra_bagno", "off", {"device_class": "window", "friendly_name": "Finestra bagno"})
    await hass.async_block_till_done()
    found = await _call(hass, "alarm_discover_sensors", {}, admin, response=True)
    ids = [s["entity_id"] for s in found["sensors"]]
    assert "binary_sensor.finestra_bagno" in ids
    assert animal.entity_id not in ids
    assert PERSON not in ids


async def test_window_closing_while_armed_triggers_siren(hass: HomeAssistant, mqtt_mock) -> None:
    await _setup(hass)
    sirens = async_mock_service(hass, "siren", "turn_on")
    notes = async_mock_service(hass, "notify", "telefono")
    await _configured(hass)
    hass.states.async_set(KITCHEN, "on", {"device_class": "window"})  # aperta prima di uscire
    await hass.async_block_till_done()
    await _panel(hass, "alarm_arm_away", code="4711")
    state = hass.states.get(PANEL)
    assert state.state == "armed_away"
    assert state.attributes["open_sensors"] == [KITCHEN]
    assert "Finestra cucina" in notes[-1].data["message"]
    hass.states.async_set(KITCHEN, "off", {"device_class": "window"})  # qualcuno la chiude
    await hass.async_block_till_done()
    assert hass.states.get(PANEL).state == "triggered"
    assert sirens and sirens[-1].data["entity_id"] == "siren.sirena"
    critical = [c for c in notes if c.data["title"] == "ALLARME"]
    assert critical and critical[-1].data["data"]["push"]["interruption-level"] == "critical"


async def test_wrong_code_and_permissions(hass: HomeAssistant, mqtt_mock) -> None:
    await _setup(hass)
    await _configured(hass)
    with pytest.raises(ServiceValidationError):
        await _panel(hass, "alarm_arm_away", code="0001")
    # Un utente normale di Home Assistant senza PIN non può disinserire
    user = await hass.auth.async_create_user("Ospite HA", group_ids=["system-users"])
    # Inserire non chiede il PIN, nemmeno a un utente normale
    await _panel(hass, "alarm_arm_away", ctx=Context(user_id=user.id))
    assert hass.states.get(PANEL).state == "armed_away"
    await _panel(hass, "alarm_disarm", code="4711")
    await _panel(hass, "alarm_arm_away", code="4711")
    with pytest.raises(ServiceValidationError):
        await _panel(hass, "alarm_disarm", ctx=Context(user_id=user.id))
    # Un'automazione sì
    await _panel(hass, "alarm_disarm")
    assert hass.states.get(PANEL).state == "disarmed"


async def test_guest_only_garage(hass: HomeAssistant, mqtt_mock) -> None:
    await _setup(hass)
    async_mock_service(hass, "siren", "turn_on")
    await _configured(hass)
    await _panel(hass, "alarm_arm_away", code="4711")
    await _panel(hass, "alarm_disarm", code="2580")  # Mario: solo garage
    state = hass.states.get(PANEL)
    assert state.state == "armed_away"
    assert "garage" not in state.attributes["active_zones"]
    hass.states.async_set(GARAGE, "on", {"device_class": "garage_door"})
    await hass.async_block_till_done()
    assert hass.states.get(PANEL).state == "armed_away"
    hass.states.async_set(KITCHEN, "on", {"device_class": "window"})
    await hass.async_block_till_done()
    assert hass.states.get(PANEL).state == "triggered"


async def test_exit_countdown_attribute(hass: HomeAssistant, mqtt_mock) -> None:
    await _setup(hass)
    await _configured(hass, exit_delay=60)
    before = time.time()
    await _panel(hass, "alarm_arm_night", ctx=Context())
    state = hass.states.get(PANEL)
    assert state.state == "arming"
    assert before + 59 <= state.attributes["exit_until"] <= time.time() + 61
    assert state.attributes["entry_until"] is None
    await _panel(hass, "alarm_disarm")
    assert hass.states.get(PANEL).attributes["exit_until"] is None


async def test_entry_delay(hass: HomeAssistant, mqtt_mock) -> None:
    await _setup(hass)
    async_mock_service(hass, "siren", "turn_on")
    async_mock_service(hass, "siren", "turn_off")
    await _configured(hass, entry_delay=1)
    await _panel(hass, "alarm_arm_away", code="4711")
    hass.states.async_set(FRONT, "on", {"device_class": "door"})
    await hass.async_block_till_done()
    assert hass.states.get(PANEL).state == "pending"
    await _panel(hass, "alarm_disarm", code="4711")
    assert hass.states.get(PANEL).state == "disarmed"


async def test_camera_ai_says_animal(hass: HomeAssistant, mqtt_mock) -> None:
    await _setup(hass)
    sirens = async_mock_service(hass, "siren", "turn_on")
    notes = async_mock_service(hass, "notify", "telefono")

    async def fake_ai(call: ServiceCall):
        assert call.data["attachments"][0]["media_content_id"] == "media-source://camera/camera.ingresso"
        return {"data": {"person": False, "description": "Un gatto sul vialetto"}}

    hass.services.async_register("ai_task", "generate_data", fake_ai, supports_response=SupportsResponse.ONLY)
    await _configured(hass, ai_task_entity="ai_task.gemini")
    await _panel(hass, "alarm_arm_away", code="4711")
    hass.states.async_set(PERSON, "on")
    await hass.async_block_till_done()
    assert hass.states.get(PANEL).state == "armed_away"
    assert not sirens
    titles = [c.data["title"] for c in notes]
    assert any(t.startswith("Persona") for t in titles)
    assert any(t.startswith("IA: nessuna persona") for t in titles)
    first = next(c for c in notes if c.data["title"].startswith("Persona"))
    assert first.data["data"]["image"] == "/api/camera_proxy/camera.ingresso"


async def test_camera_ai_down_still_triggers(hass: HomeAssistant, mqtt_mock) -> None:
    await _setup(hass)
    sirens = async_mock_service(hass, "siren", "turn_on")
    async_mock_service(hass, "notify", "telefono")

    async def broken_ai(call: ServiceCall):
        raise RuntimeError("quota finita")

    hass.services.async_register("ai_task", "generate_data", broken_ai, supports_response=SupportsResponse.ONLY)
    await _configured(hass, ai_task_entity="ai_task.gemini")
    await _panel(hass, "alarm_arm_away", code="4711")
    hass.states.async_set(PERSON, "on")
    await hass.async_block_till_done()
    assert hass.states.get(PANEL).state == "triggered"
    assert sirens


async def test_web_app(hass: HomeAssistant, mqtt_mock, hass_client_no_auth) -> None:
    await _setup(hass)
    async_mock_service(hass, "notify", "telefono")
    admin = await _configured(hass)
    link = await _call(hass, "alarm_create_link", {"user_id": "mario"}, admin, response=True)
    path = link["path"]
    token = path.rsplit("/", 1)[1]
    sensor = hass.states.get("sensor.rfid_users_casa")
    mario = next(u for u in sensor.attributes["users"] if u["user_id"] == "mario")
    assert mario["has_web_link"] is True
    assert token not in str(sensor.attributes)

    client = await hass_client_no_auth()
    page = await client.get(path)
    assert page.status == 200
    assert "Allarme" in await page.text()
    api = f"/api/{DOMAIN}/app/{token}"
    status = await (await client.get(api)).json()
    assert status["name"] == "Mario" and status["zones"] == ["Garage"] and status["armed"] is False

    await _panel(hass, "alarm_arm_away", code="4711")
    status = await (await client.get(api)).json()
    assert status["armed"] is True

    wrong = await client.post(api, json={"pin": "4711", "action": "disarm"})  # PIN di un altro utente
    assert wrong.status == 403
    ok = await client.post(api, json={"pin": "2580", "action": "disarm"})
    body = await ok.json()
    assert ok.status == 200 and body["ok"] is True and body["armed"] is False
    assert hass.states.get(PANEL).state == "armed_away"
    assert "garage" not in hass.states.get(PANEL).attributes["active_zones"]

    ok = await client.post(api, json={"pin": "2580", "action": "arm"})
    assert (await ok.json())["armed"] is True
    assert "garage" in hass.states.get(PANEL).attributes["active_zones"]

    await _call(hass, "alarm_revoke_link", {"user_id": "mario"}, admin)
    gone = await client.get(api)
    assert gone.status == 404


@pytest.mark.parametrize(("lang", "wrong_pin", "bad_link"), [
    ("en", "Wrong PIN.", "Invalid or revoked link."),
    ("de", "Falsche PIN.", "Ungültiger oder widerrufener Link."),
    ("it", "PIN errato.", "Link non valido o revocato."),
])
async def test_web_app_follows_home_assistant_language(
        hass: HomeAssistant, mqtt_mock, hass_client_no_auth, lang, wrong_pin, bad_link) -> None:
    hass.config.language = lang
    await _setup(hass)
    async_mock_service(hass, "notify", "telefono")
    admin = await _configured(hass)
    link = await _call(hass, "alarm_create_link", {"user_id": "mario"}, admin, response=True)
    token = link["path"].rsplit("/", 1)[1]
    client = await hass_client_no_auth()
    page = await (await client.get(link["path"])).text()
    assert f'window.RFID_LANG = "{lang}"' in page and f'<html lang="{lang}">' in page
    api = f"/api/{DOMAIN}/app/{token}"
    status = await (await client.get(api)).json()
    assert status["lang"] == lang
    wrong = await client.post(api, json={"pin": "4711", "action": "disarm"})
    assert (await wrong.json())["error"] == wrong_pin
    gone = await client.get(f"/api/{DOMAIN}/app/sbagliato")
    assert (await gone.json())["error"] == bad_link


async def test_web_app_lockout(hass: HomeAssistant, mqtt_mock, hass_client_no_auth) -> None:
    await _setup(hass)
    admin = await _configured(hass)
    link = await _call(hass, "alarm_create_link", {"user_id": "mario"}, admin, response=True)
    api = "/api/" + DOMAIN + "/app/" + link["path"].rsplit("/", 1)[1]
    client = await hass_client_no_auth()
    for _ in range(4):
        assert (await client.post(api, json={"pin": "0000", "action": "disarm"})).status == 403
    assert (await client.post(api, json={"pin": "0000", "action": "disarm"})).status == 429
    # Bloccato anche con il PIN giusto
    assert (await client.post(api, json={"pin": "2580", "action": "disarm"})).status == 429


async def test_state_survives_reload(hass: HomeAssistant, mqtt_mock) -> None:
    entry = await _setup(hass)
    await _configured(hass)
    await _panel(hass, "alarm_arm_night", code="4711")
    assert hass.states.get(PANEL).state == "armed_night"
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert hass.states.get(PANEL).state == "armed_night"


async def test_patrol(hass: HomeAssistant, mqtt_mock) -> None:
    await _setup(hass)
    admin = await _configured(hass)
    hass.states.async_set(KITCHEN, "unavailable")
    result = await _call(hass, "alarm_patrol", {}, admin, response=True)
    assert result["problems"] == [{"entity_id": KITCHEN, "problem": "missing", "hours": None}]


async def test_patrol_counts_repeated_zigbee_messages(hass: HomeAssistant, mqtt_mock) -> None:
    """Una finestra mai aperta che ripete "batteria 100%" è viva; se tace davvero, o sparisce, arriva l'avviso."""
    import json

    from homeassistant.helpers import device_registry as dr, entity_registry as er
    from pytest_homeassistant_custom_component.common import async_fire_mqtt_message

    await _setup(hass)
    notes = async_mock_service(hass, "notify", "telefono")
    admin = await _configured(hass)
    topic = "zigbee2mqtt/Finestra Bagno"
    device = {"identifiers": ["zigbee2mqtt_0x01"], "name": "Finestra Bagno"}
    async_fire_mqtt_message(hass, "homeassistant/binary_sensor/0x01/contact/config", json.dumps({
        "name": "Contact", "unique_id": "0x01_contact", "state_topic": topic, "device": device, "device_class": "window",
        "value_template": "{{ value_json.contact }}", "payload_on": False, "payload_off": True}))
    async_fire_mqtt_message(hass, "homeassistant/sensor/0x01/battery/config", json.dumps({
        "name": "Battery", "unique_id": "0x01_battery", "state_topic": topic, "device": device,
        "device_class": "battery", "unit_of_measurement": "%", "value_template": "{{ value_json.battery }}"}))
    await hass.async_block_till_done()
    window = er.async_get(hass).async_get_entity_id("binary_sensor", "mqtt", "0x01_contact")
    assert window
    await _call(hass, "alarm_set_sensor", {"entity_id": window, "zone": "piano_terra"}, admin)
    runtime = hass.data[DOMAIN][hass.config_entries.async_entries(DOMAIN)[0].entry_id]["alarm"]
    start = time.time()

    def says(at, battery=100, retain=False):
        seen = dt_util.utc_from_timestamp(at).isoformat()
        async_fire_mqtt_message(hass, topic, json.dumps({"contact": True, "battery": battery, "last_seen": seen}), retain=retain)

    async def patrol(at):
        notes.clear()
        with patch("custom_components.rfid_access_control.alarm_runtime.time.time", return_value=at):
            await runtime._patrol_tick()
        await hass.async_block_till_done()
        return [p["problem"] for p in runtime.patrol_problems if p["entity_id"] == window]

    says(start)
    await hass.async_block_till_done()
    # 80 ore dopo ripete gli stessi valori: nessun problema, nessuna notifica
    later = start + 80 * 3600
    with patch("custom_components.rfid_access_control.alarm_runtime.time.time", return_value=later):
        says(later - 1800)
        await hass.async_block_till_done()
    assert await patrol(later) == []
    assert not [n for n in notes if "Finestra Bagno" in n.data["message"]]
    # un vecchio messaggio conservato dal broker non lo fa sembrare vivo
    says(start, retain=True)
    await hass.async_block_till_done()
    # tace per più di 3 ore: avviso
    assert await patrol(later + 4 * 3600) == ["silent"]
    assert [n for n in notes if "Finestra Bagno" in n.data["message"]]
    # parla ma con la batteria scarica: avviso
    end = later + 5 * 3600
    with patch("custom_components.rfid_access_control.alarm_runtime.time.time", return_value=end):
        says(end, battery=9)
        await hass.async_block_till_done()
    assert await patrol(end) == ["battery"]
    assert [n for n in notes if "Finestra Bagno" in n.data["message"]]
    # sparito: avviso
    hass.states.async_set(window, "unavailable")
    assert await patrol(end) == ["missing"]


async def test_alarm_survives_a_downgrade_to_1x(hass: HomeAssistant, mqtt_mock) -> None:
    """La 1.4.1 riscrive il file senza allarme: tornando alla 2.x zone, sensori e permessi ci sono ancora."""
    import json
    from pathlib import Path

    entry = await _setup(hass)
    admin = await _configured(hass)
    store = Path(hass.config.path("rfid_access_control")) / "casa.json"
    before = json.loads(store.read_text())
    assert json.loads(store.with_name("casa.backup.json").read_text()) == before
    await _panel(hass, "alarm_arm_away")

    def old_version_saves():
        data = json.loads(store.read_text())
        for key in ("_alarm", "_alarm_state", "_alarm_events"):
            data.pop(key, None)
        for user in data["users"].values():
            for key in [k for k in user if k.startswith("alarm_") or k in ("web_token_hash", "notify_on_use")]:
                user.pop(key)
        data["users"]["mario"]["user_name"] = "Mario nuovo"
        del data["users"]["paolo"]["rfid"]
        data["users"]["paolo"]["rfid"] = "AABB"
        store.write_text(json.dumps(data))

    await _restart(hass, entry, old_version_saves)
    after = json.loads(store.read_text())
    assert after["_alarm"]["sensors"] == before["_alarm"]["sensors"]
    assert after["_alarm"]["cameras"] == before["_alarm"]["cameras"]
    assert after["_alarm"]["settings"] == before["_alarm"]["settings"]
    assert after["users"]["mario"]["alarm_zones"] == ["garage"] and after["users"]["paolo"]["alarm_disarm"] is True
    assert after["users"]["mario"]["user_name"] == "Mario nuovo" and after["users"]["paolo"]["rfid"] == "AABB"
    assert after["_admin_pin"] == before["_admin_pin"]
    assert hass.states.get(PANEL).state == "disarmed"
    await _panel(hass, "alarm_arm_away")
    await _panel(hass, "alarm_disarm", code="4711")
    assert hass.states.get(PANEL).state == "disarmed"


async def test_damaged_file_comes_back_from_the_copy(hass: HomeAssistant, mqtt_mock) -> None:
    import json
    from pathlib import Path

    entry = await _setup(hass)
    await _configured(hass)
    store = Path(hass.config.path("rfid_access_control")) / "casa.json"
    before = json.loads(store.read_text())
    await _restart(hass, entry, lambda: store.write_text('{"_admin_pin": "82'))
    after = json.loads(store.read_text())
    assert after["users"].keys() == before["users"].keys() and after["_alarm"] == before["_alarm"]
    assert store.with_name("casa.json.corrupt").exists()


async def _restart(hass, entry, change=None):
    """Simula un riavvio: si scarica l'integrazione, si cambia lo stato, si ricarica."""
    assert await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()
    if change:
        change()
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    async_fire_time_changed(hass, dt_util.utcnow() + timedelta(seconds=60))
    await hass.async_block_till_done()


async def test_restart_window_opened_while_off(hass: HomeAssistant, mqtt_mock) -> None:
    entry = await _setup(hass)
    sirens = async_mock_service(hass, "siren", "turn_on")
    notes = async_mock_service(hass, "notify", "telefono")
    await _configured(hass)
    await _panel(hass, "alarm_arm_away", code="4711")
    await _restart(hass, entry, lambda: hass.states.async_set(KITCHEN, "on", {"device_class": "window"}))
    assert hass.states.get(PANEL).state == "triggered"
    assert sirens
    assert any(c.data["title"] == "ALLARME" for c in notes)


async def test_restart_nothing_changed_sends_reminder(hass: HomeAssistant, mqtt_mock) -> None:
    entry = await _setup(hass)
    sirens = async_mock_service(hass, "siren", "turn_on")
    notes = async_mock_service(hass, "notify", "telefono")
    await _configured(hass)
    await _panel(hass, "alarm_arm_night", code="4711")
    await _restart(hass, entry, lambda: hass.states.async_set(GARAGE, "unavailable"))
    assert hass.states.get(PANEL).state == "armed_night"
    assert not sirens
    reminder = [c for c in notes if c.data["title"] == "Allarme ancora inserito"]
    assert reminder and "Portone garage" in reminder[-1].data["message"]


async def test_restart_during_alarm_resounds(hass: HomeAssistant, mqtt_mock) -> None:
    entry = await _setup(hass)
    sirens = async_mock_service(hass, "siren", "turn_on")
    async_mock_service(hass, "notify", "telefono")
    await _configured(hass)
    await _panel(hass, "alarm_arm_away", code="4711")
    hass.states.async_set(KITCHEN, "on", {"device_class": "window"})
    await hass.async_block_till_done()
    assert hass.states.get(PANEL).state == "triggered"
    count = len(sirens)
    await _restart(hass, entry)
    assert hass.states.get(PANEL).state == "triggered"
    assert len(sirens) > count


async def test_restart_after_silence_keeps_quiet(hass: HomeAssistant, mqtt_mock) -> None:
    entry = await _setup(hass)
    sirens = async_mock_service(hass, "siren", "turn_on")
    async_mock_service(hass, "siren", "turn_off")
    async_mock_service(hass, "notify", "telefono")
    admin = await _configured(hass)
    await _call(hass, "alarm_settings", {"photos": 0}, admin)
    await _panel(hass, "alarm_arm_away", code="4711")
    hass.states.async_set(KITCHEN, "on", {"device_class": "window"})
    await hass.async_block_till_done()
    await _call(hass, "alarm_silence", {}, admin)
    assert hass.states.get(PANEL).state == "armed_away"
    count = len(sirens)
    await _restart(hass, entry)
    assert hass.states.get(PANEL).state == "armed_away"
    assert len(sirens) == count


async def test_smoke_siren_uses_burglar_tone_and_is_not_stopped_during_fire(hass: HomeAssistant, mqtt_mock) -> None:
    """Sirena del rilevatore di fumo: tono ladro; mai spenta se c'è fumo."""
    await _setup(hass)
    on = async_mock_service(hass, "siren", "turn_on")
    off = async_mock_service(hass, "siren", "turn_off")
    async_mock_service(hass, "notify", "telefono")
    hass.states.async_set("siren.sensore_fumo", "off", {
        "available_tones": ["burglar", "fire", "emergency"], "supported_features": 31})
    await _configured(hass)
    admin = await _admin(hass)
    await _call(hass, "alarm_settings", {"sirens": ["siren.sensore_fumo", "siren.sirena"]}, admin)
    await _panel(hass, "alarm_arm_away", code="4711")
    hass.states.async_set(KITCHEN, "on", {"device_class": "window"})
    await hass.async_block_till_done()
    smoke = next(c for c in on if c.data["entity_id"] == "siren.sensore_fumo")
    assert smoke.data["tone"] == "burglar" and smoke.data["duration"] == 60
    plain = next(c for c in on if c.data["entity_id"] == "siren.sirena")
    assert "tone" not in plain.data
    # C'è fumo: disinserire l'allarme non deve spegnere le sirene
    hass.states.async_set("binary_sensor.sensore_fumo_smoke", "on", {"device_class": "smoke"})
    await _panel(hass, "alarm_disarm", code="4711")
    assert hass.states.get(PANEL).state == "disarmed"
    assert not off
    # Senza fumo sì
    hass.states.async_set("binary_sensor.sensore_fumo_smoke", "off", {"device_class": "smoke"})
    await _panel(hass, "alarm_arm_away", code="4711")
    hass.states.async_set(KITCHEN, "off", {"device_class": "window"})
    await hass.async_block_till_done()
    await _panel(hass, "alarm_disarm", code="4711")
    assert {c.data["entity_id"] for c in off} == {"siren.sensore_fumo", "siren.sirena"}


async def test_zones_from_the_card(hass: HomeAssistant, mqtt_mock) -> None:
    """Card: una zona si inserisce senza PIN e si disinserisce con il PIN."""
    await _setup(hass)
    async_mock_service(hass, "notify", "telefono")
    await _configured(hass, exit_delay=30)
    user = await hass.auth.async_create_user("Sara HA", group_ids=["system-users"])
    ctx = Context(user_id=user.id)
    await hass.services.async_call(DOMAIN, "alarm_zones", {"action": "arm", "zones": ["garage"]}, blocking=True, context=ctx)
    state = hass.states.get(PANEL)
    assert state.state == "arming" and state.attributes["active_zones"] == ["garage"]
    await hass.services.async_call(DOMAIN, "alarm_zones", {"action": "arm", "zones": ["esterno"]}, blocking=True, context=ctx)
    state = hass.states.get(PANEL)
    assert set(state.attributes["active_zones"]) == {"garage", "esterno"}
    assert "esterno" in state.attributes["zone_exit"]
    with pytest.raises(HomeAssistantError):
        await hass.services.async_call(DOMAIN, "alarm_zones", {"action": "disarm", "zones": ["garage"]}, blocking=True, context=ctx)
    with pytest.raises(HomeAssistantError):  # Mario può solo il garage
        await hass.services.async_call(DOMAIN, "alarm_zones", {"action": "disarm", "zones": ["esterno"], "code": "2580"},
                                       blocking=True, context=ctx)
    await hass.services.async_call(DOMAIN, "alarm_zones", {"action": "disarm", "zones": ["garage"], "code": "2580"},
                                   blocking=True, context=ctx)
    await hass.async_block_till_done()
    state = hass.states.get(PANEL)
    assert state.attributes["active_zones"] == ["esterno"] and state.attributes["changed_by"] == "Mario"


async def test_web_app_zones_and_countdown(hass: HomeAssistant, mqtt_mock, hass_client_no_auth) -> None:
    await _setup(hass)
    async_mock_service(hass, "notify", "telefono")
    admin = await _configured(hass, exit_delay=60)
    await _call(hass, "alarm_set_user", {"user_id": "mario", "alarm_zones": ["garage", "esterno"]}, admin)
    link = await _call(hass, "alarm_create_link", {"user_id": "mario"}, admin, response=True)
    api = f"/api/{DOMAIN}/app/" + link["path"].rsplit("/", 1)[1]
    client = await hass_client_no_auth()
    status = await (await client.get(api)).json()
    assert [z["id"] for z in status["zone_list"]] == ["garage", "esterno"]
    assert status["server_now"] > 0 and status["exit_total"] == 60
    res = await client.post(api, json={"pin": "2580", "action": "arm", "zones": ["esterno"]})
    body = await res.json()
    assert res.status == 200 and body["state"] == "arming" and body["exit_until"] > body["server_now"]
    assert [z["id"] for z in body["zone_list"] if z["armed"]] == ["esterno"]
    res = await client.post(api, json={"pin": "2580", "action": "arm", "zones": ["piano_terra"]})
    assert res.status == 400
    assert hass.states.get(PANEL).attributes["active_zones"] == ["esterno"]


async def test_user_made_zones(hass: HomeAssistant, mqtt_mock) -> None:
    """Le zone le crea l'utente: crea, rinomina, Notte, sposta sensori, elimina solo se vuota."""
    await _setup(hass)
    admin = await _configured(hass)
    await _call(hass, "alarm_zone_save", {"name": "Interno", "night": False}, admin)
    zones = hass.states.get(PANEL).attributes["zones"]
    assert {"id": "interno", "name": "Interno"} in zones
    assert "interno" not in hass.states.get(PANEL).attributes["night_zones"]
    with pytest.raises(HomeAssistantError):
        await _call(hass, "alarm_zone_save", {"name": "interno"}, admin)
    await _call(hass, "alarm_zone_save", {"zone": "interno", "name": "Casa dentro", "night": True}, admin)
    attrs = hass.states.get(PANEL).attributes
    assert {"id": "interno", "name": "Casa dentro"} in attrs["zones"] and "interno" in attrs["night_zones"]
    await _call(hass, "alarm_set_sensor", {"entity_id": KITCHEN, "zone": "interno"}, admin)
    with pytest.raises(HomeAssistantError):
        await _call(hass, "alarm_zone_remove", {"zone": "interno"}, admin)
    await _call(hass, "alarm_set_user", {"user_id": "mario", "alarm_zones": ["garage", "interno"]}, admin)
    await _call(hass, "alarm_set_sensor", {"entity_id": KITCHEN, "zone": "piano_terra"}, admin)
    await _call(hass, "alarm_zone_remove", {"zone": "interno"}, admin)
    assert all(z["id"] != "interno" for z in hass.states.get(PANEL).attributes["zones"])
    mario = next(u for u in hass.states.get("sensor.rfid_users_casa").attributes["users"] if u["user_id"] == "mario")
    assert mario["alarm_zones"] == ["garage"]


async def test_cannot_delete_zone_while_armed(hass: HomeAssistant, mqtt_mock) -> None:
    await _setup(hass)
    admin = await _configured(hass)
    await _call(hass, "alarm_zone_save", {"name": "Soffitta"}, admin)
    await _panel(hass, "alarm_arm_away", code="4711")
    with pytest.raises(HomeAssistantError):
        await _call(hass, "alarm_zone_remove", {"zone": "soffitta"}, admin)


async def test_photo_series_when_alarm_goes_off(hass: HomeAssistant, mqtt_mock, tmp_path) -> None:
    """Quando scatta: più foto per ogni telecamera, salvate in /media e mandate una per una."""
    await _setup(hass)
    hass.config.media_dirs = {"local": str(tmp_path)}
    async_mock_service(hass, "siren", "turn_on")
    shots = async_mock_service(hass, "camera", "snapshot")
    notes = async_mock_service(hass, "notify", "telefono")
    admin = await _configured(hass)
    await _call(hass, "alarm_settings", {"photos": 2, "photo_interval": 1}, admin)
    await _call(hass, "alarm_set_camera", {"person_entity": PERSON, "camera_entity": "camera.ingresso", "name": "Ingresso",
                                           "zone": "esterno"}, admin)
    await _panel(hass, "alarm_arm_away", code="4711")
    hass.states.async_set(KITCHEN, "on", {"device_class": "window"})
    await hass.async_block_till_done()
    assert hass.states.get(PANEL).state == "triggered"
    assert len(shots) == 2
    assert shots[0].data["entity_id"] == "camera.ingresso"
    assert shots[0].data["filename"].startswith(str(tmp_path / "rfid_alarm"))
    photos = [c for c in notes if c.data["title"].startswith("Foto ")]
    assert [c.data["title"] for c in photos] == ["Foto 1/2 · Ingresso", "Foto 2/2 · Ingresso"]
    assert photos[0].data["data"]["image"].startswith("/media/local/rfid_alarm/")
    assert photos[0].data["data"]["push"]["thread-id"] == "rfid_alarm_photos"


async def test_no_photos_when_turned_off(hass: HomeAssistant, mqtt_mock, tmp_path) -> None:
    await _setup(hass)
    hass.config.media_dirs = {"local": str(tmp_path)}
    async_mock_service(hass, "siren", "turn_on")
    shots = async_mock_service(hass, "camera", "snapshot")
    async_mock_service(hass, "notify", "telefono")
    admin = await _configured(hass)
    await _call(hass, "alarm_settings", {"photos": 0}, admin)
    await _panel(hass, "alarm_arm_away", code="4711")
    hass.states.async_set(KITCHEN, "on", {"device_class": "window"})
    await hass.async_block_till_done()
    assert not shots


async def test_event_log(hass: HomeAssistant, mqtt_mock) -> None:
    """Il registro dice quando ha suonato e chi ha inserito/disinserito, e sopravvive al riavvio."""
    entry = await _setup(hass)
    async_mock_service(hass, "siren", "turn_on")
    async_mock_service(hass, "notify", "telefono")
    admin = await _configured(hass)
    await _call(hass, "alarm_settings", {"photos": 0}, admin)
    await _panel(hass, "alarm_arm_away", code="4711")
    hass.states.async_set(KITCHEN, "on", {"device_class": "window"})
    await hass.async_block_till_done()
    await _panel(hass, "alarm_disarm", code="4711")
    events = hass.states.get(PANEL).attributes["events"]
    titles = [e["title"] for e in events]
    assert titles[:3] == ["Allarme disinserito", "ALLARME", "Allarme inserito"]
    assert events[1]["kind"] == "alarm" and "Finestra cucina" in events[1]["text"]
    assert events[0]["time"] >= events[1]["time"] > 0
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert [e["title"] for e in hass.states.get(PANEL).attributes["events"]][:3] == titles[:3]



async def test_stop_siren_keeps_alarm_on(hass: HomeAssistant, mqtt_mock, hass_client_no_auth) -> None:
    """Ferma sirena con il PIN: la sirena si spegne, l'allarme resta attivo e scatta di nuovo."""
    await _setup(hass)
    on = async_mock_service(hass, "siren", "turn_on")
    off = async_mock_service(hass, "siren", "turn_off")
    async_mock_service(hass, "notify", "telefono")
    admin = await _configured(hass)
    await _call(hass, "alarm_settings", {"photos": 0}, admin)
    user = await hass.auth.async_create_user("Sara HA", group_ids=["system-users"])
    ctx = Context(user_id=user.id)
    await _panel(hass, "alarm_arm_away", code="4711")
    hass.states.async_set(KITCHEN, "on", {"device_class": "window"})
    await hass.async_block_till_done()
    assert hass.states.get(PANEL).state == "triggered"
    with pytest.raises(HomeAssistantError):  # senza PIN, utente normale
        await hass.services.async_call(DOMAIN, "alarm_stop_siren", {}, blocking=True, context=ctx)
    with pytest.raises(HomeAssistantError):  # Mario (solo garage) non ferma un allarme del piano terra
        await hass.services.async_call(DOMAIN, "alarm_stop_siren", {"code": "2580"}, blocking=True, context=ctx)
    await hass.services.async_call(DOMAIN, "alarm_stop_siren", {"code": "4711"}, blocking=True, context=ctx)
    await hass.async_block_till_done()
    assert hass.states.get(PANEL).state == "armed_away"
    assert {c.data["entity_id"] for c in off} == {"siren.sirena"}
    count = len(on)
    hass.states.async_set(FRONT, "on", {"device_class": "door"})
    await hass.async_block_till_done()
    assert hass.states.get(PANEL).state == "triggered"
    assert len(on) > count
    titles = [e["title"] for e in hass.states.get(PANEL).attributes["events"]]
    assert "Sirena fermata" in titles
    # Dalla web app
    link = await _call(hass, "alarm_create_link", {"user_id": "paolo"}, admin, response=True)
    api = f"/api/{DOMAIN}/app/" + link["path"].rsplit("/", 1)[1]
    client = await hass_client_no_auth()
    status = await (await client.get(api)).json()
    assert status["can_silence"] is True and status["events"]
    res = await client.post(api, json={"pin": "4711", "action": "silence"})
    body = await res.json()
    assert res.status == 200 and body["state"] == "armed_away" and body["can_silence"] is False


async def test_discover_cameras(hass: HomeAssistant, mqtt_mock) -> None:
    """Le telecamere con il sensore persona si trovano da sole; i doppioni via NVR no."""
    from homeassistant.helpers import device_registry as dr, entity_registry as er

    entry = await _setup(hass)
    admin = await _configured(hass)
    devices = dr.async_get(hass)
    entities = er.async_get(hass)
    nvr = devices.async_get_or_create(config_entry_id=entry.entry_id, identifiers={("test", "nvr")}, name="NVR")
    direct = devices.async_get_or_create(config_entry_id=entry.entry_id, identifiers={("test", "cortile")}, name="Cortile")
    try:  # Home Assistant recente: via_device_id
        via = devices.async_get_or_create(config_entry_id=entry.entry_id, identifiers={("test", "cortile_nvr")},
                                          name="Cortile", via_device_id=nvr.id)
    except TypeError:  # versioni precedenti
        via = devices.async_get_or_create(config_entry_id=entry.entry_id, identifiers={("test", "cortile_nvr")},
                                          name="Cortile", via_device=("test", "nvr"))
    for dev, suffix in ((direct, ""), (via, "_2")):
        entities.async_get_or_create("binary_sensor", "test", f"person{suffix}", device_id=dev.id,
                                     suggested_object_id=f"cortile_persona{suffix}", translation_key="person")
        entities.async_get_or_create("camera", "test", f"snap{suffix}", device_id=dev.id,
                                     suggested_object_id=f"cortile_istantanee_lente_scorrevole_0{suffix}")
        entities.async_get_or_create("camera", "test", f"fluent{suffix}", device_id=dev.id,
                                     suggested_object_id=f"cortile_lente_scorrevole_0{suffix}")
    await hass.async_block_till_done()
    found = await _call(hass, "alarm_discover_cameras", {}, admin, response=True)
    assert found["cameras"] == [{"person_entity": "binary_sensor.cortile_persona",
                                 "camera_entity": "camera.cortile_lente_scorrevole_0", "name": "Cortile", "device": "Cortile"}]
    await _call(hass, "alarm_set_camera", {"person_entity": "binary_sensor.cortile_persona",
                                           "camera_entity": "camera.cortile_lente_scorrevole_0", "name": "Cortile",
                                           "zone": "esterno"}, admin)
    found = await _call(hass, "alarm_discover_cameras", {}, admin, response=True)
    assert found["cameras"] == []
    cams = hass.states.get(PANEL).attributes["cameras"]
    assert any(c["name"] == "Cortile" and c["zone"] == "esterno" for c in cams)


async def test_virtual_keypad_like_zigbee(hass: HomeAssistant, mqtt_mock) -> None:
    """Tastierino virtuale: codice + tasto esegue le azioni e comanda l'allarme."""
    await _setup(hass)
    gate = async_mock_service(hass, "switch", "turn_on")
    async_mock_service(hass, "notify", "telefono")
    admin = await _configured(hass)
    await _call(hass, "add_action", {"user_id": "paolo", "action_name": "Apri cancello", "action_entity": "switch.cancello",
                                     "action_service": "switch.turn_on", "keypad_action": "any"}, admin)
    user = await hass.auth.async_create_user("Sara HA", group_ids=["system-users"])
    ctx = Context(user_id=user.id)

    async def press(code, key):
        return await hass.services.async_call(DOMAIN, "keypad_press", {"code": code, "keypad_action": key},
                                              blocking=True, context=ctx, return_response=True)

    r = await press("4711", "any")
    assert r["granted"] and r["user_name"] == "Paolo" and r["actions"] == 1
    assert gate and gate[-1].data["entity_id"] == "switch.cancello"
    r = await press("4711", "arm_all_zones")
    await hass.async_block_till_done()
    assert r["granted"] and hass.states.get(PANEL).state == "armed_away"
    r = await press("4711", "disarm")
    await hass.async_block_till_done()
    assert hass.states.get(PANEL).state == "disarmed"
    r = await press("0001", "any")
    assert r["granted"] is False and r["reason"] == "unknown_code"
    sensor = hass.states.get("sensor.rfid_users_casa")
    paolo = next(u for u in sensor.attributes["users"] if u["user_id"] == "paolo")
    assert paolo["access_count"] == 3  # ogni pressione conta una volta sola


async def test_web_app_runs_actions(hass: HomeAssistant, mqtt_mock, hass_client_no_auth) -> None:
    await _setup(hass)
    gate = async_mock_service(hass, "switch", "turn_on")
    async_mock_service(hass, "notify", "telefono")
    admin = await _configured(hass)
    await _call(hass, "add_action", {"user_id": "mario", "action_name": "Apri cancello", "action_entity": "switch.cancello",
                                     "action_service": "switch.turn_on", "keypad_action": "any"}, admin)
    link = await _call(hass, "alarm_create_link", {"user_id": "mario"}, admin, response=True)
    api = f"/api/{DOMAIN}/app/" + link["path"].rsplit("/", 1)[1]
    client = await hass_client_no_auth()
    status = await (await client.get(api)).json()
    assert status["actions"] == ["Apri cancello"] and status["actions_blocked"] == ""
    assert (await client.post(api, json={"pin": "1111", "action": "run", "name": "Apri cancello"})).status == 403
    assert (await client.post(api, json={"pin": "2580", "action": "run", "name": "Altro"})).status == 400
    res = await client.post(api, json={"pin": "2580", "action": "run", "name": "Apri cancello"})
    body = await res.json()
    assert res.status == 200 and body["ok"] and body["message"] == "Fatto: Apri cancello."
    assert gate and gate[-1].data["entity_id"] == "switch.cancello"
    # Fuori dai suoi giorni e orari l'azione non parte
    await _call(hass, "alarm_set_user", {"user_id": "mario", "alarm_days": [], "alarm_time_from": "00:00",
                                         "alarm_time_to": "00:01"}, admin)
    status = await (await client.get(api)).json()
    assert status["actions_blocked"]


async def test_alarm_needs_disclaimer_accepted(hass: HomeAssistant, mqtt_mock) -> None:
    """Il modulo allarme si accende solo accettando l'esclusione di responsabilità."""
    entry = await _setup(hass, alarm=False)
    flow = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(
        flow["flow_id"], {"mqtt_topic": TOPIC, "tamper_delay": 3, "alarm_enabled": True, "alarm_accept": False})
    assert result["type"] == "form" and result["errors"] == {"alarm_accept": "alarm_accept_required"}
    result = await hass.config_entries.options.async_configure(
        flow["flow_id"], {"mqtt_topic": TOPIC, "tamper_delay": 3, "alarm_enabled": True, "alarm_accept": True})
    assert result["type"] == "create_entry"
    assert entry.options["alarm_enabled"] is True and entry.options["alarm_accept"] is True
    await hass.async_block_till_done()
    assert hass.states.get(PANEL) is not None


async def test_existing_alarm_not_blocked_by_disclaimer(hass: HomeAssistant, mqtt_mock) -> None:
    """Chi aveva già il modulo acceso (beta) non deve riaccettare per cambiare altre opzioni."""
    entry = await _setup(hass, alarm=True)
    flow = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(
        flow["flow_id"], {"mqtt_topic": TOPIC, "tamper_delay": 5, "alarm_enabled": True})
    assert result["type"] == "create_entry"


async def _pass_time(hass, seconds):
    """Fa passare il tempo dell'allarme (time.time) e dei timer di Home Assistant."""
    import custom_components.rfid_access_control.alarm_runtime as art

    from unittest.mock import MagicMock

    later = time.time() + seconds
    fake = MagicMock()
    fake.time.return_value = later
    with patch.object(art, "time", fake):
        async_fire_time_changed(hass, dt_util.utcnow() + timedelta(seconds=seconds))
        await hass.async_block_till_done()
        await hass.async_block_till_done()


async def test_arm_with_chosen_delay_notifies_who_armed(hass: HomeAssistant, mqtt_mock) -> None:
    """Dalla card: inserimento con ritardo (rotella) e notifica "inserito" al telefono di chi ha inserito."""
    await _setup(hass)
    family = async_mock_service(hass, "notify", "telefono")
    phone = async_mock_service(hass, "notify", "mobile_app_iphone_paolo")
    await _configured(hass, exit_delay=60)
    ha_user = await hass.auth.async_create_user("Paolo", group_ids=["system-users"])
    MockConfigEntry(domain="mobile_app", data={"user_id": ha_user.id, "device_name": "iPhone Paolo"}).add_to_hass(hass)
    ctx = Context(user_id=ha_user.id)
    await _call(hass, "alarm_zones", {"action": "arm", "mode": "night", "delay": 120}, ctx)
    await hass.async_block_till_done()
    state = hass.states.get(PANEL)
    assert state.state == "arming" and state.attributes["exit_total"] == 120
    assert family[-1].data["title"] == "Inserimento allarme" and "2:00 min" in family[-1].data["message"]
    assert not phone
    await _pass_time(hass, 125)
    assert hass.states.get(PANEL).state == "armed_night"
    assert phone and phone[-1].data["title"] == "Allarme inserito"
    assert "Inserimento avvenuto: Notte" in phone[-1].data["message"]
    assert family[-1].data["title"] == "Inserimento allarme"  # gli altri non ricevono il secondo avviso
    with pytest.raises(HomeAssistantError):
        await _call(hass, "alarm_zones", {"action": "arm", "mode": "away", "delay": 301}, ctx)


async def test_arm_now_skips_exit_time(hass: HomeAssistant, mqtt_mock) -> None:
    await _setup(hass)
    notes = async_mock_service(hass, "notify", "telefono")
    admin = await _configured(hass, exit_delay=60)
    await _call(hass, "alarm_zones", {"action": "arm", "mode": "away", "delay": 0}, admin)
    await hass.async_block_till_done()
    assert hass.states.get(PANEL).state == "armed_away"
    assert notes[-1].data["title"] == "Allarme inserito"


async def test_web_app_delay_and_user_phone(hass: HomeAssistant, mqtt_mock, hass_client_no_auth) -> None:
    """Web app: ritardo scelto; a fine ritardo avvisa i telefoni scelti per l'utente."""
    await _setup(hass)
    family = async_mock_service(hass, "notify", "telefono")
    mario_phone = async_mock_service(hass, "notify", "mobile_app_mario")
    admin = await _configured(hass, exit_delay=60)
    await _call(hass, "alarm_set_user", {"user_id": "mario", "alarm_notify": ["mobile_app_mario"]}, admin)
    link = await _call(hass, "alarm_create_link", {"user_id": "mario"}, admin, response=True)
    api = f"/api/{DOMAIN}/app/" + link["path"].rsplit("/", 1)[1]
    client = await hass_client_no_auth()
    res = await client.post(api, json={"pin": "2580", "action": "arm", "zones": ["garage"], "delay": 400})
    assert res.status == 400
    res = await client.post(api, json={"pin": "2580", "action": "arm", "zones": ["garage"], "delay": 90})
    body = await res.json()
    assert res.status == 200 and body["state"] == "arming" and body["exit_total"] == 90
    assert "1:30 min" in body["message"]
    await _pass_time(hass, 95)
    assert hass.states.get(PANEL).state == "armed_away"
    assert mario_phone and mario_phone[-1].data["title"] == "Allarme inserito"
    mario = next(u for u in hass.states.get("sensor.rfid_users_casa").attributes["users"] if u["user_id"] == "mario")
    assert mario["alarm_notify"] == ["notify.mobile_app_mario"]
    assert not [n for n in family if n.data["title"] == "Allarme inserito"]


WATER = "binary_sensor.allagamento_bagno"


async def test_duress_code_disarms_and_warns_quietly(hass: HomeAssistant, mqtt_mock, hass_client_no_auth) -> None:
    """Anti-rapina: il PIN +1 disinserisce come sempre; avviso critico agli altri, niente nel registro."""
    await _setup(hass)
    family = async_mock_service(hass, "notify", "telefono")
    mario_phone = async_mock_service(hass, "notify", "mobile_app_mario")
    sirens = async_mock_service(hass, "siren", "turn_on")
    admin = await _configured(hass)
    await _call(hass, "alarm_settings", {"duress": True, "notify": ["notify.telefono", "notify.mobile_app_mario"]}, admin)
    await _call(hass, "alarm_set_user", {"user_id": "mario", "alarm_notify": ["notify.mobile_app_mario"]}, admin)
    events = []
    hass.bus.async_listen("rfid_alarm_duress", lambda e: events.append(e))
    await _panel(hass, "alarm_arm_away", code="4711")
    await _panel(hass, "alarm_disarm", code="4712")  # Paolo minacciato
    await hass.async_block_till_done()
    assert hass.states.get(PANEL).state == "disarmed"
    assert not sirens
    assert events and events[-1].data["user_name"] == "Paolo"
    duress = [n for n in family if n.data["title"] == "ANTI-RAPINA"]
    assert duress and duress[-1].data["data"]["push"]["interruption-level"] == "critical"
    assert not [e for e in hass.states.get(PANEL).attributes["events"] if "RAPINA" in e["title"].upper()]
    # Dalla web app: il telefono di Mario non riceve il suo avviso
    link = await _call(hass, "alarm_create_link", {"user_id": "mario"}, admin, response=True)
    api = f"/api/{DOMAIN}/app/" + link["path"].rsplit("/", 1)[1]
    client = await hass_client_no_auth()
    await _panel(hass, "alarm_arm_away", code="4711")
    before = len([n for n in mario_phone if n.data["title"] == "ANTI-RAPINA"])
    assert before == 1  # l'avviso di Paolo arriva anche a Mario
    res = await client.post(api, json={"pin": "2581", "action": "disarm"})
    assert res.status == 200
    await hass.async_block_till_done()
    assert len([n for n in family if n.data["title"] == "ANTI-RAPINA"]) == 2
    assert len([n for n in mario_phone if n.data["title"] == "ANTI-RAPINA"]) == before
    # Spento: il PIN +1 è solo un PIN sbagliato
    await _call(hass, "alarm_settings", {"duress": False}, admin)
    with pytest.raises(HomeAssistantError):
        await _panel(hass, "alarm_disarm", code="4712")


async def test_open_sensor_blocks_or_bypass(hass: HomeAssistant, mqtt_mock) -> None:
    await _setup(hass)
    sirens = async_mock_service(hass, "siren", "turn_on")
    async_mock_service(hass, "notify", "telefono")
    admin = await _configured(hass)
    await _call(hass, "alarm_settings", {"arm_check": "block"}, admin)
    hass.states.async_set(KITCHEN, "on", {"device_class": "window", "friendly_name": "Finestra cucina"})
    hass.states.async_set(GARAGE, "unavailable", {"friendly_name": "Portone garage"})
    await hass.async_block_till_done()
    preview = await _call(hass, "alarm_arm_preview", {"mode": "away"}, admin, response=True)
    assert {(p["entity_id"], p["problem"]) for p in preview["problems"]} == {(KITCHEN, "open"), (GARAGE, "missing")}
    assert preview["block"] is True
    with pytest.raises(HomeAssistantError, match="Finestra cucina"):
        await _call(hass, "alarm_zones", {"action": "arm", "mode": "away", "delay": 0}, admin)
    assert hass.states.get(PANEL).state == "disarmed"
    await _call(hass, "alarm_zones", {"action": "arm", "mode": "away", "delay": 0, "bypass": [KITCHEN, GARAGE]}, admin)
    await hass.async_block_till_done()
    state = hass.states.get(PANEL)
    assert state.state == "armed_away" and set(state.attributes["bypassed"]) == {KITCHEN, GARAGE}
    hass.states.async_set(KITCHEN, "off", {"device_class": "window"})
    await hass.async_block_till_done()
    assert hass.states.get(PANEL).state == "armed_away" and not sirens
    await _panel(hass, "alarm_disarm", code="4711")
    assert hass.states.get(PANEL).attributes["bypassed"] == []


async def test_always_zone_and_walk_test(hass: HomeAssistant, mqtt_mock) -> None:
    await _setup(hass)
    sirens = async_mock_service(hass, "siren", "turn_on")
    notes = async_mock_service(hass, "notify", "telefono")
    admin = await _configured(hass)
    hass.states.async_set(WATER, "off", {"device_class": "moisture", "friendly_name": "Allagamento bagno"})
    await _call(hass, "alarm_set_sensor", {"entity_id": WATER, "zone": "piano_terra", "kind": "always"}, admin)
    # Prova sensori: niente sirena, il sensore viene spuntato
    await _call(hass, "alarm_test", {"action": "start"}, admin)
    hass.states.async_set(FRONT, "on", {"device_class": "door"})
    hass.states.async_set(WATER, "on", {"device_class": "moisture"})
    await hass.async_block_till_done()
    attrs = hass.states.get(PANEL).attributes
    assert set(attrs["test_seen"]) == {FRONT, WATER} and attrs["test_until"]
    assert not sirens and hass.states.get(PANEL).state == "disarmed"
    await _call(hass, "alarm_test", {"action": "stop"}, admin)
    hass.states.async_set(WATER, "off", {"device_class": "moisture"})
    hass.states.async_set(FRONT, "off", {"device_class": "door"})
    await hass.async_block_till_done()
    # Zona 24 ore: scatta anche con l'allarme spento
    hass.states.async_set(WATER, "on", {"device_class": "moisture"})
    await hass.async_block_till_done()
    assert hass.states.get(PANEL).state == "triggered" and sirens
    assert "24 ORE" in notes[-1].data["message"] or any("24 ORE" in n.data["message"] for n in notes)
    await _panel(hass, "alarm_disarm", code="4711")
    assert hass.states.get(PANEL).state == "disarmed"
    await _panel(hass, "alarm_arm_away", code="4711")
    with pytest.raises(HomeAssistantError):
        await _call(hass, "alarm_test", {"action": "start"}, admin)


async def test_double_knock_motion(hass: HomeAssistant, mqtt_mock) -> None:
    await _setup(hass)
    sirens = async_mock_service(hass, "siren", "turn_on")
    notes = async_mock_service(hass, "notify", "telefono")
    admin = await _configured(hass)
    pir = "binary_sensor.volumetrico_sala"
    hass.states.async_set(pir, "off", {"device_class": "motion", "friendly_name": "Volumetrico sala"})
    await _call(hass, "alarm_set_sensor", {"entity_id": pir, "zone": "piano_terra", "kind": "motion", "confirm": True}, admin)
    await _panel(hass, "alarm_arm_away", code="4711")
    hass.states.async_set(pir, "on", {"device_class": "motion"})
    await hass.async_block_till_done()
    assert hass.states.get(PANEL).state == "armed_away" and not sirens
    assert notes[-1].data["title"] == "Movimento da confermare"
    hass.states.async_set(pir, "off", {"device_class": "motion"})
    hass.states.async_set(pir, "on", {"device_class": "motion"})
    await hass.async_block_till_done()
    assert hass.states.get(PANEL).state == "triggered" and sirens


async def test_entry_beep_and_chime(hass: HomeAssistant, mqtt_mock) -> None:
    await _setup(hass)
    sirens = async_mock_service(hass, "siren", "turn_on")
    async_mock_service(hass, "notify", "telefono")
    admin = await _configured(hass, entry_delay=30)
    hass.states.async_set("siren.ingresso", "off", {"supported_features": 27})
    await _call(hass, "alarm_settings", {"entry_beep": True, "chime": True, "beep_sirens": ["siren.ingresso"]}, admin)
    hass.states.async_set(FRONT, "on", {"device_class": "door"})  # gong ad allarme spento
    await hass.async_block_till_done()
    assert sirens and sirens[-1].data == {"entity_id": "siren.ingresso", "duration": 1, "volume_level": 0.1}
    hass.states.async_set(FRONT, "off", {"device_class": "door"})
    await hass.async_block_till_done()
    await _panel(hass, "alarm_arm_away", code="4711")
    count = len(sirens)
    hass.states.async_set(FRONT, "on", {"device_class": "door"})  # ingresso: bip
    await hass.async_block_till_done()
    assert hass.states.get(PANEL).state == "pending"
    assert len(sirens) == count + 1 and sirens[-1].data["entity_id"] == "siren.ingresso"
    await _panel(hass, "alarm_disarm", code="4711")


async def test_reminder_when_everybody_left_and_auto_arm(hass: HomeAssistant, mqtt_mock) -> None:
    await _setup(hass)
    notes = async_mock_service(hass, "notify", "telefono")
    hass.states.async_set("person.paolo", "home")
    hass.states.async_set("person.sara", "home")
    admin = await _configured(hass, exit_delay=0)
    await _call(hass, "alarm_settings", {"persons": ["person.paolo", "person.sara"], "remind_away": True,
                                         "auto_arm_time": "23:30", "auto_arm_mode": "night"}, admin)
    hass.states.async_set("person.paolo", "not_home")
    await hass.async_block_till_done()
    assert not [n for n in notes if n.data["title"] == "Allarme spento"]
    hass.states.async_set("person.sara", "not_home")
    await hass.async_block_till_done()
    reminder = [n for n in notes if n.data["title"] == "Allarme spento"]
    assert len(reminder) == 1
    action = reminder[0].data["data"]["actions"][0]["action"]
    hass.bus.async_fire("mobile_app_notification_action", {"action": action})
    await hass.async_block_till_done()
    assert hass.states.get(PANEL).state == "armed_away"
    await _panel(hass, "alarm_disarm", code="4711")
    entry = hass.config_entries.async_entries(DOMAIN)[0]
    runtime = hass.data[DOMAIN][entry.entry_id]["alarm"]
    await runtime._auto_arm()
    await hass.async_block_till_done()
    assert hass.states.get(PANEL).state == "armed_night"


async def test_low_battery_in_patrol(hass: HomeAssistant, mqtt_mock) -> None:
    from homeassistant.helpers import device_registry as dr, entity_registry as er

    entry = await _setup(hass)
    async_mock_service(hass, "notify", "telefono")
    admin = await _configured(hass)
    devices, entities = dr.async_get(hass), er.async_get(hass)
    dev = devices.async_get_or_create(config_entry_id=entry.entry_id, identifiers={("test", "door1")}, name="Porta bagno")
    door = entities.async_get_or_create("binary_sensor", "test", "door1", device_id=dev.id, suggested_object_id="porta_bagno")
    batt = entities.async_get_or_create("sensor", "test", "door1_batt", device_id=dev.id, suggested_object_id="porta_bagno_batteria")
    hass.states.async_set(door.entity_id, "off", {"device_class": "door", "friendly_name": "Porta bagno"})
    hass.states.async_set(batt.entity_id, "9", {"device_class": "battery"})
    await _call(hass, "alarm_set_sensor", {"entity_id": door.entity_id, "zone": "piano_terra"}, admin)
    result = await _call(hass, "alarm_patrol", {}, admin, response=True)
    problems = result.get("problems", result)
    assert any(p["entity_id"] == door.entity_id and p["problem"] == "battery" and p["battery"] == 9 for p in problems)


async def test_sleeping_sensor_seen_at_once_and_notified_when_disarmed(hass: HomeAssistant, mqtt_mock) -> None:
    """Allarme spento: un sensore che si addormenta si vede subito nella card e dopo 2 minuti arriva l'avviso."""
    await _setup(hass)
    notes = async_mock_service(hass, "notify", "telefono")
    await _configured(hass)
    hass.states.async_set(FRONT, "unavailable", {"friendly_name": "Portoncino"})
    await hass.async_block_till_done()
    sensors = {s["entity_id"]: s for s in hass.states.get(PANEL).attributes["sensors"]}
    assert sensors[FRONT]["state"] == "unavailable"
    assert not [n for n in notes if n.data["title"] == "Sensore non risponde"]
    # torna dopo pochi secondi (riavvio): la card si aggiorna, nessun avviso
    hass.states.async_set(FRONT, "off", {"device_class": "door", "friendly_name": "Portoncino"})
    await hass.async_block_till_done()
    sensors = {s["entity_id"]: s for s in hass.states.get(PANEL).attributes["sensors"]}
    assert sensors[FRONT]["state"] == "off"
    await _pass_time(hass, 130)
    assert not [n for n in notes if n.data["title"] == "Sensore non risponde"]
    # si addormenta davvero
    hass.states.async_set(FRONT, "unavailable", {"friendly_name": "Portoncino"})
    await hass.async_block_till_done()
    await _pass_time(hass, 130)
    told = [n for n in notes if n.data["title"] == "Sensore non risponde"]
    assert len(told) == 1 and "Portoncino" in told[0].data["message"]
    hass.states.async_set(FRONT, "off", {"device_class": "door", "friendly_name": "Portoncino"})
    await hass.async_block_till_done()
    assert notes[-1].data["title"] == "Sensore di nuovo raggiungibile"


async def test_phones_and_watches_found_and_offered(hass: HomeAssistant, mqtt_mock) -> None:
    """Telefoni e orologi: elencati da soli; uno nuovo viene proposto con "Aggiungi"; Apple Watch segue l'iPhone."""
    await _setup(hass)
    family = async_mock_service(hass, "notify", "telefono")
    phone = async_mock_service(hass, "notify", "mobile_app_telefono_luca")
    admin = await _configured(hass)
    owner = await hass.auth.async_create_user("LUCA", group_ids=["system-admin"])
    MockConfigEntry(domain="mobile_app", data={"user_id": owner.id, "device_name": "Telefono Luca"}).add_to_hass(hass)
    MockConfigEntry(domain="mobile_app", data={"user_id": owner.id, "device_name": "Telefono Luca Apple Watch"}).add_to_hass(hass)
    entry = hass.config_entries.async_entries(DOMAIN)[0]
    runtime = hass.data[DOMAIN][entry.entry_id]["alarm"]
    runtime.config.known_phones = []
    await runtime.refresh_phones(first=True)
    phones = {p["name"]: p for p in hass.states.get(PANEL).attributes["phones"]}
    assert phones["Telefono Luca"]["service"] == "notify.mobile_app_telefono_luca" and phones["Telefono Luca"]["owner"] == "LUCA"
    assert phones["Telefono Luca Apple Watch"]["follows_phone"] is True
    assert not [n for n in family if "trovato" in n.data["title"]]  # alla prima partenza solo elenco
    # arriva un orologio nuovo
    watch = async_mock_service(hass, "notify", "mobile_app_galaxy_watch4")
    MockConfigEntry(domain="mobile_app", data={"user_id": owner.id, "device_name": "Galaxy Watch4"}).add_to_hass(hass)
    await runtime.refresh_phones()
    offer = [n for n in family if n.data["title"] == "Nuovo orologio trovato"]
    assert offer and "Galaxy Watch4" in offer[-1].data["message"]
    hass.bus.async_fire("mobile_app_notification_action", {"action": offer[-1].data["data"]["actions"][0]["action"]})
    await hass.async_block_till_done()
    assert "notify.mobile_app_galaxy_watch4" in runtime.config.settings.notify
    assert watch and watch[-1].data["title"] == "Prova allarme"
    # dalla card: spegni, prova
    await _call(hass, "alarm_phone", {"action": "off", "service": "notify.mobile_app_galaxy_watch4"}, admin)
    assert "notify.mobile_app_galaxy_watch4" not in runtime.config.settings.notify
    await _call(hass, "alarm_phone", {"action": "test", "service": "notify.mobile_app_telefono_luca"}, admin)
    assert phone[-1].data["title"] == "Prova allarme"
    with pytest.raises(HomeAssistantError):
        await _call(hass, "alarm_phone", {"action": "on", "service": "notify.mobile_app_non_esiste"}, admin)
    await runtime.refresh_phones()
    assert len([n for n in family if n.data["title"] == "Nuovo orologio trovato"]) == 1  # una volta sola


async def test_new_watch_offered_even_without_alarm_phones(hass: HomeAssistant, mqtt_mock) -> None:
    """Nessun telefono riceve ancora l'allarme: la proposta arriva al dispositivo nuovo stesso."""
    await _setup(hass)
    admin = await _configured(hass)
    await _call(hass, "alarm_settings", {"notify": []}, admin)
    owner = await hass.auth.async_create_user("LUCA", group_ids=["system-admin"])
    entry = hass.config_entries.async_entries(DOMAIN)[0]
    runtime = hass.data[DOMAIN][entry.entry_id]["alarm"]
    runtime.config.known_phones = []
    await runtime.refresh_phones(first=True)
    watch = async_mock_service(hass, "notify", "mobile_app_galaxy_watch4")
    MockConfigEntry(domain="mobile_app", data={"user_id": owner.id, "device_name": "Galaxy Watch4"}).add_to_hass(hass)
    await runtime.refresh_phones()
    offer = [n for n in watch if n.data["title"] == "Nuovo orologio trovato"]
    assert offer, "la proposta deve arrivare all'orologio nuovo"
    hass.bus.async_fire("mobile_app_notification_action", {"action": offer[-1].data["data"]["actions"][0]["action"]})
    await hass.async_block_till_done()
    assert runtime.config.settings.notify == ["notify.mobile_app_galaxy_watch4"]


async def test_same_phone_registered_twice_shows_once(hass: HomeAssistant, mqtt_mock) -> None:
    await _setup(hass)
    await _configured(hass)
    async_mock_service(hass, "notify", "mobile_app_telefono_luca")
    owner = await hass.auth.async_create_user("Luca", group_ids=["system-admin"])
    for _ in range(3):
        MockConfigEntry(domain="mobile_app", data={"user_id": owner.id, "device_name": "Telefono Luca"}).add_to_hass(hass)
    entry = hass.config_entries.async_entries(DOMAIN)[0]
    runtime = hass.data[DOMAIN][entry.entry_id]["alarm"]
    phones = await runtime.refresh_phones()
    assert [p["name"] for p in phones].count("Telefono Luca") == 1


@pytest.mark.parametrize("lang,title,word", [("en", "Alarm armed", "Armed by"), ("de", "Anlage scharf", "Scharf geschaltet von"),
                                             ("it", "Allarme inserito", "Inserito da"), ("fr", "Alarm armed", "Armed by")])
async def test_notifications_follow_home_assistant_language(hass: HomeAssistant, mqtt_mock, lang, title, word) -> None:
    hass.config.language = lang
    await _setup(hass)
    notes = async_mock_service(hass, "notify", "telefono")
    admin = await _configured(hass)
    await _call(hass, "alarm_zones", {"action": "arm", "mode": "away", "delay": 0}, admin)
    await hass.async_block_till_done()
    assert notes[-1].data["title"] == title and word in notes[-1].data["message"]


async def test_new_alarm_zones_in_home_assistant_language(hass: HomeAssistant, mqtt_mock) -> None:
    hass.config.language = "en"
    await _setup(hass, alarm=True)
    zones = {z["id"]: z["name"] for z in hass.states.get(PANEL).attributes["zones"]}
    assert zones["piano_terra"] == "Ground floor" and zones["esterno"] == "Outside"
