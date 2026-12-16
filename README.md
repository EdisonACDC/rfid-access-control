<p align="center">
  <img src="https://raw.githubusercontent.com/EdisonACDC/rfid-access-control/main/icon.png" alt="RFID Access Control" width="110" />
</p>

<h1 align="center">RFID Access Control</h1>

<p align="center">
  <b>Turn a Zigbee keypad into a real access-control system for Home Assistant.</b><br>
  PIN codes and RFID tags per person, temporary access for guests, tamper protection and an SOS button –<br>
  managed from one touch-friendly card. No YAML.
</p>

<p align="center">
  <a href="https://github.com/EdisonACDC/rfid-access-control/releases"><img src="https://img.shields.io/github/v/release/EdisonACDC/rfid-access-control?style=flat-square" alt="Release"></a>
  <a href="https://hacs.xyz"><img src="https://img.shields.io/badge/HACS-Default-41BDF5?style=flat-square" alt="HACS"></a>
  <a href="https://github.com/EdisonACDC/rfid-access-control/actions/workflows/validate.yml"><img src="https://img.shields.io/github/actions/workflow/status/EdisonACDC/rfid-access-control/validate.yml?branch=main&label=HACS%20%26%20Hassfest&style=flat-square" alt="Validate"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/EdisonACDC/rfid-access-control?style=flat-square" alt="License"></a>
  <a href="https://github.com/EdisonACDC/rfid-access-control/stargazers"><img src="https://img.shields.io/github/stars/EdisonACDC/rfid-access-control?style=flat-square" alt="Stars"></a>
  <a href="https://ko-fi.com/edisonacdc"><img src="https://img.shields.io/badge/Ko--fi-Buy%20me%20a%20coffee-FF5E5B?style=flat-square&logo=ko-fi&logoColor=white" alt="Support me on Ko-fi"></a>
</p>

<p align="center">
  <a href="https://my.home-assistant.io/redirect/hacs_repository/?owner=EdisonACDC&repository=rfid-access-control&category=integration"><img src="https://my.home-assistant.io/badges/hacs_repository.svg" alt="Open in HACS"></a>
  <a href="https://my.home-assistant.io/redirect/config_flow_start/?domain=rfid_access_control"><img src="https://my.home-assistant.io/badges/config_flow_start.svg" alt="Add integration"></a>
</p>

<p align="center">🇬🇧 English · <a href="README.it.md">🇮🇹 Italiano</a></p>

---

<p align="center">
  <img src="https://raw.githubusercontent.com/EdisonACDC/rfid-access-control/main/docs/images/demo.gif" alt="Demo: adding a user, temporary access, tamper alarm, operator menu" width="360" />
</p>

<p align="center">
  ▶️ <a href="https://github.com/EdisonACDC/rfid-access-control/raw/main/docs/video/demo-en.mp4">Full video (MP4, 70 s)</a> ·
  <a href="https://github.com/EdisonACDC/rfid-access-control/raw/main/docs/video/demo-it.mp4">Video in italiano</a>
</p>

<sub>The demo uses made-up people and codes.</sub>

## ✨ Features

- 👤 **One code per person** – PIN (4–8 digits) and/or RFID tag/fob, read straight from the keypad.
- ⏱️ **Temporary access** – valid from/until a date and/or a maximum number of uses. Perfect for cleaners, couriers, guests.
- ⚡ **The keypad runs your automations** – per user: start an automation or scene, unlock a door, open the garage, switch on lights, disarm the alarm, run a script… and choose **which keypad button** (🔓 🔒 🏠 🌙) triggers each action.
- 🔐 **PIN and RFID privacy** – PINs and full RFID codes never appear in states, attributes or events. A user's PIN is shown only after typing the admin PIN; a tag is read with the `read_card` service and returned only in its response, without opening anything.
- 🚨 **Tamper protection** – when the cover is opened, the keypad locks itself (configurable delay against false alarms). Unlock with the operator PIN.
- 🛠️ **Installer mode** – 15/30/60 minutes of work with the cover open.
- 🆘 **SOS button** – fires `rfid_emergency` and global SOS actions, even when the keypad is locked.
- 🔢 **Brute-force lock** – after 5 wrong codes the keypad pauses for 60 seconds.
- 🏠 **Several keypads** – find them in Zigbee2MQTT and add them from the card; copy a user from one keypad to another.
- 🧪 **Test a code** – find out whose code it is without triggering anything.
- 📡 **Events and services** for your own automations and notifications.

