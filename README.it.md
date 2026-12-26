<p align="center">
  <img src="https://raw.githubusercontent.com/EdisonACDC/rfid-access-control/main/icon.png" alt="RFID Access & Alarm" width="110" />
</p>

<h1 align="center">RFID Access & Alarm</h1>
<p align="center"><i>Prima si chiamava <b>RFID Access Control</b>: è cambiato solo il nome. Stesso repository, stessa installazione, niente da rifare.</i></p>

<p align="center">
  <b>Trasforma un tastierino Zigbee in un vero controllo accessi – e, se vuoi, in un sistema d'allarme – per Home Assistant.</b><br>
  PIN e tessere RFID per ogni persona, accessi temporanei, web app per famiglia e ospiti, allarme con zone, sensori,<br>
  telecamere, telefoni e orologi – tutto da una card comoda da usare col dito. Senza YAML.
</p>

<p align="center">
  <a href="https://github.com/EdisonACDC/rfid-access-control/releases"><img src="https://img.shields.io/github/v/release/EdisonACDC/rfid-access-control?style=flat-square" alt="Release"></a>
  <a href="https://hacs.xyz"><img src="https://img.shields.io/badge/HACS-Default-41BDF5?style=flat-square" alt="HACS"></a>
  <a href="https://github.com/EdisonACDC/rfid-access-control/actions/workflows/validate.yml"><img src="https://img.shields.io/github/actions/workflow/status/EdisonACDC/rfid-access-control/validate.yml?branch=main&label=HACS%20%26%20Hassfest&style=flat-square" alt="Validate"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/EdisonACDC/rfid-access-control?style=flat-square" alt="Licenza"></a>
  <a href="https://github.com/EdisonACDC/rfid-access-control/stargazers"><img src="https://img.shields.io/github/stars/EdisonACDC/rfid-access-control?style=flat-square" alt="Stelle"></a>
  <a href="https://ko-fi.com/edisonacdc"><img src="https://img.shields.io/badge/Ko--fi-Offrimi%20un%20caff%C3%A8-FF5E5B?style=flat-square&logo=ko-fi&logoColor=white" alt="Offrimi un caffè su Ko-fi"></a>
</p>

<p align="center">
  <a href="https://my.home-assistant.io/redirect/hacs_repository/?owner=EdisonACDC&repository=rfid-access-control&category=integration"><img src="https://my.home-assistant.io/badges/hacs_repository.svg" alt="Apri in HACS"></a>
  <a href="https://my.home-assistant.io/redirect/config_flow_start/?domain=rfid_access_control"><img src="https://my.home-assistant.io/badges/config_flow_start.svg" alt="Aggiungi integrazione"></a>
</p>

<p align="center"><a href="README.md">🇬🇧 English</a> · 🇮🇹 Italiano</p>

---

<p align="center">
  <img src="https://raw.githubusercontent.com/EdisonACDC/rfid-access-control/main/docs/images/demo.gif" alt="Demo: nuovo utente, accesso temporaneo, allarme coperchio, menu operatore" width="360" />
</p>

<p align="center">
  📘 <a href="docs/guida-it.md"><b>Guida passo passo</b></a> ·
  ▶️ <a href="https://github.com/EdisonACDC/rfid-access-control/raw/main/docs/video/tutorial-it.mp4"><b>Video della guida (2.0, 96 s)</b></a> ·
  <a href="https://github.com/EdisonACDC/rfid-access-control/raw/main/docs/video/demo-it.mp4">Video della 1.x (70 s)</a> ·
  <a href="docs/guide-en.md">English guide</a>
</p>

<sub>Nella guida, nelle demo e nei video persone, telefoni e codici sono inventati.</sub>

## ✨ Funzioni

- 👤 **Un codice per persona** – PIN (da 4 a 8 cifre) e/o tessera o portachiavi RFID, letti direttamente dal tastierino.
- ⏱️ **Accesso temporaneo** – valido dal/al giorno e/o per un numero di accessi. Ideale per pulizie, corrieri, ospiti.
- ⚡ **Il tastierino comanda le tue automazioni** – per ogni utente: avvia un'automazione o una scena, apri la serratura, il garage, accendi le luci, disattiva l'allarme, avvia uno script… e scegli **quale tasto** (🔓 🔒 🏠 🌙) attiva ogni azione.
- 🔐 **PIN protetti** – i PIN non compaiono mai negli stati o negli attributi. Il PIN di un utente si vede solo dopo aver digitato il PIN admin.
- 🚨 **Protezione coperchio** – se si apre il coperchio il tastierino si blocca (con un ritardo regolabile contro i falsi allarmi). Si sblocca con il PIN operatore.
- 🛠️ **Modalità installatore** – 15, 30 o 60 minuti per lavorare col coperchio aperto.
- 🆘 **Tasto SOS** – genera `rfid_emergency` e le azioni SOS globali, anche con il tastierino bloccato.
- 🔢 **Blocco contro i tentativi** – dopo 5 codici errati il tastierino si ferma per 60 secondi.
- 🏠 **Più tastierini** – trovali in Zigbee2MQTT e aggiungili dalla card; copia un utente da un tastierino all'altro.
- 🧪 **Prova un codice** – scopri di chi è un codice senza attivare niente.
- 📡 **Eventi e servizi** per le tue automazioni e notifiche.
- 🔑 **PIN dimenticato** – lo reimposti dalla card con un codice che arriva come notifica sul telefono (verifica a 2 fattori).

