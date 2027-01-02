#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_pages.py — fabrique TOUTES les pages du site, en français et en anglais.

    python3 scripts/build_pages.py

Pourquoi ce script existe
-------------------------
Le site a une quinzaine de pages par langue — l'accueil, les pages de
catégorie et les cartes — et deux langues. Ces fichiers sont rigoureusement
identiques à quelques mots près : le titre, l'adresse, et la langue. Les écrire
à la main voudrait dire, à chaque petit changement — un lien dans le menu, une
balise pour Google — répéter la même retouche trente fois sans en oublier une.

Ici, tout est écrit UNE fois : les modèles HTML en bas du fichier, et les
textes de chaque langue dans la grande liste LANGUES.

Comment le site est organisé
----------------------------
    l'accueil ........... les CATÉGORIES (Économie, Démographie)
      une catégorie ..... les CARTES qu'elle contient (PIB, croissance…)
        une carte ....... la carte elle-même, avec ses éventuelles VARIANTES

Une variante est une autre façon de mesurer la MÊME chose : le PIB en dollars
courants, ou le PIB en parité de pouvoir d'achat. Les deux ont leur propre
adresse — c'est ce que Google indexe — et un bouton passe de l'une à l'autre
dans le panneau de gauche.

Ce que ce script fabrique
-------------------------
    index.html + ses dossiers ................... le français, à la racine
    en/ ......................................... l'anglais
    ua/, de/, es/, it/, pt/, pl/,
    ja/, ko/, tr/, hi/, ar/ ..................... les anciennes langues : de
                                                  simples pages de renvoi vers
                                                  l'anglais (ANCIENNES_LANGUES)
    sitemap.xml ................................. la carte du site pour Google

Il retouche aussi 404.html, mais seulement sa rangée de boutons « accueil » :
tout le reste de cette page (son texte, son style) s'écrit à la main.

Ce qu'il ne fabrique PAS du tout : robots.txt, CNAME et le dossier assets/,
qui ne dépendent d'aucune langue.

Pour ajouter une langue
-----------------------
    1. Ajouter son bloc dans LANGUES ci-dessous (le plus long : il faut
       traduire les noms et les phrases des cartes).
    2. Ajouter son bloc dans assets/js/i18n.js (les textes des boutons).
    3. Ajouter son code dans le tableau LANGUES de build_geojson.py, puis
       relancer ce script-là : les noms des 197 pays viennent de Natural Earth
       et n'ont pas à être traduits à la main.
    4. Ajouter sa langue dans les titres et unités de build_donnees.py.
    5. Relancer ce script.

Pour ajouter une carte
----------------------
    1. Une ligne dans INDICATEURS de build_donnees.py (titre et unité).
    2. Les tranches de couleur dans CARTES de assets/js/carte.js.
    3. Une ligne dans CARTES ci-dessous, sa catégorie dans CATEGORIES, et son
       entrée "cartes" dans les DEUX blocs de LANGUES (français et anglais).
    4. Relancer ce script : les pages, les menus et le sitemap suivent.
