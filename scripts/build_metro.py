#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_metro.py — prépare la carte des métros du monde.

Ce que fait ce script, en une phrase :
il demande à OpenStreetMap OÙ sont les métros du monde et à quoi ils
ressemblent, à Wikidata CE QU'ILS SONT et comment on les nomme dans les treize
langues du site, puis range le tout dans data/metro/.

À lancer :  python3 scripts/build_metro.py
Aucune installation nécessaire (bibliothèque standard de Python uniquement).

  ── Pourquoi ces deux sources, et pas Wikipédia ────────────────────────────

La version précédente lisait la page « List of metro systems » de Wikipédia en
grattant son HTML. Cela marchait, mais tenait à la mise en page d'une page que
personne ne nous a promis de laisser en l'état, et obligeait à recoller à la
main soixante-dix noms de pays sur leur code ISO.

Ici, chaque source ne dit que ce qu'elle sait le mieux :

  OpenStreetMap ... le terrain. Le tracé exact de chaque ligne, sa couleur
                    officielle, ses stations, les rails en travaux, et le nom
                    de la ville la plus proche. C'est aussi lui qui décide
                    ce qu'est un métro : une ligne « route=subway ».
  Wikidata ....... l'état civil. Le nom de la ville dans les treize langues,
                    le code ISO de son pays, l'année d'ouverture du réseau et
                    sa fréquentation annuelle. Tout arrive en quelques
                    requêtes, sous forme de tableau — rien à gratter.

