'use strict';

// Hakee kirjautuneen pelaajan pelin backendista. Käyttää game.js:n muuttujia.
async function lataaPeli() {
  const tieto = document.getElementById('tallennus-tieto');
  try {
    let vastaus = await fetch('/api/pelit');
    if (!vastaus.ok) {
      throw new Error('Et ole kirjautunut');
    }
    let pelit = await vastaus.json();

    // Jos pelaajalla ei ole vielä peliä, luodaan uusi
    if (pelit.length === 0) {
      vastaus = await fetch('/api/pelit', {
        method: 'POST',
        headers: { 'Content-type': 'application/json' },
        body: JSON.stringify({ nimi: 'Pelaaja' })
      });
      if (!vastaus.ok) {
        throw new Error('Pelin luonti epäonnistui');
      }
      vastaus = await fetch('/api/pelit');
      pelit = await vastaus.json();
    }

    vastaus = await fetch('/api/pelit/' + pelit[0].id);
    if (!vastaus.ok) {
      throw new Error('Pelin haku epäonnistui');
    }
    const peli = await vastaus.json();

    paiva = peli.paiva;
    raha = peli.raha;
    const tiedot = haeKentta(peli.lentokentan_ident);
    if (tiedot) {
      kentta = tiedot.icao;
      maanosa = tiedot.maanosa;
    }
    for (let i = 0; i < peli.maanosat.length; i++) {
      if (peli.maanosat[i].maanosa === maanosa) {
        maine = peli.maanosat[i].maine;
      }
    }
    paivitaTilarivi();
    tieto.innerText = 'Peli haettiin tietokannasta. Edistymistä ei vielä tallenneta.';
  } catch (virhe) {
    tieto.innerText = 'Pelaat ilman tallennusta. Kirjaudu, niin peli haetaan tietokannasta.';
  }
}
