'use strict';

// Lentokenttäpeli: pelin logiikka

// ---------- Pelin tila ----------
let paiva = 1;
let nro = 0;              // monesko matkustaja tänään (0-4)
let maine = 0;
let raha = 0;
let maanosa = 'EU';
let kentta = 'EFHK';
let valmiit = [];         // maanosat, joissa maine on ollut 100
let matkustaja = null;
let valinnat = {};        // true = hyväksy, false = hylkää
let paivanMaine = 0;
let paivanRaha = 0;
const TANAAN = '2026-12-04';   // pelin päivämäärä (vuosi-kuukausi-päivä)

const OSAT = ['laukku', 'passi', 'lippu'];
const OSIEN_NIMET = { laukku: 'Matkalaukku', passi: 'Passi', lippu: 'Lentolippu' };

// Ensimmäinen päivä on tutoriaali: jokaisella matkustajalla on eri asia
const TUTORIAALI = ['ok', 'laukku', 'passi', 'lippu', 'kansalaisuus'];
const VIHJEET = [
  'Kaikki on kunnossa. Hyväksy kaikki kolme.',
  'Etsi laukusta kielletty tavara.',
  'Tarkista, onko passi vanhentunut.',
  'Vertaa lipun nimeä ja lentokenttää passiin ja työpaikkaan.',
  'Tarkista, onko kansalaisuus kielletty.'
];



// Näyttää yhden näkymän ja piilottaa muut
function naytaNakyma(nimi) {
  const nakymat = document.querySelectorAll('.nakyma');
  for (let i = 0; i < nakymat.length; i++) {
    nakymat[i].hidden = (nakymat[i].id !== nimi);
  }
  document.getElementById('virhe-viesti').hidden = true;
}

function naytaVirhe(teksti) {
  const laatikko = document.getElementById('virhe-viesti');
  laatikko.innerText = teksti;
  laatikko.hidden = false;
}

function haeKentta(icao) {
  for (let i = 0; i < LENTOKENTAT.length; i++) {
    if (LENTOKENTAT[i].icao === icao) {
      return LENTOKENTAT[i];
    }
  }
}

function paivitaTilarivi() {
  document.getElementById('t-paiva').innerText = paiva;
  document.getElementById('t-maanosa').innerText = MAANOSAT[maanosa];
  document.getElementById('t-kentta').innerText = kentta;
  document.getElementById('t-maine').innerText = maine + '/100';
  document.getElementById('t-raha').innerText = raha + ' €';
}

// ---------- Matkustajan tarkastus ----------

// Hakee uuden matkustajan backendilta ja näyttää sen
async function uusiMatkustaja() {
  let tyyppi = null;
  if (paiva === 1) {
    tyyppi = TUTORIAALI[nro];
  }
  naytaNakyma('');   // piilottaa napit, jotta niitä ei voi painaa kahdesti
  try {
    matkustaja = await lahetaPalvelimelle('/api/matkustaja',
      { kentta: kentta, paiva: paiva, pvm: TANAAN, tyyppi: tyyppi });
  } catch (virhe) {
    naytaVirhe(virhe.message + ' Lataa sivu uudelleen.');
    return;
  }
  valinnat = {};
  naytaMatkustaja();
}

function naytaMatkustaja() {
  const tiedot = haeKentta(kentta);

  // Työohje
  document.getElementById('ohje-kentta').innerText = tiedot.nimi + ' (' + kentta + ')';
  document.getElementById('ohje-pvm').innerText = TANAAN;
  document.getElementById('ohje-kansalaisuudet').innerText = tiedot.kielletyt.join(', ');
  let kielletyt = '';
  for (let i = 0; i < KIELLETYT_TAVARAT.length; i++) {
    kielletyt += '<li>' + KIELLETYT_TAVARAT[i].emoji + ' ' + KIELLETYT_TAVARAT[i].nimi + '</li>';
  }
  document.getElementById('ohje-tavarat').innerHTML = kielletyt;

  // Matkalaukku
  let laukku = '';
  for (let i = 0; i < matkustaja.laukku.length; i++) {
    laukku += '<li>' + matkustaja.laukku[i].emoji + ' ' + matkustaja.laukku[i].nimi + '</li>';
  }
  document.getElementById('laukku-tavarat').innerHTML = laukku;

  // Passi ja lentolippu
  document.getElementById('passi-nimi').innerText = matkustaja.etunimi + ' ' + matkustaja.sukunimi;
  document.getElementById('passi-maa').innerText = matkustaja.kansalaisuus;
  document.getElementById('passi-voimassa').innerText = matkustaja.voimassa;
  document.getElementById('lippu-nimi').innerText = matkustaja.lippuEtunimi + ' ' + matkustaja.lippuSukunimi;
  document.getElementById('lippu-kentta').innerText = matkustaja.lippuKentta;

  document.getElementById('matkustaja-otsikko').innerText = '🧍 Matkustaja ' + (nro + 1) + '/5';
  const vihje = document.getElementById('vihje');
  vihje.hidden = (paiva !== 1);
  vihje.innerText = 'Tutoriaali: ' + VIHJEET[nro];

  // Poistetaan edelliset valinnat
  const napit = document.querySelectorAll('.valinta');
  for (let i = 0; i < napit.length; i++) {
    napit[i].classList.toggle('valittu', false);
  }
  document.getElementById('vahvista-nappi').disabled = true;

  paivitaTilarivi();
  naytaNakyma('nakyma-tarkastus');
}

