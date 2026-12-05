from datetime import date


# Tarkastetaan matkalaukun sisältö
def tarkista_matkalaukku(matkustaja):
    for tavara in matkustaja["laukku"]:
        if tavara["kielletty"] == 1:
            return False

    return True


# Tarkastetaan passin voimassaolo
def tarkista_passi(matkustaja):
    return matkustaja["passi_vanhenee"] >= date.today()


# Tarkastetaan lentolipun tiedot
def tarkista_lentolippu(matkustaja, kentta, paiva):
    return (
        matkustaja["lippu_etunimi"] == matkustaja["etunimi"]
        and matkustaja["lippu_sukunimi"] == matkustaja["sukunimi"]
        and matkustaja["lippu_kentta"] == kentta
        and matkustaja["lippu_paiva"] == paiva
    )


# Suoritetaan kaikki tarkastukset
def tarkista_matkustaja(matkustaja, kentta, paiva):
    return {
        "laukku": tarkista_matkalaukku(matkustaja),
        "passi": tarkista_passi(matkustaja),
        "lippu": tarkista_lentolippu(
            matkustaja, kentta, paiva
        )
    }

# Arvioidaan pelaajan valinnat ja lasketaan maine
def arvioi_valinnat(matkustaja, valinnat, kentta, paiva, maine):

    oikeat_vastaukset = tarkista_matkustaja(
        matkustaja, kentta, paiva
    )

    oikein = 0
    tulokset = {}
    alkuperainen_maine = maine

    for osa in oikeat_vastaukset:

        if valinnat[osa] == oikeat_vastaukset[osa]:
            oikein += 1
            maine += 7
            tulokset[osa] = True

        else:
            maine -= 7
            tulokset[osa] = False

        # Maine pysyy välillä 0–100
        maine = max(0, min(100, maine))

    return {
        "tulokset": tulokset,
        "oikeat_vastaukset": oikeat_vastaukset,
        "oikein": oikein,
        "maine": maine,
        "maine_muutos": maine - alkuperainen_maine
    }