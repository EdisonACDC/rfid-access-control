// Test della card con Node: lingue, chiavi dei dizionari e testi visibili.
// Uso: node tests/card_i18n_test.js <percorso della card>
// La card viene caricata con un DOM finto (HTMLElement, customElements, document).
'use strict';
const fs = require('fs');
const assert = require('assert');

const file = process.argv[2];
if (!file) {
  console.error('Indicare il file della card');
  process.exit(2);
}

let source = fs.readFileSync(file, 'utf8');
source += '\n;globalThis.__card = { RFIDAccessControlCard, RFIDAccessControlCardEditor, RFID_I18N, rfidT, rfidPickLanguage };';

class FakeElement {
  constructor() {
    this.shadowRoot = {
      innerHTML: '',
      addEventListener() {},
      querySelector() { return null; },
      querySelectorAll() { return []; },
      getElementById() { return null; },
    };
  }
  attachShadow() { return this.shadowRoot; }
  addEventListener() {}
  dispatchEvent() { return true; }
}

const registry = {};
const sandbox = {
  HTMLElement: FakeElement,
  customElements: {
    get: (name) => registry[name],
    define: (name, cls) => { registry[name] = cls; },
  },
  document: { createElement: () => new FakeElement() },
  CustomEvent: class { constructor(type, options) { this.type = type; this.detail = options && options.detail; } },
  Intl,
  setTimeout: () => 0,
  clearTimeout: () => undefined,
  setInterval: () => 0,
  clearInterval: () => undefined,
  console,
};
sandbox.window = sandbox;
vm_run();

function vm_run() {
  require('vm').runInNewContext(source, sandbox);
}

const { RFIDAccessControlCard, RFID_I18N, rfidT, rfidPickLanguage } = sandbox.__card;
const failures = [];
let passed = 0;

const pending = [];
function check(name, fn) {
  try {
    const result = fn();
    if (result && typeof result.then === 'function') {
      pending.push(Promise.resolve(result).then(() => { passed += 1; }, (error) => { failures.push(`${name}: ${error.message}`); }));
      return;
    }
    passed += 1;
  } catch (error) {
    failures.push(`${name}: ${error.message}`);
  }
}

// ---------------------------------------------------------------- chiavi
check('en, it e de hanno le stesse chiavi', () => {
  const en = Object.keys(RFID_I18N.en).sort();
  assert.deepStrictEqual(Object.keys(RFID_I18N.it).sort(), en, 'chiavi mancanti o in più in it');
  assert.deepStrictEqual(Object.keys(RFID_I18N.de).sort(), en, 'chiavi mancanti o in più in de');
});

check('nessun testo vuoto nei dizionari', () => {
  for (const lang of ['en', 'it', 'de']) {
    for (const [key, text] of Object.entries(RFID_I18N[lang])) {
      assert.ok(String(text).trim().length > 0, `${lang}.${key} è vuoto`);
    }
  }
});

// ---------------------------------------------------------------- lingua
check('la lingua di Home Assistant si prende prima della parte del codice', () => {
  assert.strictEqual(rfidPickLanguage('auto', 'de-DE'), 'de');
  assert.strictEqual(rfidPickLanguage(undefined, 'it'), 'it');
});

check('config.language vince sulla lingua di Home Assistant', () => {
  assert.strictEqual(rfidPickLanguage('it', 'de'), 'it');
});

check('una lingua non prevista diventa inglese', () => {
  assert.strictEqual(rfidPickLanguage(undefined, 'fr'), 'en');
  assert.strictEqual(rfidPickLanguage('fr', 'de'), 'en');
  assert.strictEqual(rfidPickLanguage(undefined, undefined), 'en');
});

check('rfidT sostituisce le variabili e ricade sull\'inglese', () => {
  assert.strictEqual(rfidT('it', 'status.locked_text', { seconds: 5 }), 'Riprova tra 5 secondi.');
  assert.strictEqual(rfidT('de', 'status.locked_text', { seconds: 5 }), 'Erneut versuchen in 5 Sekunden.');
  assert.strictEqual(rfidT('fr', 'home.manage'), 'Manage users');
});

