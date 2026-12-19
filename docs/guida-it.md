# 📘 Guida passo passo – RFID Access & Alarm 2.0

<p align="center"><a href="guide-en.md">🇬🇧 English</a> · 🇮🇹 Italiano · <a href="../README.it.md">⬅️ Torna al README</a></p>

▶️ **Video della guida:** [tutorial-it.mp4](https://github.com/EdisonACDC/rfid-access-control/raw/main/docs/video/tutorial-it.mp4) (circa 1 minuto e mezzo) · [English video](https://github.com/EdisonACDC/rfid-access-control/raw/main/docs/video/tutorial-en.mp4)

❓ **Nella card** c'è anche il pulsante **Aiuto · video**: 7 video brevi, uno per sezione (primi passi, utenti, permessi e web app, sensori e telefoni, inserire e centrale, smartwatch, PIN dimenticato). Si apre sul video della schermata in cui sei.

<sub>Nella guida e nel video persone, telefoni, sensori e codici sono inventati.</sub>

---

## Indice

1. [Cosa serve](#1-cosa-serve)
2. [Installazione](#2-installazione)
3. [Primo avvio: PIN admin e PIN operatore](#3-primo-avvio-pin-admin-e-pin-operatore)
4. [Utenti: PIN, tessere e accessi temporanei](#4-utenti-pin-tessere-e-accessi-temporanei)
5. [Cosa succede con il codice (azioni)](#5-cosa-succede-con-il-codice-azioni)
6. [Accendere il modulo allarme](#6-accendere-il-modulo-allarme)
7. [Sensori, zone e telecamere](#7-sensori-zone-e-telecamere)
8. [Telefoni e orologi](#8-telefoni-e-orologi)
9. [Permessi d'allarme e web app](#9-permessi-dallarme-e-web-app)
10. [Inserire e disinserire](#10-inserire-e-disinserire)
11. [Quando scatta l'allarme](#11-quando-scatta-lallarme)
12. [Funzioni della centrale](#12-funzioni-della-centrale)
13. [Pulsanti sullo smartwatch](#13-pulsanti-sullo-smartwatch)
14. [PIN dimenticato](#14-pin-dimenticato)
15. [Prova sensori e controlli regolari](#15-prova-sensori-e-controlli-regolari)
16. [Se qualcosa non va](#16-se-qualcosa-non-va)

> ⚠️ **Il modulo allarme non è un sistema d'allarme certificato** e non sostituisce un impianto professionale. È fornito "così com'è", senza garanzie: l'autore non si assume alcuna responsabilità per mancati interventi, mancate notifiche, falsi allarmi o danni. Dettagli nel [README](../README.it.md#-modulo-allarme).

---

## 1. Cosa serve

- **Home Assistant 2026.3** o più recente.
- **Zigbee2MQTT** con l'integrazione MQTT configurata.
- Un tastierino **Develco / frient KEPZB-110** (PIN + RFID). *Per il modulo allarme e la web app il tastierino non è obbligatorio:* puoi partire senza e aggiungerlo dopo.
- Per le notifiche: l'**app Home Assistant** (Companion) sul telefono.
- Per l'allarme: sensori porta/finestra/movimento (per esempio Sonoff Zigbee), una o più sirene; facoltative telecamere con rilevamento persona (per esempio Reolink) e un'entità **AI Task** (Google Gemini, OpenAI o Ollama).

## 2. Installazione

1. **HACS** → cerca **RFID Access & Alarm** → **Scarica** → **riavvia Home Assistant**.
2. **Impostazioni → Dispositivi e servizi → Aggiungi integrazione → RFID Access & Alarm**.
3. Scrivi l'**ID del tastierino** (esempio `casa`) e il suo **topic Zigbee2MQTT** (esempio `zigbee2mqtt/tastierino_casa`). Il topic può anche non esistere ancora.
4. Aggiungi la card a una dashboard:

   ```yaml
   type: custom:rfid-access-control-card
   entity: sensor.rfid_users_casa
   ```

## 3. Primo avvio: PIN admin e PIN operatore

<img src="guide/it/home.png" width="300" align="right" alt="Home della card">

Alla prima apertura la card chiede due PIN (da 4 a 8 cifre, diversi tra loro):

- **PIN admin**: gestisce utenti, permessi, sensori e impostazioni.
- **PIN operatore**: sblocco dopo il coperchio aperto, modalità installatore, prova di un codice.

Non esistono PIN predefiniti. Dalla Home vedi a colpo d'occhio stato dell'allarme, zone, ultimi eventi e stato del tastierino.

<br clear="right">

## 4. Utenti: PIN, tessere e accessi temporanei

<img src="guide/it/newuser.png" width="300" align="right" alt="Nuovo utente">

**Gestisci utenti → Nuovo utente**, tre passaggi:

1. **Chi è**: il nome.
2. **Come entra**: un PIN e/o una tessera RFID. Con *Leggi tessera dal tastierino* basta avvicinare la tessera.
3. **Cosa succede**: le azioni (vedi il punto 5).

**Accesso temporaneo**: accendilo per ospiti, pulizie, corrieri. Vale *dal … al …* e/o per un **numero di accessi**. Finito il periodo il codice smette di funzionare da solo.

<br clear="right">

## 5. Cosa succede con il codice (azioni)

<img src="guide/it/users.png" width="300" align="right" alt="Azioni dell'utente">

Per ogni utente scegli cosa fare quando digita il suo codice: aprire una serratura, il garage, accendere luci, avviare una scena o uno script… e **con quale tasto** del tastierino (🔓 disinserisci, 🔒 inserisci, 🏠 casa, 🌙 notte, oppure qualunque tasto).

Il codice funziona **subito**, non serve nessuna automazione.

<br clear="right">

## 6. Accendere il modulo allarme

*Impostazioni → Dispositivi e servizi → RFID Access & Alarm → il tuo tastierino → Configura (⚙️)*:

1. spunta **Modulo allarme**;
2. spunta **"Ho letto e accetto: non è un allarme certificato"** (obbligatoria);
3. **Invia**.

Nella card compare il blocco **Allarme** e in Home Assistant il pannello `alarm_control_panel.allarme_<tastierino>`.

## 7. Sensori, zone e telecamere

<img src="guide/it/sensors.png" width="300" align="right" alt="Sensori e zone">

Card → **Sensori e zone** (PIN admin):

- **Zone**: di base *Piano terra*, *Garage*, *Esterno*. Puoi rinominarle e crearne di nuove. Il pulsante **Notte** decide quali zone si inseriscono con la modalità Notte.
- **Sensori trovati da soli**: porte, finestre e volumetrici compaiono come "nuovo sensore": un tocco per metterli in una zona. Per ognuno puoi scegliere *ritardo d'ingresso* (la porta da cui entri), *anche di notte*, *doppia conferma* (volumetrici) o *sempre attivo (24 ore)* (allagamento, fumo, panico).
- **Telecamere**: quelle con sensore persona vengono trovate da sole. Alla rilevazione arriva subito la foto; con un'entità AI Task l'IA conferma che è una persona prima di far suonare la sirena.
- **Sirene, luci, telefoni, tempi** (uscita 60 s, ingresso 30 s di base) si impostano con il servizio `alarm_settings` o dalle schermate della card.

<br clear="right">

## 8. Telefoni e orologi

<img src="guide/it/phones.png" width="300" align="right" alt="Telefoni e orologi">

In **Sensori e zone → Telefoni e orologi** compaiono da soli tutti i dispositivi con l'app Home Assistant: telefono o orologio, di chi è, se riceve le notifiche dell'allarme.

- **Attiva notifiche**: il dispositivo riceve gli avvisi dell'allarme.
- **Prova**: manda una notifica di prova.
- **Apple Watch**: "segue l'iPhone", riceve tutto dal suo iPhone, non va aggiunto.
- **Galaxy Watch / Wear OS**: ha il suo canale, si attiva come un telefono.
- **Dispositivo nuovo**: arriva la notifica *"Nuovo orologio trovato"* con il pulsante **Aggiungi**, sul dispositivo stesso e sui telefoni dell'allarme.

<br clear="right">

## 9. Permessi d'allarme e web app

<img src="guide/it/alarmuser.png" width="300" align="right" alt="Permessi d'allarme">

Apri un utente → **Allarme**:

- **Può inserire** / **Può disinserire**.
- **Zone**: nessuna scelta = tutte. Un ospite limitato al *Garage* disinserisce solo il garage.
- **Giorni e orari** in cui i permessi valgono.
- **Telefoni di questo utente**: ricevono "Allarme inserito" quando inserisce con un ritardo.
- **Web app**: **Crea link**. Il link si vede una volta sola: mandalo all'utente (per esempio su WhatsApp). *Revoca* lo disattiva subito.

<br clear="right">

<img src="guide/it/webapp.png" width="300" align="right" alt="Web app">

**La web app** si apre sul telefono senza account di Home Assistant. Il link da solo non basta: serve anche **il PIN** dell'utente (5 errori = blocco). L'utente vede solo le sue zone e, se ne ha, le sue **azioni** (per esempio *Apri garage*). Passa dall'indirizzo esterno di Home Assistant (Nabu Casa o URL esterno), quindi funziona anche fuori casa.

<br clear="right">

## 10. Inserire e disinserire

<img src="guide/it/arm.png" width="300" align="right" alt="Inserimento con ritardo">

Tocca **Fuori casa**, **Notte** o *Inserisci* su una zona. Si apre il popup:

- **Inserisci subito**: senza tempo di uscita.
- **Rotella**: un ritardo da 0:15 a **5:00 minuti**, poi *Inserisci tra …*.
- **Da controllare prima di inserire**: porte o finestre aperte e sensori che non rispondono. Con **Escludi** il sensore resta spento solo per questo inserimento.

<br clear="right">

<img src="guide/it/arming.png" width="300" align="right" alt="Conto alla rovescia">

Durante l'uscita la **barra rossa** (arancione per la Notte) conta il tempo. Quando l'allarme si attiva arriva **"Allarme inserito"** sul telefono di chi l'ha inserito.

**Disinserire** vuole sempre il PIN: dalla card, dalla web app o dal tastierino. Senza PIN possono farlo solo le automazioni e gli amministratori di Home Assistant.

<br clear="right">

## 11. Quando scatta l'allarme

<img src="guide/it/armed.png" width="300" align="right" alt="Allarme inserito">

- Una porta con ritardo d'ingresso manda **"Allarme: ingresso – disinserisci entro 30 s"**.
- Se non disinserisci, o se scatta un sensore senza ritardo: **sirene**, luci, **notifica critica** (suona anche in silenzioso) con le **foto** delle telecamere e i pulsanti *Disinserisci* / *Ferma sirena*.
- **Ferma sirena** spegne la sirena ma **l'allarme resta inserito**: un altro sensore la fa ripartire.
- Tutto finisce in **Ultimi eventi**, con l'ora.
- Dopo un riavvio di Home Assistant l'allarme resta com'era.

<br clear="right">

## 12. Funzioni della centrale

<img src="guide/it/opts.png" width="300" align="right" alt="Funzioni della centrale">

**Sensori e zone → Funzioni della centrale** (tutte spente di base):

- **Codice anti-rapina**: il tuo PIN con l'ultima cifra +1 (esempio 2580 → 2581) disinserisce come sempre, ma avvisa di nascosto gli altri telefoni.
- **Non inserire con sensori aperti o guasti**: come una centrale vera, vanno chiusi o esclusi.
- **Promemoria quando uscite tutti**: notifica con *Inserisci Fuori casa*.
- **Inserimento a orario**: per esempio Notte alle 23:30, nei giorni scelti.
- **Bip d'ingresso** e **gong**, sulle sirene scelte.
- **Doppia conferma** dei volumetrici e **batteria scarica** sotto la percentuale scelta.

<br clear="right">

## 13. Pulsanti sullo smartwatch

### I pulsanti dell'allarme (automatici, consigliati)

Con il modulo allarme acceso l'integrazione crea da sola il dispositivo **Allarme** nell'area **Allarme**, con i pulsanti **Fuori casa**, **Notte**, **Disinserisci**, **Ferma sirena** e **uno per ogni zona** (inserisce la zona se è spenta, la disinserisce se è inserita; l'icona mostra se è inserita). Se aggiungi, rinomini o togli una zona, il suo pulsante si aggiorna da solo.

**Sull'Apple Watch** (app Home Assistant sull'iPhone → *Impostazioni → Apple Watch → Configurazione → + Aggiungi elemento*): aggiungi l'**area Allarme** (così le zone nuove compaiono da sole) oppure i singoli pulsanti come *Entità*; se vuoi, mettili in una cartella. Poi sull'orologio *Ricarica*. Con le versioni vecchie dell'app, che hanno solo *Script* e *Scene*, usa gli script qui sotto. **Su Wear OS**: riquadro *Scorciatoie* o *Preferiti* con i pulsanti.

Chi può usarli, senza PIN (il telefono e l'orologio sono già bloccati con il loro codice):
- gli **amministratori** di Home Assistant e le automazioni;
- gli **utenti semplici** di Home Assistant **collegati** a un utente dell'allarme: uno dei loro telefoni riceve le notifiche di quell'utente (*Permessi d'allarme → notifiche*), oppure hanno lo stesso nome. Valgono i suoi permessi, zone, giorni e orari;
- gli **ospiti** non hanno Home Assistant: per loro c'è la web app.

Nel registro eventi resta scritto chi l'ha fatto. Gli stessi pulsanti vanno bene anche nei widget dell'iPhone, in CarPlay e nella dashboard.

### La pagina per lo smartwatch (senza script)

Nei permessi d'allarme dell'utente tocca **Crea link** (o *Nuovo link*): sotto il link della web app compare **⌚ Link per lo smartwatch** con *Copia*. Mandalo a te stesso con **Messaggi** e toccalo sull'Apple Watch; su Galaxy Watch / Wear OS aprilo nel browser dell'orologio.

- Pulsanti grandi: **Inserisci Fuori casa**, **Inserisci Notte**, **Disinserisci tutto** e uno per ogni zona (*Garage · inserisci* / *Garage · disinserisci*).
- Le zone sono sempre quelle attuali: se ne crei una nuova, compare subito.
- Serve il PIN dell'utente. Con **Ricorda su questo orologio** lo chiede solo la prima volta, per 30 giorni; poi la pagina si aggiorna da sola ogni 15 secondi. *Dimentica questo orologio* lo toglie.
- Valgono i permessi, le zone, i giorni e gli orari dell'utente, il blocco dopo 5 errori e il codice anti-rapina (con quello l'orologio non si ricorda niente).
- Smette di valere se revochi o rifai il link, se cambia il PIN o se l'utente viene disattivato.

### Oppure con gli script

Crea tre script (in *Impostazioni → Automazioni e scene → Script*, oppure in YAML):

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

- **Apple Watch**: app Home Assistant sull'iPhone → *Impostazioni → Apple Watch* (nelle versioni vecchie *Azioni*) → aggiungi i tre script.
- **Galaxy Watch / Wear OS**: app Home Assistant sul telefono → *Impostazioni → Wear OS → Preferiti*, oppure il riquadro *Scorciatoie* sull'orologio.

Con gli script il disinserimento non c'è apposta (senza PIN è meno sicuro): per disinserire dall'orologio usa la pagina per lo smartwatch, che chiede il PIN.

## 14. PIN dimenticato

<img src="guide/it/forgot.png" width="300" align="right" alt="PIN dimenticato">

Nella schermata del PIN tocca **Ho dimenticato il PIN admin** (o *operatore*):

1. **Invia il codice al mio telefono**: arriva una notifica con un codice di **6 cifre** sul telefono collegato al tuo account di Home Assistant (solo amministratori). La card dice a quali dispositivi è arrivato.
2. Torna alla card (riprende da sola da qui, anche se si è ricaricata) e **incolla** o scrivi il codice: vale **10 minuti**, una volta sola, massimo 5 tentativi.
3. Scegli il **nuovo PIN** due volte. Utenti e tessere restano.

<img src="guide/it/code.png" width="300" alt="Codice dal telefono">

<br clear="right">

## 15. Prova sensori e controlli regolari

- **Prova sensori** (in *Sensori e zone*): per 30 minuti apri e chiudi porte e finestre; ogni sensore diventa *✓ risponde* e la sirena non suona. Falla dopo ogni sensore nuovo e ogni tanto.
- **Ronda**: ogni 30 minuti e a ogni inserimento il sistema controlla che ogni sensore si faccia sentire. Un sensore muto da 3 ore, non disponibile per più di 2 minuti o con la batteria scarica viene segnalato, anche ad allarme spento.
- Consigliato in **Zigbee2MQTT**: accendi *Disponibilità* (availability) e *Last seen*, così un sensore addormentato si scopre prima.

## 16. Se qualcosa non va

| Problema | Cosa fare |
|---|---|
| Nella card non c'è il blocco Allarme | Accendi il Modulo allarme nelle opzioni (punto 6). |
| Il link della web app non si apre fuori casa | Serve un indirizzo esterno: Nabu Casa o *URL esterno* in *Impostazioni → Sistema → Rete*. |
| "Crea link" dà errore | L'utente deve avere un PIN. |
| Non arriva la notifica | *Telefoni e orologi → Prova*. Controlla che l'app Home Assistant sul telefono abbia le notifiche consentite. |
| Il codice per il PIN dimenticato non arriva | Va ai dispositivi dell'account con cui hai aperto la card: la card li elenca. Apri la card dall'app sul tuo telefono. |
| Un sensore risulta "non disponibile" | Batteria, distanza dal coordinatore Zigbee, ripetitori. Dopo un riavvio torna da solo in pochi secondi. |

---

Un problema o un'idea? [Apri una segnalazione](https://github.com/EdisonACDC/rfid-access-control/issues).

☕ Se il progetto ti è utile, lascia una ⭐ e [offrimi un caffè su Ko-fi](https://ko-fi.com/edisonacdc).
