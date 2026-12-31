#!/usr/bin/env python3
"""
LA CARTE DES BANQUES (rubrique Économie)
========================================

Demande d'Antonin (31/12/2026) : sur le modèle de la carte des raffineries,
chaque banque à l'adresse de son siège, avec son logo et ses propriétaires.

Ce script écrit le fichier que la carte lit : data/banques/banques.json.

POUR AJOUTER UNE BANQUE : un bloc dans BANQUES, son logo dans
data/banques/logos/<id>.svg (ou .png), puis relancer ce script et
build_pages.py. Sans logo, le nom est écrit sur la tuile.

  n .......... le nom courant ; o = le nom officiel complet
  qui ........ [code du propriétaire, part en %], ou [code, part, 1] quand la
               part est approximative (« environ »). On met les actionnaires
               qui ont 5 % ou plus.
  quand ...... la date de ces parts
  etat ....... e = à un État (plus de la moitié) ; m = en partie ; p = privée
  approx ..... True si le point n'est pas exactement sur l'immeuble

SOURCES (relevé du 31/12/2026)
  Sièges : sites et annonces officielles des banques. Positions : OpenStreetMap.
  Parts : DNB et Nordea (leurs sites) ; CriteriaCaixa (comptes de juin 2026) et
  rapport de gouvernance 2025 pour CaixaBank ; registre de la CNMV pour BBVA ;
  annonce officielle de BlackRock pour Danske Bank et de State Street pour
  Macquarie ; Investing.com et Market Index pour les autres banques
  australiennes et Santander ; Wikipédia pour Optima (8,9 %, sans date) ;
  sites danois pour la part d'A.P. Møller dans Danske Bank (environ 21 %).
  Logos : Wikipédia et Wikimedia Commons ; sites officiels pour Optima et PrivatBank.

À SURVEILLER : vente possible d'une part de PrivatBank (7 % aux citoyens, ou
entrée en bourse), annoncée mais pas faite au 31/12/2026.
"""

import json
import os

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOSSIER = os.path.join(RACINE, "data", "banques")

SYDNEY = {"fr": "Sydney", "en": "Sydney"}
MELBOURNE = {"fr": "Melbourne", "en": "Melbourne"}

# n = le nom ; d = le drapeau ; p = à qui il appartient lui-même.
PROPRIETAIRES = {
    "statestreet": {"n": "State Street", "d": "🇺🇸"},
    "blackrock": {"n": "BlackRock", "d": "🇺🇸"},
    "vanguard": {"n": "Vanguard", "d": "🇺🇸"},
    "norvege": {"n": {"fr": "État norvégien", "en": "Norwegian state"}, "d": "🇳🇴"},
    "fondationdnb": {"n": {"fr": "Fondation Sparebankstiftelsen DNB",
                           "en": "DNB Savings Bank Foundation"}, "d": "🇳🇴"},
    "folketrygdfondet": {"n": "Folketrygdfondet", "d": "🇳🇴",
                         "p": [["🇳🇴", {"fr": "État norvégien", "en": "Norwegian state"}]]},
    "apmoller": {"n": "A.P. Møller Holding", "d": "🇩🇰",
                 "p": [["🇩🇰", {"fr": "fondation A.P. Møller", "en": "A.P. Møller Foundation"}]]},
    "criteria": {"n": "CriteriaCaixa", "d": "🇪🇸",
                 "p": [["🇪🇸", {"fr": "fondation « la Caixa »", "en": "“la Caixa” Foundation"}]]},
    "frob": {"n": "FROB", "d": "🇪🇸",
             "p": [["🇪🇸", {"fr": "État espagnol", "en": "Spanish state"}]]},
    "ireon": {"n": "Ireon Investments", "d": "🇨🇾",
              "p": [["🇬🇷", "Motor Oil Hellas"]]},
    "ukraine": {"n": {"fr": "État ukrainien", "en": "Ukrainian state"}, "d": "🇺🇦"},
}