// ---------------------------------------------------------------- testi visibili
function hassFor(language, extra = {}) {
  return {
    locale: { language },
    states: {
      'sensor.rfid_users_porta': {
        attributes: {
          device_id: 'porta', users: [], setup_required: false, admin_pin_set: true, operator_pin_set: true,
          tamper_active: false, keypad_locked_by_tamper: false, installer_active: false, locked_out: false,
          sos_actions: [], ...extra,
        },
      },
    },
  };
}

function homeFor(language, configLanguage) {
  const card = new RFIDAccessControlCard();
  card.setConfig({ entity: 'sensor.rfid_users_porta', language: configLanguage });
  card._hass = hassFor(language);
  return card._homeHtml();
}

check('la Home mostra i testi in tedesco con hass.locale "de"', () => {
  const html = homeFor('de');
  assert.ok(html.includes('Bediener-Menü'), 'manca Bediener-Menü');
  assert.ok(html.includes('Benutzer verwalten'), 'manca Benutzer verwalten');
});

check('la Home mostra i testi in italiano con hass.locale "it"', () => {
  const html = homeFor('it');
  assert.ok(html.includes('Menu operatore'));
  assert.ok(html.includes('Gestisci utenti'));
});

check('la Home mostra l\'inglese con hass.locale "en"', () => {
  const html = homeFor('en');
  assert.ok(html.includes('Operator menu'));
  assert.ok(!html.includes('Menu operatore'), 'testo italiano in una card inglese');
});

check('una lingua non prevista (fr) mostra l\'inglese', () => {
  const html = homeFor('fr');
  assert.ok(html.includes('Operator menu'));
});

check('config.language "it" vince sulla lingua di Home Assistant', () => {
  const html = homeFor('de', 'it');
  assert.ok(html.includes('Menu operatore'));
  assert.ok(!html.includes('Bediener-Menü'));
});

check('il titolo predefinito è tradotto', () => {
  const card = new RFIDAccessControlCard();
  card.setConfig({ entity: 'sensor.rfid_users_porta' });
  card._hass = hassFor('de');
  assert.ok(card._homeHtml().includes('Zutrittskontrolle'));
  card._hass = hassFor('it');
  assert.ok(card._homeHtml().includes('Controllo Accessi'));
});

check('le ore usano la lingua scelta, non il formato del browser', () => {
  const card = new RFIDAccessControlCard();
  card.setConfig({ entity: 'sensor.rfid_users_porta', language: 'de' });
  card._hass = hassFor('de');
  const label = card._timeLabel('2026-11-17T18:30:00');
  assert.ok(label.includes('17') && label.includes('18:30'), label);
});

check('senza entity la card trova da sola il sensore utenti', () => {
  const card = new RFIDAccessControlCard();
  card.setConfig({ type: 'custom:rfid-access-control-card' });
  const hass = hassFor('it');
  hass.states['sensor.rfid_users_porta'].attributes.mqtt_topic = 'zigbee2mqtt/porta';
  card._hass = hass;
  assert.strictEqual(card._entity(), 'sensor.rfid_users_porta');
  assert.ok(card._homeHtml().includes('Menu operatore'));
});

check('Cosa succede: la ricerca trova anche oltre le prime 6 automazioni', () => {
  const card = new RFIDAccessControlCard();
  card.setConfig({ entity: 'sensor.rfid_users_porta' });
  const hass = hassFor('it');
  for (let i = 1; i <= 9; i += 1) hass.states[`automation.luce_${i}`] = { state: 'on', attributes: { friendly_name: `Luce ${i}` } };
  hass.states['automation.zz_apri_cancello'] = { state: 'on', attributes: { friendly_name: 'Apri cancello' } };
  card._hass = hass;
  card._render = () => {};
  card._draft = { step: 3, customOpen: false, custom: { entity: '', service: '', name: '' }, actions: card._presetActions() };
  let html = card._actionsStepHtml();
  assert.ok(!html.includes('automation.zz_apri_cancello') && html.includes('data-field="act-find"'));
  card._actFind = 'cancello';
  html = card._actionsStepHtml();
  assert.ok(html.includes('automation.zz_apri_cancello'));
  card._act('toggle-action', { dataset: { id: 'p:automation.zz_apri_cancello' } });
  assert.ok(card._draft.actions.some((x) => x.entity_id === 'automation.zz_apri_cancello' && x.selected));
});

