"""File degli utenti e dell'allarme: scrittura sicura, copia di riserva e ripristino.

Accanto a `<nome>.json` c'è `<nome>.backup.json`, aggiornato a ogni salvataggio. Serve se:
- il file principale si rovina (corrente che manca durante la scrittura, disco pieno);
- si torna per sbaglio a una versione 1.x, che riscrive il file senza la parte dell'allarme.
"""
from __future__ import annotations

import json
import logging
import os
import threading
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

_LOGGER = logging.getLogger(__name__)

# I salvataggi girano in thread diversi: uno alla volta, altrimenti si rubano il file provvisorio
_LOCK = threading.RLock()

RESTORED_ALARM = "alarm"
RESTORED_FILE = "file"


def backup_path(store_path: Path) -> Path:
    return store_path.with_name(f"{store_path.stem}.backup.json")


def _read(path: Path) -> Optional[Dict[str, Any]]:
    """Contenuto del file, None se manca o è rovinato."""
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def _write(path: Path, text: str):
    """Scrive su un file provvisorio e poi lo scambia: a metà scrittura resta valido quello vecchio."""
    temp = path.with_name(path.name + ".tmp")
    with open(temp, "w") as handle:
        handle.write(text)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temp, path)


def load(store_path: Path) -> Tuple[Optional[Dict[str, Any]], str]:
    """Legge i dati. Restituisce (dati, cosa è stato ripristinato dalla copia: "", "alarm" o "file")."""
    backup = _read(backup_path(store_path))
    if not store_path.exists():
        # Nessun file: tastierino nuovo o tolto di proposito, la copia non si usa.
        return None, ""
    data = _read(store_path)
    if data is None:
        try:
            os.replace(store_path, store_path.with_name(store_path.name + ".corrupt"))
        except OSError as error:
            _LOGGER.warning("Could not set the damaged file aside: %s", error)
        return backup, RESTORED_FILE if backup else ""
    if not data.get("_alarm") and backup and backup.get("_alarm"):
        data["_alarm"] = backup["_alarm"]
        data["_alarm_events"] = backup.get("_alarm_events", [])
        # Lo stato non si riprende: dopo una versione senza allarme si riparte da disinserito.
        old_users = backup.get("users", {})
        for user_id, user in (data.get("users") or {}).items():
            for key, value in old_users.get(user_id, {}).items():
                # Solo i campi che la versione vecchia non conosce: PIN e nomi restano quelli attuali.
                user.setdefault(key, value)
        return data, RESTORED_ALARM
    return data, ""


def save(store_path: Path, data: Dict[str, Any]):
    """Salva i dati e aggiorna la copia di riserva."""
    store_path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(data, indent=2)
    with _LOCK:
        _write(store_path, text)
        save_backup(store_path, data, text)


def save_backup(store_path: Path, data: Dict[str, Any], text: Optional[str] = None):
    """Aggiorna la copia. Una copia con l'allarme non viene mai sostituita da dati senza allarme."""
    path = backup_path(store_path)
    try:
        with _LOCK:
            if not data.get("_alarm") and (_read(path) or {}).get("_alarm"):
                return
            _write(path, text or json.dumps(data, indent=2))
    except OSError as error:  # la copia non deve impedire il salvataggio vero
        _LOGGER.warning("Could not update the backup copy: %s", error)
