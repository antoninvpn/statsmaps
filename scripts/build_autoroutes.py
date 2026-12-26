#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_autoroutes.py — prépare la carte des autoroutes du monde.

Ce que fait ce script, en une phrase :
il demande à OpenStreetMap toutes les autoroutes du monde, les mesure pays par
pays, et range de quoi les dessiner dans data/autoroutes/.

À lancer :  python3 scripts/build_autoroutes.py
Aucune installation nécessaire (bibliothèque standard de Python uniquement).

  ── Les choix d'Antonin (22/12/2026) ─────────────────────────────────────

  · Une « autoroute », c'est ce qu'OpenStreetMap appelle highway=motorway
    (A6, Autobahn, Interstate…) et RIEN d'autre : ni les bretelles
    (motorway_link), ni les voies express à 2×2 voies (trunk), dont la
    définition change d'un pays à l'autre.
  · Trois couleurs sur la carte : VERT gratuit, JAUNE à péage, ROUGE en
    construction (highway=construction + construction=motorway).
  · Quatre façons de classer les pays : km, km par million d'habitants,
    part à péage, km en construction.
  · La fiche d'un pays montre ses chiffres, pas la liste de ses autoroutes.

  ── Comment on mesure ─────────────────────────────────────────────────────

  Une autoroute a deux chaussées, une dans chaque sens, et OpenStreetMap
  dessine presque toujours les deux (chacune « oneway=yes »). Additionner
  tout compterait chaque kilomètre deux fois : une chaussée à sens unique
  compte donc pour MOITIÉ. Dans OpenStreetMap, une autoroute est à sens unique
  sauf mention contraire (oneway=no).

  « À péage » = toll=yes (ou toll:motorcar=yes) dans OpenStreetMap. Les
  vignettes (Suisse, Autriche, Tchéquie…) sont rarement notées ainsi.

  Le pays de chaque tronçon se lit par croisement géométrique avec
  data/pays.json (son point du milieu), comme pour les métros : Hong Kong et
  Macao comptent avec la Chine.