"""

import hashlib
import io
import os
import re
import shutil

SITE = "https://statsmaps.com"
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---------------------------------------------------------------- LES CARTES
#
#   identifiant ... celui du fichier data/<identifiant>.json et de carte.js
#   pastille ...... l'emoji de la vignette ; il ne dépend pas de la langue
#   famille ....... les cartes d'une même famille sont deux VERSIONS d'une même
#                   grandeur, et un bouton passe de l'une à l'autre. None quand
#                   la carte est seule de son espèce.
#   variante ...... le nom de la version, dont le libellé est traduit dans
#                   chaque langue (voir "variantes" dans LANGUES)
#   principale .... la version montrée par défaut, celle qui apparaît dans le
#                   menu du haut et sur la page de sa catégorie
CARTES = [
    # identifiant,              pastille, famille,            variante,  principale
    ("pib-nominal",             "💰", "pib",              "nominal", True),
    ("pib-ppa",                 "💰", "pib",              "ppa",     False),
    ("pib-par-habitant",        "👤", "pib-par-habitant", "nominal", True),
    ("pib-par-habitant-ppa",    "👤", "pib-par-habitant", "ppa",     False),
    ("croissance",              "📈", None,               None,      True),
    ("inflation",               "🔥", None,               None,      True),
    ("dette-publique",          "🏛️", None,               None,      True),
    ("millionnaires",           "💎", None,               None,      True),
    ("population",              "👥", None,               None,      True),
    ("metro",                   "🚇", None,               None,      True),
    ("autoroutes",              "🛣️", None,               None,      True),
    ("raffineries",             "🛢️", None,               None,      True),
    ("centrales-nucleaires",    "☢️", None,               None,      True),
    ("hotels",                  "🏨", None,               None,      True),
    ("restauration",            "🍽️", None,               None,      True),
    ("lignes-aeriennes",        "✈️", None,               None,      True),
    ("marques",                 "🛍️", None,               None,      True),
    ("artisanats",              "🏺", None,               None,      True),
    ("grands-magasins",         "🏬", None,               None,      True),
    ("entreprises",             "🏢", None,               None,      True),
    ("banques",                 "🏦", None,               None,      True),
    ("dirigeants",              "🗳️", None,               None,      True),
    ("dirigeants-regions",      "🏛️", None,               None,      True),
    ("avions-de-combat",        "🛩️", None,               None,      True),
    # Patrimoine disparu : une page-sommaire, puis un bâtiment par page.
    ("patrimoine-disparu",      "🏚️", None,               None,      True),
    ("royal-picardy",           "🏨", None,               None,      True),
    ("calais-avant-guerre",     "🏘️", None,               None,      True),
]

# Les bâtiments disparus reconstruits en 3D (ouverts le 02/01/2027, Antonin).
# La page « Patrimoine disparu » les montre en vignettes, dans cet ordre.
# Pour en ajouter un : une ligne dans CARTES, son identifiant ici, son plan
# dans RECONSTITUTIONS, et ses textes (avec « recit ») dans les deux langues.
SOUS_RUBRIQUES = {"patrimoine-disparu": ["royal-picardy", "calais-avant-guerre"]}
PARENT_DE = {c: p for p, cartes in SOUS_RUBRIQUES.items() for c in cartes}
RECONSTITUTIONS = {"royal-picardy": "royal-picardy-modele.js", "calais-avant-guerre": "calais-facades.js calais-nord.js calais-modele.js"}

# Une carte peut n'exister QUE DANS CERTAINES LANGUES, le temps d'être
# traduite. C'est le cas d'une carte qui vient d'ouvrir : elle sort d'abord en
# français, l'anglais suit.
#
# Tant qu'une langue n'y figure pas, la carte n'y a ni page, ni entrée de menu,
# ni vignette, ni ligne dans le sitemap — plutôt qu'une page à moitié en
# français, qui desservirait le site auprès de Google comme du lecteur.
#
# Pour ouvrir la carte dans une langue : ajouter son bloc "cartes" dans
# LANGUES, puis son code ici. Une carte absente de cette liste existe, comme
# les autres, dans les deux langues.
LANGUES_DE = {
}

# Les cartes dont le fond est une photo satellite (assets/js/fond-satellite.js).
CARTES_SATELLITE = {"entreprises", "metro", "hotels", "restauration", "lignes-aeriennes", "autoroutes", "marques", "artisanats", "raffineries", "centrales-nucleaires", "grands-magasins", "banques"}

# Les cartes sans légende : celle des métros se lit sans (16/12/2026).
SANS_LEGENDE = {"metro", "hotels", "restauration", "lignes-aeriennes", "autoroutes", "marques", "artisanats", "raffineries", "centrales-nucleaires", "grands-magasins", "banques"}
# La carte des autoroutes n'a plus de légende à droite : ses quatre couleurs
# sont dans les cases à cocher du panneau de gauche (Antonin, 22/12/2026).

# Les cartes qui ne colorient pas des pays et ont donc leur propre moteur.
# La carte des métros dessine des lignes sur des villes : ni curseur des
# années, ni classement de pays coloriés, ni comparateur.
MOTEURS = {
    "metro": "metro.js",
    "autoroutes": "autoroutes.js",
    "raffineries": "raffineries.js",
    "centrales-nucleaires": "centrales-nucleaires.js",
    "hotels": "hotels.js",
    "restauration": "restauration.js",
    "lignes-aeriennes": "lignes-aeriennes.js",
    "marques": "marques.js",
    "artisanats": "marques.js",  # le même moteur
    "grands-magasins": "grands-magasins.js",
    "entreprises": "bourse.js",
    "banques": "banques.js",
    "dirigeants": "dirigeants.js",
    "dirigeants-regions": "dirigeants.js",
}

# Le gros fichier que chacune de ces cartes lit au démarrage. On le signale au
# navigateur dès la première ligne de la page (« preload ») pour qu'il commence
# à le télécharger sans attendre d'avoir lu tout le reste.
PRECHARGES = {
    "metro": "data/metro/monde.json",
    "autoroutes": "data/autoroutes/monde.json",
    "raffineries": "data/raffineries/raffineries.json",
    "centrales-nucleaires": "data/centrales-nucleaires/centrales.json",
    "hotels": "data/hotels/hotels.json",
    "restauration": "data/restauration/restaurants.json",
    "lignes-aeriennes": "data/lignes-aeriennes/lignes.json",
    "marques": "data/marques/marques.json",
    "artisanats": "data/artisanats/artisanats.json",
    "grands-magasins": "data/grands-magasins/grands-magasins.json",
    "entreprises": "data/bourse/entreprises.json",
    "banques": "data/banques/banques.json",
    "dirigeants": "data/dirigeants.json",
    "dirigeants-regions": "data/regions.json",
}

# ----------------------------------------------------------- LES CATÉGORIES
#
# L'accueil montre ces rubriques ; chacune a sa page, qui montre ses cartes.
# Seules les cartes PRINCIPALES y figurent : on n'affiche pas deux vignettes
# pour le PIB, on entre dans la carte et on choisit son unité sur place.
# Une catégorie dont la liste de cartes est VIDE est une rubrique annoncée mais
# pas encore ouverte : elle apparaît sur l'accueil, grisée et marquée « bientôt »,
# mais n'a ni page, ni entrée de menu, ni ligne dans le sitemap. Le jour où on
# lui ajoute une carte, tout cela apparaît tout seul.
CATEGORIES = [
    ("economie", "💶", ["pib-nominal", "pib-par-habitant", "croissance", "inflation", "dette-publique",
                        "millionnaires",
                        # Banques : ajoutée le 31/12/2026 (Antonin).
                        "entreprises", "banques"]),
    ("demographie", "👥", ["population"]),
    # Autoroutes : ajoutée le 22/12/2026 (Antonin), d'après OpenStreetMap.
    ("infrastructure", "🏗️", ["metro", "autoroutes"]),
    # Industrie : ouverte le 26/12/2026 avec la carte des raffineries (Antonin).
    # Centrales nucléaires : ajoutée le 31/12/2026 (Antonin).
    ("industrie", "🏭", ["raffineries", "centrales-nucleaires"]),
    # Voyage : rubrique créée le 17/12/2026 (demande d'Antonin), les hôtels y
    # passent depuis Infrastructure.
    # Lignes aériennes : ajoutée le 21/12/2026 (Antonin), Paris-CDG d'abord, Orly, Beauvais et Nice le 22/12/2026.
    # Restauration : ajoutée le 26/12/2026 (Antonin), The Ivy d'abord.
    ("voyage", "🧳", ["hotels", "restauration", "lignes-aeriennes"]),
    # Shopping : ouverte le 23/12/2026 avec la carte des marques (Antonin).
    # Grands magasins, centres commerciaux et outlets : ajoutée le 27/12/2026 (Antonin).
    # Artisanats : ajoutée le 02/01/2027 (Antonin), verre et cristal d'abord.
    ("shopping", "🛍️", ["marques", "artisanats", "grands-magasins"]),
    ("politique", "🗳️", ["dirigeants", "dirigeants-regions"]),
    # Armée : ouverte le 22/12/2026 avec les avions de combat (Antonin).
    ("armee", "🛡️", ["avions-de-combat"]),
    # Patrimoine : ouverte le 02/01/2027 avec le Royal Picardy (Antonin).
    ("patrimoine", "🏛️", ["patrimoine-disparu"]),
]

# Le menu du haut ne montre JAMAIS tout le site à la fois : il montre le niveau
# où l'on se trouve.
#
#   sur l'accueil ................. les catégories (Économie · Démographie)
#   sur une page de catégorie ..... les catégories aussi : on est encore à cet
#                                   étage, et on peut passer à la rubrique voisine
#   sur une carte ................. les cartes de SA catégorie, et elles seules
#
# Sans cela, la carte de la population affichait le PIB et l'inflation dans son
# menu, alors qu'elles appartiennent à une autre rubrique.
#
# Seules les cartes PRINCIPALES y figurent : la version en parité de pouvoir
# d'achat se choisit dans le panneau de gauche, une fois la carte ouverte.
# Mettre les deux ferait un menu où « PIB » apparaîtrait deux fois.

# Pour chaque famille, la liste de ses variantes, dans l'ordre d'affichage.
FAMILLES = {}
for _identifiant, _pastille, _famille, _variante, _principale in CARTES:
    if _famille:
        FAMILLES.setdefault(_famille, []).append((_identifiant, _variante))

# La pastille de chaque carte, retrouvée par son identifiant.
PASTILLES = {c[0]: c[1] for c in CARTES}

# La famille de chaque carte (None quand elle est seule de son espèce).
FAMILLE_DE = {c[0]: c[2] for c in CARTES}

# Les rubriques réellement ouvertes : celles qui ont au moins une carte.
# Ce sont les seules à avoir une page et à figurer dans les menus.
CATEGORIES_OUVERTES = [c for c in CATEGORIES if c[2]]

# Les cartes de chaque catégorie, retrouvées par l'identifiant de celle-ci.
CARTES_DE = {identifiant: cartes for identifiant, _, cartes in CATEGORIES}

# Et l'inverse : la catégorie de chaque carte. Les variantes ne sont pas listées
# dans CATEGORIES — on n'affiche pas deux vignettes pour le PIB — elles suivent
# donc la catégorie de leur carte principale.
CATEGORIE_DE = {}
for _identifiant, _, _cartes in CATEGORIES:
    for _carte in _cartes:
        CATEGORIE_DE[_carte] = _identifiant
        for _batiment in SOUS_RUBRIQUES.get(_carte, []):
            CATEGORIE_DE[_batiment] = _identifiant
for _identifiant, _, _famille, _, _principale in CARTES:
    if not _principale and _famille:
        _principales = [i for i, _, f, _, p in CARTES if f == _famille and p]
        CATEGORIE_DE[_identifiant] = CATEGORIE_DE[_principales[0]]

# La version de MapLibre, écrite une seule fois pour les 91 pages de carte.
MAPLIBRE = "5.6.1"


# ==========================================================================
#  LES DEUX LANGUES
#
#  Le site a compté jusqu'à treize langues ; depuis le 20 novembre 2026, à la
#  demande d'Antonin, il n'en garde que deux : le français et l'anglais. Les
#  adresses des onze autres renvoient vers l'anglais (voir ANCIENNES_LANGUES).
#
#  Un bloc par langue, avec TOUT ce qui la concerne. C'est volontairement
#  répétitif : pour corriger une faute en allemand, on ouvre le bloc "de" et
#  tout y est, sans avoir à sauter d'un fichier à l'autre.
#
#  - code ............. celui de i18n.js et de build_geojson.py
#  - dossier .......... le dossier du site ("" pour le français, à la racine)
#  - hreflang ......... le code que lit Google (celui de l'ukrainien est "uk",
#                       alors que son dossier s'appelle "ua" — c'est voulu)
#  - sens ............. "rtl" pour les langues qui s'écrivent de droite à gauche
#  - modele_titre ..... le titre de l'onglet et des résultats de Google,
#                       fabriqué à partir du champ « par » de la carte
#  - modele_h1 ........ le titre écrit en haut de la carte, idem Écrit une fois par langue plutôt que 7 fois.
#  - modele_titre_categorie  idem pour les pages de rubrique, qui ne sont pas
#                       des cartes mais des sommaires
#  - modele_description  idem pour la phrase de résumé
#  - variantes ........ les libellés du bouton « dollars / parité de pouvoir
#                       d'achat », les mêmes pour toutes les familles
#  - slug ............. l'adresse de la page. Traduite quand la langue s'écrit
#                       en alphabet latin ; en anglais pour le japonais, le
#                       coréen, l'hindi et l'arabe, où une adresse en écriture
#                       native deviendrait illisible une fois encodée par le
#                       navigateur (%E4%B8%80%E4%BA%BA...), et où « GDP » est
#                       de toute façon la forme employée couramment.
#  - nom .............. le nom de la carte, pour le panneau et la vignette
#  - par .............. la fin du titre que voit Google : « Carte des pays
#                       par … ». Le titre commence par « Carte » pour qu'on
#                       trouve la page en cherchant « carte de … » (demande
#                       d'Antonin, 26 novembre 2026)
#  - nav / nav_court .. les deux libellés du menu du haut (large / téléphone)
#  - texte ............ la phrase de la vignette, reprise en tête de la
#                       description que lit Google
#  - bientot .......... le mot de la pastille des rubriques pas encore ouvertes
#
#  Une rubrique annoncée mais vide (infrastructure, armée) n'a ni "slug", ni
#  "h1", ni "intro" : elle n'a pas de page. Le jour où on lui donne une carte,
#  il faudra les ajouter.
# ==========================================================================

LANGUES = []
# -------------------------------------------------------------- Français ---
LANGUES.append({
    "code": "fr", "dossier": "", "hreflang": "fr", "sens": "ltr",
    "drapeau": "🇫🇷", "nom": "Français", "nav_aria": "Cartes",
    # Les libellés que lisent les lecteurs d'écran, et les infobulles.
    "langue_label": "Langue", "retour_label": "Retour", "theme_label": "Changer de thème",
    "theme_clair": "Passer en thème clair", "theme_sombre": "Passer en thème sombre",
    "variantes_label": "Unité",
    "modele_titre": "Carte des pays par {par} — classement mondial interactif | StatsMaps",
    "modele_h1": "Carte des pays par {par}",
    "deux_points_fin": " :",
    "modele_titre_categorie": "{nom} | StatsMaps",  # sans « toutes les cartes » (16/12/2026)
    "modele_description": (
        "{texte} Carte interactive de 197 pays, de 1980 à 2031, à partir des données officielles du FMI (World Economic Outlook) : classement mondial et évolution année par année."),
    "accueil": {
        "titre": "StatsMaps",  # le nom seul, demande d'Antonin (13 décembre 2026)
        "description": "Cartes interactives des statistiques mondiales : PIB, PIB par habitant, croissance, inflation et population de 197 pays, de 1980 à 2031, à partir des données officielles du FMI.",
        "h1": "Les statistiques du monde, en cartes.",
        "intro": "StatsMaps met en carte les grands indicateurs mondiaux à partir de sources officielles. Choisis une catégorie pour voir les cartes qu’elle contient : l’économie et la démographie, à partir des données du Fonds monétaire international — 197 pays, de 1980 à 2031 —, les entreprises cotées en bourse et les métros du monde.",
        "bientot": "Bientôt",
        "pied": "Données : FMI (World Economic Outlook) · Fond de carte : Natural Earth · Site sans publicité ni traceur.",
    },
    "variantes": {"nominal": "Nominal", "ppa": "Parité de pouvoir d’achat"},
    "categories": {
        "economie": {
            "slug": "economie",
            "nom": "Économie",
            "texte": "Le PIB, la richesse par habitant, la croissance et l’inflation.",
            "h1": "L’économie mondiale, en cartes.",
            "intro": "Quatre cartes tirées du World Economic Outlook du Fonds monétaire international — 197 pays, de 1980 à 2031, projections comprises — et la carte des entreprises cotées en bourse, chacune à l’adresse de son siège. S’y ajoute la carte des banques et de leurs propriétaires.",
        },
        "demographie": {
            "slug": "demographie",
            "nom": "Démographie",
            "texte": "Le nombre d’habitants de chaque pays, année par année.",
            "h1": "La démographie mondiale, en cartes.",
            "intro": "Le FMI publie aussi la population de chaque pays : 197 pays, de 1980 à 2031, projections comprises.",
        },
        "infrastructure": {
            "slug": "infrastructure",
            "nom": "Infrastructure",
            "texte": "Les réseaux qui font tenir une ville et un pays.",
            "h1": "Les infrastructures du monde, en cartes.",
            "intro": "Les métros du monde, ville par ville et ligne par ligne, dans leurs vraies couleurs ; et les autoroutes, gratuites, à péage et en construction.",
        },
        "voyage": {
            "slug": "voyage",
            "nom": "Voyage",
            "texte": "Où dormir et où manger dans le monde, comment réserver, et où l’on peut aller en avion.",
            "h1": "Le voyage, en cartes.",
            "intro": "Les hôtels du monde, ouverts et en construction, avec leur site officiel et les sites où les réserver ; les restaurants, avec leurs horaires et leur cuisine ; et les lignes aériennes, aéroport par aéroport et compagnie par compagnie.",
        },
        "shopping": {
            "slug": "shopping",
            "nom": "Shopping",
            "texte": "Les grandes marques, les artisanats, les grands magasins et les centres commerciaux.",
            "h1": "Le shopping, en cartes.",
            "intro": "Les grandes marques du monde, avec leur siège et leur propriétaire ; les artisanats, avec leur manufacture ; et les grands magasins, centres commerciaux et outlets, ouverts et fermés.",
        },
        "industrie": {
            "slug": "industrie",
            "nom": "Industrie",
            "texte": "Les raffineries de pétrole et les centrales nucléaires du monde, et leurs propriétaires.",
            "h1": "L’industrie mondiale, en cartes.",
            "intro": "Où se trouvent les raffineries de pétrole et les centrales nucléaires du monde, en service, fermées ou en construction, et à qui elles appartiennent.",
        },
        "politique": {
            "slug": "politique",
            "nom": "Politique",
            "texte": "Qui dirige chaque pays et chaque région, et depuis quand.",
            "h1": "La politique mondiale, en cartes.",
            "intro": "Les dirigeants du monde et ceux de leurs régions, leur visage à l’intérieur de leur territoire.",
        },
        "armee": {
            "slug": "armee",
            "nom": "Armée",
            "texte": "Effectifs, budgets et matériels militaires.",
            "h1": "Les armées du monde, en cartes.",
            "intro": "Le nombre d’avions de combat de chaque pays : chasseurs, avions multirôles et d’attaque en service.",
        },
        "patrimoine": {
            "slug": "patrimoine",
            "nom": "Patrimoine",
            "texte": "Les bâtiments disparus, reconstruits en 3D.",
            "h1": "Le patrimoine, reconstruit.",
            "intro": "Des bâtiments disparus, reconstruits en 3D d’après les photos et les documents d’époque.",
            "description": "Des bâtiments disparus, reconstruits en 3D d’après les photos d’époque : tourne autour, de jour comme de nuit, et compare avec les vraies photos.",
        },
    },
    "cartes": {
        "patrimoine-disparu": {
            "slug": "patrimoine-disparu",
            "nom": "Patrimoine disparu",
            "nav": "Patrimoine disparu", "nav_court": "Disparu",
            "texte": "Des bâtiments démolis, reconstruits en 3D d’après les photos d’époque.",
            "description": "Des bâtiments disparus, reconstruits en 3D d’après les photos d’époque : le Royal Picardy, au Touquet-Paris-Plage et le vieux Calais au printemps 1940.",
        },
        "calais-avant-guerre": {
            "slug": "calais-avant-guerre",
            "nom": "Calais avant-guerre",
            "nav": "Calais avant-guerre", "nav_court": "Calais",
            "h1": "Calais-Nord, printemps 1940",
            "indice": "Clique dans une rue pour y marcher. Glisse pour regarder autour de toi, et utilise la molette ou les flèches pour avancer.",
            "indice_doigt": "Touche une rue pour y marcher. Glisse le doigt pour regarder autour de toi, et écarte deux doigts pour avancer.",
            "titre": "Calais-Nord, printemps 1940 | StatsMaps",
            "texte": "Le vieux Calais juste avant l’attaque de mai 1940, reconstruit en 3D.",
            "description": "Calais-Nord au printemps 1940, juste avant l’attaque allemande, reconstruit en 3D d’après les photos d’époque : place d’Armes, ancien hôtel de ville, Notre-Dame, phare, Courgain et citadelle. Promène-toi de jour ou de nuit, et compare avec les vraies photos.",
            "faits": [("Lieu", "Calais-Nord, le vieux Calais"), ("Époque", "printemps 1940"), ("Disparu", "l’ancien hôtel de ville, son beffroi et presque toutes les maisons"), ("Toujours debout", "la tour du Guet, le phare, l’église Notre-Dame (réparée) et les remparts de la citadelle")],
            "recit": ["Voici le vieux Calais juste avant l’attaque allemande : la place d’Armes et son ancien hôtel de ville, l’église Notre-Dame, le phare, le quartier de pêcheurs du Courgain et la citadelle. Le siège dura du 22 au 26 mai 1940.",
                      "Place Richelieu, le grand bâtiment de pierre à coupole est l’hôtel des Postes. En face se trouvait le Grand Hôtel, le plus grand de la ville, où logèrent Louis Blériot et Hubert Latham en 1909 au moment de leurs tentatives de traversée de la Manche en avion.",
                      "La muraille de la vieille ville n’existait déjà plus : elle avait été démolie peu à peu au 19e siècle, et sa partie nord rasée en 1895. À l’ouest, la citadelle gardait ses remparts et ses fossés. Une autre enceinte, plus récente et mal entretenue, entourait tout Calais avec Saint-Pierre, hors de cette maquette."],
            "photos": "Comparer avec les photos d’époque",
            "fiable_titre": "Ce qui est sûr, ce qui ne l’est pas",
            "fiable": "Les monuments de la place d’Armes, l’hôtel des Postes, les maisons à l’entrée de la rue Royale, l’emplacement des rues, l’église Notre-Dame, le phare et la porte de la citadelle suivent des photos, un plan ancien et une vue aérienne des années 1950. Les mesures sont calculées sur ces images, elles sont donc approchées. Notre-Dame s’appuie aussi sur des photos de l’église réparée après la guerre. Plusieurs de ces photos datent du début du 20e siècle : des enseignes ou des détails avaient pu changer en 1940. Nous n’avons pas trouvé de photo de la façade du Grand Hôtel : son emplacement est déduit de deux cartes postales qui semblent prises de ses fenêtres, son lanternon d’une troisième, et le reste est imaginé. Sont aussi déduits ou inventés : toutes les autres façades et leurs boutiques, dans le style visible sur les cartes postales, les cours, les bâtiments dans la citadelle, les hangars, la place exacte de l’hôtel de Guise, et une partie des couleurs, dont celle du phare. La nuit, les lumières sont là pour le plaisir des yeux : en temps de guerre, les villes devaient les masquer. Nous ne savons pas si des morceaux de l’ancienne muraille nord restaient visibles en 1940.",
            "sources": 'Sources : <a href="https://gallica.bnf.fr/ark:/12148/btv1b53218901p">Agence Rol, 1929 (Gallica)</a>, <a href="https://commons.wikimedia.org/wiki/Category:History_of_Calais">Wikimedia Commons</a>, <a href="https://gallica.bnf.fr/ark:/12148/btv1b53029698h">plan Calais-Saint-Pierre (Gallica)</a>, <a href="https://remonterletemps.ign.fr/">IGN</a>, <a href="https://books.openedition.org/pur/195264">Presses universitaires de Rennes (remparts)</a>, <a href="https://www.calaisxxl.com/wp-content/uploads/2025/02/Guide_VAH_Calais-Focus-Devoir-de-Memoire-39-45.pdf">Ville de Calais (1939-1945)</a>, <a href="https://sites-vauban.org/sites/default/files/sites-vauban/Calais.pdf">Réseau Vauban (citadelle)</a>, <a href="https://monumentum.fr/monument-historique/pa00108246/calais-eglise-notre-dame">Monumentum (Notre-Dame)</a>, <a href="https://histopale.net/les-archives/calais/la-rue-royale/">Histopale (rue Royale)</a>, <a href="https://sites.google.com/site/calaisen1901/home/la-place-richelieu-le-parc">Calais en 1901 (Grand Hôtel)</a>, <a href="https://fr.wikipedia.org/wiki/Tour_du_Guet">Wikipédia</a>.',
        },
        "royal-picardy": {
            "slug": "royal-picardy",
            "nom": "Royal Picardy, Le Touquet",
            "nav": "Royal Picardy", "nav_court": "Royal Picardy",
            "h1": "Le Royal Picardy, Le Touquet (1929-1968)",
            "titre": "Le Royal Picardy, Le Touquet (1929-1968) | StatsMaps",
            "texte": "Le palace géant du Touquet-Paris-Plage, démoli à la fin des années 1960, reconstruit en 3D.",
            "description": "Le Royal Picardy, palace du Touquet-Paris-Plage ouvert en 1929 et démoli à la fin des années 1960, reconstruit en 3D d’après les photos d’époque. Tourne autour, de jour ou de nuit, et compare avec les vraies photos.",
            "faits": [("Ouverture", "12 août 1929"), ("Architectes", "Louis Debrouwer et Pierre Drobecq"), ("Taille", "500 chambres, 50 appartements, 9 étages"), ("Fermeture", "1951"), ("Démolition", "fin des années 1960"), ("À sa place", "le lycée hôtelier")],
            "recit": ["Construit en neuf mois par 1 200 ouvriers, il se présentait comme le plus grand et le plus luxueux hôtel du monde : 120 salons et boudoirs, une piscine chauffée de 25 mètres, un hammam, un garage pour 100 voitures et un parc de 6 hectares.",
                      "La crise de 1929 le met en faillite dès 1931. Très abîmé pendant la guerre, il ferme en 1951 et reste à l’abandon jusqu’à sa démolition."],
            "photos": "Comparer avec les photos d’époque",
            "fiable_titre": "Ce qui est sûr, ce qui ne l’est pas",
            "fiable": "Aucun plan coté n’a été retrouvé. La taille vient de la vue aérienne IGN de 1950-1965, et les façades des photos de 1929-1930. L’arrière, peu photographié, est en partie déduit, et les couleurs sont estimées : les photos sont en noir et blanc, ou coloriées à la main.",
            "sources": 'Sources : <a href="https://fr.wikipedia.org/wiki/Royal_Picardy">Wikipédia</a>, <a href="https://commons.wikimedia.org/wiki/Category:Royal_Picardy">Wikimedia Commons</a>, <a href="https://gallica.bnf.fr/ark:/12148/bpt6k69626971">La Construction moderne (Gallica)</a>, <a href="https://remonterletemps.ign.fr/">IGN</a>. Parties peu visibles vérifiées avec la <a href="http://www.notre-touquet-paris-plage.fr/Picardy.html">reconstitution de Patrice Crépin</a> (2020).',
        },
        "pib-nominal": {
            "slug": "pib-nominal",
            "nom": "PIB",
            "par": "PIB",
            "nav": "PIB", "nav_court": "PIB",
            "texte": "La taille de chaque économie, en milliards de dollars courants.",
        },
        "pib-ppa": {
            "slug": "pib-ppa",
            "nom": "PIB en parité de pouvoir d’achat",
            "par": "PIB en parité de pouvoir d’achat (PPA)",
            "nav": "PIB (PPA)", "nav_court": "PIB PPA",
            "texte": "La taille de chaque économie une fois le coût de la vie corrigé, en dollars internationaux.",
        },
        "pib-par-habitant": {
            "slug": "pib-par-habitant",
            "nom": "PIB par habitant",
            "par": "PIB par habitant",
            "nav": "PIB par habitant", "nav_court": "PIB/hab.",
            "texte": "La richesse produite par personne, en dollars courants.",
        },
        "pib-par-habitant-ppa": {
            "slug": "pib-par-habitant-ppa",
            "nom": "PIB par habitant en parité de pouvoir d’achat",
            "par": "PIB par habitant en parité de pouvoir d’achat (PPA)",
            "nav": "PIB par habitant (PPA)", "nav_court": "PIB/hab. PPA",
            "texte": "La richesse produite par personne une fois le coût de la vie corrigé, en dollars internationaux.",
        },
        "croissance": {
            "slug": "croissance",
            "nom": "Croissance du PIB",
            "par": "croissance du PIB",
            "nav": "Croissance", "nav_court": "Croissance",
            "texte": "L’évolution du PIB réel d’une année sur l’autre, en pourcentage.",
        },
        "inflation": {
            "slug": "inflation",
            "nom": "Inflation",
            "par": "taux d’inflation",
            "nav": "Inflation", "nav_court": "Inflation",
            "texte": "La hausse des prix à la consommation d’une année sur l’autre, en pourcentage.",
        },
        "dette-publique": {
            "slug": "dette-publique",
            "nom": "Dette publique",
            "par": "dette publique brute en pourcentage du PIB nominal",
            "nav": "Dette publique", "nav_court": "Dette",
            "texte": "La dette de l’État, en pourcentage du PIB.",
        },
        "millionnaires": {
            "slug": "millionnaires",
            "nom": "Millionnaires",
            "par": "nombre de millionnaires",
            "nav": "Millionnaires", "nav_court": "Millionnaires",
            "texte": "Le nombre d’adultes dont la fortune dépasse un million de dollars.",
            # Pas des données du FMI : sa propre description.
            "description": "Le nombre de millionnaires par pays, année par année depuis 2011 : les adultes dont la fortune nette dépasse un million de dollars, d’après le Credit Suisse puis UBS (Global Wealth Report). Classement mondial et évolution.",
        },
        "population": {
            "slug": "population",
            "nom": "Population",
            "par": "population",
            "nav": "Population", "nav_court": "Population",
            "texte": "Le nombre d’habitants de chaque pays, en millions.",
        },
        "avions-de-combat": {
            "slug": "avions-de-combat",
            "nom": "Avions de combat",
            "par": "nombre d’avions de combat",
            "nav": "Avions de combat", "nav_court": "Avions",
            "texte": "Le nombre de chasseurs, d’avions multirôles et d’attaque en service dans chaque pays.",
            # Pas des données du FMI : sa propre description.
            "description": "Le nombre d’avions de combat par pays : chasseurs, avions multirôles et d’attaque en service dans l’armée de l’air et la marine, d’après Wikipédia. Classement mondial.",
        },
        # La carte des métros ne parle pas de pays mais de villes : ni le titre
        # type (« …, par pays »), ni la description type (« 197 pays, de 1980 à
        # 2031, données du FMI ») ne lui vont. Elle écrit donc les siens.
        "raffineries": {
            "slug": "raffineries",
            "nom": "Raffineries de pétrole",
            "nav": "Raffineries",
            "nav_court": "Raffineries",
            "texte": "Toutes les raffineries de pétrole du monde, même fermées, et leur propriétaire.",
            "h1": "Carte des raffineries de pétrole dans le monde",
            "titre": "Carte des raffineries de pétrole dans le monde et de leurs propriétaires",
            "description": "La carte des raffineries de pétrole du monde : en service, fermées ou en construction, avec le propriétaire de chacune et sa capacité en barils par jour.",
        },
        "centrales-nucleaires": {
            "slug": "centrales-nucleaires",
            "nom": "Centrales nucléaires",
            "nav": "Centrales nucléaires",
            "nav_court": "Nucléaire",
            "texte": "Toutes les centrales nucléaires du monde, même fermées, et leur propriétaire.",
            "h1": "Carte des centrales nucléaires dans le monde",
            "titre": "Carte des centrales nucléaires dans le monde et de leurs propriétaires",
            "description": "La carte des centrales nucléaires du monde : en service, fermées ou en construction, avec le propriétaire de chacune, ses réacteurs et sa puissance.",
        },
        "hotels": {
            "slug": "hotels",
            "nom": "Hôtels",
            "nav": "Hôtels", "nav_court": "Hôtels",
            "texte": "Les hôtels du monde, ouverts et en construction, avec de quoi les réserver.",
            "h1": "Carte des hôtels du monde",
            "titre": "Carte des hôtels du monde — Aman, Janu, Belmond, Ritz-Carlton, Taj, Raffles, Club Med, Four Seasons, Dorchester Collection, Imperial Hotel, InterContinental, The Luxury Collection, Six Senses, Rosewood, Shangri-La, Waldorf Astoria, Mandarin Oriental, Corinthia, Oetker Hotels, Cheval Blanc, The Langham, The Peninsula, Bvlgari, Fairmont, Airelles, Red Carnation, Regent, Park Hyatt, St. Regis, Barrière, JW Marriott, Kempinski, Kimpton, W Hotels, Conrad, Dan Hotels, Curio Collection, Holiday Inn, Banyan Tree, Oberoi, Rocco Forte, B&B Hotels, Holiday Inn Express, Maybourne, The Pig, Exclusive Collection, Iconic Hotels, Autograph Collection, Sofitel, Holiday Inn Club Vacations, Grand Hyatt, ibis Styles, ibis budget, ibis, Le Méridien, Westin, Hastings Hotels, Wanda Reign, Jumeirah, hotelF1, NIHI, Hilton, Canopy, Hyatt Regency, BD Hotels, JK Hotel Group, Nobu, DoubleTree, Mama Shelter, The Hoxton, Signiel, The Grand Lotte, Lotte Hotels, Art Villas, L7 Hotels, Lotte City Hotels, Lotte Resort, Breev, Scandic Hotels, Holiday Inn - the niu, Faena, Warner Hotels, voco, Mercure, Grand Mercure et Novotel, ouverts et en construction | StatsMaps",
            "description": "La carte des hôtels Aman, Janu, Belmond, Ritz-Carlton, Taj, Raffles, Club Med, Four Seasons, Dorchester Collection, Imperial Hotel, InterContinental, The Luxury Collection, Six Senses, Rosewood, Shangri-La, Waldorf Astoria, Mandarin Oriental, Corinthia, Oetker Hotels, Cheval Blanc, The Langham, The Peninsula, Bvlgari, Fairmont, Airelles, Red Carnation, Regent, Park Hyatt, St. Regis, Barrière, JW Marriott, Kempinski, Kimpton, W Hotels, Conrad, Dan Hotels, Curio Collection, Holiday Inn, Banyan Tree, Oberoi, Rocco Forte, B&B Hotels, Holiday Inn Express, Maybourne, The Pig, Exclusive Collection, Iconic Hotels, Autograph Collection, Sofitel, Holiday Inn Club Vacations, Grand Hyatt, ibis Styles, ibis budget, ibis, Le Méridien, Westin, Hastings Hotels, Wanda Reign, Jumeirah, hotelF1, NIHI, Hilton, Canopy, Hyatt Regency, BD Hotels, JK Hotel Group, Nobu, DoubleTree, Mama Shelter, The Hoxton, Signiel, The Grand Lotte, Lotte Hotels, Art Villas, L7 Hotels, Lotte City Hotels, Lotte Resort, Breev, Scandic Hotels, Holiday Inn - the niu, Faena, Warner Hotels, voco, Mercure, Grand Mercure et Novotel dans le monde, plus le Ritz Paris et le Ritz London, ouverts et en construction : pour chacun, son site officiel, son e-mail et les liens pour réserver sur Agoda, Booking.com, Expedia, Hotels.com et Trip.com.",
        },
        "restauration": {
            "slug": "restauration",
            "nom": "Restauration",
            "nav": "Restauration", "nav_court": "Restauration",
            "texte": "Les restaurants, chaîne par chaîne, avec leurs horaires et de quoi réserver.",
            "h1": "Carte des restaurants du monde",
            "titre": "Carte des restaurants — McDonald’s, Burger King, KFC, Starbucks, Texas Roadhouse, Buffalo Grill, Quick, In-N-Out, Supermac’s, Eddie Rocket’s, The Ivy, adresses, horaires et réservation | StatsMaps",
            "description": "La carte des restaurants McDonald’s dans plus de 110 pays et territoires, des Burger King dans près de 130, des KFC dans plus de 150, des cafés Starbucks dans près de 90, Buffalo Grill en France, Quick en France, en Belgique, au Luxembourg et au Maroc, In-N-Out Burger et Texas Roadhouse aux États-Unis, Hungry Jack’s en Australie, Supermac’s et Eddie Rocket’s en Irlande, et des restaurants The Ivy et The Ivy Asia au Royaume-Uni et en Irlande : adresse, horaires, téléphone, cuisine, propriétaire et site officiel.",
        },
        "lignes-aeriennes": {
            "slug": "lignes-aeriennes",
            "nom": "Lignes aériennes",
            "nav": "Lignes aériennes", "nav_court": "Lignes aériennes",
            "texte": "Les destinations de chaque aéroport, et les compagnies qui y vont.",
            "h1": "Carte des lignes aériennes",
            "titre": "Carte des lignes aériennes — toutes les destinations de Paris (Charles de Gaulle, Orly, Beauvais) et de Nice, et les compagnies qui y vont | StatsMaps",
            "description": "La carte des lignes aériennes au départ de Paris-Charles de Gaulle (Roissy), Paris-Orly, Paris-Beauvais et Nice Côte d’Azur : chaque destination, les compagnies qui y vont avec leur logo et leur terminal, et les nouvelles lignes à venir. D’après les sites officiels des aéroports.",
        },
        "grands-magasins": {
            "slug": "grands-magasins",
            "nom": "Grands magasins, centres commerciaux et outlets",
            "nav": "Grands magasins",
            "nav_court": "Grands magasins",
            "texte": "Les grands magasins, centres commerciaux et outlets, ouverts et fermés, et leur propriétaire.",
            "h1": "Carte des grands magasins, centres commerciaux et outlets",
            "titre": "Carte des grands magasins, centres commerciaux et outlets du monde | StatsMaps",
            "description": "La carte des grands magasins, centres commerciaux et outlets : KaDeWe à Berlin, Harrods, Selfridges, Liberty et Fortnum & Mason à Londres, Le Bon Marché, La Samaritaine, Printemps, Galeries Lafayette et Le BHV Marais à Paris, Saks Fifth Avenue et Macy’s à New York. Dates d’ouverture et de fermeture, propriétaire et site officiel.",
        },
        "artisanats": {
            "slug": "artisanats",
            "nom": "Artisanats",
            "nav": "Artisanats", "nav_court": "Artisanats",
            "texte": "Les maisons d’artisanat, leur manufacture et leurs propriétaires.",
            "h1": "Carte des artisanats du monde",
            "titre": "Carte des artisanats du monde — où ils sont fabriqués, et à qui ils appartiennent | StatsMaps",
            "description": "La carte des maisons d’artisanat du monde : Waterford, Cristal d’Arques et Duralex. Pour chacune, sa manufacture, son propriétaire et son site officiel.",
        },
        "marques": {
            "slug": "marques",
            "nom": "Marques",
            "nav": "Marques", "nav_court": "Marques",
            "texte": "Le siège des grandes marques, et leurs propriétaires.",
            "h1": "Carte des marques du monde",
            "titre": "Carte des marques du monde — où se trouve leur siège, et à qui elles appartiennent | StatsMaps",
            "description": "La carte des grandes marques du monde : Louis Vuitton, Hermès, Chanel, Burberry, Mulberry, Strathberry, Holzweiler, Dale of Norway, Barbour, BOSS, HUGO, Aritzia, Primark, New Yorker, Lululemon, Gymshark, Nike, Converse, WAHHID, 66°North, L.L.Bean, The North Face, Carhartt, Merrell, Ralph Lauren, Zara, Balenciaga, Christian Louboutin, Versace, BIOEFFECT, Guerlain, Karl Lagerfeld, Dior, Gucci, Uniqlo, Jim Thompson, Havaianas, Pull&Bear, Prada, Tommy Hilfiger, Calvin Klein, Bvlgari, Cartier, Tiffany & Co., Van Cleef & Arpels, Armani, Loro Piana, Rolex, Daniel Wellington, G-SHOCK, Seiko, Dolce & Gabbana, Yves Saint Laurent, Givenchy, Patek Philippe, Jacquemus, Chloé, Emporio Armani, Shiseido, Shu Uemura, Bershka, Mango, Stradivarius, Saint Javelin, Loewe, Levi’s, L’Oréal Paris, SkinCeuticals, Ole Henriksen, Estée Lauder, Clinique, Aveda, The Ordinary, Weleda, Babor, Miu Miu, Massimo Dutti, Celine, H&M, COS, Aspinal of London, Abercrombie & Fitch, Gap, Skims, Shein, Cécred, Martine Cosmetics, The Body Shop, Fenty Beauty, MAC, Paula's Choice, By Terry, Head & Shoulders, Peter Thomas Roth, Lancôme, Didriksons, Kenzo, Fendi, Marc Jacobs, Chaumet, Thomas Pink, Kiabi, Brioni, Canada Goose, Arc'teryx, Viberg, Columbia, Osprey, Patagonia, Fjällräven, Halti, Aigle, Acne Studios, Lacoste, Superdry, Tom Ford, Armand Thiery, Lilysilk, Lush, Lisa Eldridge, American Eagle Outfitters, Jo Malone London, Rhode, Rare Beauty, Salomon, Crocs, Diptyque, Jeffree Star Cosmetics, Annick Goutal, Off-White, Gemmyo, Mauboussin, Festina, Besson Chaussures, Tous Imparfaits, Puma, Adidas, J.M. Weston, Birkenstock, La Sportiva, Le Soulor, Hoka, Ouai, Schwarzkopf, Hollister, Urban Outfitters, Danner, Valentino, Misci, Etro, Lucas Tremsal, Maison Margiela, Marni, Viktor & Rolf, Max Mara, Dr. Martens, Solovair, J.Crew, Sandro, Sanjo, Rouje, Sézane, New Balance, Darphin, Medik8, Skin Rocks, Elemis, Kiko Milano, Penhaligon's, Maia Active, Songmont, Laopu Gold, Icicle, Mao Geping, Bosideng, Kookaï, Naf Naf, Morgan, Promod, Zadig & Voltaire, Kylie Cosmetics, Zeeman, L'Occitane en Provence, Melvita, Brandy Melville, Balmain, Courrèges, Innangelo, Paco Rabanne, Erborian, La Roche-Posay, CeraVe, e.l.f. Beauty, Huda Beauty, For.me, r.e.m. beauty, Haus Labs, Sisley, Celio, Jules, Rowie, Velvet Canyon, Juicy Couture, Rossi Boots, Rituals, Berluti, Bottega Veneta, Philipp Plein, Moschino, Giuseppe Zanotti, Roberto Cavalli, Jennyfer, Kaporal, IKKS, The Kooples, Calzedonia, Hunkemöller, Undiz, Diesel, L:A Bruket, ARKET, Bonobo, Reebok, Etam, La Mer, Oxbow, Makeup by Mario, essence, Anastasia Beverly Hills, Victoria Beckham, Mario Badescu, Ice-Watch, Hôtel Mahfouf, ONI, KVD Beauty, Victoria Beckham Beauty, Bioderma, Neutrogena, Beauty of Joseon, Klorane, Quiksilver, Billabong, Roxy, khadi, Inextenso, Medicube, Barbara Gould, Pimkie, Tape à l'œil, Lee Cooper, Everlane, Longchamp, Hairborist, Olive Clothing, Bobbi Brown, Les Secrets de Loly, Institut Esthederm, Typology, Skin & Out, Caudalie, Nuxe, Vichy, Avène, BZB, Swarovski, Garnier, Nivea, Histoire d’Or, Le Manège à Bijoux, Pandora, Jerem, Hardrige, Asics, Okaïdi, Mixa, Julien d’Orcel, NIOD, Yves Rocher, Lalique, Jean Paul Gaultier, Genosys, Florasis, Michael Van Clarke, Redken, K18, Olaplex, Living Proof, Le Slip Français, Color Wow, L’Oréal Professionnel, Kérastase, La Bonne Brosse, Mason Pearson, L’Artisan Brossier, OGX, amika, Wet Brush, iSeelk, Leonor Greyl, Eugène Perma, Laura Mercier, rom&nd, Sephora Collection, Maybelline, Natasha Denona, Mistine, VIOLETTE_FR, JOD, Charlotte Tilbury, SheenEffect, Skintific, JLo Beauty, About Tone, numbuzin, Morphe, Painted, Knock Bodycare, NYX Professional Makeup, Moira Cosmetics, Wonderskin, Artdeco, Catrice, Yves Saint Laurent Beauty, Haruharu Wonder, Moonshine, Aroma-Zone, The White Company, Voluspa, Skandinavisk, SVR, Franck Provost, Alexander McQueen, Arencia, Anua, Yepoda, COSRX, Comme des Garçons, Stella McCartney, Delvaux, Aran Crafts, Glossier, Hourglass, Space NK, Elizabeth Arden, Revlon, Timberland, Patrick Ta, Farm Rio, ONE/SIZE by Patrick Starrr, Elizabeth Scarlett, Refy, Tower 28, Nina Ricci, Cache Cache, Drunk Elephant, LC Waikiki, Perricone MD, Frescobol Carioca, Carnan, Haight, Lenny Niemeyer, Pierre Cardin, La Perla, Parfums Godet, Stéphanie de Bruijn, Forever 21, Hervé Léger, Cambridge Satchel, Smythson, Skin Office Paris, Respire, Vivaia, Holland Cooper, Zulu & Zephyr, Bonds, Leonchenko, Goyard, Sol de Janeiro, Sunday Riley, Rains, New Look, Eucerin, Mahogany Cachemire, Cien, Jovoy, Ray-Ban, Eastpak, Isabel Marant, SkinCycles, Dr. Jetske Ultee, Dr Sam's, bareMinerals, Schiaparelli, Manish Malhotra, Abu Jani Sandeep Khosla, Azorte, Cover Story, AJIO, Sabyasachi, Ermenegildo Zegna, Brooks Brothers, Ferragamo, Moncler, Tod's, Ermanno Scervino, Boodles, Trudon, Focus Skincare, Byredo, Serge Lutens, L'Artisan Parfumeur, Mancera, Carolina Herrera, Kayali, Dries Van Noten, Emirates Pride, Kilian Paris, Maison Francis Kurkdjian, Alexandre.J, Coelia, Mugler, Ella K, Bon Parfumeur, Parfums de Marly, The Row, Cadum, Louis Gabriel Nouchi, Atelier Materi, Liquides Imaginaires, Akro, Nobile 1942, Rochas, Weekday, Sandqvist, Moon Boot, Le Couvent, Sprekenhus, Too Faced, Urban Decay, Patou, Azzaro, Amouage, Yankee Candle, La Prairie, Frédéric Malle, Victoria's Secret, Roger Vivier, Ducray, John Frieda, Léa Nature, Kiehl's, Christian Lacroix, Fragonard, Michael Kors, Boucheron, Browns, Buccellati, Chatila, Montblanc, Georg Jensen, Chopard, Alaïa, Anthropologie, Mappin & Webb, Ferrari, FOPE, De Beers, Jennifer Chamandi, Richard Mille, Boghossian, Vacheron Constantin, A. Lange & Söhne, Jahan, Stefano Ricci, Hamilton, Dubarry of Ireland, American Crew, Audemars Piguet, DAKS, OMEGA, Jaeger-LeCoultre, Herno, Akris, David Morris, Mikimoto, Graff, Moussaieff, Harry Winston, TASAKI, Breguet, Blancpain, Hublot, Hirsh London, Swatch, Garrard, G. Collins & Sons, Jimmy Choo, Aquazzura, Panerai, Pomellato, Zilli, IWC Schaffhausen, Brunello Cucinelli, Jil Sander, Church's, Breitling, Swaine, Canali, Pal Zileri, Del Core, Nicoli, Issey Miyake, Missoni, Flower Knows, Kısmet by Milka, The Diamond Lab, Dsquared2, Pouchard, Marc-Antoine Barrois, Lyle & Scott, Belstaff, G.H. Bass, UGG, Castore, Balmain Beauty, Ciele Cosmetics, Cotopaxi, Pat McGrath Labs, Paraboot, Make Up For Ever, EltaMD, Project Reef, Kevyn Aucoin, Magee, Foxford, Valusis, Jacob & Co, Rovero, Pequignet, Avoca, Florence by Mills, Enchantée by Kam, Filson, Paul Smith, Ted Baker, Fred Perry, Milbon, Eagle Creek, Rab et Eddie Bauer. Pour chacune, son siège, son propriétaire et son site officiel.",
        },
        "autoroutes": {
            "slug": "autoroutes",
            "nom": "Autoroutes",
            "nav": "Autoroutes", "nav_court": "Autoroutes",
            "texte": "Toutes les autoroutes du monde : gratuites, à péage et en construction.",
            "h1": "Carte des autoroutes du monde",
            "titre": "Carte des autoroutes du monde — gratuites, à péage et en construction | StatsMaps",
            "description": "La carte de toutes les autoroutes du monde, d’après OpenStreetMap : en vert les gratuites, en jaune celles à péage, en orange celles en construction. Classement des pays par kilomètres d’autoroute, par habitant, part à péage et chantiers.",
        },
        "metro": {
            "slug": "metro",
            "nom": "Métros",
            "nav": "Métros", "nav_court": "Métros",
            "texte": "Toutes les villes du monde qui ont un métro, ligne par ligne et dans leurs vraies couleurs.",
            "h1": "Carte des métros du monde",
            "titre": "Carte des métros du monde — toutes les lignes, ville par ville | StatsMaps",
            "description": "La carte de tous les métros du monde : 200 villes, chaque ligne dans sa couleur officielle, et les tronçons en construction. Classement des pays par nombre de réseaux, kilomètres, stations et lignes.",
        },
        # Comme les métros, les entreprises sont des POINTS et non des pays
        # coloriés : elles ont leur propre titre et leur propre description.
        "dirigeants": {
            "slug": "dirigeants",
            "nom": "Dirigeants du monde",
            "nav": "Dirigeants", "nav_court": "Dirigeants",
            "texte": "Le visage de celui ou celle qui dirige chaque pays, et depuis quand.",
            "h1": "Carte des dirigeants du monde",
            "titre": "Carte des dirigeants du monde — qui dirige chaque pays, et depuis quand | StatsMaps",
            "description": "La carte des dirigeants du monde : le visage, la fonction et la date d’arrivée au pouvoir de celui ou celle qui dirige vraiment chaque pays, du plus ancien au plus récent.",
        },
        "dirigeants-regions": {
            "slug": "dirigeants-regions",
            "nom": "Dirigeants des régions",
            "nav": "Dirigeants des régions", "nav_court": "Régions",
            "texte": "Gouverneurs, premiers ministres provinciaux, ministres en chef, présidents de région : le visage de qui dirige chaque région.",
            "h1": "Carte des dirigeants des régions",
            "titre": "Carte des dirigeants des régions — gouverneurs, premiers ministres, présidents de région | StatsMaps",
            "description": "Qui dirige chaque État américain, brésilien, indien et australien, province canadienne et région française : le visage, la fonction et la date d’arrivée au pouvoir, du plus ancien au plus récent.",
        },
        "banques": {
            "slug": "banques",
            "nom": "Banques",
            "nav": "Banques", "nav_court": "Banques",
            "texte": "Chaque banque à l’adresse de son siège, avec son logo et ses propriétaires.",
            "h1": "Carte des banques dans le monde",
            "titre": "Carte des banques et de leurs propriétaires | StatsMaps",
            "description": "La carte des grandes banques : leur siège, leur nom officiel, leurs principaux actionnaires, et si elles appartiennent à un État. Santander, BBVA, Nordea, Commonwealth Bank, PrivatBank…",
        },
        "entreprises": {
            "slug": "entreprises-cotees",
            "nom": "Entreprises cotées en bourse",
            "nav": "Entreprises", "nav_court": "Entreprises",
            "texte": "Chaque entreprise cotée en bourse, à l’adresse de son siège, avec son logo.",
            "h1": "Carte des entreprises cotées en bourse",
            "titre": "Carte des entreprises cotées en bourse — leurs sièges dans le monde | StatsMaps",
            "description": "La carte de plus de 10 000 entreprises cotées en bourse dans le monde, chacune à l’adresse de son siège social, avec son logo. Filtre par secteur (banque, médias, intelligence artificielle…) et par place boursière (New York, Paris, Tokyo…).",
        },
    },
})

# --------------------------------------------------------------- English ---
LANGUES.append({
    "code": "en", "dossier": "en", "hreflang": "en", "sens": "ltr",
    "drapeau": "🇬🇧", "nom": "English", "nav_aria": "Maps",
    # Les libellés que lisent les lecteurs d'écran, et les infobulles.
    "langue_label": "Language", "retour_label": "Back", "theme_label": "Switch theme",
    "theme_clair": "Switch to light theme", "theme_sombre": "Switch to dark theme",
    "variantes_label": "Unit",
    "modele_titre": "Map of countries by {par} — interactive world ranking | StatsMaps",
    "modele_h1": "Map of countries by {par}",
    "deux_points_fin": ":",
    "modele_titre_categorie": "{nom} | StatsMaps",
    "modele_description": (
        "{texte} An interactive map of 197 countries, from 1980 to 2031, built on official IMF data (World Economic Outlook): world ranking and year-by-year change."),
    "accueil": {
        "titre": "StatsMaps",  # le nom seul, demande d'Antonin (13 décembre 2026)
        "description": "Interactive maps of world statistics: GDP, GDP per capita, growth, inflation and population for 197 countries, from 1980 to 2031, from official IMF data.",
        "h1": "The world’s statistics, mapped.",
        "intro": "StatsMaps turns major global indicators into interactive maps, using official sources. Pick a category to see the maps inside it: the economy and demographics, based on International Monetary Fund data — 197 countries, from 1980 to 2031 — the world’s listed companies, and its metro systems.",
        "bientot": "Coming soon",
        "pied": "Data: IMF (World Economic Outlook) · Basemap: Natural Earth · No ads, no trackers.",
    },
    "variantes": {"nominal": "Nominal", "ppa": "Purchasing power parity"},
    "categories": {
        "economie": {
            "slug": "economy",
            "nom": "Economy",
            "texte": "GDP, wealth per person, growth and inflation.",
            "h1": "The world economy, mapped.",
            "intro": "Four maps drawn from the International Monetary Fund’s World Economic Outlook — 197 countries, from 1980 to 2031, projections included — and the map of listed companies, each one at the address of its headquarters. There is also a map of banks and their owners.",
        },
        "demographie": {
            "slug": "demographics",
            "nom": "Demographics",
            "texte": "How many people live in each country, year by year.",
            "h1": "World demographics, mapped.",
            "intro": "The IMF also publishes each country’s population: 197 countries, from 1980 to 2031, projections included.",
        },
        "infrastructure": {
            "slug": "infrastructure",
            "nom": "Infrastructure",
            "texte": "The networks that hold a city and a country together.",
            "h1": "The world’s infrastructure, mapped.",
            "intro": "The world’s metro systems, city by city and line by line, in their real colours; and its motorways, toll-free, toll and under construction.",
        },
        "voyage": {
            "slug": "travel",
            "nom": "Travel",
            "texte": "Where to stay and eat around the world, how to book, and where you can fly.",
            "h1": "Travel, mapped.",
            "intro": "The world’s hotels, open and under construction, with their official website and the sites where you can book them; restaurants, with their opening hours and cuisine; and airline routes, airport by airport and airline by airline.",
        },
        "shopping": {
            "slug": "shopping",
            "nom": "Shopping",
            "texte": "The great brands, crafts, department stores and shopping centres.",
            "h1": "Shopping, mapped.",
            "intro": "The world’s great brands, with their headquarters and owners; crafts and where they are made; and department stores, shopping centres and outlets, open and closed.",
        },
        "industrie": {
            "slug": "industry",
            "nom": "Industry",
            "texte": "The world’s oil refineries and nuclear power plants, and who owns them.",
            "h1": "World industry, in maps.",
            "intro": "Where the world’s oil refineries and nuclear power plants are, whether operating, closed or under construction, and who owns them.",
        },
        "politique": {
            "slug": "politics",
            "nom": "Politics",
            "texte": "Who leads each country and each region, and since when.",
            "h1": "World politics, in maps.",
            "intro": "The world's leaders and those of their regions, their faces inside their territory.",
        },
        "armee": {
            "slug": "military",
            "nom": "Military",
            "texte": "Troop numbers, budgets and equipment.",
            "h1": "The world's armed forces, in maps.",
            "intro": "How many combat aircraft each country has: fighters, multirole and attack aircraft in service.",
        },
        "patrimoine": {
            "slug": "heritage",
            "nom": "Heritage",
            "texte": "Lost buildings, rebuilt in 3D.",
            "h1": "Heritage, rebuilt.",
            "intro": "Lost buildings, rebuilt in 3D from period photographs and documents.",
            "description": "Lost buildings, rebuilt in 3D from period photographs: walk around them by day or night, and compare with the real photos.",
        },
    },
    "cartes": {
        "patrimoine-disparu": {
            "slug": "lost-heritage",
            "nom": "Lost heritage",
            "nav": "Lost heritage", "nav_court": "Lost",
            "texte": "Demolished buildings, rebuilt in 3D from period photographs.",
            "description": "Lost buildings, rebuilt in 3D from period photographs: the Royal Picardy hotel in Le Touquet-Paris-Plage and old Calais, France, in spring 1940.",
        },
        "calais-avant-guerre": {
            "slug": "pre-war-calais",
            "nom": "Pre-war Calais",
            "nav": "Pre-war Calais", "nav_court": "Calais",
            "h1": "Calais-Nord, spring 1940",
            "indice": "Click a street to walk there. Drag to look around, and use the scroll wheel or arrow keys to move forward.",
            "indice_doigt": "Tap a street to walk there. Drag to look around, and spread two fingers to move forward.",
            "titre": "Calais-Nord, spring 1940 | StatsMaps",
            "texte": "Old Calais just before the attack of May 1940, rebuilt in 3D.",
            "description": "Calais-Nord in spring 1940, just before the German attack, rebuilt in 3D from period photographs: Place d’Armes, old town hall, Notre-Dame, lighthouse, Courgain and citadel. Explore it by day or night, and compare with the real photos.",
            "faits": [("Place", "Calais-Nord, the old town of Calais, France"), ("Period", "spring 1940"), ("Lost", "the old town hall, its belfry and almost all the houses"), ("Still standing", "the Tour du Guet, the lighthouse, Notre-Dame church (repaired) and the citadel ramparts")],
            "recit": ["This is old Calais just before the German attack: the Place d’Armes and its former town hall, Notre-Dame church, the lighthouse, the Courgain fishermen’s quarter and the citadel. The siege lasted from 22 to 26 May 1940.",
                      "On Place Richelieu, the large domed stone building is the post office. Opposite stood the Grand Hôtel, the largest in town, where Louis Blériot and Hubert Latham stayed in 1909 during their attempts to fly across the Channel.",
                      "The old town wall was already gone: it had been taken down bit by bit during the 19th century, and its northern side was razed in 1895. To the west, the citadel kept its ramparts and moat. A newer, poorly maintained line of defences surrounded the whole of Calais, including Saint-Pierre, beyond the edge of this model."],
            "photos": "Compare with period photos",
            "fiable_titre": "What is certain, and what isn’t",
            "fiable": "The monuments on the Place d’Armes, the post office, the houses at the entrance to Rue Royale, the street layout, Notre-Dame, the lighthouse and the citadel gate follow photographs, an old map and a 1950s aerial view. Dimensions are calculated from those images, so they are approximate. Notre-Dame also relies on photos of the church as repaired after the war. Several of these photos date from the early 20th century, so some signs and details may have changed by 1940. We found no photo of the front of the Grand Hôtel: its position is inferred from two postcards that appear to have been taken from its windows, its roof lantern from a third, and the rest is imagined. Also inferred or invented: all the other house fronts and their shops, in the style seen on the postcards, the courtyards, the buildings inside the citadel, the sheds, the exact position of the Hôtel de Guise, and some colours, including the lighthouse’s. The lights at night are there for effect: in wartime, towns had to black them out. We do not know whether any pieces of the old northern wall were still visible in 1940.",
            "sources": 'Sources: <a href="https://gallica.bnf.fr/ark:/12148/btv1b53218901p">Agence Rol, 1929 (Gallica)</a>, <a href="https://commons.wikimedia.org/wiki/Category:History_of_Calais">Wikimedia Commons</a>, <a href="https://gallica.bnf.fr/ark:/12148/btv1b53029698h">Calais-Saint-Pierre map (Gallica)</a>, <a href="https://remonterletemps.ign.fr/">IGN</a>, <a href="https://books.openedition.org/pur/195264">Presses universitaires de Rennes (ramparts)</a>, <a href="https://www.calaisxxl.com/wp-content/uploads/2025/02/Guide_VAH_Calais-Focus-Devoir-de-Memoire-39-45.pdf">City of Calais (1939-1945)</a>, <a href="https://sites-vauban.org/sites/default/files/sites-vauban/Calais.pdf">Vauban network (citadel)</a>, <a href="https://monumentum.fr/monument-historique/pa00108246/calais-eglise-notre-dame">Monumentum (Notre-Dame)</a>, <a href="https://histopale.net/les-archives/calais/la-rue-royale/">Histopale (Rue Royale)</a>, <a href="https://sites.google.com/site/calaisen1901/home/la-place-richelieu-le-parc">Calais en 1901 (Grand Hôtel)</a>, <a href="https://fr.wikipedia.org/wiki/Tour_du_Guet">Wikipedia</a>.',
        },
        "royal-picardy": {
            "slug": "royal-picardy",
            "nom": "Royal Picardy, Le Touquet",
            "nav": "Royal Picardy", "nav_court": "Royal Picardy",
            "h1": "The Royal Picardy, Le Touquet (1929-1968)",
            "titre": "The Royal Picardy, Le Touquet (1929-1968) | StatsMaps",
            "texte": "The giant grand hotel of Le Touquet-Paris-Plage, demolished in the late 1960s, rebuilt in 3D.",
            "description": "The Royal Picardy, a grand hotel in Le Touquet-Paris-Plage opened in 1929 and demolished in the late 1960s, rebuilt in 3D from period photographs. Move around it by day or night, and compare with the real photos.",
            "faits": [("Opened", "12 August 1929"), ("Architects", "Louis Debrouwer and Pierre Drobecq"), ("Size", "500 rooms, 50 suites, 9 floors"), ("Closed", "1951"), ("Demolished", "late 1960s"), ("There today", "a hotel management school")],
            "recit": ["Built in nine months by 1,200 workers, it billed itself as the largest and most luxurious hotel in the world: 120 lounges and boudoirs, a heated 25-metre pool, a hammam, a garage for 100 cars and a 6-hectare park.",
                      "The 1929 crash bankrupted it by 1931. Badly damaged during the war, it closed in 1951 and stood abandoned until it was demolished."],
            "photos": "Compare with period photos",
            "fiable_titre": "What is certain, and what isn’t",
            "fiable": "No dimensioned plan has been found. The size comes from IGN’s 1950-1965 aerial survey, and the façades from photographs taken in 1929-1930. The rear, rarely photographed, is partly inferred, and the colours are estimated: the photos are black and white, or hand-tinted.",
            "sources": 'Sources: <a href="https://fr.wikipedia.org/wiki/Royal_Picardy">Wikipedia</a>, <a href="https://commons.wikimedia.org/wiki/Category:Royal_Picardy">Wikimedia Commons</a>, <a href="https://gallica.bnf.fr/ark:/12148/bpt6k69626971">La Construction moderne (Gallica)</a>, <a href="https://remonterletemps.ign.fr/">IGN</a>. Less visible parts checked against <a href="http://www.notre-touquet-paris-plage.fr/Picardy.html">Patrice Crépin’s reconstruction</a> (2020).',
        },
        "pib-nominal": {
            "slug": "gdp",
            "nom": "GDP",
            "par": "GDP",
            "nav": "GDP", "nav_court": "GDP",
            "texte": "The size of each economy, in billions of current US dollars.",
        },
        "pib-ppa": {
            "slug": "gdp-ppp",
            "nom": "GDP at purchasing power parity",
            "par": "GDP at purchasing power parity (PPP)",
            "nav": "GDP (PPP)", "nav_court": "GDP PPP",
            "texte": "The size of each economy once the cost of living is taken into account, in international dollars.",
        },
        "pib-par-habitant": {
            "slug": "gdp-per-capita",
            "nom": "GDP per capita",
            "par": "GDP per capita",
            "nav": "GDP per capita", "nav_court": "GDP/cap.",
            "texte": "Wealth produced per person, in current US dollars.",
        },
        "pib-par-habitant-ppa": {
            "slug": "gdp-per-capita-ppp",
            "nom": "GDP per capita at purchasing power parity",
            "par": "GDP per capita at purchasing power parity (PPP)",
            "nav": "GDP per capita (PPP)", "nav_court": "GDP/cap. PPP",
            "texte": "Wealth produced per person once the cost of living is taken into account, in international dollars.",
        },
        "croissance": {
            "slug": "growth",
            "nom": "GDP growth",
            "par": "GDP growth",
            "nav": "Growth", "nav_court": "Growth",
            "texte": "Year-on-year change in real GDP, as a percentage.",
        },
        "inflation": {
            "slug": "inflation",
            "nom": "Inflation",
            "par": "inflation rate",
            "nav": "Inflation", "nav_court": "Inflation",
            "texte": "Year-on-year rise in consumer prices, as a percentage.",
        },
        "dette-publique": {
            "slug": "public-debt",
            "nom": "Public debt",
            "par": "gross public debt as a percentage of nominal GDP",
            "nav": "Public debt", "nav_court": "Debt",
            "texte": "Government debt, as a percentage of GDP.",
        },
        "millionnaires": {
            "slug": "millionaires",
            "nom": "Millionaires",
            "par": "number of millionaires",
            "nav": "Millionaires", "nav_court": "Millionaires",
            "texte": "How many adults are worth more than one million dollars.",
            "description": "The number of millionaires in each country, year by year since 2011: adults whose net worth exceeds one million dollars, from Credit Suisse and then UBS (Global Wealth Report). World ranking and change over time.",
        },
        "population": {
            "slug": "population",
            "nom": "Population",
            "par": "population",
            "nav": "Population", "nav_court": "Population",
            "texte": "How many people live in each country, in millions.",
        },
        "avions-de-combat": {
            "slug": "combat-aircraft",
            "nom": "Combat aircraft",
            "par": "number of combat aircraft",
            "nav": "Combat aircraft", "nav_court": "Aircraft",
            "texte": "How many fighters, multirole and attack aircraft each country has in service.",
            "description": "The number of combat aircraft in each country: fighters, multirole and attack aircraft in service with the air force and navy, from Wikipedia. World ranking.",
        },
        "restauration": {
            "slug": "restaurants",
            "nom": "Restaurants",
            "nav": "Restaurants", "nav_court": "Restaurants",
            "texte": "Restaurants, chain by chain, with opening hours and booking links.",
            "h1": "Map of the world’s restaurants",
            "titre": "Restaurant map — McDonald’s, Burger King, KFC, Starbucks, Texas Roadhouse, Buffalo Grill, Quick, In-N-Out, Supermac’s, Eddie Rocket’s, The Ivy, addresses, opening hours and booking | StatsMaps",
            "description": "A map of McDonald’s restaurants in more than 110 countries and territories, Burger King restaurants in nearly 130, KFC restaurants in more than 150, Starbucks coffee shops in nearly 90, Buffalo Grill in France, Quick in France, Belgium, Luxembourg and Morocco, In-N-Out Burger and Texas Roadhouse in the United States, Hungry Jack’s in Australia, Supermac’s and Eddie Rocket’s in Ireland, and The Ivy and The Ivy Asia restaurants in the United Kingdom and Ireland: address, opening hours, phone number, cuisine, owner and official website.",
        },
        "lignes-aeriennes": {
            "slug": "airline-routes",
            "nom": "Airline routes",
            "nav": "Airline routes", "nav_court": "Airline routes",
            "texte": "Every airport’s destinations, and the airlines that fly there.",
            "h1": "Map of airline routes",
            "titre": "Map of airline routes — every destination from Paris (Charles de Gaulle, Orly, Beauvais) and Nice, and the airlines that fly there | StatsMaps",
            "description": "A map of airline routes from Paris Charles de Gaulle (Roissy), Paris Orly, Paris Beauvais and Nice Côte d’Azur: every destination, the airlines that fly there with their logo and terminal, and new routes coming soon. Based on the airports’ official websites.",
        },
        "raffineries": {
            "slug": "oil-refineries",
            "nom": "Oil refineries",
            "nav": "Refineries",
            "nav_court": "Refineries",
            "texte": "Every oil refinery in the world, even closed ones, and who owns it.",
            "h1": "Map of the world’s oil refineries",
            "titre": "Map of the world’s oil refineries and their owners",
            "description": "A map of the world’s oil refineries: operating, closed or under construction, with the owner of each one and its capacity in barrels per day.",
        },
        "centrales-nucleaires": {
            "slug": "nuclear-power-plants",
            "nom": "Nuclear power plants",
            "nav": "Nuclear power plants",
            "nav_court": "Nuclear",
            "texte": "Every nuclear power plant in the world, even closed ones, and who owns it.",
            "h1": "Map of the world’s nuclear power plants",
            "titre": "Map of the world’s nuclear power plants and their owners",
            "description": "A map of the world’s nuclear power plants: operating, closed or under construction, with the owner of each one, its reactors and its capacity.",
        },
        "hotels": {
            "slug": "hotels",
            "nom": "Hotels",
            "nav": "Hotels", "nav_court": "Hotels",
            "texte": "The world’s hotels, open and under construction, with links to book them.",
            "h1": "Map of the world’s hotels",
            "titre": "Map of the world’s hotels — Aman, Janu, Belmond, Ritz-Carlton, Taj, Raffles, Club Med, Four Seasons, Dorchester Collection, Imperial Hotel, InterContinental, The Luxury Collection, Six Senses, Rosewood, Shangri-La, Waldorf Astoria, Mandarin Oriental, Corinthia, Oetker Hotels, Cheval Blanc, The Langham, The Peninsula, Bvlgari, Fairmont, Airelles, Red Carnation, Regent, Park Hyatt, St. Regis, Barrière, JW Marriott, Kempinski, Kimpton, W Hotels, Conrad, Dan Hotels, Curio Collection, Holiday Inn, Banyan Tree, Oberoi, Rocco Forte, B&B Hotels, Holiday Inn Express, Maybourne, The Pig, Exclusive Collection, Iconic Hotels, Autograph Collection, Sofitel, Holiday Inn Club Vacations, Grand Hyatt, ibis Styles, ibis budget, ibis, Le Méridien, Westin, Hastings Hotels, Wanda Reign, Jumeirah, hotelF1, NIHI, Hilton, Canopy, Hyatt Regency, BD Hotels, JK Hotel Group, Nobu, DoubleTree, Mama Shelter, The Hoxton, Signiel, The Grand Lotte, Lotte Hotels, Art Villas, L7 Hotels, Lotte City Hotels, Lotte Resort, Breev, Scandic Hotels, Holiday Inn - the niu, Faena, Warner Hotels, voco, Mercure and Grand Mercure, open and under construction | StatsMaps",
            "description": "A map of Aman, Janu, Belmond, Ritz-Carlton, Taj, Raffles, Club Med, Four Seasons, Dorchester Collection, Imperial Hotel, InterContinental, The Luxury Collection, Six Senses, Rosewood, Shangri-La, Waldorf Astoria, Mandarin Oriental, Corinthia, Oetker, Cheval Blanc, The Langham, The Peninsula, Bvlgari, Fairmont, Airelles, Red Carnation, Regent, Park Hyatt, St. Regis, Barrière, JW Marriott, Kempinski, Kimpton, W Hotels, Conrad, Dan Hotels, Curio Collection, Holiday Inn, Banyan Tree, Oberoi, Rocco Forte, B&B Hotels, Holiday Inn Express, Maybourne, The Pig, Exclusive Collection, Iconic Hotels, Autograph Collection, Sofitel, Holiday Inn Club Vacations, Grand Hyatt, ibis Styles, ibis budget, ibis, Le Méridien, Westin, Hastings Hotels, Wanda Reign, Jumeirah, hotelF1, NIHI, Hilton, Canopy, Hyatt Regency, BD Hotels, JK Hotel Group, Nobu, DoubleTree, Mama Shelter, The Hoxton, Signiel, The Grand Lotte, Lotte Hotels, Art Villas, L7 Hotels, Lotte City Hotels, Lotte Resort, Breev, Scandic Hotels, Holiday Inn - the niu, Faena, Warner, voco, Mercure, Grand Mercure and Novotel hotels around the world, plus the Ritz Paris and the Ritz London, open and under construction: for each one, its official website, its email address and links to book on Agoda, Booking.com, Expedia, Hotels.com and Trip.com.",
        },
        "grands-magasins": {
            "slug": "department-stores",
            "nom": "Department stores, shopping centres and outlets",
            "nav": "Department stores",
            "nav_court": "Department stores",
            "texte": "Department stores, shopping centres and outlets, open and closed, and who owns them.",
            "h1": "Map of department stores, shopping centres and outlets",
            "titre": "Map of the world’s department stores, shopping centres and outlets | StatsMaps",
            "description": "A map of department stores, shopping centres and outlets: KaDeWe in Berlin, Harrods, Selfridges, Liberty and Fortnum & Mason in London, Le Bon Marché, La Samaritaine, Printemps, Galeries Lafayette and Le BHV Marais in Paris, Saks Fifth Avenue and Macy’s in New York. Opening and closing dates, owner and official website.",
        },
        "artisanats": {
            "slug": "crafts",
            "nom": "Crafts",
            "nav": "Crafts", "nav_court": "Crafts",
            "texte": "The great craft makers, where they work and who owns them.",
            "h1": "Map of the world’s crafts",
            "titre": "Map of the world’s crafts — where they are made and who owns them | StatsMaps",
            "description": "A map of the world’s craft makers: Waterford, Cristal d’Arques and Duralex. For each one, where it is made, its owner and its official website.",
        },
        "marques": {
            "slug": "brands",
            "nom": "Brands",
            "nav": "Brands", "nav_court": "Brands",
            "texte": "Where the great brands are based, and who owns them.",
            "h1": "Map of the world’s brands",
            "titre": "Map of the world’s brands — where they are based and who owns them | StatsMaps",
            "description": "A map of the world’s great brands: Louis Vuitton, Hermès, Chanel, Burberry, Mulberry, Strathberry, Holzweiler, Dale of Norway, Barbour, BOSS, HUGO, Aritzia, Primark, New Yorker, Lululemon, Gymshark, Nike, Converse, WAHHID, 66°North, L.L.Bean, The North Face, Carhartt, Merrell, Ralph Lauren, Zara, Balenciaga, Christian Louboutin, Versace, BIOEFFECT, Guerlain, Karl Lagerfeld, Dior, Gucci, Uniqlo, Jim Thompson, Havaianas, Pull&Bear, Prada, Tommy Hilfiger, Calvin Klein, Bvlgari, Cartier, Tiffany & Co., Van Cleef & Arpels, Armani, Loro Piana, Rolex, Daniel Wellington, G-SHOCK, Seiko, Dolce & Gabbana, Yves Saint Laurent, Givenchy, Patek Philippe, Jacquemus, Chloé, Emporio Armani, Shiseido, Shu Uemura, Bershka, Mango, Stradivarius, Saint Javelin, Loewe, Levi’s, L’Oréal Paris, SkinCeuticals, Ole Henriksen, Estée Lauder, Clinique, Aveda, The Ordinary, Weleda, Babor, Miu Miu, Massimo Dutti, Celine, H&M, COS, Aspinal of London, Abercrombie & Fitch, Gap, Skims, Shein, Cécred, Martine Cosmetics, The Body Shop, Fenty Beauty, MAC, Paula's Choice, By Terry, Head & Shoulders, Peter Thomas Roth, Lancôme, Didriksons, Kenzo, Fendi, Marc Jacobs, Chaumet, Thomas Pink, Kiabi, Brioni, Canada Goose, Arc'teryx, Viberg, Columbia, Osprey, Patagonia, Fjällräven, Halti, Aigle, Acne Studios, Lacoste, Superdry, Tom Ford, Armand Thiery, Lilysilk, Lush, Lisa Eldridge, American Eagle Outfitters, Jo Malone London, Rhode, Rare Beauty, Salomon, Crocs, Diptyque, Jeffree Star Cosmetics, Annick Goutal, Off-White, Gemmyo, Mauboussin, Festina, Besson Chaussures, Tous Imparfaits, Puma, Adidas, J.M. Weston, Birkenstock, La Sportiva, Le Soulor, Hoka, Ouai, Schwarzkopf, Hollister, Urban Outfitters, Danner, Valentino, Misci, Etro, Lucas Tremsal, Maison Margiela, Marni, Viktor & Rolf, Max Mara, Dr. Martens, Solovair, J.Crew, Sandro, Sanjo, Rouje, Sézane, New Balance, Darphin, Medik8, Skin Rocks, Elemis, Kiko Milano, Penhaligon's, Maia Active, Songmont, Laopu Gold, Icicle, Mao Geping, Bosideng, Kookaï, Naf Naf, Morgan, Promod, Zadig & Voltaire, Kylie Cosmetics, Zeeman, L'Occitane en Provence, Melvita, Brandy Melville, Balmain, Courrèges, Innangelo, Paco Rabanne, Erborian, La Roche-Posay, CeraVe, e.l.f. Beauty, Huda Beauty, For.me, r.e.m. beauty, Haus Labs, Sisley, Celio, Jules, Rowie, Velvet Canyon, Juicy Couture, Rossi Boots, Rituals, Berluti, Bottega Veneta, Philipp Plein, Moschino, Giuseppe Zanotti, Roberto Cavalli, Jennyfer, Kaporal, IKKS, The Kooples, Calzedonia, Hunkemöller, Undiz, Diesel, L:A Bruket, ARKET, Bonobo, Reebok, Etam, La Mer, Oxbow, Makeup by Mario, essence, Anastasia Beverly Hills, Victoria Beckham, Mario Badescu, Ice-Watch, Hôtel Mahfouf, ONI, KVD Beauty, Victoria Beckham Beauty, Bioderma, Neutrogena, Beauty of Joseon, Klorane, Quiksilver, Billabong, Roxy, khadi, Inextenso, Medicube, Barbara Gould, Pimkie, Tape à l'œil, Lee Cooper, Everlane, Longchamp, Hairborist, Olive Clothing, Bobbi Brown, Les Secrets de Loly, Institut Esthederm, Typology, Skin & Out, Caudalie, Nuxe, Vichy, Avène, BZB, Swarovski, Garnier, Nivea, Histoire d’Or, Le Manège à Bijoux, Pandora, Jerem, Hardrige, Asics, Okaïdi, Mixa, Julien d’Orcel, NIOD, Yves Rocher, Lalique, Jean Paul Gaultier, Genosys, Florasis, Michael Van Clarke, Redken, K18, Olaplex, Living Proof, Le Slip Français, Color Wow, L’Oréal Professionnel, Kérastase, La Bonne Brosse, Mason Pearson, L’Artisan Brossier, OGX, amika, Wet Brush, iSeelk, Leonor Greyl, Eugène Perma, Laura Mercier, rom&nd, Sephora Collection, Maybelline, Natasha Denona, Mistine, VIOLETTE_FR, JOD, Charlotte Tilbury, SheenEffect, Skintific, JLo Beauty, About Tone, numbuzin, Morphe, Painted, Knock Bodycare, NYX Professional Makeup, Moira Cosmetics, Wonderskin, Artdeco, Catrice, Yves Saint Laurent Beauty, Haruharu Wonder, Moonshine, Aroma-Zone, The White Company, Voluspa, Skandinavisk, SVR, Franck Provost, Alexander McQueen, Arencia, Anua, Yepoda, COSRX, Comme des Garçons, Stella McCartney, Delvaux, Aran Crafts, Glossier, Hourglass, Space NK, Elizabeth Arden, Revlon, Timberland, Patrick Ta, Farm Rio, ONE/SIZE by Patrick Starrr, Elizabeth Scarlett, Refy, Tower 28, Nina Ricci, Cache Cache, Drunk Elephant, LC Waikiki, Perricone MD, Frescobol Carioca, Carnan, Haight, Lenny Niemeyer, Pierre Cardin, La Perla, Parfums Godet, Stéphanie de Bruijn, Forever 21, Hervé Léger, Cambridge Satchel, Smythson, Skin Office Paris, Respire, Vivaia, Holland Cooper, Zulu & Zephyr, Bonds, Leonchenko, Goyard, Sol de Janeiro, Sunday Riley, Rains, New Look, Eucerin, Mahogany Cachemire, Cien, Jovoy, Ray-Ban, Eastpak, Isabel Marant, SkinCycles, Dr. Jetske Ultee, Dr Sam's, bareMinerals, Schiaparelli, Manish Malhotra, Abu Jani Sandeep Khosla, Azorte, Cover Story, AJIO, Sabyasachi, Ermenegildo Zegna, Brooks Brothers, Ferragamo, Moncler, Tod's, Ermanno Scervino, Boodles, Trudon, Focus Skincare, Byredo, Serge Lutens, L'Artisan Parfumeur, Mancera, Carolina Herrera, Kayali, Dries Van Noten, Emirates Pride, Kilian Paris, Maison Francis Kurkdjian, Alexandre.J, Coelia, Mugler, Ella K, Bon Parfumeur, Parfums de Marly, The Row, Cadum, Louis Gabriel Nouchi, Atelier Materi, Liquides Imaginaires, Akro, Nobile 1942, Rochas, Weekday, Sandqvist, Moon Boot, Le Couvent, Sprekenhus, Too Faced, Urban Decay, Patou, Azzaro, Amouage, Yankee Candle, La Prairie, Frédéric Malle, Victoria's Secret, Roger Vivier, Ducray, John Frieda, Léa Nature, Kiehl's, Christian Lacroix, Fragonard, Michael Kors, Boucheron, Browns, Buccellati, Chatila, Montblanc, Georg Jensen, Chopard, Alaïa, Anthropologie, Mappin & Webb, Ferrari, FOPE, De Beers, Jennifer Chamandi, Richard Mille, Boghossian, Vacheron Constantin, A. Lange & Söhne, Jahan, Stefano Ricci, Hamilton, Dubarry of Ireland, American Crew, Audemars Piguet, DAKS, OMEGA, Jaeger-LeCoultre, Herno, Akris, David Morris, Mikimoto, Graff, Moussaieff, Harry Winston, TASAKI, Breguet, Blancpain, Hublot, Hirsh London, Swatch, Garrard, G. Collins & Sons, Jimmy Choo, Aquazzura, Panerai, Pomellato, Zilli, IWC Schaffhausen, Brunello Cucinelli, Jil Sander, Church's, Breitling, Swaine, Canali, Pal Zileri, Del Core, Nicoli, Issey Miyake, Missoni, Flower Knows, Kısmet by Milka, The Diamond Lab, Dsquared2, Pouchard, Marc-Antoine Barrois, Lyle & Scott, Belstaff, G.H. Bass, UGG, Castore, Balmain Beauty, Ciele Cosmetics, Cotopaxi, Pat McGrath Labs, Paraboot, Make Up For Ever, EltaMD, Project Reef, Kevyn Aucoin, Magee, Foxford, Valusis, Jacob & Co, Rovero, Pequignet, Avoca, Florence by Mills, Enchantée by Kam, Filson, Paul Smith, Ted Baker, Fred Perry, Milbon, Eagle Creek, Rab and Eddie Bauer. For each one, its headquarters, its owner and its official website.",
        },
        "autoroutes": {
            "slug": "motorways",
            "nom": "Motorways",
            "nav": "Motorways", "nav_court": "Motorways",
            "texte": "Every motorway in the world: toll-free, toll and under construction.",
            "h1": "Map of the world’s motorways",
            "titre": "Map of the world’s motorways — toll-free, toll and under construction | StatsMaps",
            "description": "A map of every motorway in the world, from OpenStreetMap: toll-free in green, toll roads in yellow, under construction in orange. Countries ranked by kilometres of motorway, per inhabitant, share of toll roads and construction.",
        },
        "metro": {
            "slug": "metro",
            "nom": "Metros",
            "nav": "Metros", "nav_court": "Metros",
            "texte": "Every city in the world with a metro, line by line and in its real colours.",
            "h1": "Map of the world’s metro systems",
            "titre": "Map of the world’s metro systems — every line, city by city | StatsMaps",
            "description": "A map of every metro system in the world: 200 cities, each line in its official colour, and the sections under construction. Countries ranked by number of systems, kilometres, stations and lines.",
        },
        "dirigeants": {
            "slug": "leaders",
            "nom": "World leaders",
            "nav": "Leaders", "nav_court": "Leaders",
            "texte": "The face of the person who leads each country, and since when.",
            "h1": "Map of world leaders",
            "titre": "Map of world leaders — who leads each country, and since when | StatsMaps",
            "description": "The map of world leaders: the face, the office and the date of accession of the person who actually leads each country, from the longest-serving to the most recent.",
        },
        "dirigeants-regions": {
            "slug": "regional-leaders",
            "nom": "Regional leaders",
            "nav": "Regional leaders", "nav_court": "Regions",
            "texte": "Governors, premiers, chief ministers, regional presidents: the face of who leads each region.",
            "h1": "Map of regional leaders",
            "titre": "Map of regional leaders — governors, premiers, chief ministers, regional presidents | StatsMaps",
            "description": "Who leads each US, Brazilian, Indian and Australian state, Canadian province and French region: the face, the office and the date of accession, from the longest-serving to the most recent.",
        },
        "banques": {
            "slug": "banks",
            "nom": "Banks",
            "nav": "Banks", "nav_court": "Banks",
            "texte": "Each bank at the address of its headquarters, with its logo and its owners.",
            "h1": "Map of banks around the world",
            "titre": "Map of banks and their owners | StatsMaps",
            "description": "A map of major banks: their headquarters, official name, main shareholders, and whether they belong to a state. Santander, BBVA, Nordea, Commonwealth Bank, PrivatBank…",
        },
        "entreprises": {
            "slug": "listed-companies",
            "nom": "Listed companies",
            "nav": "Companies", "nav_court": "Companies",
            "texte": "Every company listed on a stock exchange, at the address of its headquarters, with its logo.",
            "h1": "Map of listed companies",
            "titre": "Map of listed companies — their headquarters worldwide | StatsMaps",
            "description": "A map of more than 10,000 companies listed on stock exchanges around the world, each one at the address of its headquarters, with its logo. Filter by sector (banking, media, artificial intelligence…) and by stock exchange (New York, Paris, Tokyo…).",
        },
    },
})

# ==========================================================================
#  LES ANCIENNES LANGUES
#
#  Jusqu'au 20 novembre 2026, le site existait aussi en ukrainien, allemand,
#  espagnol, italien, portugais, polonais, japonais, coréen, turc, hindi et
#  arabe. Google connaît ces adresses, et des gens les ont peut-être gardées
#  en favori. Plutôt qu'une page d'erreur, chacune devient une petite page de
#  RENVOI vers la même page en anglais : on y arrive, et on repart aussitôt.
#
#  Le renvoi est écrit de trois façons, pour qu'il marche partout :
#    · <meta http-equiv="refresh"> ... que Google lit comme un déménagement
#                                      définitif, et qui marche sans JavaScript ;
#    · location.replace() ............ plus rapide, et qui ne laisse pas la
#                                      page de renvoi dans l'historique (le
#                                      bouton « retour » ne ramène pas dessus) ;
#    · un lien ordinaire ............. au cas où les deux premiers échouent.
#
#  Le tableau : dossier de la langue -> { adresse de la page dans ce dossier :
#  clef de la page anglaise }. "" est l'accueil de la langue.
# ==========================================================================

ANCIENNES_LANGUES = {}
for _dossier, _pages in [
    ("ua", ["", "ekonomika", "demohrafiia", "vvp", "vvp-pks", "vvp-na-osobu",
            "vvp-na-osobu-pks", "zrostannia", "infliatsiia", "naselennia"]),
    ("de", ["", "wirtschaft", "demografie", "nominales-bip", "bip-kkp", "bip-pro-kopf",
            "bip-pro-kopf-kkp", "bip-wachstum", "inflation", "bevoelkerung"]),
    ("es", ["", "economia", "demografia", "pib-nominal", "pib-ppa", "pib-per-capita",
            "pib-per-capita-ppa", "crecimiento-pib", "inflacion", "poblacion"]),
    ("it", ["", "economia", "demografia", "pil-nominale", "pil-ppa", "pil-pro-capite",
            "pil-pro-capite-ppa", "crescita-pil", "inflazione", "popolazione"]),
    ("pt", ["", "economia", "demografia", "pib-nominal", "pib-ppc", "pib-per-capita",
            "pib-per-capita-ppc", "crescimento-pib", "inflacao", "populacao"]),
    ("pl", ["", "gospodarka", "demografia", "pkb-nominalne", "pkb-psn", "pkb-na-mieszkanca",
            "pkb-na-mieszkanca-psn", "wzrost-pkb", "inflacja", "ludnosc"]),
    ("ja", ["", "economy", "demographics", "nominal-gdp", "gdp-ppp", "gdp-per-capita",
            "gdp-per-capita-ppp", "gdp-growth", "inflation", "population"]),
    ("ko", ["", "economy", "demographics", "nominal-gdp", "gdp-ppp", "gdp-per-capita",
            "gdp-per-capita-ppp", "gdp-growth", "inflation", "population"]),
    ("tr", ["", "ekonomi", "demografi", "nominal-gsyih", "gsyih-sagp", "kisi-basi-gsyih",
            "kisi-basi-gsyih-sagp", "gsyih-buyumesi", "enflasyon", "nufus"]),
    ("hi", ["", "economy", "demographics", "nominal-gdp", "gdp-ppp", "gdp-per-capita",
            "gdp-per-capita-ppp", "gdp-growth", "inflation", "population"]),
    ("ar", ["", "economy", "demographics", "nominal-gdp", "gdp-ppp", "gdp-per-capita",
            "gdp-per-capita-ppp", "gdp-growth", "inflation", "population"]),
]:
    # Les dix pages étaient, dans cet ordre, dans toutes les langues :
    # l'accueil, deux rubriques, puis les sept cartes.
    _cibles = [("accueil", None), ("categorie", "economie"), ("categorie", "demographie"),
               ("carte", "pib-nominal"), ("carte", "pib-ppa"),
               ("carte", "pib-par-habitant"), ("carte", "pib-par-habitant-ppa"),
               ("carte", "croissance"), ("carte", "inflation"), ("carte", "population")]
    ANCIENNES_LANGUES[_dossier] = dict(zip(_pages, _cibles))

MODELE_RENVOI = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>StatsMaps</title>
  <link rel="canonical" href="{url}">
  <meta http-equiv="refresh" content="0; url={cible}">
  <script>location.replace("{cible}");</script>
</head>
<body>
  <a href="{cible}">StatsMaps</a>
</body>
</html>
"""