## 📸 Screenshots

| Home | Users | New user: how they get in | New user: what happens |
|:---:|:---:|:---:|:---:|
| <img src="https://raw.githubusercontent.com/EdisonACDC/rfid-access-control/main/docs/images/home.png" width="190"> | <img src="https://raw.githubusercontent.com/EdisonACDC/rfid-access-control/main/docs/images/users.png" width="190"> | <img src="https://raw.githubusercontent.com/EdisonACDC/rfid-access-control/main/docs/images/new-user-access.png" width="190"> | <img src="https://raw.githubusercontent.com/EdisonACDC/rfid-access-control/main/docs/images/new-user-actions.png" width="190"> |
| **Tamper alarm** | **Operator menu** | **Add a keypad** | |
| <img src="https://raw.githubusercontent.com/EdisonACDC/rfid-access-control/main/docs/images/tamper.png" width="190"> | <img src="https://raw.githubusercontent.com/EdisonACDC/rfid-access-control/main/docs/images/operator.png" width="190"> | <img src="https://raw.githubusercontent.com/EdisonACDC/rfid-access-control/main/docs/images/add-keypad.png" width="190"> | |

## ✅ Requirements

- Home Assistant **2026.3** or newer
- **Zigbee2MQTT** with the MQTT integration set up in Home Assistant
- A **Develco / frient KEPZB-110** keypad (PIN + RFID)

## 📦 Installation

### With HACS (recommended)

RFID Access Control is in the **default HACS store**.

1. Open **HACS**, search for **RFID Access Control** – or click the button:

   <a href="https://my.home-assistant.io/redirect/hacs_repository/?owner=EdisonACDC&repository=rfid-access-control&category=integration"><img src="https://my.home-assistant.io/badges/hacs_repository.svg" alt="Open in HACS"></a>
2. Click **Download** and **restart Home Assistant**.

<sub>Not showing up yet? In HACS open ⋮ → **Update information**, then search again.</sub>

<p><img src="https://raw.githubusercontent.com/EdisonACDC/rfid-access-control/main/docs/images/install-hacs.png" alt="RFID Access Control in HACS" width="560"></p>

### Manual

Copy `custom_components/rfid_access_control/` into `config/custom_components/` and restart Home Assistant.

## ⚙️ Setup

1. **Settings → Devices & services → Add integration → RFID Access Control** (or use the button).

   <a href="https://my.home-assistant.io/redirect/config_flow_start/?domain=rfid_access_control"><img src="https://my.home-assistant.io/badges/config_flow_start.svg" alt="Add integration"></a>
2. Enter the **keypad ID** (e.g. `portoncino`) and its **Zigbee2MQTT topic** (e.g. `zigbee2mqtt/tastierino_portoncino`).

   <img src="https://raw.githubusercontent.com/EdisonACDC/rfid-access-control/main/docs/images/install-config.png" alt="Integration setup" width="460">
3. Add the card to a dashboard. It registers itself – nothing to copy:

   ```yaml
   type: custom:rfid-access-control-card
   entity: sensor.rfid_users_portoncino
   title: Access Control
   lock_timeout: 5
   ```
4. Open the card: the first time it asks you to choose an **admin PIN** (manages users) and an **operator PIN** (tamper unlock, installer mode, tests). There are no default PINs.
5. **Gestisci utenti → Nuovo utente**: name, PIN and/or tag, then what should happen. Done – the code works right away.

**More keypads:** card → *Menu operatore* → *Aggiungi tastierino*. The card lists the keypads found in Zigbee2MQTT.

**Options** (Settings → Devices & services → RFID Access Control → Configure): MQTT topic and tamper delay (0–60 s, default 3 s).

| Card option | Required | Default | Description |
|-------------|----------|---------|-------------|
| `entity` | yes | – | The keypad sensor (`sensor.rfid_users_<id>`) |
| `title` | no | Controllo Accessi | Card title |
| `lock_timeout` | no | 5 | Minutes before the card locks itself again |

If the resource is not registered (dashboards in YAML mode), add it under **Settings → Dashboards → Resources**: `/rfid_access_control/rfid-access-control-card.js`, type **JavaScript module**.

## 🔄 How it works

