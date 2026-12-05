from database import luo_yhteys
from game.matkustus import hae_satunnainen_vaara_lentokentta
import random


# Haetaan satunnainen matkustaja tietokannasta
def hae_satunnainen_matkustaja():
    yhteys = luo_yhteys()
    kursori = yhteys.cursor(dictionary=True)

    try:
        kursori.execute("""
            SELECT *
            FROM matkustaja
            WHERE player_id IS NULL
            ORDER BY RAND()
            LIMIT 1
        """)

        return kursori.fetchone()

    finally:
        kursori.close()
        yhteys.close()


# Arvotaan matkalaukun sisältö tietokannasta
def arvo_matkalaukku():
    yhteys = luo_yhteys()
    kursori = yhteys.cursor(dictionary=True)

    try:
        kursori.execute("""
            SELECT id, nimi, kielletty
            FROM tavara
        """)

        tavarat = kursori.fetchall()

        maara = random.randint(3, 5)

        return random.sample(
            tavarat,
            min(maara, len(tavarat))
        )

    finally:
        kursori.close()
        yhteys.close()

# Arvotaan matkustajan lentolipun tiedot
def arvo_lentolippu(matkustaja, kentta, paiva):

    matkustaja["lippu_etunimi"] = matkustaja["etunimi"]
    matkustaja["lippu_sukunimi"] = matkustaja["sukunimi"]
    matkustaja["lippu_kentta"] = kentta
    matkustaja["lippu_paiva"] = paiva

    # 10 % mahdollisuus väärään lentokenttään
    if random.random() < 0.10:

        vaara_kentta = hae_satunnainen_vaara_lentokentta(
            kentta
        )

        if vaara_kentta is not None:
            matkustaja["lippu_kentta"] = vaara_kentta

    # 10 % mahdollisuus väärään pelipäivään
    if random.random() < 0.10:

        matkustaja["lippu_paiva"] = paiva + random.choice(
            [-1, 1]
        )

    return matkustaja

# Muodostetaan tarkastettava matkustaja
def luo_matkustaja(kentta, paiva):

    matkustaja = hae_satunnainen_matkustaja()

    if matkustaja is None:
        return None

    matkustaja = arvo_lentolippu(
        matkustaja, kentta, paiva
    )

    matkustaja["laukku"] = arvo_matkalaukku()

    return matkustaja