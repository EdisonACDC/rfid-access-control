"""Modulo allarme collegato a Home Assistant.

La logica sta in alarm.py; qui ci sono solo gli ascoltatori dei sensori, i tempi,
le sirene, le notifiche con la foto, la conferma IA e la ronda.

Regola di sicurezza: niente di quello che non è essenziale (notifiche, IA, luci)
può impedire alla sirena di partire. Ogni chiamata esterna è protetta da try/except.
"""
from __future__ import annotations

import asyncio
import json
import logging
import os
import time
from pathlib import Path
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from homeassistant.const import EVENT_HOMEASSISTANT_STARTED
from homeassistant.core import Context, CoreState, Event, HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.event import (
    async_track_time_change,
    async_call_later,
    async_track_state_change_event,
    async_track_time_interval,
)

from . import alarm as logic
from .const import CONF_MQTT_TOPIC
from .texts import tr as _tr
from .models import AccessUser, PinLockout

_LOGGER = logging.getLogger(__name__)

EVENT_ALARM_STATE = "rfid_alarm_state"
EVENT_ALARM_TRIGGERED = "rfid_alarm_triggered"
EVENT_ALARM_NEW_SENSOR = "rfid_alarm_new_sensor"
PATROL_EVERY = timedelta(minutes=30)
# Dopo il riavvio si aspetta che Zigbee2MQTT ripubblichi gli stati prima di confrontarli
RESTART_GRACE_SECONDS = 45
EVENTS_KEEP = 100
# Foto in serie: cartella dentro /media (si vedono nell'app e nel browser multimediale) e durata
PHOTO_FOLDER = "rfid_alarm"
PHOTO_KEEP_DAYS = 14
# Un allarme scattato da meno di così fa ripartire la sirena dopo un riavvio
RESOUND_WINDOW_SECONDS = 600
NOTIFY_ACTION_DISARM = "RFID_ALARM_DISARM"
NOTIFY_ACTION_SIREN_OFF = "RFID_ALARM_SIREN_OFF"
NOTIFY_ACTION_ARM = "RFID_ALARM_ARM"
NOTIFY_ACTION_ADD_PHONE = "RFID_ALARM_ADDPHONE"
# Un telefono appena collegato registra il suo servizio di notifica dopo qualche secondo
PHONE_CHECK_DELAY = 30
EVENT_ALARM_DURESS = "rfid_alarm_duress"
# Bip d'ingresso: ogni quanti secondi, e volume (0-1) delle sirene che lo fanno
BEEP_EVERY = 5
BEEP_VOLUME = 0.1
FIRE_TONES = ("fire", "fire_panic")
# Un sensore che non risponde: si avvisa se resta così per più di questi secondi
# (dopo un riavvio i sensori Zigbee tornano da soli in pochi secondi)
MISSING_GRACE_SECONDS = 120
# Toni da intrusione, in ordine di preferenza (per le sirene che hanno più suoni)
INTRUSION_TONES = ("burglar", "intruder", "intrusion", "police_panic", "police", "emergency")
SIREN_SUPPORT_DURATION = 16
FIRE_CLASSES = ("smoke", "gas", "carbon_monoxide", "heat")
# Integrazioni i cui binary_sensor non sono sensori d'allarme (browser, pannelli)
SKIP_PLATFORMS = ("browser_mod",)

AI_INSTRUCTIONS = (
    "Queste sono {frames} immagini di una telecamera di sicurezza di una casa, prese a circa un secondo "
    "l'una dall'altra. C'è almeno una persona (un essere umano) in almeno una immagine? Animali, ombre, "
    "veicoli vuoti, piante mosse dal vento e riflessi NON sono persone. Rispondi person=true solo se sei "
    "ragionevolmente sicuro che ci sia una persona. "
    "courier=true se la persona è chiaramente un corriere o un postino: divisa o giubbotto di un corriere "
    "(es. Poste, DHL, GLS, BRT, SDA, Amazon, UPS) o che consegna un pacco o la posta. Nel dubbio courier=false. "
    "Descrivi la scena in breve.{hint}"
)

AI_HINT = (
    " Conta come persona SOLO chi si trova qui: {hint}. Chi è fuori da quest'area (per esempio guarda "
    "da oltre il cancello o passa in strada) NON conta: in quel caso person=false."
)


class AlarmError(Exception):
    """Errore da mostrare all'utente: key è la chiave di traduzione."""

    def __init__(self, key: str, **placeholders):
        super().__init__(key)
        self.key = key
        self.placeholders = placeholders


