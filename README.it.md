<p align="center">
  <img src="https://raw.githubusercontent.com/EdisonACDC/rfid-access-control/main/icon.png" alt="RFID Access Control" width="110" />
</p>

<h1 align="center">RFID Access Control</h1>

<p align="center">
  <b>Trasforma un tastierino Zigbee in un vero controllo accessi per Home Assistant.</b><br>
  PIN e tessere RFID per ogni persona, accessi temporanei per gli ospiti, protezione del coperchio e tasto SOS –<br>
  tutto da una card comoda da usare col dito. Senza YAML.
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
  ▶️ <a href="https://github.com/EdisonACDC/rfid-access-control/raw/main/docs/video/demo-it.mp4">Video completo in italiano (MP4, 70 s)</a> ·
  <a href="https://github.com/EdisonACDC/rfid-access-control/raw/main/docs/video/demo-en.mp4">English video</a>
</p>

<sub>Nella demo persone e codici sono inventati.</sub>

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

## 📸 Schermate

| Home | Utenti | Nuovo utente: come entra | Nuovo utente: cosa succede |
|:---:|:---:|:---:|:---:|
| <img src="https://raw.githubusercontent.com/EdisonACDC/rfid-access-control/main/docs/images/home.png" width="190"> | <img src="https://raw.githubusercontent.com/EdisonACDC/rfid-access-control/main/docs/images/users.png" width="190"> | <img src="https://raw.githubusercontent.com/EdisonACDC/rfid-access-control/main/docs/images/new-user-access.png" width="190"> | <img src="https://raw.githubusercontent.com/EdisonACDC/rfid-access-control/main/docs/images/new-user-actions.png" width="190"> |
| **Allarme coperchio** | **Menu operatore** | **Aggiungi tastierino** | |
| <img src="https://raw.githubusercontent.com/EdisonACDC/rfid-access-control/main/docs/images/tamper.png" width="190"> | <img src="https://raw.githubusercontent.com/EdisonACDC/rfid-access-control/main/docs/images/operator.png" width="190"> | <img src="https://raw.githubusercontent.com/EdisonACDC/rfid-access-control/main/docs/images/add-keypad.png" width="190"> | |

## ✅ Cosa serve

- Home Assistant **2026.3** o più recente
- **Zigbee2MQTT** con l'integrazione MQTT configurata in Home Assistant
- Un tastierino **Develco / frient KEPZB-110** (PIN + RFID)

## 📦 Installazione

### Con HACS (consigliato)

RFID Access Control è nello **store ufficiale di HACS**.

1. Apri **HACS** e cerca **RFID Access Control**, oppure premi il pulsante:

   <a href="https://my.home-assistant.io/redirect/hacs_repository/?owner=EdisonACDC&repository=rfid-access-control&category=integration"><img src="https://my.home-assistant.io/badges/hacs_repository.svg" alt="Apri in HACS"></a>
2. Premi **Scarica** e **riavvia Home Assistant**.

<sub>Non compare ancora? In HACS apri ⋮ → **Aggiorna le informazioni** e cerca di nuovo.</sub>

<p><img src="https://raw.githubusercontent.com/EdisonACDC/rfid-access-control/main/docs/images/install-hacs.png" alt="RFID Access Control in HACS" width="560"></p>

### Manuale

Copia la cartella `custom_components/rfid_access_control/` in `config/custom_components/` e riavvia Home Assistant.

## ⚙️ Configurazione

1. **Impostazioni → Dispositivi e servizi → Aggiungi integrazione → RFID Access Control** (oppure il pulsante).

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

**Opzioni** (Impostazioni → Dispositivi e servizi → RFID Access Control → Configura): topic MQTT e ritardo del coperchio (0–60 s, predefinito 3 s).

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
| `rfid_access_control.verify_admin_pin` / `verify_operator_pin` | Verifica un PIN (`valid`, `locked_out`, `not_set`) |
| `rfid_access_control.clear_tamper_lock` | Sblocca dopo il coperchio (PIN operatore) |
| `rfid_access_control.set_installer_mode` | Modalità installatore da 0 a 60 minuti (PIN operatore) |
| `rfid_access_control.test_access_code` | Di chi è un codice, senza azioni (PIN operatore) |
| `rfid_access_control.get_user_pin` | Il PIN di un utente (PIN admin) |
| `rfid_access_control.add_sos_action` / `remove_sos_action` | Azioni SOS globali |
| `rfid_access_control.copy_user` | Copia un utente su un altro tastierino (PIN admin di destinazione) |
| `rfid_access_control.discover_keypads` | Tastierini trovati in Zigbee2MQTT |
| `rfid_access_control.read_card` | Aspetta la prossima tessera sul tastierino e la restituisce solo nella risposta (`timeout`, predefinito 20 s) |

