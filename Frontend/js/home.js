'use strict';

// Etusivun kartta (Leaflet), kuten materiaalin BOM-DOM-event-luvussa

async function piirraKartta() {
  await haeLentokentat();
  const kartta = L.map('kartta').setView([50, 10], 4);
  L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '&copy; OpenStreetMap'
  }).addTo(kartta);

  for (let i = 0; i < LENTOKENTAT.length; i++) {
    const kentta = LENTOKENTAT[i];
    L.marker([kentta.lat, kentta.lon]).addTo(kartta)
      .bindPopup(kentta.kaupunki + ' (' + kentta.icao + ')');
  }
}

async function kaynnista() {
  try {
    await piirraKartta();
  } catch (virhe) {
    document.getElementById('kartta').innerText = 'Karttaa ei voitu näyttää.';
  }
}

kaynnista();