BANQUES = [
    {"id": "commbank", "n": "Commonwealth Bank", "o": "Commonwealth Bank of Australia",
     "iso": "AUS", "v": SYDNEY, "adresse": "11 Harbour Street",
     "lat": -33.87528, "lon": 151.20295, "etat": "p", "bourse": "Sydney",
     "qui": [["statestreet", 7.1, 1], ["blackrock", 6.4, 1], ["vanguard", 6, 1]],
     "quand": "2026-08", "url": "https://www.commbank.com.au/"},

    {"id": "westpac", "n": "Westpac", "o": "Westpac Banking Corporation",
     "iso": "AUS", "v": SYDNEY, "adresse": "275 Kent Street",
     "lat": -33.86592, "lon": 151.20406, "etat": "p", "bourse": "Sydney",
     "qui": [["statestreet", 7.8, 1], ["blackrock", 6.5, 1]],
     "quand": "2026-09", "url": "https://www.westpac.com.au/"},

    {"id": "macquarie", "n": "Macquarie", "o": "Macquarie Group Limited",
     "iso": "AUS", "v": SYDNEY, "adresse": "1 Elizabeth Street",
     "lat": -33.86671, "lon": 151.21031, "etat": "p", "bourse": "Sydney",
     "qui": [["statestreet", 8.5], ["blackrock", 6.2, 1]],
     "quand": "2026-11", "url": "https://www.macquarie.com/"},

    # Depuis 2023, ANZ Group Holdings est la société de tête du groupe.
    {"id": "anz", "n": "ANZ", "o": "ANZ Group Holdings Limited",
     "iso": "AUS", "v": MELBOURNE, "adresse": "833 Collins Street, Docklands",
     "lat": -37.82209, "lon": 144.94562, "etat": "p", "bourse": "Sydney",
     "qui": [["statestreet", 7.3, 1], ["blackrock", 5.8, 1]], "quand": "2025-10",
     "note": {"fr": "ANZ Group Holdings est la société de tête. Sa banque s’appelle Australia and New Zealand Banking Group Limited.",
              "en": "ANZ Group Holdings is the parent company. Its bank is called Australia and New Zealand Banking Group Limited."},
     "url": "https://www.anz.com/"},

    {"id": "nab", "n": "NAB", "o": "National Australia Bank Limited",
     "iso": "AUS", "v": MELBOURNE, "adresse": "395 Bourke Street",
     "lat": -37.81470, "lon": 144.96224, "etat": "p", "bourse": "Sydney",
     "qui": [["statestreet", 7.8, 1], ["blackrock", 5.7, 1]],
     "quand": "2026-11", "url": "https://www.nab.com.au/"},

    {"id": "nordea", "n": "Nordea", "o": "Nordea Bank Abp",
     "iso": "FIN", "v": {"fr": "Helsinki", "en": "Helsinki"}, "adresse": "Satamaradankatu 5",
     "lat": 60.19053, "lon": 24.95448, "etat": "p", "bourse": "Helsinki, Stockholm, Copenhague/Helsinki, Stockholm, Copenhagen",
     "qui": [["blackrock", 6]], "quand": "2026-11", "url": "https://www.nordea.com/"},

    {"id": "dnb", "n": "DNB", "o": "DNB Bank ASA",
     "iso": "NOR", "v": {"fr": "Oslo", "en": "Oslo"}, "adresse": "Dronning Eufemias gate 30",
     "lat": 59.90759, "lon": 10.76007, "etat": "m", "bourse": "Oslo",
     "qui": [["norvege", 34.4], ["fondationdnb", 9.1], ["folketrygdfondet", 5.7]],
     "quand": "2026-09", "url": "https://www.dnb.no/"},

    {"id": "danske", "n": "Danske Bank", "o": "Danske Bank A/S",
     "iso": "DNK", "v": {"fr": "Copenhague", "en": "Copenhagen"}, "adresse": "Bernstorffsgade 40",
     "lat": 55.66953, "lon": 12.56975, "etat": "p", "bourse": "Copenhague/Copenhagen",
     "qui": [["apmoller", 21, 1], ["blackrock", 5.3]],
     "quand": "2026-07", "url": "https://danskebank.com/"},

    {"id": "caixabank", "n": "CaixaBank", "o": "CaixaBank, S.A.",
     "iso": "ESP", "v": {"fr": "Valence", "en": "Valencia"}, "adresse": "Calle Pintor Sorolla 2-4",
     "lat": 39.47097, "lon": -0.37282, "etat": "m", "bourse": "Madrid",
     "qui": [["criteria", 31], ["frob", 18.1]],
     "quand": "2026-06", "url": "https://www.caixabank.com/"},

    {"id": "bbva", "n": "BBVA", "o": "Banco Bilbao Vizcaya Argentaria, S.A.",
     "iso": "ESP", "v": {"fr": "Bilbao", "en": "Bilbao"}, "adresse": "Plaza de San Nicolás 4",
     "lat": 43.25983, "lon": -2.92243, "etat": "p", "bourse": "Madrid",
     "qui": [["blackrock", 7.2]], "quand": "2025-07",
     "note": {"fr": "Siège officiel. La direction travaille à Madrid.",
              "en": "Registered office. The management works in Madrid."},
     "url": "https://www.bbva.com/"},

    {"id": "santander", "n": "Santander", "o": "Banco Santander, S.A.",
     "iso": "ESP", "v": {"fr": "Santander", "en": "Santander"}, "adresse": "Paseo de Pereda 9-12",
     "lat": 43.46207, "lon": -3.80345, "etat": "p", "bourse": "Madrid",
     "qui": [["blackrock", 7.1, 1]], "quand": "2026-06",
     "note": {"fr": "Siège officiel. La direction travaille à Boadilla del Monte, près de Madrid.",
              "en": "Registered office. The management works in Boadilla del Monte, near Madrid."},
     "url": "https://www.santander.com/"},

    {"id": "optima", "n": "Optima bank", "o": "Optima bank S.A.",
     "iso": "GRC", "v": {"fr": "Maroússi (Athènes)", "en": "Marousi (Athens)"},
     "adresse": "Aigialeias 32 & Paradissou",
     "lat": 38.03635, "lon": 23.80061, "etat": "p", "bourse": "Athènes/Athens",
     "qui": [["ireon", 8.9, 1]], "url": "https://www.optimabank.gr/"},

    {"id": "privatbank", "n": "PrivatBank", "o": "JSC CB “PrivatBank” (АТ КБ «ПриватБанк»)",
     "iso": "UKR", "v": {"fr": "Kyiv", "en": "Kyiv"}, "adresse": "1D Hrushevskoho Street",
     "lat": 50.4518, "lon": 30.5297, "approx": True, "etat": "e",
     "qui": [["ukraine", 100]],
     "note": {"fr": "Nationalisée en décembre 2016.", "en": "Nationalised in December 2016."},
     "url": "https://privatbank.ua/"},
]


