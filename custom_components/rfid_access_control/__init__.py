"""RFID Access & Alarm integration for Home Assistant - v2.0 (con modulo allarme)."""
import asyncio
import copy
import hashlib
import hmac
import json
import logging
import time
from pathlib import Path

from homeassistant.components import mqtt
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import Context, HomeAssistant, ServiceCall, SupportsResponse, callback
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers.event import async_call_later
from homeassistant.helpers.service import async_register_admin_service
from homeassistant.helpers.typing import ConfigType
import voluptuous as vol

from . import storage
from .const import (
    DOMAIN,
    CONF_ALARM,
    CONF_DEVICE_ID,
    CONF_MQTT_TOPIC,
    CONF_TAMPER_DELAY,
    DEFAULT_TAMPER_DELAY,
    VERSION,
    EVENT_TAMPER_LOCKED,
    SERVICE_SET_OPERATOR_PIN,
    SERVICE_PIN_RESET_REQUEST,
    SERVICE_PIN_RESET_CONFIRM,
    SERVICE_CLEAR_TAMPER_LOCK,
    SERVICE_ADD_USER,
    SERVICE_REMOVE_USER,
    SERVICE_UPDATE_USER,
    SERVICE_ADD_ACTION,
    SERVICE_REMOVE_ACTION,
    SERVICE_VALIDATE_ACCESS,
    SERVICE_LIST_USERS,
    SERVICE_SET_ADMIN_PIN,
    SERVICE_VERIFY_ADMIN_PIN,
    SERVICE_VERIFY_OPERATOR_PIN,
    SERVICE_TEST_ACCESS_CODE,
    SERVICE_SET_INSTALLER_MODE,
    SERVICE_GET_USER_PIN,
    SERVICE_ADD_SOS_ACTION,
    SERVICE_REMOVE_SOS_ACTION,
    SERVICE_COPY_USER,
    SERVICE_DISCOVER_KEYPADS,
    SERVICE_READ_CARD,
    SERVICE_ALARM_SETTINGS,
    SERVICE_ALARM_SET_SENSOR,
    SERVICE_ALARM_REMOVE_SENSOR,
    SERVICE_ALARM_SET_CAMERA,
    SERVICE_ALARM_REMOVE_CAMERA,
    SERVICE_ALARM_DISCOVER,
    SERVICE_ALARM_PATROL,
    SERVICE_ALARM_SET_USER,
    SERVICE_ALARM_CREATE_LINK,
    SERVICE_ALARM_REVOKE_LINK,
    SERVICE_ALARM_SILENCE,
    SERVICE_ALARM_ZONES,
    SERVICE_ALARM_ZONE_SAVE,
    SERVICE_ALARM_ZONE_REMOVE,
    SERVICE_ALARM_STOP_SIREN,
    SERVICE_ALARM_DISCOVER_CAMERAS,
    SERVICE_KEYPAD_PRESS,
    SERVICE_ALARM_TEST,
    SERVICE_ALARM_ARM_PREVIEW,
    SERVICE_ALARM_PHONE,
    ZIGBEE_DEVICES_TOPIC,
    DISCOVERY_TIMEOUT_SECONDS,
    DEFAULT_CARD_TIMEOUT,
    MAX_CARD_TIMEOUT,
    ALLOWED_ACTION_DOMAINS,
    ADMIN_SERVICES,
    ATTR_USER_ID,
    ATTR_USER_NAME,
    ATTR_USER_PIN,
    ATTR_USER_RFID,
    ATTR_ACTION_ENTITY,
    ATTR_ACTION_SERVICE,
    ATTR_ACTION_DATA,
    EVENT_ACCESS_GRANTED,
    EVENT_ACCESS_DENIED,
    EVENT_USER_ADDED,
    EVENT_USER_REMOVED,
    EVENT_EMERGENCY,
    KEYPAD_ACTION_EMERGENCY,
    DATA_COORDINATOR,
    DATA_USERS_DB,
    INSTALLER_MODE_MAX_MINUTES,
    DEBOUNCE_SECONDS,
)
from .models import (
    AccessUser,
    AccessAction,
    AccessDatabase,
    PinLockout,
    check_keypad_action,
    check_pin_format,
    check_rfid_format,
    installer_active,
    parse_access_window,
    verify_pin,
)

from . import alarm as alarm_logic

_LOGGER = logging.getLogger(__name__)


def _err(key: str, **placeholders) -> HomeAssistantError:
    """Errore con testo tradotto: il testo sta in translations/*.json, non nel codice."""
    return HomeAssistantError(
        translation_domain=DOMAIN,
        translation_key=key,
        translation_placeholders={name: str(value) for name, value in placeholders.items()},
    )


PLATFORMS = ["sensor", "alarm_control_panel", "button"]
ATTR_DEVICE_ID = "device_id"

# Card Lovelace: servita dall'integrazione e registrata come risorsa con la versione
CARD_FILE = "rfid-access-control-card.js"
CARD_URL = f"/{DOMAIN}/{CARD_FILE}"
HELP_URL = f"/{DOMAIN}/help"
OLD_CARD_URL = "/local/rfid-access-control-card.js"

CONFIG_SCHEMA = vol.Schema({
    DOMAIN: vol.Schema({})
}, extra=vol.ALLOW_EXTRA)

# Servizi che rispondono con un valore (verifiche PIN, test codice).
RESPONSE_SERVICES = {
    SERVICE_PIN_RESET_REQUEST,
    SERVICE_ALARM_ARM_PREVIEW,
    SERVICE_VERIFY_ADMIN_PIN,
    SERVICE_VERIFY_OPERATOR_PIN,
    SERVICE_TEST_ACCESS_CODE,
    SERVICE_GET_USER_PIN,
    SERVICE_DISCOVER_KEYPADS,
    SERVICE_READ_CARD,
    SERVICE_ALARM_DISCOVER,
    SERVICE_ALARM_PATROL,
    SERVICE_ALARM_CREATE_LINK,
    SERVICE_ALARM_DISCOVER_CAMERAS,
    SERVICE_KEYPAD_PRESS,
}


def _runtimes(hass: HomeAssistant) -> dict:
    """Runtime data of every configured keypad, keyed by config entry id."""
    return {key: value for key, value in hass.data.get(DOMAIN, {}).items() if isinstance(value, dict) and "db" in value}


def _resolve(hass: HomeAssistant, call: ServiceCall) -> dict:
    """Pick the keypad a service call is about.

    Con un solo tastierino basta il servizio; con più tastierini serve device_id.
    """
    runtimes = _runtimes(hass)
    device_id = str(call.data.get(ATTR_DEVICE_ID, "")).strip()
    if device_id:
        for runtime in runtimes.values():
            if runtime["device_id"] == device_id:
                return runtime
        raise _err("unknown_device", device_id=device_id)
    if len(runtimes) == 1:
        return next(iter(runtimes.values()))
    if not runtimes:
        raise _err("no_keypads")
    raise _err("device_id_required")


def _update_sensor(rt: dict):
    """Refresh the sensor entity after data changes."""
    sensor = rt.get("sensor")
    if sensor:
        try:
            sensor.update_state()
        except Exception as error:
            _LOGGER.debug("Sensor update skipped: %s", error)


async def _save(hass: HomeAssistant, rt: dict):
    await _save_database(hass, rt["store_path"], rt["db"])


def _fire_denied(hass: HomeAssistant, rt: dict, reason: str, **extra):
    hass.bus.async_fire(EVENT_ACCESS_DENIED, {"device_id": rt["device_id"], "reason": reason, **extra})


def _looks_like_rfid(code: str) -> bool:
    return code.startswith("+") or any(c in code.upper() for c in "ABCDEF")


def _find_user(rt: dict, code: str) -> AccessUser | None:
    db = rt["db"]
    if _looks_like_rfid(code):
        return db.find_user_by_credentials(rfid=code) or db.find_user_by_credentials(pin=code)
    return db.find_user_by_credentials(pin=code) or db.find_user_by_credentials(rfid=code)


def _code_hint(code: str) -> str:
    """Last value shown in the sensor: never the full PIN."""
    return code[-4:] if _looks_like_rfid(code) else "***"


async def _execute_user_actions(hass: HomeAssistant, rt: dict, user: AccessUser, keypad_action: str = "",
                                source: str = "keypad", only: str = "") -> int:
    """Record the access and run the actions of the user. Returns how many actions ran.

    only: nome di una sola azione da eseguire (web app); vuoto = quelle del tasto premuto.
    """
    user.record_access()
    await _save(hass, rt)
    _update_sensor(rt)

    hass.bus.async_fire(EVENT_ACCESS_GRANTED, {
        ATTR_USER_ID: user.user_id,
        ATTR_USER_NAME: user.user_name,
        "keypad_action": keypad_action,
        ATTR_DEVICE_ID: rt["device_id"],
        "source": source,
    })

    actions = [a for a in user.actions if a.action_name == only] if only else user.actions
    executed = await _run_actions(hass, actions, "" if only else keypad_action)
    _LOGGER.info(
        "Access GRANTED: %s | %s | keypad=%s | actions executed=%s/%s",
        user.user_name, source, keypad_action, executed, len(actions),
    )
    return executed


# Tasti del tastierino → comandi del modulo allarme (se l'utente ha il permesso)
KEYPAD_ALARM = {
    "disarm": ("disarm", "away"),
    "arm_all_zones": ("arm", "away"),
    "arm_night_zones": ("arm", "night"),
}


