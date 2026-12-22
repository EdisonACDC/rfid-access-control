/*
 * RFID Access & Alarm - card Lovelace
 * Versione 2.0.0b14
 *
 * La card usa solo i servizi e gli attributi del sensore dell'integrazione.
 * I PIN non restano nella pagina: si digitano su un tastierino a schermo e
 * vengono verificati dal server. Il PIN di un utente si vede solo dopo aver
 * digitato il PIN admin.
 *
 * Testi: tutti in RFID_I18N (en, it, de). La lingua è config.language, altrimenti
 * quella di Home Assistant (prima parte del codice: "de-DE" diventa "de"), altrimenti inglese.
 */
const RFID_CARD_VERSION = '2.0.0b31';

const RFID_CARD_CSS = `
.stabs{flex-wrap:nowrap;overflow-x:auto;margin:0 0 10px;padding-bottom:2px;scrollbar-width:none}
.stabs .chip{flex:0 0 auto;padding:0 12px;white-space:nowrap}
.stabs .badge{display:inline-block;min-width:18px;padding:0 5px;border-radius:9px;background:#c5221f;color:#fff;font-size:12px;line-height:18px}
.zhead{display:flex;align-items:center;gap:10px;width:100%;background:none;border:0;padding:2px 0;font:inherit;color:inherit;text-align:left;cursor:pointer}
.zhead .chev{font-size:18px;opacity:.6}
.helpbtn{display:block;margin:14px auto 0;width:auto}
.helplist{display:flex;flex-direction:column;gap:8px;margin-top:10px}
.helpvid{width:100%;border-radius:12px;background:#000;margin:2px 0 8px}
:host { display: block; }
.wrap {
  box-sizing: border-box; max-width: 480px; margin: 0 auto; padding: 14px 16px 12px;
  font-family: var(--paper-font-body1_-_font-family, Roboto, system-ui, sans-serif);
  color: var(--primary-text-color, #1b1f24);
  background: var(--ha-card-background, var(--card-background-color, #fff));
  border-radius: var(--ha-card-border-radius, 12px);
}
.top { display: flex; align-items: center; gap: 8px; min-height: 44px; margin-bottom: 8px; }
.top h1 { font-size: 20px; font-weight: 700; margin: 0; flex: 1; line-height: 1.2; }
.ib {
  min-width: 44px; min-height: 44px; border: 0; border-radius: 12px; background: transparent;
  color: inherit; cursor: pointer; display: flex; align-items: center; justify-content: center; padding: 0;
}
.ib:hover { background: rgba(127,127,127,.12); }
.sub { color: var(--secondary-text-color, #5b6470); font-size: 13px; line-height: 1.35; }
.stack { display: flex; flex-direction: column; gap: 12px; }
.row { display: flex; align-items: center; gap: 12px; }
.grow { flex: 1; min-width: 0; }
.label { font-size: 13px; font-weight: 600; color: var(--secondary-text-color, #5b6470); letter-spacing: .02em; }
.card-box {
  border: 1px solid var(--divider-color, #e0e0e0); border-radius: 16px; padding: 14px;
  background: var(--card-background-color, #fff);
}
.state { border-radius: 16px; padding: 16px; display: flex; gap: 14px; align-items: center; }
.state.ok { background: rgba(30,142,62,.12); }
.state.warn { background: rgba(227,116,0,.14); }
.state.alarm { background: rgba(197,34,31,.13); }
.state .dot { width: 48px; height: 48px; border-radius: 50%; display: flex; align-items: center; justify-content: center; flex-shrink: 0; color: #fff; }
.state.ok .dot { background: #1e8e3e; }
.state.warn .dot { background: #e37400; }
.state.alarm .dot { background: #c5221f; }
.state strong { display: block; font-size: 17px; margin-bottom: 2px; }
.stat { border: 1px solid var(--divider-color, #e0e0e0); border-radius: 14px; padding: 12px; }
.stat b { display: block; font-size: 24px; line-height: 1.1; }
.btn {
  min-height: 52px; width: 100%; box-sizing: border-box; padding: 0 16px; border: 0; border-radius: 14px;
  font: inherit; font-size: 16px; font-weight: 600; cursor: pointer; display: flex; align-items: center;
  justify-content: center; gap: 10px; background: var(--primary-color, #1557b0); color: var(--text-primary-color, #fff);
}
.btn.sec { background: var(--card-background-color, #fff); color: var(--primary-text-color, #1b1f24); border: 1px solid var(--divider-color, #d5dbe2); }
.btn.warn { background: #8a4b00; color: #fff; }
.btn.danger { background: #c5221f; color: #fff; }
.btn.small { min-height: 44px; width: auto; font-size: 14px; padding: 0 14px; }
.btn:disabled { opacity: .5; cursor: default; }
.btn-line { display: flex; flex-direction: column; align-items: flex-start; text-align: left; gap: 2px; }
.btn-line small { font-size: 13px; font-weight: 400; opacity: .85; }
.msg { border-radius: 12px; padding: 10px 12px; font-size: 14px; }
.msg.ok { background: rgba(30,142,62,.14); color: var(--primary-text-color, #1b1f24); }
.msg.err { background: rgba(197,34,31,.14); color: var(--primary-text-color, #1b1f24); }
.dots { display: flex; gap: 14px; justify-content: center; align-items: center; min-height: 20px; }
.dots span { width: 14px; height: 14px; border-radius: 50%; border: 2px solid var(--secondary-text-color, #9aa4b0); box-sizing: border-box; }
.dots span.on { background: var(--primary-color, #1557b0); border-color: var(--primary-color, #1557b0); }
.keys { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 10px; width: 100%; max-width: 300px; margin: 0 auto; }
.key {
  min-height: 60px; border-radius: 16px; border: 1px solid var(--divider-color, #e3e7ec); background: var(--secondary-background-color, #f7f9fb);
  color: var(--primary-text-color, #1b1f24); font: inherit; font-size: 24px; font-weight: 500; cursor: pointer;
}
.key.fn { font-size: 18px; }
.key:disabled { opacity: .5; }
.center { display: flex; flex-direction: column; align-items: center; gap: 16px; text-align: center; }
.tag { font-size: 12px; font-weight: 600; padding: 3px 9px; border-radius: 999px; white-space: nowrap; }
.tag.pin { background: rgba(21,87,176,.14); color: var(--primary-color, #1557b0); }
.tag.rfid { background: rgba(101,57,176,.15); color: #7a4fc7; }
.tag.temp { background: rgba(227,116,0,.16); color: #b35a00; }
.tag.off { background: rgba(127,127,127,.18); color: var(--secondary-text-color, #5b6470); }
.avatar { width: 40px; height: 40px; border-radius: 50%; color: #fff; font-weight: 700; font-size: 15px; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
.user { display: flex; align-items: center; gap: 12px; padding: 10px 0; border-bottom: 1px solid var(--divider-color, #eef1f4); min-height: 52px; }
.user .name { font-size: 15px; font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; background: none; border: 0; padding: 0; color: inherit; font: inherit; text-align: left; cursor: pointer; }
.user.off .name { color: var(--secondary-text-color, #5b6470); }
.tags { display: flex; gap: 6px; flex-wrap: wrap; }
.sw {
  width: 48px; height: 28px; border-radius: 999px; border: 0; padding: 3px; flex-shrink: 0; display: flex; align-items: center;
  justify-content: flex-start; background: #c3cad3; cursor: pointer;
}
.sw[aria-checked="true"] { background: #1e8e3e; justify-content: flex-end; }
.sw span { width: 22px; height: 22px; border-radius: 50%; background: #fff; box-shadow: 0 1px 2px rgba(0,0,0,.25); }
.search {
  width: 100%; box-sizing: border-box; min-height: 46px; padding: 0 14px; border-radius: 12px; border: 1px solid var(--divider-color, #d5dbe2);
  background: var(--secondary-background-color, #f4f6f8); color: inherit; font: inherit; font-size: 15px;
}
input.field, select.field {
  width: 100%; box-sizing: border-box; min-height: 48px; padding: 0 12px; border-radius: 12px; border: 1px solid var(--divider-color, #c3cad3);
  background: var(--card-background-color, #fff); color: inherit; font: inherit; font-size: 16px;
}
.steps { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px; }
.steps button { border: 0; background: transparent; padding: 0; font: inherit; color: var(--secondary-text-color, #5b6470); text-align: left; cursor: pointer; min-height: 44px; }
.steps button i { display: block; height: 4px; border-radius: 2px; background: var(--divider-color, #e3e7ec); margin-bottom: 6px; }
.steps button.done i, .steps button.cur i { background: var(--primary-color, #1557b0); }
.steps button.cur { color: var(--primary-text-color, #1b1f24); font-weight: 700; }
.chip { min-width: 52px; height: 40px; border-radius: 10px; font: inherit; font-size: 14px; font-weight: 600; cursor: pointer; border: 1px solid var(--divider-color, #d5dbe2); background: var(--card-background-color, #fff); color: inherit; }
.chip.on { background: var(--primary-color, #1557b0); border-color: var(--primary-color, #1557b0); color: #fff; }
.act { min-height: 60px; border-radius: 14px; padding: 10px 14px; display: flex; align-items: center; gap: 12px; font: inherit; color: inherit; cursor: pointer; background: var(--card-background-color, #fff); border: 1px solid var(--divider-color, #e3e7ec); width: 100%; box-sizing: border-box; text-align: left; }
.act.on { border: 2px solid var(--primary-color, #1557b0); background: rgba(21,87,176,.08); }
.act:disabled { opacity: .55; cursor: default; }
.box { width: 22px; height: 22px; border-radius: 6px; flex-shrink: 0; box-sizing: border-box; border: 2px solid var(--secondary-text-color, #9aa4b0); }
.act.on .box { background: var(--primary-color, #1557b0); border-color: var(--primary-color, #1557b0); }
.dur { min-height: 44px; border-radius: 12px; font: inherit; font-size: 15px; font-weight: 600; cursor: pointer; background: var(--card-background-color, #fff); color: inherit; border: 1px solid var(--divider-color, #e8d3b5); }
.dur.on { border: 2px solid #e37400; color: var(--primary-text-color, #1b1f24); background: rgba(227,116,0,.16); }
.countdown { font-size: 30px; font-weight: 700; font-variant-numeric: tabular-nums; color: #8a4b00; }
.foot { margin-top: 14px; text-align: center; font-size: 11px; color: var(--secondary-text-color, #9aa4b0); }
.hint { font-size: 12px; color: var(--secondary-text-color, #5b6470); }
.loading { padding: 24px; text-align: center; color: var(--secondary-text-color, #5b6470); }
.actwrap { display: flex; flex-direction: column; gap: 6px; }
.kpi { color: var(--primary-color, #1557b0); display: flex; flex-shrink: 0; }
.kp-row { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 6px; padding: 0 2px 4px; }
.kp {
  min-height: 64px; border-radius: 12px; border: 1px solid var(--divider-color, #d5dbe2); background: var(--card-background-color, #fff);
  color: var(--primary-text-color, #1b1f24); font: inherit; font-size: 11px; cursor: pointer; padding: 4px 2px;
  display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 4px;
}
.kp span { line-height: 1.1; text-align: center; }
.kp.on { border: 2px solid var(--primary-color, #1557b0); background: rgba(21,87,176,.14); font-weight: 700; }
.pinline { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
.pinline b { font-size: 18px; letter-spacing: .12em; font-variant-numeric: tabular-nums; }
.kp-switch { display: flex; flex-wrap: wrap; gap: 8px; margin: 0 0 12px; }
`;

const RFID_AVATAR_COLORS = ['#1557b0', '#6a1b9a', '#00695c', '#ad1457', '#e65100', '#7a3e00', '#5b6470'];

// ---------------------------------------------------------------- lingue
// MULTI-I18N-BEGIN
const RFID_LANGS = ['en', 'it', 'de'];

