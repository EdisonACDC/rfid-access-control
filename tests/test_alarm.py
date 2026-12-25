"""Test del modulo allarme (alarm.py), senza Home Assistant."""
import importlib
import sys
import types
import unittest
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG_DIR = ROOT / "custom_components" / "rfid_access_control"

if "rfid_pkg" not in sys.modules:
    pkg = types.ModuleType("rfid_pkg")
    pkg.__path__ = [str(PKG_DIR)]
    sys.modules["rfid_pkg"] = pkg
alarm = importlib.import_module("rfid_pkg.alarm")
models = importlib.import_module("rfid_pkg.models")

GARAGE_DOOR = "binary_sensor.portone_garage"
FRONT_DOOR = "binary_sensor.portoncino"
KITCHEN = "binary_sensor.finestra_cucina"
LIVING_PIR = "binary_sensor.volumetrico_soggiorno"
CAMERA = "binary_sensor.ingresso_persona"


def make_config(**settings):
    return alarm.AlarmConfig.from_dict({
        "settings": {"exit_delay": 60, "entry_delay": 30, **settings},
        "sensors": [
            {"entity_id": GARAGE_DOOR, "zone": "garage", "entry_delay": True},
            {"entity_id": FRONT_DOOR, "zone": "piano_terra", "entry_delay": True},
            {"entity_id": KITCHEN, "zone": "piano_terra"},
            {"entity_id": LIVING_PIR, "zone": "piano_terra", "kind": "motion"},
        ],
        "cameras": [{"person_entity": CAMERA, "camera_entity": "camera.ingresso", "zone": "esterno"}],
    })


def armed_engine(mode="away", **settings):
    engine = alarm.AlarmEngine(make_config(**settings))
    engine.arm(mode, now=0)
    engine.tick(100)
    return engine


class ArmingTest(unittest.TestCase):
    def test_exit_delay_then_armed(self):
        engine = alarm.AlarmEngine(make_config())
        engine.arm("away", now=0, by="Paolo")
        self.assertEqual(engine.state, alarm.ARMING)
        self.assertEqual(engine.tick(30), "")
        self.assertEqual(engine.tick(60), "armed")
        self.assertEqual(engine.state, alarm.ARMED_AWAY)
        self.assertEqual(engine.active_zones, ["garage", "piano_terra", "esterno"])
        self.assertEqual(engine.changed_by, "Paolo")

    def test_sensors_ignored_while_leaving(self):
        engine = alarm.AlarmEngine(make_config())
        engine.arm("away", now=0)
        self.assertEqual(engine.sensor_event(LIVING_PIR, "off", "on", 10).action, "ignore")
        self.assertEqual(engine.state, alarm.ARMING)

    def test_no_exit_delay(self):
        engine = alarm.AlarmEngine(make_config(exit_delay=0))
        engine.arm("night", now=0)
        self.assertEqual(engine.state, alarm.ARMED_NIGHT)

    def test_chosen_delay_and_now(self):
        engine = alarm.AlarmEngine(make_config())
        engine.arm("away", now=0, by="Paolo", seconds=150, notify=["notify.mobile_app_iphone_paolo"])
        self.assertEqual(engine.state, alarm.ARMING)
        self.assertEqual(engine.exit_total, 150)
        self.assertEqual(engine.arming_notify, ["notify.mobile_app_iphone_paolo"])
        self.assertEqual(engine.tick(149), "")
        self.assertEqual(engine.tick(150), "armed")
        self.assertEqual(engine.exit_total, 0)
        now = alarm.AlarmEngine(make_config())
        now.arm("night", now=0, seconds=0)
        self.assertEqual(now.state, alarm.ARMED_NIGHT)

    def test_delay_never_over_five_minutes(self):
        engine = alarm.AlarmEngine(make_config())
        engine.arm("away", now=0, seconds=9999)
        self.assertEqual(engine.arming_until, 300)
        self.assertEqual(alarm.MAX_EXIT_DELAY, 300)

    def test_added_zone_uses_chosen_delay(self):
        engine = alarm.AlarmEngine(make_config())
        engine.arm("away", now=0, zones=["piano_terra"], seconds=0)
        engine.arm("away", now=10, zones=["garage"], seconds=120)
        self.assertEqual(engine.zone_exit["garage"], 130)

    def test_bad_mode(self):
        with self.assertRaises(ValueError):
            alarm.AlarmEngine(make_config()).arm("vacanza", now=0)


