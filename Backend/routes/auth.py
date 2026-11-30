from flask import Blueprint, request, jsonify, session
from werkzeug.security import generate_password_hash, check_password_hash
from database import luo_yhteys

#Kirjautumiselle Blueprint
auth = Blueprint('auth', __name__)

#Rekisteröityminen
@auth.route("/api/rekisteroidy", methods=["POST"])
def rekisteroidy():

    data = request.get_json()
    kayttajatunnus = data.get("kayttajatunnus")
    salasana = data.get("salasana")

    if not kayttajatunnus or not salasana:
        return jsonify({"virhe": "Täytä kaikki kentät"}), 400

    yhteys = luo_yhteys()
    kursori = yhteys.cursor(dictionary=True)

    try:
        #Tarkistaa onko käyttäjätunnus jo käytössö
        kursori.excecute(
            "Select id From where kayttajatunnus = %s",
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

        return jsonify({"viesti": "Rekisteröityninen onnistui!"}), 201

    finally:
        kursori.close()
        yhteys.close()


#KIRJAUTUMINEN
@auth.route("/api/kirjaudu", methods=["POST"])
def kirjaudu():
    data = request.get_json()

    kayttajatunnus = data.get("kayttajatunnus")
    salasana = data.get("salasana")

    if not kayttajatunnus or not salasana:
        return jsonify({"virhe": "Täytä kaikki kentät"}), 400

    yhteys = luo_yhteys()
    kursori = yhteys.cursos(dictionary=True)

    try:
        kursori.excecute(
            """
            SELECT id, salasana_hash
            FROM kayttaja
            where kayttajatunnus = %s
            """,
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