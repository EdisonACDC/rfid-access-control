"""Conferma IA: 3 fotogrammi, «dove conta una persona», corriere o postino solo con la notifica."""
from homeassistant.core import ServiceCall, SupportsResponse
from pytest_homeassistant_custom_component.common import async_mock_service

from test_alarm_ha import PANEL, PERSON, _admin, _call, _configured, _panel, _setup


async def _ready(hass, tmp_path, answer, **settings):
    hass.config.media_dirs = {"local": str(tmp_path)}
    await _setup(hass)
    sirens = async_mock_service(hass, "siren", "turn_on")
    async_mock_service(hass, "siren", "turn_off")
    notes = async_mock_service(hass, "notify", "telefono")
    shots = async_mock_service(hass, "camera", "snapshot")
    asked = []

    async def fake_ai(call: ServiceCall):
        asked.append(call.data)
        return {"data": answer}

    hass.services.async_register("ai_task", "generate_data", fake_ai, supports_response=SupportsResponse.ONLY)
    await _configured(hass, ai_task_entity="ai_task.gemini", **settings)
    return sirens, notes, shots, asked


async def test_three_frames_and_where_a_person_counts(hass, mqtt_mock, tmp_path) -> None:
    sirens, _notes, shots, asked = await _ready(hass, tmp_path, {"person": True, "courier": False, "description": "Uomo al cancello"})
    admin = await _admin(hass)
    cam = hass.states.get(PANEL).attributes["cameras"][0]
    await _call(hass, "alarm_set_camera", {"person_entity": PERSON, "camera_entity": cam["camera_entity"],
                                           "zone": cam["zone"], "hint": "solo dentro il cancello"}, admin)
    assert hass.states.get(PANEL).attributes["cameras"][0]["hint"] == "solo dentro il cancello"
    await _panel(hass, "alarm_arm_away", code="4711")
    hass.states.async_set(PERSON, "on")
    await hass.async_block_till_done()
    assert len([c for c in shots if "/ai_" in c.data["filename"]]) == 3
    attachments = asked[0]["attachments"]
    assert len(attachments) == 3
    assert all(a["media_content_id"].startswith("media-source://media_source/local/rfid_alarm/ai_") for a in attachments)
    assert "solo dentro il cancello" in asked[0]["instructions"] and "3 immagini" in asked[0]["instructions"]
    assert hass.states.get(PANEL).state == "triggered" and sirens


async def test_courier_only_notifies(hass, mqtt_mock, tmp_path) -> None:
    sirens, notes, _shots, _asked = await _ready(hass, tmp_path, {"person": True, "courier": True, "description": "Corriere con un pacco"})
    await _panel(hass, "alarm_arm_away", code="4711")
    hass.states.async_set(PERSON, "on")
    await hass.async_block_till_done()
    assert hass.states.get(PANEL).state == "armed_away"
    assert not sirens
    courier = [c for c in notes if c.data["title"].startswith("📦 Corriere o postino")]
    assert courier and "Corriere con un pacco" in courier[0].data["message"]
    assert "/media/local/rfid_alarm/ai_" in courier[0].data["data"]["image"]


async def test_courier_rings_when_option_off(hass, mqtt_mock, tmp_path) -> None:
    sirens, *_ = await _ready(hass, tmp_path, {"person": True, "courier": True, "description": "Corriere"}, courier_quiet=False)
    await _panel(hass, "alarm_arm_away", code="4711")
    hass.states.async_set(PERSON, "on")
    await hass.async_block_till_done()
    assert hass.states.get(PANEL).state == "triggered" and sirens


async def test_one_frame_setting_uses_live_camera(hass, mqtt_mock, tmp_path) -> None:
    _sirens, _notes, shots, asked = await _ready(hass, tmp_path, {"person": False, "description": "Gatto"}, ai_frames=1)
    await _panel(hass, "alarm_arm_away", code="4711")
    hass.states.async_set(PERSON, "on")
    await hass.async_block_till_done()
    assert not shots and asked[0]["attachments"][0]["media_content_id"].startswith("media-source://camera/")
    assert hass.states.get(PANEL).state == "armed_away"
