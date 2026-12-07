'use strict';

// Pelitila luetaan palvelimelta. Selaimessa käsitellään vain näyttöä ja valintoja.
let paiva = 1;
let nro = 0;
let maine = 0;
let maanosa = 'EU';
let kentta = 'EFHK';
let peliId = null;
let matkustaja = null;
let valinnat = {};
let tarkistetaan = false;
let matkalla = false;

const OSAT = ['laukku', 'passi', 'lippu'];
const HAHMOT = ['img/hahmo1.png', 'img/hahmo2.png', 'img/hahmo3.png'];
const OSIEN_NIMET = {
  laukku: 'Matkalaukku',
  passi: 'Passi',
  lippu: 'Lentolippu'
};

function naytaNakyma(nimi) {
  document.querySelectorAll('.nakyma').forEach((elementti) => {
    elementti.classList.toggle('piilossa', elementti.id !== nimi);
  });
  document.getElementById('virhe-viesti').classList.add('piilossa');
}

function naytaVirhe(teksti) {
  const laatikko = document.getElementById('virhe-viesti');
  laatikko.textContent = teksti;
  laatikko.classList.remove('piilossa');
}

function haeKentta(icao) {
  return LENTOKENTAT.find((lentokentta) => lentokentta.icao === icao);
}

function paivitaTilarivi() {
  document.getElementById('t-paiva').textContent = paiva;
  document.getElementById('t-maanosa').textContent = MAANOSAT[maanosa] || maanosa;
  document.getElementById('t-kentta').textContent = kentta;
  document.getElementById('t-maine').textContent = maine + '/100';
}

function asetaLista(elementti, rivit, muunna) {
  elementti.replaceChildren();
  rivit.forEach((rivi) => {
    const li = document.createElement('li');
    li.textContent = muunna ? muunna(rivi) : String(rivi);
    elementti.appendChild(li);
  });
}

async function uusiMatkustaja() {
  if (!peliId) {
    naytaVirhe('Pelitallennusta ei löytynyt. Kirjaudu sisään ja lataa sivu uudelleen.');
    return;
  }
  naytaNakyma('');
  try {
    matkustaja = await lahetaPalvelimelle('/api/matkustaja', { peli_id: peliId });
    valinnat = {};
    naytaMatkustaja();
  } catch (virhe) {
    naytaVirhe(virhe.message);
  }
}

function naytaMatkustaja() {
  const kentanTiedot = haeKentta(kentta);
  const lipunKentta = haeKentta(matkustaja.lippu_kentta);
  const kuva = HAHMOT[Math.floor(Math.random() * HAHMOT.length)];
  document.getElementById('hahmo').src = kuva;

  document.getElementById('ohje-kentta').textContent = kentanTiedot
    ? `${kentanTiedot.nimi} (${kentta})`
    : kentta;
  document.getElementById('ohje-pvm').textContent = paiva;
  asetaLista(document.getElementById('ohje-tavarat'), KIELLETYT_TAVARAT);
  asetaLista(document.getElementById('laukku-tavarat'), matkustaja.laukku || [], (esine) => esine.nimi);

  const kokoNimi = `${matkustaja.etunimi} ${matkustaja.sukunimi}`;
  document.getElementById('passi-nimi').textContent = kokoNimi;
  document.getElementById('passi-maa').textContent = matkustaja.kansalaisuus;
  document.getElementById('passi-syntynyt').textContent = matkustaja.syntymaaika || '—';
  document.getElementById('passi-voimassa').textContent = matkustaja.passi_vanhenee || '—';
  document.getElementById('lippu-nimi').textContent =
    `${matkustaja.lippu_etunimi} ${matkustaja.lippu_sukunimi}`;
  document.getElementById('lippu-kentta').textContent = lipunKentta
    ? `${lipunKentta.nimi} (${matkustaja.lippu_kentta})`
    : matkustaja.lippu_kentta;
  document.getElementById('lippu-paiva').textContent = matkustaja.lippu_paiva;
  document.getElementById('matkustaja-otsikko').textContent = `Matkustaja ${nro + 1}/5`;

  document.querySelectorAll('.valinta').forEach((nappi) => {
    nappi.classList.remove('valittu');
  });

  paivitaTilarivi();
  naytaNakyma('nakyma-tarkastus');
}

function valitse(osa, hyvaksy) {
  valinnat[osa] = hyvaksy;
  document.getElementById(osa + '-hyvaksy').classList.toggle('valittu', hyvaksy);
  document.getElementById(osa + '-hylkaa').classList.toggle('valittu', !hyvaksy);
}

async function vahvista() {
  if (OSAT.some((osa) => typeof valinnat[osa] !== 'boolean')) {
    naytaVirhe('Valitse Hyväksy tai Hylkää laukulle, passille ja lentolipulle.');
    return;
  }
  if (tarkistetaan) return;

  tarkistetaan = true;
  try {
    const tulos = await lahetaPalvelimelle('/api/tarkista', {
      peli_id: peliId,
      matkustaja_id: matkustaja.id,
      valinnat: valinnat
    });

    maine = tulos.maine;
    paiva = tulos.paiva;
    nro = tulos.matkustaja_maara;
    piirraTulos(tulos);
    paivitaTilarivi();
    naytaNakyma('nakyma-tulos');
  } catch (virhe) {
    naytaVirhe(virhe.message);
  } finally {
    tarkistetaan = false;
  }
}

