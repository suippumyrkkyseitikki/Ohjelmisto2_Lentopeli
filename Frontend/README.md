# Lentokenttäpeli – frontend

Frontend toimii Flask-backendin kautta. Avaa sivut Flask-palvelimen osoitteesta, älä Live Serverillä, jotta kirjautumisen istuntoeväste toimii.

## Pelin käyttöliittymän vastuut

- HTML ja CSS näyttävät sivut ja pelinäkymät.
- JavaScript kerää valinnat, lähettää ne backendin API-reiteille ja näyttää vastaukset.
- Python-backend luo matkustajat, tarkistaa päätökset, laskee maineen ja tallentaa pelin.
- Pelissä ei käytetä rahaa.

## Käytetyt reitit

- `GET/POST /api/pelit` ja `GET /api/pelit/<id>` pelin hakemiseen ja luomiseen
- `GET /api/lentokentat` kartan kenttiin
- `POST /api/matkustaja` matkustajan hakemiseen
- `POST /api/tarkista` kaikkien kolmen valinnan tarkistamiseen ja tallentamiseen
- `GET /api/kohteet` sallittujen maanosien ja lentokenttien hakuun
- `POST /api/matkusta` kentän vaihtamiseen ja uuden päivän aloittamiseen

Käynnistä Flask backend-projektin ohjeiden mukaan ja avaa esimerkiksi `/kirjaudu.html` tai `/game.html` samalla palvelimella.