class SensorTest(unittest.TestCase):
    def test_window_opening_triggers(self):
        engine = armed_engine()
        decision = engine.sensor_event(KITCHEN, "off", "on", 200)
        self.assertEqual((decision.action, decision.reason), ("trigger", "opened"))
        self.assertEqual(engine.state, alarm.TRIGGERED)

    def test_window_open_at_arming_then_closed_triggers(self):
        """La finestra era già aperta: chiudendola ad allarme inserito scatta."""
        engine = armed_engine()
        decision = engine.sensor_event(KITCHEN, "on", "off", 200)
        self.assertEqual((decision.action, decision.reason), ("trigger", "closed"))

    def test_close_without_rule_is_ignored(self):
        config = make_config()
        config.sensor(KITCHEN).trigger_on_close = False
        engine = alarm.AlarmEngine(config)
        engine.arm("away", now=0, delay=False)
        self.assertEqual(engine.sensor_event(KITCHEN, "on", "off", 5).action, "ignore")
        self.assertEqual(engine.state, alarm.ARMED_AWAY)

    def test_entry_delay_then_trigger(self):
        engine = armed_engine()
        decision = engine.sensor_event(FRONT_DOOR, "off", "on", 200)
        self.assertEqual(decision.action, "pending")
        self.assertEqual(engine.state, alarm.PENDING)
        self.assertEqual(engine.tick(220), "")
        self.assertEqual(engine.tick(230), "triggered")

    def test_entry_delay_disarm_in_time(self):
        engine = armed_engine()
        engine.sensor_event(FRONT_DOOR, "off", "on", 200)
        self.assertTrue(engine.disarm(210, by="Sara"))
        self.assertEqual(engine.state, alarm.DISARMED)
        self.assertEqual(engine.tick(300), "")

    def test_other_sensor_during_entry_delay_triggers_now(self):
        engine = armed_engine()
        engine.sensor_event(FRONT_DOOR, "off", "on", 200)
        self.assertEqual(engine.sensor_event(LIVING_PIR, "off", "on", 205).action, "trigger")

    def test_motion_excluded_at_night(self):
        engine = armed_engine("night")
        self.assertEqual(engine.sensor_event(LIVING_PIR, "off", "on", 200).action, "ignore")
        self.assertEqual(engine.sensor_event(KITCHEN, "off", "on", 200).action, "trigger")

    def test_sensor_disappearing_warns(self):
        engine = armed_engine()
        decision = engine.sensor_event(KITCHEN, "off", "unavailable", 200)
        self.assertEqual((decision.action, decision.reason), ("warn", "sensor_missing"))
        self.assertEqual(engine.state, alarm.ARMED_AWAY)
        # Quando ritorna non è un'apertura
        self.assertEqual(engine.sensor_event(KITCHEN, "unavailable", "on", 210).action, "ignore")

    def test_disarmed_ignores_everything(self):
        engine = alarm.AlarmEngine(make_config())
        self.assertEqual(engine.sensor_event(KITCHEN, "off", "on", 1).action, "ignore")

    def test_unknown_sensor(self):
        self.assertEqual(armed_engine().sensor_event("binary_sensor.altro", "off", "on", 1).action, "ignore")


