'use strict';

// Pelin tiedot ja säännöt selaimessa.


const KENTTALISTA = [
  { icao: 'EFHK', nimi: 'Helsinki Vantaa', kaupunki: 'Helsinki', maa: 'Suomi', maanosa: 'EU', lat: 60.32, lon: 24.96, kielletyt: ['Norja'] },
  { icao: 'ESSA', nimi: 'Arlanda', kaupunki: 'Tukholma', maa: 'Ruotsi', maanosa: 'EU', lat: 59.65, lon: 17.92, kielletyt: ['Norja'] },
  { icao: 'EGLL', nimi: 'Heathrow', kaupunki: 'Lontoo', maa: 'Englanti', maanosa: 'EU', lat: 51.47, lon: -0.46, kielletyt: ['Norja'] },
  { icao: 'LFPG', nimi: 'Charles de Gaulle', kaupunki: 'Pariisi', maa: 'Ranska', maanosa: 'EU', lat: 49.01, lon: 2.55, kielletyt: ['Norja'] },
  { icao: 'RJTT', nimi: 'Haneda', kaupunki: 'Tokio', maa: 'Japani', maanosa: 'AS', lat: 35.55, lon: 139.78, kielletyt: ['Norja'] },
  { icao: 'VTBS', nimi: 'Suvarnabhumi', kaupunki: 'Bangkok', maa: 'Thaimaa', maanosa: 'AS', lat: 13.69, lon: 100.75, kielletyt: ['Norja'] },
  { icao: 'KJFK', nimi: 'John F. Kennedy', kaupunki: 'New York', maa: 'Yhdysvallat', maanosa: 'NA', lat: 40.64, lon: -73.78, kielletyt: ['Norja'] },
  { icao: 'CYYZ', nimi: 'Pearson', kaupunki: 'Toronto', maa: 'Kanada', maanosa: 'NA', lat: 43.68, lon: -79.63, kielletyt: ['Norja'] },
  { icao: 'SBGR', nimi: 'Guarulhos', kaupunki: 'Sao Paulo', maa: 'Brasilia', maanosa: 'SA', lat: -23.44, lon: -46.47, kielletyt: ['Norja'] },
  { icao: 'SAEZ', nimi: 'Ezeiza', kaupunki: 'Buenos Aires', maa: 'Argentiina', maanosa: 'SA', lat: -34.82, lon: -58.54, kielletyt: ['Norja'] },
  { icao: 'HECA', nimi: 'Cairo', kaupunki: 'Kairo', maa: 'Egypti', maanosa: 'AF', lat: 30.12, lon: 31.41, kielletyt: ['Norja'] },
  { icao: 'FACT', nimi: 'Cape Town', kaupunki: 'Kapkaupunki', maa: 'Etelä-Afrikka', maanosa: 'AF', lat: -33.97, lon: 18.6, kielletyt: ['Norja'] },
  { icao: 'YSSY', nimi: 'Kingsford Smith', kaupunki: 'Sydney', maa: 'Australia', maanosa: 'OC', lat: -33.95, lon: 151.18, kielletyt: ['Norja'] },
  { icao: 'NZAA', nimi: 'Auckland', kaupunki: 'Auckland', maa: 'Uusi-Seelanti', maanosa: 'OC', lat: -37.01, lon: 174.79, kielletyt: ['Norja'] }
];
const SALLITUT_MAAT = ['Suomi', 'Saksa', 'Japani', 'Brasilia'];
const TAVALLISET = [
  { nimi: 'Paita', emoji: '👕' },
  { nimi: 'Kirja', emoji: '📘' },
  { nimi: 'Kamera', emoji: '📷' },
  { nimi: 'Kengät', emoji: '👟' },
  { nimi: 'Banaani', emoji: '🍌' }
];

let LENTOKENTAT = [];

async function haeLentokentat() {
  LENTOKENTAT = KENTTALISTA;
}

