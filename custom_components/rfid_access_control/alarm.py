"""Modulo allarme di RFID Access & Alarm: la logica, senza Home Assistant.

Tutto quello che decide se l'allarme scatta sta qui, così si può provare con i test
senza un Home Assistant vero. Il collegamento a Home Assistant (sensori, sirene,
notifiche, telecamere) sta in alarm_runtime.py.

Idee principali:
- l'allarme ha una modalità (Fuori casa o Notte) e un insieme di zone attive;
- un ospite limitato a una zona può disinserire o reinserire solo quella zona;
- un sensore fa scattare l'allarme solo quando CAMBIA stato con la sua zona attiva:
  una finestra già aperta all'inserimento non fa nulla, ma se poi si chiude
  e il sensore ha "scatta anche chiudendo", l'allarme scatta.
"""
from __future__ import annotations

import hashlib
import hmac
import secrets
from dataclasses import asdict, dataclass, field
from datetime import datetime, time as dtime
from typing import Any, Dict, Iterable, List, Optional

# Stati (gli stessi nomi di AlarmControlPanelState di Home Assistant)
DISARMED = "disarmed"
ARMING = "arming"
# Ritardo d'inserimento più lungo che si può scegliere (5 minuti)
MAX_EXIT_DELAY = 300
ARMED_AWAY = "armed_away"
ARMED_NIGHT = "armed_night"
PENDING = "pending"
TRIGGERED = "triggered"

MODE_AWAY = "away"
MODE_NIGHT = "night"
MODES = (MODE_AWAY, MODE_NIGHT)
ARMED_STATE = {MODE_AWAY: ARMED_AWAY, MODE_NIGHT: ARMED_NIGHT}

KIND_CONTACT = "contact"
KIND_MOTION = "motion"
# Zona 24 ore: allagamento, fumo, gas, pulsante di panico. Scatta sempre, anche ad allarme spento.
KIND_ALWAYS = "always"
KINDS = (KIND_CONTACT, KIND_MOTION, KIND_ALWAYS)

# Sensori aperti o guasti all'inserimento: "warn" avvisa e inserisce, "block" non inserisce
ARM_CHECK_WARN = "warn"
ARM_CHECK_BLOCK = "block"
# Modalità test: quanto dura al massimo
TEST_SECONDS = 30 * 60

DEFAULT_ZONES = [
    {"id": "garage", "name": "Garage"},
    {"id": "piano_terra", "name": "Piano terra"},
    {"id": "esterno", "name": "Esterno"},
]

# Classi dei binary_sensor che il modulo propone da solo
CONTACT_CLASSES = ("door", "window", "garage_door", "opening")
MOTION_CLASSES = ("motion", "occupancy", "presence")

ON_STATES = ("on", "open")
OFF_STATES = ("off", "closed")
MISSING_STATES = ("unavailable", "unknown")


# ------------------------------------------------------------------ configurazione

@dataclass
class AlarmSensor:
    """Un sensore porta/finestra o volumetrico, con le sue regole."""

    entity_id: str
    name: str = ""
    zone: str = "piano_terra"
    kind: str = KIND_CONTACT
    # Modalità in cui il sensore è attivo
    modes: List[str] = field(default_factory=lambda: [MODE_AWAY, MODE_NIGHT])
    # Porta d'ingresso: dà il tempo di disinserire prima della sirena
    entry_delay: bool = False
    # Finestra: scatta anche quando si chiude (oltre che quando si apre)
    trigger_on_close: bool = True
    # Volumetrico con doppia conferma: servono due rilevamenti (anche di sensori diversi) ravvicinati
    confirm: bool = False

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "AlarmSensor":
        kind = data.get("kind", KIND_CONTACT)
        if kind not in KINDS:
            kind = KIND_CONTACT
        default_modes = [MODE_AWAY] if kind == KIND_MOTION else [MODE_AWAY, MODE_NIGHT]
        modes = [m for m in data.get("modes", default_modes) if m in MODES]
        return cls(
            entity_id=str(data.get("entity_id", "")),
            name=str(data.get("name", "")),
            zone=str(data.get("zone", "piano_terra")),
            kind=kind,
            modes=modes,
            entry_delay=bool(data.get("entry_delay", False)),
            trigger_on_close=bool(data.get("trigger_on_close", kind == KIND_CONTACT)),
            confirm=bool(data.get("confirm", False)) and kind == KIND_MOTION,
        )


