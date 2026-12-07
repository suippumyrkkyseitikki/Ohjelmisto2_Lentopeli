'use strict';

// Kaikki pelin tiedot ja säännöt tulevat Flask-backendista.
const API_OSOITE = '';
let LENTOKENTAT = [];

async function lueJson(vastaus) {
  let data;
  try {
    data = await vastaus.json();
  } catch (virhe) {
    throw new Error('Palvelin palautti virheellisen vastauksen.');
  }
  if (!vastaus.ok) {
    throw new Error(data.virhe || 'Palvelupyyntö epäonnistui.');
  }
  return data;
}

async function haePalvelimelta(polku) {
  const vastaus = await fetch(API_OSOITE + polku, {
    credentials: 'same-origin',
    headers: { Accept: 'application/json' }
  });
  return lueJson(vastaus);
}

async function lahetaPalvelimelle(polku, tiedot) {
  const vastaus = await fetch(API_OSOITE + polku, {
    method: 'POST',
    credentials: 'same-origin',
    headers: {
      Accept: 'application/json',
      'Content-Type': 'application/json'
    },
    body: JSON.stringify(tiedot)
  });
  return lueJson(vastaus);
}

async function haeLentokentat() {
  LENTOKENTAT = await haePalvelimelta('/api/lentokentat');
  return LENTOKENTAT;
}
