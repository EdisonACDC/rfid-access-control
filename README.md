<p align="center">
  <img src="https://raw.githubusercontent.com/EdisonACDC/rfid-access-control/main/icon.png" alt="RFID Access & Alarm" width="110" />
</p>

<h1 align="center">RFID Access & Alarm</h1>
<p align="center"><i>Formerly <b>RFID Access Control</b>: only the name changed. Same repository, same installation, nothing to redo.</i></p>

<p align="center">
  <b>Turn a Zigbee keypad into a real access-control system – and, if you want, an alarm system – for Home Assistant.</b><br>
  PIN codes and RFID tags per person, temporary access, a web app for family and guests, an alarm with zones,<br>
  sensors, cameras, phones and watches – managed from one touch-friendly card. No YAML.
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
  📘 <a href="docs/guide-en.md"><b>Step-by-step guide</b></a> ·
  ▶️ <a href="https://github.com/EdisonACDC/rfid-access-control/raw/main/docs/video/tutorial-en.mp4"><b>Guide video (2.0, 96 s)</b></a> ·
  <a href="https://github.com/EdisonACDC/rfid-access-control/raw/main/docs/video/demo-en.mp4">1.x video (70 s)</a> ·
  <a href="docs/guida-it.md">Guida in italiano</a>
</p>

<sub>The guide, demos and videos use made-up people, phones and codes.</sub>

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
- 🔑 **Forgotten PIN** – reset it from the card with a code that arrives as a notification on your phone (2-factor check).