Le premier lancement est long (une à deux heures : le monde est demandé par
carrés de 10 degrés, poliment, l'un après l'autre). Tout est gardé dans
scripts/.cache-autoroutes/ : les fois suivantes, il repart de là.
Pour tout retélécharger : --neuf
"""

import json
import math
import os
import sys
import time
import urllib.parse
import urllib.request
from datetime import date

# --- Où l'on prend les données -------------------------------------------

# Le serveur d'OpenStreetMap France d'abord, l'allemand en secours (les mêmes
# que pour les métros). Jamais de serveur russe.
OVERPASS = [
    "https://overpass.openstreetmap.fr/api/interpreter",
    "https://overpass-api.de/api/interpreter",
]

DOSSIER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".cache-autoroutes")
SORTIE = os.path.join(DOSSIER, "data", "autoroutes")

EN_TETES = {"User-Agent": "StatsMaps/1.0 (+https://statsmaps.com)"}

# La taille des carrés demandés à OpenStreetMap, en degrés. Un carré trop
# chargé (Allemagne, Japon) est recoupé en quatre tout seul.
PAS_TELECHARGEMENT = 10

# La taille des fichiers de détail que la carte télécharge, en degrés.
PAS = 5

# Les fichiers de détail : un par carré de 5 degrés, téléchargé par la carte
# seulement quand on s'approche. Les points y sont arrondis au dix-millième
# de degré (une dizaine de mètres) et les lignes droites allégées.
PRECISION_DETAIL = 1e-4
TOLERANCE_DETAIL = 1.2e-4  # en degrés, ~13 m

# L'aperçu du monde, chargé au démarrage : chaque tronçon est « aimanté » sur
# une grille de 0,02 degré (environ 2 km). Les deux chaussées d'une autoroute
# tombent alors dans les mêmes cases et ne font plus qu'un trait, et le
# fichier reste léger. À l'écran, 2 km font moins d'un pixel jusqu'au zoom 6.
GRILLE_APERCU = 0.02
# Les points de l'aperçu sont écrits au millième de degré (~100 m), et les
# lignes droites allégées à ~250 m près.
UNITE_APERCU = 0.001
TOLERANCE_APERCU = 0.0025

# Les trois états d'un tronçon, dans les fichiers produits.
GRATUIT, PEAGE, CHANTIER, PROJET = 0, 1, 2, 3

# Les autoroutes PROJETÉES (highway=proposed + proposed=motorway), ajoutées
# à la demande d'Antonin le 22/12/2026. Bien plus rares : on les demande par
# carrés de 30 degrés, dans un cache à part (fichiers p_…).
PAS_PROJETS = 30

RATTACHES = {"HKG": "CHN", "MAC": "CHN", "PRI": "USA", "ABW": "NLD"}

# Monaco n'a pas d'autoroute : l'A8 et le tunnel de l'A500 passent juste
# au-dessus, en France, mais le contour simplifié de Monaco dans pays.json
# déborde sur eux (remarque d'Antonin, 22/12/2026).
# Même chose pour le Liechtenstein : ses 16 km étaient l'A13 suisse, qui
# longe le Rhin côté suisse (remarque d'Antonin, 22/12/2026).
PAYS_RENDUS = {"MCO": "FRA", "LIE": "CHE"}

# Les tronçons qu'OpenStreetMap classe « motorway » par erreur, écartés à
# la main (numéro de « way » OSM). À revoir à chaque mise à jour.
TRONCONS_ECARTES = {
    1595225917,  # « Communirt By Pass Road », Sierra Leone : une route
                 # ordinaire ; le pays n'a pas d'autoroute (22/12/2026)
}


# --- Petits outils --------------------------------------------------------

def dit(*a):
    print(*a, flush=True)


def demander_overpass(requete):
    """Envoie une requête à Overpass ; essaie le serveur suivant en cas d'échec.

    Renvoie le JSON, ou lève une erreur si aucun serveur n'a pu répondre en
    entier (Overpass signale un dépassement de temps ou de mémoire par une
    « remark » au milieu d'une réponse incomplète : on la refuse)."""
    derniere = None
    for serveur in OVERPASS:
        for essai in range(2):
            try:
                corps = urllib.parse.urlencode({"data": requete}).encode()
                req = urllib.request.Request(serveur, data=corps, headers=EN_TETES)
                with urllib.request.urlopen(req, timeout=1000) as r:
                    d = json.loads(r.read().decode("utf-8"))
                remarque = d.get("remark") or ""
                if "error" in remarque.lower():
                    raise RuntimeError(remarque[:200])
                return d
            except urllib.error.HTTPError as e:
                derniere = e
                # 429 / 504 : serveur occupé, on patiente avant de réessayer.
                attente = 60 if e.code in (429, 503, 504) else 15
                dit(f"    … {serveur.split('/')[2]} : HTTP {e.code} ; pause {attente} s")
                time.sleep(attente)
            except Exception as e:
                derniere = e
                dit(f"    … {serveur.split('/')[2]} : {type(e).__name__} {str(e)[:120]}")
                time.sleep(20)
    raise RuntimeError(f"aucun serveur Overpass : {derniere}")


# --- Les pays -------------------------------------------------------------

def charger_pays():
    """Les 202 pays du site, leurs contours et leur cadre."""
    with open(os.path.join(DOSSIER, "data", "pays.json"), encoding="utf-8") as f:
        d = json.load(f)
    pays = []
    for f2 in d["features"]:
        g = f2["geometry"]
        anneaux = ([g["coordinates"][0]] if g["type"] == "Polygon"
                   else [p[0] for p in g["coordinates"]])
        xs = [x for a in anneaux for x, _ in a]
        ys = [y for a in anneaux for _, y in a]
        pays.append({"iso": f2["properties"]["iso"],
                     "cadre": [min(xs), min(ys), max(xs), max(ys)],
                     "anneaux": anneaux})
    return pays


def dans_l_anneau(lon, lat, anneau):
    """Le point est-il dans ce contour ? (lancer de rayon)"""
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
    """Le code ISO du pays qui contient ce point, ou du plus proche (à
    moins de ~50 km : les contours du site sont simplifiés, et un pont ou
    une côte peut en dépasser de quelques centaines de mètres)."""
    candidats = [p for p in pays
                 if p["cadre"][0] - 0.5 <= lon <= p["cadre"][2] + 0.5
                 and p["cadre"][1] - 0.5 <= lat <= p["cadre"][3] + 0.5]
    # Les plus petits d'abord : un pays enclavé est dessiné DANS son voisin.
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
    return RATTACHES.get(meilleur, meilleur) if plus_court < 0.25 else None


def population():
    """La population de chaque pays (millions), dernière année réelle du FMI."""
    with open(os.path.join(DOSSIER, "data", "population.json"), encoding="utf-8") as f:
        d = json.load(f)
    an = str(d["derniere_annee_reelle"])
    pop = {}
    for iso, valeurs in d["valeurs"].items():
        v = valeurs.get(an)
        if v is None:
            # La dernière année connue, pour un pays en retard.
            connues = [k for k, x in valeurs.items() if x is not None and k <= an]
            v = valeurs[max(connues)] if connues else None
        if v:
            iso = RATTACHES.get(iso, iso)
            pop[iso] = pop.get(iso, 0) + v
    return pop


# --- Étape 1 : télécharger les autoroutes, carré par carré ----------------

def carres_a_demander(pays, P=PAS_TELECHARGEMENT):
    """Les carrés qui touchent au moins un pays du site."""
    carres = set()
    # Contour par contour, et non le cadre du pays entier : celui des Fidji
    # ou de la Russie, à cheval sur le 180e méridien, ferait le tour du monde.
    for anneau in (a for p in pays for a in p["anneaux"]):
        x0, x1 = min(x for x, _ in anneau), max(x for x, _ in anneau)
        y0, y1 = min(y for _, y in anneau), max(y for _, y in anneau)
        for i in range(int(math.floor(x0 / P)), int(math.floor(x1 / P)) + 1):
            for j in range(int(math.floor(y0 / P)), int(math.floor(y1 / P)) + 1):
                if j * P < -60:      # l'Antarctique
                    continue
                if i * P >= 180:     # au-delà du 180e méridien : c'est -180
                    continue
                carres.add((j * P, i * P))
    return sorted(carres)


def nom_du_carre(sud, ouest, taille, famille="c"):
    return f"{famille}_{sud:g}_{ouest:g}_{taille:g}.json"


def un_carre(sud, ouest, taille, famille="c"):
    """Les autoroutes d'un carré, depuis le cache ou depuis Overpass.

    Rangées sous une forme réduite : [id, état, sens unique, ref, nom,
    [lon, lat, lon, lat…] en cent-millièmes de degré]."""
    chemin = os.path.join(CACHE, nom_du_carre(sud, ouest, taille, famille))
    if os.path.exists(chemin) and "--neuf" not in sys.argv:
        with open(chemin, encoding="utf-8") as f:
            return json.load(f)
    nord, est = sud + taille, ouest + taille
    cadre = f"({sud},{ouest},{nord},{est})"
    if famille == "p":
        requete = ("[out:json][timeout:900][maxsize:2000000000];"
                   f'way["highway"="proposed"]["proposed"="motorway"]{cadre};'
                   "out tags geom qt;")
    else:
        requete = ("[out:json][timeout:900][maxsize:2000000000];("
                   f'way["highway"="motorway"]{cadre};'
                   f'way["highway"="construction"]["construction"="motorway"]{cadre};'
                   ");out tags geom qt;")
    try:
        d = demander_overpass(requete)
    except Exception as e:
        if taille <= 0.625:
            raise
        dit(f"  carré {sud},{ouest} ({taille}°) trop lourd : recoupé en quatre ({e})")
        moitie = taille / 2
        tout, morceaux = [], []
        for ds in (0, moitie):
            for do in (0, moitie):
                tout += un_carre(sud + ds, ouest + do, moitie, famille)
                morceaux.append(os.path.join(CACHE, nom_du_carre(sud + ds, ouest + do, moitie, famille)))
        # Les quatre morceaux réunis sous le nom du grand carré, pour ne pas
        # le redemander la prochaine fois.
        with open(chemin, "w", encoding="utf-8") as f:
            json.dump(tout, f, separators=(",", ":"), ensure_ascii=False)
        for m in morceaux:
            if os.path.exists(m):
                os.remove(m)
        return tout
    reduit = []
    for e in d.get("elements", []):
        geo = e.get("geometry") or []
        if len(geo) < 2:
            continue
        tags = e.get("tags", {})
        if tags.get("highway") in ("construction", "proposed"):
            etat = CHANTIER if tags.get("highway") == "construction" else PROJET
            sens_unique = 1 if tags.get("oneway") in ("yes", "-1", "1", "true") else 0
        else:
            peage = tags.get("toll") == "yes" or tags.get("toll:motorcar") == "yes"
            etat = PEAGE if peage else GRATUIT
            # Une autoroute est à sens unique sauf mention contraire.
            sens_unique = 0 if tags.get("oneway") in ("no", "0", "false") else 1
        coords = []
        for p in geo:
            coords += [round(p["lon"] * 1e5), round(p["lat"] * 1e5)]
        reduit.append([e["id"], etat, sens_unique, tags.get("ref", ""),
                       tags.get("name", ""), coords])
    os.makedirs(CACHE, exist_ok=True)
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(reduit, f, separators=(",", ":"), ensure_ascii=False)
    time.sleep(2)  # poliment
    return reduit


def tout_telecharger(pays, famille="c"):
    taille = PAS_PROJETS if famille == "p" else PAS_TELECHARGEMENT
    carres = carres_a_demander(pays, taille)
    quoi = "autoroutes projetées" if famille == "p" else "autoroutes"
    dit(f"{len(carres)} carrés de {taille}° à demander à OpenStreetMap ({quoi})")
    troncons = {}
    for n, (sud, ouest) in enumerate(carres, 1):
        deja = os.path.exists(os.path.join(CACHE, nom_du_carre(sud, ouest, taille, famille)))
        t0 = time.time()
        liste = un_carre(sud, ouest, taille, famille)
        for w in liste:
            troncons[w[0]] = w
        if not deja:
            dit(f"  [{n}/{len(carres)}] {sud},{ouest} : {len(liste)} tronçons"
                f" ({time.time() - t0:.0f} s) — total {len(troncons)}")
    return list(troncons.values())


# --- Étape 2 : mesurer ------------------------------------------------------

def km_entre(lon1, lat1, lon2, lat2):
    r = 6371.0088
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(min(1, math.sqrt(a)))


def longueur(coords):
    return sum(km_entre(coords[i] / 1e5, coords[i + 1] / 1e5,
                        coords[i + 2] / 1e5, coords[i + 3] / 1e5)
               for i in range(0, len(coords) - 2, 2))


def mesurer(troncons, pays, pop):
    """Les kilomètres de chaque pays : total, à péage, en construction."""
    memo = {}
    chiffres = {}
    for w in troncons:
        _, etat, sens_unique, _, _, c = w
        milieu = (len(c) // 4) * 2
        lon, lat = c[milieu] / 1e5, c[milieu + 1] / 1e5
        cle = (round(lon, 2), round(lat, 2))
        if cle not in memo:
            memo[cle] = pays_du_point(lon, lat, pays)
        iso = PAYS_RENDUS.get(memo[cle], memo[cle])
        if not iso:
            continue
        km = longueur(c) * (0.5 if sens_unique else 1)
        p = chiffres.setdefault(iso, {"km": 0, "kmp": 0, "kmc": 0, "kmj": 0})
        if etat == CHANTIER:
            p["kmc"] += km
        elif etat == PROJET:
            p["kmj"] += km
        else:
            p["km"] += km
            if etat == PEAGE:
                p["kmp"] += km
    liste = []
    for iso, p in chiffres.items():
        km, kmp, kmc = round(p["km"]), round(p["kmp"]), round(p["kmc"])
        kmj = round(p["kmj"])
        if km < 1 and kmc < 1 and kmj < 1:
            continue
        ligne = {"iso": iso, "km": km}
        if kmp:
            ligne["kmp"] = kmp
            # Une décimale sous 1 % : le seul tunnel payant de la Belgique
            # (Liefkenshoek) ou des Pays-Bas (Blankenburg) fait 0,2 %, et
            # non 0 % (remarque d'Antonin, 22/12/2026).
            part = 100 * p["kmp"] / p["km"] if p["km"] else 0
            ligne["pp"] = round(part, 1) if part < 1 else round(part)
        if kmc:
            ligne["kmc"] = kmc
        if kmj:
            ligne["kmj"] = kmj
        if pop.get(iso) and km:
            # Kilomètres par million d'habitants, une décimale sous 10.
            v = p["km"] / pop[iso]
            ligne["kmh"] = round(v, 1) if v < 10 else round(v)
        liste.append(ligne)
    liste.sort(key=lambda x: -x["km"])
    return liste


# --- Étape 3 : les fichiers de dessin -------------------------------------

def simplifier(points, tolerance):
    """Douglas-Peucker : retire les points qui ne changent presque rien à la
    forme du trait (sur une autoroute droite, presque tous)."""
    if len(points) < 3:
        return points
    garde = [False] * len(points)
    garde[0] = garde[-1] = True
    pile = [(0, len(points) - 1)]
    while pile:
        a, b = pile.pop()
        ax, ay = points[a]
        bx, by = points[b]
        dx, dy = bx - ax, by - ay
        n2 = dx * dx + dy * dy
        pire, ip = -1, -1
        for i in range(a + 1, b):
            px, py = points[i]
            if n2 == 0:
                d = (px - ax) ** 2 + (py - ay) ** 2
            else:
                t = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / n2))
                d = (px - ax - t * dx) ** 2 + (py - ay - t * dy) ** 2
            if d > pire:
                pire, ip = d, i
        if pire > tolerance * tolerance:
            garde[ip] = True
            pile.append((a, ip))
            pile.append((ip, b))
    return [p for p, g in zip(points, garde) if g]


