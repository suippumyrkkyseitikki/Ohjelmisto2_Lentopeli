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


@peli.route("/api/matkustaja", methods=["POST"])
def hae_matkustaja():

    kayttaja_id = session.get("kayttaja_id")

    if kayttaja_id is None:
        return jsonify({
            "virhe": "Kirjaudu ensin sisään."
        }), 401

    tiedot = request.get_json(silent=True)

    if not isinstance(tiedot, dict):
        return jsonify({
            "virhe": "Virheelliset tiedot."
        }), 400

    peli_id = tiedot.get("peli_id")

    if type(peli_id) is not int or peli_id <= 0:
        return jsonify({
            "virhe": "Pelin tunnus puuttuu tai on virheellinen."
        }), 400

    yhteys = luo_yhteys()
    kursori = yhteys.cursor(dictionary=True)

    try:
        # Haetaan pelaajan pelitilanne
        kursori.execute("""
            SELECT id, lentokentan_ident, paiva,
                   matkustaja_maara, nykyinen_matkustaja_id
            FROM pelaaja
            WHERE id = %s AND kayttaja_id = %s
            FOR UPDATE
        """, (peli_id, kayttaja_id))

        pelaaja = kursori.fetchone()

        if pelaaja is None:
            return jsonify({
                "virhe": "Peliä ei löytynyt."
            }), 404

        # Tarkistetaan, onko päivän matkustajat tarkastettu
        if onko_paiva_paattynyt(pelaaja["matkustaja_maara"]):
            return jsonify({
                "virhe": "Työpäivä on päättynyt."
            }), 409

        matkustaja_id = pelaaja["nykyinen_matkustaja_id"]

        # Luodaan uusi matkustaja, jos tarkastus ei ole kesken
        if matkustaja_id is None:

            matkustaja = luo_matkustaja(
                pelaaja["lentokentan_ident"],
                pelaaja["paiva"]
            )

            if matkustaja is None:
                return jsonify({
                    "virhe": "Matkustajia ei löytynyt."
                }), 404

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
                pelaaja["paiva"],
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

            # Tallennetaan matkalaukun tavarat
            for tavara in matkustaja["laukku"]:
                kursori.execute("""
                    INSERT INTO matkalaukku (
                        matkustaja_id, tavara_id
                    )
                    VALUES (%s, %s)
                """, (matkustaja_id, tavara["id"]))

            # Tallennetaan nykyinen matkustaja pelaajalle
            kursori.execute("""
                UPDATE pelaaja
                SET nykyinen_matkustaja_id = %s,
                    matkalaukku_tarkastettu = FALSE,
                    passi_tarkastettu = FALSE,
                    lentolippu_tarkastettu = FALSE
                WHERE id = %s
            """, (matkustaja_id, peli_id))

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
            return jsonify({
                "virhe": "Tallennettua matkustajaa ei löytynyt."
            }), 404

        # Haetaan matkustajan matkalaukun sisältö
        kursori.execute("""
            SELECT tavara.id, tavara.nimi
            FROM matkalaukku
            JOIN tavara
                ON matkalaukku.tavara_id = tavara.id
            WHERE matkalaukku.matkustaja_id = %s
        """, (matkustaja_id,))

        matkustaja["laukku"] = kursori.fetchall()

        # Muutetaan päivämäärät selaimelle sopivaan muotoon
        for avain in ("syntymaaika", "passi_vanhenee"):
            if matkustaja[avain] is not None:
                matkustaja[avain] = matkustaja[avain].isoformat()

        yhteys.commit()

        return jsonify(matkustaja)

    except Exception:
        yhteys.rollback()
        raise

    finally:
        kursori.close()
        yhteys.close()