async def _alarm_from_keypad(rt: dict, user: AccessUser, keypad_action: str, source: str) -> dict:
    """Il tasto Lucchetto aperto/chiuso o Notte comanda anche l'allarme, come un tastierino d'allarme."""
    runtime = rt.get("alarm")
    command = KEYPAD_ALARM.get(keypad_action)
    if runtime is None or command is None:
        return {}
    action, mode = command
    from .alarm_runtime import AlarmError

    reason = alarm_logic.alarm_block_reason(user, action)
    if reason:
        return {"alarm": "not_allowed", "reason": reason}
    try:
        await runtime.user_command(user, action, mode, source=source, record=False)
    except AlarmError as error:
        return {"alarm": "error", "reason": error.key}
    return {"alarm": runtime.engine.state}


async def _handle_code(hass: HomeAssistant, rt: dict, code: str, action_type: str, source: str = "keypad") -> dict:
    """Un codice dal tastierino Zigbee o dal tastierino virtuale: stesso controllo, stesse azioni."""
    lockout: PinLockout = rt["lockouts"]["keypad"]
    now = time.time()
    if lockout.locked(now):
        _fire_denied(hass, rt, "locked_out", seconds_left=lockout.seconds_left(now))
        return {"granted": False, "reason": "locked_out", "seconds_left": lockout.seconds_left(now)}

    if rt["keypad_locked_by_tamper"] and not installer_active(rt["installer_until"], now):
        # Con tamper aperto solo il PIN operatore + Arma Tutto riabilita il tastierino.
        if action_type == "arm_all_zones":
            result = verify_pin(lockout, rt["db"].operator_pin, code, now)
            if result["valid"]:
                rt["keypad_locked_by_tamper"] = False
                _update_sensor(rt)
                hass.bus.async_fire("rfid_tamper_unlocked", {"device_id": rt["device_id"]})
                _LOGGER.info("Tamper lock rimosso dal PIN operatore su '%s'", rt["device_id"])
                return {"granted": True, "reason": "tamper_unlocked"}
            if result["locked_out"]:
                _fire_denied(hass, rt, "locked_out", seconds_left=result["seconds_left"])
                return {"granted": False, "reason": "locked_out", "seconds_left": result["seconds_left"]}
        _fire_denied(hass, rt, "tamper_lock", keypad_action=action_type)
        return {"granted": False, "reason": "tamper_lock"}

    user = _find_user(rt, code)
    duress = False
    if not user and rt.get("alarm") is not None:
        user = rt["alarm"].find_duress_user(code)
        duress = user is not None
    if not user:
        lockout.record_failure(now)
        _fire_denied(hass, rt, "unknown_code", code_type="rfid" if _looks_like_rfid(code) else "pin",
                     code_hint=_code_hint(code), keypad_action=action_type)
        if lockout.locked(now):
            _fire_denied(hass, rt, "locked_out", seconds_left=lockout.seconds_left(now))
            return {"granted": False, "reason": "locked_out", "seconds_left": lockout.seconds_left(now)}
        return {"granted": False, "reason": "unknown_code"}
    lockout.reset()
    executed = await _execute_user_actions(hass, rt, user, keypad_action=action_type, source=source)
    result = {"granted": True, "user_name": user.user_name, "actions": executed}
    result.update(await _alarm_from_keypad(rt, user, action_type, source))
    if duress:
        # Tutto come al solito per chi guarda; intanto parte l'avviso anti-rapina
        await rt["alarm"].duress_alarm(user, source)
    return result


async def _handle_emergency(hass: HomeAssistant, rt: dict, code: str):
    """Tasto SOS: sempre attivo, anche con tamper o blocco. Il codice serve solo a dire chi è."""
    user = _find_user(rt, code) if code else None
    hass.bus.async_fire(EVENT_EMERGENCY, {
        ATTR_DEVICE_ID: rt["device_id"],
        ATTR_USER_ID: user.user_id if user else "",
        ATTR_USER_NAME: user.user_name if user else "",
    })
    _LOGGER.warning("SOS su '%s' (utente: %s)", rt["device_id"], user.user_name if user else "non riconosciuto")
    executed = await _run_actions(hass, rt["db"].sos_actions, "")
    _LOGGER.info("SOS su '%s': azioni eseguite %s/%s", rt["device_id"], executed, len(rt["db"].sos_actions))


async def _run_actions(hass: HomeAssistant, actions: list, keypad_action: str = "") -> int:
    """Run the given actions, keeping only those for this keypad button. Returns how many ran."""
    executed = 0
    for action in actions:
        if keypad_action and not action.matches_keypad_action(keypad_action):
            continue
        try:
            if action.delay_before_seconds > 0:
                await asyncio.sleep(action.delay_before_seconds)

            domain_svc = action.service.split(".")
            if len(domain_svc) == 2:
                service_data = dict(action.service_data)
                if action.entity_id:
                    service_data["entity_id"] = action.entity_id
                # Contesto nuovo: l'azione non eredita l'utente che ha fatto la chiamata.
                await hass.services.async_call(
                    domain_svc[0], domain_svc[1], service_data, context=Context(),
                )
                executed += 1
            else:
                _LOGGER.error("Formato servizio non valido: %s", action.service)

            if action.delay_after_seconds > 0:
                await asyncio.sleep(action.delay_after_seconds)
        except Exception as error:
            _LOGGER.error("Errore esecuzione azione '%s': %s", action.action_name, error)
    return executed


async def _mqtt_validate(hass: HomeAssistant, rt: dict, code: str, action_type: str):
    """Handle a code typed on the keypad."""
    now = time.time()

    # Antirimbalzo: lo stesso codice dallo stesso tastierino entro pochi secondi
    # è un doppio invio. Viene ignorato: niente azioni e niente conteggio come errore.
    last_code, last_time = rt.get("last_accepted", ("", 0.0))
    if code == last_code and now - last_time < DEBOUNCE_SECONDS:
        _LOGGER.debug("Codice ripetuto su '%s' ignorato (antirimbalzo)", rt["device_id"])
        return
    rt["last_accepted"] = (code, now)
    # Il codice completo non esce mai da qui: l'evento porta solo le ultime 4 cifre.
    hass.bus.async_fire("rfid_code_received", {
        "code_hint": _code_hint(code),
        "action": action_type,
        "device_id": rt["device_id"],
    })

    # "Leggi tessera" dalla card: la tessera va alla risposta del servizio e non apre nulla.
    if _looks_like_rfid(code) and rt["card_waiters"]:
        for waiter in list(rt["card_waiters"]):
            if not waiter.done():
                waiter.set_result(code)
        _LOGGER.info("Tessera letta su '%s' per la card (nessun accesso eseguito)", rt["device_id"])
        return

    await _handle_code(hass, rt, code, action_type, source="keypad")


def _verified(rt: dict, lockout_name: str, expected: str, given: str) -> dict:
    """Check a PIN with its lockout. Used by the services and by the card."""
    return verify_pin(rt["lockouts"][lockout_name], expected, given)


def _require_valid(result: dict, which: str):
    """Turn a failed PIN check into a translated HomeAssistantError. which: "admin" or "operator"."""
    if result.get("not_set"):
        raise _err(f"{which}_pin_not_set")
    if result.get("locked_out"):
        raise _err("pin_locked_out", seconds_left=result.get("seconds_left", 0))
    if not result.get("valid"):
        raise _err(f"{which}_pin_wrong")


async def _set_system_pin(hass: HomeAssistant, rt: dict, call: ServiceCall, which: str):
    """Change the admin or operator PIN. A PIN already set needs the current one."""
    db: AccessDatabase = rt["db"]
    new_pin = str(call.data.get("new_pin", "")).strip()
    error = check_pin_format(new_pin)
    if error:
        raise _err(error)
    other = db.operator_pin if which == "admin" else db.admin_pin
    if new_pin == other:
        raise _err("system_pins_must_differ")

    current = db.admin_pin if which == "admin" else db.operator_pin
    if current and call.data.get("_reset_ok") is True:
        pass  # PIN dimenticato: già verificato con il codice arrivato sul telefono
    elif current:
        given = str(call.data.get("current_pin", "")).strip()
        _require_valid(_verified(rt, which, current, given), which)

    if which == "admin":
        db.admin_pin = new_pin
    else:
        db.operator_pin = new_pin
    await _save(hass, rt)
    _update_sensor(rt)
    _LOGGER.info("PIN %s aggiornato per '%s'", which, rt["device_id"])


async def _set_installer_mode(hass: HomeAssistant, rt: dict, call: ServiceCall):
    """Start or stop installer mode (needs the operator PIN)."""
    db: AccessDatabase = rt["db"]
    _require_valid(_verified(rt, "operator", db.operator_pin, str(call.data.get("pin", ""))), "operator")
    try:
        minutes = int(call.data.get("minutes", 0))
    except (TypeError, ValueError) as error:
        raise _err("installer_minutes_not_number") from error
    if minutes < 0 or minutes > INSTALLER_MODE_MAX_MINUTES:
        raise _err("installer_minutes_range", max=INSTALLER_MODE_MAX_MINUTES)

    rt["installer_until"] = time.time() + minutes * 60 if minutes else 0.0
    if rt.get("installer_timer"):
        rt["installer_timer"]()
        rt["installer_timer"] = None
    if minutes:
        rt["installer_timer"] = async_call_later(hass, minutes * 60, callback(lambda _now: _update_sensor(rt)))
    hass.bus.async_fire("rfid_installer_mode", {
        "device_id": rt["device_id"],
        "active": bool(minutes),
        "minutes": minutes,
    })
    _update_sensor(rt)
    _LOGGER.info("Modalità installatore su '%s': %s", rt["device_id"], f"{minutes} min" if minutes else "spenta")