check('l\'editor visuale è registrato e collegato alla card', () => {
  assert.strictEqual(typeof RFIDAccessControlCard.getConfigElement, 'function');
  assert.strictEqual(typeof RFIDAccessControlCard.getStubConfig, 'function');
});

// ---------------------------------------------------------------- modulo allarme
function alarmCard(language, alarmState = 'disarmed') {
  const card = new RFIDAccessControlCard();
  card.setConfig({ entity: 'sensor.rfid_users_porta' });
  const hass = hassFor(language, {
    alarm_entity: 'alarm_control_panel.allarme_porta',
    users: [{ user_id: 'mario', user_name: 'Mario', enabled: true, has_pin: true, alarm_arm: true, alarm_disarm: true,
      alarm_zones: ['garage'], alarm_days: [1], alarm_time_from: '09:00', alarm_time_to: '12:00', has_web_link: true }],
  });
  hass.states['alarm_control_panel.allarme_porta'] = {
    state: alarmState,
    attributes: {
      zones: [{ id: 'garage', name: 'Garage' }, { id: 'piano_terra', name: 'Piano terra' }],
      active_zones: alarmState === 'disarmed' ? [] : ['piano_terra'], changed_by: 'Paolo', mode: 'away',
      patrol_problems: [{ entity_id: 'binary_sensor.bagno', problem: 'silent', hours: 4 }],
      sensors: [{ entity_id: 'binary_sensor.bagno', name: 'Finestra <bagno>', zone: 'piano_terra', kind: 'contact',
        modes: ['away', 'night'], entry_delay: false, trigger_on_close: true, last_seen: 0 }],
      open_sensors: [],
    },
  };
  card._hass = hass;
  return card;
}

check('la Home mostra il blocco allarme in tutte le lingue', () => {
  assert.ok(alarmCard('it')._homeHtml().includes('Fuori casa'));
  assert.ok(alarmCard('de')._homeHtml().includes('Abwesend'));
  assert.ok(alarmCard('en')._homeHtml().includes('Sensors and zones'));
  assert.ok(alarmCard('it', 'armed_away')._homeHtml().includes('Disinserisci'));
});

check('senza modulo allarme la Home non cambia', () => {
  const html = homeFor('it');
  assert.ok(!html.includes('Sensori e zone'));
});

check('le schermate dell\'allarme si disegnano e scappano i nomi', () => {
  for (const lang of ['en', 'it', 'de']) {
    const card = alarmCard(lang);
    card._pin = '12';
    card._alarmTarget = 'night';
    assert.ok(card._alarmPinHtml().includes('data-act="alarm-key"'));
    const sensors = card._alarmSensorsHtml();
    assert.ok(sensors.includes('Finestra &lt;bagno&gt;'), 'nome non scappato');
    assert.ok(!sensors.includes('<bagno>'));
    card._alarmOpenUser('mario');
    const user = card._alarmUserHtml();
    assert.ok(user.includes('data-act="alarm-lcreate"'));
    assert.ok(card._alarmUserTags(card._users()[0]).join('').includes('Garage'));
  }
});

check('dopo il primo PIN i tasti di "Ripeti il PIN" restano attivi', () => {
  const card = new RFIDAccessControlCard();
  card.setConfig({ entity: 'sensor.rfid_users_porta' });
  card._hass = hassFor('it', { setup_required: true, admin_pin_set: false, operator_pin_set: false });
  card._render = function () { this.__html = this._view === 'pin' ? this._pinHtml() : ''; };
  card._view = 'pin';
  card._pinPurpose = 'setupAdmin';
  card._pin = '4826';
  card._submitPin(); // il passo "setupAdmin" non aspetta il server: finisce subito
  assert.strictEqual(card._pinPurpose, 'confirmAdmin');
  assert.ok(card.__html.includes('data-v="1"'), 'tastierino non disegnato');
  assert.ok(!/data-v="1"[^>]*disabled/.test(card.__html), 'tasti ancora disattivati');
});

