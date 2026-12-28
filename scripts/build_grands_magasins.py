#!/usr/bin/env python3
"""
LA CARTE DES GRANDS MAGASINS, CENTRES COMMERCIAUX ET OUTLETS (rubrique Shopping)
===============================================================================

Demande d'Antonin (27/12/2026) : sur le modèle de la carte des raffineries, un
logo par magasin, ses dates d'ouverture et de fermeture, et son propriétaire.

Ce script écrit le fichier que la carte lit :
data/grands-magasins/grands-magasins.json.

POUR AJOUTER UN LIEU : un bloc dans LIEUX, son logo dans
data/grands-magasins/logos/<id>.svg (ou .png), puis relancer ce script et
build_pages.py. Sans logo, le nom est écrit sur la tuile.

  type ....... g = grand magasin, c = centre commercial, o = centre outlet
  etat ....... o = ouvert, f = fermé, c = en construction
  ouvert ..... "1856", "1894-01" ou "1909-03-15" : aussi précis qu'on le sait
  ferme ...... pareil, pour un lieu fermé
  qui ........ [code du propriétaire, part en % si on la connaît]
  note ....... une précision affichée en bas de la fiche (facultatif)

SOURCES (relevé du 27/12/2026)
  Dates : Wikipédia ; LVMH (Le Bon Marché, 1852) ; presse du 24/12/2026 (BHV).
  Propriétaires : communiqué de PIF (Selfridges, 2024) ; registre britannique
  Companies House (Liberty) ; presse et Wikipédia pour les autres.
  Positions : OpenStreetMap. Logos : Wikipédia ; samaritaine.com.

À SURVEILLER : la liquidation du BHV Marais doit être jugée le 11/01/2027.
"""

import json
import os

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOSSIER = os.path.join(RACINE, "data", "grands-magasins")

PARIS = {"fr": "Paris", "en": "Paris"}
LONDRES = {"fr": "Londres", "en": "London"}
NEW_YORK = {"fr": "New York", "en": "New York"}

# n = le nom ; d = le drapeau ; p = à qui il appartient lui-même.
PROPRIETAIRES = {
    "central": {"n": "Central Group", "d": "🇹🇭",
                "p": [["🇹🇭", {"fr": "famille Chirathivat", "en": "Chirathivat family"}]]},
    "pif": {"n": "PIF", "d": "🇸🇦",
            "p": [["🇸🇦", {"fr": "État saoudien", "en": "Saudi state"}]]},
    "wittington": {"n": "Wittington Investments", "d": "🇬🇧",
                   "p": [["🇬🇧", {"fr": "fondation Garfield Weston et famille Weston",
                                  "en": "Garfield Weston Foundation and Weston family"}]]},
    "qia": {"n": "Qatar Investment Authority", "d": "🇶🇦",
            "p": [["🇶🇦", {"fr": "État qatarien", "en": "Qatari state"}]]},
    "glendower": {"n": "Glendower Capital", "d": "🇬🇧"},
    "lvmh": {"n": "LVMH", "d": "🇫🇷",
             "p": [["🇫🇷", {"fr": "famille Arnault", "en": "Arnault family"}]]},
    "disa": {"n": "Divine Investments", "d": "🇶🇦",
             "p": [["🇶🇦", {"fr": "famille royale du Qatar", "en": "Qatari royal family"}]]},
    "motier": {"n": {"fr": "Groupe Galeries Lafayette", "en": "Galeries Lafayette Group"}, "d": "🇫🇷",
               "p": [["🇫🇷", "Motier"],
                     ["🇫🇷", {"fr": "famille Moulin-Houzé", "en": "Moulin-Houzé family"}]]},
    # Ex-Saks Global, sortie de faillite fin juin 2026 : ses deux grands créanciers la contrôlent.
    "exemplar": {"n": "Exemplar Luxury Group", "d": "🇺🇸",
                 "p": [["🇺🇸", "Pentwater Capital"], ["🇺🇸", "Bracebridge Capital"]]},
    "macysinc": {"n": "Macy’s, Inc.", "d": "🇺🇸"},
    "cottendin": {"n": {"fr": "Équipe de direction menée par Karl-Stéphane Cottendin",
                        "en": "Management team led by Karl-Stéphane Cottendin"}, "d": "🇫🇷"},
}