def _tamper_delay(rt: dict) -> int:
    """Secondi che il coperchio può restare aperto prima del blocco (opzione del tastierino)."""
    try:
        return max(0, int(rt["entry"].options.get(CONF_TAMPER_DELAY, DEFAULT_TAMPER_DELAY)))
    except (TypeError, ValueError):
        return DEFAULT_TAMPER_DELAY


def _tamper_check(hass: HomeAssistant, rt: dict):
    """Ritardo scaduto: se il coperchio è ancora aperto, il tastierino si blocca."""
    rt["tamper_timer"] = None
    if not rt.get("tamper_active") or rt.get("keypad_locked_by_tamper"):
        return
    if time.time() - rt.get("tamper_since", 0.0) < _tamper_delay(rt):
        return
    rt["keypad_locked_by_tamper"] = True
    _update_sensor(rt)
    hass.bus.async_fire(EVENT_TAMPER_LOCKED, {"device_id": rt["device_id"]})
    _LOGGER.warning("TAMPER su '%s': coperchio aperto oltre il ritardo - tastierino bloccato", rt["device_id"])


async def _options_changed(hass: HomeAssistant, entry: ConfigEntry):
    """Topic o ritardo cambiati nelle opzioni: ricarica il tastierino."""
    await hass.config_entries.async_reload(entry.entry_id)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Set up RFID Access & Alarm component and its services once."""
    hass.data.setdefault(DOMAIN, {})
    _register_services(hass)
    if getattr(hass, "http", None) is not None:
        try:
            from .web import register_views

            register_views(hass)
        except Exception as error:  # la web app non deve impedire l'avvio
            _LOGGER.warning("Web app allarme non registrata: %s", error)
    # Un errore nella card non deve impedire all'integrazione di partire.
    try:
        await _register_card(hass)
    except Exception as error:
        _LOGGER.warning(
            "Card non registrata automaticamente (%s). Aggiungi a mano la risorsa %s?v=%s "
            "in Impostazioni → Dashboard → Risorse, tipo Modulo JavaScript.",
            error, CARD_URL, VERSION,
        )
    return True


async def _register_card(hass: HomeAssistant):
    """Serve la card e la registra come risorsa Lovelace: dopo un aggiornamento non serve copiare nulla."""
    http = getattr(hass, "http", None)
    if http is None:
        return
    card_path = str(Path(__file__).parent / "www" / CARD_FILE)
    try:
        from homeassistant.components.http import StaticPathConfig
    except ImportError:  # Home Assistant più vecchio
        http.register_static_path(CARD_URL, card_path, False)
        http.register_static_path(HELP_URL, str(Path(__file__).parent / "www" / "help"), True)
    else:
        await http.async_register_static_paths([
            StaticPathConfig(CARD_URL, card_path, False),
            # Video di aiuto della card (uno per sezione, in italiano e inglese)
            StaticPathConfig(HELP_URL, str(Path(__file__).parent / "www" / "help"), True),
        ])

    resources = getattr(hass.data.get("lovelace"), "resources", None)
    if resources is None:
        _LOGGER.warning(
            "Lovelace non in modalità dashboard: aggiungi a mano la risorsa %s?v=%s", CARD_URL, VERSION,
        )
        return
    if not resources.loaded:
        await resources.async_load()
    wanted = f"{CARD_URL}?v={VERSION}"
    present = False
    for item in list(resources.async_items()):
        url = str(item.get("url", ""))
        base = url.split("?", 1)[0]
        if base == OLD_CARD_URL:
            # La vecchia copia manuale in /config/www: la sostituisce la risorsa dell'integrazione.
            await resources.async_delete_item(item["id"])
        elif base == CARD_URL:
            present = True
            if url != wanted:
                await resources.async_update_item(item["id"], {"res_type": "module", "url": wanted})
    if not present:
        await resources.async_create_item({"res_type": "module", "url": wanted})
    _LOGGER.info("Card registrata come risorsa Lovelace: %s", wanted)


# Campi accettati da ogni servizio (come in services.yaml). Un campo sconosciuto viene rifiutato;
# i valori sono controllati dai singoli servizi.
_ANY_VALUE = vol.Any(None, str, int, float, bool, dict, list)
SERVICE_FIELDS = {
    SERVICE_ADD_USER: ("device_id", "user_id", "user_name", "user_pin", "user_rfid", "valid_from", "valid_until", "max_uses"),
    SERVICE_REMOVE_USER: ("device_id", "user_id"),
    SERVICE_UPDATE_USER: ("device_id", "user_id", "user_name", "user_pin", "user_rfid", "enabled", "valid_from", "valid_until", "max_uses"),
    SERVICE_ADD_ACTION: ("device_id", "user_id", "action_name", "action_entity", "action_service", "action_data", "keypad_action", "delay_before_seconds", "delay_after_seconds"),
    SERVICE_REMOVE_ACTION: ("device_id", "user_id", "action_name"),
    SERVICE_VALIDATE_ACCESS: ("device_id", "user_pin", "user_rfid"),
    SERVICE_LIST_USERS: ("device_id",),
    SERVICE_SET_ADMIN_PIN: ("device_id", "new_pin", "current_pin"),
    SERVICE_SET_OPERATOR_PIN: ("device_id", "new_pin", "current_pin"),
    SERVICE_PIN_RESET_REQUEST: ("device_id", "which"),
    SERVICE_PIN_RESET_CONFIRM: ("device_id", "which", "code", "new_pin"),
    SERVICE_CLEAR_TAMPER_LOCK: ("device_id", "pin"),
    SERVICE_VERIFY_ADMIN_PIN: ("device_id", "pin"),
    SERVICE_VERIFY_OPERATOR_PIN: ("device_id", "pin"),
    SERVICE_TEST_ACCESS_CODE: ("device_id", "operator_pin", "code"),
    SERVICE_SET_INSTALLER_MODE: ("device_id", "pin", "minutes"),
    SERVICE_GET_USER_PIN: ("device_id", "admin_pin", "user_id"),
    SERVICE_ADD_SOS_ACTION: ("device_id", "action_name", "action_entity", "action_service", "action_data"),
    SERVICE_REMOVE_SOS_ACTION: ("device_id", "action_name"),
    SERVICE_COPY_USER: ("device_id", "user_id", "target_device_id", "admin_pin"),
    SERVICE_READ_CARD: ("device_id", "timeout"),
    SERVICE_ALARM_SETTINGS: ("device_id", "exit_delay", "entry_delay", "siren_seconds", "sirens", "lights", "notify",
                             "night_zones", "ai_task_entity", "ai_timeout", "patrol_hours", "zones", "photos",
                             "photo_interval", "duress", "arm_check", "battery_low", "persons", "remind_away",
                             "auto_arm_time", "auto_arm_mode", "auto_arm_days", "confirm_window", "entry_beep",
                             "chime", "beep_sirens", "covers", "lights_off_on_disarm", "ai_frames", "courier_quiet"),
    SERVICE_ALARM_SET_SENSOR: ("device_id", "entity_id", "name", "zone", "kind", "modes", "entry_delay", "trigger_on_close",
                               "confirm"),
    SERVICE_ALARM_REMOVE_SENSOR: ("device_id", "entity_id"),
    SERVICE_ALARM_SET_CAMERA: ("device_id", "person_entity", "camera_entity", "name", "zone", "modes", "hint"),
    SERVICE_ALARM_REMOVE_CAMERA: ("device_id", "person_entity"),
    SERVICE_ALARM_DISCOVER: ("device_id",),
    SERVICE_ALARM_PATROL: ("device_id",),
    SERVICE_ALARM_SET_USER: ("device_id", "user_id", "alarm_arm", "alarm_disarm", "alarm_zones", "alarm_days",
                             "alarm_time_from", "alarm_time_to", "alarm_notify"),
    SERVICE_ALARM_CREATE_LINK: ("device_id", "user_id"),
    SERVICE_ALARM_REVOKE_LINK: ("device_id", "user_id"),
    SERVICE_ALARM_SILENCE: ("device_id",),
    SERVICE_ALARM_ZONES: ("device_id", "action", "mode", "zones", "code", "delay", "bypass", "force"),
    SERVICE_ALARM_ZONE_SAVE: ("device_id", "zone", "name", "night"),
    SERVICE_ALARM_ZONE_REMOVE: ("device_id", "zone"),
    SERVICE_ALARM_STOP_SIREN: ("device_id", "code"),
    SERVICE_ALARM_DISCOVER_CAMERAS: ("device_id",),
    SERVICE_KEYPAD_PRESS: ("device_id", "code", "keypad_action"),
    SERVICE_ALARM_TEST: ("device_id", "action"),
    SERVICE_ALARM_ARM_PREVIEW: ("device_id", "mode", "zones"),
    SERVICE_ALARM_PHONE: ("device_id", "service", "action"),
}


def _service_schema(service_name: str) -> vol.Schema:
    """Schema of a service: its known fields, any other field is refused."""
    return vol.Schema({vol.Optional(field): _ANY_VALUE for field in SERVICE_FIELDS.get(service_name, ())})


def _register_services(hass: HomeAssistant):
    """Register each service once; every call is routed to its keypad."""
    handlers = {
        SERVICE_ADD_USER: _svc_add_user,
        SERVICE_REMOVE_USER: _svc_remove_user,
        SERVICE_UPDATE_USER: _svc_update_user,
        SERVICE_ADD_ACTION: _svc_add_action,
        SERVICE_REMOVE_ACTION: _svc_remove_action,
        SERVICE_VALIDATE_ACCESS: _svc_validate_access,
        SERVICE_LIST_USERS: _svc_list_users,
        SERVICE_SET_ADMIN_PIN: _svc_set_admin_pin,
        SERVICE_PIN_RESET_REQUEST: _svc_pin_reset_request,
        SERVICE_PIN_RESET_CONFIRM: _svc_pin_reset_confirm,
        SERVICE_SET_OPERATOR_PIN: _svc_set_operator_pin,
        SERVICE_CLEAR_TAMPER_LOCK: _svc_clear_tamper_lock,
        SERVICE_VERIFY_ADMIN_PIN: _svc_verify_admin_pin,
        SERVICE_VERIFY_OPERATOR_PIN: _svc_verify_operator_pin,
        SERVICE_TEST_ACCESS_CODE: _svc_test_access_code,
        SERVICE_SET_INSTALLER_MODE: _svc_set_installer_mode,
        SERVICE_GET_USER_PIN: _svc_get_user_pin,
        SERVICE_ADD_SOS_ACTION: _svc_add_sos_action,
        SERVICE_REMOVE_SOS_ACTION: _svc_remove_sos_action,
        SERVICE_COPY_USER: _svc_copy_user,
        SERVICE_READ_CARD: _svc_read_card,
        SERVICE_ALARM_SETTINGS: _svc_alarm_settings,
        SERVICE_ALARM_SET_SENSOR: _svc_alarm_set_sensor,
        SERVICE_ALARM_REMOVE_SENSOR: _svc_alarm_remove_sensor,
        SERVICE_ALARM_SET_CAMERA: _svc_alarm_set_camera,
        SERVICE_ALARM_REMOVE_CAMERA: _svc_alarm_remove_camera,
        SERVICE_ALARM_DISCOVER: _svc_alarm_discover,
        SERVICE_ALARM_PATROL: _svc_alarm_patrol,
        SERVICE_ALARM_SET_USER: _svc_alarm_set_user,
        SERVICE_ALARM_CREATE_LINK: _svc_alarm_create_link,
        SERVICE_ALARM_REVOKE_LINK: _svc_alarm_revoke_link,
        SERVICE_ALARM_SILENCE: _svc_alarm_silence,
        SERVICE_ALARM_ZONES: _svc_alarm_zones,
        SERVICE_ALARM_ZONE_SAVE: _svc_alarm_zone_save,
        SERVICE_ALARM_ZONE_REMOVE: _svc_alarm_zone_remove,
        SERVICE_ALARM_STOP_SIREN: _svc_alarm_stop_siren,
        SERVICE_ALARM_DISCOVER_CAMERAS: _svc_alarm_discover_cameras,
        SERVICE_KEYPAD_PRESS: _svc_keypad_press,
        SERVICE_ALARM_TEST: _svc_alarm_test,
        SERVICE_ALARM_ARM_PREVIEW: _svc_alarm_arm_preview,
        SERVICE_ALARM_PHONE: _svc_alarm_phone,
    }

    def _register(service_name: str, func):
        """Servizi di gestione solo per gli amministratori; gli altri restano come prima."""
        response = SupportsResponse.ONLY if service_name in RESPONSE_SERVICES else SupportsResponse.NONE
        schema = _service_schema(service_name)
        if service_name in ADMIN_SERVICES:
            async_register_admin_service(hass, DOMAIN, service_name, func, schema=schema, supports_response=response)
        else:
            hass.services.async_register(DOMAIN, service_name, func, schema=schema, supports_response=response)

    # Trova i tastierini Zigbee: non appartiene a nessun tastierino, quindi niente device_id.
    if not hass.services.has_service(DOMAIN, SERVICE_DISCOVER_KEYPADS):
        async def _discover(call: ServiceCall):
            return await _discover_keypads(hass)

        _register(SERVICE_DISCOVER_KEYPADS, _discover)
    for service_name, handler in handlers.items():
        if hass.services.has_service(DOMAIN, service_name):
            continue

        def _make(handler):
            async def _dispatch(call: ServiceCall):
                rt = _resolve(hass, call)
                return await handler(hass, rt, call)
            return _dispatch

        _register(service_name, _make(handler))


async def _svc_add_user(hass, rt, call):
    db: AccessDatabase = rt["db"]
    pin = str(call.data.get(ATTR_USER_PIN, "")).strip()
    rfid = str(call.data.get(ATTR_USER_RFID, "")).strip().upper()
    if not pin and not rfid:
        raise _err("credential_required")
    error = (check_pin_format(pin) if pin else "") or check_rfid_format(rfid)
    if error:
        raise _err(error)
    error = db.check_credentials(pin=pin, rfid=rfid)
    if error:
        raise _err(error)
    try:
        window = parse_access_window(
            call.data.get("valid_from", ""), call.data.get("valid_until", ""), call.data.get("max_uses", 0),
        )
    except ValueError as error:
        raise _err(str(error)) from error

    user = AccessUser(
        user_id=str(call.data.get(ATTR_USER_ID, "")),
        user_name=str(call.data.get(ATTR_USER_NAME, "")),
        pin=pin,
        rfid=rfid,
        **window,
    )
    if not user.user_id or not user.user_name:
        raise _err("user_name_required")
    if not db.add_user(user):
        raise _err("user_exists", user_id=user.user_id)
    await _save(hass, rt)
    _update_sensor(rt)
    hass.bus.async_fire(EVENT_USER_ADDED, {ATTR_USER_ID: user.user_id, ATTR_USER_NAME: user.user_name,
                                           ATTR_DEVICE_ID: rt["device_id"]})


async def _svc_remove_user(hass, rt, call):
    user_id = call.data.get(ATTR_USER_ID)
    if not rt["db"].remove_user(user_id):
        raise _err("user_not_found", user_id=user_id)
    await _save(hass, rt)
    _update_sensor(rt)
    hass.bus.async_fire(EVENT_USER_REMOVED, {ATTR_USER_ID: user_id, ATTR_DEVICE_ID: rt["device_id"]})


async def _svc_update_user(hass, rt, call):
    db: AccessDatabase = rt["db"]
    user_id = call.data.get(ATTR_USER_ID)
    user = db.get_user(user_id)
    if not user:
        raise _err("user_not_found", user_id=user_id)
    pin = str(call.data.get(ATTR_USER_PIN, "") or "").strip()
    rfid = str(call.data.get(ATTR_USER_RFID, "") or "").strip().upper()
    if pin:
        error = check_pin_format(pin) or db.check_credentials(pin=pin, exclude_user_id=user_id)
        if error:
            raise _err(error)
    if rfid:
        error = check_rfid_format(rfid) or db.check_credentials(rfid=rfid, exclude_user_id=user_id)
        if error:
            raise _err(error)
    changes = {"user_name": call.data.get(ATTR_USER_NAME, ""), "pin": pin, "rfid": rfid}
    if "enabled" in call.data:
        changes["enabled"] = call.data["enabled"]
    if any(key in call.data for key in ("valid_from", "valid_until", "max_uses")):
        try:
            changes.update(parse_access_window(
                call.data.get("valid_from", ""), call.data.get("valid_until", ""), call.data.get("max_uses", 0),
            ))
        except ValueError as error:
            raise _err(str(error)) from error
    db.update_user(user_id, changes)
    await _save(hass, rt)
    _update_sensor(rt)


async def _svc_add_action(hass, rt, call):
    user_id = call.data.get(ATTR_USER_ID)
    user = rt["db"].get_user(user_id)
    if not user:
        raise _err("user_not_found", user_id=user_id)
    keypad_action = str(call.data.get("keypad_action", "") or "any")
    error = check_keypad_action(keypad_action)
    if error:
        raise _err(error)
    _check_action_target(call)
    user.actions.append(AccessAction(
        entity_id=call.data.get(ATTR_ACTION_ENTITY, ""),
        service=call.data.get(ATTR_ACTION_SERVICE, ""),
        service_data=call.data.get(ATTR_ACTION_DATA, {}),
        action_name=call.data.get("action_name", ""),
        keypad_action=keypad_action,
        delay_before_seconds=int(call.data.get("delay_before_seconds", 0)),
        delay_after_seconds=int(call.data.get("delay_after_seconds", 0)),
    ))
    await _save(hass, rt)
    _update_sensor(rt)


async def _svc_remove_action(hass, rt, call):
    user_id = call.data.get(ATTR_USER_ID)
    action_name = call.data.get("action_name", "")
    user = rt["db"].get_user(user_id)
    if not user:
        raise _err("user_not_found", user_id=user_id)
    before = len(user.actions)
    user.actions = [a for a in user.actions if a.action_name != action_name]
    if len(user.actions) == before:
        raise _err("action_not_found", action_name=action_name)
    await _save(hass, rt)
    _update_sensor(rt)


async def _svc_validate_access(hass, rt, call):
    code = str(call.data.get(ATTR_USER_PIN, "") or call.data.get(ATTR_USER_RFID, "")).strip()
    if not code:
        raise _err("code_required")
    await _mqtt_validate(hass, rt, code, "")


async def _svc_list_users(hass, rt, call):
    rt["last_users"] = [u.user_name for u in rt["db"].get_all_users()]


async def _svc_set_admin_pin(hass, rt, call):
    await _set_system_pin(hass, rt, call, "admin")


async def _svc_set_operator_pin(hass, rt, call):
    await _set_system_pin(hass, rt, call, "operator")


PIN_RESET_SECONDS = 600
PIN_RESET_TRIES = 5


def _by_automation(hass) -> str:
    from .texts import tr

    return tr(hass, "by.automation")


def _phones_of(hass, user_id) -> list:
    """Telefoni (app Companion) collegati a un account di Home Assistant."""
    from homeassistant.util import slugify

    phones = []
    for entry in hass.config_entries.async_entries("mobile_app"):
        if user_id and entry.data.get("user_id") == user_id and entry.data.get("device_name"):
            service = "mobile_app_" + slugify(entry.data["device_name"])
            if hass.services.has_service("notify", service):
                phones.append((service, entry.data["device_name"]))
    return phones


async def _svc_pin_reset_request(hass, rt, call):
    """PIN dimenticato, passo 1: un codice di 6 cifre arriva sul telefono di chi è collegato.

    Due fattori: l'account di Home Assistant (amministratore) e il telefono collegato a quell'account.
    Il codice vale 10 minuti, si può sbagliare 5 volte e non compare mai negli stati o nei log.
    """
    import secrets

    which = str(call.data.get("which", "") or "")
    if which not in ("admin", "operator"):
        raise _err("pin_reset_invalid")
    user_id = getattr(call.context, "user_id", None)
    phones = _phones_of(hass, user_id)
    if not phones:
        raise _err("pin_reset_no_phone")
    code = f"{secrets.randbelow(1_000_000):06d}"
    rt.setdefault("pin_reset", {})[which] = {
        "hash": hashlib.sha256(code.encode()).hexdigest(), "user_id": user_id,
        "until": time.time() + PIN_RESET_SECONDS, "tries": 0,
    }
    from .texts import tr

    label = tr(hass, "pin.admin" if which == "admin" else "pin.operator")
    sent, failed = [], []
    for service, name in phones:
        try:
            await hass.services.async_call("notify", service, {
                "title": tr(hass, "pin.code_title", code=code),
                "message": tr(hass, "pin.code_text", which=label, keypad=rt["device_id"]),
                "data": {"tag": "rfid_pin_reset", "push": {"interruption-level": "time-sensitive"}},
            }, blocking=True)
            sent.append(name)
        except Exception as error:  # un dispositivo che non risponde non blocca gli altri
            _LOGGER.warning("Codice PIN non inviato a %s: %s", name, error)
            failed.append(name)
    if not sent:
        rt["pin_reset"].pop(which, None)
        raise _err("pin_reset_send_failed", devices=", ".join(failed))
    _LOGGER.warning("Codice per reimpostare il PIN %s di '%s' inviato a: %s", which, rt["device_id"], ", ".join(sent))
    return {"sent_to": len(sent), "devices": sent, "failed": failed, "expires_in": PIN_RESET_SECONDS}


async def _svc_pin_reset_confirm(hass, rt, call):
    """PIN dimenticato, passo 2: codice dal telefono + nuovo PIN."""
    which = str(call.data.get("which", "") or "")
    pending = rt.get("pin_reset", {}).get(which)
    user_id = getattr(call.context, "user_id", None)
    if not pending or pending["user_id"] != user_id:
        raise _err("pin_reset_expired")
    if time.time() > pending["until"] or pending["tries"] >= PIN_RESET_TRIES:
        rt["pin_reset"].pop(which, None)
        raise _err("pin_reset_expired")
    code = str(call.data.get("code", "") or "").strip()
    if not hmac.compare_digest(hashlib.sha256(code.encode()).hexdigest(), pending["hash"]):
        pending["tries"] += 1
        if pending["tries"] >= PIN_RESET_TRIES:
            rt["pin_reset"].pop(which, None)
            raise _err("pin_reset_expired")
        raise _err("pin_reset_code_wrong", tries_left=PIN_RESET_TRIES - pending["tries"])
    data = {"new_pin": call.data.get("new_pin", ""), "_reset_ok": True}
    await _set_system_pin(hass, rt, type("Call", (), {"data": data, "context": call.context})(), which)
    rt["pin_reset"].pop(which, None)
    rt["lockouts"][which].reset()
    _LOGGER.warning("PIN %s di '%s' reimpostato con il codice sul telefono", which, rt["device_id"])


async def _svc_clear_tamper_lock(hass, rt, call):
    db: AccessDatabase = rt["db"]
    _require_valid(_verified(rt, "operator", db.operator_pin, str(call.data.get("pin", ""))), "operator")
    rt["keypad_locked_by_tamper"] = False
    _update_sensor(rt)
    hass.bus.async_fire("rfid_tamper_unlocked", {"device_id": rt["device_id"], "source": "operator_card"})
    _LOGGER.info("Tamper lock rimosso da menu operatore su '%s'", rt["device_id"])


async def _svc_verify_admin_pin(hass, rt, call):
    return _verification_response(_verified(rt, "admin", rt["db"].admin_pin, str(call.data.get("pin", ""))))


async def _svc_verify_operator_pin(hass, rt, call):
    return _verification_response(_verified(rt, "operator", rt["db"].operator_pin, str(call.data.get("pin", ""))))


def _verification_response(result: dict) -> dict:
    return {
        "valid": bool(result.get("valid")),
        "locked_out": bool(result.get("locked_out")),
        "not_set": bool(result.get("not_set")),
        "seconds_left": int(result.get("seconds_left", 0)),
    }


async def _svc_test_access_code(hass, rt, call):
    """Operator menu: say which user a code belongs to, without running actions."""
    db: AccessDatabase = rt["db"]
    _require_valid(_verified(rt, "operator", db.operator_pin, str(call.data.get("operator_pin", ""))), "operator")
    code = str(call.data.get("code", "")).strip()
    user = _find_user(rt, code) if code else None
    if not user:
        return {"found": False, "user_name": "", "block_reason": ""}
    return {"found": True, "user_name": user.user_name, "block_reason": user.access_block_reason()}


async def _svc_set_installer_mode(hass, rt, call):
    await _set_installer_mode(hass, rt, call)


async def _svc_get_user_pin(hass, rt, call):
    """Card: show a user's PIN. Needs the admin PIN and counts wrong tries like the other checks."""
    db: AccessDatabase = rt["db"]
    _require_valid(_verified(rt, "admin", db.admin_pin, str(call.data.get("admin_pin", ""))), "admin")
    user_id = call.data.get(ATTR_USER_ID)
    user = db.get_user(user_id)
    if not user:
        raise _err("user_not_found", user_id=user_id)
    return {"user_id": user_id, "pin": user.pin}


