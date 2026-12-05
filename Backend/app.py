import os
from dotenv import load_dotenv
from database import luo_yhteys
from flask import Flask, jsonify
import mysql.connector
from routes.auth import auth
from routes.pelit import pelit
from routes.peli import peli


load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")
app.register_blueprint(auth)
app.register_blueprint(pelit)
app.register_blueprint(peli)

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
        return {
            "virhe": str(virhe)
        }, 500

if __name__ == "__main__":
        app.run(debug=True)

auth = Blueprint("auth", __name__)