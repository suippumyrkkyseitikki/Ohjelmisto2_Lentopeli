from functools import wraps
from flask import Blueprint, request, jsonify, session
from database import luo_yhteys
from game.matkustajat import luo_matkustaja
from game.matkustus import (
    MAANOSAT,
    onko_paiva_paattynyt,
    onko_maanosa_suoritettu,
    hae_vapaat_maanosat,
    onko_peli_voitettu,
    hae_matkakohteet
)
from game.tarkastus import arvioi_valinnat


peli = Blueprint("peli", __name__)


# ==========================================
# YHTEISET APUFUNKTIOT
# ==========================================

def virhe(viesti, status=400):
    return jsonify({"virhe": viesti}), status


def kelvollinen_id(tunnus):
    return type(tunnus) is int and tunnus > 0


def vaatii_kirjautumisen(funktio):
    @wraps(funktio)
    def kaare(*args, **kwargs):
        kayttaja_id = session.get("kayttaja_id")

        if kayttaja_id is None:
            return virhe("Kirjaudu ensin sisään.", 401)

        return funktio(kayttaja_id, *args, **kwargs)

    return kaare


def tietokantayhteys(funktio):
    @wraps(funktio)
    def kaare(*args, **kwargs):
        yhteys = luo_yhteys()

        try:
            kursori = yhteys.cursor(dictionary=True)

            try:
                return funktio(
                    yhteys, kursori, *args, **kwargs
                )

            except Exception:
                yhteys.rollback()
                raise

            finally:
                kursori.close()

        finally:
            yhteys.close()

    return kaare


def hae_pelaaja(kursori, peli_id, kayttaja_id,
                lukitse=False):

    kysely = """
        SELECT id, lentokentan_ident, paiva,
               matkustaja_maara, nykyinen_matkustaja_id
        FROM pelaaja
        WHERE id = %s AND kayttaja_id = %s
    """

    if lukitse:
        kysely += " FOR UPDATE"

    kursori.execute(kysely, (peli_id, kayttaja_id))

    return kursori.fetchone()


def hae_kentan_maanosa(kursori, kentta):

    kursori.execute("""
        SELECT continent
        FROM airport
        WHERE ident = %s
    """, (kentta,))

    lentokentta = kursori.fetchone()

    if lentokentta is None:
        return None

    return lentokentta["continent"]


def hae_maineet(kursori, peli_id):

    kursori.execute("""
        SELECT maanosa, maine
        FROM maanosa_maine
        WHERE player_id = %s
    """, (peli_id,))

    return {
        rivi["maanosa"]: rivi["maine"]
        for rivi in kursori.fetchall()
    }


def hae_suoritetut_maanosat(maineet):

    return [
        maanosa
        for maanosa, maine in maineet.items()
        if onko_maanosa_suoritettu(maine)
    ]


def matkustaminen_sallittu(pelaaja):

    return (
        onko_paiva_paattynyt(
            pelaaja["matkustaja_maara"]
        )
        and pelaaja["nykyinen_matkustaja_id"] is None
    )


def hae_matkalaukku(kursori, matkustaja_id,
                    tarkastukseen=False):

    sarakkeet = "tavara.id, tavara.nimi"

    if tarkastukseen:
        sarakkeet += ", tavara.kielletty"

    kursori.execute(f"""
        SELECT {sarakkeet}
        FROM matkalaukku
        JOIN tavara
            ON matkalaukku.tavara_id = tavara.id
        WHERE matkalaukku.matkustaja_id = %s
    """, (matkustaja_id,))

    return kursori.fetchall()


