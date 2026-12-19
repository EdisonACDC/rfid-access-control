"""Pagina mini per lo smartwatch (Apple Watch, Wear OS): HTML semplice, senza JavaScript.

Il browser dell'Apple Watch (si apre dai link in Messaggi o Mail) non esegue bene il JavaScript,
quindi la pagina è fatta tutta dal server: moduli normali, un tasto per ogni comando.
Le zone sono lette ogni volta dalla configurazione: una zona nuova compare subito anche qui.

Sicurezza, come la web app: link personale (solo l'impronta è salvata) più il PIN dell'utente,
blocco dopo 5 errori, i suoi permessi, zone, giorni e orari. Dopo il PIN giusto l'orologio può
ricordarsi per 30 giorni (cookie firmato). Il cookie smette di valere se il link viene revocato
o rifatto, se cambia il PIN o se l'utente viene disattivato.
"""
from __future__ import annotations

import hashlib
import hmac
import html
import time
from typing import Optional
from urllib.parse import parse_qs, quote

from aiohttp import web
from homeassistant.components.http import HomeAssistantView

from . import alarm as logic
from .alarm_runtime import AlarmError
from .const import DOMAIN
from .models import PinLockout
from .texts import language, tr
from .web import BAD_LINKS, _ip, describe_window, find_link, pin_check

WATCH_URL = f"/{DOMAIN}/watch/{{token}}"
COOKIE = "rfid_watch"
REMEMBER_SECONDS = 30 * 24 * 3600
REFRESH_SECONDS = 15


def _sign(user, token: str, expires: int) -> str:
    """Firma legata al link, al PIN e all'utente: cambia uno dei tre e il cookie non vale più."""
    key = hashlib.sha256(f"{token}|{user.web_token_hash}|{user.pin}|{user.user_id}".encode()).digest()
    return hmac.new(key, str(expires).encode(), hashlib.sha256).hexdigest()


def make_cookie(user, token: str, now: Optional[float] = None) -> str:
    expires = int((now or time.time()) + REMEMBER_SECONDS)
    return f"{expires}.{_sign(user, token, expires)}"


def cookie_ok(user, token: str, value: str, now: Optional[float] = None) -> bool:
    try:
        expires_txt, sig = (value or "").split(".", 1)
        expires = int(expires_txt)
    except ValueError:
        return False
    if expires < (now or time.time()) or not user.pin:
        return False
    return hmac.compare_digest(sig, _sign(user, token, expires))


def _t(hass, key: str, **values) -> str:
    return tr(hass, f"watch.{key}", **values)


CSS = """
body{margin:0;padding:6px;font-family:-apple-system,system-ui,sans-serif;background:#000;color:#fff;font-size:15px}
h1{font-size:17px;margin:2px 0 6px}
.st{border-radius:12px;padding:8px;margin-bottom:8px;font-weight:600}
.on{background:#b3261e}.arming{background:#c26a00}.off{background:#1e6b34}.alarm{background:#ff1f1f}
.msg{background:#333;border-radius:10px;padding:6px 8px;margin-bottom:8px}
.err{background:#5c1a16}
button{display:block;width:100%;margin:0 0 6px;padding:11px 6px;border:0;border-radius:22px;font-size:15px;font-weight:600;color:#fff;background:#2b2b2e}
button.red{background:#b3261e}button.green{background:#1e6b34}button.blue{background:#0a58ca}
input{display:block;box-sizing:border-box;width:100%;padding:9px;margin:0 0 8px;border-radius:10px;border:1px solid #555;background:#111;color:#fff;font-size:18px;text-align:center}
label{display:block;margin:0 0 8px;font-size:13px;color:#bbb}
.z{font-size:12px;color:#bbb;margin:8px 0 4px}
.small{font-size:11px;color:#888;margin-top:8px}
"""


def _page(hass, title: str, body: str, refresh: bool) -> str:
    meta = f'<meta http-equiv="refresh" content="{REFRESH_SECONDS}">' if refresh else ""
    return (f'<!doctype html><html lang="{language(hass)}"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<meta name="disabled-adaptations" content="watch">{meta}'
            f'<title>{html.escape(title)}</title><style>{CSS}</style></head><body>{body}</body></html>')


