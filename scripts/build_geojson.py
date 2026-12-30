#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_geojson.py — prépare le fond de carte de StatsMaps.

Ce que fait ce script, en une phrase :
il télécharge les frontières des pays du monde, les allège, et les range
dans data/pays.json pour que la carte s'affiche très vite.

À lancer :  python3 scripts/build_geojson.py

Avec  --precis  il fabrique à la place data/frontieres.json : les seules
frontières terrestres entre pays (sans les côtes), au niveau de détail le plus
fin de Natural Earth (1:10m), pour les cartes détaillées où l'on zoome jusqu'à
la rue (entreprises cotées). Mêmes choix de frontières que data/pays.json.
Aucune installation nécessaire (bibliothèque standard de Python uniquement).
"""

import json
import os
import sys
import urllib.request

# --- Réglages -------------------------------------------------------------

# Frontières du monde, résolution 1:50 millions. Domaine public.
#
# Pourquoi le 1:50m et pas le 1:110m (plus léger) ? Parce que le 110m ne
# contient que 177 pays : il oublie tous les petits, dont Singapour, Hong Kong,
# Malte et le Liechtenstein — qui est pourtant le premier pays du monde pour le
# PIB par habitant. Avec le 50m, les 197 pays suivis par le FMI sont présents.
SOURCE_URL = (
    "https://raw.githubusercontent.com/nvkelso/natural-earth-vector"
    "/master/geojson/ne_50m_admin_0_countries.geojson"
)

# Natural Earth publie à part le contour des territoires disputés. On y prend
# le plateau du Golan, que le fichier principal dessine à l'intérieur d'Israël.
SOURCE_DISPUTES = (
    "https://raw.githubusercontent.com/nvkelso/natural-earth-vector"
    "/master/geojson/ne_50m_admin_0_breakaway_disputed_areas.geojson"
)

# L'Antarctique n'est pas un pays, n'a aucune donnée économique, et occupe une
# grande tache grise en bas de la carte. On ne le garde pas.
PAYS_EXCLUS = {"ATA"}

# --- Territoires fusionnés -----------------------------------------------
# Natural Earth dessine certains territoires comme des pays à part entière,
# parce qu'ils sont administrés séparément « dans les faits ». StatsMaps suit
# la reconnaissance internationale : ces territoires sont fondus dans le pays
# dont ils font officiellement partie, sans laisser de trait entre les deux.
#
# Format : (code du territoire absorbé, code du pays qui l'absorbe, explication)
#
# Cas à part : le Sahara occidental. L'ONU le classe « territoire non autonome »
# et ne reconnaît pas la souveraineté marocaine ; contrairement aux deux autres
# lignes ci-dessous, cette fusion-là est donc un choix éditorial de StatsMaps et
# non l'application du droit international. Il est assumé et volontaire.
#
# Même chose pour le glacier de Siachen (demande d'Antonin, 30/12/2026) : tenu
# par l'Inde depuis 1984, revendiqué aussi par le Pakistan, il n'a pas de statut
# tranché. Natural Earth en fait un morceau à part ; ici, il est indien.
# (Carte des régions : dans le Ladakh, voir TERRITOIRES de build_regions.py.)
FUSIONS = [
    ("CYN", "CYP", "Chypre du Nord, reconnue par la seule Turquie, fondue dans Chypre"),
    ("SOL", "SOM", "le Somaliland, reconnu par aucun État, fondu dans la Somalie"),
    ("SAH", "MAR", "le Sahara occidental fondu dans le Maroc"),
    ("KAS", "IND", "le glacier de Siachen fondu dans l'Inde"),
]

# --- Qui figure dans le classement ? -------------------------------------
# Le classement du site compte 197 pays : les 193 États membres de l'ONU, plus
# le Vatican, la Palestine, Taïwan et le Kosovo.
#
# Le FMI, lui, ne publie pas exactement cette liste. Deux corrections :

# 1. Quatre pays souverains que le FMI ne suit pas. Ils doivent quand même
#    apparaître dans le classement, à la ligne « donnée non disponible ».
#    (Cuba et la Corée du Nord ne transmettent pas leurs chiffres au FMI ;
#    Monaco et le Vatican n'en sont pas membres.)
PAYS_HORS_FMI = {"CUB", "PRK", "MCO", "VAT"}

# 2. Quatre entités suivies par le FMI qui ne sont PAS des États souverains.
#    Elles restent sur la carte avec leur chiffre et leur couleur, mais ne sont
#    ni numérotées ni comptées dans le classement. Elles portent deux drapeaux :
#    d'abord celui de l'État dont elles dépendent, puis le leur.
#    Format : code du territoire -> code à deux lettres de l'État.
TERRITOIRES = {
    "PRI": "US",  # Puerto Rico, territoire non incorporé des États-Unis
    "HKG": "CN",  # Hong Kong, région administrative spéciale de la Chine
    "MAC": "CN",  # Macao, région administrative spéciale de la Chine
    "ABW": "NL",  # Aruba, pays constitutif du royaume des Pays-Bas
}

# --- Les territoires rattachés à leur État -------------------------------
# Natural Earth dessine séparément les territoires dépendants : le Groenland,
# la Nouvelle-Calédonie, les Bermudes... Faute de chiffres du FMI, ils
# apparaissaient tous en gris « donnée non disponible », ce qui donnait une
# carte trouée sans que ce gris veuille dire quoi que ce soit d'utile.
#
# StatsMaps les rattache donc à l'État dont ils dépendent : ils en prennent la
# couleur et la valeur. Le Groenland devient danois, Tahiti française,
# les Malouines britanniques.
#
# EXCEPTION IMPORTANTE : les quatre territoires que le FMI suit séparément —
# Hong Kong, Macao, Puerto Rico et Aruba — ne sont PAS rattachés. Ils ont leurs
# propres chiffres, et les fondre dans la Chine, les États-Unis ou les Pays-Bas
# reviendrait à jeter ces chiffres à la poubelle. Ils gardent donc leur forme,
# leur couleur, et leur double drapeau dans le classement (voir TERRITOIRES).
TERRITOIRES_RATTACHES = {
    "GBR": ["AIA", "BMU", "CYM", "FLK", "GGY", "IMN", "IOT", "JEY",
            "MSR", "PCN", "SGS", "SHN", "TCA", "VGB"],
    "FRA": ["ATF", "BLM", "MAF", "NCL", "PYF", "SPM", "WLF"],
    "USA": ["ASM", "GUM", "MNP", "VIR"],
    "AUS": ["ATC", "HMD", "IOA", "NFK"],
    "DNK": ["FRO", "GRL"],
    "NLD": ["CUW", "SXM"],
    # Niue et les îles Cook ne sont pas des dépendances au sens strict : ce sont
    # des États librement associés à la Nouvelle-Zélande. Natural Earth les
    # classe toutefois en « Dependency », et ils n'ont aucun chiffre du FMI.
    # Pour retirer ce rattachement, il suffit d'effacer la ligne ci-dessous.
    "NZL": ["COK", "NIU"],
    "FIN": ["ALD"],
}

# --- Trois enclaves trop petites pour le fond de carte -------------------
# Gibraltar (6,8 km²), Ceuta (18,5 km²) et Melilla (12,3 km²) n'existent pas
# dans le fichier 1:50 millions : Natural Earth ne les dessine pas à cette
# échelle. Leurs contours sont donc recopiés ici depuis le fichier 1:10
# millions du même Natural Earth, plutôt que de télécharger 12 Mo pour trois
# formes qui ne changeront jamais.
#
# Ils gardent 4 décimales (environ 11 mètres) au lieu de 2 : à 1 km près,
# Gibraltar, qui fait 1,7 km sur 3,3 km, disparaîtrait purement et simplement.
#
# Format : (nom, code du pays auquel on l'ajoute, contours)
ENCLAVES = [
    ("Gibraltar", "GBR", [[[-5.3584, 36.1411], [-5.3388, 36.1411], [-5.3399, 36.1298], [-5.3391, 36.1238], [-5.342, 36.1105], [-5.3502, 36.1193], [-5.3584, 36.1411]]]),
    ("Ceuta", "ESP", [[[-5.3407, 35.8474], [-5.3629, 35.8638], [-5.3784, 35.8817], [-5.3897, 35.902], [-5.3989, 35.9245], [-5.3852, 35.9262], [-5.3662, 35.9248], [-5.3441, 35.9147], [-5.3274, 35.9042], [-5.3093, 35.9008], [-5.2831, 35.9117], [-5.2919, 35.8905], [-5.3356, 35.8624], [-5.3407, 35.8474]], [[-5.4188, 35.9156], [-5.416, 35.9135], [-5.4179, 35.9109], [-5.4203, 35.9116], [-5.4208, 35.9143], [-5.4188, 35.9156]]]),
    ("Melilla", "ESP", [[[-2.9478, 35.3298], [-2.922, 35.288], [-2.9132, 35.2772], [-2.9129, 35.2769], [-2.943, 35.2679], [-2.9638, 35.2862], [-2.9669, 35.3139], [-2.9478, 35.3298]]]),
]

# Précision des coordonnées, en nombre de décimales.
# 2 décimales ≈ 1 km de précision : largement suffisant pour une carte du monde,
# et ça divise le poids du fichier par 5.
DECIMALES = 2

# Le fond de carte et le FMI n'utilisent pas toujours le même code pour un pays.
# Voici les rares cas à corriger pour que les données se collent bien.
CORRECTIONS_CODES = {
    "KOS": "UVK",  # Kosovo
    "SDS": "SSD",  # Soudan du Sud
    "PSX": "WBG",  # Palestine -> "West Bank and Gaza" chez le FMI
}

# LES LANGUES DU SITE, et le champ de Natural Earth où trouver le nom des pays.
#
# C'est le gros avantage de Natural Earth : il fournit déjà le nom des 197 pays
# dans une trentaine de langues. Ajouter une langue au site ne demande donc
# AUCUNE traduction de pays — juste une ligne ici.
#
# (Le champ anglais s'appelle "NAME" et non "NAME_EN" : c'est la forme courte,
# « Dem. Rep. Congo » plutôt que « Democratic Republic of the Congo ».)
LANGUES = {
    "fr": "NAME_FR",
    "en": "NAME",
    "uk": "NAME_UK",
    "de": "NAME_DE",
    "es": "NAME_ES",
    "it": "NAME_IT",
    "pt": "NAME_PT",
    "pl": "NAME_PL",
    "ja": "NAME_JA",
    "ko": "NAME_KO",
    "tr": "NAME_TR",
    "hi": "NAME_HI",
    "ar": "NAME_AR",
}

# Quelques pays ont un nom officiel trop long pour tenir dans le classement.
# On leur donne ici le nom court d'usage.
#
# Les langues absentes d'une ligne gardent simplement le nom de Natural Earth,
# qui est déjà la forme courante dans la plupart des cas. Inutile donc de
# remplir les treize langues : seules celles où le nom déborde méritent d'être
# corrigées ici.
NOMS_COURTS = {
    "CHN": {"fr": "Chine", "en": "China", "uk": "Китай"},
    "USA": {"fr": "États-Unis", "en": "United States", "uk": "США"},
    "COD": {"fr": "Rép. dém. du Congo", "en": "DR Congo", "uk": "ДР Конго"},
    "CAF": {"fr": "Rép. centrafricaine", "en": "Central African Rep.", "uk": "ЦАР"},
    "DOM": {"fr": "Rép. dominicaine", "en": "Dominican Rep.", "uk": "Домініканська Респ."},
    "PNG": {"fr": "Papouasie-N.-Guinée", "en": "Papua New Guinea", "uk": "Папуа-Нова Гвінея"},
    "SSD": {"fr": "Soudan du Sud", "en": "South Sudan", "uk": "Південний Судан"},
    "BIH": {"fr": "Bosnie-Herzégovine", "en": "Bosnia & Herzegovina", "uk": "Боснія і Герцеговина"},
    "STP": {"fr": "Sao Tomé-et-Principe", "en": "São Tomé & Príncipe", "uk": "Сан-Томе і Принсіпі"},
    "ARE": {"fr": "Émirats arabes unis", "en": "United Arab Emirates", "uk": "ОАЕ"},
    "GBR": {"fr": "Royaume-Uni", "en": "United Kingdom", "uk": "Велика Британія"},
    "PRK": {"fr": "Corée du Nord", "en": "North Korea", "uk": "Північна Корея"},
    "KOR": {"fr": "Corée du Sud", "en": "South Korea", "uk": "Південна Корея"},
    "LAO": {"fr": "Laos", "en": "Laos", "uk": "Лаос"},
    "SYR": {"fr": "Syrie", "en": "Syria", "uk": "Сирія"},
    "VAT": {"fr": "Vatican", "en": "Vatican", "uk": "Ватикан"},
    "ZAF": {"fr": "Afrique du Sud", "en": "South Africa", "uk": "ПАР"},
    "VCT": {"fr": "Saint-Vincent-et-les-Gr.", "en": "St. Vincent & Gren.", "uk": "Сент-Вінсент і Гренадини"},
    "KNA": {"fr": "Saint-Kitts-et-Nevis", "en": "St. Kitts & Nevis", "uk": "Сент-Кітс і Невіс"},
    "ATG": {"fr": "Antigua-et-Barbuda", "en": "Antigua & Barbuda", "uk": "Антигуа і Барбуда"},
    "TTO": {"fr": "Trinité-et-Tobago", "en": "Trinidad & Tobago", "uk": "Тринідад і Тобаго"},
    "MKD": {"fr": "Macédoine du Nord", "en": "North Macedonia", "uk": "Північна Македонія"},
    # Choix d'Antonin : les noms officiels plutôt que les noms d'usage.
    "BLR": {"fr": "Bélarus"},
    "MMR": {"fr": "Myanmar"},
    "GNQ": {"fr": "Guinée équatoriale", "en": "Equatorial Guinea", "uk": "Екваторіальна Гвінея"},
    "IRN": {"fr": "Iran", "en": "Iran", "uk": "Іран"},
    "VEN": {"fr": "Venezuela", "en": "Venezuela", "uk": "Венесуела"},
    "TZA": {"fr": "Tanzanie", "en": "Tanzania", "uk": "Танзанія"},
    "BOL": {"fr": "Bolivie", "en": "Bolivia", "uk": "Болівія"},
    "MDA": {"fr": "Moldavie", "en": "Moldova", "uk": "Молдова"},
    # L'usage français écrit « Porto Rico ». C'est une déformation : le nom du
    # territoire est espagnol et s'écrit Puerto Rico. On garde la forme exacte.
    "PRI": {"fr": "Puerto Rico", "en": "Puerto Rico", "uk": "Пуерто-Рико"},
    # Natural Earth donne « Аоминь » (transcription du chinois) ; en ukrainien
    # l'usage courant est « Макао ».
    "MAC": {"fr": "Macao", "en": "Macao", "uk": "Макао"},
}

# --- La Crimée -----------------------------------------------------------
# Natural Earth rattache la Crimée à la Russie : c'est leur vue « de fait »,
# celle du contrôle militaire sur le terrain.
# StatsMaps suit le droit international : la résolution 68/262 de l'Assemblée
# générale de l'ONU (mars 2014) reconnaît la Crimée comme territoire ukrainien.
# On la déplace donc du côté ukrainien.
#
# Dans le fichier source, la Crimée est un morceau séparé de la géométrie
# russe. On le reconnaît à sa position : cette « boîte » l'entoure et ne
# contient aucun autre morceau de la Russie.
CRIMEE_BOITE = (32.0, 44.0, 37.0, 46.5)  # lon min, lat min, lon max, lat max

# --- Les Kouriles du Sud -------------------------------------------------
# Natural Earth rattache à la Russie les quatre groupes d'îles qu'elle occupe
# depuis 1945 : Etorofu (Itouroup), Kounachiri (Kounachir), Chikotan et les
# Habomai. Le Japon les revendique sous le nom de « Territoires du Nord » ;
# aucun traité de paix n'a jamais réglé la question depuis 1945.
# StatsMaps les rattache au Japon.
#
# Ce sont des îles : il n'y a rien à souder, il suffit de les déplacer.
# On les reconnaît à leur position. Cette boîte ne contient aucun autre morceau
# de la Russie : l'île d'Ouroup, la suivante vers le nord et incontestablement
# russe, ne commence qu'à 45,8° de latitude et 149,2° de longitude.
KOURILES_BOITE = (145.0, 43.0, 149.0, 45.6)

# --- Le plateau du Golan -------------------------------------------------
# Natural Earth dessine le Golan à l'intérieur d'Israël, qui l'occupe depuis
# 1967 et l'a annexé en 1981. La résolution 497 du Conseil de sécurité de l'ONU
# a déclaré cette annexion « nulle et non avenue » ; le Golan reste syrien pour
# le droit international. StatsMaps le rattache donc à la Syrie.
#
# Contrairement aux Kouriles, ce n'est pas une île : il faut découper le
# contour israélien, puis souder le morceau obtenu à la Syrie.
NOM_GOLAN = "Golan Heights"

# --- Le Cachemire et le Ladakh : le contrôle réel ------------------------
# Choix d'Antonin (30/12/2026) : dans cette région, on dessine qui contrôle
# quoi sur le terrain. Inde : Jammu-et-Cachemire, Ladakh, glacier de Siachen ;
# Pakistan : Azad Cachemire et Gilgit-Baltistan ; Chine : Aksai Chin et vallée
# de Shaksgam. Natural Earth le fait déjà, sauf autour de Demchok, au sud-est
# du Ladakh : son 1:10m donne 10 à 20 km de trop à l'Inde, son 1:50m autant de
# trop à la Chine. On y met la ligne de contrôle réelle d'OpenStreetMap,
# allégée. Les deux bouts sont des points communs aux fichiers de Natural Earth.
DEMCHOK_NORD = (78.917, 33.387)
DEMCHOK_SUD = (79.217, 32.508)
LIGNE_DEMCHOK = [
    (78.936, 33.387), (78.954, 33.371), (78.95, 33.364), (78.963, 33.339), (78.982, 33.327),
    (79.004, 33.327), (79.027, 33.32), (79.029, 33.308), (79.038, 33.305), (79.032, 33.294),
    (79.039, 33.286), (79.035, 33.273), (79.045, 33.261), (79.052, 33.262), (79.08, 33.245),
    (79.067, 33.237), (79.072, 33.224), (79.107, 33.2), (79.131, 33.2), (79.165, 33.171),
    (79.153, 33.161), (79.16, 33.136), (79.143, 33.106), (79.161, 33.015), (79.169, 33.01),
    (79.175, 32.986), (79.189, 32.987), (79.201, 32.981), (79.203, 32.967), (79.215, 32.961),
    (79.235, 32.975), (79.244, 32.962), (79.261, 32.967), (79.284, 32.953), (79.286, 32.936),
    (79.308, 32.927), (79.302, 32.912), (79.314, 32.9), (79.302, 32.887), (79.321, 32.883),
    (79.323, 32.87), (79.361, 32.841), (79.389, 32.794), (79.407, 32.785), (79.424, 32.743),
    (79.416, 32.742), (79.415, 32.736), (79.44, 32.728), (79.461, 32.71), (79.456, 32.699),
    (79.433, 32.68), (79.414, 32.64), (79.416, 32.633), (79.4, 32.61), (79.399, 32.567),
    (79.418, 32.534), (79.413, 32.52), (79.367, 32.532), (79.352, 32.528), (79.334, 32.543),
    (79.34, 32.554), (79.331, 32.565), (79.311, 32.56), (79.294, 32.539), (79.276, 32.556),
    (79.267, 32.539), (79.256, 32.536), (79.248, 32.517), (79.223, 32.525), (79.22, 32.51),
]

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Le fichier porte l'extension .json et non .geojson : c'est le même contenu,
# mais GitHub ne compresse de façon garantie que les types qu'il reconnaît.
# Ici, ça fait passer le téléchargement de 1 371 Ko à environ 400 Ko.
FICHIER_SORTIE = os.path.join(RACINE, "data", "pays.json")
# Pour la seule carte des dirigeants : les quatre territoires de TERRITOIRES
# soudés à leur État (voir rattacher_pour_les_dirigeants plus bas).
FICHIER_DIRIGEANTS = os.path.join(RACINE, "data", "pays-dirigeants.json")
HOTES_DES_TERRITOIRES = {"PRI": "USA", "HKG": "CHN", "MAC": "CHN", "ABW": "NLD"}


# --- Outils ---------------------------------------------------------------

def telecharger(url):
    """Télécharge une URL et renvoie le JSON décodé."""
    print("  Téléchargement de %s ..." % url.split("/")[-1])
    requete = urllib.request.Request(url, headers={"User-Agent": "StatsMaps/1.0"})
    with urllib.request.urlopen(requete, timeout=120) as reponse:
        return json.loads(reponse.read().decode("utf-8"))


def corriger_demchok(geometrie):
    """Remplace, dans les contours qui y passent (Inde, Ladakh, Chine), le
    tracé de Natural Earth autour de Demchok par LIGNE_DEMCHOK. À appeler AVANT
    l'arrondi. Renvoie le nombre de contours corrigés."""
    def plus_proche(anneau, but):
        i = min(range(len(anneau)), key=lambda k: (anneau[k][0] - but[0]) ** 2
                + (anneau[k][1] - but[1]) ** 2)
        ecart = max(abs(anneau[i][0] - but[0]), abs(anneau[i][1] - but[1]))
        return i if ecart < 0.01 else None

    corriges = 0
    polygones = ([geometrie["coordinates"]] if geometrie["type"] == "Polygon"
                 else geometrie["coordinates"])
    for polygone in polygones:
        for n, anneau in enumerate(polygone):
            nord, sud = plus_proche(anneau, DEMCHOK_NORD), plus_proche(anneau, DEMCHOK_SUD)
            if nord is None or sud is None:
                continue
            tour = anneau[:-1]                      # sans le point répété
            tour = tour[nord % len(tour):] + tour[:nord % len(tour)]
            j = plus_proche(tour, DEMCHOK_SUD)
            ligne = [list(p) for p in LIGNE_DEMCHOK]
            if j < len(tour) - j:                   # du nord vers le sud
                tour = [tour[0]] + ligne + tour[j:]
            else:                                   # du sud vers le nord
                tour = tour[:j + 1] + ligne[::-1]
            polygone[n] = tour + [tour[0]]
            corriges += 1
    return corriges


