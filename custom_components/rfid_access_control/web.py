"""Web app per ospiti e famiglia senza tastierino: link personale + PIN.

Il link contiene un token casuale lungo (salvato solo come impronta SHA-256).
Da solo non basta: per inserire o disinserire serve anche il PIN dell'utente.
Valgono i suoi permessi, le sue zone, i giorni e gli orari, il blocco dopo 5 errori.
La pagina non chiede l'accesso a Home Assistant e passa dall'indirizzo esterno
(per esempio Nabu Casa), quindi è sempre in HTTPS.
"""
from __future__ import annotations

import logging
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

from aiohttp import web
from homeassistant.components.http import HomeAssistantView
from homeassistant.core import HomeAssistant

from . import alarm as logic
from .alarm_runtime import AlarmError
from .const import DOMAIN
from .models import AccessUser, PinLockout

_LOGGER = logging.getLogger(__name__)

PAGE_URL = f"/{DOMAIN}/app/{{token}}"
API_URL = f"/api/{DOMAIN}/app/{{token}}"
PAGE_FILE = Path(__file__).parent / "www" / "alarm-app.html"

# Errori sul token (link sbagliati) per indirizzo IP: dopo 10 in 10 minuti, stop per 10 minuti.
BAD_LINK_LIMIT = 10
BAD_LINK_WINDOW = 600

MESSAGES = {
    "alarm_wrong_code": "PIN errato.",
    "pin_locked_out": "Troppi tentativi: riprova tra {seconds_left} secondi.",
    "alarm_arm_not_allowed": "Non puoi inserire l'allarme.",
    "alarm_disarm_not_allowed": "Non puoi disinserire l'allarme.",
    "alarm_outside_schedule": "Non è il tuo orario.",
    "disabled": "Accesso disattivato.",
    "expired": "Il tuo accesso è scaduto.",
    "not_yet_valid": "Il tuo accesso non è ancora valido.",
    "uses_exhausted": "Hai usato tutti gli accessi.",
    "alarm_mode_invalid": "Modalità non valida.",
    "alarm_zone_not_allowed": "Non puoi comandare questa zona.",
    "alarm_zone_unknown": "Zona sconosciuta.",
    "alarm_arm_blocked": "Ci sono sensori aperti o che non rispondono: escludili per inserire.",
}

DAY_NAMES = ["lun", "mar", "mer", "gio", "ven", "sab", "dom"]


def register_views(hass: HomeAssistant):
    """Registra la pagina e l'API una sola volta."""
    if hass.data.setdefault(DOMAIN, {}).get("_web_registered"):
        return
    hass.data[DOMAIN]["_web_registered"] = True
    hass.http.register_view(AlarmAppPage())
    hass.http.register_view(AlarmAppApi())


def find_link(hass: HomeAssistant, token: str) -> Optional[Tuple[dict, AccessUser]]:
    """Trova tastierino e utente del link (confronto a tempo costante sull'impronta)."""
    if not token or len(token) < 20:
        return None
    for value in hass.data.get(DOMAIN, {}).values():
        if not isinstance(value, dict) or "db" not in value or not value.get("alarm"):
            continue
        for user in value["db"].users.values():
            if logic.token_matches(user.web_token_hash, token):
                return value, user
    return None


def describe_window(user: AccessUser) -> str:
    """Testo come "mar 09:00–12:00 · fino al 31/01/2027"."""
    parts = []
    if user.alarm_days:
        parts.append(", ".join(DAY_NAMES[d] for d in sorted(user.alarm_days) if 0 <= d <= 6))
    if user.alarm_time_from and user.alarm_time_to:
        parts.append(f"{user.alarm_time_from}–{user.alarm_time_to}")
    if user.valid_until:
        try:
            parts.append("fino al " + datetime.fromisoformat(user.valid_until).strftime("%d/%m/%Y %H:%M"))
        except ValueError:
            pass
    return " · ".join(parts) or "sempre"