// Sama nimi kuin backend-versiossa, joten game.js ei muutu
async function lahetaPalvelimelle(osoite, tiedot) {
  if (osoite === '/api/matkustaja') {
    return uusiHenkilo(tiedot);
  } else if (osoite === '/api/tarkista') {
    return tarkista(tiedot);
  } else {
    return matkaTiedot(tiedot);
  }
}

// Arpoo yhden alkion listasta
function arvo(lista) {
  return lista[Math.floor(Math.random() * lista.length)];
}

function uusiHenkilo(tiedot) {
  let virhe = tiedot.tyyppi;   // tutoriaalissa virhe on päätetty valmiiksi
  if (virhe === null) {
    virhe = arvo(['ok', 'ok', 'laukku', 'passi', 'lippu', 'kansalaisuus']);
  }

  const laukku = [];
  const maara = 3 + Math.floor(Math.random() * 5);   // 3-7 tavaraa
  for (let i = 0; i < maara; i++) {
    laukku.push(arvo(TAVALLISET));
  }
  if (virhe === 'laukku') {
    laukku[Math.floor(Math.random() * laukku.length)] = arvo(KIELLETYT_TAVARAT);
  }

  const etunimi = arvo(['Matti', 'Aino', 'Omar', 'Liisa']);
  const sukunimi = arvo(['Laine', 'Virta', 'Koski', 'Aalto']);
  const henkilo = {
    etunimi: etunimi,
    sukunimi: sukunimi,
    portti: 'B' + (1 + Math.floor(Math.random() * 20)),
    laukku: laukku,
    kansalaisuus: arvo(SALLITUT_MAAT),
    voimassa: '2030-05-01',
    lippuEtunimi: etunimi,
    lippuSukunimi: sukunimi,
    lippuKentta: tiedot.kentta
  };
  if (virhe === 'passi') {
    henkilo.voimassa = '2020-01-01';
  }
  if (virhe === 'kansalaisuus') {
    henkilo.kansalaisuus = 'Norja';
  }
  if (virhe === 'lippu') {
    henkilo.lippuSukunimi = sukunimi + 'n';
  }
  return henkilo;
}

function vastaus(ok, hyva, huono) {
  if (ok) {
    return { ok: true, selitys: hyva };
  }
  return { ok: false, selitys: huono };
}

function tarkista(tiedot) {
  const m = tiedot.matkustaja;
  let laukkuOk = true;
  for (let i = 0; i < m.laukku.length; i++) {
    for (let j = 0; j < KIELLETYT_TAVARAT.length; j++) {
      if (m.laukku[i].nimi === KIELLETYT_TAVARAT[j].nimi) {
        laukkuOk = false;
      }
    }
  }
  const passiOk = m.voimassa >= tiedot.pvm && m.kansalaisuus !== 'Norja';
  const lippuOk = m.lippuEtunimi === m.etunimi && m.lippuSukunimi === m.sukunimi &&
    m.lippuKentta === tiedot.kentta;
  return {
    laukku: vastaus(laukkuOk, 'Laukku oli kunnossa.', 'Laukussa oli kielletty tavara.'),
    passi: vastaus(passiOk, 'Passi oli kunnossa.', 'Passi oli vanha tai kansalaisuus kielletty.'),
    lippu: vastaus(lippuOk, 'Lippu oli kunnossa.', 'Lippu ei vastannut passia tai kenttää.')
  };
}

function matkaTiedot(tiedot) {
  let hinta = 150;
  if (tiedot.maanosa) {
    hinta = 350;
  }
  for (let i = 0; i < KENTTALISTA.length; i++) {
    const k = KENTTALISTA[i];
    // joko valittu kenttä tai uuden maanosan ensimmäinen kenttä
    if (k.icao === tiedot.kohde || (!tiedot.kohde && k.maanosa === tiedot.maanosa)) {
      return { hinta: hinta, kohde: k.icao, maanosa: k.maanosa };
    }
  }
}
