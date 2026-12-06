from flask import Blueprint, request, jsonify, session
from werkzeug.security import generate_password_hash, check_password_hash
from database import luo_yhteys

#Kirjautumiselle Blueprint
auth = Blueprint('auth', __name__)

#Rekisteröityminen
@auth.route("/api/rekisteroidy", methods=["POST"])
def rekisteroidy():

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"virhe": "Virheellinen pyyntö"}), 400
    kayttajatunnus = data.get("kayttajatunnus")
    salasana = data.get("salasana")

    if not isinstance(kayttajatunnus, str) or not isinstance(salasana, str):
        return jsonify({"virhe": "Virheelliset syötteet"}), 400
    if not kayttajatunnus.strip() or not salasana:
        return jsonify({"virhe": "Täytä kaikki kentät"}), 400

    yhteys = luo_yhteys()
    kursori = yhteys.cursor(dictionary=True)

    try:
        #Tarkistaa onko se käyttäjätunnus jo käytössö
        kursori.execute(
            "Select id From kayttaja where kayttajatunnus = %s",
            (kayttajatunnus,)

        )

        if kursori.fetchone():
            return jsonify({"virhe": "Käyttäjätunnus on jo käytössä"}), 409

        #Muuttaa salasanan hashhiksi
        salasana_hash = generate_password_hash(salasana)

        #Tallentaa uuden käyttäjän
        kursori.execute(
            """
            insert into kayttaja (kayttajatunnus, salasana_hash)
            values (%s, %s)
            """,
            (kayttajatunnus, salasana_hash)
        )

        yhteys.commit()

        return jsonify({"viesti": "Rekisteröityminen onnistui!"}), 201

    finally:
        kursori.close()
        yhteys.close()


#KIRJAUTUMINEN
@auth.route("/api/kirjaudu", methods=["POST"])
def kirjaudu():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"virhe": "Virheellinen pyyntö"}),400

    kayttajatunnus = data.get("kayttajatunnus")
    salasana = data.get("salasana")

    if not isinstance(kayttajatunnus, str) or not isinstance(salasana, str):
        return jsonify({"virhe": "Virheelliset syötteet"}), 400

    if not kayttajatunnus.strip() or not salasana:
        return jsonify({"virhe": "Täytä kaikki kentät"}), 400

    yhteys = luo_yhteys()
    kursori = yhteys.cursor(dictionary=True)

    try:
        kursori.execute(
            """
            SELECT id, salasana_hash
            FROM kayttaja
            where kayttajatunnus = %s
            """,
            (kayttajatunnus,)
        )

        kayttaja = kursori.fetchone()

        if kayttaja is None:
            return jsonify({"virhe": "Virheellinen käyttäjätunnus tai salasana"}), 401


        #Tarkistaa salasanan
        if not check_password_hash(kayttaja["salasana_hash"], salasana):
            return jsonify({"virhe": "Virheellinen käyttäjätunnus tai salasana"}), 401

        #Tallentaa käyttäjän tunnisteen istuntoon
        session["kayttaja_id"] = kayttaja["id"]

        return jsonify({"viesti": "Kirjautuminen onnistui!"})

    finally:
        kursori.close()
        yhteys.close()

#ULOSKIRJAUTUMINEN
@auth.route("/api/uloskirjaudu", methods=["POST"])
def uloskirjaudu():
    session.clear()

    return jsonify({
        "viesti": "Uloskirjautuminen onnistui!"
    }), 200