def pin_check(rt: dict, user: AccessUser, pin: str) -> tuple:
    """(PIN giusto, è il codice anti-rapina). Il codice anti-rapina vale solo se è attivo."""
    if user._pin_matches(pin):
        return True, False
    runtime = rt.get("alarm")
    if runtime is None or not runtime.config.settings.duress or not pin.isdigit():
        return False, False
    if rt["db"].find_user_by_credentials(pin=pin):
        return False, False
    return user._pin_matches(logic.pin_from_duress(pin)), True


def link_status(rt: dict, user: AccessUser) -> Dict[str, Any]:
    """Cosa vede la pagina prima del PIN: niente PIN, niente altri utenti, niente sensori."""
    runtime = rt["alarm"]
    engine = runtime.engine
    zones = logic.user_zones(user, runtime.config.zone_ids())
    full = set(zones) >= set(runtime.config.zone_ids())
    armed_zones = set(engine.active_zones) if engine.state != logic.DISARMED else set()
    mine_armed = engine.state == logic.ARMING or any(z in armed_zones for z in zones)
    block_arm = logic.alarm_block_reason(user, logic.ACTION_ARM)
    block_disarm = logic.alarm_block_reason(user, logic.ACTION_DISARM)
    reason = block_arm if block_arm == block_disarm else ""
    return {
        "name": user.user_name,
        "window": describe_window(user),
        "zones": [runtime.zone_name(z) for z in zones],
        # Una riga per zona: la pagina mostra quale è inserita e permette di sceglierle
        "zone_list": [{"id": z, "name": runtime.zone_name(z), "armed": z in armed_zones} for z in zones],
        "full": full,
        "state": engine.state,
        "mode": engine.mode,
        "armed": bool(mine_armed),
        "can_arm": not block_arm,
        "can_disarm": not block_disarm,
        "blocked": MESSAGES.get(reason, "") if reason else "",
        "modes": ["away", "night"] if full else ["away"],
        # Conto alla rovescia: il telefono può avere l'ora sbagliata, quindi si manda anche l'ora del server
        "server_now": round(time.time(), 2),
        "exit_until": round(engine.arming_until, 2) if engine.state == logic.ARMING else None,
        "entry_until": round(engine.pending_until, 2) if engine.state == logic.PENDING else None,
        "exit_total": engine.exit_total or runtime.config.settings.exit_delay,
        "exit_delay": runtime.config.settings.exit_delay,
        "max_exit_delay": logic.MAX_EXIT_DELAY,
        # Le azioni dell'utente (es. "Apri cancello"), come i tasti del tastierino Zigbee
        "actions": [a.action_name for a in user.actions if a.action_name],
        "actions_blocked": MESSAGES.get(_actions_reason(user), "") if _actions_reason(user) else "",
        # Ferma sirena: con l'allarme scattato, se l'utente può disinserire
        "can_silence": engine.state == logic.TRIGGERED and not block_disarm,
        # Registro: solo per chi comanda tutta la casa (gli ospiti non vedono la vita della famiglia)
        "events": [
            {"time": e.get("time"), "title": e.get("title"), "text": e.get("text"), "kind": e.get("kind")}
            for e in runtime.events[:10]
        ] if full else [],
    }


class _BadLinks:
    """Conta i link sbagliati per IP (chi prova token a caso viene fermato)."""

    def __init__(self):
        self.hits: Dict[str, list] = {}

    def blocked(self, ip: str, now: float) -> bool:
        recent = [t for t in self.hits.get(ip, []) if now - t < BAD_LINK_WINDOW]
        self.hits[ip] = recent
        return len(recent) >= BAD_LINK_LIMIT

    def add(self, ip: str, now: float):
        self.hits.setdefault(ip, []).append(now)


BAD_LINKS = _BadLinks()


def _ip(request: web.Request) -> str:
    return str(request.remote or "?")


class AlarmAppPage(HomeAssistantView):
    """La pagina (sempre la stessa; i dati arrivano dall'API dopo il caricamento)."""

    url = PAGE_URL
    name = f"{DOMAIN}:app_page"
    requires_auth = False

    async def get(self, request: web.Request, token: str) -> web.Response:
        html = await request.app["hass"].async_add_executor_job(PAGE_FILE.read_text, "utf-8")
        return web.Response(text=html, content_type="text/html", headers={
            "Cache-Control": "no-store",
            "Referrer-Policy": "no-referrer",
            "X-Frame-Options": "DENY",
            "X-Content-Type-Options": "nosniff",
        })