def _check_action_target(call: ServiceCall):
    """Solo i domini offerti dalla card (ALLOWED_ACTION_DOMAINS): il resto è rifiutato."""
    for value in (call.data.get(ATTR_ACTION_SERVICE, ""), call.data.get(ATTR_ACTION_ENTITY, "")):
        domain = str(value or "").split(".")[0]
        if domain not in ALLOWED_ACTION_DOMAINS:
            raise ServiceValidationError(
                f"Dominio non ammesso per un'azione: {domain or '?'}",
                translation_domain=DOMAIN,
                translation_key="unsupported_action_domain",
                translation_placeholders={"domain": domain or "?"},
            )


async def _svc_read_card(hass, rt, call):
    """Card: aspetta la prossima tessera letta sul tastierino e la restituisce solo come risposta."""
    try:
        timeout = int(call.data.get("timeout", DEFAULT_CARD_TIMEOUT))
    except (TypeError, ValueError) as error:
        raise _err("timeout_not_number") from error
    timeout = max(1, min(MAX_CARD_TIMEOUT, timeout))
    waiter = asyncio.get_running_loop().create_future()
    rt["card_waiters"].append(waiter)
    try:
        code = await asyncio.wait_for(waiter, timeout=timeout)
    except asyncio.TimeoutError:
        code = ""
    finally:
        if waiter in rt["card_waiters"]:
            rt["card_waiters"].remove(waiter)
    return {"rfid": code}