class ZoneTest(unittest.TestCase):
    def test_guest_disarms_only_garage(self):
        engine = armed_engine()
        self.assertFalse(engine.disarm(200, zones=["garage"], by="Mario"))
        self.assertEqual(engine.state, alarm.ARMED_AWAY)
        self.assertNotIn("garage", engine.active_zones)
        self.assertEqual(engine.sensor_event(GARAGE_DOOR, "off", "on", 210).action, "ignore")
        self.assertEqual(engine.sensor_event(KITCHEN, "off", "on", 210).action, "trigger")

    def test_guest_stops_pending_of_his_zone(self):
        engine = armed_engine()
        engine.sensor_event(GARAGE_DOOR, "off", "on", 200)
        engine.disarm(210, zones=["garage"], by="Mario")
        self.assertEqual(engine.state, alarm.ARMED_AWAY)
        self.assertEqual(engine.tick(400), "")

    def test_guest_cannot_stop_other_zone(self):
        engine = armed_engine()
        engine.sensor_event(FRONT_DOOR, "off", "on", 200)
        engine.disarm(210, zones=["garage"], by="Mario")
        self.assertEqual(engine.state, alarm.PENDING)

    def test_guest_rearms_garage(self):
        engine = armed_engine()
        engine.disarm(200, zones=["garage"])
        engine.arm("away", now=300, zones=["garage"])
        self.assertIn("garage", engine.active_zones)
        self.assertEqual(engine.state, alarm.ARMED_AWAY)

    def test_rearmed_zone_has_its_own_exit_time(self):
        """L'ospite rimette il garage ed esce dal portone: niente allarme durante la sua uscita."""
        engine = armed_engine()
        engine.disarm(200, zones=["garage"])
        engine.arm("away", now=300, zones=["garage"])
        self.assertEqual(engine.sensor_event(GARAGE_DOOR, "off", "on", 330).action, "ignore")
        self.assertEqual(engine.sensor_event(GARAGE_DOOR, "on", "off", 340).action, "ignore")
        # Le altre zone restano protette anche intanto
        self.assertEqual(engine.sensor_event(KITCHEN, "off", "on", 330).action, "trigger")

    def test_rearmed_zone_protected_after_exit_time(self):
        engine = armed_engine()
        engine.disarm(200, zones=["garage"])
        engine.arm("away", now=300, zones=["garage"])
        self.assertEqual(engine.sensor_event(GARAGE_DOOR, "off", "on", 400).action, "pending")

    def test_disarming_last_zone_disarms_all(self):
        engine = alarm.AlarmEngine(make_config())
        engine.arm("away", now=0, zones=["garage"], delay=False)
        self.assertTrue(engine.disarm(10, zones=["garage"]))
        self.assertEqual(engine.state, alarm.DISARMED)

    def test_night_zones(self):
        config = make_config(night_zones=["garage", "esterno"])
        self.assertEqual(config.zones_for_mode("night"), ["garage", "esterno"])
        self.assertEqual(config.zones_for_mode("away"), ["garage", "piano_terra", "esterno"])

    def test_camera_applies(self):
        engine = alarm.AlarmEngine(make_config())
        self.assertIsNone(engine.camera_applies(CAMERA))
        engine.arm("away", now=0, delay=False)
        self.assertIsNotNone(engine.camera_applies(CAMERA))
        engine.disarm(1, zones=["esterno"])
        self.assertIsNone(engine.camera_applies(CAMERA))


class SilenceTest(unittest.TestCase):
    def test_silence_keeps_guarding(self):
        engine = armed_engine()
        engine.sensor_event(KITCHEN, "off", "on", 200)
        self.assertEqual(engine.cause_zone(), "piano_terra")
        self.assertTrue(engine.silence())
        self.assertEqual(engine.state, alarm.ARMED_AWAY)
        self.assertEqual(engine.active_zones, ["garage", "piano_terra", "esterno"])
        # Un'altra intrusione fa scattare di nuovo
        self.assertEqual(engine.sensor_event(LIVING_PIR, "off", "on", 260).action, "trigger")

    def test_silence_manual_panic_when_disarmed(self):
        engine = alarm.AlarmEngine(make_config())
        engine.trigger("manual", 10)
        self.assertFalse(engine.silence())
        self.assertEqual(engine.state, alarm.DISARMED)


class RestoreTest(unittest.TestCase):
    def test_restore_after_restart(self):
        engine = armed_engine()
        engine.sensor_event(FRONT_DOOR, "off", "on", 200)
        saved = engine.snapshot()
        again = alarm.AlarmEngine(make_config())
        again.restore(saved)
        self.assertEqual(again.state, alarm.TRIGGERED)
        again.restore({"state": "arming", "mode": "night", "active_zones": ["garage"]})
        self.assertEqual(again.state, alarm.ARMED_NIGHT)
        again.restore({})
        self.assertEqual(again.state, alarm.DISARMED)