const RFID_I18N = {
  en: {
    'card.default_title': 'Access Control',
    'footer': 'RFID Access & Alarm v{version}',
    'loading': 'Loading…',
    'error.entity_required': 'Set "entity" to the sensor of the RFID Access & Alarm integration',
    'lock_exit': 'Lock and exit',
    'back': 'Back',
    'help.button': 'Help · videos',
    'help.title': 'Help',
    'help.text': 'Short videos, one per section. Tap a section to watch it.',
    'help.s1': 'First steps', 'help.s2': 'Users', 'help.s3': 'Alarm rights and web app', 'help.s4': 'Sensors, zones and phones',
    'help.s5': 'Arming and panel functions', 'help.s6': 'Smartwatch', 'help.s7': 'Forgotten PIN',
    'help.video_note': 'The videos are in English.',
    'status.tamper_open_title': 'Cover open',
    'status.tamper_locked_title': 'Locked after the cover was opened',
    'status.no_codes': 'The keypad accepts no code.',
    'status.installer_title': 'Installer mode active',
    'status.installer_text': 'The keypad works even with the cover open.',
    'status.locked_title': 'Too many wrong codes',
    'status.locked_text': 'Try again in {seconds} seconds.',
    'status.ok_title': 'All good',
    'status.ok_text': 'The keypad accepts codes.',
    'keypad.switch_aria': 'Keypad',
    'keypad.already_added': 'already added',
    'keypad.disarm': 'Unlock padlock',
    'keypad.arm_all_zones': 'Lock padlock',
    'keypad.arm_day_zones': 'Home',
    'keypad.arm_night_zones': 'Night',
    'keypad.any': 'Any key',
    'setup.title': 'Initial setup',
    'setup.text_both': 'Choose the admin PIN and the operator PIN of this keypad. Do not use example values.',
    'setup.text_operator': 'Choose the operator PIN of this keypad. Do not use example values.',
    'setup.button_both': 'Set the PINs',
    'setup.button_operator': 'Set the operator PIN',
    'home.stat': 'active users out of {total}',
    'home.view_alarm': 'View alarm',
    'home.manage': 'Manage users',
    'home.manage_sub': 'Add, edit, disable',
    'home.operator': 'Operator menu',
    'home.operator_sub': 'Cover, installer, test a code',
    'home.last_access': 'Last access',
    'alarm.title': 'Alarm',
    'alarm.ph_title': "Phones and watches",
    'alarm.ph_phone': "Phone",
    'alarm.ph_watch': "Watch",
    'alarm.ph_follows': "Watch · follows the iPhone",
    'alarm.ph_on': "Notifications on",
    'alarm.ph_off': "Turn on notifications",
    'alarm.ph_test': "Test",
    'alarm.ph_refresh': "Search",
    'alarm.ph_hint': "Found automatically from the Home Assistant app. An Apple Watch gets what reaches its iPhone. A new phone or watch is offered with a notification.",
    'alarm.ph_added': "This device now receives the alarm notifications.",
    'alarm.ph_removed': "This device no longer receives the alarm notifications.",
    'alarm.ph_sent': "Test notification sent.",
    'alarm.o_save': "Save",
    'alarm.bypassed_ok': "Bypassed ✓",
    'alarm.arm_problems': "Check before arming",
    'alarm.p_open': "Open",
    'alarm.p_missing': "Not responding",
    'alarm.bypass': "Bypass",
    'alarm.bypass_hint': "Bypassed sensors stay off until you disarm.",
    'alarm.bypass_block': "Close them or bypass them: with these open the alarm does not arm.",
    'alarm.bypassed': "Bypassed",
    'alarm.rule_always': "24 hours",
    'alarm.rule_24h': "Always on (24 h)",
    'alarm.rule_confirm': "Double check",
    'alarm.battery': "battery {level}%",
    'alarm.test_title': "Sensor test",
    'alarm.test_start': "Start",
    'alarm.test_stop': "End",
    'alarm.test_text': "Open and close every door and window: each sensor is ticked off, the siren stays silent (30 min).",
    'alarm.test_running': "Test running: {done} of {total} sensors answered.",
    'alarm.test_ok': "✓ answered",
    'alarm.test_wait': "to test",
    'alarm.opts_title': "Panel features",
    'alarm.opts_sub': "Duress code, blocking, reminders, schedule, beeps",
    'alarm.on': "On",
    'alarm.off': "Off",
    'alarm.o_duress': "Duress code",
    'alarm.o_duress_sub': "Your PIN with the last digit +1 (e.g. 4711 → 4712) disarms as usual and silently alerts the others.",
    'alarm.o_block': "Do not arm with open or faulty sensors",
    'alarm.o_block_sub': "Like a real panel: you must close them or bypass them. Off = warn and arm.",
    'alarm.o_remind': "Reminder when everybody leaves",
    'alarm.o_remind_sub': "If all the chosen people are away and the alarm is off, a notification with “Arm Away” arrives.",
    'alarm.o_persons': "People",
    'alarm.o_no_persons': "No person in Home Assistant.",
    'alarm.o_auto': "Arm at a set time",
    'alarm.o_auto_time': "Time (empty = off)",
    'alarm.o_auto_hint': "No day chosen = every day. Arms only if the alarm is off.",
    'alarm.o_beep': "Beep during entry time",
    'alarm.o_beep_sub': "A short, quiet beep every 5 s until you disarm.",
    'alarm.o_chime': "Chime",
    'alarm.o_chime_sub': "Alarm off: a beep when a door or window opens.",
    'alarm.o_beep_sirens': "Sirens for beep and chime",
    'alarm.o_trigger': 'When the alarm goes off',
    'alarm.o_covers': 'Covers to close',
    'alarm.o_lights': 'Lights to turn on',
    'alarm.o_lights_off': 'Turn them off again when disarmed',
    'alarm.o_lights_off_sub': 'Only the lights the alarm turned on; the ones already on stay on.',
    'alarm.o_trigger_hint': 'With smoke, gas or heat the covers stay as they are: windows are needed to get out.',
    'alarm.o_none': 'None in Home Assistant.',
    'alarm.o_search': 'Search…',
    'alarm.o_confirm': "Double check window (s)",
    'alarm.o_battery': "Low battery below (%)",
    'alarm.arm_title': "Arm: {what}",
    'alarm.arm_now': "Arm now",
    'alarm.arm_now_sub': "No exit time",
    'alarm.arm_later': "Or with a delay (max 5 minutes)",
    'alarm.arm_wheel_hint': "Turn the wheel to choose minutes and seconds.",
    'alarm.arm_in': "Arm in {time}",
    'alarm.arm_notify_hint': "When the alarm is armed you get a notification.",
    'alarm.user_phones': "Phones of this user",
    'alarm.user_phones_hint': "They get \"alarm armed\" when this user arms with a delay. None chosen: all phones.",
    'alarm.disclaimer': "Not a certified alarm system: provided as is, with no liability for missed interventions or false alarms.",
    'vk.title': "Virtual keypad",
    'vk.sub': "Your code and a key, like on the keypad",
    'vk.hint': "Type your code, then press a key: it runs your actions like the real keypad.",
    'vk.ok': "Hello {name}: {count} actions done",
    'vk.alarm': "alarm: {state}",
    'vk.alarm_no': "no alarm permission",
    'vk.wrong': "Unknown code",
    'vk.locked': "Too many wrong codes: try again in {seconds} s",
    'vk.tamper': "Keypad locked (cover open)",
    'alarm.cameras': "Cameras ({count})",
    'alarm.cam_none': "No camera in the alarm yet.",
    'alarm.cam_found': "New cameras found: choose the zone, then tap",
    'alarm.cam_online': "Online · person detection active",
    'alarm.cam_offline': "Not reachable",
    'alarm.silence': "Stop the siren",
    'alarm.silence_sub': "The alarm stays on and keeps guarding",
    'alarm.silence_done': "Siren stopped: the alarm is still on.",
    'alarm.events': "Latest events",
    'alarm.events_all': "Show all ({count})",
    'alarm.events_none': "Nothing has happened yet.",
    'alarm.zones_manage': "Your zones",
    'alarm.zones_manage_hint': "Create the zones you want, then put each sensor in its zone. \"Night\" = armed by the Night mode.",
    'alarm.zone_count': "{count} sensors/cameras",
    'alarm.zone_night': "Night",
    'alarm.zone_rename': "Rename",
    'alarm.zone_save': "Save",
    'alarm.zone_new_ph': "New zone, e.g. Indoor",
    'alarm.zone_add': "Add",
    'alarm.move_to': "Zone of this sensor",
    'alarm.zones_title': "Zones",
    'alarm.zone_on': "Armed",
    'alarm.zone_off': "Disarmed",
    'alarm.zone_leaving': "Leaving…",
    'alarm.zone_arm': "Arm",
    'alarm.zone_disarm': "Disarm",
    'alarm.pin_title_zone': "Disarm: {zone}",
    'alarm.bar_arming': "Arming: {mode}",
    'alarm.bar_leave': "Leave and close the door: the alarm starts when the counter reaches 0.",
    'alarm.bar_armed': "Alarm on · {mode}",
    'alarm.bar_pending': "Disarm now",
    'alarm.bar_pending_sub': "Enter your PIN before the siren starts.",
    'alarm.bar_triggered_sub': "Stop the siren or disarm with your PIN.",
    'alarm.disarmed': 'Disarmed',
    'alarm.armed_away': 'Away',
    'alarm.armed_night': 'Night',
    'alarm.arming': 'Leaving…',
    'alarm.pending': 'Disarm now',
    'alarm.triggered': 'ALARM',
    'alarm.by': 'by {name}',
    'alarm.zones_on': 'Active zones: {zones}',
    'alarm.all_ready': 'All {count} sensors respond.',
    'alarm.problems': '{count} sensors to check',
    'alarm.mode_away': 'Away',
    'alarm.mode_night': 'Night',
    'alarm.mode_off': 'Disarm',
    'alarm.sensors_btn': 'Sensors and zones',
    'alarm.tab_overview': 'Status', 'alarm.tab_zones': 'Zones and sensors',
    'alarm.ai_title': 'AI check before the siren',
    'alarm.ai_text': 'The AI looks at the photos when a camera sees a person: no person → no siren. If it does not answer in time, the siren sounds anyway.',
    'alarm.ai_off': 'No AI (siren at once)', 'alarm.ai_missing': 'No AI in Home Assistant yet: add for example Google Gemini (it creates an AI Task entity).',
    'alarm.ai_frames': 'Frames sent to the AI', 'alarm.ai_courier': 'Courier or postman: notification only',
    'alarm.ai_courier_sub': 'Everyone gets the photo, the siren does not sound. A real intruder disguised as a courier would not set off the siren: turn it off if you prefer.',
    'alarm.cam_hint': 'Where a person counts', 'alarm.cam_hint_ph': 'e.g. only inside the gate, not who looks from outside',
    'alarm.cam_hint_save': 'Save', 'alarm.cam_hint_saved': 'Saved: the AI will use it.', 'alarm.tab_cameras': 'Cameras',
    'alarm.tab_phones': 'Phones', 'alarm.tab_tests': 'Tests',
    'alarm.ov_count': '{sensors} sensors · {zones} zones · {cameras} cameras',
    'alarm.ov_all_ok': 'All sensors answer', 'alarm.ov_check': 'To check ({count})',
    'alarm.ov_phones': '{count} phones receive the alarm', 'alarm.ov_no_phones': 'No phone receives the alarm yet',
    'alarm.ov_new': 'Find new sensors and cameras',
    'alarm.zone_sensors': '{count} sensors', 'alarm.zone_problems': '{count} to check',
    'alarm.sensors_sub': 'Patrol, rules, new sensors',
    'alarm.pin_title_arm': 'Arm: {mode}',
    'alarm.pin_title_disarm': 'Disarm',
    'alarm.pin_sub': 'Your user PIN. It is checked in Home Assistant.',
    'alarm.done_arm': 'Armed.',
    'alarm.done_disarm': 'Disarmed.',
    'alarm.open_warning': 'Open: {names}. If they change state, the alarm goes off.',
    'alarm.new_found': 'New sensors found',
    'alarm.add_to': 'Add to {zone}',
    'alarm.search': 'Search again for sensors and cameras',
    'alarm.none_found': 'No new door, window or motion sensors.',
    'alarm.patrol': 'Patrol now',
    'alarm.patrol_title': 'Sensor patrol',
    'alarm.patrol_text': 'Every Zigbee sensor must show signs of life. A silent or missing sensor is reported, also when arming.',
    'alarm.patrol_ok': 'All sensors respond.',
    'alarm.seen_ago': '{time} ago',
    'alarm.missing': 'not available',
    'alarm.silent': 'silent for {hours} h',
    'alarm.rule_contact': 'Contact',
    'alarm.rule_motion': 'Motion',
    'alarm.rule_delay': 'Entry delay',
    'alarm.rule_close': 'Also when closing',
    'alarm.rule_night': 'Also at night',
    'alarm.remove': 'Remove',
    'alarm.no_sensors': 'No sensors in this zone yet.',
    'alarm.saved': 'Saved.',
    'alarm.user_title': 'Alarm: {name}',
    'alarm.can_arm': 'Arm',
    'alarm.can_disarm': 'Disarm',
    'alarm.what': 'What this user can do',
    'alarm.zones': 'Zones (none selected = all)',
    'alarm.days': 'Days (none selected = every day)',
    'alarm.from': 'From',
    'alarm.to': 'To',
    'alarm.hours_hint': 'Leave both empty for any time.',
    'alarm.save': 'Save permissions',
    'alarm.link': 'Web app (no keypad needed)',
    'alarm.link_text': "A personal link plus the user's PIN. The link is shown only once: send it now.",
    'alarm.link_active': 'Link active',
    'alarm.link_none': 'No link',
    'alarm.link_create': 'Create link',
    'alarm.link_new': 'New link (old one stops)',
    'alarm.link_revoke': 'Revoke',
    'alarm.link_copy': 'Copy',
    'alarm.link_share': 'Share',
    'alarm.link_copied': 'Link copied.',
    'alarm.link_revoked': 'Link revoked.',
    'alarm.link_needs_pin': 'Give this user a PIN first.',
    'alarm.watch_link': 'Smartwatch link',
    'alarm.watch_text': 'A mini page without the phone: send this link to yourself with Messages and tap it on the Apple Watch (or open it in the watch browser). Zones always up to date.',
    'alarm.watch_copied': 'Watch link copied.',
    'alarm.share_text': 'Your link to arm and disarm the alarm (you also need your PIN):',
    'tag.alarm': 'Alarm',
    'tag.alarm_zones': 'Alarm: {zones}',
    'tag.web': 'Web app',
    'day.0': 'Mon',
    'day.1': 'Tue',
    'day.2': 'Wed',
    'day.3': 'Thu',
    'day.4': 'Fri',
    'day.5': 'Sat',
    'day.6': 'Sun',
    'tamper.title': 'Cover alarm',
    'tamper.reactivate': 'To re-enable it',
    'tamper.step1': 'Close the cover',
    'tamper.step1_open': 'The sensor still sees it open',
    'tamper.step1_closed': 'The sensor sees the cover closed',
    'tamper.step2': 'Unlock with the operator PIN',
    'tamper.step2_text': 'On the keypad: operator PIN, then ARM ALL. Or from here.',
    'tamper.unlock_here': 'Unlock from here',
    'users.title': 'Users {count}',
    'users.search_placeholder': 'Search by name',
    'users.search_aria': 'Search by name',
    'users.none_match': 'No user with this name.',
    'users.none': 'No user. Press "New user".',
    'users.new': 'New user',
    'users.change_admin': 'Change admin PIN',
    'users.switch_on': 'Active',
    'users.switch_off': 'Disabled',
    'users.saved': 'Changes saved.',
    'users.created': 'User "{name}" created.',
    'users.deleted': 'User "{name}" deleted.',
    'users.save_failed': 'Save failed',
    'users.delete_failed': 'Delete failed',
    'users.op_failed': 'Operation failed',
    'users.name_required': 'Enter the name.',
    'users.pin_or_card': 'Enter a PIN or read a card.',
    'users.pin_length': 'The PIN must have 4 to 8 digits.',
    'users.until_after': 'The end date must be after the start date.',
    'users.read_card_ok': 'Card read.',
    'users.read_card_none': 'No card read in {seconds} seconds. Try again.',
    'users.read_failed': 'Reading failed',
    'users.choose_entity': 'Choose an entity.',
    'users.format_error': 'Write the service as domain.service.',
    'tag.pin': 'PIN',
    'tag.rfid': 'Card',
    'tag.temp_until': 'until {date}',
    'tag.temp': 'temporary',
    'tag.off': 'Disabled',
    'newuser.title_new': 'New user',
    'newuser.title_edit': 'Edit: {name}',
    'step.who': 'Who',
    'step.how': 'How they enter',
    'step.what': 'What happens',
    'newuser.name_label': 'What is their name?',
    'newuser.name_placeholder': 'e.g. Mario Rossi',
    'newuser.name_hint': 'The name appears in the log and in notifications.',
    'newuser.next': 'Next',
    'newuser.save_edit': 'Save changes',
    'newuser.save_new': 'Create user',
    'entry.current_pin': 'Current PIN',
    'entry.no_pin': 'This user has no PIN.',
    'entry.show_pin': 'Show the PIN',
    'entry.hide_pin': 'Hide the PIN',
    'entry.pin_to_type': 'PIN to type',
    'entry.keep_pin': '(leave empty to keep it)',
    'entry.pin_hint': '4 to 8 digits. It must differ from the other users.',
    'entry.card_label': 'Card or key fob',
    'entry.optional': '(optional)',
    'entry.listening': 'Listening… hold the card to the keypad',
    'entry.read_card': 'Read card from the keypad',
    'entry.rfid_placeholder': 'RFID code (or read it)',
    'entry.rfid_set': 'Card set ····{hint}: leave empty to keep it',
    'entry.temp_title': 'Temporary access',
    'entry.temp_sub': 'For guests, couriers, companies',
    'entry.switch_aria': 'Temporary access',
    'entry.from': 'From',
    'entry.until': 'To',
    'entry.uses': 'Number of accesses',
    'actions.title': 'When they come in, what happens?',
    'actions.search': 'Search among {count} automations, scenes, scripts, lights…',
    'actions.no_match': 'Nothing found with this name.',
    'actions.more': 'Only the first ones are shown: search to find the other {count}.',
    'actions.none': 'No action available: there are no lights, locks or scripts in Home Assistant.',
    'actions.picker_aria': 'Which keypad button triggers {title}',
    'actions.key_aria': 'Button: {label}',
    'actions.entity': 'Entity',
    'actions.service': 'Service',
    'actions.name': 'Name',
    'actions.choose': '— Choose —',
    'actions.service_placeholder': 'e.g. light.turn_on',
    'actions.name_placeholder': 'e.g. Open the gate',
    'actions.custom_open': 'Custom action',
    'actions.add': 'Add',
    'actions.cancel': 'Cancel',
    'actions.custom_default_title': '{service} on {entity}',
    'verb.open': 'Open',
    'verb.on': 'Turn on',
    'verb.activate': 'Activate',
    'verb.run': 'Start',
    'verb.disarm': 'Disarm',
    'preset.title': '{verb} {name}',
    'delete.ask': 'Delete user',
    'delete.confirm_title': 'Delete {name}?',
    'delete.cannot_undo': 'This cannot be undone.',
    'delete.yes': 'Yes, delete',
    'copy.title': 'Copy to another keypad',
    'copy.text': 'Copies the saved user: name, PIN, card and actions. Check the actions: the entities may differ on the other keypad.',
    'copy.keypad': 'Keypad',
    'copy.start': 'Copy',
    'copy.done': 'User "{name}" copied to {keypad}. Check its actions: they may differ.',
    'copy.target_title': 'Admin PIN of the target keypad',
    'copy.target_sub': 'Of the keypad {keypad}',
    'addkp.title': 'Add keypad',
    'addkp.discover_text': 'Reads the device list from Zigbee2MQTT. If the keypad does not appear, type it below.',
    'addkp.discover': 'Find keypads',
    'addkp.searching': 'Searching…',
    'addkp.found': 'Found',
    'addkp.none': 'No keypad found. Check that Zigbee2MQTT is running and the keypad is connected.',
    'addkp.name_label': 'Keypad name',
    'addkp.topic_label': 'MQTT topic',
    'addkp.name_placeholder': 'e.g. keypad_garage',
    'addkp.topic_placeholder': 'zigbee2mqtt/keypad_garage',
    'addkp.create': 'Add keypad',
    'addkp.need_name': 'Enter the keypad name.',
    'addkp.need_topic': 'The topic must look like zigbee2mqtt/name.',
    'addkp.created': 'Keypad "{name}" added. It appears in the keypads in a few seconds.',
    'addkp.already': 'This keypad is already added.',
    'addkp.check': 'Check the keypad name and topic.',
    'addkp.cancelled': 'Adding cancelled.',
    'addkp.failed': 'Adding failed',
    'addkp.discover_failed': 'Search failed',
    'sos.title': 'SOS button',
    'sos.text': 'Global actions: they run with the SOS button, for everybody, even without a code.',
    'sos.none': 'No SOS action: the SOS button only records the event.',
    'sos.remove': 'Remove',
    'sos.remove_aria': 'Remove {name}',
    'sos.add_open': 'Add SOS action',
    'sos.add': 'Add',
    'sos.cancel': 'Cancel',
    'sos.service_placeholder': 'e.g. siren.turn_on',
    'sos.name_placeholder': 'e.g. Yard siren',
    'sos.pick_entity': 'Choose an entity.',
    'sos.service_format': 'Write the service as domain.service.',
    'sos.added': 'SOS action added.',
    'sos.removed': 'SOS action removed.',
    'sos.op_failed': 'Operation failed',
    'sos.default_name': 'SOS {entity}',
    'operator.title': 'Operator menu',
    'operator.status': 'Status',
    'operator.cover': 'Cover',
    'operator.cover_open': 'Open',
    'operator.cover_closed': 'Closed',
    'operator.antitamper': 'Tamper lock',
    'operator.active': 'Active',
    'operator.none': 'None',
    'installer.title': 'Installer mode',
    'installer.text': 'The keypad works even with the cover open.',
    'installer.remaining': 'left',
    'installer.stop': 'Stop now',
    'installer.start': 'Activate for {minutes} minutes',
    'installer.on_msg': 'Installer mode active for {minutes} minutes.',
    'installer.off_msg': 'Installer mode off.',
    'duration.minutes': '{minutes} min',
    'test.title': 'Test a code',
    'test.text': 'Tells whose it is, without opening anything.',
    'test.button': 'Test',
    'test.aria': 'Code to test',
    'test.user_active': 'active user',
    'test.user_inactive': 'not valid right now',
    'test.none': 'No user with this code',
    'test.failed': 'Test failed',
    'operator.change_pin': 'Change operator PIN',
    'pin.title.admin': 'Admin PIN',
    'pin.sub.admin': 'To manage the users of this keypad',
    'pin.title.operator': 'Operator PIN',
    'pin.sub.operator': 'For the operator menu',
    'pin.title.unlock': 'Operator PIN',
    'pin.sub.unlock': 'To unlock the keypad after tamper',
    'pin.title.newOperator': 'New operator PIN',
    'pin.sub.newOperator': '4 to 8 digits',
    'pin.title.confirmOperator': 'Repeat the operator PIN',
    'pin.sub.confirmOperator': 'To confirm',
    'pin.title.setupAdmin': 'Choose the admin PIN',
    'pin.sub.setupAdmin': '4 to 8 digits. Do not use example values',
    'pin.title.confirmAdmin': 'Repeat the admin PIN',
    'pin.sub.confirmAdmin': 'To confirm',
    'pin.title.setupOperator': 'Choose the operator PIN',
    'pin.sub.setupOperator': '4 to 8 digits, different from the admin PIN',
    'pin.title.confirmSetupOperator': 'Repeat the operator PIN',
    'pin.sub.confirmSetupOperator': 'To confirm',
    'pin.title.revealPin': 'Admin PIN',
    'pin.sub.revealPin': 'To see this user\'s PIN',
    'pin.title.changeAdminCurrent': 'Current admin PIN',
    'pin.sub.changeAdminCurrent': 'To change it',
    'pin.title.changeAdminNew': 'New admin PIN',
    'pin.sub.changeAdminNew': '4 to 8 digits, different from the operator PIN',
    'pin.title.changeAdminConfirm': 'Repeat the new admin PIN',
    'pin.sub.changeAdminConfirm': 'To confirm',
    'pin.title.copyUser': 'Admin PIN of the target keypad',
    'pin.title.default': 'PIN',
    'pin.reset_sent_to': "Code sent to: {devices}.",
    'pin.reset_failed_to': "Not delivered: {devices}.",
    'pin.reset_paste': "Paste the code",
    'pin.title.resetCode': "Code from your phone",
    'pin.sub.resetCode': "Type the 6 digits that arrived as a notification (valid 10 minutes).",
    'pin.title.resetNew': "New PIN",
    'pin.sub.resetNew': "4-8 digits; admin and operator PIN must be different.",
    'pin.title.resetConfirm': "Repeat the new PIN",
    'pin.sub.resetConfirm': "Type the new PIN again.",
    'pin.reset_text': "A 6-digit code will arrive as a notification on the phone linked to your Home Assistant account. With the code you choose the new PIN.",
    'pin.reset_ask_admin': "Only a Home Assistant administrator can reset a PIN: ask them to open this card with their account.",
    'pin.reset_send': "Send the code to my phone",
    'pin.reset_sent': "Code sent to {count} phone(s).",
    'pin.reset_code_six': "The code has 6 digits.",
    'pin.forgot_operator': "I forgot the operator PIN",
    'pin.forgot_admin': "I forgot the admin PIN",
    'pin.enter': 'Enter',
    'pin.delete_aria': 'Delete',
    'pin.digits_aria': '{count} digits entered',
    'pin.mismatch': 'The PINs do not match. Try again.',
    'pin.admin_changed': 'Admin PIN changed.',
    'pin.operator_changed': 'Operator PIN changed.',
    'pin.admin_saved': 'Admin PIN saved.',
    'pin.operator_saved': 'Operator PIN saved. The setup is complete.',
    'pin.unlocked': 'Keypad unlocked. It accepts codes again.',
    'pin.not_set_yet': 'PIN not set yet: complete the setup.',
    'pin.wrong_admin': 'Admin PIN is not correct',
    'pin.wrong_operator': 'Operator PIN is not correct',
    'pin.locked': 'Too many wrong attempts. Try again in {seconds} seconds.',
    'pin.op_failed': 'Operation failed',
    'editor.entity': 'Keypad sensor',
    'editor.title': 'Title',
    'editor.lock_timeout': 'Minutes before automatic lock',
    'editor.language': 'Language',
    'editor.lang_auto': 'Automatic (Home Assistant)',
  },
  it: {
    'card.default_title': 'Controllo Accessi',
    'footer': 'RFID Access & Alarm v{version}',
    'loading': 'Caricamento…',
    'error.entity_required': 'Indica "entity": il sensore dell\'integrazione RFID Access & Alarm',
    'lock_exit': 'Blocca e esci',
    'back': 'Indietro',
    'help.button': 'Aiuto · video',
    'help.title': 'Aiuto',
    'help.text': 'Video brevi, uno per sezione. Tocca una sezione per guardarlo.',
    'help.s1': 'Primi passi', 'help.s2': 'Utenti', 'help.s3': 'Permessi d’allarme e web app', 'help.s4': 'Sensori, zone e telefoni',
    'help.s5': 'Inserire e funzioni della centrale', 'help.s6': 'Smartwatch', 'help.s7': 'PIN dimenticato',
    'help.video_note': 'I video sono in italiano.',
    'status.tamper_open_title': 'Coperchio aperto',
    'status.tamper_locked_title': 'Bloccato dopo apertura coperchio',
    'status.no_codes': 'Il tastierino non accetta nessun codice.',
    'status.installer_title': 'Modalità installatore attiva',
    'status.installer_text': 'Il tastierino funziona anche con il coperchio aperto.',
    'status.locked_title': 'Troppi codici errati',
    'status.locked_text': 'Riprova tra {seconds} secondi.',
    'status.ok_title': 'Tutto a posto',
    'status.ok_text': 'Il tastierino accetta i codici.',
    'keypad.switch_aria': 'Tastierino',
    'keypad.already_added': 'già aggiunto',
    'keypad.disarm': 'Lucchetto aperto',
    'keypad.arm_all_zones': 'Lucchetto chiuso',
    'keypad.arm_day_zones': 'Casa',
    'keypad.arm_night_zones': 'Luna',
    'keypad.any': 'Qualsiasi tasto',
    'setup.title': 'Configurazione iniziale',
    'setup.text_both': 'Scegli il PIN admin e il PIN operatore di questo tastierino. Non usare valori di esempio.',
    'setup.text_operator': 'Scegli il PIN operatore di questo tastierino. Non usare valori di esempio.',
    'setup.button_both': 'Imposta i PIN',
    'setup.button_operator': 'Imposta il PIN operatore',
    'home.stat': 'utenti attivi su {total}',
    'home.view_alarm': 'Vedi allarme',
    'home.manage': 'Gestisci utenti',
    'home.manage_sub': 'Aggiungi, modifica, disattiva',
    'home.operator': 'Menu operatore',
    'home.operator_sub': 'Coperchio, installatore, prova codice',
    'home.last_access': 'Ultimi accessi',
    'alarm.title': 'Allarme',
    'alarm.ph_title': "Telefoni e orologi",
    'alarm.ph_phone': "Telefono",
    'alarm.ph_watch': "Orologio",
    'alarm.ph_follows': "Orologio · segue l'iPhone",
    'alarm.ph_on': "Notifiche attive",
    'alarm.ph_off': "Attiva notifiche",
    'alarm.ph_test': "Prova",
    'alarm.ph_refresh': "Cerca",
    'alarm.ph_hint': "Trovati da soli dall'app Home Assistant. L'Apple Watch riceve quello che arriva al suo iPhone. Un telefono o orologio nuovo viene proposto con una notifica.",
    'alarm.ph_added': "Ora questo dispositivo riceve le notifiche dell'allarme.",
    'alarm.ph_removed': "Questo dispositivo non riceve più le notifiche dell'allarme.",
    'alarm.ph_sent': "Notifica di prova inviata.",
    'alarm.o_save': "Salva",
    'alarm.bypassed_ok': "Escluso ✓",
    'alarm.arm_problems': "Da controllare prima di inserire",
    'alarm.p_open': "Aperto",
    'alarm.p_missing': "Non risponde",
    'alarm.bypass': "Escludi",
    'alarm.bypass_hint': "I sensori esclusi restano spenti fino al disinserimento.",
    'alarm.bypass_block': "Chiudili o escludili: così l'allarme non si inserisce.",
    'alarm.bypassed': "Escluso",
    'alarm.rule_always': "24 ore",
    'alarm.rule_24h': "Sempre attivo (24 ore)",
    'alarm.rule_confirm': "Doppia conferma",
    'alarm.battery': "batteria {level}%",
    'alarm.test_title': "Prova sensori",
    'alarm.test_start': "Inizia",
    'alarm.test_stop': "Finisci",
    'alarm.test_text': "Apri e chiudi ogni porta e finestra: ogni sensore si spunta e la sirena non suona (30 min).",
    'alarm.test_running': "Prova in corso: {done} sensori su {total} hanno risposto.",
    'alarm.test_ok': "✓ risponde",
    'alarm.test_wait': "da provare",
    'alarm.opts_title': "Funzioni della centrale",
    'alarm.opts_sub': "Anti-rapina, blocco, promemoria, orario, bip",
    'alarm.on': "Attivo",
    'alarm.off': "Spento",
    'alarm.o_duress': "Codice anti-rapina",
    'alarm.o_duress_sub': "Il tuo PIN con l'ultima cifra +1 (es. 4711 → 4712) disinserisce come sempre e avvisa gli altri di nascosto.",
    'alarm.o_block': "Non inserire con sensori aperti o guasti",
    'alarm.o_block_sub': "Come una centrale vera: vanno chiusi o esclusi. Spento = avvisa e inserisce.",
    'alarm.o_remind': "Promemoria quando uscite tutti",
    'alarm.o_remind_sub': "Se tutte le persone scelte sono fuori e l'allarme è spento arriva una notifica con “Inserisci Fuori casa”.",
    'alarm.o_persons': "Persone",
    'alarm.o_no_persons': "Nessuna persona in Home Assistant.",
    'alarm.o_auto': "Inserimento a orario",
    'alarm.o_auto_time': "Ora (vuoto = spento)",
    'alarm.o_auto_hint': "Nessun giorno scelto = tutti i giorni. Inserisce solo se l'allarme è spento.",
    'alarm.o_beep': "Bip durante il tempo d'ingresso",
    'alarm.o_beep_sub': "Un bip breve e piano ogni 5 s finché non disinserisci.",
    'alarm.o_chime': "Gong",
    'alarm.o_chime_sub': "Allarme spento: un bip quando si apre una porta o una finestra.",
    'alarm.o_beep_sirens': "Sirene per bip e gong",
    'alarm.o_trigger': 'Quando scatta l’allarme',
    'alarm.o_covers': 'Tapparelle da abbassare',
    'alarm.o_lights': 'Luci da accendere',
    'alarm.o_lights_off': 'Rispegnile al disinserimento',
    'alarm.o_lights_off_sub': 'Solo le luci accese dall’allarme; quelle già accese restano accese.',
    'alarm.o_trigger_hint': 'Con fumo, gas o calore le tapparelle restano come sono: le finestre servono per uscire.',
    'alarm.o_none': 'Nessuna in Home Assistant.',
    'alarm.o_search': 'Cerca…',
    'alarm.o_confirm': "Doppia conferma entro (s)",
    'alarm.o_battery': "Batteria scarica sotto (%)",
    'alarm.arm_title': "Inserisci: {what}",
    'alarm.arm_now': "Inserisci subito",
    'alarm.arm_now_sub': "Senza tempo di uscita",
    'alarm.arm_later': "Oppure con un ritardo (massimo 5 minuti)",
    'alarm.arm_wheel_hint': "Gira la rotella per scegliere minuti e secondi.",
    'alarm.arm_in': "Inserisci tra {time}",
    'alarm.arm_notify_hint': "Quando l'allarme si attiva ricevi una notifica.",
    'alarm.user_phones': "Telefoni di questo utente",
    'alarm.user_phones_hint': "Ricevono \"allarme inserito\" quando questo utente inserisce con il ritardo. Nessuno scelto: tutti i telefoni.",
    'alarm.disclaimer': "Allarme non certificato: fornito così com'è, senza responsabilità per mancati interventi o falsi allarmi.",
    'vk.title': "Tastierino virtuale",
    'vk.sub': "Codice e tasto, come sul tastierino",
    'vk.hint': "Digita il tuo codice, poi premi un tasto: esegue le tue azioni come il tastierino vero.",
    'vk.ok': "Ciao {name}: {count} azioni eseguite",
    'vk.alarm': "allarme: {state}",
    'vk.alarm_no': "nessun permesso sull'allarme",
    'vk.wrong': "Codice sconosciuto",
    'vk.locked': "Troppi codici errati: riprova tra {seconds} s",
    'vk.tamper': "Tastierino bloccato (coperchio aperto)",
    'alarm.cameras': "Telecamere ({count})",
    'alarm.cam_none': "Ancora nessuna telecamera nell'allarme.",
    'alarm.cam_found': "Nuove telecamere trovate: scegli la zona, poi tocca",
    'alarm.cam_online': "Collegata · rilevamento persona attivo",
    'alarm.cam_offline': "Non raggiungibile",
    'alarm.silence': "Ferma la sirena",
    'alarm.silence_sub': "L'allarme resta attivo e continua a sorvegliare",
    'alarm.silence_done': "Sirena fermata: l'allarme resta attivo.",
    'alarm.events': "Ultimi eventi",
    'alarm.events_all': "Vedi tutti ({count})",
    'alarm.events_none': "Ancora nessun evento.",
    'alarm.zones_manage': "Le tue zone",
    'alarm.zones_manage_hint': "Crea le zone che vuoi, poi metti ogni sensore nella sua zona. \"Notte\" = la inserisce la modalità Notte.",
    'alarm.zone_count': "{count} sensori/telecamere",
    'alarm.zone_night': "Notte",
    'alarm.zone_rename': "Rinomina",
    'alarm.zone_save': "Salva",
    'alarm.zone_new_ph': "Nuova zona, es. Interno",
    'alarm.zone_add': "Aggiungi",
    'alarm.move_to': "Zona di questo sensore",
    'alarm.zones_title': "Zone",
    'alarm.zone_on': "Inserita",
    'alarm.zone_off': "Disinserita",
    'alarm.zone_leaving': "In uscita…",
    'alarm.zone_arm': "Inserisci",
    'alarm.zone_disarm': "Disinserisci",
    'alarm.pin_title_zone': "Disinserisci: {zone}",
    'alarm.bar_arming': "Inserimento: {mode}",
    'alarm.bar_leave': "Esci e chiudi la porta: l'allarme si attiva quando il conto arriva a 0.",
    'alarm.bar_armed': "Allarme attivo · {mode}",
    'alarm.bar_pending': "Disinserisci adesso",
    'alarm.bar_pending_sub': "Digita il PIN prima che parta la sirena.",
    'alarm.bar_triggered_sub': "Ferma la sirena o disinserisci con il PIN.",
    'alarm.disarmed': 'Disinserito',
    'alarm.armed_away': 'Fuori casa',
    'alarm.armed_night': 'Notte',
    'alarm.arming': 'Uscita in corso…',
    'alarm.pending': 'Disinserisci adesso',
    'alarm.triggered': 'ALLARME',
    'alarm.by': 'da {name}',
    'alarm.zones_on': 'Zone attive: {zones}',
    'alarm.all_ready': 'Tutti i {count} sensori rispondono.',
    'alarm.problems': '{count} sensori da controllare',
    'alarm.mode_away': 'Fuori casa',
    'alarm.mode_night': 'Notte',
    'alarm.mode_off': 'Disinserisci',
    'alarm.sensors_btn': 'Sensori e zone',
    'alarm.tab_overview': 'Stato', 'alarm.tab_zones': 'Zone e sensori',
    'alarm.ai_title': 'Conferma con l’IA prima della sirena',
    'alarm.ai_text': 'Quando una telecamera vede una persona, l’IA guarda le foto: nessuna persona → niente sirena. Se non risponde in tempo, la sirena suona comunque.',
    'alarm.ai_off': 'Nessuna IA (sirena subito)', 'alarm.ai_missing': 'Nessuna IA in Home Assistant: aggiungi per esempio Google Gemini (crea un’entità AI Task).',
    'alarm.ai_frames': 'Fotogrammi all’IA', 'alarm.ai_courier': 'Corriere o postino: solo notifica',
    'alarm.ai_courier_sub': 'Tutti ricevono la foto, la sirena non suona. Un ladro travestito da corriere non farebbe suonare la sirena: spegnilo se preferisci.',
    'alarm.cam_hint': 'Dove conta una persona', 'alarm.cam_hint_ph': 'es. solo dentro il cancello, non chi guarda da fuori',
    'alarm.cam_hint_save': 'Salva', 'alarm.cam_hint_saved': 'Salvato: l’IA lo userà.', 'alarm.tab_cameras': 'Telecamere',
    'alarm.tab_phones': 'Telefoni', 'alarm.tab_tests': 'Prove',
    'alarm.ov_count': '{sensors} sensori · {zones} zone · {cameras} telecamere',
    'alarm.ov_all_ok': 'Tutti i sensori rispondono', 'alarm.ov_check': 'Da controllare ({count})',
    'alarm.ov_phones': '{count} telefoni ricevono l’allarme', 'alarm.ov_no_phones': 'Nessun telefono riceve ancora l’allarme',
    'alarm.ov_new': 'Cerca nuovi sensori e telecamere',
    'alarm.zone_sensors': '{count} sensori', 'alarm.zone_problems': '{count} da controllare',
    'alarm.sensors_sub': 'Ronda, regole, nuovi sensori',
    'alarm.pin_title_arm': 'Inserisci: {mode}',
    'alarm.pin_title_disarm': 'Disinserisci',
    'alarm.pin_sub': 'Il PIN del tuo utente. Viene controllato in Home Assistant.',
    'alarm.done_arm': 'Inserito.',
    'alarm.done_disarm': 'Disinserito.',
    'alarm.open_warning': "Aperti: {names}. Se cambiano stato scatta l'allarme.",
    'alarm.new_found': 'Nuovi sensori trovati',
    'alarm.add_to': 'Aggiungi a {zone}',
    'alarm.search': 'Cerca di nuovo sensori e telecamere',
    'alarm.none_found': 'Nessun nuovo sensore porta, finestra o movimento.',
    'alarm.patrol': 'Fai la ronda',
    'alarm.patrol_title': 'Ronda dei sensori',
    'alarm.patrol_text': "Ogni sensore Zigbee deve dare segni di vita. Un sensore muto o sparito viene segnalato, anche all'inserimento.",
    'alarm.patrol_ok': 'Tutti i sensori rispondono.',
    'alarm.seen_ago': '{time} fa',
    'alarm.missing': 'non disponibile',
    'alarm.silent': 'muto da {hours} h',
    'alarm.rule_contact': 'Contatto',
    'alarm.rule_motion': 'Movimento',
    'alarm.rule_delay': 'Ritardo ingresso',
    'alarm.rule_close': 'Scatta anche chiudendo',
    'alarm.rule_night': 'Anche di notte',
    'alarm.remove': 'Togli',
    'alarm.no_sensors': 'Ancora nessun sensore in questa zona.',
    'alarm.saved': 'Salvato.',
    'alarm.user_title': 'Allarme: {name}',
    'alarm.can_arm': 'Inserire',
    'alarm.can_disarm': 'Disinserire',
    'alarm.what': 'Cosa può fare',
    'alarm.zones': 'Zone (nessuna scelta = tutte)',
    'alarm.days': 'Giorni (nessuno scelto = tutti)',
    'alarm.from': 'Dalle',
    'alarm.to': 'Alle',
    'alarm.hours_hint': 'Lascia vuoti per qualsiasi ora.',
    'alarm.save': 'Salva permessi',
    'alarm.link': 'Web app (senza tastierino)',
    'alarm.link_text': "Un link personale più il PIN dell'utente. Il link si vede una volta sola: invialo subito.",
    'alarm.link_active': 'Link attivo',
    'alarm.link_none': 'Nessun link',
    'alarm.link_create': 'Crea link',
    'alarm.link_new': 'Nuovo link (il vecchio smette)',
    'alarm.link_revoke': 'Revoca',
    'alarm.link_copy': 'Copia',
    'alarm.link_share': 'Condividi',
    'alarm.link_copied': 'Link copiato.',
    'alarm.link_revoked': 'Link revocato.',
    'alarm.link_needs_pin': 'Prima dai un PIN a questo utente.',
    'alarm.watch_link': 'Link per lo smartwatch',
    'alarm.watch_text': 'Una pagina mini senza telefono: manda questo link a te stesso con Messaggi e toccalo sull’Apple Watch (o aprilo nel browser dell’orologio). Le zone sono sempre aggiornate.',
    'alarm.watch_copied': 'Link per l’orologio copiato.',
    'alarm.share_text': "Il tuo link per inserire e disinserire l'allarme (serve anche il tuo PIN):",
    'tag.alarm': 'Allarme',
    'tag.alarm_zones': 'Allarme: {zones}',
    'tag.web': 'Web app',
    'day.0': 'Lun',
    'day.1': 'Mar',
    'day.2': 'Mer',
    'day.3': 'Gio',
    'day.4': 'Ven',
    'day.5': 'Sab',
    'day.6': 'Dom',
    'tamper.title': 'Allarme coperchio',
    'tamper.reactivate': 'Per riattivarlo',
    'tamper.step1': 'Chiudi il coperchio',
    'tamper.step1_open': 'Il sensore lo vede ancora aperto',
    'tamper.step1_closed': 'Il sensore vede il coperchio chiuso',
    'tamper.step2': 'Sblocca con il PIN operatore',
    'tamper.step2_text': 'Sul tastierino: PIN operatore, poi ARMA TUTTO. Oppure da qui.',
    'tamper.unlock_here': 'Sblocca da qui',
    'users.title': 'Utenti {count}',
    'users.search_placeholder': 'Cerca per nome',
    'users.search_aria': 'Cerca per nome',
    'users.none_match': 'Nessun utente con questo nome.',
    'users.none': 'Nessun utente. Premi "Nuovo utente".',
    'users.new': 'Nuovo utente',
    'users.change_admin': 'Cambia PIN admin',
    'users.switch_on': 'Attivo',
    'users.switch_off': 'Disattivato',
    'users.saved': 'Modifiche salvate.',
    'users.created': 'Utente "{name}" creato.',
    'users.deleted': 'Utente "{name}" eliminato.',
    'users.save_failed': 'Salvataggio non riuscito',
    'users.delete_failed': 'Eliminazione non riuscita',
    'users.op_failed': 'Operazione non riuscita',
    'users.name_required': 'Inserisci il nome.',
    'users.pin_or_card': 'Inserisci un PIN o leggi una tessera.',
    'users.pin_length': 'Il PIN deve avere da 4 a 8 cifre.',
    'users.until_after': 'La data di fine deve essere dopo quella di inizio.',
    'users.read_card_ok': 'Tessera letta.',
    'users.read_card_none': 'Nessuna tessera letta in {seconds} secondi. Riprova.',
    'users.read_failed': 'Lettura non riuscita',
    'users.choose_entity': 'Scegli un\'entità.',
    'users.format_error': 'Scrivi il servizio nella forma dominio.servizio.',
    'tag.pin': 'PIN',
    'tag.rfid': 'Tessera',
    'tag.temp_until': 'fino al {date}',
    'tag.temp': 'temporaneo',
    'tag.off': 'Disattivato',
    'newuser.title_new': 'Nuovo utente',
    'newuser.title_edit': 'Modifica: {name}',
    'step.who': 'Chi è',
    'step.how': 'Come entra',
    'step.what': 'Cosa succede',
    'newuser.name_label': 'Come si chiama?',
    'newuser.name_placeholder': 'Es: Mario Rossi',
    'newuser.name_hint': 'Il nome compare nel registro e nelle notifiche.',
    'newuser.next': 'Avanti',
    'newuser.save_edit': 'Salva modifiche',
    'newuser.save_new': 'Crea utente',
    'entry.current_pin': 'PIN attuale',
    'entry.no_pin': 'Questo utente non ha un PIN.',
    'entry.show_pin': 'Mostra il PIN',
    'entry.hide_pin': 'Nascondi il PIN',
    'entry.pin_to_type': 'PIN da digitare',
    'entry.keep_pin': '(lascia vuoto per non cambiarlo)',
    'entry.pin_hint': 'Da 4 a 8 cifre. Deve essere diverso dagli altri utenti.',
    'entry.card_label': 'Tessera o portachiavi',
    'entry.optional': '(facoltativo)',
    'entry.listening': 'In ascolto… avvicina la tessera',
    'entry.read_card': 'Leggi tessera dal tastierino',
    'entry.rfid_placeholder': 'Codice RFID (oppure leggilo)',
    'entry.rfid_set': 'Tessera impostata ····{hint}: lascia vuoto per non cambiarla',
    'entry.temp_title': 'Accesso temporaneo',
    'entry.temp_sub': 'Per ospiti, corrieri, ditte',
    'entry.switch_aria': 'Accesso temporaneo',
    'entry.from': 'Dal',
    'entry.until': 'Al',
    'entry.uses': 'Numero di accessi',
    'actions.title': 'Quando entra, cosa succede?',
    'actions.search': 'Cerca tra {count} automazioni, scene, script, luci…',
    'actions.no_match': 'Niente con questo nome.',
    'actions.more': 'Qui sopra ci sono solo le prime: cerca per trovare le altre {count}.',
    'actions.none': 'Nessuna azione disponibile: non ci sono luci, serrature o script in Home Assistant.',
    'actions.picker_aria': 'Quale tasto attiva {title}',
    'actions.key_aria': 'Tasto: {label}',
    'actions.entity': 'Entità',
    'actions.service': 'Servizio',
    'actions.name': 'Nome',
    'actions.choose': '— Scegli —',
    'actions.service_placeholder': 'es: light.turn_on',
    'actions.name_placeholder': 'Es: Apri il cancello',
    'actions.custom_open': 'Azione personalizzata',
    'actions.add': 'Aggiungi',
    'actions.cancel': 'Annulla',
    'actions.custom_default_title': '{service} su {entity}',
    'verb.open': 'Apri',
    'verb.on': 'Accendi',
    'verb.activate': 'Attiva',
    'verb.run': 'Avvia',
    'verb.disarm': 'Disinserisci',
    'preset.title': '{verb} {name}',
    'delete.ask': 'Elimina utente',
    'delete.confirm_title': 'Eliminare {name}?',
    'delete.cannot_undo': 'Non si può annullare.',
    'delete.yes': 'Sì, elimina',
    'copy.title': 'Copia su altro tastierino',
    'copy.text': 'Copia l\'utente com\'è salvato: nome, PIN, tessera e azioni. Controlla le azioni: le entità possono essere diverse sull\'altro tastierino.',
    'copy.keypad': 'Tastierino',
    'copy.start': 'Copia',
    'copy.done': 'Utente "{name}" copiato su {keypad}. Controlla le sue azioni: possono essere diverse.',
    'copy.target_title': 'PIN admin di destinazione',
    'copy.target_sub': 'Del tastierino {keypad}',
    'addkp.title': 'Aggiungi tastierino',
    'addkp.discover_text': 'Legge l\'elenco dei dispositivi da Zigbee2MQTT. Se il tastierino non compare, scrivilo a mano qui sotto.',
    'addkp.discover': 'Cerca tastierini',
    'addkp.searching': 'Ricerca in corso…',
    'addkp.found': 'Trovati',
    'addkp.none': 'Nessun tastierino trovato. Controlla che Zigbee2MQTT sia acceso e il tastierino collegato.',
    'addkp.name_label': 'Nome del tastierino',
    'addkp.topic_label': 'Topic MQTT',
    'addkp.name_placeholder': 'es: tastierino_garage',
    'addkp.topic_placeholder': 'zigbee2mqtt/tastierino_garage',
    'addkp.create': 'Aggiungi tastierino',
    'addkp.need_name': 'Scrivi il nome del tastierino.',
    'addkp.need_topic': 'Il topic deve avere la forma zigbee2mqtt/nome.',
    'addkp.created': 'Tastierino "{name}" aggiunto. Compare tra i tastierini tra qualche secondo.',
    'addkp.already': 'Questo tastierino è già aggiunto.',
    'addkp.check': 'Controlla nome e topic del tastierino.',
    'addkp.cancelled': 'Aggiunta annullata.',
    'addkp.failed': 'Aggiunta non riuscita',
    'addkp.discover_failed': 'Ricerca non riuscita',
    'sos.title': 'Tasto SOS',
    'sos.text': 'Azioni globali: partono con il tasto SOS, per tutti, anche senza codice.',
    'sos.none': 'Nessuna azione SOS: il tasto SOS registra solo l\'evento.',
    'sos.remove': 'Rimuovi',
    'sos.remove_aria': 'Rimuovi {name}',
    'sos.add_open': 'Aggiungi azione SOS',
    'sos.add': 'Aggiungi',
    'sos.cancel': 'Annulla',
    'sos.service_placeholder': 'es: siren.turn_on',
    'sos.name_placeholder': 'Es: Sirena cortile',
    'sos.pick_entity': 'Scegli un\'entità.',
    'sos.service_format': 'Scrivi il servizio nella forma dominio.servizio.',
    'sos.added': 'Azione SOS aggiunta.',
    'sos.removed': 'Azione SOS rimossa.',
    'sos.op_failed': 'Operazione non riuscita',
    'sos.default_name': 'SOS {entity}',
    'operator.title': 'Menu operatore',
    'operator.status': 'Stato',
    'operator.cover': 'Coperchio',
    'operator.cover_open': 'Aperto',
    'operator.cover_closed': 'Chiuso',
    'operator.antitamper': 'Blocco anti-manomissione',
    'operator.active': 'Attivo',
    'operator.none': 'Nessuno',
    'installer.title': 'Modalità installatore',
    'installer.text': 'Il tastierino funziona anche con il coperchio aperto.',
    'installer.remaining': 'rimasti',
    'installer.stop': 'Termina ora',
    'installer.start': 'Attiva per {minutes} minuti',
    'installer.on_msg': 'Modalità installatore attiva per {minutes} minuti.',
    'installer.off_msg': 'Modalità installatore spenta.',
    'duration.minutes': '{minutes} min',
    'test.title': 'Prova un codice',
    'test.text': 'Dice di chi è, senza aprire niente.',
    'test.button': 'Prova',
    'test.aria': 'Codice da provare',
    'test.user_active': 'utente attivo',
    'test.user_inactive': 'non valido adesso',
    'test.none': 'Nessun utente con questo codice',
    'test.failed': 'Prova non riuscita',
    'operator.change_pin': 'Cambia PIN operatore',
    'pin.title.admin': 'PIN admin',
    'pin.sub.admin': 'Per gestire gli utenti del tastierino',
    'pin.title.operator': 'PIN operatore',
    'pin.sub.operator': 'Per il menu operatore',
    'pin.title.unlock': 'PIN operatore',
    'pin.sub.unlock': 'Per sbloccare il tastierino dopo il tamper',
    'pin.title.newOperator': 'Nuovo PIN operatore',
    'pin.sub.newOperator': 'Da 4 a 8 cifre',
    'pin.title.confirmOperator': 'Ripeti il PIN operatore',
    'pin.sub.confirmOperator': 'Per confermare',
    'pin.title.setupAdmin': 'Scegli il PIN admin',
    'pin.sub.setupAdmin': 'Da 4 a 8 cifre. Non usare valori di esempio',
    'pin.title.confirmAdmin': 'Ripeti il PIN admin',
    'pin.sub.confirmAdmin': 'Per confermare',
    'pin.title.setupOperator': 'Scegli il PIN operatore',
    'pin.sub.setupOperator': 'Da 4 a 8 cifre, diverso dal PIN admin',
    'pin.title.confirmSetupOperator': 'Ripeti il PIN operatore',
    'pin.sub.confirmSetupOperator': 'Per confermare',
    'pin.title.revealPin': 'PIN admin',
    'pin.sub.revealPin': 'Per vedere il PIN di questo utente',
    'pin.title.changeAdminCurrent': 'PIN admin attuale',
    'pin.sub.changeAdminCurrent': 'Per cambiarlo',
    'pin.title.changeAdminNew': 'Nuovo PIN admin',
    'pin.sub.changeAdminNew': 'Da 4 a 8 cifre, diverso dal PIN operatore',
    'pin.title.changeAdminConfirm': 'Ripeti il nuovo PIN admin',
    'pin.sub.changeAdminConfirm': 'Per confermare',
    'pin.title.copyUser': 'PIN admin di destinazione',
    'pin.title.default': 'PIN',
    'pin.reset_sent_to': "Codice inviato a: {devices}.",
    'pin.reset_failed_to': "Non riuscito: {devices}.",
    'pin.reset_paste': "Incolla il codice",
    'pin.title.resetCode': "Codice dal telefono",
    'pin.sub.resetCode': "Scrivi le 6 cifre arrivate con la notifica (valgono 10 minuti).",
    'pin.title.resetNew': "Nuovo PIN",
    'pin.sub.resetNew': "Da 4 a 8 cifre; PIN admin e operatore devono essere diversi.",
    'pin.title.resetConfirm': "Ripeti il nuovo PIN",
    'pin.sub.resetConfirm': "Scrivi di nuovo il nuovo PIN.",
    'pin.reset_text': "Sul telefono collegato al tuo account di Home Assistant arriva una notifica con un codice di 6 cifre. Con il codice scegli il nuovo PIN.",
    'pin.reset_ask_admin': "Solo un amministratore di Home Assistant può reimpostare un PIN: chiedigli di aprire questa card con il suo account.",
    'pin.reset_send': "Invia il codice al mio telefono",
    'pin.reset_sent': "Codice inviato a {count} telefono/i.",
    'pin.reset_code_six': "Il codice ha 6 cifre.",
    'pin.forgot_operator': "Ho dimenticato il PIN operatore",
    'pin.forgot_admin': "Ho dimenticato il PIN admin",
    'pin.enter': 'Entra',
    'pin.delete_aria': 'Cancella',
    'pin.digits_aria': '{count} cifre inserite',
    'pin.mismatch': 'I PIN non corrispondono. Riprova.',
    'pin.admin_changed': 'PIN admin cambiato.',
    'pin.operator_changed': 'PIN operatore cambiato.',
    'pin.admin_saved': 'PIN admin salvato.',
    'pin.operator_saved': 'PIN operatore salvato. La configurazione è completa.',
    'pin.unlocked': 'Tastierino sbloccato. Ora accetta di nuovo i codici.',
    'pin.not_set_yet': 'PIN non ancora impostato: completa la configurazione.',
    'pin.wrong_admin': 'PIN admin non corretto',
    'pin.wrong_operator': 'PIN operatore non corretto',
    'pin.locked': 'Troppi tentativi errati. Riprova tra {seconds} secondi.',
    'pin.op_failed': 'Operazione non riuscita',
    'editor.entity': 'Sensore del tastierino',
    'editor.title': 'Titolo',
    'editor.lock_timeout': 'Minuti prima del blocco automatico',
    'editor.language': 'Lingua',
    'editor.lang_auto': 'Automatica (Home Assistant)',
  },
  de: {
    'card.default_title': 'Zutrittskontrolle',
    'footer': 'RFID-Zutrittskontrolle v{version}',
    'loading': 'Wird geladen…',
    'error.entity_required': 'Bitte "entity" auf den Sensor der RFID-Zutrittskontrolle setzen',
    'lock_exit': 'Sperren und beenden',
    'back': 'Zurück',
    'help.button': 'Hilfe · Videos',
    'help.title': 'Hilfe',
    'help.text': 'Kurze Videos, eines pro Bereich. Tippe auf einen Bereich.',
    'help.s1': 'Erste Schritte', 'help.s2': 'Benutzer', 'help.s3': 'Alarmrechte und Web-App', 'help.s4': 'Sensoren, Zonen und Handys',
    'help.s5': 'Scharfschalten und Zentralen-Funktionen', 'help.s6': 'Smartwatch', 'help.s7': 'PIN vergessen',
    'help.video_note': 'Die Videos sind auf Englisch.',
    'status.tamper_open_title': 'Gehäuse offen',
    'status.tamper_locked_title': 'Nach dem Öffnen des Gehäuses gesperrt',
    'status.no_codes': 'Die Tastatur nimmt keinen Code an.',
    'status.installer_title': 'Installateurmodus aktiv',
    'status.installer_text': 'Die Tastatur funktioniert auch bei geöffnetem Gehäuse.',
    'status.locked_title': 'Zu viele Fehlcodes',
    'status.locked_text': 'Erneut versuchen in {seconds} Sekunden.',
    'status.ok_title': 'Alles in Ordnung',
    'status.ok_text': 'Die Tastatur nimmt Codes an.',
    'keypad.switch_aria': 'Tastatur',
    'keypad.already_added': 'bereits hinzugefügt',
    'keypad.disarm': 'Schloss offen',
    'keypad.arm_all_zones': 'Schloss zu',
    'keypad.arm_day_zones': 'Zuhause',
    'keypad.arm_night_zones': 'Nacht',
    'keypad.any': 'Beliebige Taste',
    'setup.title': 'Ersteinrichtung',
    'setup.text_both': 'Lege die Admin-PIN und die Bediener-PIN dieser Tastatur fest. Keine Beispielwerte verwenden.',
    'setup.text_operator': 'Lege die Bediener-PIN dieser Tastatur fest. Keine Beispielwerte verwenden.',
    'setup.button_both': 'PINs festlegen',
    'setup.button_operator': 'Bediener-PIN festlegen',
    'home.stat': 'aktive Benutzer von {total}',
    'home.view_alarm': 'Alarm anzeigen',
    'home.manage': 'Benutzer verwalten',
    'home.manage_sub': 'Hinzufügen, bearbeiten, deaktivieren',
    'home.operator': 'Bediener-Menü',
    'home.operator_sub': 'Gehäuse, Installateur, Code testen',
    'home.last_access': 'Letzte Zugriffe',
    'alarm.title': 'Alarmanlage',
    'alarm.ph_title': "Telefone und Uhren",
    'alarm.ph_phone': "Telefon",
    'alarm.ph_watch': "Uhr",
    'alarm.ph_follows': "Uhr · folgt dem iPhone",
    'alarm.ph_on': "Benachrichtigungen an",
    'alarm.ph_off': "Benachrichtigungen an",
    'alarm.ph_test': "Test",
    'alarm.ph_refresh': "Suchen",
    'alarm.ph_hint': "Automatisch über die Home-Assistant-App gefunden. Eine Apple Watch bekommt, was ihr iPhone bekommt. Ein neues Telefon oder eine neue Uhr wird per Benachrichtigung angeboten.",
    'alarm.ph_added': "Dieses Gerät bekommt jetzt die Alarm-Benachrichtigungen.",
    'alarm.ph_removed': "Dieses Gerät bekommt keine Alarm-Benachrichtigungen mehr.",
    'alarm.ph_sent': "Testbenachrichtigung gesendet.",
    'alarm.o_save': "Speichern",
    'alarm.bypassed_ok': "Ausgeschlossen ✓",
    'alarm.arm_problems': "Vor dem Scharfschalten prüfen",
    'alarm.p_open': "Offen",
    'alarm.p_missing': "Antwortet nicht",
    'alarm.bypass': "Ausschließen",
    'alarm.bypass_hint': "Ausgeschlossene Sensoren bleiben bis zum Unscharfschalten aus.",
    'alarm.bypass_block': "Schließen oder ausschließen: so wird die Anlage nicht scharf.",
    'alarm.bypassed': "Ausgeschlossen",
    'alarm.rule_always': "24 Stunden",
    'alarm.rule_24h': "Immer aktiv (24 h)",
    'alarm.rule_confirm': "Doppelte Bestätigung",
    'alarm.battery': "Batterie {level}%",
    'alarm.test_title': "Sensortest",
    'alarm.test_start': "Starten",
    'alarm.test_stop': "Beenden",
    'alarm.test_text': "Öffne und schließe jede Tür und jedes Fenster: jeder Sensor wird abgehakt, die Sirene bleibt stumm (30 Min.).",
    'alarm.test_running': "Test läuft: {done} von {total} Sensoren haben geantwortet.",
    'alarm.test_ok': "✓ antwortet",
    'alarm.test_wait': "zu testen",
    'alarm.opts_title': "Zentralen-Funktionen",
    'alarm.opts_sub': "Bedrohungscode, Sperre, Erinnerung, Zeitplan, Pieptöne",
    'alarm.on': "An",
    'alarm.off': "Aus",
    'alarm.o_duress': "Bedrohungscode",
    'alarm.o_duress_sub': "Deine PIN mit letzter Ziffer +1 (z. B. 4711 → 4712) schaltet wie immer unscharf und warnt die anderen still.",
    'alarm.o_block': "Nicht scharf schalten mit offenen oder gestörten Sensoren",
    'alarm.o_block_sub': "Wie bei einer echten Zentrale: schließen oder ausschließen. Aus = warnen und scharf schalten.",
    'alarm.o_remind': "Erinnerung, wenn alle gehen",
    'alarm.o_remind_sub': "Sind alle gewählten Personen weg und die Anlage ist aus, kommt eine Benachrichtigung mit “Abwesend scharf”.",
    'alarm.o_persons': "Personen",
    'alarm.o_no_persons': "Keine Person in Home Assistant.",
    'alarm.o_auto': "Zeitgesteuert scharf schalten",
    'alarm.o_auto_time': "Uhrzeit (leer = aus)",
    'alarm.o_auto_hint': "Kein Tag gewählt = jeden Tag. Schaltet nur, wenn die Anlage aus ist.",
    'alarm.o_beep': "Piepton während der Eingangszeit",
    'alarm.o_beep_sub': "Alle 5 s ein kurzer, leiser Piepton bis zum Unscharfschalten.",
    'alarm.o_chime': "Gong",
    'alarm.o_chime_sub': "Anlage aus: ein Piepton, wenn sich eine Tür oder ein Fenster öffnet.",
    'alarm.o_beep_sirens': "Sirenen für Piepton und Gong",
    'alarm.o_trigger': 'Wenn der Alarm auslöst',
    'alarm.o_covers': 'Rollläden schließen',
    'alarm.o_lights': 'Lichter einschalten',
    'alarm.o_lights_off': 'Beim Unscharfschalten wieder aus',
    'alarm.o_lights_off_sub': 'Nur die Lichter, die der Alarm eingeschaltet hat; die anderen bleiben an.',
    'alarm.o_trigger_hint': 'Bei Rauch, Gas oder Hitze bleiben die Rollläden, wie sie sind: die Fenster braucht man zur Flucht.',
    'alarm.o_none': 'Keine in Home Assistant.',
    'alarm.o_search': 'Suchen…',
    'alarm.o_confirm': "Doppelte Bestätigung innerhalb (s)",
    'alarm.o_battery': "Batterie schwach unter (%)",
    'alarm.arm_title': "Scharf schalten: {what}",
    'alarm.arm_now': "Sofort scharf schalten",
    'alarm.arm_now_sub': "Ohne Ausgangszeit",
    'alarm.arm_later': "Oder mit Verzögerung (max. 5 Minuten)",
    'alarm.arm_wheel_hint': "Drehe das Rad, um Minuten und Sekunden zu wählen.",
    'alarm.arm_in': "Scharf in {time}",
    'alarm.arm_notify_hint': "Sobald die Anlage scharf ist, bekommst du eine Benachrichtigung.",
    'alarm.user_phones': "Telefone dieses Benutzers",
    'alarm.user_phones_hint': "Sie bekommen \"Anlage scharf\", wenn dieser Benutzer mit Verzögerung scharf schaltet. Keins gewählt: alle Telefone.",
    'alarm.disclaimer': "Keine zertifizierte Alarmanlage: ohne Gewähr, keine Haftung für ausgebliebene Auslösungen oder Fehlalarme.",
    'vk.title': "Virtuelles Tastenfeld",
    'vk.sub': "Code und Taste, wie am Tastenfeld",
    'vk.hint': "Code eingeben, dann eine Taste drücken: führt deine Aktionen aus wie das echte Tastenfeld.",
    'vk.ok': "Hallo {name}: {count} Aktionen ausgeführt",
    'vk.alarm': "Alarm: {state}",
    'vk.alarm_no': "keine Alarmberechtigung",
    'vk.wrong': "Unbekannter Code",
    'vk.locked': "Zu viele falsche Codes: erneut in {seconds} s",
    'vk.tamper': "Tastenfeld gesperrt (Deckel offen)",
    'alarm.cameras': "Kameras ({count})",
    'alarm.cam_none': "Noch keine Kamera in der Alarmanlage.",
    'alarm.cam_found': "Neue Kameras gefunden: Zone wählen, dann tippen",
    'alarm.cam_online': "Verbunden · Personenerkennung aktiv",
    'alarm.cam_offline': "Nicht erreichbar",
    'alarm.silence': "Sirene stoppen",
    'alarm.silence_sub': "Die Anlage bleibt scharf und wacht weiter",
    'alarm.silence_done': "Sirene gestoppt: die Anlage bleibt scharf.",
    'alarm.events': "Letzte Ereignisse",
    'alarm.events_all': "Alle anzeigen ({count})",
    'alarm.events_none': "Noch keine Ereignisse.",
    'alarm.zones_manage': "Deine Zonen",
    'alarm.zones_manage_hint': "Lege die Zonen an, die du willst, und ordne jeden Sensor zu. \"Nacht\" = vom Nachtmodus scharf geschaltet.",
    'alarm.zone_count': "{count} Sensoren/Kameras",
    'alarm.zone_night': "Nacht",
    'alarm.zone_rename': "Umbenennen",
    'alarm.zone_save': "Speichern",
    'alarm.zone_new_ph': "Neue Zone, z. B. Innen",
    'alarm.zone_add': "Hinzufügen",
    'alarm.move_to': "Zone dieses Sensors",
    'alarm.zones_title': "Zonen",
    'alarm.zone_on': "Scharf",
    'alarm.zone_off': "Unscharf",
    'alarm.zone_leaving': "Ausgang…",
    'alarm.zone_arm': "Scharf",
    'alarm.zone_disarm': "Unscharf",
    'alarm.pin_title_zone': "Unscharf: {zone}",
    'alarm.bar_arming': "Scharfschaltung: {mode}",
    'alarm.bar_leave': "Verlasse das Haus und schließe die Tür: bei 0 ist die Anlage scharf.",
    'alarm.bar_armed': "Alarm aktiv · {mode}",
    'alarm.bar_pending': "Jetzt unscharf schalten",
    'alarm.bar_pending_sub': "PIN eingeben, bevor die Sirene startet.",
    'alarm.bar_triggered_sub': "Sirene stoppen oder mit der PIN unscharf schalten.",
    'alarm.disarmed': 'Unscharf',
    'alarm.armed_away': 'Abwesend',
    'alarm.armed_night': 'Nacht',
    'alarm.arming': 'Ausgang läuft…',
    'alarm.pending': 'Jetzt unscharf schalten',
    'alarm.triggered': 'ALARM',
    'alarm.by': 'von {name}',
    'alarm.zones_on': 'Aktive Zonen: {zones}',
    'alarm.all_ready': 'Alle {count} Sensoren antworten.',
    'alarm.problems': '{count} Sensoren prüfen',
    'alarm.mode_away': 'Abwesend',
    'alarm.mode_night': 'Nacht',
    'alarm.mode_off': 'Unscharf',
    'alarm.sensors_btn': 'Sensoren und Zonen',
    'alarm.tab_overview': 'Status', 'alarm.tab_zones': 'Zonen und Sensoren',
    'alarm.ai_title': 'KI-Prüfung vor der Sirene',
    'alarm.ai_text': 'Sieht eine Kamera eine Person, schaut die KI die Fotos an: keine Person → keine Sirene. Antwortet sie nicht rechtzeitig, ertönt die Sirene trotzdem.',
    'alarm.ai_off': 'Keine KI (Sirene sofort)', 'alarm.ai_missing': 'Noch keine KI in Home Assistant: füge z. B. Google Gemini hinzu (erstellt eine AI-Task-Entität).',
    'alarm.ai_frames': 'Bilder an die KI', 'alarm.ai_courier': 'Kurier oder Postbote: nur Benachrichtigung',
    'alarm.ai_courier_sub': 'Alle bekommen das Foto, die Sirene ertönt nicht. Ein als Kurier verkleideter Einbrecher würde keine Sirene auslösen: ausschalten, wenn du willst.',
    'alarm.cam_hint': 'Wo eine Person zählt', 'alarm.cam_hint_ph': 'z. B. nur innerhalb des Tors, nicht wer von außen schaut',
    'alarm.cam_hint_save': 'Speichern', 'alarm.cam_hint_saved': 'Gespeichert: die KI nutzt es.', 'alarm.tab_cameras': 'Kameras',
    'alarm.tab_phones': 'Handys', 'alarm.tab_tests': 'Tests',
    'alarm.ov_count': '{sensors} Sensoren · {zones} Zonen · {cameras} Kameras',
    'alarm.ov_all_ok': 'Alle Sensoren antworten', 'alarm.ov_check': 'Zu prüfen ({count})',
    'alarm.ov_phones': '{count} Handys erhalten den Alarm', 'alarm.ov_no_phones': 'Noch kein Handy erhält den Alarm',
    'alarm.ov_new': 'Neue Sensoren und Kameras suchen',
    'alarm.zone_sensors': '{count} Sensoren', 'alarm.zone_problems': '{count} zu prüfen',
    'alarm.sensors_sub': 'Rundgang, Regeln, neue Sensoren',
    'alarm.pin_title_arm': 'Scharf: {mode}',
    'alarm.pin_title_disarm': 'Unscharf schalten',
    'alarm.pin_sub': 'Die PIN deines Benutzers. Sie wird in Home Assistant geprüft.',
    'alarm.done_arm': 'Scharf geschaltet.',
    'alarm.done_disarm': 'Unscharf geschaltet.',
    'alarm.open_warning': 'Offen: {names}. Ändern sie ihren Zustand, wird Alarm ausgelöst.',
    'alarm.new_found': 'Neue Sensoren gefunden',
    'alarm.add_to': 'Zu {zone} hinzufügen',
    'alarm.search': 'Erneut nach Sensoren und Kameras suchen',
    'alarm.none_found': 'Keine neuen Tür-, Fenster- oder Bewegungssensoren.',
    'alarm.patrol': 'Rundgang jetzt',
    'alarm.patrol_title': 'Sensor-Rundgang',
    'alarm.patrol_text': 'Jeder Zigbee-Sensor muss Lebenszeichen geben. Stumme oder fehlende Sensoren werden gemeldet, auch beim Scharfschalten.',
    'alarm.patrol_ok': 'Alle Sensoren antworten.',
    'alarm.seen_ago': 'vor {time}',
    'alarm.missing': 'nicht verfügbar',
    'alarm.silent': 'seit {hours} h still',
    'alarm.rule_contact': 'Kontakt',
    'alarm.rule_motion': 'Bewegung',
    'alarm.rule_delay': 'Eingangsverzögerung',
    'alarm.rule_close': 'Auch beim Schließen',
    'alarm.rule_night': 'Auch nachts',
    'alarm.remove': 'Entfernen',
    'alarm.no_sensors': 'Noch keine Sensoren in dieser Zone.',
    'alarm.saved': 'Gespeichert.',
    'alarm.user_title': 'Alarm: {name}',
    'alarm.can_arm': 'Scharf',
    'alarm.can_disarm': 'Unscharf',
    'alarm.what': 'Was dieser Benutzer darf',
    'alarm.zones': 'Zonen (keine gewählt = alle)',
    'alarm.days': 'Tage (keiner gewählt = jeden Tag)',
    'alarm.from': 'Von',
    'alarm.to': 'Bis',
    'alarm.hours_hint': 'Beide leer lassen für jede Uhrzeit.',
    'alarm.save': 'Rechte speichern',
    'alarm.link': 'Web-App (ohne Tastenfeld)',
    'alarm.link_text': 'Ein persönlicher Link plus die PIN des Benutzers. Der Link wird nur einmal angezeigt: jetzt senden.',
    'alarm.link_active': 'Link aktiv',
    'alarm.link_none': 'Kein Link',
    'alarm.link_create': 'Link erstellen',
    'alarm.link_new': 'Neuer Link (alter wird ungültig)',
    'alarm.link_revoke': 'Widerrufen',
    'alarm.link_copy': 'Kopieren',
    'alarm.link_share': 'Teilen',
    'alarm.link_copied': 'Link kopiert.',
    'alarm.link_revoked': 'Link widerrufen.',
    'alarm.link_needs_pin': 'Gib diesem Benutzer zuerst eine PIN.',
    'alarm.watch_link': 'Link für die Smartwatch',
    'alarm.watch_text': 'Eine Mini-Seite ohne Handy: schick dir diesen Link per Nachrichten und tippe ihn auf der Apple Watch an (oder öffne ihn im Browser der Uhr). Zonen immer aktuell.',
    'alarm.watch_copied': 'Link für die Uhr kopiert.',
    'alarm.share_text': 'Dein Link zum Scharf- und Unscharfschalten (du brauchst auch deine PIN):',
    'tag.alarm': 'Alarm',
    'tag.alarm_zones': 'Alarm: {zones}',
    'tag.web': 'Web-App',
    'day.0': 'Mo',
    'day.1': 'Di',
    'day.2': 'Mi',
    'day.3': 'Do',
    'day.4': 'Fr',
    'day.5': 'Sa',
    'day.6': 'So',
    'tamper.title': 'Gehäusealarm',
    'tamper.reactivate': 'Zum Wiedereinschalten',
    'tamper.step1': 'Gehäuse schließen',
    'tamper.step1_open': 'Der Sensor meldet es weiterhin als offen',
    'tamper.step1_closed': 'Der Sensor meldet das Gehäuse als geschlossen',
    'tamper.step2': 'Mit der Bediener-PIN entsperren',
    'tamper.step2_text': 'An der Tastatur: Bediener-PIN, dann ALLES SCHARF. Oder hier.',
    'tamper.unlock_here': 'Hier entsperren',
    'users.title': 'Benutzer {count}',
    'users.search_placeholder': 'Nach Name suchen',
    'users.search_aria': 'Nach Name suchen',
    'users.none_match': 'Kein Benutzer mit diesem Namen.',
    'users.none': 'Kein Benutzer. Drücke „Neuer Benutzer“.',
    'users.new': 'Neuer Benutzer',
    'users.change_admin': 'Admin-PIN ändern',
    'users.switch_on': 'Aktiv',
    'users.switch_off': 'Deaktiviert',
    'users.saved': 'Änderungen gespeichert.',
    'users.created': 'Benutzer „{name}“ angelegt.',
    'users.deleted': 'Benutzer „{name}“ gelöscht.',
    'users.save_failed': 'Speichern fehlgeschlagen',
    'users.delete_failed': 'Löschen fehlgeschlagen',
    'users.op_failed': 'Vorgang fehlgeschlagen',
    'users.name_required': 'Bitte den Namen eingeben.',
    'users.pin_or_card': 'Bitte eine PIN eingeben oder eine Karte einlesen.',
    'users.pin_length': 'Die PIN muss 4 bis 8 Ziffern haben.',
    'users.until_after': 'Das Enddatum muss nach dem Startdatum liegen.',
    'users.read_card_ok': 'Karte gelesen.',
    'users.read_card_none': 'Keine Karte in {seconds} Sekunden gelesen. Erneut versuchen.',
    'users.read_failed': 'Lesen fehlgeschlagen',
    'users.choose_entity': 'Bitte eine Entität auswählen.',
    'users.format_error': 'Den Dienst in der Form bereich.dienst eingeben.',
    'tag.pin': 'PIN',
    'tag.rfid': 'Karte',
    'tag.temp_until': 'bis {date}',
    'tag.temp': 'befristet',
    'tag.off': 'Deaktiviert',
    'newuser.title_new': 'Neuer Benutzer',
    'newuser.title_edit': 'Bearbeiten: {name}',
    'step.who': 'Wer',
    'step.how': 'Zugang',
    'step.what': 'Aktion',
    'newuser.name_label': 'Wie heißt die Person?',
    'newuser.name_placeholder': 'z. B. Max Mustermann',
    'newuser.name_hint': 'Der Name erscheint im Protokoll und in Benachrichtigungen.',
    'newuser.next': 'Weiter',
    'newuser.save_edit': 'Änderungen speichern',
    'newuser.save_new': 'Benutzer anlegen',
    'entry.current_pin': 'Aktuelle PIN',
    'entry.no_pin': 'Dieser Benutzer hat keine PIN.',
    'entry.show_pin': 'PIN anzeigen',
    'entry.hide_pin': 'PIN verbergen',
    'entry.pin_to_type': 'PIN eingeben',
    'entry.keep_pin': '(leer lassen, um sie nicht zu ändern)',
    'entry.pin_hint': '4 bis 8 Ziffern. Sie muss sich von den anderen Benutzern unterscheiden.',
    'entry.card_label': 'Karte oder Schlüsselanhänger',
    'entry.optional': '(optional)',
    'entry.listening': 'Warte… Karte an die Tastatur halten',
    'entry.read_card': 'Karte an der Tastatur lesen',
    'entry.rfid_placeholder': 'RFID-Code (oder einlesen)',
    'entry.rfid_set': 'Karte hinterlegt ····{hint}: leer lassen, um sie nicht zu ändern',
    'entry.temp_title': 'Befristeter Zugang',
    'entry.temp_sub': 'Für Gäste, Lieferdienste, Firmen',
    'entry.switch_aria': 'Befristeter Zugang',
    'entry.from': 'Ab',
    'entry.until': 'Bis',
    'entry.uses': 'Anzahl Zugänge',
    'actions.title': 'Was passiert beim Eintreten?',
    'actions.search': 'Suche in {count} Automationen, Szenen, Skripten, Lichtern…',
    'actions.no_match': 'Nichts mit diesem Namen gefunden.',
    'actions.more': 'Oben stehen nur die ersten: suche, um die anderen {count} zu finden.',
    'actions.none': 'Keine Aktion verfügbar: In Home Assistant gibt es keine Lichter, Schlösser oder Skripte.',
    'actions.picker_aria': 'Welche Taste {title} auslöst',
    'actions.key_aria': 'Taste: {label}',
    'actions.entity': 'Entität',
    'actions.service': 'Dienst',
    'actions.name': 'Name',
    'actions.choose': '— Auswählen —',
    'actions.service_placeholder': 'z. B. light.turn_on',
    'actions.name_placeholder': 'z. B. Tor öffnen',
    'actions.custom_open': 'Eigene Aktion',
    'actions.add': 'Hinzufügen',
    'actions.cancel': 'Abbrechen',
    'actions.custom_default_title': '{service} auf {entity}',
    'verb.open': 'Öffnen',
    'verb.on': 'Einschalten',
    'verb.activate': 'Aktivieren',
    'verb.run': 'Starten',
    'verb.disarm': 'Unscharf schalten',
    'preset.title': '{verb} {name}',
    'delete.ask': 'Benutzer löschen',
    'delete.confirm_title': '{name} löschen?',
    'delete.cannot_undo': 'Dies kann nicht rückgängig gemacht werden.',
    'delete.yes': 'Ja, löschen',
    'copy.title': 'Auf andere Tastatur kopieren',
    'copy.text': 'Kopiert den gespeicherten Benutzer: Name, PIN, Karte und Aktionen. Prüfe die Aktionen: Die Entitäten können auf der anderen Tastatur anders sein.',
    'copy.keypad': 'Tastatur',
    'copy.start': 'Kopieren',
    'copy.done': 'Benutzer „{name}“ auf {keypad} kopiert. Prüfe seine Aktionen: Sie können abweichen.',
    'copy.target_title': 'Admin-PIN der Ziel-Tastatur',
    'copy.target_sub': 'Für die Tastatur {keypad}',
    'addkp.title': 'Tastatur hinzufügen',
    'addkp.discover_text': 'Liest die Geräteliste aus Zigbee2MQTT. Erscheint die Tastatur nicht, unten von Hand eintragen.',
    'addkp.discover': 'Tastaturen suchen',
    'addkp.searching': 'Suche läuft…',
    'addkp.found': 'Gefunden',
    'addkp.none': 'Keine Tastatur gefunden. Prüfe, ob Zigbee2MQTT läuft und die Tastatur verbunden ist.',
    'addkp.name_label': 'Name der Tastatur',
    'addkp.topic_label': 'MQTT-Topic',
    'addkp.name_placeholder': 'z. B. tastatur_garage',
    'addkp.topic_placeholder': 'zigbee2mqtt/tastatur_garage',
    'addkp.create': 'Tastatur hinzufügen',
    'addkp.need_name': 'Bitte den Namen der Tastatur eingeben.',
    'addkp.need_topic': 'Das Topic muss die Form zigbee2mqtt/name haben.',
    'addkp.created': 'Tastatur „{name}“ hinzugefügt. Sie erscheint in wenigen Sekunden.',
    'addkp.already': 'Diese Tastatur ist bereits hinzugefügt.',
    'addkp.check': 'Name und Topic der Tastatur prüfen.',
    'addkp.cancelled': 'Hinzufügen abgebrochen.',
    'addkp.failed': 'Hinzufügen fehlgeschlagen',
    'addkp.discover_failed': 'Suche fehlgeschlagen',
    'sos.title': 'SOS-Taste',
    'sos.text': 'Allgemeine Aktionen: laufen mit der SOS-Taste, für alle, auch ohne Code.',
    'sos.none': 'Keine SOS-Aktion: die SOS-Taste protokolliert nur das Ereignis.',
    'sos.remove': 'Entfernen',
    'sos.remove_aria': '{name} entfernen',
    'sos.add_open': 'SOS-Aktion hinzufügen',
    'sos.add': 'Hinzufügen',
    'sos.cancel': 'Abbrechen',
    'sos.service_placeholder': 'z. B. siren.turn_on',
    'sos.name_placeholder': 'z. B. Sirene Hof',
    'sos.pick_entity': 'Bitte eine Entität auswählen.',
    'sos.service_format': 'Den Dienst in der Form bereich.dienst eingeben.',
    'sos.added': 'SOS-Aktion hinzugefügt.',
    'sos.removed': 'SOS-Aktion entfernt.',
    'sos.op_failed': 'Vorgang fehlgeschlagen',
    'sos.default_name': 'SOS {entity}',
    'operator.title': 'Bediener-Menü',
    'operator.status': 'Status',
    'operator.cover': 'Gehäuse',
    'operator.cover_open': 'Offen',
    'operator.cover_closed': 'Geschlossen',
    'operator.antitamper': 'Manipulationsschutz',
    'operator.active': 'Aktiv',
    'operator.none': 'Keiner',
    'installer.title': 'Installateurmodus',
    'installer.text': 'Die Tastatur funktioniert auch bei geöffnetem Gehäuse.',
    'installer.remaining': 'verbleibend',
    'installer.stop': 'Jetzt beenden',
    'installer.start': 'Für {minutes} Minuten aktivieren',
    'installer.on_msg': 'Installateurmodus für {minutes} Minuten aktiv.',
    'installer.off_msg': 'Installateurmodus aus.',
    'duration.minutes': '{minutes} Min.',
    'test.title': 'Code testen',
    'test.text': 'Zeigt, wem der Code gehört, ohne etwas zu öffnen.',
    'test.button': 'Testen',
    'test.aria': 'Zu testender Code',
    'test.user_active': 'aktiver Benutzer',
    'test.user_inactive': 'im Moment nicht gültig',
    'test.none': 'Kein Benutzer mit diesem Code',
    'test.failed': 'Test fehlgeschlagen',
    'operator.change_pin': 'Bediener-PIN ändern',
    'pin.title.admin': 'Admin-PIN',
    'pin.sub.admin': 'Zum Verwalten der Benutzer dieser Tastatur',
    'pin.title.operator': 'Bediener-PIN',
    'pin.sub.operator': 'Für das Bediener-Menü',
    'pin.title.unlock': 'Bediener-PIN',
    'pin.sub.unlock': 'Zum Entsperren der Tastatur nach Manipulation',
    'pin.title.newOperator': 'Neue Bediener-PIN',
    'pin.sub.newOperator': '4 bis 8 Ziffern',
    'pin.title.confirmOperator': 'Bediener-PIN wiederholen',
    'pin.sub.confirmOperator': 'Zur Bestätigung',
    'pin.title.setupAdmin': 'Admin-PIN festlegen',
    'pin.sub.setupAdmin': '4 bis 8 Ziffern. Keine Beispielwerte verwenden',
    'pin.title.confirmAdmin': 'Admin-PIN wiederholen',
    'pin.sub.confirmAdmin': 'Zur Bestätigung',
    'pin.title.setupOperator': 'Bediener-PIN festlegen',
    'pin.sub.setupOperator': '4 bis 8 Ziffern, anders als die Admin-PIN',
    'pin.title.confirmSetupOperator': 'Bediener-PIN wiederholen',
    'pin.sub.confirmSetupOperator': 'Zur Bestätigung',
    'pin.title.revealPin': 'Admin-PIN',
    'pin.sub.revealPin': 'Um die PIN dieses Benutzers zu sehen',
    'pin.title.changeAdminCurrent': 'Aktuelle Admin-PIN',
    'pin.sub.changeAdminCurrent': 'Zum Ändern',
    'pin.title.changeAdminNew': 'Neue Admin-PIN',
    'pin.sub.changeAdminNew': '4 bis 8 Ziffern, anders als die Bediener-PIN',
    'pin.title.changeAdminConfirm': 'Neue Admin-PIN wiederholen',
    'pin.sub.changeAdminConfirm': 'Zur Bestätigung',
    'pin.title.copyUser': 'Admin-PIN der Ziel-Tastatur',
    'pin.title.default': 'PIN',
    'pin.reset_sent_to': "Code gesendet an: {devices}.",
    'pin.reset_failed_to': "Nicht zugestellt: {devices}.",
    'pin.reset_paste': "Code einfügen",
    'pin.title.resetCode': "Code vom Telefon",
    'pin.sub.resetCode': "Gib die 6 Ziffern aus der Benachrichtigung ein (10 Minuten gültig).",
    'pin.title.resetNew': "Neue PIN",
    'pin.sub.resetNew': "4-8 Ziffern; Admin- und Bediener-PIN müssen verschieden sein.",
    'pin.title.resetConfirm': "Neue PIN wiederholen",
    'pin.sub.resetConfirm': "Gib die neue PIN noch einmal ein.",
    'pin.reset_text': "Auf das mit deinem Home-Assistant-Konto verbundene Telefon kommt eine Benachrichtigung mit einem 6-stelligen Code. Damit wählst du die neue PIN.",
    'pin.reset_ask_admin': "Nur ein Home-Assistant-Administrator kann eine PIN zurücksetzen: bitte ihn, diese Karte mit seinem Konto zu öffnen.",
    'pin.reset_send': "Code an mein Telefon senden",
    'pin.reset_sent': "Code an {count} Telefon(e) gesendet.",
    'pin.reset_code_six': "Der Code hat 6 Ziffern.",
    'pin.forgot_operator': "Bediener-PIN vergessen",
    'pin.forgot_admin': "Admin-PIN vergessen",
    'pin.enter': 'Bestätigen',
    'pin.delete_aria': 'Löschen',
    'pin.digits_aria': '{count} Ziffern eingegeben',
    'pin.mismatch': 'Die PINs stimmen nicht überein. Bitte erneut versuchen.',
    'pin.admin_changed': 'Admin-PIN geändert.',
    'pin.operator_changed': 'Bediener-PIN geändert.',
    'pin.admin_saved': 'Admin-PIN gespeichert.',
    'pin.operator_saved': 'Bediener-PIN gespeichert. Die Einrichtung ist abgeschlossen.',
    'pin.unlocked': 'Tastatur entsperrt. Sie nimmt wieder Codes an.',
    'pin.not_set_yet': 'PIN noch nicht festgelegt: Einrichtung abschließen.',
    'pin.wrong_admin': 'Admin-PIN ist falsch',
    'pin.wrong_operator': 'Bediener-PIN ist falsch',
    'pin.locked': 'Zu viele Fehlversuche. Erneut in {seconds} Sekunden versuchen.',
    'pin.op_failed': 'Vorgang fehlgeschlagen',
    'editor.entity': 'Sensor der Tastatur',
    'editor.title': 'Titel',
    'editor.lock_timeout': 'Minuten bis zur automatischen Sperre',
    'editor.language': 'Sprache',
    'editor.lang_auto': 'Automatisch (Home Assistant)',
  },
};

