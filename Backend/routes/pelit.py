from flask import Blueprint, request, jsonify, session
from database import luo_yhteys
from game.matkustus import MAANOSAT


pelit = Blueprint("pelit", __name__)


# Haetaan kirjautuneen käyttäjän pelitallennukset
@pelit.route("/api/pelit", methods=["GET"])
def hae_pelit():

    kayttaja_id = session.get("kayttaja_id")

    if kayttaja_id is None:
        return jsonify({
            "virhe": "Kirjaudu ensin sisään."
        }), 401

    yhteys = luo_yhteys()
    kursori = yhteys.cursor(dictionary=True)

    try:
        kursori.execute("""
            SELECT id, nimi, lentokentan_ident,
                   paiva, matkustaja_maara
            FROM pelaaja
            WHERE kayttaja_id = %s
            ORDER BY id
        """, (kayttaja_id,))

        return jsonify(kursori.fetchall())

    finally:
        kursori.close()
        yhteys.close()


# Luodaan uusi pelitallennus
@pelit.route("/api/pelit", methods=["POST"])
def luo_peli():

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

    nimi = tiedot.get("nimi", "")

    if not isinstance(nimi, str):
        return jsonify({
            "virhe": "Virheellinen nimi."
        }), 400

    nimi = nimi.strip()

    if not nimi or len(nimi) > 50:
        return jsonify({
            "virhe": "Anna nimi, jonka pituus on 1–50 merkkiä."
        }), 400

    yhteys = luo_yhteys()
    kursori = yhteys.cursor(dictionary=True)

    try:
        # Luodaan pelaaja tietokantaan
        kursori.execute("""
            INSERT INTO pelaaja (
                nimi,
                lentokentan_ident,
                paiva,
                kayttaja_id,
                matkustaja_maara
            )
            VALUES (%s, %s, %s, %s, %s)
        """, (nimi, "EFHK", 1, kayttaja_id, 0))

        peli_id = kursori.lastrowid

        # Luodaan jokaiselle maanosalle oma maine
        for maanosa in MAANOSAT:
            kursori.execute("""
                INSERT INTO maanosa_maine (
                    player_id, maanosa, maine
                )
                VALUES (%s, %s, %s)
            """, (peli_id, maanosa, 0))

        yhteys.commit()

        return jsonify({
            "viesti": "Uusi peli luotu.",
            "id": peli_id,
            "nimi": nimi
        }), 201

    except Exception:
        yhteys.rollback()
        raise

    finally:
        kursori.close()
        yhteys.close()


# Haetaan yksittäisen pelitallennuksen tiedot
@pelit.route("/api/pelit/<int:peli_id>", methods=["GET"])
def hae_peli(peli_id):

    kayttaja_id = session.get("kayttaja_id")

    if kayttaja_id is None:
        return jsonify({
            "virhe": "Kirjaudu ensin sisään."
        }), 401

    yhteys = luo_yhteys()
    kursori = yhteys.cursor(dictionary=True)

    try:
        kursori.execute("""
            SELECT id, nimi, lentokentan_ident,
                   paiva, matkustaja_maara,
                   nykyinen_matkustaja_id,
                   matkalaukku_tarkastettu,
                   passi_tarkastettu,
                   lentolippu_tarkastettu
            FROM pelaaja
            WHERE id = %s AND kayttaja_id = %s
        """, (peli_id, kayttaja_id))

        peli = kursori.fetchone()

        if peli is None:
            return jsonify({
                "virhe": "Peliä ei löytynyt."
            }), 404

        # Haetaan pelaajan maine kaikissa maanosissa
        kursori.execute("""
            SELECT maanosa, maine
            FROM maanosa_maine
            WHERE player_id = %s
        """, (peli_id,))

        peli["maanosat"] = kursori.fetchall()

        return jsonify(peli)

    finally:
        kursori.close()
        yhteys.close()