def en_deltas(points):
    """[x0, y0, dx1, dy1, …] : des petits nombres, donc un fichier léger."""
    sortie = [points[0][0], points[0][1]]
    for i in range(1, len(points)):
        sortie += [points[i][0] - points[i - 1][0], points[i][1] - points[i - 1][1]]
    return sortie


def fichiers_de_detail(troncons):
    """Un fichier par carré de 5 degrés, avec tous ses tronçons allégés."""
    dossier = os.path.join(SORTIE, "d")
    os.makedirs(dossier, exist_ok=True)
    for vieux in os.listdir(dossier):
        os.remove(os.path.join(dossier, vieux))
    par_carre = {}
    q = PRECISION_DETAIL
    for _, etat, _, ref, _, c in troncons:
        pts = [(c[i] / 1e5, c[i + 1] / 1e5) for i in range(0, len(c), 2)]
        pts = simplifier(pts, TOLERANCE_DETAIL)
        entiers = []
        for x, y in pts:
            e = (round(x / q), round(y / q))
            if not entiers or entiers[-1] != e:
                entiers.append(e)
        if len(entiers) < 2:
            continue
        mx = (min(x for x, _ in pts) + max(x for x, _ in pts)) / 2
        my = (min(y for _, y in pts) + max(y for _, y in pts)) / 2
        cle = f"{int(math.floor(my / PAS)) * PAS}_{int(math.floor(mx / PAS)) * PAS}"
        par_carre.setdefault(cle, []).append([etat, ref[:40]] + en_deltas(entiers))
    poids = 0
    for cle, lignes in par_carre.items():
        chemin = os.path.join(dossier, cle + ".json")
        with open(chemin, "w", encoding="utf-8") as f:
            json.dump({"q": q, "l": lignes}, f, separators=(",", ":"), ensure_ascii=False)
        poids += os.path.getsize(chemin)
    dit(f"  détail : {len(par_carre)} fichiers, {poids / 1e6:.1f} Mo en tout")
    return sorted(par_carre)