@dataclass
class AlarmCamera:
    """Una telecamera con il suo sensore persona (es. Reolink)."""

    person_entity: str
    camera_entity: str = ""
    name: str = ""
    zone: str = "esterno"
    modes: List[str] = field(default_factory=lambda: [MODE_AWAY, MODE_NIGHT])
    # Dove conta una persona, detto all'IA (es. "solo dentro il cancello")
    hint: str = ""

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "AlarmCamera":
        return cls(
            person_entity=str(data.get("person_entity", "")),
            camera_entity=str(data.get("camera_entity", "")),
            name=str(data.get("name", "")),
            zone=str(data.get("zone", "esterno")),
            modes=[m for m in data.get("modes", list(MODES)) if m in MODES],
            hint=str(data.get("hint", "") or "")[:200],
        )


@dataclass
class AlarmSettings:
    """Impostazioni generali del modulo allarme."""

    exit_delay: int = 60
    entry_delay: int = 30
    siren_seconds: int = 180
    sirens: List[str] = field(default_factory=list)
    lights: List[str] = field(default_factory=list)
    notify: List[str] = field(default_factory=list)
    # Zone che la modalità Notte inserisce (Fuori casa le inserisce tutte)
    night_zones: List[str] = field(default_factory=lambda: ["garage", "piano_terra", "esterno"])
    # IA: entità AI Task (vuota = nessuna conferma IA, si usa solo la telecamera)
    ai_task_entity: str = ""
    # Secondi per la risposta dell'IA: con 3 fotogrammi Gemini ne usa circa 8-9 (misurato), 8 era troppo poco
    ai_timeout: int = 20
    # Fotogrammi mandati all'IA (a circa un secondo l'uno dall'altro)
    ai_frames: int = 3
    # Corriere o postino riconosciuto dall'IA: solo una notifica con la foto, niente sirena
    courier_quiet: bool = True
    # Ronda: un sensore che tace più di così viene segnalato
    patrol_hours: float = 3.0
    # Foto in serie quando scatta l'allarme: quante per telecamera e ogni quanti secondi
    photos: int = 3
    photo_interval: int = 2
    zones: List[Dict[str, str]] = field(default_factory=lambda: [dict(z) for z in DEFAULT_ZONES])
    # --- funzioni da centrale
    # Codice anti-rapina: il PIN con l'ultima cifra +1 disinserisce e avvisa di nascosto
    duress: bool = False
    # Sensori aperti o che non rispondono all'inserimento: avvisa (warn) o non inserire (block)
    arm_check: str = ARM_CHECK_WARN
    # Ronda: batteria sotto questa percentuale = da cambiare
    battery_low: int = 20
    # Promemoria: tutte queste persone fuori casa e allarme spento
    persons: List[str] = field(default_factory=list)
    remind_away: bool = False
    # Inserimento automatico a orario (HH:MM, vuoto = spento), modalità e giorni (vuoto = tutti)
    auto_arm_time: str = ""
    auto_arm_mode: str = MODE_NIGHT
    auto_arm_days: List[int] = field(default_factory=list)
    # Doppia conferma: finestra in secondi
    confirm_window: int = 120
    # Bip durante il tempo d'ingresso e gong ad allarme spento, sulle sirene scelte (volume basso)
    entry_beep: bool = False
    chime: bool = False
    beep_sirens: List[str] = field(default_factory=list)
    # Quando scatta l'allarme: tapparelle da abbassare (mai con un allarme fumo/gas) e luci da accendere
    covers: List[str] = field(default_factory=list)
    # Al disinserimento si spengono le luci che l'allarme aveva acceso (quelle già accese restano)
    lights_off_on_disarm: bool = True

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "AlarmSettings":
        base = cls()
        out = cls(
            exit_delay=_int(data.get("exit_delay"), base.exit_delay, 0, 300),
            entry_delay=_int(data.get("entry_delay"), base.entry_delay, 0, 300),
            siren_seconds=_int(data.get("siren_seconds"), base.siren_seconds, 10, 900),
            sirens=_str_list(data.get("sirens", [])),
            lights=_str_list(data.get("lights", [])),
            notify=_str_list(data.get("notify", [])),
            night_zones=_str_list(data.get("night_zones", base.night_zones)),
            ai_task_entity=str(data.get("ai_task_entity", "") or ""),
            # 8 era il valore di base delle versioni fino alla b31: troppo poco per 3 fotogrammi, diventa 20
            ai_timeout=_int(20 if data.get("ai_timeout") in (8, "8") else data.get("ai_timeout"), base.ai_timeout, 2, 45),
            ai_frames=_int(data.get("ai_frames"), base.ai_frames, 1, 3),
            courier_quiet=bool(data.get("courier_quiet", True)),
            patrol_hours=_float(data.get("patrol_hours"), base.patrol_hours, 0.5, 48),
            photos=_int(data.get("photos"), base.photos, 0, 10),
            photo_interval=_int(data.get("photo_interval"), base.photo_interval, 1, 10),
            duress=bool(data.get("duress", False)),
            arm_check=data.get("arm_check") if data.get("arm_check") in (ARM_CHECK_WARN, ARM_CHECK_BLOCK) else ARM_CHECK_WARN,
            battery_low=_int(data.get("battery_low"), base.battery_low, 0, 90),
            persons=_str_list(data.get("persons", [])),
            remind_away=bool(data.get("remind_away", False)),
            auto_arm_time=_hhmm(data.get("auto_arm_time")),
            auto_arm_mode=data.get("auto_arm_mode") if data.get("auto_arm_mode") in MODES else MODE_NIGHT,
            auto_arm_days=sorted({d for d in (_safe_int(x) for x in data.get("auto_arm_days", []) or []) if d is not None and 0 <= d <= 6}),
            confirm_window=_int(data.get("confirm_window"), base.confirm_window, 30, 900),
            entry_beep=bool(data.get("entry_beep", False)),
            chime=bool(data.get("chime", False)),
            beep_sirens=_str_list(data.get("beep_sirens", [])),
            covers=_str_list(data.get("covers", [])),
            lights_off_on_disarm=bool(data.get("lights_off_on_disarm", True)),
        )
        zones = data.get("zones")
        if isinstance(zones, list) and zones:
            out.zones = [{"id": str(z.get("id")), "name": str(z.get("name") or z.get("id"))}
                         for z in zones if isinstance(z, dict) and z.get("id")]
        return out