// Pelaaja painaa Hyväksy tai Hylkää
function valitse(osa, hyvaksy) {
  valinnat[osa] = hyvaksy;

  document.getElementById(osa + '-hyvaksy').classList.toggle('valittu', hyvaksy);
  document.getElementById(osa + '-hylkaa').classList.toggle('valittu', !hyvaksy);

  // Vahvista-nappi toimii, kun kaikki kolme on valittu
  document.getElementById('vahvista-nappi').disabled = (valinnat.laukku === undefined ||
    valinnat.passi === undefined || valinnat.lippu === undefined);
}

// Kysytään backendilta oikeat vastaukset ja lasketaan maine ja raha
async function vahvista() {
  const nappi = document.getElementById('vahvista-nappi');
  nappi.disabled = true;   // estää tuplaklikkauksen
  let tarkistus;
  try {
    tarkistus = await lahetaPalvelimelle('/api/tarkista',
      { matkustaja: matkustaja, kentta: kentta, pvm: TANAAN });
  } catch (virhe) {
    naytaVirhe(virhe.message);
    nappi.disabled = false;
    return;
  }

  let rivit = '';
  let oikein = 0;
  for (let i = 0; i < OSAT.length; i++) {
    const osa = OSAT[i];
    let muutos = 0;
    let tulos = 'väärin';
    if (valinnat[osa] === tarkistus[osa].ok) {
      muutos = 3;
      tulos = 'oikein';
      oikein++;
    } else if (paiva > 1) {
      muutos = -3;   // tutoriaalissa mainetta ei menetetä
    }
    const vanha = maine;
    maine += muutos;
    if (maine > 100) {
      maine = 100;
    }
    if (maine < 0) {
      maine = 0;
    }
    paivanMaine += maine - vanha;
    rivit += '<li><strong>' + OSIEN_NIMET[osa] + ': ' + tulos + '.</strong> ' + tarkistus[osa].selitys + '</li>';
  }

  // Palkka vain, jos kaikki kolme meni oikein
  if (oikein === 3) {
    raha += 50;
    paivanRaha += 50;
    rivit += '<li>Palkka: +50 €</li>';
  }

  // Boarding-ohje
  let boarding = 'Matkustaja ei pääse koneeseen.';
  if (valinnat.laukku && valinnat.passi && valinnat.lippu) {
    boarding = 'Matkustaja pääsee koneeseen. Portti ' + matkustaja.portti + '.';
  }

  document.getElementById('tulos-lista').innerHTML = rivit;
  document.getElementById('tulos-boarding').innerText = boarding;
  paivitaTilarivi();
  naytaNakyma('nakyma-tulos');
}

function seuraava() {
  nro++;
  if (nro < 5) {
    uusiMatkustaja();
  } else {
    paivanLoppu();
  }
}

// ---------- Päivän loppu ----------

function paivanLoppu() {
  if (maine === 100 && !valmiit.includes(maanosa)) {
    valmiit.push(maanosa);
  }
  if (valmiit.length === MAANOSA_KOODIT.length) {
    naytaNakyma('nakyma-voitto');
    return;
  }
  document.getElementById('paiva-teksti').innerText = 'Työpäivä ' + paiva + ' päättyi. Maine tänään: ' +
    paivanMaine + '. Palkka tänään: ' + paivanRaha + ' €.';
  naytaNakyma('nakyma-paiva');
}

function aloitaUusiPaiva() {
  paiva++;
  nro = 0;
  paivanMaine = 0;
  paivanRaha = 0;
  uusiMatkustaja();
}

// ---------- Matkustaminen ----------

let kartta = null;
let merkit = null;

