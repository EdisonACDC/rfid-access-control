"""Pannello d'allarme del modulo allarme (una entità per tastierino, solo se il modulo è attivo)."""
from __future__ import annotations

import time

import logging

from homeassistant.components.alarm_control_panel import (
    AlarmControlPanelEntity,
    AlarmControlPanelEntityFeature,
    AlarmControlPanelState,
    CodeFormat,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import alarm as logic
from .alarm_runtime import AlarmError, AlarmRuntime
from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

STATE_MAP = {
    logic.DISARMED: AlarmControlPanelState.DISARMED,
    logic.ARMING: AlarmControlPanelState.ARMING,
    logic.ARMED_AWAY: AlarmControlPanelState.ARMED_AWAY,
    logic.ARMED_NIGHT: AlarmControlPanelState.ARMED_NIGHT,
    logic.PENDING: AlarmControlPanelState.PENDING,
    logic.TRIGGERED: AlarmControlPanelState.TRIGGERED,
}


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    rt = hass.data[DOMAIN][entry.entry_id]
    runtime: AlarmRuntime | None = rt.get("alarm")
    if runtime is None:
        return
    entity = RFIDAlarmPanel(runtime, rt["device_id"])
    runtime.entity = entity
    async_add_entities([entity])


# Motivi di blocco dell'utente (stessi valori del sensore): come errore hanno un testo proprio.
USER_BLOCK_REASONS = ("disabled", "not_yet_valid", "expired", "uses_exhausted")


def as_validation_error(error: AlarmError) -> ServiceValidationError:
    key = f"alarm_user_{error.key}" if error.key in USER_BLOCK_REASONS else error.key
    return ServiceValidationError(
        translation_domain=DOMAIN,
        translation_key=key,
        translation_placeholders={k: str(v) for k, v in error.placeholders.items()},
    )


class RFIDAlarmPanel(AlarmControlPanelEntity):
    """Allarme: si inserisce con un tocco, si disinserisce con il PIN di un utente.

    Senza PIN lo disinseriscono solo le automazioni e gli amministratori di Home Assistant.
    """

    _attr_should_poll = False
    _attr_code_format = CodeFormat.NUMBER
    _attr_code_arm_required = False
    _attr_supported_features = (
        AlarmControlPanelEntityFeature.ARM_AWAY
        | AlarmControlPanelEntityFeature.ARM_NIGHT
        | AlarmControlPanelEntityFeature.TRIGGER
    )
    _attr_icon = "mdi:shield-home"

    def __init__(self, runtime: AlarmRuntime, device_id: str):
        self.runtime = runtime
        self._attr_name = f"Allarme {device_id}"
        self._attr_unique_id = f"rfid_access_control_{device_id}_alarm"


    @property
    def alarm_state(self) -> AlarmControlPanelState | None:
        return STATE_MAP.get(self.runtime.engine.state, AlarmControlPanelState.DISARMED)

    @property
    def changed_by(self) -> str | None:
        return self.runtime.engine.changed_by or None

    @property
    def extra_state_attributes(self):
        rt = self.runtime
        cfg = rt.config
        engine = rt.engine
        states = rt._states()
        seen = rt._seen()
        states_all = {
            e: (self.hass.states.get(e).state if self.hass.states.get(e) else None)
            for c in cfg.cameras for e in (c.person_entity, c.camera_entity) if e
        }
        return {
            "device_id": rt.rt["device_id"],
            "mode": engine.mode,
            "active_zones": list(engine.active_zones),
            "triggered_by": engine.triggered_by,
            "zones": cfg.settings.zones,
            "night_zones": cfg.settings.night_zones,
            "open_sensors": rt.last_open,
            "patrol_problems": rt.patrol_problems,
            "sensors": [
                {
                    "entity_id": s.entity_id, "name": rt._name(s.entity_id), "zone": s.zone, "kind": s.kind,
                    "modes": s.modes, "entry_delay": s.entry_delay, "trigger_on_close": s.trigger_on_close,
                    "confirm": s.confirm, "bypassed": s.entity_id in engine.bypassed,
                    "state": states.get(s.entity_id), "last_seen": seen.get(s.entity_id),
                }
                for s in cfg.sensors
            ],
            "cameras": [
                {"person_entity": c.person_entity, "camera_entity": c.camera_entity, "name": rt._name(c.person_entity),
                 "zone": c.zone, "modes": c.modes, "hint": c.hint,
                 "state": states_all.get(c.person_entity), "camera_state": states_all.get(c.camera_entity)}
                for c in cfg.cameras
            ],
            # Fine del tempo di uscita / di ingresso (secondi Unix): la card mostra il conto alla rovescia.
            "exit_until": round(engine.arming_until, 1) if engine.state == logic.ARMING else None,
            "exit_total": engine.exit_total if engine.state == logic.ARMING else 0,
            "max_exit_delay": logic.MAX_EXIT_DELAY,
            "entry_until": round(engine.pending_until, 1) if engine.state == logic.PENDING else None,
            # Zone appena aggiunte ad allarme inserito, con la fine del loro tempo di uscita
            "zone_exit": {z: round(t, 1) for z, t in engine.zone_exit.items()},
            "exit_delay": cfg.settings.exit_delay,
            "notify_targets": list(cfg.settings.notify),
            "phones": list(getattr(self.runtime, "phones_cache", [])),
            # Funzioni da centrale (card: "Funzioni della centrale")
            "options": {
                "duress": cfg.settings.duress, "arm_check": cfg.settings.arm_check,
                "battery_low": cfg.settings.battery_low, "persons": cfg.settings.persons,
                "remind_away": cfg.settings.remind_away, "auto_arm_time": cfg.settings.auto_arm_time,
                "auto_arm_mode": cfg.settings.auto_arm_mode, "auto_arm_days": cfg.settings.auto_arm_days,
                "confirm_window": cfg.settings.confirm_window, "entry_beep": cfg.settings.entry_beep,
                "chime": cfg.settings.chime, "beep_sirens": cfg.settings.beep_sirens, "sirens": cfg.settings.sirens,
                "lights": cfg.settings.lights, "covers": cfg.settings.covers,
                "lights_off_on_disarm": cfg.settings.lights_off_on_disarm,
                "ai_frames": cfg.settings.ai_frames, "courier_quiet": cfg.settings.courier_quiet,
            },
            "bypassed": list(engine.bypassed),
            "test_until": round(engine.test_until, 1) if engine.testing(time.time()) else None,
            "test_seen": list(engine.test_seen) if engine.testing(time.time()) else [],
            "entry_delay": cfg.settings.entry_delay,
            "ai_task_entity": cfg.settings.ai_task_entity,
            "last_ai": rt.last_ai,
            # Registro: gli ultimi 30 eventi (ora, titolo, testo, tipo)
            "events": rt.events[:30],
            "locked_out": rt.lockout.locked(),
        }

    async def _without_code_allowed(self) -> bool:
        """Disinserire senza PIN: automazioni (nessun utente) e amministratori di Home Assistant."""
        context = getattr(self, "_context", None)
        user_id = getattr(context, "user_id", None)
        if not user_id:
            return True
        user = await self.hass.auth.async_get_user(user_id)
        return bool(user and user.is_admin)

    async def _who(self) -> str:
        context = getattr(self, "_context", None)
        user_id = getattr(context, "user_id", None)
        if user_id:
            user = await self.hass.auth.async_get_user(user_id)
            if user:
                return user.name or "Home Assistant"
        return "automazione"

    async def _command(self, code: str | None, action: str, mode: str = logic.MODE_AWAY):
        try:
            if code:
                await self.runtime.code_command(code, action, mode, source="")
                return
            # Inserire non richiede il PIN (parte il tempo di uscita); disinserire sì,
            # tranne per automazioni e amministratori di Home Assistant.
            if action == logic.ACTION_DISARM and not await self._without_code_allowed():
                raise AlarmError("alarm_code_required")
            who = await self._who()
            if action == logic.ACTION_DISARM:
                await self.runtime.disarm(who)
            else:
                context = getattr(self, "_context", None)
                phones = self.runtime.phones_for_ha_user(getattr(context, "user_id", None))
                await self.runtime.arm(mode, who, notify=phones)
        except AlarmError as error:
            raise as_validation_error(error) from error

    async def async_alarm_disarm(self, code: str | None = None) -> None:
        await self._command(code, logic.ACTION_DISARM)

    async def async_alarm_arm_away(self, code: str | None = None) -> None:
        await self._command(code, logic.ACTION_ARM, logic.MODE_AWAY)

    async def async_alarm_arm_night(self, code: str | None = None) -> None:
        await self._command(code, logic.ACTION_ARM, logic.MODE_NIGHT)

    async def async_alarm_trigger(self, code: str | None = None) -> None:
        """Scatto manuale (panico): funziona sempre, anche ad allarme disinserito."""
        who = await self._who()
        self.runtime.engine.trigger("manual", 0)
        await self.runtime._save_state()
        self.async_write_ha_state()
        await self.runtime._alarm_triggered(f"Allarme attivato a mano da {who}", "manual")