def tallenna_matkustaja(kursori, matkustaja,
                       peli_id, paiva):

    # Tallennetaan matkustaja pelaajan omaan peliin
    kursori.execute("""
        INSERT INTO matkustaja (
            passin_numero,
            player_id,
            paiva,
            etunimi,
            sukunimi,
            kansalaisuus,
            syntymaaika,
            passi_vanhenee,
            lippu_etunimi,
            lippu_sukunimi,
            lippu_kentta,
            lippu_paiva
        )
        VALUES (
            %s, %s, %s, %s, %s, %s,
            %s, %s, %s, %s, %s, %s
        )
    """, (
        matkustaja["passin_numero"],
        peli_id,
        paiva,
        matkustaja["etunimi"],
        matkustaja["sukunimi"],
        matkustaja["kansalaisuus"],
        matkustaja["syntymaaika"],
        matkustaja["passi_vanhenee"],
        matkustaja["lippu_etunimi"],
        matkustaja["lippu_sukunimi"],
        matkustaja["lippu_kentta"],
        matkustaja["lippu_paiva"]
    ))

    matkustaja_id = kursori.lastrowid

    # Tallennetaan matkalaukun sisältö
    for tavara in matkustaja["laukku"]:
        kursori.execute("""
            INSERT INTO matkalaukku (
                matkustaja_id, tavara_id
            )
            VALUES (%s, %s)
        """, (matkustaja_id, tavara["id"]))

    # Merkitään matkustaja tarkastettavaksi
    kursori.execute("""
        UPDATE pelaaja
        SET nykyinen_matkustaja_id = %s,
            matkalaukku_tarkastettu = FALSE,
            passi_tarkastettu = FALSE,
            lentolippu_tarkastettu = FALSE
        WHERE id = %s
    """, (matkustaja_id, peli_id))

    return matkustaja_id


# ==========================================
# MATKUSTAJAN HAKEMINEN
# ==========================================

@peli.route("/api/matkustaja", methods=["POST"])
@vaatii_kirjautumisen
@tietokantayhteys
def hae_matkustaja(yhteys, kursori, kayttaja_id):

    tiedot = request.get_json(silent=True)

    if not isinstance(tiedot, dict):
        return virhe("Virheelliset tiedot.")

    peli_id = tiedot.get("peli_id")

    if not kelvollinen_id(peli_id):
        return virhe(
            "Pelin tunnus puuttuu tai on virheellinen."
        )

    pelaaja = hae_pelaaja(
        kursori, peli_id, kayttaja_id, lukitse=True
    )

    if pelaaja is None:
        return virhe("Peliä ei löytynyt.", 404)

    if onko_paiva_paattynyt(pelaaja["matkustaja_maara"]):
        return virhe("Työpäivä on päättynyt.", 409)

    matkustaja_id = pelaaja["nykyinen_matkustaja_id"]

    # Luodaan uusi matkustaja vain tarvittaessa
    if matkustaja_id is None:

        matkustaja = luo_matkustaja(
            pelaaja["lentokentan_ident"],
            pelaaja["paiva"]
        )

        if matkustaja is None:
            return virhe("Matkustajia ei löytynyt.", 404)

        matkustaja_id = tallenna_matkustaja(
            kursori,
            matkustaja,
            peli_id,
            pelaaja["paiva"]
        )

    # Haetaan tallennetun matkustajan tiedot
    kursori.execute("""
        SELECT id, passin_numero, etunimi, sukunimi,
               kansalaisuus, syntymaaika, passi_vanhenee,
               lippu_etunimi, lippu_sukunimi,
               lippu_kentta, lippu_paiva
        FROM matkustaja
        WHERE id = %s AND player_id = %s
    """, (matkustaja_id, peli_id))

    matkustaja = kursori.fetchone()

    if matkustaja is None:
        return virhe(
            "Tallennettua matkustajaa ei löytynyt.", 404
        )

    matkustaja["laukku"] = hae_matkalaukku(
        kursori, matkustaja_id
    )

    # Muutetaan päivämäärät selaimelle sopiviksi
    for avain in ("syntymaaika", "passi_vanhenee"):
        if matkustaja[avain] is not None:
            matkustaja[avain] = (
                matkustaja[avain].isoformat()
            )

    yhteys.commit()

    return jsonify(matkustaja)


# ==========================================
# MATKUSTAJAN TARKASTAMINEN
# ==========================================

