from database import luo_yhteys
from flask import Flask, jsonify
import mysql.connector
from routes.auth import auth
import os
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)

# lisätty salainen avain kirjautumisistunnoille ja yhdistetään ne
app.secret_key = os.environ["SECRET_KEY"]
app.register_blueprint(auth)

@app.route("/")
def etusivu():
    return "Backend toimii!"


@app.route("/api/test")
def test():
    return jsonify({
        "viesti": "Flask-backend toimii!"
    })


@app.route("/api/tietokantatesti")
def tietokantatesti():
    try:
        yhteys = luo_yhteys()
        yhteys.close()

        return {
            "viesti": "Tietokantayhteys toimii!"
        }

    except mysql.connector.Error as virhe:
        app.logger.error("Tietokantavirhe: %s", virhe)

        return {
            "virhe": "Tietokantayhteys epäonnistui"
        }, 500


if __name__ == "__main__":
    app.run(debug=True)