@peli.route("/api/tarkista", methods=["POST"])
def tarkista_matkustaja():

    kayttaja_id = session.get("kayttaja_id")

    if kayttaja_id is None:
        return jsonify({
            "virhe": "Kirjaudu ensin sisään."
        }), 401

    tiedot = request.get_json(silent=True)

    if not isinstance(tiedot, dict):
        return jsonify({
            "virhe": "Virheelliset tiedot."
        }), 400

    peli_id = tiedot.get("peli_id")
    matkustaja_id = tiedot.get("matkustaja_id")
    valinnat = tiedot.get("valinnat")

    if type(peli_id) is not int or peli_id <= 0:
        return jsonify({
            "virhe": "Virheellinen pelin tunnus."
        }), 400

    if type(matkustaja_id) is not int or matkustaja_id <= 0:
        return jsonify({
            "virhe": "Virheellinen matkustajan tunnus."
        }), 400

    # Varmistetaan, että kaikki kolme valintaa on tehty
    if not isinstance(valinnat, dict):
        return jsonify({
            "virhe": "Tarkastusvalinnat puuttuvat."
        }), 400

    for osa in ("laukku", "passi", "lippu"):
        if type(valinnat.get(osa)) is not bool:
            return jsonify({
                "virhe": "Tee kaikki kolme tarkastusvalintaa."
            }), 400

    yhteys = luo_yhteys()
    kursori = yhteys.cursor(dictionary=True)

    try:
        # Haetaan pelaajan nykyinen pelitilanne
        kursori.execute("""
            SELECT id, lentokentan_ident, paiva,
                   matkustaja_maara, nykyinen_matkustaja_id
            FROM pelaaja
            WHERE id = %s AND kayttaja_id = %s
            FOR UPDATE
        """, (peli_id, kayttaja_id))

        pelaaja = kursori.fetchone()

        if pelaaja is None:
            return jsonify({
                "virhe": "Peliä ei löytynyt."
            }), 404

        if onko_paiva_paattynyt(pelaaja["matkustaja_maara"]):
            return jsonify({
                "virhe": "Työpäivä on päättynyt."
            }), 409

        # Estetään saman matkustajan tarkastaminen uudelleen
        if pelaaja["nykyinen_matkustaja_id"] != matkustaja_id:
            return jsonify({
                "virhe": "Matkustaja ei ole enää tarkastettavana."
            }), 409

        # Haetaan matkustajan oikeat tiedot tietokannasta
        kursori.execute("""
            SELECT *
            FROM matkustaja
            WHERE id = %s AND player_id = %s
        """, (matkustaja_id, peli_id))

        matkustaja = kursori.fetchone()

        if matkustaja is None:
            return jsonify({
                "virhe": "Matkustajaa ei löytynyt."
            }), 404

        # Haetaan matkalaukku ja tavaroiden kielletty-arvot
        kursori.execute("""
            SELECT tavara.id, tavara.nimi, tavara.kielletty
            FROM matkalaukku
            JOIN tavara
                ON matkalaukku.tavara_id = tavara.id
            WHERE matkalaukku.matkustaja_id = %s
        """, (matkustaja_id,))

        matkustaja["laukku"] = kursori.fetchall()

        # Selvitetään nykyinen maanosa
        kursori.execute("""
            SELECT continent
            FROM airport
            WHERE ident = %s
        """, (pelaaja["lentokentan_ident"],))

        lentokentta = kursori.fetchone()

        if lentokentta is None:
            return jsonify({
                "virhe": "Lentokenttää ei löytynyt."
            }), 404

        maanosa = lentokentta["continent"]

        # Haetaan pelaajan nykyinen maine
        kursori.execute("""
            SELECT maine
            FROM maanosa_maine
            WHERE player_id = %s AND maanosa = %s
            FOR UPDATE
        """, (peli_id, maanosa))

        maine_tiedot = kursori.fetchone()

        if maine_tiedot is None:
            return jsonify({
                "virhe": "Mainepisteitä ei löytynyt."
            }), 404

        maine = maine_tiedot["maine"]

        # Käytetään aikaisemmin tehtyä Python-tarkastuslogiikkaa
        tulos = arvioi_valinnat(
            matkustaja,
            valinnat,
            pelaaja["lentokentan_ident"],
            pelaaja["paiva"],
            maine
        )

        # Tallennetaan uusi maine
        kursori.execute("""
            UPDATE maanosa_maine
            SET maine = %s
            WHERE player_id = %s AND maanosa = %s
        """, (tulos["maine"], peli_id, maanosa))

        # Kasvatetaan tarkastettujen matkustajien määrää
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

        # Lisätään vastaukseen pelin etenemistiedot
        tulos["matkustaja_maara"] = matkustaja_maara
        tulos["paiva"] = pelaaja["paiva"]
        tulos["maanosa"] = maanosa

        tulos["paiva_paattynyt"] = onko_paiva_paattynyt(
            matkustaja_maara
        )

        return jsonify(tulos)

    except Exception:
        yhteys.rollback()
        raise

    finally:
        kursori.close()
        yhteys.close()

