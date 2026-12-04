'use strict';

// Kirjautuminen, rekisteröityminen ja uloskirjautuminen (backendin auth.py)

async function laheta(osoite) {
  const viesti = document.getElementById('viesti');
  const tiedot = {
    kayttajatunnus: document.getElementById('tunnus').value,
    salasana: document.getElementById('salasana').value
  };
  try {
    const vastaus = await fetch(osoite, {
      method: 'POST',
      headers: { 'Content-type': 'application/json' },
      body: JSON.stringify(tiedot)
    });
    const json = await vastaus.json();
    if (!vastaus.ok) {
      throw new Error(json.virhe);
    }
    viesti.innerText = json.viesti;
  } catch (virhe) {
    viesti.innerText = 'Virhe: ' + virhe.message;
  }
}

document.getElementById('lomake').addEventListener('submit', function (evt) {
  evt.preventDefault();
  laheta('/api/kirjaudu');
});
document.getElementById('rekisteroidy').addEventListener('click', function () {
  laheta('/api/rekisteroidy');
});
document.getElementById('ulos').addEventListener('click', function () {
  laheta('/api/uloskirjaudu');
});