**Novità della 2.0** (facoltative, vedi [Modulo allarme](#-modulo-allarme)):

- 🚨 **Sistema d'allarme** con gli stessi utenti e PIN: zone, Fuori casa e Notte, inserimento subito o con ritardo (rotella fino a 5 minuti).
- 📱 **Web app** per famiglia e ospiti: link personale + PIN, solo le loro zone, giorni e orari, anche le loro azioni (apri garage…).
- 🧭 **Sensori e telecamere trovati da soli**, con foto immediata e conferma IA che è una persona.
- 🤖 **Telecamere senza falsi allarmi**: l'IA (per esempio Google Gemini) guarda 3 fotogrammi prima della sirena; per ogni telecamera scrivi *dove conta una persona* (es. "solo dentro il cancello"); **corriere o postino**: solo una notifica con la foto a tutti, niente sirena.
- 🪟 **Quando scatta l'allarme**: abbassa le tapparelle e accende le luci che scegli tu; al disinserimento rispegne solo quelle accese dall'allarme. Con fumo o gas le tapparelle non si abbassano (le finestre servono per uscire).
- ⌚ **Smartwatch**: pulsanti dell'allarme creati da soli (Fuori casa, Notte, Disinserisci e una zona per pulsante) da mettere sull'Apple Watch o su Wear OS, notifiche critiche anche al polso. Vedi [Allarme dallo smartwatch](#-allarme-dallo-smartwatch).
- ❓ **Aiuto nella card**: un pulsante *Aiuto · video* con un video breve per ogni sezione della configurazione.
- 🛡️ **Funzioni da centrale**: anti-rapina, esclusione dei sensori aperti, batteria scarica, promemoria, inserimento a orario, prova sensori, zone 24 ore, doppia conferma, bip d'ingresso e gong.

## 📸 Schermate

| Home | Utenti | Nuovo utente: come entra | Nuovo utente: cosa succede |
|:---:|:---:|:---:|:---:|
| <img src="https://raw.githubusercontent.com/EdisonACDC/rfid-access-control/main/docs/images/home.png" width="190"> | <img src="https://raw.githubusercontent.com/EdisonACDC/rfid-access-control/main/docs/images/users.png" width="190"> | <img src="https://raw.githubusercontent.com/EdisonACDC/rfid-access-control/main/docs/images/new-user-access.png" width="190"> | <img src="https://raw.githubusercontent.com/EdisonACDC/rfid-access-control/main/docs/images/new-user-actions.png" width="190"> |
| **Allarme coperchio** | **Menu operatore** | **Aggiungi tastierino** | |
| <img src="https://raw.githubusercontent.com/EdisonACDC/rfid-access-control/main/docs/images/tamper.png" width="190"> | <img src="https://raw.githubusercontent.com/EdisonACDC/rfid-access-control/main/docs/images/operator.png" width="190"> | <img src="https://raw.githubusercontent.com/EdisonACDC/rfid-access-control/main/docs/images/add-keypad.png" width="190"> | |
| **Allarme: inserimento** | **Conto alla rovescia** | **Sensori e zone** | **Web app** |
| <img src="docs/guide/it/arm.png" width="190"> | <img src="docs/guide/it/arming.png" width="190"> | <img src="docs/guide/it/sensors.png" width="190"> | <img src="docs/guide/it/webapp.png" width="190"> |
| **Telefoni e orologi** | **Funzioni della centrale** | **Permessi d'allarme** | **PIN dimenticato** |
| <img src="docs/guide/it/phones.png" width="190"> | <img src="docs/guide/it/opts.png" width="190"> | <img src="docs/guide/it/alarmuser.png" width="190"> | <img src="docs/guide/it/code.png" width="190"> |

## ✅ Cosa serve

- Home Assistant **2026.3** o più recente
- **Zigbee2MQTT** con l'integrazione MQTT configurata in Home Assistant
- Un tastierino **Develco / frient KEPZB-110** (PIN + RFID)

## 📦 Installazione

### Con HACS (consigliato)

RFID Access & Alarm è nello **store ufficiale di HACS**.

1. Apri **HACS** e cerca **RFID Access & Alarm**, oppure premi il pulsante:

   <a href="https://my.home-assistant.io/redirect/hacs_repository/?owner=EdisonACDC&repository=rfid-access-control&category=integration"><img src="https://my.home-assistant.io/badges/hacs_repository.svg" alt="Apri in HACS"></a>
2. Premi **Scarica** e **riavvia Home Assistant**.

<sub>Non compare ancora? In HACS apri ⋮ → **Aggiorna le informazioni** e cerca di nuovo.</sub>

<p><img src="https://raw.githubusercontent.com/EdisonACDC/rfid-access-control/main/docs/images/install-hacs.png" alt="RFID Access & Alarm in HACS" width="560"></p>

### Manuale

Copia la cartella `custom_components/rfid_access_control/` in `config/custom_components/` e riavvia Home Assistant.

## ⚙️ Configurazione

1. **Impostazioni → Dispositivi e servizi → Aggiungi integrazione → RFID Access & Alarm** (oppure il pulsante).

   <a href="https://my.home-assistant.io/redirect/config_flow_start/?domain=rfid_access_control"><img src="https://my.home-assistant.io/badges/config_flow_start.svg" alt="Aggiungi integrazione"></a>
2. Scrivi l'**ID del tastierino** (es. `portoncino`) e il suo **topic Zigbee2MQTT** (es. `zigbee2mqtt/tastierino_portoncino`).

   <img src="https://raw.githubusercontent.com/EdisonACDC/rfid-access-control/main/docs/images/install-config.png" alt="Configurazione dell'integrazione" width="460">
3. Aggiungi la card a una dashboard. Si registra da sola, non c'è niente da copiare:

   ```yaml
   type: custom:rfid-access-control-card
   entity: sensor.rfid_users_portoncino
   title: Controllo Accessi
   lock_timeout: 5
   ```
4. Apri la card: la prima volta chiede di scegliere il **PIN admin** (gestisce gli utenti) e il **PIN operatore** (sblocco coperchio, modalità installatore, prove). Non esistono PIN di default.
5. **Gestisci utenti → Nuovo utente**: nome, PIN e/o tessera, poi cosa deve succedere. Fatto: il codice funziona subito.

**Altri tastierini:** card → *Menu operatore* → *Aggiungi tastierino*. La card mostra i tastierini trovati in Zigbee2MQTT.

**Opzioni** (Impostazioni → Dispositivi e servizi → RFID Access & Alarm → Configura): topic MQTT e ritardo del coperchio (0–60 s, predefinito 3 s).

| Opzione della card | Obbligatoria | Predefinito | Descrizione |
|--------------------|--------------|-------------|-------------|
| `entity` | sì | – | Il sensore del tastierino (`sensor.rfid_users_<id>`) |
| `title` | no | Controllo Accessi | Titolo della card |
| `lock_timeout` | no | 5 | Minuti prima che la card si blocchi di nuovo |

Se la risorsa non viene registrata (dashboard in modalità YAML), aggiungila in **Impostazioni → Dashboard → Risorse**: `/rfid_access_control/rfid-access-control-card.js`, tipo **Modulo JavaScript**.

## 🔄 Come funziona

1. Qualcuno digita un codice (o avvicina una tessera) e preme un tasto. L'integrazione lo riceve via MQTT: **non serve nessuna automazione**.
2. Lo stesso codice ripetuto entro 2 secondi viene ignorato.
3. Il codice viene abbinato a un utente e controllato: attivo, nel periodo valido, con accessi rimasti.
4. Partono le azioni dell'utente per **quel** tasto.
5. 5 codici errati → tastierino bloccato per 60 secondi.
6. Coperchio aperto oltre il ritardo → tastierino bloccato finché non lo sblocca il PIN operatore (dalla card, o sul tastierino: PIN operatore + *Arma tutto*).

## 📡 Eventi

| Evento | Quando | Dati principali |
|--------|--------|-----------------|
| `rfid_access_granted` | Accesso riuscito | `user_id`, `user_name`, `keypad_action`, `device_id` |
| `rfid_access_denied` | Accesso negato | `reason`: `unknown_code`, `tamper_lock`, `locked_out`; `device_id` |
| `rfid_emergency` | Tasto SOS | `device_id`, `user_id`, `user_name` (vuoti senza un codice valido) |
| `rfid_tamper_detected` | Coperchio aperto (sempre) | `device_id` |
| `rfid_tamper_locked` | Coperchio aperto oltre il ritardo | `device_id` |
| `rfid_tamper_unlocked` | Sbloccato dopo il coperchio | `device_id`, `source` |
| `rfid_installer_mode` | Modalità installatore accesa/spenta | `device_id`, `active`, `minutes` |
| `rfid_user_added` / `rfid_user_removed` | Utente aggiunto / rimosso | `user_id`, `device_id` |
| `rfid_alarm_state` | L'allarme cambia stato (modulo allarme) | `state`, `active_zones`, `changed_by`, `device_id` |
| `rfid_alarm_triggered` | L'allarme scatta | `reason`, `source`, `device_id` |
| `rfid_alarm_new_sensor` | Trovato un sensore o una telecamera nuovi | `entity_id`, `name`, `device_id` |
| `rfid_alarm_duress` | Usato il codice anti-rapina | `user_id`, `user_name`, `source`, `device_id` |

Esempio – una notifica sul telefono quando entra qualcuno:

```yaml
triggers:
  - trigger: event
    event_type: rfid_access_granted
actions:
  - action: notify.mobile_app_mio_telefono
    data:
      message: "È entrato {{ trigger.event.data.user_name }}"
```

## 🧰 Servizi

| Servizio | Descrizione |
|----------|-------------|
| `rfid_access_control.add_user` | Aggiunge un utente (PIN e/o tessera, accesso temporaneo facoltativo) |
| `rfid_access_control.update_user` | Aggiorna un utente (PIN o tessera vuoti = invariati) |
| `rfid_access_control.remove_user` | Rimuove un utente |
| `rfid_access_control.add_action` / `remove_action` | Aggiunge / rimuove un'azione, con il suo tasto |
| `rfid_access_control.validate_access` | Verifica PIN o tessera ed esegue le azioni |
| `rfid_access_control.list_users` | Elenca gli utenti |
| `rfid_access_control.set_admin_pin` / `set_operator_pin` | Imposta o cambia il PIN admin / operatore |
| `rfid_access_control.pin_reset_request` / `pin_reset_confirm` | PIN dimenticato: codice sul telefono dell'amministratore, poi nuovo PIN |
| `rfid_access_control.verify_admin_pin` / `verify_operator_pin` | Verifica un PIN (`valid`, `locked_out`, `not_set`) |
| `rfid_access_control.clear_tamper_lock` | Sblocca dopo il coperchio (PIN operatore) |
| `rfid_access_control.set_installer_mode` | Modalità installatore da 0 a 60 minuti (PIN operatore) |
| `rfid_access_control.test_access_code` | Di chi è un codice, senza azioni (PIN operatore) |
| `rfid_access_control.get_user_pin` | Il PIN di un utente (PIN admin) |
| `rfid_access_control.add_sos_action` / `remove_sos_action` | Azioni SOS globali |
| `rfid_access_control.copy_user` | Copia un utente su un altro tastierino (PIN admin di destinazione) |
| `rfid_access_control.discover_keypads` | Tastierini trovati in Zigbee2MQTT |
| `rfid_access_control.read_card` | Aspetta la prossima tessera sul tastierino e la restituisce solo nella risposta (`timeout`, predefinito 20 s) |

I servizi di gestione (utenti, azioni, cambio e recupero PIN, `get_user_pin`, `copy_user`, `clear_tamper_lock`, `set_installer_mode`, `test_access_code`, `read_card`, `discover_keypads`) sono **solo per gli amministratori di Home Assistant**. Le azioni possono usare automazioni, scene, script, serrature, luci, interruttori, tapparelle, allarmi e sirene. Il resto (per esempio le notifiche) si può mettere in uno script.

Con più tastierini si passa `device_id`; la card lo fa da sola.

## 🚨 Modulo allarme

> ### ⚠️ Esclusione di responsabilità
> Il modulo allarme **non è un sistema d'allarme certificato** (per esempio secondo EN 50131 / norme CEI 79) e **non sostituisce** un impianto d'allarme professionale.
> Funziona solo se funzionano Home Assistant, la rete di casa, Zigbee2MQTT, i sensori e le loro batterie, la corrente, internet e i servizi di notifica (Apple, Google, Nabu Casa, il servizio IA scelto). Se uno di questi si ferma, l'allarme può **non intervenire**, **non avvisare** o **scattare per errore**.
> Il software è fornito **"così com'è", senza garanzie** di alcun tipo (licenza MIT). **L'autore e chi contribuisce al progetto non si assumono alcuna responsabilità** per mancati interventi, mancate notifiche, falsi allarmi, intrusioni, furti, danni a cose o persone, o altre conseguenze del suo uso.
> Chi lo attiva lo fa **a proprio rischio** e deve accettarlo nelle opzioni dell'integrazione. Per una protezione affidabile e assicurabile rivolgiti a un installatore qualificato; questo modulo può affiancarlo, non sostituirlo.

Dalla 2.0 RFID Access & Alarm può fare anche da **sistema d'allarme**, con gli stessi utenti e gli stessi PIN. È **facoltativo**: si accende per ogni tastierino in *Impostazioni → Dispositivi e servizi → RFID Access & Alarm → Configura → Modulo allarme*, accettando l'esclusione di responsabilità. Spento, l'integrazione resta identica alla 1.4.

**Serve anche senza tastierino.** Puoi aggiungere un "tastierino" con un topic MQTT che ancora non esiste (es. `zigbee2mqtt/tastierino_casa`): utenti, allarme e web app funzionano subito e il tastierino vero si aggiunge quando arriva.

📘 Tutti i passaggi con le schermate sono nella **[guida passo passo](docs/guida-it.md)** e nel **[video](https://github.com/EdisonACDC/rfid-access-control/raw/main/docs/video/tutorial-it.mp4)**.

### Inserire e disinserire
- **Pannello d'allarme** `alarm_control_panel.allarme_<tastierino>` con le modalità **Fuori casa** e **Notte**, tempo di uscita (60 s) e di ingresso (30 s) di base.
- **Inserimento subito o con ritardo**: toccando Inserisci (card o web app) si sceglie *Inserisci subito* oppure un ritardo con la rotella, da 0:15 a **5:00 minuti**. La barra rossa (arancione per la Notte) conta il tempo. A inserimento avvenuto arriva **"Allarme inserito"** ai telefoni di chi l'ha inserito.
- **Si inserisce senza PIN, si disinserisce con il PIN** (card, web app, tastierino). Senza PIN possono disinserire solo le automazioni e gli amministratori di Home Assistant.
- **Zone** (di base Garage, Piano terra, Esterno; si rinominano e se ne creano di nuove). La Notte inserisce solo le zone scelte. Si può inserire o disinserire anche una zona sola.
- **Ferma sirena**: spegne la sirena e l'allarme resta inserito; un altro sensore la fa ripartire.
- Dopo un riavvio di Home Assistant l'allarme resta com'era (e risuona se era scattato da poco).

### Sensori, zone e telecamere
- **Sensori trovati da soli**: ogni `binary_sensor` porta, finestra o movimento (per esempio Sonoff Zigbee) compare nella card come "nuovo sensore" e si aggiunge a una zona con un tocco. Per ognuno: ritardo d'ingresso, anche di notte, doppia conferma (volumetrici), sempre attivo 24 ore.
- **Scatta anche chiudendo**: una finestra rimasta aperta all'inserimento non fa scattare nulla, ma se ad allarme inserito **cambia stato** l'allarme scatta.
- **Ronda dei sensori**: ogni 30 minuti e a ogni inserimento controlla che ogni sensore abbia dato segni di vita, con batteria e segnale. Un sensore che non risponde per più di 2 minuti, muto da troppe ore o con la batteria scarica viene segnalato subito, anche ad allarme spento.
- **Telecamere con persona** (per esempio Reolink): appena la telecamera vede una persona arriva **subito la foto**, poi una serie di scatti. Con un'entità **AI Task** (Google Gemini, OpenAI o Ollama in locale) la sirena parte **solo se l'IA conferma una persona**; se l'IA non risponde entro qualche secondo parte lo stesso. Porte e finestre non passano mai dall'IA.
- **Sirene**: anche quella del rilevatore di fumo come sirena interna (tono "intrusione"; tono "incendio" per le zone 24 ore di fumo e gas).

### ⌚ Telefoni e orologi
- In *Sensori e zone → Telefoni e orologi* compaiono da soli tutti i dispositivi con l'app Home Assistant: telefono od orologio, di chi è, se riceve le notifiche. Un tocco su **Attiva notifiche**, e **Prova** per controllare che arrivino. Lo stesso telefono registrato più volte compare una volta sola.
- Quando si collega un **telefono o orologio nuovo** arriva la notifica *"Nuovo orologio trovato: vuoi che riceva le notifiche dell'allarme?"* con il pulsante **Aggiungi**, sul dispositivo nuovo stesso e sui telefoni che ricevono già l'allarme.
- **Apple Watch**: non ha un canale suo, riceve quello che arriva al suo iPhone (anche i pulsanti *Disinserisci* e *Ferma sirena*). **Galaxy Watch / Wear OS**: ha un canale suo e si attiva come un telefono.
- **Pulsanti dell'allarme (automatici)**: l'integrazione crea da sola l'area **Allarme** con i pulsanti *Fuori casa*, *Notte*, *Disinserisci*, *Ferma sirena* e uno per ogni zona, sempre aggiornati. Sull'Apple Watch aggiungi una volta l'area *Allarme* (app Home Assistant sull'iPhone → *Impostazioni → Apple Watch → Configurazione*). Funzionano senza PIN per gli amministratori e per gli utenti di Home Assistant collegati a un utente dell'allarme (stesso telefono per le notifiche o stesso nome), con i loro permessi. Dettagli nella [guida](docs/guida-it.md#13-pulsanti-sullo-smartwatch).
- **Pagina per lo smartwatch** (la più semplice): nei permessi d'allarme dell'utente, con **Crea link**, sotto il link della web app compare anche il **link per lo smartwatch**. Mandalo a te stesso con Messaggi e toccalo sull'Apple Watch (su Wear OS aprilo nel browser dell'orologio). È una pagina mini senza JavaScript: *Inserisci Fuori casa*, *Notte*, *Disinserisci tutto* e un pulsante per ogni zona, sempre aggiornati (una zona nuova compare subito). Serve il PIN dell'utente; con *Ricorda su questo orologio* lo chiede solo la prima volta (30 giorni). Smette di valere se revochi o rifai il link o se cambia il PIN. Chi ha già un link deve fare *Nuovo link* per avere anche quello dell'orologio.
- **Pulsanti sull'orologio**: crea tre script e aggiungili nell'app Home Assistant sul telefono (*Impostazioni → Apple Watch*, oppure *Impostazioni → Wear OS → Preferiti* e il riquadro *Scorciatoie*).

```yaml
script:
  allarme_inserisci_fuori_casa:
    alias: "Allarme: inserisci Fuori casa"
    icon: mdi:shield-lock
    sequence:
      - action: rfid_access_control.alarm_zones
        data: {device_id: casa, action: arm, mode: away}
  allarme_inserisci_notte:
    alias: "Allarme: inserisci Notte"
    icon: mdi:shield-moon
    sequence:
      - action: rfid_access_control.alarm_zones
        data: {device_id: casa, action: arm, mode: night}
  allarme_ferma_sirena:
    alias: "Allarme: ferma sirena"
    icon: mdi:volume-off
    sequence:
      - action: rfid_access_control.alarm_stop_siren
        data: {device_id: casa}
```

### ⌚ Allarme dallo smartwatch

**Esempio:** Luca esce di casa, guarda l'Apple Watch, apre l'app Home Assistant → cartella *Allarme* → tocca **Fuori casa**. Parte il conto alla rovescia e quando l'allarme è inserito gli vibra il polso. La sera tocca **Garage** per inserire solo il garage. Rientrando, prima che suoni, tocca **Disinserisci**.

1. Aggiorna e riavvia: l'integrazione crea da sola l'area **Allarme** con i pulsanti *Fuori casa*, *Notte*, *Disinserisci*, *Ferma sirena* e **uno per ogni zona**. Zone nuove, rinominate o tolte: i pulsanti seguono da soli.
2. Sull'iPhone: app Home Assistant → *Impostazioni → Apple Watch → Configurazione → + Aggiungi elemento* → scheda **Area** → **Allarme** → *Salva*. (Se *Allarme* non compare, chiudi e riapri l'app. In alternativa: *Aggiungi cartella* "Allarme" e dentro i pulsanti dalla scheda *Entità*.)
3. Sull'orologio apri Home Assistant e tocca *Ricarica*.

**Wear OS / Galaxy Watch**: aggiungi i pulsanti al riquadro *Scorciatoie* o ai *Preferiti*; c'è anche la **pagina per lo smartwatch** (nei permessi d'allarme: *Link per lo smartwatch*), che si apre nel browser dell'orologio.

