#!/usr/bin/env python3
"""
build_marques.py — la carte des marques (rubrique Shopping).

Écrit data/marques/marques.json, que lit assets/js/marques.js.

Demande d'Antonin (23 décembre 2026) : une carte « Marques » dans une nouvelle
rubrique « Shopping ». Pour l'instant, UN POINT PAR MARQUE : son SIÈGE, là où
elle est dirigée. Les boutiques viendront plus tard : elles iront dans une
liste « boutiques » de chaque marque.

D'OÙ VIENNENT LES DONNÉES (le 23/12/2026) :
  - les SIÈGES : lvmh.com (Louis Vuitton) ; Hermès International ; le registre
    britannique des entreprises, Companies House (Chanel Limited, Burberry
    Group plc, Mulberry Group plc, Strathberry Limited) ;
  - les POSITIONS : OpenStreetMap, d'après l'adresse ;
  - les PROPRIÉTAIRES : actionnariat publié (Hermès au 31/12/2025 ; Mulberry) et
    presse (Strathberry, septembre 2026) ;
  - les LOGOS : Wikipédia (data/marques/logos/).

À SURVEILLER : Chanel a annoncé le déménagement de son siège au 38 Berkeley
Square, à 300 m de là. Le registre indique toujours 5 Barlow Place.

Pour ajouter une marque : un bloc dans MARQUES, son logo (SVG, cadré au plus
juste) dans data/marques/logos/<id>.svg, puis
    python3 scripts/build_marques.py
La carte lit tout le reste dans le fichier : rien à changer dans marques.js,
sauf pour une nouvelle catégorie (son nom va dans i18n.js, « marques_cat_… »).
"""

import json
import os

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOSSIER = os.path.join(RACINE, "data", "marques")

PARIS = {"fr": "Paris", "en": "Paris"}
LONDRES = {"fr": "Londres", "en": "London"}