LIEUX = [
    {"id": "kadewe", "n": "Kaufhaus des Westens (KaDeWe)", "type": "g", "etat": "o",
     "iso": "DEU", "v": {"fr": "Berlin", "en": "Berlin"}, "adresse": "Tauentzienstraße 21-24",
     "lat": 52.50158, "lon": 13.34100, "ouvert": "1907-03-27", "qui": [["central"]],
     "url": "https://www.kadewe.de/"},

    {"id": "fortnum", "n": "Fortnum & Mason", "type": "g", "etat": "o",
     "iso": "GBR", "v": LONDRES, "adresse": "181 Piccadilly",
     "lat": 51.50819, "lon": -0.13814, "ouvert": "1707", "qui": [["wittington"]],
     "url": "https://www.fortnumandmason.com/"},

    {"id": "harrods", "n": "Harrods", "type": "g", "etat": "o",
     "iso": "GBR", "v": LONDRES, "adresse": "87-135 Brompton Road",
     "lat": 51.49921, "lon": -0.16299, "ouvert": "1849", "qui": [["qia"]],
     "note": {"fr": "1849 : première boutique à cet endroit. Le bâtiment actuel a ouvert en 1905.",
              "en": "1849: first shop on this site. The current building opened in 1905."},
     "url": "https://www.harrods.com/"},

    {"id": "selfridges", "n": "Selfridges", "type": "g", "etat": "o",
     "iso": "GBR", "v": LONDRES, "adresse": "400 Oxford Street",
     "lat": 51.51460, "lon": -0.15282, "ouvert": "1909-03-15", "qui": [["central", 60], ["pif", 40]],
     "url": "https://www.selfridges.com/"},

    # Companies House : Glendower a entre 25 et 50 %, personne n'a la majorité.
    {"id": "liberty", "n": "Liberty", "type": "g", "etat": "o",
     "iso": "GBR", "v": LONDRES, "adresse": "Regent Street",
     "lat": 51.51376, "lon": -0.14027, "ouvert": "1875", "qui": [["glendower"]],
     "note": {"fr": "Glendower Capital est le premier actionnaire, avec environ 40 % (2019), sans la majorité.",
              "en": "Glendower Capital is the largest shareholder, with about 40% (2019), not a majority."},
     "url": "https://www.libertylondon.com/"},

    {"id": "bonmarche", "n": "Le Bon Marché", "type": "g", "etat": "o",
     "iso": "FRA", "v": PARIS, "adresse": "24 rue de Sèvres",
     "lat": 48.85110, "lon": 2.32436, "ouvert": "1852", "qui": [["lvmh"]],
     "note": {"fr": "1852 est la date donnée par LVMH. Une première boutique du même nom existait depuis 1838.",
              "en": "1852 is the date given by LVMH. A first shop of the same name had existed since 1838."},
     "url": "https://www.lebonmarche.com/"},

    {"id": "printemps", "n": "Printemps", "type": "g", "etat": "o",
     "iso": "FRA", "v": PARIS, "adresse": "64 boulevard Haussmann",
     "lat": 48.87389, "lon": 2.32905, "ouvert": "1865-11-03", "qui": [["disa"]],
     "url": "https://www.printemps.com/"},

    {"id": "galerieslafayette", "n": "Galeries Lafayette", "type": "g", "etat": "o",
     "iso": "FRA", "v": PARIS, "adresse": "40 boulevard Haussmann",
     "lat": 48.87365, "lon": 2.33213, "ouvert": "1894-01", "qui": [["motier"]],
     "note": {"fr": "1894 : petite boutique rue La Fayette. Le grand magasin à la coupole a été inauguré en octobre 1912.",
              "en": "1894: small shop on rue La Fayette. The domed department store was inaugurated in October 1912."},
     "url": "https://haussmann.galerieslafayette.com/"},

    {"id": "samaritaine", "n": "La Samaritaine", "type": "g", "etat": "o",
     "iso": "FRA", "v": PARIS, "adresse": "9 rue de la Monnaie",
     "lat": 48.85934, "lon": 2.34240, "ouvert": "1870", "qui": [["lvmh"]],
     "note": {"fr": "Fermée pour travaux du 15 juin 2005 au 23 juin 2021.",
              "en": "Closed for renovation from 15 June 2005 to 23 June 2021."},
     "url": "https://www.samaritaine.com/"},

    # Fermé le soir du 27/12/2026 ; liquidation à juger le 11/01/2027.
    {"id": "bhv", "n": "Le BHV Marais", "type": "g", "etat": "f",
     "iso": "FRA", "v": PARIS, "adresse": "52 rue de Rivoli",
     "lat": 48.85747, "lon": 2.35335, "ouvert": "1856", "ferme": "2026-12-27", "qui": [["cottendin"]],
     "note": {"fr": "L’immeuble appartient au fonds canadien Brookfield.",
              "en": "The building belongs to the Canadian fund Brookfield."}},

    {"id": "saks", "n": "Saks Fifth Avenue", "type": "g", "etat": "o",
     "iso": "USA", "v": NEW_YORK, "adresse": "611 Fifth Avenue",
     "lat": 40.75802, "lon": -73.97695, "ouvert": "1924-09-15", "qui": [["exemplar"]],
     "url": "https://www.saksfifthavenue.com/"},

    {"id": "macys", "n": "Macy’s", "type": "g", "etat": "o",
     "iso": "USA", "v": NEW_YORK, "adresse": "151 West 34th Street",
     "lat": 40.75089, "lon": -73.98926, "ouvert": "1902-11-08", "qui": [["macysinc"]],
     "note": {"fr": "Le premier Macy’s de New York a ouvert en 1858, plus au sud. Macy’s, Inc. est cotée en bourse, sans actionnaire majoritaire.",
              "en": "The first Macy’s in New York opened in 1858, further south. Macy’s, Inc. is publicly listed, with no majority shareholder."},
     "url": "https://www.macys.com/"},
]