async def _svc_add_sos_action(hass, rt, call):
    """Global SOS action: runs on the emergency key for everybody, not for one user."""
    db: AccessDatabase = rt["db"]
    action_name = str(call.data.get("action_name", "") or "").strip()
    if not action_name:
        raise _err("sos_name_required")
    _check_action_target(call)
    if any(a.action_name == action_name for a in db.sos_actions):
        raise _err("sos_action_exists", action_name=action_name)
    db.sos_actions.append(AccessAction(
        entity_id=call.data.get(ATTR_ACTION_ENTITY, ""),
        service=call.data.get(ATTR_ACTION_SERVICE, ""),
        service_data=call.data.get(ATTR_ACTION_DATA, {}),
        action_name=action_name,
    ))
    await _save(hass, rt)
    _update_sensor(rt)


async def _svc_remove_sos_action(hass, rt, call):
    db: AccessDatabase = rt["db"]
    action_name = call.data.get("action_name", "")
    before = len(db.sos_actions)
    db.sos_actions = [a for a in db.sos_actions if a.action_name != action_name]
    if len(db.sos_actions) == before:
        raise _err("sos_action_not_found", action_name=action_name)
    await _save(hass, rt)
    _update_sensor(rt)


async def _svc_copy_user(hass, rt, call):
    """Copia un utente (PIN, tessera, azioni) su un altro tastierino.

    Si chiede il PIN admin del tastierino di destinazione: il PIN dell'utente non torna mai
    alla card. Le azioni vengono copiate così come sono: le entità possono non esistere lì.
    """
    user_id = call.data.get(ATTR_USER_ID)
    user = rt["db"].get_user(user_id)
    if not user:
        raise _err("user_not_found", user_id=user_id)
    target_id = str(call.data.get("target_device_id", "") or "").strip()
    if not target_id:
        raise _err("copy_target_required")
    if target_id == rt["device_id"]:
        raise _err("copy_same_keypad")
    target = next((r for r in _runtimes(hass).values() if r["device_id"] == target_id), None)
    if target is None:
        raise _err("unknown_device", device_id=target_id)

    target_db: AccessDatabase = target["db"]
    _require_valid(
        _verified(target, "admin", target_db.admin_pin, str(call.data.get("admin_pin", ""))),
        "admin",
    )
    if target_db.get_user(user_id):
        raise _err("copy_user_exists", target_id=target_id)
    error = target_db.check_credentials(pin=user.pin, rfid=user.rfid)
    if error:
        raise _err(error)

    target_db.add_user(AccessUser(
        user_id=user.user_id,
        user_name=user.user_name,
        pin=user.pin,
        rfid=user.rfid,
        actions=[copy.deepcopy(a) for a in user.actions],
        enabled=user.enabled,
        valid_from=user.valid_from,
        valid_until=user.valid_until,
        max_uses=user.max_uses,
        # Permessi d'allarme sì, link della web app no: va creato apposta per l'altro tastierino.
        alarm_arm=user.alarm_arm,
        alarm_disarm=user.alarm_disarm,
        alarm_zones=list(user.alarm_zones),
        alarm_days=list(user.alarm_days),
        alarm_time_from=user.alarm_time_from,
        alarm_time_to=user.alarm_time_to,
        alarm_notify=list(user.alarm_notify),
    ))
    await _save(hass, target)
    _update_sensor(target)
    hass.bus.async_fire(EVENT_USER_ADDED, {
        ATTR_USER_ID: user.user_id, ATTR_USER_NAME: user.user_name, ATTR_DEVICE_ID: target_id,
    })
    _LOGGER.info("Utente '%s' copiato da '%s' a '%s'", user_id, rt["device_id"], target_id)