class RestartTest(unittest.TestCase):
    def snap_after(self, change):
        engine = armed_engine()
        engine.remember(KITCHEN, "off")
        engine.remember(FRONT_DOOR, "off")
        change(engine)
        return engine.snapshot()

    def test_door_opened_while_home_assistant_was_off(self):
        saved = self.snap_after(lambda e: None)
        again = alarm.AlarmEngine(make_config())
        again.restore(saved, now=500)
        self.assertEqual(again.state, alarm.ARMED_AWAY)
        decisions = again.restart_check({KITCHEN: "on", FRONT_DOOR: "off"}, now=500)
        self.assertEqual([(d.action, d.sensor) for d in decisions], [("trigger", KITCHEN)])
        self.assertEqual(again.state, alarm.TRIGGERED)

    def test_front_door_gets_entry_delay_after_restart(self):
        again = alarm.AlarmEngine(make_config())
        again.restore(self.snap_after(lambda e: None), now=500)
        decisions = again.restart_check({KITCHEN: "off", FRONT_DOOR: "on"}, now=500)
        self.assertEqual(decisions[0].action, "pending")

    def test_nothing_changed_and_missing_sensor(self):
        again = alarm.AlarmEngine(make_config())
        again.restore(self.snap_after(lambda e: None), now=500)
        self.assertEqual(again.restart_check({KITCHEN: "off", FRONT_DOOR: "unavailable"}, now=500), [])
        self.assertEqual(again.state, alarm.ARMED_AWAY)

    def test_pending_continues_or_becomes_alarm(self):
        saved = self.snap_after(lambda e: e.sensor_event(FRONT_DOOR, "off", "on", 200))
        again = alarm.AlarmEngine(make_config())
        again.restore(saved, now=205)
        self.assertEqual(again.state, alarm.PENDING)
        self.assertFalse(again.restored_alarm)
        again.restore(saved, now=400)
        self.assertEqual(again.state, alarm.TRIGGERED)
        self.assertTrue(again.restored_alarm)

    def test_triggered_and_silenced_survive(self):
        def fire(e):
            e.sensor_event(KITCHEN, "off", "on", 200)
            e.silenced = True
        again = alarm.AlarmEngine(make_config())
        again.restore(self.snap_after(fire), now=300)
        self.assertEqual(again.state, alarm.TRIGGERED)
        self.assertTrue(again.restored_alarm)
        self.assertTrue(again.silenced)
        self.assertEqual(again.triggered_at, 200)

    def test_disarm_clears_flags(self):
        engine = armed_engine()
        engine.sensor_event(KITCHEN, "off", "on", 200)
        engine.silenced = True
        engine.disarm(210)
        self.assertFalse(engine.silenced)
        self.assertEqual(engine.triggered_at, 0)

    def test_remember(self):
        engine = alarm.AlarmEngine(make_config())
        self.assertTrue(engine.remember(KITCHEN, "on"))
        self.assertFalse(engine.remember(KITCHEN, "on"))
        self.assertFalse(engine.remember(KITCHEN, "unavailable"))
        self.assertEqual(engine.contacts[KITCHEN], "on")


def guest(**kw):
    base = dict(user_id="mario", user_name="Mario", pin="2580", rfid="", alarm_arm=True, alarm_disarm=True,
                alarm_zones=["garage"], alarm_days=[1], alarm_time_from="09:00", alarm_time_to="12:00")
    base.update(kw)
    return models.AccessUser(**base)


TUESDAY_10 = datetime(2026, 12, 15, 10, 0)