@peli.route("/api/tarkista", methods=["POST"])
@vaatii_kirjautumisen
@tietokantayhteys
def tarkista_matkustaja(yhteys, kursori, kayttaja_id):

    tiedot = request.get_json(silent=True)

    if not isinstance(tiedot, dict):
        return virhe("Virheelliset tiedot.")

    peli_id = tiedot.get("peli_id")
    matkustaja_id = tiedot.get("matkustaja_id")
    valinnat = tiedot.get("valinnat")

    if not kelvollinen_id(peli_id):
        return virhe("Virheellinen pelin tunnus.")

    if not kelvollinen_id(matkustaja_id):
        return virhe("Virheellinen matkustajan tunnus.")

    if not isinstance(valinnat, dict):
        return virhe("Tarkastusvalinnat puuttuvat.")

    for osa in ("laukku", "passi", "lippu"):
        if type(valinnat.get(osa)) is not bool:
            return virhe(
                "Tee kaikki kolme tarkastusvalintaa."
            )

    pelaaja = hae_pelaaja(
        kursori, peli_id, kayttaja_id, lukitse=True
    )

    if pelaaja is None:
        return virhe("Peliä ei löytynyt.", 404)

    if onko_paiva_paattynyt(pelaaja["matkustaja_maara"]):
        return virhe("Työpäivä on päättynyt.", 409)

    # Estetään saman matkustajan tarkastaminen uudelleen
    if pelaaja["nykyinen_matkustaja_id"] != matkustaja_id:
        return virhe(
            "Matkustaja ei ole enää tarkastettavana.", 409
        )

    kursori.execute("""
        SELECT *
        FROM matkustaja
        WHERE id = %s AND player_id = %s
    """, (matkustaja_id, peli_id))

    matkustaja = kursori.fetchone()

    if matkustaja is None:
        return virhe("Matkustajaa ei löytynyt.", 404)

    matkustaja["laukku"] = hae_matkalaukku(
        kursori, matkustaja_id, tarkastukseen=True
    )

    maanosa = hae_kentan_maanosa(
        kursori, pelaaja["lentokentan_ident"]
    )

    if maanosa is None:
        return virhe("Lentokenttää ei löytynyt.", 404)

    # Haetaan nykyinen maine
    kursori.execute("""
        SELECT maine
        FROM maanosa_maine
        WHERE player_id = %s AND maanosa = %s
        FOR UPDATE
    """, (peli_id, maanosa))

    maine_tiedot = kursori.fetchone()

    if maine_tiedot is None:
        return virhe("Mainepisteitä ei löytynyt.", 404)

    # Tarkastuslogiikka suoritetaan game-kansiossa
    tulos = arvioi_valinnat(
        matkustaja,
        valinnat,
        pelaaja["lentokentan_ident"],
        pelaaja["paiva"],
        maine_tiedot["maine"]
    )

    # Tallennetaan uusi maine
    kursori.execute("""
        UPDATE maanosa_maine
        SET maine = %s
        WHERE player_id = %s AND maanosa = %s
    """, (tulos["maine"], peli_id, maanosa))

    matkustaja_maara = pelaaja["matkustaja_maara"] + 1

    # Merkitään matkustajan tarkastus valmiiksi
    kursori.execute("""
        UPDATE pelaaja
        SET matkustaja_maara = %s,
            nykyinen_matkustaja_id = NULL,
            matkalaukku_tarkastettu = TRUE,
            passi_tarkastettu = TRUE,
            lentolippu_tarkastettu = TRUE
        WHERE id = %s
    """, (matkustaja_maara, peli_id))

    yhteys.commit()

    tulos["matkustaja_maara"] = matkustaja_maara
    tulos["paiva"] = pelaaja["paiva"]
    tulos["maanosa"] = maanosa
    tulos["paiva_paattynyt"] = onko_paiva_paattynyt(
        matkustaja_maara
    )

    return jsonify(tulos)


# ==========================================
# MATKAKOHTEIDEN HAKEMINEN
# ==========================================