I servizi di gestione (utenti, azioni, cambio PIN, `get_user_pin`, `copy_user`, `clear_tamper_lock`, `set_installer_mode`, `test_access_code`, `read_card`, `discover_keypads`) sono **solo per gli amministratori di Home Assistant**. Le azioni possono usare automazioni, scene, script, serrature, luci, interruttori, tapparelle, allarmi e sirene. Il resto (per esempio le notifiche) si può mettere in uno script.

Con più tastierini si passa `device_id`; la card lo fa da sola.

## 🚨 Modulo allarme (2.0 beta)

> ### ⚠️ Esclusione di responsabilità
> Il modulo allarme **non è un sistema d'allarme certificato** (per esempio secondo EN 50131 / norme CEI 79) e **non sostituisce** un impianto d'allarme professionale.
> Funziona solo se funzionano Home Assistant, la rete di casa, Zigbee2MQTT, i sensori e le loro batterie, la corrente, internet e i servizi di notifica (Apple, Google, Nabu Casa, il servizio IA scelto). Se uno di questi si ferma, l'allarme può **non intervenire**, **non avvisare** o **scattare per errore**.
> Il software è fornito **"così com'è", senza garanzie** di alcun tipo (licenza MIT). **L'autore e chi contribuisce al progetto non si assumono alcuna responsabilità** per mancati interventi, mancate notifiche, falsi allarmi, intrusioni, furti, danni a cose o persone, o altre conseguenze del suo uso.
> Chi lo attiva lo fa **a proprio rischio** e deve accettarlo nelle opzioni dell'integrazione. Per una protezione affidabile e assicurabile rivolgiti a un installatore qualificato; questo modulo può affiancarlo, non sostituirlo.

Dalla 2.0 RFID Access Control può fare anche da **sistema d'allarme**, con gli stessi utenti e gli stessi PIN. È **facoltativo**: si accende per ogni tastierino in *Impostazioni → Dispositivi e servizi → RFID Access Control → Configura → Modulo allarme*, accettando l'esclusione di responsabilità. Spento, l'integrazione resta identica alla 1.4.

**Serve anche senza tastierino.** Puoi aggiungere un "tastierino" con un topic MQTT che ancora non esiste (es. `zigbee2mqtt/tastierino_casa`): utenti, allarme e web app funzionano subito e il tastierino vero si aggiunge quando arriva.

Cosa fa:

- **Pannello d'allarme** `alarm_control_panel.allarme_<tastierino>` con le modalità **Fuori casa** e **Notte**, tempo di uscita e tempo di ingresso.
- **Inserimento subito o con ritardo**: toccando Inserisci (nella card o nella web app) si sceglie *Inserisci subito* oppure un ritardo con la rotella, da 0:15 a **5:00 minuti**. Quando l'allarme si attiva arriva la notifica **"Allarme inserito"** ai telefoni di chi l'ha inserito (per gli utenti RFID: *Telefoni di questo utente* nei permessi; se non ne è scelto nessuno, a tutti i telefoni). Da un'automazione: `rfid_access_control.alarm_zones` con `action: arm` e `delay: 120`.

### ⌚ Telefoni e orologi (2.0.0b19)
- In *Sensori e zone → Telefoni e orologi* compaiono da soli tutti i dispositivi con l'app Home Assistant: telefono od orologio, di chi è, se riceve le notifiche. Un tocco su **Attiva notifiche**, e **Prova** per controllare che arrivino.
- Quando si collega un **telefono o orologio nuovo** arriva la notifica *"Nuovo orologio trovato: vuoi che riceva le notifiche dell'allarme?"* con il pulsante **Aggiungi**, sul dispositivo nuovo stesso e sui telefoni che ricevono già l'allarme.
- **Apple Watch**: non ha un canale suo, riceve quello che arriva al suo iPhone (anche i pulsanti *Disinserisci* e *Ferma sirena*). **Galaxy Watch / Wear OS**: ha un canale suo e si attiva come un telefono.
- **Pulsanti sull'orologio**: crea tre script (esempio sotto) e aggiungili nell'app Home Assistant sul telefono (*Impostazioni → Apple Watch*, oppure *Impostazioni → Wear OS → Preferiti* e il riquadro *Scorciatoie*).