def render(hass, rt: dict, user, remembered: bool, message: str = "", error: bool = False) -> str:
    """La pagina: stato, comandi (Fuori casa, Notte, Disinserisci, una riga per zona) e il PIN se serve."""
    esc = html.escape
    runtime = rt["alarm"]
    engine = runtime.engine
    zones = logic.user_zones(user, runtime.config.zone_ids())
    full = set(zones) >= set(runtime.config.zone_ids())
    armed = set(engine.active_zones) if engine.state != logic.DISARMED else set()
    can_arm = not logic.alarm_block_reason(user, logic.ACTION_ARM)
    can_disarm = not logic.alarm_block_reason(user, logic.ACTION_DISARM)

    if engine.state == logic.TRIGGERED:
        state, css = _t(hass, "triggered"), "alarm"
    elif engine.state == logic.PENDING:
        state, css = _t(hass, "entry"), "alarm"
    elif engine.state == logic.ARMING:
        left = max(0, int(engine.arming_until - time.time()))
        state, css = _t(hass, "arming", seconds=left), "arming"
    elif any(z in armed for z in zones):
        state, css = _t(hass, "armed"), "on"
    else:
        state, css = _t(hass, "disarmed"), "off"

    parts = [f"<h1>{esc(_t(hass, 'hello', name=user.user_name))}</h1>", f'<div class="st {css}">{esc(state)}</div>']
    if message:
        parts.append(f'<div class="msg{" err" if error else ""}">{esc(message)}</div>')
    parts.append('<form method="post">')
    if not remembered:
        parts.append(f'<input name="pin" type="password" inputmode="numeric" autocomplete="off" '
                     f'placeholder="{esc(_t(hass, "pin"))}" aria-label="{esc(_t(hass, "pin"))}">')
        parts.append(f'<label><input type="checkbox" name="remember" value="1" checked style="display:inline;width:auto;margin:0 6px 0 0">'
                     f'{esc(_t(hass, "remember"))}</label>')
    if engine.state in (logic.TRIGGERED, logic.PENDING) and can_disarm:
        parts.append(f'<button class="green" name="do" value="disarm">{esc(_t(hass, "disarm"))}</button>')
        if engine.state == logic.TRIGGERED:
            parts.append(f'<button name="do" value="silence">{esc(_t(hass, "silence"))}</button>')
    all_on = bool(zones) and all(z in armed for z in zones)
    if can_arm and not all_on and engine.state != logic.ARMING:
        parts.append(f'<button class="red" name="do" value="away">{esc(_t(hass, "away"))}</button>')
        if full:
            parts.append(f'<button class="blue" name="do" value="night">{esc(_t(hass, "night"))}</button>')
    if can_disarm and engine.state not in (logic.TRIGGERED, logic.PENDING) and (armed or engine.state == logic.ARMING):
        parts.append(f'<button class="green" name="do" value="disarm">{esc(_t(hass, "disarm_all"))}</button>')
    if len(zones) > 1 and (can_arm or can_disarm):
        parts.append(f'<div class="z">{esc(_t(hass, "zones"))}</div>')
        for zone in zones:
            on = zone in armed
            if (on and not can_disarm) or (not on and not can_arm):
                continue
            label = _t(hass, "zone_on" if on else "zone_off", zone=runtime.zone_name(zone))
            parts.append(f'<button class="{"red" if on else ""}" name="do" value="zone:{esc(zone)}">{esc(label)}</button>')
    if not can_arm and not can_disarm:
        parts.append(f'<div class="msg err">{esc(_t(hass, "not_now"))}</div>')
    parts.append("</form>")
    window = describe_window(user, hass)
    window = "" if window == tr(hass, "web.always") else f"{esc(window)}<br>"
    parts.append(f'<div class="small">{window}{esc(_t(hass, "foot"))}</div>')
    if remembered:
        parts.append(f'<form method="post"><button name="do" value="forget">{esc(_t(hass, "forget"))}</button></form>')
    # Si aggiorna da sola solo quando non c'è da scrivere il PIN (non cancella quello che si sta scrivendo)
    return _page(hass, _t(hass, "title"), "".join(parts), refresh=remembered)


HEADERS = {"Cache-Control": "no-store", "Referrer-Policy": "no-referrer", "X-Frame-Options": "DENY",
           "X-Content-Type-Options": "nosniff"}