@dataclass
class AlarmConfig:
    """Tutta la configurazione del modulo, salvata nel file del tastierino sotto "_alarm"."""

    settings: AlarmSettings = field(default_factory=AlarmSettings)
    sensors: List[AlarmSensor] = field(default_factory=list)
    cameras: List[AlarmCamera] = field(default_factory=list)
    # Telefoni e orologi (app Companion) già visti: un dispositivo nuovo viene proposto con una notifica
    known_phones: List[str] = field(default_factory=list)

    def zone_ids(self) -> List[str]:
        return [z["id"] for z in self.settings.zones]

    def zones_for_mode(self, mode: str) -> List[str]:
        if mode == MODE_NIGHT:
            return [z for z in self.zone_ids() if z in self.settings.night_zones]
        return self.zone_ids()

    def sensor(self, entity_id: str) -> Optional[AlarmSensor]:
        return next((s for s in self.sensors if s.entity_id == entity_id), None)

    def camera(self, person_entity: str) -> Optional[AlarmCamera]:
        return next((c for c in self.cameras if c.person_entity == person_entity), None)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "settings": asdict(self.settings),
            "sensors": [asdict(s) for s in self.sensors],
            "cameras": [asdict(c) for c in self.cameras],
            "known_phones": list(self.known_phones),
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any] | None) -> "AlarmConfig":
        data = data or {}
        return cls(
            settings=AlarmSettings.from_dict(data.get("settings", {})),
            sensors=[AlarmSensor.from_dict(s) for s in data.get("sensors", []) if s.get("entity_id")],
            cameras=[AlarmCamera.from_dict(c) for c in data.get("cameras", []) if c.get("person_entity")],
            known_phones=_str_list(data.get("known_phones", [])),
        )


def _int(value, default, low, high):
    try:
        number = int(value)
    except (TypeError, ValueError):
        return default
    return max(low, min(high, number))


def _float(value, default, low, high):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return default
    return max(low, min(high, number))