# ==========================================================================
#  LES MODÈLES HTML
#
#  Écrits une seule fois. Les {accolades} sont remplies plus bas.
#  Attention en les modifiant : ce sont les 130 pages du site qui changent.
# ==========================================================================

MODELE_CARTE = """<!DOCTYPE html>
<html lang="{hreflang}"{rtl}>
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>{titre}</title>
  <meta name="description" content="{description}">
  <meta name="theme-color" content="#ffffff">
  <link rel="canonical" href="{url}">
{alternates}
  <link rel="icon" href="{base}favicon.svg" type="image/svg+xml">
  <meta property="og:title" content="{og_titre}">
  <meta property="og:description" content="{description}">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{url}">
  <link rel="preload" href="{base}data/pays.json" as="fetch" crossorigin>
  <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/maplibre-gl/{maplibre}/maplibre-gl.css">
  <link rel="stylesheet" href="{base}assets/css/style.css">
  <script src="{base}assets/js/theme.js"></script>
</head>
<body class="page-carte" data-indicateur="{indicateur}" data-langue="{code}" data-base="{base}">

{entete}
  <div class="zone-carte">
    <div id="carte"></div>

    <button class="bouton-icone bouton-panneau" id="bouton-panneau" type="button" aria-expanded="false" aria-controls="panneau"></button>

    <aside class="panneau" id="panneau">
      <div class="panneau__entete">
        <h1 class="panneau__titre" id="titre-panneau">{h1}</h1>
        <div class="panneau__soustitre" id="compteur-pays"></div>
{variantes}        <input class="panneau__recherche" id="recherche" type="search" autocomplete="off" spellcheck="false">
      </div>
      <ul class="classement" id="classement"></ul>
      <div class="panneau__pied" id="source"></div>
    </aside>

    <div class="legende" id="legende"></div>

    <div class="annees">
      <div class="annees__haut">
        <span class="annees__valeur nombre" id="annee-valeur">—</span>
        <span class="annees__etiquette" id="annee-etiquette"></span>
      </div>
      <input type="range" id="curseur-annee" min="1980" max="2031" step="1" value="2025">
      <div class="annees__bornes"><span id="annee-min"></span><span id="annee-max"></span></div>
    </div>

    <div class="chargement" id="chargement">…</div>
  </div>

  <script src="{base}assets/js/drapeaux.js"></script>
  <script src="{base}assets/js/territoires.js"></script>
  <script src="{base}assets/js/i18n.js"></script>
  <script src="{base}assets/js/barre.js"></script>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/maplibre-gl/{maplibre}/maplibre-gl.js"></script>
  <script src="{base}assets/js/comparateur.js"></script>
  <script src="{base}assets/js/carte.js"></script>
</body>
</html>
"""