def main():
    with open(os.path.join(RACINE, "data", "pays.json"), encoding="utf-8") as f:
        monde = {p["properties"]["iso"] for p in json.load(f)["features"]}
    logos = {f.rsplit(".", 1)[0]: f for f in sorted(os.listdir(os.path.join(DOSSIER, "logos")))
             if not f.startswith(".")}
    vus = set()
    for x in LIEUX:
        if (x["id"] in vus or x["type"] not in "gco" or x["etat"] not in "ofc" or x["iso"] not in monde
                or any(q[0] not in PROPRIETAIRES for q in x["qui"])
                or (x["etat"] == "f") != ("ferme" in x)):
            raise SystemExit("bloc à revoir : " + x["id"])
        vus.add(x["id"])
        if x["id"] in logos:
            x["l"] = logos[x["id"]]
    servis = {q[0] for x in LIEUX for q in x["qui"]}
    with open(os.path.join(DOSSIER, "grands-magasins.json"), "w", encoding="utf-8") as f:
        json.dump({"maj": "2026-12-28",
                   "proprietaires": {k: v for k, v in PROPRIETAIRES.items() if k in servis},
                   "lieux": LIEUX}, f, ensure_ascii=False, separators=(",", ":"))
    print("%d lieux, dont %d avec logo ; %d fermé(s)"
          % (len(LIEUX), sum("l" in x for x in LIEUX), sum(x["etat"] == "f" for x in LIEUX)))


if __name__ == "__main__":
    main()
