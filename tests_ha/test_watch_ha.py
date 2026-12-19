"""Pagina mini per lo smartwatch, su Home Assistant vero: HTML senza JavaScript, PIN, cookie, zone."""
from pytest_homeassistant_custom_component.common import async_mock_service

from custom_components.rfid_access_control.const import DOMAIN

from test_alarm_ha import PANEL, _call, _configured, _setup


async def _watch(hass, hass_client_no_auth, user="paolo"):
    await _setup(hass)
    async_mock_service(hass, "notify", "telefono")
    admin = await _configured(hass)
    link = await _call(hass, "alarm_create_link", {"user_id": user}, admin, response=True)
    path = link["path"].replace("/app/", "/watch/")
    client = await hass_client_no_auth()
    return admin, client, path


def _zones(hass):
    state = hass.states.get(PANEL)
    return set(state.attributes.get("active_zones") or []) if state.state != "disarmed" else set()


async def test_watch_page_without_javascript_and_with_pin(hass, mqtt_mock, hass_client_no_auth) -> None:
    _, client, path = await _watch(hass, hass_client_no_auth)
    page = await client.get(path)
    text = await page.text()
    assert page.status == 200 and "<script" not in text
    assert "Ciao Paolo" in text and 'name="pin"' in text and "Inserisci Fuori casa" in text
    # Tutte le zone, anche quella della telecamera
    for zone in ("Garage", "Piano terra", "Esterno"):
        assert f"{zone} · inserisci" in text

    wrong = await client.post(path, data={"pin": "0000", "do": "away"}, allow_redirects=False)
    assert wrong.status == 303 and "wrong_pin" in wrong.headers["Location"]
    assert hass.states.get(PANEL).state == "disarmed"

    ok = await client.post(path, data={"pin": "4711", "do": "away", "remember": "1"}, allow_redirects=False)
    assert ok.status == 303 and "armed" in ok.headers["Location"]
    await hass.async_block_till_done()
    assert hass.states.get(PANEL).state == "armed_away"
    assert "rfid_watch" in ok.cookies

    # L'orologio si ricorda: niente PIN, la pagina si aggiorna da sola
    again = await (await client.get(path)).text()
    assert 'name="pin"' not in again and 'http-equiv="refresh"' in again and "Disinserisci tutto" in again
    off = await client.post(path, data={"do": "disarm"}, allow_redirects=False)
    assert "disarmed" in off.headers["Location"]
    await hass.async_block_till_done()
    assert hass.states.get(PANEL).state == "disarmed"


async def test_watch_zones_follow_configuration(hass, mqtt_mock, hass_client_no_auth) -> None:
    admin, client, path = await _watch(hass, hass_client_no_auth)
    await client.post(path, data={"pin": "4711", "do": "zone:garage", "remember": "1"}, allow_redirects=False)
    await hass.async_block_till_done()
    assert _zones(hass) == {"garage"}
    text = await (await client.get(path)).text()
    assert "Garage · disinserisci" in text and "Piano terra · inserisci" in text
    # Zona nuova creata dalla card: compare subito sull'orologio
    await _call(hass, "alarm_zone_save", {"name": "Primo piano"}, admin)
    await hass.async_block_till_done()
    assert "Primo piano · inserisci" in await (await client.get(path)).text()
    await client.post(path, data={"do": "zone:garage"}, allow_redirects=False)
    await hass.async_block_till_done()
    assert hass.states.get(PANEL).state == "disarmed"


async def test_watch_guest_sees_only_his_zone(hass, mqtt_mock, hass_client_no_auth) -> None:
    _, client, path = await _watch(hass, hass_client_no_auth, user="mario")
    text = await (await client.get(path)).text()
    assert "Inserisci Notte" not in text and "Piano terra" not in text
    bad = await client.post(path, data={"pin": "2580", "do": "zone:piano_terra"}, allow_redirects=False)
    assert "not_allowed" in bad.headers["Location"]
    assert hass.states.get(PANEL).state == "disarmed"


async def test_watch_cookie_stops_when_link_revoked_or_forgotten(hass, mqtt_mock, hass_client_no_auth) -> None:
    admin, client, path = await _watch(hass, hass_client_no_auth)
    await client.post(path, data={"pin": "4711", "do": "", "remember": "1"}, allow_redirects=False)
    assert 'name="pin"' not in await (await client.get(path)).text()
    forget = await client.post(path, data={"do": "forget"}, allow_redirects=False)
    assert "forgotten" in forget.headers["Location"]
    assert 'name="pin"' in await (await client.get(path)).text()

    await client.post(path, data={"pin": "4711", "do": "", "remember": "1"}, allow_redirects=False)
    await _call(hass, "alarm_revoke_link", {"user_id": "paolo"}, admin)
    gone = await client.get(path)
    assert gone.status == 404
    assert (await client.get(f"/{DOMAIN}/watch/sbagliato-ma-lungo-abbastanza")).status == 404


async def test_help_videos_are_served(hass, mqtt_mock, hass_client_no_auth) -> None:
    _, client, _ = await _watch(hass, hass_client_no_auth)
    for lang in ("it", "en"):
        for n in range(1, 8):
            video = await client.get(f"/{DOMAIN}/help/{lang}/help-{n}.mp4")
            assert video.status == 200, (lang, n)
            assert video.headers["Content-Type"] == "video/mp4"