@peli.route("/api/kohteet", methods=["GET"])
@vaatii_kirjautumisen
@tietokantayhteys
def hae_kohteet(yhteys, kursori, kayttaja_id):

    peli_id = request.args.get("peli_id", type=int)
    valittu_maanosa = request.args.get("maanosa")

    if not kelvollinen_id(peli_id):
        return virhe("Virheellinen pelin tunnus.")

    pelaaja = hae_pelaaja(
        kursori, peli_id, kayttaja_id
    )

    if pelaaja is None:
        return virhe("Peliä ei löytynyt.", 404)

    if not matkustaminen_sallittu(pelaaja):
        return virhe(
            "Työpäivä ei ole vielä päättynyt.", 409
        )

    nykyinen_maanosa = hae_kentan_maanosa(
        kursori, pelaaja["lentokentan_ident"]
    )

    if nykyinen_maanosa is None:
        return virhe("Lentokenttää ei löytynyt.", 404)

    maineet = hae_maineet(kursori, peli_id)
    maine = maineet.get(nykyinen_maanosa, 0)

    suoritetut_maanosat = hae_suoritetut_maanosat(
        maineet
    )

    # Tarkistetaan pelin voittoehto
    if onko_peli_voitettu(suoritetut_maanosat):
        return jsonify({
            "peli_voitettu": True,
            "suoritetut_maanosat": suoritetut_maanosat,
            "kohteet": []
        })

    # Jos maanosa on suoritettu, valitaan uusi maanosa
    if onko_maanosa_suoritettu(maine):

        vapaat_maanosat = hae_vapaat_maanosat(
            suoritetut_maanosat
        )

        if valittu_maanosa is None:
            return jsonify({
                "peli_voitettu": False,
                "uusi_maanosa": True,
                "maanosat": vapaat_maanosat,
                "kohteet": []
            })

        if valittu_maanosa not in vapaat_maanosat:
            return virhe("Maanosa ei ole valittavissa.")

        kohdemaanosa = valittu_maanosa

    else:

        if (
            valittu_maanosa is not None
            and valittu_maanosa != nykyinen_maanosa
        ):
            return virhe(
                "Et voi vielä vaihtaa maanosaa."
            )

        kohdemaanosa = nykyinen_maanosa

    # Arvotaan mahdolliset matkakohteet
    kohteet = hae_matkakohteet(
        pelaaja["lentokentan_ident"],
        kohdemaanosa
    )

    # Tallennetaan sallitut matkakohteet istuntoon
    session["matkakohteet"] = {
        "peli_id": peli_id,
        "paiva": pelaaja["paiva"],
        "lahtokentta": pelaaja["lentokentan_ident"],
        "kohteet": [
            kohde["ident"] for kohde in kohteet
        ]
    }

    return jsonify({
        "peli_voitettu": False,
        "uusi_maanosa": kohdemaanosa != nykyinen_maanosa,
        "maanosa": kohdemaanosa,
        "maanosa_nimi": MAANOSAT[kohdemaanosa],
        "maine": maine,
        "kohteet": kohteet
    })


# ==========================================
# MATKUSTAMINEN
# ==========================================