function rfidPickLanguage(configLang, hassLang) {
  const short = (value) => String(value || '').toLowerCase().split('-')[0];
  const configured = short(configLang);
  if (configured && configured !== 'auto') return RFID_LANGS.includes(configured) ? configured : 'en';
  const fromHass = short(hassLang);
  return RFID_LANGS.includes(fromHass) ? fromHass : 'en';
}

function rfidT(lang, key, vars) {
  const table = RFID_I18N[lang] || RFID_I18N.en;
  let text = table[key];
  if (text === undefined) text = RFID_I18N.en[key];
  if (text === undefined) return key;
  return String(text).replace(/\{(\w+)\}/g, (match, name) => (
    vars && vars[name] !== undefined ? String(vars[name]) : match
  ));
}
// MULTI-I18N-END

// Tasti del Develco KEPZB-110 (action di Zigbee2MQTT) e icona di ciascuno.
const RFID_KEYPAD = [
  { value: 'disarm', icon: 'unlock', labelKey: 'keypad.disarm' },
  { value: 'arm_all_zones', icon: 'lock', labelKey: 'keypad.arm_all_zones' },
  { value: 'arm_day_zones', icon: 'home', labelKey: 'keypad.arm_day_zones' },
  { value: 'arm_night_zones', icon: 'moon', labelKey: 'keypad.arm_night_zones' },
  { value: 'any', icon: 'star', labelKey: 'keypad.any' },
];

