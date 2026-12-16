"""Traduzioni: ogni errore del codice ha il suo testo in tutte le lingue.

Gli errori dei servizi non portano più testo nel codice Python: portano una translation_key
che Home Assistant traduce con la sezione "exceptions" dei file in translations/.
"""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "rfid_access_control"
LANGUAGES = ("en", "it", "de")

# Motivi per cui un utente non può accedere: sono valori del sensore, non errori da tradurre.
ACCESS_BLOCK_REASONS = {"disabled", "not_yet_valid", "expired", "uses_exhausted"}


def code_error_keys():
    init = (PKG / "__init__.py").read_text(encoding="utf-8")
    models = (PKG / "models.py").read_text(encoding="utf-8")
    keys = set(re.findall(r'_err\("([a-z_]+)"', init))
    keys |= set(re.findall(r'translation_key="([a-z_]+)"', init))
    # Costruite con f-string in _require_valid: admin_pin_not_set, operator_pin_wrong, ...
    for who in ("admin", "operator"):
        keys |= {f"{who}_pin_not_set", f"{who}_pin_wrong"}
    # Messaggi di validazione che models.py restituisce o solleva.
    keys |= set(re.findall(r'return "([a-z_]+)"', models)) - ACCESS_BLOCK_REASONS - {""}
    keys |= set(re.findall(r'ValueError\("([a-z_]+)"\)', models))
    # Modulo allarme: errori di alarm.py e alarm_runtime.py (AlarmError) e motivi di blocco.
    alarm = (PKG / "alarm.py").read_text(encoding="utf-8")
    runtime = (PKG / "alarm_runtime.py").read_text(encoding="utf-8")
    panel = (PKG / "alarm_control_panel.py").read_text(encoding="utf-8")
    keys |= set(re.findall(r'return "(alarm_[a-z_]+)"', alarm))
    keys |= set(re.findall(r'ValueError\("([a-z_]+)"\)', alarm))
    keys |= set(re.findall(r'AlarmError\("([a-z_]+)"', runtime + panel))
    keys |= {f"alarm_user_{reason}" for reason in ACCESS_BLOCK_REASONS}
    return keys


class TranslationKeysTest(unittest.TestCase):
    def load(self, lang):
        return json.loads((PKG / "translations" / f"{lang}.json").read_text(encoding="utf-8"))

    def test_every_error_key_used_in_code_has_a_translation_in_every_language(self):
        keys = code_error_keys()
        self.assertTrue(keys, "nessuna chiave trovata nel codice: il controllo non serve a nulla")
        for lang in LANGUAGES:
            exceptions = self.load(lang).get("exceptions", {})
            missing = sorted(key for key in keys if key not in exceptions)
            self.assertEqual(missing, [], f"chiavi senza testo in {lang}.json")

    def test_strings_json_matches_english(self):
        english = (PKG / "translations" / "en.json").read_text(encoding="utf-8")
        strings = (PKG / "strings.json").read_text(encoding="utf-8")
        self.assertEqual(json.loads(strings), json.loads(english))

    def test_all_languages_have_the_same_keys(self):
        def flat(data, prefix=""):
            out = set()
            for key, value in data.items():
                path = f"{prefix}{key}"
                out |= flat(value, path + ".") if isinstance(value, dict) else {path}
            return out

        reference = flat(self.load("en"))
        for lang in ("it", "de"):
            self.assertEqual(flat(self.load(lang)), reference, f"chiavi diverse in {lang}.json")

    def test_no_italian_error_text_left_in_python(self):
        init = (PKG / "__init__.py").read_text(encoding="utf-8")
        models = (PKG / "models.py").read_text(encoding="utf-8")
        for name, text in (("__init__.py", init), ("models.py", models)):
            for line in text.splitlines():
                if "raise HomeAssistantError(" in line or "ValueError(" in line:
                    self.assertNotRegex(line, r'"[^"]*\b(non|della|devono|deve|già|Inserisci|Il|La)\b',
                                        f"testo italiano in {name}: {line.strip()}")


class CardI18nTest(unittest.TestCase):
    """Esegue tests/card_i18n_test.js con node (se presente)."""

    def test_card_texts_and_languages_with_node(self):
        import os
        import shutil
        import subprocess

        node = os.environ.get("NODE_BIN") or shutil.which("node")
        if not node:
            self.skipTest("node non disponibile")
        card = PKG / "www" / "rfid-access-control-card.js"
        script = ROOT / "tests" / "card_i18n_test.js"
        result = subprocess.run([node, str(script), str(card)], capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()


class AlarmTextsTest(unittest.TestCase):
    """Notifiche e web app: tutte le lingue hanno gli stessi testi e gli stessi segnaposto."""

    def test_same_keys_and_placeholders(self):
        import importlib.util
        import re
        import pathlib

        path = pathlib.Path(__file__).resolve().parents[1] / "custom_components" / "rfid_access_control" / "texts.py"
        spec = importlib.util.spec_from_file_location("rfid_texts", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        en = mod.TEXTS["en"]
        for lang, table in mod.TEXTS.items():
            self.assertEqual(set(table), set(en), f"chiavi diverse in {lang}")
            for key, text in table.items():
                self.assertEqual(set(re.findall(r"{(\w+)}", text)), set(re.findall(r"{(\w+)}", en[key])), f"{lang}:{key}")
            self.assertEqual(len(table["web.days"].split(",")), 7)

    def test_web_app_dictionary_has_same_keys(self):
        import json
        import pathlib
        import re

        html = (pathlib.Path(__file__).resolve().parents[1] / "custom_components" / "rfid_access_control"
                / "www" / "alarm-app.html").read_text(encoding="utf-8")
        data = json.loads(re.search(r"var I18N = (\{.*?\});\n", html, re.S).group(1))
        for lang in ("en", "de"):
            self.assertEqual(set(data[lang]), set(data["it"]), lang)
        for key in re.findall(r'T\("(\w+)"', html) + re.findall(r'data-t="(\w+)"', html):
            self.assertIn(key, data["it"], key)