# La carte des métros a son propre modèle. Elle ressemble beaucoup aux autres —
# même barre du haut, même panneau, même légende — mais trois choses en moins et
# une en plus :
#   · PAS de curseur des années : un réseau de métro n'a pas de série annuelle,
#     il a un état, celui d'aujourd'hui ;
#   · PAS de comparateur ni d'onglets « Pic » : on ne compare pas deux métros
#     comme deux PIB ;
#   · une rangée de CRITÈRES à la place, pour classer les pays de cinq façons ;
#   · un bouton de retour, qui ramène de la fiche d'une ville au classement.
MODELE_METRO = """<!DOCTYPE html>
<html lang="{hreflang}"{rtl}>
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>{titre}</title>
  <meta name="description" content="{description}">
  <meta name="theme-color" content="#ffffff">
  <link rel="canonical" href="{url}">
{alternates}
  <link rel="icon" href="{base}favicon.svg" type="image/svg+xml">
  <meta property="og:title" content="{og_titre}">
  <meta property="og:description" content="{description}">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{url}">
  <link rel="preload" href="{base}{precharge}" as="fetch" crossorigin>
  <link rel="preload" href="{base}data/pays.json" as="fetch" crossorigin>
  <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/maplibre-gl/{maplibre}/maplibre-gl.css">
  <link rel="stylesheet" href="{base}assets/css/style.css">
  <script src="{base}assets/js/theme.js"></script>
</head>
<body class="page-carte{osm}{satellite}" data-indicateur="{indicateur}" data-langue="{code}" data-base="{base}">

{entete}
  <div class="zone-carte">
    <div id="carte"></div>

    <button class="bouton-icone bouton-panneau" id="bouton-panneau" type="button" aria-expanded="false" aria-controls="panneau"></button>

    <aside class="panneau" id="panneau">
      <div class="panneau__entete">
        <h1 class="panneau__titre" id="titre-panneau">{h1}</h1>
        <div class="panneau__soustitre" id="compteur-pays"></div>
        <div class="onglets onglets--criteres" id="criteres" role="group"></div>
        <button class="panneau__retour" id="retour" type="button" hidden></button>
        <input class="panneau__recherche" id="recherche" type="search" autocomplete="off" spellcheck="false">
      </div>
      <ul class="classement" id="classement"></ul>
      <div class="panneau__pied" id="source"></div>
    </aside>

{legende}    <div class="chargement" id="chargement">…</div>
  </div>

  <script src="{base}assets/js/drapeaux.js"></script>
  <script src="{base}assets/js/territoires.js"></script>
  <script src="{base}assets/js/i18n.js"></script>
  <script src="{base}assets/js/barre.js"></script>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/maplibre-gl/{maplibre}/maplibre-gl.js"></script>
{scripts_fond}  <script src="{base}assets/js/{moteur}"></script>
</body>
</html>
"""