check('dopo il PIN admin i pulsanti di "Sensori e zone" sono attivi', () => {
  const card = alarmCard('it');
  card._render = function () { this.__html = this._view === 'alarmsensors' ? this._alarmSensorsHtml() : ''; };
  card._view = 'pin';
  card._pinPurpose = 'admin';
  card._pinTarget = 'alarmsensors';
  card._pin = '8264';
  card._resp = async () => ({ valid: true });
  return card._submitPin().then(() => {
    assert.strictEqual(card._view, 'alarmsensors');
    assert.ok(!/data-act="alarm-search"[^>]*disabled/.test(card.__html), 'Cerca nuovi sensori disattivato');
  });
});

check('la tastiera del PC funziona anche dopo che la card si è ridisegnata', () => {
  const card = alarmCard('it');
  card._render = function () {};
  card.getClientRects = () => [1];
  Object.defineProperty(card, 'isConnected', { value: true });
  card._view = 'alarmpin';
  card._pin = '';
  for (const key of ['4', '7', '1', '1']) {
    card._winKey({ key, preventDefault() {}, composedPath: () => [{ tagName: 'BODY' }] });
  }
  assert.strictEqual(card._pin, '4711');
  card._winKey({ key: '9', preventDefault() {}, composedPath: () => [{ tagName: 'INPUT' }] });
  assert.strictEqual(card._pin, '4711', 'una cifra scritta in un campo di testo non va nel PIN');
});

check('Fuori casa e Notte non chiedono il PIN, Disinserisci sì', () => {
  const card = alarmCard('it');
  const calls = [];
  card._call = async (svc, data) => { calls.push([svc, data]); };
  card._render = function () {};
  card._alarmAct('alarm-mode', { dataset: { v: 'night' } });
  assert.strictEqual(card._view, 'alarmarm');
  const html = card._alarmArmHtml();
  assert.ok(html.includes('Inserisci subito') && html.includes('Inserisci tra 1:00'), 'popup con subito e rotella');
  assert.ok((html.match(/class="wheel-item"/g) || []).length === 20, 'rotella da 0:15 a 5:00');
  card._armDelay = 150;
  card._alarmAct('alarm-armlater', { dataset: {} });
  return Promise.resolve().then(() => new Promise((r) => r())).then(() => {
    assert.strictEqual(JSON.stringify(calls[0]), JSON.stringify(['alarm_zones', { action: 'arm', mode: 'night', delay: 150 }]));
    assert.strictEqual(card._view, 'home');
    card._alarmAct('alarm-mode', { dataset: { v: 'off' } });
    assert.strictEqual(card._view, 'alarmpin');
  });
});

check('barra rossa per Fuori casa, arancione per Notte, conto alla rovescia in uscita', () => {
  const away = alarmCard('it', 'armed_away');
  assert.ok(away._homeHtml().includes('abar away'));
  const night = alarmCard('it', 'armed_night');
  assert.ok(night._homeHtml().includes('abar night'));
  const arming = alarmCard('it', 'arming');
  arming._hass.states['alarm_control_panel.allarme_porta'].attributes.exit_until = Date.now() / 1000 + 42;
  arming._hass.states['alarm_control_panel.allarme_porta'].attributes.exit_delay = 60;
  const html = arming._homeHtml();
  assert.ok(html.includes('Inserimento: Fuori casa'));
  assert.ok(/abar-num[^>]*>4[12]</.test(html), 'manca il conto alla rovescia');
});

check('un sensore non disponibile si vede subito, senza aspettare la ronda', () => {
  const card = alarmCard('it');
  const a = card._hass.states['alarm_control_panel.allarme_porta'].attributes;
  a.patrol_problems = [];
  a.sensors[0].state = 'unavailable';
  assert.ok(card._homeHtml().includes('1 sensori da controllare'));
  a.sensors[0].state = 'off';
  assert.ok(card._homeHtml().includes('Tutti i 1 sensori rispondono'));
});