def keypads_from_zigbee(items) -> list:
    """Keep the Zigbee devices that are keypads (KEPZB-110 or described as keypad)."""
    keypads = []
    for item in items if isinstance(items, list) else []:
        if not isinstance(item, dict) or item.get("type") == "Coordinator":
            continue
        name = str(item.get("friendly_name") or "").strip()
        definition = item.get("definition") or {}
        model = str(definition.get("model") or "")
        description = str(definition.get("description") or "")
        if not name:
            continue
        if "KEPZB" not in model.upper() and "KEYPAD" not in description.upper() and "TASTIER" not in description.upper():
            continue
        keypads.append({
            "friendly_name": name,
            "model": model,
            "topic": f"zigbee2mqtt/{name}",
        })
    return keypads


async def _discover_keypads(hass: HomeAssistant) -> dict:
    """Read the Zigbee2MQTT device list (retained) and return the keypads found."""
    found: dict = {}
    got_list = asyncio.Event()

    @callback
    def _on_devices(msg):
        try:
            payload = json.loads(msg.payload)
        except (TypeError, ValueError):
            return
        if isinstance(payload, list):
            found["items"] = payload
            got_list.set()

    try:
        unsubscribe = await mqtt.async_subscribe(hass, ZIGBEE_DEVICES_TOPIC, _on_devices, qos=0)
    except Exception as error:
        raise _err("mqtt_unavailable", reason=str(error)) from error
    try:
        await asyncio.wait_for(got_list.wait(), timeout=DISCOVERY_TIMEOUT_SECONDS)
    except asyncio.TimeoutError:
        _LOGGER.warning("Nessun elenco da %s: Zigbee2MQTT è acceso?", ZIGBEE_DEVICES_TOPIC)
    finally:
        unsubscribe()
    return {"devices": keypads_from_zigbee(found.get("items", []))}


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up RFID Access & Alarm from a config entry."""
    try:
        device_id = entry.data.get(CONF_DEVICE_ID)
        mqtt_topic = entry.options.get(CONF_MQTT_TOPIC) or entry.data.get(CONF_MQTT_TOPIC, "")
        _LOGGER.info("Setting up RFID Access & Alarm v%s for device: %s", VERSION, device_id)

        db = AccessDatabase()
        store_path = Path(hass.config.config_dir) / DOMAIN / f"{device_id}.json"
        try:
            data, restored = await hass.async_add_executor_job(storage.load, store_path)
            if data is not None:
                db.from_dict(data)
                _LOGGER.info("Loaded %s users from storage", len(db.users))
                if restored:
                    _LOGGER.warning("Restored from the backup copy (%s) for '%s'", restored, device_id)
                    await _save_database(hass, store_path, db)
                else:
                    await hass.async_add_executor_job(storage.save_backup, store_path, data)
        except Exception as error:
            _LOGGER.error("Failed to load persistent data: %s", error)

        rt = {
            "entry_id": entry.entry_id,
            "device_id": device_id,
            DATA_COORDINATOR: device_id,
            DATA_USERS_DB: db,
            "db": db,
            "store_path": store_path,
            "entry": entry,
            "tamper_active": False,
            "tamper_since": 0.0,
            "tamper_timer": None,
            "keypad_locked_by_tamper": False,
            "installer_until": 0.0,
            "installer_timer": None,
            "card_waiters": [],
            "lockouts": {"admin": PinLockout(), "operator": PinLockout(), "keypad": PinLockout()},
        }
        hass.data.setdefault(DOMAIN, {})[entry.entry_id] = rt
        entry.async_on_unload(entry.add_update_listener(_options_changed))

        @callback
        def _mqtt_message_received(msg):
            """Handle MQTT message from keypad."""
            try:
                payload = json.loads(msg.payload)

                tamper = payload.get("tamper")
                if tamper is not None:
                    was_tamper = rt["tamper_active"]
                    if tamper and not was_tamper:
                        # L'apertura si registra sempre; il blocco scatta solo se resta aperto oltre il ritardo.
                        rt["tamper_active"] = True
                        rt["tamper_since"] = time.time()
                        _update_sensor(rt)
                        hass.bus.async_fire("rfid_tamper_detected", {"device_id": device_id})
                        _LOGGER.warning(
                            "Coperchio aperto su '%s': il tastierino si blocca se resta aperto oltre %s s",
                            device_id, _tamper_delay(rt),
                        )
                        if rt.get("tamper_timer"):
                            rt["tamper_timer"]()
                        rt["tamper_timer"] = async_call_later(
                            hass, _tamper_delay(rt), callback(lambda _now: _tamper_check(hass, rt)),
                        )
                    elif not tamper and was_tamper:
                        rt["tamper_active"] = False
                        if rt.get("tamper_timer"):
                            rt["tamper_timer"]()
                            rt["tamper_timer"] = None
                        _update_sensor(rt)
                        if rt["keypad_locked_by_tamper"]:
                            _LOGGER.info(
                                "Coperchio chiuso su '%s' - tastierino ancora bloccato: "
                                "PIN operatore + Arma Tutto per riabilitarlo.", device_id,
                            )
                        else:
                            _LOGGER.info("Coperchio chiuso su '%s' prima del ritardo: nessun blocco", device_id)

                action_code = str(payload.get("action_code", "") or "").strip()
                action_type = str(payload.get("action", "")).lower()
                if action_type == KEYPAD_ACTION_EMERGENCY:
                    # SOS: anche senza codice, e prima di tamper e blocco PIN.
                    hass.async_create_task(_handle_emergency(hass, rt, action_code))
                    return
                if not action_code:
                    return
                hass.async_create_task(_mqtt_validate(hass, rt, action_code, action_type))
            except json.JSONDecodeError:
                _LOGGER.debug("Non-JSON MQTT message on keypad topic: %s", msg.payload)
            except Exception as error:
                _LOGGER.error("Error processing keypad MQTT message: %s", error)

        if mqtt_topic:
            try:
                rt["mqtt_unsubscribe"] = await mqtt.async_subscribe(
                    hass, mqtt_topic, _mqtt_message_received, qos=0
                )
                _LOGGER.info("Subscribed to MQTT topic: %s", mqtt_topic)
            except Exception as error:
                _LOGGER.error("Failed to subscribe to MQTT topic '%s': %s", mqtt_topic, error)

        if entry.options.get(CONF_ALARM):
            from .alarm_runtime import AlarmRuntime

            async def _save_rt():
                await _save(hass, rt)

            rt["alarm"] = AlarmRuntime(hass, rt, _save_rt)

        try:
            await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
        except Exception as error:
            _LOGGER.error("Error forwarding platforms: %s", error)

        if rt.get("alarm"):
            await rt["alarm"].async_start()
            _LOGGER.info("Modulo allarme attivo per '%s' (%s sensori)", device_id, len(rt["alarm"].config.sensors))

        _LOGGER.info("RFID Access & Alarm v%s setup complete for '%s' (MQTT: %s)", VERSION, device_id, mqtt_topic)
        return True

    except Exception as error:
        _LOGGER.error("Failed to setup RFID Access & Alarm: %s", error)
        return False


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry. The user file stays on disk."""
    rt = hass.data.get(DOMAIN, {}).get(entry.entry_id, {})
    unsubscribe = rt.get("mqtt_unsubscribe")
    if unsubscribe:
        unsubscribe()
    if rt.get("tamper_timer"):
        rt["tamper_timer"]()
    if rt.get("installer_timer"):
        rt["installer_timer"]()
    if rt.get("alarm"):
        await rt["alarm"].async_stop()
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id, None)
    return unload_ok


# ---------------------------------------------------------------- modulo allarme: servizi

def _alarm(rt: dict):
    runtime = rt.get("alarm")
    if runtime is None:
        raise _err("alarm_not_enabled")
    return runtime