class AlarmRuntime:
    """Il modulo allarme di un tastierino (config entry)."""

    def __init__(self, hass: HomeAssistant, rt: dict, save_cb):
        self.hass = hass
        self.rt = rt
        self.db = rt["db"]
        self._save_cb = save_cb
        fresh = not self.db.alarm
        self.config = logic.AlarmConfig.from_dict(self.db.alarm)
        if fresh:
            # Allarme appena acceso: le zone di partenza nella lingua di Home Assistant
            for zone in self.config.settings.zones:
                zone["name"] = _tr(hass, f"zone.{zone['id']}") if zone["id"] in ("garage", "piano_terra", "esterno") else zone["name"]
        self.engine = logic.AlarmEngine(self.config)
        self.engine.restore(self.db.alarm_state, time.time())
        self._restart_pending = self.engine.state != logic.DISARMED
        self.lockout = PinLockout()
        self.entity = None
        # Chi vuole sapere quando cambia qualcosa (i pulsanti: zone nuove, icone)
        self.listeners = []
        # Luci accese dall'allarme (erano spente): al disinserimento si rispengono
        self._lights_by_alarm: List[str] = []
        self.patrol_problems: List[Dict[str, Any]] = []
        self._reported: set = set()
        self.last_open: List[str] = []
        self.last_ai: Dict[str, Any] = {}
        self._unsubs: list = []
        self._timer = None
        self._siren_timer = None
        self._zone_timers: List[Any] = []
        self._beep_timer = None
        self._reminded = False
        self.last_duress = False
        self.phones_cache: List[Dict[str, Any]] = []
        # Sensori che non rispondono: timer di conferma e quelli già segnalati
        self._missing_timers: Dict[str, Any] = {}
        self._missing_told: set = set()
        self._camera_busy: Dict[str, float] = {}
        # Ultimo messaggio Zigbee2MQTT di ogni sensore (secondi Unix) e topic già ascoltati
        self._heard: Dict[str, float] = {}
        self._heard_unsubs: Dict[str, Any] = {}
        # Registro degli eventi (ultimi EVENTS_KEEP), salvato con gli utenti: la card lo mostra
        self.events: List[Dict[str, Any]] = list(getattr(self.db, "alarm_events", []) or [])[:EVENTS_KEEP]

    # ------------------------------------------------------------------ avvio e fermata

    async def async_start(self):
        if self._restart_pending:
            self._restart_pending = False
            if self.hass.state == CoreState.running:
                self._unsubs.append(async_call_later(self.hass, RESTART_GRACE_SECONDS, self._restart_later))
            else:
                @callback
                def _started(_event):
                    self._unsubs.append(async_call_later(self.hass, RESTART_GRACE_SECONDS, self._restart_later))
                self._unsubs.append(self.hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STARTED, _started))
        self._listen()
        await self._listen_mqtt()
        self._unsubs.append(async_track_time_interval(self.hass, self._patrol_tick, PATROL_EVERY))
        self._unsubs.append(self.hass.bus.async_listen("mobile_app_notification_action", self._on_notify_action))
        self._unsubs.append(self.hass.bus.async_listen(er.EVENT_ENTITY_REGISTRY_UPDATED, self._on_registry))
        from homeassistant.config_entries import SIGNAL_CONFIG_ENTRY_CHANGED
        from homeassistant.helpers.dispatcher import async_dispatcher_connect

        self._unsubs.append(async_dispatcher_connect(self.hass, SIGNAL_CONFIG_ENTRY_CHANGED, self._on_entry_changed))
        self.hass.async_create_task(self.refresh_phones(first=True))
        settings = self.config.settings
        if settings.persons:
            self._unsubs.append(async_track_state_change_event(self.hass, settings.persons, self._on_person))
        if settings.auto_arm_time:
            hour, minute = (int(x) for x in settings.auto_arm_time.split(":"))
            self._unsubs.append(async_track_time_change(self.hass, self._auto_arm, hour=hour, minute=minute, second=0))
        self._schedule()

    def _listen(self):
        entities = [s.entity_id for s in self.config.sensors] + [c.person_entity for c in self.config.cameras]
        if entities:
            self._unsubs.append(async_track_state_change_event(self.hass, entities, self._on_state))

    def _mqtt_topic(self, entity_id: str) -> Optional[str]:
        """Topic Zigbee2MQTT del dispositivo di un sensore (None se non è un dispositivo MQTT)."""
        from homeassistant.helpers import device_registry as dr

        entry = er.async_get(self.hass).async_get(entity_id)
        if not entry or entry.platform != "mqtt" or not entry.device_id:
            return None
        device = dr.async_get(self.hass).async_get(entry.device_id)
        if not device or not device.name:
            return None
        keypad = ""
        for config_entry in self.hass.config_entries.async_entries("rfid_access_control"):
            if (config_entry.options.get("device_id") or config_entry.data.get("device_id")) == self.rt["device_id"]:
                keypad = config_entry.options.get(CONF_MQTT_TOPIC) or config_entry.data.get(CONF_MQTT_TOPIC, "")
        base = keypad.rsplit("/", 1)[0] if "/" in keypad else "zigbee2mqtt"
        return f"{base}/{device.name}"

    async def _listen_mqtt(self):
        """Ascolta i messaggi dei sensori Zigbee: sono il vero segno di vita.

        Home Assistant non aggiorna un'entità MQTT se il valore è uguale a prima: un sensore
        che ripete "batteria 100%" sembrerebbe muto, anche se parla ogni ora.
        """
        wanted = {t for t in (self._mqtt_topic(s.entity_id) for s in self.config.sensors) if t}
        for topic in set(self._heard_unsubs) - wanted:
            self._heard_unsubs.pop(topic)()
        for topic in wanted - set(self._heard_unsubs):
            try:
                from homeassistant.components import mqtt

                self._heard_unsubs[topic] = await mqtt.async_subscribe(self.hass, topic, self._on_heard, qos=0)
            except Exception as error:  # senza MQTT la ronda usa gli orari delle entità
                _LOGGER.debug("Ascolto di %s non riuscito: %s", topic, error)

    @callback
    def _on_heard(self, msg):
        try:
            payload = json.loads(msg.payload)
        except (TypeError, ValueError):
            return
        if not isinstance(payload, dict):
            return
        stamp = logic.parse_last_seen(payload.get("last_seen"))
        if stamp is None:
            if msg.retain:  # messaggio vecchio conservato dal broker: non dice quando è arrivato
                return
            stamp = time.time()
        self._heard[msg.topic] = max(min(stamp, time.time()), self._heard.get(msg.topic, 0))

    async def async_stop(self):
        for unsub in (*self._unsubs, *self._heard_unsubs.values()):
            unsub()
        self._unsubs = []
        self._heard_unsubs = {}
        for timer in (self._timer, self._siren_timer, self._beep_timer, *self._zone_timers,
                      *self._missing_timers.values()):
            if timer:
                timer()
        self._timer = self._siren_timer = self._beep_timer = None
        self._zone_timers = []
        self._missing_timers = {}

    @callback
    def _restart_later(self, _now=None):
        self.hass.async_create_task(self.after_restart())

    async def after_restart(self):
        """Home Assistant è ripartito con l'allarme inserito: si controlla cosa è cambiato."""
        now = time.time()
        engine = self.engine
        mode = self._mode_label(engine.mode)
        if engine.restored_alarm:
            engine.restored_alarm = False
            recent = now - (engine.triggered_at or 0) < RESOUND_WINDOW_SECONDS
            await self._save_state()
            self._write()
            if recent and not engine.silenced:
                await self._sirens_on()
            await self._notify(
                self._t("restart.alarm_title"),
                self._t("restart.alarm", sensor=self._name(engine.triggered_by))
                + self._t("restart.siren_again" if recent and not engine.silenced else "restart.check_cameras"),
                critical=True, tag="rfid_alarm_triggered",
                camera=self._camera_for_zone((self.config.sensor(engine.triggered_by) or logic.AlarmSensor("")).zone),
            )
        decisions = engine.restart_check(self._states(), now) if engine.state != logic.DISARMED else []
        self.patrol_problems = self._run_patrol()
        self._reported = {(p["entity_id"], p["problem"]) for p in self.patrol_problems}
        await self._save_state()
        self._schedule()
        self._write()
        if decisions:
            for decision in decisions:
                await self._after_decision(decision)
            return
        if engine.state in (logic.ARMED_AWAY, logic.ARMED_NIGHT):
            text = self._t("restart.armed", mode=mode)
            bad = [p for p in self.patrol_problems if self._sensor_in(p["entity_id"], engine.active_zones)]
            if bad:
                text += self._t("restart.still_missing", names=", ".join(self._name(p["entity_id"]) for p in bad))
            await self._notify(self._t("restart.armed_title"), text, tag="rfid_alarm_state")

    async def async_reload_config(self):
        """La configurazione è cambiata (servizi): si salvano i dati e si riascoltano i sensori."""
        self.db.alarm = self.config.to_dict()
        await self._save()
        for unsub in self._unsubs:
            unsub()
        self._unsubs = []
        await self.async_start()
        self._write()

    # ------------------------------------------------------------------ comandi

    def arm_preview(self, mode: str, zones: Optional[List[str]] = None) -> List[Dict[str, Any]]:
        """Sensori aperti o che non rispondono per l'inserimento che si sta per fare (card, web app)."""
        engine = self.engine
        if engine.state == logic.DISARMED:
            target = zones if zones is not None else self.config.zones_for_mode(mode)
            use_mode = mode
        else:
            target = [z for z in (zones or []) if z not in engine.active_zones]
            use_mode = engine.mode or mode
        problems = logic.arm_problems(self.config, self._states(), target, use_mode, skip=engine.bypassed)
        return [{**p, "name": self._name(p["entity_id"]), "zone": (self.config.sensor(p["entity_id"]) or logic.AlarmSensor("")).zone}
                for p in problems]

    async def arm(self, mode: str, by: str, zones: Optional[List[str]] = None,
                  seconds: Optional[int] = None, notify: Optional[List[str]] = None,
                  bypass: Optional[List[str]] = None, force: bool = False) -> Dict[str, Any]:
        """Inserisce (tutto o alcune zone). Restituisce sensori aperti e problemi della ronda.

        seconds: ritardo scelto (0 = subito, massimo 5 minuti; None = tempo di uscita delle impostazioni).
        notify: telefoni di chi inserisce, avvisati quando l'inserimento è avvenuto.
        """
        now = time.time()
        was_disarmed = self.engine.state == logic.DISARMED
        before = set(self.engine.active_zones)
        wait = self.engine.exit_seconds(True, seconds)
        if mode not in logic.MODES:
            raise AlarmError("alarm_mode_invalid")
        bypass = [e for e in (bypass or []) if self.config.sensor(e)]
        left = [p for p in self.arm_preview(mode, zones) if p["entity_id"] not in bypass]
        if left and self.config.settings.arm_check == logic.ARM_CHECK_BLOCK and not force:
            # Come una centrale vera: con porte aperte o sensori guasti non si inserisce
            # (si possono escludere solo per questo inserimento)
            raise AlarmError("alarm_arm_blocked", sensors=", ".join(p["name"] for p in left))
        try:
            active = self.engine.arm(mode, now, zones=zones, by=by, seconds=seconds, notify=notify, bypass=bypass)
        except ValueError as error:
            raise AlarmError(str(error)) from error
        states = self._states()
        for entity_id, value in states.items():
            self.engine.remember(entity_id, value)
        self.last_open = logic.open_sensors(self.config, states, active, mode, skip=self.engine.bypassed)
        self.patrol_problems = self._run_patrol()
        await self._save_state()
        self._schedule()
        self._write()
        self._fire_state(by)
        what = self._mode_label(mode) if was_disarmed else self._zones_label(zones or [])
        if wait:
            lines = [self._t("arm.started", by=by, what=what, time=self.duration_label(wait))]
        else:
            lines = [self._t("arm.done_by", by=by, what=what)]
        if self.last_open:
            lines.append(self._t("arm.open_change", names=", ".join(self._name(e) for e in self.last_open)))
        bad = [p for p in self.patrol_problems if self._sensor_in(p["entity_id"], active)
               and p["entity_id"] not in self.engine.bypassed and p["problem"] != "battery"]
        if bad:
            lines.append(self._t("arm.not_answering", names=", ".join(self._name(p["entity_id"]) for p in bad)))
        if bypass:
            lines.append(self._t("arm.bypassed", names=", ".join(self._name(e) for e in bypass)))
            self.log_event(self._t("log.bypassed"), f"{by}: " + ", ".join(self._name(e) for e in bypass), "warn")
        await self._notify(self._t("arm.title_started" if wait else "arm.title_done"), " ".join(lines), tag="rfid_alarm_state")
        added = [z for z in active if z not in before]
        if wait and not was_disarmed and added:
            # Zona aggiunta ad allarme già inserito: avviso quando finisce il suo tempo di uscita
            self._zone_timers.append(async_call_later(
                self.hass, wait + 0.5,
                callback(lambda _now, z=added, b=by, n=list(notify or []): self.hass.async_create_task(self._zones_armed(z, b, n)))))
        return {"open_sensors": self.last_open, "problems": bad, "active_zones": active, "delay": wait,
                "bypassed": list(self.engine.bypassed)}

    @staticmethod
    def duration_label(seconds: int) -> str:
        seconds = int(seconds)
        if seconds < 60:
            return f"{seconds} s"
        minutes, rest = divmod(seconds, 60)
        return f"{minutes}:{rest:02d} min"

    # ------------------------------------------------------------------ telefoni e orologi

    async def refresh_phones(self, first: bool = False) -> List[Dict[str, Any]]:
        """Telefoni e orologi con l'app Home Assistant: chi è, se riceve le notifiche, se è nuovo.

        Un dispositivo nuovo (mai visto) viene proposto con una notifica e il pulsante "Aggiungi".
        Alla prima partenza quelli che ci sono già vengono solo elencati, senza notifiche.
        """
        from homeassistant.util import slugify

        found = []
        for entry in self.hass.config_entries.async_entries("mobile_app"):
            name = entry.data.get("device_name") or entry.title
            if not name:
                continue
            service = "mobile_app_" + slugify(name)
            has = self.hass.services.has_service("notify", service)
            owner = ""
            if entry.data.get("user_id"):
                user = await self.hass.auth.async_get_user(entry.data["user_id"])
                owner = user.name if user else ""
            watch = logic.is_watch(name, entry.data.get("model", ""), entry.data.get("os_name", ""))
            if has and any(p["service"] == f"notify.{service}" for p in found):
                # Stesso telefono registrato più volte (app reinstallata): una riga sola
                continue
            if not has and any(p["name"] == name and not p["service"] for p in found):
                continue
            found.append({
                "id": entry.entry_id, "name": name, "owner": owner, "watch": watch,
                "service": f"notify.{service}" if has else "",
                # Apple Watch senza canale suo: riceve quello che arriva all'iPhone
                "follows_phone": watch and not has,
                "in_alarm": has and f"notify.{service}" in self.config.settings.notify,
            })
        self.phones_cache = found
        known = set(self.config.known_phones)
        new = [p for p in found if p["id"] not in known and p["service"]]
        changed = False
        if first and not known:
            self.config.known_phones = [p["id"] for p in found]
            changed = True
        else:
            for phone in new:
                self.config.known_phones.append(phone["id"])
                changed = True
                if phone["in_alarm"]:
                    continue
                kind = self._t("phone.kind_watch" if phone["watch"] else "phone.kind_phone")
                # La proposta va ai telefoni dell'allarme e anche al dispositivo nuovo stesso:
                # così arriva sempre, anche quando nessun telefono riceve ancora l'allarme.
                targets = list(dict.fromkeys([*self.config.settings.notify, phone["service"]]))
                await self._notify(
                    self._t("phone.new_title", kind=kind),
                    self._t("phone.new_text", name=phone["name"],
                            owner=self._t("phone.of", owner=phone["owner"]) if phone["owner"] else ""),
                    tag=f"rfid_alarm_phone_{phone['id']}", targets=targets,
                    actions=[{"action": f"{NOTIFY_ACTION_ADD_PHONE}_{self.rt['entry_id']}_{phone['id']}",
                              "title": self._t("phone.add"), "authenticationRequired": True}])
        if changed:
            await self._save()
        self._write()
        return found

    @callback
    def _on_entry_changed(self, change, entry):
        if getattr(entry, "domain", "") != "mobile_app":
            return
        self._zone_timers.append(async_call_later(
            self.hass, PHONE_CHECK_DELAY, callback(lambda _now: self.hass.async_create_task(self.refresh_phones()))))

    async def set_phone(self, service: str, on: bool, by: str = "") -> List[str]:
        """Accende o spegne le notifiche dell'allarme per un telefono o un orologio."""
        if not service.startswith("notify."):
            service = f"notify.{service}"
        if not self.hass.services.has_service("notify", service.split(".", 1)[1]):
            raise AlarmError("alarm_phone_unknown", phone=service)
        targets = [t for t in self.config.settings.notify if t != service]
        if on:
            targets.append(service)
        self.config.settings.notify = targets
        self.log_event(self._t("log.notify"), f"{service.split('.', 1)[1]}: {self._t('phone.added' if on else 'phone.removed')}" + (f" ({by})" if by else ""), "info")
        await self._save()
        await self.refresh_phones()
        return targets

    async def test_phone(self, service: str):
        """Notifica di prova a un telefono o orologio (anche se non è tra quelli dell'allarme)."""
        if not service.startswith("notify."):
            service = f"notify.{service}"
        if not self.hass.services.has_service("notify", service.split(".", 1)[1]):
            raise AlarmError("alarm_phone_unknown", phone=service)
        await self.hass.services.async_call("notify", service.split(".", 1)[1], {
            "title": self._t("phone.test_title"),
            "message": self._t("phone.test_text"),
            "data": {"tag": "rfid_alarm_test_phone"},
        }, blocking=True)

    def phones_for_ha_user(self, user_id: Optional[str]) -> List[str]:
        """Telefoni (app Companion) dell'utente di Home Assistant che ha inserito."""
        if not user_id:
            return []
        from homeassistant.util import slugify

        phones = []
        for entry in self.hass.config_entries.async_entries("mobile_app"):
            if entry.data.get("user_id") == user_id and entry.data.get("device_name"):
                service = "mobile_app_" + slugify(entry.data["device_name"])
                if self.hass.services.has_service("notify", service):
                    phones.append(f"notify.{service}")
        return phones

    async def _zones_armed(self, zones: List[str], by: str, notify: List[str]):
        still = [z for z in zones if z in self.engine.active_zones and self.engine.state != logic.DISARMED]
        if not still:
            return
        await self._notify(self._t("arm.zone_title"), self._t("arm.zone_done", zones=self._zones_label(still), by=by),
                           tag="rfid_alarm_state", targets=notify)

    async def _armed_done(self):
        """Fine del tempo di uscita: si avvisa chi ha inserito (o tutti se non si sa chi è)."""
        engine = self.engine
        targets, engine.arming_notify = list(engine.arming_notify), []
        by = engine.changed_by.split(" (")[0] if engine.changed_by else ""
        text = self._t("arm.done", mode=self._mode_label(engine.mode)) + (self._t("arm.done_suffix_by", by=by) if by else ".")
        opened = logic.open_sensors(self.config, self._states(), engine.active_zones, engine.mode)
        if opened:
            text += self._t("arm.open", names=", ".join(self._name(e) for e in opened))
        await self._notify(self._t("arm.title_done"), text, tag="rfid_alarm_state", targets=targets)

    async def disarm(self, by: str, zones: Optional[List[str]] = None) -> bool:
        was_triggered = self.engine.state == logic.TRIGGERED
        all_off = self.engine.disarm(time.time(), zones=zones, by=by)
        await self._save_state()
        self._schedule()
        if all_off or self.engine.state != logic.TRIGGERED:
            await self._sirens_off()
        if all_off:
            await self._lights_back_off()
        self._write()
        self._fire_state(by)
        text = self._t("disarm.all", by=by) if all_off else self._t("disarm.zones", by=by, zones=self._zones_label(zones or []))
        if was_triggered:
            text += self._t("disarm.was_triggered")
        await self._notify(self._t("disarm.title_all" if all_off else "disarm.title_zone"), text, tag="rfid_alarm_state")
        return all_off

    async def code_command(self, code: str, action: str, mode: str = logic.MODE_AWAY, source: str = "") -> Dict[str, Any]:
        """Un PIN (tastierino virtuale, web app o pannello HA) chiede di inserire o disinserire."""
        user = self.check_code(code, action)
        return await self.user_command(user, action, mode, source, duress=self.last_duress)

    def check_code(self, code: str, action: str) -> AccessUser:
        """Trova l'utente del PIN applicando il blocco dopo 5 errori, poi controlla i permessi."""
        now = time.time()
        code = str(code or "").strip()
        if self.lockout.locked(now):
            raise AlarmError("pin_locked_out", seconds_left=self.lockout.seconds_left(now))
        user = self.db.find_user_by_credentials(pin=code) if code else None
        self.last_duress = False
        if not user:
            user = self.find_duress_user(code)
            self.last_duress = user is not None
        if not user:
            self.lockout.record_failure(now)
            self.hass.bus.async_fire("rfid_access_denied", {
                "device_id": self.rt["device_id"], "reason": "alarm_wrong_code",
            })
            if self.lockout.locked(now):
                raise AlarmError("pin_locked_out", seconds_left=self.lockout.seconds_left(now))
            raise AlarmError("alarm_wrong_code")
        self.lockout.reset()
        reason = logic.alarm_block_reason(user, action)
        if reason:
            raise AlarmError(reason)
        return user

    def pick_zones(self, allowed: List[str], requested: Optional[List[str]]) -> List[str]:
        """Zone richieste, solo tra quelle permesse (nessuna richiesta = tutte le permesse)."""
        if not requested:
            return list(allowed)
        unknown = [z for z in requested if z not in self.config.zone_ids()]
        if unknown:
            raise AlarmError("alarm_zone_unknown", zone=unknown[0])
        refused = [z for z in requested if z not in allowed]
        if refused:
            raise AlarmError("alarm_zone_not_allowed", zone=self.zone_name(refused[0]))
        return [z for z in self.config.zone_ids() if z in requested]

    async def zones_command(self, action: str, mode: str, by: str, zones: List[str],
                            seconds: Optional[int] = None, notify: Optional[List[str]] = None,
                            bypass: Optional[List[str]] = None, force: bool = False) -> Dict[str, Any]:
        """Inserisce o disinserisce le zone date (tutte le zone = tutto l'allarme)."""
        full = set(zones) >= set(self.config.zone_ids())
        if action == logic.ACTION_DISARM:
            all_off = await self.disarm(by, None if full else zones)
            return {"state": self.engine.state, "all_disarmed": all_off}
        if self.engine.state == logic.DISARMED:
            result = await self.arm(mode, by, zones=None if full and mode == logic.MODE_AWAY else zones,
                                    seconds=seconds, notify=notify, bypass=bypass, force=force)
        else:
            result = await self.arm(self.engine.mode or mode, by, zones=zones, seconds=seconds, notify=notify,
                                    bypass=bypass, force=force)
        result["state"] = self.engine.state
        return result

    async def user_command(self, user: AccessUser, action: str, mode: str, source: str,
                           zones: Optional[List[str]] = None, record: bool = True,
                           seconds: Optional[int] = None, bypass: Optional[List[str]] = None,
                           duress: bool = False) -> Dict[str, Any]:
        """Esegue il comando di un utente già verificato, solo sulle sue zone (o su quelle scelte)."""
        notify = [t for t in user.alarm_notify if t]
        allowed = logic.user_zones(user, self.config.zone_ids())
        chosen = self.pick_zones(allowed, zones)
        by = user.user_name + (f" ({source})" if source else "")
        if record:
            user.record_access()
        if not zones and action == logic.ACTION_ARM and set(allowed) >= set(self.config.zone_ids()):
            # Utente con tutte le zone che non ne sceglie: la modalità decide (Notte = zone della notte)
            if self.engine.state == logic.DISARMED:
                result = await self.arm(mode, by, seconds=seconds, notify=notify, bypass=bypass)
            else:
                result = await self.arm(self.engine.mode or mode, by, seconds=seconds, notify=notify, bypass=bypass)
            result["state"] = self.engine.state
        else:
            result = await self.zones_command(action, mode, by, chosen, seconds=seconds, notify=notify, bypass=bypass)
        await self._save()
        if duress:
            await self.duress_alarm(user, source)
        return result

    # ------------------------------------------------------------------ anti-rapina

    def find_duress_user(self, code: str) -> Optional[AccessUser]:
        """Il codice è un PIN con l'ultima cifra +1? Allora è il codice anti-rapina di quell'utente."""
        if not self.config.settings.duress or not code or not code.isdigit():
            return None
        if self.db.find_user_by_credentials(pin=code):
            return None  # è il PIN vero di qualcuno: vince sempre il PIN vero
        return self.db.find_user_by_credentials(pin=logic.pin_from_duress(code))

    async def duress_alarm(self, user: AccessUser, source: str = ""):
        """Disinserito sotto minaccia: niente sirena, niente traccia nel registro visibile.

        Avviso critico a tutti i telefoni dell'allarme tranne quelli di chi è minacciato
        (potrebbe averlo in mano chi lo minaccia) ed evento per le automazioni.
        """
        _LOGGER.warning("Allarme: codice anti-rapina usato da %s (%s)", user.user_name, source or "pannello")
        self.hass.bus.async_fire(EVENT_ALARM_DURESS, {
            "device_id": self.rt["device_id"], "user_id": user.user_id, "user_name": user.user_name,
            "source": source,
        })
        own = set(user.alarm_notify)
        targets = [t for t in self.config.settings.notify if t not in own]
        if not targets:
            return
        await self._notify(
            self._t("duress.title"),
            self._t("duress.text", name=user.user_name, source=source or self._t("by.panel")),
            critical=True, tag="rfid_alarm_duress", targets=targets, log=False)

    # ------------------------------------------------------------------ eventi dei sensori

    @callback
    def _on_state(self, event: Event):
        entity_id = event.data.get("entity_id", "")
        old = event.data.get("old_state")
        new = event.data.get("new_state")
        if new is None:
            return
        old_value = old.state if old else "unknown"
        if self.config.camera(entity_id):
            if old_value in logic.OFF_STATES and new.state in logic.ON_STATES:
                self.hass.async_create_task(self._camera_person(entity_id))
            return
        if self.config.sensor(entity_id):
            was_missing = old_value in logic.MISSING_STATES
            is_missing = new.state in logic.MISSING_STATES
            if was_missing != is_missing:
                # La card deve vedere subito se un sensore non risponde o è tornato
                self._availability(entity_id, is_missing)
        decision = self.engine.sensor_event(entity_id, old_value, new.state, time.time())
        sensor = self.config.sensor(entity_id)
        if sensor and sensor.kind == logic.KIND_CONTACT and self.engine.remember(entity_id, new.state):
            if self.engine.state != logic.DISARMED and decision.action == "ignore":
                self.hass.async_create_task(self._save_state())
        if decision.action == "ignore":
            return
        self.hass.async_create_task(self._after_decision(decision))

    @callback
    def _availability(self, entity_id: str, missing: bool):
        """Un sensore smette di rispondere (o torna): card aggiornata subito, avviso dopo 2 minuti.

        Con l'allarme inserito l'avviso parte subito (sensor_event); qui si copre l'allarme
        spento, così un sensore addormentato non resta un segreto fino all'inserimento.
        """
        timer = self._missing_timers.pop(entity_id, None)
        if timer:
            timer()
        self._write()
        if not missing:
            if entity_id in self._missing_told:
                self._missing_told.discard(entity_id)
                self.hass.async_create_task(self._notify(
                    self._t("missing.back_title"), self._t("missing.back", name=self._name(entity_id)),
                    tag=f"rfid_alarm_missing_{entity_id}"))
            return

        @callback
        def _still(_now=None):
            self._missing_timers.pop(entity_id, None)
            state = self.hass.states.get(entity_id)
            if state is None or state.state not in logic.MISSING_STATES or entity_id in self._missing_told:
                return
            self._missing_told.add(entity_id)
            self._write()
            if self.engine.state != logic.DISARMED:
                return  # ad allarme inserito l'avviso è già partito
            self.hass.async_create_task(self._notify(
                self._t("missing.title"),
                self._t("missing.text", name=self._name(entity_id), minutes=MISSING_GRACE_SECONDS // 60),
                tag=f"rfid_alarm_missing_{entity_id}", time_sensitive=True))

        self._missing_timers[entity_id] = async_call_later(self.hass, MISSING_GRACE_SECONDS, _still)

    async def _after_decision(self, decision: logic.Decision):
        name = self._name(decision.sensor)
        if decision.action == "test":
            self.log_event(self._t("test.event"), f"{name}: {self._t('test.opened' if decision.reason == 'opened' else 'test.closed')} ✓", "info")
            await self._save()
            self._write()
            return
        if decision.action == "chime":
            await self._beep(1)
            return
        if decision.action == "warn" and decision.reason == "unconfirmed":
            await self._notify(self._t("confirm.title"),
                               self._t("confirm.text", name=name, time=self.duration_label(self.config.settings.confirm_window)),
                               camera=self._camera_for_zone(decision.zone), tag=f"rfid_alarm_confirm_{decision.sensor}",
                               time_sensitive=True)
            return
        if decision.action == "warn":
            self._missing_told.add(decision.sensor)
            await self._notify(self._t("gone.title"), self._t("gone.text", name=name),
                               tag=f"rfid_alarm_missing_{decision.sensor}")
            return
        await self._save_state()
        self._schedule()
        self._write()
        if decision.action == "pending":
            self._start_beeps()
            await self._notify(self._t("entry.title"),
                               self._t("entry.text", name=name, seconds=self.config.settings.entry_delay),
                               tag="rfid_alarm_pending", time_sensitive=True)
            return
        if decision.reason == "always":
            await self._alarm_triggered(self._t("always.reason", name=name), decision.sensor)
            return
        verb = self._t(f"reason.{decision.reason}") if decision.reason in ("opened", "closed", "motion") else decision.reason
        await self._alarm_triggered(f"{name}: {verb}", decision.sensor)

    # ------------------------------------------------------------------ bip d'ingresso e gong

    def _beep_targets(self) -> List[str]:
        return [e for e in self.config.settings.beep_sirens if e.startswith("siren.")]

    async def _beep(self, seconds: int = 1):
        """Un bip breve e piano sulle sirene scelte (solo quelle che supportano durata o volume)."""
        for entity_id in self._beep_targets():
            state = self.hass.states.get(entity_id)
            if not state:
                continue
            features = int(state.attributes.get("supported_features", 0) or 0)
            data: Dict[str, Any] = {"entity_id": entity_id}
            if features & SIREN_SUPPORT_DURATION:
                data["duration"] = seconds
            if features & 8:  # volume
                data["volume_level"] = BEEP_VOLUME
            await self._call("siren", "turn_on", data)

    def _start_beeps(self):
        if not self.config.settings.entry_beep or not self._beep_targets():
            return

        @callback
        def _again(_now=None):
            self._beep_timer = None
            if self.engine.state != logic.PENDING:
                return
            self.hass.async_create_task(self._beep(1))
            self._beep_timer = async_call_later(self.hass, BEEP_EVERY, _again)

        if self._beep_timer:
            self._beep_timer()
        _again()

    # ------------------------------------------------------------------ promemoria e inserimento a orario

    @callback
    def _on_person(self, event: Event):
        persons = self.config.settings.persons
        states = [self.hass.states.get(p) for p in persons]
        away = all(s is not None and s.state not in ("home", "unknown", "unavailable") for s in states)
        if not away:
            self._reminded = False
            return
        if self._reminded or self.engine.state != logic.DISARMED or not self.config.settings.remind_away:
            return
        self._reminded = True
        self.hass.async_create_task(self._notify(
            self._t("remind.title"), self._t("remind.text"),
            tag="rfid_alarm_remind", time_sensitive=True,
            actions=[{"action": f"{NOTIFY_ACTION_ARM}_{self.rt['entry_id']}", "title": self._t("remind.button"),
                      "authenticationRequired": True}]))

    async def _auto_arm(self, now=None):
        settings = self.config.settings
        today = (now or datetime.now()).weekday()
        if settings.auto_arm_days and today not in settings.auto_arm_days:
            return
        if self.engine.state != logic.DISARMED:
            return
        try:
            await self.arm(settings.auto_arm_mode, self._t("by.schedule"))
        except AlarmError as error:
            await self._notify(self._t("auto.failed"), self._error_text(error),
                               tag="rfid_alarm_state", time_sensitive=True)

    def _error_text(self, error: "AlarmError") -> str:
        if error.key == "alarm_arm_blocked":
            return self._t("err.blocked", names=str(error.placeholders.get("sensors", "")))
        return error.key

    # ------------------------------------------------------------------ prova sensori

    async def test_mode(self, start: bool, by: str = "") -> bool:
        if start:
            if not self.engine.start_test(time.time()):
                raise AlarmError("alarm_test_armed")
            self.log_event(self._t("test.started"), self._t("test.started_text", by=by), "info")
            self._zone_timers.append(async_call_later(
                self.hass, logic.TEST_SECONDS + 1, callback(lambda _now: self._write())))
        else:
            self.engine.stop_test()
            self.log_event(self._t("test.ended"), by, "info")
        await self._save()
        self._write()
        return self.engine.testing(time.time())

    async def _camera_person(self, person_entity: str):
        """Persona vista: foto subito, poi (se impostata) conferma IA, poi sirena."""
        camera = self.engine.camera_applies(person_entity, time.time())
        if not camera:
            return
        now = time.time()
        # Una telecamera non deve mandare dieci notifiche in un minuto
        if now - self._camera_busy.get(person_entity, 0) < 30:
            return
        self._camera_busy[person_entity] = now
        label = camera.name or self._name(person_entity)
        ai_entity = self.config.settings.ai_task_entity
        await self._notify(
            self._t("cam.person", name=label),
            self._t("cam.armed") + self._t("cam.ai_running" if ai_entity else "cam.siren_starting"),
            camera=camera.camera_entity, tag=f"rfid_alarm_cam_{person_entity}", time_sensitive=True,
        )
        if not ai_entity or not camera.camera_entity:
            await self._camera_trigger(camera, label, "")
            return
        verdict = await self._ask_ai(ai_entity, camera.camera_entity, camera.hint)
        self.last_ai = {"camera": camera.camera_entity, "time": datetime.now().isoformat(timespec="seconds"), **verdict}
        self._write()
        if verdict["result"] == "courier" and self.config.settings.courier_quiet:
            # Corriere o postino: tutti lo sanno subito con la foto, ma niente sirena
            await self._notify(self._t("cam.courier_title", name=label),
                               (verdict.get("description") or self._t("cam.courier")) + self._t("cam.no_siren"),
                               camera=camera.camera_entity, image=verdict.get("photo") or "",
                               tag=f"rfid_alarm_cam_{person_entity}")
            return
        if verdict["result"] == "courier":
            verdict["result"] = "person"
        if verdict["result"] == "no_person":
            await self._notify(self._t("cam.no_person_title", name=label),
                               (verdict.get("description") or self._t("cam.false")) + self._t("cam.no_siren"),
                               camera=camera.camera_entity, tag=f"rfid_alarm_cam_{person_entity}")
            return
        if verdict["result"] == "error":
            note = self._t("cam.ai_down")
        else:
            note = self._t("cam.ai_ok") + (verdict.get("description") or "")
        await self._camera_trigger(camera, label, note)

    async def _camera_trigger(self, camera: logic.AlarmCamera, label: str, note: str):
        if not self.engine.camera_applies(camera.person_entity):
            return  # disinserito nel frattempo
        if self.engine.state != logic.TRIGGERED:
            self.engine.trigger(camera.person_entity, time.time())
            await self._save_state()
            self._schedule()
            self._write()
        await self._alarm_triggered(f"{self._t('cam.person', name=label)}. {note}".strip(), camera.person_entity, camera.camera_entity)

    async def _ai_frames(self, camera_entity: str) -> List[Dict[str, str]]:
        """Fotogrammi per l'IA: N foto a circa un secondo di distanza, salvate in /media.

        Se non c'è una cartella media, o le foto non riescono, si usa la telecamera dal vivo (1 foto).
        """
        live = [{"media_content_id": f"media-source://camera/{camera_entity}", "media_content_type": "image/jpeg"}]
        frames = self.config.settings.ai_frames
        folder, url = self._media_base()
        if frames <= 1 or not folder:
            return live
        source = url.split("/")[2] if url.count("/") >= 3 else "local"
        try:
            await self.hass.async_add_executor_job(lambda: os.makedirs(folder, exist_ok=True))
        except OSError:
            return live
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        slug = camera_entity.split(".", 1)[-1]
        out = []
        for index in range(1, frames + 1):
            if index > 1:
                await asyncio.sleep(1)
            filename = f"ai_{stamp}_{slug}_{index}.jpg"
            try:
                await asyncio.wait_for(self.hass.services.async_call(
                    "camera", "snapshot", {"entity_id": camera_entity, "filename": os.path.join(folder, filename)},
                    blocking=True, context=Context()), timeout=5)
            except Exception as error:  # una foto che non riesce non ferma le altre
                _LOGGER.debug("Allarme: fotogramma %s per l'IA non riuscito (%s)", index, error)
                continue
            out.append({"media_content_id": f"media-source://media_source/{source}/{PHOTO_FOLDER}/{filename}",
                        "media_content_type": "image/jpeg", "_url": f"{url}/{filename}"})
        return out or live

    async def _ask_ai(self, ai_entity: str, camera_entity: str, hint: str = "") -> Dict[str, Any]:
        """Chiede all'IA se nei fotogrammi c'è una persona, e se è un corriere. Mai più di ai_timeout secondi."""
        frames = await self._ai_frames(camera_entity)
        photo = next((f["_url"] for f in frames if "_url" in f), "")
        attachments = [{k: v for k, v in f.items() if not k.startswith("_")} for f in frames]
        hint_text = AI_HINT.format(hint=hint.strip()) if hint.strip() else ""
        data = {
            "task_name": "Allarme: persona o animale",
            "entity_id": ai_entity,
            "instructions": AI_INSTRUCTIONS.format(frames=len(attachments), hint=hint_text),
            "structure": {
                "person": {"description": "true se c'è almeno una persona", "required": True, "selector": {"boolean": {}}},
                "courier": {"description": "true se la persona è un corriere o un postino", "selector": {"boolean": {}}},
                "description": {"description": f"Scena in meno di 120 caratteri, in lingua {self._t('ai.language')}",
                                "selector": {"text": {}}},
            },
            "attachments": attachments,
        }
        try:
            response = await asyncio.wait_for(
                self.hass.services.async_call("ai_task", "generate_data", data, blocking=True,
                                              return_response=True, context=Context()),
                timeout=self.config.settings.ai_timeout,
            )
            answer = (response or {}).get("data") or {}
            if not isinstance(answer, dict) or "person" not in answer:
                raise ValueError("risposta senza campo person")

            def yes(value):
                if isinstance(value, str):
                    return value.strip().lower() in ("true", "yes", "si", "sì", "1")
                return bool(value)

            person, courier = yes(answer["person"]), yes(answer.get("courier", False))
            result = ("courier" if courier else "person") if person else "no_person"
            return {"result": result, "description": str(answer.get("description", ""))[:200], "photo": photo,
                    "frames": len(attachments)}
        except Exception as error:  # timeout, servizio assente, budget finito...
            _LOGGER.warning("Allarme: conferma IA non riuscita (%s), si usa la telecamera",
                            error or f"nessuna risposta entro {self.config.settings.ai_timeout} s")
            return {"result": "error", "description": "", "photo": photo, "frames": len(attachments)}

    async def _alarm_triggered(self, reason: str, source: str, camera_entity: str = ""):
        """Sirene e luci prima di tutto, poi la notifica critica."""
        _LOGGER.warning("ALLARME SCATTATO: %s", reason)
        self.hass.bus.async_fire(EVENT_ALARM_TRIGGERED, {
            "device_id": self.rt["device_id"], "reason": reason, "source": source,
        })
        sensor = self.config.sensor(source)
        state = self.hass.states.get(source)
        fire = bool(sensor and sensor.kind == logic.KIND_ALWAYS and state is not None
                    and state.attributes.get("device_class") in FIRE_CLASSES)
        if self._beep_timer:
            self._beep_timer()
            self._beep_timer = None
        await self._sirens_on(fire)
        await self._covers_down(fire)
        if not camera_entity:
            camera_entity = self._camera_for_zone(sensor.zone if sensor else "")
        await self._notify(self._t("alarm.title"), reason, camera=camera_entity, critical=True, tag="rfid_alarm_triggered")
        # Poi le foto in serie di tutte le telecamere, senza far aspettare sirene e notifica
        if self.config.settings.photos:
            cameras = [c.camera_entity for c in self.config.cameras if c.camera_entity]
            first = [camera_entity] if camera_entity in cameras else []
            for entity_id in first + [c for c in cameras if c not in first]:
                self.hass.async_create_task(self._photo_series(entity_id, reason))

    def _media_base(self) -> tuple[str, str]:
        """Cartella su disco e percorso /media/<sorgente> per le foto."""
        dirs = getattr(self.hass.config, "media_dirs", {}) or {}
        source = "local" if "local" in dirs else next(iter(dirs), "")
        if not source:
            return "", ""
        return os.path.join(dirs[source], PHOTO_FOLDER), f"/media/{source}/{PHOTO_FOLDER}"

    async def _photo_series(self, camera_entity: str, reason: str):
        """Scatta più foto a distanza di qualche secondo e le manda una per una.

        Le foto si salvano in /media (non in /config/www, che è pubblica). Un errore
        di una foto non ferma le altre.
        """
        folder, url = self._media_base()
        if not folder:
            return
        settings = self.config.settings
        name = self._name(camera_entity)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        slug = camera_entity.split(".", 1)[-1]
        try:
            await self.hass.async_add_executor_job(lambda: os.makedirs(folder, exist_ok=True))
        except OSError as error:
            _LOGGER.error("Allarme: cartella foto non creata (%s)", error)
            return
        for index in range(1, settings.photos + 1):
            if index > 1:
                await asyncio.sleep(settings.photo_interval)
            if self.engine.state == logic.DISARMED:
                return  # disinserito nel frattempo: niente altre foto
            filename = f"{stamp}_{slug}_{index}.jpg"
            try:
                await asyncio.wait_for(self.hass.services.async_call(
                    "camera", "snapshot", {"entity_id": camera_entity, "filename": os.path.join(folder, filename)},
                    blocking=True, context=Context()), timeout=10)
            except Exception as error:
                _LOGGER.warning("Allarme: foto %s di %s non riuscita (%s)", index, camera_entity, error)
                continue
            await self._notify(
                self._t("photo.title", index=index, total=settings.photos, name=name), f"{datetime.now().strftime('%H:%M:%S')} · {reason}",
                image=f"{url}/{filename}", tag=f"rfid_alarm_photo_{slug}_{stamp}_{index}", group="rfid_alarm_photos")

    async def _cleanup_photos(self):
        """Le foto più vecchie di PHOTO_KEEP_DAYS giorni si cancellano."""
        folder, _url = self._media_base()
        if not folder:
            return
        limit = time.time() - PHOTO_KEEP_DAYS * 86400

        def clean():
            path = Path(folder)
            if not path.is_dir():
                return 0
            removed = 0
            for item in path.glob("*.jpg"):
                try:
                    if item.stat().st_mtime < limit:
                        item.unlink()
                        removed += 1
                except OSError:
                    pass
            return removed

        removed = await self.hass.async_add_executor_job(clean)
        if removed:
            _LOGGER.info("Allarme: cancellate %s foto vecchie", removed)

    # ------------------------------------------------------------------ tempi

    def _schedule(self):
        if self._timer:
            self._timer()
            self._timer = None
        due = self.engine.arming_until or self.engine.pending_until
        if self.engine.state in (logic.ARMING, logic.PENDING) and due:
            self._timer = async_call_later(self.hass, max(0.0, due - time.time()) + 0.05, self._tick)

    @callback
    def _tick(self, _now=None):
        self._timer = None
        change = self.engine.tick(time.time())
        if change:
            self.hass.async_create_task(self._after_tick(change))
        else:
            self._schedule()

    async def _after_tick(self, change: str):
        await self._save_state()
        self._write()
        self._fire_state("")
        if change == "armed":
            await self._armed_done()
        if change == "triggered":
            sensor = self.engine.triggered_by
            await self._alarm_triggered(f"{self._name(sensor)}: nessun disinserimento in tempo", sensor)

    # ------------------------------------------------------------------ sirene e luci

    def _siren_data(self, entity_id: str, fire: bool = False) -> Dict[str, Any]:
        """Dati per siren.turn_on: suono "ladro" e durata, se la sirena li supporta.

        Così una sirena che fa anche da allarme fumo (es. Develco) suona con il tono
        da intrusione e non con quello dell'incendio.
        """
        data: Dict[str, Any] = {"entity_id": entity_id}
        state = self.hass.states.get(entity_id)
        if not state:
            return data
        tones = state.attributes.get("available_tones") or []
        names = list(tones.keys()) if isinstance(tones, dict) else list(tones)
        lowered = {str(t).lower(): t for t in names}
        for wanted in (FIRE_TONES if fire else ()) + INTRUSION_TONES:
            if wanted in lowered:
                data["tone"] = lowered[wanted]
                break
        features = int(state.attributes.get("supported_features", 0) or 0)
        if features & SIREN_SUPPORT_DURATION:
            data["duration"] = self.config.settings.siren_seconds
        return data

    def _fire_alarm_active(self) -> List[str]:
        """Rilevatori di fumo, gas, monossido o calore che stanno segnalando adesso."""
        return [
            state.entity_id for state in self.hass.states.async_all("binary_sensor")
            if state.state == "on" and state.attributes.get("device_class") in FIRE_CLASSES
        ]

    async def _sirens_on(self, fire: bool = False):
        settings = self.config.settings
        for entity_id in settings.sirens:
            domain = entity_id.split(".")[0]
            if domain == "siren":
                await self._call(domain, "turn_on", self._siren_data(entity_id, fire))
            elif domain in ("switch", "light"):
                await self._call(domain, "turn_on", {"entity_id": entity_id})
        for entity_id in settings.lights:
            state = self.hass.states.get(entity_id)
            if state is not None and state.state == "off" and entity_id not in self._lights_by_alarm:
                self._lights_by_alarm.append(entity_id)
            await self._call(entity_id.split(".")[0], "turn_on", {"entity_id": entity_id})
        if self._siren_timer:
            self._siren_timer()
        self._siren_timer = async_call_later(
            self.hass, settings.siren_seconds, callback(lambda _now: self.hass.async_create_task(self._sirens_off())))

    async def _covers_down(self, fire: bool):
        """Abbassa le tapparelle scelte. Con fumo, gas o calore no: le finestre servono per uscire."""
        covers = self.config.settings.covers
        if not covers:
            return
        if fire or self._fire_alarm_active():
            _LOGGER.warning("Allarme: tapparelle lasciate come sono, allarme fumo/gas attivo")
            return
        await self._call("cover", "close_cover", {"entity_id": list(covers)})

    async def _lights_back_off(self):
        """Al disinserimento: spegne solo le luci che aveva acceso l'allarme."""
        lights, self._lights_by_alarm = self._lights_by_alarm, []
        if not lights or not self.config.settings.lights_off_on_disarm:
            return
        for entity_id in lights:
            await self._call(entity_id.split(".")[0], "turn_off", {"entity_id": entity_id})

    def log_event(self, title: str, text: str = "", kind: str = "info"):
        """Aggiunge una riga al registro (la più recente in cima)."""
        self.events.insert(0, {"time": round(time.time(), 1), "title": title, "text": text[:200], "kind": kind})
        del self.events[EVENTS_KEEP:]
        self.db.alarm_events = self.events
        self._write()

    async def _sirens_off(self):
        if self._siren_timer:
            self._siren_timer()
            self._siren_timer = None
        fire = self._fire_alarm_active()
        if fire:
            # Mai spegnere una sirena mentre un rilevatore di fumo/gas sta suonando:
            # la stessa sirena può servire all'allarme incendio.
            _LOGGER.warning("Allarme: sirene lasciate accese, allarme fumo/gas attivo (%s)", ", ".join(fire))
            return
        for entity_id in self.config.settings.sirens:
            domain = entity_id.split(".")[0]
            if domain in ("siren", "switch", "light"):
                await self._call(domain, "turn_off", {"entity_id": entity_id})

    async def silence(self, by: str):
        """Ferma la sirena e lascia l'allarme attivo: torna a sorvegliare come prima."""
        was = self.engine.state
        armed = self.engine.silence()
        if was != logic.TRIGGERED:
            self.engine.silenced = True
        await self._save_state()
        await self._sirens_off()
        self._schedule()
        self._write()
        self._fire_state(by)
        if armed:
            text = self._t("siren.stopped_armed", by=by, mode=self._mode_label(self.engine.mode))
        else:
            text = self._t("siren.stopped", by=by)
        await self._notify(self._t("siren.title"), text, tag="rfid_alarm_state")

    async def code_silence(self, code: str, source: str = ""):
        """Ferma la sirena con il PIN: serve il permesso di disinserire la zona che ha fatto scattare."""
        user = self.check_code(code, logic.ACTION_DISARM)
        allowed = logic.user_zones(user, self.config.zone_ids())
        zone = self.engine.cause_zone()
        if zone and zone not in allowed:
            raise AlarmError("alarm_zone_not_allowed", zone=self.zone_name(zone))
        user.record_access()
        duress = self.last_duress
        await self.silence(user.user_name + (f" ({source})" if source else ""))
        if duress:
            await self.duress_alarm(user, source)

    async def _call(self, domain: str, service: str, data: dict):
        try:
            await self.hass.services.async_call(domain, service, data, blocking=False, context=Context())
        except Exception as error:
            _LOGGER.error("Allarme: %s.%s non riuscito: %s", domain, service, error)

    # ------------------------------------------------------------------ notifiche

    async def _notify(self, title: str, message: str, camera: str = "", critical: bool = False,
                      tag: str = "", time_sensitive: bool = False, image: str = "", group: str = "",
                      targets: Optional[List[str]] = None, log: bool = True, actions: Optional[List[dict]] = None):
        if not group and log:  # le foto in serie non riempiono il registro
            self.log_event(title, message, "alarm" if critical else "warn" if time_sensitive else "info")
            await self._save()
        """Notifica a tutti i telefoni scelti. Con la telecamera allega la foto (app Companion)."""
        data: Dict[str, Any] = {}
        if tag:
            data["tag"] = tag
        if camera:
            data["image"] = f"/api/camera_proxy/{camera}"
            data["entity_id"] = camera
        if image:
            data["image"] = image
        if group:
            data["group"] = group
            data["push"] = {"thread-id": group}
        if critical or time_sensitive:
            data["actions"] = [
                {"action": f"{NOTIFY_ACTION_DISARM}_{self.rt['entry_id']}", "title": "Disinserisci",
                 "authenticationRequired": True, "destructive": True},
                {"action": f"{NOTIFY_ACTION_SIREN_OFF}_{self.rt['entry_id']}", "title": "Ferma sirena",
                 "authenticationRequired": True},
            ]
        if actions:
            data["actions"] = actions
        if critical:
            data["push"] = {"interruption-level": "critical", "sound": {"name": "default", "critical": 1, "volume": 1.0}}
            data["ttl"] = 0
            data["priority"] = "high"
            data["channel"] = "alarm_stream"
        elif time_sensitive:
            data["push"] = {"interruption-level": "time-sensitive"}
            data["ttl"] = 0
            data["priority"] = "high"
        for target in (targets or self.config.settings.notify):
            service = target.split(".", 1)[1] if target.startswith("notify.") else target
            try:
                await self.hass.services.async_call(
                    "notify", service, {"title": title, "message": message, "data": data},
                    blocking=False, context=Context())
            except Exception as error:
                _LOGGER.error("Allarme: notifica a %s non riuscita: %s", target, error)

    async def _on_notify_action(self, event: Event):
        action = str(event.data.get("action", ""))
        entry_id = self.rt["entry_id"]
        if action == f"{NOTIFY_ACTION_DISARM}_{entry_id}":
            await self.disarm(self._t("by.phone"))
        elif action == f"{NOTIFY_ACTION_SIREN_OFF}_{entry_id}":
            await self.silence(self._t("by.phone"))
        elif action.startswith(f"{NOTIFY_ACTION_ADD_PHONE}_{entry_id}_"):
            phone_id = action[len(f"{NOTIFY_ACTION_ADD_PHONE}_{entry_id}_"):]
            phone = next((p for p in self.phones_cache if p["id"] == phone_id and p["service"]), None)
            if phone:
                await self.set_phone(phone["service"], True, self._t("by.phone"))
                await self.test_phone(phone["service"])
        elif action == f"{NOTIFY_ACTION_ARM}_{entry_id}":
            if self.engine.state == logic.DISARMED:
                try:
                    await self.arm(logic.MODE_AWAY, self._t("by.phone"), seconds=0)
                except AlarmError as error:
                    await self._notify(self._t("arm.failed"), self._error_text(error), tag="rfid_alarm_state")

    # ------------------------------------------------------------------ ronda

    def _run_patrol(self) -> List[Dict[str, Any]]:
        problems = logic.patrol(self.config, self._seen(), self._states(), time.time(), self._batteries())
        return [p for p in problems if not (p["problem"] == "missing" and p["entity_id"] in self.engine.bypassed)]

    def _batteries(self) -> Dict[str, float]:
        """Livello della batteria di ogni sensore (entità batteria dello stesso dispositivo)."""
        registry = er.async_get(self.hass)
        levels: Dict[str, float] = {}
        for sensor in self.config.sensors:
            entry = registry.async_get(sensor.entity_id)
            candidates = []
            if entry and entry.device_id:
                candidates = [e.entity_id for e in er.async_entries_for_device(registry, entry.device_id)
                              if e.entity_id.startswith("sensor.")]
            for entity_id in candidates:
                state = self.hass.states.get(entity_id)
                if state is None or state.attributes.get("device_class") != "battery":
                    continue
                try:
                    levels[sensor.entity_id] = float(state.state)
                except (TypeError, ValueError):
                    continue
                break
        return levels

    async def _patrol_tick(self, _now=None):
        if _now is not None:
            try:
                await self._cleanup_photos()
            except Exception as error:  # la ronda non deve fermarsi per la pulizia
                _LOGGER.debug("Pulizia foto non riuscita: %s", error)
        await self._listen_mqtt()  # sensori rinominati o arrivati dopo l'avvio
        self.patrol_problems = self._run_patrol()
        current = {(p["entity_id"], p["problem"]) for p in self.patrol_problems}
        new = [p for p in self.patrol_problems if (p["entity_id"], p["problem"]) not in self._reported]
        self._reported = current
        self._write()
        if new:
            text = "; ".join(
                f"{self._name(p['entity_id'])}: " + (self._t("patrol.missing") if p["problem"] == "missing"
                                                     else self._t("patrol.battery", level=p.get("battery"))
                                                     if p["problem"] == "battery"
                                                     else self._t("patrol.silent", hours=p["hours"]))
                for p in new)
            await self._notify(self._t("patrol.title"), text, tag="rfid_alarm_patrol")

    def _seen(self) -> Dict[str, Optional[float]]:
        """Ultimo segno di vita di ogni sensore: il più recente tra le entità del suo dispositivo.

        Un sensore porta può non cambiare per giorni: per quelli Zigbee conta l'ultimo messaggio
        arrivato da Zigbee2MQTT, anche se ripete gli stessi valori.
        """
        registry = er.async_get(self.hass)
        seen: Dict[str, Optional[float]] = {}
        for sensor in self.config.sensors:
            entities = [sensor.entity_id]
            entry = registry.async_get(sensor.entity_id)
            if entry and entry.device_id:
                entities = [e.entity_id for e in er.async_entries_for_device(registry, entry.device_id)]
            latest = None
            for entity_id in entities:
                state = self.hass.states.get(entity_id)
                if state is None or state.state in logic.MISSING_STATES:
                    continue
                stamp = getattr(state, "last_reported", None) or state.last_updated
                value = stamp.timestamp()
                if entity_id.endswith("_last_seen"):
                    try:
                        value = datetime.fromisoformat(state.state).timestamp()
                    except ValueError:
                        pass
                latest = value if latest is None else max(latest, value)
            heard = self._heard.get(self._mqtt_topic(sensor.entity_id) or "")
            if heard is not None:
                latest = heard if latest is None else max(latest, heard)
            seen[sensor.entity_id] = latest
        return seen

    # ------------------------------------------------------------------ sensori nuovi

    @callback
    def _on_registry(self, event: Event):
        if event.data.get("action") != "create":
            return
        entity_id = event.data.get("entity_id", "")
        if not entity_id.startswith("binary_sensor."):
            return
        # La classe arriva con il primo stato: si guarda tra qualche secondo.
        async_call_later(self.hass, 5, callback(lambda _now: self.hass.async_create_task(self._check_new(entity_id))))

    async def _check_new(self, entity_id: str):
        cams = [c for c in self.discover_cameras() if c["person_entity"] == entity_id]
        if cams:
            cam = cams[0]
            self.hass.bus.async_fire(EVENT_ALARM_NEW_SENSOR, {"device_id": self.rt["device_id"], "camera": True, **cam})
            await self._notify(self._t("new.camera_title"), self._t("new.camera", name=cam["name"]), tag="rfid_alarm_new")
            return
        found = [s for s in self.discover() if s["entity_id"] == entity_id]
        if not found:
            return
        item = found[0]
        self.hass.bus.async_fire(EVENT_ALARM_NEW_SENSOR, {"device_id": self.rt["device_id"], **item})
        await self._notify(self._t("new.sensor_title"),
                           self._t("new.sensor", name=item["name"], kind=self._t("kind.contact" if item["kind"] == "contact" else "kind.motion")),
                           tag="rfid_alarm_new")

    def discover_cameras(self) -> List[Dict[str, Any]]:
        """Telecamere con rilevamento persona (es. Reolink) non ancora nell'allarme.

        Per ogni sensore "persona" si cerca la telecamera dello stesso dispositivo per le foto
        (flusso fluido, lente 0, non le "istantanee"). I doppioni visti tramite NVR si saltano
        quando c'è la stessa telecamera collegata direttamente.
        """
        registry = er.async_get(self.hass)
        from homeassistant.helpers import device_registry as dr

        devices = dr.async_get(self.hass)
        used = {c.person_entity for c in self.config.cameras}
        used_devices = set()
        used_names = set()
        for cam in self.config.cameras:
            entry = registry.async_get(cam.person_entity)
            if entry and entry.device_id:
                used_devices.add(entry.device_id)
                device = devices.async_get(entry.device_id)
                if device:
                    used_names.add(device.name_by_user or device.name)
        candidates = []
        for entry in list(registry.entities.values()):
            if entry.domain != "binary_sensor" or entry.disabled_by or not entry.device_id:
                continue
            key = (entry.translation_key or "").lower()
            name = (entry.original_name or "").lower()
            if key != "person" and name not in ("persona", "person") and not entry.entity_id.endswith(("_persona", "_person")):
                continue
            if entry.entity_id in used or entry.device_id in used_devices:
                continue
            device = devices.async_get(entry.device_id)
            cams = [e for e in registry.entities.values()
                    if e.device_id == entry.device_id and e.domain == "camera" and not e.disabled_by]
            if not cams:
                continue

            def rank(cam):
                text = f"{cam.entity_id} {cam.translation_key or ''}".lower()
                if "istantane" in text or "snapshot" in text:
                    return 9
                score = 0 if any(w in text for w in ("scorrevole", "fluent", "sub")) else 2
                return score + (1 if text.split()[0].endswith("_1") else 0)

            cams.sort(key=lambda c: (rank(c), c.entity_id))
            label = (device.name_by_user or device.name) if device else ""
            candidates.append({
                "person_entity": entry.entity_id,
                "camera_entity": cams[0].entity_id,
                "name": label or self._name(entry.entity_id),
                "device": label,
                "via": bool(device and device.via_device_id),
            })
        direct = {c["device"] for c in candidates if not c["via"]} | used_names
        found = [c for c in candidates if not (c["via"] and c["device"] in direct)]
        return sorted(({k: v for k, v in c.items() if k != "via"} for c in found), key=lambda c: c["name"])

    def discover(self) -> List[Dict[str, Any]]:
        """binary_sensor porta/finestra/movimento non ancora nell'allarme.

        Si saltano i sensori delle telecamere (movimento, persona, animale... di Reolink e simili:
        le telecamere si aggiungono a parte) e quelli dei browser (browser_mod).
        """
        used = {s.entity_id for s in self.config.sensors} | {c.person_entity for c in self.config.cameras}
        registry = er.async_get(self.hass)
        camera_devices = {
            entry.device_id for entry in registry.entities.values()
            if entry.domain == "camera" and entry.device_id
        }
        found = []
        for state in self.hass.states.async_all("binary_sensor"):
            if state.entity_id in used:
                continue
            entry = registry.async_get(state.entity_id)
            if entry and (entry.platform in SKIP_PLATFORMS or (entry.device_id and entry.device_id in camera_devices)):
                continue
            kind = logic.suggest_kind(str(state.attributes.get("device_class", "")))
            if not kind:
                continue
            found.append({
                "entity_id": state.entity_id,
                "name": state.attributes.get("friendly_name", state.entity_id),
                "kind": kind,
                "device_class": state.attributes.get("device_class"),
                "state": state.state,
            })
        return sorted(found, key=lambda item: item["name"])

    # ------------------------------------------------------------------ utilità

    def _states(self) -> Dict[str, str]:
        out = {}
        for sensor in self.config.sensors:
            state = self.hass.states.get(sensor.entity_id)
            out[sensor.entity_id] = state.state if state else "unavailable"
        return out

    def _name(self, entity_id: str) -> str:
        sensor = self.config.sensor(entity_id)
        if sensor and sensor.name:
            return sensor.name
        camera = self.config.camera(entity_id) or next(
            (c for c in self.config.cameras if c.camera_entity == entity_id), None)
        if camera and camera.name:
            return camera.name
        state = self.hass.states.get(entity_id)
        if state:
            return state.attributes.get("friendly_name", entity_id)
        return entity_id

    def _sensor_in(self, entity_id: str, zones: List[str]) -> bool:
        sensor = self.config.sensor(entity_id)
        return bool(sensor and sensor.zone in zones)

    def _camera_for_zone(self, zone: str) -> str:
        for camera in self.config.cameras:
            if camera.zone == zone and camera.camera_entity:
                return camera.camera_entity
        return next((c.camera_entity for c in self.config.cameras if c.camera_entity), "")

    def zone_name(self, zone_id: str) -> str:
        return next((z["name"] for z in self.config.settings.zones if z["id"] == zone_id), zone_id)

    def _zones_label(self, zones: List[str]) -> str:
        return ", ".join(self.zone_name(z) for z in zones) or self._t("all_zones")

    def _t(self, key: str, **values) -> str:
        return _tr(self.hass, key, **values)

    def _mode_label(self, mode: str) -> str:
        return self._t(f"mode.{mode}") if mode in (logic.MODE_AWAY, logic.MODE_NIGHT) else mode

    def _fire_state(self, by: str):
        self.hass.bus.async_fire(EVENT_ALARM_STATE, {
            "device_id": self.rt["device_id"], "state": self.engine.state,
            "active_zones": list(self.engine.active_zones), "changed_by": by or self.engine.changed_by,
        })

    def _write(self):
        if self.entity is not None and self.entity.hass is not None:
            self.entity.async_write_ha_state()
        for listener in list(self.listeners):
            try:
                listener()
            except Exception:  # pylint: disable=broad-except
                _LOGGER.exception("Aggiornamento dei pulsanti dell'allarme non riuscito")

    def alarm_user_for_ha_user(self, user_id: Optional[str], name: str = ""):
        """L'utente dell'allarme collegato a un utente di Home Assistant.

        Collegato vuol dire: uno dei telefoni di quell'utente di Home Assistant riceve le notifiche
        dell'utente dell'allarme, oppure i due hanno lo stesso nome. Se sono più d'uno, nessuno.
        """
        phones = set(self.phones_for_ha_user(user_id)) if user_id else set()
        users = [u for u in self.db.users.values() if u.alarm_arm or u.alarm_disarm]
        by_phone = [u for u in users if phones and phones & set(u.alarm_notify)]
        if len(by_phone) == 1:
            return by_phone[0]
        wanted = (name or "").strip().casefold()
        by_name = [u for u in users if wanted and u.user_name.strip().casefold() == wanted]
        return by_name[0] if len(by_name) == 1 else None

    async def _save_state(self):
        self.db.alarm_state = self.engine.snapshot()
        await self._save()

    async def _save(self):
        await self._save_cb()