check('righe delle zone: Inserisci senza PIN, Disinserisci chiede il PIN', () => {
  const card = alarmCard('it', 'armed_away');
  const html = card._homeHtml();
  assert.ok(html.includes('data-act="alarm-zone" data-v="piano_terra" data-on="1"'), 'piano terra inserito');
  assert.ok(html.includes('data-act="alarm-zone" data-v="garage" data-on=""'), 'garage disinserito');
  const calls = [];
  card._call = async (svc, data) => { calls.push([svc, data]); };
  card._render = function () {};
  card._alarmAct('alarm-zone', { dataset: { v: 'garage', on: '' } });
  assert.strictEqual(card._view, 'alarmarm');
  assert.ok(card._alarmArmHtml().includes('Inserisci: Garage'));
  card._alarmAct('alarm-zone', { dataset: { v: 'piano_terra', on: '1' } });
  assert.strictEqual(card._view, 'alarmpin');
  assert.ok(card._alarmPinHtml().includes('Disinserisci: Piano terra'));
  card._view = 'alarmarm';
  card._armAsk = { mode: 'away', zones: ['garage'] };
  card._alarmAct('alarm-armnow', { dataset: {} });
  return Promise.resolve().then(() => {
    assert.strictEqual(JSON.stringify(calls[0]), JSON.stringify(['alarm_zones', { action: 'arm', mode: 'away', delay: 0, zones: ['garage'] }]));
  });
});

check('Sensori e zone: si creano e si gestiscono le zone, ogni sensore ha la sua zona', () => {
  const card = alarmCard('it');
  card._hass.states['alarm_control_panel.allarme_porta'].attributes.night_zones = ['garage'];
  card._sensTab = 'zones'; card._zoneOpen = Object.fromEntries(card._alarmZones().map((z) => [z.id, true])); 
  const html = card._alarmSensorsHtml();
  assert.ok(html.includes('Le tue zone'));
  assert.ok(html.includes('data-act="alarm-zadd"'));
  assert.ok(html.includes('data-act="alarm-znight" data-id="garage"'));
  assert.ok(html.includes('data-field="al-sz" data-id="binary_sensor.bagno"'));
  assert.ok(/<option value="piano_terra" selected>/.test(html), 'zona del sensore selezionata');
  // Piano terra ha un sensore: niente Togli per la zona; Garage è vuota: si può togliere
  assert.ok(html.includes('data-act="alarm-zdel" data-id="garage"'));
  assert.ok(!html.includes('data-act="alarm-zdel" data-id="piano_terra"'));
});

check('registro: gli ultimi eventi con ora, allarme in rosso, "Vedi tutti"', () => {
  const card = alarmCard('it');
  const a = card._hass.states['alarm_control_panel.allarme_porta'].attributes;
  a.events = Array.from({ length: 7 }, (_, i) => ({ time: 1797190000 - i * 60, title: i === 0 ? 'ALLARME' : `Evento ${i}`, text: i === 0 ? 'Finestra <cucina>: aperta' : '', kind: i === 0 ? 'alarm' : 'info' }));
  const html = card._homeHtml();
  assert.ok(html.includes('Ultimi eventi'));
  assert.ok(html.includes('Finestra &lt;cucina&gt;: aperta'));
  assert.ok(html.includes('Evento 4') && !html.includes('Evento 5'), 'solo 5 in Home');
  assert.ok(html.includes('Vedi tutti (7)'));
  card._view = 'alarmlog';
  assert.ok(card._alarmLogHtml().includes('Evento 6'));
});

check('allarme scattato: "Ferma la sirena" chiede il PIN e chiama alarm_stop_siren', () => {
  const card = alarmCard('it', 'triggered');
  assert.ok(card._homeHtml().includes('data-act="alarm-mode" data-v="silence"'));
  assert.ok(!alarmCard('it', 'armed_away')._homeHtml().includes('data-v="silence"'));
  const calls = [];
  card._call = async (svc, data) => { calls.push([svc, data]); };
  card._render = function () {};
  card._alarmAct('alarm-mode', { dataset: { v: 'silence' } });
  assert.strictEqual(card._view, 'alarmpin');
  assert.ok(card._alarmPinHtml().includes('Ferma la sirena'));
  card._pin = '4711';
  return card._alarmSubmit().then(() => {
    assert.strictEqual(JSON.stringify(calls[0]), JSON.stringify(['alarm_stop_siren', { code: '4711' }]));
  });
});

