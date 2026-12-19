"""Pulsanti dell'allarme, creati da soli: per l'app Home Assistant dell'orologio, i widget e la dashboard.

Un dispositivo "Allarme" (con la sua area) contiene: Fuori casa, Notte, Disinserisci, Ferma sirena
e un pulsante per ogni zona (inserisce la zona se è spenta, la disinserisce se è inserita).
Le zone sono seguite da sole: una zona nuova aggiunge il suo pulsante, una zona tolta lo toglie.

Chi può premerli (senza PIN: il telefono o l'orologio è già bloccato col suo codice):
- un amministratore di Home Assistant, e le automazioni: come il servizio alarm_zones;
- un utente semplice di Home Assistant solo se è collegato a un utente dell'allarme
  (uno dei suoi telefoni riceve le notifiche di quell'utente, oppure ha lo stesso nome):
  valgono i permessi, le zone, i giorni e gli orari di quell'utente;
- gli ospiti usano la web app (non hanno Home Assistant).
"""
from __future__ import annotations

import logging
from typing import Dict, Optional

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import alarm as logic
from .alarm_runtime import AlarmError, AlarmRuntime
from .const import DOMAIN
from .texts import tr

_LOGGER = logging.getLogger(__name__)

FIXED = {
    "away": "mdi:shield-lock",
    "night": "mdi:shield-moon",
    "disarm": "mdi:shield-off",
    "silence": "mdi:volume-off",
}


def device_info(hass, device_id: str) -> DeviceInfo:
    """Il dispositivo dei pulsanti (l'area "Allarme" gli viene data dopo, vedi _put_in_area)."""
    name = tr(hass, "button.area")
    return DeviceInfo(identifiers={(DOMAIN, f"{device_id}_alarm")}, name=f"{name} {device_id}",
                      manufacturer="RFID Access & Alarm", model="Alarm")


@callback
def _put_in_area(hass, device_id: str):
    """La prima volta mette il dispositivo nell'area "Allarme" (creata se non c'è).

    Si fa dopo aver registrato i pulsanti: così i loro nomi (button.allarme_casa_fuori_casa)
    non prendono anche il nome dell'area. Se poi l'utente sposta il dispositivo, resta dove l'ha messo.
    """
    from homeassistant.helpers import area_registry as ar, device_registry as dr

    devices = dr.async_get(hass)
    device = devices.async_get_device(identifiers={(DOMAIN, f"{device_id}_alarm")})
    if device is None or device.area_id:
        return
    area = ar.async_get(hass).async_get_or_create(tr(hass, "button.area"))
    devices.async_update_device(device.id, area_id=area.id)


def _error(key: str, **placeholders) -> HomeAssistantError:
    return HomeAssistantError(translation_domain=DOMAIN, translation_key=key,
                              translation_placeholders={k: str(v) for k, v in placeholders.items()})


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    rt = hass.data[DOMAIN][entry.entry_id]
    runtime: Optional[AlarmRuntime] = rt.get("alarm")
    if runtime is None:
        return
    device_id = rt["device_id"]
    fixed = [AlarmButton(runtime, device_id, key) for key in FIXED]
    zones: Dict[str, AlarmButton] = {}

    @callback
    def sync():
        """Aggiunge i pulsanti delle zone nuove, toglie quelli delle zone cancellate, aggiorna nomi e icone."""
        current = runtime.config.zone_ids()
        new = []
        for zone in current:
            if zone not in zones:
                zones[zone] = AlarmButton(runtime, device_id, "zone", zone)
                new.append(zones[zone])
        if new:
            async_add_entities(new)
        registry = er.async_get(hass)
        for zone in [z for z in zones if z not in current]:
            button = zones.pop(zone)
            entity_id = registry.async_get_entity_id("button", DOMAIN, button.unique_id)
            if entity_id:
                registry.async_remove(entity_id)
        for button in [*fixed, *zones.values()]:
            if button.hass is not None:
                button.refresh()

    first_time = er.async_get(hass).async_get_entity_id("button", DOMAIN, fixed[0].unique_id) is None
    if first_time:
        # Prima di aggiungerli: Home Assistant può aggiungerli subito (eager task)
        fixed[0].on_added = lambda: _put_in_area(hass, device_id)
    async_add_entities(fixed)
    sync()
    runtime.listeners.append(sync)


