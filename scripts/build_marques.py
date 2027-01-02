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

# d ......... le drapeau de la marque : le pays où elle est née (pour mémoire : le
#             site affiche partout le drapeau du siège, tiré de « iso »)
# proprio ... [drapeau, nom, part ou précision (facultatif)] ; un nom ou une
#             précision qui se traduit s'écrit {"fr": …, "en": …}
# Chaîne demandée par Antonin (23/12/2026), la même pour toutes les marques de Kering.
KERING = [["🇫🇷", "Kering"], ["🇫🇷", "Artémis"], ["🇫🇷", "Financière Pinault"],
          ["🇫🇷", {"fr": "famille Pinault", "en": "Pinault family"}]]

# L'entreprise, puis ses principaux actionnaires.
HUGO_BOSS = [["🇩🇪", "Hugo Boss"],
             ["🇬🇧", {"fr": "Frasers Group (50,08 %)", "en": "Frasers Group (50.08%)"}],
             ["🇮🇹", {"fr": "famille Marzotto (14 %)", "en": "Marzotto family (14%)"}]]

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

    # En France à la demande d'Antonin : siège de la société française (la maison mère est à Londres).
    {"id": "chanel", "n": "Chanel", "cat": "luxe", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "famille Wertheimer", "en": "Wertheimer family"}]],
     "iso": "FRA", "v": {"fr": "Neuilly-sur-Seine, près de Paris", "en": "Neuilly-sur-Seine, near Paris"},
     "adresse": "135 avenue Charles de Gaulle",
     "lat": 48.882419, "lon": 2.266663,
     "url": {"fr": "https://www.chanel.com/fr/", "en": "https://www.chanel.com/"}},

    # Cotée à Londres, sans propriétaire principal.
    {"id": "burberry", "n": "Burberry", "cat": "luxe", "d": "🇬🇧",
     "proprio": [["🇬🇧", "Burberry Group plc"]],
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

    # Deux marques de l'entreprise Hugo Boss, à la même adresse (demandé par Antonin le
    # 23/12/2026). Frasers Group a passé les 50 % le 23/10/2026.
    {"id": "boss", "n": "BOSS", "cat": "premium", "d": "🇩🇪",
     "proprio": HUGO_BOSS,
     "iso": "DEU", "v": {"fr": "Metzingen", "en": "Metzingen"},
     "adresse": "Holy-Allee 3",
     "lat": 48.546136, "lon": 9.271261,
     "url": {"fr": "https://www.hugoboss.com/fr/home", "en": "https://www.hugoboss.com/"}},

    {"id": "hugo", "n": "HUGO", "cat": "premium", "d": "🇩🇪",
     "proprio": HUGO_BOSS,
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

    # --- Sport (23/12/2026) ---

    # Cotée à New York ; part de Chip Wilson, son fondateur, au 30/04/2026.
    {"id": "lululemon", "n": "Lululemon", "cat": "sport", "d": "🇨🇦",
     "proprio": [["🇨🇦", "Chip Wilson",
                  {"fr": "cotée en bourse, premier actionnaire (8,7 %)",
                   "en": "publicly listed, largest shareholder (8.7%)"}]],
     "iso": "CAN", "v": {"fr": "Vancouver", "en": "Vancouver"},
     "adresse": "1818 Cornwall Avenue",
     "lat": 49.271996, "lon": -123.147093,
     "url": {"fr": "https://www.lululemon.fr/", "en": "https://shop.lululemon.com/"}},

    # En juillet 2026, Ben Francis négociait le rachat d'une partie des 21 %.
    {"id": "gymshark", "n": "Gymshark", "cat": "sport", "d": "🇬🇧",
     "proprio": [["🇬🇧", "Ben Francis", 70], ["🇺🇸", "General Atlantic", 21]],
     "iso": "GBR", "v": {"fr": "Solihull", "en": "Solihull"},
     "adresse": "Blythe Valley Park",
     "lat": 52.37359, "lon": -1.793731,
     "url": {"fr": "https://www.gymshark.com/", "en": "https://www.gymshark.com/"}},

    # Cotée à New York. Swoosh LLC, la société de la famille Knight, a 78,8 % des
    # actions de catégorie A, qui élisent la majorité du conseil (06/2026).
    {"id": "nike", "n": "Nike", "cat": "sport", "d": "🇺🇸",
     "proprio": [["🇺🇸", {"fr": "famille Knight (Swoosh LLC)", "en": "Knight family (Swoosh LLC)"},
                  {"fr": "cotée en bourse, actionnaire de contrôle",
                   "en": "publicly listed, controlling shareholder"}]],
     "iso": "USA", "v": {"fr": "Beaverton (Oregon)", "en": "Beaverton (Oregon)"},
     "adresse": "One Bowerman Drive",
     "lat": 45.510314, "lon": -122.831375,
     "url": {"fr": "https://www.nike.com/fr/", "en": "https://www.nike.com/"}},

    {"id": "converse", "n": "Converse", "cat": "sport", "d": "🇺🇸",
     "proprio": [["🇺🇸", "Nike"]],
     "iso": "USA", "v": {"fr": "Boston", "en": "Boston"},
     "adresse": "1 Lovejoy Wharf",
     "lat": 42.367572, "lon": -71.059312,
     "url": {"fr": "https://www.converse.com/fr/", "en": "https://www.converse.com/"}},

    # Fondée en 2021, fabriquée surtout en Turquie (d'abord à Istanbul). Adresse et
    # mentions : wahhid.ru, 23/12/2026. Le site ne dit pas qui possède la marque ; il
    # ne nomme que la personne qui exploite la boutique en ligne : on ne l'affiche pas.
    # Position approchée : le n° 13 n'est pas dans OpenStreetMap, placé d'après les 1 et 3.
    {"id": "wahhid", "n": "WAHHID", "cat": "sport", "d": "🇷🇺",
     "proprio": [["", {"fr": "non communiqué", "en": "not disclosed"}]],
     "iso": "RUS", "v": {"fr": "Makhatchkala (Daghestan)", "en": "Makhachkala (Dagestan)"},
     "adresse": "13 rue Tcheerov",
     "lat": 42.98255, "lon": 47.47685,
     "url": {"fr": "https://wahhid.ru/", "en": "https://wahhid.ru/"}},

    # --- Plein air (23/12/2026) ---

    # Mousse Partners, la société d'investissement de la famille Wertheimer (Chanel),
    # a 49 % ; le reste est surtout au couple dirigeant (Bændablaðið).
    {"id": "66north", "n": "66°North", "cat": "pleinair", "d": "🇮🇸",
     "proprio": [["🇮🇸", "Helgi Óskarsson", {"fr": "majorité", "en": "majority"}],
                 ["🇮🇸", "Bjarney Harðardóttir"],
                 ["🇫🇷", {"fr": "famille Wertheimer (Chanel)", "en": "Wertheimer family (Chanel)"}, 49]],
     "iso": "ISL", "v": {"fr": "Garðabær, près de Reykjavik", "en": "Garðabær, near Reykjavik"},
     "adresse": "Miðhraun 11",
     "lat": 64.077374, "lon": -21.923653,
     "url": {"fr": "https://www.66north.com/", "en": "https://www.66north.com/"}},

    {"id": "llbean", "n": "L.L.Bean", "cat": "pleinair", "d": "🇺🇸",
     "proprio": [["🇺🇸", {"fr": "famille du fondateur, Leon Leonwood Bean",
                          "en": "family of the founder, Leon Leonwood Bean"}]],
     "iso": "USA", "v": {"fr": "Freeport (Maine)", "en": "Freeport (Maine)"},
     "adresse": "15 Casco Street",
     "lat": 43.848734, "lon": -70.109984,
     "url": {"fr": "https://www.llbean.com/", "en": "https://www.llbean.com/"}},

    # Dans l'immeuble de VF Corporation, son propriétaire.
    {"id": "thenorthface", "n": "The North Face", "cat": "pleinair", "d": "🇺🇸",
     "proprio": [["🇺🇸", "VF Corporation"]],
     "iso": "USA", "v": {"fr": "Denver", "en": "Denver"},
     "adresse": "1551 Wewatta Street",
     "lat": 39.752238, "lon": -105.003248,
     "url": {"fr": "https://www.thenorthface.fr/", "en": "https://www.thenorthface.com/"}},

    {"id": "carhartt", "n": "Carhartt", "cat": "pleinair", "d": "🇺🇸",
     "proprio": [["🇺🇸", {"fr": "famille du fondateur, Hamilton Carhartt",
                          "en": "family of the founder, Hamilton Carhartt"}]],
     "iso": "USA", "v": {"fr": "Dearborn, près de Détroit", "en": "Dearborn, near Detroit"},
     "adresse": "5750 Mercury Drive",
     "lat": 42.332563, "lon": -83.204248,
     "url": {"fr": "https://www.carhartt.com/", "en": "https://www.carhartt.com/"}},

    {"id": "merrell", "n": "Merrell", "cat": "pleinair", "d": "🇺🇸",
     "proprio": [["🇺🇸", "Wolverine World Wide"]],
     "iso": "USA", "v": {"fr": "Rockford (Michigan)", "en": "Rockford (Michigan)"},
     "adresse": "9341 Courtland Drive NE",
     "lat": 43.134254, "lon": -85.541851,
     "url": {"fr": "https://www.merrell.com/FR/fr_FR/home", "en": "https://www.merrell.com/"}},

    # --- 23/12/2026, suite. "depuis" : année de lancement, affichée « (1975-) »
    # après le nom ; demandée par Antonin pour Zara. ---

    # Cotée à New York. Les actions de catégorie B (famille Lauren) ont environ 86 %
    # des droits de vote (assemblée 2026).
    {"id": "ralphlauren", "n": "Ralph Lauren", "cat": "premium", "d": "🇺🇸",
     "proprio": [["🇺🇸", {"fr": "famille Lauren (86 % des droits de vote)",
                          "en": "Lauren family (86% of voting rights)"},
                  {"fr": "cotée en bourse, actionnaire de contrôle",
                   "en": "publicly listed, controlling shareholder"}]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "650 Madison Avenue",
     "lat": 40.76388, "lon": -73.971616,
     "url": {"fr": "https://www.ralphlauren.fr/", "en": "https://www.ralphlauren.com/"}},

    {"id": "zara", "n": "Zara", "depuis": 1975, "cat": "fastfashion", "d": "🇪🇸",
     "proprio": [["🇪🇸", "Inditex"]],
     "iso": "ESP", "v": {"fr": "Arteixo, près de La Corogne", "en": "Arteixo, near A Coruña"},
     "adresse": "Avenida da Deputación, Sabón",
     "lat": 43.313099, "lon": -8.504318,
     "url": {"fr": "https://www.zara.com/fr/", "en": "https://www.zara.com/"}},

    {"id": "balenciaga", "n": "Balenciaga", "cat": "luxe", "d": "🇫🇷",
     "proprio": KERING,
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "40 rue de Sèvres",
     "lat": 48.849563, "lon": 2.32251,
     "url": {"fr": "https://www.balenciaga.com/fr-fr", "en": "https://www.balenciaga.com/en-us"}},

    # Exor : 24,1 % au 30/06/2026. Le partage du reste n'est pas publié.
    {"id": "louboutin", "n": "Christian Louboutin", "cat": "luxe", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "fondateurs, dont Christian Louboutin",
                          "en": "founders, including Christian Louboutin"},
                  {"fr": "majorité", "en": "majority"}],
                 ["🇮🇹", {"fr": "Exor (famille Agnelli)", "en": "Exor (Agnelli family)"}, 24.1]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "19 rue Jean-Jacques Rousseau",
     "lat": 48.8627, "lon": 2.340781,
     "url": {"fr": "https://eu.christianlouboutin.com/fr_fr/", "en": "https://us.christianlouboutin.com/"}},

    # 1913 Group : nouveau nom de Prada Group depuis le 01/12/2026.
    {"id": "versace", "n": "Versace", "cat": "luxe", "d": "🇮🇹",
     "proprio": [["🇮🇹", "1913 Group"]],
     "iso": "ITA", "v": {"fr": "Milan", "en": "Milan"},
     "adresse": "Piazza Luigi Einaudi 4",
     "lat": 45.482824, "lon": 9.194704,
     "url": {"fr": "https://www.versace.com/fr/fr/", "en": "https://www.versace.com/"}},

    # --- Beauté (23/12/2026) ---

    # Bioeffect hf., séparée d'ORF Líftækni en 2022 avec les mêmes actionnaires ; TEG
    # Commerce (Quantifi) est entrée au capital fin 2025. Pas de liste des parts publiée.
    {"id": "bioeffect", "n": "BIOEFFECT", "cat": "beaute", "d": "🇮🇸",
     "proprio": [["", {"fr": "plusieurs actionnaires, parts non communiquées",
                       "en": "several shareholders, stakes not disclosed"}]],
     "iso": "ISL", "v": {"fr": "Kópavogur, près de Reykjavik", "en": "Kópavogur, near Reykjavik"},
     "adresse": "Víkurhvarf 7",
     "lat": 64.096231, "lon": -21.8127,
     "url": {"fr": "https://eu.bioeffect.com/", "en": "https://www.bioeffect.com/"}},

    # --- 23/12/2026, suite ---

    {"id": "guerlain", "n": "Guerlain", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", "LVMH"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "68 avenue des Champs-Élysées",
     "lat": 48.870911, "lon": 2.305166,
     "url": {"fr": "https://www.guerlain.com/fr/fr-fr/", "en": "https://www.guerlain.com/"}},

    # Marque née à Paris (drapeau choisi par nous), siège à Amsterdam.
    {"id": "karllagerfeld", "n": "Karl Lagerfeld", "cat": "premium", "d": "🇫🇷",
     "proprio": [["🇺🇸", "G-III Apparel Group"]],
     "iso": "NLD", "v": {"fr": "Amsterdam", "en": "Amsterdam"},
     "adresse": "Raadhuisstraat 32",
     "lat": 52.373613, "lon": 4.886621,
     "url": {"fr": "https://www.karllagerfeld.com/fr-fr", "en": "https://www.karllagerfeld.com/"}},

    {"id": "dior", "n": "Dior", "cat": "luxe", "d": "🇫🇷",
     "proprio": [["🇫🇷", "LVMH"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "30 avenue Montaigne",
     "lat": 48.866693, "lon": 2.30612,
     "url": {"fr": "https://www.dior.com/fr_fr", "en": "https://www.dior.com/"}},

    {"id": "gucci", "n": "Gucci", "cat": "luxe", "d": "🇮🇹",
     "proprio": KERING,
     "iso": "ITA", "v": {"fr": "Florence", "en": "Florence"},
     "adresse": "Via de' Tornabuoni 73/R",
     "lat": 43.771207, "lon": 11.251253,
     "url": {"fr": "https://www.gucci.com/fr/fr/", "en": "https://www.gucci.com/"}},

    # Siège officiel à Yamaguchi ; grands bureaux à Tokyo (Ariake et Roppongi).
    {"id": "uniqlo", "n": "Uniqlo", "cat": "fastfashion", "d": "🇯🇵",
     "proprio": [["🇯🇵", "Fast Retailing"]],
     "iso": "JPN", "v": {"fr": "Yamaguchi", "en": "Yamaguchi"},
     "adresse": "10717-1 Sayama",
     "lat": 34.034442, "lon": 131.334372,
     "url": {"fr": "https://www.uniqlo.com/fr/fr/", "en": "https://www.uniqlo.com/"}},

    # « Majority-owned by Thais », dit l'entreprise ; pas de liste publiée.
    {"id": "jimthompson", "n": "Jim Thompson", "cat": "premium", "d": "🇹🇭",
     "proprio": [["🇹🇭", {"fr": "actionnaires thaïlandais (majoritaires)",
                          "en": "Thai shareholders (majority)"}]],
     "iso": "THA", "v": {"fr": "Bangkok", "en": "Bangkok"},
     "adresse": "96 Soi Phueng Mi 29, Sukhumvit 93",
     "lat": 13.703227, "lon": 100.619509,
     "url": {"fr": "https://www.jimthompson.com/", "en": "https://www.jimthompson.com/"}},

    {"id": "havaianas", "n": "Havaianas", "cat": "economique", "d": "🇧🇷",
     "proprio": [["🇧🇷", "Alpargatas"]],
     "iso": "BRA", "v": {"fr": "São Paulo", "en": "São Paulo"},
     "adresse": "Avenida das Nações Unidas, 14261",
     "lat": -23.623732, "lon": -46.702285,
     "url": {"fr": "https://www.havaianas-store.com/fr", "en": "https://havaianas.com/"}},

    # --- 23/12/2026, suite ---

    {"id": "pullandbear", "n": "Pull&Bear", "depuis": 1991, "cat": "economique", "d": "🇪🇸",
     "proprio": [["🇪🇸", "Inditex"]],
     "iso": "ESP", "v": {"fr": "Narón, près de Ferrol", "en": "Narón, near Ferrol"},
     "adresse": "Avenida de Gonzalo Navarro 37-43",
     "lat": 43.530325, "lon": -8.202478,
     "url": {"fr": "https://www.pullandbear.com/fr/", "en": "https://www.pullandbear.com/"}},

    {"id": "prada", "n": "Prada", "cat": "luxe", "d": "🇮🇹",
     "proprio": [["🇮🇹", "1913 Group"]],
     "iso": "ITA", "v": {"fr": "Milan", "en": "Milan"},
     "adresse": "Via Antonio Fogazzaro 28",
     "lat": 45.457036, "lon": 9.210415,
     "url": {"fr": "https://www.prada.com/fr/fr.html", "en": "https://www.prada.com/"}},

    # Marque américaine, siège mondial à Amsterdam.
    {"id": "tommyhilfiger", "n": "Tommy Hilfiger", "cat": "premium", "d": "🇺🇸",
     "proprio": [["🇺🇸", "PVH"]],
     "iso": "NLD", "v": {"fr": "Amsterdam", "en": "Amsterdam"},
     "adresse": "Danzigerkade 165",
     "lat": 52.401948, "lon": 4.87523,
     "url": {"fr": "https://fr.tommy.com/", "en": "https://usa.tommy.com/"}},

    {"id": "calvinklein", "n": "Calvin Klein", "cat": "premium", "d": "🇺🇸",
     "proprio": [["🇺🇸", "PVH"]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "205 West 39th Street",
     "lat": 40.754592, "lon": -73.988932,
     "url": {"fr": "https://www.calvinklein.fr/", "en": "https://www.calvinklein.us/"}},

    # Joaillerie

    # Direction générale ; le siège légal est à la boutique, Via dei Condotti 11.
    {"id": "bvlgari", "n": "Bvlgari", "cat": "joaillerie", "d": "🇮🇹",
     "proprio": [["🇫🇷", "LVMH"]],
     "iso": "ITA", "v": {"fr": "Rome", "en": "Rome"},
     "adresse": "Lungotevere Marzio 11",
     "lat": 41.903497, "lon": 12.474327,
     "url": {"fr": "https://www.bulgari.com/fr-fr/", "en": "https://www.bulgari.com/"}},

    {"id": "cartier", "n": "Cartier", "cat": "joaillerie", "d": "🇫🇷",
     "proprio": [["🇨🇭", "Richemont"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "33 rue Boissy d'Anglas",
     "lat": 48.869755, "lon": 2.322213,
     "url": {"fr": "https://www.cartier.com/fr-fr/home", "en": "https://www.cartier.com/"}},

    {"id": "tiffany", "n": "Tiffany & Co.", "cat": "joaillerie", "d": "🇺🇸",
     "proprio": [["🇫🇷", "LVMH"]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "200 Fifth Avenue",
     "lat": 40.742155, "lon": -73.989865,
     "url": {"fr": "https://www.tiffany.fr/", "en": "https://www.tiffany.com/"}},

    {"id": "vancleefarpels", "n": "Van Cleef & Arpels", "cat": "joaillerie", "d": "🇫🇷",
     "proprio": [["🇨🇭", "Richemont"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "22 place Vendôme",
     "lat": 48.867661, "lon": 2.330523,
     "url": {"fr": "https://www.vancleefarpels.com/fr/fr/home.html", "en": "https://www.vancleefarpels.com/"}},

    # Vente de 15 % annoncée le 16/12/2026, à conclure début 2027 : 10 % L'Oréal,
    # 2 % EssilorLuxottica, 3 % aux héritiers. À mettre à jour à ce moment-là.
    {"id": "armani", "n": "Armani", "cat": "luxe", "d": "🇮🇹",
     "proprio": [["🇮🇹", {"fr": "fondation Giorgio Armani", "en": "Giorgio Armani Foundation"}]],
     "iso": "ITA", "v": {"fr": "Milan", "en": "Milan"},
     "adresse": "Via Borgonuovo 11",
     "lat": 45.471226, "lon": 9.190717,
     "url": {"fr": "https://www.armani.com/fr-fr/", "en": "https://www.armani.com/"}},

    # LVMH est passé de 85 à 94 % (annonce de janvier 2026). Siège à Quarona, bureaux
    # de direction à Milan ; point posé sur le site de l'entreprise à Quarona.
    {"id": "loropiana", "n": "Loro Piana", "cat": "luxe", "d": "🇮🇹",
     "proprio": [["🇫🇷", "LVMH", 94],
                 ["🇮🇹", {"fr": "famille Loro Piana", "en": "Loro Piana family"}, 6]],
     "iso": "ITA", "v": {"fr": "Quarona (Piémont)", "en": "Quarona (Piedmont)"},
     "adresse": "Corso Rolandi 10",
     "lat": 45.75669, "lon": 8.269027,
     "url": {"fr": "https://www.loropiana.com/fr/", "en": "https://www.loropiana.com/en/"}},

    # --- Montres (23/12/2026) ---

    {"id": "rolex", "n": "Rolex", "cat": "montres", "d": "🇨🇭",
     "proprio": [["🇨🇭", {"fr": "fondation Hans Wilsdorf", "en": "Hans Wilsdorf Foundation"}]],
     "iso": "CHE", "v": {"fr": "Genève", "en": "Geneva"},
     "adresse": "Rue François-Dussaud 3-5-7",
     "lat": 46.192856, "lon": 6.133448,
     "url": {"fr": "https://www.rolex.com/fr", "en": "https://www.rolex.com/"}},

    # Marque suédoise (Antonin avait écrit 🇧🇪). Timex a tout racheté le 02/07/2026.
    {"id": "danielwellington", "n": "Daniel Wellington", "cat": "montres", "d": "🇸🇪",
     "proprio": [["🇺🇸", "Timex Group"]],
     "iso": "SWE", "v": {"fr": "Stockholm", "en": "Stockholm"},
     "adresse": "Vasagatan 12",
     "lat": 59.329839, "lon": 18.060317,
     "url": {"fr": "https://www.danielwellington.com/fr/", "en": "https://www.danielwellington.com/"}},

    {"id": "gshock", "n": "G-SHOCK", "cat": "montres", "d": "🇯🇵",
     "proprio": [["🇯🇵", "Casio"]],
     "iso": "JPN", "v": {"fr": "Tokyo", "en": "Tokyo"},
     "adresse": "1-6-2 Hon-machi, Shibuya",
     "lat": 35.680737, "lon": 139.685165,
     "url": {"fr": "https://www.casio.com/fr/watches/gshock/", "en": "https://www.casio.com/intl/watches/gshock/"}},

    {"id": "seiko", "n": "Seiko", "cat": "montres", "d": "🇯🇵",
     "proprio": [["🇯🇵", "Seiko Group"]],
     "iso": "JPN", "v": {"fr": "Tokyo", "en": "Tokyo"},
     "adresse": "1-26-1 Ginza",
     "lat": 35.673904, "lon": 139.771881,
     "url": {"fr": "https://www.seikowatches.com/fr-fr", "en": "https://www.seikowatches.com/global-en"}},

    # --- 23/12/2026, suite ---

    # Stefano Gabbana a quitté la présidence le 01/01/2026 et réfléchit à vendre ses 40 % :
    # à surveiller. Position du n° 10 estimée entre les n° 1 et 11 de la rue.
    {"id": "dolcegabbana", "n": "Dolce & Gabbana", "cat": "luxe", "d": "🇮🇹",
     "proprio": [["🇮🇹", "Domenico Dolce", 40], ["🇮🇹", "Stefano Gabbana", 40],
                 ["🇮🇹", {"fr": "Alfonso et Dorotea Dolce", "en": "Alfonso and Dorotea Dolce"}, 20]],
     "iso": "ITA", "v": {"fr": "Milan", "en": "Milan"},
     "adresse": "Via Carlo Goldoni 10",
     "lat": 45.46913, "lon": 9.2095,
     "url": {"fr": "https://www.dolcegabbana.com/fr-fr/", "en": "https://www.dolcegabbana.com/"}},

    {"id": "yvessaintlaurent", "n": "Yves Saint Laurent", "cat": "luxe", "d": "🇫🇷",
     "proprio": KERING,
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "37-39 rue de Bellechasse",
     "lat": 48.85698, "lon": 2.321723,
     "url": {"fr": "https://www.ysl.com/fr-fr", "en": "https://www.ysl.com/"}},

    {"id": "givenchy", "n": "Givenchy", "cat": "luxe", "d": "🇫🇷",
     "proprio": [["🇫🇷", "LVMH"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "3 avenue George V",
     "lat": 48.865383, "lon": 2.301139,
     "url": {"fr": "https://www.givenchy.com/fr/fr/homepage", "en": "https://www.givenchy.com/"}},

    {"id": "patekphilippe", "n": "Patek Philippe", "cat": "montres", "d": "🇨🇭",
     "proprio": [["🇨🇭", {"fr": "famille Stern", "en": "Stern family"}]],
     "iso": "CHE", "v": {"fr": "Plan-les-Ouates, près de Genève", "en": "Plan-les-Ouates, near Geneva"},
     "adresse": "Chemin du Pont-du-Centenaire 141",
     "lat": 46.167267, "lon": 6.112856,
     "url": {"fr": "https://www.patek.com/fr/accueil", "en": "https://www.patek.com/en/home"}},

    # L'Oréal : 10 % depuis février 2025. Puig avait eu 10 %, rachetés depuis.
    {"id": "jacquemus", "n": "Jacquemus", "cat": "luxe", "d": "🇫🇷",
     "proprio": [["🇫🇷", "Simon Porte Jacquemus", {"fr": "majorité", "en": "majority"}],
                 ["🇫🇷", "L'Oréal Groupe", 10]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "64 rue de Lisbonne",
     "lat": 48.877469, "lon": 2.307439,
     "url": {"fr": "https://www.jacquemus.com/fr", "en": "https://www.jacquemus.com/"}},

    {"id": "chloe", "n": "Chloé", "cat": "luxe", "d": "🇫🇷",
     "proprio": [["🇨🇭", "Richemont"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "5-7 avenue Percier",
     "lat": 48.874272, "lon": 2.314255,
     "url": {"fr": "https://www.chloe.com/fr", "en": "https://www.chloe.com/"}},

    # Ligne du groupe Armani, posée sur les bureaux de la Via Bergognone (premier siège
    # cité par le groupe). Même mise à jour qu'Armani à prévoir début 2027.
    {"id": "emporioarmani", "n": "Emporio Armani", "cat": "premium", "d": "🇮🇹",
     "proprio": [["🇮🇹", {"fr": "groupe Armani", "en": "Armani Group"}],
                 ["🇮🇹", {"fr": "fondation Giorgio Armani", "en": "Giorgio Armani Foundation"}]],
     "iso": "ITA", "v": {"fr": "Milan", "en": "Milan"},
     "adresse": "Via Bergognone 59",
     "lat": 45.451741, "lon": 9.165335,
     "url": {"fr": "https://www.armani.com/fr-fr/emporio-armani/", "en": "https://www.armani.com/en-us/emporio-armani/"}},

    # --- 23/12/2026, suite ---

    {"id": "shiseido", "n": "Shiseido", "cat": "beaute", "d": "🇯🇵",
     "proprio": [["🇯🇵", "Shiseido Company, Limited"]],
     "iso": "JPN", "v": {"fr": "Tokyo", "en": "Tokyo"},
     "adresse": "7-5-5 Ginza",
     "lat": 35.669964, "lon": 139.761597,
     "url": {"fr": "https://www.shiseido.fr/", "en": "https://www.shiseido.com/"}},

    {"id": "shuuemura", "n": "Shu Uemura", "cat": "beaute", "d": "🇯🇵",
     "proprio": [["🇫🇷", "L'Oréal Groupe"]],
     "iso": "JPN", "v": {"fr": "Tokyo", "en": "Tokyo"},
     "adresse": "Shinjuku Park Tower, 3-7-1 Nishi-Shinjuku",
     "lat": 35.68668, "lon": 139.690826,
     "url": {"fr": "https://fr.shuuemura.ca/", "en": "https://www.shuuemura-usa.com/"}},

    {"id": "bershka", "n": "Bershka", "depuis": 1998, "cat": "economique", "d": "🇪🇸",
     "proprio": [["🇪🇸", "Inditex"]],
     "iso": "ESP", "v": {"fr": "Tordera, près de Barcelone", "en": "Tordera, near Barcelona"},
     "adresse": "Polígono Inditex, Carretera Tordera-Palafolls",
     "lat": 41.697175, "lon": 2.729858,
     "url": {"fr": "https://www.bershka.com/fr/", "en": "https://www.bershka.com/"}},

    {"id": "mango", "n": "Mango", "cat": "economique", "d": "🇪🇸",
     "proprio": [["🇪🇸", {"fr": "famille Andic", "en": "Andic family"}, 95], ["🇪🇸", "Toni Ruiz", 5]],
     "iso": "ESP", "v": {"fr": "Palau-solità i Plegamans, près de Barcelone", "en": "Palau-solità i Plegamans, near Barcelona"},
     "adresse": "Carrer dels Mercaders 9-11",
     "lat": 41.560184, "lon": 2.180167,
     "url": {"fr": "https://shop.mango.com/fr/fr", "en": "https://shop.mango.com/"}},

    # Antonin avait écrit « 1999?- » : lancée en 1994, rachetée par Inditex en 1999.
    {"id": "stradivarius", "n": "Stradivarius", "depuis": 1994, "cat": "economique", "d": "🇪🇸",
     "proprio": [["🇪🇸", "Inditex"]],
     "iso": "ESP", "v": {"fr": "Cerdanyola del Vallès, près de Barcelone", "en": "Cerdanyola del Vallès, near Barcelona"},
     "adresse": "Avinguda de la Ciència 26-36",
     "lat": 41.490077, "lon": 2.111532,
     "url": {"fr": "https://www.stradivarius.com/fr/", "en": "https://www.stradivarius.com/"}},

    # Entreprise basée à Toronto, vêtements fabriqués à Kyiv. Pas d'adresse publique :
    # point posé au centre de Toronto.
    {"id": "saintjavelin", "n": "Saint Javelin", "cat": "pleinair", "d": "🇺🇦",
     "proprio": [["🇨🇦", {"fr": "Christian Borys (fondateur)", "en": "Christian Borys (founder)"}]],
     "iso": "CAN", "v": {"fr": "Toronto", "en": "Toronto"},
     "adresse": "",
     "lat": 43.6532, "lon": -79.3832,
     "url": {"fr": "https://www.saintjavelin.com/", "en": "https://www.saintjavelin.com/"}},

    {"id": "loewe", "n": "Loewe", "cat": "luxe", "d": "🇪🇸",
     "proprio": [["🇫🇷", "LVMH"]],
     "iso": "ESP", "v": {"fr": "Madrid", "en": "Madrid"},
     "adresse": "Calle de Goya 4",
     "lat": 40.425204, "lon": -3.687466,
     "url": {"fr": "https://www.loewe.com/eur/fr/home", "en": "https://www.loewe.com/"}},

    {"id": "levis", "n": "Levi's", "cat": "premium", "d": "🇺🇸",
     "proprio": [["🇺🇸", {"fr": "famille Haas (descendants de Levi Strauss)",
                          "en": "Haas family (descendants of Levi Strauss)"},
                  {"fr": "cotée en bourse, actionnaire de contrôle",
                   "en": "publicly listed, controlling shareholder"}]],
     "iso": "USA", "v": {"fr": "San Francisco", "en": "San Francisco"},
     "adresse": "1155 Battery Street",
     "lat": 37.801722, "lon": -122.402296,
     "url": {"fr": "https://www.levi.com/FR/fr_FR/", "en": "https://www.levi.com/"}},

    # Groupe coté en bourse ; parts dans le groupe au 31/12/2025.
    {"id": "lorealparis", "n": "L'Oréal Paris", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", "L'Oréal Groupe"],
                 ["🇫🇷", {"fr": "famille Bettencourt Meyers", "en": "Bettencourt Meyers family"}, 34.8],
                 ["🇨🇭", "Nestlé", 20.2]],
     "iso": "FRA", "v": {"fr": "Clichy, près de Paris", "en": "Clichy, near Paris"},
     "adresse": "41 rue Martre",
     "lat": 48.89998, "lon": 2.308463,
     "url": {"fr": "https://www.loreal-paris.fr/", "en": "https://www.loreal-paris.co.uk/"}},

    {"id": "skinceuticals", "n": "SkinCeuticals", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇫🇷", "L'Oréal Groupe"]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "10 Hudson Yards",
     "lat": 40.752686, "lon": -74.001546,
     "url": {"fr": "https://www.skinceuticals.fr/", "en": "https://www.skinceuticals.com/"}},

    # Marque d'un Danois, dirigée depuis San Francisco par Kendo, filiale de LVMH.
    {"id": "olehenriksen", "n": "Ole Henriksen", "cat": "beaute", "d": "🇩🇰",
     "proprio": [["🇺🇸", "Kendo"], ["🇫🇷", "LVMH"]],
     "iso": "USA", "v": {"fr": "San Francisco", "en": "San Francisco"},
     "adresse": "425 Market Street",
     "lat": 37.791204, "lon": -122.398153,
     "url": {"fr": "https://olehenriksen.com/", "en": "https://olehenriksen.com/"}},

    # Discussions de fusion avec Puig arrêtées le 21/05/2026.
    {"id": "esteelauder", "n": "Estée Lauder", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇺🇸", {"fr": "famille Lauder", "en": "Lauder family"},
                  {"fr": "cotée en bourse, actionnaire de contrôle",
                   "en": "publicly listed, controlling shareholder"}]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "767 Fifth Avenue",
     "lat": 40.763538, "lon": -73.972252,
     "url": {"fr": "https://www.esteelauder.fr/", "en": "https://www.esteelauder.com/"}},

    {"id": "clinique", "n": "Clinique", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇺🇸", "The Estée Lauder Companies"]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "767 Fifth Avenue",
     "lat": 40.763538, "lon": -73.972252,
     "url": {"fr": "https://www.clinique.fr/", "en": "https://www.clinique.com/"}},

    {"id": "aveda", "n": "Aveda", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇺🇸", "The Estée Lauder Companies"]],
     "iso": "USA", "v": {"fr": "Blaine, près de Minneapolis", "en": "Blaine, near Minneapolis"},
     "adresse": "4000 Pheasant Ridge Drive",
     "lat": 45.16228, "lon": -93.169291,
     "url": {"fr": "https://www.aveda.fr/", "en": "https://www.aveda.com/"}},

    {"id": "theordinary", "n": "The Ordinary", "cat": "beaute", "d": "🇨🇦",
     "proprio": [["🇨🇦", "DECIEM"], ["🇺🇸", "The Estée Lauder Companies"]],
     "iso": "CAN", "v": {"fr": "Toronto", "en": "Toronto"},
     "adresse": "15 Fraser Avenue",
     "lat": 43.63566, "lon": -79.42306,
     "url": {"fr": "https://theordinary.com/fr-fr", "en": "https://theordinary.com/"}},

    # Marque suisse, avec une grande filiale allemande (Schwäbisch Gmünd). Les deux
    # actionnaires ont ensemble 77,1 % des votes et 34,2 % du capital (rapport 2025).
    {"id": "weleda", "n": "Weleda", "cat": "beaute", "d": "🇨🇭",
     "proprio": [["🇨🇭", {"fr": "Société anthroposophique universelle et Klinik Arlesheim",
                          "en": "General Anthroposophical Society and Klinik Arlesheim"},
                  {"fr": "77,1 % des votes", "en": "77.1% of votes"}]],
     "iso": "CHE", "v": {"fr": "Arlesheim, près de Bâle", "en": "Arlesheim, near Basel"},
     "adresse": "Dychweg 14",
     "lat": 47.4955, "lon": 7.607172,
     "url": {"fr": "https://www.weleda.fr/", "en": "https://www.weleda.com/"}},

    {"id": "babor", "n": "Babor", "cat": "beaute", "d": "🇩🇪",
     "proprio": [["🇩🇪", {"fr": "famille Vossen", "en": "Vossen family"}]],
     "iso": "DEU", "v": {"fr": "Aix-la-Chapelle", "en": "Aachen"},
     "adresse": "Neuenhofstraße 180",
     "lat": 50.7631, "lon": 6.151439,
     "url": {"fr": "https://be.babor.com/", "en": "https://uk.babor.com/"}},

    # Un départ du siège pour Paris a été annoncé en 2014 ; création restée à Milan.
    {"id": "miumiu", "n": "Miu Miu", "cat": "luxe", "d": "🇮🇹",
     "proprio": [["🇮🇹", "1913 Group"]],
     "iso": "ITA", "v": {"fr": "Milan", "en": "Milan"},
     "adresse": "Via Antonio Fogazzaro 28",
     "lat": 45.457036, "lon": 9.210415,
     "url": {"fr": "https://www.miumiu.com/fr/fr.html", "en": "https://www.miumiu.com/"}},

    # Marque espagnole lancée en 1985 ; 1991 est la date d'entrée d'Inditex.
    {"id": "massimodutti", "n": "Massimo Dutti", "depuis": 1985, "cat": "premium", "d": "🇪🇸",
     "proprio": [["🇪🇸", "Inditex"]],
     "iso": "ESP", "v": {"fr": "Tordera, près de Barcelone", "en": "Tordera, near Barcelona"},
     "adresse": "Carrer de la Mare de Déu de Montserrat 17",
     "lat": 41.696372, "lon": 2.728086,
     "url": {"fr": "https://www.massimodutti.com/fr/", "en": "https://www.massimodutti.com/"}},

    {"id": "celine", "n": "Celine", "cat": "luxe", "d": "🇫🇷",
     "proprio": [["🇫🇷", "LVMH"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "16 rue Vivienne",
     "lat": 48.867866, "lon": 2.340156,
     "url": {"fr": "https://www.celine.com/fr-fr/home", "en": "https://www.celine.com/"}},

    # Cotée en bourse ; part du capital au 31/08/2026 (environ 85 % des votes).
    {"id": "hm", "n": "H&M", "cat": "fastfashion", "d": "🇸🇪",
     "proprio": [["🇸🇪", {"fr": "famille Persson", "en": "Persson family"}, 68.3]],
     "iso": "SWE", "v": {"fr": "Stockholm", "en": "Stockholm"},
     "adresse": "Mäster Samuelsgatan 46A",
     "lat": 59.33312, "lon": 18.06295,
     "url": {"fr": "https://www2.hm.com/fr_fr/index.html", "en": "https://www2.hm.com/"}},

    # Marque suédoise (Collection of Style), siège à Londres.
    {"id": "cos", "n": "COS", "cat": "premium", "d": "🇸🇪",
     "proprio": [["🇸🇪", "H&M Group"]],
     "iso": "GBR", "v": {"fr": "Londres", "en": "London"},
     "adresse": "1 New Oxford Street",
     "lat": 51.517155, "lon": -0.123306,
     "url": {"fr": "https://www.cos.com/fr-fr", "en": "https://www.cos.com/"}},

    {"id": "aspinal", "n": "Aspinal of London", "cat": "luxe", "d": "🇬🇧",
     "proprio": [["🇬🇧", "Iain Burton", 76.4]],
     "iso": "GBR", "v": {"fr": "Fernhurst (Sussex)", "en": "Fernhurst (Sussex)"},
     "adresse": "Aspinal House, Midhurst Road",
     "lat": 51.034132, "lon": -0.722683,
     "url": {"fr": "https://www.aspinaloflondon.com/", "en": "https://www.aspinaloflondon.com/"}},

    {"id": "abercrombie", "n": "Abercrombie & Fitch", "cat": "premium", "d": "🇺🇸",
     "proprio": [["🇺🇸", "Abercrombie & Fitch Co."]],
     "iso": "USA", "v": {"fr": "New Albany (Ohio)", "en": "New Albany (Ohio)"},
     "adresse": "6301 Fitch Path",
     "lat": 40.092652, "lon": -82.775594,
     "url": {"fr": "https://www.abercrombie.com/shop/eu", "en": "https://www.abercrombie.com/"}},

    # Cotée en bourse ; part de la famille Fisher au 13/03/2026.
    {"id": "gap", "n": "Gap", "cat": "economique", "d": "🇺🇸",
     "proprio": [["🇺🇸", {"fr": "famille Fisher", "en": "Fisher family"}, 38.7]],
     "iso": "USA", "v": {"fr": "San Francisco", "en": "San Francisco"},
     "adresse": "2 Folsom Street",
     "lat": 37.790794, "lon": -122.390982,
     "url": {"fr": "https://www.gap-france.fr/", "en": "https://www.gap.com/"}},

    # Pas cotée en bourse : parts non publiées.
    {"id": "skims", "n": "Skims", "cat": "premium", "d": "🇺🇸",
     "proprio": [["🇺🇸", "Kim Kardashian"], ["🇸🇪", "Jens Grede"],
                 ["", {"fr": "investisseurs", "en": "investors"}]],
     "iso": "USA", "v": {"fr": "Los Angeles", "en": "Los Angeles"},
     "adresse": "1601 Vine Street",
     "lat": 34.099915, "lon": -118.326768,
     "url": {"fr": "https://skims.com/", "en": "https://skims.com/"}},

    # Cotée à Hong Kong depuis septembre 2026. La presse dit « siège à Singapour », mais les
    # documents officiels ne donnent que Guangzhou (activité) et les îles Caïmans (société).
    # Parts calculées avec le rapport du premier semestre 2026.
    {"id": "shein", "n": "Shein", "depuis": 2012, "cat": "ultrafastfashion", "d": "🇨🇳",
     "proprio": [["🇨🇳", "Xu Yangtian", 30.3],
                 ["🇨🇳", {"fr": "les trois autres fondateurs", "en": "the three other founders"}, 29.3]],
     "iso": "CHN", "v": {"fr": "Guangzhou", "en": "Guangzhou"},
     "adresse": "Building 5, Sihai City, Wanhui 2nd Road, Panyu",
     "lat": 23.007636, "lon": 113.345687,
     "url": {"fr": "https://fr.shein.com/", "en": "https://www.shein.com/"}},

    # Adresse de contact officielle (une boîte postale) : celle des bureaux n'est pas publiée.
    {"id": "cecred", "n": "Cécred", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇺🇸", "Beyoncé"]],
     "iso": "USA", "v": {"fr": "Los Angeles", "en": "Los Angeles"},
     "adresse": "5482 Wilshire Boulevard",
     "lat": 34.062167, "lon": -118.347962,
     "url": {"fr": "https://cecred.com/", "en": "https://cecred.com/"}},

    {"id": "martine", "n": "Martine Cosmetics", "cat": "beaute", "d": "🇧🇪",
     "proprio": [["🇧🇪", "Gaëlle Garcia Diaz"]],
     "iso": "BEL", "v": {"fr": "Braine-l'Alleud, près de Bruxelles", "en": "Braine-l'Alleud, near Brussels"},
     "adresse": "4 chemin du Blanc Caillou",
     "lat": 50.69038, "lon": 4.348263,
     "url": {"fr": "https://martinecosmetics.com/", "en": "https://martinecosmetics.com/en"}},

    {"id": "thebodyshop", "n": "The Body Shop", "cat": "beaute", "d": "🇬🇧",
     "proprio": [["🇬🇧", "Auréa"]],
     "iso": "GBR", "v": {"fr": "Brighton", "en": "Brighton"},
     "adresse": "Plus X, Lewes Road",
     "lat": 50.842454, "lon": -0.12071,
     "url": {"fr": "https://www.thebodyshop.com/", "en": "https://www.thebodyshop.com/"}},

    # Gérée par Kendo (LVMH). LVMH négocie la vente de sa moitié à MarcyPen, le fonds de
    # Jay-Z : rien de signé trouvé au 23/12/2026, à revérifier.
    {"id": "fentybeauty", "n": "Fenty Beauty", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇧🇧", "Rihanna", 50], ["🇫🇷", "LVMH", 50]],
     "iso": "USA", "v": {"fr": "San Francisco", "en": "San Francisco"},
     "adresse": "425 Market Street",
     "lat": 37.791204, "lon": -122.398153,
     "url": {"fr": "https://fentybeauty.com/", "en": "https://fentybeauty.com/"}},

    # Née à Toronto, dirigée depuis New York.
    {"id": "mac", "n": "MAC", "cat": "beaute", "d": "🇨🇦",
     "proprio": [["🇺🇸", "The Estée Lauder Companies"]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "767 Fifth Avenue",
     "lat": 40.763538, "lon": -73.972252,
     "url": {"fr": "https://www.maccosmetics.fr/", "en": "https://www.maccosmetics.com/"}},

    {"id": "paulaschoice", "n": "Paula's Choice", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇬🇧", "Unilever"]],
     "iso": "USA", "v": {"fr": "Seattle", "en": "Seattle"},
     "adresse": "605 5th Avenue South",
     "lat": 47.597101, "lon": -122.328546,
     "url": {"fr": "https://www.paulaschoice.fr/", "en": "https://www.paulaschoice.com/"}},

    # Marque française. Les parts exactes n'ont pas été trouvées.
    {"id": "byterry", "n": "By Terry", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "indépendante, fondée par Terry de Gunzburg",
                          "en": "independent, founded by Terry de Gunzburg"}]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "22 rue Erlanger",
     "lat": 48.846403, "lon": 2.261086,
     "url": {"fr": "https://eu.byterry.com/fr", "en": "https://www.byterry.com/"}},

    {"id": "headshoulders", "n": "Head & Shoulders", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇺🇸", "Procter & Gamble"]],
     "iso": "USA", "v": {"fr": "Cincinnati", "en": "Cincinnati"},
     "adresse": "1 Procter & Gamble Plaza",
     "lat": 39.10304, "lon": -84.507582,
     "url": {"fr": "https://www.headandshoulders.fr/", "en": "https://www.headandshoulders.com/"}},

    {"id": "peterthomasroth", "n": "Peter Thomas Roth", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇺🇸", {"fr": "son fondateur, Peter Thomas Roth", "en": "its founder, Peter Thomas Roth"}]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "400 Park Avenue",
     "lat": 40.760028, "lon": -73.972452,
     "url": {"fr": "https://www.peterthomasroth.com/", "en": "https://www.peterthomasroth.com/"}},

    {"id": "lancome", "n": "Lancôme", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", "L'Oréal Groupe"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "14 rue Royale",
     "lat": 48.868147, "lon": 2.323298,
     "url": {"fr": "https://www.lancome.fr/", "en": "https://www.lancome-usa.com/"}},

    # Adelis est majoritaire depuis 2018, les dirigeants sont minoritaires.
    {"id": "didriksons", "n": "Didriksons", "cat": "pleinair", "d": "🇸🇪",
     "proprio": [["🇸🇪", "Adelis"], ["", {"fr": "dirigeants", "en": "management"}]],
     "iso": "SWE", "v": {"fr": "Borås", "en": "Borås"},
     "adresse": "Prognosgatan 8",
     "lat": 57.692385, "lon": 12.809104,
     "url": {"fr": "https://www.didriksons.com/", "en": "https://www.didriksons.com/"}},

    {"id": "kenzo", "n": "Kenzo", "cat": "luxe", "d": "🇫🇷",
     "proprio": [["🇫🇷", "LVMH"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "18 rue Vivienne",
     "lat": 48.868225, "lon": 2.339772,
     "url": {"fr": "https://www.kenzo.com/fr-fr/accueil", "en": "https://www.kenzo.com/"}},

    {"id": "fendi", "n": "Fendi", "cat": "luxe", "d": "🇮🇹",
     "proprio": [["🇫🇷", "LVMH"]],
     "iso": "ITA", "v": {"fr": "Rome", "en": "Rome"},
     "adresse": "Palazzo della Civiltà Italiana, Quadrato della Concordia 3",
     "lat": 41.836705, "lon": 12.465124,
     "url": {"fr": "https://www.fendi.com/fr-fr/", "en": "https://www.fendi.com/"}},

    # Vendue par LVMH le 01/09/2026.
    {"id": "marcjacobs", "n": "Marc Jacobs", "cat": "luxe", "d": "🇺🇸",
     "proprio": [["🇺🇸", "WHP Global", 50], ["🇺🇸", "G-III", 50]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "72 Spring Street",
     "lat": 40.722463, "lon": -73.997719,
     "url": {"fr": "https://www.marcjacobs.com/", "en": "https://www.marcjacobs.com/"}},

    {"id": "chaumet", "n": "Chaumet", "cat": "joaillerie", "d": "🇫🇷",
     "proprio": [["🇫🇷", "LVMH"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "12 place Vendôme",
     "lat": 48.866976, "lon": 2.329961,
     "url": {"fr": "https://www.chaumet.com/fr-fr", "en": "https://www.chaumet.com/"}},

    # Vendue par LVMH en 2021, puis rachetée par ces deux groupes américains début 2025.
    {"id": "thomaspink", "n": "Thomas Pink", "cat": "premium", "d": "🇬🇧",
     "proprio": [["🇺🇸", "CP Brands"], ["🇺🇸", "Icon Luxury Group"]],
     "iso": "GBR", "v": {"fr": "Londres", "en": "London"},
     "adresse": "32 St James's Street",
     "lat": 51.507085, "lon": -0.139575,
     "url": {"fr": "https://thomaspink.com/", "en": "https://thomaspink.com/"}},

    {"id": "kiabi", "n": "Kiabi", "cat": "economique", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "Association familiale Mulliez", "en": "Mulliez Family Association"}]],
     "iso": "FRA", "v": {"fr": "Lezennes, près de Lille", "en": "Lezennes, near Lille"},
     "adresse": "4 A rue du Moulin de Lezennes",
     "lat": 50.61634, "lon": 3.121824,
     "url": {"fr": "https://www.kiabi.com/", "en": "https://www.kiabi.com/"}},

    {"id": "brioni", "n": "Brioni", "cat": "luxe", "d": "🇮🇹",
     "proprio": KERING,
     "iso": "ITA", "v": {"fr": "Rome", "en": "Rome"},
     "adresse": "Piazza di San Bernardo 101",
     "lat": 41.9039, "lon": 12.4941,
     "url": {"fr": "https://www.brioni.com/fr/fr", "en": "https://www.brioni.com/"}},

    {"id": "canadagoose", "n": "Canada Goose", "cat": "pleinair", "d": "🇨🇦",
     "proprio": [["🇺🇸", {"fr": "Bain Capital (55,5 % des votes)", "en": "Bain Capital (55.5% of votes)"}],
                 ["🇨🇦", {"fr": "Dani Reiss (36,2 % des votes)", "en": "Dani Reiss (36.2% of votes)"}]],
     "iso": "CAN", "v": {"fr": "Toronto", "en": "Toronto"},
     "adresse": "100 Queens Quay East",
     "lat": 43.643711, "lon": -79.37105,
     "url": {"fr": "https://www.canadagoose.com/", "en": "https://www.canadagoose.com/"}},

    {"id": "arcteryx", "n": "Arc'teryx", "cat": "pleinair", "d": "🇨🇦",
     "proprio": [["🇫🇮", "Amer Sports"],
                 ["🇨🇳", {"fr": "ANTA Sports (premier actionnaire)", "en": "ANTA Sports (largest shareholder)"}]],
     "iso": "CAN", "v": {"fr": "North Vancouver", "en": "North Vancouver"},
     "adresse": "2220 Dollarton Highway",
     "lat": 49.306151, "lon": -123.013445,
     "url": {"fr": "https://arcteryx.com/fr/fr", "en": "https://arcteryx.com/"}},

    {"id": "viberg", "n": "Viberg", "cat": "premium", "d": "🇨🇦",
     "proprio": [["🇨🇦", {"fr": "famille Viberg", "en": "Viberg family"}]],
     "iso": "CAN", "v": {"fr": "Victoria", "en": "Victoria"},
     "adresse": "601 Boleskine Road",
     "lat": 48.452129, "lon": -123.377344,
     "url": {"fr": "https://viberg.com/", "en": "https://viberg.com/"}},

    {"id": "columbia", "n": "Columbia", "cat": "pleinair", "d": "🇺🇸",
     "proprio": [["🇺🇸", "Columbia Sportswear"],
                 ["🇺🇸", {"fr": "Timothy Boyle (43,6 %)", "en": "Timothy Boyle (43.6%)"}]],
     "iso": "USA", "v": {"fr": "Portland (Oregon)", "en": "Portland (Oregon)"},
     "adresse": "14375 NW Science Park Drive",
     "lat": 45.52967, "lon": -122.824887,
     "url": {"fr": "https://www.columbiasportswear.fr/", "en": "https://www.columbia.com/"}},

    {"id": "osprey", "n": "Osprey", "cat": "pleinair", "d": "🇺🇸",
     "proprio": [["🇺🇸", "Helen of Troy"]],
     "iso": "USA", "v": {"fr": "Cortez (Colorado)", "en": "Cortez (Colorado)"},
     "adresse": "800 North Park Street",
     "lat": 37.357104, "lon": -108.574393,
     "url": {"fr": "https://www.osprey.com/", "en": "https://www.osprey.com/"}},

    {"id": "patagonia", "n": "Patagonia", "cat": "pleinair", "d": "🇺🇸",
     "proprio": [["🇺🇸", "Holdfast Collective", 98],
                 ["🇺🇸", "Patagonia Purpose Trust", 2]],
     "iso": "USA", "v": {"fr": "Ventura (Californie)", "en": "Ventura (California)"},
     "adresse": "259 West Santa Clara Street",
     "lat": 34.280537, "lon": -119.30491,
     "url": {"fr": "https://www.patagonia.com/home/", "en": "https://www.patagonia.com/home/"}},

    {"id": "fjallraven", "n": "Fjällräven", "cat": "pleinair", "d": "🇸🇪",
     "proprio": [["🇨🇭", "Fenix Outdoor"],
                 ["🇸🇪", {"fr": "Martin Nordin (52,9 % des votes)", "en": "Martin Nordin (52.9% of votes)"}]],
     "iso": "SWE", "v": {"fr": "Örnsköldsvik", "en": "Örnsköldsvik"},
     "adresse": "Brogatan 141",
     "lat": 63.288117, "lon": 18.620681,
     "url": {"fr": "https://www.fjallraven.com/", "en": "https://www.fjallraven.com/"}},

    {"id": "halti", "n": "Halti", "cat": "pleinair", "d": "🇫🇮",
     "proprio": [["🇫🇮", "Ingman Group"]],
     "iso": "FIN", "v": {"fr": "Söderkulla, près de Helsinki", "en": "Söderkulla, near Helsinki"},
     "adresse": "Massbyntie 101",
     "lat": 60.298041, "lon": 25.297477,
     "url": {"fr": "https://halti.com/", "en": "https://halti.com/"}},

    {"id": "aigle", "n": "Aigle", "cat": "pleinair", "d": "🇫🇷",
     "proprio": [["🇨🇭", "Maus Frères"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "57 boulevard de Montmorency",
     "lat": 48.851332, "lon": 2.262397,
     "url": {"fr": "https://www.aigle.com/fr/fr/", "en": "https://www.aigle.com/"}},

    {"id": "acnestudios", "n": "Acne Studios", "cat": "luxe", "d": "🇸🇪",
     "proprio": [["🇸🇪", {"fr": "Mikael Schiller et Jonny Johansson", "en": "Mikael Schiller and Jonny Johansson"}, {"fr": "majorité", "en": "majority"}],
                 ["🇨🇳", "IDG Capital", 30.1],
                 ["🇨🇳🇭🇰", "I.T Group", 10.9]],
     "iso": "SWE", "v": {"fr": "Stockholm", "en": "Stockholm"},
     "adresse": "Floragatan 13",
     "lat": 59.34283, "lon": 18.075587,
     "url": {"fr": "https://www.acnestudios.com/fr/fr/home", "en": "https://www.acnestudios.com/"}},

    {"id": "lacoste", "n": "Lacoste", "cat": "premium", "d": "🇫🇷",
     "proprio": [["🇨🇭", "Maus Frères"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "31-37 boulevard de Montmorency",
     "lat": 48.853729, "lon": 2.263187,
     "url": {"fr": "https://www.lacoste.com/fr/", "en": "https://www.lacoste.com/"}},

    {"id": "superdry", "n": "Superdry", "cat": "premium", "d": "🇬🇧",
     "proprio": [["🇬🇧", {"fr": "Julian Dunkerton (fondateur, 75 % ou plus)", "en": "Julian Dunkerton (founder, 75% or more)"}]],
     "iso": "GBR", "v": {"fr": "Cheltenham", "en": "Cheltenham"},
     "adresse": "Unit 60, The Runnings",
     "lat": 51.919962, "lon": -2.096744,
     "url": {"fr": "https://www.superdry.com/", "en": "https://www.superdry.com/"}},

    # La mode est faite sous licence par Zegna ; les bureaux sont ceux de Tom Ford International.
    {"id": "tomford", "n": "Tom Ford", "cat": "luxe", "d": "🇺🇸",
     "proprio": [["🇺🇸", "The Estée Lauder Companies"]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "595 Madison Avenue",
     "lat": 40.762442, "lon": -73.972068,
     "url": {"fr": "https://www.tomford.com/", "en": "https://www.tomford.com/"}},

    {"id": "armandthiery", "n": "Armand Thiery", "cat": "economique", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "famille Deveaux", "en": "Deveaux family"}]],
     "iso": "FRA", "v": {"fr": "Levallois-Perret, près de Paris", "en": "Levallois-Perret, near Paris"},
     "adresse": "2 bis rue de Villiers",
     "lat": 48.887349, "lon": 2.283657,
     "url": {"fr": "https://www.armandthiery.fr/", "en": "https://www.armandthiery.fr/"}},

    # Position approximative : un point de l'avenue Shuanglong (WGS84, OpenStreetMap), le numéro n'y figure pas.
    {"id": "lilysilk", "n": "Lilysilk", "cat": "premium", "d": "🇨🇳",
     "proprio": [["🇨🇳", {"fr": "Lily Lin (fondatrice) et des investisseurs", "en": "Lily Lin (founder) and investors"}]],
     "iso": "CHN", "v": {"fr": "Nanjing", "en": "Nanjing"},
     "adresse": "2881 Shuanglong Avenue, Jiangning",
     "lat": 31.886289, "lon": 118.825576,
     "url": {"fr": "https://www.lilysilk.com/fr", "en": "https://www.lilysilk.com/us"}},

    {"id": "lush", "n": "Lush", "cat": "beaute", "d": "🇬🇧",
     "proprio": [["🇬🇧", {"fr": "Mark et Mo Constantine (fondateurs)", "en": "Mark and Mo Constantine (founders)"}],
                 ["🇬🇧", {"fr": "salariés (10 %)", "en": "employees (10%)"}]],
     "iso": "GBR", "v": {"fr": "Poole", "en": "Poole"},
     "adresse": "29 High Street",
     "lat": 50.713326, "lon": -1.987215,
     "url": {"fr": "https://www.lush.com/fr/fr", "en": "https://www.lush.com/uk/en"}},

    {"id": "lisaeldridge", "n": "Lisa Eldridge", "cat": "beaute", "d": "🇬🇧",
     "proprio": [["🇬🇧", {"fr": "Lisa Eldridge (majorité)", "en": "Lisa Eldridge (majority)"}]],
     "iso": "GBR", "v": {"fr": "Londres", "en": "London"},
     "adresse": "Marlborough House, 298 Regents Park Road",
     "lat": 51.598925, "lon": -0.195916,
     "url": {"fr": "https://www.lisaeldridge.com/", "en": "https://www.lisaeldridge.com/"}},

    # Jay Schottenstein (PDG) et son épouse : 9,61 % au 05/05/2026.
    {"id": "americaneagle", "n": "American Eagle Outfitters", "cat": "economique", "d": "🇺🇸",
     "proprio": [["🇺🇸", "American Eagle Outfitters, Inc."]],
     "iso": "USA", "v": {"fr": "Pittsburgh", "en": "Pittsburgh"},
     "adresse": "77 Hot Metal Street",
     "lat": 40.426805, "lon": -79.963465,
     "url": {"fr": "https://www.ae.com/", "en": "https://www.ae.com/"}},

    {"id": "jomalone", "n": "Jo Malone London", "cat": "beaute", "d": "🇬🇧",
     "proprio": [["🇺🇸", "The Estée Lauder Companies"]],
     "iso": "GBR", "v": {"fr": "Londres", "en": "London"},
     "adresse": "One Fitzroy, 6 Mortimer Street",
     "lat": 51.518932, "lon": -0.137242,
     "url": {"fr": "https://www.jomalone.co.uk/", "en": "https://www.jomalone.co.uk/"}},

    # Fondée par Hailey Bieber, vendue à e.l.f. Beauty en 2025. Adresse tirée d'annuaires : le site ne donne qu'une boîte postale à Beverly Hills.
    {"id": "rhode", "n": "Rhode", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇺🇸", "e.l.f. Beauty"]],
     "iso": "USA", "v": {"fr": "Beverly Hills, près de Los Angeles", "en": "Beverly Hills, near Los Angeles"},
     "adresse": "9300 Wilshire Boulevard",
     "lat": 34.066967, "lon": -118.394137,
     "url": {"fr": "https://www.rhodeskin.com/", "en": "https://www.rhodeskin.com/"}},

    # Pas cotée en bourse : environ 51 % pour Selena Gomez, d'après une estimation de Forbes.
    {"id": "rarebeauty", "n": "Rare Beauty", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇺🇸", {"fr": "Selena Gomez (majorité)", "en": "Selena Gomez (majority)"}],
                 ["", {"fr": "investisseurs", "en": "investors"}]],
     "iso": "USA", "v": {"fr": "El Segundo, près de Los Angeles", "en": "El Segundo, near Los Angeles"},
     "adresse": "222 North Pacific Coast Highway",
     "lat": 33.919115, "lon": -118.395276,
     "url": {"fr": "https://www.rarebeauty.com/", "en": "https://www.rarebeauty.com/"}},

    {"id": "salomon", "n": "Salomon", "cat": "pleinair", "d": "🇫🇷",
     "proprio": [["🇫🇮", "Amer Sports"],
                 ["🇨🇳", {"fr": "ANTA Sports (premier actionnaire)", "en": "ANTA Sports (largest shareholder)"}]],
     "iso": "FRA", "v": {"fr": "Épagny Metz-Tessy, près d'Annecy", "en": "Épagny Metz-Tessy, near Annecy"},
     "adresse": "14 chemin des Croiselets",
     "lat": 45.936601, "lon": 6.120828,
     "url": {"fr": "https://www.salomon.com/", "en": "https://www.salomon.com/"}},

    {"id": "crocs", "n": "Crocs", "cat": "economique", "d": "🇺🇸",
     "proprio": [["🇺🇸", "Crocs, Inc."]],
     "iso": "USA", "v": {"fr": "Broomfield, près de Denver", "en": "Broomfield, near Denver"},
     "adresse": "500 Eldorado Boulevard",
     "lat": 39.92292, "lon": -105.129229,
     "url": {"fr": "https://www.crocs.com/", "en": "https://www.crocs.com/"}},

    # Adresse des mentions légales du site ; le registre officiel garde le 34 boulevard Saint-Germain (première boutique).
    {"id": "diptyque", "n": "Diptyque", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇬🇧", "Manzanita Capital"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "36 avenue de l'Opéra",
     "lat": 48.869067, "lon": 2.333211,
     "url": {"fr": "https://diptyqueparis.com/fr-fr", "en": "https://diptyqueparis.com/"}},

    {"id": "jeffreestar", "n": "Jeffree Star Cosmetics", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇺🇸", "Jeffree Star"], ["🇺🇸", "Jeff Cohen"]],
     "iso": "USA", "v": {"fr": "Los Angeles", "en": "Los Angeles"},
     "adresse": "9440 Lurline Avenue, Chatsworth",
     "lat": 34.241673, "lon": -118.58407,
     "url": {"fr": "https://jeffreestarcosmetics.com/", "en": "https://jeffreestarcosmetics.com/"}},

    # Rachetée à Amorepacific en 2025 ; a repris le nom Annick Goutal en 2026.
    {"id": "annickgoutal", "n": "Annick Goutal", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", "Interparfums"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "10 rue de Solférino",
     "lat": 48.859753, "lon": 2.323033,
     "url": {"fr": "https://www.annickgoutal.com/", "en": "https://www.annickgoutal.com/"}},

    # Vendue par LVMH en septembre 2024. Adresse : mentions légales du site.
    {"id": "offwhite", "n": "Off-White", "cat": "luxe", "d": "🇮🇹",
     "proprio": [["🇺🇸", "Bluestar Alliance"]],
     "iso": "ITA", "v": {"fr": "Milan", "en": "Milan"},
     "adresse": "Piazza Arcole 4",
     "lat": 45.450092, "lon": 9.172538,
     "url": {"fr": "https://www.off---white.com/", "en": "https://www.off---white.com/"}},

    # Pauline Laigneau et Charif Debs : 80 % depuis décembre 2024.
    {"id": "gemmyo", "n": "Gemmyo", "cat": "joaillerie", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "fondateurs", "en": "founders"}, 80]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "26 rue Berthollet",
     "lat": 48.838544, "lon": 2.345591,
     "url": {"fr": "https://www.gemmyo.com/", "en": "https://www.gemmyo.com/"}},

    {"id": "mauboussin", "n": "Mauboussin", "cat": "joaillerie", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "Galeries Lafayette (majorité)", "en": "Galeries Lafayette (majority)"}]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "31 rue Cambacérès",
     "lat": 48.874017, "lon": 2.317572,
     "url": {"fr": "https://www.mauboussin.fr/", "en": "https://www.mauboussin.fr/"}},

    # Le groupe indique son siège à Barcelone ; le domicile légal est à Madrid (Calle Velázquez 150).
    {"id": "festina", "n": "Festina", "cat": "montres", "d": "🇪🇸",
     "proprio": [["🇪🇸", "Miguel Rodríguez"]],
     "iso": "ESP", "v": {"fr": "Barcelone", "en": "Barcelona"},
     "adresse": "Via Laietana 20",
     "lat": 41.383977, "lon": 2.178966,
     "url": {"fr": "https://www.festina.com/", "en": "https://www.festina.com/"}},

    # Propriétaires vendeurs depuis mars 2025 : à surveiller.
    {"id": "besson", "n": "Besson Chaussures", "cat": "economique", "d": "🇫🇷",
     "proprio": [["🇫🇷", "Weinberg Capital Partners"],
                 ["🇫🇷", {"fr": "groupe Philippe Ginestet", "en": "Philippe Ginestet group"}]],
     "iso": "FRA", "v": {"fr": "Aubière, près de Clermont-Ferrand", "en": "Aubière, near Clermont-Ferrand"},
     "adresse": "1 avenue des Frères Montgolfier",
     "lat": 45.753151, "lon": 3.14158,
     "url": {"fr": "https://www.besson-shoes.com/fr/", "en": "https://www.besson-shoes.com/fr/"}},

    # Société Ici Japon. L'adresse sert aussi de domiciliation au gérant : on ne place que l'arrondissement.
    {"id": "tousimparfaits", "n": "Tous Imparfaits", "cat": "premium", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "Benoît Theveny (Tev, Ici Japon)", "en": "Benoît Theveny (Tev, Ici Japon)"}]],
     "iso": "JPN", "v": {"fr": "Tokyo", "en": "Tokyo"},
     "adresse": "Katsushika",
     "lat": 35.743391, "lon": 139.847347,
     "url": {"fr": "https://tousimparfaits.com/", "en": "https://tousimparfaits.com/"}},

    # Cotée en bourse ; ANTA a racheté la part de la famille Pinault (Artémis) le 07/10/2026.
    {"id": "puma", "n": "Puma", "cat": "sport", "d": "🇩🇪",
     "proprio": [["🇨🇳", "ANTA Sports", 29.1]],
     "iso": "DEU", "v": {"fr": "Herzogenaurach, près de Nuremberg", "en": "Herzogenaurach, near Nuremberg"},
     "adresse": "Puma Way 1",
     "lat": 49.574506, "lon": 10.901126,
     "url": {"fr": "https://eu.puma.com/fr/fr/home", "en": "https://us.puma.com/us/en"}},

    {"id": "adidas", "n": "Adidas", "cat": "sport", "d": "🇩🇪",
     "proprio": [["🇩🇪", "Adidas AG"]],
     "iso": "DEU", "v": {"fr": "Herzogenaurach, près de Nuremberg", "en": "Herzogenaurach, near Nuremberg"},
     "adresse": "Adi-Dassler-Straße 1",
     "lat": 49.579679, "lon": 10.916726,
     "url": {"fr": "https://www.adidas.fr/", "en": "https://www.adidas.com/"}},

    {"id": "jmweston", "n": "J.M. Weston", "cat": "luxe", "d": "🇫🇷",
     "proprio": [["🇫🇷", "EPI"], ["🇫🇷", {"fr": "famille Descours", "en": "Descours family"}]],
     "iso": "FRA", "v": {"fr": "Limoges", "en": "Limoges"},
     "adresse": "65 rue Nicolas Appert",
     "lat": 45.877533, "lon": 1.277005,
     "url": {"fr": "https://www.jmweston.com/", "en": "https://www.jmweston.com/"}},

    # Cotée à New York ; part de L Catterton au 30/09/2026.
    {"id": "birkenstock", "n": "Birkenstock", "cat": "premium", "d": "🇩🇪",
     "proprio": [["🇺🇸", "L Catterton", 43.2]],
     "iso": "DEU", "v": {"fr": "Linz am Rhein, près de Bonn", "en": "Linz am Rhein, near Bonn"},
     "adresse": "Burg Ockenfels",
     "lat": 50.574267, "lon": 7.272524,
     "url": {"fr": "https://www.birkenstock.com/", "en": "https://www.birkenstock.com/"}},

    {"id": "lasportiva", "n": "La Sportiva", "cat": "pleinair", "d": "🇮🇹",
     "proprio": [["🇮🇹", {"fr": "famille Delladio", "en": "Delladio family"}]],
     "iso": "ITA", "v": {"fr": "Ziano di Fiemme (Dolomites)", "en": "Ziano di Fiemme (Dolomites)"},
     "adresse": "Via Ischia 2",
     "lat": 46.283278, "lon": 11.554496,
     "url": {"fr": "https://www.lasportiva.com/", "en": "https://www.lasportiva.com/"}},

    # Reprise en mai 2024.
    {"id": "lesoulor", "n": "Le Soulor", "cat": "pleinair", "d": "🇫🇷",
     "proprio": [["", "Jean-Baptiste O'Neill"]],
     "iso": "FRA", "v": {"fr": "Nay, près de Pau", "en": "Nay, near Pau"},
     "adresse": "1 place du Maréchal de Lattre de Tassigny",
     "lat": 43.181424, "lon": -0.260905,
     "url": {"fr": "https://www.lesoulor1925.com/", "en": "https://www.lesoulor1925.com/"}},

    # Née à Annecy en 2009, dirigée depuis la Californie.
    {"id": "hoka", "n": "Hoka", "cat": "sport", "d": "🇫🇷",
     "proprio": [["🇺🇸", "Deckers Brands"]],
     "iso": "USA", "v": {"fr": "Goleta, près de Santa Barbara", "en": "Goleta, near Santa Barbara"},
     "adresse": "250 Coromar Drive",
     "lat": 34.428702, "lon": -119.862892,
     "url": {"fr": "https://www.hoka.com/fr/fr/", "en": "https://www.hoka.com/en/us/"}},

    {"id": "ouai", "n": "Ouai", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇺🇸", "Procter & Gamble"]],
     "iso": "USA", "v": {"fr": "Los Angeles", "en": "Los Angeles"},
     "adresse": "5750 Wilshire Boulevard",
     "lat": 34.0616, "lon": -118.354948,
     "url": {"fr": "https://theouai.com/", "en": "https://theouai.com/"}},

    {"id": "schwarzkopf", "n": "Schwarzkopf", "cat": "beaute", "d": "🇩🇪",
     "proprio": [["🇩🇪", "Henkel"]],
     "iso": "DEU", "v": {"fr": "Düsseldorf", "en": "Düsseldorf"},
     "adresse": "Henkelstraße 67",
     "lat": 51.175682, "lon": 6.839556,
     "url": {"fr": "https://www.schwarzkopf.fr/", "en": "https://www.schwarzkopf.com/"}},

    # Même bâtiment qu'Abercrombie & Fitch : mêmes coordonnées exprès.
    {"id": "hollister", "n": "Hollister", "cat": "economique", "d": "🇺🇸",
     "proprio": [["🇺🇸", "Abercrombie & Fitch Co."]],
     "iso": "USA", "v": {"fr": "New Albany (Ohio)", "en": "New Albany (Ohio)"},
     "adresse": "6301 Fitch Path",
     "lat": 40.092652, "lon": -82.775594,
     "url": {"fr": "https://www.hollisterco.com/shop/eu", "en": "https://www.hollisterco.com/"}},

    # Cotée en bourse ; part du fondateur au 17/12/2026, sans celle de sa femme.
    {"id": "urbanoutfitters", "n": "Urban Outfitters", "cat": "economique", "d": "🇺🇸",
     "proprio": [["🇺🇸", "Richard Hayne", 11.8]],
     "iso": "USA", "v": {"fr": "Philadelphie", "en": "Philadelphia"},
     "adresse": "5000 South Broad Street",
     "lat": 39.889979, "lon": -75.17594,
     "url": {"fr": "https://www.urbanoutfitters.com/fr-fr", "en": "https://www.urbanoutfitters.com/"}},

    {"id": "danner", "n": "Danner", "cat": "pleinair", "d": "🇺🇸",
     "proprio": [["🇺🇸", "LaCrosse Footwear"], ["🇯🇵", "ABC-Mart"]],
     "iso": "USA", "v": {"fr": "Portland (Oregon)", "en": "Portland (Oregon)"},
     "adresse": "17634 NE Airport Way",
     "lat": 45.55311, "lon": -122.483463,
     "url": {"fr": "https://global.danner.com/", "en": "https://www.danner.com/"}},

    # Maison à Rome ; siège juridique à Milan (Via Turati 16/18).
    {"id": "valentino", "n": "Valentino", "cat": "luxe", "d": "🇮🇹",
     "proprio": [["🇶🇦", "Mayhoola", 70], ["🇫🇷", "Kering", 30]],
     "iso": "ITA", "v": {"fr": "Rome", "en": "Rome"},
     "adresse": "Piazza Mignanelli 22",
     "lat": 41.90521, "lon": 12.483562,
     "url": {"fr": "https://www.valentino.com/fr-fr", "en": "https://www.valentino.com/en-us"}},

    # Adresse du registre brésilien des entreprises (maison mère).
    {"id": "misci", "n": "Misci", "cat": "premium", "d": "🇧🇷",
     "proprio": [["🇧🇷", "Airon Martin"], ["🇧🇷", "Wil Fernandes"]],
     "iso": "BRA", "v": {"fr": "São Paulo", "en": "São Paulo"},
     "adresse": "Rua Belmiro Braga, 46",
     "lat": -23.560376, "lon": -46.686972,
     "url": {"fr": "https://www.misci.com/", "en": "https://www.misci.com/"}},

    # La famille Etro est sortie du capital le 19/12/2025.
    {"id": "etro", "n": "Etro", "cat": "luxe", "d": "🇮🇹",
     "proprio": [["🇺🇸", {"fr": "L Catterton (majoritaire)", "en": "L Catterton (majority)"}]],
     "iso": "ITA", "v": {"fr": "Milan", "en": "Milan"},
     "adresse": "Via Spartaco 3",
     "lat": 45.459527, "lon": 9.208037,
     "url": {"fr": "https://www.etro.com/fr-fr", "en": "https://www.etro.com/fr-en"}},

    # Placée au niveau de l'arrondissement exprès : l'adresse déclarée est peut-être un domicile. Pas de site, seulement Instagram.
    {"id": "lucastremsal", "n": "Lucas Tremsal", "cat": "premium", "d": "🇫🇷",
     "proprio": [["", "Lucas Tremsal"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "15e arrondissement",
     "lat": 48.8412, "lon": 2.3003,
     "url": {"fr": "https://www.instagram.com/lucastremsal/", "en": "https://www.instagram.com/lucastremsal/"}},

    {"id": "margiela", "n": "Maison Margiela", "cat": "luxe", "d": "🇫🇷",
     "proprio": [["🇮🇹", "OTB"], ["🇮🇹", "Renzo Rosso"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "12 place des États-Unis",
     "lat": 48.868385, "lon": 2.293829,
     "url": {"fr": "https://www.maisonmargiela.com/fr-fr/", "en": "https://www.maisonmargiela.com/en-us/"}},

    {"id": "marni", "n": "Marni", "cat": "luxe", "d": "🇮🇹",
     "proprio": [["🇮🇹", "OTB"], ["🇮🇹", "Renzo Rosso"]],
     "iso": "ITA", "v": {"fr": "Milan", "en": "Milan"},
     "adresse": "Via Gian Carlo Sismondi 70/B",
     "lat": 45.465553, "lon": 9.234113,
     "url": {"fr": "https://www.marni.com/fr-fr/", "en": "https://www.marni.com/en-us/"}},

    # OTB est passé de 70 à 100 % en juin 2026.
    {"id": "viktorrolf", "n": "Viktor & Rolf", "cat": "luxe", "d": "🇳🇱",
     "proprio": [["🇮🇹", "OTB"], ["🇮🇹", "Renzo Rosso"]],
     "iso": "NLD", "v": {"fr": "Amsterdam", "en": "Amsterdam"},
     "adresse": "Danzigerkade 55",
     "lat": 52.400689, "lon": 4.876196,
     "url": {"fr": "https://www.viktor-rolf.com/", "en": "https://www.viktor-rolf.com/"}},

    {"id": "maxmara", "n": "Max Mara", "cat": "luxe", "d": "🇮🇹",
     "proprio": [["🇮🇹", {"fr": "famille Maramotti", "en": "Maramotti family"}]],
     "iso": "ITA", "v": {"fr": "Reggio d'Émilie, près de Parme", "en": "Reggio Emilia, near Parma"},
     "adresse": "Via Giulia Maramotti Fontanesi 4",
     "lat": 44.731034, "lon": 10.637391,
     "url": {"fr": "https://www.maxmara.com/", "en": "https://www.maxmara.com/"}},

    # Cotée à Londres ; bail du siège à échéance fin 2026, déménagement possible.
    {"id": "drmartens", "n": "Dr. Martens", "cat": "premium", "d": "🇬🇧",
     "proprio": [["🇬🇧", "Permira", 38.2]],
     "iso": "GBR", "v": {"fr": "Londres", "en": "London"},
     "adresse": "28 Jamestown Road",
     "lat": 51.540185, "lon": -0.147422,
     "url": {"fr": "https://www.drmartens.com/fr/fr/", "en": "https://www.drmartens.com/uk/en_gb/"}},

    {"id": "solovair", "n": "Solovair", "cat": "premium", "d": "🇬🇧",
     "proprio": [["🇬🇧", "NPS Shoes"], ["🇬🇧", {"fr": "famille Tilley", "en": "Tilley family"}]],
     "iso": "GBR", "v": {"fr": "Wollaston, près de Northampton", "en": "Wollaston, near Northampton"},
     "adresse": "17 South Street",
     "lat": 52.256063, "lon": -0.669767,
     "url": {"fr": "https://nps-solovair.com/", "en": "https://nps-solovair.com/"}},

    {"id": "jcrew", "n": "J.Crew", "cat": "premium", "d": "🇺🇸",
     "proprio": [["🇺🇸", {"fr": "Anchorage Capital Group (majoritaire)", "en": "Anchorage Capital Group (majority)"}]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "225 Liberty Street",
     "lat": 40.712272, "lon": -74.015436,
     "url": {"fr": "https://www.jcrew.com/", "en": "https://www.jcrew.com/"}},

    # 51,2 % de SMCP mis en vente fin 2025 : acheteur non trouvé en décembre 2026.
    {"id": "sandro", "n": "Sandro", "cat": "premium", "d": "🇫🇷",
     "proprio": [["🇫🇷", "SMCP"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "150 boulevard Haussmann",
     "lat": 48.875312, "lon": 2.311888,
     "url": {"fr": "https://fr.sandro-paris.com/", "en": "https://us.sandro-paris.com/"}},

    {"id": "sanjo", "n": "Sanjo", "cat": "sport", "d": "🇵🇹",
     "proprio": [["🇵🇹", "M2Bewear"], ["🇵🇹", {"fr": "Carlos Palhares (majoritaire)", "en": "Carlos Palhares (majority)"}]],
     "iso": "PRT", "v": {"fr": "Braga", "en": "Braga"},
     "adresse": "Rua 5 de Outubro 484",
     "lat": 41.559186, "lon": -8.450072,
     "url": {"fr": "https://sanjo.pt/", "en": "https://sanjo.pt/en"}},

    {"id": "rouje", "n": "Rouje", "cat": "premium", "d": "🇫🇷",
     "proprio": [["🇫🇷", "Jeanne Damas"], ["", {"fr": "autres actionnaires", "en": "other shareholders"}]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "11 bis rue Bachaumont",
     "lat": 48.865975, "lon": 2.345572,
     "url": {"fr": "https://www.rouje.com/", "en": "https://www.rouje.com/en"}},

    {"id": "sezane", "n": "Sézane", "cat": "premium", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "Morgane Sézalory (première actionnaire)", "en": "Morgane Sézalory (largest shareholder)"}], ["🇺🇸", "General Atlantic"], ["🇫🇷", {"fr": "Téthys Invest (famille Bettencourt Meyers)", "en": "Téthys Invest (Bettencourt Meyers family)"}]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "115 rue du Bac",
     "lat": 48.852164, "lon": 2.323717,
     "url": {"fr": "https://www.sezane.com/fr-fr", "en": "https://www.sezane.com/en-en"}},

    {"id": "newbalance", "n": "New Balance", "cat": "sport", "d": "🇺🇸",
     "proprio": [["🇺🇸", {"fr": "Jim Davis et sa famille", "en": "Jim Davis and family"}]],
     "iso": "USA", "v": {"fr": "Boston", "en": "Boston"},
     "adresse": "100 Guest Street",
     "lat": 42.357222, "lon": -71.142383,
     "url": {"fr": "https://www.newbalance.fr/", "en": "https://www.newbalance.com/"}},

    {"id": "darphin", "n": "Darphin", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇺🇸", "The Estée Lauder Companies"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "48 rue Cambon",
     "lat": 48.868962, "lon": 2.328356,
     "url": {"fr": "https://www.darphin.fr/", "en": "https://www.darphin.com/"}},

    # Siège déménagé d'Elstree à Londres le 18/12/2026.
    {"id": "medik8", "n": "Medik8", "cat": "beaute", "d": "🇬🇧",
     "proprio": [["🇫🇷", {"fr": "L'Oréal Groupe (majoritaire)", "en": "L'Oréal Groupe (majority)"}], ["🇬🇧", "Inflexion"]],
     "iso": "GBR", "v": {"fr": "Londres", "en": "London"},
     "adresse": "Hay's Galleria, 1 Hays Lane",
     "lat": 51.505667, "lon": -0.083359,
     "url": {"fr": "https://fr.medik8.com/", "en": "https://www.medik8.com/"}},

    {"id": "skinrocks", "n": "Skin Rocks", "cat": "beaute", "d": "🇬🇧",
     "proprio": [["🇬🇧", {"fr": "Caroline Hirons (majoritaire)", "en": "Caroline Hirons (majority)"}], ["🇬🇧", "Redrice Ventures"], ["🇬🇧", "JamJar Investments"]],
     "iso": "GBR", "v": {"fr": "Londres", "en": "London"},
     "adresse": "5 St Mary Abbots Place",
     "lat": 51.497156, "lon": -0.203074,
     "url": {"fr": "https://skinrocks.com/", "en": "https://skinrocks.com/"}},

    # Vente à PAI Partners (France) annoncée le 04/11/2026, à conclure début 2027 : propriétaire à changer alors.
    {"id": "elemis", "n": "Elemis", "cat": "beaute", "d": "🇬🇧",
     "proprio": [["🇱🇺", {"fr": "Groupe L'Occitane", "en": "L'Occitane Group"}]],
     "iso": "GBR", "v": {"fr": "Londres", "en": "London"},
     "adresse": "1 Baker Street",
     "lat": 51.516437, "lon": -0.155141,
     "url": {"fr": "https://elemis.com/fr", "en": "https://elemis.com/uk"}},

    {"id": "kiko", "n": "Kiko Milano", "cat": "beaute", "d": "🇮🇹",
     "proprio": [["🇺🇸", {"fr": "L Catterton (majoritaire)", "en": "L Catterton (majority)"}], ["🇮🇹", {"fr": "famille Percassi", "en": "Percassi family"}]],
     "iso": "ITA", "v": {"fr": "Bergame, près de Milan", "en": "Bergamo, near Milan"},
     "adresse": "Via Giorgio e Guido Paglia 1/D",
     "lat": 45.692675, "lon": 9.667437,
     "url": {"fr": "https://www.kikocosmetics.com/fr-fr/", "en": "https://www.kikocosmetics.com/en-gb/"}},

    {"id": "penhaligons", "n": "Penhaligon's", "cat": "beaute", "d": "🇬🇧",
     "proprio": [["🇪🇸", "Puig"]],
     "iso": "GBR", "v": {"fr": "Londres", "en": "London"},
     "adresse": "6 Dryden Street",
     "lat": 51.514723, "lon": -0.122756,
     "url": {"fr": "https://www.penhaligons.com/fr/fr", "en": "https://www.penhaligons.com/uk/en"}},

    # 75,13 % achetés par ANTA en octobre 2023. Le certificat de maiaactive.com n'est pas valide (24/12/2026) : boutique officielle Tmall à la place.
    {"id": "maiaactive", "n": "Maia Active", "cat": "sport", "d": "🇨🇳",
     "proprio": [["🇨🇳", {"fr": "ANTA Sports (majoritaire)", "en": "ANTA Sports (majority)"}]],
     "iso": "CHN", "v": {"fr": "Shanghai", "en": "Shanghai"},
     "adresse": "228 Wending Road, Xuhui",
     "lat": 31.187355, "lon": 121.427831,
     "url": {"fr": "https://maiaactive.tmall.com/", "en": "https://maiaactive.tmall.com/"}},

    # Bureaux à Chaoyang ; l'adresse déclarée (Miyun) n'est qu'une domiciliation.
    {"id": "songmont", "n": "Songmont", "cat": "premium", "d": "🇨🇳",
     "proprio": [["🇨🇳", "Fu Song", 90], ["🇨🇳", "Wang Jie", 10]],
     "iso": "CHN", "v": {"fr": "Pékin", "en": "Beijing"},
     "adresse": "11 Haohua Creative Park, Chaoyang",
     "lat": 40.024874, "lon": 116.500955,
     "url": {"fr": "https://songmontofficial.com/", "en": "https://songmontofficial.com/"}},

    # Cotée à Hong Kong ; part au 30/06/2026 (rapport semestriel).
    {"id": "laopugold", "n": "Laopu Gold", "cat": "joaillerie", "d": "🇨🇳",
     "proprio": [["🇨🇳", {"fr": "Xu Gaoming et Xu Dongbo", "en": "Xu Gaoming and Xu Dongbo"}, 58.1]],
     "iso": "CHN", "v": {"fr": "Pékin", "en": "Beijing"},
     "adresse": "Oriental Plaza, 1 East Chang'an Avenue, Dongcheng",
     "lat": 39.908355, "lon": 116.405912,
     "url": {"fr": "https://www.lphj.com/", "en": "https://www.lphj.com/"}},

    {"id": "icicle", "n": "Icicle", "cat": "luxe", "d": "🇨🇳",
     "proprio": [["🇨🇳", {"fr": "ICCF Group (Ye Shouzeng et Tao Xiaoma, fondateurs)", "en": "ICCF Group (Ye Shouzeng and Tao Xiaoma, founders)"}]],
     "iso": "CHN", "v": {"fr": "Shanghai", "en": "Shanghai"},
     "adresse": "1016 Tianlin Road, Minhang",
     "lat": 31.167181, "lon": 121.383779,
     "url": {"fr": "https://eu.icicle.com/", "en": "https://eu.icicle.com/en"}},

    # Cotée à Hong Kong ; part au 30/06/2026 (rapport semestriel).
    {"id": "maogeping", "n": "Mao Geping", "cat": "beaute", "d": "🇨🇳",
     "proprio": [["🇨🇳", {"fr": "Mao Geping et son épouse Wang Liqun", "en": "Mao Geping and his wife Wang Liqun"}, 46.5]],
     "iso": "CHN", "v": {"fr": "Hangzhou", "en": "Hangzhou"},
     "adresse": "100 Minxin Road, Shangcheng",
     "lat": 30.254365, "lon": 120.214423,
     "url": {"fr": "https://www.maogepingbeauty.com/", "en": "https://www.maogepingbeauty.com/"}},

    # Cotée à Hong Kong ; part au 31/03/2026 (rapport annuel). Usine et siège historique à Changshu.
    {"id": "bosideng", "n": "Bosideng", "cat": "pleinair", "d": "🇨🇳",
     "proprio": [["🇨🇳", {"fr": "famille Gao", "en": "Gao family"}, 60.1]],
     "iso": "CHN", "v": {"fr": "Shanghai", "en": "Shanghai"},
     "adresse": "18 Zhengfu Road, Yangpu",
     "lat": 31.311471, "lon": 121.513437,
     "url": {"fr": "https://www.bosideng.com/en", "en": "https://www.bosideng.com/en"}},

    # Deux entreprises depuis fin 2023 : Antonelle en France, Magi (Rob Cromb) en Australie.
    {"id": "kookai", "n": "Kookaï", "depuis": 1983, "cat": "economique", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "Antonelle – Un jour ailleurs (France)", "en": "Antonelle – Un jour ailleurs (France)"}], ["🇦🇺", {"fr": "Magi (Australie)", "en": "Magi (Australia)"}]],
     "iso": "FRA", "v": {"fr": "Pantin, près de Paris", "en": "Pantin, near Paris"},
     "adresse": "100 avenue du Général Leclerc",
     "lat": 48.897404, "lon": 2.404969,
     "url": {"fr": "https://kookai.fr/", "en": "https://www.kookai.com.au/"}},

    # Reprise en août 2025 ; vendue chez La Halle depuis le 09/09/2026, plus de boutiques à elle.
    {"id": "nafnaf", "n": "Naf Naf", "depuis": 1973, "cat": "economique", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "Groupe Beaumanoir", "en": "Beaumanoir Group"}]],
     "iso": "FRA", "v": {"fr": "Saint-Malo", "en": "Saint-Malo"},
     "adresse": "10 impasse du Grand Jardin",
     "lat": 48.627735, "lon": -1.98763,
     "url": {"fr": "https://www.lahalle.com/marque-nafnaf-s", "en": "https://www.lahalle.com/marque-nafnaf-s"}},

    # Bureaux de la marque à Paris ; la société qui l'exploite est à Saint-Malo, chez Beaumanoir.
    {"id": "morgan", "n": "Morgan", "depuis": 1987, "cat": "economique", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "Groupe Beaumanoir", "en": "Beaumanoir Group"}]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "104 avenue du Président Kennedy",
     "lat": 48.853076, "lon": 2.280968,
     "url": {"fr": "https://www.morgandetoi.fr/", "en": "https://www.morgandetoi.fr/"}},

    {"id": "promod", "n": "Promod", "cat": "economique", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "famille Pollet", "en": "Pollet family"}]],
     "iso": "FRA", "v": {"fr": "Marcq-en-Barœul, près de Lille", "en": "Marcq-en-Barœul, near Lille"},
     "adresse": "chemin du Verseau",
     "lat": 50.690556, "lon": 3.122244,
     "url": {"fr": "https://www.promod.fr/fr-fr/", "en": "https://www.promod.com/en/"}},

    {"id": "zadigvoltaire", "n": "Zadig & Voltaire", "cat": "premium", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "Thierry Gillier (majoritaire)", "en": "Thierry Gillier (majority)"}], ["🇱🇺", "Peninsula Capital"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "60 bis avenue d'Iéna",
     "lat": 48.868466, "lon": 2.295979,
     "url": {"fr": "https://zadig-et-voltaire.com/eu/fr/", "en": "https://zadig-et-voltaire.com/eu/en/"}},

    # Adresse de Coty donnée dans les conditions du site officiel.
    {"id": "kylie", "n": "Kylie Cosmetics", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇺🇸", "Coty", 51], ["🇺🇸", {"fr": "Kylie Jenner et sa famille", "en": "Kylie Jenner and her family"}, 49]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "350 5th Avenue (Empire State Building)",
     "lat": 40.748442, "lon": -73.985659,
     "url": {"fr": "https://kyliecosmetics.com/", "en": "https://kyliecosmetics.com/"}},

    {"id": "zeeman", "n": "Zeeman", "cat": "economique", "d": "🇳🇱",
     "proprio": [["🇳🇱", {"fr": "famille Zeeman", "en": "Zeeman family"}]],
     "iso": "NLD", "v": {"fr": "Alphen-sur-le-Rhin, près de Leyde", "en": "Alphen aan den Rijn, near Leiden"},
     "adresse": "De Schans 15",
     "lat": 52.117262, "lon": 4.668534,
     "url": {"fr": "https://www.zeeman.com/fr-fr", "en": "https://www.zeeman.com/"}},

    {"id": "loccitane", "n": "L'Occitane en Provence", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇱🇺", {"fr": "Groupe L'Occitane", "en": "L'Occitane Group"}], ["🇦🇹", {"fr": "Reinold Geiger (majoritaire)", "en": "Reinold Geiger (majority)"}]],
     "iso": "FRA", "v": {"fr": "Manosque", "en": "Manosque"},
     "adresse": "Zone industrielle Saint-Maurice",
     "lat": 43.800198, "lon": 5.815395,
     "url": {"fr": "https://fr.loccitane.com/", "en": "https://www.loccitane.com/"}},

    # Berceau et usine de la marque ; la société qui édite le site est à Manosque, chez L'Occitane.
    {"id": "melvita", "n": "Melvita", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇱🇺", {"fr": "Groupe L'Occitane", "en": "L'Occitane Group"}]],
     "iso": "FRA", "v": {"fr": "Lagorce, en Ardèche", "en": "Lagorce, Ardèche"},
     "adresse": "La Fontaine du Cade",
     "lat": 44.486323, "lon": 4.41432,
     "url": {"fr": "https://fr.melvita.com/", "en": "https://www.melvita.com/"}},

    # Adresse trouvée dans des annuaires seulement : la marque ne la publie pas. Née en Italie ; marque déposée par une société suisse.
    {"id": "brandymelville", "n": "Brandy Melville", "cat": "economique", "d": "🇺🇸",
     "proprio": [["🇮🇹", {"fr": "famille Marsan", "en": "Marsan family"}]],
     "iso": "USA", "v": {"fr": "Santa Monica, près de Los Angeles", "en": "Santa Monica, near Los Angeles"},
     "adresse": "1413 3rd Street Promenade",
     "lat": 34.015491, "lon": -118.495752,
     "url": {"fr": "https://us.brandymelville.com/", "en": "https://us.brandymelville.com/"}},

    {"id": "balmain", "n": "Balmain", "cat": "luxe", "d": "🇫🇷",
     "proprio": [["🇶🇦", "Mayhoola"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "44 rue François Ier",
     "lat": 48.868559, "lon": 2.304071,
     "url": {"fr": "https://balmain.com/fr-fr", "en": "https://balmain.com/"}},

    # Chez Artémis directement, pas chez Kering.
    {"id": "courreges", "n": "Courrèges", "cat": "luxe", "d": "🇫🇷",
     "proprio": [["🇫🇷", "Artémis"], ["🇫🇷", "Financière Pinault"], ["🇫🇷", {"fr": "famille Pinault", "en": "Pinault family"}]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "40 rue François Ier",
     "lat": 48.868335, "lon": 2.304429,
     "url": {"fr": "https://www.courreges.com/fr", "en": "https://www.courreges.com/us"}},

    # Foulards en soie. Adresse de contact professionnelle vue sur Moddity (2023) ; la boutique www.innangelo.com ne répondait plus le 24/12/2026.
    {"id": "innangelo", "n": "Innangelo", "cat": "luxe", "d": "🇫🇷",
     "proprio": [["", {"fr": "Inna Zobova et Bruno Aveillan (fondateurs)", "en": "Inna Zobova and Bruno Aveillan (founders)"}]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "76 avenue des Champs-Élysées",
     "lat": 48.87118, "lon": 2.304351,
     "url": {"fr": "https://innangelo.com/", "en": "https://innangelo.com/"}},

    # S'appelle Rabanne depuis 2023.
    {"id": "rabanne", "n": "Rabanne (Paco Rabanne)", "cat": "luxe", "d": "🇫🇷",
     "proprio": [["🇪🇸", "Puig"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "65-67 avenue des Champs-Élysées",
     "lat": 48.870505, "lon": 2.304197,
     "url": {"fr": "https://fashion.rabanne.com/", "en": "https://fashion.rabanne.com/"}},

    {"id": "erborian", "n": "Erborian", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇱🇺", {"fr": "Groupe L'Occitane", "en": "L'Occitane Group"}]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "2 cour de l'Île Louviers (Morland)",
     "lat": 48.84968, "lon": 2.362986,
     "url": {"fr": "https://fr.erborian.com/", "en": "https://www.erborian.com/"}},

    {"id": "larocheposay", "n": "La Roche-Posay", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", "L'Oréal Groupe"]],
     "iso": "FRA", "v": {"fr": "La Roche-Posay, près de Châtellerault", "en": "La Roche-Posay, near Châtellerault"},
     "adresse": "avenue René Levayer",
     "lat": 46.779516, "lon": 0.825676,
     "url": {"fr": "https://www.laroche-posay.fr/", "en": "https://www.laroche-posay.us/"}},

    # Même immeuble que SkinCeuticals.
    {"id": "cerave", "n": "CeraVe", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇫🇷", "L'Oréal Groupe"]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "10 Hudson Yards",
     "lat": 40.752686, "lon": -74.001546,
     "url": {"fr": "https://www.cerave.fr/", "en": "https://www.cerave.com/"}},

    # Cotée à New York ; propriétaire de Rhode.
    {"id": "elf", "n": "e.l.f. Beauty", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇺🇸", "e.l.f. Beauty, Inc."]],
     "iso": "USA", "v": {"fr": "Oakland, près de San Francisco", "en": "Oakland, near San Francisco"},
     "adresse": "601 12th Street",
     "lat": 37.804287, "lon": -122.276373,
     "url": {"fr": "https://www.elfcosmetics.com/", "en": "https://www.elfcosmetics.com/"}},

    # Huda Kattan a racheté la part du fonds TSG en juin 2025 : 100 % à elle.
    {"id": "hudabeauty", "n": "Huda Beauty", "cat": "beaute", "d": "🇦🇪",
     "proprio": [["🇺🇸", "Huda Kattan"]],
     "iso": "ARE", "v": {"fr": "Dubaï", "en": "Dubai"},
     "adresse": "JBC 3, Cluster Y, Jumeirah Lakes Towers",
     "lat": 25.078085, "lon": 55.153909,
     "url": {"fr": "https://hudabeauty.com/", "en": "https://hudabeauty.com/"}},

    # Siège déplacé de Montpellier à Paris le 29/07/2026 (registre) ; les mentions légales du site disent encore Montpellier.
    {"id": "forme", "n": "For.me", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", "Fabian Cayuela-Ruiz"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "23 rue Clapeyron",
     "lat": 48.882256, "lon": 2.323488,
     "url": {"fr": "https://for-me.fr/", "en": "https://for-me.fr/"}},

    # Adresse postale donnée par le site, chez son cabinet de gestion ; pas de bureaux publiés.
    {"id": "rembeauty", "n": "r.e.m. beauty", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇺🇸", "Ariana Grande"]],
     "iso": "USA", "v": {"fr": "Los Angeles", "en": "Los Angeles"},
     "adresse": "1880 Century Park East",
     "lat": 34.061911, "lon": -118.414154,
     "url": {"fr": "https://rembeauty.com/", "en": "https://rembeauty.com/"}},

    # Adresse vue dans des registres d'importation ; parts non publiées.
    {"id": "hauslabs", "n": "Haus Labs", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇺🇸", "Lady Gaga"], ["", {"fr": "investisseurs", "en": "investors"}]],
     "iso": "USA", "v": {"fr": "El Segundo, près de Los Angeles", "en": "El Segundo, near Los Angeles"},
     "adresse": "2008 Park Place",
     "lat": 33.904291, "lon": -118.388335,
     "url": {"fr": "https://www.hauslabs.com/", "en": "https://www.hauslabs.com/"}},

    # Sisley Paris (cosmétiques), pas la marque de vêtements de Benetton.
    {"id": "sisley", "n": "Sisley", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "famille d'Ornano", "en": "d'Ornano family"}]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "3 avenue de Friedland",
     "lat": 48.874574, "lon": 2.304352,
     "url": {"fr": "https://www.sisley-paris.com/fr-FR/", "en": "https://www.sisley-paris.com/en-US/"}},

    {"id": "celio", "n": "Celio", "cat": "economique", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "famille Grosman", "en": "Grosman family"}]],
     "iso": "FRA", "v": {"fr": "Saint-Ouen-sur-Seine, près de Paris", "en": "Saint-Ouen-sur-Seine, near Paris"},
     "adresse": "21 rue Blanqui",
     "lat": 48.906501, "lon": 2.33933,
     "url": {"fr": "https://www.celio.com/fr-fr", "en": "https://www.celio.com/fr-fr"}},

    {"id": "jules", "n": "Jules", "cat": "economique", "d": "🇫🇷",
     "proprio": [["🇫🇷", "Holtex Services"], ["🇫🇷", {"fr": "Association familiale Mulliez", "en": "Mulliez Family Association"}]],
     "iso": "FRA", "v": {"fr": "Roubaix, près de Lille", "en": "Roubaix, near Lille"},
     "adresse": "152 avenue Alfred Motte",
     "lat": 50.6733, "lon": 3.193168,
     "url": {"fr": "https://www.jules.com/fr-fr/", "en": "https://www.jules.com/fr-fr/"}},

    # Position estimée d'après les numéros voisins de la rue.
    {"id": "rowie", "n": "Rowie", "cat": "premium", "d": "🇦🇺",
     "proprio": [["🇦🇺", "Rowie Moore"]],
     "iso": "AUS", "v": {"fr": "Byron Bay", "en": "Byron Bay"},
     "adresse": "Unit 2, 18 Banksia Drive",
     "lat": -28.6345, "lon": 153.5862,
     "url": {"fr": "https://www.rowiethelabel.com/", "en": "https://www.rowiethelabel.com/"}},

    # Lunettes de soleil ; parts non publiées.
    {"id": "velvetcanyon", "n": "Velvet Canyon", "cat": "premium", "d": "🇦🇺",
     "proprio": [["🇦🇺", {"fr": "Bec Nolan, Cass Moase et Ali Mitton (fondatrices)", "en": "Bec Nolan, Cass Moase and Ali Mitton (founders)"}]],
     "iso": "AUS", "v": {"fr": "Melbourne", "en": "Melbourne"},
     "adresse": "Suite 314, 91-95 Murphy Street, Richmond",
     "lat": -37.818112, "lon": 145.011858,
     "url": {"fr": "https://velvetcanyon.com/", "en": "https://velvetcanyon.com/"}},

    # Adresse des conditions du site (ABG Juicy Couture LLC) ; Wikipédia place encore la marque à Los Angeles.
    {"id": "juicycouture", "n": "Juicy Couture", "cat": "premium", "d": "🇺🇸",
     "proprio": [["🇺🇸", "Authentic Brands Group"]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "1411 Broadway",
     "lat": 40.754211, "lon": -73.987565,
     "url": {"fr": "https://juicycouture.com/", "en": "https://juicycouture.com/"}},

    # Adresse vue dans des annuaires ; position estimée d'après les numéros voisins.
    {"id": "rossiboots", "n": "Rossi Boots", "cat": "pleinair", "d": "🇦🇺",
     "proprio": [["🇦🇺", "S. Kidman & Co"], ["🇦🇺", "Hancock Prospecting (Gina Rinehart)"]],
     "iso": "AUS", "v": {"fr": "Kilburn, près d'Adélaïde", "en": "Kilburn, near Adelaide"},
     "adresse": "492 Churchill Road",
     "lat": -34.8547, "lon": 138.5827,
     "url": {"fr": "https://rossiboots.com.au/", "en": "https://rossiboots.com.au/"}},

    {"id": "rituals", "n": "Rituals", "cat": "beaute", "d": "🇳🇱",
     "proprio": [["🇳🇱", {"fr": "Raymond Cloosterman (fondateur, majoritaire)", "en": "Raymond Cloosterman (founder, majority)"}]],
     "iso": "NLD", "v": {"fr": "Amsterdam", "en": "Amsterdam"},
     "adresse": "Herengracht 541",
     "lat": 52.36518, "lon": 4.894586,
     "url": {"fr": "https://www.rituals.com/fr-fr/home", "en": "https://www.rituals.com/en-gb/home"}},

    {"id": "berluti", "n": "Berluti", "cat": "luxe", "d": "🇫🇷",
     "proprio": [["🇫🇷", "LVMH"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "120 rue du Faubourg Saint-Honoré",
     "lat": 48.872156, "lon": 2.313813,
     "url": {"fr": "https://www.berluti.com/fr-fr/homepage/", "en": "https://www.berluti.com/en-int/homepage/"}},

    {"id": "bottegaveneta", "n": "Bottega Veneta", "cat": "luxe", "d": "🇮🇹",
     "proprio": KERING,
     "iso": "ITA", "v": {"fr": "Milan", "en": "Milan"},
     "adresse": "Piazza San Fedele 1/3",
     "lat": 45.466381, "lon": 9.191084,
     "url": {"fr": "https://www.bottegaveneta.com/fr-fr", "en": "https://www.bottegaveneta.com/en-gb"}},

    {"id": "philippplein", "n": "Philipp Plein", "cat": "luxe", "d": "🇨🇭",
     "proprio": [["🇩🇪", "Philipp Plein"]],
     "iso": "CHE", "v": {"fr": "Lugano", "en": "Lugano"},
     "adresse": "Via Pietro Capelli 18",
     "lat": 46.007572, "lon": 8.961207,
     "url": {"fr": "https://www.plein.com/fr/home/", "en": "https://www.plein.com/"}},

    # Aeffe en restructuration : offre de rachat d'Oxy Capital, plan attendu au tribunal de Bologne en février 2027.
    {"id": "moschino", "n": "Moschino", "cat": "luxe", "d": "🇮🇹",
     "proprio": [["🇮🇹", "Aeffe"], ["🇮🇹", {"fr": "famille Ferretti", "en": "Ferretti family"}]],
     "iso": "ITA", "v": {"fr": "Milan", "en": "Milan"},
     "adresse": "Via San Gregorio 28",
     "lat": 45.480219, "lon": 9.203361,
     "url": {"fr": "https://www.moschino.com/", "en": "https://www.moschino.com/"}},

    # A racheté les 30 % de L Catterton en février 2025.
    {"id": "zanotti", "n": "Giuseppe Zanotti", "cat": "luxe", "d": "🇮🇹",
     "proprio": [["🇮🇹", "Giuseppe Zanotti"]],
     "iso": "ITA", "v": {"fr": "San Mauro Pascoli, près de Rimini", "en": "San Mauro Pascoli, near Rimini"},
     "adresse": "Via dell'Artigianato 28",
     "lat": 44.114118, "lon": 12.418334,
     "url": {"fr": "https://www.giuseppezanotti.com/", "en": "https://www.giuseppezanotti.com/"}},

    # Marquee Brands majoritaire (accord de mai 2026), Damac reste actionnaire.
    {"id": "robertocavalli", "n": "Roberto Cavalli", "cat": "luxe", "d": "🇮🇹",
     "proprio": [["🇺🇸", "Marquee Brands"], ["🇦🇪", "Damac"]],
     "iso": "ITA", "v": {"fr": "Milan", "en": "Milan"},
     "adresse": "Piazza San Babila 3",
     "lat": 45.466523, "lon": 9.197161,
     "url": {"fr": "https://www.robertocavalli.com/", "en": "https://www.robertocavalli.com/"}},

    # Rachetée en juin 2025 ; revendue depuis juillet 2026 dans les magasins Vib's.
    {"id": "jennyfer", "n": "Jennyfer", "cat": "economique", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "Groupe Beaumanoir", "en": "Beaumanoir Group"}]],
     "iso": "FRA", "v": {"fr": "Saint-Malo", "en": "Saint-Malo"},
     "adresse": "10 impasse du Grand Jardin",
     "lat": 48.627735, "lon": -1.98763,
     "url": {"fr": "https://www.jennyfer.com/", "en": "https://www.jennyfer.com/"}},

    # Née à Marseille, liquidée en mars 2025 ; propriétaire et adresse d'après kaporal.fr.
    {"id": "kaporal", "n": "Kaporal", "cat": "economique", "d": "🇫🇷",
     "proprio": [["🇫🇷", "Distribrands Corp"]],
     "iso": "FRA", "v": {"fr": "Villeurbanne, près de Lyon", "en": "Villeurbanne, near Lyon"},
     "adresse": "92 rue Louis Becker",
     "lat": 45.765195, "lon": 4.871869,
     "url": {"fr": "https://kaporal.fr/", "en": "https://kaporal.fr/"}},

    # La société MBSC est enregistrée 116 avenue des Champs-Élysées ; le siège de la marque est resté dans le Maine-et-Loire.
    {"id": "ikks", "n": "IKKS", "cat": "premium", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "Michaël Benabou et Santiago Cucci (MBSC)", "en": "Michaël Benabou and Santiago Cucci (MBSC)"}]],
     "iso": "FRA", "v": {"fr": "Saint-Macaire-en-Mauges, près de Cholet", "en": "Saint-Macaire-en-Mauges, near Cholet"},
     "adresse": "94 rue Choletaise",
     "lat": 47.120317, "lon": -0.980322,
     "url": {"fr": "https://www.ikks.com/", "en": "https://www.ikks.com/"}},

    # Vendue par MF Brands (Lacoste) en avril 2025.
    {"id": "thekooples", "n": "The Kooples", "cat": "premium", "d": "🇫🇷",
     "proprio": [["🇫🇷", "Verdoso"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "9 rue Christophe Colomb",
     "lat": 48.869755, "lon": 2.299444,
     "url": {"fr": "https://www.thekooples.com/fr/fr/", "en": "https://www.thekooples.com/fr/fr/"}},

    {"id": "calzedonia", "n": "Calzedonia", "cat": "economique", "d": "🇮🇹",
     "proprio": [["🇮🇹", "Oniverse"], ["🇮🇹", "Sandro Veronesi"]],
     "iso": "ITA", "v": {"fr": "Dossobuono, près de Vérone", "en": "Dossobuono, near Verona"},
     "adresse": "Via Monte Baldo 20",
     "lat": 45.394534, "lon": 10.900561,
     "url": {"fr": "https://www.calzedonia.com/fr/", "en": "https://www.calzedonia.com/"}},

    # Redwood est propriétaire depuis mars 2025 ; adresse d'après les conditions de vente du site (l'ancienne était Liebergerweg 28).
    {"id": "hunkemoller", "n": "Hunkemöller", "cat": "economique", "d": "🇳🇱",
     "proprio": [["🇺🇸", "Redwood Capital Management"]],
     "iso": "NLD", "v": {"fr": "Hilversum, près d'Amsterdam", "en": "Hilversum, near Amsterdam"},
     "adresse": "Koos Postemalaan 8",
     "lat": 52.241559, "lon": 5.17082,
     "url": {"fr": "https://www.hunkemoller.fr/", "en": "https://www.hunkemoller.com/"}},

    {"id": "undiz", "n": "Undiz", "cat": "economique", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "Groupe Etam", "en": "Etam Group"}], ["🇫🇷", {"fr": "familles Milchior et Tarica", "en": "Milchior and Tarica families"}]],
     "iso": "FRA", "v": {"fr": "Clichy, près de Paris", "en": "Clichy, near Paris"},
     "adresse": "6 rue Castérès",
     "lat": 48.899069, "lon": 2.303388,
     "url": {"fr": "https://www.undiz.com/", "en": "https://www.undiz.com/"}},

    {"id": "diesel", "n": "Diesel", "cat": "premium", "d": "🇮🇹",
     "proprio": [["🇮🇹", "OTB"], ["🇮🇹", "Renzo Rosso"]],
     "iso": "ITA", "v": {"fr": "Breganze, près de Vicence", "en": "Breganze, near Vicenza"},
     "adresse": "Via dell'Industria 4-6",
     "lat": 45.69245, "lon": 11.559808,
     "url": {"fr": "https://www.diesel.com/fr-fr/", "en": "https://www.diesel.com/en-us/"}},

    # Experienced Capital est majoritaire depuis 2019 ; les fondateurs, Monica Kylén et Mats Johansson, avaient gardé le reste. Position placée entre les numéros voisins (14 et 21).
    {"id": "labruket", "n": "L:A Bruket", "cat": "beaute", "d": "🇸🇪",
     "proprio": [["🇫🇷", "Experienced Capital"]],
     "iso": "SWE", "v": {"fr": "Varberg, près de Göteborg", "en": "Varberg, near Gothenburg"},
     "adresse": "Drottninggatan 18",
     "lat": 57.10625, "lon": 12.25145,
     "url": {"fr": "https://www.labruket.com/fr", "en": "https://www.labruket.com/"}},

    {"id": "arket", "n": "ARKET", "cat": "premium", "d": "🇸🇪",
     "proprio": [["🇸🇪", "H&M Group"]],
     "iso": "SWE", "v": {"fr": "Stockholm", "en": "Stockholm"},
     "adresse": "Maria Skolgata 83",
     "lat": 59.314858, "lon": 18.05413,
     "url": {"fr": "https://www.arket.com/fr-fr/", "en": "https://www.arket.com/"}},

    {"id": "bonobo", "n": "Bonobo", "cat": "economique", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "Groupe Beaumanoir", "en": "Beaumanoir Group"}]],
     "iso": "FRA", "v": {"fr": "Saint-Malo", "en": "Saint-Malo"},
     "adresse": "10 impasse du Grand Jardin",
     "lat": 48.627735, "lon": -1.98763,
     "url": {"fr": "https://www.bonoboplanet.com/", "en": "https://www.bonoboplanet.com/"}},

    # Vendue par Adidas en 2022.
    {"id": "reebok", "n": "Reebok", "cat": "sport", "d": "🇺🇸",
     "proprio": [["🇺🇸", "Authentic Brands Group"]],
     "iso": "USA", "v": {"fr": "Boston", "en": "Boston"},
     "adresse": "25 Drydock Avenue",
     "lat": 42.344461, "lon": -71.029525,
     "url": {"fr": "https://www.reebok.eu/fr-fr", "en": "https://www.reebok.com/"}},

    # Même ensemble de bureaux qu'Undiz : point placé côté Undiz pour que les deux logos se rangent l'un au-dessus de l'autre.
    {"id": "etam", "n": "Etam", "cat": "economique", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "familles Milchior et Tarica", "en": "Milchior and Tarica families"}]],
     "iso": "FRA", "v": {"fr": "Clichy, près de Paris", "en": "Clichy, near Paris"},
     "adresse": "57 rue Henri Barbusse",
     "lat": 48.8992, "lon": 2.30335,
     "url": {"fr": "https://www.etam.com/", "en": "https://www.etam.com/"}},

    # Adresse du siège d'Estée Lauder ; pas d'adresse propre trouvée pour la marque.
    {"id": "lamer", "n": "La Mer", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇺🇸", "The Estée Lauder Companies"]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "767 Fifth Avenue",
     "lat": 40.763538, "lon": -73.972252,
     "url": {"fr": "https://www.cremedelamer.fr/", "en": "https://www.cremedelamer.com/"}},

    # Rachetée à Lafuma (Calida) en 2020.
    {"id": "oxbow", "n": "Oxbow", "cat": "sport", "d": "🇫🇷",
     "proprio": [["🇫🇷", "Emmanuel Debruères"], ["🇫🇷", "Jean-Christophe Chetail"], ["", {"fr": "investisseurs", "en": "investors"}]],
     "iso": "FRA", "v": {"fr": "Mérignac, près de Bordeaux", "en": "Mérignac, near Bordeaux"},
     "adresse": "5 avenue Pythagore",
     "lat": 44.829722, "lon": -0.685574,
     "url": {"fr": "https://www.oxbowshop.com/fr/", "en": "https://www.oxbowshop.com/"}},

    {"id": "makeupbymario", "n": "Makeup by Mario", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇺🇸", "Mario Dedivanovic"], ["", {"fr": "investisseurs", "en": "investors"}]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "135 East 57th Street",
     "lat": 40.761448, "lon": -73.9696,
     "url": {"fr": "https://www.makeupbymario.com/", "en": "https://www.makeupbymario.com/"}},

    {"id": "essence", "n": "essence", "cat": "beaute", "d": "🇩🇪",
     "proprio": [["🇩🇪", "cosnova"], ["🇩🇪", {"fr": "Christina Oster-Daum et Javier González", "en": "Christina Oster-Daum and Javier González"}]],
     "iso": "DEU", "v": {"fr": "Sulzbach, près de Francfort", "en": "Sulzbach, near Frankfurt"},
     "adresse": "Am Limespark 2",
     "lat": 50.12883, "lon": 8.519603,
     "url": {"fr": "https://www.essence.eu/fr-fr", "en": "https://www.essence.eu/"}},

    # Anastasia Soare est redevenue majoritaire en décembre 2025 ; ses prêteurs et TPG (environ 6 %) ont le reste.
    {"id": "anastasia", "n": "Anastasia Beverly Hills", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇺🇸", "Anastasia Soare"], ["", {"fr": "investisseurs", "en": "investors"}]],
     "iso": "USA", "v": {"fr": "Los Angeles", "en": "Los Angeles"},
     "adresse": "10635 Santa Monica Boulevard",
     "lat": 34.053613, "lon": -118.4305,
     "url": {"fr": "https://www.anastasiabeverlyhills.com/", "en": "https://www.anastasiabeverlyhills.com/"}},

    {"id": "victoriabeckham", "n": "Victoria Beckham", "cat": "luxe", "d": "🇬🇧",
     "proprio": [["🇬🇧", {"fr": "Victoria et David Beckham", "en": "Victoria and David Beckham"}], ["🇬🇧", "NEO Investment Partners"]],
     "iso": "GBR", "v": {"fr": "Londres", "en": "London"},
     "adresse": "202 Hammersmith Road",
     "lat": 51.493178, "lon": -0.222006,
     "url": {"fr": "https://www.victoriabeckham.com/", "en": "https://www.victoriabeckham.com/"}},

    # Siège et usine à Edison d'après la marque ; le 320 East 52nd Street à New York est le salon.
    {"id": "mariobadescu", "n": "Mario Badescu", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇺🇸", {"fr": "famille Cabasso", "en": "Cabasso family"}]],
     "iso": "USA", "v": {"fr": "Edison, près de New York", "en": "Edison, near New York"},
     "adresse": "1150 King Georges Post Road",
     "lat": 40.524169, "lon": -74.327713,
     "url": {"fr": "https://www.mariobadescu.com/", "en": "https://www.mariobadescu.com/"}},

    {"id": "icewatch", "n": "Ice-Watch", "cat": "montres", "d": "🇧🇪",
     "proprio": [["🇧🇪", "Jean-Pierre Lutgen"]],
     "iso": "BEL", "v": {"fr": "Bastogne", "en": "Bastogne"},
     "adresse": "Place McAuliffe 34",
     "lat": 50.000564, "lon": 5.714824,
     "url": {"fr": "https://www.ice-watch.com/", "en": "https://www.ice-watch.com/en"}},

    # Adresse officielle de la société : une simple boîte aux lettres (CX 75544).
    {"id": "hotelmahfouf", "n": "Hôtel Mahfouf", "cat": "premium", "d": "🇫🇷",
     "proprio": [["🇫🇷", "Léna Mahfouf (Léna Situations)"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "38 rue Servan",
     "lat": 48.861942, "lon": 2.382473,
     "url": {"fr": "https://hotelmahfouf.com/", "en": "https://hotelmahfouf.com/"}},

    # Placée à la mairie exprès : l'adresse déclarée est peut-être un domicile.
    {"id": "oni", "n": "ONI", "cat": "premium", "d": "🇫🇷",
     "proprio": [["🇫🇷", "Louis Szajner (Louis-San)"]],
     "iso": "FRA", "v": {"fr": "Saint-Maur-des-Fossés, près de Paris", "en": "Saint-Maur-des-Fossés, near Paris"},
     "adresse": "",
     "lat": 48.803125, "lon": 2.486099,
     "url": {"fr": "https://oni-sama.fr/", "en": "https://oni-sama.fr/"}},

    # Vendue par Kendo (LVMH) à Windsong en septembre 2025.
    {"id": "kvd", "n": "KVD Beauty (Kat Von D)", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇺🇸", "Windsong Global"]],
     "iso": "USA", "v": {"fr": "Westport, près de New York", "en": "Westport, near New York"},
     "adresse": "15 Riverside Avenue",
     "lat": 41.122323, "lon": -73.370211,
     "url": {"fr": "https://kvdbeauty.com/", "en": "https://kvdbeauty.com/"}},

    # Société à part (VB Beauty US), adresse des conditions générales du site.
    {"id": "vbbeauty", "n": "Victoria Beckham Beauty", "cat": "beaute", "d": "🇬🇧",
     "proprio": [["🇬🇧", {"fr": "Victoria et David Beckham", "en": "Victoria and David Beckham"}], ["🇬🇧", "NEO Investment Partners"]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "524 Broadway",
     "lat": 40.722829, "lon": -73.998885,
     "url": {"fr": "https://victoriabeckhambeauty.com/", "en": "https://victoriabeckhambeauty.com/"}},

    {"id": "bioderma", "n": "Bioderma", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", "NAOS"], ["🇫🇷", {"fr": "fonds de dotation Jean-Noël Thorel", "en": "Jean-Noël Thorel endowment fund"}]],
     "iso": "FRA", "v": {"fr": "Aix-en-Provence", "en": "Aix-en-Provence"},
     "adresse": "355 rue Pierre-Simon Laplace",
     "lat": 43.476637, "lon": 5.378955,
     "url": {"fr": "https://www.bioderma.fr/", "en": "https://www.bioderma.us/"}},

    # Kenvue (Summit) a été racheté par Kimberly-Clark le 02/11/2026 ; à revérifier si les bureaux bougent.
    {"id": "neutrogena", "n": "Neutrogena", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇺🇸", "Kimberly-Clark"]],
     "iso": "USA", "v": {"fr": "Summit, près de New York", "en": "Summit, near New York"},
     "adresse": "1 Kenvue Way",
     "lat": 40.709097, "lon": -74.342495,
     "url": {"fr": "https://www.neutrogena.com/", "en": "https://www.neutrogena.com/"}},

    # Entrée en bourse demandée en novembre 2026.
    {"id": "beautyofjoseon", "n": "Beauty of Joseon", "cat": "beaute", "d": "🇰🇷",
     "proprio": [["🇰🇷", "Goodai Global"], ["🇰🇷", "Cheun Ju-hyuk"]],
     "iso": "KOR", "v": {"fr": "Séoul", "en": "Seoul"},
     "adresse": "541 Eonju-ro",
     "lat": 37.50623, "lon": 127.040498,
     "url": {"fr": "https://beautyofjoseon.com/", "en": "https://beautyofjoseon.com/"}},

    {"id": "klorane", "n": "Klorane", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", "Pierre Fabre"], ["🇫🇷", "Fondation Pierre Fabre"]],
     "iso": "FRA", "v": {"fr": "Lavaur, près de Toulouse", "en": "Lavaur, near Toulouse"},
     "adresse": "Les Cauquillous",
     "lat": 43.724019, "lon": 1.748281,
     "url": {"fr": "https://www.klorane.com/fr-fr", "en": "https://www.klorane.com/uk-en"}},

    # Née à Torquay ; siège d'après le site australien de la marque. Fabriquée sous licence selon les régions.
    {"id": "quiksilver", "n": "Quiksilver", "cat": "sport", "d": "🇦🇺",
     "proprio": [["🇺🇸", "Authentic Brands Group"]],
     "iso": "AUS", "v": {"fr": "Gold Coast, près de Brisbane", "en": "Gold Coast, near Brisbane"},
     "adresse": "1 Billabong Place",
     "lat": -28.099716, "lon": 153.436706,
     "url": {"fr": "https://www.quiksilver.fr/", "en": "https://www.quiksilver.com/"}},

    {"id": "billabong", "n": "Billabong", "cat": "sport", "d": "🇦🇺",
     "proprio": [["🇺🇸", "Authentic Brands Group"]],
     "iso": "AUS", "v": {"fr": "Gold Coast, près de Brisbane", "en": "Gold Coast, near Brisbane"},
     "adresse": "1 Billabong Place",
     "lat": -28.099716, "lon": 153.436706,
     "url": {"fr": "https://www.billabong.fr/", "en": "https://www.billabong.com/"}},

    # Plus de siège propre depuis la fermeture de Huntington Beach : placée chez son propriétaire, adresse de ses conditions générales.
    {"id": "roxy", "n": "Roxy", "cat": "sport", "d": "🇺🇸",
     "proprio": [["🇺🇸", "Authentic Brands Group"]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "1411 Broadway",
     "lat": 40.754211, "lon": -73.987565,
     "url": {"fr": "https://www.roxy.fr/", "en": "https://www.roxy.com/"}},

    {"id": "khadi", "n": "khadi", "cat": "beaute", "d": "🇩🇪",
     "proprio": [["🇩🇪", {"fr": "famille Polley", "en": "Polley family"}]],
     "iso": "DEU", "v": {"fr": "Bückeburg, près de Hanovre", "en": "Bückeburg, near Hanover"},
     "adresse": "Georgstraße 3",
     "lat": 52.257502, "lon": 9.048463,
     "url": {"fr": "https://khadi.fr/", "en": "https://khadi.de/"}},

    # Marque d'Auchan : adresse du siège d'Auchan.
    {"id": "inextenso", "n": "Inextenso", "cat": "economique", "d": "🇫🇷",
     "proprio": [["🇫🇷", "Auchan"], ["🇫🇷", {"fr": "Association familiale Mulliez", "en": "Mulliez Family Association"}]],
     "iso": "FRA", "v": {"fr": "Villeneuve-d'Ascq, près de Lille", "en": "Villeneuve-d'Ascq, near Lille"},
     "adresse": "200 rue de la Recherche",
     "lat": 50.649844, "lon": 3.151211,
     "url": {"fr": "https://www.auchan.fr/inextenso/ep-inextenso", "en": "https://www.auchan.fr/inextenso/ep-inextenso"}},

    # APR est cotée en bourse ; part du fondateur au 30/06/2026.
    {"id": "medicube", "n": "Medicube", "cat": "beaute", "d": "🇰🇷",
     "proprio": [["🇰🇷", "APR"], ["🇰🇷", "Kim Byung-hoon", 31.9]],
     "iso": "KOR", "v": {"fr": "Séoul", "en": "Seoul"},
     "adresse": "300 Olympic-ro, Lotte World Tower",
     "lat": 37.512554, "lon": 127.102679,
     "url": {"fr": "https://medicube.us/", "en": "https://medicube.us/"}},

    # Relancée en 2026 par LAP Groupe (qui a aussi Qiriness).
    {"id": "barbaragould", "n": "Barbara Gould", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", "LAP Groupe"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "33 avenue de Wagram",
     "lat": 48.876768, "lon": 2.296912,
     "url": {"fr": "https://barbaragould.com/", "en": "https://barbaragould.com/"}},

    # Vendue par la famille Mulliez en 2023.
    {"id": "pimkie", "n": "Pimkie", "cat": "economique", "d": "🇫🇷",
     "proprio": [["🇫🇷", "Amoniss"], ["🇫🇷", "Salih Halassi"]],
     "iso": "FRA", "v": {"fr": "Villeneuve-d'Ascq, près de Lille", "en": "Villeneuve-d'Ascq, near Lille"},
     "adresse": "18 rue Denis Papin",
     "lat": 50.648188, "lon": 3.128489,
     "url": {"fr": "https://www.pimkie.fr/", "en": "https://www.pimkie.fr/"}},

    {"id": "tao", "n": "Tape à l'œil", "cat": "economique", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "Association familiale Mulliez", "en": "Mulliez Family Association"}]],
     "iso": "FRA", "v": {"fr": "Wasquehal, près de Lille", "en": "Wasquehal, near Lille"},
     "adresse": "24 avenue du Grand Cottignies",
     "lat": 50.683163, "lon": 3.125007,
     "url": {"fr": "https://www.taokids.com/", "en": "https://www.taokids.com/"}},

    # Adresse de contact donnée par leecooper.com (Red Diamond Holdings, filiale d'Iconix).
    {"id": "leecooper", "n": "Lee Cooper", "cat": "economique", "d": "🇬🇧",
     "proprio": [["🇺🇸", "Iconix International"]],
     "iso": "GBR", "v": {"fr": "Londres", "en": "London"},
     "adresse": "10 Slingsby Place",
     "lat": 51.512729, "lon": -0.126136,
     "url": {"fr": "https://www.leecooper.fr/", "en": "https://www.leecooper.com/"}},

    # Siège passé de San Francisco à Los Angeles en 2026 (offre d'emploi officielle du 16/12/2026 :
    # « Los Angeles HQ in the Arts District ») ; rue non publiée, donc centre du quartier.
    {"id": "everlane", "n": "Everlane", "cat": "premium", "d": "🇺🇸",
     "proprio": [["🇨🇳", {"fr": "Shein (majoritaire)", "en": "Shein (majority)"}]],
     "iso": "USA", "v": {"fr": "Los Angeles", "en": "Los Angeles"},
     "adresse": "",
     "lat": 34.041239, "lon": -118.23445,
     "url": {"fr": "https://www.everlane.com/", "en": "https://www.everlane.com/"}},

    {"id": "longchamp", "n": "Longchamp", "cat": "luxe", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "famille Cassegrain", "en": "Cassegrain family"}]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "43 rue Vineuse",
     "lat": 48.861138, "lon": 2.28551,
     "url": {"fr": "https://www.longchamp.com/fr/fr/", "en": "https://www.longchamp.com/"}},

    {"id": "hairborist", "n": "Hairborist", "cat": "beaute", "d": "🇧🇪",
     "proprio": [["🇧🇪", {"fr": "Frédéric Bodart et Bernadette De Coster (fondateurs)",
                          "en": "Frédéric Bodart and Bernadette De Coster (founders)"}]],
     "iso": "BEL", "v": {"fr": "Meulebeke, près de Courtrai", "en": "Meulebeke, near Kortrijk"},
     "adresse": "Steenovenstraat 54",
     "lat": 50.955962, "lon": 3.326329,
     "url": {"fr": "https://hairborist.com/fr/", "en": "https://hairborist.com/en/"}},

    {"id": "oliveclothing", "n": "Olive Clothing", "cat": "premium", "d": "🇬🇧",
     "proprio": [["🇬🇧", {"fr": "famille Moore", "en": "Moore family"}]],
     "iso": "GBR", "v": {"fr": "Cheltenham", "en": "Cheltenham"},
     "adresse": "St George's Business Park, Alstone Lane",
     "lat": 51.900968, "lon": -2.09721,
     "url": {"fr": "https://www.oliveclothing.com/", "en": "https://www.oliveclothing.com/"}},

    {"id": "bobbibrown", "n": "Bobbi Brown", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇺🇸", "The Estée Lauder Companies"]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "575 Broadway",
     "lat": 40.724619, "lon": -73.998064,
     "url": {"fr": "https://www.bobbibrowncosmetics.fr/", "en": "https://www.bobbibrowncosmetics.com/"}},

    # Quadrivio (Lifestyle Fund II) légèrement majoritaire depuis mars 2026, Kelly Massol reste à la tête.
    {"id": "secretsdeloly", "n": "Les Secrets de Loly", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇮🇹", {"fr": "Quadrivio (majoritaire)", "en": "Quadrivio (majority)"}], ["🇫🇷", "Kelly Massol"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "56 rue Coriolis",
     "lat": 48.838217, "lon": 2.388955,
     "url": {"fr": "https://www.secretsdeloly.com/", "en": "https://www.secretsdeloly.com/"}},

    # Même siège et même propriétaire que Bioderma.
    {"id": "esthederm", "n": "Institut Esthederm", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", "NAOS"], ["🇫🇷", {"fr": "fonds de dotation Jean-Noël Thorel", "en": "Jean-Noël Thorel endowment fund"}]],
     "iso": "FRA", "v": {"fr": "Aix-en-Provence", "en": "Aix-en-Provence"},
     "adresse": "355 rue Pierre-Simon Laplace",
     "lat": 43.476637, "lon": 5.378955,
     "url": {"fr": "https://www.esthederm.fr/", "en": "https://www.esthederm.com/"}},

    {"id": "typology", "n": "Typology", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "Ning Li (majoritaire)", "en": "Ning Li (majority)"}], ["", {"fr": "investisseurs", "en": "investors"}]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "18 avenue Parmentier",
     "lat": 48.859926, "lon": 2.379158,
     "url": {"fr": "https://www.typology.com/", "en": "https://us.typology.com/"}},

    {"id": "skinandout", "n": "Skin & Out", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "sœurs Desazars (majoritaires)", "en": "Desazars sisters (majority)"}],
                 ["🇫🇷", {"fr": "fondateurs de Caudalie", "en": "founders of Caudalie"}]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "34 boulevard des Italiens",
     "lat": 48.871304, "lon": 2.335102,
     "url": {"fr": "https://www.skinandout.fr/", "en": "https://www.skinandout.fr/"}},

    {"id": "caudalie", "n": "Caudalie", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "Mathilde et Bertrand Thomas (fondateurs)", "en": "Mathilde and Bertrand Thomas (founders)"}]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "13 rue Pavée",
     "lat": 48.856504, "lon": 2.360746,
     "url": {"fr": "https://fr.caudalie.com/", "en": "https://us.caudalie.com/"}},

    {"id": "nuxe", "n": "Nuxe", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "famille Jabès (majoritaire)", "en": "Jabès family (majority)"}], ["🇧🇪", "Sofina"]],
     "iso": "FRA", "v": {"fr": "Boulogne-Billancourt, près de Paris", "en": "Boulogne-Billancourt, near Paris"},
     "adresse": "127 rue d'Aguesseau",
     "lat": 48.837915, "lon": 2.237969,
     "url": {"fr": "https://fr.nuxe.com/", "en": "https://us.nuxe.com/"}},

    # Adresse donnée par les mentions légales de vichy.fr (L'Oréal France).
    {"id": "vichy", "n": "Vichy", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", "L'Oréal Groupe"]],
     "iso": "FRA", "v": {"fr": "Levallois-Perret, près de Paris", "en": "Levallois-Perret, near Paris"},
     "adresse": "30 rue d'Alsace",
     "lat": 48.891366, "lon": 2.296421,
     "url": {"fr": "https://www.vichy.fr/", "en": "https://www.vichyusa.com/"}},

    # Même siège que Klorane (Pierre Fabre Dermo-Cosmétique) ; l'usine et les thermes sont à Avène.
    {"id": "avene", "n": "Avène", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", "Pierre Fabre"], ["🇫🇷", "Fondation Pierre Fabre"]],
     "iso": "FRA", "v": {"fr": "Lavaur, près de Toulouse", "en": "Lavaur, near Toulouse"},
     "adresse": "Les Cauquillous",
     "lat": 43.724019, "lon": 1.748281,
     "url": {"fr": "https://www.eau-thermale-avene.fr/", "en": "https://www.aveneusa.com/"}},

    # Même siège que Jules ; s'appelait Bizzbee.
    {"id": "bzb", "n": "BZB", "cat": "economique", "d": "🇫🇷",
     "proprio": [["🇫🇷", "Holtex Services"], ["🇫🇷", {"fr": "Association familiale Mulliez", "en": "Mulliez Family Association"}]],
     "iso": "FRA", "v": {"fr": "Roubaix, près de Lille", "en": "Roubaix, near Lille"},
     "adresse": "152 avenue Alfred Motte",
     "lat": 50.6733, "lon": 3.193168,
     "url": {"fr": "https://www.b-z-b.com/", "en": "https://www.b-z-b.com/"}},

    # Siège de Swarovski International Holding AG ; usine historique à Wattens (Autriche).
    {"id": "swarovski", "n": "Swarovski", "cat": "joaillerie", "d": "🇨🇭",
     "proprio": [["🇦🇹", {"fr": "famille Swarovski", "en": "Swarovski family"}]],
     "iso": "CHE", "v": {"fr": "Männedorf, près de Zurich", "en": "Männedorf, near Zurich"},
     "adresse": "Alte Landstrasse 411",
     "lat": 47.24781, "lon": 8.707184,
     "url": {"fr": "https://www.swarovski.com/fr-FR/", "en": "https://www.swarovski.com/en-US/"}},

    # Même adresse que Vichy (mentions légales de garnier.fr : « Garnier France », L'Oréal France).
    {"id": "garnier", "n": "Garnier", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", "L'Oréal Groupe"]],
     "iso": "FRA", "v": {"fr": "Levallois-Perret, près de Paris", "en": "Levallois-Perret, near Paris"},
     "adresse": "30 rue d'Alsace",
     "lat": 48.891366, "lon": 2.296421,
     "url": {"fr": "https://www.garnier.fr/", "en": "https://www.garnierusa.com/"}},

    # Famille Herz : 55,1 % de Beiersdorf par sa société maxingvest (12/2026).
    {"id": "nivea", "n": "Nivea", "cat": "beaute", "d": "🇩🇪",
     "proprio": [["🇩🇪", "Beiersdorf"], ["🇩🇪", {"fr": "famille Herz (majoritaire)", "en": "Herz family (majority)"}]],
     "iso": "DEU", "v": {"fr": "Hambourg", "en": "Hamburg"},
     "adresse": "Beiersdorfstraße 1-9",
     "lat": 53.582879, "lon": 9.95877,
     "url": {"fr": "https://www.nivea.fr/", "en": "https://www.nivea.co.uk/"}},

    # THOM : Altamir environ 55 %, le reste aux dirigeants, à Groupe Bertrand, etc.
    {"id": "histoiredor", "n": "Histoire d'Or", "cat": "joaillerie", "d": "🇫🇷",
     "proprio": [["🇫🇷", "THOM"], ["🇫🇷", {"fr": "Altamir (majoritaire)", "en": "Altamir (majority)"}]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "55 rue d'Amsterdam",
     "lat": 48.880384, "lon": 2.326964,
     "url": {"fr": "https://www.histoiredor.com/", "en": "https://www.histoiredor.com/"}},

    # Société Devinlec (Développement Innovation Leclerc).
    {"id": "manegeabijoux", "n": "Le Manège à Bijoux", "cat": "joaillerie", "d": "🇫🇷",
     "proprio": [["🇫🇷", "E.Leclerc"]],
     "iso": "FRA", "v": {"fr": "Toulouse", "en": "Toulouse"},
     "adresse": "21 rue Gaston Evrard",
     "lat": 43.547533, "lon": 1.407298,
     "url": {"fr": "https://lemanegeabijoux.leclerc/", "en": "https://lemanegeabijoux.leclerc/"}},

    {"id": "pandora", "n": "Pandora", "cat": "joaillerie", "d": "🇩🇰",
     "proprio": [["🇩🇰", "Pandora A/S"]],
     "iso": "DNK", "v": {"fr": "Copenhague", "en": "Copenhagen"},
     "adresse": "Havneholmen 17-19",
     "lat": 55.660651, "lon": 12.561623,
     "url": {"fr": "https://fr.pandora.net/", "en": "https://us.pandora.net/"}},

    # Marque exploitée par la société Too Fashion (mentions légales de jerem.com).
    {"id": "jerem", "n": "Jerem", "cat": "premium", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "famille Skornik", "en": "Skornik family"}]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "91 boulevard Pereire",
     "lat": 48.886396, "lon": 2.301198,
     "url": {"fr": "https://jerem.com/", "en": "https://jerem.com/en"}},

    # Société Chaussures de la Bièvre ; siège au magasin d'usine.
    {"id": "hardrige", "n": "Hardrige", "cat": "premium", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "famille Richard", "en": "Richard family"}]],
     "iso": "FRA", "v": {"fr": "Sillans, près de Grenoble", "en": "Sillans, near Grenoble"},
     "adresse": "207 rue Paul Dijon",
     "lat": 45.338565, "lon": 5.386311,
     "url": {"fr": "https://www.hardrige.com/", "en": "https://www.hardrige.com/"}},

    # Siège déplacé de Minatojima à Sannomiya le 01/01/2025.
    {"id": "asics", "n": "Asics", "cat": "sport", "d": "🇯🇵",
     "proprio": [["🇯🇵", "Asics Corporation"]],
     "iso": "JPN", "v": {"fr": "Kobe", "en": "Kobe"},
     "adresse": "1-2-4 Sannomiya-cho, Chuo-ku",
     "lat": 34.69038, "lon": 135.192932,
     "url": {"fr": "https://www.asics.com/fr/fr-fr/", "en": "https://www.asics.com/us/en-us/"}},

    # Redressement judiciaire en 02/2026, plan de continuation validé le 28/07/2026.
    {"id": "okaidi", "n": "Okaïdi", "cat": "economique", "d": "🇫🇷",
     "proprio": [["🇫🇷", "IDKIDS"], ["🇫🇷", {"fr": "familles Duforest et Souflet", "en": "Duforest and Souflet families"}]],
     "iso": "FRA", "v": {"fr": "Roubaix, près de Lille", "en": "Roubaix, near Lille"},
     "adresse": "162 boulevard de Fourmies",
     "lat": 50.674155, "lon": 3.184178,
     "url": {"fr": "https://www.okaidi.fr/", "en": "https://www.okaidi.fr/"}},

    # Même adresse que Vichy et Garnier (L'Oréal France).
    {"id": "mixa", "n": "Mixa", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", "L'Oréal Groupe"]],
     "iso": "FRA", "v": {"fr": "Levallois-Perret, près de Paris", "en": "Levallois-Perret, near Paris"},
     "adresse": "30 rue d'Alsace",
     "lat": 48.891366, "lon": 2.296421,
     "url": {"fr": "https://www.mixa.fr/", "en": "https://www.mixa.fr/"}},

    # Synalia : coopérative de bijoutiers indépendants.
    {"id": "juliendorcel", "n": "Julien d'Orcel", "cat": "joaillerie", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "Synalia (coopérative de bijoutiers)", "en": "Synalia (jewellers' cooperative)"}]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "42 rue d'Enghien",
     "lat": 48.872332, "lon": 2.3491,
     "url": {"fr": "https://www.juliendorcel.com/", "en": "https://www.juliendorcel.com/"}},

    # Même siège que The Ordinary (DECIEM).
    {"id": "niod", "n": "NIOD", "cat": "beaute", "d": "🇨🇦",
     "proprio": [["🇨🇦", "DECIEM"], ["🇺🇸", "The Estée Lauder Companies"]],
     "iso": "CAN", "v": {"fr": "Toronto", "en": "Toronto"},
     "adresse": "15 Fraser Avenue",
     "lat": 43.63566, "lon": -79.42306,
     "url": {"fr": "https://niod.com/en-fr", "en": "https://niod.com/en-us"}},

    # Siège historique (Laboratoires de Biologie Végétale Yves Rocher) ; la filiale
    # des magasins français est à Rennes, la direction du groupe à Issy-les-Moulineaux.
    {"id": "yvesrocher", "n": "Yves Rocher", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", "Groupe Rocher"], ["🇫🇷", {"fr": "famille Rocher", "en": "Rocher family"}]],
     "iso": "FRA", "v": {"fr": "La Gacilly, près de Redon", "en": "La Gacilly, near Redon"},
     "adresse": "La Croix des Archers",
     "lat": 47.773651, "lon": -2.133019,
     "url": {"fr": "https://www.yves-rocher.fr/", "en": "https://yvesrocherusa.com/"}},

    # Une vente est à l'étude (Silvio Denz, 11/2026). Usine à Wingen-sur-Moder (Alsace).
    {"id": "lalique", "n": "Lalique", "cat": "luxe", "d": "🇫🇷",
     "proprio": [["🇨🇭", "Lalique Group"], ["🇨🇭", {"fr": "Silvio Denz (majoritaire)", "en": "Silvio Denz (majority)"}]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "30 rue de Prony",
     "lat": 48.881538, "lon": 2.306325,
     "url": {"fr": "https://fr.lalique.com/", "en": "https://us.lalique.com/"}},

    # L'ancien siège du 325 rue Saint-Martin est vendu et fermé depuis le 31/12/2025 ;
    # la société a été absorbée : adresse de Puig France, comme Rabanne.
    {"id": "jeanpaulgaultier", "n": "Jean Paul Gaultier", "cat": "luxe", "d": "🇫🇷",
     "proprio": [["🇪🇸", "Puig"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "65-67 avenue des Champs-Élysées",
     "lat": 48.870505, "lon": 2.304197,
     "url": {"fr": "https://www.jeanpaulgaultier.com/fr/fr/", "en": "https://www.jeanpaulgaultier.com/"}},

    # genosys-france.com est le distributeur français ; siège donné par dtsmg.com.
    {"id": "genosys", "n": "Genosys", "cat": "beaute", "d": "🇰🇷",
     "proprio": [["🇰🇷", "DTS MG"]],
     "iso": "KOR", "v": {"fr": "Séoul", "en": "Seoul"},
     "adresse": "9 Nonhyeon-ro 133-gil, Gangnam-gu",
     "lat": 37.51500, "lon": 127.02920,
     "url": {"fr": "https://genosys-france.com/", "en": "https://dtsmg.com/"}},

    # Siège donné par eastgarden.com (groupe Yige) ; point au centre du parc Yuanchuang.
    {"id": "florasis", "n": "Florasis", "cat": "beaute", "d": "🇨🇳",
     "proprio": [["🇨🇳", {"fr": "Yige Group (Wu Chenglong, fondateur)", "en": "Yige Group (Wu Chenglong, founder)"}]],
     "iso": "CHN", "v": {"fr": "Hangzhou", "en": "Hangzhou"},
     "adresse": "Building 1, Yuanchuang Park, Qiantang",
     "lat": 30.307108, "lon": 120.361141,
     "url": {"fr": "https://florasis.com/fr", "en": "https://florasis.com/"}},

    # Sa gamme de produits s'appelait 3''' More Inches : une seule marque, choix d'Antonin.
    {"id": "michaelvanclarke", "n": "Michael Van Clarke", "cat": "beaute", "d": "🇬🇧",
     "proprio": [["🇬🇧", "Michael Clarke"]],
     "iso": "GBR", "v": {"fr": "Londres", "en": "London"},
     "adresse": "1 Beaumont Street",
     "lat": 51.520383, "lon": -0.150233,
     "url": {"fr": "https://www.vanclarke.com/", "en": "https://www.vanclarke.com/"}},

    {"id": "redken", "n": "Redken", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇫🇷", "L'Oréal Groupe"]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "10 Hudson Yards",
     "lat": 40.752686, "lon": -74.001546,
     "url": {"fr": "https://www.redken.eu/fr/", "en": "https://www.redken.com/"}},

    # Page « Privacy Policy » du 13/10/2026 : El Segundo (avant : 621 Sansome Street, San Francisco).
    {"id": "k18", "n": "K18", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇬🇧", "Unilever"]],
     "iso": "USA", "v": {"fr": "El Segundo, près de Los Angeles", "en": "El Segundo, near Los Angeles"},
     "adresse": "2121 Park Place",
     "lat": 33.905052, "lon": -118.387886,
     "url": {"fr": "https://www.k18hair.com/", "en": "https://www.k18hair.com/"}},

    # Rachetée par Henkel le 07/07/2026 ; adresse du dernier dossier SEC.
    {"id": "olaplex", "n": "Olaplex", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇩🇪", "Henkel"]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "432 Park Avenue South",
     "lat": 40.744216, "lon": -73.983654,
     "url": {"fr": "https://olaplex.com/", "en": "https://olaplex.com/"}},

    # Bail signé en 2026 au 12 Farnsworth Street (avant : 1 Design Center Place).
    {"id": "livingproof", "n": "Living Proof", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇬🇧", "Unilever"]],
     "iso": "USA", "v": {"fr": "Boston", "en": "Boston"},
     "adresse": "12 Farnsworth Street",
     "lat": 42.35121, "lon": -71.048797,
     "url": {"fr": "https://www.livingproof.com/", "en": "https://www.livingproof.com/"}},

    # En bourse (Euronext Growth) depuis le 14/07/2026.
    {"id": "leslipfrancais", "n": "Le Slip Français", "cat": "premium", "d": "🇫🇷",
     "proprio": [["🇫🇷", "Le Slip Français SA"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "6 rue de Paradis",
     "lat": 48.874562, "lon": 2.354691,
     "url": {"fr": "https://www.leslipfrancais.fr/", "en": "https://www.leslipfrancais.fr/"}},

    # Rachetée par L'Oréal en 2025.
    {"id": "colorwow", "n": "Color Wow", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇫🇷", "L'Oréal Groupe"]],
     "iso": "USA", "v": {"fr": "Wilton, près de New York", "en": "Wilton, near New York"},
     "adresse": "195 Danbury Road",
     "lat": 41.184821, "lon": -73.42223,
     "url": {"fr": "https://colorwowhair.com/", "en": "https://colorwowhair.com/"}},

    # Division Produits Professionnels de L'Oréal, avec Garnier et Mixa (mêmes coordonnées exprès).
    {"id": "lorealprofessionnel", "n": "L'Oréal Professionnel", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", "L'Oréal Groupe"]],
     "iso": "FRA", "v": {"fr": "Levallois-Perret, près de Paris", "en": "Levallois-Perret, near Paris"},
     "adresse": "30 rue d'Alsace",
     "lat": 48.891366, "lon": 2.296421,
     "url": {"fr": "https://www.lorealprofessionnel.fr/", "en": "https://www.lorealprofessionnel.com/"}},

    {"id": "kerastase", "n": "Kérastase", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", "L'Oréal Groupe"]],
     "iso": "FRA", "v": {"fr": "Levallois-Perret, près de Paris", "en": "Levallois-Perret, near Paris"},
     "adresse": "30 rue d'Alsace",
     "lat": 48.891366, "lon": 2.296421,
     "url": {"fr": "https://www.kerastase.fr/", "en": "https://www.kerastase.com/"}},

    {"id": "labonnebrosse", "n": "La Bonne Brosse", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "Flore des Robert et Pauline Laurent (fondatrices)", "en": "Flore des Robert and Pauline Laurent (founders)"}]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "60 rue Pierre Charron",
     "lat": 48.869459, "lon": 2.303448,
     "url": {"fr": "https://www.labonnebrosse.com/", "en": "https://www.labonnebrosse.com/"}},

    {"id": "masonpearson", "n": "Mason Pearson", "cat": "beaute", "d": "🇬🇧",
     "proprio": [["🇬🇧", "Michael Pearson"]],
     "iso": "GBR", "v": {"fr": "Rainham, près de Londres", "en": "Rainham, near London"},
     "adresse": "7 Easter Park, Ferry Lane South",
     "lat": 51.506382, "lon": 0.180813,
     "url": {"fr": "https://masonpearson.com/", "en": "https://masonpearson.com/"}},

    {"id": "lartisanbrossier", "n": "L'Artisan Brossier", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "Vikim Diffusion (Thomas et Isabelle Villeneuve)", "en": "Vikim Diffusion (Thomas and Isabelle Villeneuve)"}]],
     "iso": "FRA", "v": {"fr": "Plérin, près de Saint-Brieuc", "en": "Plérin, near Saint-Brieuc"},
     "adresse": "15 rue Pierre et Marie Curie",
     "lat": 48.54614, "lon": -2.798865,
     "url": {"fr": "https://lartisanbrossier.com/", "en": "https://lartisanbrossier.com/en"}},

    # Marque de Kenvue, comme Neutrogena (mêmes coordonnées exprès) ; à revérifier si les bureaux bougent.
    {"id": "ogx", "n": "OGX", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇺🇸", "Kimberly-Clark"]],
     "iso": "USA", "v": {"fr": "Summit, près de New York", "en": "Summit, near New York"},
     "adresse": "1 Kenvue Way",
     "lat": 40.709097, "lon": -74.342495,
     "url": {"fr": "https://www.ogxbeauty.fr/", "en": "https://www.ogxbeauty.com/"}},

    {"id": "amika", "n": "amika", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇺🇸", {"fr": "Bansk Group (majoritaire)", "en": "Bansk Group (majority)"}]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "25 Kent Avenue, Brooklyn",
     "lat": 40.722963, "lon": -73.957804,
     "url": {"fr": "https://loveamika.com/", "en": "https://loveamika.com/"}},

    {"id": "wetbrush", "n": "Wet Brush", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇺🇸", "Beauty by Imagination"], ["🇺🇸", "ACON Investments"]],
     "iso": "USA", "v": {"fr": "Hauppauge, près de New York", "en": "Hauppauge, near New York"},
     "adresse": "5 Adams Avenue",
     "lat": 40.822437, "lon": -73.255361,
     "url": {"fr": "https://wetbrush.com/", "en": "https://wetbrush.com/"}},

    # Placée à la mairie du 16e exprès : l'adresse déclarée est peut-être un domicile.
    {"id": "iseelk", "n": "iSeelk", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", "Luxecom Distribution"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "",
     "lat": 48.863643, "lon": 2.276383,
     "url": {"fr": "https://iseelk.com/", "en": "https://iseelk.com/"}},

    {"id": "leonorgreyl", "n": "Leonor Greyl", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "famille Greyl", "en": "Greyl family"}]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "29 rue du Terrage",
     "lat": 48.877587, "lon": 2.362121,
     "url": {"fr": "https://www.leonorgreyl.com/", "en": "https://www.leonorgreyl.com/"}},

    # Marque reprise fin 2023 par Alfaparf Milano ; Alfaparf France est à Clichy depuis 2026 (avant : Gennevilliers).
    {"id": "eugeneperma", "n": "Eugène Perma", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇮🇹", "Alfaparf Milano"], ["🇮🇹", {"fr": "Roberto Franchina (majoritaire)", "en": "Roberto Franchina (majority)"}]],
     "iso": "FRA", "v": {"fr": "Clichy, près de Paris", "en": "Clichy, near Paris"},
     "adresse": "151 boulevard Victor-Hugo",
     "lat": 48.903325, "lon": 2.319497,
     "url": {"fr": "https://fr.eugeneperma-professionnel.com/", "en": "https://en.eugeneperma-professionnel.com/"}},

    {"id": "lauramercier", "n": "Laura Mercier", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇺🇸", "Orveon"], ["🇺🇸", "Advent International"]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "579 Fifth Avenue",
     "lat": 40.756625, "lon": -73.978011,
     "url": {"fr": "https://www.lauramercier.com/", "en": "https://www.lauramercier.com/"}},

    # iFamilySC est cotée ; l'offre d'achat du japonais Marubeni a échoué en novembre 2026.
    {"id": "romand", "n": "rom&nd (Romand, 롬앤)", "cat": "beaute", "d": "🇰🇷",
     "proprio": [["🇰🇷", "iFamilySC"], ["🇰🇷", "Kim Tae-wook", 28.4]],
     "iso": "KOR", "v": {"fr": "Séoul", "en": "Seoul"},
     "adresse": "122 Dongnam-ro, Songpa",
     "lat": 37.4904, "lon": 127.12475,
     "url": {"fr": "https://romandbeauty.com/", "en": "https://romandbeauty.com/"}},

    {"id": "sephoracollection", "n": "Sephora Collection", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", "Sephora"], ["🇫🇷", "LVMH"]],
     "iso": "FRA", "v": {"fr": "Neuilly-sur-Seine, près de Paris", "en": "Neuilly-sur-Seine, near Paris"},
     "adresse": "41 rue Ybry",
     "lat": 48.887598, "lon": 2.259962,
     "url": {"fr": "https://www.sephora.fr/sephora-collection/SEPHO-HubPage.html", "en": "https://www.sephora.com/brand/sephora-collection"}},

    # Même immeuble que SkinCeuticals et CeraVe.
    {"id": "maybelline", "n": "Maybelline New York", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇫🇷", "L'Oréal Groupe"]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "10 Hudson Yards",
     "lat": 40.752686, "lon": -74.001546,
     "url": {"fr": "https://www.maybelline.fr/", "en": "https://www.maybelline.com/"}},

    {"id": "natashadenona", "n": "Natasha Denona", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["", "Natasha Denona"]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "39 East 30th Street",
     "lat": 40.745047, "lon": -73.983759,
     "url": {"fr": "https://natashadenona.com/", "en": "https://natashadenona.com/"}},

    # Position : Plumeria House, la boutique de la marque devant l'immeuble Better Way.
    {"id": "mistine", "n": "Mistine", "cat": "beaute", "d": "🇹🇭",
     "proprio": [["🇹🇭", "Better Way (Thailand)"]],
     "iso": "THA", "v": {"fr": "Bangkok", "en": "Bangkok"},
     "adresse": "Ramkhamhaeng Road, Saphan Sung",
     "lat": 13.792049, "lon": 100.703074,
     "url": {"fr": "https://mistinecosmetics.com/", "en": "https://mistinecosmetics.com/"}},

    {"id": "violettefr", "n": "VIOLETTE_FR", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇫🇷", "Violette Serrat"], ["", {"fr": "investisseurs", "en": "investors"}]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "55 Washington Street, Brooklyn",
     "lat": 40.702858, "lon": -73.989079,
     "url": {"fr": "https://www.violettefr.com/fr-fr", "en": "https://www.violettefr.com/"}},

    # Le site ne dit que « Paris » : point à la mairie du 7e arrondissement, sans adresse.
    {"id": "jod", "n": "JOD", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", "Olivia Bordeaux-Groult"], ["", {"fr": "investisseurs", "en": "investors"}]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "",
     "lat": 48.856866, "lon": 2.320044,
     "url": {"fr": "https://jodcosmetics.com/", "en": "https://jodcosmetics.com/"}},

    {"id": "charlottetilbury", "n": "Charlotte Tilbury", "cat": "beaute", "d": "🇬🇧",
     "proprio": [["🇪🇸", "Puig", 85], ["🇬🇧", "Charlotte Tilbury"]],
     "iso": "GBR", "v": {"fr": "Londres", "en": "London"},
     "adresse": "8 Surrey Street",
     "lat": 51.512015, "lon": -0.115493,
     "url": {"fr": "https://www.charlottetilbury.com/fr", "en": "https://www.charlottetilbury.com/uk"}},

    # Fabricant de maquillage de Guangzhou, qui vend aussi sous sa marque. Position : quartier de Nanling.
    {"id": "sheeneffect", "n": "SheenEffect", "cat": "beaute", "d": "🇨🇳",
     "proprio": [["🇨🇳", "Guangzhou Sheeneffect Technology"]],
     "iso": "CHN", "v": {"fr": "Guangzhou", "en": "Guangzhou"},
     "adresse": "Nanling, Baiyun",
     "lat": 23.277387, "lon": 113.291234,
     "url": {"fr": "https://www.sheeneffect.net/", "en": "https://www.sheeneffect.net/"}},

    {"id": "skintific", "n": "Skintific", "cat": "beaute", "d": "🇨🇳",
     "proprio": [["🇨🇳", "Fimedia"]],
     "iso": "CHN", "v": {"fr": "Guangzhou", "en": "Guangzhou"},
     "adresse": "393 Linjiang Avenue, Tiande Plaza",
     "lat": 23.116706, "lon": 113.326811,
     "url": {"fr": "https://fr.skintific.com/", "en": "https://skintific.com/"}},

    {"id": "jlobeauty", "n": "JLo Beauty", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇺🇸", "Jennifer Lopez"], ["🇺🇸", "Guthy-Renker"]],
     "iso": "USA", "v": {"fr": "El Segundo, près de Los Angeles", "en": "El Segundo, near Los Angeles"},
     "adresse": "100 North Pacific Coast Highway",
     "lat": 33.91696, "lon": -118.395391,
     "url": {"fr": "https://jlobeauty.com/", "en": "https://jlobeauty.com/"}},

    {"id": "abouttone", "n": "About Tone (어바웃톤)", "cat": "beaute", "d": "🇰🇷",
     "proprio": [["🇰🇷", "BBIA"], ["🇰🇷", {"fr": "Soulbrain Holdings (majoritaire)", "en": "Soulbrain Holdings (majority)"}]],
     "iso": "KOR", "v": {"fr": "Incheon, près de Séoul", "en": "Incheon, near Seoul"},
     "adresse": "165 Convensia-daero, Posco Tower Songdo",
     "lat": 37.389394, "lon": 126.644228,
     "url": {"fr": "https://about-tone.com/", "en": "https://about-tone.com/"}},

    {"id": "numbuzin", "n": "numbuzin (넘버즈인)", "cat": "beaute", "d": "🇰🇷",
     "proprio": [["🇰🇷", "Benow"], ["🇰🇷", "Lee Il-joo", 33.8], ["🇰🇷", "Kim Dae-young", 33.1]],
     "iso": "KOR", "v": {"fr": "Séoul", "en": "Seoul"},
     "adresse": "411 Seocho-daero, GT Tower",
     "lat": 37.498063, "lon": 127.025944,
     "url": {"fr": "https://numbuzin.com/", "en": "https://numbuzin.com/"}},

    # Reprise en 2023 par ses créanciers après la faillite de Forma Brands.
    {"id": "morphe", "n": "Morphe", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇺🇸", "Forma Brands"], ["🇺🇸", "Jefferies"], ["🇺🇸", "Cerberus"]],
     "iso": "USA", "v": {"fr": "Los Angeles", "en": "Los Angeles"},
     "adresse": "10303 Norris Avenue, Pacoima",
     "lat": 34.257211, "lon": -118.40312,
     "url": {"fr": "https://www.morphe.com/", "en": "https://www.morphe.com/"}},

    {"id": "painted", "n": "Painted", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇺🇸", "James Charles"]],
     "iso": "USA", "v": {"fr": "Los Angeles", "en": "Los Angeles"},
     "adresse": "16030 Ventura Boulevard, Encino",
     "lat": 34.1562, "lon": -118.4829,
     "url": {"fr": "https://painted.co/fr-eu", "en": "https://painted.co/"}},

    # Même entreprise et même immeuble que numbuzin.
    {"id": "knock", "n": "Knock Bodycare", "cat": "beaute", "d": "🇰🇷",
     "proprio": [["🇰🇷", "Benow"], ["🇰🇷", "Lee Il-joo", 33.8], ["🇰🇷", "Kim Dae-young", 33.1]],
     "iso": "KOR", "v": {"fr": "Séoul", "en": "Seoul"},
     "adresse": "411 Seocho-daero, GT Tower",
     "lat": 37.498063, "lon": 127.025944,
     "url": {"fr": "https://us.knockofficial.com/", "en": "https://us.knockofficial.com/"}},

    {"id": "nyx", "n": "NYX Professional Makeup", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇫🇷", "L'Oréal Groupe"]],
     "iso": "USA", "v": {"fr": "El Segundo, près de Los Angeles", "en": "El Segundo, near Los Angeles"},
     "adresse": "888 North Douglas Street",
     "lat": 33.930271, "lon": -118.383053,
     "url": {"fr": "https://www.nyxcosmetics.fr/", "en": "https://www.nyxcosmetics.com/"}},

    {"id": "moira", "n": "Moira Cosmetics", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇺🇸", {"fr": "Christine Ko (fondatrice)", "en": "Christine Ko (founder)"}]],
     "iso": "USA", "v": {"fr": "Commerce, près de Los Angeles", "en": "Commerce, near Los Angeles"},
     "adresse": "6316 Chalet Drive",
     "lat": 33.973804, "lon": -118.1359,
     "url": {"fr": "https://www.moirabeauty.com/", "en": "https://www.moirabeauty.com/"}},

    {"id": "wonderskin", "n": "Wonderskin", "cat": "beaute", "d": "🇬🇧",
     "proprio": [["", {"fr": "ses fondateurs, dont Michael Malinsky", "en": "its founders, including Michael Malinsky"}], ["🇺🇸", {"fr": "Insight Partners (minoritaire)", "en": "Insight Partners (minority)"}]],
     "iso": "GBR", "v": {"fr": "Londres", "en": "London"},
     "adresse": "Vox Studios, 1-45 Durham Street",
     "lat": 51.486244, "lon": -0.118901,
     "url": {"fr": "https://eu.wonderskin.com/", "en": "https://wonderskin.com/"}},

    {"id": "artdeco", "n": "Artdeco", "cat": "beaute", "d": "🇩🇪",
     "proprio": [["🇮🇹", {"fr": "Sodalis (majoritaire)", "en": "Sodalis (majority)"}]],
     "iso": "DEU", "v": {"fr": "Karlsfeld, près de Munich", "en": "Karlsfeld, near Munich"},
     "adresse": "Gaußstraße 13",
     "lat": 48.2217, "lon": 11.48204,
     "url": {"fr": "https://artdeco.com/fr-fr", "en": "https://artdeco.com/"}},

    {"id": "catrice", "n": "Catrice", "cat": "beaute", "d": "🇩🇪",
     "proprio": [["🇩🇪", "cosnova"], ["🇩🇪", {"fr": "Christina Oster-Daum et Javier González", "en": "Christina Oster-Daum and Javier González"}]],
     "iso": "DEU", "v": {"fr": "Sulzbach, près de Francfort", "en": "Sulzbach, near Frankfurt"},
     "adresse": "Am Limespark 2",
     "lat": 50.12883, "lon": 8.519603,
     "url": {"fr": "https://www.catrice.eu/fr-fr", "en": "https://www.catrice.eu/"}},

    {"id": "yslbeauty", "n": "Yves Saint Laurent Beauty", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", "L'Oréal Groupe"]],
     "iso": "FRA", "v": {"fr": "Levallois-Perret, près de Paris", "en": "Levallois-Perret, near Paris"},
     "adresse": "30 rue d'Alsace",
     "lat": 48.891366, "lon": 2.296421,
     "url": {"fr": "https://www.yslbeauty.fr/", "en": "https://www.yslbeautyus.com/"}},

    {"id": "haruharuwonder", "n": "Haruharu Wonder", "cat": "beaute", "d": "🇰🇷",
     "proprio": [["🇰🇷", "DFS Company"]],
     "iso": "KOR", "v": {"fr": "Séoul", "en": "Seoul"},
     "adresse": "89 Seongsuil-ro",
     "lat": 37.548385, "lon": 127.050765,
     "url": {"fr": "https://haruharuwonder.com/", "en": "https://haruharuwonder.com/"}},

    {"id": "moonshine", "n": "Moonshine", "cat": "beaute", "d": "🇧🇪",
     "proprio": [["🇫🇷", {"fr": "Jordan Rondelli (fondateur)", "en": "Jordan Rondelli (founder)"}]],
     "iso": "BEL", "v": {"fr": "Anderlecht, à Bruxelles", "en": "Anderlecht, in Brussels"},
     "adresse": "61 rue du Sel",
     "lat": 50.832986, "lon": 4.321396,
     "url": {"fr": "https://moon-shine.fr/", "en": "https://moon-shine.fr/"}},

    {"id": "aromazone", "n": "Aroma-Zone", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇨🇭", {"fr": "Partners Group (majoritaire)", "en": "Partners Group (majority)"}], ["🇫🇷", {"fr": "Eurazeo (minoritaire)", "en": "Eurazeo (minority)"}], ["🇫🇷", {"fr": "famille Vausselin (minoritaire)", "en": "Vausselin family (minority)"}]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "25 rue de l'École-de-Médecine",
     "lat": 48.85156, "lon": 2.33997,
     "url": {"fr": "https://www.aroma-zone.com/", "en": "https://www.aroma-zone.com/"}},

    {"id": "thewhitecompany", "n": "The White Company", "cat": "premium", "d": "🇬🇧",
     "proprio": [["🇬🇧", {"fr": "Chrissie Rucker et Nick Wheeler", "en": "Chrissie Rucker and Nick Wheeler"}]],
     "iso": "GBR", "v": {"fr": "Londres", "en": "London"},
     "adresse": "2 Television Centre, 101 Wood Lane",
     "lat": 51.510715, "lon": -0.225867,
     "url": {"fr": "https://www.thewhitecompany.com/", "en": "https://www.thewhitecompany.com/"}},

    {"id": "voluspa", "n": "Voluspa", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇺🇸", {"fr": "Traci et Troy Arntsen (fondateurs)", "en": "Traci and Troy Arntsen (founders)"}]],
     "iso": "USA", "v": {"fr": "Irvine, près de Los Angeles", "en": "Irvine, near Los Angeles"},
     "adresse": "2900 McCabe Way",
     "lat": 33.678488, "lon": -117.843982,
     "url": {"fr": "https://voluspa.com/", "en": "https://voluspa.com/"}},

    {"id": "skandinavisk", "n": "Skandinavisk", "cat": "beaute", "d": "🇩🇰",
     "proprio": [["", {"fr": "Shaun Russell (majoritaire)", "en": "Shaun Russell (majority)"}]],
     "iso": "DNK", "v": {"fr": "Copenhague", "en": "Copenhagen"},
     "adresse": "Ny Vestergade 7B",
     "lat": 55.674025, "lon": 12.575913,
     "url": {"fr": "https://www.skandinavisk.com/en-fr", "en": "https://www.skandinavisk.com/"}},

    {"id": "svr", "n": "SVR", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", "Didier Tabary"]],
     "iso": "FRA", "v": {"fr": "Le Plessis-Pâté, près de Paris", "en": "Le Plessis-Pâté, near Paris"},
     "adresse": "2 rue de la Mare à Blot",
     "lat": 48.604073, "lon": 2.35279,
     "url": {"fr": "https://fr.svr.com/", "en": "https://us.svr.com/"}},

    {"id": "franckprovost", "n": "Franck Provost", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", "Provalliance"], ["🇧🇪", {"fr": "Core Equity (majoritaire)", "en": "Core Equity (majority)"}], ["🇫🇷", {"fr": "famille Provost (minoritaire)", "en": "Provost family (minority)"}]],
     "iso": "FRA", "v": {"fr": "Neuilly-sur-Seine, près de Paris", "en": "Neuilly-sur-Seine, near Paris"},
     "adresse": "104 avenue Charles de Gaulle",
     "lat": 48.882459, "lon": 2.268794,
     "url": {"fr": "https://www.franckprovost.com/", "en": "https://www.franckprovost.com/"}},

    # Siège donné par kering.com.
    {"id": "alexandermcqueen", "n": "Alexander McQueen", "cat": "luxe", "d": "🇬🇧",
     "proprio": KERING,
     "iso": "GBR", "v": {"fr": "Londres", "en": "London"},
     "adresse": "1-7 Aylesbury Street",
     "lat": 51.523523, "lon": -0.103017,
     "url": {"fr": "https://www.alexandermcqueen.com/fr-fr", "en": "https://www.alexandermcqueen.com/en-gb"}},

    # Demandée sous le nom « Arancia ». Adresse donnée par arencia.co.kr ; actionnaires non publiés.
    {"id": "arencia", "n": "Arencia (아렌시아)", "cat": "beaute", "d": "🇰🇷",
     "proprio": [["🇰🇷", "Arencia Inc."]],
     "iso": "KOR", "v": {"fr": "Séoul", "en": "Seoul"},
     "adresse": "20 Eonju-ro 133-gil, Gangnam-gu",
     "lat": 37.51632, "lon": 127.0335,
     "url": {"fr": "https://arencia.com/", "en": "https://arencia.com/"}},

    # Les deux fondateurs ont 100 % de l'entreprise à eux deux (presse, octobre 2025).
    {"id": "anua", "n": "Anua (아누아)", "cat": "beaute", "d": "🇰🇷",
     "proprio": [["🇰🇷", "The Founders"], ["🇰🇷", {"fr": "Lee Seon-hyeong et Lee Chang-ju (fondateurs)", "en": "Lee Seon-hyeong and Lee Chang-ju (founders)"}]],
     "iso": "KOR", "v": {"fr": "Séoul", "en": "Seoul"},
     "adresse": "521 Teheran-ro, Parnas Tower",
     "lat": 37.509482, "lon": 127.061264,
     "url": {"fr": "https://anua.com/", "en": "https://anua.com/"}},

    # Cosmétiques coréens, mais entreprise allemande (mentions légales de yepoda.de).
    {"id": "yepoda", "n": "Yepoda", "cat": "beaute", "d": "🇰🇷",
     "proprio": [["🇩🇪", {"fr": "Sander van Bladel et Veronika Strotmann (fondateurs, majoritaires)", "en": "Sander van Bladel and Veronika Strotmann (founders, majority)"}], ["🇧🇪", {"fr": "Verlinvest (minoritaire)", "en": "Verlinvest (minority)"}]],
     "iso": "DEU", "v": {"fr": "Berlin", "en": "Berlin"},
     "adresse": "Schwedter Straße 36A",
     "lat": 52.537774, "lon": 13.406543,
     "url": {"fr": "https://yepoda.fr/", "en": "https://yepoda.com/"}},

    # Part au 31/03/2026 (rapport trimestriel d'Amorepacific Holdings).
    {"id": "cosrx", "n": "COSRX (코스알엑스)", "cat": "beaute", "d": "🇰🇷",
     "proprio": [["🇰🇷", "Amorepacific", 90.3], ["🇰🇷", "Amorepacific Holdings"]],
     "iso": "KOR", "v": {"fr": "Séoul", "en": "Seoul"},
     "adresse": "231 Teheran-ro, Centerfield West Tower",
     "lat": 37.50292, "lon": 127.041335,
     "url": {"fr": "https://www.cosrx.com/", "en": "https://www.cosrx.com/"}},

    # Adresse donnée par comme-des-garcons.com ; parts non publiées.
    {"id": "commedesgarcons", "n": "Comme des Garçons", "cat": "luxe", "d": "🇯🇵",
     "proprio": [["🇯🇵", {"fr": "Rei Kawakubo (fondatrice et présidente)", "en": "Rei Kawakubo (founder and president)"}]],
     "iso": "JPN", "v": {"fr": "Tokyo", "en": "Tokyo"},
     "adresse": "5-11-5 Minami-Aoyama",
     "lat": 35.661888, "lon": 139.71199,
     "url": {"fr": "https://www.comme-des-garcons.com/", "en": "https://www.comme-des-garcons.com/"}},

    # A racheté les 49 % de LVMH en janvier 2025. Siège : Companies House.
    {"id": "stellamccartney", "n": "Stella McCartney", "cat": "luxe", "d": "🇬🇧",
     "proprio": [["🇬🇧", {"fr": "Stella McCartney (fondatrice)", "en": "Stella McCartney (founder)"}]],
     "iso": "GBR", "v": {"fr": "Londres", "en": "London"},
     "adresse": "3 Olaf Street",
     "lat": 51.509946, "lon": -0.217716,
     "url": {"fr": "https://www.stellamccartney.com/fr/fr/", "en": "https://www.stellamccartney.com/gb/en/"}},

    {"id": "delvaux", "n": "Delvaux", "cat": "luxe", "d": "🇧🇪",
     "proprio": [["🇨🇭", "Richemont"]],
     "iso": "BEL", "v": {"fr": "Bruxelles", "en": "Brussels"},
     "adresse": "7 boulevard Louis Schmidt",
     "lat": 50.826369, "lon": 4.398999,
     "url": {"fr": "https://www.delvaux.com/fr", "en": "https://www.delvaux.com/en"}},

    # Le site officiel ne donne que la ville : point au centre de Monasterevin.
    {"id": "arancrafts", "n": "Aran Crafts", "cat": "premium", "d": "🇮🇪",
     "proprio": [["🇮🇪", {"fr": "famille Cullen", "en": "Cullen family"}]],
     "iso": "IRL", "v": {"fr": "Monasterevin, près de Kildare", "en": "Monasterevin, near Kildare"},
     "adresse": "",
     "lat": 53.138251, "lon": -7.062916,
     "url": {"fr": "https://arancrafts.com/", "en": "https://arancrafts.com/"}},

    # Adresse donnée par glossier.com ; parts des actionnaires non publiées.
    {"id": "glossier", "n": "Glossier", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇺🇸", {"fr": "Emily Weiss (fondatrice)", "en": "Emily Weiss (founder)"}], ["🇺🇸", {"fr": "fonds d'investissement (Sequoia Capital, Lone Pine Capital, Thrive Capital…)", "en": "investment funds (Sequoia Capital, Lone Pine Capital, Thrive Capital…)"}]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "233 Spring Street",
     "lat": 40.725709, "lon": -74.004837,
     "url": {"fr": "https://www.glossier.com/", "en": "https://www.glossier.com/"}},

    # Adresse donnée par les conditions d'utilisation de hourglasscosmetics.com.
    {"id": "hourglass", "n": "Hourglass", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇬🇧", "Unilever"]],
     "iso": "USA", "v": {"fr": "Los Angeles", "en": "Los Angeles"},
     "adresse": "1241 Electric Avenue, Venice",
     "lat": 33.991886, "lon": -118.46901,
     "url": {"fr": "https://www.hourglasscosmetics.com/", "en": "https://www.hourglasscosmetics.com/"}},

    # La marque propre (bain, corps, bougies, trousses), pas les magasins : précision d'Antonin.
    # La chaîne a été rachetée par Ulta Beauty en juillet 2025.
    {"id": "spacenk", "n": "Space NK", "cat": "beaute", "d": "🇬🇧",
     "proprio": [["🇬🇧", {"fr": "les magasins Space NK", "en": "the Space NK stores"}], ["🇺🇸", "Ulta Beauty"]],
     "iso": "GBR", "v": {"fr": "Londres", "en": "London"},
     "adresse": "Shropshire House, 11-20 Capper Street",
     "lat": 51.522519, "lon": -0.135157,
     "url": {"fr": "https://www.spacenk.com/uk/brands/s/space-nk", "en": "https://www.spacenk.com/uk/brands/s/space-nk"}},

    # Même siège que Revlon, passé à ses anciens créanciers en 2023.
    {"id": "elizabetharden", "n": "Elizabeth Arden", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇺🇸", "Revlon"], ["🇺🇸", {"fr": "ses anciens créanciers (Glendon Capital, King Street, Oak Hill Advisors…)", "en": "its former lenders (Glendon Capital, King Street, Oak Hill Advisors…)"}]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "55 Water Street",
     "lat": 40.703226, "lon": -74.009067,
     "url": {"fr": "https://www.elizabetharden.com/", "en": "https://www.elizabetharden.com/"}},

    # Même immeuble qu'Elizabeth Arden, qui lui appartient.
    {"id": "revlon", "n": "Revlon", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇺🇸", {"fr": "ses anciens créanciers (Glendon Capital, King Street, Oak Hill Advisors…)", "en": "its former lenders (Glendon Capital, King Street, Oak Hill Advisors…)"}]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "55 Water Street",
     "lat": 40.703226, "lon": -74.009067,
     "url": {"fr": "https://www.revlon.com/", "en": "https://www.revlon.com/"}},

    # Adresse d'annuaires.
    {"id": "timberland", "n": "Timberland", "cat": "pleinair", "d": "🇺🇸",
     "proprio": [["🇺🇸", "VF Corporation"]],
     "iso": "USA", "v": {"fr": "Stratham, près de Boston", "en": "Stratham, near Boston"},
     "adresse": "200 Domain Drive",
     "lat": 42.974807, "lon": -70.898037,
     "url": {"fr": "https://www.timberland.fr/", "en": "https://www.timberland.com/"}},

    # Adresse d'annuaires (le site n'en donne pas).
    {"id": "patrickta", "n": "Patrick Ta", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇺🇸", {"fr": "Patrick Ta, Rima Minasyan et Avo Minasyan (fondateurs, majoritaires)", "en": "Patrick Ta, Rima Minasyan and Avo Minasyan (founders, majority)"}], ["🇺🇸", {"fr": "Stride Consumer Partners (minoritaire)", "en": "Stride Consumer Partners (minority)"}]],
     "iso": "USA", "v": {"fr": "Los Angeles", "en": "Los Angeles"},
     "adresse": "8560 West Sunset Boulevard, West Hollywood",
     "lat": 34.093028, "lon": -118.378051,
     "url": {"fr": "https://patrickta.com/", "en": "https://patrickta.com/"}},

    # Vente à l'étude (octobre 2026), rien de signé trouvé. Bureaux d'après LinkedIn ; point dans la rue.
    {"id": "farmrio", "n": "Farm Rio", "cat": "premium", "d": "🇧🇷",
     "proprio": [["🇧🇷", "Azzas 2154"]],
     "iso": "BRA", "v": {"fr": "Rio de Janeiro", "en": "Rio de Janeiro"},
     "adresse": "Rua General Bruce, 551",
     "lat": -22.894897, "lon": -43.221706,
     "url": {"fr": "https://farmrio.com/", "en": "https://farmrio.com/"}},

    # Adresse donnée par onesizebeauty.com.
    {"id": "onesize", "n": "ONE/SIZE by Patrick Starrr", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇺🇸", "Luxury Brand Partners"]],
     "iso": "USA", "v": {"fr": "Miami", "en": "Miami"},
     "adresse": "3800 NE 1st Avenue",
     "lat": 25.811956, "lon": -80.193532,
     "url": {"fr": "https://www.onesizebeauty.com/", "en": "https://www.onesizebeauty.com/"}},

    # Bureaux donnés par elizabethscarlett.com (siège légal : Potters Bar) ; parts de 25 à 50 % chacun, Companies House.
    {"id": "elizabethscarlett", "n": "Elizabeth Scarlett", "cat": "premium", "d": "🇬🇧",
     "proprio": [["🇬🇧", {"fr": "Elizabeth Scarlett Petrides (fondatrice)", "en": "Elizabeth Scarlett Petrides (founder)"}], ["🇬🇧", "Alexander Petrides"], ["🇬🇧", "Mishpocha Properties"]],
     "iso": "GBR", "v": {"fr": "Brookmans Park, près de Londres", "en": "Brookmans Park, near London"},
     "adresse": "The Transmitting House, Great North Road",
     "lat": 51.728938, "lon": -0.177468,
     "url": {"fr": "https://www.elizabethscarlett.com/en-eu", "en": "https://www.elizabethscarlett.com/"}},

    # Parts de 25 à 50 % chacune, Companies House.
    {"id": "refy", "n": "Refy", "cat": "beaute", "d": "🇬🇧",
     "proprio": [["🇬🇧", {"fr": "Jenna Meek et Jess Hunt (fondatrices)", "en": "Jenna Meek and Jess Hunt (founders)"}]],
     "iso": "GBR", "v": {"fr": "Manchester", "en": "Manchester"},
     "adresse": "128 Fairfield Street",
     "lat": 53.475408, "lon": -2.220426,
     "url": {"fr": "https://refybeauty.com/", "en": "https://refybeauty.com/"}},

    # Adresse donnée par tower28beauty.com ; parts non publiées.
    {"id": "tower28", "n": "Tower 28", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇺🇸", {"fr": "Amy Liu (fondatrice)", "en": "Amy Liu (founder)"}], ["🇺🇸", "Prelude Growth Partners"]],
     "iso": "USA", "v": {"fr": "Santa Monica, près de Los Angeles", "en": "Santa Monica, near Los Angeles"},
     "adresse": "2633 Lincoln Boulevard",
     "lat": 34.006551, "lon": -118.47467,
     "url": {"fr": "https://www.tower28beauty.com/", "en": "https://www.tower28beauty.com/"}},

    # Société absorbée par Puig France (janvier 2026) : même adresse que Rabanne et Jean Paul Gaultier.
    {"id": "ninaricci", "n": "Nina Ricci", "cat": "luxe", "d": "🇫🇷",
     "proprio": [["🇪🇸", "Puig"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "65-67 avenue des Champs-Élysées",
     "lat": 48.870505, "lon": 2.304197,
     "url": {"fr": "https://www.ninaricci.com/fr-fr", "en": "https://www.ninaricci.com/"}},

    # Siège du groupe Beaumanoir, comme Bonobo.
    {"id": "cachecache", "n": "Cache Cache", "cat": "economique", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "Groupe Beaumanoir", "en": "Beaumanoir Group"}]],
     "iso": "FRA", "v": {"fr": "Saint-Malo", "en": "Saint-Malo"},
     "adresse": "10 impasse du Grand Jardin",
     "lat": 48.627735, "lon": -1.98763,
     "url": {"fr": "https://www.cache-cache.fr/", "en": "https://www.cache-cache.fr/"}},

    # Née à Houston ; adresse new-yorkaise donnée par drunkelephant.com (bureaux de Shiseido).
    {"id": "drunkelephant", "n": "Drunk Elephant", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇯🇵", "Shiseido"]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "390 Madison Avenue",
     "lat": 40.75582, "lon": -73.977757,
     "url": {"fr": "https://www.drunkelephant.com/", "en": "https://www.drunkelephant.com/"}},

    # Née en France, turque depuis 1997 ; parts publiées par la société (12/2026).
    {"id": "lcwaikiki", "n": "LC Waikiki", "cat": "economique", "d": "🇫🇷",
     "proprio": [["🇹🇷", {"fr": "famille Küçük", "en": "Küçük family"}, 47.5],
                 ["🇹🇷", {"fr": "famille Dizdar", "en": "Dizdar family"}, 35],
                 ["🇹🇷", {"fr": "famille Kısacık", "en": "Kısacık family"}, 7.2]],
     "iso": "TUR", "v": {"fr": "Istanbul", "en": "Istanbul"},
     "adresse": "Gülbahar Caddesi 41, Bağcılar",
     "lat": 41.038704, "lon": 28.811831,
     "url": {"fr": "https://www.lcw.com/", "en": "https://www.lcw.com/"}},

    # Marque américaine gérée par THG Beauty : siège de THG, près de l'aéroport de Manchester.
    {"id": "perriconemd", "n": "Perricone MD", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇬🇧", "THG"]],
     "iso": "GBR", "v": {"fr": "Manchester", "en": "Manchester"},
     "adresse": "Icon 1, 7-9 Sunbank Lane",
     "lat": 53.356319, "lon": -2.294752,
     "url": {"fr": "https://www.perriconemd.co.uk/", "en": "https://www.perriconemd.com/"}},

    # D'inspiration brésilienne, mais née et installée à Londres (bureaux donnés par le site). Brantly : 25 à 50 %, Companies House.
    {"id": "frescobolcarioca", "n": "Frescobol Carioca", "cat": "premium", "d": "🇬🇧",
     "proprio": [["🇬🇧", {"fr": "Harry Brantly (fondateur)", "en": "Harry Brantly (founder)"}], ["🇬🇧", "YFM Equity Partners"]],
     "iso": "GBR", "v": {"fr": "Londres", "en": "London"},
     "adresse": "Westbourne Studios, 242 Acklam Road",
     "lat": 51.521306, "lon": -0.202666,
     "url": {"fr": "https://www.frescobolcarioca.com/", "en": "https://www.frescobolcarioca.com/"}},

    # Née à Rio ; adresse donnée par carnan.com.br.
    {"id": "carnan", "n": "Carnan", "cat": "premium", "d": "🇧🇷",
     "proprio": [["🇧🇷", {"fr": "Paulo Henrique Carneiro et Breno Fernandes (fondateurs)", "en": "Paulo Henrique Carneiro and Breno Fernandes (founders)"}]],
     "iso": "BRA", "v": {"fr": "São Paulo", "en": "São Paulo"},
     "adresse": "Rua Cônego Eugênio Leite 932",
     "lat": -23.561065, "lon": -46.682537,
     "url": {"fr": "https://carnan.com.br/", "en": "https://carnan.com.br/"}},

    # Née à Rio ; entièrement à Shoulder depuis fin 2025, adresse donnée par haightglobal.com.
    {"id": "haight", "n": "Haight", "cat": "premium", "d": "🇧🇷",
     "proprio": [["🇧🇷", "Shoulder"]],
     "iso": "BRA", "v": {"fr": "São Paulo", "en": "São Paulo"},
     "adresse": "Rua Anhaia 411",
     "lat": -23.526559, "lon": -46.643822,
     "url": {"fr": "https://www.haightglobal.com/en/collections", "en": "https://www.haightglobal.com/en/collections"}},

    # Point placé dans la rue : numéro absent d'OpenStreetMap.
    {"id": "lennyniemeyer", "n": "Lenny Niemeyer", "cat": "premium", "d": "🇧🇷",
     "proprio": [["🇧🇷", {"fr": "famille Niemeyer", "en": "Niemeyer family"}]],
     "iso": "BRA", "v": {"fr": "Rio de Janeiro", "en": "Rio de Janeiro"},
     "adresse": "Rua Major Fonseca 21",
     "lat": -22.898287, "lon": -43.229239,
     "url": {"fr": "https://www.lennyniemeyer.com.br/", "en": "https://www.lennyniemeyer.com.br/"}},

    # Succession disputée depuis 2020 : pas de parts affichées.
    {"id": "pierrecardin", "n": "Pierre Cardin", "cat": "luxe", "d": "🇫🇷",
     "proprio": [["", {"fr": "les héritiers de Pierre Cardin (succession disputée)", "en": "Pierre Cardin’s heirs (disputed estate)"}]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "59 rue du Faubourg Saint-Honoré",
     "lat": 48.871173, "lon": 2.315964,
     "url": {"fr": "https://pierrecardin.com/", "en": "https://pierrecardin.com/"}},

    # Rachetée en 2025 ; atelier de Bologne (siège légal à Modène).
    {"id": "laperla", "n": "La Perla", "cat": "luxe", "d": "🇮🇹",
     "proprio": [["🇺🇸", "Peter Kern (Luxury Holding)"]],
     "iso": "ITA", "v": {"fr": "Bologne", "en": "Bologna"},
     "adresse": "Via Enrico Mattei 10",
     "lat": 44.494681, "lon": 11.39677,
     "url": {"fr": "https://www.laperla.com/", "en": "https://www.laperla.com/"}},

    # Relancée par l'arrière-petite-fille du fondateur, qui préside la société ; parts non publiées.
    {"id": "godet", "n": "Parfums Godet", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "famille Godet", "en": "Godet family"}]],
     "iso": "FRA", "v": {"fr": "Saint-Paul-de-Vence", "en": "Saint-Paul-de-Vence"},
     "adresse": "98 rue Grande",
     "lat": 43.695347, "lon": 7.123097,
     "url": {"fr": "https://parfumsgodet.com/", "en": "https://parfumsgodet.com/en"}},

    # Adresse de la boutique, donnée par le site ; le siège légal, ailleurs dans le 7e, peut être un domicile.
    {"id": "stephaniedebruijn", "n": "Stéphanie de Bruijn", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["", {"fr": "Stéphanie de Bruijn (fondatrice)", "en": "Stéphanie de Bruijn (founder)"}]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "52 rue de l'Université",
     "lat": 48.85806, "lon": 2.327218,
     "url": {"fr": "https://www.stephaniedebruijn.com/", "en": "https://www.stephaniedebruijn.com/en"}},

    # Plus de siège propre depuis la faillite de 2025 : placée chez son propriétaire, comme Roxy et Juicy Couture.
    {"id": "forever21", "n": "Forever 21", "cat": "fastfashion", "d": "🇺🇸",
     "proprio": [["🇺🇸", "Authentic Brands Group"]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "1411 Broadway",
     "lat": 40.754211, "lon": -73.987565,
     "url": {"fr": "https://www.forever21.com/", "en": "https://www.forever21.com/"}},

    # Née à Paris ; adresse du site officiel : Centric Brands, qui exploite la marque sous licence.
    {"id": "herveleger", "n": "Hervé Léger", "cat": "luxe", "d": "🇫🇷",
     "proprio": [["🇺🇸", "Authentic Brands Group"]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "350 5th Avenue (Empire State Building)",
     "lat": 40.748442, "lon": -73.985659,
     "url": {"fr": "https://herveleger.com/", "en": "https://herveleger.com/"}},

    # Siège donné par le site ; Belgrano = Compagnie Chargeurs Invest, renommée en octobre 2026 (75 % ou plus).
    {"id": "cambridgesatchel", "n": "Cambridge Satchel", "cat": "premium", "d": "🇬🇧",
     "proprio": [["🇫🇷", {"fr": "Belgrano (ex-Chargeurs)", "en": "Belgrano (formerly Chargeurs)"}]],
     "iso": "GBR", "v": {"fr": "Londres", "en": "London"},
     "adresse": "1A Avery Row",
     "lat": 51.512409, "lon": -0.145253,
     "url": {"fr": "https://eu.cambridgesatchel.com/", "en": "https://www.cambridgesatchel.com/"}},

    # Siège donné par le site. Rachetée à Tivoli en juillet 2025.
    {"id": "smythson", "n": "Smythson", "cat": "luxe", "d": "🇬🇧",
     "proprio": [["🇬🇧", "Oakley Capital"]],
     "iso": "GBR", "v": {"fr": "Londres", "en": "London"},
     "adresse": "257a Pavilion Road",
     "lat": 51.493104, "lon": -0.15857,
     "url": {"fr": "https://www.smythson.com/", "en": "https://www.smythson.com/"}},

    # Siège donné par le site. Présidée par Richard Nguyen Van Nuoï, fondée par Meggi Partouche Junier ; actionnaires non publiés.
    {"id": "skinoffice", "n": "Skin Office Paris", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["", {"fr": "non communiqué", "en": "not disclosed"}]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "39 rue Sainte-Croix de la Bretonnerie",
     "lat": 48.858773, "lon": 2.354201,
     "url": {"fr": "https://www.skinofficeparis.com/", "en": "https://www.skinofficeparis.com/"}},

    # Respire Holding préside la société depuis août 2026, à la place de la fondatrice Justine Hutteau.
    {"id": "respire", "n": "Respire", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "Respire Holding (actionnaires non communiqués)", "en": "Respire Holding (shareholders not disclosed)"}]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "24 rue Louis Blanc",
     "lat": 48.880598, "lon": 2.366228,
     "url": {"fr": "https://respire.co/", "en": "https://respire.co/"}},

    # Bureaux de Starlinke vus dans ses offres d'emploi ; l'adresse légale (Qianhai) est une domiciliation.
    {"id": "vivaia", "n": "Vivaia", "cat": "premium", "d": "🇨🇳",
     "proprio": [["🇨🇳", "Starlinke"]],
     "iso": "CHN", "v": {"fr": "Shenzhen", "en": "Shenzhen"},
     "adresse": "CCIC Building, Nanshan",
     "lat": 22.538957, "lon": 113.951548,
     "url": {"fr": "https://www.vivaia.com/", "en": "https://www.vivaia.com/"}},

    # Adresse donnée par le site, point au code postal. 75 % ou plus à la fondatrice, Companies House.
    {"id": "hollandcooper", "n": "Holland Cooper", "cat": "premium", "d": "🇬🇧",
     "proprio": [["🇬🇧", {"fr": "Jade Holland Cooper (fondatrice)", "en": "Jade Holland Cooper (founder)"}]],
     "iso": "GBR", "v": {"fr": "Cheltenham", "en": "Cheltenham"},
     "adresse": "The Barlands, London Road",
     "lat": 51.880439, "lon": -2.034099,
     "url": {"fr": "https://www.hollandcooper.com/", "en": "https://www.hollandcooper.com/"}},

    # Le site confirme Byron Bay ; la rue vient d'annuaires d'entreprises.
    {"id": "zuluandzephyr", "n": "Zulu & Zephyr", "cat": "premium", "d": "🇦🇺",
     "proprio": [["🇦🇺", {"fr": "Candice et Karla Rose (fondatrices)", "en": "Candice and Karla Rose (founders)"}]],
     "iso": "AUS", "v": {"fr": "Byron Bay", "en": "Byron Bay"},
     "adresse": "11 Banksia Drive",
     "lat": -28.634883, "lon": 153.585618,
     "url": {"fr": "https://us.zuluandzephyr.com/", "en": "https://us.zuluandzephyr.com/"}},

    # Vendue par Gildan (Hanes) le 26 octobre 2026 à BBFIT Investments, société liée à BB Retail Capital.
    {"id": "bonds", "n": "Bonds", "cat": "economique", "d": "🇦🇺",
     "proprio": [["🇦🇺", "Brett Blundy (BB Retail Capital)"]],
     "iso": "AUS", "v": {"fr": "Melbourne", "en": "Melbourne"},
     "adresse": "115 Cotham Road, Kew",
     "lat": -37.807699, "lon": 145.039434,
     "url": {"fr": "https://www.bonds.com.au/", "en": "https://www.bonds.com.au/"}},

    # Atelier familial à Kyiv, adresse non publiée ; point au showroom annoncé par le site. Ne pas utiliser
    # l'adresse légale (rue Honoré-de-Balzac) : sans doute un logement.
    {"id": "leonchenko", "n": "Leonchenko", "cat": "premium", "d": "🇺🇦",
     "proprio": [["🇺🇦", {"fr": "famille Leonchenko", "en": "Leonchenko family"}]],
     "iso": "UKR", "v": {"fr": "Kyiv", "en": "Kyiv"},
     "adresse": "44 Olesia Honchara Street",
     "lat": 50.450681, "lon": 30.50399,
     "url": {"fr": "https://leonchenko.com.ua/", "en": "https://leonchenko.com.ua/en/"}},

    {"id": "goyard", "n": "Goyard", "cat": "luxe", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "famille Signoles", "en": "Signoles family"}]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "16 place Vendôme",
     "lat": 48.86731, "lon": 2.330294,
     "url": {"fr": "https://www.goyard.com/eu_fr/", "en": "https://www.goyard.com/"}},

    # 83 % achetés par L'Occitane en 2021 ; rachat du reste prévu entre 2026 et 2028.
    {"id": "soldejaneiro", "n": "Sol de Janeiro", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇱🇺", {"fr": "Groupe L'Occitane", "en": "L'Occitane Group"}]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "60 East 42nd Street",
     "lat": 40.752108, "lon": -73.978746,
     "url": {"fr": "https://soldejaneiro.com/", "en": "https://soldejaneiro.com/"}},

    # Rachat par Unilever cité par des annuaires, jamais confirmé.
    {"id": "sundayriley", "n": "Sunday Riley", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇺🇸", {"fr": "Sunday Riley (fondatrice)", "en": "Sunday Riley (founder)"}]],
     "iso": "USA", "v": {"fr": "Houston", "en": "Houston"},
     "adresse": "4444 Westheimer Road",
     "lat": 29.743518, "lon": -95.453098,
     "url": {"fr": "https://sundayriley.com/", "en": "https://sundayriley.com/"}},

    # Registre danois : Hesselager 50 à 67 %, Lotko 25 %.
    {"id": "rains", "n": "Rains", "cat": "premium", "d": "🇩🇰",
     "proprio": [["🇩🇰", {"fr": "Daniel Brix Hesselager (cofondateur, majoritaire)", "en": "Daniel Brix Hesselager (co-founder, majority)"}],
                 ["🇩🇰", {"fr": "Philip Lotko (cofondateur)", "en": "Philip Lotko (co-founder)"}]],
     "iso": "DNK", "v": {"fr": "Aarhus", "en": "Aarhus"},
     "adresse": "Ib Spang Olsens Gade 12",
     "lat": 56.216767, "lon": 10.148986,
     "url": {"fr": "https://rains.com/", "en": "https://rains.com/"}},

    # Siège social à Weymouth ; création et site web à Londres. Vente étudiée depuis 2025 (Rothschild) : propriétaires à revoir.
    {"id": "newlook", "n": "New Look", "cat": "economique", "d": "🇬🇧",
     "proprio": [["🇬🇧", "Alcentra"], ["🇿🇦", "Brait"]],
     "iso": "GBR", "v": {"fr": "Weymouth", "en": "Weymouth"},
     "adresse": "New Look House, Mercery Road",
     "lat": 50.633643, "lon": -2.460716,
     "url": {"fr": "https://www.newlook.com/uk", "en": "https://www.newlook.com/uk"}},

    # Même maison et même siège que Nivea.
    {"id": "eucerin", "n": "Eucerin", "cat": "beaute", "d": "🇩🇪",
     "proprio": [["🇩🇪", "Beiersdorf"], ["🇩🇪", {"fr": "famille Herz (majoritaire)", "en": "Herz family (majority)"}]],
     "iso": "DEU", "v": {"fr": "Hambourg", "en": "Hamburg"},
     "adresse": "Beiersdorfstraße 1-9",
     "lat": 53.582879, "lon": 9.95877,
     "url": {"fr": "https://www.eucerin.fr/", "en": "https://www.eucerin.co.uk/"}},

    # Société PLMB ; parts non publiées.
    {"id": "mahoganycachemire", "n": "Mahogany Cachemire", "cat": "premium", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "Vanessa Romain (fondatrice)", "en": "Vanessa Romain (founder)"}]],
     "iso": "FRA", "v": {"fr": "Angers", "en": "Angers"},
     "adresse": "32 rue des Prévoyants de l'Avenir",
     "lat": 47.454661, "lon": -0.564039,
     "url": {"fr": "https://www.mahogany-cachemire.fr/", "en": "https://www.mahogany-cashmere.com/"}},

    # Marque de Lidl, sans site à elle : point au siège de Lidl, lien vers ses produits.
    {"id": "cien", "n": "Cien", "cat": "beaute", "d": "🇩🇪",
     "proprio": [["🇩🇪", "Lidl"], ["🇩🇪", {"fr": "Groupe Schwarz", "en": "Schwarz Group"}]],
     "iso": "DEU", "v": {"fr": "Neckarsulm", "en": "Neckarsulm"},
     "adresse": "Stiftsbergstraße 1",
     "lat": 49.183494, "lon": 9.236749,
     "url": {"fr": "https://www.lidl.fr/q/search?q=cien", "en": "https://www.lidl.co.uk/q/search?q=cien"}},

    # Adresse des mentions légales (Parfétique SAS). La boutique connue est au
    # 4 rue de Castiglione. François Hénin préside ; parts non publiées.
    {"id": "jovoy", "n": "Jovoy", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "François Hénin (dirigeant)", "en": "François Hénin (head of the company)"}]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "2 rue Villaret-de-Joyeuse",
     "lat": 48.876231, "lon": 2.289484,
     "url": {"fr": "https://www.jovoyparis.com/", "en": "https://www.jovoyparis.com/en/"}},

    # Pas de siège propre : bureaux de Luxottica à Milan.
    {"id": "rayban", "n": "Ray-Ban", "cat": "premium", "d": "🇺🇸",
     "proprio": [["🇫🇷", "EssilorLuxottica"]],
     "iso": "ITA", "v": {"fr": "Milan", "en": "Milan"},
     "adresse": "Piazzale Luigi Cadorna 3",
     "lat": 45.467314, "lon": 9.177494,
     "url": {"fr": "https://www.ray-ban.com/france", "en": "https://www.ray-ban.com/"}},

    # Équipes Eastpak à Anvers (The Link, bureaux de VF Europe). VF étudie une
    # vente de ses marques de sacs : à suivre.
    {"id": "eastpak", "n": "Eastpak", "cat": "premium", "d": "🇺🇸",
     "proprio": [["🇺🇸", "VF Corporation"]],
     "iso": "BEL", "v": {"fr": "Anvers", "en": "Antwerp"},
     "adresse": "Posthofbrug 2-4, Berchem",
     "lat": 51.192784, "lon": 4.436882,
     "url": {"fr": "https://www.eastpak.com/fr-fr", "en": "https://www.eastpak.com/"}},

    # 51 % / 49 % : chiffres de 2016, rien de plus récent trouvé.
    {"id": "isabelmarant", "n": "Isabel Marant", "cat": "luxe", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "Montefiore Investment (majoritaire)", "en": "Montefiore Investment (majority)"}], ["🇫🇷", {"fr": "Isabel Marant et ses associées", "en": "Isabel Marant and her partners"}]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "50 rue Croix-des-Petits-Champs",
     "lat": 48.865073, "lon": 2.340824,
     "url": {"fr": "https://isabelmarant.com/", "en": "https://isabelmarant.com/en"}},

    # Skincycles Limited, siège au registre britannique (le site affiche encore un
    # ancien code postal). Alice Henshaw : 75 % ou plus.
    {"id": "skincycles", "n": "SkinCycles", "cat": "beaute", "d": "🇬🇧",
     "proprio": [["🇳🇿", {"fr": "Alice Henshaw (fondatrice)", "en": "Alice Henshaw (founder)"}]],
     "iso": "GBR", "v": {"fr": "Londres", "en": "London"},
     "adresse": "106 Harley Street",
     "lat": 51.521393, "lon": -0.147744,
     "url": {"fr": "https://www.skincycles.com/", "en": "https://www.skincycles.com/"}},

    # Uncover Skincare B.V. ; adresse « Headquarters » du site.
    {"id": "jetskeultee", "n": "Dr. Jetske Ultee", "cat": "beaute", "d": "🇳🇱",
     "proprio": [["🇳🇱", {"fr": "Jetske Ultee (fondatrice)", "en": "Jetske Ultee (founder)"}]],
     "iso": "NLD", "v": {"fr": "Rotterdam", "en": "Rotterdam"},
     "adresse": "Koningin Emmaplein 7",
     "lat": 51.909973, "lon": 4.475676,
     "url": {"fr": "https://www.dr-jetskeultee.com/", "en": "https://www.dr-jetskeultee.com/"}},

    # Point à l'adresse de contact du site (la clinique). Le siège légal est à la
    # campagne, dans le Kent, peut-être un logement : ne pas l'utiliser.
    {"id": "drsams", "n": "Dr Sam's", "cat": "beaute", "d": "🇬🇧",
     "proprio": [["🇬🇧", {"fr": "Sam Bunting (fondatrice)", "en": "Sam Bunting (founder)"}]],
     "iso": "GBR", "v": {"fr": "Londres", "en": "London"},
     "adresse": "41 Harley Street",
     "lat": 51.518307, "lon": -0.146957,
     "url": {"fr": "https://drsambunting.com/en-eu", "en": "https://drsambunting.com/"}},

    # Même maison et même adresse que Laura Mercier.
    {"id": "bareminerals", "n": "bareMinerals", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇺🇸", "Orveon"], ["🇺🇸", "Advent International"]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "579 Fifth Avenue",
     "lat": 40.756625, "lon": -73.978011,
     "url": {"fr": "https://www.bareminerals.com/", "en": "https://www.bareminerals.com/"}},

    # Adresse des mentions légales.
    {"id": "schiaparelli", "n": "Schiaparelli", "cat": "luxe", "d": "🇫🇷",
     "proprio": [["🇮🇹", "Diego Della Valle"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "21 place Vendôme",
     "lat": 48.868196, "lon": 2.329495,
     "url": {"fr": "https://www.schiaparelli.com/fr", "en": "https://www.schiaparelli.com/en"}},

    # Siège de MM Styles d'après le registre (Tofler) ; point au 18A dans OpenStreetMap.
    {"id": "manishmalhotra", "n": "Manish Malhotra", "cat": "luxe", "d": "🇮🇳",
     "proprio": [["🇮🇳", {"fr": "Manish Malhotra (majoritaire)", "en": "Manish Malhotra (majority)"}], ["🇮🇳", {"fr": "Reliance (famille Ambani)", "en": "Reliance (Ambani family)"}, 40]],
     "iso": "IND", "v": {"fr": "Mumbai", "en": "Mumbai"},
     "adresse": "18A Gurunanak Road, Bandra West",
     "lat": 19.058035, "lon": 72.838636,
     "url": {"fr": "https://manishmalhotra.in/", "en": "https://manishmalhotra.in/"}},

    # Siège d'après le registre (Tofler) ; point dans la rue. 51 % : annonce d'avril 2022.
    {"id": "abujani", "n": "Abu Jani Sandeep Khosla", "cat": "luxe", "d": "🇮🇳",
     "proprio": [["🇮🇳", {"fr": "Reliance (famille Ambani)", "en": "Reliance (Ambani family)"}, 51], ["🇮🇳", {"fr": "Abu Jani et Sandeep Khosla", "en": "Abu Jani and Sandeep Khosla"}]],
     "iso": "IND", "v": {"fr": "Mumbai", "en": "Mumbai"},
     "adresse": "Ghanshyam Industrial Estate, Veera Desai Road, Andheri West",
     "lat": 19.13614, "lon": 72.837566,
     "url": {"fr": "https://www.abujanisandeepkhosla.com/", "en": "https://www.abujanisandeepkhosla.com/"}},

    # Marque de Reliance Retail, sans siège propre connu : siège légal de Reliance Retail. Le site azorte.ajio.com refuse l'accès depuis la France : lien vers la marque sur AJIO.
    {"id": "azorte", "n": "Azorte", "cat": "fastfashion", "d": "🇮🇳",
     "proprio": [["🇮🇳", {"fr": "Reliance (famille Ambani)", "en": "Reliance (Ambani family)"}]],
     "iso": "IND", "v": {"fr": "Mumbai", "en": "Mumbai"},
     "adresse": "Court House, Lokmanya Tilak Marg, Dhobi Talao",
     "lat": 18.943416, "lon": 72.829013,
     "url": {"fr": "https://www.ajio.com/search/?text=azorte", "en": "https://www.ajio.com/search/?text=azorte"}},

    # Siège légal affiché sur le site. Ex-Future Group.
    {"id": "coverstory", "n": "Cover Story", "cat": "fastfashion", "d": "🇮🇳",
     "proprio": [["🇮🇳", {"fr": "Reliance (famille Ambani)", "en": "Reliance (Ambani family)"}]],
     "iso": "IND", "v": {"fr": "New Delhi", "en": "New Delhi"},
     "adresse": "A-69, Okhla Industrial Area Phase II",
     "lat": 28.536614, "lon": 77.27562,
     "url": {"fr": "https://coverstory.co.in/", "en": "https://coverstory.co.in/"}},

    # Boutique en ligne. Bureaux à Bangalore d'après LinkedIn ; siège légal de Reliance Retail à Mumbai. Point au quartier.
    {"id": "ajio", "n": "AJIO", "cat": "economique", "d": "🇮🇳",
     "proprio": [["🇮🇳", {"fr": "Reliance (famille Ambani)", "en": "Reliance (Ambani family)"}]],
     "iso": "IND", "v": {"fr": "Bangalore", "en": "Bengaluru"},
     "adresse": "BTM Layout",
     "lat": 12.919, "lon": 77.611291,
     "url": {"fr": "https://www.ajio.com/", "en": "https://www.ajio.com/"}},

    # Transformation en société Sabyasachi India Limited annoncée en août 2026, toujours environ 51 % pour ABFRL.
    {"id": "sabyasachi", "n": "Sabyasachi", "cat": "luxe", "d": "🇮🇳",
     "proprio": [["🇮🇳", "Aditya Birla Fashion and Retail", 51], ["🇮🇳", "Sabyasachi Mukherjee", 49]],
     "iso": "IND", "v": {"fr": "Kolkata", "en": "Kolkata"},
     "adresse": "80/2 Topsia Road South",
     "lat": 22.53951, "lon": 88.378832,
     "url": {"fr": "https://www.sabyasachi.com/", "en": "https://www.sabyasachi.com/"}},

    # Siège historique à Trivero (rapport annuel). Part de Monterubello au 6 mars 2026.
    {"id": "zegna", "n": "Ermenegildo Zegna", "cat": "luxe", "d": "🇮🇹",
     "proprio": [["🇮🇹", {"fr": "famille Zegna", "en": "Zegna family"}, 56.9], ["🇸🇬", "Temasek", 10]],
     "iso": "ITA", "v": {"fr": "Trivero, près de Biella", "en": "Trivero, near Biella"},
     "adresse": "Viale Roma 99/100",
     "lat": 45.669007, "lon": 8.161088,
     "url": {"fr": "https://www.zegna.com/fr-fr/", "en": "https://www.zegna.com/"}},

    # Authentic possède la marque, Catalyst Brands l'exploite. Adresse de Wikipédia (c'est aussi une boutique).
    {"id": "brooksbrothers", "n": "Brooks Brothers", "cat": "premium", "d": "🇺🇸",
     "proprio": [["🇺🇸", "Authentic Brands Group"], ["🇺🇸", {"fr": "Catalyst Brands (exploitant)", "en": "Catalyst Brands (operator)"}]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "1180 Madison Avenue",
     "lat": 40.78128, "lon": -73.958689,
     "url": {"fr": "https://www.brooksbrothers.eu/fr-fr/", "en": "https://www.brooksbrothers.com/"}},

    # Ferragamo Finanziaria : 54,28 % du capital (rapport de gouvernance 2025).
    {"id": "ferragamo", "n": "Ferragamo", "cat": "luxe", "d": "🇮🇹",
     "proprio": [["🇮🇹", {"fr": "famille Ferragamo", "en": "Ferragamo family"}, 54.3]],
     "iso": "ITA", "v": {"fr": "Florence", "en": "Florence"},
     "adresse": "Palazzo Spini Feroni, Via Tornabuoni 2",
     "lat": 43.769697, "lon": 11.251017,
     "url": {"fr": "https://www.ferragamo.com/shop/fra/fr", "en": "https://www.ferragamo.com/shop/us/en"}},

    # Née en France en 1952. Casa Moncler, siège depuis octobre 2025. Double R : 18,2 % au 30 juin 2026 ; LVMH est actionnaire de Double R, pas de Moncler directement.
    {"id": "moncler", "n": "Moncler", "cat": "luxe", "d": "🇫🇷",
     "proprio": [["🇮🇹", {"fr": "Remo Ruffini (Double R)", "en": "Remo Ruffini (Double R)"}, 18.2]],
     "iso": "ITA", "v": {"fr": "Milan", "en": "Milan"},
     "adresse": "Casa Moncler, Viale Ortles 38",
     "lat": 45.438101, "lon": 9.204354,
     "url": {"fr": "https://www.moncler.com/fr-fr/", "en": "https://www.moncler.com/"}},

    # Retirée de la Bourse en 2024.
    {"id": "tods", "n": "Tod's", "cat": "luxe", "d": "🇮🇹",
     "proprio": [["🇮🇹", {"fr": "famille Della Valle", "en": "Della Valle family"}, 54], ["🇺🇸", "L Catterton", 36], ["🇫🇷", "LVMH", 10]],
     "iso": "ITA", "v": {"fr": "Sant'Elpidio a Mare, près de Fermo", "en": "Sant'Elpidio a Mare, near Fermo"},
     "adresse": "Via Filippo Della Valle 1",
     "lat": 43.269009, "lon": 13.658538,
     "url": {"fr": "https://www.tods.com/fr-fr/home/", "en": "https://www.tods.com/"}},

    # Société Dernamaria, adresse affichée sur le site ; parts exactes non publiées. Numéro 169 absent d'OpenStreetMap : point dans la zone industrielle de la rue.
    {"id": "ermannoscervino", "n": "Ermanno Scervino", "cat": "luxe", "d": "🇮🇹",
     "proprio": [["🇮🇹", "Toni Scervino"]],
     "iso": "ITA", "v": {"fr": "Bagno a Ripoli, près de Florence", "en": "Bagno a Ripoli, near Florence"},
     "adresse": "Via di Tizzano 169",
     "lat": 43.7065, "lon": 11.3045,
     "url": {"fr": "https://ermannoscervino.com/", "en": "https://ermannoscervino.com/"}},

    # Siège historique à Liverpool ; siège légal à Londres (23 Old Bond Street, une boutique) depuis octobre 2026.
    {"id": "boodles", "n": "Boodles", "cat": "joaillerie", "d": "🇬🇧",
     "proprio": [["🇬🇧", {"fr": "famille Wainwright", "en": "Wainwright family"}]],
     "iso": "GBR", "v": {"fr": "Liverpool", "en": "Liverpool"},
     "adresse": "Boodles House, 35 Lord Street",
     "lat": 53.405458, "lon": -2.98844,
     "url": {"fr": "https://www.boodles.com/", "en": "https://www.boodles.com/"}},

    # Mentions légales : C.I.R., Olivier Blondeau président ; parts non publiées.
    {"id": "trudon", "n": "Trudon", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "C.I.R. (dirigée par Olivier Blondeau)", "en": "C.I.R. (headed by Olivier Blondeau)"}]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "23 rue d'Anjou",
     "lat": 48.870962, "lon": 2.321448,
     "url": {"fr": "https://trudon.com/eu_fr/", "en": "https://trudon.com/eu_en/"}},

    # Siège légal affiché sur le site ; adresse partagée avec d'autres sociétés (sans doute une domiciliation). Parts non publiées.
    {"id": "focusskincare", "n": "Focus Skincare", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "Léonard Mazzara (fondateur)", "en": "Léonard Mazzara (founder)"}]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "40 rue Alexandre Dumas",
     "lat": 48.853611, "lon": 2.393233,
     "url": {"fr": "https://www.focusskincare.fr/", "en": "https://www.focusskincare.fr/"}},

    # Rue tirée d'un annuaire (Hornsgatan 15) ; d'autres donnent Kocksgatan 52 ou Fiskargatan 8, même quartier.
    {"id": "byredo", "n": "Byredo", "cat": "beaute", "d": "🇸🇪",
     "proprio": [["🇪🇸", "Puig"]],
     "iso": "SWE", "v": {"fr": "Stockholm", "en": "Stockholm"},
     "adresse": "Hornsgatan 15",
     "lat": 59.31897, "lon": 18.068569,
     "url": {"fr": "https://www.byredo.com/eu_fr", "en": "https://www.byredo.com/"}},

    # Société Les Salons du Palais Royal Shiseido.
    {"id": "sergelutens", "n": "Serge Lutens", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇯🇵", "Shiseido"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "25 rue de Valois",
     "lat": 48.864914, "lon": 2.338619,
     "url": {"fr": "https://sergelutens.fr/", "en": "https://sergelutens.com/"}},

    # Née à Paris ; siège légal à Chartres (site de Puig), d'après les mentions légales.
    {"id": "artisanparfumeur", "n": "L'Artisan Parfumeur", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇪🇸", "Puig"]],
     "iso": "FRA", "v": {"fr": "Chartres", "en": "Chartres"},
     "adresse": "1 rue Charles Tellier",
     "lat": 48.433434, "lon": 1.5131,
     "url": {"fr": "https://www.artisanparfumeur.com/fr/fr/", "en": "https://www.artisanparfumeur.com/"}},

    # Fondée par Pierre Montale. Société CLD (Création Luxe Design), actionnaires non publiés.
    {"id": "mancera", "n": "Mancera", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "Création Luxe Design (actionnaires non communiqués)", "en": "Création Luxe Design (shareholders not disclosed)"}]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "68 rue Pierre Charron",
     "lat": 48.869961, "lon": 2.304415,
     "url": {"fr": "https://www.manceraparfums.com/fr/", "en": "https://www.manceraparfums.com/en/"}},

    # Adresse de la politique de confidentialité du site (Carolina Herrera Ltd).
    {"id": "carolinaherrera", "n": "Carolina Herrera", "cat": "luxe", "d": "🇺🇸",
     "proprio": [["🇪🇸", "Puig"]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "501 Seventh Avenue",
     "lat": 40.753016, "lon": -73.988927,
     "url": {"fr": "https://www.carolinaherrera.com/fr/fr", "en": "https://www.carolinaherrera.com/us/en"}},

    # Siège légal affiché sur le site ; point sur l'immeuble du Business Park le plus proche de la position donnée par une agence. Séparée de Huda Beauty en 2025 ; parts non publiées officiellement.
    {"id": "kayali", "n": "Kayali", "cat": "beaute", "d": "🇦🇪",
     "proprio": [["🇺🇸", "General Atlantic"], ["🇺🇸", {"fr": "Mona Kattan (fondatrice)", "en": "Mona Kattan (founder)"}]],
     "iso": "ARE", "v": {"fr": "Dubaï", "en": "Dubai"},
     "adresse": "Business Park, Building A1, Dubai South",
     "lat": 24.909754, "lon": 55.118044,
     "url": {"fr": "https://kayali.com/", "en": "https://kayali.com/"}},

    # Siège légal affiché sur le site. Puig majoritaire depuis 2018.
    {"id": "driesvannoten", "n": "Dries Van Noten", "cat": "luxe", "d": "🇧🇪",
     "proprio": [["🇪🇸", {"fr": "Puig (majoritaire)", "en": "Puig (majority)"}], ["🇧🇪", {"fr": "Dries Van Noten (minoritaire)", "en": "Dries Van Noten (minority)"}]],
     "iso": "BEL", "v": {"fr": "Anvers", "en": "Antwerp"},
     "adresse": "Godefriduskaai 36",
     "lat": 51.227875, "lon": 4.408648,
     "url": {"fr": "https://www.driesvannoten.com/", "en": "https://www.driesvannoten.com/"}},

    # Le site ne dit que « Dubaï » ; quartier Business Bay d'après un annuaire : point au milieu du quartier.
    {"id": "emiratespride", "n": "Emirates Pride", "cat": "beaute", "d": "🇦🇪",
     "proprio": [["🇦🇪", {"fr": "Mohammed Ibrahim (fondateur)", "en": "Mohammed Ibrahim (founder)"}]],
     "iso": "ARE", "v": {"fr": "Dubaï", "en": "Dubai"},
     "adresse": "Business Bay",
     "lat": 25.179456, "lon": 55.268371,
     "url": {"fr": "https://emiratespride.com/", "en": "https://emiratespride.com/"}},

    # Mentions légales de bykilian.fr : ELCO SAS (Estée Lauder France), même immeuble que Darphin.
    {"id": "kilian", "n": "Kilian Paris", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇺🇸", "The Estée Lauder Companies"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "48 rue Cambon",
     "lat": 48.868962, "lon": 2.328356,
     "url": {"fr": "https://www.bykilian.fr/", "en": "https://www.bykilian.com/"}},

    # Siège d'après le registre.
    {"id": "franciskurkdjian", "n": "Maison Francis Kurkdjian", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", "LVMH"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "35 boulevard des Capucines",
     "lat": 48.869947, "lon": 2.329862,
     "url": {"fr": "https://www.franciskurkdjian.com/eu-fr", "en": "https://www.franciskurkdjian.com/"}},

    # Marque de Création Réalisation Marketing Paris (conditions du site) ; actionnaires non publiés.
    {"id": "alexandrej", "n": "Alexandre.J", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "Création Réalisation Marketing Paris (actionnaires non communiqués)", "en": "Création Réalisation Marketing Paris (shareholders not disclosed)"}]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "32 avenue de l'Opéra",
     "lat": 48.868325, "lon": 2.333515,
     "url": {"fr": "https://www.alexandre-j.com/", "en": "https://www.alexandre-j.com/"}},

    # Siège social des mentions légales (immeuble de bureaux, sans doute une domiciliation).
    {"id": "coelia", "n": "Coelia", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "Billel Fathallah (fondateur)", "en": "Billel Fathallah (founder)"}]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "59 rue de Ponthieu",
     "lat": 48.872152, "lon": 2.304933,
     "url": {"fr": "https://coeliaparfums.com/", "en": "https://coeliaparfums.com/en"}},

    # Siège des conditions de vente du site (maison installée là depuis 2023) ; le registre donne 14 rue Royale, siège de L'Oréal.
    {"id": "mugler", "n": "Mugler", "cat": "luxe", "d": "🇫🇷",
     "proprio": [["🇫🇷", "L'Oréal Groupe"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "32 rue Notre-Dame-des-Victoires",
     "lat": 48.868275, "lon": 2.341877,
     "url": {"fr": "https://fashion.mugler.com/", "en": "https://fashion.mugler.com/"}},

    # Née à Paris (Sonia Constant) ; les mentions légales donnent Scent Design SA à Genève. Actionnaires non publiés.
    {"id": "ellak", "n": "Ella K", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇨🇭", {"fr": "Scent Design SA (actionnaires non communiqués)", "en": "Scent Design SA (shareholders not disclosed)"}]],
     "iso": "CHE", "v": {"fr": "Genève", "en": "Geneva"},
     "adresse": "3 boulevard des Philosophes",
     "lat": 46.197642, "lon": 6.143786,
     "url": {"fr": "https://www.ellakparfums.com/", "en": "https://www.ellakparfums.com/en"}},

    # Société Le Parfumeur SAS. Levée de 2,5 M€ auprès d'investisseurs privés non nommés.
    {"id": "bonparfumeur", "n": "Bon Parfumeur", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "Ludovic Bonneton (fondateur) et investisseurs privés", "en": "Ludovic Bonneton (founder) and private investors"}]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "68 rue du Faubourg Poissonnière",
     "lat": 48.875936, "lon": 2.348547,
     "url": {"fr": "https://www.bonparfumeur.com/", "en": "https://www.bonparfumeur.com/"}},

    # À SUIVRE : Puig doit racheter 75 % (annonce du 27/11/2026, conclusion prévue au 2e trimestre 2027), Julien Sprecher gardant 25 %. Pas encore conclu.
    {"id": "parfumsdemarly", "n": "Parfums de Marly", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇺🇸", {"fr": "Advent International (majoritaire)", "en": "Advent International (majority)"}], ["🇫🇷", {"fr": "Julien Sprecher (fondateur)", "en": "Julien Sprecher (founder)"}]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "17 rue de la Paix",
     "lat": 48.869749, "lon": 2.331523,
     "url": {"fr": "https://parfums-de-marly.com/", "en": "https://parfums-de-marly.com/"}},

    # Adresse d'après Wikipédia ; parts minoritaires de 2024 sans pourcentage publié.
    {"id": "therow", "n": "The Row", "cat": "luxe", "d": "🇺🇸",
     "proprio": [["🇺🇸", {"fr": "Mary-Kate et Ashley Olsen (majoritaires)", "en": "Mary-Kate and Ashley Olsen (majority)"}], ["🇫🇷", {"fr": "familles Wertheimer et Bettencourt Meyers (minoritaires)", "en": "Wertheimer and Bettencourt Meyers families (minority)"}]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "609 Greenwich Street",
     "lat": 40.730077, "lon": -74.008136,
     "url": {"fr": "https://www.therow.com/", "en": "https://www.therow.com/"}},

    # Même adresse que Mixa (L'Oréal). Le site cadum.fr n'existe plus (28/12/2026) : lien vers L'Oréal.
    {"id": "cadum", "n": "Cadum", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", "L'Oréal Groupe"]],
     "iso": "FRA", "v": {"fr": "Levallois-Perret, près de Paris", "en": "Levallois-Perret, near Paris"},
     "adresse": "30 rue d'Alsace",
     "lat": 48.891366, "lon": 2.296421,
     "url": {"fr": "https://www.loreal.com/fr/consumer-products-division/", "en": "https://www.loreal.com/en/consumer-products-division/"}},

    # Société Mononoke ; siège des mentions légales et du registre, aussi la boutique.
    {"id": "louisgabrielnouchi", "n": "Louis Gabriel Nouchi", "cat": "luxe", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "Louis Gabriel Nouchi (fondateur) et Pauline Duval", "en": "Louis Gabriel Nouchi (founder) and Pauline Duval"}]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "4 rue Oberkampf",
     "lat": 48.862723, "lon": 2.367641,
     "url": {"fr": "https://www.louisgabrielnouchi.com/", "en": "https://www.louisgabrielnouchi.com/en"}},

    # Siège des mentions légales et du registre. Levée d'1 M€, investisseurs non nommés.
    {"id": "ateliermateri", "n": "Atelier Materi", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "Véronique Le Bihan (fondatrice) et investisseurs", "en": "Véronique Le Bihan (founder) and investors"}]],
     "iso": "FRA", "v": {"fr": "Bordeaux", "en": "Bordeaux"},
     "adresse": "45 cours de Verdun",
     "lat": 44.850673, "lon": -0.574715,
     "url": {"fr": "https://atelier-materi.com/", "en": "https://atelier-materi.com/"}},

    # Siège des conditions du site et du registre ; présidée par Nichebox UK Limited (rachat 2018).
    {"id": "liquidesimaginaires", "n": "Liquides Imaginaires", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇬🇧", "Nichebox"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "91 rue du Faubourg Saint-Honoré",
     "lat": 48.871856, "lon": 2.312879,
     "url": {"fr": "https://www.liquidesimaginaires.com/", "en": "https://www.liquidesimaginaires.com/"}},

    # Société Les Influenceurs, présidée par Olivier Cresp ; siège des conditions du site et du registre. Parts non publiées.
    {"id": "akro", "n": "Akro", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "Olivier et Anaïs Cresp (fondateurs)", "en": "Olivier and Anaïs Cresp (founders)"}]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "5 rue de Montenotte",
     "lat": 48.877819, "lon": 2.295415,
     "url": {"fr": "https://akrofragrances.com/", "en": "https://akrofragrances.com/"}},

    # Siège affiché sur le site (34 b2) ; point sur le numéro 36, voisin. Parts non publiées.
    {"id": "nobile1942", "n": "Nobile 1942", "cat": "beaute", "d": "🇮🇹",
     "proprio": [["🇮🇹", {"fr": "Massimo Nobile et Stefania Giannino (fondateurs)", "en": "Massimo Nobile and Stefania Giannino (founders)"}]],
     "iso": "ITA", "v": {"fr": "Gênes", "en": "Genoa"},
     "adresse": "Via Evandro Ferri 34",
     "lat": 44.444584, "lon": 8.888965,
     "url": {"fr": "https://www.nobile1942.it/en", "en": "https://www.nobile1942.it/en"}},

    # Mentions légales : Interparfums. Mode arrêtée en 2025, restent les parfums.
    {"id": "rochas", "n": "Rochas", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", "Interparfums"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "10 rue de Solférino",
     "lat": 48.859753, "lon": 2.323033,
     "url": {"fr": "https://www.rochas.com/fr/", "en": "https://www.rochas.com/en"}},

    # Antonin avait écrit « Weekly » : aucune marque suédoise de ce nom, compris comme Weekday. Siège publié par H&M Group.
    {"id": "weekday", "n": "Weekday", "cat": "fastfashion", "d": "🇸🇪",
     "proprio": [["🇸🇪", "H&M Group"]],
     "iso": "SWE", "v": {"fr": "Stockholm", "en": "Stockholm"},
     "adresse": "Åsögatan 115",
     "lat": 59.313339, "lon": 18.074898,
     "url": {"fr": "https://www.weekday.com/fr-fr/", "en": "https://www.weekday.com/"}},

    # Siège des conditions du site ; les trois fondateurs ont chacun 25 à 50 % (Bolagsfakta).
    {"id": "sandqvist", "n": "Sandqvist", "cat": "premium", "d": "🇸🇪",
     "proprio": [["🇸🇪", {"fr": "Anton Sandqvist, Daniel Sandqvist et Sebastian Westin (fondateurs)", "en": "Anton Sandqvist, Daniel Sandqvist and Sebastian Westin (founders)"}]],
     "iso": "SWE", "v": {"fr": "Stockholm", "en": "Stockholm"},
     "adresse": "Mosebacke torg 18",
     "lat": 59.317605, "lon": 18.07488,
     "url": {"fr": "https://www.sandqvist.com/", "en": "https://www.sandqvist.com/"}},

    # Division de Tecnica Group S.p.A. ; siège du pied de page du site.
    {"id": "moonboot", "n": "Moon Boot", "cat": "pleinair", "d": "🇮🇹",
     "proprio": [["🇮🇹", "Tecnica Group"]],
     "iso": "ITA", "v": {"fr": "Giavera del Montello, près de Trévise", "en": "Giavera del Montello, near Treviso"},
     "adresse": "Via Fante d'Italia 56",
     "lat": 45.789595, "lon": 12.179946,
     "url": {"fr": "https://www.moonboot.com/fr-eu", "en": "https://www.moonboot.com/"}},

    # Siège des mentions légales et du registre ; reprise par Création Beauté International le 28/05/2025.
    {"id": "lecouvent", "n": "Le Couvent", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", "Création Beauté International"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "10 rue Singer",
     "lat": 48.855479, "lon": 2.278962,
     "url": {"fr": "https://fr.lecouventparfums.com/", "en": "https://www.lecouventparfums.com/"}},

    # Siège du registre norvégien ; les conditions du site donnent encore Billingstad, adresse de la maison mère.
    {"id": "sprekenhus", "n": "Sprekenhus", "cat": "beaute", "d": "🇳🇴",
     "proprio": [["🇳🇴", "Dermanordic"]],
     "iso": "NOR", "v": {"fr": "Oslo", "en": "Oslo"},
     "adresse": "Oscars gate 32",
     "lat": 59.920744, "lon": 10.724515,
     "url": {"fr": "https://sprekenhus.com/", "en": "https://sprekenhus.com/"}},

    # Quitte Irvine (Californie), fermé entre le 30/09 et le 31/12/2026, pour les bureaux d'Estée Lauder à New York ; mêmes coordonnées que MAC.
    {"id": "toofaced", "n": "Too Faced", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇺🇸", "The Estée Lauder Companies"]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "767 Fifth Avenue",
     "lat": 40.763538, "lon": -73.972252,
     "url": {"fr": "https://www.toofaced.com/", "en": "https://www.toofaced.com/"}},

    # Même site que NYX (siège ouest de L'Oréal USA, depuis 2022 ; avant : Newport Beach).
    {"id": "urbandecay", "n": "Urban Decay", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇫🇷", "L'Oréal Groupe"]],
     "iso": "USA", "v": {"fr": "El Segundo, près de Los Angeles", "en": "El Segundo, near Los Angeles"},
     "adresse": "888 North Douglas Street",
     "lat": 33.930271, "lon": -118.383053,
     "url": {"fr": "https://www.urbandecay.com/", "en": "https://www.urbandecay.com/"}},

    # LVMH a vendu ses 70 % à Dilesh Mehta le 31/07/2026. Adresse de la maison affichée sur le site ; siège juridique encore 24-32 rue Jean Goujon.
    {"id": "patou", "n": "Patou", "cat": "luxe", "d": "🇫🇷",
     "proprio": [["🇬🇧", {"fr": "Dilesh Mehta (Nirvana Investments)", "en": "Dilesh Mehta (Nirvana Investments)"}]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "8 quai du Marché Neuf",
     "lat": 48.854257, "lon": 2.345445,
     "url": {"fr": "https://www.patou.com/", "en": "https://www.patou.com/"}},

    # Parfums (L'Oréal) ; siège des mentions légales du site. La société de couture Loris Azzaro a fermé le 30/06/2025.
    {"id": "azzaro", "n": "Azzaro", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", "L'Oréal Groupe"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "16 place Vendôme",
     "lat": 48.867291, "lon": 2.330291,
     "url": {"fr": "https://www.azzaro.com/fr/parfums", "en": "https://www.azzaro.com/en/fragrances"}},

    # Fabrique et bureaux d'Al Mawaleh (OpenStreetMap) ; le site ne donne qu'une boîte postale à Mascate. L'Oréal minoritaire depuis 2025, part non publiée.
    {"id": "amouage", "n": "Amouage", "cat": "beaute", "d": "🇴🇲",
     "proprio": [["🇴🇲", {"fr": "SABCO (majoritaire)", "en": "SABCO (majority)"}], ["🇫🇷", {"fr": "L'Oréal Groupe (minoritaire)", "en": "L'Oréal Groupe (minority)"}]],
     "iso": "OMN", "v": {"fr": "Mascate", "en": "Muscat"},
     "adresse": "Al Mawaleh",
     "lat": 23.591264, "lon": 58.23804,
     "url": {"fr": "https://amouage.com/en-eu", "en": "https://amouage.com/"}},

    # Même catégorie que Trudon et Voluspa.
    {"id": "yankeecandle", "n": "Yankee Candle", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇺🇸", "Newell Brands"]],
     "iso": "USA", "v": {"fr": "South Deerfield (Massachusetts)", "en": "South Deerfield (Massachusetts)"},
     "adresse": "16 Yankee Candle Way",
     "lat": 42.496338, "lon": -72.612162,
     "url": {"fr": "https://www.yankeecandle.com/", "en": "https://www.yankeecandle.com/"}},

    # Siège des mentions légales. Beiersdorf : voir Nivea.
    {"id": "laprairie", "n": "La Prairie", "cat": "beaute", "d": "🇨🇭",
     "proprio": [["🇩🇪", "Beiersdorf"], ["🇩🇪", {"fr": "famille Herz (majoritaire)", "en": "Herz family (majority)"}]],
     "iso": "CHE", "v": {"fr": "Zurich", "en": "Zurich"},
     "adresse": "Bellerivestrasse 36",
     "lat": 47.357516, "lon": 8.549631,
     "url": {"fr": "https://www.laprairie.com/fr-fr", "en": "https://www.laprairie.com/en-int"}},

    # Établissement d'ELCO (Estée Lauder France) à l'enseigne Frédéric Malle, ouvert au registre.
    {"id": "fredericmalle", "n": "Frédéric Malle", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇺🇸", "The Estée Lauder Companies"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "21 rue du Mont Thabor",
     "lat": 48.866475, "lon": 2.326015,
     "url": {"fr": "https://www.fredericmalle.com/", "en": "https://www.fredericmalle.com/"}},

    # Cotée sans actionnaire majoritaire (règle d'Antonin : nom de la société). Numéro absent d'OpenStreetMap : point sur un bâtiment du site de Limited Parkway.
    {"id": "victoriassecret", "n": "Victoria's Secret", "cat": "economique", "d": "🇺🇸",
     "proprio": [["🇺🇸", "Victoria's Secret & Co."]],
     "iso": "USA", "v": {"fr": "Reynoldsburg, près de Columbus", "en": "Reynoldsburg, near Columbus"},
     "adresse": "4 Limited Parkway East",
     "lat": 39.984017, "lon": -82.770347,
     "url": {"fr": "https://fr.victoriassecret.com/fr/", "en": "https://www.victoriassecret.com/"}},

    # Siège « Maison Vivier » depuis octobre 2025 ; la société mère juridique est celle de Tod's (Italie).
    {"id": "rogervivier", "n": "Roger Vivier", "cat": "luxe", "d": "🇫🇷",
     "proprio": [["🇮🇹", "Tod's"], ["🇮🇹", {"fr": "famille Della Valle (majoritaire)", "en": "Della Valle family (majority)"}]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "98 rue de l'Université",
     "lat": 48.859824, "lon": 2.322308,
     "url": {"fr": "https://www.rogervivier.com/fr-fr/home/", "en": "https://www.rogervivier.com/"}},
    # Même siège que Klorane et Avène (Pierre Fabre Dermo-Cosmétique), affiché sur le site.
    {"id": "ducray", "n": "Ducray", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", "Pierre Fabre"], ["🇫🇷", "Fondation Pierre Fabre"]],
     "iso": "FRA", "v": {"fr": "Lavaur, près de Toulouse", "en": "Lavaur, near Toulouse"},
     "adresse": "Les Cauquillous",
     "lat": 43.724019, "lon": 1.748281,
     "url": {"fr": "https://www.ducray.com/fr-fr", "en": "https://www.ducray.com/"}},

    # Née à Londres ; dirigée par Kao USA. Kao est cotée sans actionnaire majoritaire.
    {"id": "johnfrieda", "n": "John Frieda", "cat": "beaute", "d": "🇬🇧",
     "proprio": [["🇯🇵", "Kao Corporation"]],
     "iso": "USA", "v": {"fr": "Cincinnati", "en": "Cincinnati"},
     "adresse": "2535 Spring Grove Avenue",
     "lat": 39.127958, "lon": -84.536301,
     "url": {"fr": "https://www.johnfrieda.com/fr-fr/accueil/", "en": "https://us.johnfrieda.com/"}},

    # Le fonds Ficus détient 20 % en 2026 et doit devenir majoritaire à terme.
    {"id": "leanature", "n": "Léa Nature", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "famille Kloboukoff (majoritaire)", "en": "Kloboukoff family (majority)"}], ["🇫🇷", {"fr": "fonds de dotation Ficus", "en": "Ficus endowment fund"}, 20]],
     "iso": "FRA", "v": {"fr": "Périgny, près de La Rochelle", "en": "Périgny, near La Rochelle"},
     "adresse": "23 avenue Paul Langevin",
     "lat": 46.162276, "lon": -1.092857,
     "url": {"fr": "https://www.leanature.com/", "en": "https://www.leanature.com/"}},

    # Bureaux de la marque ; la boutique d'origine est au 109 Third Avenue.
    {"id": "kiehls", "n": "Kiehl's", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇫🇷", "L'Oréal Groupe"]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "435 Hudson Street",
     "lat": 40.73051, "lon": -74.007194,
     "url": {"fr": "https://www.kiehls.fr/", "en": "https://www.kiehls.com/"}},

    # Siège au registre des entreprises depuis août 2026 ; le PDF du site (mars 2025) donne encore l'ancien, 65 avenue Kléber.
    {"id": "christianlacroix", "n": "Christian Lacroix", "cat": "luxe", "d": "🇫🇷",
     "proprio": [["🇪🇸", "Sociedad Textil Lonia"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "10 rue de Castiglione",
     "lat": 48.865996, "lon": 2.328236,
     "url": {"fr": "https://www.christian-lacroix.com/", "en": "https://www.christian-lacroix.com/"}},

    # Usine historique et siège ; détenue par la Compagnie financière Costa (descendantes du fondateur).
    {"id": "fragonard", "n": "Fragonard", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "famille Costa", "en": "Costa family"}]],
     "iso": "FRA", "v": {"fr": "Grasse", "en": "Grasse"},
     "adresse": "20 boulevard Fragonard",
     "lat": 43.657494, "lon": 6.922178,
     "url": {"fr": "https://www.fragonard.com/fr-fr/", "en": "https://www.fragonard.com/en-int/"}},

    # Siège des bureaux ; Capri Holdings est cotée, sans actionnaire majoritaire (Versace vendue à Prada en 2025).
    {"id": "michaelkors", "n": "Michael Kors", "cat": "premium", "d": "🇺🇸",
     "proprio": [["🇺🇸", "Capri Holdings"]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "11 West 42nd Street",
     "lat": 40.75428, "lon": -73.981856,
     "url": {"fr": "https://www.michaelkors.fr/", "en": "https://www.michaelkors.com/"}},

    {"id": "boucheron", "n": "Boucheron", "cat": "joaillerie", "d": "🇫🇷",
     "proprio": KERING,
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "26 place Vendôme",
     "lat": 48.867898, "lon": 2.330198,
     "url": {"fr": "https://www.boucheron.com/fr_fr/", "en": "https://www.boucheron.com/"}},

    # Siège affiché sur le site ; point estimé d'après les numéros 99 et 101 de la rue. Actionnaires non publiés.
    {"id": "browns", "n": "Browns", "cat": "joaillerie", "d": "🇿🇦",
     "proprio": [["🇿🇦", {"fr": "famille Brown", "en": "Brown family"}]],
     "iso": "ZAF", "v": {"fr": "Randburg, près de Johannesburg", "en": "Randburg, near Johannesburg"},
     "adresse": "105 Conrad Drive, Blairgowrie",
     "lat": -26.11395, "lon": 28.01885,
     "url": {"fr": "https://brownsjewellers.com/", "en": "https://brownsjewellers.com/"}},

    {"id": "buccellati", "n": "Buccellati", "cat": "joaillerie", "d": "🇮🇹",
     "proprio": [["🇨🇭", "Richemont"]],
     "iso": "ITA", "v": {"fr": "Milan", "en": "Milan"},
     "adresse": "Via Brisa 5",
     "lat": 45.464667, "lon": 9.180271,
     "url": {"fr": "https://www.buccellati.com/fr_fr/", "en": "https://www.buccellati.com/en_us/"}},

    # Née à Beyrouth en 1860, installée à Genève depuis 1983.
    {"id": "chatila", "n": "Chatila", "cat": "joaillerie", "d": "🇱🇧",
     "proprio": [["🇨🇭", {"fr": "famille Chatila", "en": "Chatila family"}]],
     "iso": "CHE", "v": {"fr": "Genève", "en": "Geneva"},
     "adresse": "29 rue du Rhône",
     "lat": 46.204221, "lon": 6.147565,
     "url": {"fr": "https://www.chatila.com/", "en": "https://www.chatila.com/"}},

    {"id": "montblanc", "n": "Montblanc", "cat": "luxe", "d": "🇩🇪",
     "proprio": [["🇨🇭", "Richemont"]],
     "iso": "DEU", "v": {"fr": "Hambourg", "en": "Hamburg"},
     "adresse": "Hellgrundweg 100",
     "lat": 53.594464, "lon": 9.899852,
     "url": {"fr": "https://www.montblanc.com/fr-fr", "en": "https://www.montblanc.com/"}},

    # Adresse des conditions de vente du site (Flintholm House), plus récente que celle de Wikipédia. Fiskars est cotée sans actionnaire majoritaire.
    {"id": "georgjensen", "n": "Georg Jensen", "cat": "joaillerie", "d": "🇩🇰",
     "proprio": [["🇫🇮", "Fiskars Group"]],
     "iso": "DNK", "v": {"fr": "Frederiksberg, près de Copenhague", "en": "Frederiksberg, near Copenhagen"},
     "adresse": "Dirch Passers Allé 76",
     "lat": 55.685144, "lon": 12.501005,
     "url": {"fr": "https://www.georgjensen.com/", "en": "https://www.georgjensen.com/"}},

    {"id": "chopard", "n": "Chopard", "cat": "joaillerie", "d": "🇨🇭",
     "proprio": [["🇨🇭", {"fr": "famille Scheufele", "en": "Scheufele family"}]],
     "iso": "CHE", "v": {"fr": "Meyrin, près de Genève", "en": "Meyrin, near Geneva"},
     "adresse": "Rue de Veyrot 8",
     "lat": 46.226518, "lon": 6.061535,
     "url": {"fr": "https://www.chopard.com/fr-fr", "en": "https://www.chopard.com/en-gb"}},

    # Siège au registre des entreprises depuis janvier 2025 ; l'ancien était au 7 rue de Moussy.
    {"id": "alaia", "n": "Alaïa", "cat": "luxe", "d": "🇫🇷",
     "proprio": [["🇨🇭", "Richemont"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "14 rue Boissy d'Anglas",
     "lat": 48.868586, "lon": 2.321793,
     "url": {"fr": "https://www.maison-alaia.com/fr-fr", "en": "https://www.maison-alaia.com/"}},

    # Même siège et même groupe qu'Urban Outfitters ; née à Wayne, en Pennsylvanie, en 1992.
    {"id": "anthropologie", "n": "Anthropologie", "cat": "premium", "d": "🇺🇸",
     "proprio": [["🇺🇸", "Urban Outfitters, Inc. (URBN)"], ["🇺🇸", "Richard Hayne", 11.8]],
     "iso": "USA", "v": {"fr": "Philadelphie", "en": "Philadelphia"},
     "adresse": "5000 South Broad Street",
     "lat": 39.889979, "lon": -75.17594,
     "url": {"fr": "https://www.anthropologie.com/", "en": "https://www.anthropologie.com/"}},

    # Siège légal et bureaux du groupe, affiché en bas du site ; la boutique principale est à Londres. Groupe coté sans actionnaire majoritaire.
    {"id": "mappinwebb", "n": "Mappin & Webb", "cat": "joaillerie", "d": "🇬🇧",
     "proprio": [["🇬🇧", "Watches of Switzerland Group PLC"]],
     "iso": "GBR", "v": {"fr": "Leicester", "en": "Leicester"},
     "adresse": "Aurum House, 2 Elland Road",
     "lat": 52.632129, "lon": -1.208988,
     "url": {"fr": "https://www.mappinandwebb.com/", "en": "https://www.mappinandwebb.com/"}},

    # Vêtements et accessoires (boutique de Bond Street). Parts au 04/02/2026, page des actionnaires.
    {"id": "ferrari", "n": "Ferrari", "cat": "luxe", "d": "🇮🇹",
     "proprio": [["🇳🇱", "Exor", 21.3], ["🇮🇹", "Piero Ferrari", 10.7]],
     "iso": "ITA", "v": {"fr": "Maranello, près de Modène", "en": "Maranello, near Modena"},
     "adresse": "Via Abetone Inferiore 4",
     "lat": 44.532575, "lon": 10.864192,
     "url": {"fr": "https://store.ferrari.com/", "en": "https://store.ferrari.com/"}},

    # Parts du bilan 2025 (Ines, Umberto et héritiers de Giulia Cazzola additionnés) ; point estimé entre numéros voisins.
    {"id": "fope", "n": "FOPE", "cat": "joaillerie", "d": "🇮🇹",
     "proprio": [["🇮🇹", {"fr": "famille Cazzola", "en": "Cazzola family"}, 68.6]],
     "iso": "ITA", "v": {"fr": "Vicence", "en": "Vicenza"},
     "adresse": "Via Giuseppe Zampieri 31",
     "lat": 45.5427, "lon": 11.5221,
     "url": {"fr": "https://www.fope.com/", "en": "https://www.fope.com/en/"}},

    # Anglo American négocie la vente de ses 85 % (consortium Global Diamond, Botswana à 30 %) : pas conclue au 29/12/2026.
    {"id": "debeers", "n": "De Beers", "cat": "joaillerie", "d": "🇿🇦",
     "proprio": [["🇬🇧", "Anglo American", 85], ["🇧🇼", "Botswana", 15]],
     "iso": "GBR", "v": {"fr": "Londres", "en": "London"},
     "adresse": "17 Charterhouse Street",
     "lat": 51.518595, "lon": -0.106172,
     "url": {"fr": "https://www.debeers.com/", "en": "https://www.debeers.com/"}},

    # Boutique et atelier de la marque ; l'adresse légale n'est qu'une domiciliation.
    {"id": "jenniferchamandi", "n": "Jennifer Chamandi", "cat": "luxe", "d": "🇬🇧",
     "proprio": [["🇬🇧", "Jennifer Chamandi"]],
     "iso": "GBR", "v": {"fr": "Londres", "en": "London"},
     "adresse": "15B Clifford Street",
     "lat": 51.510725, "lon": -0.142045,
     "url": {"fr": "https://www.jenniferchamandi.com/", "en": "https://www.jenniferchamandi.com/"}},

    # Turlen Holding : société mère du groupe, actionnaires non publiés.
    {"id": "richardmille", "n": "Richard Mille", "cat": "montres", "d": "🇨🇭",
     "proprio": [["🇨🇭", "Turlen Holding"]],
     "iso": "CHE", "v": {"fr": "Les Breuleux, dans le Jura", "en": "Les Breuleux, in the Jura"},
     "adresse": "Rue du Jura 11",
     "lat": 47.211303, "lon": 7.001148,
     "url": {"fr": "https://www.richardmille.com/", "en": "https://www.richardmille.com/"}},

    {"id": "boghossian", "n": "Boghossian", "cat": "joaillerie", "d": "🇨🇭",
     "proprio": [["🇨🇭", {"fr": "famille Boghossian", "en": "Boghossian family"}]],
     "iso": "CHE", "v": {"fr": "Genève", "en": "Geneva"},
     "adresse": "1 place des Bergues",
     "lat": 46.206675, "lon": 6.146196,
     "url": {"fr": "https://www.boghossianjewels.com/", "en": "https://www.boghossianjewels.com/"}},

    {"id": "vacheronconstantin", "n": "Vacheron Constantin", "cat": "montres", "d": "🇨🇭",
     "proprio": [["🇨🇭", "Richemont"]],
     "iso": "CHE", "v": {"fr": "Plan-les-Ouates, près de Genève", "en": "Plan-les-Ouates, near Geneva"},
     "adresse": "Chemin du Tourbillon 10",
     "lat": 46.165956, "lon": 6.099974,
     "url": {"fr": "https://www.vacheron-constantin.com/", "en": "https://www.vacheron-constantin.com/"}},

    {"id": "alangesohne", "n": "A. Lange & Söhne", "cat": "montres", "d": "🇩🇪",
     "proprio": [["🇨🇭", "Richemont"]],
     "iso": "DEU", "v": {"fr": "Glashütte, près de Dresde", "en": "Glashütte, near Dresden"},
     "adresse": "Ferdinand-Adolph-Lange-Platz 1",
     "lat": 50.851498, "lon": 13.781242,
     "url": {"fr": "https://www.alange-soehne.com/", "en": "https://www.alange-soehne.com/"}},

    # Pas de document public sur les parts ; maison décrite comme familiale par la presse joaillière.
    {"id": "jahan", "n": "Jahan", "cat": "joaillerie", "d": "🇨🇭",
     "proprio": [["🇨🇭", {"fr": "famille Jahan", "en": "Jahan family"}]],
     "iso": "CHE", "v": {"fr": "Genève", "en": "Geneva"},
     "adresse": "23 rue du Rhône",
     "lat": 46.204372, "lon": 6.146873,
     "url": {"fr": "https://jahan.ch/", "en": "https://jahan.ch/"}},

    {"id": "stefanoricci", "n": "Stefano Ricci", "cat": "luxe", "d": "🇮🇹",
     "proprio": [["🇮🇹", {"fr": "famille Ricci", "en": "Ricci family"}]],
     "iso": "ITA", "v": {"fr": "Fiesole, près de Florence", "en": "Fiesole, near Florence"},
     "adresse": "Via Faentina 171",
     "lat": 43.82911, "lon": 11.305596,
     "url": {"fr": "https://www.stefanoricci.com/", "en": "https://www.stefanoricci.com/"}},

    # Née à Lancaster (Pennsylvanie) en 1892, siège à Bienne depuis 2003.
    {"id": "hamilton", "n": "Hamilton", "cat": "montres", "d": "🇺🇸",
     "proprio": [["🇨🇭", "Swatch Group"]],
     "iso": "CHE", "v": {"fr": "Bienne", "en": "Biel/Bienne"},
     "adresse": "Länggasse 85",
     "lat": 47.150587, "lon": 7.277818,
     "url": {"fr": "https://www.hamiltonwatch.com/", "en": "https://www.hamiltonwatch.com/"}},

    # FLWG Holdings : société mère (comptes déposés, Irish Times 2022 et 2024), associés non publiés. Point : magasin d'usine derrière les bureaux.
    {"id": "dubarry", "n": "Dubarry of Ireland", "cat": "pleinair", "d": "🇮🇪",
     "proprio": [["🇮🇪", "FLWG Holdings"]],
     "iso": "IRL", "v": {"fr": "Ballinasloe, comté de Galway", "en": "Ballinasloe, County Galway"},
     "adresse": "Glentaun",
     "lat": 53.329691, "lon": -8.190388,
     "url": {"fr": "https://www.dubarry.com/", "en": "https://www.dubarry.com/"}},

    # Adresse de Revlon (même bâtiment, points superposés) ; le site d'American Crew affiche encore l'ancienne, One New York Plaza.
    {"id": "americancrew", "n": "American Crew", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇺🇸", "Revlon"]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "55 Water Street",
     "lat": 40.703226, "lon": -74.009067,
     "url": {"fr": "https://www.americancrew.com/", "en": "https://www.americancrew.com/"}},

    # Parts non publiées ; descendants des familles fondatrices.
    {"id": "audemarspiguet", "n": "Audemars Piguet", "cat": "montres", "d": "🇨🇭",
     "proprio": [["🇨🇭", {"fr": "familles Audemars et Piguet", "en": "Audemars and Piguet families"}]],
     "iso": "CHE", "v": {"fr": "Le Brassus, dans la vallée de Joux", "en": "Le Brassus, in the Vallée de Joux"},
     "adresse": "Route de France 16",
     "lat": 46.580409, "lon": 6.208331,
     "url": {"fr": "https://www.audemarspiguet.com/", "en": "https://www.audemarspiguet.com/"}},

    # Siège légal au registre britannique (08/2025) ; Sankyo Seiko 75 % ou plus.
    {"id": "daks", "n": "DAKS", "cat": "luxe", "d": "🇬🇧",
     "proprio": [["🇯🇵", "Sankyo Seiko"]],
     "iso": "GBR", "v": {"fr": "Londres", "en": "London"},
     "adresse": "9 Dallington Street",
     "lat": 51.524531, "lon": -0.10081,
     "url": {"fr": "https://daks.com/", "en": "https://daks.com/"}},

    {"id": "omega", "n": "OMEGA", "cat": "montres", "d": "🇨🇭",
     "proprio": [["🇨🇭", "Swatch Group"]],
     "iso": "CHE", "v": {"fr": "Bienne", "en": "Biel/Bienne"},
     "adresse": "Jakob-Stämpfli-Strasse 96",
     "lat": 47.143624, "lon": 7.259995,
     "url": {"fr": "https://www.omegawatches.com/fr-fr/", "en": "https://www.omegawatches.com/"}},

    {"id": "jaegerlecoultre", "n": "Jaeger-LeCoultre", "cat": "montres", "d": "🇨🇭",
     "proprio": [["🇨🇭", "Richemont"]],
     "iso": "CHE", "v": {"fr": "Le Sentier, dans la vallée de Joux", "en": "Le Sentier, in the Vallée de Joux"},
     "adresse": "Rue de la Golisse 8",
     "lat": 46.61273, "lon": 6.237127,
     "url": {"fr": "https://www.jaeger-lecoultre.com/", "en": "https://www.jaeger-lecoultre.com/"}},

    # Pas de parts publiées.
    {"id": "herno", "n": "Herno", "cat": "luxe", "d": "🇮🇹",
     "proprio": [["🇮🇹", {"fr": "famille Marenzi", "en": "Marenzi family"}]],
     "iso": "ITA", "v": {"fr": "Lesa, au bord du lac Majeur", "en": "Lesa, on Lake Maggiore"},
     "adresse": "Via Opifici 100",
     "lat": 45.824897, "lon": 8.553112,
     "url": {"fr": "https://www.herno.com/", "en": "https://www.herno.com/"}},

    {"id": "akris", "n": "Akris", "cat": "luxe", "d": "🇨🇭",
     "proprio": [["🇨🇭", {"fr": "famille Kriemler", "en": "Kriemler family"}]],
     "iso": "CHE", "v": {"fr": "Saint-Gall", "en": "St. Gallen"},
     "adresse": "Felsenstrasse 40",
     "lat": 47.42068, "lon": 9.374244,
     "url": {"fr": "https://akris.com/", "en": "https://akris.com/"}},

    # Jeremy Morris, fils du fondateur : 75 % ou plus (registre britannique).
    {"id": "davidmorris", "n": "David Morris", "cat": "joaillerie", "d": "🇬🇧",
     "proprio": [["🇬🇧", "Jeremy Morris"]],
     "iso": "GBR", "v": {"fr": "Londres", "en": "London"},
     "adresse": "180 New Bond Street",
     "lat": 51.509534, "lon": -0.141644,
     "url": {"fr": "https://www.davidmorris.com/", "en": "https://www.davidmorris.com/"}},

    # Actionnaires non publiés (société non cotée).
    {"id": "mikimoto", "n": "Mikimoto", "cat": "joaillerie", "d": "🇯🇵",
     "proprio": [["", {"fr": "non communiqué", "en": "not disclosed"}]],
     "iso": "JPN", "v": {"fr": "Tokyo", "en": "Tokyo"},
     "adresse": "4-5-5 Ginza",
     "lat": 35.671916, "lon": 139.764851,
     "url": {"fr": "https://www.mikimoto.com/", "en": "https://www.mikimoto.com/"}},

    # Parts non publiées ; entreprise décrite comme familiale.
    {"id": "graff", "n": "Graff", "cat": "joaillerie", "d": "🇬🇧",
     "proprio": [["🇬🇧", {"fr": "famille Graff", "en": "Graff family"}]],
     "iso": "GBR", "v": {"fr": "Londres", "en": "London"},
     "adresse": "29 Albemarle Street",
     "lat": 51.509378, "lon": -0.14248,
     "url": {"fr": "https://www.graff.com/", "en": "https://www.graff.com/"}},

    # Alisa Moussaieff : 75 % ou plus (registre britannique).
    {"id": "moussaieff", "n": "Moussaieff", "cat": "joaillerie", "d": "🇬🇧",
     "proprio": [["🇬🇧", "Alisa Moussaieff"]],
     "iso": "GBR", "v": {"fr": "Londres", "en": "London"},
     "adresse": "172 New Bond Street",
     "lat": 51.50984, "lon": -0.142048,
     "url": {"fr": "https://www.moussaieff-jewellers.com/", "en": "https://www.moussaieff-jewellers.com/"}},

    {"id": "harrywinston", "n": "Harry Winston", "cat": "joaillerie", "d": "🇺🇸",
     "proprio": [["🇨🇭", "Swatch Group"]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "718 Fifth Avenue",
     "lat": 40.762246, "lon": -73.974732,
     "url": {"fr": "https://www.harrywinston.com/fr", "en": "https://www.harrywinston.com/"}},

    # Fonds propriétaires depuis 11/2024 (page IR du site). Siège à Kobe, bureau à Tokyo.
    {"id": "tasaki", "n": "TASAKI", "cat": "joaillerie", "d": "🇯🇵",
     "proprio": [["🇭🇰", "FountainVest Partners"], ["🇯🇵", "Unison Capital"]],
     "iso": "JPN", "v": {"fr": "Kobe", "en": "Kobe"},
     "adresse": "7-3-1 Minatojima Nakamachi",
     "lat": 34.668053, "lon": 135.217514,
     "url": {"fr": "https://www.tasaki-global.com/", "en": "https://www.tasaki-global.com/"}},

    {"id": "breguet", "n": "Breguet", "cat": "montres", "d": "🇫🇷",
     "proprio": [["🇨🇭", "Swatch Group"]],
     "iso": "CHE", "v": {"fr": "L'Abbaye, dans la vallée de Joux", "en": "L'Abbaye, in the Vallée de Joux"},
     "adresse": "Place de la Tour 23",
     "lat": 46.6491, "lon": 6.317407,
     "url": {"fr": "https://www.breguet.com/", "en": "https://www.breguet.com/"}},

    {"id": "blancpain", "n": "Blancpain", "cat": "montres", "d": "🇨🇭",
     "proprio": [["🇨🇭", "Swatch Group"]],
     "iso": "CHE", "v": {"fr": "Le Brassus, dans la vallée de Joux", "en": "Le Brassus, in the Vallée de Joux"},
     "adresse": "Le Rocher 12",
     "lat": 46.579798, "lon": 6.213119,
     "url": {"fr": "https://www.blancpain.com/", "en": "https://www.blancpain.com/"}},

    # Point : bâtiment Hublot connu d'OpenStreetMap (le n° 21 n'y figure pas, même rue).
    {"id": "hublot", "n": "Hublot", "cat": "montres", "d": "🇨🇭",
     "proprio": [["🇫🇷", "LVMH"]],
     "iso": "CHE", "v": {"fr": "Nyon, au bord du Léman", "en": "Nyon, on Lake Geneva"},
     "adresse": "Chemin de la Vuarpillière 21",
     "lat": 46.399302, "lon": 6.215906,
     "url": {"fr": "https://www.hublot.com/", "en": "https://www.hublot.com/"}},

    # Sophia Hirsh : 75 % ou plus (registre britannique).
    {"id": "hirshlondon", "n": "Hirsh London", "cat": "joaillerie", "d": "🇬🇧",
     "proprio": [["🇬🇧", "Sophia Hirsh"]],
     "iso": "GBR", "v": {"fr": "Londres", "en": "London"},
     "adresse": "46 Conduit Street",
     "lat": 51.511862, "lon": -0.141935,
     "url": {"fr": "https://www.hirshlondon.com/", "en": "https://www.hirshlondon.com/"}},

    {"id": "swatch", "n": "Swatch", "cat": "montres", "d": "🇨🇭",
     "proprio": [["🇨🇭", "Swatch Group"]],
     "iso": "CHE", "v": {"fr": "Bienne", "en": "Biel/Bienne"},
     "adresse": "Nicolas-G.-Hayek-Strasse 1",
     "lat": 47.143954, "lon": 7.261475,
     "url": {"fr": "https://www.swatch.com/", "en": "https://www.swatch.com/"}},

    # Yucaipa, le fonds de Ron Burkle (registre britannique, via Garrard Holdings et Delltrade).
    {"id": "garrard", "n": "Garrard", "cat": "joaillerie", "d": "🇬🇧",
     "proprio": [["🇺🇸", "Yucaipa Companies"]],
     "iso": "GBR", "v": {"fr": "Londres", "en": "London"},
     "adresse": "24 Albemarle Street",
     "lat": 51.509893, "lon": -0.143161,
     "url": {"fr": "https://www.garrard.com/", "en": "https://www.garrard.com/"}},

    # « Collins » pour Antonin : joaillier de la Couronne de 2007 à 2012, après Garrard. Josh Collins : 75 % ou plus des votes.
    {"id": "gcollins", "n": "G. Collins & Sons", "cat": "joaillerie", "d": "🇬🇧",
     "proprio": [["🇬🇧", {"fr": "famille Collins", "en": "Collins family"}]],
     "iso": "GBR", "v": {"fr": "Royal Tunbridge Wells, près de Londres", "en": "Royal Tunbridge Wells, near London"},
     "adresse": "76-78 High Street",
     "lat": 51.12769, "lon": 0.260837,
     "url": {"fr": "https://gcollinsandsons.com/", "en": "https://gcollinsandsons.com/"}},

    {"id": "jimmychoo", "n": "Jimmy Choo", "cat": "luxe", "d": "🇬🇧",
     "proprio": [["🇺🇸", "Capri Holdings"]],
     "iso": "GBR", "v": {"fr": "Londres", "en": "London"},
     "adresse": "10 Howick Place",
     "lat": 51.4968, "lon": -0.138059,
     "url": {"fr": "https://row.jimmychoo.com/fr_FR/home", "en": "https://www.jimmychoo.com/"}},

    # Edgardo Osorio, fondateur colombien, en est l'unique propriétaire.
    {"id": "aquazzura", "n": "Aquazzura", "cat": "luxe", "d": "🇮🇹",
     "proprio": [["🇨🇴", "Edgardo Osorio"]],
     "iso": "ITA", "v": {"fr": "Florence", "en": "Florence"},
     "adresse": "Lungarno Corsini 8",
     "lat": 43.77018, "lon": 11.249304,
     "url": {"fr": "https://www.aquazzura.com/fr_fr", "en": "https://www.aquazzura.com/"}},

    # Née à Florence. Siège à Meyrin (Genève), manufacture à Neuchâtel, société italienne à Milan.
    {"id": "panerai", "n": "Panerai", "cat": "montres", "d": "🇮🇹",
     "proprio": [["🇨🇭", "Richemont"]],
     "iso": "CHE", "v": {"fr": "Meyrin, près de Genève", "en": "Meyrin, near Geneva"},
     "adresse": "Rue André-de-Garrini 2",
     "lat": 46.223278, "lon": 6.06572,
     "url": {"fr": "https://www.panerai.com/", "en": "https://www.panerai.com/"}},

    {"id": "pomellato", "n": "Pomellato", "cat": "joaillerie", "d": "🇮🇹",
     "proprio": KERING,
     "iso": "ITA", "v": {"fr": "Milan", "en": "Milan"},
     "adresse": "Via Neera 37",
     "lat": 45.433235, "lon": 9.181373,
     "url": {"fr": "https://www.pomellato.com/", "en": "https://www.pomellato.com/"}},

    # Fondée à Lyon. Le n° 12 est inconnu des cartes : point sur la rue.
    {"id": "zilli", "n": "Zilli", "cat": "luxe", "d": "🇫🇷",
     "proprio": [["🇦🇪", "Negma Group"]],
     "iso": "FRA", "v": {"fr": "Dardilly, près de Lyon", "en": "Dardilly, near Lyon"},
     "adresse": "12 chemin des Gorges",
     "lat": 45.808142, "lon": 4.766261,
     "url": {"fr": "https://www.zilli.com/", "en": "https://www.zilli.com/"}},

    {"id": "iwc", "n": "IWC Schaffhausen", "cat": "montres", "d": "🇨🇭",
     "proprio": [["🇨🇭", "Richemont"]],
     "iso": "CHE", "v": {"fr": "Schaffhouse", "en": "Schaffhausen"},
     "adresse": "Baumgartenstrasse 15",
     "lat": 47.694519, "lon": 8.636891,
     "url": {"fr": "https://www.iwc.com/", "en": "https://www.iwc.com/"}},

    # Cotée à Milan. Foro delle Arti (trust familial) : 65,99 % des votes (Consob, 05/2026).
    {"id": "cucinelli", "n": "Brunello Cucinelli", "cat": "luxe", "d": "🇮🇹",
     "proprio": [["🇮🇹", {"fr": "famille Cucinelli (66 % des droits de vote)", "en": "Cucinelli family (66% of voting rights)"}]],
     "iso": "ITA", "v": {"fr": "Solomeo, près de Pérouse", "en": "Solomeo, near Perugia"},
     "adresse": "Viale Parco dell'Industria 5",
     "lat": 43.0871, "lon": 12.276983,
     "url": {"fr": "https://shop.brunellocucinelli.com/fr-fr/", "en": "https://shop.brunellocucinelli.com/"}},

    # Née à Hambourg.
    {"id": "jilsander", "n": "Jil Sander", "cat": "luxe", "d": "🇩🇪",
     "proprio": [["🇮🇹", "OTB"], ["🇮🇹", "Renzo Rosso"]],
     "iso": "ITA", "v": {"fr": "Milan", "en": "Milan"},
     "adresse": "Foro Buonaparte 71",
     "lat": 45.468041, "lon": 9.181489,
     "url": {"fr": "https://www.jilsander.com/fr-fr/", "en": "https://www.jilsander.com/"}},

    # Même groupe que Prada.
    {"id": "churchs", "n": "Church's", "cat": "luxe", "d": "🇬🇧",
     "proprio": [["🇮🇹", "1913 Group"]],
     "iso": "GBR", "v": {"fr": "Northampton", "en": "Northampton"},
     "adresse": "St James Road",
     "lat": 52.237303, "lon": -0.913403,
     "url": {"fr": "https://www.church-footwear.com/fr/fr.html", "en": "https://www.church-footwear.com/"}},

    # CVC reste minoritaire (environ 20 %).
    {"id": "breitling", "n": "Breitling", "cat": "montres", "d": "🇨🇭",
     "proprio": [["🇨🇭", {"fr": "Partners Group (majoritaire)", "en": "Partners Group (majority)"}]],
     "iso": "CHE", "v": {"fr": "Granges, près de Soleure", "en": "Grenchen, near Solothurn"},
     "adresse": "Léon Breitling-Strasse 2",
     "lat": 47.188141, "lon": 7.396751,
     "url": {"fr": "https://www.breitling.com/fr-fr/", "en": "https://www.breitling.com/"}},

    # Ex-Swaine Adeney Brigg. Siège social chez ses avocats : point à l'adresse de contact.
    {"id": "swaine", "n": "Swaine", "cat": "luxe", "d": "🇬🇧",
     "proprio": [["🇫🇷", "Compagnie Chargeurs Invest"]],
     "iso": "GBR", "v": {"fr": "Londres", "en": "London"},
     "adresse": "18-19 Burlington Arcade",
     "lat": 51.508984, "lon": -0.140258,
     "url": {"fr": "https://swaine.london/", "en": "https://swaine.london/"}},

    {"id": "canali", "n": "Canali", "cat": "luxe", "d": "🇮🇹",
     "proprio": [["🇮🇹", {"fr": "famille Canali", "en": "Canali family"}]],
     "iso": "ITA", "v": {"fr": "Sovico, près de Monza", "en": "Sovico, near Monza"},
     "adresse": "Via Lombardia 17/19",
     "lat": 45.651637, "lon": 9.258247,
     "url": {"fr": "https://fr.canali.com/", "en": "https://www.canali.com/"}},

    # Forall Confezioni, contrôlée à 100 % par Mayhoola. Point sur la rue (n° 34 inconnu des cartes).
    {"id": "palzileri", "n": "Pal Zileri", "cat": "luxe", "d": "🇮🇹",
     "proprio": [["🇶🇦", "Mayhoola"]],
     "iso": "ITA", "v": {"fr": "Quinto Vicentino, près de Vicence", "en": "Quinto Vicentino, near Vicenza"},
     "adresse": "Via Fabio Filzi 34",
     "lat": 45.576651, "lon": 11.629422,
     "url": {"fr": "https://www.palzileri.com/", "en": "https://www.palzileri.com/"}},

    # Investisseur privé resté anonyme. delcore.com était en panne le 29/12/2026 : lien vers l'Instagram officiel en attendant.
    {"id": "delcore", "n": "Del Core", "cat": "luxe", "d": "🇮🇹",
     "proprio": [["", {"fr": "non communiqué", "en": "not disclosed"}]],
     "iso": "ITA", "v": {"fr": "Milan", "en": "Milan"},
     "adresse": "Via Gaetano Donizetti 30",
     "lat": 45.465193, "lon": 9.205004,
     "url": {"fr": "https://www.instagram.com/delcoreofficial/", "en": "https://www.instagram.com/delcoreofficial/"}},

    # Chaussures ; vue par Antonin au 118 New Bond Street. Siège du groupe Al Jaroodi.
    {"id": "nicoli", "n": "Nicoli", "cat": "luxe", "d": "🇦🇪",
     "proprio": [["🇦🇪", "Al Jaroodi Group"]],
     "iso": "ARE", "v": {"fr": "Dubaï", "en": "Dubai"},
     "adresse": "Al Quoz Industrial Area 4, Street 10",
     "lat": 25.11346, "lon": 55.22548,
     "url": {"fr": "https://nicolishoes.com/", "en": "https://nicolishoes.com/"}},

    {"id": "isseymiyake", "n": "Issey Miyake", "cat": "luxe", "d": "🇯🇵",
     "proprio": [["🇯🇵", "Miyake Design Studio"]],
     "iso": "JPN", "v": {"fr": "Tokyo", "en": "Tokyo"},
     "adresse": "1-12-10 Tomigaya, Shibuya",
     "lat": 35.66729, "lon": 139.69162,
     "url": {"fr": "https://eu.isseymiyake.com/", "en": "https://www.isseymiyake.com/"}},

    # FSI 73 % et Katjes 27 % depuis mai 2026 ; la famille Missoni est sortie.
    {"id": "missoni", "n": "Missoni", "cat": "luxe", "d": "🇮🇹",
     "proprio": [["🇮🇹", "FSI", {"fr": "73 %", "en": "73%"}], ["🇩🇪", "Katjes International", {"fr": "27 %", "en": "27%"}]],
     "iso": "ITA", "v": {"fr": "Sumirago, près de Varèse", "en": "Sumirago, near Varese"},
     "adresse": "Via Luigi Rossi 52",
     "lat": 45.745249, "lon": 8.779611,
     "url": {"fr": "https://www.missoni.com/fr-fr/", "en": "https://www.missoni.com/"}},

    # Proya à 51 % depuis mai 2026. Adresse déclarée de la société de Hangzhou ; point sur la rue.
    {"id": "flowerknows", "n": "Flower Knows", "cat": "beaute", "d": "🇨🇳",
     "proprio": [["🇨🇳", "Proya", {"fr": "51 %", "en": "51%"}]],
     "iso": "CHN", "v": {"fr": "Hangzhou", "en": "Hangzhou"},
     "adresse": "65 Kejiyuan Road, Qiantang",
     "lat": 30.311615, "lon": 120.366958,
     "url": {"fr": "https://flowerknows.co/", "en": "https://flowerknows.co/"}},

    # Fondée et dirigée par Milka Karaağaçlı İnce ; actionnaires non publiés. Point sur la rue.
    {"id": "kismetbymilka", "n": "Kısmet by Milka", "cat": "joaillerie", "d": "🇹🇷",
     "proprio": [["", {"fr": "non communiqué", "en": "not disclosed"}]],
     "iso": "TUR", "v": {"fr": "Istanbul", "en": "Istanbul"},
     "adresse": "Matbuat Sokak 10, Esentepe, Şişli",
     "lat": 41.069378, "lon": 29.008143,
     "url": {"fr": "https://kismetbymilka.fr/", "en": "https://kismetbymilka.com/"}},

    # Société The Future of Diamonds Limited ; Jamie Patel a 75 % ou plus (registre britannique).
    {"id": "thediamondlab", "n": "The Diamond Lab", "cat": "joaillerie", "d": "🇬🇧",
     "proprio": [["🇬🇧", "Jamie Patel", {"fr": "majorité", "en": "majority"}]],
     "iso": "GBR", "v": {"fr": "Londres", "en": "London"},
     "adresse": "109 New Bond Street",
     "lat": 51.51334, "lon": -0.145757,
     "url": {"fr": "https://www.diamondlabeditions.com/", "en": "https://www.diamondlabeditions.com/"}},

    {"id": "dsquared2", "n": "Dsquared2", "cat": "luxe", "d": "🇮🇹",
     "proprio": [["🇨🇦", {"fr": "Dean et Dan Caten", "en": "Dean and Dan Caten"}]],
     "iso": "ITA", "v": {"fr": "Milan", "en": "Milan"},
     "adresse": "Via Ceresio 9",
     "lat": 45.483826, "lon": 9.1801,
     "url": {"fr": "https://www.dsquared2.com/fr/", "en": "https://www.dsquared2.com/"}},

    # Parfums. Présidente et fondatrice : Eun Young Oh ; associé unique non publié. Boutique au 50 rue des Saints-Pères.
    {"id": "pouchard", "n": "Pouchard", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["", {"fr": "non communiqué", "en": "not disclosed"}]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "10 avenue George V",
     "lat": 48.865761, "lon": 2.301677,
     "url": {"fr": "https://www.pouchardparis.com/", "en": "https://www.pouchardparis.com/"}},

    # Société CPH Parfums, présidée par la société personnelle du fondateur.
    {"id": "marcantoinebarrois", "n": "Marc-Antoine Barrois", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", "Marc-Antoine Barrois"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "14 rue du Faubourg Saint-Honoré",
     "lat": 48.868744, "lon": 2.322373,
     "url": {"fr": "https://marcantoinebarrois.com/", "en": "https://marcantoinebarrois.com/en"}},

    # Ellaness Holdings contrôle la société depuis janvier 2021 (registre britannique).
    {"id": "lylescott", "n": "Lyle & Scott", "cat": "premium", "d": "🇬🇧",
     "proprio": [["🇬🇧", "Ellaness Holdings"]],
     "iso": "GBR", "v": {"fr": "Londres", "en": "London"},
     "adresse": "37 Kentish Town Road",
     "lat": 51.541398, "lon": -0.142552,
     "url": {"fr": "https://www.lyleandscott.com/fr", "en": "https://www.lyleandscott.com/"}},

    # Rachetée à Ineos en août 2025.
    {"id": "belstaff", "n": "Belstaff", "cat": "luxe", "d": "🇬🇧",
     "proprio": [["🇬🇧", "Castore"]],
     "iso": "GBR", "v": {"fr": "Londres", "en": "London"},
     "adresse": "Truman Brewery, Brick Lane",
     "lat": 51.521423, "lon": -0.072605,
     "url": {"fr": "https://belstaff.com/fr-fr", "en": "https://belstaff.com/"}},

    # Siège du propriétaire G-III. En Amérique du Nord, la marque est exploitée sous licence par Aldo (Montréal) depuis 2025.
    {"id": "ghbass", "n": "G.H. Bass", "cat": "premium", "d": "🇺🇸",
     "proprio": [["🇺🇸", "G-III Apparel Group"]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "512 7th Avenue",
     "lat": 40.753472, "lon": -73.989262,
     "url": {"fr": "https://www.ghbass-eu.com/en-fr", "en": "https://www.ghbass.com/"}},

    # Même siège que Hoka.
    {"id": "ugg", "n": "UGG", "cat": "premium", "d": "🇺🇸",
     "proprio": [["🇺🇸", "Deckers Brands"]],
     "iso": "USA", "v": {"fr": "Goleta, près de Santa Barbara", "en": "Goleta, near Santa Barbara"},
     "adresse": "250 Coromar Drive",
     "lat": 34.428702, "lon": -119.862892,
     "url": {"fr": "https://www.ugg.com/eu/fr/fr/?locale=fr_FR", "en": "https://www.ugg.com/"}},

    # Majorité aux frères Beahon ; Ineos environ 11 %. Vente à l'étude (Anta, Li-Ning…) depuis l'automne 2026 : à suivre.
    {"id": "castore", "n": "Castore", "cat": "sport", "d": "🇬🇧",
     "proprio": [["🇬🇧", {"fr": "Tom et Phil Beahon", "en": "Tom and Phil Beahon"}, {"fr": "majorité", "en": "majority"}]],
     "iso": "GBR", "v": {"fr": "Manchester", "en": "Manchester"},
     "adresse": "1 Central Street",
     "lat": 53.478639, "lon": -2.246046,
     "url": {"fr": "https://castore.com/en-fr", "en": "https://castore.com/"}},

    # Licence Estée Lauder depuis 2022. Mentions légales : ELCO SAS, même immeuble que Kilian et Darphin.
    {"id": "balmainbeauty", "n": "Balmain Beauty", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇺🇸", "The Estée Lauder Companies"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "48 rue Cambon",
     "lat": 48.868962, "lon": 2.328356,
     "url": {"fr": "https://www.balmainbeauty.eu/fr", "en": "https://www.balmainbeauty.com/"}},

    # Cofondée par Nikki DeRoest et Cerre Francis ; investisseurs minoritaires (Sonoma Brands…).
    {"id": "cielecosmetics", "n": "Ciele Cosmetics", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["", {"fr": "non communiqué", "en": "not disclosed"}]],
     "iso": "USA", "v": {"fr": "Vernon, près de Los Angeles", "en": "Vernon, near Los Angeles"},
     "adresse": "4455 Fruitland Avenue",
     "lat": 33.996238, "lon": -118.198473,
     "url": {"fr": "https://cielecosmetics.com/", "en": "https://cielecosmetics.com/"}},

    # Société Global Uprising PBC, non cotée ; investisseurs (Bain Capital…) sans majorité connue.
    {"id": "cotopaxi", "n": "Cotopaxi", "cat": "pleinair", "d": "🇺🇸",
     "proprio": [["", {"fr": "non communiqué", "en": "not disclosed"}]],
     "iso": "USA", "v": {"fr": "Salt Lake City", "en": "Salt Lake City"},
     "adresse": "74 South Main Street",
     "lat": 40.767477, "lon": -111.891412,
     "url": {"fr": "https://www.cotopaxi.com/", "en": "https://www.cotopaxi.com/"}},

    # GDA Luma majoritaire depuis la sortie de faillite (avril 2026). Adresse du site officiel.
    {"id": "patmcgrathlabs", "n": "Pat McGrath Labs", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇺🇸", "GDA Luma", {"fr": "majorité", "en": "majority"}]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "126 Fifth Avenue",
     "lat": 40.738503, "lon": -73.992209,
     "url": {"fr": "https://www.patmcgrath.com/", "en": "https://www.patmcgrath.com/"}},

    # Société Richard-Pontvert, 100 % à la famille Richard depuis 2004.
    {"id": "paraboot", "n": "Paraboot", "cat": "premium", "d": "🇫🇷",
     "proprio": [["🇫🇷", {"fr": "famille Richard", "en": "Richard family"}]],
     "iso": "FRA", "v": {"fr": "Saint-Jean-de-Moirans, près de Grenoble", "en": "Saint-Jean-de-Moirans, near Grenoble"},
     "adresse": "65 rue des Tuiliers",
     "lat": 45.320996, "lon": 5.599576,
     "url": {"fr": "https://www.paraboot.com/", "en": "https://www.paraboot.com/en/"}},

    # LVMH depuis 1999 ; vente à l'étude en 2026, aucun acheteur annoncé.
    {"id": "makeupforever", "n": "Make Up For Ever", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", "LVMH"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "5 rue La Boétie",
     "lat": 48.874299, "lon": 2.318649,
     "url": {"fr": "https://www.makeupforever.com/fr/fr/", "en": "https://www.makeupforever.com/us/en"}},

    # Adresse d'annuaires (PitchBook…), non publiée par la marque.
    {"id": "eltamd", "n": "EltaMD", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇺🇸", "Colgate-Palmolive"]],
     "iso": "USA", "v": {"fr": "Scottsdale, près de Phoenix", "en": "Scottsdale, near Phoenix"},
     "adresse": "4110 North Scottsdale Road",
     "lat": 33.495867, "lon": -111.926583,
     "url": {"fr": "https://eltamd.com/", "en": "https://eltamd.com/"}},

    # Project Reef LLC, fondée par Matt Roomet ; répartition du capital non publiée.
    {"id": "projectreef", "n": "Project Reef", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["", {"fr": "non communiqué", "en": "not disclosed"}]],
     "iso": "USA", "v": {"fr": "Kihei, sur l'île de Maui (Hawaï)", "en": "Kihei, on the island of Maui (Hawaii)"},
     "adresse": "1215 South Kihei Road",
     "lat": 20.751808, "lon": -156.456123,
     "url": {"fr": "https://projectreef.com/", "en": "https://projectreef.com/"}},

    # Rachetée à Manzanita Capital fin 2021. Adresse du site officiel.
    {"id": "kevynaucoin", "n": "Kevyn Aucoin", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇨🇳", "Harmay"]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "330 Broadway",
     "lat": 40.716464, "lon": -74.004246,
     "url": {"fr": "https://kevynaucoinbeauty.com/", "en": "https://kevynaucoinbeauty.com/"}},

    # Famille Temple. Tissage et atelier à Donegal (ville).
    {"id": "magee", "n": "Magee", "cat": "premium", "d": "🇮🇪",
     "proprio": [["🇮🇪", {"fr": "famille Temple", "en": "Temple family"}]],
     "iso": "IRL", "v": {"fr": "Donegal", "en": "Donegal"},
     "adresse": "New Row",
     "lat": 54.65525, "lon": -8.106994,
     "url": {"fr": "https://www.magee1866.com/", "en": "https://www.magee1866.com/"}},

    # Joe Queenan, directeur, majoritaire (une seule source, non officielle).
    {"id": "foxford", "n": "Foxford", "cat": "premium", "d": "🇮🇪",
     "proprio": [["🇮🇪", "Joe Queenan", {"fr": "majorité", "en": "majority"}]],
     "iso": "IRL", "v": {"fr": "Foxford, dans le comté de Mayo", "en": "Foxford, County Mayo"},
     "adresse": "Foxford Woollen Mills, Green Road",
     "lat": 53.982542, "lon": -9.113996,
     "url": {"fr": "https://www.foxford.com/", "en": "https://www.foxford.com/"}},

    # Société Valusis L.L.C-FZ ; actionnaires non publiés.
    {"id": "valusis", "n": "Valusis", "cat": "montres", "d": "🇦🇪",
     "proprio": [["", {"fr": "non communiqué", "en": "not disclosed"}]],
     "iso": "ARE", "v": {"fr": "Dubaï", "en": "Dubai"},
     "adresse": "Meydan Grandstand, Meydan Road",
     "lat": 25.157635, "lon": 55.303194,
     "url": {"fr": "https://valusis.com/", "en": "https://valusis.com/"}},

    # Maison indépendante et familiale, fondée par Jacob Arabo.
    {"id": "jacobandco", "n": "Jacob & Co", "cat": "montres", "d": "🇺🇸",
     "proprio": [["🇺🇸", {"fr": "famille Arabo", "en": "Arabo family"}]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "48 East 57th Street",
     "lat": 40.761605, "lon": -73.971606,
     "url": {"fr": "https://jacobandco.com/", "en": "https://jacobandco.com/"}},

    # Adresse du salon de Kyiv, seule adresse publiée ; propriétaire non publié.
    {"id": "rovero", "n": "Rovero", "cat": "premium", "d": "🇺🇦",
     "proprio": [["", {"fr": "non communiqué", "en": "not disclosed"}]],
     "iso": "UKR", "v": {"fr": "Kyiv", "en": "Kyiv"},
     "adresse": "41b rue Boïtchouk",
     "lat": 50.406113, "lon": 30.552842,
     "url": {"fr": "https://rovero.store/en", "en": "https://rovero.store/en"}},

    # Enowe majoritaire depuis octobre 2021.
    {"id": "pequignet", "n": "Pequignet", "cat": "montres", "d": "🇫🇷",
     "proprio": [["🇫🇷", "Enowe", {"fr": "majorité", "en": "majority"}]],
     "iso": "FRA", "v": {"fr": "Morteau, près de Besançon", "en": "Morteau, near Besançon"},
     "adresse": "1 rue du Bief",
     "lat": 47.061079, "lon": 6.612698,
     "url": {"fr": "https://pequignet.com/", "en": "https://pequignet.com/en"}},

    # Siège historique et magasin principal ; le siège légal (Newenham House, Dublin 17) est celui d'Aramark.
    {"id": "avoca", "n": "Avoca", "cat": "premium", "d": "🇮🇪",
     "proprio": [["🇺🇸", "Aramark"]],
     "iso": "IRL", "v": {"fr": "Kilmacanogue, près de Dublin", "en": "Kilmacanogue, near Dublin"},
     "adresse": "Glencormick Road",
     "lat": 53.173236, "lon": -6.142475,
     "url": {"fr": "https://avoca.com/", "en": "https://avoca.com/"}},

    # Florence Beauty, LLC ; Beach House Group minoritaire. Adresse du site officiel.
    {"id": "florencebymills", "n": "Florence by Mills", "cat": "beaute", "d": "🇺🇸",
     "proprio": [["🇬🇧", {"fr": "famille de Millie Bobby Brown", "en": "Millie Bobby Brown's family"}, {"fr": "majorité", "en": "majority"}]],
     "iso": "USA", "v": {"fr": "El Segundo, près de Los Angeles", "en": "El Segundo, near Los Angeles"},
     "adresse": "2210 East Maple Avenue",
     "lat": 33.926776, "lon": -118.385285,
     "url": {"fr": "https://www.florencebymills.com/", "en": "https://www.florencebymills.com/"}},

    # Placée à la mairie du 20e exprès : l'adresse déclarée est peut-être un domicile.
    {"id": "enchanteebykam", "n": "Enchantée by Kam", "cat": "beaute", "d": "🇫🇷",
     "proprio": [["🇫🇷", "Kam Cosmetics"]],
     "iso": "FRA", "v": {"fr": "Paris", "en": "Paris"},
     "adresse": "20e arrondissement",
     "lat": 48.865333, "lon": 2.399565,
     "url": {"fr": "https://enchanteebykam.com/", "en": "https://enchanteebykam.com/en"}},

    {"id": "filson", "n": "Filson", "cat": "pleinair", "d": "🇺🇸",
     "proprio": [["🇺🇸", "Bedrock Manufacturing"]],
     "iso": "USA", "v": {"fr": "Seattle", "en": "Seattle"},
     "adresse": "1741 1st Avenue South",
     "lat": 47.587016, "lon": -122.334458,
     "url": {"fr": "https://www.filson.com/", "en": "https://www.filson.com/"}},

    # Plus de 50 %, moins de 75 % (registre britannique).
    {"id": "paulsmith", "n": "Paul Smith", "cat": "premium", "d": "🇬🇧",
     "proprio": [["🇬🇧", "Paul Smith", {"fr": "majorité", "en": "majority"}]],
     "iso": "GBR", "v": {"fr": "Nottingham", "en": "Nottingham"},
     "adresse": "The Poplars, Lenton Lane",
     "lat": 52.944204, "lon": -1.173414,
     "url": {"fr": "https://www.paulsmith.com/uk", "en": "https://www.paulsmith.com/uk"}},

    # Plus de siège propre depuis la faillite de 2024 : point au bureau britannique de l'exploitant, United Legwear & Apparel (The Loom).
    {"id": "tedbaker", "n": "Ted Baker", "cat": "premium", "d": "🇬🇧",
     "proprio": [["🇺🇸", "Authentic Brands Group"]],
     "iso": "GBR", "v": {"fr": "Londres", "en": "London"},
     "adresse": "The Loom, 14 Gowers Walk",
     "lat": 51.512653, "lon": -0.067428,
     "url": {"fr": "https://www.tedbaker.com/fr-fr", "en": "https://www.tedbaker.com/en-gb"}},

    # Hit Union, ancien licencié japonais, propriétaire depuis 1995.
    {"id": "fredperry", "n": "Fred Perry", "cat": "premium", "d": "🇬🇧",
     "proprio": [["🇯🇵", "Hit Union"]],
     "iso": "GBR", "v": {"fr": "Londres", "en": "London"},
     "adresse": "37 Mount Pleasant",
     "lat": 51.523789, "lon": -0.111717,
     "url": {"fr": "https://www.fredperry.com/eu-fr/", "en": "https://www.fredperry.com/"}},

    # Cotée à Tokyo, sans actionnaire majoritaire (le premier a moins de 10 %).
    {"id": "milbon", "n": "Milbon", "cat": "beaute", "d": "🇯🇵",
     "proprio": [["🇯🇵", "Milbon Co., Ltd."]],
     "iso": "JPN", "v": {"fr": "Tokyo", "en": "Tokyo"},
     "adresse": "Kyobashi Edogrand, 2-2-1 Kyobashi",
     "lat": 35.67733, "lon": 139.769608,
     "url": {"fr": "https://www.milbon.com/en/", "en": "https://www.milbon.com/en/"}},

    # Siège selon la politique de confidentialité du site. Rachetée à VF Corporation en 2021.
    {"id": "eaglecreek", "n": "Eagle Creek", "cat": "pleinair", "d": "🇺🇸",
     "proprio": [["🇺🇸", "Travis Campbell"]],
     "iso": "USA", "v": {"fr": "Steamboat Springs, Colorado", "en": "Steamboat Springs, Colorado"},
     "adresse": "2620 South Copper Frontage",
     "lat": 40.50986, "lon": -106.856266,
     "url": {"fr": "https://eaglecreek.com/", "en": "https://eaglecreek.com/"}},

    {"id": "rab", "n": "Rab", "cat": "pleinair", "d": "🇬🇧",
     "proprio": [["🇬🇧", "Equip Outdoor Technologies"]],
     "iso": "GBR", "v": {"fr": "Alfreton, près de Nottingham", "en": "Alfreton, near Nottingham"},
     "adresse": "Wimsey Way, Somercotes",
     "lat": 53.084916, "lon": -1.378356,
     "url": {"fr": "https://rab.equipment/eu-fr/", "en": "https://rab.equipment/uk/"}},

    # Siège de Seattle fermé en 2026 (faillite des boutiques) ; point à l'adresse d'O5 Group, qui exploite la marque (site, gros, création).
    {"id": "eddiebauer", "n": "Eddie Bauer", "cat": "pleinair", "d": "🇺🇸",
     "proprio": [["🇺🇸", "Authentic Brands Group"], ["🇺🇸", {"fr": "O5 Group (exploitant)", "en": "O5 Group (operator)"}]],
     "iso": "USA", "v": {"fr": "New York", "en": "New York"},
     "adresse": "31 West 34th Street",
     "lat": 40.749683, "lon": -73.986668,
     "url": {"fr": "https://www.eddiebauer.com/", "en": "https://www.eddiebauer.com/"}},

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