def _check_entity(value, domain: str) -> str:
    entity_id = str(value or "").strip()
    if not entity_id.startswith(f"{domain}.") or len(entity_id) <= len(domain) + 1:
        raise _err("alarm_entity_invalid", entity_id=entity_id or "?", domain=domain)
    return entity_id


def _check_zone(runtime, zone: str) -> str:
    if zone not in runtime.config.zone_ids():
        raise _err("alarm_zone_unknown", zone=zone)
    return zone


def _modes(value, default):
    if value is None or value == "":
        return default
    if isinstance(value, str):
        value = [v.strip() for v in value.split(",")]
    modes = [m for m in value if m in alarm_logic.MODES]
    if not modes:
        raise _err("alarm_mode_invalid")
    return modes


async def _svc_alarm_settings(hass, rt, call):
    runtime = _alarm(rt)
    from dataclasses import asdict

    merged = asdict(runtime.config.settings)
    for key in SERVICE_FIELDS[SERVICE_ALARM_SETTINGS]:
        if key != "device_id" and key in call.data:
            merged[key] = call.data[key]
    settings = alarm_logic.AlarmSettings.from_dict(merged)
    if settings.ai_task_entity:
        _check_entity(settings.ai_task_entity, "ai_task")
    for entity_id in settings.sirens:
        if entity_id.split(".")[0] not in ("siren", "switch", "light"):
            raise _err("alarm_entity_invalid", entity_id=entity_id, domain="siren")
    unknown = [z for z in settings.night_zones if z not in [x["id"] for x in settings.zones]]
    if unknown:
        raise _err("alarm_zone_unknown", zone=unknown[0])
    for entity_id in settings.persons:
        _check_entity(entity_id, "person")
    for entity_id in settings.beep_sirens:
        _check_entity(entity_id, "siren")
    for entity_id in settings.lights:
        if entity_id.split(".")[0] not in ("light", "switch"):
            raise _err("alarm_entity_invalid", entity_id=entity_id, domain="light")
    for entity_id in settings.covers:
        _check_entity(entity_id, "cover")
    if "auto_arm_time" in call.data and call.data["auto_arm_time"] and not settings.auto_arm_time:
        raise _err("alarm_time_invalid")
    runtime.config.settings = settings
    await runtime.async_reload_config()


async def _svc_alarm_set_sensor(hass, rt, call):
    runtime = _alarm(rt)
    entity_id = _check_entity(call.data.get("entity_id"), "binary_sensor")
    current = runtime.config.sensor(entity_id)
    data = {} if current is None else {
        "name": current.name, "zone": current.zone, "kind": current.kind, "modes": current.modes,
        "entry_delay": current.entry_delay, "trigger_on_close": current.trigger_on_close,
        "confirm": current.confirm,
    }
    for key in ("name", "zone", "kind", "entry_delay", "trigger_on_close", "confirm"):
        if key in call.data:
            data[key] = call.data[key]
    if current is None and not data.get("name"):
        state = hass.states.get(entity_id)
        data["name"] = str(state.attributes.get("friendly_name", "")) if state else ""
    if current is None and "kind" not in data:
        state = hass.states.get(entity_id)
        data["kind"] = alarm_logic.suggest_kind(str(state.attributes.get("device_class", ""))) if state else ""
        data["kind"] = data["kind"] or alarm_logic.KIND_CONTACT
    if data.get("kind", alarm_logic.KIND_CONTACT) not in alarm_logic.KINDS:
        raise _err("alarm_kind_invalid")
    _check_zone(runtime, str(data.get("zone", "piano_terra")))
    data["entity_id"] = entity_id
    sensor = alarm_logic.AlarmSensor.from_dict(data)
    if "modes" in call.data:
        sensor.modes = _modes(call.data.get("modes"), sensor.modes)
    elif current is not None:
        sensor.modes = list(current.modes)
    runtime.config.sensors = [s for s in runtime.config.sensors if s.entity_id != entity_id] + [sensor]
    await runtime.async_reload_config()


async def _svc_alarm_remove_sensor(hass, rt, call):
    runtime = _alarm(rt)
    entity_id = str(call.data.get("entity_id", ""))
    if runtime.config.sensor(entity_id) is None:
        raise _err("alarm_sensor_not_found", entity_id=entity_id)
    runtime.config.sensors = [s for s in runtime.config.sensors if s.entity_id != entity_id]
    await runtime.async_reload_config()


async def _svc_alarm_set_camera(hass, rt, call):
    runtime = _alarm(rt)
    person = _check_entity(call.data.get("person_entity"), "binary_sensor")
    camera_entity = str(call.data.get("camera_entity", "") or "")
    if camera_entity:
        _check_entity(camera_entity, "camera")
    zone = _check_zone(runtime, str(call.data.get("zone", "esterno") or "esterno"))
    name = str(call.data.get("name", "") or "")
    if not name:
        state = (hass.states.get(camera_entity) if camera_entity else None) or hass.states.get(person)
        name = str(state.attributes.get("friendly_name", "")) if state else ""
    camera = alarm_logic.AlarmCamera(
        person_entity=person, camera_entity=camera_entity, name=name, zone=zone,
        modes=_modes(call.data.get("modes"), list(alarm_logic.MODES)),
        hint=str(call.data.get("hint", "") or "").strip()[:200],
    )
    runtime.config.cameras = [c for c in runtime.config.cameras if c.person_entity != person] + [camera]
    await runtime.async_reload_config()


async def _svc_alarm_remove_camera(hass, rt, call):
    runtime = _alarm(rt)
    person = str(call.data.get("person_entity", ""))
    if runtime.config.camera(person) is None:
        raise _err("alarm_camera_not_found", entity_id=person)
    runtime.config.cameras = [c for c in runtime.config.cameras if c.person_entity != person]
    await runtime.async_reload_config()


async def _svc_alarm_discover(hass, rt, call):
    return {"sensors": _alarm(rt).discover()}


async def _svc_keypad_press(hass, rt, call):
    """Tastierino virtuale: come digitare il codice e premere un tasto sul tastierino Zigbee."""
    code = str(call.data.get("code", "") or "").strip()
    keypad_action = str(call.data.get("keypad_action", "") or "any")
    error = check_keypad_action(keypad_action)
    if error:
        raise _err(error)
    if not code:
        raise _err("code_required")
    result = await _handle_code(hass, rt, code, keypad_action, source="tastierino virtuale")
    return {"granted": False, "reason": "", "user_name": "", "actions": 0, "alarm": "", "seconds_left": 0, **result}


async def _svc_alarm_discover_cameras(hass, rt, call):
    return {"cameras": _alarm(rt).discover_cameras()}


async def _svc_alarm_patrol(hass, rt, call):
    runtime = _alarm(rt)
    await runtime._patrol_tick()
    return {"problems": runtime.patrol_problems, "sensors": len(runtime.config.sensors)}


async def _svc_alarm_set_user(hass, rt, call):
    runtime = _alarm(rt)
    db: AccessDatabase = rt["db"]
    user_id = call.data.get(ATTR_USER_ID)
    user = db.get_user(user_id)
    if not user:
        raise _err("user_not_found", user_id=user_id)
    zones = call.data.get("alarm_zones", user.alarm_zones)
    if isinstance(zones, str):
        zones = [z.strip() for z in zones.split(",") if z.strip()]
    for zone in zones or []:
        _check_zone(runtime, zone)
    days = call.data.get("alarm_days", user.alarm_days)
    if isinstance(days, str):
        days = [d.strip() for d in days.split(",") if d.strip()]
    try:
        days = [int(d) for d in days or []]
    except (TypeError, ValueError) as error:
        raise _err("alarm_days_invalid") from error
    time_from = str(call.data.get("alarm_time_from", user.alarm_time_from) or "")
    time_to = str(call.data.get("alarm_time_to", user.alarm_time_to) or "")
    error = alarm_logic.check_schedule(days, time_from, time_to)
    if error:
        raise _err(error)
    for key in ("alarm_arm", "alarm_disarm"):
        if key in call.data:
            setattr(user, key, bool(call.data[key]))
    if "alarm_notify" in call.data:
        targets = call.data.get("alarm_notify") or []
        if isinstance(targets, str):
            targets = [t.strip() for t in targets.split(",") if t.strip()]
        user.alarm_notify = [t if t.startswith("notify.") else f"notify.{t}" for t in targets]
    user.alarm_zones = list(zones or [])
    user.alarm_days = sorted(set(days))
    user.alarm_time_from, user.alarm_time_to = time_from, time_to
    await _save(hass, rt)
    _update_sensor(rt)
    runtime._write()


def _base_url(hass) -> str:
    """Indirizzo esterno (Nabu Casa o external_url), altrimenti quello interno."""
    try:
        from homeassistant.helpers.network import get_url

        try:
            return get_url(hass, allow_internal=False, allow_ip=False, prefer_external=True, allow_cloud=True)
        except Exception:
            return get_url(hass)
    except Exception:
        return ""


async def _svc_alarm_create_link(hass, rt, call):
    """Crea (o rifà) il link personale: il vecchio smette subito di funzionare."""
    _alarm(rt)
    db: AccessDatabase = rt["db"]
    user_id = call.data.get(ATTR_USER_ID)
    user = db.get_user(user_id)
    if not user:
        raise _err("user_not_found", user_id=user_id)
    if not user.pin:
        raise _err("alarm_link_needs_pin")
    token = alarm_logic.new_link_token()
    user.web_token_hash = alarm_logic.token_hash(token)
    await _save(hass, rt)
    _update_sensor(rt)
    path = f"/{DOMAIN}/app/{token}"
    return {"url": _base_url(hass).rstrip("/") + path, "path": path}


