from database import luo_yhteys
import random


MAANOSAT = {
    "EU": "Eurooppa",
    "AS": "Aasia",
    "AF": "Afrikka",
    "NA": "Pohjois-Amerikka",
    "SA": "Etelä-Amerikka",
    "OC": "Oseania"
}


# Haetaan yksittäisen lentokentän tiedot
def hae_lentokentta(icao_koodi):
    yhteys = luo_yhteys()
    kursori = yhteys.cursor(dictionary=True)

    try:
        kursori.execute("""
            SELECT ident, name, continent,
                   iso_country, municipality, iata_code
            FROM airport
            WHERE ident = %s
        """, (icao_koodi,))

        return kursori.fetchone()

    finally:
        kursori.close()
        yhteys.close()


# Haetaan maanosan keskisuuret ja suuret lentokentät
def hae_maanosan_lentokentat(maanosa):
    yhteys = luo_yhteys()
    kursori = yhteys.cursor(dictionary=True)

    try:
        kursori.execute("""
            SELECT ident, name, continent,
                   municipality, iso_country,
                   latitude_deg, longitude_deg
            FROM airport
            WHERE continent = %s
            AND type IN ('large_airport', 'medium_airport')
            ORDER BY name
        """, (maanosa,))

        return kursori.fetchall()

    finally:
        kursori.close()
        yhteys.close()


# Arvotaan viisi mahdollista matkakohdetta
def hae_matkakohteet(nykyinen_kentta, maanosa):
    lentokentat = hae_maanosan_lentokentat(maanosa)

    vaihtoehdot = [
        kentta for kentta in lentokentat
        if kentta["ident"] != nykyinen_kentta
    ]

    return random.sample(
        vaihtoehdot,
        min(5, len(vaihtoehdot))
    )


# Arvotaan väärä lentokenttä lentolippuun
def hae_satunnainen_vaara_lentokentta(nykyinen_kentta):
    kentta = hae_lentokentta(nykyinen_kentta)

    if kentta is None:
        return None

    vaihtoehdot = hae_matkakohteet(
        nykyinen_kentta,
        kentta["continent"]
    )

    if not vaihtoehdot:
        return None

    return random.choice(vaihtoehdot)["ident"]

# Tarkastetaan, onko päivä päättynyt
def onko_paiva_paattynyt(matkustaja_maara):
    return matkustaja_maara >= 5


# Tarkastetaan, onko maanosa suoritettu
def onko_maanosa_suoritettu(maine):
    return maine >= 100


# Haetaan suorittamattomat maanosat
def hae_vapaat_maanosat(suoritetut_maanosat):
    return {
        tunnus: nimi
        for tunnus, nimi in MAANOSAT.items()
        if tunnus not in suoritetut_maanosat
    }


# Tarkastetaan, onko pelaaja voittanut
def onko_peli_voitettu(suoritetut_maanosat):
    return all(
        maanosa in suoritetut_maanosat
        for maanosa in MAANOSAT
    )