def contour_dispute(fichier_disputes, nom):
    """Va chercher un territoire disputé dans le fichier de Natural Earth et
    renvoie son contour, arrondi comme le reste de la carte."""
    for element in fichier_disputes["features"]:
        if element["properties"].get("NAME") == nom:
            geometrie = element["geometry"]
            coords = (geometrie["coordinates"] if geometrie["type"] == "Polygon"
                      else geometrie["coordinates"][0])
            return arrondir(coords)[0]
    return None


def drapeau(code_deux_lettres):
    """Transforme un code de pays à deux lettres (FR) en drapeau emoji (🇫🇷).

    Un drapeau emoji n'est pas une image : c'est simplement les deux lettres du
    pays écrites dans un alphabet spécial (dit « indicateurs régionaux »). Le
    téléphone ou l'ordinateur du visiteur les remplace tout seul par le dessin.
    Sur Windows, qui n'a pas ces dessins, les deux lettres restent visibles."""
    code = (code_deux_lettres or "").upper()
    if len(code) != 2 or not code.isalpha():
        return ""  # pas de code utilisable : pas de drapeau, et c'est tout
    return "".join(chr(0x1F1E6 + ord(lettre) - ord("A")) for lettre in code)


def arrondir(coordonnees):
    """Arrondit récursivement toutes les coordonnées d'une géométrie."""
    if isinstance(coordonnees[0], (int, float)):
        return [round(coordonnees[0], DECIMALES), round(coordonnees[1], DECIMALES)]
    return [arrondir(element) for element in coordonnees]