check('Sensori e zone: elenco telecamere e telecamere trovate da aggiungere', () => {
  const card = alarmCard('it');
  const a = card._hass.states['alarm_control_panel.allarme_porta'].attributes;
  a.cameras = [{ person_entity: 'binary_sensor.ingresso_persona', camera_entity: 'camera.ingresso', name: 'Ingresso', zone: 'garage', modes: ['away'], state: 'off', camera_state: 'idle' }];
  card._camFound = [{ person_entity: 'binary_sensor.cortile_persona', camera_entity: 'camera.cortile', name: 'Cortile' }];
  card._sensTab = 'cameras';
  const html = card._alarmSensorsHtml();
  assert.ok(html.includes('Telecamere (1)'));
  assert.ok(html.includes('Collegata'));
  assert.ok(html.includes('data-act="alarm-cadd" data-id="binary_sensor.cortile_persona"'));
  assert.ok(html.includes('data-field="al-cz" data-id="binary_sensor.ingresso_persona"'));
});

check('Sensori e zone: schede, zone che si aprono, Stato con i problemi', () => {
  const card = alarmCard('it');
  const a = card._hass.states['alarm_control_panel.allarme_porta'].attributes;
  a.patrol_problems = [{ entity_id: 'binary_sensor.bagno', problem: 'battery', battery: 9 }];
  let html = card._alarmSensorsHtml();
  // Con un problema si apre da sola la scheda Stato, con il sensore da controllare
  assert.ok(html.includes('data-act="sens-tab" data-v="overview"') && html.includes('Da controllare (1)'));
  card._sensTab = 'zones';
  html = card._alarmSensorsHtml();
  assert.ok(html.includes('data-act="zone-open"') && !html.includes('data-field="al-sz"'));
  card._zoneOpen = Object.fromEntries(card._alarmZones().map((z) => [z.id, true]));
  assert.ok(card._alarmSensorsHtml().includes('data-field="al-sz"'));
  // I tasti funzionano davvero, passando dal gestore dei clic
  card._render = () => {};
  card._zoneOpen = {};
  card._act('sens-tab', { dataset: { v: 'phones' } });
  assert.strictEqual(card._sensTab, 'phones');
  const zone = card._alarmZones()[0].id;
  card._act('zone-open', { dataset: { v: zone } });
  assert.strictEqual(card._zoneOpen[zone], true);
});

check('tastierino virtuale: codice + tasto chiama keypad_press e mostra il risultato', () => {
  const card = alarmCard('it');
  card._render = function () {};
  card._view = 'vkeypad';
  card._pin = '';
  assert.ok(card._vkHtml().includes('data-act="alarm-vkpress" data-v="disarm"'));
  for (const d of '4711') card._alarmAct('alarm-vkkey', { dataset: { v: d } });
  const calls = [];
  card._resp = async (svc, data) => { calls.push([svc, data]); return { granted: true, user_name: 'Paolo', actions: 1, alarm: 'arming' }; };
  return card._vkPress('arm_all_zones').then(() => {
    assert.strictEqual(JSON.stringify(calls[0]), JSON.stringify(['keypad_press', { code: '4711', keypad_action: 'arm_all_zones' }]));
    assert.ok(card._msg.text.includes('Ciao Paolo: 1 azioni eseguite'));
    assert.strictEqual(card._pin, '');
  });
});

check('popup: i sensori aperti si escludono e vanno nel comando', () => {
  const card = alarmCard('it');
  const calls = [];
  card._render = function () {};
  card._resp = async (svc, data) => { calls.push([svc, data]); return { problems: [{ entity_id: 'binary_sensor.bagno', name: 'Finestra bagno', problem: 'open' }], block: true }; };
  card._call = async (svc, data) => { calls.push([svc, data]); };
  return card._alarmAskArm('away', null).then(() => {
    assert.strictEqual(calls[0][0], 'alarm_arm_preview');
    let html = card._alarmArmHtml();
    assert.ok(html.includes('Finestra bagno') && html.includes('data-act="alarm-bypass"'));
    card._alarmAct('alarm-bypass', { dataset: { id: 'binary_sensor.bagno' } });
    html = card._alarmArmHtml();
    assert.ok(/data-act="alarm-armnow" disabled/.test(html), 'con blocco e sensore non escluso non si inserisce');
    card._alarmAct('alarm-bypass', { dataset: { id: 'binary_sensor.bagno' } });
    card._alarmAct('alarm-armnow', { dataset: {} });
    return Promise.resolve().then(() => {
      assert.strictEqual(JSON.stringify(calls[1]), JSON.stringify(['alarm_zones', { action: 'arm', mode: 'away', delay: 0, bypass: ['binary_sensor.bagno'] }]));
    });
  });
});