**Chi li può usare senza PIN** (telefono e orologio sono già bloccati con il loro codice): gli amministratori di Home Assistant; gli utenti semplici **collegati** al loro utente dell'allarme (uno dei loro telefoni riceve le notifiche di quell'utente, oppure stesso nome), con le sue zone, giorni e orari. Gli **ospiti** usano la web app. Nel registro eventi resta scritto chi l'ha fatto.

### 📱 Web app per famiglia e ospiti
- Ogni utente riceve un **link personale** da aprire sul telefono (*utente → Allarme → Crea link*; il link si vede una volta sola). Il link da solo non basta: serve anche **il suo PIN**. Blocco dopo 5 errori, revoca con un tocco, nessun account di Home Assistant per l'ospite.
- L'utente vede solo **le sue zone**, nei **suoi giorni e orari**, e le sue **azioni** (es. *Apri garage*), come sul tastierino. Barra con il conto alla rovescia, inserimento con ritardo, *Ferma sirena*, ultimi eventi.
- Passa dall'indirizzo esterno di Home Assistant (Nabu Casa o URL esterno), quindi è sempre in HTTPS e funziona anche fuori casa.

### 🛡️ Funzioni da centrale
Si accendono in *Sensori e zone → Funzioni della centrale* (PIN admin). Tutte spente di base.
- **Codice anti-rapina**: il PIN con l'ultima cifra +1 (2580 → 2581) disinserisce come sempre, ma manda di nascosto un avviso **critico** a tutti gli altri telefoni dell'allarme (non a quelli di chi è minacciato) e l'evento `rfid_alarm_duress`. Non compare nel registro. Vale da card, web app, pannello e tastierino.
- **Sensori aperti o che non rispondono**: il popup d'inserimento li elenca con **Escludi** (solo per questo inserimento). Con *Non inserire con sensori aperti o guasti* l'allarme non si inserisce finché non sono chiusi o esclusi, come una centrale vera.
- **Batteria scarica** sotto la percentuale scelta (20% di base).
- **Promemoria**: se tutte le persone scelte escono e l'allarme è spento arriva una notifica con **Inserisci Fuori casa**. **Inserimento a orario** (es. Notte alle 23:30, giorni a scelta), solo se l'allarme è spento.
- **Prova sensori**: per 30 minuti apri e chiudi porte e finestre, ogni sensore si spunta e la sirena non suona.
- **Zone 24 ore**: allagamento, fumo, gas, pulsante di panico scattano anche con l'allarme spento.
- **Doppia conferma** per i volumetrici: il primo movimento manda solo un avviso, scatta al secondo entro 2 minuti (impostabile).
- **Bip d'ingresso e gong** sulle sirene scelte (devono supportare durata o volume).

