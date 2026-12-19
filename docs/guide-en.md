# 📘 Step-by-step guide – RFID Access & Alarm 2.0

<p align="center">🇬🇧 English · <a href="guida-it.md">🇮🇹 Italiano</a> · <a href="../README.md">⬅️ Back to the README</a></p>

▶️ **Guide video:** [tutorial-en.mp4](https://github.com/EdisonACDC/rfid-access-control/raw/main/docs/video/tutorial-en.mp4) (about 1½ minutes) · [Video in italiano](https://github.com/EdisonACDC/rfid-access-control/raw/main/docs/video/tutorial-it.mp4)

❓ **In the card** there is also the **Help · videos** button: 7 short videos, one per section (first steps, users, rights and web app, sensors and phones, arming and panel, smartwatch, forgotten PIN). It opens on the video of the screen you are on.

<sub>People, phones, sensors and codes in this guide and video are made up.</sub>

---

## Contents

1. [What you need](#1-what-you-need)
2. [Installation](#2-installation)
3. [First start: admin PIN and operator PIN](#3-first-start-admin-pin-and-operator-pin)
4. [Users: PINs, tags and temporary access](#4-users-pins-tags-and-temporary-access)
5. [What the code does (actions)](#5-what-the-code-does-actions)
6. [Turning on the alarm module](#6-turning-on-the-alarm-module)
7. [Sensors, zones and cameras](#7-sensors-zones-and-cameras)
8. [Phones and watches](#8-phones-and-watches)
9. [Alarm rights and the web app](#9-alarm-rights-and-the-web-app)
10. [Arming and disarming](#10-arming-and-disarming)
11. [When the alarm goes off](#11-when-the-alarm-goes-off)
12. [Panel features](#12-panel-features)
13. [Buttons on the smartwatch](#13-buttons-on-the-smartwatch)
14. [Forgotten PIN](#14-forgotten-pin)
15. [Sensor test and regular checks](#15-sensor-test-and-regular-checks)
16. [If something is wrong](#16-if-something-is-wrong)

> ⚠️ **The alarm module is not a certified alarm system** and does not replace a professional installation. It is provided "as is", without warranty: the author accepts no liability for missed interventions, missed notifications, false alarms or damage. Details in the [README](../README.md#-alarm-module).

---

## 1. What you need

- **Home Assistant 2026.3** or newer.
- **Zigbee2MQTT** with the MQTT integration set up.
- A **Develco / frient KEPZB-110** keypad (PIN + RFID). *The alarm module and the web app also work without it:* you can start without a keypad and add it later.
- For notifications: the **Home Assistant app** (Companion) on the phone.
- For the alarm: door/window/motion sensors (e.g. Sonoff Zigbee), one or more sirens; optionally cameras with person detection (e.g. Reolink) and an **AI Task** entity (Google Gemini, OpenAI or Ollama).

## 2. Installation

1. **HACS** → search **RFID Access & Alarm** → **Download** → **restart Home Assistant**.
2. **Settings → Devices & services → Add integration → RFID Access & Alarm**.
3. Type the **keypad ID** (e.g. `home`) and its **Zigbee2MQTT topic** (e.g. `zigbee2mqtt/home_keypad`). The topic may not exist yet.
4. Add the card to a dashboard:

   ```yaml
   type: custom:rfid-access-control-card
   entity: sensor.rfid_users_home
   ```

## 3. First start: admin PIN and operator PIN

<img src="guide/en/home.png" width="300" align="right" alt="Card home">

The first time, the card asks for two PINs (4 to 8 digits, different from each other):

- **Admin PIN**: manages users, rights, sensors and settings.
- **Operator PIN**: unlock after an open cover, installer mode, testing a code.

There are no default PINs. The home screen shows alarm state, zones, latest events and keypad state at a glance.

<br clear="right">

## 4. Users: PINs, tags and temporary access

<img src="guide/en/newuser.png" width="300" align="right" alt="New user">

**Manage users → New user**, three steps:

1. **Who**: the name.
2. **How they enter**: a PIN and/or an RFID tag. With *Read tag from the keypad* you just hold the tag to it.
3. **What happens**: the actions (see point 5).

**Temporary access**: for guests, cleaners, couriers. Valid *from … to …* and/or for a **number of uses**. When it ends, the code stops working on its own.

<br clear="right">

## 5. What the code does (actions)

<img src="guide/en/users.png" width="300" align="right" alt="User actions">

For every user choose what happens when they type their code: open a lock, the garage, switch on lights, start a scene or a script… and **which keypad key** starts it (🔓 disarm, 🔒 arm, 🏠 home, 🌙 night, or any key).

The code works **at once**, no automation needed.

<br clear="right">

## 6. Turning on the alarm module

*Settings → Devices & services → RFID Access & Alarm → your keypad → Configure (⚙️)*:

1. tick **Alarm module**;
2. tick **"I have read and accept: this is not a certified alarm"** (required);
3. **Submit**.

The **Alarm** block appears in the card and Home Assistant gets the panel `alarm_control_panel.allarme_<keypad>`.

## 7. Sensors, zones and cameras

<img src="guide/en/sensors.png" width="300" align="right" alt="Sensors and zones">

Card → **Sensors and zones** (admin PIN):

- **Zones**: three to start with (Garage, Piano terra = ground floor, Esterno = outside; the screenshots show them translated). Rename them as you like or add new ones. The **Night** button chooses which zones the Night mode arms.
- **Sensors found on their own**: doors, windows and motion sensors show up as "new sensor": one tap puts them in a zone. For each one choose *entry delay* (the door you come in by), *also at night*, *double check* (motion) or *always on (24 h)* (flood, smoke, panic).
- **Cameras** with a person sensor are found on their own. On detection the photo arrives at once; with an AI Task entity the AI confirms it is a person before the siren sounds.
- **Sirens, lights, phones, times** (exit 60 s, entry 30 s by default) are set with the `alarm_settings` service or from the card screens.

<br clear="right">

## 8. Phones and watches

<img src="guide/en/phones.png" width="300" align="right" alt="Phones and watches">

**Sensors and zones → Phones and watches** lists every device with the Home Assistant app on its own: phone or watch, whose it is, whether it gets alarm notifications.

- **Turn on notifications**: the device gets the alarm messages.
- **Test**: sends a test notification.
- **Apple Watch**: "follows the iPhone", it gets everything from its iPhone, no need to add it.
- **Galaxy Watch / Wear OS**: own channel, turned on like a phone.
- **New device**: a *"New watch found"* notification arrives with an **Add** button, on the device itself and on the alarm phones.

<br clear="right">

## 9. Alarm rights and the web app

<img src="guide/en/alarmuser.png" width="300" align="right" alt="Alarm rights">

Open a user → **Alarm**:

- **Can arm** / **Can disarm**.
- **Zones**: none chosen = all. A guest limited to the *Garage* disarms only the garage.
- **Days and hours** when the rights apply.
- **Phones of this user**: they get "Alarm armed" when the user arms with a delay.
- **Web app**: **Create link**. The link is shown only once: send it to the user (e.g. by WhatsApp). *Revoke* turns it off at once.

<br clear="right">

<img src="guide/en/webapp.png" width="300" align="right" alt="Web app">

**The web app** opens on the phone without a Home Assistant account. The link alone is not enough: the user's **PIN** is needed too (5 mistakes = lock). The user sees only their zones and, if they have them, their **actions** (e.g. *Open garage*). It goes through Home Assistant's external address (Nabu Casa or external URL), so it also works away from home. The web app speaks the language of Home Assistant (English, Italian or German).

<br clear="right">

## 10. Arming and disarming

<img src="guide/en/arm.png" width="300" align="right" alt="Arming with a delay">

Tap **Away**, **Night** or *Arm* on a zone. The popup opens:

- **Arm now**: no exit time.
- **Wheel**: a delay from 0:15 to **5:00 minutes**, then *Arm in …*.
- **Check before arming**: open doors or windows and sensors that don't answer. With **Bypass** the sensor stays off for this arming only.

<br clear="right">

<img src="guide/en/arming.png" width="300" align="right" alt="Countdown">

During the exit time the **red bar** (orange for Night) counts down. When the alarm is armed, **"Alarm armed"** reaches the phone of whoever armed it.

**Disarming** always needs the PIN: from the card, the web app or the keypad. Without a PIN only automations and Home Assistant administrators can do it.

<br clear="right">

## 11. When the alarm goes off

<img src="guide/en/armed.png" width="300" align="right" alt="Alarm armed">

- A door with entry delay sends **"Alarm: entry – disarm within 30 s"**.
- If nobody disarms, or a sensor without delay trips: **sirens**, lights, a **critical notification** (it rings even on silent) with camera **photos** and the *Disarm* / *Stop siren* buttons.
- **Stop siren** silences the siren but **the alarm stays armed**: another sensor starts it again.
- Everything goes to **Latest events**, with the time.
- After a Home Assistant restart the alarm stays as it was.

<br clear="right">

## 12. Panel features

<img src="guide/en/opts.png" width="300" align="right" alt="Panel features">

**Sensors and zones → Panel features** (all off by default):

- **Duress code**: your PIN with the last digit +1 (e.g. 2580 → 2581) disarms as usual but silently alerts the other phones.
- **Do not arm with open or faulty sensors**: like a real panel, they must be closed or bypassed.
- **Reminder when everybody leaves**: a notification with *Arm Away*.
- **Scheduled arming**: e.g. Night at 23:30 on the chosen days.
- **Entry beep** and **chime** on the chosen sirens.
- **Double check** for motion sensors and **low battery** below the chosen percentage.

<br clear="right">

## 13. Buttons on the smartwatch

### The alarm buttons (automatic, recommended)

With the alarm module on, the integration creates by itself the **Alarm** device in the **Alarm** area, with the buttons **Away**, **Night**, **Disarm**, **Stop siren** and **one per zone** (arms the zone if it is off, disarms it if it is armed; the icon shows whether it is armed). Add, rename or remove a zone and its button follows by itself.

**On the Apple Watch** (Home Assistant app on the iPhone → *Settings → Apple Watch → Configuration → + Add item*): add the **Alarm area** (so new zones show up by themselves) or the single buttons as *Entities*; put them in a folder if you like. Then *Reload* on the watch. With old app versions that only have *Scripts* and *Scenes*, use the scripts below. **On Wear OS**: *Shortcuts* tile or *Favorites* with the buttons.

Who can use them, without a PIN (phone and watch are already locked with their own code):
- Home Assistant **administrators** and automations;
- **simple** Home Assistant users **linked** to an alarm user: one of their phones receives that user's notifications (*Alarm rights → notifications*), or they have the same name. That user's rights, zones, days and hours apply;
- **guests** have no Home Assistant: they use the web app.

The event log records who did it. The same buttons also work in iPhone widgets, CarPlay and the dashboard.

### The smartwatch page (no scripts)

In the user's alarm rights tap **Create link** (or *New link*): under the web app link you get **⌚ Smartwatch link** with *Copy*. Send it to yourself with **Messages** and tap it on the Apple Watch; on Galaxy Watch / Wear OS open it in the watch browser.

- Big buttons: **Arm Away**, **Arm Night**, **Disarm all** and one per zone (*Garage · arm* / *Garage · disarm*).
- The zones are always the current ones: create a new one and it shows up at once.
- It needs the user's PIN. With **Remember on this watch** it asks only the first time, for 30 days; then the page refreshes itself every 15 seconds. *Forget this watch* removes it.
- The user's rights, zones, days and hours apply, the lock after 5 mistakes and the duress code (with it the watch remembers nothing).
- It stops working if you revoke or renew the link, if the PIN changes or if the user is turned off.

### Or with scripts

Create three scripts (*Settings → Automations & scenes → Scripts*, or YAML):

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

- **Apple Watch**: Home Assistant app on the iPhone → *Settings → Apple Watch* (older versions: *Actions*) → add the three scripts.
- **Galaxy Watch / Wear OS**: Home Assistant app on the phone → *Settings → Wear OS → Favorites*, or the *Shortcuts* tile on the watch.

With scripts there is no disarm on purpose (without a PIN it is less safe): to disarm from the watch use the smartwatch page, which asks for the PIN.

## 14. Forgotten PIN

<img src="guide/en/forgot.png" width="300" align="right" alt="Forgotten PIN">

On the PIN screen tap **I forgot the admin PIN** (or *operator*):

1. **Send the code to my phone**: a notification with a **6-digit** code arrives on the phone linked to your Home Assistant account (administrators only). The card tells you which devices got it.
2. Go back to the card (it resumes here on its own, even after a reload) and **paste** or type the code: valid **10 minutes**, once, 5 tries at most.
3. Choose the **new PIN** twice. Users and tags stay.

<img src="guide/en/code.png" width="300" alt="Code from the phone">

<br clear="right">

## 15. Sensor test and regular checks

- **Sensor test** (in *Sensors and zones*): for 30 minutes open and close doors and windows; each sensor turns *✓ answered* and the siren stays silent. Do it after every new sensor and now and then.
- **Patrol**: every 30 minutes and at every arming the system checks that each sensor is alive. A sensor silent for 3 hours, unavailable for more than 2 minutes or with a low battery is reported, also with the alarm off.
- Recommended in **Zigbee2MQTT**: turn on *Availability* and *Last seen*, so a sleeping sensor is found sooner.

## 16. If something is wrong

| Problem | What to do |
|---|---|
| No Alarm block in the card | Turn on the Alarm module in the options (point 6). |
| The web app link does not open away from home | You need an external address: Nabu Casa or *External URL* in *Settings → System → Network*. |
| "Create link" gives an error | The user needs a PIN. |
| No notification arrives | *Phones and watches → Test*. Check that the Home Assistant app on the phone may send notifications. |
| The forgotten-PIN code does not arrive | It goes to the devices of the account the card is open with: the card lists them. Open the card from the app on your phone. |
| A sensor shows "unavailable" | Battery, distance from the Zigbee coordinator, repeaters. After a restart it comes back on its own in a few seconds. |

---

A problem or an idea? [Open an issue](https://github.com/EdisonACDC/rfid-access-control/issues).

☕ If the project helps you, leave a ⭐ and [buy me a coffee on Ko-fi](https://ko-fi.com/edisonacdc).