check('Funzioni della centrale: si salvano anti-rapina, blocco, promemoria, orario, bip', () => {
  const card = alarmCard('it');
  card._hass.states['person.paolo'] = { state: 'home', attributes: { friendly_name: 'Paolo' } };
  card._hass.states['siren.ingresso'] = { state: 'off', attributes: { friendly_name: 'Sirena ingresso' } };
  const calls = [];
  card._render = function () {};
  card._call = async (svc, data) => { calls.push([svc, data]); };
  const html = card._alarmOptsHtml();
  assert.ok(html.includes('Codice anti-rapina') && html.includes('Paolo') && html.includes('Sirena ingresso'));
  card._alarmAct('alarm-otoggle', { dataset: { v: 'duress' } });
  card._alarmAct('alarm-otoggle', { dataset: { v: 'arm_check' } });
  card._alarmAct('alarm-olist', { dataset: { v: 'persons', id: 'person.paolo' } });
  card._alarmAct('alarm-olist', { dataset: { v: 'auto_arm_days', id: '4' } });
  card._alarmInput('al-otime', '23:30', null, 'input');
  card._alarmAct('alarm-osave', { dataset: {} });
  return Promise.resolve().then(() => {
    const [svc, data] = calls[0];
    assert.strictEqual(svc, 'alarm_settings');
    assert.strictEqual(data.duress, true);
    assert.strictEqual(data.arm_check, 'block');
    assert.strictEqual(JSON.stringify(data.persons), '["person.paolo"]');
    assert.strictEqual(JSON.stringify(data.auto_arm_days), '[4]');
    assert.strictEqual(data.auto_arm_time, '23:30');
  });
});

check('Sensori e zone: prova sensori, 24 ore, batteria', () => {
  const card = alarmCard('it');
  const a = card._hass.states['alarm_control_panel.allarme_porta'].attributes;
  a.test_until = Date.now() / 1000 + 600;
  a.test_seen = ['binary_sensor.bagno'];
  a.patrol_problems = [{ entity_id: 'binary_sensor.bagno', problem: 'battery', battery: 9 }];
  card._sensTab = 'tests'; card._zoneOpen = Object.fromEntries(card._alarmZones().map((z) => [z.id, true])); 
  const html = card._alarmSensorsHtml();
  assert.ok(html.includes('Prova in corso: 1 sensori su 1'));
  assert.ok(html.includes('✓ risponde'));
  assert.ok(html.includes('batteria 9%'));
  assert.ok(html.includes('data-v="always"'));
  const calls = [];
  card._call = async (svc, data) => { calls.push([svc, data]); };
  card._render = function () {};
  card._alarmAct('alarm-rule', { dataset: { id: 'binary_sensor.bagno', v: 'always' } });
  return Promise.resolve().then(() => {
    assert.strictEqual(JSON.stringify(calls[0]), JSON.stringify(['alarm_set_sensor', { entity_id: 'binary_sensor.bagno', kind: 'always' }]));
  });
});

check('PIN dimenticato: link, codice dal telefono, nuovo PIN', () => {
  const card = alarmCard('it');
  card._hass.user = { is_admin: true };
  card._render = function () {};
  card._pinPurpose = 'operator';
  assert.ok(card._pinHtml().includes('Ho dimenticato il PIN operatore'));
  card._pinPurpose = 'admin';
  assert.ok(card._pinHtml().includes('Ho dimenticato il PIN admin'));
  const calls = [];
  card._resp = async (svc, data) => { calls.push([svc, data]); return { sent_to: 1 }; };
  card._call = async (svc, data) => { calls.push([svc, data]); };
  card._act('pin-forgot', { dataset: { v: 'operator' } });
  assert.strictEqual(card._view, 'forgotpin');
  assert.ok(card._forgotHtml().includes('Invia il codice al mio telefono'));
  return card._act('pin-sendcode', { dataset: {} }).then(async () => {
    assert.strictEqual(JSON.stringify(calls[0]), JSON.stringify(['pin_reset_request', { which: 'operator' }]));
    assert.strictEqual(card._pinPurpose, 'resetCode');
    for (const [purpose, pin] of [['resetCode', '482913'], ['resetNew', '9182'], ['resetConfirm', '9182']]) {
      assert.strictEqual(card._pinPurpose, purpose);
      card._pin = pin;
      await card._submitPin();
    }
    assert.strictEqual(JSON.stringify(calls[1]), JSON.stringify(['pin_reset_confirm', { which: 'operator', code: '482913', new_pin: '9182' }]));
    assert.strictEqual(card._view, 'home');
    const user = alarmCard('it');
    user._hass.user = { is_admin: false };
    user._resetWhich = 'admin';
    assert.ok(user._forgotHtml().includes('Solo un amministratore') && !user._forgotHtml().includes('pin-sendcode'));
  });
});