class PermissionTest(unittest.TestCase):
    def test_inside_window(self):
        self.assertEqual(alarm.alarm_block_reason(guest(), "disarm", TUESDAY_10), "")

    def test_outside_window(self):
        self.assertEqual(alarm.alarm_block_reason(guest(), "disarm", datetime(2026, 12, 15, 12, 0)), "alarm_outside_schedule")
        self.assertEqual(alarm.alarm_block_reason(guest(), "disarm", datetime(2026, 12, 17, 10, 0)), "alarm_outside_schedule")

    def test_not_allowed(self):
        self.assertEqual(alarm.alarm_block_reason(guest(alarm_disarm=False), "disarm", TUESDAY_10), "alarm_disarm_not_allowed")
        self.assertEqual(alarm.alarm_block_reason(guest(alarm_arm=False), "arm", TUESDAY_10), "alarm_arm_not_allowed")

    def test_expired_and_disabled(self):
        self.assertEqual(alarm.alarm_block_reason(guest(valid_until="2026-12-10T00:00"), "disarm", TUESDAY_10), "expired")
        self.assertEqual(alarm.alarm_block_reason(guest(enabled=False), "disarm", TUESDAY_10), "disabled")

    def test_old_users_cannot_use_alarm(self):
        old = models.AccessUser.from_dict({"user_id": "a", "user_name": "A", "pin": "1234", "rfid": ""})
        self.assertEqual(alarm.alarm_block_reason(old, "disarm", TUESDAY_10), "alarm_disarm_not_allowed")

    def test_overnight_window(self):
        user = guest(alarm_days=[4], alarm_time_from="22:00", alarm_time_to="06:00")  # venerdì sera
        self.assertEqual(alarm.alarm_block_reason(user, "arm", datetime(2026, 12, 18, 23, 0)), "")
        self.assertEqual(alarm.alarm_block_reason(user, "arm", datetime(2026, 12, 19, 5, 0)), "")
        self.assertEqual(alarm.alarm_block_reason(user, "arm", datetime(2026, 12, 19, 7, 0)), "alarm_outside_schedule")

    def test_always(self):
        user = guest(alarm_days=[], alarm_time_from="", alarm_time_to="")
        self.assertEqual(alarm.alarm_block_reason(user, "arm", datetime(2026, 12, 20, 3, 0)), "")

    def test_schedule_check(self):
        self.assertEqual(alarm.check_schedule([1, 2], "09:00", "12:00"), "")
        self.assertEqual(alarm.check_schedule([9], "", ""), "alarm_days_invalid")
        self.assertEqual(alarm.check_schedule([], "9", ""), "alarm_time_invalid")
        self.assertEqual(alarm.check_schedule([], "25:00", "26:00"), "alarm_time_invalid")

    def test_user_zones(self):
        self.assertEqual(alarm.user_zones(guest(), ["garage", "piano_terra"]), ["garage"])
        self.assertEqual(alarm.user_zones(guest(alarm_zones=[]), ["garage", "piano_terra"]), ["garage", "piano_terra"])

    def test_user_round_trip(self):
        user = guest(web_token_hash="abc", notify_on_use=True)
        again = models.AccessUser.from_dict(user.to_dict())
        self.assertEqual(again.alarm_zones, ["garage"])
        self.assertEqual(again.alarm_days, [1])
        self.assertTrue(again.notify_on_use)


class TokenTest(unittest.TestCase):
    def test_token(self):
        token = alarm.new_link_token()
        self.assertGreaterEqual(len(token), 30)
        saved = alarm.token_hash(token)
        self.assertNotIn(token, saved)
        self.assertTrue(alarm.token_matches(saved, token))
        self.assertFalse(alarm.token_matches(saved, token + "x"))
        self.assertFalse(alarm.token_matches("", ""))


class PatrolTest(unittest.TestCase):
    def test_parse_last_seen(self):
        self.assertEqual(alarm.parse_last_seen("2026-12-25T15:00:00.000Z"), 1798210800)
        self.assertEqual(alarm.parse_last_seen("2026-12-25T16:00:00+01:00"), 1798210800)
        self.assertEqual(alarm.parse_last_seen(1798210800000), 1798210800)
        for bad in (None, "", "mai", True):
            self.assertIsNone(alarm.parse_last_seen(bad))

    def test_patrol(self):
        config = make_config(patrol_hours=2)
        states = {GARAGE_DOOR: "off", FRONT_DOOR: "unavailable", KITCHEN: "on"}
        seen = {GARAGE_DOOR: 10_000 - 600, KITCHEN: 10_000 - 3 * 3600}
        problems = {p["entity_id"]: p for p in alarm.patrol(config, seen, states, 10_000)}
        self.assertNotIn(GARAGE_DOOR, problems)
        self.assertEqual(problems[FRONT_DOOR]["problem"], "missing")
        self.assertEqual(problems[KITCHEN]["problem"], "silent")
        self.assertEqual(problems[LIVING_PIR]["problem"], "missing")

    def test_open_sensors(self):
        config = make_config()
        states = {KITCHEN: "on", FRONT_DOOR: "off", LIVING_PIR: "on"}
        self.assertEqual(alarm.open_sensors(config, states, ["piano_terra"], "away"), [KITCHEN])
        self.assertEqual(alarm.open_sensors(config, states, ["garage"], "away"), [])

    def test_suggest_kind(self):
        self.assertEqual(alarm.suggest_kind("window"), "contact")
        self.assertEqual(alarm.suggest_kind("occupancy"), "motion")
        self.assertEqual(alarm.suggest_kind("smoke"), "")


