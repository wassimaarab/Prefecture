#!/usr/bin/env python3
"""Une seule vérification de la page, puis alerte Telegram si créneau dispo.
Prévu pour être lancé à intervalles réguliers par GitHub Actions."""

import os
import sys

import requests

URL = "https://www.rdv-prefecture.interieur.gouv.fr/rdvpref/reservation/demarche/23640/creneau/"
PHRASE_AUCUN_CRENEAU = "aucun créneau disponible"

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
    ),
    "Accept-Language": "fr-FR,fr;q=0.9",
}


def telegram(texte: str) -> None:
    r = requests.post(
        f"https://api.telegram.org/bot{TOKEN}/sendMessage",
        data={"chat_id": CHAT_ID, "text": texte},
        timeout=15,
    )
    r.raise_for_status()


def main() -> int:
    r = requests.get(URL, headers=HEADERS, timeout=20)
    print("HTTP", r.status_code)

    if r.status_code != 200:
        print("Page inaccessible (blocage possible).")
        return 1  # l'exécution apparaît en échec dans GitHub

    html = r.text.lower()
    if "captcha" in html:
        print("Captcha détecté.")
        return 1

    if PHRASE_AUCUN_CRENEAU in html:
        print("Aucun créneau.")
        return 0

    print("Créneau possible !")
    telegram(f"🔔 Un créneau est peut-être disponible !\n{URL}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