def apercu(troncons):
    """L'aperçu du monde : les tronçons aimantés sur une grille de 2 km,
    les deux chaussées fondues en un seul trait, les traits enchaînés."""
    g = GRILLE_APERCU
    # Pour chaque arête entre deux cases, l'état qui l'emporte : une
    # autoroute ouverte passe avant un chantier, le péage avant le gratuit
    # (un péage se voit mieux qu'une barrière ouverte quelques cases).
    priorite = {PROJET: -1, CHANTIER: 0, GRATUIT: 1, PEAGE: 2}
    aretes = {}
    # Chaque case retient aussi la position MOYENNE des points de route qui y
    # tombent : le trait passera par là, et non par le centre de la case.
    # Sans cela, une autoroute en biais dessinait des marches d'escalier
    # (remarque d'Antonin, 22/12/2026).
    sommes = {}
    for _, etat, _, _, _, c in troncons:
        cases = []
        for i in range(0, len(c), 2):
            x, y = c[i] / 1e5, c[i + 1] / 1e5
            k = (round(x / g), round(y / g))
            m = sommes.get(k)
            if m is None:
                sommes[k] = [x, y, 1]
            else:
                m[0] += x
                m[1] += y
                m[2] += 1
            if not cases or cases[-1] != k:
                cases.append(k)
        for a, b in zip(cases, cases[1:]):
            cle = (a, b) if a < b else (b, a)
            if cle not in aretes or priorite[etat] > priorite[aretes[cle]]:
                aretes[cle] = etat
    # Enchaîner les arêtes de même état en longs traits.
    voisins = {}
    for (a, b), etat in aretes.items():
        voisins.setdefault((a, etat), []).append(b)
        voisins.setdefault((b, etat), []).append(a)
    vues = set()
    traits = []

    def marcher(depart, suivant, etat):
        trait = [depart, suivant]
        vues.add((min(depart, suivant), max(depart, suivant)))
        while True:
            ici = trait[-1]
            libres = [v for v in voisins.get((ici, etat), [])
                      if (min(ici, v), max(ici, v)) not in vues]
            if len(voisins.get((ici, etat), [])) != 2 or not libres:
                return trait
            v = libres[0]
            vues.add((min(ici, v), max(ici, v)))
            trait.append(v)

    # D'abord depuis les bouts et les carrefours, puis les boucles restantes.
    for (case, etat), vs in voisins.items():
        if len(vs) != 2:
            for v in vs:
                if (min(case, v), max(case, v)) not in vues:
                    traits.append((etat, marcher(case, v, etat)))
    for (case, etat), vs in voisins.items():
        for v in vs:
            if (min(case, v), max(case, v)) not in vues:
                traits.append((etat, marcher(case, v, etat)))
    lignes = []
    nb_points = 0
    u = UNITE_APERCU
    for etat, trait in traits:
        vrais = []
        for k in trait:
            sx, sy, n = sommes[k]
            vrais.append((sx / n, sy / n))
        vrais = simplifier(vrais, TOLERANCE_APERCU)
        entiers = []
        for x, y in vrais:
            e = (round(x / u), round(y / u))
            if not entiers or entiers[-1] != e:
                entiers.append(e)
        if len(entiers) < 2:
            continue
        nb_points += len(entiers)
        lignes.append([etat] + en_deltas(entiers))
    chemin = os.path.join(SORTIE, "apercu.json")
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump({"g": u, "l": lignes}, f, separators=(",", ":"))
    dit(f"  aperçu : {len(lignes)} traits, {nb_points} points, "
        f"{os.path.getsize(chemin) / 1e6:.1f} Mo")