@peli.route("/api/kohteet", methods=["GET"])
def hae_kohteet():

    kayttaja_id = session.get("kayttaja_id")

    if kayttaja_id is None:
        return jsonify({
            "virhe": "Kirjaudu ensin sisään."
        }), 401

    peli_id = request.args.get("peli_id", type=int)
    valittu_maanosa = request.args.get("maanosa")

    if peli_id is None or peli_id <= 0:
        return jsonify({
            "virhe": "Virheellinen pelin tunnus."
        }), 400

    yhteys = luo_yhteys()
    kursori = yhteys.cursor(dictionary=True)

    try:
        # Haetaan pelaajan pelitilanne
        kursori.execute("""
            SELECT id, lentokentan_ident, paiva,
                   matkustaja_maara, nykyinen_matkustaja_id
            FROM pelaaja
            WHERE id = %s AND kayttaja_id = %s
        """, (peli_id, kayttaja_id))

        pelaaja = kursori.fetchone()

        if pelaaja is None:
            return jsonify({
                "virhe": "Peliä ei löytynyt."
            }), 404

        # Matkustaminen sallitaan vasta päivän päätyttyä
        if (
            not onko_paiva_paattynyt(
                pelaaja["matkustaja_maara"]
            )
            or pelaaja["nykyinen_matkustaja_id"] is not None
        ):
            return jsonify({
                "virhe": "Työpäivä ei ole vielä päättynyt."
            }), 409

        # Selvitetään nykyinen maanosa
        kursori.execute("""
            SELECT continent
            FROM airport
            WHERE ident = %s
        """, (pelaaja["lentokentan_ident"],))

        lentokentta = kursori.fetchone()

        if lentokentta is None:
            return jsonify({
                "virhe": "Lentokenttää ei löytynyt."
            }), 404

        nykyinen_maanosa = lentokentta["continent"]

        # Haetaan kaikkien maanosien maineet
        kursori.execute("""
            SELECT maanosa, maine
            FROM maanosa_maine
            WHERE player_id = %s
        """, (peli_id,))

        maineet = {
            rivi["maanosa"]: rivi["maine"]
            for rivi in kursori.fetchall()
        }

        maine = maineet.get(nykyinen_maanosa, 0)

        # Selvitetään suoritetut maanosat
        suoritetut_maanosat = [
            maanosa
            for maanosa, pisteet in maineet.items()
            if onko_maanosa_suoritettu(pisteet)
        ]

        # Tarkistetaan, onko peli voitettu
        if onko_peli_voitettu(suoritetut_maanosat):
            return jsonify({
                "peli_voitettu": True,
                "suoritetut_maanosat": suoritetut_maanosat,
                "kohteet": []
            })

        # Jos nykyinen maanosa on suoritettu
        if onko_maanosa_suoritettu(maine):

            vapaat_maanosat = hae_vapaat_maanosat(
                suoritetut_maanosat
            )

            # Pelaaja ei ole vielä valinnut uutta maanosaa
            if valittu_maanosa is None:
                return jsonify({
                    "peli_voitettu": False,
                    "uusi_maanosa": True,
                    "maanosat": vapaat_maanosat,
                    "kohteet": []
                })

            # Tarkistetaan, että valittu maanosa on sallittu
            if valittu_maanosa not in vapaat_maanosat:
                return jsonify({
                    "virhe": "Maanosa ei ole valittavissa."
                }), 400

            kohdemaanosa = valittu_maanosa

        else:
            # Maine ei vielä riitä maanosan vaihtamiseen
            if (
                valittu_maanosa is not None
                and valittu_maanosa != nykyinen_maanosa
            ):
                return jsonify({
                    "virhe": "Et voi vielä vaihtaa maanosaa."
                }), 400

            kohdemaanosa = nykyinen_maanosa

        # Arvotaan mahdolliset lentokentät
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
            "uusi_maanosa": (
                kohdemaanosa != nykyinen_maanosa
            ),
            "maanosa": kohdemaanosa,
            "maanosa_nimi": MAANOSAT[kohdemaanosa],
            "maine": maine,
            "kohteet": kohteet
        })

    finally:
        kursori.close()
        yhteys.close()