# Un bâtiment disparu, reconstruit en 3D (assets/js/reconstitution.js).
MODELE_3D = """<!DOCTYPE html>
<html lang="{hreflang}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>{titre}</title>
  <meta name="description" content="{description}">
  <meta name="theme-color" content="#ffffff">
  <link rel="canonical" href="{url}">
{alternates}
  <link rel="icon" href="{base}favicon.svg" type="image/svg+xml">
  <meta property="og:title" content="{titre}">
  <meta property="og:description" content="{description}">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{url}">
  <link rel="stylesheet" href="{base}assets/css/style.css">
  <script src="{base}assets/js/theme.js"></script>
</head>
<body class="page-carte page-3d" data-langue="{code}" data-base="{base}">

{entete}
  <div class="zone-carte">
    <div id="scene"></div>
    <img id="calque" alt="" hidden>

    <button class="bouton-icone bouton-panneau" id="bouton-panneau" type="button" aria-expanded="false" aria-controls="panneau"></button>

    <aside class="panneau" id="panneau">
      <div class="panneau__entete">
        <h1 class="panneau__titre">{h1}</h1>
      </div>
      <div class="recit">
        <dl>
{faits}
        </dl>
{recit}
        <h2>{photos}</h2>
        <div class="photos" id="photos"></div>
        <h2>{fiable_titre}</h2>
        <p>{fiable}</p>
      </div>
      <div class="panneau__pied">{sources}</div>
    </aside>

    <div class="vues" id="vues" role="group" aria-label="{vues_label}"></div>
    <div class="reglette" id="reglette" hidden>
      <div class="reglette__ligne">
        <span>3D</span>
        <input id="fondu" type="range" min="0" max="100" value="50" aria-label="{fondu_label}">
        <span>{photo_mot}</span>
        <button class="vue" id="fermer-photo" type="button">{fermer}</button>
      </div>
      <a id="credit-photo" target="_blank" rel="noopener"></a>
    </div>

{indice}    <div class="chargement" id="chargement" role="status">0 %</div>
  </div>

  <script src="{base}assets/js/barre.js"></script>
  <script src="{base}assets/js/three.js"></script>
  <script src="{base}assets/js/batisseur.js"></script>
  <script src="{base}assets/js/matieres.js"></script>
{modele}
  <script src="{base}assets/js/reconstitution.js"></script>
</body>
</html>
"""
TEXTES_3D = {
    "fr": {"vues_label": "Points de vue", "fondu_label": "Passer de la 3D à la photo", "photo_mot": "Photo", "fermer": "Fermer"},
    "en": {"vues_label": "Viewpoints", "fondu_label": "Fade between 3D and photo", "photo_mot": "Photo", "fermer": "Close"},
}