class ConfigTest(unittest.TestCase):
    def test_round_trip_and_limits(self):
        config = alarm.AlarmConfig.from_dict({"settings": {"exit_delay": 9999, "notify": "notify.a, notify.b"},
                                               "sensors": [{"entity_id": "binary_sensor.x", "kind": "strano"}, {}]})
        self.assertEqual(config.settings.exit_delay, 300)
        self.assertEqual(config.settings.notify, ["notify.a", "notify.b"])
        self.assertEqual(len(config.sensors), 1)
        self.assertEqual(config.sensors[0].kind, "contact")
        again = alarm.AlarmConfig.from_dict(config.to_dict())
        self.assertEqual(again.to_dict(), config.to_dict())

    def test_motion_defaults(self):
        sensor = alarm.AlarmSensor.from_dict({"entity_id": "binary_sensor.pir", "kind": "motion"})
        self.assertEqual(sensor.modes, ["away"])
        self.assertFalse(sensor.trigger_on_close)


class DatabaseTest(unittest.TestCase):
    def test_file_without_alarm_unchanged(self):
        db = models.AccessDatabase()
        self.assertNotIn("_alarm", db.to_dict())
        db.alarm = {"settings": {}}
        db.alarm_state = {"state": "armed_away"}
        again = models.AccessDatabase()
        again.from_dict(db.to_dict())
        self.assertEqual(again.alarm, {"settings": {}})
        self.assertEqual(again.alarm_state["state"], "armed_away")


if __name__ == "__main__":
    unittest.main()


WATER = "binary_sensor.allagamento_bagno"


def central_config(**settings):
    data = make_config(**settings).to_dict()
    data["sensors"].append({"entity_id": WATER, "zone": "piano_terra", "kind": "always"})
    for sensor in data["sensors"]:
        if sensor["entity_id"] == LIVING_PIR:
            sensor["confirm"] = True
    return alarm.AlarmConfig.from_dict(data)