@peli.route("/api/matkusta", methods=["POST"])
@vaatii_kirjautumisen
@tietokantayhteys
def matkusta(yhteys, kursori, kayttaja_id):

    tiedot = request.get_json(silent=True)

    if not isinstance(tiedot, dict):
        return virhe("Virheelliset tiedot.")

    peli_id = tiedot.get("peli_id")
    kohde = tiedot.get("kohde")

    if not kelvollinen_id(peli_id):
        return virhe("Virheellinen pelin tunnus.")

    if not isinstance(kohde, str) or not kohde:
        return virhe("Valitse lentokenttä.")

    pelaaja = hae_pelaaja(
        kursori, peli_id, kayttaja_id, lukitse=True
    )

    if pelaaja is None:
        return virhe("Peliä ei löytynyt.", 404)

    if not matkustaminen_sallittu(pelaaja):
        return virhe(
            "Työpäivä ei ole vielä päättynyt.", 409
        )

    if kohde == pelaaja["lentokentan_ident"]:
        return virhe("Valitse uusi lentokenttä.")

    # Tarkistetaan, että kohde kuuluu arvottuihin kohteisiin
    sallitut = session.get("matkakohteet", {})

    if (
        sallitut.get("peli_id") != peli_id
        or sallitut.get("paiva") != pelaaja["paiva"]
        or sallitut.get("lahtokentta")
        != pelaaja["lentokentan_ident"]
        or kohde not in sallitut.get("kohteet", [])
    ):
        return virhe("Lentokenttä ei ole valittavissa.")

    nykyinen_maanosa = hae_kentan_maanosa(
        kursori, pelaaja["lentokentan_ident"]
    )

    if nykyinen_maanosa is None:
        return virhe(
            "Nykyistä lentokenttää ei löytynyt.", 404
        )

    # Haetaan uuden lentokentän tiedot
    kursori.execute("""
        SELECT ident, name, continent
        FROM airport
        WHERE ident = %s
        AND type IN ('large_airport', 'medium_airport')
    """, (kohde,))

    uusi_kentta = kursori.fetchone()

    if uusi_kentta is None:
        return virhe("Lentokenttää ei löytynyt.", 404)

    uusi_maanosa = uusi_kentta["continent"]

    maineet = hae_maineet(kursori, peli_id)
    nykyinen_maine = maineet.get(nykyinen_maanosa, 0)

    suoritetut_maanosat = hae_suoritetut_maanosat(
        maineet
    )

    if onko_peli_voitettu(suoritetut_maanosat):
        return virhe("Peli on jo voitettu.", 409)

    # Tarkistetaan maanosan vaihtamisen ehdot
    if onko_maanosa_suoritettu(nykyinen_maine):

        vapaat_maanosat = hae_vapaat_maanosat(
            suoritetut_maanosat
        )

        if uusi_maanosa not in vapaat_maanosat:
            return virhe("Valitse suorittamaton maanosa.")

    else:

        if uusi_maanosa != nykyinen_maanosa:
            return virhe(
                "Maine ei riitä maanosan vaihtamiseen."
            )

    # Aloitetaan uusi pelipäivä
    uusi_paiva = pelaaja["paiva"] + 1

    kursori.execute("""
        UPDATE pelaaja
        SET lentokentan_ident = %s,
            paiva = %s,
            matkustaja_maara = 0,
            nykyinen_matkustaja_id = NULL,
            matkalaukku_tarkastettu = FALSE,
            passi_tarkastettu = FALSE,
            lentolippu_tarkastettu = FALSE
        WHERE id = %s
    """, (kohde, uusi_paiva, peli_id))

    yhteys.commit()

    session.pop("matkakohteet", None)

    return jsonify({
        "viesti": "Matkustaminen onnistui.",
        "lentokentan_ident": kohde,
        "lentokentan_nimi": uusi_kentta["name"],
        "maanosa": uusi_maanosa,
        "maine": maineet.get(uusi_maanosa, 0),
        "paiva": uusi_paiva,
        "matkustaja_maara": 0,
        "uusi_maanosa": uusi_maanosa != nykyinen_maanosa,
        "suoritetut_maanosat": suoritetut_maanosat
    })


# ==========================================
# LENTOKENTTIEN HAKEMINEN KARTALLE
# ==========================================

@peli.route("/api/lentokentat", methods=["GET"])
@tietokantayhteys
def hae_lentokentat(yhteys, kursori):

    kursori.execute("""
        SELECT
            ident AS icao,
            name AS nimi,
            municipality AS kaupunki,
            iso_country AS maa,
            continent AS maanosa,
            latitude_deg AS lat,
            longitude_deg AS lon
        FROM airport
        WHERE type IN ('large_airport', 'medium_airport')
        AND continent IN ('EU', 'AS', 'AF', 'NA', 'SA', 'OC')
        ORDER BY name
    """)

    return jsonify(kursori.fetchall())