function rfidKeypad(value) {
  return RFID_KEYPAD.find((k) => k.value === value) || RFID_KEYPAD[RFID_KEYPAD.length - 1];
}

function rfidEsc(value) {
  return String(value ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}

function rfidInitials(name) {
  const parts = String(name || '?').trim().split(/\s+/);
  return (parts[0][0] + (parts.length > 1 ? parts[parts.length - 1][0] : '')).toUpperCase();
}

function rfidColor(name) {
  let hash = 0;
  for (const ch of String(name || '')) hash = (hash * 31 + ch.charCodeAt(0)) >>> 0;
  return RFID_AVATAR_COLORS[hash % RFID_AVATAR_COLORS.length];
}

function rfidSlug(name) {
  return String(name || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '')
    .replace(/[^a-z0-9]+/g, '_').replace(/^_+|_+$/g, '') || 'utente';
}

function rfidFormatDate(lang, value, withYear) {
  const d = new Date(value);
  if (Number.isNaN(d.getTime())) return String(value || '');
  const options = withYear
    ? { day: '2-digit', month: '2-digit', year: 'numeric' }
    : { day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' };
  return new Intl.DateTimeFormat(lang, options).format(d);
}

const RFID_ICON = {
  back: '<path d="M15 6l-6 6 6 6"/>',
  close: '<path d="M6 6l12 12M18 6L6 18"/>',
  lock: '<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
  check: '<path d="M5 12l5 5L20 7"/>',
  alert: '<path d="M12 8v5M12 17h.01"/><path d="M10.3 3.9L2 18a2 2 0 0 0 1.7 3h16.6a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/>',
  key: '<circle cx="9" cy="8" r="4"/><path d="M2 21c0-3.9 3.1-7 7-7s7 3.1 7 7"/><path d="M19 8v6M16 11h6"/>',
  tool: '<path d="M14.7 6.3a4 4 0 0 0-5.4 5.4L3 18v3h3l6.3-6.3a4 4 0 0 0 5.4-5.4l-2.5 2.5-2.5-.5-.5-2.5z"/>',
  plus: '<path d="M12 5v14M5 12h14"/>',
  chevron: '<path d="M9 6l6 6-6 6"/>',
  card: '<rect x="5" y="2" width="14" height="20" rx="2"/><path d="M9 7h.01M12 7h.01M15 7h.01M9 11h.01M12 11h.01M15 11h.01M9 15h.01M12 15h.01M15 15h.01"/>',
  wave: '<path d="M5 12.5a7 7 0 0 1 0-1M8.5 15a10 10 0 0 1 0-6M12 17.5a14 14 0 0 1 0-11"/><rect x="15" y="5" width="6" height="14" rx="1.5"/>',
  unlock: '<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 7.7-1.6"/>',
  home: '<path d="M3 11l9-7 9 7"/><path d="M5 10v10h14V10"/>',
  moon: '<path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/>',
  star: '<path d="M12 3v18M4.2 7.5l15.6 9M19.8 7.5l-15.6 9"/>',
  eye: '<path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
  shield: '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/>',
  sensor: '<path d="M5 12a7 7 0 0 1 14 0"/><path d="M8.5 12a3.5 3.5 0 0 1 7 0"/><circle cx="12" cy="16" r="2"/>',
  eyeoff: '<path d="M3 3l18 18M10.6 6.1A10 10 0 0 1 12 6c6.5 0 10 6 10 6a17 17 0 0 1-3 3.6M6.6 6.6A17 17 0 0 0 2 12s3.5 7 10 7a10 10 0 0 0 5.4-1.6"/>',
};

function rfidIcon(name, size = 22) {
  return `<svg aria-hidden="true" width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${RFID_ICON[name] || ''}</svg>`;
}

// Video di aiuto: serviti dall'integrazione, uno per sezione (it/en)
const RFID_HELP_URL = '/rfid_access_control/help';
// Da quale schermata si apre quale video
const RFID_HELP_OF = {
  home: 1, users: 2, newuser: 2, operator: 2, addkeypad: 1, alarmuser: 3, alarmsensors: 4,
  alarmopts: 5, alarmarm: 5, vkeypad: 5, alarmlog: 5, pin: 7, forgotpin: 7, alarmpin: 7,
};

// MULTI-KEYPAD-HELPERS-BEGIN
// Più tastierini: ogni sensore "sensor.rfid_users_<device>" è un tastierino.
const RFID_SENSOR_PREFIX = 'sensor.rfid_users_';

function rfidDeviceFromEntity(entity) {
  const id = String(entity || '');
  return id.startsWith(RFID_SENSOR_PREFIX) ? id.slice(RFID_SENSOR_PREFIX.length) : '';
}

function rfidIsKeypadState(state) {
  const a = state && state.attributes;
  return !!a && typeof a.device_id === 'string' && Array.isArray(a.users) && 'setup_required' in a;
}

function rfidKeypadLabel(deviceId) {
  const text = String(deviceId || '').replace(/[_-]+/g, ' ').trim();
  return text ? text.charAt(0).toUpperCase() + text.slice(1) : '';
}

function rfidKeypadsFromStates(states) {
  return Object.keys(states || {})
    .filter((id) => id.startsWith('sensor.') && rfidIsKeypadState(states[id]))
    .sort()
    .map((id) => ({
      entity: id,
      deviceId: states[id].attributes.device_id,
      topic: states[id].attributes.mqtt_topic || '',
      label: rfidKeypadLabel(states[id].attributes.device_id),
    }));
}
// MULTI-KEYPAD-HELPERS-END

class RFIDAccessControlCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: 'open' });
    this._view = 'home';
    this._unlocked = false;
    this._operatorPin = '';
    this._pin = '';
    this._pinPurpose = '';
    this._pinTarget = 'home';
    this._pinError = '';
    this._msg = null;
    this._search = '';
    this._draft = null;
    this._listening = false;
    this._listenToken = 0;
    this._lockTimer = null;
    this._tickTimer = null;
    this._snapshot = '';
    this._renderedLang = '';
    this._busy = false;
    this._instMinutes = 30;
    this._testResult = null;
    this._sos = { open: false, entity: '', service: '', name: '' };
    this._adminCurrent = '';
    this._adminNew = '';
    this._entityId = null;
    this._copyTarget = '';
    this._kpAdd = null;

    this.shadowRoot.addEventListener('click', (e) => this._onClick(e));
    this.shadowRoot.addEventListener('input', (e) => this._onInput(e));
    this.shadowRoot.addEventListener('change', (e) => this._onInput(e));
    // Tastiera del PC: si ascolta la finestra, non la card. Dopo ogni cifra la card si ridisegna e
    // il pulsante che aveva il fuoco sparisce: ascoltando solo la card le cifre successive si perdevano.
    this._winKey = (e) => {
      if (this._view !== 'pin' && this._view !== 'alarmpin' && this._view !== 'vkeypad') return;
      if (e.ctrlKey || e.metaKey || e.altKey || e.defaultPrevented) return;
      const target = e.composedPath ? e.composedPath()[0] : e.target;
      if (target && (target.tagName === 'INPUT' || target.tagName === 'TEXTAREA' || target.tagName === 'SELECT' || target.isContentEditable)) return;
      if (!this.isConnected || !this.getClientRects().length) return;
      this._onKey(e);
    };
  }

  connectedCallback() {
    window.addEventListener('keydown', this._winKey);
    this._render();
  }

  disconnectedCallback() {
    window.removeEventListener('keydown', this._winKey);
    this._clearTimers();
    if (this._alarmTimer) clearInterval(this._alarmTimer);
    this._alarmTimer = null;
  }

  static getConfigElement() {
    return document.createElement('rfid-access-control-card-editor');
  }

  static getStubConfig() {
    return { entity: '', title: '', language: 'auto', lock_timeout: 5 };
  }

  setConfig(config) {
    if (!config) {
      throw new Error(rfidT(rfidPickLanguage(null, null), 'error.entity_required'));
    }
    // Senza "entity" la card usa da sola il sensore utenti, se in Home Assistant ce n'è uno solo
    this.config = {
      entity: config.entity || '',
      device_id: config.device_id || null,
      title: config.title || null,
      language: config.language || 'auto',
      lock_timeout: Number(config.lock_timeout) || 5,
    };
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    if (!this._resetChecked && this.config) {
      this._resetRestore();
      if (this._view === 'pin') this._render();
    }
    const snapshot = this._statusSnapshot();
    const changed = snapshot !== this._snapshot;
    this._snapshot = snapshot;
    const langChanged = this._lang() !== this._renderedLang;

    // Lingua cambiata nel profilo: si ridisegna tutto. Altrimenti solo le schermate di stato.
    if (langChanged) this._render();
    else if (changed && ['home', 'tamper', 'alarmsensors', 'alarmlog'].includes(this._view)) {
      // Mentre si scrive in un campo non si ridisegna (si perderebbe il cursore): si fa quando si esce dal campo
      const f = this.shadowRoot && this.shadowRoot.activeElement;
      if (f && ['INPUT', 'TEXTAREA', 'SELECT'].includes(f.tagName)) {
        if (!this._pendingRender) {
          this._pendingRender = true;
          f.addEventListener('blur', () => { if (this._pendingRender) { this._pendingRender = false; this._render(); } }, { once: true });
        }
      } else this._render();
    }
    else if (!this.shadowRoot.innerHTML) this._render();
  }

  getCardSize() {
    return 8;
  }

  // ---------------------------------------------------------------- lingua e testi
  _lang() {
    const h = this._hass || {};
    const hassLang = (h.locale && h.locale.language) || h.language;
    return rfidPickLanguage(this.config && this.config.language, hassLang);
  }

  _t(key, vars) {
    return rfidT(this._lang(), key, vars);
  }

  _title() {
    return (this.config && this.config.title) || this._t('card.default_title');
  }

  // ---------------------------------------------------------------- dati
  // Il tastierino scelto nel selettore (o quello della configurazione).
  _entity() {
    return this._entityId || this.config.entity || this._autoEntity();
  }

  // Il sensore utenti dell'integrazione trovato da solo (solo se è uno: con più tastierini va scelto)
  _autoEntity() {
    const states = (this._hass && this._hass.states) || {};
    const found = Object.keys(states).filter((id) => id.startsWith('sensor.')
      && Array.isArray(states[id].attributes.users) && 'mqtt_topic' in states[id].attributes && 'device_id' in states[id].attributes);
    return found.length >= 1 ? found.sort()[0] : '';
  }

  _attrs() {
    const state = this._hass && this._hass.states[this._entity()];
    return (state && state.attributes) || {};
  }

  // Dal sensore: non serve più scrivere device_id nella card.
  _deviceId() {
    return this._attrs().device_id || rfidDeviceFromEntity(this._entity()) || this.config.device_id || '';
  }

  _keypads() {
    return rfidKeypadsFromStates(this._hass ? this._hass.states : {});
  }

  _users() {
    const users = this._attrs().users;
    return Array.isArray(users) ? users : [];
  }

  _statusSnapshot() {
    const a = this._attrs();
    const al = this._alarmState();
    const alarm = al ? [al.state, (al.attributes.active_zones || []).join(','), JSON.stringify(al.attributes.patrol_problems || []),
      ((al.attributes.events || [])[0] || {}).time,
      (al.attributes.sensors || []).length].join('/') : '';
    return [a.tamper_active, a.keypad_locked_by_tamper, a.installer_active, a.locked_out, a.setup_required, a.users?.length, alarm].join('|');
  }

  _status() {
    const a = this._attrs();
    if ((a.tamper_active || a.keypad_locked_by_tamper) && !a.installer_active) {
      const title = a.tamper_active ? this._t('status.tamper_open_title') : this._t('status.tamper_locked_title');
      return { kind: 'alarm', icon: 'alert', title, text: this._t('status.no_codes') };
    }
    if (a.installer_active) {
      return { kind: 'warn', icon: 'tool', title: this._t('status.installer_title'), text: this._t('status.installer_text') };
    }
    if (a.locked_out) {
      return { kind: 'warn', icon: 'alert', title: this._t('status.locked_title'), text: this._t('status.locked_text', { seconds: a.lockout_seconds_left || 60 }) };
    }
    return { kind: 'ok', icon: 'check', title: this._t('status.ok_title'), text: this._t('status.ok_text') };
  }

  _lastAccesses() {
    return this._users()
      .filter((u) => u.last_access)
      .sort((a, b) => (b.last_access > a.last_access ? 1 : -1))
      .slice(0, 3);
  }

  // ---------------------------------------------------------------- servizi
  _serviceData(data) {
    const device = this._deviceId();
    return device ? { device_id: device, ...data } : { ...data };
  }

  _call(service, data = {}) {
    return this._hass.callService('rfid_access_control', service, this._serviceData(data));
  }

  async _resp(service, data = {}) {
    const response = await this._hass.callWS({
      type: 'call_service',
      domain: 'rfid_access_control',
      service,
      service_data: this._serviceData(data),
      return_response: true,
    });
    return (response && response.response) || {};
  }

  _pinFailure(result, fallbackKey) {
    if (result.locked_out) return this._t('pin.locked', { seconds: result.seconds_left || 60 });
    if (result.not_set) return this._t('pin.not_set_yet');
    return this._t(fallbackKey);
  }

  // ---------------------------------------------------------------- stato della card
  _touch() {
    if (this._lockTimer) clearTimeout(this._lockTimer);
    this._lockTimer = setTimeout(() => this._lock(), this.config.lock_timeout * 60 * 1000);
  }

  _clearTimers() {
    if (this._lockTimer) clearTimeout(this._lockTimer);
    if (this._tickTimer) clearInterval(this._tickTimer);
    this._lockTimer = this._tickTimer = null;
  }

  _lock() {
    this._clearTimers();
    this._unlocked = false;
    this._operatorPin = '';
    this._pin = '';
    this._pinPurpose = '';
    this._adminCurrent = '';
    this._adminNew = '';
    this._copyTarget = '';
    this._kpAdd = null;
    this._sos = { open: false, entity: '', service: '', name: '' };
    this._draft = null;
    this._stopListen();
    this._msg = null;
    this._view = 'home';
    this._render();
  }

  _go(view, extra = {}) {
    this._view = view;
    this._msg = null;
    this._pinError = '';
    Object.assign(this, extra);
    this._touch();
    this._render();
  }

  _setMsg(text, kind = 'ok') {
    this._msg = { text, kind };
  }

  // ---------------------------------------------------------------- PIN a schermo
  _startPin(purpose, target) {
    this._pin = '';
    this._pinPurpose = purpose;
    this._pinTarget = target;
    this._go('pin');
  }

  _pinTitle() {
    const p = this._pinPurpose;
    const known = ['admin', 'operator', 'unlock', 'newOperator', 'confirmOperator', 'setupAdmin', 'confirmAdmin',
      'setupOperator', 'confirmSetupOperator', 'revealPin', 'changeAdminCurrent', 'changeAdminNew', 'changeAdminConfirm', 'copyUser',
      'resetCode', 'resetNew', 'resetConfirm'];
    if (!known.includes(p)) return [this._t('pin.title.default'), ''];
    const title = this._t(`pin.title.${p}`);
    const sub = p === 'copyUser' ? this._t('copy.target_sub', { keypad: rfidKeypadLabel(this._copyTarget) }) : this._t(`pin.sub.${p}`);
    return [title, sub];
  }

  _pinHtml() {
    const [title, sub] = this._pinTitle();
    const n = this._pin.length;
    const dots = Math.max(4, Math.min(8, n));
    const dotHtml = Array.from({ length: dots }, (_, i) => `<span class="${i < n ? 'on' : ''}"></span>`).join('');
    const keys = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '', '0', 'del'].map((k) => {
      if (k === '') return '<span></span>';
      if (k === 'del') return `<button class="key fn" data-act="key-del" aria-label="${rfidEsc(this._t('pin.delete_aria'))}" ${this._busy ? 'disabled' : ''}>⌫</button>`;
      return `<button class="key" data-act="key" data-v="${k}" aria-label="${k}" ${this._busy ? 'disabled' : ''}>${k}</button>`;
    }).join('');
    const ready = n >= 4 && !this._busy;
    return `
      ${this._topHtml(title, this._pinBack())}
      <div class="center">
        <div class="sub">${rfidEsc(sub)}</div>
        ${this._pinPurpose === 'resetCode' && this._resetSentTo ? `<div class="hint" style="text-align:center">${rfidEsc(this._resetSentTo)}</div>` : ''}
        ${this._pinPurpose === 'resetCode' ? `<input class="field" style="max-width:300px;text-align:center;font-size:24px;letter-spacing:6px" inputmode="numeric" autocomplete="one-time-code" maxlength="6" placeholder="${rfidEsc(this._t('pin.reset_paste'))}" data-field="reset-code" aria-label="${rfidEsc(this._t('pin.title.resetCode'))}">` : ''}
        <div class="dots" aria-label="${rfidEsc(this._t('pin.digits_aria', { count: n }))}">${dotHtml}</div>
        ${this._pinError ? `<div class="msg err" role="alert">${rfidEsc(this._pinError)}</div>` : ''}
        <div class="keys">${keys}</div>
        <button class="btn" data-act="pin-submit" ${ready ? '' : 'disabled'} style="max-width:300px;width:100%">${rfidEsc(this._t('pin.enter'))}</button>
        ${this._forgotLinkHtml()}
      </div>`;
  }

  // "Ho dimenticato il PIN": operatore → si reimposta con il PIN admin; admin → lo azzera un amministratore di HA.
  _forgotLinkHtml() {
    const p = this._pinPurpose;
    if (['operator', 'unlock'].includes(p)) {
      return `<button class="linkbtn" data-act="pin-forgot" data-v="operator">${rfidEsc(this._t('pin.forgot_operator'))}</button>`;
    }
    if (['admin', 'revealPin', 'changeAdminCurrent'].includes(p)) {
      return `<button class="linkbtn" data-act="pin-forgot" data-v="admin">${rfidEsc(this._t('pin.forgot_admin'))}</button>`;
    }
    return '';
  }

  // PIN dimenticato: un codice arriva come notifica sul telefono dell'account di Home Assistant (2 fattori).
  _forgotHtml() {
    const isAdmin = !!(this._hass && this._hass.user && this._hass.user.is_admin);
    const which = this._resetWhich === 'admin' ? 'admin' : 'operator';
    return `
      ${this._topHtml(this._t(which === 'admin' ? 'pin.forgot_admin' : 'pin.forgot_operator'), 'home')}
      <div class="stack">
        ${this._msgHtml()}
        <div class="card-box">
          <p class="sub" style="margin:0">${rfidEsc(this._t(isAdmin ? 'pin.reset_text' : 'pin.reset_ask_admin'))}</p>
        </div>
        ${isAdmin ? `<button class="btn" data-act="pin-sendcode" ${this._busy ? 'disabled' : ''}>${rfidIcon('shield', 20)}<span>${rfidEsc(this._t('pin.reset_send'))}</span></button>` : ''}
        <button class="btn sec" data-act="pin-resetcancel">${rfidEsc(this._t('actions.cancel'))}</button>
      </div>`;
  }

  // Il passaggio "codice dal telefono" sopravvive al ricaricamento della card (si va a copiare il codice
  // in un'altra app e la card riparte da capo): si ricorda per 10 minuti, il codice no.
  _resetKey() { return `rfid_pin_reset:${this.config ? this._entity() : ''}`; }

  _resetSave(clear = false) {
    try {
      if (clear) localStorage.removeItem(this._resetKey());
      else localStorage.setItem(this._resetKey(), JSON.stringify({ which: this._resetWhich, until: Date.now() + 600000, sent: this._resetSentTo || '' }));
    } catch (e) { /* browser senza storage: si rifà la richiesta */ }
  }

  _resetRestore() {
    if (this._resetChecked) return;
    this._resetChecked = true;
    try {
      const raw = localStorage.getItem(this._resetKey());
      if (!raw) return;
      const saved = JSON.parse(raw);
      if (!saved || !(saved.until > Date.now())) { localStorage.removeItem(this._resetKey()); return; }
      this._resetWhich = saved.which === 'admin' ? 'admin' : 'operator';
      this._resetSentTo = saved.sent || '';
      this._pin = '';
      this._pinPurpose = 'resetCode';
      this._pinTarget = 'home';
      this._view = 'pin';
    } catch (e) { /* niente da riprendere */ }
  }

  _pinBack() {
    const back = {
      admin: 'home', operator: 'home', unlock: 'tamper', resetCode: 'forgotpin', resetNew: 'forgotpin', resetConfirm: 'forgotpin', newOperator: 'operator', confirmOperator: 'operator',
      setupAdmin: 'home', confirmAdmin: 'home', setupOperator: 'home', confirmSetupOperator: 'home',
      revealPin: 'newuser', copyUser: 'newuser', changeAdminCurrent: 'users', changeAdminNew: 'users', changeAdminConfirm: 'users',
    };
    return back[this._pinPurpose] || 'home';
  }

  async _submitPin() {
    const pin = this._pin;
    if (pin.length < 4 || this._busy) return;
    this._busy = true;
    this._pinError = '';
    try {
      const purpose = this._pinPurpose;
      if (purpose === 'admin') {
        const r = await this._resp('verify_admin_pin', { pin });
        if (!r.valid) return this._pinFail(this._pinFailure(r, 'pin.wrong_admin'));
        this._unlocked = true;
        return this._go(this._pinTarget);
      }
      if (purpose === 'operator') {
        const r = await this._resp('verify_operator_pin', { pin });
        if (!r.valid) return this._pinFail(this._pinFailure(r, 'pin.wrong_operator'));
        this._operatorPin = pin;
        this._unlocked = true;
        return this._go('operator', { _pin: '' });
      }
      if (purpose === 'resetCode') {
        if (pin.length !== 6) return this._pinFail(this._t('pin.reset_code_six'));
        this._resetCode = pin;
        this._pin = '';
        return this._go('pin', { _pinPurpose: 'resetNew' });
      }
      if (purpose === 'resetNew') {
        this._draft = { resetNew: pin };
        this._pin = '';
        return this._go('pin', { _pinPurpose: 'resetConfirm' });
      }
      if (purpose === 'resetConfirm') {
        if (pin !== this._draft?.resetNew) return this._pinFail(this._t('pin.mismatch'), 'resetNew');
        const which = this._resetWhich === 'admin' ? 'admin' : 'operator';
        try {
          await this._call('pin_reset_confirm', { which, code: this._resetCode, new_pin: pin });
        } catch (err) {
          // Codice sbagliato: si riscrive il codice (il server conta i tentativi)
          this._resetCode = '';
          this._draft = null;
          return this._pinFail(err.message || this._t('pin.op_failed'), 'resetCode');
        }
        this._resetCode = '';
        this._draft = null;
        this._pin = '';
        this._resetSentTo = '';
        this._resetSave(true);
        this._setMsg(this._t(which === 'admin' ? 'pin.admin_changed' : 'pin.operator_changed'), 'ok');
        return this._go('home');
      }
      if (purpose === 'revealPin') {
        // Il server controlla il PIN admin (conta nel blocco) e restituisce il PIN dell'utente.
        const r = await this._resp('get_user_pin', { admin_pin: pin, user_id: this._draft?.userId });
        if (!this._draft) return this._go('users');
        this._draft.shownPin = String(r.pin || '');
        this._draft.pinVisible = true;
        this._pin = '';
        return this._go('newuser');
      }
      if (purpose === 'changeAdminCurrent') {
        const r = await this._resp('verify_admin_pin', { pin });
        if (!r.valid) return this._pinFail(this._pinFailure(r, 'pin.wrong_admin'));
        this._adminCurrent = pin;
        this._pin = '';
        return this._go('pin', { _pinPurpose: 'changeAdminNew' });
      }
      if (purpose === 'changeAdminNew') {
        this._adminNew = pin;
        this._pin = '';
        return this._go('pin', { _pinPurpose: 'changeAdminConfirm' });
      }
      if (purpose === 'changeAdminConfirm') {
        if (pin !== this._adminNew) return this._pinFail(this._t('pin.mismatch'), 'changeAdminNew');
        await this._call('set_admin_pin', { new_pin: pin, current_pin: this._adminCurrent });
        this._adminCurrent = '';
        this._adminNew = '';
        this._pin = '';
        this._setMsg(this._t('pin.admin_changed'), 'ok');
        return this._go('users');
      }
      if (purpose === 'copyUser') {
        // Il server controlla il PIN admin di destinazione e scrive la copia; il PIN dell'utente non torna qui.
        const target = this._copyTarget;
        const name = this._draft?.name || '';
        await this._call('copy_user', { user_id: this._draft?.userId, target_device_id: target, admin_pin: pin });
        this._draft = null;
        this._copyTarget = '';
        this._pin = '';
        this._setMsg(this._t('copy.done', { name, keypad: rfidKeypadLabel(target) }), 'ok');
        return this._go('users');
      }
      if (purpose === 'unlock') {
        await this._call('clear_tamper_lock', { pin });
        this._operatorPin = pin;
        this._setMsg(this._t('pin.unlocked'), 'ok');
        return this._go('home');
      }
      if (purpose === 'newOperator') {
        this._draft = { newOperator: pin };
        this._pin = '';
        return this._go('pin', { _pinPurpose: 'confirmOperator' });
      }
      if (purpose === 'confirmOperator') {
        if (pin !== this._draft?.newOperator) return this._pinFail(this._t('pin.mismatch'), 'newOperator');
        await this._call('set_operator_pin', { new_pin: pin, current_pin: this._operatorPin });
        this._operatorPin = pin;
        this._setMsg(this._t('pin.operator_changed'), 'ok');
        return this._go('operator');
      }
      if (purpose === 'setupAdmin') {
        this._draft = { setupAdmin: pin };
        this._pin = '';
        return this._go('pin', { _pinPurpose: 'confirmAdmin' });
      }
      if (purpose === 'confirmAdmin') {
        if (pin !== this._draft?.setupAdmin) return this._pinFail(this._t('pin.mismatch'), 'setupAdmin');
        await this._call('set_admin_pin', { new_pin: pin });
        this._draft = null;
        this._pin = '';
        this._setMsg(this._t('pin.admin_saved'), 'ok');
        return this._go('home');
      }
      if (purpose === 'setupOperator') {
        this._draft = { setupOperator: pin };
        this._pin = '';
        return this._go('pin', { _pinPurpose: 'confirmSetupOperator' });
      }
      if (purpose === 'confirmSetupOperator') {
        if (pin !== this._draft?.setupOperator) return this._pinFail(this._t('pin.mismatch'), 'setupOperator');
        await this._call('set_operator_pin', { new_pin: pin });
        this._draft = null;
        this._pin = '';
        this._setMsg(this._t('pin.operator_saved'), 'ok');
        return this._go('home');
      }
    } catch (err) {
      this._pinFail(err.message || this._t('pin.op_failed'));
    } finally {
      this._busy = false;
      // La schermata successiva (es. "Ripeti il PIN" o "Sensori e zone") è stata disegnata mentre
      // _busy era ancora vero: senza ridisegnare, i suoi pulsanti restavano disattivati.
      this._render();
    }
  }

  _pinFail(text, backPurpose) {
    this._pin = '';
    this._pinError = text;
    if (backPurpose) this._pinPurpose = backPurpose;
    this._busy = false;
    this._render();
  }

  // ---------------------------------------------------------------- viste
  _topHtml(title, back) {
    return `
      <div class="top">
        ${back ? `<button class="ib" data-act="go" data-v="${back}" aria-label="${rfidEsc(this._t('back'))}">${rfidIcon('back')}</button>` : ''}
        <h1>${rfidEsc(title)}</h1>
        ${this._unlocked && back !== 'home' ? `<button class="ib" data-act="lock" aria-label="${rfidEsc(this._t('lock_exit'))}">${rfidIcon('lock', 20)}</button>` : ''}
      </div>`;
  }

  _msgHtml() {
    return this._msg ? `<div class="msg ${this._msg.kind === 'ok' ? 'ok' : 'err'}" role="status">${rfidEsc(this._msg.text)}</div>` : '';
  }

  _render() {
    if (!this.shadowRoot || !this.config) return;
    this._stopTick();
    let body;
    if (!this._hass) {
      body = `<div class="loading">${rfidEsc(this._t('loading'))}</div>`;
    } else if (this._view === 'pin') {
      body = this._pinHtml();
    } else if (this._view === 'forgotpin') {
      body = this._forgotHtml();
    } else if (this._view === 'tamper') {
      body = this._tamperHtml();
    } else if (this._view === 'users') {
      body = this._usersHtml();
    } else if (this._view === 'newuser') {
      body = this._newUserHtml();
    } else if (this._view === 'addkeypad') {
      body = this._addKeypadHtml();
    } else if (this._view === 'operator') {
      body = this._operatorHtml();
    } else if (this._view === 'alarmpin') {
      body = this._alarmPinHtml();
    } else if (this._view === 'alarmsensors') {
      body = this._alarmSensorsHtml();
    } else if (this._view === 'alarmuser') {
      body = this._alarmUserHtml();
    } else if (this._view === 'alarmlog') {
      body = this._alarmLogHtml();
    } else if (this._view === 'vkeypad') {
      body = this._vkHtml();
    } else if (this._view === 'alarmarm') {
      body = this._alarmArmHtml();
    } else if (this._view === 'alarmopts') {
      body = this._alarmOptsHtml();
    } else if (this._view === 'help') {
      body = this._helpHtml();
    } else {
      body = this._homeHtml();
    }
    this._renderedLang = this._lang();
    this.shadowRoot.innerHTML = `
      <style>${RFID_CARD_CSS}${RFID_ALARM_TAG_CSS}</style>
      <div class="wrap">
        ${body}
        ${this._view === 'help' ? '' : `<button class="btn small sec helpbtn" data-act="help">❓ ${rfidEsc(this._t('help.button'))}</button>`}
        <div class="foot">${rfidEsc(this._t('footer', { version: RFID_CARD_VERSION }))}</div>
      </div>`;
    if (this._view === 'operator') this._startTick();
    if (this._view === 'alarmarm') this._wheelInit();
    this._alarmTick();
    // In "Sensori e zone" la ricerca di sensori e telecamere nuovi parte da sola
    if (this._view === 'alarmsensors' && !this._alarmSearched && this._hass && this._hass.callWS) {
      this._alarmSearched = true;
      this._alarmRun(() => this._alarmDiscover());
    }
    if (this._view === 'newuser') this._focusDraft();
  }

  _focusDraft() {
    const el = this.shadowRoot.querySelector('[data-autofocus]');
    if (el) el.focus();
  }

  // Home ---------------------------------------------------------------
  _homeHtml() {
    const a = this._attrs();
    if (a.setup_required) return this._setupHtml();
    const st = this._status();
    const users = this._users();
    const active = users.filter((u) => u.access_status === 'active').length;
    const last = this._lastAccesses();
    return `
      <div class="top"><h1>${rfidEsc(this._title())}</h1></div>
      ${this._keypadSwitchHtml()}
      <div class="stack">
        ${this._alarmHomeHtml()}
        <div class="state ${st.kind}">
          <div class="dot">${rfidIcon(st.icon, 24)}</div>
          <div class="grow"><strong>${rfidEsc(st.title)}</strong><span class="sub">${rfidEsc(st.text)}</span></div>
        </div>
        ${st.kind === 'alarm' ? `<button class="btn warn" data-act="go" data-v="tamper">${rfidEsc(this._t('home.view_alarm'))}</button>` : ''}
        <div class="stat" style="max-width:100%"><b>${active}</b><span class="sub">${rfidEsc(this._t('home.stat', { total: users.length }))}</span></div>
        ${this._msgHtml()}
        <button class="btn sec" data-act="go" data-v="vkeypad">${rfidIcon('key', 22)}<span class="btn-line">${rfidEsc(this._t('vk.title'))}<small>${rfidEsc(this._t('vk.sub'))}</small></span></button>
        <button class="btn" data-act="manage">${rfidIcon('key', 22)}<span class="btn-line">${rfidEsc(this._t('home.manage'))}<small>${rfidEsc(this._t('home.manage_sub'))}</small></span></button>
        <button class="btn sec" data-act="operator-enter">${rfidIcon('tool', 22)}<span class="btn-line">${rfidEsc(this._t('home.operator'))}<small>${rfidEsc(this._t('home.operator_sub'))}</small></span></button>
        ${last.length ? `
          <div class="card-box">
            <div class="label" style="margin-bottom:6px">${rfidEsc(this._t('home.last_access'))}</div>
            ${last.map((u) => `<div class="row" style="padding:6px 0"><span class="grow">${rfidEsc(u.user_name)}</span><span class="sub">${rfidEsc(this._timeLabel(u.last_access))}</span></div>`).join('')}
          </div>` : ''}
      </div>`;
  }

  _timeLabel(iso) {
    return rfidFormatDate(this._lang(), iso, false);
  }

  _setupHtml() {
    const a = this._attrs();
    const adminMissing = !a.admin_pin_set;
    return `
      <div class="top"><h1>${rfidEsc(this._title())}</h1></div>
      <div class="stack">
        <div class="state warn">
          <div class="dot">${rfidIcon('key', 24)}</div>
          <div class="grow"><strong>${rfidEsc(this._t('setup.title'))}</strong><span class="sub">${rfidEsc(this._t(adminMissing ? 'setup.text_both' : 'setup.text_operator'))}</span></div>
        </div>
        ${this._msgHtml()}
        <button class="btn" data-act="setup">${rfidEsc(this._t(adminMissing ? 'setup.button_both' : 'setup.button_operator'))}</button>
      </div>`;
  }

  // Allarme coperchio -----------------------------------------------------
  _tamperHtml() {
    const a = this._attrs();
    const open = !!a.tamper_active;
    return `
      ${this._topHtml(this._t('tamper.title'), 'home')}
      <div class="stack">
        <div class="state alarm">
          <div class="dot">${rfidIcon('alert', 24)}</div>
          <div class="grow"><strong>${rfidEsc(this._t(open ? 'status.tamper_open_title' : 'status.tamper_locked_title'))}</strong><span class="sub">${rfidEsc(this._t('status.no_codes'))}</span></div>
        </div>
        <div class="label">${rfidEsc(this._t('tamper.reactivate'))}</div>
        <div class="card-box stack" style="gap:14px">
          <div class="row" style="align-items:flex-start">
            <span class="step-no" style="width:28px;height:28px;border-radius:50%;background:rgba(227,116,0,.22);color:var(--primary-text-color, #1b1f24);font-weight:700;display:flex;align-items:center;justify-content:center;flex-shrink:0">1</span>
            <div class="grow"><strong>${rfidEsc(this._t('tamper.step1'))}</strong><div class="sub">${rfidEsc(this._t(open ? 'tamper.step1_open' : 'tamper.step1_closed'))}</div></div>
          </div>
          <div class="row" style="align-items:flex-start">
            <span style="width:28px;height:28px;border-radius:50%;background:rgba(127,127,127,.18);font-weight:700;display:flex;align-items:center;justify-content:center;flex-shrink:0">2</span>
            <div class="grow"><strong>${rfidEsc(this._t('tamper.step2'))}</strong><div class="sub">${rfidEsc(this._t('tamper.step2_text'))}</div></div>
          </div>
        </div>
        ${this._msgHtml()}
        <button class="btn" data-act="tamper-unlock">${rfidIcon('lock', 20)}${rfidEsc(this._t('tamper.unlock_here'))}</button>
      </div>`;
  }

  // Utenti ---------------------------------------------------------------
  _usersHtml() {
    const users = this._users();
    return `
      ${this._topHtml(this._t('users.title', { count: users.length }), 'home')}
      <div class="stack">
        <input class="search" type="search" data-field="search" placeholder="${rfidEsc(this._t('users.search_placeholder'))}" aria-label="${rfidEsc(this._t('users.search_aria'))}" value="${rfidEsc(this._search)}">
        ${this._msgHtml()}
        <div id="ulist">${this._userRows()}</div>
        <button class="btn" data-act="new-user">${rfidIcon('plus', 20)}${rfidEsc(this._t('users.new'))}</button>
        <button class="btn sec" data-act="change-admin">${rfidIcon('key', 20)}${rfidEsc(this._t('users.change_admin'))}</button>
      </div>`;
  }

  _userRows() {
    const q = this._search.trim().toLowerCase();
    const users = this._users().filter((u) => !q || String(u.user_name).toLowerCase().includes(q));
    if (!users.length) return `<p class="sub">${rfidEsc(this._t(q ? 'users.none_match' : 'users.none'))}</p>`;
    return users.map((u) => this._userRow(u)).join('');
  }

  _userRow(u) {
    const enabled = u.enabled !== false;
    const tags = [];
    if (u.has_pin) tags.push(`<span class="tag pin">${rfidEsc(this._t('tag.pin'))}</span>`);
    if (u.has_rfid) tags.push(`<span class="tag rfid">${rfidEsc(this._t('tag.rfid'))}</span>`);
    if (u.valid_from || u.valid_until || u.max_uses) {
      const until = u.valid_until
        ? this._t('tag.temp_until', { date: rfidFormatDate(this._lang(), u.valid_until, false) })
        : this._t('tag.temp');
      const uses = u.max_uses ? ` · ${u.uses || 0}/${u.max_uses}` : '';
      tags.push(`<span class="tag temp">${rfidEsc(until + uses)}</span>`);
    }
    if (!enabled) tags.push(`<span class="tag off">${rfidEsc(this._t('tag.off'))}</span>`);
    tags.push(...this._alarmUserTags(u));
    const switchLabel = `${this._t(enabled ? 'users.switch_on' : 'users.switch_off')}: ${u.user_name}`;
    return `
      <div class="user ${enabled ? '' : 'off'}">
        <span class="avatar" style="background:${enabled ? rfidColor(u.user_name) : '#9aa4b0'}" aria-hidden="true">${rfidEsc(rfidInitials(u.user_name))}</span>
        <div class="grow" style="min-width:0">
          <button class="name" data-act="edit-user" data-id="${rfidEsc(u.user_id)}">${rfidEsc(u.user_name)}</button>
          <div class="tags" style="margin-top:4px">${tags.join('')}</div>
        </div>
        <button class="sw" role="switch" aria-checked="${enabled}" aria-label="${rfidEsc(switchLabel)}" data-act="toggle-user" data-id="${rfidEsc(u.user_id)}"><span></span></button>
      </div>`;
  }

  // Nuovo utente / modifica ----------------------------------------------
  _newUserHtml() {
    const d = this._draft;
    const editing = d.mode === 'edit';
    const names = [this._t('step.who'), this._t('step.how'), this._t('step.what')];
    const steps = names.map((n, i) => `
      <button data-act="step" data-v="${i + 1}" class="${i + 1 < d.step ? 'done' : ''} ${i + 1 === d.step ? 'cur' : ''}"><i></i>${i + 1}. ${rfidEsc(n)}</button>`).join('');
    let body = '';
    if (d.step === 1) {
      body = `
        <label class="label" for="rfid-name">${rfidEsc(this._t('newuser.name_label'))}</label>
        <input id="rfid-name" class="field" type="text" data-field="name" value="${rfidEsc(d.name)}" ${d.name ? '' : 'data-autofocus'} placeholder="${rfidEsc(this._t('newuser.name_placeholder'))}">
        <span class="hint">${rfidEsc(this._t('newuser.name_hint'))}</span>`;
    } else if (d.step === 2) {
      body = this._entryStepHtml();
    } else {
      body = this._actionsStepHtml();
    }
    return `
      ${this._topHtml(editing ? this._t('newuser.title_edit', { name: d.name || '' }) : this._t('newuser.title_new'), 'users')}
      <div class="stack">
        <div class="steps">${steps}</div>
        ${this._msgHtml()}
        ${body}
        <div class="row" style="margin-top:4px">
          <button class="btn sec grow" data-act="step-back" ${d.step === 1 ? 'disabled' : ''}>${rfidEsc(this._t('back'))}</button>
          ${d.step < 3
            ? `<button class="btn grow" data-act="step-next">${rfidEsc(this._t('newuser.next'))}</button>`
            : `<button class="btn grow" data-act="save-user" ${this._busy ? 'disabled' : ''}>${rfidEsc(this._t(editing ? 'newuser.save_edit' : 'newuser.save_new'))}</button>`}
        </div>
        ${editing ? this._copyHtml(d) : ''}
        ${editing ? this._deleteHtml(d) : ''}
      </div>`;
  }

  _entryStepHtml() {
    const d = this._draft;
    const editing = d.mode === 'edit';
    const n = d.pin.length;
    const dots = Math.max(4, Math.min(8, n));
    const dotHtml = Array.from({ length: dots }, (_, i) => `<span class="${i < n ? 'on' : ''}"></span>`).join('');
    const keys = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '', '0', 'del'].map((k) => {
      if (k === '') return '<span></span>';
      if (k === 'del') return `<button class="key fn" data-act="draft-del" aria-label="${rfidEsc(this._t('pin.delete_aria'))}">⌫</button>`;
      return `<button class="key" data-act="draft-key" data-v="${k}" aria-label="${k}">${k}</button>`;
    }).join('');
    const uses = [[1, '1'], [3, '3'], [10, '10'], [0, '∞']].map(([v, t]) =>
      `<button class="chip ${d.uses === v ? 'on' : ''}" data-act="uses" data-v="${v}" aria-pressed="${d.uses === v}">${t}</button>`).join('');
    const rfidPlaceholder = d.hasRfid && !d.rfid
      ? this._t('entry.rfid_set', { hint: d.rfidHint || '' })
      : this._t('entry.rfid_placeholder');
    return `
      ${editing ? this._currentPinHtml(d) : ''}
      <div class="label">${rfidEsc(this._t('entry.pin_to_type'))} ${editing ? `<span class="hint">${rfidEsc(this._t('entry.keep_pin'))}</span>` : ''}</div>
      <div class="dots" aria-label="${rfidEsc(this._t('pin.digits_aria', { count: n }))}">${dotHtml}</div>
      <div class="keys">${keys}</div>
      <span class="hint">${rfidEsc(this._t('entry.pin_hint'))}</span>
      <div class="label" style="margin-top:6px">${rfidEsc(this._t('entry.card_label'))} <span class="hint">${rfidEsc(this._t('entry.optional'))}</span></div>
      <div class="row">
        <button class="btn sec grow" data-act="read-rfid" style="${this._listening ? 'border-color:#6539b0;color:#6539b0' : ''}">${rfidIcon('wave', 20)}${rfidEsc(this._t(this._listening ? 'entry.listening' : 'entry.read_card'))}</button>
      </div>
      <input class="field" type="text" data-field="rfid" value="${rfidEsc(d.rfid)}" placeholder="${rfidEsc(rfidPlaceholder)}" aria-label="${rfidEsc(this._t('entry.card_label'))}">
      <div class="card-box stack" style="gap:10px">
        <div class="row">
          <div class="grow"><strong>${rfidEsc(this._t('entry.temp_title'))}</strong><div class="sub">${rfidEsc(this._t('entry.temp_sub'))}</div></div>
          <button class="sw" role="switch" aria-checked="${d.temp}" aria-label="${rfidEsc(this._t('entry.switch_aria'))}" data-act="toggle-temp"><span></span></button>
        </div>
        ${d.temp ? `
          <div class="row" style="align-items:stretch">
            <label class="grow hint">${rfidEsc(this._t('entry.from'))}<input class="field" type="datetime-local" data-field="from" value="${rfidEsc(d.from)}"></label>
            <label class="grow hint">${rfidEsc(this._t('entry.until'))}<input class="field" type="datetime-local" data-field="until" value="${rfidEsc(d.until)}"></label>
          </div>
          <div class="row" style="justify-content:space-between;flex-wrap:wrap">
            <span>${rfidEsc(this._t('entry.uses'))}</span>
            <div class="row" style="gap:6px">${uses}</div>
          </div>` : ''}
      </div>`;
  }

  // Azioni da mostrare: con la ricerca tutte quelle che corrispondono (anche oltre le prime 6 per tipo),
  // sempre quelle già scelte.
  _visibleActions() {
    const d = this._draft;
    const q = String(this._actFind || '').trim().toLowerCase();
    if (!q) return d.actions;
    const hit = (a) => `${a.title} ${a.sub} ${a.entity_id || ''}`.toLowerCase().includes(q);
    const have = new Set(d.actions.map((a) => a.entity_id || a.id));
    const extra = this._presetActions(0).filter((p) => !have.has(p.entity_id) && hit(p));
    this._actExtra = extra;
    return [...d.actions.filter((a) => a.selected || hit(a)), ...extra];
  }

  _actionsStepHtml() {
    const d = this._draft;
    const visible = this._visibleActions();
    const total = this._presetActions(0).length;
    const rows = visible.map((a) => {
      const key = rfidKeypad(a.keypad_action);
      const keyLabel = this._t(key.labelKey);
      // Per le azioni scelte: quale tasto del tastierino le attiva (icona grande).
      const picker = a.selected ? `
        <div class="kp-row" role="group" aria-label="${rfidEsc(this._t('actions.picker_aria', { title: a.title }))}">
          ${RFID_KEYPAD.map((k) => `<button class="kp ${k.value === key.value ? 'on' : ''}" data-act="kp" data-id="${rfidEsc(a.id)}" data-v="${k.value}" aria-label="${rfidEsc(this._t(k.labelKey))}" aria-pressed="${k.value === key.value}">${rfidIcon(k.icon, 24)}<span>${rfidEsc(this._t(k.labelKey))}</span></button>`).join('')}
        </div>` : '';
      return `
      <div class="actwrap">
        <button class="act ${a.selected ? 'on' : ''}" data-act="toggle-action" data-id="${rfidEsc(a.id)}" aria-pressed="${a.selected}">
          <span class="box">${a.selected ? '<span style="display:block;color:#fff;font-size:14px;text-align:center;line-height:18px">✓</span>' : ''}</span>
          <span class="grow" style="display:flex;flex-direction:column;gap:2px">
            <span style="font-weight:600">${rfidEsc(a.title)}</span>
            <span class="sub">${rfidEsc(a.sub)}</span>
          </span>
          <span class="kpi" title="${rfidEsc(keyLabel)}" aria-label="${rfidEsc(this._t('actions.key_aria', { label: keyLabel }))}">${rfidIcon(key.icon, 22)}</span>
        </button>
        ${picker}
      </div>`;
    }).join('');
    const options = Object.keys(this._entityGroups()).map((domain) => this._entityGroups()[domain].map((e) =>
      `<option value="${rfidEsc(e.id)}" ${d.custom.entity === e.id ? 'selected' : ''}>${rfidEsc(e.name)} (${rfidEsc(e.id)})</option>`).join('')).join('');
    return `
      <div class="label">${rfidEsc(this._t('actions.title'))}</div>
      <input class="field" type="search" data-field="act-find" value="${rfidEsc(this._actFind || '')}"
        placeholder="${rfidEsc(this._t('actions.search', { count: total }))}" aria-label="${rfidEsc(this._t('actions.search', { count: total }))}">
      ${rows || `<p class="sub">${rfidEsc(this._t(this._actFind ? 'actions.no_match' : 'actions.none'))}</p>`}
      ${!this._actFind && total > d.actions.length ? `<span class="hint">${rfidEsc(this._t('actions.more', { count: total - d.actions.filter((x) => !x.existing).length }))}</span>` : ''}
      ${d.customOpen ? `
        <div class="card-box stack" style="gap:10px">
          <label class="hint">${rfidEsc(this._t('actions.entity'))}<select class="field" data-field="custom-entity"><option value="">${rfidEsc(this._t('actions.choose'))}</option>${options}</select></label>
          <label class="hint">${rfidEsc(this._t('actions.service'))}<input class="field" type="text" data-field="custom-service" value="${rfidEsc(d.custom.service)}" placeholder="${rfidEsc(this._t('actions.service_placeholder'))}"></label>
          <label class="hint">${rfidEsc(this._t('actions.name'))}<input class="field" type="text" data-field="custom-name" value="${rfidEsc(d.custom.name)}" placeholder="${rfidEsc(this._t('actions.name_placeholder'))}"></label>
          <div class="row"><button class="btn grow" data-act="add-custom">${rfidEsc(this._t('actions.add'))}</button><button class="btn sec grow" data-act="close-custom">${rfidEsc(this._t('actions.cancel'))}</button></div>
        </div>` : `<button class="btn sec" data-act="open-custom">${rfidIcon('plus', 18)}${rfidEsc(this._t('actions.custom_open'))}</button>`}`;
  }

  // Più tastierini ------------------------------------------------------
  _keypadSwitchHtml() {
    const list = this._keypads();
    if (list.length < 2) return '';
    const current = this._entity();
    const chips = list.map((k) => `<button class="chip ${k.entity === current ? 'on' : ''}" data-act="kp-select" data-v="${rfidEsc(k.entity)}" aria-pressed="${k.entity === current}">${rfidEsc(k.label)}</button>`).join('');
    return `<div class="kp-switch" role="group" aria-label="${rfidEsc(this._t('keypad.switch_aria'))}">${chips}</div>`;
  }

  _copyHtml(d) {
    const current = this._deviceId();
    const others = this._keypads().filter((k) => k.deviceId !== current);
    if (!others.length) return '';
    if (!d.copyOpen) {
      return `<button class="btn sec" data-act="copy-open">${rfidIcon('plus', 18)}${rfidEsc(this._t('copy.title'))}</button>`;
    }
    const options = others.map((k) => `<option value="${rfidEsc(k.deviceId)}" ${this._copyTarget === k.deviceId ? 'selected' : ''}>${rfidEsc(k.label)}</option>`).join('');
    return `
      <div class="card-box stack" style="gap:10px">
        <strong>${rfidEsc(this._t('copy.title'))}</strong>
        <span class="sub">${rfidEsc(this._t('copy.text'))}</span>
        <label class="hint">${rfidEsc(this._t('copy.keypad'))}<select class="field" data-field="copy-target"><option value="">${rfidEsc(this._t('actions.choose'))}</option>${options}</select></label>
        <div class="row"><button class="btn grow" data-act="copy-start" ${this._copyTarget ? '' : 'disabled'}>${rfidEsc(this._t('copy.start'))}</button><button class="btn sec grow" data-act="copy-close">${rfidEsc(this._t('actions.cancel'))}</button></div>
      </div>`;
  }

  _addKeypadHtml() {
    const k = this._kpAdd || { found: null, deviceId: '', topic: '', busy: false };
    const found = k.found;
    // Tastierini già configurati: compaiono ma non si possono scegliere di nuovo.
    const configured = this._keypads();
    const isAdded = (d) => configured.some((c) => (c.topic && c.topic === d.topic) || c.deviceId === rfidSlug(d.friendly_name));
    let list = '';
    if (found !== null) {
      list = found.length
        ? found.map((d, i) => {
          const added = isAdded(d);
          return `
          <button class="act ${!added && d.topic === k.topic ? 'on' : ''}" data-act="kp-pick" data-v="${i}" aria-pressed="${!added && d.topic === k.topic}" ${added ? 'disabled' : ''}>
            <span class="grow" style="display:flex;flex-direction:column;gap:2px"><span style="font-weight:600">${rfidEsc(d.friendly_name)}</span><span class="sub">${rfidEsc(d.model)} · ${rfidEsc(d.topic)}</span></span>
            ${added ? `<span class="tag off">${rfidEsc(this._t('keypad.already_added'))}</span>` : ''}
          </button>`;
        }).join('')
        : `<p class="sub">${rfidEsc(this._t('addkp.none'))}</p>`;
    }
    return `
      ${this._topHtml(this._t('addkp.title'), 'operator')}
      <div class="stack">
        ${this._msgHtml()}
        <div class="card-box stack" style="gap:10px">
          <span class="sub">${rfidEsc(this._t('addkp.discover_text'))}</span>
          <button class="btn" data-act="kp-discover" ${k.busy ? 'disabled' : ''}>${rfidIcon('wave', 20)}${rfidEsc(this._t(k.busy ? 'addkp.searching' : 'addkp.discover'))}</button>
        </div>
        ${list ? `<div class="label">${rfidEsc(this._t('addkp.found'))}</div>${list}` : ''}
        <div class="card-box stack" style="gap:10px">
          <label class="hint">${rfidEsc(this._t('addkp.name_label'))}<input class="field" type="text" data-field="kp-device" value="${rfidEsc(k.deviceId)}" placeholder="${rfidEsc(this._t('addkp.name_placeholder'))}"></label>
          <label class="hint">${rfidEsc(this._t('addkp.topic_label'))}<input class="field" type="text" data-field="kp-topic" value="${rfidEsc(k.topic)}" placeholder="${rfidEsc(this._t('addkp.topic_placeholder'))}"></label>
          <button class="btn" data-act="kp-create" ${k.busy ? 'disabled' : ''}>${rfidEsc(this._t('addkp.create'))}</button>
        </div>
      </div>`;
  }

  async _discoverKeypads() {
    this._kpAdd = { ...(this._kpAdd || {}), busy: true };
    this._render();
    try {
      const r = await this._resp('discover_keypads');
      this._kpAdd = { ...this._kpAdd, busy: false, found: Array.isArray(r.devices) ? r.devices : [] };
    } catch (err) {
      this._kpAdd = { ...this._kpAdd, busy: false, found: [] };
      this._setMsg(err.message || this._t('addkp.discover_failed'), 'err');
    }
    this._render();
  }

  _pickKeypad(index) {
    const d = ((this._kpAdd && this._kpAdd.found) || [])[Number(index)];
    if (!d) return undefined;
    const configured = this._keypads();
    if (configured.some((c) => (c.topic && c.topic === d.topic) || c.deviceId === rfidSlug(d.friendly_name))) {
      return undefined;
    }
    this._kpAdd = { ...this._kpAdd, deviceId: rfidSlug(d.friendly_name), topic: d.topic };
    return this._render();
  }

  _kpFail(text) {
    this._kpAdd = { ...(this._kpAdd || {}), busy: false };
    this._setMsg(text, 'err');
    this._render();
  }

  // Crea la voce dell'integrazione con lo stesso flusso che usa Impostazioni → Integrazioni.
  async _createKeypad() {
    const k = this._kpAdd || {};
    if (!k.deviceId) return this._kpFail(this._t('addkp.need_name'));
    if (!k.topic || !k.topic.includes('/')) return this._kpFail(this._t('addkp.need_topic'));
    this._kpAdd = { ...k, busy: true };
    this._render();
    let flowId = '';
    try {
      const flow = await this._hass.callApi('POST', 'config/config_entries/flow', { handler: 'rfid_access_control' });
      flowId = flow.flow_id;
      const res = await this._hass.callApi('POST', `config/config_entries/flow/${flowId}`, {
        device_id: k.deviceId, mqtt_topic: k.topic,
      });
      if (res.type === 'create_entry') {
        this._kpAdd = null;
        this._setMsg(this._t('addkp.created', { name: k.deviceId }), 'ok');
        return this._go('operator');
      }
      let text = this._t('addkp.check');
      if (res.type === 'abort') text = res.reason === 'already_configured' ? this._t('addkp.already') : this._t('addkp.cancelled');
      await this._hass.callApi('DELETE', `config/config_entries/flow/${flowId}`).catch(() => {});
      return this._kpFail(text);
    } catch (err) {
      if (flowId) await this._hass.callApi('DELETE', `config/config_entries/flow/${flowId}`).catch(() => {});
      return this._kpFail(err.message || this._t('addkp.failed'));
    }
  }

  _deleteHtml(d) {
    if (d.confirmDelete) {
      return `
        <div class="card-box stack" style="gap:10px;border:2px solid #c5221f">
          <strong>${rfidEsc(this._t('delete.confirm_title', { name: d.name }))}</strong>
          <span class="sub">${rfidEsc(this._t('delete.cannot_undo'))}</span>
          <div class="row">
            <button class="btn danger grow" data-act="delete-user" ${this._busy ? 'disabled' : ''}>${rfidEsc(this._t('delete.yes'))}</button>
            <button class="btn sec grow" data-act="delete-cancel">${rfidEsc(this._t('actions.cancel'))}</button>
          </div>
        </div>`;
    }
    return `<button class="btn danger" data-act="delete-ask">${rfidIcon('close', 20)}${rfidEsc(this._t('delete.ask'))}</button>`;
  }

  _currentPinHtml(d) {
    if (!d.hasPin) return `<span class="hint">${rfidEsc(this._t('entry.no_pin'))}</span>`;
    const shown = d.pinVisible && d.shownPin ? rfidEsc(d.shownPin) : '••••';
    return `
      <div class="pinline">
        <span class="label">${rfidEsc(this._t('entry.current_pin'))}</span>
        <span class="row" style="gap:6px"><b>${shown}</b>
          <button class="ib" data-act="reveal-pin" aria-label="${rfidEsc(this._t(d.pinVisible ? 'entry.hide_pin' : 'entry.show_pin'))}">${rfidIcon(d.pinVisible ? 'eyeoff' : 'eye', 22)}</button>
        </span>
      </div>`;
  }

  _revealPin() {
    const d = this._draft;
    if (!d) return undefined;
    if (d.shownPin) {
      d.pinVisible = !d.pinVisible;
      return this._render();
    }
    return this._startPin('revealPin', 'newuser');
  }

  async _deleteUser() {
    const d = this._draft;
    if (!d || this._busy) return;
    this._busy = true;
    this._render();
    try {
      await this._call('remove_user', { user_id: d.userId });
      this._draft = null;
      this._busy = false;
      this._setMsg(this._t('users.deleted', { name: d.name }), 'ok');
      this._view = 'users';
      this._render();
    } catch (err) {
      this._busy = false;
      this._fail(err.message || this._t('users.delete_failed'));
    }
  }

  _sosHtml() {
    const list = this._attrs().sos_actions || [];
    const f = this._sos;
    const rows = list.length
      ? list.map((s) => `
        <div class="row" style="padding:6px 0">
          <span class="grow"><strong>${rfidEsc(s.action_name)}</strong><span class="sub" style="display:block">${rfidEsc(s.service)} → ${rfidEsc(s.entity_id)}</span></span>
          <button class="btn small sec" data-act="sos-remove" data-id="${rfidEsc(s.action_name)}" aria-label="${rfidEsc(this._t('sos.remove_aria', { name: s.action_name }))}">${rfidEsc(this._t('sos.remove'))}</button>
        </div>`).join('')
      : `<span class="sub">${rfidEsc(this._t('sos.none'))}</span>`;
    const options = Object.values(this._entityGroups()).flat().map((e) =>
      `<option value="${rfidEsc(e.id)}" ${f.entity === e.id ? 'selected' : ''}>${rfidEsc(e.name)} (${rfidEsc(e.id)})</option>`).join('');
    return `
      <div class="card-box stack" style="gap:10px">
        <div class="row">${rfidIcon('alert', 22)}<div class="grow"><strong>${rfidEsc(this._t('sos.title'))}</strong><div class="sub">${rfidEsc(this._t('sos.text'))}</div></div></div>
        ${rows}
        ${f.open ? `
          <div class="card-box stack" style="gap:10px">
            <label class="hint">${rfidEsc(this._t('actions.entity'))}<select class="field" data-field="sos-entity"><option value="">${rfidEsc(this._t('actions.choose'))}</option>${options}</select></label>
            <label class="hint">${rfidEsc(this._t('actions.service'))}<input class="field" type="text" data-field="sos-service" value="${rfidEsc(f.service)}" placeholder="${rfidEsc(this._t('sos.service_placeholder'))}"></label>
            <label class="hint">${rfidEsc(this._t('actions.name'))}<input class="field" type="text" data-field="sos-name" value="${rfidEsc(f.name)}" placeholder="${rfidEsc(this._t('sos.name_placeholder'))}"></label>
            <div class="row"><button class="btn grow" data-act="sos-add">${rfidEsc(this._t('sos.add'))}</button><button class="btn sec grow" data-act="sos-close">${rfidEsc(this._t('sos.cancel'))}</button></div>
          </div>` : `<button class="btn sec" data-act="sos-open">${rfidIcon('plus', 18)}${rfidEsc(this._t('sos.add_open'))}</button>`}
      </div>`;
  }

  async _addSos() {
    const f = this._sos;
    if (!f.entity) return this._sosMsg(this._t('sos.pick_entity'), 'err');
    if (!f.service || !f.service.includes('.')) return this._sosMsg(this._t('sos.service_format'), 'err');
    const name = f.name.trim() || this._t('sos.default_name', { entity: f.entity });
    try {
      await this._call('add_sos_action', { action_name: name, action_entity: f.entity, action_service: f.service });
      this._sos = { open: false, entity: '', service: '', name: '' };
      return this._sosMsg(this._t('sos.added'), 'ok');
    } catch (err) {
      return this._sosMsg(err.message || this._t('sos.op_failed'), 'err');
    }
  }

  async _removeSos(name) {
    try {
      await this._call('remove_sos_action', { action_name: name });
      return this._sosMsg(this._t('sos.removed'), 'ok');
    } catch (err) {
      return this._sosMsg(err.message || this._t('sos.op_failed'), 'err');
    }
  }

  _sosMsg(text, kind) {
    this._setMsg(text, kind);
    this._render();
  }

  _entityGroups() {
    const wanted = ['automation', 'scene', 'script', 'lock', 'light', 'switch', 'cover', 'alarm_control_panel', 'siren'];
    const groups = {};
    const states = this._hass ? this._hass.states : {};
    Object.keys(states).sort().forEach((id) => {
      const domain = id.split('.')[0];
      if (!wanted.includes(domain)) return;
      const name = states[id].attributes?.friendly_name || id;
      (groups[domain] = groups[domain] || []).push({ id, name, service: this._defaultService(domain) });
    });
    return groups;
  }

  _defaultService(domain) {
    return {
      automation: 'automation.trigger', scene: 'scene.turn_on', script: 'script.turn_on', lock: 'lock.unlock', light: 'light.turn_on',
      switch: 'switch.turn_on', cover: 'cover.open_cover', alarm_control_panel: 'alarm_control_panel.alarm_disarm', siren: 'siren.turn_on',
    }[domain] || '';
  }

  _presetActions(limit = 6) {
    const groups = this._entityGroups();
    const list = [];
    const verbKey = {
      automation: 'verb.run', scene: 'verb.activate', script: 'verb.run', lock: 'verb.open', light: 'verb.on',
      switch: 'verb.activate', cover: 'verb.open', alarm_control_panel: 'verb.disarm', siren: 'verb.activate',
    };
    Object.keys(groups).forEach((domain) => groups[domain].slice(0, limit || undefined).forEach((e) => {
      const verb = this._t(verbKey[domain]);
      const title = this._t('preset.title', { verb, name: e.name });
      list.push({ id: `p:${e.id}`, title, sub: e.id, entity_id: e.id, service: e.service, keypad_action: domain === 'lock' || domain === 'alarm_control_panel' ? 'disarm' : 'any', action_name: title, existing: false, selected: false });
    }));
    return list;
  }

  // Menu operatore ----------------------------------------------------------
  _operatorHtml() {
    const a = this._attrs();
    const inst = this._installerRemaining();
    const durations = [15, 30, 60].map((m) => `<button class="dur ${this._instMinutes === m ? 'on' : ''}" data-act="inst-pick" data-v="${m}" aria-pressed="${this._instMinutes === m}">${rfidEsc(this._t('duration.minutes', { minutes: m }))}</button>`).join('');
    const test = this._testResult;
    let testHtml = '';
    if (test) {
      if (test.found) {
        const state = this._t(test.block_reason ? 'test.user_inactive' : 'test.user_active');
        testHtml = `<div class="msg ok"><b>${rfidEsc(test.user_name)}</b> · ${rfidEsc(state)}</div>`;
      } else {
        testHtml = `<div class="msg err">${rfidEsc(this._t('test.none'))}</div>`;
      }
    }
    return `
      ${this._topHtml(this._t('operator.title'), 'home')}
      <div class="stack">
        ${this._msgHtml()}
        <div class="label">${rfidEsc(this._t('operator.status'))}</div>
        <div class="card-box stack" style="gap:8px">
          <div class="row"><span class="grow">${rfidEsc(this._t('operator.cover'))}</span><strong>${rfidEsc(this._t(a.tamper_active ? 'operator.cover_open' : 'operator.cover_closed'))}</strong></div>
          <div class="row"><span class="grow">${rfidEsc(this._t('operator.antitamper'))}</span><strong>${rfidEsc(this._t(a.keypad_locked_by_tamper ? 'operator.active' : 'operator.none'))}</strong></div>
        </div>
        <div class="card-box stack" style="gap:10px;${inst ? 'border:2px solid #8a4b00' : ''}">
          <div class="row">${rfidIcon('tool', 22)}<div class="grow"><strong>${rfidEsc(this._t('installer.title'))}</strong><div class="sub">${rfidEsc(this._t('installer.text'))}</div></div></div>
          ${inst ? `
            <div class="row"><span class="countdown" id="countdown">${this._fmtRemaining(inst)}</span><span class="sub">${rfidEsc(this._t('installer.remaining'))}</span></div>
            <button class="btn sec" data-act="inst-stop">${rfidEsc(this._t('installer.stop'))}</button>` : `
            <div class="row" style="gap:8px">${durations}</div>
            <button class="btn warn" data-act="inst-start">${rfidEsc(this._t('installer.start', { minutes: this._instMinutes }))}</button>`}
        </div>
        ${this._sosHtml()}
        <button class="btn sec" data-act="kp-add">${rfidIcon('plus', 18)}<span class="btn-line">${rfidEsc(this._t('addkp.title'))}<small>${rfidEsc(this._t('addkp.discover'))}</small></span></button>
        <div class="card-box stack" style="gap:10px">
          <strong>${rfidEsc(this._t('test.title'))}</strong>
          <span class="sub">${rfidEsc(this._t('test.text'))}</span>
          <div class="row" style="gap:8px">
            <input class="field" type="password" inputmode="numeric" autocomplete="off" data-field="test-code" aria-label="${rfidEsc(this._t('test.aria'))}">
            <button class="btn small" data-act="test-code">${rfidEsc(this._t('test.button'))}</button>
          </div>
          ${testHtml}
        </div>
        <button class="btn sec" data-act="change-operator">${rfidIcon('key', 20)}${rfidEsc(this._t('operator.change_pin'))}</button>
      </div>`;
  }

  _installerRemaining() {
    const until = this._attrs().installer_until;
    if (!this._attrs().installer_active || !until) return 0;
    return Math.max(0, Math.round((Date.parse(until) - Date.now()) / 1000));
  }

  _fmtRemaining(seconds) {
    const m = Math.floor(seconds / 60);
    const s = String(seconds % 60).padStart(2, '0');
    return `${m}:${s}`;
  }

  _startTick() {
    this._tickTimer = setInterval(() => {
      const el = this.shadowRoot.getElementById('countdown');
      const left = this._installerRemaining();
      if (el && left > 0) el.textContent = this._fmtRemaining(left);
      else if (left === 0 && this._attrs().installer_active) this._render();
    }, 1000);
  }

  _stopTick() {
    if (this._tickTimer) clearInterval(this._tickTimer);
    this._tickTimer = null;
  }

  // ---------------------------------------------------------------- eventi
  _helpHtml() {
    const lang = this._lang() === 'it' ? 'it' : 'en';
    const pick = this._helpPick || 0;
    const rows = [1, 2, 3, 4, 5, 6, 7].map((n) => `
      <button class="btn ${n === pick ? '' : 'sec'}" data-act="helpv" data-n="${n}">${n}. ${rfidEsc(this._t(`help.s${n}`))}</button>
      ${n === pick ? `<video class="helpvid" controls playsinline autoplay preload="metadata" src="${RFID_HELP_URL}/${lang}/help-${n}.mp4?v=${RFID_CARD_VERSION}"></video>` : ''}`).join('');
    const note = this._t('help.video_note');
    return `
      <div class="top">
        <button class="ib" data-act="helpback" aria-label="${rfidEsc(this._t('back'))}">${rfidIcon('back')}</button>
        <h1>${rfidEsc(this._t('help.title'))}</h1>
      </div>
      <span class="sub">${rfidEsc(this._t('help.text'))}${note ? ` ${rfidEsc(note)}` : ''}</span>
      <div class="helplist">${rows}</div>`;
  }

  _onClick(e) {
    const el = e.target.closest ? e.target.closest('[data-act]') : null;
    if (!el) return;
    this._touch();
    this._act(el.dataset.act, el);
  }

  _onInput(e) {
    const field = e.target.dataset ? e.target.dataset.field : null;
    if (!field) return;
    if (field === 'search') {
      this._search = e.target.value;
      const list = this.shadowRoot.getElementById('ulist');
      if (list) list.innerHTML = this._userRows();
      return;
    }
    if (field === 'test-code') return;
    if (field === 'reset-code') {
      // Codice incollato o scritto: appena ci sono 6 cifre si va avanti da soli
      const digits = String(e.target.value || '').replace(/\D/g, '').slice(0, 6);
      if (digits !== e.target.value) e.target.value = digits;
      this._pin = digits;
      if (digits.length === 6) this._submitPin();
      return;
    }
    if (field.startsWith('al-')) return this._alarmInput(field, e.target.value, e.target, e.type);
    if (field === 'copy-target') {
      this._copyTarget = e.target.value;
      return this._render();
    }
    if (field === 'kp-device' || field === 'kp-topic') {
      const key = field === 'kp-device' ? 'deviceId' : 'topic';
      this._kpAdd = { ...(this._kpAdd || { found: null, busy: false }), [key]: e.target.value.trim() };
      return undefined;
    }
    if (field === 'sos-entity') {
      this._sos.entity = e.target.value;
      this._sos.service = this._defaultService(e.target.value.split('.')[0]);
      return this._render();
    }
    if (field === 'sos-service') return void (this._sos.service = e.target.value.trim());
    if (field === 'sos-name') return void (this._sos.name = e.target.value);
    if (field === 'act-find') {
      // Ricerca nel passo "Cosa succede": si ridisegna e il cursore resta nel campo
      const value = e.target.value;
      this._actFind = value;
      this._render();
      const box = this.shadowRoot.querySelector('[data-field="act-find"]');
      if (box) { box.focus(); box.setSelectionRange(value.length, value.length); }
      return undefined;
    }
    if (!this._draft) return;
    const d = this._draft;
    if (field === 'name') d.name = e.target.value;
    if (field === 'rfid') d.rfid = e.target.value.trim().toUpperCase();
    if (field === 'from') d.from = e.target.value;
    if (field === 'until') d.until = e.target.value;
    if (field === 'custom-entity') {
      d.custom.entity = e.target.value;
      const domain = e.target.value.split('.')[0];
      d.custom.service = this._defaultService(domain);
      this._render();
    }
    if (field === 'custom-service') d.custom.service = e.target.value.trim();
    if (field === 'custom-name') d.custom.name = e.target.value;
  }

  _onKey(e) {
    if (this._view === 'alarmpin') return this._alarmKey(e);
    if (this._view === 'vkeypad') return this._vkKey(e);
    if (this._view !== 'pin') return;
    if (/^\d$/.test(e.key)) {
      e.preventDefault();
      this._pushDigit(e.key);
    } else if (e.key === 'Backspace') {
      e.preventDefault();
      this._pin = this._pin.slice(0, -1);
      this._render();
    } else if (e.key === 'Enter') {
      e.preventDefault();
      this._submitPin();
    }
  }

  _pushDigit(digit) {
    if (this._pin.length >= 8) return;
    this._pin += digit;
    this._pinError = '';
    this._render();
  }

  _act(name, el) {
    if (name.startsWith('alarm-')) return this._alarmAct(name, el);
    switch (name) {
      case 'go':
        return this._go(el.dataset.v);
      case 'sens-tab':
        this._sensTab = el.dataset.v;
        return this._render();
      case 'zone-open': {
        this._zoneOpen = { ...(this._zoneOpen || {}) };
        this._zoneOpen[el.dataset.v] = !this._zoneOpen[el.dataset.v];
        return this._render();
      }
      case 'help':
        // Si apre sul video della sezione in cui si è
        return this._go('help', { _helpBack: this._view, _helpPick: RFID_HELP_OF[this._view] || 0 });
      case 'helpv':
        this._helpPick = Number(el.dataset.n) || 0;
        return this._render();
      case 'helpback':
        return this._go(this._helpBack && this._helpBack !== 'help' ? this._helpBack : 'home');
      case 'lock':
        return this._lock();
      case 'manage':
        if (this._unlocked) return this._go('users');
        return this._startPin('admin', 'users');
      case 'operator-enter':
        if (this._operatorPin) return this._go('operator');
        return this._startPin('operator', 'operator');
      case 'tamper-unlock':
        return this._startPin('unlock', 'tamper');
      case 'pin-resetcancel':
        this._resetSave(true);
        return this._go('home');
      case 'pin-forgot':
        this._pinError = '';
        this._resetWhich = el.dataset.v === 'admin' ? 'admin' : 'operator';
        return this._go('forgotpin');
      case 'pin-sendcode':
        if (this._busy) return undefined;
        this._busy = true;
        return Promise.resolve(this._resp('pin_reset_request', { which: this._resetWhich })).then((r) => {
          this._busy = false;
          const devices = (r && r.devices) || [];
          const failed = (r && r.failed) || [];
          this._resetSentTo = this._t('pin.reset_sent_to', { devices: devices.join(', ') || '—' })
            + (failed.length ? ' ' + this._t('pin.reset_failed_to', { devices: failed.join(', ') }) : '');
          this._resetSave();
          this._startPin('resetCode', 'home');
        }).catch((err) => {
          this._busy = false;
          this._setMsg(err.message || this._t('pin.op_failed'), 'err');
          this._render();
        });
      case 'setup': {
        const a = this._attrs();
        return this._startPin(a.admin_pin_set ? 'setupOperator' : 'setupAdmin', 'home');
      }
      case 'key':
        return this._pushDigit(el.dataset.v);
      case 'key-del':
        this._pin = this._pin.slice(0, -1);
        this._pinError = '';
        return this._render();
      case 'pin-submit':
        return this._submitPin();
      case 'edit-user':
        return this._editUser(el.dataset.id);
      case 'new-user':
        return this._newUser();
      case 'toggle-user':
        return this._toggleUser(el.dataset.id);
      case 'step':
        return this._goStep(Number(el.dataset.v));
      case 'step-back':
        return this._goStep(this._draft.step - 1);
      case 'step-next':
        return this._nextStep();
      case 'save-user':
        return this._saveUser();
      case 'draft-key':
        if (this._draft.pin.length < 8) this._draft.pin += el.dataset.v;
        return this._render();
      case 'draft-del':
        this._draft.pin = this._draft.pin.slice(0, -1);
        return this._render();
      case 'read-rfid':
        return this._toggleListen();
      case 'toggle-temp':
        this._draft.temp = !this._draft.temp;
        if (this._draft.temp && !this._draft.from) this._draft.from = this._nowLocal();
        return this._render();
      case 'uses':
        this._draft.uses = Number(el.dataset.v);
        return this._render();
      case 'toggle-action': {
        let item = this._draft.actions.find((a) => a.id === el.dataset.id);
        if (!item) {
          // Trovata con la ricerca: entra nell'elenco già scelta
          item = (this._actExtra || []).find((a) => a.id === el.dataset.id);
          if (item) { this._draft.actions.push({ ...item, selected: true }); return this._render(); }
        }
        if (item) item.selected = !item.selected;
        return this._render();
      }
      case 'open-custom':
        this._draft.customOpen = true;
        return this._render();
      case 'close-custom':
        this._draft.customOpen = false;
        return this._render();
      case 'add-custom':
        return this._addCustom();
      case 'inst-pick':
        this._instMinutes = Number(el.dataset.v);
        return this._render();
      case 'inst-start':
        return this._setInstaller(this._instMinutes || 15);
      case 'inst-stop':
        return this._setInstaller(0);
      case 'test-code':
        return this._testCode();
      case 'change-operator':
        return this._startPin('newOperator', 'operator');
      case 'change-admin':
        return this._startPin('changeAdminCurrent', 'users');
      case 'kp':
        if (this._draft) {
          const item = this._draft.actions.find((a) => a.id === el.dataset.id);
          if (item) item.keypad_action = el.dataset.v;
        }
        return this._render();
      case 'reveal-pin':
        return this._revealPin();
      case 'delete-ask':
        this._draft.confirmDelete = true;
        return this._render();
      case 'delete-cancel':
        this._draft.confirmDelete = false;
        return this._render();
      case 'delete-user':
        return this._deleteUser();
      case 'kp-select':
        this._entityId = el.dataset.v;
        this._msg = null;
        return this._render();
      case 'kp-add':
        this._kpAdd = { found: null, deviceId: '', topic: '', busy: false };
        return this._go('addkeypad');
      case 'kp-discover':
        return this._discoverKeypads();
      case 'kp-pick':
        return this._pickKeypad(el.dataset.v);
      case 'kp-create':
        return this._createKeypad();
      case 'copy-open':
        this._draft.copyOpen = true;
        this._copyTarget = '';
        return this._render();
      case 'copy-close':
        this._draft.copyOpen = false;
        this._copyTarget = '';
        return this._render();
      case 'copy-start':
        return this._startPin('copyUser', 'newuser');
      case 'sos-open':
        this._sos.open = true;
        return this._render();
      case 'sos-close':
        this._sos = { open: false, entity: '', service: '', name: '' };
        return this._render();
      case 'sos-add':
        return this._addSos();
      case 'sos-remove':
        return this._removeSos(el.dataset.id);
      default:
        return undefined;
    }
  }

  _nowLocal() {
    const d = new Date();
    d.setSeconds(0, 0);
    const pad = (n) => String(n).padStart(2, '0');
    return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`;
  }

  _newUser() {
    this._search = '';
    this._draft = {
      mode: 'new', userId: '', name: '', pin: '', rfid: '', temp: false, from: '', until: '', uses: 1,
      hasPin: false, shownPin: '', pinVisible: false, confirmDelete: false,
      step: 1, customOpen: false, custom: { entity: '', service: '', name: '' }, actions: (this._actFind = '', this._presetActions()),
    };
    this._msg = null;
    this._view = 'newuser';
    this._touch();
    this._render();
  }

  _editUser(id) {
    const u = this._users().find((x) => x.user_id === id);
    if (!u) return;
    const existing = (u.actions || []).map((a) => ({
      id: `e:${a.action_name}`, title: a.action_name || a.service, sub: `${a.service} → ${a.entity_id}`,
      entity_id: a.entity_id, service: a.service, keypad_action: a.keypad_action || 'any',
      orig_keypad: a.keypad_action || 'any',
      action_name: a.action_name, existing: true, selected: true,
    }));
    const presets = this._presetActions().filter((p) => !existing.some((e) => e.entity_id === p.entity_id));
    this._draft = {
      mode: 'edit', userId: u.user_id, name: u.user_name, pin: '', rfid: '',
      hasRfid: !!u.has_rfid, rfidHint: u.rfid_hint || '',
      hasPin: !!u.has_pin, shownPin: '', pinVisible: false, confirmDelete: false,
      temp: !!(u.valid_from || u.valid_until || u.max_uses), from: u.valid_from || '', until: u.valid_until || '',
      uses: u.max_uses || 0, step: 1, customOpen: false, custom: { entity: '', service: '', name: '' },
      actions: [...existing, ...presets],
    };
    this._msg = null;
    this._view = 'newuser';
    this._touch();
    this._render();
  }

  _goStep(step) {
    if (!this._draft || step < 1 || step > 3) return;
    if (step > this._draft.step && !this._validateStep(this._draft.step)) return;
    this._draft.step = step;
    this._msg = null;
    this._render();
  }

  _nextStep() {
    this._goStep(this._draft.step + 1);
  }

  _validateStep(step) {
    const d = this._draft;
    this._msg = null;
    if (step === 1 && !d.name.trim()) return this._fail(this._t('users.name_required'));
    if (step === 2) {
      if (d.mode === 'new' && !d.pin && !d.rfid) return this._fail(this._t('users.pin_or_card'));
      if (d.pin && (d.pin.length < 4 || d.pin.length > 8)) return this._fail(this._t('users.pin_length'));
      if (d.temp && d.from && d.until && d.until <= d.from) return this._fail(this._t('users.until_after'));
    }
    return true;
  }

  _fail(text) {
    this._setMsg(text, 'err');
    this._render();
    return false;
  }

  _addCustom() {
    const d = this._draft;
    const c = d.custom;
    if (!c.entity) return this._fail(this._t('users.choose_entity'));
    if (!c.service || !c.service.includes('.')) return this._fail(this._t('users.format_error'));
    const title = c.name.trim() || this._t('actions.custom_default_title', { service: c.service, entity: c.entity });
    d.actions.push({ id: `c:${Date.now().toString(36)}`, title, sub: `${c.service} → ${c.entity}`, entity_id: c.entity, service: c.service, keypad_action: 'any', action_name: title, existing: false, selected: true });
    d.custom = { entity: '', service: '', name: '' };
    d.customOpen = false;
    this._render();
  }

  // Leggi tessera: il servizio read_card aspetta la tessera e la restituisce solo in risposta.
  // Il codice non passa mai dagli attributi del sensore.
  async _toggleListen() {
    if (this._listening) {
      this._stopListen();
      return this._render();
    }
    if (!this._draft) return undefined;
    const token = ++this._listenToken;
    this._listening = true;
    this._render();
    try {
      const r = await this._resp('read_card', { timeout: 20 });
      if (token !== this._listenToken || !this._draft) return undefined;
      this._listening = false;
      if (r.rfid) {
        this._draft.rfid = String(r.rfid).toUpperCase();
        this._setMsg(this._t('users.read_card_ok'), 'ok');
      } else {
        this._setMsg(this._t('users.read_card_none', { seconds: 20 }), 'err');
      }
    } catch (err) {
      if (token !== this._listenToken) return undefined;
      this._listening = false;
      this._setMsg(err.message || this._t('users.read_failed'), 'err');
    }
    return this._render();
  }

  _stopListen() {
    this._listenToken++;
    this._listening = false;
  }

  async _saveUser() {
    const d = this._draft;
    if (this._busy || !this._validateStep(1) || !this._validateStep(2)) return;
    this._busy = true;
    this._render();
    const timing = d.temp
      ? { valid_from: d.from || '', valid_until: d.until || '', max_uses: d.uses || 0 }
      : { valid_from: '', valid_until: '', max_uses: 0 };
    try {
      if (d.mode === 'new') {
        const userId = `${rfidSlug(d.name)}_${Date.now().toString(36)}`;
        await this._call('add_user', { user_id: userId, user_name: d.name.trim(), user_pin: d.pin, user_rfid: d.rfid, ...timing });
        for (const a of d.actions.filter((x) => x.selected)) {
          await this._call('add_action', {
            user_id: userId, action_name: a.action_name, action_entity: a.entity_id, action_service: a.service,
            keypad_action: a.keypad_action,
          });
        }
        this._setMsg(this._t('users.created', { name: d.name.trim() }), 'ok');
      } else {
        await this._call('update_user', { user_id: d.userId, user_name: d.name.trim(), user_pin: d.pin, user_rfid: d.rfid, ...timing });
        // Si toglie e si rimette l'azione anche quando cambia solo il tasto del tastierino.
        for (const a of d.actions.filter((x) => x.existing && (!x.selected || x.keypad_action !== x.orig_keypad))) {
          await this._call('remove_action', { user_id: d.userId, action_name: a.action_name });
        }
        for (const a of d.actions.filter((x) => x.selected && (!x.existing || x.keypad_action !== x.orig_keypad))) {
          await this._call('add_action', {
            user_id: d.userId, action_name: a.action_name, action_entity: a.entity_id, action_service: a.service,
            keypad_action: a.keypad_action,
          });
        }
        this._setMsg(this._t('users.saved'), 'ok');
      }
      this._draft = null;
      this._busy = false;
      this._view = 'users';
      this._render();
    } catch (err) {
      this._busy = false;
      this._fail(err.message || this._t('users.save_failed'));
    }
  }

  async _toggleUser(id) {
    const u = this._users().find((x) => x.user_id === id);
    if (!u) return;
    try {
      await this._call('update_user', { user_id: id, enabled: u.enabled === false });
      this._render();
    } catch (err) {
      this._setMsg(err.message || this._t('users.op_failed'), 'err');
      this._render();
    }
  }

  async _setInstaller(minutes) {
    if (!this._operatorPin) return this._go('operator');
    try {
      await this._call('set_installer_mode', { pin: this._operatorPin, minutes });
      this._setMsg(minutes ? this._t('installer.on_msg', { minutes }) : this._t('installer.off_msg'), 'ok');
    } catch (err) {
      this._setMsg(err.message || this._t('users.op_failed'), 'err');
    }
    this._render();
  }

  async _testCode() {
    const input = this.shadowRoot.querySelector('[data-field="test-code"]');
    const code = (input?.value || '').trim();
    if (!code) return;
    if (input) input.value = '';
    try {
      const r = await this._resp('test_access_code', { operator_pin: this._operatorPin, code });
      this._testResult = r;
    } catch (err) {
      this._testResult = null;
      this._setMsg(err.message || this._t('test.failed'), 'err');
    }
    this._render();
  }
}

// ---------------------------------------------------------------- editor visuale

// ---------------------------------------------------------------- modulo allarme (2.0)
// Le schermate dell'allarme: blocco nella Home, tastierino virtuale, sensori e zone,
// permessi per utente e link della web app. Il PIN si controlla sempre in Home Assistant.
const RFID_ALARM_TAG_CSS = `
.tag.alarm { background: rgba(197,34,31,.12); color: #b3261e; border: 0; cursor: pointer; font-family: inherit; }
.tag.web { background: rgba(0,105,92,.14); color: #00695c; }
.modes { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px; }
.mode { min-height: 64px; border-radius: 12px; border: 1px solid var(--divider-color, #d5dbe2); background: var(--card-background-color, #fff);
  color: var(--primary-text-color, #1b1f24); font: inherit; font-size: 13px; font-weight: 600; cursor: pointer;
  display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 4px; }
.mode.on { border: 2px solid var(--primary-color, #1557b0); background: rgba(21,87,176,.12); }
.chips { display: flex; gap: 8px; flex-wrap: wrap; }
.linkbox { word-break: break-all; font-size: 13px; padding: 10px 12px; border-radius: 12px; background: var(--secondary-background-color, #f4f6f8); }
.zrow { display: flex; align-items: center; gap: 10px; padding: 10px 0; border-bottom: 1px solid var(--divider-color, #eef1f4); }
.zrow:last-child { border-bottom: 0; }
.mini { min-height: 32px; padding: 0 10px; border-radius: 999px; font: inherit; font-size: 12px; font-weight: 600; cursor: pointer;
  border: 1px solid var(--divider-color, #d5dbe2); background: var(--card-background-color, #fff); color: inherit; }
.mini.on { background: var(--primary-color, #1557b0); border-color: var(--primary-color, #1557b0); color: #fff; }
.key, .kp, .mode, .chip, .mini, .btn, .sw { touch-action: manipulation; -webkit-user-select: none; user-select: none; -webkit-tap-highlight-color: transparent; }
.abar { border-radius: 16px; padding: 14px 16px; color: #fff; display: flex; flex-direction: column; gap: 4px; }
.abar.away { background: #c5221f; }
.abar.night { background: #e37400; }
.abar.alarm { background: #c5221f; }
.abar.blink { animation: rfidblink 1s steps(2, start) infinite; }
@keyframes rfidblink { to { background: #7a1411; } }
.abar-row { display: flex; align-items: center; justify-content: space-between; gap: 10px; }
.abar-row b { font-size: 17px; letter-spacing: .02em; text-transform: uppercase; }
.abar-num { font-size: 34px; font-weight: 700; font-variant-numeric: tabular-nums; line-height: 1; }
.abar-sub { font-size: 13px; opacity: .92; }
.abar-track { height: 6px; border-radius: 3px; background: rgba(255,255,255,.3); overflow: hidden; margin-top: 4px; }
.abar-track i { display: block; height: 100%; background: #fff; transition: width .25s linear; }
.wheel-box { position: relative; height: 220px; border-radius: 16px; background: var(--secondary-background-color, #f3f5f7); overflow: hidden; }
.wheel-mark { position: absolute; left: 12px; right: 12px; top: 88px; height: 44px; border-radius: 12px; background: rgba(21,87,176,.12); border: 2px solid #1557b0; pointer-events: none; }
.wheel { position: relative; height: 100%; overflow-y: auto; scroll-snap-type: y mandatory; padding: 88px 0; box-sizing: border-box; scrollbar-width: none; -webkit-overflow-scrolling: touch; }
.wheel::-webkit-scrollbar { display: none; }
.wheel-item { height: 44px; line-height: 44px; text-align: center; font-size: 20px; color: var(--secondary-text-color, #5b6470); scroll-snap-align: center; font-variant-numeric: tabular-nums; cursor: pointer; }
.wheel-item.on { color: var(--primary-text-color, #1b1f24); font-size: 26px; font-weight: 700; }
.btn.warn { background: #e37400; color: #fff; }
.linkbtn { background: none; border: 0; color: #1557b0; font: inherit; font-size: 14px; text-decoration: underline; cursor: pointer; padding: 10px; min-height: 44px; }
`;

Object.assign(RFIDAccessControlCard.prototype, {
  _alarmEntityId() {
    return this._attrs().alarm_entity || '';
  },

  _alarmState() {
    const id = this._alarmEntityId();
    return (id && this._hass && this._hass.states[id]) || null;
  },

  _alarmZones() {
    const st = this._alarmState();
    const zones = st && st.attributes.zones;
    return Array.isArray(zones) ? zones : [];
  },

  _zoneName(id) {
    const z = this._alarmZones().find((x) => x.id === id);
    return z ? z.name : id;
  },

  _alarmHomeHtml() {
    const st = this._alarmState();
    if (!st) return '';
    const a = st.attributes;
    const state = st.state;
    const kind = { disarmed: 'ok', armed_away: 'warn', armed_night: 'warn', arming: 'warn', pending: 'alarm', triggered: 'alarm' }[state] || 'warn';
    const icon = { disarmed: 'check', armed_away: 'home', armed_night: 'moon', arming: 'home', pending: 'alert', triggered: 'alert' }[state] || 'shield';
    const title = this._t(`alarm.${state}`) === `alarm.${state}` ? state : this._t(`alarm.${state}`);
    const sensors = Array.isArray(a.sensors) ? a.sensors : [];
    // Problemi della ronda più i sensori che in questo momento non rispondono.
    const problems = [...(Array.isArray(a.patrol_problems) ? a.patrol_problems : [])];
    sensors.forEach((s) => {
      if ((s.state == null || s.state === 'unavailable' || s.state === 'unknown') && !problems.some((p) => p.entity_id === s.entity_id)) {
        problems.push({ entity_id: s.entity_id, problem: 'missing', hours: null });
      }
    });
    let text = '';
    if (state === 'disarmed') {
      text = problems.length ? this._t('alarm.problems', { count: problems.length }) : this._t('alarm.all_ready', { count: sensors.length });
    } else {
      const zones = (a.active_zones || []).map((z) => this._zoneName(z)).join(', ');
      text = [a.changed_by ? this._t('alarm.by', { name: a.changed_by }) : '', zones ? this._t('alarm.zones_on', { zones }) : ''].filter(Boolean).join(' · ');
    }
    const armed = state !== 'disarmed';
    const modes = [
      { act: 'away', icon: 'home', label: this._t('alarm.mode_away'), on: state === 'armed_away' || (state === 'arming' && a.mode === 'away') },
      { act: 'night', icon: 'moon', label: this._t('alarm.mode_night'), on: state === 'armed_night' || (state === 'arming' && a.mode === 'night') },
      { act: 'off', icon: 'unlock', label: this._t('alarm.mode_off'), on: false },
    ].filter((m) => (armed ? m.act === 'off' || m.on : m.act !== 'off'));
    return `
      ${this._alarmBarHtml(st)}
      <div class="label">${rfidEsc(this._t('alarm.title'))}</div>
      <div class="state ${kind}">
        <div class="dot">${rfidIcon(icon, 24)}</div>
        <div class="grow"><strong>${rfidEsc(title)}</strong><span class="sub">${rfidEsc(text)}</span></div>
      </div>
      ${state === 'triggered' ? `<button class="btn danger" data-act="alarm-mode" data-v="silence">${rfidIcon('alert', 22)}<span class="btn-line">${rfidEsc(this._t('alarm.silence'))}<small>${rfidEsc(this._t('alarm.silence_sub'))}</small></span></button>` : ''}
      <div class="modes" style="grid-template-columns:repeat(${modes.length},minmax(0,1fr))">
        ${modes.map((m) => `<button class="mode ${m.on ? 'on' : ''}" data-act="alarm-mode" data-v="${m.act}">${rfidIcon(m.icon, 20)}${rfidEsc(m.label)}</button>`).join('')}
      </div>
      ${this._alarmZonesHtml(st)}
      ${this._alarmEventsHtml(st, 5)}
      <button class="btn sec" data-act="alarm-sensors">${rfidIcon('sensor', 22)}<span class="btn-line">${rfidEsc(this._t('alarm.sensors_btn'))}<small>${rfidEsc(this._t('alarm.sensors_sub'))}</small></span></button>
      <div style="height:6px"></div>`;
  },

  // Barra in alto: rossa per Fuori casa, arancione per Notte, con il conto alla rovescia.
  _alarmBarHtml(st) {
    const a = st.attributes;
    const state = st.state;
    if (state === 'disarmed') return '';
    const mode = state === 'armed_night' || a.mode === 'night' ? 'night' : 'away';
    const modeLabel = this._t(mode === 'night' ? 'alarm.mode_night' : 'alarm.mode_away');
    const left = (until) => Math.max(0, Math.ceil(Number(until || 0) - Date.now() / 1000));
    if (state === 'arming') {
      const secs = left(a.exit_until);
      const total = Number(a.exit_total) || Number(a.exit_delay) || 0;
      const pct = total ? Math.max(0, Math.min(100, (secs / total) * 100)) : 0;
      return `<div class="abar ${mode}"><div class="abar-row"><b>${rfidEsc(this._t('alarm.bar_arming', { mode: modeLabel }))}</b>
        <span class="abar-num" data-until="${rfidEsc(String(a.exit_until || ''))}">${secs}</span></div>
        <div class="abar-sub">${rfidEsc(this._t('alarm.bar_leave'))}</div>
        <div class="abar-track"><i style="width:${pct}%" data-until="${rfidEsc(String(a.exit_until || ''))}" data-total="${total}"></i></div></div>`;
    }
    if (state === 'pending') {
      return `<div class="abar alarm"><div class="abar-row"><b>${rfidEsc(this._t('alarm.bar_pending'))}</b>
        <span class="abar-num" data-until="${rfidEsc(String(a.entry_until || ''))}">${left(a.entry_until)}</span></div>
        <div class="abar-sub">${rfidEsc(this._t('alarm.bar_pending_sub'))}</div></div>`;
    }
    if (state === 'triggered') {
      return `<div class="abar alarm blink"><div class="abar-row"><b>${rfidEsc(this._t('alarm.triggered'))}</b></div>
        <div class="abar-sub">${rfidEsc(this._t('alarm.bar_triggered_sub'))}</div></div>`;
    }
    const zoneNames = (a.active_zones || []).map((z) => this._zoneName(z)).join(', ');
    const sub = [a.changed_by ? this._t('alarm.by', { name: a.changed_by }) : '', zoneNames ? this._t('alarm.zones_on', { zones: zoneNames }) : ''].filter(Boolean).join(' · ');
    return `<div class="abar ${mode}"><div class="abar-row"><b>${rfidEsc(this._t('alarm.bar_armed', { mode: modeLabel }))}</b></div>
      ${sub ? `<div class="abar-sub">${rfidEsc(sub)}</div>` : ''}</div>`;
  },

  // Registro: quando ha suonato, chi ha inserito o disinserito, a che ora.
  _alarmEventsHtml(st, limit) {
    const events = Array.isArray(st.attributes.events) ? st.attributes.events : [];
    const color = { alarm: '#c5221f', warn: '#e37400', info: '#1557b0' };
    const rows = (limit ? events.slice(0, limit) : events).map((e) => {
      const when = rfidFormatDate(this._lang(), new Date(Number(e.time) * 1000).toISOString(), false);
      return `<div class="zrow" style="align-items:flex-start">
        <span style="width:10px;height:10px;border-radius:50%;margin-top:6px;flex-shrink:0;background:${color[e.kind] || color.info}"></span>
        <div class="grow"><div style="font-weight:600;color:${e.kind === 'alarm' ? '#c5221f' : 'inherit'}">${rfidEsc(e.title)}</div>
          ${e.text ? `<div class="hint">${rfidEsc(e.text)}</div>` : ''}</div>
        <span class="hint" style="white-space:nowrap">${rfidEsc(when)}</span></div>`;
    }).join('');
    const more = limit && events.length > limit
      ? `<button class="btn small sec" style="width:100%" data-act="go" data-v="alarmlog">${rfidEsc(this._t('alarm.events_all', { count: events.length }))}</button>` : '';
    return `<div class="card-box"><div class="label" style="margin-bottom:2px">${rfidEsc(this._t('alarm.events'))}</div>
      ${rows || `<p class="sub">${rfidEsc(this._t('alarm.events_none'))}</p>`}${more}</div>`;
  },

  _alarmLogHtml() {
    const st = this._alarmState();
    return `${this._topHtml(this._t('alarm.events'), 'home')}<div class="stack">${st ? this._alarmEventsHtml(st, 0) : ''}</div>`;
  },

  // Tastierino virtuale: codice + tasto, come il tastierino Zigbee (azioni dell'utente e allarme).
  _vkHtml() {
    const n = this._pin.length;
    const dots = Array.from({ length: Math.max(4, Math.min(8, n)) }, (_, i) => `<span class="${i < n ? 'on' : ''}"></span>`).join('');
    const keys = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '', '0', 'del'].map((k) => {
      if (k === '') return '<span></span>';
      if (k === 'del') return `<button class="key fn" data-act="alarm-vkdel" ${this._busy ? 'disabled' : ''}>⌫</button>`;
      return `<button class="key" data-act="alarm-vkkey" data-v="${k}" ${this._busy ? 'disabled' : ''}>${k}</button>`;
    }).join('');
    const ready = n >= 4 && !this._busy;
    const fn = RFID_KEYPAD.map((k) => `<button class="kp" data-act="alarm-vkpress" data-v="${k.value}" ${ready ? '' : 'disabled'}>${rfidIcon(k.icon, 24)}<span>${rfidEsc(this._t(k.labelKey))}</span></button>`).join('');
    return `
      ${this._topHtml(this._t('vk.title'), 'home')}
      <div class="center">
        <div class="sub">${rfidEsc(this._t('vk.hint'))}</div>
        <div class="dots">${dots}</div>
        ${this._msg ? this._msgHtml() : ''}
        <div class="keys">${keys}</div>
        <div class="kp-row" style="width:100%">${fn}</div>
      </div>`;
  },

  _vkKey(e) {
    if (/^\d$/.test(e.key)) {
      e.preventDefault();
      if (this._pin.length < 8) this._pin += e.key;
      this._msg = null;
      this._render();
    } else if (e.key === 'Backspace') {
      e.preventDefault();
      this._pin = this._pin.slice(0, -1);
      this._render();
    } else if (e.key === 'Enter') {
      e.preventDefault();
      this._vkPress('any');
    }
  },

  async _vkPress(key) {
    const code = this._pin;
    if (code.length < 4 || this._busy) return;
    this._busy = true;
    this._pin = '';
    this._render();
    try {
      const r = await this._resp('keypad_press', { code, keypad_action: key });
      if (r.granted) {
        const parts = [this._t('vk.ok', { name: r.user_name || '', count: r.actions || 0 })];
        if (r.alarm && !['not_allowed', 'error'].includes(r.alarm)) parts.push(this._t('vk.alarm', { state: this._t(`alarm.${r.alarm}`) }));
        if (r.alarm === 'not_allowed') parts.push(this._t('vk.alarm_no'));
        this._setMsg(parts.join(' · '), 'ok');
      } else {
        const key2 = { locked_out: 'vk.locked', tamper_lock: 'vk.tamper' }[r.reason] || 'vk.wrong';
        this._setMsg(this._t(key2, { seconds: r.seconds_left || 60 }), 'err');
      }
    } catch (err) {
      this._setMsg((err && err.message) || this._t('pin.op_failed'), 'err');
    } finally {
      this._busy = false;
      this._render();
    }
  },

  // Una riga per zona: si inserisce (senza PIN) o si disinserisce (con il PIN) solo quella zona.
  _alarmZonesHtml(st) {
    const zones = this._alarmZones();
    if (zones.length < 2) return '';
    const active = st.state === 'disarmed' ? [] : (st.attributes.active_zones || []);
    const rows = zones.map((z) => {
      const on = active.includes(z.id);
      const label = on ? (st.state === 'arming' ? this._t('alarm.zone_leaving') : this._t('alarm.zone_on')) : this._t('alarm.zone_off');
      return `
        <div class="zrow">
          <div class="grow"><div style="font-weight:600">${rfidEsc(z.name)}</div>
            <div class="hint" style="color:${on ? '#c5221f' : '#1a7a35'}">${rfidEsc(label)}</div></div>
          <button class="mini ${on ? '' : 'on'}" style="min-width:104px;min-height:40px" data-act="alarm-zone" data-v="${rfidEsc(z.id)}" data-on="${on ? '1' : ''}">
            ${rfidEsc(this._t(on ? 'alarm.zone_disarm' : 'alarm.zone_arm'))}</button>
        </div>`;
    }).join('');
    return `<div class="card-box"><div class="label" style="margin-bottom:2px">${rfidEsc(this._t('alarm.zones_title'))}</div>${rows}</div>`;
  },

  // Conto alla rovescia: aggiorna numeri e barra ogni secondo senza ridisegnare la card.
  _alarmTick() {
    const st = this._alarmState();
    const running = this._view === 'home' && st && (st.state === 'arming' || st.state === 'pending');
    if (!running) {
      if (this._alarmTimer) clearInterval(this._alarmTimer);
      this._alarmTimer = null;
      return;
    }
    if (this._alarmTimer) return;
    this._alarmTimer = setInterval(() => {
      const now = Date.now() / 1000;
      this.shadowRoot.querySelectorAll('[data-until]').forEach((el) => {
        const secs = Math.max(0, Math.ceil(Number(el.dataset.until || 0) - now));
        if (el.dataset.total) el.style.width = `${Math.max(0, Math.min(100, (secs / Number(el.dataset.total || 1)) * 100))}%`;
        else el.textContent = String(secs);
      });
      const s = this._alarmState();
      if (!s || this._view !== 'home' || (s.state !== 'arming' && s.state !== 'pending')) this._alarmTick();
    }, 250);
  },

  // Tastierino virtuale ---------------------------------------------------
  _alarmPinHtml() {
    const target = this._alarmTarget || 'away';
    const title = target === 'silence' ? this._t('alarm.silence')
      : target.startsWith('zone:') ? this._t('alarm.pin_title_zone', { zone: this._zoneName(target.slice(5)) })
      : target === 'off' ? this._t('alarm.pin_title_disarm')
      : this._t('alarm.pin_title_arm', { mode: this._t(target === 'night' ? 'alarm.mode_night' : 'alarm.mode_away') });
    const n = this._pin.length;
    const dots = Math.max(4, Math.min(8, n));
    const dotHtml = Array.from({ length: dots }, (_, i) => `<span class="${i < n ? 'on' : ''}"></span>`).join('');
    const keys = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '', '0', 'del'].map((k) => {
      if (k === '') return '<span></span>';
      if (k === 'del') return `<button class="key fn" data-act="alarm-del" aria-label="${rfidEsc(this._t('pin.delete_aria'))}" ${this._busy ? 'disabled' : ''}>⌫</button>`;
      return `<button class="key" data-act="alarm-key" data-v="${k}" aria-label="${k}" ${this._busy ? 'disabled' : ''}>${k}</button>`;
    }).join('');
    return `
      ${this._topHtml(title, 'home')}
      <div class="center">
        <div class="sub">${rfidEsc(this._t('alarm.pin_sub'))}</div>
        <div class="dots" aria-label="${rfidEsc(this._t('pin.digits_aria', { count: n }))}">${dotHtml}</div>
        ${this._pinError ? `<div class="msg err" role="alert">${rfidEsc(this._pinError)}</div>` : ''}
        <div class="keys">${keys}</div>
        <button class="btn" data-act="alarm-submit" ${n >= 4 && !this._busy ? '' : 'disabled'} style="max-width:300px;width:100%">${rfidEsc(title)}</button>
      </div>`;
  },

  _alarmKey(e) {
    if (/^\d$/.test(e.key)) {
      e.preventDefault();
      if (this._pin.length < 8) this._pin += e.key;
      this._pinError = '';
      this._render();
    } else if (e.key === 'Backspace') {
      e.preventDefault();
      this._pin = this._pin.slice(0, -1);
      this._render();
    } else if (e.key === 'Enter') {
      e.preventDefault();
      this._alarmSubmit();
    }
  },

  async _alarmSubmit() {
    const code = this._pin;
    if (code.length < 4 || this._busy) return;
    this._busy = true;
    const target = this._alarmTarget || 'away';
    const service = target === 'off' ? 'alarm_disarm' : target === 'night' ? 'alarm_arm_night' : 'alarm_arm_away';
    try {
      if (target === 'silence') {
        await this._call('alarm_stop_siren', { code });
      } else if (target.startsWith('zone:')) {
        await this._call('alarm_zones', { action: 'disarm', zones: [target.slice(5)], code });
      } else {
        await this._hass.callService('alarm_control_panel', service, { entity_id: this._alarmEntityId(), code });
      }
      this._pin = '';
      this._busy = false;
      const st = this._alarmState();
      const open = (st && st.attributes.open_sensors) || [];
      let text = target === 'silence' ? this._t('alarm.silence_done')
        : this._t(target === 'off' || target.startsWith('zone:') ? 'alarm.done_disarm' : 'alarm.done_arm');
      if (target !== 'off' && target !== 'silence' && !target.startsWith('zone:') && open.length) {
        const names = open.map((id) => ((st.attributes.sensors || []).find((x) => x.entity_id === id) || { name: id }).name);
        text += ' ' + this._t('alarm.open_warning', { names: names.join(', ') });
      }
      this._setMsg(text, 'ok');
      this._view = 'home';
      this._render();
    } catch (err) {
      this._busy = false;
      this._pin = '';
      this._pinError = (err && err.message) || this._t('pin.op_failed');
      this._render();
    }
  },

  // Sensori e zone (dopo il PIN admin) -------------------------------------
  _alarmSensorsHtml() {
    const st = this._alarmState();
    if (!st) return `${this._topHtml(this._t('alarm.sensors_btn'), 'home')}`;
    const a = st.attributes;
    const sensors = Array.isArray(a.sensors) ? a.sensors : [];
    const problems = {};
    (a.patrol_problems || []).forEach((p) => { problems[p.entity_id] = p; });
    sensors.forEach((s) => {
      if ((s.state == null || s.state === 'unavailable' || s.state === 'unknown') && !problems[s.entity_id]) {
        problems[s.entity_id] = { entity_id: s.entity_id, problem: 'missing', hours: null };
      }
    });
    const found = this._alarmFound;
    const zones = this._alarmZones();
    const pick = this._alarmZonePick || (zones[1] || zones[0] || { id: '' }).id;
    const testing = !!a.test_until;
    const seen = Array.isArray(a.test_seen) ? a.test_seen : [];
    const foundHtml = found === undefined || found === null ? '' : (found.length ? `
      <div class="state warn">
        <div class="dot">${rfidIcon('plus', 24)}</div>
        <div class="grow"><strong>${rfidEsc(this._t('alarm.new_found'))}</strong>
          <span class="sub">${found.map((f) => rfidEsc(f.name)).join(', ')}</span></div>
      </div>
      <div class="chips">${zones.map((z) => `<button class="chip ${z.id === pick ? 'on' : ''}" data-act="alarm-zonepick" data-v="${rfidEsc(z.id)}">${rfidEsc(z.name)}</button>`).join('')}</div>
      ${found.map((f) => `<button class="btn small" data-act="alarm-add" data-id="${rfidEsc(f.entity_id)}" style="width:100%">${rfidIcon('plus', 18)}${rfidEsc(f.name)} → ${rfidEsc(this._zoneName(pick))}</button>`).join('')}`
      : `<p class="sub">${rfidEsc(this._t('alarm.none_found'))}</p>`);
    const groups = zones.map((z) => {
      const items = sensors.filter((s) => s.zone === z.id);
      const rows = items.map((s) => {
        const p = problems[s.entity_id];
        const seenTxt = p ? (p.problem === 'missing' ? this._t('alarm.missing') : p.problem === 'battery' ? this._t('alarm.battery', { level: p.battery }) : this._t('alarm.silent', { hours: p.hours }))
          : (s.last_seen ? this._t('alarm.seen_ago', { time: rfidAgo(s.last_seen) }) : '');
        const night = (s.modes || []).includes('night');
        const id = rfidEsc(s.entity_id);
        return `
          <div class="zrow">
            <div class="grow" style="min-width:0">
              <div class="row" style="gap:8px"><div class="grow" style="font-weight:600">${rfidEsc(s.name || s.entity_id)}</div>
                <select class="field" style="width:auto;min-height:34px;font-size:13px;padding:0 8px" data-field="al-sz" data-id="${id}" aria-label="${rfidEsc(this._t('alarm.move_to'))}">
                  ${zones.map((zz) => `<option value="${rfidEsc(zz.id)}" ${zz.id === s.zone ? 'selected' : ''}>${rfidEsc(zz.name)}</option>`).join('')}
                </select></div>
              <div class="chips" style="margin-top:6px">
                <span class="tag ${s.kind === 'motion' ? 'rfid' : s.kind === 'always' ? 'web' : 'pin'}">${rfidEsc(this._t(s.kind === 'motion' ? 'alarm.rule_motion' : s.kind === 'always' ? 'alarm.rule_always' : 'alarm.rule_contact'))}</span>
                ${testing ? `<span class="tag ${seen.includes(s.entity_id) ? 'web' : 'off'}">${rfidEsc(this._t(seen.includes(s.entity_id) ? 'alarm.test_ok' : 'alarm.test_wait'))}</span>` : ''}
                ${s.bypassed ? `<span class="tag off">${rfidEsc(this._t('alarm.bypassed'))}</span>` : ''}
                ${s.kind !== 'motion' ? `<button class="mini ${s.kind === 'always' ? 'on' : ''}" data-act="alarm-rule" data-id="${id}" data-v="always">${rfidEsc(this._t('alarm.rule_24h'))}</button>` : ''}
                ${s.kind === 'motion' ? `<button class="mini ${s.confirm ? 'on' : ''}" data-act="alarm-rule" data-id="${id}" data-v="confirm">${rfidEsc(this._t('alarm.rule_confirm'))}</button>` : ''}
                ${s.kind !== 'always' ? `<button class="mini ${s.entry_delay ? 'on' : ''}" data-act="alarm-rule" data-id="${id}" data-v="entry_delay">${rfidEsc(this._t('alarm.rule_delay'))}</button>` : ''}
                ${s.kind === 'contact' ? `<button class="mini ${s.trigger_on_close ? 'on' : ''}" data-act="alarm-rule" data-id="${id}" data-v="trigger_on_close">${rfidEsc(this._t('alarm.rule_close'))}</button>` : ''}
                <button class="mini ${night ? 'on' : ''}" data-act="alarm-rule" data-id="${id}" data-v="night">${rfidEsc(this._t('alarm.rule_night'))}</button>
                <button class="mini" data-act="alarm-remove" data-id="${id}">${rfidEsc(this._t('alarm.remove'))}</button>
              </div>
            </div>
            <span class="hint" style="color:${p ? '#c5221f' : 'inherit'};white-space:nowrap">${rfidEsc(seenTxt)}</span>
          </div>`;
      }).join('');
      const bad = items.filter((x) => problems[x.entity_id]).length;
      const open = !!(this._zoneOpen || {})[z.id];
      const zcams = (Array.isArray(a.cameras) ? a.cameras : []).filter((c) => c.zone === z.id).length;
      const nightZones = Array.isArray(a.night_zones) ? a.night_zones : zones.map((x) => x.id);
      return `<div class="card-box">
        <button class="zhead" data-act="zone-open" data-v="${rfidEsc(z.id)}" aria-expanded="${open}">
          <span class="grow"><strong>${rfidEsc(z.name)}</strong>
            <span class="sub" style="display:block">${rfidEsc(this._t('alarm.zone_sensors', { count: items.length }))}${zcams ? ` · ${rfidEsc(this._t('alarm.cameras', { count: zcams }))}` : ''}</span></span>
          ${bad ? `<span class="tag" style="background:#fde7e7;color:#c5221f">${rfidEsc(this._t('alarm.zone_problems', { count: bad }))}</span>` : ''}
          <span class="chev">${open ? '▾' : '▸'}</span>
        </button>
        ${this._zoneActionsHtml(z, items.length + zcams, nightZones)}
        ${open ? (rows || `<p class="sub">${rfidEsc(this._t('alarm.no_sensors'))}</p>`) : ''}</div>`;
    }).join('');
    const bad = Object.keys(problems).length;
    const cams = Array.isArray(a.cameras) ? a.cameras : [];
    const phones = (a.phones || []).filter((x) => x.in_alarm).length;
    // Schede: senza scelta si apre "Stato" se c'è qualcosa da controllare o di nuovo, altrimenti "Zone e sensori"
    const tab = this._sensTab || (bad || (found && found.length) ? 'overview' : 'zones');
    const tabs = [['overview', '📋', bad], ['zones', '🧭', 0], ['cameras', '📷', 0], ['phones', '📱', 0], ['tests', '🧪', testing ? 1 : 0]];
    const tabBar = `<div class="chips stabs">${tabs.map(([k, icon, n]) => `<button class="chip ${tab === k ? 'on' : ''}" data-act="sens-tab" data-v="${k}">${icon} ${rfidEsc(this._t(`alarm.tab_${k}`))}${n ? ` <span class="badge">${n}</span>` : ''}</button>`).join('')}</div>`;
    const search = `<button class="btn ${found && found.length ? 'sec' : ''}" data-act="alarm-search" ${this._busy ? 'disabled' : ''}>${rfidIcon('sensor', 20)}${rfidEsc(this._t('alarm.search'))}</button>`;
    const problemRows = Object.values(problems).map((p) => {
      const s = sensors.find((x) => x.entity_id === p.entity_id) || { name: p.entity_id, zone: '' };
      const why = p.problem === 'missing' ? this._t('alarm.missing') : p.problem === 'battery' ? this._t('alarm.battery', { level: p.battery }) : this._t('alarm.silent', { hours: p.hours });
      return `<div class="zrow"><div class="grow"><strong>${rfidEsc(s.name || s.entity_id)}</strong><span class="sub" style="display:block">${rfidEsc(this._zoneName(s.zone))}</span></div>
        <span class="hint" style="color:#c5221f">${rfidEsc(why)}</span></div>`;
    }).join('');
    let body = '';
    if (tab === 'overview') {
      body = `
        <div class="state ${bad ? 'warn' : 'ok'}">
          <div class="dot">${rfidIcon(bad ? 'alert' : 'check', 24)}</div>
          <div class="grow"><strong>${rfidEsc(bad ? this._t('alarm.ov_check', { count: bad }) : this._t('alarm.ov_all_ok'))}</strong>
            <span class="sub">${rfidEsc(this._t('alarm.ov_count', { sensors: sensors.length, zones: zones.length, cameras: cams.length }))}</span></div>
        </div>
        ${bad ? `<div class="card-box">${problemRows}</div>` : ''}
        <div class="state ${phones ? 'ok' : 'warn'}">
          <div class="dot">${rfidIcon(phones ? 'check' : 'alert', 24)}</div>
          <div class="grow"><strong>${rfidEsc(phones ? this._t('alarm.ov_phones', { count: phones }) : this._t('alarm.ov_no_phones'))}</strong></div>
        </div>
        ${foundHtml}
        ${search}
        <button class="btn sec" data-act="alarm-opts">${rfidIcon('tool', 20)}<span class="btn-line">${rfidEsc(this._t('alarm.opts_title'))}<small>${rfidEsc(this._t('alarm.opts_sub'))}</small></span></button>`;
    } else if (tab === 'zones') {
      body = `${this._zoneIntroHtml()}${foundHtml}${groups}${this._zoneNewHtml()}`;
    } else if (tab === 'cameras') {
      body = `${this._camerasHtml(a)}${search}`;
    } else if (tab === 'phones') {
      body = this._phonesHtml(a);
    } else {
      body = `
        <div class="card-box">
          <div class="row"><span class="label grow">${rfidEsc(this._t('alarm.test_title'))}</span>
            <button class="btn small ${testing ? '' : 'sec'}" data-act="alarm-test" data-v="${testing ? 'stop' : 'start'}" ${this._busy || (!testing && st.state !== 'disarmed') ? 'disabled' : ''}>${rfidEsc(this._t(testing ? 'alarm.test_stop' : 'alarm.test_start'))}</button></div>
          <span class="sub">${rfidEsc(testing ? this._t('alarm.test_running', { done: seen.length, total: sensors.length }) : this._t('alarm.test_text'))}</span>
        </div>
        <div class="card-box">
          <div class="row"><span class="label grow">${rfidEsc(this._t('alarm.patrol_title'))}</span>
            <button class="btn small sec" data-act="alarm-patrol" ${this._busy ? 'disabled' : ''}>${rfidEsc(this._t('alarm.patrol'))}</button></div>
          <span class="sub">${rfidEsc(bad ? this._t('alarm.problems', { count: bad }) : this._t('alarm.patrol_text'))}</span>
        </div>
        ${testing ? groups : ''}`;
    }
    return `
      ${this._topHtml(this._t('alarm.sensors_btn'), 'home')}
      ${tabBar}
      <div class="stack">
        ${this._msgHtml()}
        ${body}
        <p class="hint" style="text-align:center">${rfidEsc(this._t('alarm.disclaimer'))}</p>
      </div>`;
  },

  // Telecamere dell'allarme e telecamere trovate (con rilevamento persona).
  _camerasHtml(a) {
    const zones = this._alarmZones();
    const cams = Array.isArray(a.cameras) ? a.cameras : [];
    const found = Array.isArray(this._camFound) ? this._camFound : [];
    const pick = this._camZonePick || (zones.find((z) => z.id === 'esterno') || zones[0] || { id: '' }).id;
    const rows = cams.map((c) => {
      const id = rfidEsc(c.person_entity);
      const offline = c.camera_state === 'unavailable' || c.state === 'unavailable' || c.state == null;
      const night = (c.modes || []).includes('night');
      return `<div class="zrow" style="align-items:flex-start">
        <div class="grow">
          <div class="row" style="gap:8px"><div class="grow" style="font-weight:600">${rfidEsc(c.name || c.person_entity)}</div>
            <select class="field" style="width:auto;min-height:34px;font-size:13px;padding:0 8px" data-field="al-cz" data-id="${id}" aria-label="${rfidEsc(this._t('alarm.move_to'))}">
              ${zones.map((z) => `<option value="${rfidEsc(z.id)}" ${z.id === c.zone ? 'selected' : ''}>${rfidEsc(z.name)}</option>`).join('')}
            </select></div>
          <div class="hint" style="color:${offline ? '#c5221f' : '#1a7a35'}">${rfidEsc(this._t(offline ? 'alarm.cam_offline' : 'alarm.cam_online'))}</div>
          <div class="row" style="gap:6px;margin-top:6px">
            <input class="field grow" style="min-height:36px;font-size:14px" data-field="al-chint" data-id="${id}" maxlength="200"
              value="${rfidEsc((this._camHint || {})[c.person_entity] ?? (c.hint || ''))}" placeholder="${rfidEsc(this._t('alarm.cam_hint_ph'))}" aria-label="${rfidEsc(this._t('alarm.cam_hint'))}">
            <button class="mini" data-act="alarm-chint" data-id="${id}">${rfidEsc(this._t('alarm.cam_hint_save'))}</button>
          </div>
          <span class="hint">${rfidEsc(this._t('alarm.cam_hint'))}</span>
          <div class="chips" style="margin-top:6px">
            <button class="mini ${night ? 'on' : ''}" data-act="alarm-cnight" data-id="${id}">${rfidEsc(this._t('alarm.rule_night'))}</button>
            <button class="mini" data-act="alarm-cdel" data-id="${id}">${rfidEsc(this._t('alarm.remove'))}</button>
          </div>
        </div></div>`;
    }).join('');
    const foundHtml = found.length ? `
      <div class="label" style="margin-top:8px">${rfidEsc(this._t('alarm.cam_found'))}</div>
      <div class="chips">${zones.map((z) => `<button class="chip ${z.id === pick ? 'on' : ''}" data-act="alarm-czonepick" data-v="${rfidEsc(z.id)}">${rfidEsc(z.name)}</button>`).join('')}</div>
      ${found.map((f) => `<button class="btn small" data-act="alarm-cadd" data-id="${rfidEsc(f.person_entity)}" style="width:100%">${rfidIcon('plus', 18)}${rfidEsc(f.name)} → ${rfidEsc(this._zoneName(pick))}</button>`).join('')}` : '';
    const states = (this._hass && this._hass.states) || {};
    const ais = Object.keys(states).filter((e) => e.startsWith('ai_task.'));
    const cur = a.ai_task_entity || '';
    const o = a.options || {};
    const frames = o.ai_frames || 3;
    const aiName = (e) => (states[e] && states[e].attributes.friendly_name) || e;
    const aiBox = `<div class="card-box">
      <div class="label">🤖 ${rfidEsc(this._t('alarm.ai_title'))}</div>
      <span class="hint">${rfidEsc(this._t('alarm.ai_text'))}</span>
      ${ais.length ? `<div class="chips" style="margin-top:6px">
        <button class="chip ${cur ? '' : 'on'}" data-act="alarm-aient" data-v="">${rfidEsc(this._t('alarm.ai_off'))}</button>
        ${ais.map((e) => `<button class="chip ${e === cur ? 'on' : ''}" data-act="alarm-aient" data-v="${rfidEsc(e)}">${rfidEsc(aiName(e))}</button>`).join('')}
      </div>` : `<p class="sub">${rfidEsc(this._t('alarm.ai_missing'))}</p>`}
      ${cur ? `
        <div class="label" style="margin-top:8px">${rfidEsc(this._t('alarm.ai_frames'))}</div>
        <div class="chips">${[1, 2, 3].map((n) => `<button class="chip ${n === frames ? 'on' : ''}" data-act="alarm-aiframes" data-v="${n}">${n}</button>`).join('')}</div>
        <div class="row" style="margin-top:8px">
          <label class="grow"><span class="label">📦 ${rfidEsc(this._t('alarm.ai_courier'))}</span>
            <span class="sub" style="display:block">${rfidEsc(this._t('alarm.ai_courier_sub'))}</span></label>
          <button class="mini ${o.courier_quiet !== false ? 'on' : ''}" data-act="alarm-aicourier">${o.courier_quiet !== false ? '✓' : '—'}</button>
        </div>` : ''}
    </div>`;
    return `<div class="card-box">
      <div class="label">${rfidEsc(this._t('alarm.cameras', { count: cams.length }))}</div>
      ${rows || `<p class="sub">${rfidEsc(this._t('alarm.cam_none'))}</p>`}
      ${foundHtml}
    </div>${cams.length ? aiBox : ''}`;
  },

  async _alarmDiscover() {
    const [sensors, cameras] = await Promise.all([this._resp('alarm_discover_sensors'), this._resp('alarm_discover_cameras')]);
    this._alarmFound = sensors.sensors || [];
    this._camFound = cameras.cameras || [];
  },

  _cameraData(id) {
    const st = this._alarmState();
    return ((st && st.attributes.cameras) || []).find((c) => c.person_entity === id);
  },

  // Le zone le crea l'utente: nome, se la Notte le inserisce, elimina se vuote.
  // Pulsanti di una zona (Notte, Rinomina, Togli) o il campo per rinominarla.
  _zoneActionsHtml(z, count, night) {
    const id = rfidEsc(z.id);
    if (this._zoneEdit === z.id) {
      return `<div class="zrow"><input class="field grow" data-field="al-zname" value="${rfidEsc(this._zoneDraft ?? z.name)}" maxlength="40">
        <button class="mini on" data-act="alarm-zsave" data-id="${id}">${rfidEsc(this._t('alarm.zone_save'))}</button>
        <button class="mini" data-act="alarm-zcancel">${rfidEsc(this._t('actions.cancel'))}</button></div>`;
    }
    return `<div class="chips" style="margin:4px 0 2px">
        <button class="mini ${night.includes(z.id) ? 'on' : ''}" data-act="alarm-znight" data-id="${id}">${rfidEsc(this._t('alarm.zone_night'))}</button>
        <button class="mini" data-act="alarm-zedit" data-id="${id}">${rfidEsc(this._t('alarm.zone_rename'))}</button>
        ${count ? '' : `<button class="mini" style="color:#c5221f" data-act="alarm-zdel" data-id="${id}">${rfidEsc(this._t('alarm.remove'))}</button>`}
      </div>`;
  },

  _zoneIntroHtml() {
    return `<div><div class="label">${rfidEsc(this._t('alarm.zones_manage'))}</div>
      <span class="hint">${rfidEsc(this._t('alarm.zones_manage_hint'))}</span></div>`;
  },

  _zoneNewHtml() {
    return `<div class="card-box"><div class="row" style="gap:8px">
        <input class="field grow" data-field="al-znew" value="${rfidEsc(this._zoneNew || '')}" placeholder="${rfidEsc(this._t('alarm.zone_new_ph'))}" maxlength="40">
        <button class="btn small" data-act="alarm-zadd">${rfidIcon('plus', 18)}${rfidEsc(this._t('alarm.zone_add'))}</button>
      </div></div>`;
  },

  // Permessi di un utente e link della web app ----------------------------
  _alarmUserTags(u) {
    if (!this._alarmState()) return [];
    const tags = [];
    if (u.alarm_arm || u.alarm_disarm) {
      const zones = (u.alarm_zones || []).map((z) => this._zoneName(z));
      const label = zones.length ? this._t('tag.alarm_zones', { zones: zones.join(', ') }) : this._t('tag.alarm');
      tags.push(`<button class="tag alarm" data-act="alarm-user" data-id="${rfidEsc(u.user_id)}">${rfidEsc(label)}</button>`);
    } else {
      tags.push(`<button class="tag off" style="border:0;cursor:pointer;font-family:inherit" data-act="alarm-user" data-id="${rfidEsc(u.user_id)}">+ ${rfidEsc(this._t('tag.alarm'))}</button>`);
    }
    if (u.has_web_link) tags.push(`<span class="tag web">${rfidEsc(this._t('tag.web'))}</span>`);
    return tags;
  },

  // ---------------------------------------------------------------- inserimento: subito o con ritardo
  _alarmAskArm(mode, zones) {
    const st = this._alarmState();
    const def = Number(st && st.attributes.exit_delay) || 60;
    this._armAsk = { mode, zones, problems: null, block: false, bypass: [] };
    if (!this._armDelay) this._armDelay = Math.max(15, Math.min(300, Math.round(def / 15) * 15));
    this._go('alarmarm');
    // Porte aperte e sensori che non rispondono: si possono escludere solo per questo inserimento
    const ask = this._armAsk;
    const data = { mode };
    if (zones) data.zones = zones;
    return Promise.resolve(this._resp('alarm_arm_preview', data)).then((r) => {
      if (this._armAsk !== ask) return;
      ask.problems = (r && r.problems) || [];
      ask.block = !!(r && r.block);
      ask.bypass = ask.problems.map((p) => p.entity_id);
      if (this._view === 'alarmarm') this._render();
    }).catch(() => { ask.problems = []; });
  },

  _armProblemsHtml(ask) {
    if (!ask.problems || !ask.problems.length) return '';
    const left = ask.problems.filter((p) => !ask.bypass.includes(p.entity_id));
    return `<div class="card-box">
      <div class="label">${rfidEsc(this._t('alarm.arm_problems'))}</div>
      ${ask.problems.map((p) => `<div class="zrow"><div class="grow"><b>${rfidEsc(p.name)}</b>
          <span class="hint" style="display:block;color:#c5221f">${rfidEsc(this._t(p.problem === 'open' ? 'alarm.p_open' : 'alarm.p_missing'))}</span></div>
          <button class="mini ${ask.bypass.includes(p.entity_id) ? 'on' : ''}" data-act="alarm-bypass" data-id="${rfidEsc(p.entity_id)}">${rfidEsc(this._t(ask.bypass.includes(p.entity_id) ? 'alarm.bypassed_ok' : 'alarm.bypass'))}</button></div>`).join('')}
      <span class="hint">${rfidEsc(this._t(ask.block && left.length ? 'alarm.bypass_block' : 'alarm.bypass_hint'))}</span>
    </div>`;
  },

  _delayLabel(sec) {
    const m = Math.floor(sec / 60);
    const s = sec % 60;
    return `${m}:${String(s).padStart(2, '0')}`;
  },

  _alarmArmHtml() {
    const ask = this._armAsk;
    if (!ask) return this._homeHtml();
    const night = ask.mode === 'night';
    const what = ask.zones
      ? ask.zones.map((z) => this._zoneName(z)).join(', ')
      : this._t(night ? 'alarm.mode_night' : 'alarm.mode_away');
    const values = [];
    for (let v = 15; v <= 300; v += 15) values.push(v);
    const stop = this._busy || (ask.block && (ask.problems || []).some((p) => !ask.bypass.includes(p.entity_id)));
    return `
      ${this._topHtml(this._t('alarm.arm_title', { what }), 'home')}
      <div class="stack">
        ${this._msgHtml()}
        ${this._armProblemsHtml(ask)}
        <button class="btn ${night ? 'warn' : 'danger'}" data-act="alarm-armnow" ${stop ? 'disabled' : ''}>${rfidIcon('home', 22)}<span class="btn-line">${rfidEsc(this._t('alarm.arm_now'))}<small>${rfidEsc(this._t('alarm.arm_now_sub'))}</small></span></button>
        <div class="label" style="text-align:center">${rfidEsc(this._t('alarm.arm_later'))}</div>
        <div class="wheel-box">
          <div class="wheel-mark"></div>
          <div class="wheel" data-wheel>${values.map((v) => `<div class="wheel-item" data-sec="${v}">${this._delayLabel(v)}</div>`).join('')}</div>
        </div>
        <span class="hint" style="text-align:center">${rfidEsc(this._t('alarm.arm_wheel_hint'))}</span>
        <button class="btn sec" data-act="alarm-armlater" data-later ${stop ? 'disabled' : ''}>${rfidEsc(this._t('alarm.arm_in', { time: this._delayLabel(this._armDelay) }))}</button>
        <span class="hint" style="text-align:center">${rfidEsc(this._t('alarm.arm_notify_hint'))}</span>
        <button class="btn small sec" data-act="alarm-armcancel">${rfidEsc(this._t('actions.cancel'))}</button>
      </div>`;
  },

  // La rotella: si posiziona sul ritardo scelto e aggiorna il pulsante mentre gira (senza ridisegnare).
  _wheelInit() {
    const wheel = this.shadowRoot.querySelector('[data-wheel]');
    if (!wheel) return;
    const items = [...wheel.querySelectorAll('.wheel-item')];
    const h = items.length ? items[0].offsetHeight || 44 : 44;
    const idx = Math.max(0, items.findIndex((i) => Number(i.dataset.sec) === this._armDelay));
    wheel.scrollTop = idx * h;
    const mark = () => {
      const i = Math.max(0, Math.min(items.length - 1, Math.round(wheel.scrollTop / h)));
      items.forEach((el, n) => el.classList.toggle('on', n === i));
      this._armDelay = Number(items[i].dataset.sec);
      const btn = this.shadowRoot.querySelector('[data-later]');
      if (btn) btn.textContent = this._t('alarm.arm_in', { time: this._delayLabel(this._armDelay) });
    };
    mark();
    wheel.addEventListener('scroll', mark, { passive: true });
    items.forEach((el, n) => el.addEventListener('click', () => wheel.scrollTo({ top: n * h, behavior: 'smooth' })));
  },

  _alarmArmGo(seconds) {
    const ask = this._armAsk;
    if (!ask) return undefined;
    const data = { action: 'arm', mode: ask.mode, delay: Math.max(0, Math.min(300, Number(seconds) || 0)) };
    if (ask.zones) data.zones = ask.zones;
    if (ask.bypass && ask.bypass.length) data.bypass = ask.bypass;
    return this._alarmRun(async () => {
      await this._call('alarm_zones', data);
      this._armAsk = null;
      this._view = 'home';
    });
  },

  // Telefoni e orologi con l'app Home Assistant: si trovano da soli, un tocco per le notifiche.
  _phonesHtml(a) {
    const phones = Array.isArray(a.phones) ? a.phones : [];
    if (!phones.length) return '';
    const rows = phones.map((p) => {
      const kind = p.follows_phone ? 'alarm.ph_follows' : p.watch ? 'alarm.ph_watch' : 'alarm.ph_phone';
      const svc = rfidEsc(p.service || '');
      return `<div class="zrow"><div class="grow"><b>${rfidEsc(p.name)}</b>
          <span class="hint" style="display:block">${rfidEsc(this._t(kind))}${p.owner ? ' · ' + rfidEsc(p.owner) : ''}</span></div>
        ${p.service ? `<button class="mini" data-act="alarm-phonetest" data-id="${svc}">${rfidEsc(this._t('alarm.ph_test'))}</button>
          <button class="mini ${p.in_alarm ? 'on' : ''}" data-act="alarm-phone" data-id="${svc}" data-v="${p.in_alarm ? 'off' : 'on'}">${rfidEsc(this._t(p.in_alarm ? 'alarm.ph_on' : 'alarm.ph_off'))}</button>` : ''}
      </div>`;
    }).join('');
    return `<div class="card-box">
        <div class="row"><span class="label grow">${rfidEsc(this._t('alarm.ph_title'))}</span>
          <button class="mini" data-act="alarm-phone" data-v="refresh">${rfidEsc(this._t('alarm.ph_refresh'))}</button></div>
        ${rows}
        <span class="hint">${rfidEsc(this._t('alarm.ph_hint'))}</span>
      </div>`;
  },

  _optsDraftGet() {
    if (!this._optsDraft) {
      const st = this._alarmState();
      const o = (st && st.attributes.options) || {};
      this._optsDraft = {
        duress: !!o.duress, arm_check: o.arm_check || 'warn', battery_low: o.battery_low ?? 20,
        persons: [...(o.persons || [])], remind_away: !!o.remind_away, auto_arm_time: o.auto_arm_time || '',
        auto_arm_mode: o.auto_arm_mode || 'night', auto_arm_days: [...(o.auto_arm_days || [])],
        confirm_window: o.confirm_window || 120, entry_beep: !!o.entry_beep, chime: !!o.chime,
        beep_sirens: [...(o.beep_sirens || [])],
        covers: [...(o.covers || [])], lights: [...(o.lights || [])],
        lights_off_on_disarm: o.lights_off_on_disarm !== false,
      };
    }
    return this._optsDraft;
  },

  // Funzioni della centrale: anti-rapina, blocco inserimento, promemoria, orario, bip e gong.
  _alarmOptsHtml() {
    const d = this._optsDraftGet();
    const states = (this._hass && this._hass.states) || {};
    const persons = Object.keys(states).filter((e) => e.startsWith('person.'));
    const sirens = Object.keys(states).filter((e) => e.startsWith('siren.'));
    const nameOf = (e) => (states[e] && states[e].attributes.friendly_name) || e;
    // Tapparelle e luci: quelle scelte sempre, le altre filtrate dalla ricerca
    const find = String(this._optsFind || '').trim().toLowerCase();
    const pick = (prefixes, key) => Object.keys(states)
      .filter((e) => prefixes.some((p) => e.startsWith(p)))
      .filter((e) => (d[key] || []).includes(e) || !find || nameOf(e).toLowerCase().includes(find) || e.includes(find))
      .sort((a, b) => nameOf(a).localeCompare(nameOf(b)));
    const covers = pick(['cover.'], 'covers');
    const lights = pick(['light.'], 'lights');
    const sw = (key, title, sub, on) => `<button class="state ${on ? 'ok' : ''}" style="width:100%;text-align:left;border:1px solid var(--divider-color,#d5dbe2);cursor:pointer;font:inherit;color:inherit" data-act="alarm-otoggle" data-v="${key}">
        <div class="grow"><strong>${rfidEsc(title)}</strong><span class="sub" style="display:block">${rfidEsc(sub)}</span></div>
        <span class="tag ${on ? 'web' : 'off'}">${rfidEsc(this._t(on ? 'alarm.on' : 'alarm.off'))}</span></button>`;
    const chips = (key, list, label) => `<div class="chips">${list.map((x) => `<button class="chip ${(d[key] || []).includes(x) ? 'on' : ''}" data-act="alarm-olist" data-v="${key}" data-id="${rfidEsc(String(x))}">${rfidEsc(label(x))}</button>`).join('')}</div>`;
    return `
      ${this._topHtml(this._t('alarm.opts_title'), 'alarmsensors')}
      <div class="stack">
        ${this._msgHtml()}
        ${sw('duress', this._t('alarm.o_duress'), this._t('alarm.o_duress_sub'), d.duress)}
        ${sw('arm_check', this._t('alarm.o_block'), this._t('alarm.o_block_sub'), d.arm_check === 'block')}
        <div class="card-box">
          ${sw('remind_away', this._t('alarm.o_remind'), this._t('alarm.o_remind_sub'), d.remind_away)}
          <div class="label" style="margin-top:8px">${rfidEsc(this._t('alarm.o_persons'))}</div>
          ${persons.length ? chips('persons', persons, nameOf) : `<p class="sub">${rfidEsc(this._t('alarm.o_no_persons'))}</p>`}
        </div>
        <div class="card-box">
          <div class="label">${rfidEsc(this._t('alarm.o_auto'))}</div>
          <label><span class="label">${rfidEsc(this._t('alarm.o_auto_time'))}</span><input class="field" type="time" data-field="al-otime" value="${rfidEsc(d.auto_arm_time)}"></label>
          <div class="modes" style="grid-template-columns:1fr 1fr">
            <button class="mode ${d.auto_arm_mode === 'away' ? 'on' : ''}" data-act="alarm-omode" data-v="away">${rfidEsc(this._t('alarm.mode_away'))}</button>
            <button class="mode ${d.auto_arm_mode === 'night' ? 'on' : ''}" data-act="alarm-omode" data-v="night">${rfidEsc(this._t('alarm.mode_night'))}</button>
          </div>
          ${chips('auto_arm_days', [0, 1, 2, 3, 4, 5, 6], (n) => this._t(`day.${n}`))}
          <span class="hint">${rfidEsc(this._t('alarm.o_auto_hint'))}</span>
        </div>
        <div class="card-box">
          ${sw('entry_beep', this._t('alarm.o_beep'), this._t('alarm.o_beep_sub'), d.entry_beep)}
          ${sw('chime', this._t('alarm.o_chime'), this._t('alarm.o_chime_sub'), d.chime)}
          <div class="label" style="margin-top:8px">${rfidEsc(this._t('alarm.o_beep_sirens'))}</div>
          ${sirens.length ? chips('beep_sirens', sirens, nameOf) : ''}
        </div>
        <div class="card-box">
          <div class="label">${rfidEsc(this._t('alarm.o_trigger'))}</div>
          <input class="field" type="search" data-field="al-ofind" placeholder="${rfidEsc(this._t('alarm.o_search'))}" value="${rfidEsc(this._optsFind || '')}">
          <div class="label" style="margin-top:8px">🪟 ${rfidEsc(this._t('alarm.o_covers'))}</div>
          ${covers.length ? chips('covers', covers, nameOf) : `<p class="sub">${rfidEsc(this._t('alarm.o_none'))}</p>`}
          <div class="label" style="margin-top:8px">💡 ${rfidEsc(this._t('alarm.o_lights'))}</div>
          ${lights.length ? chips('lights', lights, nameOf) : `<p class="sub">${rfidEsc(this._t('alarm.o_none'))}</p>`}
          ${sw('lights_off_on_disarm', this._t('alarm.o_lights_off'), this._t('alarm.o_lights_off_sub'), d.lights_off_on_disarm)}
          <span class="hint">${rfidEsc(this._t('alarm.o_trigger_hint'))}</span>
        </div>
        <div class="row">
          <label class="grow"><span class="label">${rfidEsc(this._t('alarm.o_confirm'))}</span><input class="field" type="number" min="30" max="900" step="30" data-field="al-oconfirm" value="${rfidEsc(String(d.confirm_window))}"></label>
          <label class="grow"><span class="label">${rfidEsc(this._t('alarm.o_battery'))}</span><input class="field" type="number" min="0" max="90" step="5" data-field="al-obattery" value="${rfidEsc(String(d.battery_low))}"></label>
        </div>
        <button class="btn" data-act="alarm-osave" ${this._busy ? 'disabled' : ''}>${rfidEsc(this._t('alarm.o_save'))}</button>
        <p class="hint" style="text-align:center">${rfidEsc(this._t('alarm.disclaimer'))}</p>
      </div>`;
  },

  _phoneChipsHtml(d, chip) {
    const st = this._alarmState();
    const phones = [...new Set([...((st && st.attributes.notify_targets) || []), ...(d.notify || [])])];
    if (!phones.length) return '';
    const label = (t) => t.replace(/^notify\./, '').replace(/^mobile_app_/, '').replace(/_/g, ' ');
    return `<div class="label">${rfidEsc(this._t('alarm.user_phones'))}</div>
        <div class="chips">${phones.map((t) => chip('alarm-unotify', t, (d.notify || []).includes(t), label(t))).join('')}</div>
        <span class="hint">${rfidEsc(this._t('alarm.user_phones_hint'))}</span>`;
  },

  _alarmOpenUser(id) {
    const u = this._users().find((x) => x.user_id === id);
    if (!u) return;
    this._alarmDraft = {
      userId: u.user_id, name: u.user_name, hasPin: !!u.has_pin, hasLink: !!u.has_web_link,
      arm: !!u.alarm_arm, disarm: !!u.alarm_disarm, zones: [...(u.alarm_zones || [])], days: [...(u.alarm_days || [])],
      notify: [...(u.alarm_notify || [])],
      from: u.alarm_time_from || '', to: u.alarm_time_to || '', link: '',
    };
    this._go('alarmuser');
  },

  _alarmUserHtml() {
    const d = this._alarmDraft;
    if (!d) return this._topHtml(this._t('alarm.title'), 'users');
    const zones = this._alarmZones();
    const chip = (act, v, on, label) => `<button class="chip ${on ? 'on' : ''}" data-act="${act}" data-v="${rfidEsc(String(v))}">${rfidEsc(label)}</button>`;
    const linkState = d.link ? '' : `<span class="tag ${d.hasLink ? 'web' : 'off'}">${rfidEsc(this._t(d.hasLink ? 'alarm.link_active' : 'alarm.link_none'))}</span>`;
    return `
      ${this._topHtml(this._t('alarm.user_title', { name: d.name }), 'users')}
      <div class="stack">
        ${this._msgHtml()}
        <div class="label">${rfidEsc(this._t('alarm.what'))}</div>
        <div class="modes" style="grid-template-columns:1fr 1fr">
          <button class="mode ${d.arm ? 'on' : ''}" data-act="alarm-perm" data-v="arm">${rfidIcon('home', 20)}${rfidEsc(this._t('alarm.can_arm'))}</button>
          <button class="mode ${d.disarm ? 'on' : ''}" data-act="alarm-perm" data-v="disarm">${rfidIcon('unlock', 20)}${rfidEsc(this._t('alarm.can_disarm'))}</button>
        </div>
        <div class="label">${rfidEsc(this._t('alarm.zones'))}</div>
        <div class="chips">${zones.map((z) => chip('alarm-uzone', z.id, d.zones.includes(z.id), z.name)).join('')}</div>
        <div class="label">${rfidEsc(this._t('alarm.days'))}</div>
        <div class="chips">${[0, 1, 2, 3, 4, 5, 6].map((n) => chip('alarm-uday', n, d.days.includes(n), this._t(`day.${n}`))).join('')}</div>
        <div class="row">
          <label class="grow"><span class="label">${rfidEsc(this._t('alarm.from'))}</span><input class="field" type="time" data-field="al-from" value="${rfidEsc(d.from)}"></label>
          <label class="grow"><span class="label">${rfidEsc(this._t('alarm.to'))}</span><input class="field" type="time" data-field="al-to" value="${rfidEsc(d.to)}"></label>
        </div>
        <span class="hint">${rfidEsc(this._t('alarm.hours_hint'))}</span>
        ${this._phoneChipsHtml(d, chip)}
        <button class="btn" data-act="alarm-usave" ${this._busy ? 'disabled' : ''}>${rfidEsc(this._t('alarm.save'))}</button>
        <div class="card-box">
          <div class="row"><span class="label grow">${rfidEsc(this._t('alarm.link'))}</span>${linkState}</div>
          <span class="sub">${rfidEsc(d.hasPin ? this._t('alarm.link_text') : this._t('alarm.link_needs_pin'))}</span>
          ${d.link ? `<div class="linkbox">${rfidEsc(d.link)}</div>
            <div class="row" style="flex-wrap:wrap">
              <button class="btn small" data-act="alarm-lshare">${rfidEsc(this._t('alarm.link_share'))}</button>
              <button class="btn small sec" data-act="alarm-lcopy">${rfidEsc(this._t('alarm.link_copy'))}</button>
            </div>
            <div class="row"><span class="label grow">⌚ ${rfidEsc(this._t('alarm.watch_link'))}</span></div>
            <span class="sub">${rfidEsc(this._t('alarm.watch_text'))}</span>
            <div class="linkbox">${rfidEsc(rfidWatchLink(d.link))}</div>
            <div class="row" style="flex-wrap:wrap">
              <button class="btn small sec" data-act="alarm-wcopy">${rfidEsc(this._t('alarm.link_copy'))}</button>
            </div>` : ''}
          ${d.hasPin ? `<div class="row" style="flex-wrap:wrap">
            <button class="btn small ${d.hasLink ? 'sec' : ''}" data-act="alarm-lcreate" ${this._busy ? 'disabled' : ''}>${rfidEsc(this._t(d.hasLink ? 'alarm.link_new' : 'alarm.link_create'))}</button>
            ${d.hasLink ? `<button class="btn small danger" data-act="alarm-lrevoke" ${this._busy ? 'disabled' : ''}>${rfidEsc(this._t('alarm.link_revoke'))}</button>` : ''}
          </div>` : ''}
        </div>
      </div>`;
  },

  _alarmInput(field, value, el, type) {
    if (field === 'al-znew') { this._zoneNew = value; return; }
    if (field === 'al-otime') { this._optsDraftGet().auto_arm_time = value; return; }
    if (field === 'al-chint') { this._camHint = { ...(this._camHint || {}), [el.dataset.id]: value }; return; }
    if (field === 'al-ofind') {
      this._optsFind = value;
      this._render();
      const box = this.shadowRoot.querySelector('[data-field="al-ofind"]');
      if (box) { box.focus(); box.setSelectionRange(value.length, value.length); }
      return;
    }
    if (field === 'al-oconfirm') { this._optsDraftGet().confirm_window = value; return; }
    if (field === 'al-obattery') { this._optsDraftGet().battery_low = value; return; }
    if (field === 'al-zname') { this._zoneDraft = value; return; }
    if (field === 'al-cz') {
      if (type !== 'change') return;
      const c = this._cameraData(el && el.dataset ? el.dataset.id : '');
      if (c) this._alarmRun(() => this._call('alarm_set_camera', { person_entity: c.person_entity, camera_entity: c.camera_entity, name: c.name, zone: value, modes: c.modes, hint: c.hint || '' }));
      return;
    }
    if (field === 'al-sz') {
      if (type !== 'change') return;
      const id = el && el.dataset ? el.dataset.id : '';
      this._alarmRun(() => this._call('alarm_set_sensor', { entity_id: id, zone: value }));
      return;
    }
    const d = this._alarmDraft;
    if (!d) return;
    if (field === 'al-from') d.from = value;
    if (field === 'al-to') d.to = value;
  },

  async _alarmRun(fn) {
    if (this._busy) return;
    this._busy = true;
    this._render();
    try {
      await fn();
    } catch (err) {
      this._setMsg((err && err.message) || this._t('pin.op_failed'), 'err');
    } finally {
      this._busy = false;
      this._render();
    }
  },

  _alarmSensor(id) {
    const st = this._alarmState();
    return ((st && st.attributes.sensors) || []).find((s) => s.entity_id === id);
  },

  _alarmAct(name, el) {
    const v = el.dataset.v;
    const id = el.dataset.id;
    switch (name) {
      case 'alarm-mode':
        if (v === 'off' || v === 'silence') {
          this._alarmTarget = v;
          this._pin = '';
          return this._go('alarmpin');
        }
        // Inserire: nessun PIN; si sceglie subito o con un ritardo (rotella, massimo 5 minuti).
        return this._alarmAskArm(v === 'night' ? 'night' : 'away', null);
      case 'alarm-armnow':
        return this._alarmArmGo(0);
      case 'alarm-armlater':
        return this._alarmArmGo(this._armDelay);
      case 'alarm-armcancel':
        this._armAsk = null;
        return this._go('home');
      case 'alarm-phone':
        return this._alarmRun(async () => {
          const data = { action: v };
          if (id) data.service = id;
          await this._call('alarm_phone', data);
          if (v !== 'refresh') this._setMsg(this._t(v === 'on' ? 'alarm.ph_added' : 'alarm.ph_removed'), 'ok');
        });
      case 'alarm-phonetest':
        return this._alarmRun(async () => {
          await this._call('alarm_phone', { action: 'test', service: id });
          this._setMsg(this._t('alarm.ph_sent'), 'ok');
        });
      case 'alarm-bypass': {
        const ask = this._armAsk;
        if (!ask) return undefined;
        ask.bypass = ask.bypass.includes(id) ? ask.bypass.filter((x) => x !== id) : [...ask.bypass, id];
        return this._render();
      }
      case 'alarm-test':
        return this._alarmRun(() => this._call('alarm_test', { action: v }));
      case 'alarm-opts':
        this._optsDraft = null;
        return this._go('alarmopts');
      case 'alarm-otoggle': {
        const d = this._optsDraftGet();
        if (v === 'arm_check') d.arm_check = d.arm_check === 'block' ? 'warn' : 'block';
        else d[v] = !d[v];
        return this._render();
      }
      case 'alarm-olist': {
        const d = this._optsDraftGet();
        const val = v === 'auto_arm_days' ? Number(id) : id;
        const list = d[v] || [];
        d[v] = list.includes(val) ? list.filter((x) => x !== val) : [...list, val];
        return this._render();
      }
      case 'alarm-omode':
        this._optsDraftGet().auto_arm_mode = v;
        return this._render();
      case 'alarm-osave': {
        const d = this._optsDraftGet();
        return this._alarmRun(async () => {
          await this._call('alarm_settings', {
            duress: !!d.duress, arm_check: d.arm_check, battery_low: Number(d.battery_low) || 0,
            persons: d.persons, remind_away: !!d.remind_away, auto_arm_time: d.auto_arm_time || '',
            auto_arm_mode: d.auto_arm_mode, auto_arm_days: d.auto_arm_days, confirm_window: Number(d.confirm_window) || 120,
            entry_beep: !!d.entry_beep, chime: !!d.chime, beep_sirens: d.beep_sirens,
            covers: d.covers, lights: d.lights, lights_off_on_disarm: !!d.lights_off_on_disarm,
          });
          this._optsDraft = null;
          this._setMsg(this._t('alarm.saved'), 'ok');
        });
      }
      case 'alarm-unotify': {
        const list = this._alarmDraft.notify;
        this._alarmDraft.notify = list.includes(v) ? list.filter((x) => x !== v) : [...list, v];
        return this._render();
      }
      case 'alarm-czonepick':
        this._camZonePick = v;
        return this._render();
      case 'alarm-cadd': {
        const f = (this._camFound || []).find((x) => x.person_entity === id);
        if (!f) return undefined;
        const zones = this._alarmZones();
        const zone = this._camZonePick || (zones.find((z) => z.id === 'esterno') || zones[0] || { id: '' }).id;
        return this._alarmRun(async () => {
          await this._call('alarm_set_camera', { person_entity: f.person_entity, camera_entity: f.camera_entity, name: f.name, zone });
          this._camFound = (this._camFound || []).filter((x) => x.person_entity !== id);
          this._setMsg(this._t('alarm.saved'), 'ok');
        });
      }
      case 'alarm-cnight': {
        const c = this._cameraData(id);
        if (!c) return undefined;
        const modes = new Set(c.modes || []);
        if (modes.has('night')) modes.delete('night'); else modes.add('night');
        if (!modes.size) modes.add('away');
        return this._alarmRun(() => this._call('alarm_set_camera', { person_entity: c.person_entity, camera_entity: c.camera_entity, name: c.name, zone: c.zone, modes: [...modes], hint: c.hint || '' }));
      }
      case 'alarm-aient':
        return this._alarmRun(() => this._call('alarm_settings', { ai_task_entity: el.dataset.v || '' }));
      case 'alarm-aiframes':
        return this._alarmRun(() => this._call('alarm_settings', { ai_frames: Number(el.dataset.v) }));
      case 'alarm-aicourier': {
        const st = this._alarmState();
        const on = !(st && st.attributes.options && st.attributes.options.courier_quiet === false);
        return this._alarmRun(() => this._call('alarm_settings', { courier_quiet: !on }));
      }
      case 'alarm-chint': {
        const c = this._cameraData(id);
        if (!c) return undefined;
        const hint = String(((this._camHint || {})[id] ?? c.hint) || '').trim();
        return this._alarmRun(async () => {
          await this._call('alarm_set_camera', { person_entity: c.person_entity, camera_entity: c.camera_entity, name: c.name, zone: c.zone, modes: c.modes, hint });
          if (this._camHint) delete this._camHint[id];
          this._setMsg(this._t('alarm.cam_hint_saved'), 'ok');
        });
      }
      case 'alarm-cdel':
        return this._alarmRun(() => this._call('alarm_remove_camera', { person_entity: id }));
      case 'alarm-vkkey':
        if (this._pin.length < 8) this._pin += v;
        this._msg = null;
        return this._render();
      case 'alarm-vkdel':
        this._pin = this._pin.slice(0, -1);
        return this._render();
      case 'alarm-vkpress':
        return this._vkPress(v);
      case 'alarm-zadd': {
        const name = (this._zoneNew || '').trim();
        if (!name) return undefined;
        return this._alarmRun(async () => {
          await this._call('alarm_zone_save', { name });
          this._zoneNew = '';
          this._setMsg(this._t('alarm.saved'), 'ok');
        });
      }
      case 'alarm-zedit':
        this._zoneEdit = id;
        this._zoneDraft = null;
        return this._render();
      case 'alarm-zcancel':
        this._zoneEdit = null;
        return this._render();
      case 'alarm-zsave': {
        const name = (this._zoneDraft ?? '').trim();
        return this._alarmRun(async () => {
          if (name) await this._call('alarm_zone_save', { zone: id, name });
          this._zoneEdit = null;
        });
      }
      case 'alarm-znight': {
        const st = this._alarmState();
        const night = (st && st.attributes.night_zones) || [];
        return this._alarmRun(() => this._call('alarm_zone_save', { zone: id, night: !night.includes(id) }));
      }
      case 'alarm-zdel':
        return this._alarmRun(() => this._call('alarm_zone_remove', { zone: id }));
      case 'alarm-zone': {
        if (el.dataset.on) {
          this._alarmTarget = `zone:${v}`;
          this._pin = '';
          return this._go('alarmpin');
        }
        const st = this._alarmState();
        const mode = st && st.state !== 'disarmed' && st.attributes.mode ? st.attributes.mode : 'away';
        return this._alarmAskArm(mode, [v]);
      }
      case 'alarm-key':
        if (this._pin.length < 8) this._pin += v;
        this._pinError = '';
        return this._render();
      case 'alarm-del':
        this._pin = this._pin.slice(0, -1);
        return this._render();
      case 'alarm-submit':
        return this._alarmSubmit();
      case 'alarm-sensors':
        this._alarmFound = null;
        this._camFound = null;
        this._alarmSearched = false;
        if (this._unlocked) return this._go('alarmsensors');
        return this._startPin('admin', 'alarmsensors');
      case 'alarm-zonepick':
        this._alarmZonePick = v;
        return this._render();
      case 'alarm-search':
        return this._alarmRun(() => this._alarmDiscover());
      case 'alarm-patrol':
        return this._alarmRun(async () => {
          const r = await this._resp('alarm_patrol');
          const n = (r.problems || []).length;
          this._setMsg(n ? this._t('alarm.problems', { count: n }) : this._t('alarm.patrol_ok'), n ? 'err' : 'ok');
        });
      case 'alarm-add': {
        const zones = this._alarmZones();
        const zone = this._alarmZonePick || (zones[1] || zones[0] || { id: '' }).id;
        return this._alarmRun(async () => {
          await this._call('alarm_set_sensor', { entity_id: id, zone });
          this._alarmFound = (this._alarmFound || []).filter((f) => f.entity_id !== id);
          this._setMsg(this._t('alarm.saved'), 'ok');
        });
      }
      case 'alarm-rule': {
        const s = this._alarmSensor(id);
        if (!s) return undefined;
        const data = { entity_id: id };
        if (v === 'always') {
          data.kind = s.kind === 'always' ? 'contact' : 'always';
          return this._alarmRun(() => this._call('alarm_set_sensor', data));
        }
        if (v === 'night') {
          const modes = new Set(s.modes || []);
          if (modes.has('night')) modes.delete('night'); else modes.add('night');
          if (!modes.size) modes.add('away');
          data.modes = [...modes];
        } else {
          data[v] = !s[v];
        }
        return this._alarmRun(() => this._call('alarm_set_sensor', data));
      }
      case 'alarm-remove':
        return this._alarmRun(() => this._call('alarm_remove_sensor', { entity_id: id }));
      case 'alarm-user':
        return this._alarmOpenUser(id);
      case 'alarm-perm':
        this._alarmDraft[v] = !this._alarmDraft[v];
        return this._render();
      case 'alarm-uzone':
      case 'alarm-uday': {
        const key = name === 'alarm-uzone' ? 'zones' : 'days';
        const val = key === 'days' ? Number(v) : v;
        const list = this._alarmDraft[key];
        this._alarmDraft[key] = list.includes(val) ? list.filter((x) => x !== val) : [...list, val];
        return this._render();
      }
      case 'alarm-usave': {
        const d = this._alarmDraft;
        return this._alarmRun(async () => {
          await this._call('alarm_set_user', {
            user_id: d.userId, alarm_arm: d.arm, alarm_disarm: d.disarm, alarm_zones: d.zones,
            alarm_days: d.days, alarm_time_from: d.from || '', alarm_time_to: d.to || '', alarm_notify: d.notify || [],
          });
          this._setMsg(this._t('alarm.saved'), 'ok');
        });
      }
      case 'alarm-lcreate': {
        const d = this._alarmDraft;
        return this._alarmRun(async () => {
          const r = await this._resp('alarm_create_link', { user_id: d.userId });
          d.link = String(r.url || '');
          d.hasLink = true;
        });
      }
      case 'alarm-lrevoke': {
        const d = this._alarmDraft;
        return this._alarmRun(async () => {
          await this._call('alarm_revoke_link', { user_id: d.userId });
          d.link = '';
          d.hasLink = false;
          this._setMsg(this._t('alarm.link_revoked'), 'ok');
        });
      }
      case 'alarm-lcopy': {
        const link = this._alarmDraft && this._alarmDraft.link;
        if (link && navigator.clipboard) {
          navigator.clipboard.writeText(link).then(() => { this._setMsg(this._t('alarm.link_copied'), 'ok'); this._render(); });
        }
        return undefined;
      }
      case 'alarm-wcopy': {
        const link = this._alarmDraft && this._alarmDraft.link;
        if (link && navigator.clipboard) {
          navigator.clipboard.writeText(rfidWatchLink(link)).then(() => { this._setMsg(this._t('alarm.watch_copied'), 'ok'); this._render(); });
        }
        return undefined;
      }
      case 'alarm-lshare': {
        const link = this._alarmDraft && this._alarmDraft.link;
        if (!link) return undefined;
        const text = `${this._t('alarm.share_text')} ${link}`;
        if (navigator.share) return navigator.share({ text }).catch(() => undefined);
        window.open(`https://wa.me/?text=${encodeURIComponent(text)}`, '_blank', 'noopener');
        return undefined;
      }
      default:
        return undefined;
    }
  },
});

// Link della pagina mini per lo smartwatch: stesso token della web app, percorso /watch/
function rfidWatchLink(link) {
  return String(link || '').replace(/\/app\/([^/?#]+)/, '/watch/$1');
}

function rfidAgo(seconds) {
  const diff = Math.max(0, Date.now() / 1000 - Number(seconds || 0));
  if (diff < 90) return `${Math.round(diff)} s`;
  if (diff < 5400) return `${Math.round(diff / 60)} min`;
  return `${Math.round(diff / 3600)} h`;
}

class RFIDAccessControlCardEditor extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: 'open' });
    this._config = {};
    this._hass = null;
  }

  setConfig(config) {
    this._config = { ...(config || {}) };
    this._render();
  }

  set hass(hass) {
    const before = this._keypadIds().join(',');
    this._hass = hass;
    // Redraw only when the list of keypads changes, so typing is never interrupted.
    if (this._keypadIds().join(',') !== before) this._render();
  }

  _keypadIds() {
    const states = (this._hass && this._hass.states) || {};
    return Object.keys(states).filter((id) => rfidIsKeypadState(states[id])).sort();
  }

  _lang() {
    const h = this._hass || {};
    return rfidPickLanguage(this._config.language, (h.locale && h.locale.language) || h.language);
  }

  _t(key) {
    return rfidT(this._lang(), key);
  }

  _render() {
    const states = (this._hass && this._hass.states) || {};
    const ids = this._keypadIds();
    if (this._config.entity && !ids.includes(this._config.entity)) ids.unshift(this._config.entity);
    const keypadOptions = ids.map((id) => {
      const name = (states[id] && states[id].attributes && states[id].attributes.friendly_name) || id;
      return `<option value="${rfidEsc(id)}" ${this._config.entity === id ? 'selected' : ''}>${rfidEsc(name)} (${rfidEsc(id)})</option>`;
    }).join('');
    this.shadowRoot.innerHTML = `
      <style>
        .form { display: flex; flex-direction: column; gap: 14px; padding: 8px 0; }
        label { display: flex; flex-direction: column; gap: 6px; font-size: 13px; color: var(--secondary-text-color, #5b6470); }
        input, select { min-height: 40px; padding: 0 10px; border-radius: 8px; border: 1px solid var(--divider-color, #c3cad3); background: var(--card-background-color, #fff); color: inherit; font: inherit; }
      </style>
      <div class="form">
        <label>${rfidEsc(this._t('editor.entity'))}<select data-field="entity">${this._config.entity ? '' : '<option value="" selected>—</option>'}${keypadOptions}</select></label>
        <label>${rfidEsc(this._t('editor.title'))}<input data-field="title" type="text" value="${rfidEsc(this._config.title || '')}"></label>
        <label>${rfidEsc(this._t('editor.lock_timeout'))}<input data-field="lock_timeout" type="number" min="1" max="60" value="${rfidEsc(this._config.lock_timeout || 5)}"></label>
        <label>${rfidEsc(this._t('editor.language'))}
          <select data-field="language">
            <option value="auto" ${!this._config.language || this._config.language === 'auto' ? 'selected' : ''}>${rfidEsc(this._t('editor.lang_auto'))}</option>
            <option value="en" ${this._config.language === 'en' ? 'selected' : ''}>English</option>
            <option value="it" ${this._config.language === 'it' ? 'selected' : ''}>Italiano</option>
            <option value="de" ${this._config.language === 'de' ? 'selected' : ''}>Deutsch</option>
          </select>
        </label>
      </div>`;
    this.shadowRoot.querySelectorAll('input, select').forEach((el) => {
      el.addEventListener('change', () => this._fromField(el));
    });
  }

  _fromField(el) {
    const field = el.dataset.field;
    if (field === 'entity') return el.value ? this._emit({ entity: el.value }) : undefined;
    if (field === 'title') return this._emit({ title: el.value });
    if (field === 'lock_timeout') return this._emit({ lock_timeout: Number(el.value) || 5 });
    if (field === 'language') return this._emit({ language: el.value });
    return undefined;
  }

  _emit(changes) {
    this._config = { ...this._config, ...changes };
    this.dispatchEvent(new CustomEvent('config-changed', { detail: { config: this._config }, bubbles: true, composed: true }));
  }
}

if (!customElements.get('rfid-access-control-card')) {
  customElements.define('rfid-access-control-card', RFIDAccessControlCard);
}
if (!customElements.get('rfid-access-control-card-editor')) {
  customElements.define('rfid-access-control-card-editor', RFIDAccessControlCardEditor);
}
window.customCards = window.customCards || [];
if (!window.customCards.some((c) => c.type === 'rfid-access-control-card')) {
  window.customCards.push({
    type: 'rfid-access-control-card',
    name: 'RFID Access & Alarm',
    description: 'Access control with a Zigbee keypad: users, cover alarm, installer mode.',
  });
}