# --- Démarrage ------------------------------------------------------------

def main():
    pays = charger_pays()
    troncons = tout_telecharger(pays)
    dit(f"{len(troncons)} tronçons d'autoroute dans le monde")
    projets = tout_telecharger(pays, "p")
    dit(f"{len(projets)} tronçons d'autoroute projetée")
    troncons += projets
    troncons = [w for w in troncons if w[0] not in TRONCONS_ECARTES]
    if "--telecharger" in sys.argv:
        return
    os.makedirs(SORTIE, exist_ok=True)
    dit("Mesure pays par pays…")
    liste = mesurer(troncons, pays, population())
    dit("Fichiers de dessin…")
    carres = fichiers_de_detail(troncons)
    apercu(troncons)
    monde = {
        "maj": date.today().isoformat(),
        "pas": PAS,
        "carres": carres,
        "pays": liste,
    }
    with open(os.path.join(SORTIE, "monde.json"), "w", encoding="utf-8") as f:
        json.dump(monde, f, separators=(",", ":"), ensure_ascii=False)
    total = sum(p["km"] for p in liste)
    dit(f"Fini : {len(liste)} pays, {total:,} km d'autoroutes.".replace(",", " "))
    for p in liste[:15]:
        dit(f"  {p['iso']}  {p['km']:>7} km  péage {p.get('pp', 0):>3} %  "
            f"chantier {p.get('kmc', 0):>5} km  {p.get('kmh', '—')} km/M hab.")


if __name__ == "__main__":
    main()