1. Someone types a code (or shows a tag) and presses a keypad button. The integration receives it through MQTT – **no automation needed**.
2. A repeat of the same code within 2 seconds is ignored.
3. The code is matched to a user and checked: enabled, inside the validity period, uses left.
4. The user's actions for **that** button run.
5. 5 wrong codes → keypad locked for 60 seconds.
6. Cover open longer than the delay → keypad locked until the operator PIN unlocks it (from the card, or on the keypad: operator PIN + *Arm all*).

## 📡 Events

| Event | When | Main data |
|-------|------|-----------|
| `rfid_access_granted` | Access granted | `user_id`, `user_name`, `keypad_action`, `device_id` |
| `rfid_access_denied` | Access denied | `reason`: `unknown_code`, `tamper_lock`, `locked_out`; `device_id` |
| `rfid_emergency` | SOS button | `device_id`, `user_id`, `user_name` (empty if no valid code) |
| `rfid_tamper_detected` | Cover opened (always) | `device_id` |
| `rfid_tamper_locked` | Cover open longer than the delay | `device_id` |
| `rfid_tamper_unlocked` | Unlocked after tamper | `device_id`, `source` |
| `rfid_installer_mode` | Installer mode on/off | `device_id`, `active`, `minutes` |
| `rfid_user_added` / `rfid_user_removed` | User added / removed | `user_id`, `device_id` |

Example – a phone notification when someone comes in:

```yaml
triggers:
  - trigger: event
    event_type: rfid_access_granted
actions:
  - action: notify.mobile_app_my_phone
    data:
      message: "{{ trigger.event.data.user_name }} came in"
```

## 🧰 Services

| Service | Description |
|---------|-------------|
| `rfid_access_control.add_user` | Add a user (PIN and/or tag, optional temporary access) |
| `rfid_access_control.update_user` | Update a user (empty PIN/tag = unchanged) |
| `rfid_access_control.remove_user` | Remove a user |
| `rfid_access_control.add_action` / `remove_action` | Add / remove an action, with its keypad button |
| `rfid_access_control.validate_access` | Check a PIN/tag and run the actions |
| `rfid_access_control.list_users` | List users |
| `rfid_access_control.set_admin_pin` / `set_operator_pin` | Set or change the admin / operator PIN |
| `rfid_access_control.verify_admin_pin` / `verify_operator_pin` | Check a PIN (`valid`, `locked_out`, `not_set`) |
| `rfid_access_control.clear_tamper_lock` | Unlock after tamper (operator PIN) |
| `rfid_access_control.set_installer_mode` | Installer mode for 0–60 minutes (operator PIN) |
| `rfid_access_control.test_access_code` | Whose code is it – nothing is triggered (operator PIN) |
| `rfid_access_control.get_user_pin` | A user's PIN (admin PIN) |
| `rfid_access_control.add_sos_action` / `remove_sos_action` | Global SOS actions |
| `rfid_access_control.copy_user` | Copy a user to another keypad (admin PIN of the target) |
| `rfid_access_control.discover_keypads` | Keypads found in Zigbee2MQTT |
| `rfid_access_control.read_card` | Wait for the next RFID tag on the keypad and return it in the response only (`timeout`, default 20 s) |

Management services (users, actions, PIN changes, `get_user_pin`, `copy_user`, `clear_tamper_lock`, `set_installer_mode`, `test_access_code`, `read_card`, `discover_keypads`) are **for Home Assistant administrators only**. Actions can use automations, scenes, scripts, locks, lights, switches, covers, alarm panels and sirens. Anything else (e.g. notifications) can be wrapped in a script.

With several keypads, pass `device_id`; the card does it for you.

## 🚨 Alarm module (2.0 beta)

> ### ⚠️ Disclaimer
> The alarm module is **not a certified alarm system** (for example to EN 50131) and **does not replace** a professional alarm installation.
> It only works while Home Assistant, the home network, Zigbee2MQTT, the sensors and their batteries, power, internet and the notification services (Apple, Google, Nabu Casa, the chosen AI service) all work. If any of them stops, the alarm may **not react**, **not notify** or **go off by mistake**.
> The software is provided **"as is", without warranty** of any kind (MIT license). **The author and contributors accept no liability** for missed interventions, missed notifications, false alarms, intrusions, theft, damage to property or people, or any other consequence of its use.
> Turning it on is **at your own risk** and must be accepted in the integration options. For reliable, insurable protection use a qualified installer; this module can sit beside it, not replace it.