**New in 2.0** (optional, see [Alarm module](#-alarm-module)):

- 🚨 **Alarm system** with the same users and PINs: zones, Away and Night, arm now or with a delay (wheel up to 5 minutes).
- 📱 **Web app** for family and guests: personal link + PIN, only their zones, days and hours, also their actions (open garage…).
- 🧭 **Sensors and cameras found on their own**, with an instant photo and AI check that it is a person.
- 🤖 **Cameras without false alarms**: the AI (e.g. Google Gemini) looks at 3 frames before the siren; for each camera write *where a person counts* (e.g. "only inside the gate"); **courier or postman**: just a notification with the photo to everyone, no siren.
- 🪟 **When the alarm goes off**: closes the covers and turns on the lights you choose; when disarmed it turns off only the lights it turned on. With smoke or gas the covers stay up (windows are needed to get out).
- ⌚ **Smartwatch**: alarm buttons created by themselves (Away, Night, Disarm and one button per zone) to put on the Apple Watch or Wear OS, critical notifications on the wrist too. See [Alarm from the smartwatch](#-alarm-from-the-smartwatch).
- ❓ **Help in the card**: a *Help · videos* button with a short video for each configuration section.
- 🛡️ **Panel features**: duress code, bypass of open sensors, low battery, reminders, scheduled arming, sensor test, 24-hour zones, double knock, entry beep and chime.

## 📸 Screenshots

| Home | Users | New user: how they get in | New user: what happens |
|:---:|:---:|:---:|:---:|
| <img src="https://raw.githubusercontent.com/EdisonACDC/rfid-access-control/main/docs/images/home.png" width="190"> | <img src="https://raw.githubusercontent.com/EdisonACDC/rfid-access-control/main/docs/images/users.png" width="190"> | <img src="https://raw.githubusercontent.com/EdisonACDC/rfid-access-control/main/docs/images/new-user-access.png" width="190"> | <img src="https://raw.githubusercontent.com/EdisonACDC/rfid-access-control/main/docs/images/new-user-actions.png" width="190"> |
| **Tamper alarm** | **Operator menu** | **Add a keypad** | |
| <img src="https://raw.githubusercontent.com/EdisonACDC/rfid-access-control/main/docs/images/tamper.png" width="190"> | <img src="https://raw.githubusercontent.com/EdisonACDC/rfid-access-control/main/docs/images/operator.png" width="190"> | <img src="https://raw.githubusercontent.com/EdisonACDC/rfid-access-control/main/docs/images/add-keypad.png" width="190"> | |
| **Alarm: arming** | **Countdown** | **Sensors and zones** | **Web app** |
| <img src="docs/guide/en/arm.png" width="190"> | <img src="docs/guide/en/arming.png" width="190"> | <img src="docs/guide/en/sensors.png" width="190"> | <img src="docs/guide/en/webapp.png" width="190"> |
| **Phones and watches** | **Panel features** | **Alarm rights** | **Forgotten PIN** |
| <img src="docs/guide/en/phones.png" width="190"> | <img src="docs/guide/en/opts.png" width="190"> | <img src="docs/guide/en/alarmuser.png" width="190"> | <img src="docs/guide/en/code.png" width="190"> |

## ✅ Requirements

- Home Assistant **2026.3** or newer
- **Zigbee2MQTT** with the MQTT integration set up in Home Assistant
- A **Develco / frient KEPZB-110** keypad (PIN + RFID)

## 📦 Installation

### With HACS (recommended)

RFID Access & Alarm is in the **default HACS store**.

1. Open **HACS**, search for **RFID Access & Alarm** – or click the button:

   <a href="https://my.home-assistant.io/redirect/hacs_repository/?owner=EdisonACDC&repository=rfid-access-control&category=integration"><img src="https://my.home-assistant.io/badges/hacs_repository.svg" alt="Open in HACS"></a>
2. Click **Download** and **restart Home Assistant**.

<sub>Not showing up yet? In HACS open ⋮ → **Update information**, then search again.</sub>

<p><img src="https://raw.githubusercontent.com/EdisonACDC/rfid-access-control/main/docs/images/install-hacs.png" alt="RFID Access & Alarm in HACS" width="560"></p>

### Manual

Copy `custom_components/rfid_access_control/` into `config/custom_components/` and restart Home Assistant.

## ⚙️ Setup

1. **Settings → Devices & services → Add integration → RFID Access & Alarm** (or use the button).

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

**Options** (Settings → Devices & services → RFID Access & Alarm → Configure): MQTT topic and tamper delay (0–60 s, default 3 s).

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
| `rfid_alarm_state` | The alarm changes state (alarm module) | `state`, `active_zones`, `changed_by`, `device_id` |
| `rfid_alarm_triggered` | The alarm goes off | `reason`, `source`, `device_id` |
| `rfid_alarm_new_sensor` | A new sensor or camera was found | `entity_id`, `name`, `device_id` |
| `rfid_alarm_duress` | The duress code was used | `user_id`, `user_name`, `source`, `device_id` |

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
| `rfid_access_control.pin_reset_request` / `pin_reset_confirm` | Forgotten PIN: code on the administrator's phone, then the new PIN |
| `rfid_access_control.verify_admin_pin` / `verify_operator_pin` | Check a PIN (`valid`, `locked_out`, `not_set`) |
| `rfid_access_control.clear_tamper_lock` | Unlock after tamper (operator PIN) |
| `rfid_access_control.set_installer_mode` | Installer mode for 0–60 minutes (operator PIN) |
| `rfid_access_control.test_access_code` | Whose code is it – nothing is triggered (operator PIN) |
| `rfid_access_control.get_user_pin` | A user's PIN (admin PIN) |
| `rfid_access_control.add_sos_action` / `remove_sos_action` | Global SOS actions |
| `rfid_access_control.copy_user` | Copy a user to another keypad (admin PIN of the target) |
| `rfid_access_control.discover_keypads` | Keypads found in Zigbee2MQTT |
| `rfid_access_control.read_card` | Wait for the next RFID tag on the keypad and return it in the response only (`timeout`, default 20 s) |

Management services (users, actions, PIN changes and resets, `get_user_pin`, `copy_user`, `clear_tamper_lock`, `set_installer_mode`, `test_access_code`, `read_card`, `discover_keypads`) are **for Home Assistant administrators only**. Actions can use automations, scenes, scripts, locks, lights, switches, covers, alarm panels and sirens. Anything else (e.g. notifications) can be wrapped in a script.

With several keypads, pass `device_id`; the card does it for you.

## 🚨 Alarm module

> ### ⚠️ Disclaimer
> The alarm module is **not a certified alarm system** (for example to EN 50131) and **does not replace** a professional alarm installation.
> It only works while Home Assistant, the home network, Zigbee2MQTT, the sensors and their batteries, power, internet and the notification services (Apple, Google, Nabu Casa, the chosen AI service) all work. If any of them stops, the alarm may **not react**, **not notify** or **go off by mistake**.
> The software is provided **"as is", without warranty** of any kind (MIT license). **The author and contributors accept no liability** for missed interventions, missed notifications, false alarms, intrusions, theft, damage to property or people, or any other consequence of its use.
> Turning it on is **at your own risk** and must be accepted in the integration options. For reliable, insurable protection use a qualified installer; this module can sit beside it, not replace it.

From 2.0 RFID Access & Alarm can also be an **alarm system**, with the same users and PINs. It is **optional**: turn it on per keypad in *Settings → Devices & services → RFID Access & Alarm → Configure → Alarm module*, accepting the disclaimer. Off, the integration stays identical to 1.4.

**It works without a keypad too.** Add a "keypad" with an MQTT topic that does not exist yet (e.g. `zigbee2mqtt/home_keypad`): users, alarm and web app work at once and the real keypad is added when it arrives.

📘 Every step with screenshots is in the **[step-by-step guide](docs/guide-en.md)** and the **[video](https://github.com/EdisonACDC/rfid-access-control/raw/main/docs/video/tutorial-en.mp4)**.

### Arming and disarming
- **Alarm panel** `alarm_control_panel.allarme_<keypad>` with **Away** and **Night**, exit (60 s) and entry (30 s) delay by default.
- **Arm now or with a delay**: tapping Arm (card or web app) offers *Arm now* or a delay on a wheel, from 0:15 to **5:00 minutes**. The red bar (orange for Night) counts down. Once armed, **"Alarm armed"** goes to the phones of whoever armed it.
- **Arming needs no PIN, disarming does** (card, web app, keypad). Without a PIN only automations and Home Assistant administrators can disarm.
- **Zones** (by default Garage, Piano terra, Esterno; rename them and add your own). Night arms only the chosen zones. A single zone can be armed or disarmed too.
- **Stop siren**: silences the siren and the alarm stays armed; another sensor starts it again.
- After a Home Assistant restart the alarm stays as it was (and sounds again if it had just gone off).

### Sensors, zones and cameras
- **Sensors found on their own**: every door, window or motion `binary_sensor` (e.g. Sonoff Zigbee) shows up as a "new sensor" and joins a zone with one tap. For each: entry delay, also at night, double knock (motion), always on 24 h.
- **Trips on close too**: a window left open when arming does nothing, but if it **changes state** while armed the alarm goes off.
- **Sensor patrol**: every 30 minutes and at every arming each sensor must show signs of life, with battery and signal. A sensor unavailable for more than 2 minutes, silent for too many hours or with a low battery is reported at once, also with the alarm off.
- **Cameras with person detection** (e.g. Reolink): as soon as the camera sees a person the **photo arrives at once**, then a series of shots. With an **AI Task** entity (Google Gemini, OpenAI or local Ollama) the siren sounds **only if the AI confirms a person**; if the AI does not answer within a few seconds it sounds anyway. Doors and windows never go through the AI.
- **Sirens**: the smoke detector's siren can be the indoor siren ("burglar" tone; "fire" tone for smoke and gas 24-hour zones).

### ⌚ Phones and watches
- *Sensors and zones → Phones and watches* lists every device with the Home Assistant app on its own: phone or watch, whose it is, whether it gets the notifications. One tap on **Turn on notifications**, and **Test** to check they arrive. The same phone registered several times shows once.
- When a **new phone or watch** is linked, a notification *"New watch found: should it get the alarm notifications?"* arrives with an **Add** button, on the new device itself and on the phones that already get the alarm.
- **Apple Watch**: no own channel, it gets what reaches its iPhone (also the *Disarm* and *Stop siren* buttons). **Galaxy Watch / Wear OS**: own channel, turned on like a phone.
- **Alarm buttons (automatic)**: the integration creates by itself the **Alarm** area with *Away*, *Night*, *Disarm*, *Stop siren* and one button per zone, always up to date. On the Apple Watch add the *Alarm* area once (Home Assistant app on the iPhone → *Settings → Apple Watch → Configuration*). They work without a PIN for administrators and for Home Assistant users linked to an alarm user (same phone for notifications or same name), with that user's rights. Details in the [guide](docs/guide-en.md#13-buttons-on-the-smartwatch).
- **Smartwatch page** (the simplest): in the user's alarm rights, **Create link** now also shows a **smartwatch link** under the web app link. Send it to yourself with Messages and tap it on the Apple Watch (on Wear OS open it in the watch browser). It is a mini page without JavaScript: *Arm Away*, *Night*, *Disarm all* and one button per zone, always up to date (a new zone shows up at once). It needs the user's PIN; with *Remember on this watch* it asks only the first time (30 days). It stops working if you revoke or renew the link or if the PIN changes. Users who already have a link need *New link* to also get the watch one.
- **Buttons on the watch**: create three scripts and add them in the Home Assistant app on the phone (*Settings → Apple Watch*, or *Settings → Wear OS → Favorites* and the *Shortcuts* tile).

```yaml
script:
  alarm_arm_away:
    alias: "Alarm: arm Away"
    icon: mdi:shield-lock
    sequence:
      - action: rfid_access_control.alarm_zones
        data: {device_id: home, action: arm, mode: away}
  alarm_arm_night:
    alias: "Alarm: arm Night"
    icon: mdi:shield-moon
    sequence:
      - action: rfid_access_control.alarm_zones
        data: {device_id: home, action: arm, mode: night}
  alarm_stop_siren:
    alias: "Alarm: stop siren"
    icon: mdi:volume-off
    sequence:
      - action: rfid_access_control.alarm_stop_siren
        data: {device_id: home}
```

### ⌚ Alarm from the smartwatch

**Example:** Luca leaves home, looks at his Apple Watch, opens the Home Assistant app → *Alarm* folder → taps **Away**. The countdown starts and his wrist buzzes when the alarm is armed. In the evening he taps **Garage** to arm only the garage. Coming home, before it sounds, he taps **Disarm**.

1. Update and restart: the integration creates by itself the **Alarm** area with *Away*, *Night*, *Disarm*, *Stop siren* and **one button per zone**. New, renamed or removed zones: the buttons follow by themselves.
2. On the iPhone: Home Assistant app → *Settings → Apple Watch → Configuration → + Add item* → **Area** tab → **Alarm** → *Save*. (If *Alarm* is not there, close and reopen the app. Or: *Add folder* "Alarm" with the buttons from the *Entities* tab.)
3. On the watch open Home Assistant and tap *Reload*.

**Wear OS / Galaxy Watch**: add the buttons to the *Shortcuts* tile or *Favorites*; there is also the **smartwatch page** (in the alarm rights: *Smartwatch link*), which opens in the watch browser.

**Who can use them without a PIN** (phone and watch are already locked with their own code): Home Assistant administrators; simple users **linked** to their alarm user (one of their phones receives that user's notifications, or same name), with that user's zones, days and hours. **Guests** use the web app. The event log records who did it.

### 📱 Web app for family and guests
- Every user gets a **personal link** to open on the phone (*user → Alarm → Create link*; shown only once). The link alone is not enough: **their PIN** is needed too. Lock after 5 mistakes, revoke with one tap, no Home Assistant account for the guest.
- The user sees only **their zones**, on **their days and hours**, and **their actions** (e.g. *Open garage*), like on the keypad. Countdown bar, arming with a delay, *Stop siren*, latest events. The page speaks the language of Home Assistant (English, Italian or German).
- It goes through Home Assistant's external address (Nabu Casa or external URL), so it is always HTTPS and works away from home.

### 🛡️ Panel features
Turned on in *Sensors and zones → Panel features* (admin PIN). All off by default.
- **Duress code**: your PIN with the last digit +1 (2580 → 2581) disarms as usual but silently sends a **critical** alert to the other alarm phones (not to the threatened user's) and the `rfid_alarm_duress` event. Not shown in the log. Works from card, web app, panel and keypad.
- **Open or unresponsive sensors**: the arming popup lists them with **Bypass** (this arming only). With *Do not arm with open or faulty sensors* the alarm will not arm until they are closed or bypassed, like a real panel.
- **Low battery** below the chosen percentage (20% by default).
- **Reminder** when all chosen people have left and the alarm is off, with an **Arm Away** button. **Scheduled arming** (e.g. Night at 23:30, chosen days), only if the alarm is off.
- **Sensor test**: for 30 minutes every sensor you open is ticked off and the siren stays silent.
- **24-hour zones**: flood, smoke, gas, panic button trigger even when disarmed.
- **Double knock** for motion sensors: the first motion only notifies, the second within 2 minutes (configurable) triggers.
- **Entry beep and chime** on chosen sirens (they need duration or volume support).

### 🔔 Notifications
Arming started and alarm armed, disarming ("Disarmed by Mario (web app)"), entry, alarm with a **critical** iPhone notification (rings even on silent) with photos and *Disarm* / *Stop siren* buttons (they ask for Face ID), sensor not answering and back again, new phone found. Notifications follow the language of Home Assistant (English, Italian or German).

### Quick setup
Everything can be done from the card; from an automation or Developer tools:

```yaml
action: rfid_access_control.alarm_settings
data:
  exit_delay: 60
  entry_delay: 30
  sirens: [siren.indoor_siren, siren.outdoor_siren]
  notify: [notify.mobile_app_luca_phone, notify.mobile_app_sara_phone]
  ai_task_entity: ai_task.google_ai_task   # optional
```

| Service | Description |
|---------|-------------|
| `alarm_settings` | Delays, sirens, lights, phones, night zones, AI, patrol and panel features |
| `alarm_zones` | Arm or disarm everything or some zones (`action`, `mode`, `zones`, `delay` 0–300 s, `bypass`, `force`, `code`) |
| `alarm_arm_preview` | Open or unresponsive sensors before arming |
| `alarm_stop_siren` / `alarm_silence` | Stop the sirens (the alarm stays armed) |
| `alarm_set_sensor` / `alarm_remove_sensor` | Add or change a sensor (zone, type, delay, trips on close, night, double knock, 24 h) |
| `alarm_discover_sensors` / `alarm_discover_cameras` | Sensors and cameras not yet in the alarm |
| `alarm_set_camera` / `alarm_remove_camera` | Camera with a person sensor |
| `alarm_zone_save` / `alarm_zone_remove` | Create, rename or remove a zone |
| `alarm_set_user` | Alarm rights: arm, disarm, zones, days, hours, the user's phones |
| `alarm_create_link` / `alarm_revoke_link` | Personal web app link (shown only when created) |
| `alarm_phone` | Phones and watches: `on`, `off`, `test`, `refresh` |
| `alarm_test` | Sensor test (`start` / `stop`) |
| `alarm_patrol` | Run the patrol now |
| `keypad_press` | Virtual keypad: like typing a code on the Zigbee keypad |

Arming and disarming also work with the standard services (`alarm_control_panel.alarm_arm_away` with `code`).

## ❓ FAQ

**Do I need an automation to read the keypad?** No. Since 1.3 the integration listens to the MQTT topic itself. An old "validate access" automation is no longer needed and can be removed.

**Where are users stored? Do I lose them when I update or reinstall?** In `/config/rfid_access_control/<keypad>.json`. Updates and removing the integration keep that file, and it is included in Home Assistant backups.

**Forgot the admin or operator PIN?** On the PIN screen tap *I forgot the PIN*: a 6-digit code arrives as a notification on the phone linked to your Home Assistant (administrator) account, valid 10 minutes (5 tries). With it you choose the new PIN; users and cards stay. Services: `pin_reset_request` and `pin_reset_confirm`.

**Can I see the PINs in the states or the logs?** No. The sensor only exposes `has_pin`, `admin_pin_set` and `operator_pin_set`.

**Other keypads?** It is built and tested for the KEPZB-110. Other Zigbee2MQTT keypads that send `action` and `action_code` may work – please open an issue with your model.

**Coming from 1.2.x?** Remove the old `/local/rfid-access-control-card.js` resource and the old automation. Users, PINs and tags are kept.

## 🌍 Languages

The card, the web app, the notifications and the messages are available in **English**, **Italiano** and **Deutsch**. The card follows the language of your Home Assistant profile; the web app, the notifications and the starting zone names follow the language set in Home Assistant (*Settings → System → General*). Only the first part of the code counts (`de-DE` becomes `de`), and any other language falls back to English.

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

Test versions are **GitHub pre-releases** of this repository (e.g. `v2.1.0b1`). In HACS open RFID Access & Alarm → ⋮ → enable **beta (pre-release) versions** for this repository. You can always go back to the latest stable version the same way.

## 💾 Your data

Users, PINs and the alarm configuration live in `/config/rfid_access_control/<name>.json` and updates do not touch them. Next to it, `<name>.backup.json` is a copy refreshed on every save: if the file gets damaged, or you go back to a 1.x version by mistake (it does not know the alarm and drops that part), reinstalling 2.x brings the configuration back by itself and the alarm starts **disarmed**. The copy holds the same PINs as the main file: do not share it.

## ❤️ Support

If RFID Access & Alarm keeps your door in order, **please give the repo a ⭐** – it helps other Home Assistant users find it.

Bug or idea? [Open an issue](https://github.com/EdisonACDC/rfid-access-control/issues). 

## ☕ Support the project

RFID Access & Alarm is free and built in my spare time. If it keeps your door safe and you want to say thanks, you can buy me a coffee – and a ⭐ on GitHub helps too!

<a href="https://ko-fi.com/edisonacdc"><img src="https://ko-fi.com/img/githubbutton_sm.svg" alt="Support me on Ko-fi"></a>

## 📄 License

[MIT](LICENSE) © EdisonACDC