# L'accueil et les pages de catégorie partagent le même modèle : une phrase
# d'introduction, puis une grille de vignettes. Seul ce qu'il y a DANS les
# vignettes change — des catégories sur l'accueil, des cartes ailleurs.
MODELE_VIGNETTES = """<!DOCTYPE html>
<html lang="{hreflang}"{rtl}>
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{titre}</title>
  <meta name="description" content="{description}">
  <meta name="theme-color" content="#ffffff">
  <link rel="canonical" href="{url}">
{alternates}
  <link rel="icon" href="{base}favicon.svg" type="image/svg+xml">
  <meta property="og:title" content="{titre}">
  <meta property="og:description" content="{description}">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{url}">
  <link rel="stylesheet" href="{base}assets/css/style.css">
  <script src="{base}assets/js/theme.js"></script>
</head>
<body class="page-terre">

{entete}
  <main class="accueil">
{tete}{recherche}

    <div class="vignettes">
{vignettes}
    </div>
  </main>

{pied}
  <script src="{base}assets/js/barre.js"></script>
{script_recherche}</body>
</html>
"""

# LA BARRE DE RECHERCHE DE L'ACCUEIL (demande d'Antonin du 24 décembre 2026)
# Des mots que l'on peut taper sans qu'ils soient dans le nom de la carte. Le
# nom de la rubrique, la phrase et la description de la carte sont cherchés
# aussi : inutile de les répéter ici (« Zara » est déjà dans la description
# des marques). Une nouvelle carte est trouvée même sans ligne ci-dessous.
MOTS_RECHERCHE = {
    "fr": {
        "pib-nominal": "produit intérieur brut richesse économie nominal dollars FMI",
        "pib-ppa": "PPA produit intérieur brut richesse coût de la vie FMI",
        "pib-par-habitant": "produit intérieur brut richesse niveau de vie nominal FMI",
        "patrimoine-disparu": "monuments bâtiments détruits démolis reconstitution 3D histoire ancien",
        "calais-avant-guerre": "Calais-Nord place d’Armes ancien hôtel de ville beffroi tour du Guet rue Royale musée église Notre-Dame phare Courgain citadelle muraille remparts Hôtel de Guise parc Richelieu hôtel des Postes Grand Hôtel Blériot Latham siège mai 1940 guerre 1939 1940 3D reconstitution détruit patrimoine disparu",
        "royal-picardy": "hôtel palace Touquet Paris-Plage Pas-de-Calais Debrouwer Drobecq 3D reconstitution détruit démoli patrimoine disparu",
        "pib-par-habitant-ppa": "PPA produit intérieur brut richesse niveau de vie coût FMI",
        "croissance": "récession économie FMI",
        "inflation": "hausse des prix coût de la vie FMI",
        "dette-publique": "endettement État déficit emprunt FMI",
        "millionnaires": "riches fortune argent milliardaires UBS",
        "population": "habitants démographie nombre de personnes gens",
        "metro": "métropolitain transports stations lignes train souterrain RATP subway",
        "autoroutes": "routes péage voiture conduire",
        "raffineries": "pétrole raffinerie essence carburant gazole diesel usine énergie compagnies pétrolières TotalEnergies Shell Esso ExxonMobil BP propriétaire",
        "centrales-nucleaires": "nucléaire atome atomique réacteur uranium électricité énergie EPR EDF Chornobyl Tchernobyl Fukushima Flamanville Fessenheim Three Mile Island Zaporijjia Rosatom AIEA propriétaire",
        "hotels": "hébergement dormir réserver chambre luxe palace vacances",
        "restauration": "mcdonald's mcdonalds mcdo macdo burger king bk whopper hungry jack's jacks kfc poulet frit kentucky starbucks café coffee quick giant buffalo grill steak grillades in-n-out in n out burger supermac's supermacs eddie rocket's rockets irlande texas roadhouse fast-food restaurants manger dîner déjeuner cuisine brasserie table réserver chaînes horaires",
        "lignes-aeriennes": "avion vols aéroport compagnies destinations Paris CDG Roissy Orly Beauvais Nice voyage",
        "grands-magasins": "shopping boutiques mall galerie marchande outlet village de marques magasins d'usine Kaufhaus des Westens KaDeWe Fortnum Mason Harrods Selfridges Liberty Bon Marché Samaritaine Printemps Haussmann Galeries Lafayette BHV Marais Bazar de l'Hôtel de Ville Saks Fifth Avenue Macy's Macys Paris Londres Berlin New York",
        "artisanats": "artisan artisanat métiers d'art savoir-faire manufacture cristal cristallerie verre verrerie vaisselle verres Arc Luminarc Irlande propriétaire",
        "marques": "magasins boutiques vêtements mode luxe beauté cosmétiques chaussures montres bijoux siège propriétaire",
        "banques": "banque argent finance crédit compte sièges actionnaires propriétaire État Commonwealth Bank of Australia CommBank CBA Westpac Macquarie ANZ National Australia Bank NAB Nordea DNB Danske Bank CaixaBank La Caixa BBVA Banco Bilbao Vizcaya Argentaria Banco Santander Optima bank PrivatBank ПриватБанк Erste Bank Erste Group Sberbank Сбербанк VTB ВТБ T-Bank Tinkoff Т-Банк Alfa-Bank Альфа-Банк UBS Credit Suisse Raiffeisen Banco do Brasil Itaú Unibanco Itau Bradesco Intesa Sanpaolo JPMorgan Chase JP Morgan Goldman Sachs Wells Fargo First Abu Dhabi Bank FAB Qatar National Bank QNB State Bank of India SBI BlackRock State Street",
        "entreprises": "bourse actions sociétés sièges capitalisation",
        "dirigeants": "présidents premiers ministres rois chefs d'État gouvernement politique",
        "dirigeants-regions": "gouverneurs provinces États présidents de région Inde Canada Australie États-Unis France",
        "avions-de-combat": "armée chasseurs Rafale F-35 F-16 militaire aviation défense guerre",
    },
    "en": {
        "patrimoine-disparu": "lost heritage monuments buildings destroyed demolished 3D reconstruction history",
        "calais-avant-guerre": "Calais old town hall belfry Place d’Armes watchtower Tour du Guet Rue Royale Notre-Dame church lighthouse Courgain citadel city wall ramparts Hôtel de Guise post office Grand Hôtel Blériot Latham siege May 1940 war 1939 1940 3D reconstruction destroyed lost heritage",
        "royal-picardy": "grand hotel palace Le Touquet Paris-Plage France Debrouwer Drobecq 3D reconstruction destroyed demolished lost heritage",
        "pib-nominal": "gross domestic product wealth economy nominal dollars IMF",
        "pib-ppa": "PPP gross domestic product wealth cost of living IMF",
        "pib-par-habitant": "gross domestic product wealth standard of living nominal IMF",
        "pib-par-habitant-ppa": "PPP gross domestic product wealth standard cost of living IMF",
        "croissance": "recession economy IMF",
        "inflation": "rising prices cost of living IMF",
        "dette-publique": "government national debt deficit borrowing IMF",
        "millionnaires": "rich wealth money fortune billionaires UBS",
        "population": "inhabitants people demographics",
        "metro": "subway underground tube transit stations lines train",
        "autoroutes": "highways freeways roads toll car driving",
        "raffineries": "petroleum refinery petrol gasoline fuel diesel plant energy oil companies TotalEnergies Shell Esso ExxonMobil BP owner",
        "centrales-nucleaires": "nuclear atomic reactor uranium electricity energy power station EPR EDF Chornobyl Chernobyl Fukushima Three Mile Island Zaporizhzhia Rosatom IAEA owner",
        "hotels": "accommodation stay book room luxury palace holiday",
        "restauration": "mcdonald's mcdonalds burger king bk whopper hungry jack's jacks kfc kentucky fried chicken starbucks coffee cafe quick giant buffalo grill steakhouse in-n-out in n out burger supermac's supermacs eddie rocket's rockets ireland texas roadhouse fast food eat dining dinner lunch food brasserie table book chains opening hours",
        "lignes-aeriennes": "planes flights airports airlines destinations Paris CDG Roissy Orly Beauvais Nice travel",
        "grands-magasins": "shopping mall stores outlet village factory outlet Kaufhaus des Westens KaDeWe Fortnum Mason Harrods Selfridges Liberty Bon Marché Samaritaine Printemps Haussmann Galeries Lafayette BHV Marais Saks Fifth Avenue Macy's Macys Paris London Berlin New York",
        "artisanats": "craft craftsmanship artisan handmade workshop crystal glass glassware glassworks tableware Arc Luminarc Ireland owner",
        "marques": "shops stores clothing fashion luxury beauty cosmetics shoes watches jewellery headquarters owner",
        "banques": "bank money finance credit account headquarters shareholders owner state Commonwealth Bank of Australia CommBank CBA Westpac Macquarie ANZ National Australia Bank NAB Nordea DNB Danske Bank CaixaBank La Caixa BBVA Banco Bilbao Vizcaya Argentaria Banco Santander Optima bank PrivatBank ПриватБанк Erste Bank Erste Group Sberbank Сбербанк VTB ВТБ T-Bank Tinkoff Т-Банк Alfa-Bank Альфа-Банк UBS Credit Suisse Raiffeisen Banco do Brasil Itaú Unibanco Itau Bradesco Intesa Sanpaolo JPMorgan Chase JP Morgan Goldman Sachs Wells Fargo First Abu Dhabi Bank FAB Qatar National Bank QNB State Bank of India SBI BlackRock State Street",
        "entreprises": "stock exchange market shares corporations headquarters capitalisation",
        "dirigeants": "presidents prime ministers kings heads of state government politics",
        "dirigeants-regions": "governors provinces states India Canada Australia United States France",
        "avions-de-combat": "army fighters jets Rafale F-35 F-16 military air force defence war planes",
    },
}