From 2.0 RFID Access Control can also be an **alarm system**, with the same users and PINs. It is **optional**: turn it on per keypad in *Settings → Devices & services → RFID Access Control → Configure → Alarm module*, accepting the disclaimer. When off, the integration works exactly like 1.4.

**Works without a keypad too.** Add a "keypad" with an MQTT topic that does not exist yet (e.g. `zigbee2mqtt/keypad_home`): users, alarm and web app work right away, the real keypad can come later.

- **Alarm panel** `alarm_control_panel.allarme_<keypad>` with **Away** and **Night**, exit and entry delay.
- **Arm now or with a delay**: tapping Arm (card or web app) offers *Arm now* or a delay picked on a wheel, from 0:15 to **5:00 minutes**. When the alarm is armed, **"Alarm armed"** is sent to the phones of whoever armed it (RFID users: *Phones of this user* in the permissions; none chosen = all phones). From an automation: `rfid_access_control.alarm_zones` with `action: arm` and `delay: 120`.

### ⌚ Phones and watches (2.0.0b19)
- *Sensors and zones → Phones and watches* lists every device with the Home Assistant app on its own: phone or watch, whose it is, whether it gets the notifications. One tap on **Turn on notifications**, and **Test** to check they arrive.
- When a **new phone or watch** is linked, a notification *"New watch found: should it get the alarm notifications?"* arrives with an **Add** button, on the new device itself and on the phones that already get the alarm.
- **Apple Watch**: no own channel, it gets what reaches its iPhone (also the *Disarm* and *Stop siren* buttons). **Galaxy Watch / Wear OS**: own channel, turned on like a phone.
- **Buttons on the watch**: create three scripts (example below) and add them in the Home Assistant app on the phone (*Settings → Apple Watch*, or *Settings → Wear OS → Favorites* and the *Shortcuts* tile).

```yaml
script:
  alarm_arm_away:
    alias: "Alarm: arm Away"
    icon: mdi:shield-lock
    sequence:
      - action: rfid_access_control.alarm_zones
        data: {device_id: home_keypad, action: arm, mode: away}
  alarm_arm_night:
    alias: "Alarm: arm Night"
    icon: mdi:shield-moon
    sequence:
      - action: rfid_access_control.alarm_zones
        data: {device_id: home_keypad, action: arm, mode: night}
  alarm_stop_siren:
    alias: "Alarm: stop siren"
    icon: mdi:volume-off
    sequence:
      - action: rfid_access_control.alarm_stop_siren
        data: {device_id: home_keypad}
```
Service: `alarm_phone` (`on`, `off`, `test`, `refresh`).