def anneaux_valides(geometrie):
    """
    Après arrondi, un tout petit pays peut se réduire à un point.
    On enlève les morceaux devenus trop petits pour être dessinés.
    """
    type_geom = geometrie["type"]
    coords = geometrie["coordinates"]

    def anneau_ok(anneau):
        # Un polygone a besoin d'au moins 4 points distincts pour être dessinable.
        return len(set(map(tuple, anneau))) >= 3

    if type_geom == "Polygon":
        anneaux = [a for a in coords if anneau_ok(a)]
        return {"type": "Polygon", "coordinates": anneaux} if anneaux else None

    if type_geom == "MultiPolygon":
        polygones = []
        for polygone in coords:
            anneaux = [a for a in polygone if anneau_ok(a)]
            if anneaux:
                polygones.append(anneaux)
        return {"type": "MultiPolygon", "coordinates": polygones} if polygones else None

    return geometrie


def liste_des_polygones(geometrie):
    """Renvoie toujours une liste de polygones, que la géométrie soit un
    Polygon (un seul morceau) ou un MultiPolygon (plusieurs morceaux)."""
    if geometrie["type"] == "Polygon":
        return [geometrie["coordinates"]]
    return list(geometrie["coordinates"])


def aire(contour):
    """Surface d'un contour (formule dite « du lacet »). Sert de contrôle."""
    total = 0.0
    for i in range(len(contour) - 1):
        x1, y1 = contour[i]
        x2, y2 = contour[i + 1]
        total += x1 * y2 - x2 * y1
    return abs(total) / 2