class AlarmButton(ButtonEntity):
    """Un tocco: inserisce, disinserisce, ferma la sirena o cambia una zona."""

    _attr_should_poll = False
    _attr_has_entity_name = True

    def __init__(self, runtime: AlarmRuntime, device_id: str, key: str, zone: str = ""):
        self.runtime = runtime
        self.key = key
        self.zone = zone
        self._attr_unique_id = f"rfid_access_control_{device_id}_button_{'zone_' + zone if zone else key}"
        self._attr_device_info = device_info(runtime.hass, device_id)
        self._set_look()
        # Nome dell'entità fisso (button.allarme_casa_garage): le versioni nuove di Home Assistant
        # altrimenti ci metterebbero davanti anche il nome dell'area
        from homeassistant.util import slugify

        self.entity_id = f"button.{slugify(f'{tr(runtime.hass, 'button.area')} {device_id} {self._attr_name}')}"

    on_added = None

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        if self.on_added is not None:
            self.on_added()
            self.on_added = None

    def _set_look(self):
        hass = self.runtime.hass
        if self.key == "zone":
            self._attr_name = self.runtime.zone_name(self.zone)
            engine = self.runtime.engine
            on = engine.state != logic.DISARMED and self.zone in engine.active_zones
            self._attr_icon = "mdi:shield-lock" if on else "mdi:shield-outline"
        else:
            self._attr_name = tr(hass, f"button.{self.key}")
            self._attr_icon = FIXED[self.key]

    @callback
    def refresh(self):
        old = (self._attr_name, self._attr_icon)
        self._set_look()
        if (self._attr_name, self._attr_icon) != old:
            self.async_write_ha_state()

    @property
    def extra_state_attributes(self):
        if self.key != "zone":
            return {"action": self.key}
        engine = self.runtime.engine
        return {"action": "zone", "zone": self.zone,
                "armed": engine.state != logic.DISARMED and self.zone in engine.active_zones}

    async def async_press(self) -> None:
        context = self._context
        user_id = getattr(context, "user_id", None)
        ha_user = await self.hass.auth.async_get_user(user_id) if user_id else None
        runtime = self.runtime
        engine = runtime.engine
        action, zones, mode = self._what()
        try:
            if ha_user is None or ha_user.is_admin:
                await self._as_admin(ha_user, action, zones, mode)
                return
            user = runtime.alarm_user_for_ha_user(user_id, ha_user.name)
            if user is None:
                raise _error("button_not_linked", name=ha_user.name)
            check = logic.ACTION_DISARM if action in (logic.ACTION_DISARM, "silence") else logic.ACTION_ARM
            reason = logic.alarm_block_reason(user, check)
            if reason:
                key = f"alarm_user_{reason}" if reason in ("disabled", "not_yet_valid", "expired", "uses_exhausted") else reason
                raise _error(key)
            source = tr(self.hass, "watch.source")
            if action == "silence":
                zone = engine.cause_zone()
                if zone and zone not in logic.user_zones(user, runtime.config.zone_ids()):
                    raise AlarmError("alarm_zone_not_allowed")
                user.record_access()
                await runtime.silence(f"{user.user_name} ({source})")
                return
            if zones and zones[0] not in logic.user_zones(user, runtime.config.zone_ids()):
                raise AlarmError("alarm_zone_not_allowed")
            await runtime.user_command(user, action, mode, source=source, zones=zones or None)
        except AlarmError as error:
            key = f"alarm_user_{error.key}" if error.key in ("disabled", "not_yet_valid", "expired", "uses_exhausted") else error.key
            raise _error(key, **error.placeholders) from error

    def _what(self):
        """(azione, zone, modalità) del pulsante, guardando lo stato di adesso per le zone."""
        engine = self.runtime.engine
        if self.key == "zone":
            on = engine.state != logic.DISARMED and self.zone in engine.active_zones
            return (logic.ACTION_DISARM if on else logic.ACTION_ARM), [self.zone], logic.MODE_AWAY
        if self.key == "night":
            return logic.ACTION_ARM, [], logic.MODE_NIGHT
        if self.key == "disarm":
            return logic.ACTION_DISARM, [], logic.MODE_AWAY
        if self.key == "silence":
            return "silence", [], logic.MODE_AWAY
        return logic.ACTION_ARM, [], logic.MODE_AWAY

    async def _as_admin(self, ha_user, action, zones, mode):
        """Amministratori e automazioni: come il servizio alarm_zones (e alarm_stop_siren), senza PIN."""
        runtime = self.runtime
        data = {"device_id": runtime.rt["device_id"]}
        if action == "silence":
            await self.hass.services.async_call(DOMAIN, "alarm_stop_siren", data, blocking=True, context=self._context)
            return
        data.update({"action": action, "mode": mode})
        if zones:
            data["zones"] = zones
        elif action == logic.ACTION_DISARM:
            data["zones"] = runtime.config.zone_ids()
        await self.hass.services.async_call(DOMAIN, "alarm_zones", data, blocking=True, context=self._context)