TEXTES_RECHERCHE = {
    "fr": ("Rechercher une carte…", "Rechercher une carte", "Aucune carte trouvée"),
    "en": ("Search for a map…", "Search for a map", "No map found"),
}

# Le mot « accueil » dans chaque langue, pour les boutons de la page 404.
ACCUEIL_MOT = {"fr": "Accueil", "en": "Home"}

MODELE_ENTETE = """  <header class="haut">
{retour}    <div class="haut__droite">
      <details class="langues haut__langues">
        <summary aria-label="{langue_label}"><span lang="{code}">{nom}</span><svg viewBox="0 0 12 12" width="10" height="10" aria-hidden="true"><path d="M2.5 4.5 6 8l3.5-3.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg></summary>
        <ul class="langues__liste">
{menu}
        </ul>
      </details>
      <button class="bouton-icone" id="bouton-theme" type="button"
              aria-label="{theme_label}"
              data-vers-clair="{theme_clair}"
              data-vers-sombre="{theme_sombre}"><svg viewBox="0 0 20 20" width="18" height="18" aria-hidden="true"><path d="M16.8 12.9A7.4 7.4 0 1 1 7.1 3.2a6 6 0 0 0 9.7 9.7Z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg></button>
    </div>
  </header>
"""

# La flèche retour : elle remonte d'un niveau (carte -> rubrique -> accueil).
MODELE_RETOUR = """    <a class="bouton-icone haut__retour" href="{cible}" aria-label="{label}" title="{label}">
      <svg viewBox="0 0 20 20" width="18" height="18" aria-hidden="true"><path d="M12.5 4.5 7 10l5.5 5.5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>
    </a>
"""


# ==========================================================================
#  LA FABRICATION
#
#  Une PAGE est désignée par un couple (genre, clef) :
#      ("accueil",   None)            l'accueil de la langue
#      ("categorie", "economie")      la page d'une rubrique
#      ("carte",     "pib-nominal")   une carte
#  Toutes les fonctions ci-dessous parlent ce langage-là.
# ==========================================================================

ACCUEIL = ("accueil", None)

# Toutes les pages du site, dans l'ordre où elles comptent pour Google.
# Attention : une langue n'a pas forcément toutes ces pages — voir LANGUES_DE
# et la fonction pages_de() juste en dessous.
PAGES = ([ACCUEIL]
         + [("categorie", identifiant) for identifiant, _, _ in CATEGORIES_OUVERTES]
         + [("carte", identifiant) for identifiant, _, _, _, _ in CARTES])


# Les cartes qui ont leurs propres données, hors du FMI.
CARTES_HORS_FMI = {"metro", "entreprises", "hotels", "restauration", "lignes-aeriennes", "autoroutes", "marques", "artisanats", "raffineries", "centrales-nucleaires", "grands-magasins", "banques", "patrimoine-disparu", "royal-picardy", "calais-avant-guerre"}


def chiffres_presents(id_carte):
    """Une carte du FMI n'a de page que si ses chiffres sont arrivés
    (data/<carte>.json). Une nouvelle carte — la dette publique, ajoutée un
    jour où le FMI était en panne — n'apparaît donc sur le site qu'au premier
    passage réussi du robot, jamais sous forme de page vide."""
    return id_carte in CARTES_HORS_FMI or os.path.exists(
        os.path.join(RACINE, "data", id_carte + ".json"))


def carte_dans(id_carte, code_langue):
    """Cette carte existe-t-elle dans cette langue ? (voir LANGUES_DE)"""
    return (chiffres_presents(id_carte)
            and code_langue in LANGUES_DE.get(id_carte, [l["code"] for l in LANGUES]))


def cartes_de(id_categorie, langue):
    """Les cartes d'une rubrique qui existent DANS CETTE LANGUE."""
    return [c for c in CARTES_DE[id_categorie] if carte_dans(c, langue["code"])]


def categories_ouvertes_de(langue):
    """Les rubriques qui ont au moins une carte dans cette langue.

    Une rubrique dont l'unique carte n'est pas encore traduite reste donc
    « Bientôt » dans cette langue, et ouverte dans les autres."""
    return [c for c in CATEGORIES_OUVERTES if cartes_de(c[0], langue)]


def pages_de(langue):
    """Les pages qui existent réellement dans cette langue."""
    return ([ACCUEIL]
            + [("categorie", i) for i, _, _ in categories_ouvertes_de(langue)]
            + [("carte", i) for i, _, _, _, _ in CARTES
               if carte_dans(i, langue["code"])])


def langues_de_la_page(page):
    """Les langues dans lesquelles cette page existe."""
    return [l for l in LANGUES if page in pages_de(l)]


def echapper(texte):
    """Protège un texte destiné à un attribut HTML."""
    return (texte.replace("&", "&amp;").replace("<", "&lt;")
                 .replace(">", "&gt;").replace('"', "&quot;"))


def slug(langue, page):
    """Le nom du dossier de la page, ou None pour l'accueil."""
    genre, clef = page
    if genre == "accueil":
        return None
    if genre == "categorie":
        return langue["categories"][clef]["slug"]
    return langue["cartes"][clef]["slug"]


def adresse(langue, page=ACCUEIL):
    """L'adresse d'une page, à partir de la racine du site : "/de/bip-pro-kopf/".
    L'accueil français est simplement "/"."""
    morceaux = [langue["dossier"]] if langue["dossier"] else []
    nom = slug(langue, page)
    if nom:
        morceaux.append(nom)
    return "/" + "".join(m + "/" for m in morceaux)


def profondeur(langue, page=ACCUEIL):
    """Combien de dossiers séparent la page de la racine du site."""
    return (1 if langue["dossier"] else 0) + (0 if page == ACCUEIL else 1)


def remonter(niveaux):
    """Le chemin relatif vers la racine : "./", "../", "../../"."""
    return "./" if niveaux == 0 else "../" * niveaux


def alternates(page):
    """Les balises qui disent à Google : « cette page existe aussi dans ces
    autres langues ». Le français fait aussi office de x-default, la version
    servie quand aucune langue du visiteur ne correspond.

    Seules les langues où la page existe VRAIMENT sont déclarées : annoncer à
    Google une traduction qui n'existe pas est la meilleure façon de récolter
    des erreurs 404 dans ses rapports."""
    langues = langues_de_la_page(page)
    lignes = []
    for langue in langues:
        lignes.append('  <link rel="alternate" hreflang="%s" href="%s%s">'
                      % (langue["hreflang"], SITE, adresse(langue, page)))
    lignes.append('  <link rel="alternate" hreflang="x-default" href="%s%s">'
                  % (SITE, adresse(langues[0], page)))
    return "\n".join(lignes)


def entete(langue, page=ACCUEIL):
    """Le haut de chaque page, sans bande (demande d'Antonin du 21 novembre
    2026) : une flèche retour à gauche, qui remonte d'un niveau, et à droite
    les langues écrites en toutes lettres et le bouton clair/sombre."""
    genre, clef = page
    # Depuis l'accueil, un lien s'écrit "economie/" ; d'ailleurs, "../economie/".
    haut = "" if page == ACCUEIL else "../"

    if genre == "carte":
        parent = haut + (langue["cartes"][PARENT_DE[clef]] if clef in PARENT_DE
                         else langue["categories"][CATEGORIE_DE[clef]])["slug"] + "/"
    elif genre == "categorie":
        parent = haut or "./"
    else:
        parent = None
    retour = (MODELE_RETOUR.format(cible=parent, label=echapper(langue["retour_label"]))
              if parent else "")

    # Les langues pointent vers la MÊME page dans chaque langue, en adresses
    # absolues : on change de langue sans perdre la carte qu'on regardait.
    menu = []
    for autre in LANGUES:
        actuelle = ' aria-current="true"' if autre["code"] == langue["code"] else ""
        cible = page if page in pages_de(autre) else ACCUEIL
        menu.append('          <li><a href="%s" hreflang="%s" lang="%s"%s>%s</a></li>'
                    % (adresse(autre, cible), autre["hreflang"], autre["hreflang"],
                       actuelle, echapper(autre["nom"])))

    return MODELE_ENTETE.format(
        retour=retour,
        langue_label=echapper(langue["langue_label"]),
        code=langue["hreflang"],
        nom=echapper(langue["nom"]),
        menu="\n".join(menu),
        theme_label=echapper(langue["theme_label"]),
        theme_clair=echapper(langue["theme_clair"]),
        theme_sombre=echapper(langue["theme_sombre"]),
    )


def lien_de_menu(adresse_relative, long, court, courante):
    """Une entrée du menu du haut. Deux libellés : le long sur grand écran,
    le court sur téléphone (voir .barre__lien .long / .court dans le style)."""
    return ('        <a class="barre__lien" href="%s"%s>'
            '<span class="long">%s</span><span class="court">%s</span></a>'
            % (adresse_relative, ' aria-current="page"' if courante else "",
               echapper(long), echapper(court)))


def bascule_variantes(langue, id_carte):
    """Le bouton « Dollars US / Parité de pouvoir d'achat », en haut du panneau.

    Ce sont de VRAIS liens vers de VRAIES pages : chaque version a son adresse,
    son titre et sa place dans Google. Une carte qui n'a qu'une version — la
    croissance, l'inflation, la population — n'affiche rien du tout."""
    famille = FAMILLE_DE[id_carte]
    if not famille or len(FAMILLES[famille]) < 2:
        return ""

    boutons = []
    for autre_id, variante in FAMILLES[famille]:
        active = autre_id == id_carte
        boutons.append(
            '          <a class="variante%s" href="../%s/"%s>%s</a>'
            % (" est-active" if active else "",
               langue["cartes"][autre_id]["slug"],
               ' aria-current="page"' if active else "",
               echapper(langue["variantes"][variante])))

    return ('        <div class="variantes" role="group" aria-label="%s">\n%s\n'
            '        </div>\n'
            % (echapper(langue["variantes_label"]), "\n".join(boutons)))


def vignette(lien, pastille, titre, texte, liste="", bientot=""):
    """Une carte de la grille : sur l'accueil comme sur les pages de catégorie,
    c'est toujours le même objet.

    Sans lien, ce n'est plus un <a> mais un <div> : une rubrique annoncée et pas
    encore ouverte ne doit pas être cliquable. Un lien qui ne mène nulle part est
    la plus sûre façon de faire croire à une panne."""
    dedans = ""
    if liste:
        dedans = '        <div class="vignette__liste">%s</div>\n' % echapper(liste)
    if bientot:
        dedans = '        <div class="vignette__bientot">%s</div>\n' % echapper(bientot)

    # Pas de phrase de description dans la vignette (demande d'Antonin du
    # 20 novembre 2026) : le nom, et en dessous la liste des cartes, suffisent.
    # La phrase (« texte ») sert encore ailleurs : elle ouvre la description
    # que lit Google.
    # Plus d'émoji dans les vignettes (demande d'Antonin du 21 novembre 2026) :
    # le nom seul. « pastille » reste en paramètre, au cas où on y revienne.
    corps = ('        <div class="vignette__titre">%s</div>\n'
             '%s'
             % (echapper(titre), dedans))

    if not lien:
        return '      <div class="vignette est-bientot">\n%s      </div>' % corps
    return '      <a class="vignette" href="%s">\n%s      </a>' % (lien, corps)


def page_sous_rubrique(langue, id_carte):
    """« Patrimoine disparu » : la même page qu'une rubrique, un cran plus bas."""
    carte, page = langue["cartes"][id_carte], ("carte", id_carte)
    vignettes = [vignette("../" + langue["cartes"][c]["slug"] + "/", PASTILLES[c],
                          langue["cartes"][c]["nom"], langue["cartes"][c]["texte"])
                 for c in SOUS_RUBRIQUES[id_carte]]
    return MODELE_VIGNETTES.format(
        hreflang=langue["hreflang"],
        rtl="",
        titre=echapper(langue["modele_titre_categorie"].format(nom=carte["nom"])),
        description=echapper(carte["description"]),
        url=SITE + adresse(langue, page),
        alternates=alternates(page),
        base=remonter(profondeur(langue, page)),
        entete=entete(langue, page),
        tete='    <h1 class="accueil__titre">%s</h1>\n' % (
            echapper(carte["nom"])
            + ("\u00a0:" if langue["hreflang"].startswith("fr") else ":")),
        recherche="",
        script_recherche="",
        vignettes="\n".join(vignettes),
        pied="",
    )


def page_reconstitution(langue, id_carte):
    """Un bâtiment en 3D : son histoire à gauche, le bâtiment partout ailleurs."""
    carte, page = langue["cartes"][id_carte], ("carte", id_carte)
    return MODELE_3D.format(
        hreflang=langue["hreflang"],
        code=langue["code"],
        titre=echapper(carte["titre"]),
        description=echapper(carte["description"]),
        url=SITE + adresse(langue, page),
        alternates=alternates(page),
        base=remonter(profondeur(langue, page)),
        entete=entete(langue, page),
        h1=echapper(carte["h1"] + langue["deux_points_fin"]),
        faits="\n".join("          <dt>%s</dt><dd>%s</dd>" % (echapper(a), echapper(b))
                        for a, b in carte["faits"]),
        recit="\n".join("        <p>%s</p>" % echapper(p) for p in carte["recit"]),
        photos=echapper(carte["photos"]),
        fiable_titre=echapper(carte["fiable_titre"]),
        fiable=echapper(carte["fiable"]),
        sources=carte["sources"],  # contient des liens, écrits par nous
        indice='    <p class="indice" id="indice" hidden><span class="indice__souris">%s</span><span class="indice__doigt">%s</span></p>\n' % (echapper(carte["indice"]), echapper(carte["indice_doigt"])) if "indice" in carte else "",
        modele="\n".join(f'  <script src="{remonter(profondeur(langue, page))}assets/js/{f}"></script>' for f in RECONSTITUTIONS[id_carte].split()),
        **TEXTES_3D[langue["code"]]
    )