def suite_partagee(contour, points_communs):
    """Repère, dans un contour, la suite ININTERROMPUE de points communs.
    Renvoie leurs positions, ou None si la situation est ambiguë."""
    n = len(contour)
    positions = [i for i, pt in enumerate(contour) if tuple(pt) in points_communs]
    if not positions:
        return None
    ensemble = set(positions)
    # Le début de la suite : un point commun dont le précédent ne l'est pas.
    debuts = [i for i in positions if (i - 1) % n not in ensemble]
    if len(debuts) != 1:
        return None  # plusieurs suites séparées : trop risqué, on renonce
    suite, i = [], debuts[0]
    while i in ensemble and len(suite) <= n:
        suite.append(i)
        i = (i + 1) % n
    return suite if len(suite) == len(positions) else None


def cote_exclusive(contour, suite):
    """Le trajet propre à ce morceau : tout son contour SAUF la partie
    partagée, mais en gardant les deux points de jonction."""
    n = len(contour)
    trajet, i = [], suite[-1]
    while True:
        trajet.append(contour[i])
        if i == suite[0]:
            return trajet
        i = (i + 1) % n
        if len(trajet) > n + 1:
            return None


def souder(contour_a, contour_b):
    """Fusionne deux contours qui se touchent le long d'une frontière commune,
    de façon à n'en former qu'un seul, sans trait au milieu.
    Renvoie None si la fusion n'est pas sûre — on préfère ne rien faire."""
    a, b = contour_a[:-1], contour_b[:-1]  # on retire le point de fermeture
    communs = set(map(tuple, a)) & set(map(tuple, b))
    if len(communs) < 2:
        return None

    suite_a = suite_partagee(a, communs)
    suite_b = suite_partagee(b, communs)
    if suite_a is None or suite_b is None:
        return None

    # La frontière commune doit être la même des deux côtés, à l'envers.
    if [a[i] for i in suite_a] != [b[i] for i in reversed(suite_b)]:
        return None

    trajet_a = cote_exclusive(a, suite_a)
    trajet_b = cote_exclusive(b, suite_b)
    if trajet_a is None or trajet_b is None:
        return None

    fusion = trajet_b[:-1] + trajet_a[:-1]
    fusion.append(fusion[0])  # on referme le contour

    # Contrôle : la surface obtenue doit être la somme des deux surfaces.
    attendu = aire(contour_a) + aire(contour_b)
    if attendu == 0 or abs(aire(fusion) - attendu) / attendu > 0.01:
        return None
    return fusion


def completer_la_couture(anneau, ys):
    """Ajoute, sur chaque bout de contour qui longe le 180e méridien, les
    points de l'autre côté qui tombent dessus. Sans eux, les deux moitiés
    n'ont que leurs extrémités en commun et souder() refuse de les joindre."""
    sortie = [anneau[0]]
    for (x1, y1), (x2, y2) in zip(anneau, anneau[1:]):
        if x1 == x2 == 180:
            entre = sorted((y for y in ys if min(y1, y2) < y < max(y1, y2)), reverse=y1 > y2)
            sortie += [[180, y] for y in entre]
        sortie.append([x2, y2])
    return sortie


