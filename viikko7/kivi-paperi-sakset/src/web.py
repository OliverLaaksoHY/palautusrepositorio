from secrets import token_hex

from flask import Flask, redirect, render_template, request, session, url_for

from tekoaly import Tekoaly
from tekoaly_parannettu import TekoalyParannettu
from tuomari import Tuomari

app = Flask(__name__)
app.secret_key = "kivi-paperi-sakset-dev"

_pelit = {}


def _hae_peli():
    peli_id = session.get("peli_id")
    if not peli_id:
        return None
    return _pelit.get(peli_id)


def _uusi_peli(tyyppi):
    peli_id = token_hex(8)
    session["peli_id"] = peli_id
    peli = {
        "tyyppi": tyyppi,
        "tuomari": Tuomari(),
        "viestit": [],
        "peli_ohi": False,
        "odottaa_toista": False,
        "ekan_siirto": None,
    }
    if tyyppi == "b":
        peli["tekoaly"] = Tekoaly()
    elif tyyppi == "c":
        peli["tekoaly"] = TekoalyParannettu(10)
    _pelit[peli_id] = peli
    return peli


def _onko_ok(siirto):
    return siirto in ("k", "p", "s")


def _siirto_nimi(siirto):
    return {"k": "kivi", "p": "paperi", "s": "sakset"}.get(siirto, siirto)


def _voittaja_teksti(peli):
    tuomari = peli["tuomari"]
    if tuomari.ekan_pisteet >= 3 and tuomari.ekan_pisteet - tuomari.tokan_pisteet >= 2:
        return "Sinä voitit pelin!"
    if tuomari.tokan_pisteet >= 3 and tuomari.tokan_pisteet - tuomari.ekan_pisteet >= 2:
        return "Vastustaja voitti pelin!"
    return "Peli päättyi virheelliseen siirtoon."


def _pelaa_kierros(peli, ekan_siirto, tokan_siirto):
    peli["tuomari"].kirjaa_siirto(ekan_siirto, tokan_siirto)
    peli["viestit"].append(
        f"Sinä: {_siirto_nimi(ekan_siirto)} | Vastustaja: {_siirto_nimi(tokan_siirto)}"
    )
    if peli["tyyppi"] == "c":
        peli["tekoaly"].aseta_siirto(ekan_siirto)
    if peli["tuomari"].peli_ohi():
        peli["peli_ohi"] = True
        peli["viestit"].append("Peli päättyi: voittoehdot täyttyivät.")


@app.route("/", methods=["GET"])
def index():
    peli = _hae_peli()
    tuomari = peli["tuomari"] if peli else None
    return render_template(
        "index.html",
        peli=peli,
        tuomari=tuomari,
        viestit=list(reversed(peli["viestit"])) if peli else [],
        voittaja=_voittaja_teksti(peli) if peli and peli["peli_ohi"] else None,
    )


@app.route("/aloita", methods=["POST"])
def aloita():
    tyyppi = request.form.get("tyyppi", "")
    if tyyppi not in ("a", "b", "c"):
        return redirect(url_for("index"))
    _uusi_peli(tyyppi)
    return redirect(url_for("index"))


@app.route("/siirto", methods=["POST"])
def siirto():
    peli = _hae_peli()
    if not peli or peli["peli_ohi"]:
        return redirect(url_for("index"))

    valinta = request.form.get("siirto", "")

    if peli["tyyppi"] == "a":
        if not peli["odottaa_toista"]:
            if not _onko_ok(valinta):
                peli["peli_ohi"] = True
                peli["viestit"].append("Virheellinen siirto. Peli päättyi.")
                return redirect(url_for("index"))
            peli["ekan_siirto"] = valinta
            peli["odottaa_toista"] = True
            peli["viestit"].append("Ensimmäisen pelaajan siirto vastaanotettu.")
            return redirect(url_for("index"))

        if not _onko_ok(valinta):
            peli["peli_ohi"] = True
            peli["viestit"].append("Virheellinen siirto. Peli päättyi.")
            return redirect(url_for("index"))
        ekan = peli["ekan_siirto"]
        peli["ekan_siirto"] = None
        peli["odottaa_toista"] = False
        _pelaa_kierros(peli, ekan, valinta)
        return redirect(url_for("index"))

    if not _onko_ok(valinta):
        peli["peli_ohi"] = True
        peli["viestit"].append("Virheellinen siirto. Peli päättyi.")
        return redirect(url_for("index"))

    tokan = peli["tekoaly"].anna_siirto()
    _pelaa_kierros(peli, valinta, tokan)
    return redirect(url_for("index"))


@app.route("/lopeta", methods=["POST"])
def lopeta():
    peli_id = session.pop("peli_id", None)
    if peli_id:
        _pelit.pop(peli_id, None)
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True, port=5001)
