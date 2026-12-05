'use strict';


// Yhteys taustapalveluun (Python, Flask). Käytetään fetch-komentoa ja async/await-rakennetta.
// Taustapalvelu hakee tiedot tietokannasta ja palauttaa ne JSON-muodossa.

const API_OSOITE = '';

// Kaikki lentokentät. Lista haetaan palvelimelta funktiolla haeLentokentat().
let LENTOKENTAT = [];

// Hakee lentokentät tietokannasta (GET /api/lentokentat)
async function haeLentokentat() {
  const vastaus = await fetch(API_OSOITE + '/api/lentokentat');
  if (!vastaus.ok) {
    throw new Error('Lentokenttien haku epäonnistui');
  }
  LENTOKENTAT = await vastaus.json();
}

// Lähettää tiedot palvelimelle (POST) ja palauttaa vastauksen JSON-oliona
async function lahetaPalvelimelle(osoite, tiedot) {
  const options = {
    body: JSON.stringify(tiedot),   // olio -> JSON-teksti
    method: 'POST',
    headers: {
      'Content-type': 'application/json',
    },
  };
  const vastaus = await fetch(API_OSOITE + osoite, options);
  const json = await vastaus.json();
  if (!vastaus.ok) {
    throw new Error(json.virhe || 'Palvelinvirhe');
  }
  return json;
}