@peli.route("/api/matkusta", methods=["POST"])
def matkusta():

    kayttaja_id = session.get("kayttaja_id")

    if kayttaja_id is None:
        return jsonify({
            "virhe": "Kirjaudu ensin sisään."
        }), 401

    tiedot = request.get_json(silent=True)

    if not isinstance(tiedot, dict):
        return jsonify({
            "virhe": "Virheelliset tiedot."
        }), 400

    peli_id = tiedot.get("peli_id")
    kohde = tiedot.get("kohde")

    if type(peli_id) is not int or peli_id <= 0:
        return jsonify({
            "virhe": "Virheellinen pelin tunnus."
        }), 400

    if not isinstance(kohde, str) or not kohde:
        return jsonify({
            "virhe": "Valitse lentokenttä."
        }), 400

    yhteys = luo_yhteys()
    kursori = yhteys.cursor(dictionary=True)

    try:
        # Haetaan pelaajan nykyinen pelitilanne
        kursori.execute("""
            SELECT id, lentokentan_ident, paiva,
                   matkustaja_maara, nykyinen_matkustaja_id
            FROM pelaaja
            WHERE id = %s AND kayttaja_id = %s
            FOR UPDATE
        """, (peli_id, kayttaja_id))

        pelaaja = kursori.fetchone()

        if pelaaja is None:
            return jsonify({
                "virhe": "Peliä ei löytynyt."
            }), 404

        # Tarkistetaan, että työpäivä on päättynyt
        if (
            not onko_paiva_paattynyt(
                pelaaja["matkustaja_maara"]
            )
            or pelaaja["nykyinen_matkustaja_id"] is not None
        ):
            return jsonify({
                "virhe": "Työpäivä ei ole vielä päättynyt."
            }), 409

        # Nykyiselle lentokentälle ei voi jäädä
        if kohde == pelaaja["lentokentan_ident"]:
            return jsonify({
                "virhe": "Valitse uusi lentokenttä."
            }), 400

        # Tarkistetaan arvotut matkakohteet
        sallitut = session.get("matkakohteet", {})

        if (
            sallitut.get("peli_id") != peli_id
            or sallitut.get("paiva") != pelaaja["paiva"]
            or sallitut.get("lahtokentta")
            != pelaaja["lentokentan_ident"]
            or kohde not in sallitut.get("kohteet", [])
        ):
            return jsonify({
                "virhe": "Lentokenttä ei ole valittavissa."
            }), 400

        # Haetaan nykyisen lentokentän maanosa
        kursori.execute("""
            SELECT continent
            FROM airport
            WHERE ident = %s
        """, (pelaaja["lentokentan_ident"],))

        nykyinen_kentta = kursori.fetchone()

        if nykyinen_kentta is None:
            return jsonify({
                "virhe": "Nykyistä lentokenttää ei löytynyt."
            }), 404

        nykyinen_maanosa = nykyinen_kentta["continent"]

        # Haetaan valitun lentokentän tiedot
        kursori.execute("""
            SELECT ident, name, continent
            FROM airport
            WHERE ident = %s
            AND type IN ('large_airport', 'medium_airport')
        """, (kohde,))

        uusi_kentta = kursori.fetchone()

        if uusi_kentta is None:
            return jsonify({
                "virhe": "Lentokenttää ei löytynyt."
            }), 404

        uusi_maanosa = uusi_kentta["continent"]

        # Haetaan maanosien mainepisteet
        kursori.execute("""
            SELECT maanosa, maine
            FROM maanosa_maine
            WHERE player_id = %s
        """, (peli_id,))

        maineet = {
            rivi["maanosa"]: rivi["maine"]
            for rivi in kursori.fetchall()
        }

        nykyinen_maine = maineet.get(
            nykyinen_maanosa, 0
        )

        suoritetut_maanosat = [
            maanosa
            for maanosa, maine in maineet.items()
            if onko_maanosa_suoritettu(maine)
        ]

        # Tarkistetaan, onko peli jo voitettu
        if onko_peli_voitettu(suoritetut_maanosat):
            return jsonify({
                "virhe": "Peli on jo voitettu."
            }), 409

        # Jos nykyinen maanosa on suoritettu,
        # täytyy valita uusi suorittamaton maanosa
        if onko_maanosa_suoritettu(nykyinen_maine):

            vapaat_maanosat = hae_vapaat_maanosat(
                suoritetut_maanosat
            )

            if uusi_maanosa not in vapaat_maanosat:
                return jsonify({
                    "virhe": "Valitse suorittamaton maanosa."
                }), 400

        else:
            # Muuten pysytään nykyisessä maanosassa
            if uusi_maanosa != nykyinen_maanosa:
                return jsonify({
                    "virhe": "Maine ei riitä maanosan vaihtamiseen."
                }), 400

        # Aloitetaan uusi pelipäivä
        uusi_paiva = pelaaja["paiva"] + 1

        # Tallennetaan uusi lentokenttä ja pelipäivä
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

        # Poistetaan edellisen päivän matkakohteet
        session.pop("matkakohteet", None)

        return jsonify({
            "viesti": "Matkustaminen onnistui.",
            "lentokentan_ident": kohde,
            "lentokentan_nimi": uusi_kentta["name"],
            "maanosa": uusi_maanosa,
            "maine": maineet.get(uusi_maanosa, 0),
            "paiva": uusi_paiva,
            "matkustaja_maara": 0,
            "uusi_maanosa": (
                uusi_maanosa != nykyinen_maanosa
            ),
            "suoritetut_maanosat": suoritetut_maanosat
        })

    except Exception:
        yhteys.rollback()
        raise

    finally:
        kursori.close()
        yhteys.close()

@peli.route("/api/lentokentat", methods=["GET"])
def hae_lentokentat():

    yhteys = luo_yhteys()
    kursori = yhteys.cursor(dictionary=True)

    try:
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

    finally:
        kursori.close()
        yhteys.close()