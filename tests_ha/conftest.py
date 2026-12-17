"""Tests on a real Home Assistant (pytest-homeassistant-custom-component)."""
import pathlib
import shutil
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import custom_components  # noqa: E402,F401  (so Home Assistant finds this integration)


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    yield


@pytest.fixture(autouse=True)
def clean_keypad_files(hass):
    shutil.rmtree(hass.config.path("rfid_access_control"), ignore_errors=True)
    yield


@pytest.fixture
def expected_lingering_timers() -> bool:
    """The MQTT mock leaves its periodic timer running after each test."""
    return True


@pytest.fixture(autouse=True)
def italian_home_assistant(hass, request):
    """I test controllano i testi italiani; quelli multilingua scelgono la lingua da soli."""
    if "language" not in request.node.name:
        hass.config.language = "it"
    yield