def _safe_int(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _hhmm(value) -> str:
    """HH:MM valido oppure stringa vuota."""
    try:
        parsed = parse_hhmm(str(value or ""))
    except (TypeError, ValueError):
        return ""
    return parsed.strftime("%H:%M") if parsed else ""


def duress_code(pin: str) -> str:
    """Codice anti-rapina di un PIN: l'ultima cifra +1 (9 diventa 0)."""
    if not pin or not pin[-1].isdigit():
        return ""
    return pin[:-1] + str((int(pin[-1]) + 1) % 10)


def pin_from_duress(code: str) -> str:
    """Il PIN da cui viene un codice anti-rapina (l'ultima cifra -1)."""
    if not code or not code[-1].isdigit():
        return ""
    return code[:-1] + str((int(code[-1]) - 1) % 10)


def is_watch(name: str, model: str = "", os_name: str = "") -> bool:
    """Un orologio (Apple Watch, Galaxy Watch, Wear OS…) e non un telefono."""
    text = f"{name} {model} {os_name}".lower()
    return "watch" in text or "wear os" in text or "wearos" in text


def _str_list(value) -> List[str]:
    if isinstance(value, str):
        value = [v for v in value.replace(";", ",").split(",")]
    return [str(v).strip() for v in (value or []) if str(v).strip()]


# ------------------------------------------------------------------ permessi utenti e ospiti

ACTION_ARM = "arm"
ACTION_DISARM = "disarm"


def parse_hhmm(value: str) -> Optional[dtime]:
    value = (value or "").strip()
    if not value:
        return None
    hours, minutes = value.split(":")[:2]
    return dtime(int(hours), int(minutes))


def check_schedule(days: Iterable[int], time_from: str, time_to: str) -> str:
    """Errore per giorni o orari non validi, altrimenti stringa vuota."""
    try:
        if any(int(d) < 0 or int(d) > 6 for d in days):
            return "alarm_days_invalid"
        start, end = parse_hhmm(time_from), parse_hhmm(time_to)
    except (TypeError, ValueError):
        return "alarm_time_invalid"
    if bool(start) != bool(end):
        return "alarm_time_invalid"
    return ""


def in_schedule(days: Iterable[int], time_from: str, time_to: str, now: datetime) -> bool:
    """True se ora rientra nei giorni (0 = lunedì; vuoto = tutti) e nell'orario.

    Un orario che passa la mezzanotte (22:00–06:00) vale dal giorno indicato al mattino dopo.
    """
    days = [int(d) for d in days]
    start, end = parse_hhmm(time_from), parse_hhmm(time_to)
    if not start or not end:
        return not days or now.weekday() in days
    current = now.time().replace(second=0, microsecond=0)
    if start <= end:
        return (not days or now.weekday() in days) and start <= current < end
    # Fascia notturna
    if current >= start:
        return not days or now.weekday() in days
    if current < end:
        return not days or (now.weekday() - 1) % 7 in days
    return False


def alarm_block_reason(user, action: str, now: datetime | None = None) -> str:
    """Perché questo utente non può inserire/disinserire adesso (stringa vuota = può).

    user è un AccessUser: valgono anche abilitato, date di validità e numero di utilizzi.
    """
    now = now or datetime.now()
    reason = user.access_block_reason(now)
    if reason:
        return reason
    if action == ACTION_ARM and not user.alarm_arm:
        return "alarm_arm_not_allowed"
    if action == ACTION_DISARM and not user.alarm_disarm:
        return "alarm_disarm_not_allowed"
    if not in_schedule(user.alarm_days, user.alarm_time_from, user.alarm_time_to, now):
        return "alarm_outside_schedule"
    return ""


def user_zones(user, all_zones: List[str]) -> List[str]:
    """Zone che l'utente può comandare (nessuna scelta = tutte)."""
    chosen = [z for z in (user.alarm_zones or []) if z in all_zones]
    return chosen or list(all_zones)


# ------------------------------------------------------------------ link della web app

def new_link_token() -> str:
    """Token casuale del link personale: si mostra una volta sola e si salva solo l'impronta."""
    return secrets.token_urlsafe(24)


def token_hash(token: str) -> str:
    return hashlib.sha256(str(token).encode()).hexdigest()


def token_matches(saved_hash: str, token: str) -> bool:
    return bool(saved_hash) and bool(token) and hmac.compare_digest(saved_hash, token_hash(token))


# ------------------------------------------------------------------ il motore

@dataclass
class Decision:
    """Cosa fare dopo un evento: action in ignore / pending / trigger / warn."""

    action: str = "ignore"
    reason: str = ""
    sensor: str = ""
    zone: str = ""


class AlarmEngine:
    """Lo stato dell'allarme. Il tempo arriva sempre da fuori (now in secondi)."""

    def __init__(self, config: AlarmConfig):
        self.config = config
        self.state = DISARMED
        self.mode = ""
        self.active_zones: List[str] = []
        self.arming_until = 0.0
        # Durata dell'uscita in corso (serve alla barra) e telefoni da avvisare quando finisce
        self.exit_total = 0
        self.arming_notify: List[str] = []
        self.pending_until = 0.0
        self.triggered_by = ""
        self.changed_by = ""
        # Ultimo stato conosciuto di porte e finestre (on/off): serve a capire cosa è cambiato
        # mentre Home Assistant era spento.
        self.contacts: Dict[str, str] = {}
        self.triggered_at = 0.0
        # Sirena fermata a mano (non va fatta ripartire dopo un riavvio)
        self.silenced = False
        # Dopo un riavvio: l'allarme era scattato (o il tempo d'ingresso è finito a Home Assistant spento)
        self.restored_alarm = False
        # Zone aggiunte ad allarme già inserito: hanno il loro tempo di uscita
        self.zone_exit: Dict[str, float] = {}
        # Sensori esclusi per questo inserimento (aperti o guasti): tornano attivi al disinserimento
        self.bypassed: List[str] = []
        # Modalità test: fino a quando, e quali sensori hanno risposto (entity_id -> ora)
        self.test_until = 0.0
        self.test_seen: Dict[str, float] = {}
        # Doppia conferma: rilevamenti recenti (ora, entity_id)
        self.hits: List[tuple] = []

    # --- comandi

    def exit_seconds(self, delay: bool = True, seconds: int | None = None) -> int:
        """Secondi di uscita: quelli scelti (0-300, cioè massimo 5 minuti) o quelli delle impostazioni."""
        if not delay:
            return 0
        if seconds is None:
            return int(self.config.settings.exit_delay)
        return max(0, min(MAX_EXIT_DELAY, int(seconds)))

    def arm(self, mode: str, now: float, zones: List[str] | None = None, by: str = "", delay: bool = True,
            seconds: int | None = None, notify: List[str] | None = None, bypass: List[str] | None = None) -> List[str]:
        """Inserisce. Con l'allarme già inserito aggiunge solo le zone date.

        seconds: ritardo scelto da chi inserisce (0 = subito, massimo 5 minuti);
        None = il tempo di uscita delle impostazioni. notify: telefoni da avvisare a inserimento avvenuto.

        Restituisce l'elenco dei sensori di contatto aperti in questo momento non è compito suo:
        lo calcola open_sensors() con gli stati di Home Assistant.
        """
        if mode not in MODES:
            raise ValueError("alarm_mode_invalid")
        wanted = [z for z in (zones if zones is not None else self.config.zones_for_mode(mode))
                  if z in self.config.zone_ids()]
        self.stop_test()
        for entity_id in bypass or []:
            if self.config.sensor(entity_id) and entity_id not in self.bypassed:
                self.bypassed.append(entity_id)
        if self.state in (DISARMED,):
            self.mode = mode
            self.active_zones = wanted
            self.changed_by = by
            wait = self.exit_seconds(delay, seconds)
            if wait > 0:
                self.state = ARMING
                self.arming_until = now + wait
                self.exit_total = wait
                self.arming_notify = list(notify or [])
            else:
                self.state = ARMED_STATE[mode]
            return self.active_zones
        # Già inserito: si aggiungono le zone (es. l'ospite rimette il garage).
        # Ogni zona aggiunta ha il suo tempo di uscita, così chi la inserisce può uscire.
        wait = self.exit_seconds(delay, seconds)
        for zone in wanted:
            if zone not in self.active_zones:
                self.active_zones.append(zone)
                if wait > 0:
                    self.zone_exit[zone] = now + wait
        self.changed_by = by
        return self.active_zones

    def disarm(self, now: float, zones: List[str] | None = None, by: str = "") -> bool:
        """Disinserisce tutto, oppure solo alcune zone. True se adesso è tutto disinserito."""
        self.changed_by = by
        if zones is None or not [z for z in self.active_zones if z not in zones]:
            self._reset()
            return True
        self.active_zones = [z for z in self.active_zones if z not in zones]
        for zone in zones:
            self.zone_exit.pop(zone, None)
        self.bypassed = [e for e in self.bypassed if (self.config.sensor(e) or AlarmSensor(e)).zone not in zones]
        if self.state in (PENDING, TRIGGERED) and self._cause_in(zones):
            self.state = ARMED_STATE.get(self.mode, ARMED_AWAY)
            self.pending_until = 0.0
            self.triggered_by = ""
        return False

    def trigger(self, reason: str, now: float) -> None:
        self.state = TRIGGERED
        self.triggered_by = reason
        self.pending_until = 0.0
        self.triggered_at = now
        self.silenced = False

    def silence(self) -> bool:
        """Ferma l'allarme scattato e torna a sorvegliare (stessa modalità, stesse zone).

        Restituisce True se l'allarme resta inserito, False se era uno scatto a mano
        con l'allarme spento (allora torna disinserito).
        """
        if self.state != TRIGGERED:
            return self.state != DISARMED
        if self.mode in MODES and self.active_zones:
            self.state = ARMED_STATE[self.mode]
            self.triggered_by = ""
            self.triggered_at = 0.0
            self.silenced = True
            self.restored_alarm = False
            return True
        self._reset()
        return False

    def cause_zone(self) -> str:
        """Zona del sensore o della telecamera che ha fatto scattare l'allarme."""
        source = self.config.sensor(self.triggered_by) or self.config.camera(self.triggered_by)
        return source.zone if source else ""

    def _reset(self):
        self.state = DISARMED
        self.mode = ""
        self.active_zones = []
        self.arming_until = 0.0
        self.exit_total = 0
        self.arming_notify = []
        self.pending_until = 0.0
        self.triggered_by = ""
        self.triggered_at = 0.0
        self.silenced = False
        self.restored_alarm = False
        self.zone_exit = {}
        self.bypassed = []
        self.hits = []

    def _cause_in(self, zones: List[str]) -> bool:
        """Chi ha fatto scattare l'allarme sta in queste zone?"""
        source = self.config.sensor(self.triggered_by) or self.config.camera(self.triggered_by)
        return bool(source and source.zone in zones)

    # --- tempo

    def tick(self, now: float) -> str:
        """Fa avanzare i tempi. Restituisce "armed" o "triggered" quando cambia qualcosa."""
        if self.state == ARMING and now >= self.arming_until:
            self.state = ARMED_STATE.get(self.mode, ARMED_AWAY)
            self.arming_until = 0.0
            self.exit_total = 0
            return "armed"
        if self.state == PENDING and now >= self.pending_until:
            self.state = TRIGGERED
            self.triggered_at = self.pending_until
            self.pending_until = 0.0
            self.silenced = False
            return "triggered"
        return ""

    def is_armed(self) -> bool:
        return self.state in (ARMED_AWAY, ARMED_NIGHT, PENDING, TRIGGERED)

    # --- eventi

    # --- modalità test (prova sensori: nessuna sirena)

    def start_test(self, now: float, seconds: int = TEST_SECONDS) -> bool:
        if self.state != DISARMED:
            return False
        self.test_until = now + max(60, min(TEST_SECONDS, int(seconds)))
        self.test_seen = {}
        return True

    def stop_test(self) -> None:
        self.test_until = 0.0

    def testing(self, now: float) -> bool:
        if self.test_until and now >= self.test_until:
            self.test_until = 0.0
        return bool(self.test_until) and self.state == DISARMED

    def sensor_event(self, entity_id: str, old: str, new: str, now: float) -> Decision:
        """Un sensore ha cambiato stato: decide cosa fare."""
        sensor = self.config.sensor(entity_id)
        if not sensor:
            return Decision()
        opened = old in OFF_STATES and new in ON_STATES
        closed = old in ON_STATES and new in OFF_STATES
        if self.testing(now):
            # Prova sensori: si spunta il sensore, niente sirena (vale anche per le zone 24 ore)
            if opened or closed:
                self.test_seen[entity_id] = now
                return Decision("test", "opened" if opened else "closed", entity_id, sensor.zone)
            return Decision()
        if sensor.kind == KIND_ALWAYS:
            # Zona 24 ore: allagamento, fumo, panico. Sempre attiva, anche ad allarme spento.
            if opened and self.state != TRIGGERED and entity_id not in self.bypassed:
                self.trigger(entity_id, now)
                return Decision("trigger", "always", entity_id, sensor.zone)
            return Decision()
        if self.state == DISARMED:
            # Gong: una porta o una finestra si apre ad allarme spento
            if opened and sensor.kind == KIND_CONTACT and self.config.settings.chime:
                return Decision("chime", "opened", entity_id, sensor.zone)
            return Decision()
        if self.state == ARMING:
            return Decision()
        if self.mode not in sensor.modes or sensor.zone not in self.active_zones:
            return Decision()
        if entity_id in self.bypassed:
            return Decision()
        if self.zone_leaving(sensor.zone, now):
            return Decision()
        if new in MISSING_STATES:
            # Un sensore sparito ad allarme inserito: avviso, non sirena.
            if old not in MISSING_STATES:
                return Decision("warn", "sensor_missing", entity_id, sensor.zone)
            return Decision()
        if old in MISSING_STATES:
            # Torna disponibile: non è un'apertura.
            return Decision()
        if not opened and not (closed and sensor.kind == KIND_CONTACT and sensor.trigger_on_close):
            return Decision()
        reason = "opened" if opened else "closed"
        if sensor.kind == KIND_MOTION:
            reason = "motion"
        if self.state == TRIGGERED:
            return Decision("ignore", reason, entity_id, sensor.zone)
        window = self.config.settings.confirm_window
        self.hits = [h for h in self.hits if now - h[0] <= window]
        confirmed = bool(self.hits)
        self.hits.append((now, entity_id))
        if sensor.confirm and not confirmed:
            # Doppia conferma: il primo movimento da solo non fa scattare (si avvisa)
            return Decision("warn", "unconfirmed", entity_id, sensor.zone)
        if self.state == PENDING:
            if sensor.entry_delay:
                return Decision("ignore", reason, entity_id, sensor.zone)
            self.trigger(entity_id, now)
            return Decision("trigger", reason, entity_id, sensor.zone)
        if sensor.entry_delay and self.config.settings.entry_delay > 0:
            self.state = PENDING
            self.pending_until = now + self.config.settings.entry_delay
            self.triggered_by = entity_id
            return Decision("pending", reason, entity_id, sensor.zone)
        self.trigger(entity_id, now)
        return Decision("trigger", reason, entity_id, sensor.zone)

    def zone_leaving(self, zone: str, now: float) -> bool:
        """La zona è stata appena aggiunta e il suo tempo di uscita non è finito."""
        until = self.zone_exit.get(zone)
        if until is None:
            return False
        if now < until:
            return True
        self.zone_exit.pop(zone, None)
        return False

    def camera_applies(self, person_entity: str, now: float | None = None) -> Optional[AlarmCamera]:
        """La telecamera conta adesso? (allarme inserito, modalità e zona attive)"""
        camera = self.config.camera(person_entity)
        if not camera or self.state in (DISARMED, ARMING):
            return None
        if self.mode not in camera.modes or camera.zone not in self.active_zones:
            return None
        if now is not None and self.zone_leaving(camera.zone, now):
            return None
        return camera

    # --- stato salvato (sopravvive a un riavvio di Home Assistant)

    def remember(self, entity_id: str, state: str) -> bool:
        """Annota lo stato di una porta/finestra. True se è cambiato (va salvato)."""
        if state not in ON_STATES + OFF_STATES:
            return False
        value = "on" if state in ON_STATES else "off"
        if self.contacts.get(entity_id) == value:
            return False
        self.contacts[entity_id] = value
        return True

    def snapshot(self) -> Dict[str, Any]:
        return {
            "state": self.state, "mode": self.mode, "active_zones": list(self.active_zones),
            "triggered_by": self.triggered_by, "changed_by": self.changed_by,
            "pending_until": self.pending_until, "triggered_at": self.triggered_at,
            "silenced": self.silenced, "contacts": dict(self.contacts),
            "bypassed": list(self.bypassed),
        }

    def restore(self, data: Dict[str, Any] | None, now: float | None = None) -> None:
        """Dopo un riavvio di Home Assistant.

        - inserito resta inserito, l'uscita in corso diventa inserito;
        - un ingresso in corso continua con il tempo che resta; se è finito a Home Assistant
          spento, l'allarme è scattato;
        - un allarme scattato resta scattato.
        restored_alarm dice se c'è un allarme da segnalare (e forse da far risuonare).
        """
        data = data or {}
        state = data.get("state", DISARMED)
        mode = data.get("mode", "")
        if state == DISARMED or mode not in MODES:
            self._reset()
            return
        self.mode = mode
        self.active_zones = [z for z in data.get("active_zones", []) if z in self.config.zone_ids()]
        self.triggered_by = data.get("triggered_by", "")
        self.changed_by = data.get("changed_by", "")
        self.contacts = {k: v for k, v in (data.get("contacts") or {}).items() if v in ("on", "off")}
        self.silenced = bool(data.get("silenced", False))
        self.bypassed = [e for e in data.get("bypassed", []) or [] if self.config.sensor(e)]
        self.triggered_at = float(data.get("triggered_at", 0) or 0)
        pending_until = float(data.get("pending_until", 0) or 0)
        now = now if now is not None else 0.0
        self.restored_alarm = False
        if state == PENDING and now and pending_until > now:
            self.state = PENDING
            self.pending_until = pending_until
        elif state in (PENDING, TRIGGERED):
            self.state = TRIGGERED
            self.pending_until = 0.0
            if state == PENDING:
                self.triggered_at = pending_until or now
                self.silenced = False
            self.restored_alarm = True
        else:
            self.state = ARMED_STATE[mode]

    def restart_check(self, states: Dict[str, str], now: float) -> List[Decision]:
        """Dopo un riavvio: porte e finestre che hanno cambiato stato a Home Assistant spento.

        Si confronta lo stato salvato con quello di adesso; un cambiamento conta come se
        fosse appena successo (ritardo d'ingresso o allarme). I volumetrici non contano:
        un movimento di adesso non dice nulla su quello che è successo prima.
        """
        decisions = []
        for sensor in self.config.sensors:
            if sensor.kind != KIND_CONTACT:
                continue
            before = self.contacts.get(sensor.entity_id)
            current = states.get(sensor.entity_id)
            if before is None or current not in ON_STATES + OFF_STATES:
                continue
            current = "on" if current in ON_STATES else "off"
            if current == before:
                continue
            decision = self.sensor_event(sensor.entity_id, before, current, now)
            self.contacts[sensor.entity_id] = current
            if decision.action != "ignore":
                decisions.append(decision)
        return decisions


def open_sensors(config: AlarmConfig, states: Dict[str, str], zones: List[str], mode: str,
                 skip: Iterable[str] = ()) -> List[str]:
    """Contatti aperti tra quelli che contano: si segnalano all'inserimento."""
    result = []
    for sensor in config.sensors:
        if sensor.kind != KIND_CONTACT or sensor.zone not in zones or mode not in sensor.modes:
            continue
        if sensor.entity_id in skip:
            continue
        if states.get(sensor.entity_id) in ON_STATES:
            result.append(sensor.entity_id)
    return result


def arm_problems(config: AlarmConfig, states: Dict[str, str], zones: List[str], mode: str,
                 skip: Iterable[str] = ()) -> List[Dict[str, str]]:
    """Cosa impedisce un inserimento pulito: contatti aperti e sensori che non rispondono.

    Come sulle centrali vere: si può escludere il sensore per questo inserimento, oppure
    (con arm_check = block) l'inserimento viene rifiutato.
    """
    skip = set(skip)
    problems = [{"entity_id": e, "problem": "open"} for e in open_sensors(config, states, zones, mode, skip)]
    for sensor in config.sensors:
        if sensor.entity_id in skip or sensor.kind == KIND_ALWAYS:
            continue
        if sensor.zone not in zones or mode not in sensor.modes:
            continue
        if states.get(sensor.entity_id) in MISSING_STATES or sensor.entity_id not in states:
            problems.append({"entity_id": sensor.entity_id, "problem": "missing"})
    return problems


# ------------------------------------------------------------------ ronda

def parse_last_seen(value: Any) -> Optional[float]:
    """"last_seen" di Zigbee2MQTT in secondi Unix: testo ISO oppure millisecondi (None = non valido)."""
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, float)):
        return value / 1000
    try:
        return datetime.fromisoformat(str(value)).timestamp()
    except ValueError:
        return None