function piirraTulos(tulos) {
  const lista = document.getElementById('tulos-lista');
  lista.replaceChildren();
  OSAT.forEach((osa) => {
    const li = document.createElement('li');
    const oikein = tulos.tulokset[osa];
    const odotettu = tulos.oikeat_vastaukset[osa] ? 'Hyväksy' : 'Hylkää';
    const oma = valinnat[osa] ? 'Hyväksy' : 'Hylkää';
    li.textContent = `${OSIEN_NIMET[osa]}: ${oikein ? 'oikein' : 'väärin'}. Valitsit ${oma}; oikea päätös oli ${odotettu}.`;
    lista.appendChild(li);
  });

  const muutos = tulos.maine_muutos;
  const etumerkki = muutos > 0 ? '+' : '';
  document.getElementById('tulos-boarding').textContent =
    `Maine ${etumerkki}${muutos}. Maine nyt ${tulos.maine}/100. Tulos tallennettiin.`;
  document.getElementById('seuraava-nappi').textContent =
    tulos.paiva_paattynyt ? 'Päätä työpäivä' : 'Seuraava matkustaja';
}

function seuraava() {
  if (nro >= 5) {
    paivanLoppu();
  } else {
    uusiMatkustaja();
  }
}

function paivanLoppu() {
  document.getElementById('paiva-teksti').textContent =
    `Päivä ${paiva} päättyi. Tarkastit viisi matkustajaa. Maine tässä maanosassa: ${maine}/100.`;
  naytaNakyma('nakyma-paiva');
}

async function naytaKohteet(maanosaValinta) {
  if (matkalla) return;
  naytaNakyma('');
  try {
    let polku = `/api/kohteet?peli_id=${encodeURIComponent(peliId)}`;
    if (maanosaValinta) polku += `&maanosa=${encodeURIComponent(maanosaValinta)}`;
    const data = await haePalvelimelta(polku);

    if (data.peli_voitettu) {
      naytaNakyma('nakyma-voitto');
      return;
    }

    if (data.maanosat && Object.keys(data.maanosat).length > 0) {
      document.getElementById('kohde-otsikko').textContent = 'Valitse uusi maanosa';
      document.getElementById('kohde-ohje').textContent = 'Olet saavuttanut täyden maineen. Valitse seuraava maanosa.';
      const valinnatMaanosille = Object.entries(data.maanosat).map(([koodi, nimi]) => ({ koodi, nimi }));
      piirraValinnat(valinnatMaanosille, (valinta) => naytaKohteet(valinta.koodi));
      naytaNakyma('nakyma-kohde');
      return;
    }

    document.getElementById('kohde-otsikko').textContent = 'Valitse uusi lentokenttä';
    document.getElementById('kohde-ohje').textContent = data.uusi_maanosa
      ? `Valitse kenttä maanosasta ${data.maanosa_nimi}.`
      : 'Valitse uusi kenttä nykyisestä maanosasta.';
    piirraValinnat(data.kohteet || [], (kohde) => {
      const nimi = kohde.municipality || kohde.name;
      return `${nimi} (${kohde.ident})`;
    }, matkusta);
    naytaNakyma('nakyma-kohde');
  } catch (virhe) {
    naytaVirhe(virhe.message);
  }
}

function piirraValinnat(vaihtoehdot, teksti, kasittelija) {
  const lista = document.getElementById('kohde-lista');
  lista.replaceChildren();
  vaihtoehdot.forEach((vaihtoehto) => {
    const nappi = document.createElement('button');
    nappi.type = 'button';
    nappi.className = 'btn btn-secondary';
    nappi.textContent = teksti(vaihtoehto);
    nappi.addEventListener('click', () => kasittelija(vaihtoehto));
    lista.appendChild(nappi);
  });
}

async function matkusta(kohde) {
  if (matkalla) return;
  matkalla = true;
  try {
    const tulos = await lahetaPalvelimelle('/api/matkusta', {
      peli_id: peliId,
      kohde: kohde.ident
    });
    paiva = tulos.paiva;
    nro = tulos.matkustaja_maara;
    kentta = tulos.lentokentan_ident;
    maanosa = tulos.maanosa;
    maine = tulos.maine;
    paivitaTilarivi();
    await uusiMatkustaja();
  } catch (virhe) {
    naytaVirhe(virhe.message);
  } finally {
    matkalla = false;
  }
}

function lisaaValintaNapit(osa) {
  document.getElementById(osa + '-hyvaksy').addEventListener('click', () => valitse(osa, true));
  document.getElementById(osa + '-hylkaa').addEventListener('click', () => valitse(osa, false));
}

OSAT.forEach(lisaaValintaNapit);
document.getElementById('aloita-nappi').addEventListener('click', uusiMatkustaja);
document.getElementById('vahvista-nappi').addEventListener('click', vahvista);
document.getElementById('seuraava-nappi').addEventListener('click', seuraava);
document.getElementById('kohde-nappi').addEventListener('click', () => naytaKohteet());

async function kaynnista() {
  try {
    await haeLentokentat();
    await lataaPeli();
    if (nro >= 5) {
      paivanLoppu();
    } else {
      naytaNakyma('nakyma-tervetuloa');
    }
  } catch (virhe) {
    naytaNakyma('nakyma-tervetuloa');
    naytaVirhe(`${virhe.message} Kirjaudu sisään ja lataa sivu uudelleen.`);
  }
}

kaynnista();