# d ......... le drapeau de la marque : le pays où elle est née
# proprio ... [drapeau, nom, part ou précision (facultatif)] ; un nom ou une
#             précision qui se traduit s'écrit {"fr": …, "en": …}
MARQUES = [
    {"id": "louisvuitton", "n": "Louis Vuitton", "cat": "luxe", "d": "🇫🇷",
     "proprio": [["🇫🇷", "LVMH"]],
     "iso": "FRA", "v": PARIS, "adresse": "2 rue du Pont-Neuf",
     "lat": 48.8589591, "lon": 2.3432158,
     "url": {"fr": "https://fr.louisvuitton.com/", "en": "https://www.louisvuitton.com/"}},

    {"id": "hermes", "n": "Hermès", "cat": "luxe", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "famille Hermès", "en": "Hermès family"}, 66.7]],
     "iso": "FRA", "v": PARIS, "adresse": "24 rue du Faubourg-Saint-Honoré",
     "lat": 48.8688713, "lon": 2.3217186,
     "url": {"fr": "https://www.hermes.com/fr/fr/", "en": "https://www.hermes.com/"}},

    # Née à Paris, dirigée depuis Londres.
    {"id": "chanel", "n": "Chanel", "cat": "luxe", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "famille Wertheimer", "en": "Wertheimer family"}]],
     "iso": "GBR", "v": LONDRES, "adresse": "5 Barlow Place",
     "lat": 51.5105184, "lon": -0.1435631,
     "url": {"fr": "https://www.chanel.com/fr/", "en": "https://www.chanel.com/"}},

    # Cotée à Londres, sans propriétaire principal.
    {"id": "burberry", "n": "Burberry", "cat": "luxe", "d": "🇬🇧",
     "proprio": [["", {"fr": "cotée en bourse, sans actionnaire majoritaire",
                       "en": "publicly listed, no majority shareholder"}]],
     "iso": "GBR", "v": LONDRES, "adresse": "Horseferry House, Horseferry Road",
     "lat": 51.4943821, "lon": -0.1264842,
     "url": {"fr": "https://fr.burberry.com/", "en": "https://www.burberry.com/"}},

    {"id": "mulberry", "n": "Mulberry", "cat": "luxe", "d": "🇬🇧",
     "proprio": [["🇸🇬", "Challice", 56.4], ["🇸🇬", "Ong Beng Seng"], ["🇸🇬", "Christina Ong"],
                 ["🇬🇧", "Frasers Group", 37]],
     "iso": "GBR", "v": {"fr": "Chilcompton (Somerset)", "en": "Chilcompton (Somerset)"},
     "adresse": "The Rookery",
     "lat": 51.26106, "lon": -2.52373,
     "url": {"fr": "https://www.mulberry.com/fr/", "en": "https://www.mulberry.com/"}},

    {"id": "strathberry", "n": "Strathberry", "cat": "luxe", "d": "🇬🇧",
     "proprio": [["🇬🇧", "Guy Hundleby"], ["🇬🇧", "Leeanne Hundleby"],
                 ["🇬🇧", "Soho Square Capital", {"fr": "minorité", "en": "minority"}]],
     "iso": "GBR", "v": {"fr": "Édimbourg", "en": "Edinburgh"},
     "adresse": "34 Melville Street",
     "lat": 55.9500163, "lon": -3.2127209,
     "url": {"fr": "https://www.strathberry.com/", "en": "https://www.strathberry.com/"}},

    # --- Ajoutées le 23/12/2026 (drapeaux donnés par Antonin) ---

    # Siège à Lysaker, à la sortie d'Oslo (registre norvégien, Brønnøysund).
    # HongShan (ex-Sequoia Capital China) est majoritaire depuis 2022 ; la part
    # exacte n'est pas publiée.
    {"id": "holzweiler", "n": "Holzweiler", "cat": "premium", "d": "🇳🇴",
     "proprio": [["🇨🇳", "HongShan", {"fr": "majorité", "en": "majority"}],
                 ["🇳🇴", {"fr": "famille Holzweiler", "en": "Holzweiler family"},
                  {"fr": "minorité", "en": "minority"}]],
     "iso": "NOR", "v": {"fr": "Lysaker, près d’Oslo", "en": "Lysaker, near Oslo"},
     "adresse": "Lysaker brygge 23",
     "lat": 59.909241, "lon": 10.642493,
     "url": {"fr": "https://holzweileroslo.com/en", "en": "https://holzweileroslo.com/en"}},

    # Altor cherchait à vendre en juillet 2025 : à surveiller.
    {"id": "daleofnorway", "n": "Dale of Norway", "cat": "premium", "d": "🇳🇴",
     "proprio": [["🇸🇪", "Altor", 80], ["🇫🇷", "Rossignol", 20]],
     "iso": "NOR", "v": {"fr": "Dalekvam", "en": "Dalekvam"},
     "adresse": "Sandlivegen",
     "lat": 60.587884, "lon": 5.819093,
     "url": {"fr": "https://eu.daleofnorway.com/", "en": "https://eu.daleofnorway.com/"}},

    {"id": "barbour", "n": "Barbour", "cat": "premium", "d": "🇬🇧",
     "proprio": [["🇬🇧", {"fr": "famille Barbour", "en": "Barbour family"}]],
     "iso": "GBR", "v": {"fr": "South Shields", "en": "South Shields"},
     "adresse": "Simonside",
     "lat": 54.973051, "lon": -1.459291,
     "url": {"fr": "https://www.barbour.com/fr", "en": "https://www.barbour.com/"}},

    # Frasers Group a passé les 50 % le 23/10/2026.
    {"id": "hugoboss", "n": "Hugo Boss", "cat": "premium", "d": "🇩🇪",
     "proprio": [["🇬🇧", "Frasers Group", 50.08],
                 ["🇮🇹", {"fr": "famille Marzotto", "en": "Marzotto family"}, 14]],
     "iso": "DEU", "v": {"fr": "Metzingen", "en": "Metzingen"},
     "adresse": "Holy-Allee 3",
     "lat": 48.546136, "lon": 9.271261,
     "url": {"fr": "https://www.hugoboss.com/fr/home", "en": "https://www.hugoboss.com/"}},

    # Cotée à Toronto ; son fondateur garde la majorité des votes (01/2026).
    {"id": "aritzia", "n": "Aritzia", "cat": "premium", "d": "🇨🇦",
     "proprio": [["🇨🇦", {"fr": "Brian Hill (65,4 % des droits de vote)",
                          "en": "Brian Hill (65.4% of voting rights)"}, 15.9]],
     "iso": "CAN", "v": {"fr": "Vancouver", "en": "Vancouver"},
     "adresse": "611 Alexander Street",
     "lat": 49.284605, "lon": -123.091471,
     "url": {"fr": "https://www.aritzia.com/", "en": "https://www.aritzia.com/"}},

    # Position à une centaine de mètres près : placée dans la bonne partie de la
    # rue d'après les numéros voisins (le 22-24 n'est pas dans OpenStreetMap).
    # Séparation d'avec ABF annoncée pour fin 2027 : propriétaires à revoir.
    {"id": "primark", "n": "Primark", "cat": "economique", "d": "🇮🇪",
     "proprio": [["🇬🇧", "Associated British Foods"], ["🇬🇧", "Wittington Investments"]],
     "iso": "IRL", "v": {"fr": "Dublin", "en": "Dublin"},
     "adresse": "Arthur Ryan House, 22-24 Parnell Street",
     "lat": 53.3505, "lon": -6.2668,
     "url": {"fr": "https://www.primark.com/fr-fr", "en": "https://www.primark.com/"}},

    # Le fondateur, Friedrich Knapp, est mort en novembre 2024.
    {"id": "newyorker", "n": "New Yorker", "cat": "economique", "d": "🇩🇪",
     "proprio": [["🇩🇪", {"fr": "famille Knapp", "en": "Knapp family"}]],
     "iso": "DEU", "v": {"fr": "Braunschweig", "en": "Braunschweig"},
     "adresse": "Hansestraße 48",
     "lat": 52.320531, "lon": 10.482302,
     "url": {"fr": "https://www.newyorker.de/fr/", "en": "https://www.newyorker.de/"}},
]


def main():
    vus = set()
    for m in MARQUES:
        if m["id"] in vus:
            raise SystemExit("ERREUR : deux marques s'appellent « %s »" % m["id"])
        vus.add(m["id"])
        logo = os.path.join(DOSSIER, "logos", m["id"] + ".svg")
        if not os.path.exists(logo):
            raise SystemExit("ERREUR : il manque le logo %s" % logo)
    with open(os.path.join(DOSSIER, "marques.json"), "w", encoding="utf-8") as f:
        json.dump({"marques": MARQUES}, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")
    print("%d marques écrites dans data/marques/marques.json" % len(MARQUES))


if __name__ == "__main__":
    main()