def patrol(config: AlarmConfig, seen: Dict[str, Optional[float]], states: Dict[str, str], now: float,
           batteries: Dict[str, float] | None = None) -> List[Dict[str, Any]]:
    """Controlla che ogni sensore abbia dato segno di vita di recente.

    seen: per ogni entità, l'ultima volta (secondi) in cui il suo dispositivo ha parlato.
    Restituisce i sensori con problemi: "missing" (non disponibile) o "silent" (tace troppo).
    """
    limit = config.settings.patrol_hours * 3600
    problems = []
    for sensor in config.sensors:
        state = states.get(sensor.entity_id)
        if state is None or state in MISSING_STATES:
            problems.append({"entity_id": sensor.entity_id, "problem": "missing", "hours": None})
            continue
        last = seen.get(sensor.entity_id)
        if last is not None and now - last > limit:
            problems.append({"entity_id": sensor.entity_id, "problem": "silent",
                             "hours": round((now - last) / 3600, 1)})
            continue
        level = (batteries or {}).get(sensor.entity_id)
        if level is not None and level < config.settings.battery_low:
            problems.append({"entity_id": sensor.entity_id, "problem": "battery", "hours": None,
                             "battery": round(level)})
    return problems


def suggest_kind(device_class: str) -> str:
    """Tipo proposto per un binary_sensor trovato (vuoto = non è un sensore da allarme)."""
    if device_class in CONTACT_CLASSES:
        return KIND_CONTACT
    if device_class in MOTION_CLASSES:
        return KIND_MOTION
    return ""