def recoller_le_180e_meridien(pays):
    """Le fichier source coupe en deux les terres à cheval sur le 180e méridien
    (la ligne de changement de date) : la Tchoukotka et l'île Wrangel en
    Russie, trois îles des Fidji. La carte dessinait alors un trait en travers.

    On décale la moitié ouest d'un tour complet (-179° devient 181°, que la
    carte place au même endroit) et on la soude à la moitié est. Renvoie le
    nombre de soudures faites."""
    faites = 0
    for element in pays:
        polygones = liste_des_polygones(element["geometry"])
        touche = False
        while True:
            soude = False
            for i, est in enumerate(polygones):
                if len(est) != 1 or not any(p[0] == 180 for p in est[0]):
                    continue
                for j, ouest in enumerate(polygones):
                    if len(ouest) != 1 or not any(p[0] == -180 for p in ouest[0]):
                        continue
                    decale = [[p[0] + 360, p[1]] for p in ouest[0]]
                    ys_est = {p[1] for p in est[0] if p[0] == 180}
                    ys_ouest = {p[1] for p in decale if p[0] == 180}
                    fusion = souder(completer_la_couture(est[0], ys_ouest),
                                    completer_la_couture(decale, ys_est))
                    if fusion:
                        polygones[i] = [fusion]
                        del polygones[j]
                        soude = touche = True
                        faites += 1
                        break
                if soude:
                    break
            if not soude:
                break
        if touche:
            element["geometry"] = ({"type": "Polygon", "coordinates": polygones[0]}
                                   if len(polygones) == 1 else
                                   {"type": "MultiPolygon", "coordinates": polygones})
    return faites


def detacher(contour_entier, contour_partie):
    """L'opération inverse de souder() : retire d'un pays un territoire dessiné
    à l'intérieur de son contour, et renvoie le contour du pays sans lui.
    Renvoie None si le découpage n'est pas sûr — on préfère ne rien faire."""
    entier, partie = contour_entier[:-1], contour_partie[:-1]
    communs = set(map(tuple, entier)) & set(map(tuple, partie))
    if len(communs) < 2:
        return None

    suite_entier = suite_partagee(entier, communs)
    suite_partie = suite_partagee(partie, communs)
    if suite_entier is None or suite_partie is None:
        return None

    # Ce qui reste du contour du pays une fois enlevé le bord extérieur du
    # territoire, et la ligne de séparation entre les deux.
    reste = cote_exclusive(entier, suite_entier)
    coupe = cote_exclusive(partie, suite_partie)
    if reste is None or coupe is None:
        return None

    attendu = aire(contour_entier) - aire(contour_partie)
    if attendu <= 0:
        return None

    # Le territoire est À L'INTÉRIEUR du pays : son bord extérieur suit donc le
    # contour du pays dans le même sens. Pour refermer le pays sans lui, on
    # parcourt ce qui reste de son contour, puis la ligne de séparation À
    # L'ENVERS. (Le second essai couvre le cas où la source changerait de sens.)
    for anneau in (reste[:-1] + coupe[::-1][:-1], reste[:-1] + coupe[:-1]):
        ferme = anneau + [anneau[0]]
        if abs(aire(ferme) - attendu) / attendu < 0.005:
            return ferme
    return None


def rattacher_golan_a_la_syrie(pays, contour_golan):
    """Retire le plateau du Golan du contour israélien, puis le soude à la
    Syrie de façon qu'aucun trait ne subsiste à l'intérieur de celle-ci."""
    israel = syrie = None
    for element in pays:
        code = element["properties"]["iso"]
        if code == "ISR":
            israel = element
        elif code == "SYR":
            syrie = element
    if israel is None or syrie is None or contour_golan is None:
        return False

    morceaux_israel = liste_des_polygones(israel["geometry"])
    for indice, morceau in enumerate(morceaux_israel):
        sans_golan = detacher(morceau[0], contour_golan)
        if sans_golan is not None:
            morceaux_israel[indice] = [sans_golan] + morceau[1:]
            break
    else:
        print("  ATTENTION : découpage du Golan impossible, rien n'a été fait.")
        return False

    if len(morceaux_israel) == 1:
        israel["geometry"] = {"type": "Polygon", "coordinates": morceaux_israel[0]}
    else:
        israel["geometry"] = {"type": "MultiPolygon", "coordinates": morceaux_israel}

    # Le Golan touche la Syrie : on les soude pour qu'aucune frontière interne
    # ne reste visible.
    morceaux_syrie = liste_des_polygones(syrie["geometry"])
    for indice, morceau in enumerate(morceaux_syrie):
        fusion = souder(morceau[0], contour_golan)
        if fusion is not None:
            morceaux_syrie[indice] = [fusion] + morceau[1:]
            break
    else:
        morceaux_syrie.append([contour_golan])
        print("  ATTENTION : soudure du Golan impossible, il reste un morceau"
              " séparé (un trait de contour restera visible).")

    if len(morceaux_syrie) == 1:
        syrie["geometry"] = {"type": "Polygon", "coordinates": morceaux_syrie[0]}
    else:
        syrie["geometry"] = {"type": "MultiPolygon", "coordinates": morceaux_syrie}
    return True


def cadrage_du_pays(geometrie):
    """La zone que la carte doit afficher quand on clique sur ce pays.

    On ne peut pas simplement englober tous ses morceaux : la France possède
    des îles dans le Pacifique et l'Espagne les Canaries. On cadre donc sur le
    plus gros morceau, en y ajoutant seulement ceux qui sont juste à côté —
    moins de 20 degrés, soit environ 2 000 km. Le Japon garde ainsi ses quatre
    îles et l'Indonésie son archipel, mais Tahiti ne tire plus la France à
    l'autre bout du monde.

    Ce calcul est fait ICI, et pas dans le navigateur, parce qu'il doit avoir
    lieu AVANT que les territoires dépendants soient rattachés : sinon le
    Groenland, plus grand que le Danemark, deviendrait « le plus gros morceau
    du Danemark » et cliquer sur Copenhague cadrerait sur l'Arctique."""
    boites = []
    for morceau in liste_des_polygones(geometrie):
        lons = [point[0] for point in morceau[0]]
        lats = [point[1] for point in morceau[0]]
        boites.append((min(lons), min(lats), max(lons), max(lats)))

    principale = max(boites, key=lambda b: (b[2] - b[0]) * (b[3] - b[1]))
    proches = [
        b for b in boites
        if max(0, principale[0] - b[2], b[0] - principale[2]) <= 20
        and max(0, principale[1] - b[3], b[1] - principale[3]) <= 20
    ]
    return [round(min(b[0] for b in proches), 2), round(min(b[1] for b in proches), 2),
            round(max(b[2] for b in proches), 2), round(max(b[3] for b in proches), 2)]


def ajouter_enclaves(pays):
    """Ajoute au fond de carte les trois enclaves absentes du fichier source."""
    ajoutees = []
    for nom, code_hote, contours in ENCLAVES:
        hote = None
        for element in pays:
            if element["properties"]["iso"] == code_hote:
                hote = element
                break
        if hote is None:
            continue
        morceaux = liste_des_polygones(hote["geometry"]) + [[c] for c in contours]
        hote["geometry"] = {"type": "MultiPolygon", "coordinates": morceaux}
        ajoutees.append(nom)
    if ajoutees:
        print("  Enclaves ajoutées : %s." % ", ".join(ajoutees))
    return ajoutees