def main():
    with open(os.path.join(RACINE, "data", "pays.json"), encoding="utf-8") as f:
        monde = {p["properties"]["iso"] for p in json.load(f)["features"]}
    logos = {f.rsplit(".", 1)[0]: f for f in sorted(os.listdir(os.path.join(DOSSIER, "logos")))
             if not f.startswith(".")}
    vus = set()
    for x in BANQUES:
        if (x["id"] in vus or x["etat"] not in "emp" or x["iso"] not in monde
                or any(q[0] not in PROPRIETAIRES for q in x["qui"])):
            raise SystemExit("bloc à revoir : " + x["id"])
        vus.add(x["id"])
        # « Copenhague/Copenhagen » : le français, puis l'anglais.
        if "/" in x.get("bourse", ""):
            fr, en = x["bourse"].split("/")
            x["bourse"] = {"fr": fr, "en": en}
        if x["id"] in logos:
            x["l"] = logos[x["id"]]
    servis = {q[0] for x in BANQUES for q in x["qui"]}
    with open(os.path.join(DOSSIER, "banques.json"), "w", encoding="utf-8") as f:
        json.dump({"maj": "2026-12-31",
                   "proprietaires": {k: v for k, v in PROPRIETAIRES.items() if k in servis},
                   "banques": BANQUES}, f, ensure_ascii=False, separators=(",", ":"))
    print("%d banques, dont %d avec logo" % (len(BANQUES), sum("l" in x for x in BANQUES)))


if __name__ == "__main__":
    main()