class AlarmWatchPage(HomeAssistantView):
    """GET: la pagina. POST (modulo): esegue il comando e torna alla pagina (niente doppi invii)."""

    url = WATCH_URL
    name = f"{DOMAIN}:watch_page"
    requires_auth = False

    def _lookup(self, request: web.Request, token: str):
        hass = request.app["hass"]
        now = time.time()
        ip = _ip(request)
        if BAD_LINKS.blocked(ip, now):
            return None, web.Response(text=_page(hass, "!", f'<div class="msg err">{html.escape(tr(hass, "web.too_many"))}</div>', False),
                                      content_type="text/html", status=429, headers=HEADERS)
        found = find_link(hass, token)
        if not found:
            BAD_LINKS.add(ip, now)
            return None, web.Response(text=_page(hass, "!", f'<div class="msg err">{html.escape(tr(hass, "web.bad_link"))}</div>', False),
                                      content_type="text/html", status=404, headers=HEADERS)
        return found, None

    async def get(self, request: web.Request, token: str) -> web.Response:
        found, error = self._lookup(request, token)
        if error:
            return error
        rt, user = found
        hass = request.app["hass"]
        remembered = cookie_ok(user, token, request.cookies.get(COOKIE, ""))
        message = request.query.get("m", "")
        text = tr(hass, f"watch.msg_{message}") if message and f"watch.msg_{message}" in _texts() else ""
        return web.Response(text=render(hass, rt, user, remembered, text, request.query.get("e") == "1"),
                            content_type="text/html", headers=HEADERS)

    async def post(self, request: web.Request, token: str) -> web.Response:
        found, error = self._lookup(request, token)
        if error:
            return error
        rt, user = found
        hass = request.app["hass"]
        runtime = rt["alarm"]
        try:
            form = parse_qs((await request.text())[:2000])
        except ValueError:
            form = {}
        do = (form.get("do") or [""])[0]
        pin = (form.get("pin") or [""])[0].strip()
        remember = (form.get("remember") or [""])[0] == "1"
        base = request.path
        response = None

        def back(key: str, err: bool = False) -> web.Response:
            return web.Response(status=303, headers={**HEADERS, "Location": f"{base}?m={quote(key)}{'&e=1' if err else ''}"})

        if do == "forget":
            resp = back("forgotten")
            resp.del_cookie(COOKIE, path=base)
            return resp

        remembered = cookie_ok(user, token, request.cookies.get(COOKIE, ""))
        duress = False
        if not remembered:
            lockouts = rt.setdefault("web_lockouts", {})
            lockout = lockouts.setdefault(user.user_id, PinLockout())
            now = time.time()
            if lockout.locked(now):
                return back("locked", True)
            ok, duress = pin_check(rt, user, pin)
            if not ok:
                lockout.record_failure(now)
                hass.bus.async_fire("rfid_access_denied", {"device_id": rt["device_id"], "reason": "watch_wrong_pin",
                                                            "user_id": user.user_id})
                return back("locked" if lockout.locked(now) else "wrong_pin", True)
            lockout.reset()

        source = tr(hass, "watch.source")
        try:
            if do == "away" or do == "night":
                if logic.alarm_block_reason(user, logic.ACTION_ARM):
                    return back("not_allowed", True)
                await runtime.user_command(user, logic.ACTION_ARM, "night" if do == "night" else "away",
                                           source=source, duress=duress)
                response = back("armed")
            elif do == "disarm":
                if logic.alarm_block_reason(user, logic.ACTION_DISARM):
                    return back("not_allowed", True)
                await runtime.user_command(user, logic.ACTION_DISARM, "away", source=source, duress=duress)
                response = back("disarmed")
            elif do == "silence":
                if logic.alarm_block_reason(user, logic.ACTION_DISARM):
                    return back("not_allowed", True)
                zone = runtime.engine.cause_zone()
                if zone and zone not in logic.user_zones(user, runtime.config.zone_ids()):
                    return back("not_allowed", True)
                user.record_access()
                await runtime.silence(f"{user.user_name} ({source})")
                if duress:
                    await runtime.duress_alarm(user, source)
                response = back("silenced")
            elif do.startswith("zone:"):
                zone = do[5:]
                if zone not in logic.user_zones(user, runtime.config.zone_ids()):
                    return back("not_allowed", True)
                armed = runtime.engine.state != logic.DISARMED and zone in runtime.engine.active_zones
                action = logic.ACTION_DISARM if armed else logic.ACTION_ARM
                if logic.alarm_block_reason(user, action):
                    return back("not_allowed", True)
                await runtime.user_command(user, action, "away", source=source, zones=[zone], duress=duress)
                response = back("disarmed" if armed else "armed")
            else:
                response = back("pin_ok" if remember and not remembered else "nothing")
        except AlarmError as err:
            response = back("blocked" if err.key == "alarm_arm_blocked" else "failed", True)
        if not remembered and remember and not duress:
            # Codice anti-rapina: l'orologio non si ricorda niente (la prossima volta richiede il PIN)
            response.set_cookie(COOKIE, make_cookie(user, token), max_age=REMEMBER_SECONDS, path=base,
                                httponly=True, secure=request.secure, samesite="Lax")
        return response


def _texts():
    from .texts import TEXTS

    return TEXTS["en"]