### 🔔 Notifiche
Inserimento ("Paolo ha avviato l'inserimento… si attiva tra 2:00 min") e inserimento avvenuto, disinserimento ("Disinserito da Mario (web app)"), ingresso, allarme con notifica **critica** su iPhone (suona anche in silenzioso) con foto e pulsanti *Disinserisci* / *Ferma sirena* (chiedono Face ID), sensore che non risponde e che torna, telefono nuovo trovato.

### Configurazione rapida
Si fa tutto dalla card; da un'automazione o dagli Strumenti per sviluppatori:

```yaml
action: rfid_access_control.alarm_settings
data:
  exit_delay: 60
  entry_delay: 30
  sirens: [siren.sirena_interna, siren.sirena_esterna]
  notify: [notify.mobile_app_telefono_luca, notify.mobile_app_telefono_sara]
  ai_task_entity: ai_task.google_ai_task   # facoltativo
```

| Servizio | Descrizione |
|----------|-------------|
| `alarm_settings` | Ritardi, sirene, luci, telefoni, zone della notte, IA, ronda e funzioni della centrale |
| `alarm_zones` | Inserisce o disinserisce tutto o alcune zone (`action`, `mode`, `zones`, `delay` 0–300 s, `bypass`, `force`, `code`) |
| `alarm_arm_preview` | Sensori aperti o che non rispondono prima di inserire |
| `alarm_stop_siren` / `alarm_silence` | Ferma le sirene (l'allarme resta inserito) |
| `alarm_set_sensor` / `alarm_remove_sensor` | Aggiunge o modifica un sensore (zona, tipo, ritardo, scatta chiudendo, notte, doppia conferma, 24 ore) |
| `alarm_discover_sensors` / `alarm_discover_cameras` | Sensori e telecamere non ancora nell'allarme |
| `alarm_set_camera` / `alarm_remove_camera` | Telecamera con sensore persona |
| `alarm_zone_save` / `alarm_zone_remove` | Crea, rinomina o toglie una zona |
| `alarm_set_user` | Permessi d'allarme: inserire, disinserire, zone, giorni, orari, telefoni dell'utente |
| `alarm_create_link` / `alarm_revoke_link` | Link personale della web app (si vede solo alla creazione) |
| `alarm_phone` | Telefoni e orologi: `on`, `off`, `test`, `refresh` |
| `alarm_test` | Prova sensori (`start` / `stop`) |
| `alarm_patrol` | Fa la ronda subito |
| `keypad_press` | Tastierino virtuale: come digitare un codice sul tastierino Zigbee |

Inserimento e disinserimento funzionano anche con i servizi standard (`alarm_control_panel.alarm_arm_away` con `code`).

## ❓ Domande frequenti

**Serve un'automazione per leggere il tastierino?** No. Dalla 1.3 l'integrazione ascolta da sola il topic MQTT. Una vecchia automazione "valida accesso" non serve più e si può eliminare.

**Dove sono salvati gli utenti? Li perdo aggiornando o reinstallando?** In `/config/rfid_access_control/<tastierino>.json`. Gli aggiornamenti e la rimozione dell'integrazione non toccano quel file, che finisce anche nei backup di Home Assistant.

**Ho dimenticato il PIN admin o operatore?** Nella schermata del PIN tocca *Ho dimenticato il PIN*: sul telefono collegato al tuo account di Home Assistant (amministratore) arriva una notifica con un codice di 6 cifre, valido 10 minuti (massimo 5 tentativi). Con il codice scegli il nuovo PIN; utenti e tessere restano. Servizi: `pin_reset_request` e `pin_reset_confirm`.

**I PIN si vedono negli stati o nei log?** No. Il sensore espone solo `has_pin`, `admin_pin_set` e `operator_pin_set`.

**Altri tastierini?** È fatta e provata per il KEPZB-110. Altri tastierini Zigbee2MQTT che mandano `action` e `action_code` potrebbero funzionare: apri una segnalazione con il tuo modello.

**Arrivi dalla 1.2.x?** Togli la vecchia risorsa `/local/rfid-access-control-card.js` e la vecchia automazione. Utenti, PIN e tessere restano.

## 🌍 Lingue

La card, la web app, le notifiche e i messaggi sono disponibili in **inglese**, **italiano** e **tedesco**. La card segue la lingua del profilo di Home Assistant; la web app, le notifiche e i nomi delle zone di partenza seguono la lingua impostata in Home Assistant (*Impostazioni → Sistema → Generale*). Conta solo la parte prima del trattino (`de-DE` diventa `de`), e per le altre lingue si usa l'inglese.

Per forzare una lingua usa l'editor della card (*Lingua*) oppure l'opzione YAML:

```yaml
type: custom:rfid-access-control-card
entity: sensor.rfid_users_portoncino
language: it   # en, it, de, oppure auto (predefinito)
```

**Aggiungere una lingua** (benvenuta una pull request):

1. In `custom_components/rfid_access_control/www/rfid-access-control-card.js` copia il blocco `en` di `RFID_I18N` in un nuovo blocco con il codice della lingua (per esempio `fr`) e traduci ogni valore. Lascia invariate le chiavi e i `{segnaposto}`.
2. Aggiungi il codice a `RFID_LANGS` nello stesso file e alla lista delle lingue dell'editor.
3. Copia `translations/en.json` in `translations/<codice>.json` e traducilo. La sezione `exceptions` contiene i messaggi di errore.
4. Esegui i test (`python -m unittest discover -s tests`): controllano che tutte le lingue abbiano le stesse chiavi.
5. Apri la pull request.

## 🧪 Versioni beta

Le versioni di prova sono **pre-release GitHub** di questo repository (es. `v2.1.0b1`). In HACS apri RFID Access & Alarm → ⋮ → attiva le **versioni beta (preliminari)** per questo repository. Allo stesso modo puoi sempre tornare all'ultima stabile.

## 💾 I tuoi dati

Utenti, PIN e configurazione dell'allarme stanno in `/config/rfid_access_control/<nome>.json` e gli aggiornamenti non li toccano. Accanto c'è `<nome>.backup.json`, una copia aggiornata a ogni salvataggio: se il file si rovina, o se torni per sbaglio a una versione 1.x (che non conosce l'allarme e cancella quella parte), reinstallando la 2.x la configurazione torna da sola e l'allarme riparte **disinserito**. La copia contiene gli stessi PIN del file principale: non condividerla.

## ❤️ Supporto

Se RFID Access & Alarm ti è utile, **lascia una ⭐ al repository**: aiuta altri utenti di Home Assistant a trovarlo.

Un problema o un'idea? [Apri una segnalazione](https://github.com/EdisonACDC/rfid-access-control/issues). 

## ☕ Supporta il progetto

RFID Access & Alarm è gratuito e lo sviluppo nel tempo libero. Se ti è utile e vuoi dire grazie, puoi offrirmi un caffè – e anche una ⭐ su GitHub aiuta tanto!

<a href="https://ko-fi.com/edisonacdc"><img src="https://ko-fi.com/img/githubbutton_sm.svg" alt="Offrimi un caffè su Ko-fi"></a>

## 📄 Licenza

[MIT](LICENSE) © EdisonACDC