def remonter_les_hotes_denclaves(pays, ajoutees):
    """Place en DERNIER, dans le fichier, les pays qui portent une enclave.

    Pourquoi c'est nécessaire : les contours de Ceuta et de Melilla viennent du
    fichier détaillé 1:10 m, alors que le reste de la carte est au 1:50 m, où la
    côte marocaine est lissée au kilomètre près — et passe donc PAR-DESSUS les
    deux villes, qu'elle englobe.

    Les deux formes se superposent, et le navigateur peint les pays dans l'ordre
    du fichier : le Maroc, qui venait après l'Espagne, recouvrait Ceuta et
    Melilla et leur donnait sa couleur. Il suffit de mettre l'Espagne après lui.

    Pourquoi pas un découpage propre du Maroc, comme pour le Golan ? Parce que
    detacher() a besoin que les deux contours partagent des sommets, ce qui est
    le cas quand ils viennent du même fichier. Ici non : plusieurs sommets des
    enclaves tombent même en mer, hors du contour marocain simplifié. Il n'y a
    donc rien à découper — seulement un ordre à respecter."""
    if not ajoutees:
        return
    hotes = []
    for nom, code_hote, _ in ENCLAVES:
        if nom in ajoutees and code_hote not in hotes:
            hotes.append(code_hote)

    remontes = []
    for code in hotes:
        for indice, element in enumerate(pays):
            if element["properties"]["iso"] == code:
                pays.append(pays.pop(indice))
                remontes.append(code)
                break
    if remontes:
        print("  Peints en dernier pour rester visibles sous leurs enclaves : %s."
              % ", ".join(remontes))


def deplacer_iles(pays, code_source, code_destination, boite, explication):
    """Déplace d'un pays à l'autre tous les morceaux entièrement contenus dans
    une boîte. Réservé aux ÎLES : rien n'est soudé, les morceaux changent
    simplement de propriétaire."""
    source = destination = None
    for element in pays:
        code = element["properties"]["iso"]
        if code == code_source:
            source = element
        elif code == code_destination:
            destination = element
    if source is None or destination is None:
        return False

    lon_min, lat_min, lon_max, lat_max = boite

    def dans_la_boite(polygone):
        contour = polygone[0]
        lons = [point[0] for point in contour]
        lats = [point[1] for point in contour]
        return (lon_min <= min(lons) and max(lons) <= lon_max
                and lat_min <= min(lats) and max(lats) <= lat_max)

    morceaux_source = liste_des_polygones(source["geometry"])
    deplaces = [m for m in morceaux_source if dans_la_boite(m)]
    if not deplaces:
        print("  ATTENTION : aucune île trouvée pour %s." % explication)
        return False

    source["geometry"] = {
        "type": "MultiPolygon",
        "coordinates": [m for m in morceaux_source if not dans_la_boite(m)],
    }
    destination["geometry"] = {
        "type": "MultiPolygon",
        "coordinates": liste_des_polygones(destination["geometry"]) + deplaces,
    }
    print("  %s (%d île(s) déplacée(s))." % (explication, len(deplaces)))
    return True


def fusionner(pays, code_absorbe, code_hote, explication=None):
    """Fond un territoire dans un autre pays : les contours qui se touchent
    sont soudés, les îles détachées sont simplement rattachées.
    Le territoire absorbé disparaît de la liste."""
    absorbe = hote = None
    for element in pays:
        code = element["properties"]["iso"]
        if code == code_absorbe:
            absorbe = element
        elif code == code_hote:
            hote = element
    if absorbe is None or hote is None:
        return False

    morceaux = liste_des_polygones(hote["geometry"])
    soudures = 0

    for morceau in liste_des_polygones(absorbe["geometry"]):
        for indice, cible in enumerate(morceaux):
            fusion = souder(cible[0], morceau[0])
            if fusion is not None:
                # [contour extérieur soudé] + les éventuels trous des deux côtés
                morceaux[indice] = [fusion] + cible[1:] + morceau[1:]
                soudures += 1
                break
        else:
            morceaux.append(morceau)  # île séparée : rien à souder

    if len(morceaux) == 1:
        hote["geometry"] = {"type": "Polygon", "coordinates": morceaux[0]}
    else:
        hote["geometry"] = {"type": "MultiPolygon", "coordinates": morceaux}

    pays.remove(absorbe)
    if explication:
        print("  Fusion : %s (%d soudure(s))." % (explication, soudures))
    return True


def rattacher_crimee_a_ukraine(pays):
    """Déplace le morceau « Crimée » de la Russie vers l'Ukraine,
    puis le soude au continent pour qu'aucun trait ne les sépare.
    Renvoie True si le déplacement a bien eu lieu."""
    russie = ukraine = None
    for element in pays:
        code = element["properties"]["iso"]
        if code == "RUS":
            russie = element
        elif code == "UKR":
            ukraine = element
    if russie is None or ukraine is None:
        return False

    lon_min, lat_min, lon_max, lat_max = CRIMEE_BOITE

    def est_la_crimee(polygone):
        contour = polygone[0]
        lons = [point[0] for point in contour]
        lats = [point[1] for point in contour]
        return (lon_min <= min(lons) and max(lons) <= lon_max
                and lat_min <= min(lats) and max(lats) <= lat_max)

    morceaux_russie = liste_des_polygones(russie["geometry"])
    crimee = [m for m in morceaux_russie if est_la_crimee(m)]
    if len(crimee) != 1:
        # Le fichier source a changé : on préfère ne rien faire plutôt que
        # de déplacer le mauvais morceau, et on le signale.
        print("  ATTENTION : %d morceau(x) trouvé(s) dans la zone de la Crimée,"
              " déplacement annulé." % len(crimee))
        return False

    restants = [m for m in morceaux_russie if not est_la_crimee(m)]
    russie["geometry"] = {"type": "MultiPolygon", "coordinates": restants}

    morceaux_ukraine = liste_des_polygones(ukraine["geometry"]) + crimee

    # La Crimée est reliée au continent par l'isthme de Perekop : les deux
    # morceaux se touchent déjà. On les soude pour qu'aucun trait de contour
    # ne vienne dessiner une frontière à l'intérieur de l'Ukraine.
    contour_crimee = crimee[0][0]
    for indice, morceau in enumerate(morceaux_ukraine):
        if morceau is crimee[0]:
            continue
        fusion = souder(morceau[0], contour_crimee)
        if fusion is not None:
            # Le morceau soudé remplace le continent, et la Crimée disparaît
            # en tant que morceau distinct.
            morceaux_ukraine[indice] = [fusion] + morceau[1:]
            morceaux_ukraine.remove(crimee[0])
            print("  Crimée soudée au continent : plus aucune frontière interne.")
            break
    else:
        print("  ATTENTION : soudure impossible, la Crimée reste un morceau"
              " séparé (un trait de contour restera visible).")

    if len(morceaux_ukraine) == 1:
        ukraine["geometry"] = {"type": "Polygon", "coordinates": morceaux_ukraine[0]}
    else:
        ukraine["geometry"] = {"type": "MultiPolygon", "coordinates": morceaux_ukraine}
    return True