class CentralFeaturesTest(unittest.TestCase):
    def test_duress_code(self):
        self.assertEqual(alarm.duress_code("4711"), "4712")
        self.assertEqual(alarm.duress_code("1239"), "1230")
        self.assertEqual(alarm.pin_from_duress("1230"), "1239")
        self.assertEqual(alarm.pin_from_duress(alarm.duress_code("2580")), "2580")

    def test_always_zone_triggers_when_disarmed(self):
        engine = alarm.AlarmEngine(central_config())
        decision = engine.sensor_event(WATER, "off", "on", 5)
        self.assertEqual((decision.action, decision.reason), ("trigger", "always"))
        self.assertEqual(engine.state, alarm.TRIGGERED)
        self.assertFalse(engine.silence())  # spento prima: torna disinserito
        self.assertEqual(engine.state, alarm.DISARMED)

    def test_bypassed_sensor_ignored_until_disarm(self):
        engine = alarm.AlarmEngine(central_config(exit_delay=0))
        engine.arm("away", now=0, bypass=[KITCHEN])
        self.assertEqual(engine.sensor_event(KITCHEN, "on", "off", 10).action, "ignore")
        self.assertEqual(engine.state, alarm.ARMED_AWAY)
        engine.disarm(20)
        self.assertEqual(engine.bypassed, [])
        engine.arm("away", now=30)
        self.assertEqual(engine.sensor_event(KITCHEN, "off", "on", 40).action, "trigger")

    def test_bypass_survives_restart(self):
        engine = alarm.AlarmEngine(central_config(exit_delay=0))
        engine.arm("away", now=0, bypass=[KITCHEN])
        again = alarm.AlarmEngine(central_config(exit_delay=0))
        again.restore(engine.snapshot(), now=10)
        self.assertEqual(again.bypassed, [KITCHEN])

    def test_double_knock(self):
        engine = alarm.AlarmEngine(central_config(exit_delay=0, confirm_window=120))
        engine.arm("away", now=0)
        first = engine.sensor_event(LIVING_PIR, "off", "on", 10)
        self.assertEqual((first.action, first.reason), ("warn", "unconfirmed"))
        self.assertEqual(engine.state, alarm.ARMED_AWAY)
        self.assertEqual(engine.sensor_event(LIVING_PIR, "on", "off", 20).action, "ignore")
        self.assertEqual(engine.sensor_event(LIVING_PIR, "off", "on", 60).action, "trigger")

    def test_double_knock_expires(self):
        engine = alarm.AlarmEngine(central_config(exit_delay=0, confirm_window=60))
        engine.arm("away", now=0)
        engine.sensor_event(LIVING_PIR, "off", "on", 10)
        self.assertEqual(engine.sensor_event(LIVING_PIR, "off", "on", 200).action, "warn")

    def test_walk_test(self):
        engine = alarm.AlarmEngine(central_config())
        self.assertTrue(engine.start_test(0))
        self.assertEqual(engine.sensor_event(FRONT_DOOR, "off", "on", 5).action, "test")
        self.assertEqual(engine.sensor_event(WATER, "off", "on", 6).action, "test")
        self.assertEqual(engine.state, alarm.DISARMED)
        self.assertEqual(set(engine.test_seen), {FRONT_DOOR, WATER})
        self.assertFalse(engine.testing(alarm.TEST_SECONDS + 1))
        engine.start_test(0)
        engine.arm("away", now=10)
        self.assertFalse(engine.testing(11))

    def test_chime_only_when_disarmed_and_enabled(self):
        engine = alarm.AlarmEngine(central_config(chime=True))
        self.assertEqual(engine.sensor_event(FRONT_DOOR, "off", "on", 5).action, "chime")
        self.assertEqual(engine.sensor_event(LIVING_PIR, "off", "on", 6).action, "ignore")
        quiet = alarm.AlarmEngine(central_config())
        self.assertEqual(quiet.sensor_event(FRONT_DOOR, "off", "on", 5).action, "ignore")

    def test_arm_problems_and_battery(self):
        config = central_config()
        states = {KITCHEN: "on", FRONT_DOOR: "off", GARAGE_DOOR: "unavailable", LIVING_PIR: "off", WATER: "off"}
        problems = alarm.arm_problems(config, states, ["garage", "piano_terra"], "away")
        self.assertIn({"entity_id": KITCHEN, "problem": "open"}, problems)
        self.assertIn({"entity_id": GARAGE_DOOR, "problem": "missing"}, problems)
        self.assertEqual(alarm.arm_problems(config, states, ["piano_terra"], "away", skip=[KITCHEN]), [])
        low = alarm.patrol(config, {}, {k: "off" for k in states}, 0, batteries={FRONT_DOOR: 12})
        self.assertEqual([(p["entity_id"], p["problem"], p["battery"]) for p in low], [(FRONT_DOOR, "battery", 12)])

    def test_settings_parse(self):
        settings = alarm.AlarmSettings.from_dict({"arm_check": "block", "auto_arm_time": "23:30", "auto_arm_days": ["0", 9],
                                                  "duress": True, "persons": "person.a, person.b"})
        self.assertEqual((settings.arm_check, settings.auto_arm_time, settings.auto_arm_days), ("block", "23:30", [0]))
        self.assertEqual(settings.persons, ["person.a", "person.b"])
        self.assertEqual(alarm.AlarmSettings.from_dict({"auto_arm_time": "25:99", "arm_check": "x"}).auto_arm_time, "")
