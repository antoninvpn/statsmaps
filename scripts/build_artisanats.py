#!/usr/bin/env python3
"""
build_artisanats.py — la carte des artisanats (rubrique Shopping).

Écrit data/artisanats/artisanats.json, que lit assets/js/marques.js : c'est le
même moteur que la carte des marques (demande d'Antonin, 2 janvier 2027).

UN POINT PAR MAISON : sa MANUFACTURE, là où elle fabrique.

D'OÙ VIENNENT LES DONNÉES (le 02/01/2027) :
  - les ADRESSES : sites officiels (Duralex ; La Table d'Arc pour Arques) et
    OpenStreetMap (House of Waterford) ;
  - les POSITIONS : OpenStreetMap ;
  - les PROPRIÉTAIRES : Fiskars, et la presse de 2026 (Arc, Duralex) ;
  - les LOGOS : sites officiels ; marques-de-france.fr pour Cristal d'Arques.

Pour ajouter une maison : un bloc dans ARTISANATS, son logo (SVG, cadré au plus
juste) dans data/artisanats/logos/<id>.svg, puis
    python3 scripts/build_artisanats.py
    python3 scripts/build_pages.py
Une nouvelle catégorie a aussi besoin de son nom dans i18n.js
(« artisanats_cat_… », en français et en anglais).
Les champs sont les mêmes que dans build_marques.py.
"""

import json
import os

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOSSIER = os.path.join(RACINE, "data", "artisanats")

ARTISANATS = [
    # L'atelier du centre-ville, ouvert aux visiteurs ; une grande partie de la
    # production se fait aujourd'hui hors d'Irlande. À Fiskars depuis 2015.
    {"id": "waterford", "n": "Waterford", "cat": "verre", "d": "🇮🇪",
     "proprio": [["🇫🇮", "Fiskars Group"]],
     "iso": "IRL", "v": {"fr": "Waterford", "en": "Waterford"},
     "adresse": "House of Waterford, The Mall",
     "lat": 52.259092, "lon": -7.106839,
     "url": {"fr": "https://waterford.com/", "en": "https://waterford.com/"}},

    # Marque de la Verrerie Arc 1825 (ex-Arc France), reprise au tribunal le
    # 20/03/2026 par Timothée Durand, seul actionnaire. Plus de cristal au plomb
    # depuis 2009 : verre « Diamax ».
    {"id": "cristaldarques", "n": "Cristal d'Arques", "cat": "verre", "d": "🇫🇷",
     "proprio": [["🇫🇷", "Verrerie Arc 1825"], ["🇫🇷", "Timothée Durand"]],
     "iso": "FRA", "v": {"fr": "Arques, près de Saint-Omer", "en": "Arques, near Saint-Omer"},
     "adresse": "104 avenue du Général de Gaulle",
     "lat": 50.730682, "lon": 2.301246,
     "url": {"fr": "https://www.latabledarc.com/pages/cristal-darques-paris",
             "en": "https://www.latabledarc.com/en/pages/cristal-darques-paris"}},

    # Reprise au tribunal le 14/10/2026 par Tomé, holding de Cédric Meston où
    # Xavier Niel (NJJ) a investi ; parts non publiées. Ce n'est plus une Scop.
    {"id": "duralex", "n": "Duralex", "cat": "verre", "d": "🇫🇷",
     "proprio": [["🇫🇷", "Tomé"], ["🇫🇷", "Cédric Meston"], ["🇫🇷", "Xavier Niel"]],
     "iso": "FRA", "v": {"fr": "La Chapelle-Saint-Mesmin, près d’Orléans",
                         "en": "La Chapelle-Saint-Mesmin, near Orléans"},
     "adresse": "7 rue du Petit Bois",
     "lat": 47.895103, "lon": 1.829375,
     "url": {"fr": "https://www.duralex.com/", "en": "https://www.duralex.com/en"}},
]


def main():
    vus = set()
    for m in ARTISANATS:
        if m["id"] in vus:
            raise SystemExit("ERREUR : deux maisons s'appellent « %s »" % m["id"])
        vus.add(m["id"])
        logo = os.path.join(DOSSIER, "logos", m["id"] + ".svg")
        if not os.path.exists(logo):
            raise SystemExit("ERREUR : il manque le logo %s" % logo)
    with open(os.path.join(DOSSIER, "artisanats.json"), "w", encoding="utf-8") as f:
        # La liste s'appelle « marques » : c'est le nom que lit le moteur commun.
        json.dump({"marques": ARTISANATS}, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")
    print("%d maisons écrites dans data/artisanats/artisanats.json" % len(ARTISANATS))


if __name__ == "__main__":
    main()