# --- Programme principal --------------------------------------------------

FICHIER_FRONTIERES = os.path.join(RACINE, "data", "frontieres.json")


# Sur les cartes précises, quelques morceaux de plus apparaissent au 1:10m :
# ils sont rendus au pays dont ils font partie, sans trait entre les deux.
FUSIONS_PRECISES = {
    "CNM": "CYP",  # zone tampon de l'ONU à Chypre
    "KAB": "KAZ",  # Baïkonour : louée à la Russie, territoire kazakh
    "USG": "CUB",  # Guantánamo : louée aux États-Unis, territoire cubain
    "BRI": "BRA",  # « île brésilienne », administrée par le Brésil
}


def frontieres_precises(brut, disputes):
    """Ne garde que les traits partagés par deux pays : les frontières
    terrestres. Les côtes, dessinées par un seul pays, disparaissent — sur les
    cartes détaillées, ce sont celles d'OpenStreetMap, bien plus fines.

    Natural Earth dessine une frontière avec les mêmes points des deux côtés :
    un segment [A, B] qui appartient à deux pays différents est donc une
    frontière. Chaque morceau est d'abord rendu à son pays selon les mêmes
    choix que data/pays.json (fusions, territoires, Crimée, Golan)."""
    groupe = {}
    for code_absorbe, code_hote, _ in FUSIONS:
        groupe[code_absorbe] = code_hote
    for code_hote, codes in TERRITOIRES_RATTACHES.items():
        for code in codes:
            groupe[code] = code_hote
    groupe.update(FUSIONS_PRECISES)

    def clef(a, b):
        return (a, b) if a < b else (b, a)

    proprietaires = {}

    def ajouter(anneau, code):
        for a, b in zip(anneau, anneau[1:]):
            a, b = tuple(a), tuple(b)
            if a != b:
                proprietaires.setdefault(clef(a, b), set()).add(code)

    lon_min, lat_min, lon_max, lat_max = CRIMEE_BOITE
    for element in brut["features"]:
        code = element["properties"].get("ADM0_A3")
        if code in ("IND", "CHN") and corriger_demchok(element["geometry"]) != 1:
            raise RuntimeError("ligne de Demchok introuvable (%s)" % code)
        if not code or code == "-99" or code in PAYS_EXCLUS:
            continue
        code = CORRECTIONS_CODES.get(code, code)
        code = groupe.get(code, code)
        geometrie = {"type": element["geometry"]["type"],
                     "coordinates": arrondir(element["geometry"]["coordinates"])}
        for polygone in liste_des_polygones(geometrie):
            proprio = code
            if code == "RUS":
                lons = [pt[0] for pt in polygone[0]]
                lats = [pt[1] for pt in polygone[0]]
                if (lon_min <= min(lons) and max(lons) <= lon_max
                        and lat_min <= min(lats) and max(lats) <= lat_max):
                    proprio = "UKR"  # la Crimée (résolution ONU 68/262)
            for anneau in polygone:
                ajouter(anneau, proprio)

    # Le Golan (résolution ONU 497) : Natural Earth le dessine dans Israël.
    # Tout son pourtour devient syrien ; la ligne de 1967, à l'intérieur du
    # contour israélien, devient la frontière Israël–Syrie ; et la ligne de
    # cessez-le-feu, entre le Golan et le reste de la Syrie, disparaît.
    golan = contour_dispute(disputes, NOM_GOLAN)
    if golan:
        for a, b in zip(golan, golan[1:]):
            a, b = tuple(a), tuple(b)
            if a == b:
                continue
            codes = proprietaires.setdefault(clef(a, b), set())
            if "ISR" in codes:
                codes.discard("ISR")   # au bord du Golan : plus israélien
            else:
                codes.add("ISR")       # ligne de 1967 : Israël d'un côté
            codes.add("SYR")
        print("  Golan rendu à la Syrie (résolution ONU 497).")
    else:
        print("  ATTENTION : Golan introuvable dans le fichier des zones disputées.")

    segments = [s for s, codes in proprietaires.items() if len(codes) >= 2]

    # Raboutage : on part des bouts (points qui ne touchent pas exactement
    # deux segments), puis on referme les boucles restantes (îles partagées).
    voisins = {}
    for a, b in segments:
        voisins.setdefault(a, []).append(b)
        voisins.setdefault(b, []).append(a)
    vus = set()

    def suivre(depart, suivant):
        ligne = [depart, suivant]
        vus.add((depart, suivant) if depart < suivant else (suivant, depart))
        while len(voisins[ligne[-1]]) == 2:
            prochain = next((p for p in voisins[ligne[-1]]
                             if ((ligne[-1], p) if ligne[-1] < p else (p, ligne[-1])) not in vus), None)
            if prochain is None:
                break
            vus.add((ligne[-1], prochain) if ligne[-1] < prochain else (prochain, ligne[-1]))
            ligne.append(prochain)
        return ligne

    lignes = []
    for point in voisins:
        if len(voisins[point]) != 2:
            for v in voisins[point]:
                if ((point, v) if point < v else (v, point)) not in vus:
                    lignes.append(suivre(point, v))
    for a, b in segments:
        if (a, b) not in vus:
            lignes.append(suivre(a, b))

    resultat = {"type": "FeatureCollection", "features": [{
        "type": "Feature", "properties": {},
        "geometry": {"type": "MultiLineString",
                     "coordinates": [[list(p) for p in l] for l in lignes]},
    }]}
    with open(FICHIER_FRONTIERES, "w", encoding="utf-8") as fichier:
        json.dump(resultat, fichier, separators=(",", ":"))
    print("-" * 55)
    print("  %d segments de frontière, raboutés en %d lignes."
          % (len(segments), len(lignes)))
    print("  Écrit dans data/frontieres.json  (%d Ko)"
          % round(os.path.getsize(FICHIER_FRONTIERES) / 1024))


def rattacher_pour_les_dirigeants(pays):
    """Les cartes du FMI montrent Porto Rico, Hong Kong, Macao et Aruba à part,
    puisque le FMI publie leurs chiffres à part. Sur la carte des dirigeants,
    Antonin les veut avec leur État (13 décembre 2026), comme les îles Vierges
    américaines ou Curaçao : ils n'ont pas de dirigeant à eux.

    On ne touche pas à data/pays.json : on écrit à côté, dans
    data/pays-dirigeants.json, la nouvelle forme des trois États concernés.
    La carte des dirigeants la prend à la place de l'ancienne."""
    copie = json.loads(json.dumps(pays))
    # L'arrondi laisse parfois deux fois de suite le même point (à Hong Kong
    # notamment) : la frontière commune ne se lit plus pareil des deux côtés
    # et souder() renonce. On retire ces doublons, sur la copie seulement.
    concernes = set(HOTES_DES_TERRITOIRES) | set(HOTES_DES_TERRITOIRES.values())
    for element in copie:
        if element["properties"]["iso"] in concernes:
            for polygone in liste_des_polygones(element["geometry"]):
                for k, anneau in enumerate(polygone):
                    polygone[k] = [pt for i, pt in enumerate(anneau)
                                   if i == 0 or pt != anneau[i - 1]]
    for code in sorted(HOTES_DES_TERRITOIRES):
        if not fusionner(copie, code, HOTES_DES_TERRITOIRES[code]):
            raise RuntimeError("rattachement %s impossible" % code)
    hotes = sorted(set(HOTES_DES_TERRITOIRES.values()))
    formes = {e["properties"]["iso"]: e["geometry"] for e in copie
              if e["properties"]["iso"] in hotes}
    with open(FICHIER_DIRIGEANTS, "w", encoding="utf-8") as fichier:
        json.dump({"retires": sorted(HOTES_DES_TERRITOIRES), "formes": formes},
                  fichier, separators=(",", ":"))
    print("  Écrit dans data/pays-dirigeants.json : %s rattachés à leur État."
          % ", ".join(sorted(HOTES_DES_TERRITOIRES)))