```yaml
script:
  allarme_inserisci_fuori_casa:
    alias: "Allarme: inserisci Fuori casa"
    icon: mdi:shield-lock
    sequence:
      - action: rfid_access_control.alarm_zones
        data: {device_id: tastierino_casa, action: arm, mode: away}
  allarme_inserisci_notte:
    alias: "Allarme: inserisci Notte"
    icon: mdi:shield-moon
    sequence:
      - action: rfid_access_control.alarm_zones
        data: {device_id: tastierino_casa, action: arm, mode: night}
  allarme_ferma_sirena:
    alias: "Allarme: ferma sirena"
    icon: mdi:volume-off
    sequence:
      - action: rfid_access_control.alarm_stop_siren
        data: {device_id: tastierino_casa}
```
Servizio: `alarm_phone` (`on`, `off`, `test`, `refresh`).

### 🛡️ Funzioni da centrale (2.0.0b15)
Si attivano in *Sensori e zone → Funzioni della centrale* (PIN amministratore).
- **Codice anti-rapina**: il PIN con l'ultima cifra +1 (4711 → 4712) disinserisce come sempre, ma manda di nascosto un avviso **critico** a tutti gli altri telefoni dell'allarme (non a quelli di chi è minacciato) e l'evento `rfid_alarm_duress` per le automazioni. Non compare nel registro. Vale da card, web app, pannello e tastierino.
- **Sensori aperti o che non rispondono**: il popup d'inserimento li elenca con **Escludi** (solo per questo inserimento, tornano attivi al disinserimento). Con *Non inserire con sensori aperti o guasti* l'allarme non si inserisce finché non sono chiusi o esclusi, come una centrale vera. Servizio: `alarm_arm_preview`; in `alarm_zones` i campi `bypass` e `force`.
- **Batteria scarica**: la ronda segnala i sensori con la batteria sotto il 20% (impostabile).
- **Promemoria**: se tutte le persone scelte escono e l'allarme è spento arriva una notifica con **Inserisci Fuori casa**. **Inserimento a orario** (es. Notte alle 23:30, giorni a scelta): inserisce solo se l'allarme è spento.
- **Prova sensori**: per 30 minuti apri e chiudi porte e finestre, ogni sensore si spunta e la sirena non suona (`alarm_test`).
- **Zone 24 ore**: allagamento, fumo, gas, pulsante di panico (*Sempre attivo (24 ore)* sul sensore) scattano anche con l'allarme spento; per fumo e gas la sirena usa il tono incendio se c'è.
- **Doppia conferma** per i volumetrici: il primo movimento manda solo un avviso, scatta al secondo rilevamento entro 2 minuti (impostabile).
- **Bip d'ingresso e gong**: bip breve e piano ogni 5 s durante il tempo d'ingresso e un bip quando si apre una porta ad allarme spento, sulle sirene scelte (devono supportare durata o volume).
- **Zone** (predefinite: Garage, Piano terra, Esterno). La modalità Notte inserisce solo le zone scelte; i volumetrici di base valgono solo per Fuori casa.
- **Sensori trovati da soli**: ogni `binary_sensor` porta, finestra o movimento (per esempio Sonoff Zigbee) compare nella card come "nuovo sensore" e si aggiunge a una zona con un tocco.
- **Scatta anche chiudendo**: una finestra rimasta aperta all'inserimento non fa scattare nulla, ma se ad allarme inserito **cambia stato** (si chiude o si riapre) l'allarme scatta.
- **Ronda dei sensori**: ogni 30 minuti e a ogni inserimento controlla che ogni sensore Zigbee abbia dato segni di vita (anche batteria e segnale del suo dispositivo). Un sensore sparito o muto da troppe ore viene segnalato.
- **Tastierino virtuale nella card** e **permessi per utente**: chi può inserire, chi può disinserire, quali zone, quali giorni e orari. Un ospite limitato al garage disinserisce solo il garage, il resto della casa resta inserito.
- **Web app per ospiti e famiglia** (finché non c'è il tastierino): ogni utente riceve un **link personale** da aprire sul telefono. Il link da solo non basta: serve anche **il suo PIN**. Blocco dopo 5 errori, revoca con un tocco, nessun account di Home Assistant per l'ospite. Passa dall'indirizzo esterno (per esempio Nabu Casa), quindi è sempre in HTTPS.
- **Telecamere con persona** (per esempio Reolink): appena la telecamera vede una persona arriva **subito la foto** sul telefono. Se imposti un'entità **AI Task** (Google Gemini, OpenAI o Ollama in locale) l'IA guarda la foto e la sirena parte **solo se conferma una persona**; se l'IA non risponde entro qualche secondo la sirena parte lo stesso. Porte e finestre non passano mai dall'IA.
- **Notifiche**: inserimento e disinserimento ("Disinserito da Mario (web app)"), ingresso, allarme con notifica **critica** su iPhone e pulsanti *Disinserisci* / *Ferma sirena* (chiedono Face ID).
- Dopo un riavvio di Home Assistant l'allarme resta com'era.

Configurazione rapida (si fa tutto anche dalla card):

```yaml
action: rfid_access_control.alarm_settings
data:
  exit_delay: 60
  entry_delay: 30
  sirens: [siren.sirena_garage]
  notify: [notify.mobile_app_iphone_di_adrian]
  ai_task_entity: ai_task.google_ai_task   # facoltativo
```

| Servizio | Descrizione |
|----------|-------------|
| `alarm_settings` | Ritardi, sirene, luci, telefoni, zone della notte, IA, ronda |
| `alarm_set_sensor` / `alarm_remove_sensor` | Aggiunge o modifica un sensore (zona, tipo, ritardo, scatta chiudendo, notte) |
| `alarm_set_camera` / `alarm_remove_camera` | Telecamera con sensore persona |
| `alarm_discover_sensors` | Sensori porta/finestra/movimento non ancora nell'allarme |
| `alarm_patrol` | Fa la ronda subito |
| `alarm_set_user` | Permessi d'allarme di un utente: inserire, disinserire, zone, giorni, orari |
| `alarm_create_link` / `alarm_revoke_link` | Link personale della web app (si vede solo alla creazione) |
| `alarm_silence` | Ferma le sirene |

Inserimento e disinserimento usano i servizi standard (`alarm_control_panel.alarm_arm_away` con `code`). Senza PIN li possono usare solo le automazioni e gli amministratori di Home Assistant.

## ❓ Domande frequenti

**Serve un'automazione per leggere il tastierino?** No. Dalla 1.3 l'integrazione ascolta da sola il topic MQTT. Una vecchia automazione "valida accesso" non serve più e si può eliminare.

**Dove sono salvati gli utenti? Li perdo aggiornando o reinstallando?** In `/config/rfid_access_control/<tastierino>.json`. Gli aggiornamenti e la rimozione dell'integrazione non toccano quel file, che finisce anche nei backup di Home Assistant.

**Ho dimenticato il PIN admin o operatore?** Nella schermata del PIN tocca *Ho dimenticato il PIN*: sul telefono collegato al tuo account di Home Assistant (amministratore) arriva una notifica con un codice di 6 cifre, valido 10 minuti (massimo 5 tentativi). Con il codice scegli il nuovo PIN; utenti e tessere restano. Servizi: `pin_reset_request` e `pin_reset_confirm`.

**I PIN si vedono negli stati o nei log?** No. Il sensore espone solo `has_pin`, `admin_pin_set` e `operator_pin_set`.

**Altri tastierini?** È fatta e provata per il KEPZB-110. Altri tastierini Zigbee2MQTT che mandano `action` e `action_code` potrebbero funzionare: apri una segnalazione con il tuo modello.

**Arrivi dalla 1.2.x?** Togli la vecchia risorsa `/local/rfid-access-control-card.js` e la vecchia automazione. Utenti, PIN e tessere restano.

## 🌍 Lingue

La card e i messaggi sono disponibili in **inglese**, **italiano** e **tedesco**. La card segue la lingua del profilo di Home Assistant (la parte prima del trattino: `de-DE` diventa `de`), e per le altre lingue usa l'inglese.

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

Le versioni di prova sono **pre-release GitHub** di questo repository (es. `v1.3.2-beta.1`). In HACS apri RFID Access Control → ⋮ → attiva le **versioni beta (preliminari)** per questo repository. Allo stesso modo puoi sempre tornare all'ultima stabile.

## ❤️ Supporto

Se RFID Access Control ti è utile, **lascia una ⭐ al repository**: aiuta altri utenti di Home Assistant a trovarlo.

Un problema o un'idea? [Apri una segnalazione](https://github.com/EdisonACDC/rfid-access-control/issues). 

## ☕ Supporta il progetto

RFID Access Control è gratuito e lo sviluppo nel tempo libero. Se ti è utile e vuoi dire grazie, puoi offrirmi un caffè – e anche una ⭐ su GitHub aiuta tanto!

<a href="https://ko-fi.com/edisonacdc"><img src="https://ko-fi.com/img/githubbutton_sm.svg" alt="Offrimi un caffè su Ko-fi"></a>

## 📄 Licenza

[MIT](LICENSE) © EdisonACDC