check('codice dal telefono: la card ricaricata riprende dal codice e accetta il codice incollato', () => {
  const store = {};
  sandbox.localStorage = { getItem: (k) => (k in store ? store[k] : null), setItem: (k, v) => { store[k] = String(v); }, removeItem: (k) => { delete store[k]; } };
  const first = alarmCard('it');
  first._resetWhich = 'operator';
  first._resetSentTo = 'Codice inviato a: Telefono Luca.';
  first._resetSave();
  const card = new RFIDAccessControlCard();
  card.setConfig({ entity: 'sensor.rfid_users_porta' });
  card.hass = first._hass;
  assert.strictEqual(card._view, 'pin');
  assert.strictEqual(card._pinPurpose, 'resetCode');
  const html = card._pinHtml();
  assert.ok(html.includes('autocomplete="one-time-code"') && html.includes('Telefono Luca'));
  card._render = function () {};
  let submitted = '';
  card._submitPin = function () { submitted = this._pin; };
  card._onInput({ target: { dataset: { field: 'reset-code' }, value: '48 29 13' }, type: 'input' });
  assert.strictEqual(submitted, '482913');
  card._act('pin-resetcancel', { dataset: {} });
  assert.strictEqual(Object.keys(store).length, 0);
  delete sandbox.localStorage;
});

check('Telefoni e orologi: elenco, notifiche on/off, prova', () => {
  const card = alarmCard('it');
  const a = card._hass.states['alarm_control_panel.allarme_porta'].attributes;
  a.phones = [
    { id: '1', name: 'Telefono Luca', owner: 'LUCA', watch: false, service: 'notify.mobile_app_telefono_luca', follows_phone: false, in_alarm: true },
    { id: '2', name: 'Galaxy Watch4', owner: 'LUCA', watch: true, service: 'notify.mobile_app_galaxy_watch4', follows_phone: false, in_alarm: false },
    { id: '3', name: 'Telefono Luca Apple Watch', owner: 'LUCA', watch: true, service: '', follows_phone: true, in_alarm: false },
  ];
  card._sensTab = 'phones';
  const html = card._alarmSensorsHtml();
  assert.ok(html.includes('Telefoni e orologi') && html.includes('Notifiche attive') && html.includes('Attiva notifiche'));
  assert.ok(html.includes('segue l'));
  const calls = [];
  card._call = async (svc, data) => { calls.push([svc, data]); };
  card._render = function () {};
  return Promise.resolve(card._alarmAct('alarm-phone', { dataset: { id: 'notify.mobile_app_galaxy_watch4', v: 'on' } }))
    .then(() => card._alarmAct('alarm-phonetest', { dataset: { id: 'notify.mobile_app_galaxy_watch4' } }))
    .then(() => {
    assert.strictEqual(JSON.stringify(calls[0]), JSON.stringify(['alarm_phone', { action: 'on', service: 'notify.mobile_app_galaxy_watch4' }]));
    assert.strictEqual(JSON.stringify(calls[1]), JSON.stringify(['alarm_phone', { action: 'test', service: 'notify.mobile_app_galaxy_watch4' }]));
  });
});

Promise.all(pending).then(() => {
  if (failures.length) {
    console.error(`${failures.length} test falliti:`);
    failures.forEach((line) => console.error(' - ' + line));
    process.exit(1);
  }
  console.log(`card i18n: ${passed} test OK`);
});