def _actions_reason(user: AccessUser) -> str:
    """Le azioni (es. apri cancello) valgono nel periodo dell'utente e nei suoi giorni e orari."""
    reason = user.access_block_reason()
    if reason:
        return reason
    if not logic.in_schedule(user.alarm_days, user.alarm_time_from, user.alarm_time_to, datetime.now()):
        return "alarm_outside_schedule"
    return ""


class AlarmAppApi(HomeAssistantView):
    """GET: stato per quel link. POST {pin, action, mode}: inserisce o disinserisce."""

    url = API_URL
    name = f"{DOMAIN}:app_api"
    requires_auth = False

    def _lookup(self, request: web.Request, token: str):
        hass = request.app["hass"]
        now = time.time()
        ip = _ip(request)
        if BAD_LINKS.blocked(ip, now):
            return None, self.json({"ok": False, "error": "Troppi tentativi da questo indirizzo."}, status_code=429)
        found = find_link(hass, token)
        if not found:
            BAD_LINKS.add(ip, now)
            return None, self.json({"ok": False, "error": "Link non valido o revocato."}, status_code=404)
        return found, None

    async def _run_action(self, request: web.Request, rt: dict, user: AccessUser, pin: str, name: str) -> web.Response:
        """Come premere il tasto sul tastierino Zigbee: esegue una delle azioni dell'utente."""
        from . import _execute_user_actions

        lockouts: Dict[str, PinLockout] = rt.setdefault("web_lockouts", {})
        lockout = lockouts.setdefault(user.user_id, PinLockout())
        now = time.time()
        if lockout.locked(now):
            return self.json({"ok": False, "error": MESSAGES["pin_locked_out"].format(seconds_left=lockout.seconds_left(now))},
                             status_code=429)
        ok, duress = pin_check(rt, user, pin)
        if not ok:
            lockout.record_failure(now)
            if lockout.locked(now):
                return self.json({"ok": False, "error": MESSAGES["pin_locked_out"].format(
                    seconds_left=lockout.seconds_left(now))}, status_code=429)
            return self.json({"ok": False, "error": MESSAGES["alarm_wrong_code"]}, status_code=403)
        lockout.reset()
        if duress and rt.get("alarm"):
            await rt["alarm"].duress_alarm(user, "web app")
        if not any(a.action_name == name for a in user.actions):
            return self.json({"ok": False, "error": "Azione sconosciuta."}, status_code=400)
        reason = _actions_reason(user)
        if reason:
            return self.json({"ok": False, "error": MESSAGES.get(reason, reason)}, status_code=403)
        hass = request.app["hass"]
        executed = await _execute_user_actions(hass, rt, user, source="web app", only=name)
        if rt.get("alarm"):
            rt["alarm"].log_event(f"{name} · {user.user_name}", "Azione dalla web app", "info")
        status = link_status(rt, user)
        status["message"] = f"Fatto: {name}." if executed else f"{name}: non riuscita."
        return self.json({"ok": bool(executed), **status})

    async def get(self, request: web.Request, token: str) -> web.Response:
        found, error = self._lookup(request, token)
        if error:
            return error
        rt, user = found
        return self.json({"ok": True, **link_status(rt, user)}, headers={"Cache-Control": "no-store"})

    async def post(self, request: web.Request, token: str) -> web.Response:
        found, error = self._lookup(request, token)
        if error:
            return error
        rt, user = found
        try:
            body = await request.json()
        except ValueError:
            return self.json({"ok": False, "error": "Richiesta non valida."}, status_code=400)
        action = body.get("action")
        mode = body.get("mode", "away")
        zones = body.get("zones") or []
        if not isinstance(zones, list) or not all(isinstance(z, str) for z in zones):
            return self.json({"ok": False, "error": "Richiesta non valida."}, status_code=400)
        pin = str(body.get("pin", "") or "")
        seconds = body.get("delay")
        if seconds is not None:
            try:
                seconds = int(seconds)
            except (TypeError, ValueError):
                return self.json({"ok": False, "error": "Richiesta non valida."}, status_code=400)
            if not 0 <= seconds <= logic.MAX_EXIT_DELAY:
                return self.json({"ok": False, "error": "Il ritardo va da 0 a 5 minuti."}, status_code=400)
        if action == "run":
            return await self._run_action(request, rt, user, pin, str(body.get("name", "") or ""))
        bypass = body.get("bypass") or []
        if not isinstance(bypass, list) or not all(isinstance(b, str) for b in bypass):
            return self.json({"ok": False, "error": "Richiesta non valida."}, status_code=400)
        if action not in (logic.ACTION_ARM, logic.ACTION_DISARM, "silence", "preview") or mode not in logic.MODES:
            return self.json({"ok": False, "error": "Richiesta non valida."}, status_code=400)
        runtime = rt["alarm"]
        lockouts: Dict[str, PinLockout] = rt.setdefault("web_lockouts", {})
        lockout = lockouts.setdefault(user.user_id, PinLockout())
        now = time.time()
        if lockout.locked(now):
            return self.json({"ok": False, "error": MESSAGES["pin_locked_out"].format(seconds_left=lockout.seconds_left(now))},
                             status_code=429)
        # Il PIN deve essere proprio quello dell'utente del link (non di un altro utente).
        ok, duress = pin_check(rt, user, pin)
        if not ok:
            lockout.record_failure(now)
            hass = request.app["hass"]
            hass.bus.async_fire("rfid_access_denied", {"device_id": rt["device_id"], "reason": "app_wrong_pin",
                                                        "user_id": user.user_id})
            if lockout.locked(now):
                return self.json({"ok": False, "error": MESSAGES["pin_locked_out"].format(
                    seconds_left=lockout.seconds_left(now))}, status_code=429)
            return self.json({"ok": False, "error": MESSAGES["alarm_wrong_code"]}, status_code=403)
        lockout.reset()
        if action == "preview":
            # Prima di inserire: porte aperte e sensori che non rispondono, solo nelle zone dell'utente
            allowed = logic.user_zones(user, runtime.config.zone_ids())
            try:
                chosen = runtime.pick_zones(allowed, zones)
            except AlarmError as err:
                return self.json({"ok": False, "error": MESSAGES.get(err.key, err.key)}, status_code=400)
            full = set(allowed) >= set(runtime.config.zone_ids()) and not zones
            problems = runtime.arm_preview(mode, None if full else chosen)
            return self.json({"ok": True, "problems": [{"entity_id": p["entity_id"], "name": p["name"],
                                                        "problem": p["problem"]} for p in problems],
                              "block": runtime.config.settings.arm_check == logic.ARM_CHECK_BLOCK})
        reason = logic.alarm_block_reason(user, logic.ACTION_DISARM if action == "silence" else action)
        if reason:
            return self.json({"ok": False, "error": MESSAGES.get(reason, reason)}, status_code=403)
        result: Dict[str, Any] = {}
        try:
            if action == "silence":
                zone = runtime.engine.cause_zone()
                if zone and zone not in logic.user_zones(user, runtime.config.zone_ids()):
                    raise AlarmError("alarm_zone_not_allowed")
                user.record_access()
                await runtime.silence(f"{user.user_name} (web app)")
                if duress:
                    await runtime.duress_alarm(user, "web app")
            else:
                result = await runtime.user_command(user, action, mode, source="web app", zones=zones, seconds=seconds,
                                                    bypass=bypass, duress=duress)
        except AlarmError as err:
            return self.json({"ok": False, "error": MESSAGES.get(err.key, err.key)}, status_code=400)
        status = link_status(rt, user)
        wait = int(result.get("delay") or 0) if action == logic.ACTION_ARM else 0
        status["message"] = {"arm": (f"Inserimento avviato: si attiva tra {runtime.duration_label(wait)}." if wait
                                     else "Fatto: allarme inserito."), "disarm": "Fatto: allarme disinserito.",
                             "silence": "Sirena fermata: l'allarme resta attivo."}[action]
        return self.json({"ok": True, **status})