### 🛡️ Panel features (2.0.0b15)
Turned on in *Sensors and zones → Panel features* (admin PIN).
- **Duress code**: your PIN with the last digit +1 (4711 → 4712) disarms as usual but silently sends a **critical** alert to the other alarm phones (not to the threatened user's) and the `rfid_alarm_duress` event. Not shown in the log. Works from card, web app, panel and keypad.
- **Open or unresponsive sensors**: the arming popup lists them with **Bypass** (this arming only, back on at disarm). With *Do not arm with open or faulty sensors* the alarm will not arm until they are closed or bypassed. Service `alarm_arm_preview`; `alarm_zones` gets `bypass` and `force`.
- **Low battery**: the patrol reports sensors below 20% (configurable).
- **Reminder** when all chosen people have left and the alarm is off, with an **Arm Away** button. **Arm at a set time** (e.g. Night at 23:30, chosen days), only if the alarm is off.
- **Sensor test**: for 30 minutes every sensor you open is ticked off and the siren stays silent (`alarm_test`).
- **24-hour zones**: flood, smoke, gas, panic button trigger even when disarmed; smoke and gas use the fire tone when available.
- **Double knock** for motion sensors: the first motion only notifies, the second within 2 minutes triggers.
- **Entry beep and chime** on chosen sirens (they need duration or volume support).
- **Zones** (default Garage, Ground floor, Outdoor). Night arms only the chosen zones; motion sensors are Away-only by default.
- **Sensors found automatically**: every door, window or motion `binary_sensor` (e.g. Sonoff Zigbee) shows up in the card as a new sensor and is added to a zone with one tap.
- **Trigger also when closing**: a window left open when arming does nothing, but if it **changes state** while armed the alarm goes off.
- **Sensor patrol** every 30 minutes and on arming: every Zigbee sensor must show signs of life (battery and signal of its device count). Missing or silent sensors are reported.
- **Virtual keypad in the card** and **per-user permissions**: arm, disarm, zones, days and hours. A guest limited to the garage disarms only the garage.
- **Web app for guests and family** (until you have a keypad): a **personal link** plus **the user's PIN**, lockout after 5 wrong PINs, one-tap revoke, no Home Assistant account needed. It uses your external URL (e.g. Nabu Casa), so it is always HTTPS.
- **Cameras with person detection** (e.g. Reolink): the **photo arrives immediately**. With an **AI Task** entity (Google Gemini, OpenAI or local Ollama) the siren starts **only if the AI confirms a person**; if the AI does not answer within a few seconds the siren starts anyway. Doors and windows never depend on the AI.
- **Notifications**: arm/disarm, entry, and a **critical** alarm notification on iPhone with *Disarm* / *Stop siren* buttons (Face ID required).
- After a Home Assistant restart the alarm stays as it was.

Services: `alarm_settings`, `alarm_set_sensor`, `alarm_remove_sensor`, `alarm_set_camera`, `alarm_remove_camera`, `alarm_discover_sensors`, `alarm_patrol`, `alarm_set_user`, `alarm_create_link`, `alarm_revoke_link`, `alarm_silence`. Arm and disarm use the standard `alarm_control_panel` services with `code`; without a PIN only automations and Home Assistant admins can use them.

## ❓ FAQ

**Do I need an automation to read the keypad?** No. Since 1.3 the integration listens to the MQTT topic itself. An old "validate access" automation is no longer needed and can be removed.

**Where are users stored? Do I lose them when I update or reinstall?** In `/config/rfid_access_control/<keypad>.json`. Updates and removing the integration keep that file, and it is included in Home Assistant backups.

**Forgot the admin or operator PIN?** On the PIN screen tap *I forgot the PIN*: a 6-digit code arrives as a notification on the phone linked to your Home Assistant (administrator) account, valid 10 minutes (5 tries). With it you choose the new PIN; users and cards stay. Services: `pin_reset_request` and `pin_reset_confirm`.

**Can I see the PINs in the states or the logs?** No. The sensor only exposes `has_pin`, `admin_pin_set` and `operator_pin_set`.

**Other keypads?** It is built and tested for the KEPZB-110. Other Zigbee2MQTT keypads that send `action` and `action_code` may work – please open an issue with your model.

**Coming from 1.2.x?** Remove the old `/local/rfid-access-control-card.js` resource and the old automation. Users, PINs and tags are kept.

## 🌍 Languages

The card and the messages are available in **English**, **Italiano** and **Deutsch**. The card follows the language of your Home Assistant profile (the first part of the code: `de-DE` becomes `de`), and falls back to English for any other language.

To force a language, use the card editor (*Language*) or the YAML option:

```yaml
type: custom:rfid-access-control-card
entity: sensor.rfid_users_front_door
language: de   # en, it, de, or auto (default)
```

**Adding a language** (a pull request is welcome):

1. In `custom_components/rfid_access_control/www/rfid-access-control-card.js`, copy the `en` block of `RFID_I18N` into a new block named after the language code (for example `fr`), and translate every value. Keep the keys and the `{placeholders}` as they are.
2. Add the code to `RFID_LANGS` in the same file and to the editor's language list.
3. Copy `translations/en.json` to `translations/<code>.json` and translate it. The `exceptions` section carries the error messages.
4. Run the tests (`python -m unittest discover -s tests`): they check that all languages have the same keys.
5. Open the pull request.

## 🧪 Beta versions

Test versions are **GitHub pre-releases** of this repository (e.g. `v1.3.2-beta.1`). In HACS open RFID Access Control → ⋮ → enable **beta (pre-release) versions** for this repository. You can always go back to the latest stable version the same way.

## ❤️ Support

If RFID Access Control keeps your door in order, **please give the repo a ⭐** – it helps other Home Assistant users find it.

Bug or idea? [Open an issue](https://github.com/EdisonACDC/rfid-access-control/issues). 

## ☕ Support the project

RFID Access Control is free and built in my spare time. If it keeps your door safe and you want to say thanks, you can buy me a coffee – and a ⭐ on GitHub helps too!

<a href="https://ko-fi.com/edisonacdc"><img src="https://ko-fi.com/img/githubbutton_sm.svg" alt="Support me on Ko-fi"></a>

## 📄 License

[MIT](LICENSE) © EdisonACDC