async def _svc_alarm_revoke_link(hass, rt, call):
    db: AccessDatabase = rt["db"]
    user_id = call.data.get(ATTR_USER_ID)
    user = db.get_user(user_id)
    if not user:
        raise _err("user_not_found", user_id=user_id)
    user.web_token_hash = ""
    await _save(hass, rt)
    _update_sensor(rt)


async def _svc_alarm_zones(hass, rt, call):
    """Card: inserisce (senza PIN) o disinserisce (con il PIN) le zone scelte.

    Disinserire senza PIN è permesso solo alle automazioni e agli amministratori di Home Assistant.
    """
    from .alarm_runtime import AlarmError

    runtime = _alarm(rt)
    action = str(call.data.get("action", "") or "")
    mode = str(call.data.get("mode", "") or alarm_logic.MODE_AWAY)
    if action not in (alarm_logic.ACTION_ARM, alarm_logic.ACTION_DISARM) or mode not in alarm_logic.MODES:
        raise _err("alarm_mode_invalid")
    zones = call.data.get("zones") or []
    if isinstance(zones, str):
        zones = [z.strip() for z in zones.split(",") if z.strip()]
    code = str(call.data.get("code", "") or "").strip()
    seconds = call.data.get("delay")
    if seconds is not None:
        try:
            seconds = int(seconds)
        except (TypeError, ValueError) as error:
            raise _err("alarm_delay_invalid") from error
        if not 0 <= seconds <= alarm_logic.MAX_EXIT_DELAY:
            raise _err("alarm_delay_invalid")
    bypass = call.data.get("bypass") or []
    if isinstance(bypass, str):
        bypass = [b.strip() for b in bypass.split(",") if b.strip()]
    force = bool(call.data.get("force", False))
    try:
        if code:
            user = runtime.check_code(code, action)
            await runtime.user_command(user, action, mode, source="", zones=list(zones), seconds=seconds,
                                       bypass=list(bypass), duress=runtime.last_duress)
            return
        user_id = getattr(call.context, "user_id", None)
        ha_user = await hass.auth.async_get_user(user_id) if user_id else None
        if action == alarm_logic.ACTION_DISARM and ha_user is not None and not ha_user.is_admin:
            raise AlarmError("alarm_code_required")
        by = (ha_user.name if ha_user else "") or _by_automation(hass)
        phones = runtime.phones_for_ha_user(user_id)
        if action == alarm_logic.ACTION_ARM and not zones:
            # Nessuna zona scelta: tutto l'allarme nella modalità data (Notte = zone della notte)
            engine = runtime.engine
            await runtime.arm(mode if engine.state == alarm_logic.DISARMED else (engine.mode or mode), by,
                              seconds=seconds, notify=phones, bypass=list(bypass), force=force)
            return
        chosen = runtime.pick_zones(runtime.config.zone_ids(), list(zones))
        await runtime.zones_command(action, mode, by, chosen, seconds=seconds, notify=phones,
                                    bypass=list(bypass), force=force)
    except AlarmError as error:
        key = f"alarm_user_{error.key}" if error.key in ("disabled", "not_yet_valid", "expired", "uses_exhausted") else error.key
        raise _err(key, **error.placeholders) from error


async def _svc_alarm_test(hass, rt, call):
    """Prova sensori: per 30 minuti i sensori si spuntano nella card e la sirena non suona."""
    from .alarm_runtime import AlarmError

    runtime = _alarm(rt)
    action = str(call.data.get("action", "start") or "start")
    if action not in ("start", "stop"):
        raise _err("alarm_mode_invalid")
    user_id = getattr(call.context, "user_id", None)
    ha_user = await hass.auth.async_get_user(user_id) if user_id else None
    try:
        await runtime.test_mode(action == "start", (ha_user.name if ha_user else "") or _by_automation(hass))
    except AlarmError as error:
        raise _err(error.key) from error


async def _svc_alarm_arm_preview(hass, rt, call):
    """Sensori aperti o che non rispondono per l'inserimento che si sta per fare (solo lettura)."""
    runtime = _alarm(rt)
    mode = str(call.data.get("mode", "") or alarm_logic.MODE_AWAY)
    if mode not in alarm_logic.MODES:
        raise _err("alarm_mode_invalid")
    zones = call.data.get("zones") or None
    if isinstance(zones, str):
        zones = [z.strip() for z in zones.split(",") if z.strip()] or None
    return {"problems": runtime.arm_preview(mode, list(zones) if zones else None),
            "block": runtime.config.settings.arm_check == alarm_logic.ARM_CHECK_BLOCK}


async def _svc_alarm_phone(hass, rt, call):
    """Telefoni e orologi: action on / off (notifiche dell'allarme), test (notifica di prova), refresh."""
    from .alarm_runtime import AlarmError

    runtime = _alarm(rt)
    action = str(call.data.get("action", "") or "")
    service = str(call.data.get("service", "") or "")
    user_id = getattr(call.context, "user_id", None)
    ha_user = await hass.auth.async_get_user(user_id) if user_id else None
    try:
        if action == "refresh":
            await runtime.refresh_phones()
        elif action in ("on", "off"):
            await runtime.set_phone(service, action == "on", ha_user.name if ha_user else "")
        elif action == "test":
            await runtime.test_phone(service)
        else:
            raise AlarmError("alarm_mode_invalid")
    except AlarmError as error:
        raise _err(error.key, **error.placeholders) from error


def _zone_slug(name: str, taken) -> str:
    import re
    import unicodedata

    text = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    base = re.sub(r"[^a-z0-9]+", "_", text).strip("_") or "zona"
    slug, n = base, 2
    while slug in taken:
        slug, n = f"{base}_{n}", n + 1
    return slug


async def _svc_alarm_zone_save(hass, rt, call):
    """Crea una zona (senza "zone") o ne cambia nome e appartenenza alla Notte."""
    runtime = _alarm(rt)
    settings = runtime.config.settings
    name = str(call.data.get("name", "") or "").strip()
    zone_id = str(call.data.get("zone", "") or "").strip()
    zones = [dict(z) for z in settings.zones]
    if zone_id:
        current = next((z for z in zones if z["id"] == zone_id), None)
        if current is None:
            raise _err("alarm_zone_unknown", zone=zone_id)
        if name:
            current["name"] = name[:40]
    else:
        if not name:
            raise _err("alarm_zone_name_required")
        if any(z["name"].lower() == name.lower() for z in zones):
            raise _err("alarm_zone_exists", zone=name)
        if len(zones) >= 12:
            raise _err("alarm_zone_too_many")
        zone_id = _zone_slug(name, {z["id"] for z in zones})
        zones.append({"id": zone_id, "name": name[:40]})
    night = list(settings.night_zones)
    if "night" in call.data:
        if call.data["night"] and zone_id not in night:
            night.append(zone_id)
        if not call.data["night"]:
            night = [z for z in night if z != zone_id]
    settings.zones = zones
    settings.night_zones = [z["id"] for z in zones if z["id"] in night]
    await runtime.async_reload_config()
    return None


async def _svc_alarm_zone_remove(hass, rt, call):
    """Elimina una zona vuota (nessun sensore né telecamera) con l'allarme disinserito."""
    runtime = _alarm(rt)
    zone_id = str(call.data.get("zone", "") or "").strip()
    settings = runtime.config.settings
    zone = next((z for z in settings.zones if z["id"] == zone_id), None)
    if zone is None:
        raise _err("alarm_zone_unknown", zone=zone_id)
    used = [s for s in runtime.config.sensors if s.zone == zone_id] + [c for c in runtime.config.cameras if c.zone == zone_id]
    if used:
        raise _err("alarm_zone_in_use", zone=zone["name"], count=len(used))
    if runtime.engine.state != alarm_logic.DISARMED:
        raise _err("alarm_zone_armed")
    if len(settings.zones) <= 1:
        raise _err("alarm_zone_last")
    settings.zones = [z for z in settings.zones if z["id"] != zone_id]
    settings.night_zones = [z for z in settings.night_zones if z != zone_id]
    for user in rt["db"].users.values():
        user.alarm_zones = [z for z in user.alarm_zones if z != zone_id]
    await runtime.async_reload_config()
    _update_sensor(rt)


async def _svc_alarm_stop_siren(hass, rt, call):
    """Card: ferma la sirena con il PIN di un utente (senza PIN solo automazioni e amministratori)."""
    from .alarm_runtime import AlarmError

    runtime = _alarm(rt)
    code = str(call.data.get("code", "") or "").strip()
    try:
        if code:
            await runtime.code_silence(code)
            return
        user_id = getattr(call.context, "user_id", None)
        ha_user = await hass.auth.async_get_user(user_id) if user_id else None
        if ha_user is not None and not ha_user.is_admin:
            raise AlarmError("alarm_code_required")
        await runtime.silence((ha_user.name if ha_user else "") or _by_automation(hass))
    except AlarmError as error:
        key = f"alarm_user_{error.key}" if error.key in ("disabled", "not_yet_valid", "expired", "uses_exhausted") else error.key
        raise _err(key, **error.placeholders) from error


async def _svc_alarm_silence(hass, rt, call):
    await _alarm(rt).silence("Home Assistant")


async def _save_database(hass: HomeAssistant, store_path: Path, db: AccessDatabase):
    """Save database to file."""
    try:
        # Tutto il lavoro su disco (anche la cartella) gira nell'executor, fuori dal loop di Home Assistant.
        await hass.async_add_executor_job(storage.save, store_path, db.to_dict())
    except Exception as error:
        _LOGGER.error("Failed to save database: %s", error)
