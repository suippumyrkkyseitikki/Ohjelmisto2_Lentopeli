'use strict';

// Hakee tai luo kirjautuneelle käyttäjälle pelin.
async function lataaPeli() {
  const tieto = document.getElementById('tallennus-tieto');
  let pelit = await haePalvelimelta('/api/pelit');

  if (pelit.length === 0) {
    await lahetaPalvelimelle('/api/pelit', { nimi: 'Pelaaja' });
    pelit = await haePalvelimelta('/api/pelit');
  }

  if (pelit.length === 0) {
    throw new Error('Pelitallennusta ei voitu luoda.');
  }

  peliId = pelit[0].id;
  const peli = await haePalvelimelta('/api/pelit/' + peliId);

  paiva = peli.paiva;
  nro = peli.matkustaja_maara;
  kentta = peli.lentokentan_ident;

  const kentanTiedot = haeKentta(kentta);
  maanosa = kentanTiedot ? kentanTiedot.maanosa : 'EU';

  const maineTiedot = (peli.maanosat || []).find(
    (rivi) => rivi.maanosa === maanosa
  );
  maine = maineTiedot ? maineTiedot.maine : 0;
  paivitaTilarivi();
  tieto.textContent = 'Peli tallentuu automaattisesti tietokantaan.';
}