def main():
    global DECIMALES
    precis = "--precis" in sys.argv
    print("Préparation du fond de carte StatsMaps" + (" (frontières précises)" if precis else ""))
    print("-" * 55)

    if precis:
        # 4 décimales ≈ 10 m : le 1:10m n'est de toute façon pas plus fin.
        DECIMALES = 4
        brut = telecharger(SOURCE_URL.replace("_50m_", "_10m_"))
        disputes = telecharger(SOURCE_DISPUTES.replace("_50m_admin_0_breakaway_disputed_areas", "_10m_admin_0_disputed_areas"))
        frontieres_precises(brut, disputes)
        return
    else:
        brut = telecharger(SOURCE_URL)
        disputes = telecharger(SOURCE_DISPUTES)
    pays_entrants = brut["features"]
    print("  %d pays trouvés dans le fichier source." % len(pays_entrants))

    pays_sortants = []
    ignores = []

    for element in pays_entrants:
        props = element["properties"]
        code = props.get("ADM0_A3")

        if not code or code == "-99" or code in PAYS_EXCLUS:
            ignores.append(props.get("NAME", "?"))
            continue

        if code in ("IND", "CHN") and corriger_demchok(element["geometry"]) != 1:
            raise RuntimeError("ligne de Demchok introuvable (%s)" % code)

        # On applique la correction de code si nécessaire.
        code = CORRECTIONS_CODES.get(code, code)

        geometrie = {
            "type": element["geometry"]["type"],
            "coordinates": arrondir(element["geometry"]["coordinates"]),
        }
        geometrie = anneaux_valides(geometrie)

        if geometrie is None:
            ignores.append(props.get("NAME", "?"))
            continue

        # Le nom du pays dans chacune des langues du site. Natural Earth laisse
        # parfois un champ vide : on retombe alors sur le nom anglais court.
        noms = {}
        for langue, champ in LANGUES.items():
            noms[langue] = props.get(champ) or props.get("NAME") or code
        noms.update(NOMS_COURTS.get(code, {}))

        # Le code à deux lettres sert uniquement à fabriquer le drapeau.
        # "_EH" est la version corrigée par Natural Earth : elle rattrape les
        # pays laissés à "-99" dans la colonne d'origine (dont la France !).
        code_deux_lettres = props.get("ISO_A2_EH") or props.get("ISO_A2") or ""
        emoji = drapeau(code_deux_lettres)
        if code in TERRITOIRES:
            # Deux drapeaux collés : l'État d'abord, le territoire ensuite.
            emoji = drapeau(TERRITOIRES[code]) + emoji

        proprietes = {"iso": code}
        proprietes.update(noms)
        proprietes["d"] = emoji  # "d" comme drapeau

        pays_sortants.append({
            "type": "Feature",
            # La propriété "iso" sert d'identifiant à MapLibre (via promoteId)
            # pour colorier un pays au survol et lui attacher sa valeur.
            "properties": proprietes,
            "geometry": geometrie,
        })

        # "p" comme pays : à faire figurer dans le classement bien que le FMI
        # ne publie rien. "t" comme territoire : à montrer mais pas à compter.
        if code in PAYS_HORS_FMI:
            pays_sortants[-1]["properties"]["p"] = 1
        if code in TERRITOIRES:
            pays_sortants[-1]["properties"]["t"] = 1

    if rattacher_crimee_a_ukraine(pays_sortants):
        print("  Crimée rattachée à l'Ukraine (résolution ONU 68/262).")

    deplacer_iles(pays_sortants, "RUS", "JPN", KOURILES_BOITE,
                  "Kouriles du Sud rattachées au Japon")

    if rattacher_golan_a_la_syrie(pays_sortants, contour_dispute(disputes, NOM_GOLAN)):
        print("  Golan rattaché à la Syrie (résolution ONU 497).")

    for code_absorbe, code_hote, explication in FUSIONS:
        if not fusionner(pays_sortants, code_absorbe, code_hote, explication):
            print("  ATTENTION : fusion %s -> %s impossible." % (code_absorbe, code_hote))

    soudures = recoller_le_180e_meridien(pays_sortants)
    print("  %d terre(s) recollée(s) de part et d'autre du 180e méridien." % soudures)

    # Le cadrage est mémorisé MAINTENANT, avant l'ajout des enclaves et le
    # rattachement des territoires : c'est le pays lui-même qu'on veut cadrer.
    for element in pays_sortants:
        element["properties"]["c"] = cadrage_du_pays(element["geometry"])

    enclaves_ajoutees = ajouter_enclaves(pays_sortants)

    # Les territoires dépendants prennent la couleur de leur État.
    for code_hote in sorted(TERRITOIRES_RATTACHES):
        rattaches = [code for code in TERRITOIRES_RATTACHES[code_hote]
                     if fusionner(pays_sortants, code, code_hote)]
        manquants = set(TERRITOIRES_RATTACHES[code_hote]) - set(rattaches)
        print("  %s ← %d territoire(s) rattaché(s)%s"
              % (code_hote, len(rattaches),
                 " ; INTROUVABLES : %s" % ", ".join(sorted(manquants)) if manquants else ""))

    # En tout dernier, une fois que plus personne ne touche à la liste : les
    # pays qui portent une enclave passent à la fin, pour être peints par-dessus
    # leur voisin. Voir le détail dans la fonction.
    remonter_les_hotes_denclaves(pays_sortants, enclaves_ajoutees)

    rattacher_pour_les_dirigeants(pays_sortants)

    resultat = {"type": "FeatureCollection", "features": pays_sortants}

    os.makedirs(os.path.dirname(FICHIER_SORTIE), exist_ok=True)
    with open(FICHIER_SORTIE, "w", encoding="utf-8") as fichier:
        json.dump(resultat, fichier, separators=(",", ":"), ensure_ascii=False)

    poids_ko = os.path.getsize(FICHIER_SORTIE) / 1024
    print("-" * 55)
    print("  %d pays conservés." % len(pays_sortants))
    if ignores:
        print("  %d ignorés (trop petits ou sans code) : %s"
              % (len(ignores), ", ".join(ignores)))
    print("  Écrit dans data/pays.json  (%d Ko)" % round(poids_ko))
    print("Terminé.")


if __name__ == "__main__":
    try:
        main()
    except Exception as erreur:
        print("ERREUR : %s" % erreur, file=sys.stderr)
        sys.exit(1)