// Näyttää 5 kenttää samasta maanosasta ja (jos maine on 100) uudet maanosat
function naytaKohteet() {
  naytaNakyma('nakyma-kohde');

  const vaihtoehdot = [];
  for (let i = 0; i < LENTOKENTAT.length; i++) {
    if (LENTOKENTAT[i].maanosa === maanosa && LENTOKENTAT[i].icao !== kentta) {
      vaihtoehdot.push(LENTOKENTAT[i]);
    }
  }
  // Arvotaan järjestys ja otetaan viisi ensimmäistä
  vaihtoehdot.sort(function () {
    return Math.random() - 0.5;
  });
  const kohteet = [];
  for (let i = 0; i < vaihtoehdot.length && i < 5; i++) {
    kohteet.push(vaihtoehdot[i]);
  }

  const lista = document.getElementById('kohde-lista');
  lista.innerHTML = '';
  for (let i = 0; i < kohteet.length; i++) {
    const k = kohteet[i];
    lisaaKohdeNappi(k.kaupunki + ' (' + k.icao + ') - 150 €', 150, { kohde: k.icao });
  }
  if (maine === 100) {
    for (let i = 0; i < MAANOSA_KOODIT.length; i++) {
      const koodi = MAANOSA_KOODIT[i];
      if (!valmiit.includes(koodi)) {
        lisaaKohdeNappi('Uusi maanosa: ' + MAANOSAT[koodi] + ' - 350 €', 350, { maanosa: koodi, kohde: null });
      }
    }
  }
  piirraKartta(kohteet);
}

// Lisää listaan yhden matkustusnapin
function lisaaKohdeNappi(teksti, hinta, valinta) {
  const nappi = document.createElement('button');
  nappi.className = 'btn btn-secondary';
  nappi.innerText = teksti;
  nappi.disabled = (raha < hinta);
  nappi.addEventListener('click', function () {
    matkusta(valinta);
  });
  document.getElementById('kohde-lista').appendChild(nappi);
}

// Piirtää kartalle oman kentän ja kohteet. Kohdetta klikkaamalla voi matkustaa.
function piirraKartta(kohteet) {
  if (typeof L === 'undefined') {
    document.getElementById('kohde-kartta').hidden = true;   // karttakirjasto ei latautunut
    return;
  }
  if (kartta === null) {
    kartta = L.map('kohde-kartta');
    L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
      { attribution: 'Kuvat &copy; Esri' }).addTo(kartta);
    merkit = L.layerGroup().addTo(kartta);
  }
  kartta.invalidateSize();
  merkit.clearLayers();

  const oma = haeKentta(kentta);
  kartta.setView([oma.lat, oma.lon], 4);
  L.marker([oma.lat, oma.lon]).bindTooltip('Olet täällä').addTo(merkit);

  for (let i = 0; i < kohteet.length; i++) {
    const k = kohteet[i];
    const piste = L.circleMarker([k.lat, k.lon], { color: '#ffc933' });
    piste.bindTooltip(k.kaupunki + ' - 150 €');
    piste.on('click', function () {
      if (raha >= 150 && confirm('Matkustetaanko: ' + k.kaupunki + ' (150 €)?')) {
        matkusta({ kohde: k.icao });
      }
    });
    piste.addTo(merkit);
  }
}

let matkalla = false;     // estää tuplaklikkauksen

// valinta on { kohde } tai { maanosa, kohde }
async function matkusta(valinta) {
  if (matkalla) {
    return;
  }
  matkalla = true;
  valinta.kentta = kentta;
  valinta.raha = raha;
  valinta.maine = maine;
  try {
    const matka = await lahetaPalvelimelle('/api/matkusta', valinta);
    raha -= matka.hinta;
    kentta = matka.kohde;
    if (matka.maanosa !== maanosa) {
      maanosa = matka.maanosa;
      maine = 0;          // uudessa maanosassa maine alkaa alusta
    }
    aloitaUusiPaiva();
  } catch (virhe) {
    naytaVirhe(virhe.message);
  }
  matkalla = false;
}

// ---------- Napit ja käynnistys ----------

// Hyväksy- ja Hylkää-napit jokaiselle kolmelle osalle
function lisaaValintaNapit(osa) {
  document.getElementById(osa + '-hyvaksy').addEventListener('click', function () {
    valitse(osa, true);
  });
  document.getElementById(osa + '-hylkaa').addEventListener('click', function () {
    valitse(osa, false);
  });
}

for (let i = 0; i < OSAT.length; i++) {
  lisaaValintaNapit(OSAT[i]);
}
document.getElementById('aloita-nappi').addEventListener('click', uusiMatkustaja);
document.getElementById('vahvista-nappi').addEventListener('click', vahvista);
document.getElementById('seuraava-nappi').addEventListener('click', seuraava);
document.getElementById('kohde-nappi').addEventListener('click', naytaKohteet);
document.getElementById('jaa-nappi').addEventListener('click', aloitaUusiPaiva);

// Haetaan lentokentät ennen kuin peli voi alkaa
async function kaynnista() {
  try {
    await haeLentokentat();
    await lataaPeli();   // tallennus.js
    naytaNakyma('nakyma-tervetuloa');
  } catch (virhe) {
    naytaVirhe('Taustapalveluun ei saatu yhteyttä.');
  }
}

kaynnista();
