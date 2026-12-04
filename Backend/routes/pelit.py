from flask import Blueprint, request, jsonify, session
from database import luo_yhteys

pelit = Blueprint("pelit", __name__)
MAANOSAT = ["EU", "AS", "AF", "NA", "SA", "OC"]

def ei_kirjautunut():
    return jsonify({"virhe": "Kirjaudu ensin"}), 401

@pelit.route("/api/pelit", methods=["GET"])
def hae_pelit():
    if "kayttaja_id" not in session:
        return ei_kirjautunut()

    yhteys = luo_yhteys()
    kursori = yhteys.cursor(dictionary=True)
    try:
        kursori.execute(
            "SELECT id, nimi, raha, lentokentan_ident, paiva "
            "FROM pelaaja WHERE kayttaja_id = %s",
            (session["kayttaja_id"],),
        )
        return jsonify(kursori.fetchall())
    finally:
        kursori.close()
        yhteys.close()

@pelit.route("/api/pelit", methods=["POST"])
def uusi_peli():
    if "kayttaja_id" not in session:
        return ei_kirjautunut()

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"virhe": "Virheellinen pyyntö"}), 400

    nimi = data.get("nimi")
    if not isinstance(nimi, str) or not 0 < len(nimi.strip()) <= 50:
        return jsonify({"virhe": "Virheellinen pelaajan nimi"}), 400
    nimi = nimi.strip()
    yhteys = luo_yhteys()
    kursori = yhteys.cursor()

    try:
        kursori.execute(
            "INSERT INTO pelaaja (nimi, raha, lentokentan_ident, paiva, kayttaja_id) "
            "VALUES (%s, %s, %s, %s, %s)",
            (nimi, 0, "EFHK", 1, session["kayttaja_id"]),
        )
        peli_id = kursori.lastrowid

        #maanosien maine alkaa 0
        kursori.executemany(
            "INSERT INTO maanosa_maine (player_id, maanosa, maine) VALUES (%s, %s, 0)",
            [(peli_id, maanosa) for maanosa in MAANOSAT],
        )
        yhteys.commit()

        return jsonify({"viesti": "Uusi peli luotu!", "peli_id": peli_id}), 201

    finally:
        kursori.close()
        yhteys.close()

@pelit.route("/api/pelit/<int:peli_id>", methods=["GET"])
def jatka_pelia(peli_id):
    if "kayttaja_id" not in session:
        return ei_kirjautunut()

    yhteys = luo_yhteys()
    kursori = yhteys.cursor(dictionary=True)
    try:
        kursori.execute(
            "SELECT * FROM pelaaja WHERE id = %s AND kayttaja_id = %s",
            (peli_id, session["kayttaja_id"]),
        )
        peli = kursori.fetchone()
        if peli is None:
            return jsonify({"virhe": "Peliä ei löydy"}), 404

        kursori.execute(
            "SELECT maanosa, maine FROM maanosa_maine WHERE player_id = %s",
            (peli_id,),
        )
        peli["maanosat"] = kursori.fetchall()
        return jsonify(peli)
    finally:
        kursori.close()
        yhteys.close()