Ce que l'on perd, et il faut le savoir : la fréquentation n'est connue que
pour la moitié des réseaux environ, et la frontière entre « métro » et
« tramway » est désormais celle du balisage d'OpenStreetMap, inégale selon
les pays. Les « métros légers » (route=light_rail) sont écartés : choix
d'Antonin le 15/12/2026, après Los Angeles, où seules les lignes B et D sont
un vrai métro (A, C, E et K roulent en partie dans la rue). SAUF ceux que
« List of metro systems » compte parmi les métros (LEGERS_GARDES) : le DLR
de Londres, le REM de Montréal, les lignes automatiques du Japon… Ce
tableau de Wikipédia est la source première de la carte (décision
d'Antonin, 15/12/2026, le soir).

Le script est long à tourner la première fois (il télécharge tous les métros
du monde, poliment). Tout est gardé dans scripts/.cache-metro/ : les fois
suivantes il repart de là. Pour tout retélécharger : --neuf
"""

import json
import math
import os
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.request

# --- Où l'on prend les données -------------------------------------------

# Le serveur d'OpenStreetMap France d'abord (rapide ; validé par Antonin le
# 15/12/2026), l'allemand en secours. kumi.systems, en panne, a été retiré.
# Jamais de serveur russe.
OVERPASS = [
    "https://overpass.openstreetmap.fr/api/interpreter",
    "https://overpass-api.de/api/interpreter",
]

WIKIDATA = "https://query.wikidata.org/sparql"

# Les treize langues du site.
LANGUES = ["fr", "en", "uk", "de", "es", "it", "pt", "pl", "ja", "ko", "tr", "hi", "ar"]

DOSSIER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".cache-metro")
SORTIE = os.path.join(DOSSIER, "data", "metro")

EN_TETES = {"User-Agent": "StatsMaps/1.0 (+https://statsmaps.com)"}


# --- Petits outils --------------------------------------------------------

def dit(*a):
    print(*a, flush=True)


def cache_lire(nom):
    chemin = os.path.join(CACHE, nom)
    if os.path.exists(chemin) and "--neuf" not in sys.argv:
        with open(chemin, encoding="utf-8") as f:
            return json.load(f)
    return None


def cache_ecrire(nom, valeur):
    os.makedirs(CACHE, exist_ok=True)
    with open(os.path.join(CACHE, nom), "w", encoding="utf-8") as f:
        json.dump(valeur, f, ensure_ascii=False)


def telecharger(url, donnees=None, essais=4, entetes=None):
    """Télécharge une page. Réessaie si le serveur est occupé."""
    for n in range(essais):
        try:
            corps = donnees.encode() if donnees else None
            req = urllib.request.Request(url, data=corps, headers=entetes or EN_TETES)
            with urllib.request.urlopen(req, timeout=900) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as e:
            if n == essais - 1:
                raise
            attente = 20 * (n + 1)
            dit(f"    … {type(e).__name__} ; nouvel essai dans {attente} s")
            time.sleep(attente)


def slug(texte):
    """« Saint-Pétersbourg » -> « saint-petersbourg ». Sert aux noms de fichiers."""
    t = unicodedata.normalize("NFD", texte or "")
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    t = t.lower().replace("'", "-").replace("’", "-")
    t = re.sub(r"[^a-z0-9]+", "-", t).strip("-")
    return t or "ville"


# --- Étape 1 : OpenStreetMap, tous les métros du monde --------------------

# On découpe le monde en six pavés plutôt que d'interroger ville par ville.
# Il n'y a que 2 582 lignes de métro sur la planète : six requêtes suffisent,
# et surtout on n'a plus besoin de savoir À L'AVANCE quelles villes ont un
# métro — c'est justement ce que la liste de Wikipédia servait à dire.
#              (sud,  ouest, nord,  est)
PAVES = [
    ("ameriques-nord", (5, -180, 85, -30)),
    ("ameriques-sud", (-60, -95, 5, -30)),
    ("europe-afrique", (-40, -30, 85, 45)),
    ("asie-ouest-sud", (-40, 45, 85, 100)),
    ("asie-est-nord", (28, 100, 85, 180)),
    ("asie-est-sud", (-50, 100, 28, 180)),
]

REQUETE = """[out:json][timeout:900];
(
  relation["route"="subway"]({boite});
  relation["route"="light_rail"]({boite});
);
out geom;
way["railway"="construction"]["construction"="subway"]({boite});
out geom;
"""

# Les rails en travaux sont notés de deux façons dans OpenStreetMap :
# l'ancienne, « construction=subway », et la récente,
# « construction:railway=subway ». La première requête ne lisait que
# l'ancienne : la ligne 1 de Bogotá, notée à la nouvelle façon, manquait
# (15/12/2026). Cette seconde requête, plus légère, est gardée à part.
# Troisième façon, rencontrée à Los Angeles (prolongement de la ligne D vers
# Century City) : « railway=subway » ET « construction=subway » à la fois.
REQUETE_CHANTIERS = """[out:json][timeout:600];
(
  way["railway"="construction"]["construction:railway"="subway"]({boite});
  way["railway"="subway"]["construction"="subway"]({boite});
  way["railway"="subway"]["construction:railway"="subway"]({boite});
);
out geom;
"""

# Pour ces chantiers, le serveur d'OpenStreetMap France d'abord (validé par
# Antonin le 15/12/2026), l'allemand en secours. Jamais de serveur russe.
OVERPASS_CHANTIERS = [
    "https://overpass.openstreetmap.fr/api/interpreter",
    "https://overpass-api.de/api/interpreter",
]


def moissonner():
    """Télécharge les six pavés du monde, ou les relit dans le cache."""
    for nom, (s, o, n, e) in PAVES:
        fichier = f"osm-{nom}.json"
        if cache_lire(fichier) is not None:
            dit(f"  {nom} : déjà dans le cache")
            continue
        dit(f"  {nom} … ")
        req = REQUETE.format(boite=f"{s},{o},{n},{e}")
        derniere = None
        for essai in range(3):
            for serveur in OVERPASS:
                try:
                    d = json.loads(telecharger(
                        serveur, "data=" + urllib.parse.quote(req), essais=1))
                    cache_ecrire(fichier, d)
                    dit(f"    {len(d.get('elements', []))} objets")
                    time.sleep(5)      # on ne bouscule pas un serveur bénévole
                    derniere = None
                    break
                except Exception as ex:
                    derniere = ex
                    dit(f"    … {serveur.split('/')[2]} : {type(ex).__name__}")
                    time.sleep(20)
            if derniere is None:
                break
        if derniere is not None:
            raise derniere


def moissonner_chantiers():
    """Les rails en travaux notés à la nouvelle façon, pavé par pavé."""
    for nom, (s, o, n, e) in PAVES:
        fichier = f"osm-chantiers2-{nom}.json"
        if cache_lire(fichier) is not None:
            continue
        req = REQUETE_CHANTIERS.format(boite=f"{s},{o},{n},{e}")
        for essai in range(12):
            try:
                d = json.loads(telecharger(OVERPASS_CHANTIERS[essai % 2],
                               "data=" + urllib.parse.quote(req), essais=1))
                if "error" in (d.get("remark") or ""):
                    raise RuntimeError(d["remark"][:100])
                cache_ecrire(fichier, d)
                dit(f"  chantiers {nom} : {len(d.get('elements', []))} tronçons")
                time.sleep(5)
                break
            except Exception as ex:
                dit(f"    … {type(ex).__name__}, nouvel essai")
                time.sleep(min(90, 10 * (essai + 1)))
        else:
            raise RuntimeError("Overpass ne répond pas : relancer plus tard")


# LES STATIONS EN CONSTRUCTION (demande d'Antonin, 15/12/2026). Celles qui
# roulent viennent de la liste des arrêts de chaque ligne ; une ligne en
# travaux n'en a pas encore, il faut donc les chercher à part. OpenStreetMap
# les note de plusieurs façons, relevées à Paris : « railway=construction »
# avec « construction=station », ou « construction:railway=station », ou
# « construction:public_transport=station ». Beaucoup ne disent pas s'il
# s'agit d'une gare de métro, de train ou de tramway : on ne gardera (voir
# stations_en_chantier) que celles posées sur des rails de métro en travaux.
REQUETE_GARES = """[out:json][timeout:600];
(
  nwr["railway"="construction"]["construction"~"^(station|halt|stop)$"]({boite});
  nwr["construction:railway"~"^(station|halt|stop)$"]({boite});
  nwr["construction:public_transport"="station"]({boite});
  nwr["construction:station"="subway"]({boite});
);
out tags center;
"""


def moissonner_gares_en_chantier():
    """Les stations en construction du monde entier, pavé par pavé."""
    for nom, (s, o, n, e) in PAVES:
        fichier = f"osm-gares-chantier-{nom}.json"
        if cache_lire(fichier) is not None:
            continue
        req = REQUETE_GARES.format(boite=f"{s},{o},{n},{e}")
        for essai in range(12):
            try:
                d = json.loads(telecharger(OVERPASS_CHANTIERS[essai % 2],
                               "data=" + urllib.parse.quote(req), essais=1))
                if "error" in (d.get("remark") or ""):
                    raise RuntimeError(d["remark"][:100])
                cache_ecrire(fichier, d)
                dit(f"  stations en construction {nom} : {len(d.get('elements', []))}")
                time.sleep(5)
                break
            except Exception as ex:
                dit(f"    … {type(ex).__name__}, nouvel essai")
                time.sleep(min(90, 10 * (essai + 1)))
        else:
            raise RuntimeError("Overpass ne répond pas : relancer plus tard")


def lire_gares_en_chantier():
    """[(lon, lat, nom)] des stations en construction, sans les tramways."""
    vues, gares = set(), []
    for nom, _ in PAVES:
        d = cache_lire(f"osm-gares-chantier-{nom}.json") or {"elements": []}
        for e in d.get("elements", []):
            if (e["type"], e["id"]) in vues:
                continue
            vues.add((e["type"], e["id"]))
            t = e.get("tags", {})
            genre = " ".join(str(t.get(k, "")) for k in (
                "construction", "construction:railway", "construction:station", "station"))
            if "tram" in genre or "light_rail" in genre or t.get("tram") == "yes":
                continue
            p = e.get("center") or e
            if p.get("lon") is None:
                continue
            gares.append((p["lon"], p["lat"], nom_de_station(t) or ""))
    return gares


def est_un_chantier_de_metro(voie):
    """Un tronçon en travaux de MÉTRO, et non de métro léger ou de tramway
    (l'ancien cache contient encore des « construction=light_rail »)."""
    t = voie.get("tags", {})
    # Les voies de dépôt, de garage et d'embranchement ne sont pas la ligne :
    # à Sydney, les 8 km de voies du futur dépôt de Clyde gonflaient le
    # chantier et faisaient une tache orange sur la carte (15/12/2026).
    if t.get("service") in ("yard", "siding", "spur"):
        return False
    return "subway" in (t.get("construction"), t.get("construction:railway"))


# Les monorails et navettes automatiques que Wikipédia compte dans un métro
# (« List of metro systems ») : la moisson ne lit que « subway » et
# « light_rail ». À Bangkok, Wikipédia compte 133 km pour le MRT avec ses
# monorails jaune et rose, et 70 km pour le BTS avec la Gold Line (Antonin,
# 16/12/2026). Numéros des relations d'OpenStreetMap.
RELATIONS_AJOUTEES = [
    15806897, 15806898,             # MRT, ligne jaune (monorail)
    16740886, 16740887,             # MRT, ligne rose (monorail)
    19149752, 19150155,             # MRT, ligne rose, branche Muang Thong Thani
    11681439, 11681440,             # BTS, Gold Line (navette automatique)
    # Séoul : la ligne Shinbundang, que Wikipédia compte comme un second
    # réseau (Neo Trans) ; OSM la note en train (Antonin, 16/12/2026).
    6060963, 12814871,
    # Wuhu (monorail, sans réseau dans OSM) et la ligne Rinkai de Tokyo
    # (notée en train), deux métros du tableau (Antonin, 16/12/2026).
    13401846, 13401847, 13601036, 13601037,
    3304256, 7963668,
]


# Leurs étiquettes à corriger : la branche de la ligne rose rejoint la ligne
# rose ; la Gold Line rejoint le réseau du BTS, qu'OSM écrit en thaï.
ETIQUETTES_AJOUTEES = {
    19149752: {"ref": "MRT Pink", "colour": "#E76589"},
    19150155: {"ref": "MRT Pink", "colour": "#E76589"},
    11681439: {"network": "รถไฟฟ้าบีทีเอส"},
    6060963: {"network": "신분당선", "route": "subway", "network:wikidata": ""},
    12814871: {"network": "신분당선", "route": "subway", "network:wikidata": ""},
    13401846: {"network": "芜湖轨道交通"}, 13401847: {"network": "芜湖轨道交通"},
    13601036: {"network": "芜湖轨道交通"}, 13601037: {"network": "芜湖轨道交通"},
    3304256: {"network": "りんかい線", "route": "subway"},
    7963668: {"network": "りんかい線", "route": "subway"},
    11681440: {"network": "รถไฟฟ้าบีทีเอส"},
}


def moissonner_relations_ajoutees():
    d = cache_lire("osm-relations-ajoutees.json")
    if d is None or {e["id"] for e in d.get("elements", [])} != set(RELATIONS_AJOUTEES):
        ids = ",".join(map(str, RELATIONS_AJOUTEES))
        req = f"[out:json][timeout:300];relation(id:{ids});out geom;"
        d = json.loads(telecharger(OVERPASS[0], "data=" + urllib.parse.quote(req)))
        cache_ecrire("osm-relations-ajoutees.json", d)
        dit(f"  relations ajoutées : {len(d.get('elements', []))}")
    return d.get("elements", [])


def lire_moisson():
    """Relit les six pavés, sans doublons : un métro à cheval sur deux pavés
    est renvoyé par les deux requêtes."""
    relations, voies = {}, {}
    for nom, _ in PAVES:
        for fichier in (f"osm-{nom}.json", f"osm-chantiers2-{nom}.json"):
            d = cache_lire(fichier) or {"elements": []}
            for e in d.get("elements", []):
                (relations if e["type"] == "relation" else voies)[e["id"]] = e
    voies = {i: v for i, v in voies.items() if est_un_chantier_de_metro(v)}
    for e in moissonner_relations_ajoutees():
        e.setdefault("tags", {}).update(ETIQUETTES_AJOUTEES.get(e["id"], {}))
        relations[e["id"]] = e
    return list(relations.values()), list(voies.values())


ARRETS_PAR_REQUETE = 3000


def moissonner_arrets(relations):
    """Le nom de chaque arrêt. Les relations disent OÙ sont les arrêts, jamais
    comment ils s'appellent : il faut le redemander, point par point. Chaque
    paquet est gardé dès qu'il arrive, pour reprendre là où l'on s'est arrêté
    si un serveur tombe."""
    ids = sorted({m["ref"] for r in relations for m in r.get("members", [])
                  if m.get("type") == "node" and "stop" in (m.get("role") or "")})
    connus = {int(k): v for k, v in (cache_lire("osm-arrets.json") or {}).items()}
    manquants = [i for i in ids if i not in connus]
    for debut in range(0, len(manquants), ARRETS_PAR_REQUETE):
        paquet = manquants[debut:debut + ARRETS_PAR_REQUETE]
        req = "[out:json][timeout:180];node(id:%s);out tags;" % ",".join(map(str, paquet))
        for essai in range(14):
            try:
                d = json.loads(telecharger(OVERPASS[(essai + 1) % 2],
                               "data=" + urllib.parse.quote(req), essais=1))
                break
            except Exception as ex:
                dit(f"    … {type(ex).__name__}, nouvel essai")
                time.sleep(min(60, 8 * (essai + 1)))
        else:
            raise RuntimeError("Overpass ne répond pas : relancer plus tard")
        noms = {e["id"]: e.get("tags", {}) for e in d.get("elements", [])}
        for i in paquet:
            connus[i] = {k: v for k, v in noms.get(i, {}).items()
                         if k in ("name", "name:fr", "name:en", "int_name",
                                  "name:latin", "official_name")}
        cache_ecrire("osm-arrets.json", connus)
        dit(f"    {min(debut + ARRETS_PAR_REQUETE, len(manquants))} / {len(manquants)} arrêts")
        time.sleep(4)
    return connus



# --- Étape 2 : de la géométrie -------------------------------------------


# Mots qui ne distinguent rien : ils reviennent dans presque tous les noms de
# réseau du monde et ne peuvent donc pas servir à reconnaître un réseau.
MOTS_VIDES = {
    "metro", "métro", "subway", "underground", "rail", "railway", "light",
    "transit", "rapid", "mass", "system", "line", "lines", "urban", "city",
    "the", "de", "du", "des", "la", "le", "of", "and", "et", "tunnelbana",
    "u", "bahn", "ubahn", "mrt", "lrt", "train", "tren", "metropolitana",
}

# La couleur d'une ligne qui n'en déclare aucune dans OpenStreetMap (4 % des
# lignes). Un gris bleuté, qui ne ressemble à aucune couleur officielle et se
# voit dans les deux thèmes.
COULEUR_INCONNUE = "#7A8A99"

# Au-delà de cette part de son tracé posée sur des rails « en construction »,
# une ligne n'est pas ouverte : c'est un chantier que quelqu'un a déjà décrit
# comme une ligne. La mesure ne laisse aucun doute — à Paris, la ligne 15 du
# Grand Paris Express est à 91 %, et les quatorze lignes en service à 0 %.
PART_EN_CHANTIER = 0.7

# 250 mètres de tolérance : à l'échelle d'un pays, un tracé au mètre près et
# un tracé au quart de kilomètre près sont le même trait à l'écran.
APERCU_TOLERANCE_M = 250.0

# 3 décimales = 110 mètres. Écrire plus, c'est écrire du bruit qu'aucun écran
# ne montrera jamais à cette échelle — et c'est un tiers du fichier en plus.
APERCU_DECIMALES = 3

def distance_km(a, b):
    """Distance à vol d'oiseau entre deux points (lon, lat), en kilomètres."""
    lon1, lat1, lon2, lat2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    d = (math.sin((lat2 - lat1) / 2) ** 2
         + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2)
    return 6371.0 * 2 * math.asin(min(1.0, math.sqrt(d)))

def longueur_km(points):
    return sum(distance_km(points[i], points[i + 1]) for i in range(len(points) - 1))

def alleger(points, tolerance_m=5.0):
    """Retire les points inutiles d'un tracé (algorithme de Douglas-Peucker).

    Un tunnel de métro est dessiné dans OpenStreetMap avec un point tous les
    quelques mètres. À l'écran, un écart de cinq mètres suffit : le
    tracé est identique à l'œil, et le fichier trois à cinq fois plus léger.
    """
    if len(points) < 3:
        return points
    # On travaille en mètres approximatifs pour que la tolérance ait un sens
    # partout : un degré de longitude vaut 111 km à l'équateur, 55 km à Paris.
    lat0 = math.radians(points[len(points) // 2][1])
    kx = 111320.0 * math.cos(lat0)
    ky = 110540.0

    def recur(deb, fin, garder):
        pire, imax = 0.0, -1
        ax, ay = points[deb][0] * kx, points[deb][1] * ky
        bx, by = points[fin][0] * kx, points[fin][1] * ky
        dx, dy = bx - ax, by - ay
        norme = dx * dx + dy * dy
        for i in range(deb + 1, fin):
            px, py = points[i][0] * kx, points[i][1] * ky
            if norme == 0:
                d = math.hypot(px - ax, py - ay)
            else:
                t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / norme))
                d = math.hypot(px - (ax + t * dx), py - (ay + t * dy))
            if d > pire:
                pire, imax = d, i
        if pire > tolerance_m:
            garder.add(imax)
            recur(deb, imax, garder)
            recur(imax, fin, garder)

    garder = {0, len(points) - 1}
    sys.setrecursionlimit(10000)
    recur(0, len(points) - 1, garder)
    return [points[i] for i in sorted(garder)]

def arrondir(points, decimales=5):
    """5 décimales = un mètre. Au-delà, on stocke du bruit."""
    return [[round(p[0], decimales), round(p[1], decimales)] for p in points]

def centre(points):
    return [sum(p[0] for p in points) / len(points),
            sum(p[1] for p in points) / len(points)]

def geometrie(element):
    """Les tracés d'un élément OpenStreetMap, sous forme de listes de points.

    Une relation est faite de plusieurs bouts de voie ; on garde l'identifiant
    de chacun, parce que les deux sens d'une même ligne partagent souvent les
    mêmes bouts et qu'il ne faut les compter — et les dessiner — qu'une fois.
    """
    bouts = {}
    if element["type"] == "way":
        g = element.get("geometry") or []
        if len(g) > 1:
            bouts[element["id"]] = [[p["lon"], p["lat"]] for p in g]
        return bouts
    for m in element.get("members", []):
        g = m.get("geometry")
        if m.get("type") == "way" and g and len(g) > 1:
            bouts[m["ref"]] = [[p["lon"], p["lat"]] for p in g]
    return bouts

def nom_de_ligne(tags):
    """Le nom court d'une ligne, débarrassé de son itinéraire.

    OpenStreetMap écrit « 长沙地铁二号线: 龙虎岭 → 光达 » ou
    « Ligne 8 : Pointe du Lac → Balard » : le nom de la ligne, puis son
    terminus de départ et d'arrivée. Comme on réunit les deux sens en une
    seule ligne, tout ce qui suit les deux-points ou la flèche est faux la
    moitié du temps. On le retire.
    """
    for cle in ("name", "name:en"):
        n = tags.get(cle)
        if n:
            n = re.split(r"\s*[:：]\s|\s*[→⇄↔<>]\s*|\s+=>\s+", n)[0].strip()
            # Le sens écrit en mots : « Skyline - Eastbound » et « Skyline -
            # Westbound », à Honolulu, faisaient deux lignes (15/12/2026).
            # Une parenthèse entière d'abord : « (南行 Southbound) », à Hong Kong.
            sens = r"\b(?:east|west|north|south|in|out)bound\b"
            n = re.sub(r"\s*\([^()]*" + sens + r"[^()]*\)\s*$", "", n, flags=re.I)
            n = re.sub(r"\s*[-–]?\s*" + sens + r"\s*$", "", n, flags=re.I).strip()
            n = sans_parenthese_ouverte(n)
            return n or None
    return None

def sans_parenthese_ouverte(n):
    """« MRT East-West Line (Tuas Link → Pasir Ris) », coupé à la flèche,
    laissait « MRT East-West Line (Tuas Link » : une parenthèse ouverte et
    jamais fermée, celle du terminus. On la retire, avec ce qu'elle contient,
    et le tiret qui traînait derrière (« Linha Centro - 1 (Recife -- »).
    Relevé sur une centaine de lignes, le 15/12/2026 (Singapour, Delhi,
    Mexico, Kuala Lumpur…). Les parenthèses fermées restent : « (Kadugodi) »."""
    ouvertes = []
    for i, c in enumerate(n):
        if c in "(（":
            ouvertes.append(i)
        elif c in ")）" and ouvertes:
            ouvertes.pop()
    if ouvertes:
        n = n[:ouvertes[0]]
    return re.sub(r"[\s\-–=]+$", "", n).strip()


def couleur_propre(valeur):
    """Ne garde qu'une couleur qu'un navigateur saura afficher.

    OpenStreetMap accepte « #E60012 » mais aussi « blue », « red/white » ou
    des fantaisies. On garde les codes hexadécimaux et les quelques noms de
    couleur de base ; le reste devient « pas de couleur », et la ligne prend
    alors la couleur neutre du site.
    """
    if not valeur:
        return None
    v = valeur.strip().split(";")[0].split("/")[0].strip()
    if re.fullmatch(r"#[0-9a-fA-F]{6}", v):
        return v.upper()
    if re.fullmatch(r"#[0-9a-fA-F]{3}", v):
        return ("#" + "".join(c * 2 for c in v[1:])).upper()
    NOMMEES = {
        "red": "#E4002B", "blue": "#0057B8", "green": "#00843D",
        "yellow": "#FFD100", "orange": "#FF8200", "purple": "#6A2C91",
        "brown": "#7B4B28", "pink": "#F58FB0", "grey": "#8A8D8F",
        "gray": "#8A8D8F", "black": "#2B2B2B", "white": "#D9D9D9",
        "cyan": "#00AEC7", "magenta": "#C6168D", "lime": "#8DC63F",
        "silver": "#B9BBB6", "gold": "#C5A253", "navy": "#003057",
        "teal": "#00857D", "olive": "#7A7C3C", "maroon": "#7C2529",
        "violet": "#8A2BE2", "turquoise": "#40E0D0", "beige": "#D9C9A3",
        "aqua": "#00B5AD", "deepskyblue": "#00BFFF", "seagreen": "#2E8B57",
        "lightgreen": "#90EE90",
    }
    return NOMMEES.get(v.lower())

def mots_cles(texte):
    """Les mots d'un nom qui servent vraiment à le reconnaître.

    « Docklands Light Railway » -> {docklands} ; « Paris Metro » -> {paris}.
    """
    t = unicodedata.normalize("NFD", (texte or "").lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return {m for m in re.split(r"[^a-z0-9]+", t) if len(m) > 2 and m not in MOTS_VIDES}

def km_sans_voies_doubles(traces, proche_m=25.0):
    """La longueur des VOIES réellement posées par un ensemble de tracés.

    Sert pour une ligne comme pour une ville entière. Deux pièges se
    cumulent, et il faut les défaire tous les deux.

    Le premier : un métro est dessiné VOIE PAR VOIE dans OpenStreetMap, deux
    traits parallèles distants d'une dizaine de mètres, et une ligne y figure
    une fois par sens. Additionner ces tracés donne une ligne deux fois trop
    longue — la ligne 1 de Paris mesure 16,6 km et s'annonçait 39.

    Le second : à New York, vingt-huit services empruntent les mêmes tunnels.
    La somme de leurs longueurs fait 900 km, alors que le métro de New York
    en mesure 380 à 400 : c'est la longueur des lignes qu'on publie partout,
    un tunnel parcouru par quatre services ne comptant qu'une fois.

    On mesure donc l'union : les tracés sont examinés du plus long au plus
    court, et chacun ne compte que la PART de sa longueur qui n'est pas déjà
    à moins de 25 m d'un tracé compté avant lui (un point tous les 25 m sert
    à la mesurer). La portion propre d'une ligne qui partage un tronc commun
    avec une autre est donc bien comptée, et le tronc une seule fois.

    Mesuré le 15/12/2026 contre les chiffres officiels : Paris ligne 1
    17,5 km (16,6), ligne 13 24,0 (24,3) ; New York 395 (399) ; Londres 394
    (402) ; Tokyo 301 (Tokyo Metro + Toei : 304). L'ancienne méthode, qui
    jetait les tracés entiers suivis à plus de 75 %, donnait 19,2 km pour
    la ligne 1, et 439 pour New York.

    Les tracés restent DESSINÉS en entier : à l'écran les voies parallèles se
    confondent, et les effacer ferait disparaître la moitié des aiguillages.
    Ce n'est que le compteur de kilomètres qui les ignore.
    """
    CASE = 50.0        # côté des cases du quadrillage de recherche, en mètres

    def cases(p, autour=False):
        x = int(p[0] * 111320 * math.cos(math.radians(p[1])) / CASE)
        y = int(p[1] * 110540 / CASE)
        if not autour:
            return [(x, y)]
        return [(x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1)]

    # Un tracé n'est comparé qu'aux tracés comptés AVANT lui, jamais à
    # lui-même : ses propres points voisins (25 m) tomberaient sous le
    # seuil de 25 m dans les courbes, et la ligne perdrait un quart de
    # sa longueur.
    retenus, total = {}, 0.0
    for t in sorted((t for t in traces if len(t) > 1), key=longueur_km, reverse=True):
        points = points_tous_les(t, 25)
        neufs = sum(1 for p in points
                    if not any(distance_km(p, q) * 1000 < proche_m
                               for c in cases(p, True) for q in retenus.get(c, ())))
        total += longueur_km(t) * neufs / len(points)
        for p in points:
            retenus.setdefault(cases(p)[0], []).append(p)
    return total


def pas_encore_ouverte(traces, chantiers):
    """La ligne roule-t-elle sur des rails encore en travaux ?

    Rien dans OpenStreetMap ne dit qu'une ligne n'a pas encore ouvert : la
    ligne 15 de Paris y est décrite exactement comme la ligne 1, sans date ni
    mention de chantier. Mais SES RAILS, eux, sont balisés « en construction ».
    C'est donc le terrain qu'on interroge, et non l'étiquette.
    """
    if not chantiers or not traces:
        return False

    CASE = 60.0        # côté des cases du quadrillage, en mètres
    PROCHE_M = 40.0

    def case(p):
        return (int(p[0] * 111320 * math.cos(math.radians(p[1])) / CASE),
                int(p[1] * 110540 / CASE))

    grille = {}
    for t in chantiers:
        for p in t:
            grille.setdefault(case(p), []).append(p)

    points = [p for t in traces for p in t]
    dessus = 0
    for p in points:
        x, y = case(p)
        voisins = [q for i in (-1, 0, 1) for j in (-1, 0, 1)
                   for q in grille.get((x + i, y + j), ())]
        if any(distance_km(p, q) * 1000 < PROCHE_M for q in voisins):
            dessus += 1
    return dessus > PART_EN_CHANTIER * len(points)

def enchainer(segments):
    """Recolle bout à bout les morceaux d'une même ligne.

    OpenStreetMap découpe une ligne en dizaines de petits tronçons (un par
    portion entre deux aiguillages). Recollés, ils font deux ou trois longs
    tracés au lieu de quarante : le fichier est bien plus léger, et surtout
    la simplification qui suit peut alors couper franchement dans les points.
    """
    restants = [list(s) for s in segments if len(s) > 1]
    chemins = []
    while restants:
        chemin = restants.pop()
        colle = True
        while colle:
            colle = False
            for i, s in enumerate(restants):
                if s[0] == chemin[-1]:
                    chemin = chemin + s[1:]
                elif s[-1] == chemin[-1]:
                    chemin = chemin + s[-2::-1]
                elif s[-1] == chemin[0]:
                    chemin = s[:-1] + chemin
                elif s[0] == chemin[0]:
                    chemin = s[:0:-1] + chemin
                else:
                    continue
                restants.pop(i)
                colle = True
                break
        chemins.append(chemin)
    return chemins

def sans_doublons(points):
    """Après l'arrondi à 110 m, deux points voisins tombent souvent au même
    endroit : un tracé sur trois devient « A, A, B, B, B, C »."""
    propres = [points[0]]
    for p in points[1:]:
        if p != propres[-1]:
            propres.append(p)
    return propres

def ecrire(chemin, valeur):
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(valeur, f, ensure_ascii=False, separators=(",", ":"))
    return os.path.getsize(chemin)



# --- Étape 3 : ranger les lignes par réseau, puis par ville ---------------

# Deux lignes d'un même réseau distantes de plus de cela sont deux réseaux
# différents qui portent le même nom : « Metro » tout court sert d'étiquette
# dans une dizaine de pays. Soixante kilomètres, c'est plus que la plus longue
# agglomération à métro et bien moins que la distance entre deux villes.
MEME_RESEAU_KM = 60

# Au-delà de cette distance, aucune ville d'OpenStreetMap n'est assez proche
# pour qu'on puisse dire à qui appartient un réseau : on le laisse tomber.
VILLE_TROP_LOIN_KM = 45


def grappes(objets, position, seuil_km):
    """Regroupe des objets proches de proche en proche (« single-link »).

    Deux réseaux qui se touchent n'en font qu'un ; deux réseaux éloignés
    restent deux, même s'ils portent le même nom.
    """
    n = len(objets)
    parent = list(range(n))

    def racine(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    # Un quadrillage à la maille du seuil : deux objets assez proches pour
    # être liés tombent forcément dans la même case ou dans une case voisine.
    # Sans lui, cinq mille chantiers feraient vingt-cinq millions de mesures.
    #
    # La maille est comptée EN KILOMÈTRES et non en degrés : un degré de
    # longitude vaut 111 km à l'équateur mais 55 à Oslo, et une maille en
    # degrés y serait deux fois trop étroite — deux tronçons voisins
    # tomberaient dans des cases non adjacentes, et ne seraient jamais liés.
    def case(p):
        return (int(p[0] * 111.320 * math.cos(math.radians(p[1])) / seuil_km),
                int(p[1] * 110.540 / seuil_km))

    cases = {}
    for i, o in enumerate(objets):
        cases.setdefault(case(position(o)), []).append(i)

    for i, o in enumerate(objets):
        x, y = case(position(o))
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for j in cases.get((x + dx, y + dy), ()):
                    if j <= i:
                        continue
                    if distance_km(position(o), position(objets[j])) <= seuil_km:
                        a, b = racine(i), racine(j)
                        if a != b:
                            parent[a] = b

    par_racine = {}
    for i, o in enumerate(objets):
        par_racine.setdefault(racine(i), []).append(o)
    return list(par_racine.values())


def arrets(relation):
    """Les stations desservies par une ligne, telles qu'OpenStreetMap les liste.

    Une relation de ligne énumère ses arrêts dans l'ordre, sous le rôle
    « stop ». C'est de là que vient le compte des stations : nulle part
    ailleurs on ne trouve, pour toutes les villes du monde, une liste des
    stations d'un métro.
    """
    return [(lon, lat) for _, lon, lat in arrets_nommes(relation)]


def arrets_nommes(relation):
    """Les mêmes arrêts, avec leur identifiant : c'est lui qui donne leur nom.

    Faute d'arrêts, les quais (rôle « platform ») : la ligne M1 de Turin ne
    liste que ses quais, et le métro de Turin manquait à la carte
    (15/12/2026)."""
    for role in ("stop", "platform"):
        trouves = [(m["ref"], m["lon"], m["lat"]) for m in relation.get("members", [])
                   if m.get("type") == "node" and role in (m.get("role") or "")
                   and m.get("lon") is not None]
        if trouves:
            return trouves
    return []


def est_latin(texte):
    """« Opéra » oui ; « 人民广场 », « Площадь Революции » ou « العتبة » non."""
    lettres = [c for c in texte if c.isalpha()]
    latines = [c for c in lettres if "LATIN" in unicodedata.name(c, "")]
    return bool(lettres) and len(latines) * 2 >= len(lettres)


def nom_de_station(tags):
    """Le nom écrit sur les quais ; pour une écriture qui n'est pas la nôtre,
    sa version en lettres latines quand OpenStreetMap la connaît."""
    local = tags.get("name") or ""
    if local and est_latin(local):
        return local
    for cle in ("name:en", "int_name", "name:latin", "name:fr"):
        if tags.get(cle):
            return tags[cle]
    return local or tags.get("official_name")


MEME_STATION_M = 450.0     # deux arrêts du même nom, à cette distance
MEME_QUAI_M = 120.0        # un arrêt sans nom, à cette distance d'un autre


def stations_de(lignes):
    """Les stations d'une ville : [lon, lat, nom, [numéros de ses lignes]].

    OpenStreetMap liste chaque arrêt une fois par quai et par ligne : on réunit
    ceux qui portent le même nom et qui sont voisins. Un arrêt sans nom rejoint
    la station la plus proche ; s'il est seul, il reste un point sans nom."""
    def reduit(nom):
        return slug(nom) if est_latin(nom) else re.sub(r"\s+", "", nom)

    groupes, anonymes = [], []
    par_nom = {}
    for i, l in enumerate(lignes):
        for ref, lon, lat in l["_arrets"]:
            nom = nom_de_station(NOMS_DES_ARRETS.get(ref, {}))
            if not nom:
                anonymes.append((i, lon, lat))
                continue
            for g in par_nom.setdefault(reduit(nom), []):
                if distance_km((g["lon"], g["lat"]), (lon, lat)) * 1000 < MEME_STATION_M:
                    break
            else:
                g = {"noms": {}, "lignes": set(), "points": [], "lon": lon, "lat": lat}
                par_nom[reduit(nom)].append(g)
                groupes.append(g)
            g["noms"][nom] = g["noms"].get(nom, 0) + 1
            g["lignes"].add(i)
            if (lon, lat) not in g["points"]:
                g["points"].append((lon, lat))
                g["lon"], g["lat"] = centre(g["points"])
    for i, lon, lat in anonymes:
        proches = [(distance_km((g["lon"], g["lat"]), (lon, lat)) * 1000, n)
                   for n, g in enumerate(groupes)]
        pres = min(proches) if proches else None
        if pres and pres[0] < MEME_QUAI_M:
            groupes[pres[1]]["lignes"].add(i)
        else:
            groupes.append({"noms": {"": 1}, "lignes": {i}, "points": [(lon, lat)],
                            "lon": lon, "lat": lat})
    return [[round(g["lon"], 5), round(g["lat"], 5),
             max(g["noms"], key=g["noms"].get), sorted(g["lignes"])]
            for g in groupes]


# Une station en construction doit être posée sur les rails en travaux (à
# 250 m près : le point d'une gare est souvent au milieu de son bâtiment) ;
# à moins de 150 m d'une station ouverte, c'est un quai de plus dans une
# station qui roule déjà (Saint-Denis Pleyel pour la ligne 14), pas un point
# de plus à dessiner. Deux points du même nom à moins de 450 m n'en font qu'un.
GARE_SUR_CHANTIER_M = 250
GARE_DEJA_OUVERTE_M = 150


class IndexDesGares:
    """Les stations en construction, rangées par carré d'environ 1 km."""
    def __init__(self, gares):
        self.cases = {}
        for g in gares:
            self.cases.setdefault((int(g[0] * 100), int(g[1] * 100)), []).append(g)

    def dans(self, o, s, e, n):
        for x in range(int(o * 100) - 1, int(e * 100) + 2):
            for y in range(int(s * 100) - 1, int(n * 100) + 2):
                yield from self.cases.get((x, y), ())


def stations_en_chantier(chantiers, stations, index):
    """[[lon, lat, nom, p]] : les stations en construction d'une ville, p
    étant la position de leur ligne dans « projets » (ou None)."""
    if not chantiers or index is None:
        return []
    tous = [p for c in chantiers for p in c["t"]]
    o, e = min(p[0] for p in tous), max(p[0] for p in tous)
    s, n = min(p[1] for p in tous), max(p[1] for p in tous)
    gardees = []
    for lon, lat, nom in index.dans(o, s, e, n):
        sur = [c for c in chantiers
               if pres_du_trace((lon, lat), c["t"], GARE_SUR_CHANTIER_M)]
        if not sur:
            continue
        if any(distance_km((lon, lat), (st[0], st[1])) * 1000 < GARE_DEJA_OUVERTE_M
               for st in stations):
            continue
        if any((g[2] == nom or not nom) and
               distance_km((lon, lat), (g[0], g[1])) * 1000 < MEME_STATION_M
               for g in gardees):
            continue
        lignes = [c["p"] for c in sur if c.get("p") is not None]
        p = max(set(lignes), key=lignes.count) if lignes else None
        gardees.append([round(lon, 5), round(lat, 5), nom, p])
    return gardees


# Les lignes dont OpenStreetMap ne donne pas la couleur, mais Wikidata si
# (propriété P465, relevée le 25 novembre 2026).
COULEURS_WIKIDATA = {
    "Q17621067": "#345298", "Q18420098": "#FF7604",   # Medellín A, B
    "Q2668472": "#01820B",                             # Séville 1
    "Q5017774": "#0000FF",                             # Le Caire 1
    "Q10318644": "#D9001C", "Q10318650": "#000080",   # Salvador 1, 2
    "Q10914047": "#8EC31C",                            # Taichung, ligne verte
    "Q15928521": "#006934",                            # Zhengzhou 5
    "Q1039452": "#A12830", "Q8048350": "#D85F26",     # Pékin, Batong et Yanfang
    "Q112169762": "#0077C8",                           # Chongqing, Jiangtiao
    "Q117213028": "#48A23E",                           # Panama, ligne 2
    "Q117774718": "#FF0000", "Q117782475": "#00008B", # Jinhua
}


# Les couleurs d'OpenStreetMap fausses, remplacées par celles de Wikidata
# (P465) : (réseau OSM, numéro de ligne) -> couleur. À Taoyuan, OSM donnait
# un gris-mauve pâle (#D4CDE7) à la ligne A, violette (Antonin, 16/12/2026 ;
# Google Maps la dessine en violet pour les express, en bleu pour les
# omnibus : deux services sur les mêmes voies).
COULEURS_IMPOSEES = {
    ("桃園捷運", "A"): "#8E47AD",
}
# De même pour les chantiers, par leur nom dans OpenStreetMap.
COULEURS_DES_CHANTIERS = {
    "桃園捷運綠線主線": "#62A033",          # Taoyuan, ligne verte (Q11112003)
    "桃園捷運綠線中壢延伸線": "#62A033",
    "桃園機場捷運中壢延伸線": "#8E47AD",    # prolongement de la ligne A
    "萬大-中和-樹林線": "#A1D884",          # Taipei, ligne Wanda (Q19853362)
}


# Rempli au démarrage par moissonner_arrets().
NOMS_DES_ARRETS = {}
# Remplis au démarrage : les dates de Wikipédia et de Wikidata.
EXTENSIONS_WP = []
# Les lignes sans conducteur, d'après « List of driverless train systems ».
AUTOMATIQUES_WP = []
INDEX_DES_DATES = None
# Rempli au démarrage : les stations en construction du monde.
INDEX_DES_GARES = None


def compter_stations(points, proche_m=150.0):
    """Combien de stations distinctes ? Les arrêts sont listés une fois par
    sens et une fois par ligne : République, à Paris, apparaît dix fois.
    Deux arrêts à moins de 150 m l'un de l'autre sont la même station —
    c'est la largeur d'un quai, pas la distance entre deux stations."""
    gardes = []
    case = {}
    C = 200.0
    for p in points:
        x = int(p[0] * 111320 * math.cos(math.radians(p[1])) / C)
        y = int(p[1] * 110540 / C)
        voisins = [q for i in (-1, 0, 1) for j in (-1, 0, 1)
                   for q in case.get((x + i, y + j), ())]
        if any(distance_km(p, q) * 1000 < proche_m for q in voisins):
            continue
        gardes.append(p)
        case.setdefault((x, y), []).append(p)
    return len(gardes)


# Des navettes qu'OpenStreetMap étiquette comme une ligne de métro, mais qui
# n'en ont ni le ticket, ni le plan, ni le numéro (décision d'Antonin,
# 15/12/2026) : Orlyval (Antony – Orly) passait pour la 17e ligne de Paris.
NAVETTES_ECARTEES = [r"^orlyval\b"]
# Les mêmes, désignées par leur numéro de relation OpenStreetMap, quand leur
# nom ne suffit pas à les reconnaître (décision d'Antonin, 15/12/2026) :
#   16248679 ........... le train touristique de la grotte de Novyi Afon
#                        (Abkhazie), 1,3 km : il donnait un métro à Soukhoumi ;
#   2728509, 4004190 ... le « U » de Serfaus (Tyrol), petit funiculaire
#                        souterrain de station de ski : il en donnait un à
#                        Landeck ;
#   18663751, 18663752 . la ligne Est-Ouest du MRT de Jakarta, encore en
#                        construction : décrite par ses seuls quais, comme une
#                        ligne qui roule (15/12/2026).
NAVETTES_ECARTEES_OSM = {16248679, 2728509, 4004190, 18663751, 18663752}


# Un train express d'une ligne qui a aussi des trains omnibus (choix
# d'Antonin, 15/12/2026 : la fiche montre un losange à côté de la ligne).
# OpenStreetMap le dit dans le nom de la relation, dans la langue du pays :
# « Express » (Philadelphie), « 快车 », « 大站车 », « 快速 », « 直达 » (Chine),
# « 直達車 » (Taoyuan), « 快速 », « 快特 » (Tokyo), « 급행 », « 특급 » (Séoul).
EXPRESS = re.compile(r"express|limited|快车|大站|快速|直达|直達|特快|快特|급행|특급", re.I)
# Les express qui portent un autre numéro que leur ligne :
# (réseau, numéro de l'express) -> numéro de la ligne.
# Philadelphie : la B2 est l'express de la ligne de Broad Street (B1).
# Tokyo : « Al », l'« Airport Kaitoku » de la ligne Asakusa (A).
EXPRESS_D_UNE_LIGNE = {("SEPTA", "B2"): "B1", ("都営地下鉄", "Al"): "A"}


def est_un_express(tags):
    """La relation décrit-elle un train express ?"""
    if re.match(r"^<.+>$", (tags.get("ref") or "").strip()):
        return True                      # New York : « <6> », « <7> »
    return any(EXPRESS.search(tags.get(k) or "") for k in ("name", "service"))


def ref_propre(ref):
    """Le numéro d'une ligne, sans le losange de ses trains express.

    À New York, « <6> », « <7> » et « <F> » sont les express des lignes 6,
    7 et F : mêmes rails, mêmes couleurs, la même ligne pour un voyageur. La
    fiche les listait à part, sous le nom « NYCS - » (Antonin, 15/12/2026)."""
    if not ref:
        return ref
    ref = re.sub(r"^<\s*(.+?)\s*>$", r"\1", ref.strip())
    # Qingdao : « 8快速 », l'express de la ligne 8.
    return re.sub(r"^(\d+)\s*快速$", r"\1", ref)


# --- Le nom d'une ligne, nettoyé -------------------------------------------
# OpenStreetMap écrit « NYCS - 5 Train (am rush) » : le sigle du réseau, le
# numéro de la ligne, le mot « Train », puis les heures où elle roule. Seul
# le numéro dit quelque chose, et la pastille l'affiche déjà ; la carte écrit
# alors « Ligne 5 ». Ce qui reste d'un nom propre est gardé : « 42nd Street
# Shuttle », « Staten Island Railway ».
SIGLE_DU_RESEAU = re.compile(r"^[A-Z]{2,6}\s+-\s*")
HORAIRES = re.compile(r"\s*\((?:am|pm|rush|weekdays?|weekends?|nights?|late night)"
                      r"[^)]*\)\s*$", re.I)
MOTS_SANS_NOM = {"", "train", "line", "ligne", "service"}

# Les lignes dont OpenStreetMap ne donne qu'un sigle pour nom. Leur nom
# officiel, écrit à la main (Antonin, 15/12/2026).
#   étiquette « network » du réseau -> { numéro de la ligne -> nom }
NOMS_DES_LIGNES = {
    # Le nom le plus fréquent des omnibus était celui des trains spéciaux.
    "SEPTA": {"B1": "Broad Street Line"},
    # Taoyuan : le nom d'un service (« 普通車 台北車站 → 環北 ») à la place
    # de celui de la ligne (16/12/2026).
    "桃園捷運": {"A": "桃園機場捷運"},
    # Bangkok : le nom de la ligne jaune portait ses terminus.
    "Metropolitan Rapid Transit": {"MRT Yellow": "รถไฟฟ้ามหานคร สายสีเหลือง"},
    # Taipei : des noms de station ou de sens de marche (« 台電大樓 »,
    # « (順向) ») à la place des noms officiels (16/12/2026).
    "臺北捷運": {"BR": "文湖線", "R": "淡水信義線", "G": "松山新店線",
                "O": "中和新蘆線", "BL": "板南線", "Y": "環狀線",
                "捷運紅線 (新北投支線)": "新北投支線"},
    # « MRT North-South Line » : le sigle du réseau devant le nom.
    "Mass Rapid Transit": {
        "NSL": "North-South Line", "EWL": "East-West Line",
        "NEL": "North East Line", "CCL": "Circle Line",
        "DTL": "Downtown Line", "TEL": "Thomson–East Coast Line"},
    "Docklands Light Railway": {
        "B-L": "Bank – Lewisham", "B-WA": "Bank – Woolwich Arsenal",
        "S-L": "Stratford – Lewisham",
        "SI-WA": "Stratford International – Woolwich Arsenal",
        "TG-B": "Tower Gateway – Beckton"},
    "PATH": {
        "NWK–WTC": "Newark – World Trade Center",
        "JSQ–33": "Journal Square – 33rd Street",
        "HOB–WTC": "Hoboken – World Trade Center",
        "HOB–33": "Hoboken – 33rd Street",
        "JSQ–33 via HOB": "Journal Square – 33rd Street, via Hoboken",
    },
}


# L'ordre du plan officiel, quand il ne suit ni les numéros ni les couleurs :
# étiquette « network » -> numéros des lignes dans l'ordre (Antonin,
# 15/12/2026). Singapour : l'ordre d'ouverture, celui du plan de la LTA.
ORDRE_DES_LIGNES = {
    "Mass Rapid Transit": ["NSL", "EWL", "NEL", "CCL", "DTL", "TEL"],
}


def nom_propre_de_ligne(nom, ref, reseau):
    """Le nom à afficher, ou None quand il ne dirait rien de plus que le
    numéro (la carte écrit alors « Ligne 5 »)."""
    choisi = NOMS_DES_LIGNES.get(reseau or "", {}).get(ref or "")
    if choisi:
        return choisi
    if not nom:
        return None
    nom = HORAIRES.sub("", SIGLE_DU_RESEAU.sub("", nom)).strip()
    # « 5 Train » : le numéro, puis un mot qui ne dit rien. On ne touche pas
    # à « M2 Kızılay » ni à « Purple Line (Whitefield) », vrais noms.
    # Seulement pour un vrai numéro court (5, A, U7, M1A, L10S) : à Londres,
    # le « numéro » de la Central line est le mot « Central ».
    code = bool(ref) and re.fullmatch(r"[A-Z]{0,2}\d{1,3}[A-Za-z]?|[A-Z]", ref) is not None
    reste = nom[len(ref):].strip() if code and nom.lower().startswith(ref.lower()) else None
    if nom.lower() in MOTS_SANS_NOM or (code and nom == ref) or (
            reste is not None and reste.lower() in MOTS_SANS_NOM):
        return None
    # Un nom qui n'est que le sigle du réseau (« PATH ») n'en est pas un ;
    # « Staten Island Railway », nom du réseau ET de sa ligne unique, si.
    if reseau and nom.lower() == reseau.lower() and re.fullmatch(r"[A-Z]{2,6}", nom):
        return None
    return nom


# Les métros légers que « List of metro systems » compte parmi les métros :
# étiquette « network » d'OpenStreetMap -> numéros de ligne gardés (None :
# toutes). Les autres lignes de ces réseaux sont des tramways (à Canton, les
# trams de Haizhu et Huangpu ; seule l'APM est un métro).
LEGERS_GARDES = {
    "Docklands Light Railway": None,
    # Le métro de Valencia (Venezuela), qu'OpenStreetMap note en tram léger
    # mais que Wikipédia compte parmi les métros (Antonin, 16/12/2026).
    "Metro de Valencia": None,
    "REM": None,
    "澳門輕軌 Metro Ligeiro de Macau": None,
    "LRT Palembang": None,
    "LRT Jakarta": None,
    "Jabodebek LRT": None,
    "神戸新交通": None,                          # Port Liner, Rokkō Liner
    "ニューシャトル": None,
    "日暮里・舎人ライナー": None,
    "ゆりかもめ東京臨海新交通臨海線": None,
    "金沢シーサイドライン": None,
    "Astana LRT": None,
    "Manila LRT": None,
    "Manila MRT": None,
    "Metro de Maracaibo": None,
    "Rapid KL": None,                           # Kelana Jaya, Ampang, Sri Petaling
    "Ankara Metrosu": None,                     # Ankaray
    "Changchun Rail Transit": None,
    "수도권 전철": None,                          # Gimpo, Sillim, Uijeongbu, Yongin
    "수도권 전철;인천도시철도": None,               # ligne 2 d'Incheon
    "부산 도시철도": {"4"},
    "广州地铁": {"APM"},
    "上海地铁": {"浦江"},
    "北京地铁": {"西郊"},
    "大阪市高速電気軌道": {"P"},                    # Nankō Port Town
}


def leger_garde(tags):
    etiquette = tags.get("network") or tags.get("operator")
    if etiquette not in LEGERS_GARDES:
        return False
    refs = LEGERS_GARDES[etiquette]
    return refs is None or ref_propre(tags.get("ref")) in refs


def reseaux_du_monde(relations, metros_wikidata):
    """Range les 3 600 relations d'OpenStreetMap en réseaux.

    Trois tris successifs :
      1. on écarte les « métros légers » que Wikidata ne range pas parmi les
         métros — c'est ainsi que le DLR de Londres entre et que les tramways
         restent dehors ;
      2. on groupe par étiquette « network » , puis on recoupe chaque étiquette
         en morceaux géographiques : deux « Metro » à mille kilomètres l'un de
         l'autre sont deux réseaux ;
      3. dans chaque réseau, on réunit les relations qui portent le même
         numéro de ligne — les deux sens d'une même ligne, notamment.
    """
    par_etiquette, ecartees = {}, 0
    for r in relations:
        bouts = geometrie(r)
        if not bouts:
            continue
        tags = r.get("tags", {})
        # Les métros légers ne sont pas des métros (voir en tête du fichier).
        if tags.get("route") == "light_rail" and not leger_garde(tags):
            ecartees += 1
            continue
        # Les navettes que OpenStreetMap range dans un métro sans en être.
        if r.get("id") in NAVETTES_ECARTEES_OSM or any(
                re.search(m, tags.get(c) or "", re.I)
                for m in NAVETTES_ECARTEES for c in ("ref", "name")):
            ecartees += 1
            continue
        r["_bouts"] = bouts
        r["_centre"] = centre([p for b in bouts.values() for p in b])
        etiquette = tags.get("network") or tags.get("operator") or "?"
        par_etiquette.setdefault(etiquette, []).append(r)

    dit(f"  {ecartees} lignes de métro léger écartées")

    reseaux = []
    for etiquette, rels in par_etiquette.items():
        for morceau in grappes(rels, lambda r: r["_centre"], MEME_RESEAU_KM):
            lignes = {}
            for r in morceau:
                tags = r.get("tags", {})
                ref = ref_propre(tags.get("ref"))
                ref = EXPRESS_D_UNE_LIGNE.get((etiquette, ref), ref)
                cle = ref or nom_de_ligne(tags) or str(r["id"])
                l = lignes.setdefault(cle, {
                    "ref": ref, "noms": {}, "couleurs": {},
                    "bouts": {}, "arrets": [], "quais": [],
                    "_express": 0, "_omnibus": 0,
                })
                l["centre"] = r["_centre"]
                express = est_un_express(tags)
                l["_express" if express else "_omnibus"] += 1
                l["bouts"].update(r["_bouts"])
                l["arrets"] += arrets(r)
                l["quais"] += arrets_nommes(r)
                n = nom_de_ligne(tags)
                # Le nom d'un express (« 1호선: 동인천 → 용산 급행 ») ne compte
                # presque pas : la ligne garde le nom de ses omnibus.
                if n:
                    l["noms"][n] = l["noms"].get(n, 0) + (0.01 if express else 1)
                c = (couleur_propre(tags.get("colour"))
                     or COULEURS_WIKIDATA.get(tags.get("wikidata")))
                if c:
                    l["couleurs"][c] = l["couleurs"].get(c, 0) + 1
            # Une ligne a « une version express » si elle a des trains
            # express ET des omnibus : la ligne de l'aéroport de Delhi, toute
            # entière « Express », n'en a pas.
            for l in lignes.values():
                l["express"] = bool(l["_express"] and l["_omnibus"])
            # La fiche Wikidata du réseau d'après ses lignes de métro : à
            # Osaka, la ligne légère Nankō Port Town en porte une autre, et
            # tout le réseau sortait de la carte.
            qids = [r["tags"].get("network:wikidata") for r in morceau
                    if r["tags"].get("network:wikidata")
                    and r["tags"].get("route") != "light_rail"] or [
                    r["tags"].get("network:wikidata") for r in morceau
                    if r["tags"].get("network:wikidata")]
            reseaux.append({
                "etiquette": etiquette if etiquette != "?" else None,
                "qid": max(set(qids), key=qids.count) if qids else None,
                "centre": centre([r["_centre"] for r in morceau]),
                "lignes": lignes,
            })
    return reseaux



# --- Étape 4 : à quelle ville appartient chaque réseau ? ------------------

LIEUX_PAR_REQUETE = 20


def population(tags):
    """Le nombre d'habitants tel qu'OpenStreetMap l'écrit : « 8908081 »,
    « 8,908,081 », « ~500000 ». On n'en garde que les chiffres."""
    chiffres = re.sub(r"[^0-9]", "", (tags.get("population") or "").split(".")[0])
    return int(chiffres) if chiffres else None


# Quand OpenStreetMap ne dit pas combien d'habitants, on suppose l'ordre de
# grandeur habituel du genre de lieu. Ces nombres ne servent qu'à comparer
# deux lieux entre eux, jamais à être affichés.
HABITANTS_PAR_DEFAUT = {"city": 120000, "borough": 60000, "municipality": 30000,
                        "suburb": 20000, "town": 12000}


def lieux_de(elements):
    """Ne garde d'un nœud d'OpenStreetMap que ce dont la carte a besoin."""
    lieux = []
    for e in elements:
        t = e.get("tags", {})
        if not t.get("name") or e.get("lon") is None:
            continue
        lieux.append({
            "lon": e["lon"], "lat": e["lat"],
            "nom": t["name"], "place": t.get("place"),
            "qid": t.get("wikidata"),
            "hab": population(t) or HABITANTS_PAR_DEFAUT.get(t.get("place"), 10000),
            "noms": {l: t[f"name:{l}"] for l in LANGUES if t.get(f"name:{l}")},
        })
    return lieux


def villes_proches(centres):
    """Demande à OpenStreetMap le nom de la ville la plus proche de chaque ligne.

    C'est OpenStreetMap qui nomme la ville, et non Wikidata : Wikidata range
    le métro de Copenhague dans la « commune de Copenhague » et celui de
    Londres dans le « Grand Londres », qui ne sont pas des noms de ville.
    Le nœud « place=city » d'OpenStreetMap, lui, s'appelle Copenhague — et il
    porte presque toujours (96 %) son identifiant Wikidata, par lequel on ira
    chercher ses treize traductions.

    On demande TOUTES les villes du monde d'un coup — elles ne sont que douze
    mille, dix méga-octets — plutôt qu'un rayon autour de chaque ligne. Une
    recherche par rayon oblige Overpass à balayer la planète une fois par
    ligne : la même moisson passait d'une demi-heure à deux minutes et demie.

    On garde la réponse BRUTE dans le cache : régler la façon de choisir la
    ville ne doit pas obliger à retélécharger dix méga-octets.
    """
    brut = cache_lire("lieux-villes-brut.json")
    if brut is None:
        dit("  toutes les villes du monde, en une requête")
        req = '[out:json][timeout:900];\nnode["place"="city"];\nout tags center;'
        brut = json.loads(telecharger(OVERPASS[0], "data=" + urllib.parse.quote(req)))
        cache_ecrire("lieux-villes-brut.json", brut)
    lieux = lieux_de(brut.get("elements", []))
    dit(f"  {len(lieux)} villes")

    # Quelques lignes n'ont aucune ville à moins de 45 km : elles desservent un
    # bourg ou une banlieue qu'OpenStreetMap ne classe pas « city ». On ne va
    # chercher les bourgs QUE pour celles-là — il y a dix fois plus de bourgs
    # que de villes, et les charger tous coûterait cher pour trois réponses.
    index = index_des_lieux(lieux)
    seuls = [c for c in centres if not ville_du_reseau(c, index)]
    if not seuls:
        return lieux
    brut = cache_lire("lieux-bourgs-brut.json")
    if brut is None:
        dit(f"  {len(seuls)} lignes sans ville : on cherche autour d'elles")
        rayon = int(VILLE_TROP_LOIN_KM * 1000)
        elements = []
        for i in range(0, len(seuls), LIEUX_PAR_REQUETE):
            lot = seuls[i:i + LIEUX_PAR_REQUETE]
            # Une valeur ÉCRITE EN TOUTES LETTRES et non une expression
            # régulière : Overpass tient un index par étiquette exacte, mais
            # doit tout balayer dès qu'on lui donne un motif à reconnaître.
            autour = "".join(
                f'  node["place"="{genre}"](around:{rayon},{lat},{lon});\n'
                for lon, lat in lot
                for genre in ("town", "municipality", "borough", "suburb"))
            req = f"[out:json][timeout:600];\n(\n{autour});\nout tags center;"
            d = json.loads(telecharger(OVERPASS[0], "data=" + urllib.parse.quote(req)))
            elements += d.get("elements", [])
            time.sleep(3)
        brut = {"elements": list({e["id"]: e for e in elements}.values())}
        cache_ecrire("lieux-bourgs-brut.json", brut)
    bourgs = lieux_de(brut.get("elements", []))
    dit(f"  {len(bourgs)} bourgs de secours")
    return lieux + bourgs


def index_des_lieux(lieux):
    """Range les douze mille villes du monde dans un quadrillage.

    Sans lui, chercher la ville la plus proche de chacune des mille cinq cents
    lignes reviendrait à mesurer dix-huit millions de distances. Avec, on ne
    compare qu'aux villes des neuf cases voisines — une dizaine.
    """
    index = {}
    for l in lieux:
        index.setdefault(case_de(l["lon"], l["lat"], VILLE_TROP_LOIN_KM), []).append(l)
    return index


def case_de(lon, lat, cote_km):
    """La case du quadrillage où tombe un point, en cases de `cote_km` de côté."""
    return (int(lon * 111.320 * math.cos(math.radians(lat)) / cote_km),
            int(lat * 110.540 / cote_km))


def ville_de_la_ligne(points, index):
    """La ville d'une ligne, pesée sur TOUS ses arrêts et non sur son centre.

    Une ligne de banlieue traverse la campagne : son centre géométrique tombe
    entre deux villes. La ligne Yellow du BART va de San Francisco à Antioch,
    et son milieu est dans un lotissement — elle était donnée à Antioch.
    En additionnant la masse ville par ville sur chacun de ses arrêts, c'est
    le centre-ville, où les stations se serrent, qui l'emporte.
    """
    if not points:
        return None
    total = {}
    lieux = {}
    for p in points:
        x, y = case_de(p[0], p[1], VILLE_TROP_LOIN_KM)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for l in index.get((x + dx, y + dy), ()):
                    d = distance_km(p, (l["lon"], l["lat"]))
                    if d > VILLE_TROP_LOIN_KM:
                        continue
                    cle = id(l)
                    lieux[cle] = l
                    total[cle] = total.get(cle, 0.0) + l["hab"] / (d + 10.0) ** 2
    if not total:
        return None
    return lieux[max(total, key=total.get)]


def ville_du_reseau(centre_ligne, index):
    """À quelle ville appartient une ligne ?

    « La plus proche » ne suffit pas, et c'est le piège de cette carte :
    OpenStreetMap classe « place=city » les arrondissements de Pékin et de
    Tokyo, et la City de Londres — mille habitants au cœur d'une ville de
    neuf millions. La ligne Central du métro de Londres passe littéralement
    au-dessus de la City : « la plus proche » la lui donnerait, et le métro
    de Londres se retrouverait coupé en morceaux.

    On pèse donc chaque candidate comme une masse : son nombre d'habitants
    divisé par le carré de sa distance. Londres l'emporte alors sur la City
    (9,9 contre 0,014), Pékin sur Chaoyang, Tokyo sur Meguro — mais Yokohama
    garde son métro face à Tokyo, et Foshan face à Canton, parce que la
    distance, élevée au carré, pèse plus lourd que la taille.

    Les dix kilomètres ajoutés à la distance évitent qu'un hameau posé
    exactement sur une ligne ne l'emporte par une division par zéro.
    """
    x, y = case_de(centre_ligne[0], centre_ligne[1], VILLE_TROP_LOIN_KM)
    meilleur, meilleure_masse = None, 0.0
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for l in index.get((x + dx, y + dy), ()):
                d = distance_km(centre_ligne, (l["lon"], l["lat"]))
                if d > VILLE_TROP_LOIN_KM:
                    continue
                masse = l["hab"] / (d + 10.0) ** 2
                if masse > meilleure_masse:
                    meilleur, meilleure_masse = l, masse
    return meilleur


# --- Étape 5 : Wikidata, l'état civil ------------------------------------

def sparql(requete, nom_cache):
    """Interroge Wikidata. Une requête, un tableau — rien à gratter."""
    d = cache_lire(nom_cache)
    if d is not None:
        return d
    url = WIKIDATA + "?format=json&query=" + urllib.parse.quote(requete)
    entetes = dict(EN_TETES)
    entetes["Accept"] = "application/sparql-results+json"
    d = json.loads(telecharger(url, entetes=entetes))["results"]["bindings"]
    cache_ecrire(nom_cache, d)
    time.sleep(1)
    return d


def val(ligne, clef, defaut=None):
    return ligne[clef]["value"] if clef in ligne else defaut


def qid_de(uri):
    return uri.rsplit("/", 1)[1] if uri else None


def metros_selon_wikidata():
    """Les identifiants de tout ce que Wikidata range parmi les métros.

    Sert au tri ville par ville (voir « LE TRI DÉCISIF ») : là où Wikidata
    reconnaît un réseau de la ville comme un métro, seuls ceux-là comptent.
    """
    lignes = sparql("""
SELECT ?sys WHERE { ?sys wdt:P31/wdt:P279* wd:Q5503 . }
""", "wd-metros.json")
    return {qid_de(val(l, "sys")) for l in lignes}


def etat_civil_des_reseaux(qids):
    """Année d'ouverture, fréquentation, et nom du réseau en treize langues."""
    par_qid = {}
    liste = sorted(qids)
    lignes = []
    # Par paquets : la requête voyage dans l'adresse, qu'un serveur refuse
    # au-delà de quelques milliers de caractères.
    for i in range(0, len(liste), 120):
        valeurs = " ".join("wd:" + q for q in liste[i:i + 120])
        lignes += sparql("""
SELECT ?sys ?nom ?langue ?ouverture ?voyageurs WHERE {
  VALUES ?sys { %s }
  OPTIONAL { ?sys rdfs:label ?nom . BIND(LANG(?nom) AS ?langue)
             FILTER(?langue IN (%s)) }
  OPTIONAL { ?sys wdt:P1619 ?ouverture . }
  OPTIONAL { ?sys wdt:P3872 ?voyageurs . }
}
""" % (valeurs, ", ".join('"%s"' % l for l in LANGUES)), f"wd-reseaux-{i // 120}.json")
    for l in lignes:
        q = qid_de(val(l, "sys"))
        f = par_qid.setdefault(q, {"noms": {}, "ouvertures": set(), "voyageurs": set()})
        if val(l, "langue"):
            f["noms"][val(l, "langue")] = val(l, "nom")
        if val(l, "ouverture"):
            f["ouvertures"].add(val(l, "ouverture")[:4])
        if val(l, "voyageurs"):
            f["voyageurs"].add(float(val(l, "voyageurs")))
    for f in par_qid.values():
        annees = sorted(int(a) for a in f["ouvertures"] if a.isdigit())
        f["depuis"] = annees[0] if annees else None
        # Wikidata garde toutes les années de fréquentation les unes à côté
        # des autres, sans dire laquelle est la plus récente : on prend la
        # plus grande, qui est presque toujours la dernière connue.
        f["vy"] = round(max(f["voyageurs"]) / 1e6, 1) if f["voyageurs"] else None
    return par_qid


def etat_civil_des_villes(qids):
    """Le nom de la ville dans les treize langues du site.

    C'est tout ce qu'on demande à Wikidata sur une ville : le pays, lui, vient
    du fond de carte (voir pays_du_point). Wikidata ne donne pas de code ISO à
    trois lettres aux Pays-Bas, et Amsterdam disparaissait sans un mot.
    """
    par_qid = {}
    liste = sorted(qids)
    for i in range(0, len(liste), 150):
        valeurs = " ".join("wd:" + q for q in liste[i:i + 150])
        lignes = sparql("""
SELECT ?ville ?nom ?langue WHERE {
  VALUES ?ville { %s }
  ?ville rdfs:label ?nom . BIND(LANG(?nom) AS ?langue)
  FILTER(?langue IN (%s))
}
""" % (valeurs, ", ".join('"%s"' % l for l in LANGUES)), f"wd-villes-{i // 150}.json")
        for l in lignes:
            q = qid_de(val(l, "ville"))
            f = par_qid.setdefault(q, {"noms": {}})
            if val(l, "langue"):
                f["noms"][val(l, "langue")] = val(l, "nom")
    return par_qid



# --- Le pays : par le fond de carte du site lui-même ----------------------

# Wikidata ne donne pas de code ISO à trois lettres à tous les pays : celui
# des Pays-Bas manque, et Amsterdam, Rotterdam et Delft disparaissaient sans
# un mot. Plutôt que de rustiner, on demande au fond de carte du site : une
# ville est dans le pays où la carte la dessine, et pas dans un autre. Aucune
# table à tenir à jour, et le classement ne peut plus contredire le dessin.

# Hong Kong et Macao ont leur propre contour sur le fond de carte, et leur
# propre code ISO. Le classement par pays de StatsMaps les compte pourtant
# avec la Chine — c'était déjà le choix de la version précédente. La ville,
# elle, garde son nom : la carte écrit « Hong Kong » et non « Chine ».
RATTACHES = {"HKG": "CHN", "MAC": "CHN", "PRI": "USA", "ABW": "NLD"}


def charger_pays():
    """Lit data/pays.json — les 202 pays que la carte dessine déjà."""
    with open(os.path.join(DOSSIER, "data", "pays.json"), encoding="utf-8") as f:
        d = json.load(f)
    pays = []
    for f2 in d["features"]:
        g = f2["geometry"]
        anneaux = ([g["coordinates"][0]] if g["type"] == "Polygon"
                   else [p[0] for p in g["coordinates"]])
        # Le cadre de pays.json sert à cadrer la carte, pas à situer un
        # point : celui des États-Unis s'arrête au 24e parallèle et laissait
        # Honolulu, au 21e, hors de son propre pays. On le recalcule.
        xs = [x for a in anneaux for x, _ in a]
        ys = [y for a in anneaux for _, y in a]
        pays.append({"iso": f2["properties"]["iso"],
                     "cadre": [min(xs), min(ys), max(xs), max(ys)],
                     "anneaux": anneaux})
    return pays


def dans_l_anneau(lon, lat, anneau):
    """Le point est-il dans ce contour ? (lancer de rayon)

    On compte combien de fois un rayon parti du point vers l'est traverse le
    contour : un nombre impair veut dire qu'on était dedans.
    """
    dedans = False
    j = len(anneau) - 1
    for i in range(len(anneau)):
        xi, yi = anneau[i]
        xj, yj = anneau[j]
        if (yi > lat) != (yj > lat) and lon < (xj - xi) * (lat - yi) / (yj - yi) + xi:
            dedans = not dedans
        j = i
    return dedans


def pays_du_point(lon, lat, pays):
    """Le code ISO du pays qui contient ce point, ou le plus proche.

    Le repli par le plus proche sert aux villes portuaires : le contour des
    pays est simplifié pour tenir dans un fichier léger, et Copenhague ou
    Stockholm tombent parfois de quelques centaines de mètres dans la mer.
    """
    candidats = [p for p in pays
                 if p["cadre"][0] - 0.5 <= lon <= p["cadre"][2] + 0.5
                 and p["cadre"][1] - 0.5 <= lat <= p["cadre"][3] + 0.5]
    # Les plus petits pays d'abord : un pays enclavé (Lesotho, Saint-Marin,
    # Vatican) est dessiné DANS le contour de son voisin, qui n'a pas de trou
    # à sa place ; testé en second, il n'était jamais trouvé.
    candidats.sort(key=lambda p: (p["cadre"][2] - p["cadre"][0]) * (p["cadre"][3] - p["cadre"][1]))
    for p in candidats:
        if any(dans_l_anneau(lon, lat, a) for a in p["anneaux"]):
            return RATTACHES.get(p["iso"], p["iso"])
    meilleur, plus_court = None, 1e9
    for p in candidats:
        for a in p["anneaux"]:
            for x, y in a:
                d = (x - lon) ** 2 + ((y - lat) * 1.6) ** 2
                if d < plus_court:
                    meilleur, plus_court = p["iso"], d
    # 0,5 degré au carré ≈ 55 km : au-delà, le point est en pleine mer et
    # n'appartient à personne.
    return RATTACHES.get(meilleur, meilleur) if plus_court < 0.25 else None


# --- Étape 6 : assembler les villes --------------------------------------

# Les tronçons en construction se regroupent plus serré que les réseaux : un
# chantier isolé à 25 km d'un autre est un autre chantier.
MEME_CHANTIER_KM = 25


# --- La couleur d'un chantier -----------------------------------------------
# Dans OpenStreetMap, les rails en travaux n'ont presque jamais de couleur.
# Or un prolongement est celui d'une ligne qui existe : il doit être dessiné
# en pointillés DE SA COULEUR (demande d'Antonin, 15/12/2026), le violet de
# la ligne D à Los Angeles. On la retrouve de deux façons :
#   1. par le nom : « Metro D Line Extension », « M7 … Metro Hattı »,
#      « Ligne 14 (prolongement) » désignent une ligne par son numéro ;
#   2. par le contact, pour un morceau SANS NOM seulement : s'il touche le
#      terminus d'une ligne, il la prolonge. Un morceau qui porte un nom sans
#      numéro de ligne connu est une ligne nouvelle (« Ligne 15 », « Gula
#      linjen ») : à Paris, les lignes 15, 16 et 17 partent du terminus de la
#      14 et en prenaient le violet. Puis la couleur se transmet aux morceaux
#      du même nom, et aux morceaux sans nom qui touchent un morceau colorié.
# Ce qui reste sans couleur (une ligne entièrement nouvelle) garde l'orange.
TERMINUS_M = 300
CONTACT_M = 80


CHIFFRES_ETRANGERS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
CHIFFRES_CHINOIS = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5,
                    "六": 6, "七": 7, "八": 8, "九": 9}


def chiffres_latins(nom):
    """« خط ۲ » -> « خط 2 », « 无锡地铁三号线 » -> « 无锡地铁3号线 »."""
    nom = (nom or "").translate(CHIFFRES_ETRANGERS)

    def chinois(m):
        a, dix, b = m.group(1), m.group(2), m.group(3)
        if dix:
            return str(CHIFFRES_CHINOIS.get(a, 1) * 10 + CHIFFRES_CHINOIS.get(b, 0)) + m.group(4)
        return str(CHIFFRES_CHINOIS[a]) + m.group(4)
    return re.sub(r"([一二三四五六七八九]?)(十?)([一二三四五六七八九]?)(号线|號線|線|线)",
                  lambda m: chinois(m) if (m.group(1) or m.group(2) or m.group(3)) else m.group(0),
                  nom)


# Les mots qui, devant un numéro, désignent une ligne de métro : en quinze
# langues (« Ligne 1 », « Línea 5 », « خط ۲ », « Tuyến 3 », « Metro C »…).
MOTS_DE_LIGNE = (r"line|linea|línea|ligne|linie|linha|linia|hat|hattı|metro|"
                 r"tuyến|số|sô|thị|خط|линия|лінія|號線|号线")


def ref_dans_le_nom(ref, nom):
    """« D » dans « Metro D Line Extension », « 14 » dans « Ligne 14 »…
    mais pas le « 2 » de « (Phase 2 of 3) ».

    Aussi le numéro sans sa lettre : la ligne « L1 » d'Alger dans « Ligne 1 »,
    la « T3 » de Hanoï dans « Đường sắt đô thị 3 » (15/12/2026)."""
    if not ref or not nom:
        return False
    nom = chiffres_latins(nom)
    refs = [ref]
    m = re.fullmatch(r"[A-Za-z]{1,2}(\d+)", ref)
    if m:
        refs.append(m.group(1))
    motifs = []
    for x in refs:
        r = re.escape(x)
        # « 1. Etap » : une première tranche de travaux, pas la ligne 1.
        motifs += [rf"\b({MOTS_DE_LIGNE})[\s\-]*{r}(?![\w.])",
                   rf"(?<![\w-]){r}[\s\-]*(line|linie|hattı|линия|號線|号线|線|线)\b"]
    if re.match(r"^[A-Za-z]+\d+$", ref):      # M7, U5, L9 : assez distinctif
        motifs.append(rf"(?<![\w-]){re.escape(ref)}(?![\w-])")
    # En chinois et en japonais, pas d'espace : « 上海地铁15号线南延伸工程 ».
    # Mais le « 1 » de « S1线 » n'est pas la ligne 1.
    motifs.append(rf"(?<![\dA-Za-z]){re.escape(ref)}\s*(号线|號線|線|线)")
    return any(re.search(m, nom, re.I) for m in motifs)


def couleur_dans_le_nom(ligne, nom):
    """« Yellow Line (Underground) » prolonge la ligne jaune de Madras, dont
    le numéro est 4 ; « Ligne Bleue (prolongement) », la ligne 5 de
    Montréal. Le mot de couleur vient du numéro (« Purple ») ou du nom de la
    ligne (« Purple Line », « Ligne bleue »)."""
    if not nom:
        return False
    mots = set()
    ref = ligne.get("ref") or ""
    if re.fullmatch(r"[A-Za-zÀ-ÿ]{3,}", ref):
        mots.add(ref.lower())
    m = re.match(r"^(?:ligne|linha|línea|linea)\s+([a-zà-ÿ]{3,})\b|^([A-Za-zÀ-ÿ]{3,})\s+line\b",
                 ligne.get("nom") or "", re.I)
    if m:
        mots.add((m.group(1) or m.group(2)).lower())
    mots -= {"metro", "line", "ligne", "the", "new"}
    return any(re.search(rf"\b{re.escape(w)}\b", nom, re.I) for w in mots)


def nom_de_ligne_dans(ligne, nom):
    """Le nom entier de la ligne dans celui du chantier, ou l'inverse :
    « Красносельско-Калининская линия (Путиловская - Суворовская) » pour la
    ligne 6 de Saint-Pétersbourg, « 江跳线 » pour « 重庆市郊铁路江跳线 »."""
    def brut(x):
        # Sans ponctuation ni espaces, sans le terminus que garde parfois le
        # nom de la ligne (« 12号线：七莘路 »).
        x = re.split(r"\s*[:：]\s*", x or "")[0]
        return re.sub(r"[\W_]+", "", x.lower())
    a, b = brut(ligne.get("nom")), brut(nom)
    if len(a) < 3 or len(b) < 3 or re.search(r"\d", a + b):
        return False
    return a in b or b in a


def pres_du_trace(p, trace, limite_m=CONTACT_M):
    """Le point p est-il à moins de limite_m du tracé (segments compris) ?"""
    k = math.cos(math.radians(p[1])) * 111320.0
    for a, b in zip(trace, trace[1:]):
        ax, ay = (a[0] - p[0]) * k, (a[1] - p[1]) * 110540.0
        bx, by = (b[0] - p[0]) * k, (b[1] - p[1]) * 110540.0
        dx, dy = bx - ax, by - ay
        l2 = dx * dx + dy * dy
        u = 0.0 if l2 == 0 else max(0.0, min(1.0, -(ax * dx + ay * dy) / l2))
        if math.hypot(ax + u * dx, ay + u * dy) < limite_m:
            return True
    return len(trace) == 1 and distance_km(p, trace[0]) * 1000 < limite_m


# Les chantiers dont le nom ne dit pas la ligne : nom du chantier dans
# OpenStreetMap -> numéro de la ligne qu'il prolonge.
# New York : la phase 2 du métro de la 2e Avenue prolonge la Q jusqu'à la
# 125e Rue (Antonin, 15/12/2026).
CHANTIERS_DE_LIGNE = {"Second Avenue Subway Phase 2": "Q",
                      # Le prolongement de Yiwu vers Hengdian (Jinhua).
                      "金华轨道交通义东线（横店客运中心延伸）": "義東",
                      # Le prolongement de la M1 de Turin vers Cascine Vica.
                      "Linea 1 (metropolitana di Torino)": "M1",
                      "Navi Mumbai Metro Line 1 - Stage 2": "N1",
                      "Surrey Langley SkyTrain Extension": "Expo Line",
                      # Les trois prolongements de la ligne circulaire.
                      "捷運環狀線北環段 (興建中)": "Y",
                      # Taoyuan : on ne sait pas encore à quelle ligne
                      # appartiendra la branche de la cité aéroportuaire.
                      "捷運航空城支線": None,
                      "捷運環狀線(東環段)": "Y",
                      "捷運環狀線南環段": "Y",
                      "SkyTrain Expo Line": "Expo Line",
                      # Le prolongement nord de la ligne Nord-Sud de Jakarta
                      # (Bundaran HI – Kota), « Jalur Utara-Selatan ».
                      "MRT Jakarta Jalur Utara-Selatan": "M",
                      # Revue de tous les chantiers du monde (Antonin,
                      # 15/12/2026) : les prolongements que leur nom ne
                      # permet pas de rattacher à leur ligne.
                      "مترو الحراش - المطار": "L1",               # Alger
                      "Ankaray Natoyolu Uzatması Planı": "A",      # Ankara
                      "北京地铁大兴机场线北延": "地铁 大兴机场线",
                      "地铁2号线": "福州轨道交通二号线",           # Fuzhou
                      "R K Ashram Marg to Krishna Park Extension (Phase-4)": "8",
                      "捷運紅線(小港林園線)": "R",                 # Kaohsiung
                      "岡山路竹延伸線(第二A階段)": "R",
                      "New Garia - Airport (Line 6)": "Orange",     # Calcutta
                      "Noapara-Barasat Metro (Line-4)": "Yellow",
                      "East-West Metro Corridor Extension (Line-2)": "Green",
                      "Будівництво метро на ж/м Виноградар (І черга будівництва)": "M3",
                      "Meerut Metro": "1",
                      "Metropolitana di Catania": "1",
                      "Гольяново - Щёлковская": "3",                # Moscou
                      "Щёлковская - Гольяново": "3",
                      "Dahisar (W) to Mandale Metro (Line-2)": "2B",
                      "Горьковская - Сенная": "1",                  # Nijni
                      "옥정포천선": "7", "도봉산옥정선": "7",       # Séoul
                      "Blå linjen": "11",                           # Stockholm
                      # São Paulo : les deux chantiers s'arrêtaient avant
                      # Vila Prudente et Vila Sônia (Antonin, 16/12/2026).
                      "Linha 2 - Verde - trecho Vila Prudente - Penha": "2",
                      "Linha 4 - Em Projeto": "4",
                      "有楽町線豊洲〜住吉延伸": "Y",                # Tokyo
                      "郑州地铁14号线": "郑州地铁14号线",           # Zhengzhou
                      # Le métro de Los Teques, voisin de Caracas, n'est pas
                      # la ligne 2 de Caracas : il reste un chantier à part.
                      "Linea 2 del Metro de Los Teques": None}
# Écart au-delà duquel on ne relie pas un tel chantier au terminus de sa
# ligne. À New York, OpenStreetMap ne marque pas en travaux le vieux tunnel
# des années 1970 (99e–105e Rue) : 650 m de vide entre la 96e Rue et le
# chantier.
RACCORD_MAX_KM = 1.5
RACCORDS_FAITS = []   # (ville, [(chantier, écart en m)]), pour le journal


def raccorder_au_terminus(chantiers, ligne):
    """Relie au terminus de sa ligne le bout le plus proche d'un chantier."""
    bouts = [p for c in chantiers for p in (c["t"][0], c["t"][-1])]
    terminus = [p for t in ligne["t"] if len(t) > 1 for p in (t[0], t[-1])]
    if not bouts or not terminus:
        return None
    d, a, b = min((distance_km(a, b), a, b) for a in terminus for b in bouts)
    if 0.05 < d <= RACCORD_MAX_KM:
        return {"couleur": ligne["couleur"], "nom": chantiers[0].get("nom"),
                "t": [a, b], "_rails": True}
    return None


# Les villes dont OpenStreetMap dessine toute la ligne comme ouverte, alors
# que ses bouts sont encore en travaux (et notés aussi comme tels) : le même
# tronçon était dessiné deux fois, en trait plein et en pointillés. Karaj :
# 10,5 km ouverts selon Wikipédia, 25 km sur la carte (Antonin, 16/12/2026).
# Vérifiées de même avec Wikipédia le 16/12/2026 : Ispahan (20,2 km ouverts,
# 53 sur la carte), Hefei (ligne S1) et Caracas (prolongement de la ligne 4).
# Laissées telles quelles, faute de preuve : Hangzhou, Chongqing, Téhéran.
# Les chantiers d'une ville à laisser en orange (lignes nouvelles), quand
# leur nom existe aussi ailleurs : « خط ۲ » est la ligne 2 de Karaj (verte)
# comme de Téhéran (bleue). Ispahan : deux lignes nouvelles, et non des
# prolongements de la ligne 1 (Antonin, 16/12/2026).
CHANTIERS_A_PART_DANS_LA_VILLE = {
    "isfahan": {"خط ۲", "خط اصفهان - نجف آباد"},
}
VILLES_OUVERTES_EN_PARTIE = {"karaj", "isfahan", "hefei", "caracas"}


def retirer_les_troncons_en_chantier(lignes, chantiers):
    """Retire des lignes les tronçons posés sur un chantier, et les arrêts
    qui n'ont plus de voie ouverte. Rend le nombre de stations ouvertes."""
    traces = []
    for c in chantiers:
        t = c["t"]
        traces += [t] if t and isinstance(t[0][0], float) else t
    for l in lignes:
        l["t"] = [seg for seg in l["t"] if
                  sum(any(pres_du_trace(p, tr, 50) for tr in traces) for p in seg)
                  < 0.9 * len(seg)]
        l["km"] = round(km_sans_voies_doubles(l["t"]), 1)
        l["_arrets"] = [a for a in l["_arrets"]
                        if any(pres_du_trace((a[1], a[2]), seg, 150) for seg in l["t"])]
    return compter_stations([(a[1], a[2]) for l in lignes for a in l["_arrets"]])


def colorier_les_chantiers(chantiers, lignes):
    for c in chantiers:
        if c.get("nom") in COULEURS_DES_CHANTIERS:
            c["couleur"] = COULEURS_DES_CHANTIERS[c["nom"]]
    if not chantiers or not lignes:
        return
    for nom, ref in CHANTIERS_DE_LIGNE.items():
        siens = [c for c in chantiers if c.get("nom") and
                 nom in (c["nom"], nom_de_projet(c["nom"])[1])]
        if ref is None:
            for c in siens:
                c["_a_part"] = True
            continue
        # Le numéro, ou à défaut le nom entier (lignes sans numéro).
        ligne = next((l for l in lignes if l.get("ref") == ref), None) or \
            next((l for l in lignes if l.get("nom") == ref), None)
        if siens and ligne:
            for c in siens:
                c["couleur"] = ligne["couleur"]
            raccord = raccorder_au_terminus(siens, ligne)
            if raccord:
                chantiers.append(raccord)
    # Une ville d'une seule ligne, dont le chantier porte le nom : c'est son
    # prolongement. Honolulu : « Honolulu Skyline », pour la ligne Skyline,
    # s'arrêtait à 200 m du terminus et restait orange (15/12/2026).
    if len(lignes) == 1:
        ligne = lignes[0]
        nom = comparable(ligne.get("nom") or ligne.get("ref") or "")
        siens = [c for c in chantiers if not c.get("couleur") and nom and
                 not c.get("_a_part") and
                 (" " + nom + " ") in (" " + comparable(c.get("nom") or "") + " ")]
        if siens:
            for c in siens:
                c["couleur"] = ligne["couleur"]
            raccord = raccorder_au_terminus(siens, ligne)
            if raccord:
                chantiers.append(raccord)
    terminus = []
    for l in lignes:
        for t in l["t"]:
            terminus += [(t[0], l["couleur"]), (t[-1], l["couleur"])]
    for c in chantiers:
        if c.get("couleur") or c.pop("_a_part", False):
            continue
        par_nom = [l for l in lignes if ref_dans_le_nom(l.get("ref"), c.get("nom"))]
        if not par_nom:
            par_nom = [l for l in lignes if couleur_dans_le_nom(l, c.get("nom"))]
        if not par_nom:
            par_nom = [l for l in lignes if nom_de_ligne_dans(l, c.get("nom"))]
        if not par_nom:
            # « M1 Gebze – Darıca » à Istanbul, où la ligne M1 se divise en
            # M1A et M1B, de la même couleur : le M1 désigne les deux.
            for jeton in re.findall(r"(?<![\w-])([A-Za-z]{1,2}\d+)([A-Za-z]?)(?![\w-])",
                                    c.get("nom") or ""):
                base = jeton[0]
                par_nom += [l for l in lignes if re.fullmatch(
                    re.escape(base) + r"[A-Za-z]?", l.get("ref") or "", re.I)]
        if len({l["couleur"] for l in par_nom}) == 1:
            c["couleur"] = par_nom[0]["couleur"]
            continue
        if c.get("nom"):
            continue
        proches = {coul for p, coul in terminus
                   for b in (c["t"][0], c["t"][-1])
                   if distance_km(p, b) * 1000 < TERMINUS_M}
        if len(proches) == 1:
            c["couleur"] = proches.pop()
    # De proche en proche : même nom, ou bouts qui se touchent.
    change = True
    while change:
        change = False
        for c in chantiers:
            if c.get("couleur"):
                continue
            for d in chantiers:
                if not d.get("couleur") or d is c:
                    continue
                # Même ligne : « Ligne 15 Est » colore « Ligne 15 Sud ».
                meme_nom = c.get("nom") and (nom_de_projet(c["nom"])[0] ==
                                             nom_de_projet(d.get("nom"))[0])
                # Un bout de l'un posé sur le tracé de l'autre : les petits
                # morceaux (aiguillages, quais) longent souvent le tunnel
                # principal sans en toucher les extrémités.
                touche = not c.get("nom") and (any(pres_du_trace(a, d["t"]) for a in (c["t"][0], c["t"][-1])) or
                          any(pres_du_trace(b, c["t"]) for b in (d["t"][0], d["t"][-1])))
                if meme_nom or touche:
                    c["couleur"] = d["couleur"]
                    change = True
                    break


def raccorder_tous_les_chantiers(chantiers, lignes, journal=None):
    """Relie au terminus de sa ligne tout prolongement qui s'arrête avant.

    OpenStreetMap ne marque souvent en travaux que le tunnel neuf : entre le
    dernier quai ouvert et le début du chantier (arrière-gare, aiguillages,
    tunnel déjà creusé), il restait un vide de 100 m à 1,5 km, vu « plus de
    cent fois » par Antonin (16/12/2026 ; São Paulo, lignes 2 et 4).

    Le bout libre d'une ligne, que rien ne prolonge, est relié par un trait
    droit au bout le plus proche d'un chantier de sa couleur, s'il est à
    moins de RACCORD_MAX_KM."""
    if not chantiers or not lignes:
        return
    # Les bouts libres des lignes : un bout de tronçon qui ne touche aucun
    # autre tronçon de la même couleur (les autres ne sont que des coupures
    # du dessin).
    par_couleur = {}
    for l in lignes:
        if l.get("couleur"):
            par_couleur.setdefault(l["couleur"], []).extend(
                t for t in l["t"] if len(t) > 1)
    # Deux voies parallèles qui s'arrêtent côte à côte au terminus se
    # touchent : ce n'est pas un prolongement. Une voie qui part du bout et
    # s'éloigne de la ligne en est un.
    def prolonge(p, t, u):
        if not pres_du_trace(p, u, 30):
            return False
        if min(distance_km(p, u[0]), distance_km(p, u[-1])) > 0.08:
            return True        # p tombe au milieu de u : la ligne continue
        loin = u[-1] if distance_km(p, u[0]) < distance_km(p, u[-1]) else u[0]
        pts = points_tous_les(u, 25)
        if distance_km(p, u[0]) >= distance_km(p, u[-1]):
            pts = pts[::-1]
        # Le point de u à 150 m du bout commun : longe-t-il encore t ?
        suivant = next((q for q in pts if distance_km(p, q) > 0.15), loin)
        return not pres_du_trace(suivant, t, 40)
    bouts_libres = {}
    for coul, traces in par_couleur.items():
        libres = []
        for i, t in enumerate(traces):
            for p in (t[0], t[-1]):
                if not any(prolonge(p, t, u) for j, u in enumerate(traces) if j != i):
                    libres.append(p)
        bouts_libres[coul] = libres
    # On part de chaque bout libre de ligne que rien ne prolonge encore, et
    # on le relie au bout le plus proche d'un chantier de sa couleur, si ce
    # bout n'est pas lui-même posé sur la ligne (un chantier qui s'en
    # détache avant le terminus est une branche, pas un prolongement).
    for coul, libres in bouts_libres.items():
        siens = [c for c in chantiers if c.get("couleur") == coul and len(c["t"]) > 1]
        if not siens:
            continue
        # Les travaux posés sur la ligne ouverte (rénovation, quai, voie de
        # garage) ne sont pas des prolongements : à Stockholm, un tel morceau
        # faisait relier en travers deux branches de la ligne verte.
        def sur_la_ligne(c):
            pts = c["t"][::max(1, len(c["t"]) // 12)] + [c["t"][-1]]
            pres = sum(any(pres_du_trace(p, t, 80) for t in par_couleur[coul]) for p in pts)
            return pres >= 0.5 * len(pts)
        neufs = [c for c in siens if not sur_la_ligne(c)]
        choix = {}
        for a in libres:
            if any(pres_du_trace(a, c["t"], 60) for c in siens):
                continue
            bouts = [b for c in neufs for b in (c["t"][0], c["t"][-1])]
            if not bouts:
                continue
            d, b = min((distance_km(a, b), b) for b in bouts)
            if not (0.05 < d <= RACCORD_MAX_KM):
                continue
            if any(pres_du_trace(b, t, 60) for t in par_couleur[coul]):
                continue
            if tuple(b) not in choix or d < choix[tuple(b)][0]:
                choix[tuple(b)] = (d, a, b)
        # Un seul raccord par bout de chantier (plusieurs voies s'arrêtent au
        # même terminus), et seulement vers un vrai chantier : au moins deux
        # fois plus long que le raccord. À Toronto, un bout de 100 m isolé à
        # 750 m de la gare Union aurait été relié à la ligne 1.
        for d, a, b in choix.values():
            if longueur_du_groupe(b, neufs) < 2 * d:
                continue
            nom = next((c.get("nom") for c in neufs if b in (c["t"][0], c["t"][-1])), None)
            chantiers.append({"couleur": coul, "nom": nom, "t": [a, b]})
            if journal is not None:
                journal.append((nom, round(d * 1000)))


def longueur_du_groupe(b, morceaux):
    """La longueur (km) des morceaux reliés, de proche en proche, à celui
    qui finit en b."""
    groupe = [c for c in morceaux if b in (c["t"][0], c["t"][-1])][:1]
    reste = [c for c in morceaux if c not in groupe]
    i = 0
    while i < len(groupe):
        c = groupe[i]
        voisins = [o for o in reste if
                   any(pres_du_trace(p, o["t"], 60) for p in (c["t"][0], c["t"][-1])) or
                   any(pres_du_trace(p, c["t"], 60) for p in (o["t"][0], o["t"][-1]))]
        for o in voisins:
            reste.remove(o)
        groupe += voisins
        i += 1
    return sum(longueur_km(c["t"]) for c in groupe)


def une_voie_par_chantier(chantiers):
    """Un tunnel en travaux a souvent deux voies, côte à côte : dessinées en
    pointillés toutes les deux, leurs tirets se décalent et la ligne paraît
    pleine. On ne garde, pour le dessin, qu'une voie là où deux se longent.
    (Le kilométrage, lui, est déjà compté sans les voies doubles.)"""
    gardes = []
    for c in sorted(chantiers, key=lambda c: -longueur_km(c["t"])):
        # On teste un point tous les 25 m, et pas seulement les sommets : un
        # tronçon droit n'a que deux sommets, ses deux bouts, qui touchent
        # les tronçons voisins. Il passait pour un doublon et disparaissait
        # (1,5 km de la ligne de l'aéroport de Sydney, 15/12/2026).
        if all(any(pres_du_trace(p, g["t"], 40) for g in gardes) for p in points_tous_les(c["t"], 25)):
            continue
        gardes.append(c)
    return gardes


def km_des_chantiers(traces, proche_m=40.0):
    """La longueur d'un chantier, chaque tunnel compté une fois.

    Un chantier est décrit voie par voie, et souvent en morceaux qui se
    chevauchent à moitié. Jeter un morceau entier dès qu'il suit un autre
    (km_sans_voies_doubles) laisse passer ceux qui ne le suivent qu'en
    partie : Sydney affichait 57 km pour deux lignes qui en font 47.
    Ici, chaque morceau ne compte que la part de son tracé qui n'est pas
    déjà à moins de 40 m d'un morceau compté : les deux tubes d'un tunnel
    foré sont parfois plus écartés que les 25 m des lignes ouvertes."""
    CASE = 50.0

    def cases(p, autour=False):
        x = int(p[0] * 111320 * math.cos(math.radians(p[1])) / CASE)
        y = int(p[1] * 110540 / CASE)
        if not autour:
            return [(x, y)]
        return [(x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1)]

    retenus, total = {}, 0.0
    for t in sorted((t for t in traces if len(t) > 1), key=longueur_km, reverse=True):
        points = points_tous_les(t, 25)
        neufs = sum(1 for p in points
                    if not any(distance_km(p, q) * 1000 < proche_m
                               for c in cases(p, True) for q in retenus.get(c, ())))
        total += longueur_km(t) * neufs / len(points)
        for p in points:
            retenus.setdefault(cases(p)[0], []).append(p)
    return total


# « Up Sydney Metro West » et « Down Sydney Metro West » : les deux voies
# d'une même ligne, nommées par leur sens.
SENS_DE_VOIE = re.compile(r"^\s*(up|down)\s+|\s+(up|down)( line| track)?\s*$", re.I)
# Sous ce seuil, un morceau nommé n'est pas une ligne mais un aiguillage, une
# voie de retournement ou un quai (« Westmead Crossover », 0,3 km).
PROJET_MIN_KM = 1.0


# UNE LIGNE, UN NUMÉRO. Les bénévoles d'OpenStreetMap ne nomment pas tous
# les tronçons d'un même chantier de la même façon : à Paris, « Ligne 15 Sud
# du Grand Paris Express », « Ligne 15 Est » et « Ligne 15 Ouest » sont une
# seule ligne, que la fiche listait en trois (remarque d'Antonin, 15/12/2026).
# On ne garde donc du nom que ce qui va jusqu'au numéro de la ligne
# (« Ligne 15 »), et deux morceaux de même numéro sont la même ligne.
#   1. un mot qui veut dire « ligne » ou « métro », puis le numéro ;
#   2. M7, U5, L9 : une lettre collée au numéro ;
#   3. en chinois, japonais, coréen : le numéro, puis « ligne » (号线, 線, 호선).
#   0. une lettre majuscule, puis « line » : « Metro D Line Extension ».
# Une lettre seule compte comme un numéro : « Ligne C » à Toulouse.
NUMERO_DE_LIGNE = [
    re.compile(r"^(.*?(?<![\w-])((?-i:[A-Z]))\s+line)\b", re.I),
    re.compile(r"^(.*?\b(?:ligne|line|linea|línea|linie|linha|lijn|linje|hat|hattı|"
               r"métro|metro|subway|u-bahn)\s*(\d{1,3}[a-z]?|(?-i:[A-Z])))(?![\w])", re.I),
    re.compile(r"^(.*?(?<![\w-])[MUL](\d{1,3}[A-Za-z]?))(?!\w)"),
    re.compile(r"^(.*?(?<!\d)(\d{1,3})\s*(?:号线|號線|線|线|호선))"),
]


def nom_de_projet(nom):
    """(clef, nom court) : (« 15 », « Ligne 15 ») pour « Ligne 15 Est » ;
    (nom, nom) quand aucun numéro de ligne ne se lit dans le nom."""
    if not nom:
        return None, None
    nom = SENS_DE_VOIE.sub("", nom).strip()
    for motif in NUMERO_DE_LIGNE:
        m = motif.match(nom)
        if m:
            return "n:" + m.group(2).lstrip("0").lower(), m.group(1).strip(" -–—:(")
    return nom, nom


def projets_de_chantier(chantiers):
    """Les chantiers d'une ville, ligne par ligne, pour la fiche :
    [[nom, couleur, km], …], du plus long au plus court. Chaque morceau
    listé reçoit en « p » la position de sa ligne dans ce tableau : c'est ce
    qui permet, sur la carte, de dessiner en gras toute la ligne cliquée.

    Les morceaux sont regroupés par numéro de ligne (voir NUMERO_DE_LIGNE),
    à défaut par nom. Un morceau SANS nom rejoint le groupe d'un morceau
    nommé qu'il touche (de proche en proche) ; s'il ne touche rien, il reste
    sur la carte mais n'est pas listé."""
    groupes = {}
    noms_courts = {}
    for c in chantiers:
        cle, court = nom_de_projet(c.get("nom"))
        c["_projet"] = cle
        if cle:
            noms_courts.setdefault(cle, []).append(court)
    change = True
    while change:
        change = False
        for c in chantiers:
            if c["_projet"]:
                continue
            for d in chantiers:
                if d is c or not d["_projet"]:
                    continue
                if (any(pres_du_trace(a, d["t"]) for a in (c["t"][0], c["t"][-1])) or
                        any(pres_du_trace(b, c["t"]) for b in (d["t"][0], d["t"][-1]))):
                    c["_projet"] = d["_projet"]
                    change = True
                    break
    for c in chantiers:
        if c["_projet"]:
            groupes.setdefault(c["_projet"], []).append(c)
    projets = []
    for cle, morceaux in groupes.items():
        km = km_des_chantiers([m["t"] for m in morceaux])
        # Le RTS Link n'a que 800 m côté Singapour, mais Antonin le veut dans
        # la liste de Singapour (15/12/2026).
        if km < PROJET_MIN_KM and cle not in CHANTIERS_DE_LA_VILLE:
            continue
        # La couleur des morceaux nommés d'abord : un morceau sans nom a pu
        # prendre celle d'une ligne voisine (à Taoyuan, le violet de la ligne
        # A sur la future ligne verte) ; il prend alors celle de son groupe.
        couleurs = [m["couleur"] for m in morceaux if m.get("couleur") and m.get("nom")] \
            or [m["couleur"] for m in morceaux if m.get("couleur")]
        couleur = max(set(couleurs), key=couleurs.count) if couleurs else None
        for m in morceaux:
            if not m.get("nom") and couleur:
                m["couleur"] = couleur
        # Le nom court le plus souvent écrit : « Ligne 15 », trois fois.
        courts = noms_courts[cle]
        nom = max(set(courts), key=lambda n: (courts.count(n), -len(n)))
        projets.append([nom, couleur, round(km, 1), cle])
    projets.sort(key=lambda p: -p[2])
    # Quand chaque chantier porte un numéro de ligne (M7, M12, M1B…), on les
    # range dans l'ordre des numéros, comme les lignes en service (Antonin,
    # 15/12/2026, à Istanbul) ; sinon du plus long au plus court.
    numeros = [re.search(r"(\d+)", p[0] or "") for p in projets]
    if all(numeros):
        projets.sort(key=lambda p: (int(re.search(r"(\d+)", p[0]).group(1)),
                                    p[0]))
    position = {p[3]: i for i, p in enumerate(projets)}
    for c in chantiers:
        if c["_projet"] in position:
            c["p"] = position[c["_projet"]]
        del c["_projet"]
    return [p[:3] for p in projets]


def points_tous_les(trace, pas_m):
    """Les sommets du tracé, plus un point tous les pas_m mètres entre eux."""
    points = [trace[0]]
    for a, b in zip(trace, trace[1:]):
        n = max(1, int(distance_km(a, b) * 1000 / pas_m))
        for i in range(1, n + 1):
            points.append([a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n])
    return points


def lire_chantiers(voies):
    """Les tronçons en travaux, regroupés en chantiers."""
    morceaux = []
    for v in voies:
        bouts = geometrie(v)
        if not bouts:
            continue
        points = list(bouts.values())[0]
        tags = v.get("tags", {})
        morceaux.append({
            "points": points, "centre": centre(points),
            "couleur": couleur_propre(tags.get("colour")),
            "nom": NOMS_DES_CHANTIERS.get(tags.get("name"), nom_de_ligne(tags)),
            # Des rails balisés « en construction » au sens propre, et non un
            # « railway=subway » qui porte en plus une mention de travaux.
            "rails": tags.get("railway") == "construction",
        })
    return grappes(morceaux, lambda m: m["centre"], MEME_CHANTIER_KM)


def fondre(cible, source):
    """Verse les lignes de `source` dans `cible`.

    Deux lignes de même numéro n'en font qu'une : à Montréal, un sens de la
    ligne orange porte l'étiquette « Métro de Montréal » et l'autre n'en porte
    aucune. Sans cette fusion, la ligne orange compterait deux fois.
    """
    for cle, l in source.items():
        deja = cible.get(cle)
        if deja is None:
            cible[cle] = l
            continue
        deja["bouts"].update(l["bouts"])
        deja["arrets"] += l["arrets"]
        deja["quais"] += l["quais"]
        for n, c in l["noms"].items():
            deja["noms"][n] = deja["noms"].get(n, 0) + c
        for n, c in l["couleurs"].items():
            deja["couleurs"][n] = deja["couleurs"].get(n, 0) + c
        deja["_express"] = deja.get("_express", 0) + l.get("_express", 0)
        deja["_omnibus"] = deja.get("_omnibus", 0) + l.get("_omnibus", 0)
        deja["express"] = bool(deja["_express"] and deja["_omnibus"])


def cle_de_ville(lieu):
    """Deux réseaux tombent sur la même ville : ils doivent la partager.
    L'identifiant Wikidata sert de clef quand il existe, sinon le nom et la
    position arrondie — deux villes homonymes restent alors distinctes."""
    if lieu.get("qid"):
        return lieu["qid"]
    return f'{slug(lieu["nom"])}@{round(lieu["lon"], 1)},{round(lieu["lat"], 1)}'


# Les réseaux dont les lignes tombaient dans une ville voisine : étiquette
# « network » -> fiche Wikidata de leur ville. Macao (Zhuhai, plus peuplée,
# attirait sa ligne de Hengqin), Manille (Quezon City), Kuala Lumpur (Klang),
# Yokohama (sa ligne verte tombait à Tokyo).
LIEU_DU_RESEAU = {
    "澳門輕軌 Metro Ligeiro de Macau": "Q14773",
    "Manila LRT": "Q1461",
    "Manila MRT": "Q1461",
    "Rapid KL": "Q1865",
    "横浜市営地下鉄": "Q38283",
    # Wikipédia compte à part ces trois métros de banlieue de Tokyo, comme
    # Yokohama (demande d'Antonin, 15/12/2026) : la New Shuttle à Saitama,
    # la ligne Saitama Rapid Railway à Kawaguchi, la ligne Tōyō Rapid
    # Railway à Funabashi (préfecture de Chiba ; elle ne passe pas à Chiba).
    "ニューシャトル": "Q134635",
    "埼玉高速鉄道線": "Q387136",
    "東葉高速線": "Q271417",
    # Les métros de banlieue que Wikipédia compte à part (Antonin,
    # 15/12/2026) : Navi Mumbai (et non Mumbai), Noida et Gurgaon (et non
    # Delhi).
    "Navi Mumbai Metro": "Q61445",
    "Noida Metro": "Q278204",
    "Rapid Metro Gurgaon": "Q238508",
}
# Même chose pour une seule ligne d'un réseau : (étiquette, numéro de la
# ligne) -> fiche Wikidata de sa ville. La Gimpo Goldline porte l'étiquette
# du métro du grand Séoul, mais Wikipédia la compte à Gimpo.
LIEU_DE_LA_LIGNE = {
    ("수도권 전철", "김포 골드라인"): "Q42080",
}
# Les chantiers d'une ville qui n'a pas de métro à elle, mais prolonge celui
# d'une voisine : fiche Wikidata de la ville -> celle de la voisine.
# Quezon City : le métro souterrain de Manille et la ligne 7 du MRT.
CHANTIERS_DE_LA_VOISINE = {"Q1475": "Q1461",
                           # Surrey : le prolongement de l'Expo Line du
                           # SkyTrain de Vancouver (Antonin, 15/12/2026).
                           "Q390583": "Q24639"}
# Un chantier précis, rangé par son nom dans la ville de sa ligne : nom du
# chantier dans OpenStreetMap -> fiche Wikidata de la ville. Le prolongement
# de la ligne 1 de Navi Mumbai tombait dans Mumbai, ville plus peuplée et
# toute proche (Antonin, 15/12/2026).
CHANTIERS_DE_LA_VILLE = {"Navi Mumbai Metro Line 1 - Stage 2": "Q61445",
                         # Le prolongement de la ligne Tung Chung, à Hong
                         # Kong, tombait à Shenzhen.
                         "港鐵東涌綫 MTR Tung Chung Line": "Q8646",
                         # Gebze, que Wikipédia compte à part d'Istanbul.
                         "M1 Gebze - Darıca Metro Hattı": "Q206116",
                         # Les lignes 4 et 11 du métro de Foshan, rangées à
                         # Guangzhou et coloriées comme ses lignes 4 et 11
                         # (Antonin, 16/12/2026).
                         "佛山地铁4号线": "Q34412",
                         "佛山地铁11号线": "Q34412",
                         # Les chantiers du métro de Taipei que leur grappe
                         # rangeait à Taoyuan (Antonin, 16/12/2026).
                         "捷運環狀線北環段 (興建中)": "Q1867",
                         "捷運環狀線(東環段)": "Q1867",
                         "捷運環狀線南環段": "Q1867",
                         "萬大-中和-樹林線": "Q1867",
                         "捷運汐止東湖線 (興建中)": "Q1867",
                         # Sa branche vers Çayırova, que la ressemblance avec
                         # la M1B d'Istanbul faisait ranger à Istanbul.
                         "M1B Adliye - Çayırova Metro Hattı": "Q206116",
                         "LRT Laluan Mutiara": "Q61092",
                         "LRT Phú Quốc": "Q146695",
                         # Le RTS Link : sa partie malaisienne à Johor Bahru,
                         # sa partie singapourienne (Woodlands North) à
                         # Singapour. Le détroit passe vers 1,455° N.
                         "RTS Link": [(1.455, "Q231318"), (-90, "Q334")]}


# LES MÉTROS EN CONSTRUCTION SELON WIKIPÉDIA (« List of metro systems »,
# section « Under construction » ; décisions d'Antonin, 15/12/2026).
#
# Les villes qu'OpenStreetMap ne range pas parmi les villes (« place=city ») :
# Gebze est un district de la province de Kocaeli. Avec une population nulle,
# pour qu'elles n'attirent aucune autre ligne : seuls les chantiers qu'on leur
# donne nommément (CHANTIERS_DE_LA_VILLE) y vont.
LIEUX_AJOUTES = [
    {"nom": "Gebze", "qid": "Q206116", "lon": 29.4306, "lat": 40.8027,
     "hab": 0, "noms": {"fr": "Gebze", "en": "Gebze"}},
]
# Les premiers métros que Wikipédia dit en construction, mais dont
# OpenStreetMap ne dessine encore aucune voie : la carte met le « M » orange
# sur la ville, sans tracé. Fiche Wikidata de la ville -> nom du métro,
# année d'ouverture prévue (Wikipédia).
PREMIERS_METROS_SANS_TRACE = {
    "Q3711": ({"fr": "métro de Belgrade", "en": "Belgrade Metro"}, 2033),
    "Q33935": ({"fr": "métro de Tel Aviv", "en": "Tel Aviv Metro"}, 2037),
    "Q207749": ({"fr": "métro de Thane", "en": "Thane Metro"}, 2029),
}
# Les chantiers que Wikipédia compte parmi les métros, mais qu'OpenStreetMap
# note comme des tramways légers (« construction=light_rail ») ou sans genre :
# la moisson ordinaire ne les voit pas. On les demande par leur nom.
CHANTIERS_CHOISIS = [
    "LRT Laluan Mutiara",                       # George Town (Mutiara LRT)
    "Johor Bahru–Singapore Rapid Transit System / "
    "Sistem Transit Aliran Johor Bahru–Singapura",   # RTS Link
    "Đường sắt đô thị LRT Phú Quốc", "LRT Phú Quốc",
]


# Leur nom sur la carte, plus court que celui d'OpenStreetMap.
NOMS_DES_CHANTIERS = {
    "Johor Bahru–Singapore Rapid Transit System / "
    "Sistem Transit Aliran Johor Bahru–Singapura": "RTS Link",
    "Đường sắt đô thị LRT Phú Quốc": "LRT Phú Quốc",
    # Ispahan : les deux prolongements de la ligne 1, sous quatre noms
    # (Shahin Shahr au nord, Baharestan au sud), en une seule entrée.
    "خط اصفهان - شاهین شهر": "خط ۱",
    "اصفهان - بهارستان": "خط ۱",
    "مترو اصفهان - بهارستان": "خط ۱",
    # Taipei : une même ligne, deux noms (16/12/2026).
    "萬大樹林線": "萬大-中和-樹林線",
    "捷運萬大-中和-樹林線": "萬大-中和-樹林線",
    "捷運環狀線北環段地下引道": "捷運環狀線北環段 (興建中)",
}


def moissonner_chantiers_choisis():
    """Les voies en travaux de CHANTIERS_CHOISIS, demandées par leur nom."""
    d = cache_lire("osm-chantiers-choisis.json")
    if d is None:
        noms = "".join(f'  way["railway"="construction"]["name"="{n}"];\n'
                       for n in CHANTIERS_CHOISIS)
        req = f"[out:json][timeout:300];\n(\n{noms});\nout tags geom;"
        d = json.loads(telecharger(OVERPASS[0], "data=" + urllib.parse.quote(req)))
        cache_ecrire("osm-chantiers-choisis.json", d)
        dit(f"  chantiers choisis : {len(d.get('elements', []))} tronçons")
    return d.get("elements", [])


# Les chantiers qu'une grande voisine avale par leur grappe, rendus à leur
# ville d'après leur position : (ouest, sud, est, nord) -> fiche Wikidata.
# Karaj : sa ligne 2 et le nord de sa ligne verte étaient rangés à Téhéran,
# 40 km plus loin, et prenaient le bleu de la ligne 2 de Téhéran (Antonin,
# 16/12/2026).
ZONES_DES_CHANTIERS = [
    ((50.80, 35.65, 51.10, 35.95), "Q36529"),   # Karaj
]


def zone_du_chantier(m):
    lon, lat = m["centre"]
    return next((q for (o, s, e, n), q in ZONES_DES_CHANTIERS
                 if o <= lon <= e and s <= lat <= n), None)


def ville_du_chantier(m):
    """La fiche Wikidata de la ville d'un chantier rangé à la main, ou None."""
    cible = CHANTIERS_DE_LA_VILLE.get(m.get("nom"))
    if isinstance(cible, list):
        # Une ligne qui passe une frontière : [(latitude minimale, ville)…].
        return next(q for lat, q in cible if m["centre"][1] >= lat)
    return cible


def assembler(reseaux, chantiers, lieux):
    """Chaque réseau et chaque chantier rejoint sa ville."""
    villes = {}
    index = index_des_lieux(lieux)
    lieu_par_qid = {l.get("qid"): l for l in lieux if l.get("qid")}

    def ville_de(lieu):
        cle = cle_de_ville(lieu)
        return villes.setdefault(cle, {
            "cle": cle, "lieu": lieu, "reseaux": {}, "chantiers": [],
        })

    orphelins = {"lignes": 0, "chantiers": 0}
    for r in reseaux:
        for cle, ligne in r["lignes"].items():
            # C'est la LIGNE qu'on rattache, et non le réseau. En Allemagne et
            # en Scandinavie, l'étiquette « network » est celle de l'autorité
            # de transport régionale : le VRR couvre Düsseldorf, Duisbourg,
            # Essen et Dortmund. Rattacher son réseau entier donnerait vingt-
            # neuf lignes à une seule de ces villes.
            # Les arrêts d'abord ; à défaut le centre du tracé, pour les
            # quelques lignes qui n'en listent aucun.
            lieu = (lieu_par_qid.get(LIEU_DE_LA_LIGNE.get((r["etiquette"], cle)))
                    or lieu_par_qid.get(LIEU_DU_RESEAU.get(r["etiquette"]))
                    or ville_de_la_ligne(ligne["arrets"], index)
                    or ville_du_reseau(ligne["centre"], index))
            if not lieu:
                orphelins["lignes"] += 1
                continue
            ville = ville_de(lieu)
            reseau = ville["reseaux"].setdefault((r["etiquette"], r["qid"]), {
                "etiquette": r["etiquette"], "qid": r["qid"], "lignes": {},
            })
            # Une même clef peut revenir depuis deux réseaux homonymes de la
            # même ville : on ne perd rien, on la renomme.
            k, n = cle, 2
            while k in reseau["lignes"]:
                k, n = f"{cle}#{n}", n + 1
            reseau["lignes"][k] = ligne

    for groupe in chantiers:
        for m in [m for m in groupe if zone_du_chantier(m)]:
            lieu = lieu_par_qid.get(zone_du_chantier(m))
            if lieu:
                groupe.remove(m)
                ville_de(lieu)["chantiers"].append(m)
        for m in [m for m in groupe if m.get("nom") in CHANTIERS_DE_LA_VILLE]:
            lieu = lieu_par_qid.get(ville_du_chantier(m))
            if lieu:
                groupe.remove(m)
                ville_de(lieu)["chantiers"].append(m)
        if not groupe:
            continue
        c = centre([m["centre"] for m in groupe])
        lieu = ville_du_reseau(c, index)
        if lieu and lieu.get("qid") in CHANTIERS_DE_LA_VOISINE:
            lieu = lieu_par_qid.get(CHANTIERS_DE_LA_VOISINE[lieu["qid"]], lieu)
        if not lieu:
            orphelins["chantiers"] += 1
            continue
        ville_de(lieu)["chantiers"] += groupe

    dit(f"  {len(villes)} villes · {orphelins['lignes']} lignes et "
        f"{orphelins['chantiers']} chantiers trop loin de toute ville, écartés")
    return villes


# --- Étape 7 : écrire les fichiers du site -------------------------------

# --- Les dates : ouverture, dernière extension, ouverture des stations ------
#
# Décision d'Antonin (15/12/2026) : l'année de la DERNIÈRE EXTENSION de chaque
# métro vient de Wikipédia, « List of metro systems » (colonnes « Service
# opened » et « Last expanded ») : aucune autre source ne la donne. La page
# est lue par l'API de Wikipédia (le texte source, pas le HTML), une seule
# fois, puis gardée dans le cache.
#
# La date d'ouverture de chaque STATION vient de Wikidata (P1619), sauf pour
# les villes de STATIONS_WIKIPEDIA, où une liste de Wikipédia fait foi. Pour
# une ligne de train devenue métro, Wikidata donne la date de la GARE
# (Campsie, à Sydney : 1895) : une date plus ancienne que le premier métro de
# la ville n'est donc pas affichée.

WIKIPEDIA_API = "https://en.wikipedia.org/w/api.php"
LISTE_DES_METROS = "List_of_metro_systems"

# Ville du site (son slug) -> page Wikipédia dont un tableau a une colonne
# « Opened ». Antonin en ajoutera d'autres.
STATIONS_WIKIPEDIA = {
    "sydney": "List_of_Sydney_Metro_stations",
}

MOIS_ANGLAIS = {m: i + 1 for i, m in enumerate(
    ["january", "february", "march", "april", "may", "june", "july",
     "august", "september", "october", "november", "december"])}


def wikitexte(page):
    nom = "wp-" + slug(page) + ".json"
    d = cache_lire(nom)
    if d is None:
        url = (WIKIPEDIA_API + "?action=parse&format=json&formatversion=2"
               "&prop=wikitext&page=" + urllib.parse.quote(page))
        d = json.loads(telecharger(url))["parse"]["wikitext"]
        cache_ecrire(nom, d)
        time.sleep(1)
    return d


def texte_brut(cellule):
    """Le texte lisible d'une cellule de tableau Wikipédia : sans notes, sans
    modèles, les liens réduits à ce qu'ils affichent."""
    t = re.sub(r"<!--.*?-->", "", cellule, flags=re.S)
    t = re.sub(r"<ref[^>/]*/>", "", t)
    t = re.sub(r"<ref[^>]*>.*?</ref>", "", t, flags=re.S)
    # Les modèles, du plus intérieur au plus extérieur. On garde le contenu
    # de ceux qui affichent une valeur ; les autres (notes, icônes) partent.
    def modele(m):
        parts = m.group(1).split("|")
        nom = parts[0].strip().lower()
        if nom in ("date table sorting", "dts", "flag", "flagcountry", "flagu") and len(parts) > 1:
            return parts[1]
        return ""
    avant = None
    while avant != t:
        avant = t
        t = re.sub(r"\{\{([^{}]*)\}\}", modele, t)
    t = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", t)
    t = re.sub(r"<[^>]+>", "", t)
    return t.strip()


def tableau_wikipedia(texte, colonne):
    """Les lignes du premier tableau qui a la colonne `colonne` (début de son
    titre, sans casse) : une liste de listes de cellules brutes. Les cellules
    étalées sur plusieurs lignes (rowspan) sont recopiées dans chacune."""
    for bloc in re.findall(r"\{\|.*?\n\|\}", texte, flags=re.S):
        rangees = re.split(r"\n\|-[^\n]*", bloc)
        entete = [texte_brut(re.sub(r"^[^|\[]*=[^|\[]*\|", "", c)).lower()
                  for c in re.split(r"\n!|!!", rangees[0])[1:]]
        entete = [re.sub(r"\s+", " ", c) for c in entete]
        if not any(c.startswith(colonne) for c in entete):
            continue
        lignes, etales = [], {}
        for r in rangees[1:]:
            cellules = []
            for morceau in re.split(r"\n(?=[|!])", "\n" + r.strip()):
                morceau = morceau.strip()
                if not morceau or morceau.startswith("|}"):
                    continue
                if morceau[0] in "|!":
                    cellules += re.split(r"\|\||!!", morceau[1:])
                elif cellules:
                    cellules[-1] += "\n" + morceau
            ligne = []
            for c in cellules:
                while len(ligne) in etales:
                    reste, valeur = etales[len(ligne)]
                    ligne.append(valeur)
                    etales[len(ligne) - 1] = (reste - 1, valeur)
                    if reste - 1 <= 0:
                        del etales[len(ligne) - 1]
                # « rowspan="3" | contenu », « style="…" | contenu »
                m = re.match(r'^\s*([^|\[{]*=[^|\[{]*)\|(?!\|)(.*)$', c, flags=re.S)
                attributs, contenu = (m.group(1), m.group(2)) if m else ("", c)
                n = re.search(r'rowspan\s*=\s*"?(\d+)', attributs)
                if n and int(n.group(1)) > 1:
                    etales[len(ligne)] = (int(n.group(1)) - 1, contenu)
                ligne.append(contenu)
            while len(ligne) in etales:
                reste, valeur = etales[len(ligne)]
                ligne.append(valeur)
                etales[len(ligne) - 1] = (reste - 1, valeur)
                if reste - 1 <= 0:
                    del etales[len(ligne) - 1]
            if ligne:
                lignes.append(ligne)
        return entete, lignes
    return [], []


def annee_de(cellule):
    m = re.search(r"\b(1[89]\d\d|20\d\d)\b", texte_brut(cellule))
    return int(m.group(1)) if m else None


def extensions_selon_wikipedia():
    """[{nom, ville, ouverture, extension}] d'après « List of metro systems »."""
    entete, lignes = tableau_wikipedia(wikitexte(LISTE_DES_METROS), "service")
    if not entete:
        dit("  ! tableau introuvable dans « List of metro systems »")
        return []
    col = {c: i for i, c in enumerate(entete)}
    i_nom, i_ville = col.get("name", 0), col.get("city", 1)
    i_ouv = next(i for c, i in col.items() if c.startswith("service"))
    i_ext = next(i for c, i in col.items() if c.startswith("last"))
    sortie = []
    for l in lignes:
        if len(l) <= max(i_ext, i_ville):
            continue
        sortie.append({"nom": texte_brut(l[i_nom]), "ville": texte_brut(l[i_ville]),
                       "ouverture": annee_de(l[i_ouv]), "extension": annee_de(l[i_ext])})
    return sortie


# --- Les lignes automatiques ------------------------------------------------
# Demande d'Antonin (15/12/2026) : à côté de chaque ligne, « 100 %
# automatique » (aucun personnel à bord : niveau GoA4), « semi-automatique »
# (le train roule seul, un agent à bord ouvre les portes ou surveille :
# GoA3) ou « 0 % automatique » ; à côté de chaque réseau, la part de ses
# lignes automatiques. Source : Wikipédia, « List of driverless train
# systems », ses tableaux GoA3 et GoA4 (pas les « Future systems »).
LISTE_DES_AUTOMATIQUES = "List_of_driverless_train_systems"

# Les lignes que leur nom ne permet pas de retrouver (nom dans la langue du
# pays, réseau rangé ailleurs) : (réseau, ligne du tableau) -> (ville de la
# carte, numéros ou noms de ses lignes ; None : toutes).
LIGNES_AUTOMATIQUES = {
    ("Taipei Metro", "Wenhu line"): ("taipei", ["BR"]),
    # Bangkok : les monorails et la navette ajoutés le 16/12/2026.
    ("BTS Skytrain", "Gold Line"): ("bangkok", ["G"]),
    ("Seoul Metropolitan Subway", "Shinbundang Line"): ("seoul", ["신분당"]),
    ("MRT (Bangkok)", "Yellow Line"): ("bangkok", ["MRT Yellow"]),
    ("MRT (Bangkok)", "Pink Line"): ("bangkok", ["MRT Pink"]),
    ("New Taipei Metro", "Circular line"): ("taipei", ["Y"]),
    ("New Taipei Metro", "Sanying line"): ("new-taipei-city", ["LB"]),
    ("Porto Alegre Metro", "Metro-Airport Connection"): ("porto-alegre", ["Conexão Metrô-Aeroporto"]),
    ("Barcelona Metro", "Line 9"): ("barcelona", ["L9N", "L9S"]),
    ("Barcelona Metro", "Line 10"): ("barcelona", ["L10N", "L10S"]),
    ("Dubai Metro", "Red Line"): ("dubai", ["Red1", "Red2"]),
    ("Astana Light Metro", "Line 1"): ("astana", ["LRT"]),
    ("Shanghai Metro", "Pujiang line"): ("shanghai", ["浦江"]),
    ("Wuhan Metro", "Yangluo line"): ("wuhan", ["21"]),
    ("Osaka Metro", "Nanko Port Town Line"): ("osaka", ["P"]),
    ("Beijing Subway", "Capital Airport Express"): ("beijing", ["L1"]),
    ("Beijing Subway", "Line 12"): ("beijing", ["地铁 12号线"]),
    ("Beijing Subway", "Yanfang line"): ("beijing", ["25S"]),
    ("Beijing Subway", "Daxing Airport Express"): ("beijing", ["地铁 大兴机场线"]),
    ("Kobe New Transit", "Port Island Line"): ("kobe", ["P"]),
    ("Kobe New Transit", "Rokkō Island Line"): ("kobe", ["R"]),
    ("Shenzhen Metro", "Line 6 Branch"): ("shenzhen", ["6B"]),
    ("Taichung MRT", "Green line"): ("taichung", ["1"]),
    ("Mass Rapid Transit (Singapore)", "North–South MRT line"): ("singapore", ["NSL"]),
    ("Mass Rapid Transit (Singapore)", "East–West MRT line"): ("singapore", ["EWL"]),
    ("Mass Rapid Transit (Singapore)", "North East MRT line"): ("singapore", ["NEL"]),
    ("Mass Rapid Transit (Singapore)", "Circle MRT line"): ("singapore", ["CCL"]),
    ("Mass Rapid Transit (Singapore)", "Downtown MRT line"): ("singapore", ["DTL"]),
    ("Mass Rapid Transit (Singapore)", "Thomson–East Coast MRT line"): ("singapore", ["TEL"]),
    ("Lima Metro", "Line 2"): ("lima", ["L2"]),
    ("Zhengzhou Metro", "Zhengxu line"): ("zhengzhou", ["Zhengxu"]),
    ("Tokyo Metropolitan Bureau of Transportation", "Nippori-Toneri Liner"): ("tokyo", ["NT"]),
    ("Seoul Light Rapid Transit", "U Line"): ("seoul", ["U", "의정부경전철"]),
    ("Seoul Light Rapid Transit", "Everline"): ("seoul", ["용인"]),
    ("Seoul Light Rapid Transit", "Gimpo Goldline"): ("gimpo", ["김포 골드라인"]),
    ("Seoul Light Rapid Transit", "Sillim Line"): ("seoul", ["Silim"]),
    ("Skyline (Honolulu)", ""): ("honolulu", None),
}


def lignes_automatiques_selon_wikipedia():
    """[{niveau, systeme, ligne}] : niveau 4 sans personnel, 3 avec un agent."""
    texte = wikitexte(LISTE_DES_AUTOMATIQUES)
    texte = re.split(r"^==\s*Future systems", texte, flags=re.M)[0]
    sortie, niveau = [], None
    for morceau in re.split(r"(^==+[^\n]*==+[ \t]*$)", texte, flags=re.M):
        titre = re.match(r"^==+\s*(.*?)\s*==+", morceau)
        if titre:
            if re.search(r"GoA\s*3|Automation 3", titre.group(1)):
                niveau = 3
            elif re.search(r"GoA\s*4|Automation 4", titre.group(1)):
                niveau = 4
            continue
        if not niveau:
            continue
        for bloc in re.findall(r"\{\|.*?\n\|\}", morceau, flags=re.S):
            # Le tableau commence par « |- » avant ses titres de colonnes.
            bloc = re.sub(r"^(\{\|[^\n]*)\n\|-[^\n]*", r"\1", bloc)
            entete, rangees = tableau_wikipedia(bloc, "line")
            if not entete:
                continue
            for r in rangees:
                # Quelques rangées ont une cellule vide en trop (Canton).
                cellules = [c for c in r if texte_brut(c).strip()] if len(r) > len(entete) else r
                if len(cellules) < 3 or not texte_brut(cellules[1]).strip():
                    continue
                sortie.append({"niveau": niveau, "systeme": texte_brut(cellules[1]),
                               "ligne": texte_brut(cellules[2])})
    return sortie


def code_de_ligne(texte):
    """« Line 1 (Blue) » -> « 1 » ; « Line M5 » -> « M5 » ; sinon None."""
    t = re.sub(r"\(.*?\)", "", texte).strip()
    m = re.fullmatch(r"(?:line|linea|ligne|linha)\s+([A-Z]{0,2}\d{0,3}[A-Za-z]?)", t, re.I)
    return m.group(1) if m and m.group(1) else None


def meme_code(a, b):
    """« M1 » et « 1 », « U2 » et « 2 » désignent la même ligne."""
    if not a or not b:
        return False
    a, b = a.upper(), b.upper()
    return a == b or (re.sub(r"^[A-Z]+(?=\d)", "", a) == re.sub(r"^[A-Z]+(?=\d)", "", b)
                      and re.search(r"\d", a) is not None)


def marquer_les_lignes_automatiques(slug_ville, lignes, systemes):
    """Pose « auto » : 4 (sans personnel) ou 3 (avec un agent) sur les lignes
    que la liste de Wikipédia reconnaît. Les autres roulent avec conducteur."""
    for a in AUTOMATIQUES_WP:
        cible = LIGNES_AUTOMATIQUES.get((a["systeme"], a["ligne"]))
        if not cible or cible[0] != slug_ville:
            continue
        for l in lignes:
            if cible[1] is None or l.get("ref") in cible[1] or l.get("nom") in cible[1]:
                l["auto"] = max(l.get("auto", 0), a["niveau"])
                a["_vue"] = True
    for i, sy in enumerate(systemes):
        noms = {comparable(n) for n in sy.get("_noms", [])} - {""}
        rangees = [a for a in AUTOMATIQUES_WP if comparable(a["systeme"]) in noms
                   and (a["systeme"], a["ligne"]) not in LIGNES_AUTOMATIQUES]
        siennes = [l for l in lignes if l["sys"] == i]
        for a in rangees:
            if not a["ligne"]:
                visees = siennes                  # tout le réseau (Lausanne…)
            else:
                ref = None
                code = code_de_ligne(a["ligne"])
                nom = comparable(re.sub(r"\(.*?\)|\b(MRT|LRT)\b", "", a["ligne"]))
                # Le numéro exact d'abord : à Tianjin, « Line Z4 » n'est pas
                # la ligne 4 ; « M1 » ne vaut « 1 » que faute de mieux.
                exacts = [l for l in siennes if code and
                          (l.get("ref") or "").upper() == code.upper()]
                visees = exacts or [l for l in siennes if
                          (ref and l.get("ref") == ref) or
                          (code and meme_code(code, l.get("ref"))) or
                          (not code and nom and (
                              nom == comparable(l.get("ref") or "") or
                              (" " + nom + " ") in (" " + comparable(l.get("nom") or "") + " ")))]
            if not visees:
                NON_RELIEES.append(f"{slug_ville} : {a['systeme']} / {a['ligne']}")
            for l in visees:
                l["auto"] = max(l.get("auto", 0), a["niveau"])
            a["_vue"] = True


NON_RELIEES = []


def comparable(nom):
    """« Sydney Metro », « métro de Sydney » -> « sydney » ; pour comparer
    des noms de métro ou de station écrits de façons différentes."""
    t = " " + slug(nom).replace("-", " ") + " "
    for mot in ("metro", "subway", "underground", "metropolitano", "metropolitana",
                "metropolitain", "station", "railway", "line", "light", "rail",
                "the", "de", "di", "do", "du", "of", "le", "la", "u", "bahn"):
        t = t.replace(" " + mot + " ", " ")
    return re.sub(r"\s+", " ", t).strip()


# --- Les corrections écrites à la main ----------------------------------------
# Là où les sources se trompent, ce qu'Antonin a vérifié lui-même.
#   fichier de la ville -> ce qui remplace le réseau (quand la ville n'en a
#   qu'un) : son nom, son ouverture, sa dernière extension (0 : aucune).
RESEAUX_CORRIGES = {
    # Ses lignes portent l'étiquette du réseau du grand Séoul ; Wikipédia le
    # compte à part (VILLES_A_PART).
    "incheon": {"n": {"fr": "métro d'Incheon", "en": "Incheon Subway"}},
    # Les noms ukrainiens, et non russes (Antonin, 15/12/2026).
    "kyiv": {"n": {"fr": "métro de Kyiv", "en": "Kyiv Metro",
                   "de": "U-Bahn Kyjiw", "es": "metro de Kiev",
                   "uk": "Київський метрополітен"}},
    # Valencia au Venezuela (Antonin, 16/12/2026) : Wikidata n'a de nom
    # qu'en anglais.
    "valencia": {"n": {"fr": "métro de Valencia", "en": "Valencia Metro",
                       "es": "Metro de Valencia"}},
    # De même pour la Gimpo Goldline (Antonin, 15/12/2026).
    "gimpo": {"n": {"fr": "Gimpo Goldline", "en": "Gimpo Goldline",
                    "ko": "김포 골드라인"}},
    # Wikipédia dit 1890 (le premier métro électrique) ; Antonin garde 1863,
    # le premier train souterrain du monde (15/12/2026).
    "london": {"depuis": 1863},
    # OpenStreetMap relie le métro à la fiche Wikidata du réseau de BUS de
    # la ville : la carte écrivait « réseau d'autobus », ouvert en 1849.
    # Dates données par Antonin le 15/12/2026.
    "toronto": {"n": {"fr": "métro de Toronto", "en": "Toronto subway",
                      "de": "U-Bahn Toronto", "es": "metro de Toronto",
                      "it": "metropolitana di Toronto", "pt": "metrô de Toronto"},
                "depuis": 1954, "ext": 2017},
    # Relié à « Mobilis », la communauté tarifaire vaudoise, et non au métro.
    "lausanne": {"n": {"fr": "métro de Lausanne", "en": "Lausanne Metro",
                       "de": "Metro Lausanne", "it": "metropolitana di Losanna"},
                 "depuis": 2008, "ext": 0},
    # Relié à la Chicago Transit Authority, créée en 1947 ; le « L » roule
    # depuis 1892 (Antonin, 15/12/2026). La dernière extension reste celle
    # que donne Wikipédia.
    "chicago": {"n": {"fr": "métro de Chicago", "en": "Chicago \"L\"",
                      "de": "Chicago \"L\"", "es": "metro de Chicago",
                      "it": "metropolitana di Chicago", "pt": "metrô de Chicago"},
                "depuis": 1892},
}
# Une même date d'ouverture pour TOUTES les stations d'une ville. Lausanne :
# toute la ligne m2 a ouvert le 27 octobre 2008 (Antonin, 15/12/2026) ;
# les sources donnaient 1877 à Ouchy et Jordils (l'ancien funiculaire) et
# 1991 à Lausanne-Flon (la ligne m1, un métro léger).
DATES_DES_STATIONS = {"lausanne": "2008-10-27"}


# --- Relier chaque réseau à sa ligne de « List of metro systems » ------------
# Décision d'Antonin (15/12/2026) : l'année d'OUVERTURE aussi vient de ce
# tableau dès qu'on y trouve le réseau (Wikidata datait souvent l'autorité de
# transport, ou l'ancien train à vapeur). RESEAUX_CORRIGES garde le dernier mot.
#
# Le tableau nomme la ville à sa façon : ville du site -> ville du tableau.
VILLES_WP = {
    "san-francisco": "San Francisco (Bay Area)",
    "ernakulam": "Kochi",
    "quezon-city": "Manila",
}
# Les réseaux que leur nom ne permet pas de retrouver (OpenStreetMap ne donne
# qu'un sigle, ou un nom dans la langue du pays). Nom du réseau sur la carte
# (étiquette d'OpenStreetMap, ou nom Wikidata en anglais) -> nom du tableau.
RESEAUX_WP = {
    "Port Authority Trans-Hudson": "PATH",
    "Southeastern Pennsylvania Transportation Authority": "SEPTA Metro: L, B, M",
    "PATCO Line": "PATCO Speedline",
    "大阪市営地下鉄": "Osaka Metro",
    "Osaka Metro Co., Ltd.": "Osaka Metro",
    "横浜市営地下鉄": "Yokohama Municipal Subway",
    "みなとみらい線": "Minatomirai Line",
    "神戸市営地下鉄": "Kobe Municipal Subway",
    "Noida Metro": "Noida Metro",
    "신분당선": "Shinbundang Line",
    "りんかい線": "Rinkai Line",
    "芜湖轨道交通": "Wuhu Rail Transit",
    "Navi Mumbai Metro": "Navi Mumbai Metro",
    "Bangkok MRT": "Metropolitan Rapid Transit",
    "Metropolitan Rapid Transit": "Metropolitan Rapid Transit",
    "Bay Area Rapid Transit": "BART",
    "Manila LRT": "Manila Light Rail Transit System",
    "Kochi Metro": "Kochi Metro",
    # Les métros légers gardés (LEGERS_GARDES) et les lignes que la règle de
    # Wikidata faisait tomber (Tokyo, Osaka, Delhi) : Wikipédia les compte.
    "Docklands Light Railway": "Docklands Light Railway",
    "REM": "Réseau express métropolitain",
    "澳門輕軌 Metro Ligeiro de Macau": "Macau Light Rapid Transit",
    "LRT Palembang": "Palembang LRT",
    "LRT Jakarta": "Jakarta LRT",
    "Jabodebek LRT": "Jabodebek LRT",
    "神戸新交通": "Kobe New Transit",
    "ニューシャトル": "New Shuttle",
    "日暮里・舎人ライナー": "Nippori-Toneri Liner",
    "ゆりかもめ東京臨海新交通臨海線": "Yurikamome",
    "金沢シーサイドライン": "Kanazawa Seaside Line",
    "Astana LRT": "Astana Light Metro",
    "Manila LRT": "Manila Light Rail Transit System",
    "Manila MRT": "Manila Metro Rail Transit System",
    "Metro de Maracaibo": "Maracaibo Metro",
    "東葉高速線": "Tōyō Rapid Railway Line",
    "北大阪急行電鉄": "Kita-Osaka Kyuko Railway",
    "埼玉高速鉄道線": "Saitama Rapid Railway Line",
    "Rapid Metro Gurgaon": "Gurugram Metro",
    "RapidX": "Delhi–Meerut Regional Rapid Transit System",
    "Meerut Metro": "Meerut Metro",
    "수도권 전철;인천도시철도": "Incheon Subway",
    "大阪市高速電気軌道": "Osaka Metro",
}
# Les villes à part dans le tableau, que le réseau d'une grande voisine ne
# doit pas avaler : le métro d'Incheon est dans le réseau du grand Séoul, mais
# Wikipédia le compte à part (« Incheon Subway »).
# Les Stadtbahn allemands : des trams qui passent sous terre au centre-ville,
# sous le panneau « U », mais roulent dans la rue ailleurs. OpenStreetMap les
# décrit comme des métros ; Wikipédia (« List of metro systems ») ne les compte
# pas. Retirés à la demande d'Antonin, le 15/12/2026, avec leurs chantiers.
# Avec eux, les deux autres réseaux absents de la liste : le métro léger de
# Séville et la ligne de banlieue de Chuzhou (vers Nankin).
VILLES_STADTBAHN = {"dusseldorf", "frankfurt", "bielefeld", "essen", "bochum",
                    "seville", "chuzhou",
                    # Metrovalencia : un « métro léger » d'anciens trains de
                    # banlieue, que Wikipédia exclut nommément (Antonin,
                    # 16/12/2026). Seulement celle d'Espagne : Valencia au
                    # Venezuela a un vrai métro.
                    ("valencia", "ESP"),
                    # Yichang : un projet de « ligne R5 » marqué « à long
                    # terme », absent de Wikipédia (Antonin, 16/12/2026).
                    "yichang",
                    # Langfang : un simple terrain réservé (« Reserved R4/S6
                    # channel »), absent de Wikipédia (Antonin, 16/12/2026).
                    "langfang"}
# Les noms de réseaux à corriger, d'après leur nom anglais dans Wikidata.
# « BTS Skytrain » et non « SkyTrain de Bangkok » (Antonin, 16/12/2026).
NOMS_DES_RESEAUX = {
    "BTS Skytrain": {"fr": "BTS Skytrain", "de": "BTS Skytrain",
                     "es": "BTS Skytrain", "it": "BTS Skytrain",
                     "pt": "BTS Skytrain", "pl": "BTS Skytrain",
                     "tr": "BTS Skytrain"},
    "MRT": {"en": "Bangkok MRT"},
    "Busan Metro": {"pl": "metro w Busanie"},
    "Wuhu Rail Transit": {"fr": "monorail de Wuhu", "es": "monorriel de Wuhu",
                          "it": "monorotaia di Wuhu", "pt": "monotrilho de Wuhu",
                          "de": "Einschienenbahn Wuhu", "pl": "kolej jednoszynowa w Wuhu",
                          "tr": "Wuhu monoray", "zh": "芜湖轨道交通"},
    "Rinkai Line": {"fr": "ligne Rinkai", "es": "línea Rinkai",
                    "it": "linea Rinkai", "pt": "linha Rinkai",
                    "de": "Rinkai-Linie", "pl": "linia Rinkai",
                    "tr": "Rinkai hattı", "ja": "りんかい線"},
    "Guangzhou Metro": {"fr": "métro de Guangzhou", "es": "metro de Guangzhou",
                        "it": "metropolitana di Guangzhou",
                        "pt": "metrô de Guangzhou", "pl": "metro w Guangzhou",
                        "de": "U-Bahn Guangzhou", "tr": "Guangzhou metrosu"},
    "신분당선": {"fr": "ligne Shinbundang", "en": "Shinbundang Line",
                 "de": "Shinbundang-Linie", "es": "línea Shinbundang",
                 "it": "linea Shinbundang", "pt": "linha Shinbundang",
                 "pl": "linia Shinbundang", "tr": "Shinbundang hattı",
                 "ja": "新盆唐線", "ko": "신분당선"},
    "Kochi Metro": {"fr": "métro de Kochi", "es": "Metro de Kochi",
                    "pt": "Metro de Kochi", "pl": "Metro w Kochi",
                    "tr": "Kochi metrosu"},
}
# Leurs dates, quand la ligne du tableau de Wikipédia n'a pas été retrouvée
# (Shinbundang : pas de nom de ville dans sa ligne) : ouverture, extension.
DATES_DES_RESEAUX = {"신분당선": (2011, 2022)}
# Les anciens noms remplacés partout en français, mot pour mot.
TOPONYMES_FR = {"Bombay": "Mumbai", "Madras": "Chennai", "Calcutta": "Kolkata",
                "Cochin": "Kochi", "Pusan": "Busan", "Canton": "Guangzhou"}
# Les noms de villes à corriger dans la langue de la page : nom anglais de la
# ville -> {langue: nom}. Kyiv, et non Kiev, le nom russe (Antonin,
# 15/12/2026).
VILLES_RENOMMEES = {"Kyiv": {"fr": "Kyiv"},
                    # OpenStreetMap range le métro à Ernakulam, un quartier :
                    # la ville est Kochi, et non Cochin (Antonin, 16/12/2026).
                    "Ernakulam": dict({l: "Kochi" for l in LANGUES},
                                      uk="Кочі", ja="コーチ", ko="코치",
                                      hi="कोच्चि", ar="كوتشي"),
                    # Guangzhou, et non Canton (Antonin, 16/12/2026).
                    "Guangzhou": {l: "Guangzhou" for l in
                                  ("fr", "en", "de", "es", "it", "pt", "pl", "tr")},
                    # Busan, et non Pusan (Antonin, 16/12/2026).
                    "Busan": {"fr": "Busan", "pl": "Busan"},
                    # Wikidata écrit « Karadj » ; Antonin préfère Karaj.
                    "Karaj": {"fr": "Karaj"},
                    # George Town : on dit Penang, le nom de l'île et de
                    # l'État (Antonin, 16/12/2026).
                    "George Town": dict({l: "Penang" for l in LANGUES},
                                        uk="Пенанг", ja="ペナン", ko="페낭",
                                        hi="पेनांग", ar="بينانغ"),
                    # Valencia au Venezuela garde son nom espagnol en
                    # français, comme sur Wikipédia ; « Valence » désigne
                    # celle d'Espagne, absente de la carte.
                    "Valencia": {"fr": "Valencia"},
                    # OpenStreetMap range le chantier dans la province de
                    # Kocaeli ; c'est le métro d'İzmit, sa capitale
                    # (Wikipédia, « İzmit Metro (Körfezray) » ; Antonin,
                    # 15/12/2026). Tous les noms sont remplacés.
                    "Kocaeli Province": dict({l: "İzmit" for l in LANGUES},
                                             uk="Ізміт", ja="イズミット",
                                             ko="이즈미트", hi="इज़मित",
                                             ar="إزميت")}
# Le nom du premier métro d'une ville quand le chantier d'OpenStreetMap en
# porte un trop long ou trop vague (nom anglais de la ville, après
# VILLES_RENOMMEES) -> noms, année d'ouverture prévue (Wikipédia).
PREMIERS_METROS_NOMMES = {
    "İzmit": ({"fr": "métro d'İzmit (Körfezray)", "en": "İzmit Metro (Körfezray)",
               "tr": "Körfezray"}, 2028),
}
VILLES_A_PART = {"incheon", "saitama", "kawaguchi", "funabashi",
                 "navi-mumbai", "noida", "gurgaon", "gimpo"}
# Les lignes sans étiquette de réseau, que la règle ci-dessus ne voit donc
# pas : (ville où elle tombe, numéro de la ligne, ville où elle va), les
# villes écrites d'après leur nom dans OpenStreetMap (« New Taipei »).
# La ligne bleue de Taipei (Bannan) roule surtout dans New Taipei City.
# Xuchang : la ligne Zhengxu, que Wikipédia compte dans le métro de
# Zhengzhou ; Yiwu : le tronçon Yiwu–Dongyang de la ligne Jinyidong, que
# Wikipédia compte dans le réseau de Jinhua (Antonin, 15/12/2026).
LIGNES_RENDUES = [("new-taipei", "BL", "taipei"),
                  ("xuchang", "Zhengxu", "zhengzhou"),
                  ("yiwu", "義東", "jinhua")]


def ligne_wp_du_reseau(noms_du_reseau, candidats, tout_wp):
    """La ligne du tableau qui correspond à ce réseau, ou None."""
    for n in noms_du_reseau:
        if n in RESEAUX_WP:
            # Le nom exact d'abord : « Manila Metro Rail Transit System » et
            # « Manila Light Rail Transit System » se ressemblent trop une
            # fois retirés les mots « metro », « light » et « rail ».
            for c in tout_wp:
                if c["nom"] == RESEAUX_WP[n]:
                    return c
            cible = comparable(RESEAUX_WP[n])
            for c in tout_wp:
                if comparable(c["nom"]) == cible:
                    return c
    voulus = {comparable(n) for n in noms_du_reseau if n}
    choix = [c for c in candidats if comparable(c["nom"]) in voulus]
    return choix[0] if len(choix) == 1 else None


def reunir_les_reseaux(slug_ville, noms_ville, reseaux, etat_reseaux):
    """Relie chaque réseau d'une ville à sa ligne du tableau de Wikipédia
    (clef « _wp »), et réunit ceux qui sont le même métro.

    OpenStreetMap coupe parfois un métro en deux « réseaux » : à Ningbo,
    l'un porte le nom de la ville (« 宁波市 »), l'autre celui du métro ; à
    Munich, deux morceaux de « MVV » ; à Osaka, l'ancien et le nouveau nom de
    l'exploitant. La fiche montrait deux parties, et la même ligne deux fois
    (Nijni Novgorod, Jinhua). Deux réseaux sont réunis quand ils renvoient à
    la même ligne du tableau, quand ils portent le même nom, ou quand la ville
    n'a qu'un métro dans le tableau."""
    tout_wp = EXTENSIONS_WP
    villes = {comparable(n) for n in noms_ville.values()}
    if slug_ville in VILLES_WP:
        villes.add(comparable(VILLES_WP[slug_ville]))
    candidats = [c for c in tout_wp if comparable(c["ville"]) in villes]
    groupes = []          # [(clef, [réseaux])]
    for r in reseaux:
        civil_r = etat_reseaux.get(r["qid"], {})
        noms = [r["etiquette"]] + list((civil_r.get("noms") or {}).values())
        wp = ligne_wp_du_reseau([n for n in noms if n], candidats, tout_wp)
        if wp is None and len(candidats) == 1 and not any(
                n in RESEAUX_WP for n in noms if n):
            wp = candidats[0]
        r["_wp"] = wp
        affiche = (civil_r.get("noms") or {}).get("en") or r["etiquette"] or ""
        cle = ("wp", id(wp)) if wp else ("nom", comparable(affiche) or id(r))
        for c, membres in groupes:
            if c == cle:
                membres.append(r)
                break
        else:
            groupes.append((cle, [r]))
    reunis = []
    for _, membres in groupes:
        membres.sort(key=lambda r: -len(r["lignes"]))
        tete = membres[0]
        for autre in membres[1:]:
            fondre(tete["lignes"], autre["lignes"])
        reunis.append(tete)
    return reunis


def nomme_la_ville(nom_du_metro, ville):
    """Le nom du métro contient-il le nom de la ville ? « Taipei Metro » nomme
    Taipei, pas New Taipei City ; « Guangzhou Metro » nomme Canton."""
    texte = " " + comparable(nom_du_metro) + " "
    noms = {ville["lieu"]["nom"]} | set((ville["lieu"].get("noms") or {}).values())
    return any(comparable(n) and " " + comparable(n) + " " in texte for n in noms)


def rendre_les_lignes_a_leur_ville(villes, metros_wikidata, etat_reseaux):
    """Une ligne d'un métro reconnu par Wikidata, rattachée à une autre ville
    que celle où roule l'essentiel de ce métro, rejoint cette dernière.

    Les lignes sont rattachées une à une à la ville la plus proche de leurs
    arrêts : la ligne de Disneyland, à Hong Kong, tombait à Shenzhen ; la
    ligne Guangzhou–Foshan à Foshan ; Taipei et Taoyuan à New Taipei ; la
    S2 de Nankin à Ma'anshan… (relevé le 15/12/2026). Les villes que
    Wikipédia compte à part (VILLES_A_PART) ne sont pas touchées."""
    par_qid = {}
    for v in villes.values():
        for cle, r in v["reseaux"].items():
            if r["qid"] in metros_wikidata:
                par_qid.setdefault(r["qid"], []).append((v, cle, r))
    deplacees = []
    for qid, places in par_qid.items():
        # La ville que nomme le métro (en anglais : « Taipei Metro »), si elle
        # est sur la carte ; sinon celle où il a le plus de lignes.
        nom_en = (etat_reseaux.get(qid, {}).get("noms") or {}).get("en", "")
        nommees = [v for v in villes.values() if nom_en and nomme_la_ville(nom_en, v)]
        nommees = [v for v in nommees if not any(
            w is not v and nomme_la_ville(nom_en, w) and len(comparable(w["lieu"]["nom"])) >
            len(comparable(v["lieu"]["nom"])) for w in nommees)]
        if len(nommees) == 1:
            v0 = nommees[0]
            r0 = next((r for r in v0["reseaux"].values() if r["qid"] == qid), None)
            if r0 is None:
                r0 = v0["reseaux"].setdefault((places[0][2]["etiquette"], qid), {
                    "etiquette": places[0][2]["etiquette"], "qid": qid, "lignes": {}})
        elif len(places) >= 2:
            places.sort(key=lambda x: -len(x[2]["lignes"]))
            v0, _, r0 = places[0]
        else:
            continue
        for v, cle, r in places:
            if r is r0:
                continue
            if v is v0 or slug(v["lieu"]["nom"]) in VILLES_A_PART or \
                    slug((v["lieu"].get("noms") or {}).get("en", "")) in VILLES_A_PART:
                continue
            fondre(r0["lignes"], r["lignes"])
            del v["reseaux"][cle]
            deplacees.append(f"{v['lieu']['nom']} → {v0['lieu']['nom']}")
            # Une ville qui n'a plus aucune ligne n'a pas de métro à elle : ses
            # chantiers sont ceux du métro qui l'a quittée (le prolongement de
            # la S2 de Nankin à Ma'anshan), et non son « premier métro ».
            if not v["reseaux"] and v["chantiers"]:
                v0["chantiers"] += v["chantiers"]
                v["chantiers"] = []
    def par_slug(nom):
        # Le fichier de la ville vient de son nom anglais ; le lieu
        # d'OpenStreetMap ne le porte pas toujours (« 新北市 »), d'où le
        # détour par tous ses noms.
        return next((v for v in villes.values()
                     if nom in {slug(n) for n in [v["lieu"]["nom"]] +
                                list((v["lieu"].get("noms") or {}).values())}), None)
    for depart, ref, arrivee in LIGNES_RENDUES:
        a, b = par_slug(depart), par_slug(arrivee)
        if not a or not b or not b["reseaux"]:
            continue
        for cle, r in list(a["reseaux"].items()):
            if ref in r["lignes"]:
                cible = max(b["reseaux"].values(), key=lambda x: len(x["lignes"]))
                fondre(cible["lignes"], {ref: r["lignes"].pop(ref)})
                deplacees.append(f"{ref} : {a['lieu']['nom']} → {b['lieu']['nom']}")
                if not r["lignes"]:
                    del a["reseaux"][cle]
                # Une ville vidée de ses lignes donne aussi ses chantiers :
                # le prolongement du tronçon de Yiwu vers Hengdian.
                if not a["reseaux"] and a["chantiers"]:
                    b["chantiers"] += a["chantiers"]
                    a["chantiers"] = []
    for cle in [c for c, v in villes.items() if not v["reseaux"] and not v["chantiers"]
                and not v.get("sans_trace")]:
        del villes[cle]
    if deplacees:
        dit(f"  {len(deplacees)} réseaux rendus à leur ville : " + ", ".join(deplacees))


def dates_des_stations_wikidata():
    """[(lon, lat, nom, date, précision)] des stations de métro de Wikidata
    qui ont une date d'ouverture officielle (P1619)."""
    lignes = sparql("""
SELECT ?s ?coord ?date ?precision ?nom WHERE {
  ?s wdt:P31 wd:Q928830 ; wdt:P625 ?coord ;
     p:P1619/psv:P1619 [ wikibase:timeValue ?date ; wikibase:timePrecision ?precision ] .
  OPTIONAL { ?s rdfs:label ?nom . FILTER(LANG(?nom) = "en") }
}""", "wd-stations-dates.json")
    sortie = []
    for b in lignes:
        m = re.match(r"Point\(([-\d.]+) ([-\d.]+)\)", b["coord"]["value"])
        if not m:
            continue
        sortie.append((float(m.group(1)), float(m.group(2)), b.get("nom", {}).get("value", ""),
                       b["date"]["value"][:10], int(b["precision"]["value"])))
    dit(f"  {len(sortie)} stations datées dans Wikidata")
    return sortie


def date_lisible(iso, precision):
    """« 2026-10-30 » (au jour), « 1896-12 » (au mois) ou « 1896 » (à l'an)."""
    if precision >= 11:
        return iso
    if precision == 10:
        return iso[:7]
    return iso[:4]


def nom_de_quai_retire(nom):
    """« Central, Platform 26 », « Gadigal 2 » -> « Central », « Gadigal »."""
    nom = re.sub(r",\s*(platform|quai|voie|track).*$", "", nom or "", flags=re.I)
    return re.sub(r"\s+\d+$", "", nom).strip()


class IndexDesStations:
    """Les stations datées de Wikidata, rangées par carré de ~1 km pour
    retrouver vite celles qui sont proches d'un point."""
    def __init__(self, stations):
        self.cases = {}
        for st in stations:
            self.cases.setdefault((round(st[0] * 100), round(st[1] * 100)), []).append(st)

    def proches(self, lon, lat):
        x, y = round(lon * 100), round(lat * 100)
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                yield from self.cases.get((x + i, y + j), ())


def dater_les_stations(slug_ville, stations, index, premier_metro):
    """Ajoute la date d'ouverture en 5e case de chaque station, ou None."""
    # 1. La liste de Wikipédia de la ville, si Antonin en a donné une.
    selon_wp = {}
    page = STATIONS_WIKIPEDIA.get(slug_ville)
    if page:
        entete, lignes = tableau_wikipedia(wikitexte(page), "opened")
        i_date = next((i for i, c in enumerate(entete) if c.startswith("opened")), None)
        for l in lignes:
            if i_date is None or len(l) <= i_date:
                continue
            m = re.search(r"(\d{1,2})\s+([A-Za-z]+)\s+(\d{4})", texte_brut(l[i_date]))
            if m and m.group(2).lower() in MOIS_ANGLAIS:
                iso = "%s-%02d-%02d" % (m.group(3), MOIS_ANGLAIS[m.group(2).lower()], int(m.group(1)))
                selon_wp[comparable(texte_brut(l[0]).rstrip("§*†‡ "))] = iso
        if not selon_wp:
            dit(f"  ! {page} : aucune date de station lue")
    for s in stations:
        if slug_ville in DATES_DES_STATIONS:
            s.append(DATES_DES_STATIONS[slug_ville])
            continue
        nom = comparable(nom_de_quai_retire(s[2]))
        date = selon_wp.get(nom) if nom else None
        if date is None:
            # 2. Wikidata : la station la plus proche, à moins de 300 m, et
            #    de même nom quand les deux sont en lettres latines.
            meilleur = None
            for lon, lat, nom_wd, iso, precision in index.proches(s[0], s[1]):
                d = distance_km((s[0], s[1]), (lon, lat)) * 1000
                if d > 300:
                    continue
                n_wd = comparable(nom_wd)
                if nom and n_wd and est_latin(s[2]) and est_latin(nom_wd):
                    if not (nom == n_wd or nom in n_wd or n_wd in nom) and d > 100:
                        continue
                if meilleur is None or d < meilleur[0]:
                    meilleur = (d, date_lisible(iso, precision))
            if meilleur:
                date = meilleur[1]
            # Plus ancienne que le premier métro : la date de la gare.
            if date and premier_metro and int(date[:4]) < premier_metro:
                date = None
        s.append(date)
    return sum(1 for s in stations if s[4])


def fabriquer(villes, etat_villes, etat_reseaux, metros_wikidata):
    """Écrit data/metro/monde.json et un fichier par ville."""
    pays_dessines = charger_pays()
    fiches, poids_total, sans_pays = [], 0, []
    # Il y a une Valencia en Espagne et une au Venezuela : sans cela, la
    # seconde écraserait le fichier de la première.
    slugs_pris = {}
    rendre_les_lignes_a_leur_ville(villes, metros_wikidata, etat_reseaux)

    for ville in villes.values():
        lieu = ville["lieu"]
        civil = etat_villes.get(lieu.get("qid"), {})
        noms = dict(lieu.get("noms") or {})
        noms.update(civil.get("noms") or {})
        noms.setdefault("en", lieu["nom"])
        # Kyiv et non Kiev (nom ukrainien, Antonin, 15/12/2026).
        if noms.get("en") in VILLES_RENOMMEES:
            noms.update(VILLES_RENOMMEES[noms["en"]])
        iso = pays_du_point(lieu["lon"], lieu["lat"], pays_dessines)
        if not iso:
            sans_pays.append(lieu["nom"])
            continue

        # --- les chantiers d'abord : ils servent à reconnaître, juste après,
        #     les « lignes » qui ne sont en fait que des chantiers.
        chantiers = []
        for m in ville["chantiers"]:
            t = arrondir(alleger(m["points"]))
            if len(t) > 1:
                chantiers.append({"couleur": m["couleur"], "nom": m["nom"], "t": t,
                                  "_rails": m.get("rails", True)})
        rails_en_travaux = [c["t"] for c in chantiers]
        km_chantier = km_des_chantiers(rails_en_travaux)

        # LE TRI DÉCISIF, ville par ville. À Tokyo, OpenStreetMap décrit
        # comme « route=subway » non seulement le métro, mais les vingt
        # services d'interconnexion des chemins de fer privés qui le
        # prolongent — Tokyu, Odakyu, Seibu, Tobu. Additionnés, ils donnaient
        # 1 194 km et 35 lignes pour un métro qui en compte 304 et 13.
        #
        # La règle : SI Wikidata reconnaît au moins un réseau de cette ville
        # comme un métro, alors seuls ceux-là comptent. Sinon on garde tout,
        # et c'est ce qui sauve Munich, Chicago, Vienne, Berlin, Milan et
        # Rome, dont l'étiquette « network » est celle d'une autorité de
        # transport que Wikidata ne range pas parmi les métros. Là où la
        # seconde source sait trancher on l'écoute ; là où elle ne sait pas,
        # on s'en remet au terrain.
        reseaux_de_la_ville = list(ville["reseaux"].values())
        # Ce que le tableau de Wikipédia compte comme métro compte aussi
        # (RESEAUX_WP) : le DLR, le Tōyō Rapid de Funabashi…
        reconnus = [r for r in reseaux_de_la_ville
                    if r["qid"] in metros_wikidata or r["etiquette"] in RESEAUX_WP]
        if reconnus:
            # Les lignes SANS étiquette de réseau ne doivent pas tomber avec
            # les autres : à Montréal, les lignes verte et jaune n'en portent
            # aucune, et la ville perdait la moitié de son métro. Quand la
            # ville n'a qu'un seul réseau reconnu, on les lui verse ; sinon on
            # les garde à part, faute de savoir à qui les donner.
            anonymes = [r for r in reseaux_de_la_ville
                        if not r["etiquette"] and r not in reconnus]
            vrais = [r for r in reconnus if r["qid"] in metros_wikidata] or reconnus
            if anonymes and len(vrais) == 1:
                for r in anonymes:
                    fondre(vrais[0]["lignes"], r["lignes"])
                anonymes = []
            reseaux_de_la_ville = reconnus + anonymes
        slug_ville = slug(noms.get("en") or lieu["nom"])
        if slug_ville in VILLES_STADTBAHN or (slug_ville, iso) in VILLES_STADTBAHN:
            continue
        reseaux_de_la_ville = reunir_les_reseaux(slug_ville, noms,
                                                 reseaux_de_la_ville, etat_reseaux)

        lignes, systemes = [], []
        for r in reseaux_de_la_ville:
            lignes_du_reseau, arrets_du_reseau = [], []
            for cle, l in r["lignes"].items():
                traces = [arrondir(alleger(b)) for b in l["bouts"].values()]
                traces = [t for t in traces if len(t) > 1]
                if not traces or pas_encore_ouverte(traces, rails_en_travaux):
                    continue
                # Un métro qui roule liste ses arrêts : 96 % des lignes en ont.
                # Les 4 % qui n'en ont pas portent des noms sans équivoque —
                # « Extensión Proyectada », « U2-Verlängerung (2028) »,
                # « Extensie M4 » : ce sont des projets dessinés d'avance.
                # Sans cette règle, Bogotá, Bagdad et Koweït apparaissaient
                # sur la carte avec un métro qu'ils n'ont pas.
                if not l["arrets"]:
                    continue
                couleur = max(l["couleurs"], key=l["couleurs"].get) if l["couleurs"] else None
                couleur = COULEURS_IMPOSEES.get((r["etiquette"], l["ref"]), couleur)
                nom = max(l["noms"], key=l["noms"].get) if l["noms"] else None
                nom = nom_propre_de_ligne(nom, l["ref"], r["etiquette"])
                arrets_du_reseau += l["arrets"]
                lignes_du_reseau.append({
                    "ref": l["ref"], "nom": nom, "reseau": r["etiquette"],
                    "couleur": couleur or COULEUR_INCONNUE,
                    "sansCouleur": 1 if not couleur else 0,
                    **({"express": 1} if l.get("express") else {}),
                    **({"o": ORDRE_DES_LIGNES[r["etiquette"]].index(l["ref"])}
                       if l["ref"] in ORDRE_DES_LIGNES.get(r["etiquette"], []) else {}),
                    "km": round(km_sans_voies_doubles(traces), 1), "t": traces,
                    "_arrets": l["quais"],
                    # Le réseau de la ligne : sa position dans « sys » de la
                    # fiche de la ville. Là où une ville a plusieurs réseaux
                    # (New York, Bangkok, Tokyo), la fiche range ses lignes
                    # réseau par réseau (choix d'Antonin, 15/12/2026).
                    "sys": len(systemes),
                })
            if not lignes_du_reseau:
                continue
            lignes += lignes_du_reseau
            civil_r = etat_reseaux.get(r["qid"], {})
            wp = r.get("_wp")
            # Sans nom Wikidata, le nom du tableau vaut mieux que l'étiquette
            # d'OpenStreetMap (« 宁波市 », « MVV », « ATAC »).
            # Une fiche Wikidata qui n'est pas celle d'un métro est celle d'une
            # autorité de transport (« Münchner Verkehrs- und Tarifverbund ») :
            # le nom du tableau, alors, vaut mieux.
            if civil_r.get("noms") and (r["qid"] in metros_wikidata or not wp):
                noms_r = civil_r["noms"]
            else:
                noms_r = {"en": wp["nom"]} if wp else {"en": r["etiquette"] or lieu["nom"]}
            systemes.append({
                "n": noms_r,
                "depuis": (wp or {}).get("ouverture") or civil_r.get("depuis"),
                "km": round(km_sans_voies_doubles(
                    [t for l in lignes_du_reseau for t in l["t"]]), 1),
                "st": compter_stations(arrets_du_reseau) or None,
                "vy": civil_r.get("vy"),
                "_qid": r["qid"], "_metro": r["qid"] in metros_wikidata,
                # Ses noms, pour le retrouver dans la liste des métros sans
                # conducteur.
                "_noms": [n for n in [(wp or {}).get("nom"), r["etiquette"]] +
                          list(noms_r.values()) if n],
            })
            if wp:
                systemes[-1]["ext"] = wp["extension"] or 0
        # Les corrections d'Antonin ont le dernier mot.
        correction = RESEAUX_CORRIGES.get(slug_ville)
        if correction and systemes:
            max(systemes, key=lambda x: x["km"] or 0).update(correction)

        # Une ville SANS métro n'entre en orange que sur des rails vraiment
        # balisés en travaux : un bout de « railway=subway » marqué aussi
        # « en construction » faisait apparaître Koweït (1,8 km), déjà écarté
        # une première fois pour un métro dessiné d'avance.
        if not lignes:
            chantiers = [c for c in chantiers if c["_rails"]]
            km_chantier = km_des_chantiers([c["t"] for c in chantiers])
        for c in chantiers:
            del c["_rails"]
        if not lignes and not chantiers and not ville.get("sans_trace"):
            continue
        lignes.sort(key=lambda x: (-x["km"], x["ref"] or ""))
        for c in chantiers:
            if c.get("nom") in CHANTIERS_A_PART_DANS_LA_VILLE.get(slug_ville, ()):
                c["_a_part"] = True
        colorier_les_chantiers(chantiers, lignes)
        for c in chantiers:
            c.pop("_a_part", None)
        raccords = []
        raccorder_tous_les_chantiers(chantiers, lignes, raccords)
        if raccords:
            RACCORDS_FAITS.append((slug_ville, raccords))
        if slug_ville in VILLES_OUVERTES_EN_PARTIE:
            stations_ouvertes = retirer_les_troncons_en_chantier(lignes, chantiers)
            if len(systemes) == 1:
                systemes[0]["km"] = round(km_sans_voies_doubles(
                    [t for l in lignes for t in l["t"]]), 1)
                systemes[0]["st"] = stations_ouvertes or None
        projets = projets_de_chantier(chantiers)
        chantiers = une_voie_par_chantier(chantiers)

        # La longueur d'une ville n'est PAS la somme de ses lignes : à New
        # York, vingt-huit services partagent les mêmes tunnels, et cette
        # somme donnait 900 km pour un métro qui en mesure 380. On remesure
        # l'union des voies, ce que publient les exploitants.
        km_ville = round(km_sans_voies_doubles([t for l in lignes for t in l["t"]]), 1)
        stations = compter_stations(
            [a for r in reseaux_de_la_ville
             for l in r["lignes"].values() for a in l["arrets"]])
        if slug_ville in VILLES_OUVERTES_EN_PARTIE:
            stations = stations_ouvertes
        depuis = [s["depuis"] for s in systemes if s["depuis"]]
        voyageurs = [s["vy"] for s in systemes if s["vy"]]

        s = slug_ville
        if s in slugs_pris:
            s = f"{s}-{iso.lower()}"
            while s in slugs_pris:
                s += "-2"
        slugs_pris[s] = True
        stations_ville = stations_de(lignes)
        # L'année corrigée à la main d'abord : à Chicago, la source disait
        # 1947 et effaçait la date de toutes les stations plus anciennes.
        dater_les_stations(s, stations_ville, INDEX_DES_DATES,
                           min(depuis) if depuis else None)
        marquer_les_lignes_automatiques(s, lignes, systemes)
        for l in lignes:
            del l["_arrets"]
        futures = stations_en_chantier(chantiers, stations_ville, INDEX_DES_GARES)
        poids_total += ecrire(os.path.join(SORTIE, "villes", s + ".json"),
                              {"s": s, "lignes": lignes, "chantiers": chantiers,
                               "projets": projets,
                               "stations": stations_ville,
                               # Les stations en construction : [lon, lat,
                               # nom, position de leur ligne dans projets].
                               "futures": futures})

        # Les chantiers d'une ville qui n'a pas encore de métro : c'est son
        # premier, et la carte l'annonce en orange.
        futur = []
        if not lignes:
            vus = set()
            for c in chantiers:
                if c["nom"] and c["nom"] not in vus:
                    vus.add(c["nom"])
                    futur.append({"n": {"en": c["nom"]}, "debut": None, "prevu": None})
            if noms.get("en") in PREMIERS_METROS_NOMMES:
                nom_futur, prevu = PREMIERS_METROS_NOMMES[noms["en"]]
                futur = [{"n": nom_futur, "debut": None, "prevu": prevu}]
            if ville.get("sans_trace"):
                nom_futur, prevu = ville["sans_trace"]
                futur = [{"n": nom_futur, "debut": None, "prevu": prevu}]

        fiches.append({
            "s": s, "iso": iso,
            "lon": round(lieu["lon"], 4), "lat": round(lieu["lat"], 4),
            "n": noms,
            "km": km_ville or None,
            "st": stations or None,
            "vy": round(sum(voyageurs), 1) if voyageurs else None,
            "depuis": min(depuis) if depuis else None,
            "lg": len(lignes) or None,
            "kmc": round(km_chantier, 1) or None,
            "enService": 1 if lignes else 0,
            "sys": [{k: s2[k] for k in ("n", "depuis", "km", "st", "ext") if k in s2}
                    for s2 in systemes],
            "futur": futur,
            # Pour le logo (voir logos_des_villes) : effacé avant l'écriture.
            "_logos": {"ville": lieu.get("qid"),
                       "reseaux": [(s2["_qid"], s2["_metro"]) for s2 in
                                   sorted(systemes, key=lambda x: -(x["km"] or 0))
                                   if s2["_qid"]]},
        })


    if sans_pays:
        dit(f"  {len(sans_pays)} villes hors de tout pays du fond de carte, "
            f"écartées : {', '.join(sorted(sans_pays)[:8])}")

    # --- le classement par pays, additionné depuis les villes.
    #     Plus de tableau recopié : ce qui est écrit ici est la somme de ce
    #     qui est dessiné sur la carte, et ne peut donc pas le contredire.
    pays = {}
    for f in fiches:
        p = pays.setdefault(f["iso"], {"iso": f["iso"], "sys": 0, "km": 0.0, "lg": 0,
                                       "st": 0, "depuis": None, "kmc": 0.0, "villes": []})
        p["sys"] += len(f["sys"])
        p["km"] += f["km"] or 0
        p["lg"] += f["lg"] or 0
        p["st"] += f["st"] or 0
        p["kmc"] += f["kmc"] or 0
        if f["depuis"]:
            p["depuis"] = min(p["depuis"] or 9999, f["depuis"])
        if f["enService"]:
            p["villes"].append(f["s"])
    for p in pays.values():
        p["km"] = round(p["km"], 1) or None
        p["kmc"] = round(p["kmc"], 1) or None
    classement = sorted(pays.values(), key=lambda p: (-p["sys"], -(p["km"] or 0)))

    logos_des_villes(fiches)

    # Les noms d'avant de trois villes indiennes, que Wikidata garde en
    # français : Mumbai, Chennai et Kolkata (Antonin, 16/12/2026), dans le nom
    # de la ville comme dans celui de ses métros.
    for f in fiches:
        for s2 in f["sys"]:
            cle = s2["n"].get("en")
            if cle in DATES_DES_RESEAUX:
                s2["depuis"], s2["ext"] = DATES_DES_RESEAUX[cle]
            s2["n"].update(NOMS_DES_RESEAUX.get(cle, {}))
        for n in [f["n"]] + [s2["n"] for s2 in f["sys"]] + [x["n"] for x in f["futur"]]:
            if n.get("fr"):
                for ancien, nouveau in TOPONYMES_FR.items():
                    n["fr"] = re.sub(r"\b%s\b" % ancien, nouveau, n["fr"])

    monde = {
        "maj": time.strftime("%Y-%m-%d"),
        "pays": classement,
        "villes": sorted(fiches, key=lambda f: -(f["km"] or 0)),
    }
    poids_index = ecrire(os.path.join(SORTIE, "monde.json"), monde)

    # Les villes d'une fabrication précédente qui n'apparaissent plus doivent
    # partir : un nom de fichier change dès qu'une ville est renommée, et la
    # carte irait chercher un tracé que le classement ne mentionne plus.
    ecrits = {f["s"] + ".json" for f in fiches}
    dossier = os.path.join(SORTIE, "villes")
    orphelins = [n for n in os.listdir(dossier)
                 if n.endswith(".json") and n not in ecrits]
    for n in orphelins:
        os.remove(os.path.join(dossier, n))
    if orphelins:
        dit(f"  {len(orphelins)} fichiers de villes d'une fabrication "
            f"précédente, effacés")

    dit(f"  chantiers reliés à leur terminus : "
        f"{sum(len(r) for _, r in RACCORDS_FAITS)} dans {len(RACCORDS_FAITS)} villes")
    for v, r in RACCORDS_FAITS:
        dit(f"    raccord {v} : " + " ; ".join(f"{x[0]} {x[1]} m" for x in r))
    dit(f"  {len(fiches)} villes · {sum(len(f['sys']) for f in fiches)} réseaux · "
        f"{sum(f['lg'] or 0 for f in fiches)} lignes · "
        f"{sum(f['st'] or 0 for f in fiches)} stations")
    dit(f"  data/metro/monde.json : {poids_index // 1024} Ko ; "
        f"les {len(fiches)} fichiers de ville : {poids_total // 1024} Ko en tout")
    return monde


# --- Le logo de chaque métro ------------------------------------------------

# Choix d'Antonin (14 décembre 2026) : sur la carte, chaque ville est marquée
# par le LOGO OFFICIEL de son métro, à la place des ronds bleus et orange.
# Wikidata dit quel est ce logo (une image de Wikimedia Commons) ; Commons
# nous la donne déjà réduite, en PNG. Une ville dont on ne connaît pas le
# logo garde un petit « M » dessiné par la carte elle-même.
LOGOS = os.path.join(SORTIE, "logos")
# 96 pixels : la carte les affiche autour de 22, deux fois plus sur un écran
# Retina ; c'est aussi une des tailles que Wikimedia fabrique d'avance.
LARGEUR_LOGO = 96
# Les images qui ne sont pas des logos : photos de tickets, de jetons…
# Les métros que Wikidata connaît, avec leur logo, mais sans les relier ni
# au réseau d'OpenStreetMap ni à la ville : on fait le lien à la main.
#   nom du fichier de la ville -> identifiant Wikidata du métro
METROS_CHOISIS = {
    "lille": "Q610729",   # métro de Lille Métropole (OSM dit « Ilévia »)
    "brussels": "Q506298",  # métro de Bruxelles (OSM pointait vers « IBXL »)
    # Ici OpenStreetMap ne nomme que l'autorité de transport (relevé le
    # 14 décembre 2026) : on préfère le logo du métro lui-même.
    "stockholm": "Q272926", "oslo": "Q24492", "sofia": "Q234707",
    "amsterdam": "Q260870", "rotterdam": "Q691704", "frankfurt": "Q164050",
    "dusseldorf": "Q661002", "essen": "Q203252", "bochum": "Q526306",
    "bielefeld": "Q574488",
}
# Les logos choisis à la main sur Wikimedia Commons, pour les villes dont
# Wikidata ne donne aucun logo (relevé le 15/12/2026, demande d'Antonin).
# Seulement des fichiers LIBRES de Commons : les logos de l'encadré de
# Wikipédia en anglais sont presque tous « non libres », hébergés là au seul
# titre d'une exception que Wikipédia s'accorde, et ne peuvent pas être
# repris sur le site. Ville (slug) -> nom du fichier sur Commons.
LOGOS_CHOISIS = {
    "glasgow": "Glasgow Subway.svg",
    "lagos": "Lagos_Metro_logo.svg",            # celui de l'autorité, LAMATA
    "copenhagen": "Copenhagen Metro Logo.svg",
    "miami": "Logo Miami-Dade Metrorail.svg",
    "monterrey": "Metrorrey logo 2007 relanzado oficialmente.svg",
    "bursa": "BursaRay logo.svg",
    "izmir": "Metro_İzmir_logo.svg",
    "guadalajara": "SITEUR Logo.png",
    "algiers": "Société d'Exploitation De Métro d'Alger logo.png",  # l'exploitant
    "san-juan": "Logo of Tren Urbano de San Juan.svg",
    "ankara": "Ankara Metro logo.svg",
    "nanchang": "Nanchang_Metro_Logo_Horizontal.png",
    # Celui de l'autorité, GCRTA (domaine public) : la ligne rouge n'a pas de
    # logo à elle, et OpenStreetMap ne la relie à aucune fiche Wikidata
    # (Antonin, 15/12/2026).
    "cleveland": "Cleveland RTA logo.svg",
    # Le logo de Skyline n'est pas libre (Wikipédia anglais, « fair use ») :
    # celui de HART, l'organisme qui l'a construit, est dans le domaine
    # public (Antonin, 15/12/2026).
    "honolulu": "Hart-wordmark.svg",
}
# Les villes qui gardent le « M » même si Wikidata leur donne un logo :
# le métro d'Abidjan n'a pas encore de logo officiel (Antonin, 15/12/2026).
SANS_LOGO = {"abidjan"}
PAS_UN_LOGO = re.compile(r"\.(jpe?g)$|ticket|token", re.I)


def logos_selon_wikidata(qids):
    """Pour chaque réseau : son pictogramme (P8972) et son logo (P154)."""
    liste = sorted(qids)
    trouve = {}
    for i in range(0, len(liste), 150):
        valeurs = " ".join("wd:" + q for q in liste[i:i + 150])
        for l in sparql("""
SELECT ?sys ?logo ?petit ?exploitant WHERE { VALUES ?sys { %s }
  OPTIONAL { ?sys wdt:P154 ?logo } OPTIONAL { ?sys wdt:P8972 ?petit }
  OPTIONAL { ?sys wdt:P137 ?op . ?op wdt:P154 ?exploitant } }
""" % valeurs, f"wd-logos-{i // 150}.json"):
            q = qid_de(val(l, "sys"))
            f = trouve.setdefault(q, {"petit": [], "logo": [], "exploitant": []})
            for clef in ("petit", "logo", "exploitant"):
                if val(l, clef) and val(l, clef) not in f[clef]:
                    f[clef].append(val(l, clef))
    return trouve


def metros_des_villes():
    """Les métros que Wikidata place DANS une ville (P131), avec leur logo.
    Sert quand OpenStreetMap ne nomme que l'autorité de transport (MVV à
    Munich, Ruter à Oslo) ou ne relie le réseau à rien."""
    par_ville = {}
    for l in sparql("""
SELECT ?sys ?ville ?logo ?petit ?exploitant WHERE {
  ?sys wdt:P31/wdt:P279* wd:Q5503 ; wdt:P131 ?ville .
  OPTIONAL { ?sys wdt:P154 ?logo } OPTIONAL { ?sys wdt:P8972 ?petit }
  OPTIONAL { ?sys wdt:P137 ?op . ?op wdt:P154 ?exploitant }
  FILTER(BOUND(?logo) || BOUND(?petit) || BOUND(?exploitant)) }
""", "wd-logos-villes.json"):
        f = par_ville.setdefault(qid_de(val(l, "ville")), {}).setdefault(
            qid_de(val(l, "sys")), {"petit": [], "logo": [], "exploitant": []})
        for clef in ("petit", "logo", "exploitant"):
            if val(l, clef) and val(l, clef) not in f[clef]:
                f[clef].append(val(l, clef))
    return par_ville


def image_du_reseau(f):
    """Le pictogramme d'abord (« M » de Paris, losange de Tokyo Metro) : le
    logo complet, avec le nom écrit en entier, serait illisible en petit.
    En dernier recours, le logo de l'exploitant (P137) : la compagnie du
    métro de Wuhan a un logo, le métro lui-même n'en a pas dans Wikidata."""
    for adresse in sorted(f["petit"]) + sorted(f["logo"]) + sorted(f["exploitant"]):
        nom = urllib.parse.unquote(adresse.rsplit("/", 1)[1])
        if not PAS_UN_LOGO.search(nom) and "white" not in nom.lower():
            return nom
    return None


def telecharger_un_logo(nom_fichier, chemin):
    if os.path.exists(chemin):
        return "deja"
    url = ("https://commons.wikimedia.org/wiki/Special:FilePath/"
           + urllib.parse.quote(nom_fichier) + "?width=%d" % LARGEUR_LOGO)
    try:
        req = urllib.request.Request(url, headers=EN_TETES)
        with urllib.request.urlopen(req, timeout=60) as r:
            corps = r.read()
    except Exception:
        return "echec"
    # Seulement une vraie image PNG, JPEG ou GIF, et pas trop lourde.
    if not (corps[:8] == b"\x89PNG\r\n\x1a\n" or corps[:3] == b"\xff\xd8\xff"
            or corps[:4] == b"GIF8") or len(corps) > 150000:
        return "echec"
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin, "wb") as f:
        f.write(corps)
    time.sleep(0.5)       # Wikimedia limite les robots pressés
    return "neuf"


def logos_des_villes(fiches):
    """Ajoute à chaque fiche de ville la clef « logo » (un identifiant
    Wikidata, nom du fichier data/metro/logos/Q….png), quand on la connaît.

    L'ordre de préférence : le plus long réseau de la ville que Wikidata
    range parmi les métros ; sinon un métro que Wikidata place dans cette
    ville ; sinon le réseau d'OpenStreetMap, même s'il n'est qu'une autorité
    de transport (son logo vaut mieux que rien)."""
    dit("→ Wikidata et Wikimedia Commons : le logo de chaque métro")
    qids = {q for f in fiches for q, _ in f["_logos"]["reseaux"]}
    qids |= set(METROS_CHOISIS.values())
    images = logos_selon_wikidata(qids)
    dans_la_ville = metros_des_villes()
    bilan = {"deja": 0, "neuf": 0, "echec": 0}
    sans = 0
    for f in fiches:
        info = f.pop("_logos")
        # Un métro pas encore ouvert n'a que le « M » orange, même si son
        # logo existe déjà (Alexandrie ; Antonin, 15/12/2026).
        if not f["enService"]:
            continue
        if f["s"] in SANS_LOGO:
            sans += 1
            continue
        if f["s"] in LOGOS_CHOISIS:
            cle = "c-" + f["s"]
            r = telecharger_un_logo(LOGOS_CHOISIS[f["s"]], os.path.join(LOGOS, cle + ".png"))
            bilan[r] += 1
            if r != "echec":
                f["logo"] = cle
                continue
        candidats = [METROS_CHOISIS[f["s"]]] if f["s"] in METROS_CHOISIS else []
        candidats += [q for q, metro in info["reseaux"] if metro]
        candidats += sorted(dans_la_ville.get(info["ville"], {}))
        candidats += [q for q, metro in info["reseaux"] if not metro]
        for q in candidats:
            image = image_du_reseau(images.get(q)
                                    or dans_la_ville.get(info["ville"], {}).get(q)
                                    or {"petit": [], "logo": [], "exploitant": []})
            if not image:
                continue
            r = telecharger_un_logo(image, os.path.join(LOGOS, q + ".png"))
            bilan[r] += 1
            if r != "echec":
                f["logo"] = q
                break
        else:
            sans += 1
    # Les logos qui ne servent plus (un réseau a changé d'identifiant).
    gardes = {f["logo"] + ".png" for f in fiches if f.get("logo")}
    if os.path.isdir(LOGOS):
        for n in os.listdir(LOGOS):
            if n.endswith(".png") and n not in gardes:
                os.remove(os.path.join(LOGOS, n))
    dit(f"  {len(fiches) - sans} villes avec un logo ({bilan['neuf']} téléchargés, "
        f"{bilan['deja']} déjà là, {bilan['echec']} introuvables) ; "
        f"{sans} gardent le « M » de la carte")


def fabriquer_apercu():
    """Écrit data/metro/apercu.json à partir des fichiers de ville déjà écrits."""
    dossier = os.path.join(SORTIE, "villes")
    lignes = []
    for nom in sorted(os.listdir(dossier)):
        if not nom.endswith(".json"):
            continue
        with open(os.path.join(dossier, nom), encoding="utf-8") as f:
            ville = json.load(f)
        for l in ville.get("lignes", []):
            for chemin in enchainer(l.get("t") or []):
                p = arrondir(alleger(chemin, APERCU_TOLERANCE_M), APERCU_DECIMALES)
                p = sans_doublons(p)
                if len(p) > 1:
                    # Le nom de fichier de la ville voyage avec le tracé : c'est
                    # ce qui permet d'ouvrir la bonne fiche quand on clique sur
                    # une ligne de loin, avant que le tracé détaillé soit là.
                    lignes.append([l["couleur"], p, ville["s"]])
    poids = ecrire(os.path.join(SORTIE, "apercu.json"), {"l": lignes})
    dit(f"  data/metro/apercu.json : {len(lignes)} tracés, {poids // 1024} Ko")
    return poids



# --- Le déroulé ------------------------------------------------------------

if __name__ == "__main__":
    os.makedirs(CACHE, exist_ok=True)

    # Raccourci : refaire seulement l'aperçu du monde, sans rien retélécharger.
    if "--apercu" in sys.argv:
        dit("→ Aperçu du monde, à partir des fichiers de ville déjà écrits")
        fabriquer_apercu()
        sys.exit(0)

    dit("→ OpenStreetMap : tous les métros du monde, en six pavés")
    moissonner()
    moissonner_chantiers()
    relations, voies = lire_moisson()
    dit(f"  {len(relations)} lignes et {len(voies)} tronçons en construction")

    dit("→ OpenStreetMap : les stations en construction")
    moissonner_gares_en_chantier()
    INDEX_DES_GARES = IndexDesGares(lire_gares_en_chantier())

    dit("→ OpenStreetMap : le nom des stations")
    NOMS_DES_ARRETS.update(moissonner_arrets(relations))

    dit("→ Wikidata : qu'est-ce qui est un métro ?")
    metros = metros_selon_wikidata()
    dit(f"  {len(metros)} métros reconnus")

    dit("→ Rangement : les relations en réseaux, puis en lignes")
    reseaux = reseaux_du_monde(relations, metros)
    chantiers = lire_chantiers(voies + moissonner_chantiers_choisis())
    dit(f"  {len(reseaux)} réseaux · {len(chantiers)} chantiers")

    dit("→ OpenStreetMap : le nom de la ville la plus proche de chaque réseau")
    lieux = villes_proches([r["centre"] for r in reseaux]
                           + [centre([m["centre"] for m in g]) for g in chantiers])
    connus = {l.get("qid") for l in lieux}
    lieux += [l for l in LIEUX_AJOUTES if l["qid"] not in connus]
    dit(f"  {len(lieux)} villes candidates")

    villes = assembler(reseaux, chantiers, lieux)
    # Les premiers métros en construction sans aucun tracé : la ville seule.
    for l in lieux:
        if l.get("qid") in PREMIERS_METROS_SANS_TRACE:
            villes.setdefault(cle_de_ville(l), {
                "cle": cle_de_ville(l), "lieu": l, "reseaux": {}, "chantiers": [],
            })["sans_trace"] = PREMIERS_METROS_SANS_TRACE[l["qid"]]

    dit("→ Wikipédia et Wikidata : dernière extension, ouverture des stations")
    EXTENSIONS_WP[:] = extensions_selon_wikipedia()
    AUTOMATIQUES_WP[:] = lignes_automatiques_selon_wikipedia()
    dit(f"  {len(AUTOMATIQUES_WP)} lignes sans conducteur dans « List of driverless train systems »")
    dit(f"  {len(EXTENSIONS_WP)} métros dans « List of metro systems »")
    INDEX_DES_DATES = IndexDesStations(dates_des_stations_wikidata())

    dit("→ Wikidata : les noms en treize langues, le pays, l'ouverture")
    etat_villes = etat_civil_des_villes(
        {v["lieu"]["qid"] for v in villes.values() if v["lieu"].get("qid")})
    etat_reseaux = etat_civil_des_reseaux(
        {r["qid"] for v in villes.values()
         for r in v["reseaux"].values() if r["qid"]})
    dit(f"  {len(etat_villes)} villes et {len(etat_reseaux)} réseaux renseignés")

    dit("→ Écriture de data/metro/")
    fabriquer(villes, etat_villes, etat_reseaux, metros)
    hors = [a for a in AUTOMATIQUES_WP if not a.get("_vue")]
    dit(f"  lignes sans conducteur : {len(AUTOMATIQUES_WP) - len(hors)} reliées à un réseau "
        f"de la carte, {len(hors)} sans réseau (navettes d'aéroport, monorails…)")
    for n in NON_RELIEES:
        dit(f"  ! ligne sans conducteur non retrouvée — {n}")
    for a in hors:
        dit(f"  · hors carte — {a['systeme']} / {a['ligne']}")

    dit("→ Aperçu du monde entier, pour l'arrivée sur la carte")
    fabriquer_apercu()
    dit("✓ Terminé.")
