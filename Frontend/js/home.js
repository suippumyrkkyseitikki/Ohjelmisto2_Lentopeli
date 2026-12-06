'use strict';



async function piirraKartta() {
  await haeLentokentat();
  const kartta = L.map('kartta').setView([50, 10], 4);
  L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '&copy; OpenStreetMap'
  }).addTo(kartta);

  const ryhmat = new L.MarkerClusterGroup({
    chunkedLoading: true,
    maxClusterRadius: 55,
    showCoverageOnHover: false,
    clusterLabel: ryhma => `${ryhma.getChildCount()} lentokenttää`
  });
  const merkit = LENTOKENTAT.map(kentta =>
    L.marker([kentta.lat, kentta.lon])
      .bindPopup(kentta.kaupunki + ' (' + kentta.icao + ')')
  );

  ryhmat.addLayers(merkit);
  kartta.addLayer(ryhmat);
}

async function kaynnista() {
  try {
    await piirraKartta();
  } catch (virhe) {
    document.getElementById('kartta').innerText = 'Karttaa ei voitu näyttää.';
  }
}

kaynnista();
