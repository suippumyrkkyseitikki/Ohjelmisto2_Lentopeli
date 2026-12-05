'use strict';

// Pelin kiinteät listat: kielletyt tavarat ja maanosat

// Kielletyt tavarat (pitää hylätä)
const KIELLETYT_TAVARAT = [
  { nimi: 'Veitsi', emoji: '🔪' },
  { nimi: 'Ilotulite', emoji: '🧨' },
  { nimi: 'Bensiinikanisteri', emoji: '⛽' },
  { nimi: 'Kirves', emoji: '🪓' },
  { nimi: 'Ase', emoji: '🔫' },
  { nimi: 'Kaasupullo', emoji: '🧯' },
  { nimi: 'Vaarallinen kemikaali', emoji: '🧪' },
  { nimi: 'Pippurisumute', emoji: '💨' }
];

// Maanosien koodit (kuten tietokannassa) ja suomenkieliset nimet
const MAANOSAT = {
  EU: 'Eurooppa',
  AS: 'Aasia',
  NA: 'Pohjois-Amerikka',
  SA: 'Etelä-Amerikka',
  AF: 'Afrikka',
  OC: 'Oseania'
};

// Maanosien koodit listana (käytetään silmukoissa)
const MAANOSA_KOODIT = ['EU', 'AS', 'NA', 'SA', 'AF', 'OC'];