def page_carte(langue, id_carte):
    if id_carte in SOUS_RUBRIQUES:
        return page_sous_rubrique(langue, id_carte)
    if id_carte in RECONSTITUTIONS:
        return page_reconstitution(langue, id_carte)
    carte = langue["cartes"][id_carte]
    base = remonter(profondeur(langue, ("carte", id_carte)))
    # Les cartes des pays ont toutes le même titre type (« …, par pays ») ;
    # celle des métros parle de villes et porte donc le sien, écrit en toutes
    # lettres dans son bloc de langue.
    titre = carte.get("titre") or langue["modele_titre"].format(par=carte["par"])
    # Le titre écrit en haut de la carte, bien visible : il commence lui aussi
    # par « Carte des… », pour Google (demande d'Antonin, 26 novembre 2026).
    h1 = carte.get("h1") or langue["modele_h1"].format(par=carte["par"])
    # Suivi de deux-points, à la française ou à l'anglaise (« Carte des pays
    # par PIB : » ; « Map of countries by GDP: »), comme le veut Antonin.
    # Le titre de l'onglet, lui, n'en a pas.
    h1 += langue["deux_points_fin"]
    # L'onglet ne garde que le titre de la carte et le nom du site :
    # « Carte des métros du monde | StatsMaps », sans la suite après le tiret
    # (demande d'Antonin, 16 décembre 2026).
    titre = titre.split(" | StatsMaps")[0].split(" — ")[0] + " | StatsMaps"
    # L'aperçu quand on partage le lien porte EXACTEMENT le titre de l'onglet,
    # comme sur les pages de rubrique (Antonin, 22/12/2026 : « l'onglet, le haut
    # du panneau et l'aperçu du lien, les mêmes à chaque fois »).
    og_titre = titre
    description = carte.get("description") or \
        langue["modele_description"].format(texte=carte["texte"])

    if id_carte in MOTEURS:
        return MODELE_METRO.format(
            hreflang=langue["hreflang"],
            rtl=' dir="rtl"' if langue["sens"] == "rtl" else "",
            titre=echapper(titre),
            description=echapper(description),
            url=SITE + adresse(langue, ("carte", id_carte)),
            alternates=alternates(("carte", id_carte)),
            base=base,
            og_titre=echapper(og_titre),
            maplibre=MAPLIBRE,
            indicateur=id_carte,
            code=langue["code"],
            entete=entete(langue, ("carte", id_carte)),
            h1=echapper(h1),
            moteur=MOTEURS[id_carte],
            osm=" page-carte--osm" if id_carte in CARTES_SATELLITE else "",
            satellite=" page-carte--satellite" if id_carte in CARTES_SATELLITE else "",
            scripts_fond="".join(
                '  <script src="%sassets/js/%s"></script>\n' % (base, f)
                # frontieres-fines.js : de près, les frontières au mètre près
                # (data/frontieres/, voir scripts/build_frontieres.py).
                for f in ("cle-esri.js", "fond-satellite.js", "frontieres-fines.js"))
            if id_carte in CARTES_SATELLITE else "",
            precharge=PRECHARGES[id_carte],
            # Pas de légende sur la carte des métros (Antonin, 16/12/2026).
            legende="" if id_carte in SANS_LEGENDE else
            '    <div class="legende" id="legende"></div>\n\n',
        )

    return MODELE_CARTE.format(
        hreflang=langue["hreflang"],
        rtl=' dir="rtl"' if langue["sens"] == "rtl" else "",
        titre=echapper(titre),
        description=echapper(description),
        url=SITE + adresse(langue, ("carte", id_carte)),
        alternates=alternates(("carte", id_carte)),
        base=base,
        og_titre=echapper(og_titre),
        maplibre=MAPLIBRE,
        indicateur=id_carte,
        code=langue["code"],
        entete=entete(langue, ("carte", id_carte)),
        h1=echapper(h1),
        variantes=bascule_variantes(langue, id_carte),
    )


def nom_dans_la_liste(langue, id_carte, champ="nav"):
    """Le nom d'une carte, dans la liste d'une vignette de l'accueil (son nom
    court, « nav ») comme dans sa propre vignette sur la page de sa rubrique
    (son nom complet, « nom »).

    Une carte qui existe en plusieurs versions annonce ses versions entre
    parenthèses : « PIB (Nominal/Parité de pouvoir d'achat) » plutôt que
    « PIB » tout court (demande d'Antonin du 20 novembre 2026). On sait ainsi,
    avant même de cliquer, qu'on trouvera les deux."""
    nom = langue["cartes"][id_carte][champ]
    famille = FAMILLE_DE[id_carte]
    if famille and len(FAMILLES[famille]) > 1:
        versions = "/".join(langue["variantes"][variante]
                            for _, variante in FAMILLES[famille])
        nom += " (%s)" % versions
    return nom


def barre_de_recherche(langue):
    """La barre de recherche de l'accueil, avec toutes les cartes du site déjà
    écrites dedans (cachées) : assets/js/recherche.js montre les bonnes."""
    invite, nom, rien = TEXTES_RECHERCHE[langue["code"]]
    lignes = []
    for id_carte, *_ in CARTES:
        if not carte_dans(id_carte, langue["code"]):
            continue
        carte = langue["cartes"][id_carte]
        rubrique = langue["categories"][CATEGORIE_DE[id_carte]]["nom"]
        mots = " ".join([rubrique, MOTS_RECHERCHE[langue["code"]].get(id_carte, ""),
                         carte["texte"], carte.get("description", "")])
        lignes.append(
            '        <li role="presentation" data-mots="%s"><a id="carte-%s" role="option" href="%s/">'
            '<span class="recherche__nom">%s</span>'
            '<span class="recherche__rubrique">%s</span></a></li>'
            % (echapper(mots), id_carte, carte["slug"], echapper(carte["nom"]), echapper(rubrique)))
    return """
    <div class="recherche" id="recherche-cartes" role="search" hidden>
      <svg class="recherche__loupe" viewBox="0 0 20 20" width="18" height="18" aria-hidden="true"><path d="m17 17-4-4m2-4.5a6.5 6.5 0 1 1-13 0 6.5 6.5 0 0 1 13 0Z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>
      <input type="search" placeholder="%s" aria-label="%s" role="combobox"
             aria-expanded="false" aria-controls="recherche-resultats" aria-autocomplete="list"
             autocomplete="off" autocapitalize="off" spellcheck="false" enterkeyhint="go">
      <ul class="recherche__resultats" id="recherche-resultats" role="listbox" aria-label="%s" hidden>
%s
      </ul>
      <p class="recherche__resultats recherche__vide" role="status" hidden>%s</p>
    </div>
""" % (invite, nom, nom, "\n".join(lignes), rien)


def page_accueil(langue):
    """L'accueil : les CATÉGORIES, et non les cartes. Chaque vignette annonce
    ce qu'elle contient, pour qu'on sache où l'on va avant de cliquer."""
    accueil = langue["accueil"]

    vignettes = []
    for identifiant, pastille, _ in CATEGORIES:
        categorie = langue["categories"][identifiant]
        cartes = cartes_de(identifiant, langue)
        # Sur l'accueil, juste le nom de la rubrique : ni la liste des cartes,
        # ni « Bientôt » (demande d'Antonin du 21 novembre 2026).
        if cartes:
            vignettes.append(vignette(
                categorie["slug"] + "/", pastille, categorie["nom"], categorie["texte"]))
        else:
            # Rubrique annoncée, pas encore ouverte : ni lien, ni page.
            vignettes.append(vignette(None, pastille, categorie["nom"], categorie["texte"]))

    return MODELE_VIGNETTES.format(
        hreflang=langue["hreflang"],
        rtl=' dir="rtl"' if langue["sens"] == "rtl" else "",
        titre=echapper(accueil["titre"]),
        description=echapper(accueil["description"]),
        url=SITE + adresse(langue),
        alternates=alternates(ACCUEIL),
        base=remonter(profondeur(langue)),
        entete=entete(langue),
        # Sur l'accueil, le logo (le même dessin que l'icône de l'onglet),
        # au-dessus des rubriques. « StatsMaps » est écrit dans le logo : il
        # n'est donc pas répété dessous (choix d'Antonin du 24 décembre 2026).
        tete=('    <h1 class="accueil__titre accueil__marque">'
              '<img src="%sfavicon.svg" alt="StatsMaps" width="150" height="150"></h1>\n'
              % remonter(profondeur(langue))),
        recherche=barre_de_recherche(langue),
        script_recherche='  <script src="%sassets/js/recherche.js"></script>\n'
                         % remonter(profondeur(langue)),
        vignettes="\n".join(vignettes),
        # Pas de ligne de bas de page, ni ici ni sur les pages de rubrique
        # (demande d'Antonin du 20 novembre 2026). Les sources restent écrites
        # sur chaque carte, sous son panneau.
        pied="",
    )


def page_categorie(langue, id_categorie):
    """La page d'une rubrique : ses cartes, et rien d'autre."""
    categorie = langue["categories"][id_categorie]
    cartes = cartes_de(id_categorie, langue)
    titre = langue["modele_titre_categorie"].format(nom=categorie["nom"])

    vignettes = []
    for id_carte in cartes:
        carte = langue["cartes"][id_carte]
        vignettes.append(vignette(
            "../" + carte["slug"] + "/", PASTILLES[id_carte],
            nom_dans_la_liste(langue, id_carte, "nom"), carte["texte"]))

    return MODELE_VIGNETTES.format(
        hreflang=langue["hreflang"],
        rtl=' dir="rtl"' if langue["sens"] == "rtl" else "",
        titre=echapper(titre),
        description=echapper(categorie.get("description")
                             or langue["modele_description"].format(texte=categorie["texte"])),
        url=SITE + adresse(langue, ("categorie", id_categorie)),
        alternates=alternates(("categorie", id_categorie)),
        base=remonter(profondeur(langue, ("categorie", id_categorie))),
        entete=entete(langue, ("categorie", id_categorie)),
        # Le titre de la rubrique est son simple nom (« Économie »), sans
        # phrase d'introduction (demande d'Antonin du 20 novembre 2026). Le
        # « h1 » long (« L'économie mondiale, en cartes. ») et l'« intro »
        # restent écrits dans chaque langue, mais ne sont plus affichés.
        # Suivi de deux-points depuis le 25 novembre 2026 (« Économie : »), ici
        # seulement, pas dans le menu d'accueil. En français, une espace
        # insécable avant ; en anglais, pas d'espace.
        tete='    <h1 class="accueil__titre">%s</h1>\n' % (
            echapper(categorie["nom"])
            + ("\u00a0:" if langue["hreflang"].startswith("fr") else ":")),
        recherche="",  # la barre de recherche est sur l'accueil seulement
        script_recherche="",
        vignettes="\n".join(vignettes),
        pied="",
    )


def sitemap():
    """La liste de toutes les pages, pour Google. Chaque adresse y déclare ses
    traduction : c'est ce qui évite que le site se fasse concurrence à
    lui-même dans les résultats de recherche.

    Volontairement sans <lastmod> : la date serait celle du jour où le script a
    tourné, pas celle du dernier vrai changement. Elle ferait donc bouger les
    lignes du fichier à chaque exécution, pour rien."""
    lignes = ['<?xml version="1.0" encoding="UTF-8"?>',
              '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"',
              '        xmlns:xhtml="http://www.w3.org/1999/xhtml">']

    # Les accueils sont les portes d'entrée du site ; viennent ensuite les
    # catégories, puis les cartes elles-mêmes.
    priorites = {"accueil": "1.0", "categorie": "0.9", "carte": "0.8"}

    for page in PAGES:
        langues = langues_de_la_page(page)
        for langue in langues:
            lignes.append("  <url>")
            lignes.append("    <loc>%s%s</loc>" % (SITE, adresse(langue, page)))
            for autre in langues:
                lignes.append('    <xhtml:link rel="alternate" hreflang="%s" href="%s%s"/>'
                              % (autre["hreflang"], SITE, adresse(autre, page)))
            lignes.append('    <xhtml:link rel="alternate" hreflang="x-default" href="%s%s"/>'
                          % (SITE, adresse(langues[0], page)))
            lignes.append("    <priority>%s</priority>" % priorites[page[0]])
            lignes.append("  </url>")

    lignes.append("</urlset>")
    return "\n".join(lignes) + "\n"


def page_404(modele):
    """La page affichée quand une adresse n'existe pas. Son habillage est écrit
    à la main dans 404.html (elle a son propre style, pour s'afficher même si
    la feuille de style du site ne se charge pas) ; seule la rangée de boutons
    « accueil » est refaite ici, pour qu'elle suive la liste des langues."""
    boutons = []
    for langue in LANGUES:
        boutons.append('    <a href="%s" hreflang="%s" lang="%s">%s %s</a>'
                       % (adresse(langue), langue["hreflang"], langue["hreflang"],
                          langue["drapeau"], echapper(ACCUEIL_MOT[langue["code"]])))

    debut = modele.split("  <div>\n")[0]
    return debut + "  <div>\n" + "\n".join(boutons) + "\n  </div>\n</body>\n</html>\n"


# L'EMPREINTE DES FICHIERS DE STYLE ET DE PROGRAMME (21 novembre 2026)
# Les navigateurs gardent style.css et les fichiers .js en mémoire un moment
# (le « cache ») : après une publication, un visiteur pouvait encore voir
# l'ancienne apparence. On ajoute donc au bout de chaque adresse une courte
# empreinte tirée du contenu du fichier : « style.css?v=3f9a1c2b ». Dès que le
# fichier change, l'empreinte change, l'adresse aussi, et le navigateur va
# chercher la nouvelle version. Si le fichier ne change pas, l'adresse reste
# la même et le navigateur peut continuer à se servir de sa copie.
_EMPREINTES = {}
_ADRESSE_FICHIER = re.compile(r'(assets/(?:css|js)/[\w.-]+\.(?:css|js)|favicon\.svg)"')


def empreinte(chemin_relatif):
    if chemin_relatif not in _EMPREINTES:
        with open(os.path.join(RACINE, chemin_relatif), "rb") as f:
            _EMPREINTES[chemin_relatif] = hashlib.sha256(f.read()).hexdigest()[:8]
    return _EMPREINTES[chemin_relatif]


def avec_empreintes(html):
    return _ADRESSE_FICHIER.sub(
        lambda m: '%s?v=%s"' % (m.group(1), empreinte(m.group(1))), html)


def ecrire(chemin_relatif, contenu):
    if chemin_relatif.endswith(".html"):
        contenu = avec_empreintes(contenu)
    chemin = os.path.join(RACINE, chemin_relatif)
    dossier = os.path.dirname(chemin)
    if dossier:
        os.makedirs(dossier, exist_ok=True)
    with io.open(chemin, "w", encoding="utf-8", newline="\n") as fichier:
        fichier.write(contenu)


def ranger(dossiers_attendus):
    """Efface les dossiers de pages d'une version précédente du site.

    Sans ce ménage, les anciennes cartes « année record » resteraient en ligne
    indéfiniment, absentes du sitemap et des menus mais toujours accessibles —
    avec des chiffres que plus personne ne met à jour."""
    efface = 0
    for langue in LANGUES:
        racine_langue = os.path.join(RACINE, langue["dossier"])
        if not os.path.isdir(racine_langue):
            continue
        for nom in sorted(os.listdir(racine_langue)):
            chemin = os.path.join(racine_langue, nom)
            if not os.path.isdir(chemin) or nom in dossiers_attendus:
                continue
            # On ne touche qu'aux dossiers qui contiennent une page fabriquée,
            # et à rien d'autre : assets/, data/, scripts/ ne risquent rien.
            if os.path.isfile(os.path.join(chemin, "index.html")):
                os.remove(os.path.join(chemin, "index.html"))
                if not os.listdir(chemin):
                    os.rmdir(chemin)
                print("  supprimé (page d'une version précédente) : %s/%s"
                      % (langue["dossier"] or ".", nom))
                efface += 1
    return efface


def main():
    print("Fabrication des pages de StatsMaps")
    print("-" * 55)

    # Contrôle : chaque langue doit décrire toutes les cartes qu'elle propose
    # et toutes les catégories, sans oubli. Une carte pas encore traduite
    # (LANGUES_DE) n'est évidemment pas exigée.
    for langue in LANGUES:
        manquantes = [c[0] for c in CARTES
                      if carte_dans(c[0], langue["code"]) and c[0] not in langue["cartes"]]
        manquantes += [c[0] for c in CATEGORIES if c[0] not in langue["categories"]]
        if manquantes:
            raise SystemExit("  ERREUR : la langue « %s » ne décrit pas %s"
                             % (langue["code"], ", ".join(manquantes)))

    # Contrôle : une rubrique ouverte doit avoir son adresse et ses textes.
    for langue in LANGUES:
        for identifiant, _, _ in categories_ouvertes_de(langue):
            categorie = langue["categories"][identifiant]
            absents = [c for c in ("slug", "h1", "intro") if c not in categorie]
            if absents:
                raise SystemExit(
                    "  ERREUR : la rubrique « %s » est ouverte en %s mais il lui "
                    "manque %s" % (identifiant, langue["code"], ", ".join(absents)))

    # Contrôle : deux pages ne doivent jamais se retrouver à la même adresse.
    vues = {}
    for langue in LANGUES:
        for page in pages_de(langue):
            url = adresse(langue, page)
            if url in vues:
                raise SystemExit("  ERREUR : l'adresse %s est utilisée deux fois "
                                 "(%s et %s)" % (url, vues[url], langue["code"]))
            vues[url] = "%s / %s" % (langue["code"], page[1] or "accueil")

    total = 0
    dossiers_attendus = set()
    for langue in LANGUES:
        ecrire(os.path.join(langue["dossier"], "index.html"), page_accueil(langue))
        total += 1
        for id_categorie, _, _ in categories_ouvertes_de(langue):
            nom = langue["categories"][id_categorie]["slug"]
            dossiers_attendus.add(nom)
            ecrire(os.path.join(langue["dossier"], nom, "index.html"),
                   page_categorie(langue, id_categorie))
            total += 1
        for id_carte, _, _, _, _ in CARTES:
            if not carte_dans(id_carte, langue["code"]):
                continue
            nom = langue["cartes"][id_carte]["slug"]
            dossiers_attendus.add(nom)
            ecrire(os.path.join(langue["dossier"], nom, "index.html"),
                   page_carte(langue, id_carte))
            total += 1
        print("  %-3s %-12s %d pages   %s…"
              % (langue["code"], "(" + (langue["dossier"] or "racine") + ")",
                 len(pages_de(langue)), adresse(langue)))

    # Les anciennes langues : une page de renvoi vers l'anglais à chacune de
    # leurs anciennes adresses. On vide d'abord leurs dossiers, pour qu'il n'y
    # reste aucune vieille page qui ne serait plus mise à jour.
    anglais = [l for l in LANGUES if l["code"] == "en"][0]
    renvois = 0
    for dossier, pages in ANCIENNES_LANGUES.items():
        racine = os.path.join(RACINE, dossier)
        if os.path.isdir(racine):
            shutil.rmtree(racine)
        for chemin, page in pages.items():
            cible = adresse(anglais, page)
            ecrire(os.path.join(dossier, chemin, "index.html"), MODELE_RENVOI.format(
                url=SITE + cible, cible=cible))
            renvois += 1
    print("  %d anciennes adresses renvoient vers l'anglais (%s)"
          % (renvois, ", ".join(ANCIENNES_LANGUES)))

    # Les dossiers des langues ne sont pas des pages : on les protège.
    dossiers_attendus |= {l["dossier"] for l in LANGUES if l["dossier"]}
    dossiers_attendus |= set(ANCIENNES_LANGUES)
    dossiers_attendus |= {"assets", "data", "scripts", ".git", ".github", ".claude"}
    ranger(dossiers_attendus)

    ecrire("sitemap.xml", sitemap())

    chemin_404 = os.path.join(RACINE, "404.html")
    with io.open(chemin_404, encoding="utf-8") as fichier:
        ecrire("404.html", page_404(fichier.read()))

    print("-" * 55)
    print("  %d pages écrites, plus sitemap.xml (%d adresses) et 404.html."
          % (total, total))
    print("Terminé.")


if __name__ == "__main__":
    main()
