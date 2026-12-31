#!/usr/bin/env python3
"""
LES STARBUCKS DU MONDE (carte Restauration)
===========================================

Demande d'Antonin (30/12/2026), à partir de https://www.starbucks.com/store-locator.
Même principe que scripts/build_mcdonalds.py, dont ce script reprend les outils.

SOURCES
  - All The Places (licence CC0) : relevé hebdomadaire des sites officiels de
    Starbucks. Relevé du 26/12/2026, sauf : Canada, complété par juillet 2026
    (celui de décembre oublie 350 cafés, surtout en Ontario) ; Inde, juillet
    2026 (vide depuis) ; Brésil, décembre 2025 (positions absentes depuis) ;
  - starbucks.co.kr, lu directement : la Corée du Sud ;
  - restauration-starbucks-complements.json : 438 cafés lus sur
    starbucks.com/store-locator autour de grandes villes (Mexico, Manille,
    Jakarta…). ATTENTION : ce site a ensuite refusé nos demandes (erreur 403),
    trop nombreuses. Ne pas recommencer, ne pas contourner ;
  - OpenStreetMap (ODbL) : les pays sans relevé (Mexique, Philippines,
    Malaisie, Indonésie, Vietnam…), incomplets, et de quoi compléter les fiches ;
  - GeoNames (CC BY 4.0) : le nom des villes ; Natural Earth : les pays.

Chine : les positions officielles sont dans le système chinois « GCJ-02 »,
décalé d'environ 500 m ; elles sont converties (voir depuis_gcj).

LAISSÉS DE CÔTÉ : Russie (Starbucks est parti), et les faux Starbucks
d'OpenStreetMap (Iran, Syrie, Nigeria, Tanzanie).

ÉCRIT data/restauration/starbucks.json (les points) et
data/restauration/starbucks/<pays>-<n>.json (les fiches, par paquets de 400).

Relancer : python3 scripts/build_starbucks.py, puis build_restauration.py et
build_pages.py. (--telecharger reprend OpenStreetMap et la Corée ; pour un
relevé All The Places plus récent, changer RELEVE et vider .cache-starbucks/atp.)
"""

import collections
import json
import math
import os
import re
import shutil
import sys
import urllib.parse
import urllib.request

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import build_mcdonalds as m  # noqa: E402

CACHE = os.path.join(ICI, ".cache-starbucks")
PAQUET = 400
RELEVE = "2026-12-26-13-32-33"
ATP = "https://alltheplaces-data.openaddresses.io/runs/%s/output/starbucks_%s.geojson"
RELEVES = {s: (s, RELEVE) for s in "ae ar_cl au ca cn eu hk_mo jp mena pe sg th tw us za".split()}
RELEVES.update({"ca_juillet": ("ca", "2026-07-04-13-32-25"), "in": ("in", "2026-07-04-13-32-25"),
                "br_2025": ("br", "2025-12-06-13-33-06")})
OVERPASS = "https://overpass-api.de/api/interpreter"
REQUETE = ('[out:json][timeout:250][maxsize:1073741824];(nwr["brand:wikidata"="Q37158"];'
           'nwr["brand:wikidata"="Q71150001"];);out center tags;')
COREE = "https://www.starbucks.co.kr/store/getStore.do"
FAUX = {None, "RUS", "BLR", "IRN", "SYR", "TZA", "NGA"}
# La page à ouvrir quand un café n'a pas la sienne.
SITES = {"KOR": "https://www.starbucks.co.kr/store/store_map.do", "CHN": "https://www.starbucks.com.cn/",
         "TWN": "https://www.starbucks.com.tw/stores/storesearch.jspx", "THA": "https://www.starbucks.co.th/en/find-a-store",
         "HKG": "https://www.starbucks.com.hk/en/find-a-store", "MAC": "https://www.starbucks.com.hk/en/find-a-store",
         "SGP": "https://www.starbucks.com.sg/", "IND": "https://www.starbucks.in/", "MEX": "https://www.starbucks.com.mx/stores",
         "BRA": "https://starbucks.com.br/lojas", "NZL": "https://www.starbucks.co.nz/store-locations",
         "URY": "https://www.starbucks.com.uy/stores"}
# Positions fausses sur le site officiel, corrigées à la main (numéro du café -> lon, lat).
CORRIGES = {
    "22033-217150": (1.8123018, 50.9351832),  # Coquelles, donnée par Antonin (31/12/2026)
    "17990-180284": (3.2178147, 51.1971112),  # gare de Bruges, d'après OpenStreetMap (31/12/2026)
}
# Et celles vérifiées le 31/12/2026 : même adresse (ou même numéro de café) dans
# OpenStreetMap, à plus de 250 m, et place confirmée par une autre source
# (commerces à la même adresse, adresses officielles des États-Unis et d'Argentine).
# Chacune ne sert que si le site donne encore la même position fausse.
with open(os.path.join(ICI, "restauration-starbucks-corrections.json"), encoding="utf-8") as _f:
    VERIFIEES = {(c["pays"], c["adresse"]): c for c in json.load(_f)}
TERRITOIRES = {"GLP", "MTQ", "GUF", "REU", "MCO", "JEY", "GGY", "IMN", "PRI", "GUM", "VIR", "MNP", "GIB", "HKG", "MAC"}
JOURS = {"Mo": 0, "Tu": 1, "We": 2, "Th": 3, "Fr": 4, "Sa": 5, "Su": 6}


def bonne_url(u):
    u = m.propre(u).split(";")[0]
    d = urllib.parse.urlparse(u).netloc.lower()
    return u if u.startswith("http") and "starbucks" in d and not re.search(r"\.(ru|by|su)$", d) else ""


m.bonne_url = bonne_url      # fiche() garde les liens de Starbucks, pas de McDonald's


# --- 1. Télécharger ---------------------------------------------------------

def telecharger(adresse, fichier, donnees=None, refaire=False):
    chemin = os.path.join(CACHE, fichier)
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    if os.path.exists(chemin) and not (refaire and "--telecharger" in sys.argv):
        return
    print("Téléchargement :", fichier)
    r = urllib.request.Request(adresse, donnees, {"User-Agent": "map-data-script"})
    with urllib.request.urlopen(r, timeout=300) as f, open(chemin + ".tmp", "wb") as s:
        shutil.copyfileobj(f, s)
    os.replace(chemin + ".tmp", chemin)


def tout_telecharger():
    for f in ("ne.json", "cities1000.zip"):           # les mêmes que pour McDonald's
        m.telecharger(m.AUTRES[f], f)
    for nom, (robot, releve) in RELEVES.items():
        telecharger(ATP % (releve, robot), "atp/starbucks_%s.geojson" % nom)
    telecharger(OVERPASS, "osm.json", urllib.parse.urlencode({"data": REQUETE}).encode(), True)
    for i in range(1, 18):                            # les 17 provinces de Corée
        telecharger(COREE, "coree-%02d.json" % i, urllib.parse.urlencode({
            "in_biz_cds": 0, "in_scodes": 0, "ins_lat": 37.56682, "ins_lng": 126.97865, "p_sido_cd": "%02d" % i,
            "in_distance": 0, "isError": "true", "searchType": "C", "all_store": 0, "iend": 2000,
            "whcroad_yn": 0, "P90": 0, "new_bool": 0}).encode(), True)


def lire(fichier):
    with open(os.path.join(CACHE, fichier), encoding="utf-8") as f:
        return json.load(f)


# --- 2. Lire chaque source --------------------------------------------------

def depuis_gcj(lon, lat):
    """Du système chinois GCJ-02 au GPS ordinaire (formule publique, à 5 m près)."""
    x, y, r = lon - 105, lat - 35, math.radians
    s = (20 * math.sin(6 * r(x * 180)) + 20 * math.sin(2 * r(x * 180))) * 2 / 3
    dlat = (-100 + 2 * x + 3 * y + 0.2 * y * y + 0.1 * x * y + 0.2 * math.sqrt(abs(x)) + s
            + (20 * math.sin(r(y * 180)) + 40 * math.sin(r(y * 60))) * 2 / 3
            + (160 * math.sin(r(y * 15)) + 320 * math.sin(r(y * 6))) * 2 / 3)
    dlon = (300 + x + 2 * y + 0.1 * x * x + 0.1 * x * y + 0.1 * math.sqrt(abs(x)) + s
            + (20 * math.sin(r(x * 180)) + 40 * math.sin(r(x * 60))) * 2 / 3
            + (150 * math.sin(r(x * 15)) + 300 * math.sin(r(x * 6))) * 2 / 3)
    e2, k = 0.00669342162296594323, 1 - 0.00669342162296594323 * math.sin(r(lat)) ** 2
    dlat = dlat * 180 / (6378245 * (1 - e2) / (k * math.sqrt(k)) * math.pi)
    dlon = dlon * 180 / (6378245 / math.sqrt(k) * math.cos(r(lat)) * math.pi)
    return lon - dlon, lat - dlat


def pays_du_point(pays, p, annonce):
    """Le pays annoncé par le site officiel, si le point y tombe ou en est tout
    près (Natural Earth est grossier aux frontières). Sinon, position fausse."""
    iso = pays.trouver(*p)
    if not annonce or iso == annonce or iso in TERRITOIRES:
        return iso
    for i in range(8):
        a = i * math.pi / 4
        if pays.trouver(p[0] + 0.03 * math.cos(a) / math.cos(math.radians(p[1])), p[1] + 0.03 * math.sin(a)) == annonce:
            return annonce
    return None


def all_the_places(pays):
    par_pays, ecartes = collections.defaultdict(dict), collections.Counter()
    for nom in RELEVES:
        ici = collections.defaultdict(dict)
        for x in lire("atp/starbucks_%s.geojson" % nom)["features"]:
            t, g = x["properties"], x.get("geometry")
            if not g:
                ecartes[nom] += 1
                continue
            p = tuple(g["coordinates"][:2])
            if t.get("addr:country") == "CN":
                p = depuis_gcj(*p)
            iso = pays_du_point(pays, p, pays.iso2.get(t.get("addr:country")))
            if iso in FAUX:
                ecartes[nom] += 1
                continue
            if iso == "FRA":                          # « 6000 nice » -> « 06000 Nice »
                t = dict(t, **{"addr:postcode": m.propre(t.get("addr:postcode")).zfill(5)})
                if m.propre(t.get("addr:city")).islower():
                    t["addr:city"] = t["addr:city"].title()
            f = dict(m.fiche(t, iso), p=p)
            branche = m.propre(t.get("branch:en") or t.get("branch"))
            if branche in ("Starbucks", "ستاربكس"):
                branche = ""
            f["ville"] = m.sans_majuscules(m.propre(t.get("addr:city:en"))) or f["ville"]
            if iso == "CHN":                          # « Xishui, Huanggang City Store »
                branche = re.sub(r"(, [\w' ]+ City)? Store$", "", branche)
                f["adresse"] = m.propre(t.get("addr:full")).split(", ")
                f["adresse"] = max(f["adresse"], key=len)
            if iso == "JPN":
                # « Chuo-ku Osaka » -> Osaka ; les arrondissements de Tokyo -> Tokyo
                f["ville"] = re.sub(r"^.+-ku (?=\w)", "", f["ville"])
                if f["ville"].endswith("-ku"):
                    f["ville"] = m.propre(t.get("addr:state:en")) or f["ville"]
                f["url"] = f["url"] or bonne_url(t.get("@source_uri"))
                f["url"] = f["url"] if "/detail-" in f["url"] else ""
            if iso == "THA":
                f["ville"], f["adresse"] = m.propre(t.get("addr:state")) or f["ville"], ""
            if iso == "BRA":
                f["ville"] = f["ville"].split(",")[0]
                branche = m.propre(t.get("name"))
            if iso not in ("USA", "CAN", "PRI") and branche:
                f["rue"] = branche
            ici[iso][t["ref"]] = f
        # Canada : les deux relevés s'ajoutent. Ailleurs, le plus complet.
        for iso, liste in ici.items():
            if iso == "CAN" and nom.startswith("ca"):
                par_pays[iso] = dict(liste, **par_pays[iso])
            elif len(liste) > len(par_pays[iso]):
                par_pays[iso] = liste
    print("Sans position ou position fausse :", dict(ecartes))
    return {iso: list(l.values()) for iso, l in par_pays.items()}


def coree():
    liste = []
    for i in range(1, 18):
        for r in lire("coree-%02d.json" % i)["list"]:
            liste.append(m.officiel("KOR", (float(r["lot"]), float(r["lat"])), r["s_name"],
                                    r["doro_address"] or r["addr"], r["tel"], None, SITES["KOR"]))
    return liste


def heure(t):
    """« 7:30 PM » -> « 19:30 »."""
    h, mn, ap = re.fullmatch(r"(\d+):(\d\d) ([AP])M", t).groups()
    return "%02d:%s" % (int(h) % 12 + (12 if ap == "P" else 0), mn)


def complements(pays):
    liste = collections.defaultdict(list)
    with open(os.path.join(ICI, "restauration-starbucks-complements.json"), encoding="utf-8") as f:
        for r in json.load(f):
            iso, semaine = pays.iso2[r["pays"]], [[] for _ in range(7)]
            for j, h in r["h"]:
                if h.lower() == "open 24 hours":
                    semaine[JOURS[j]] = [("00:00", "24:00")]
                elif " to " in h:
                    semaine[JOURS[j]] = [tuple(heure(x) for x in h.split(" to "))]
            # Le site efface les lettres accentuées : illisible en vietnamien.
            adresse = "" if iso == "VNM" else r["adresse"]
            liste[iso].append(m.officiel(iso, tuple(r["p"]), r["nom"], adresse, r["tel"], m.grouper(semaine), ""))
    return liste


def osm(pays):
    par_pays = collections.defaultdict(list)
    for x in lire("osm.json")["elements"]:
        t, c = x["tags"], x.get("center") or x
        if "lon" not in c or not re.search("cafe|restaurant|fast_food", t.get("amenity", "")) or "disused" in t["amenity"]:
            continue
        p = (c["lon"], c["lat"])
        iso = pays.trouver(*p)
        if iso not in FAUX:
            par_pays[iso].append(dict(m.fiche(t, iso), p=p))
    return par_pays


# --- 3. Réunir et écrire ----------------------------------------------------

def reunir(officiels, partiels, o):
    """Un relevé officiel complet suffit ; OpenStreetMap ne fait qu'en remplir
    les fiches. Sinon, OpenStreetMap et ce qu'on a lu près des grandes villes."""
    if officiels:
        maries, seuls, _ = m.marier(officiels, o)
        return "site officiel", maries + seuls
    maries, seuls, autres = m.marier(partiels, o)
    g = m.Grille(maries + autres)
    return ("OpenStreetMap" + (" et starbucks.com" if partiels else ""),
            maries + autres + [r for r in seuls if not g.voisins(r["p"], 150)])


def main():
    tout_telecharger()
    pays = m.Pays()
    a, o, c = all_the_places(pays), osm(pays), complements(pays)
    a["KOR"] = coree()
    c.pop("BRA", None)
    villes = m.Villes(pays)
    dossier = os.path.join(m.SORTIE, "starbucks")
    shutil.rmtree(dossier, ignore_errors=True)
    os.makedirs(dossier)
    noms, rang, points, total, deplaces = [], {}, {}, 0, []
    print("%-4s %7s %7s %7s  %s" % ("pays", "relevé", "OSM", "carte", "source"))
    for iso in sorted(set(a) | set(o) | set(c)):
        source, liste = reunir(m.sans_doubles(a.get(iso, []), 15), c.get(iso, []), m.sans_doubles(o.get(iso, []), 15))
        print("%-4s %7d %7d %7d  %s" % (iso, len(a.get(iso, [])), len(o.get(iso, [])), len(liste), source))
        for r in liste:
            for numero, p in CORRIGES.items():
                if "/%s/" % numero in r["url"]:
                    r["p"] = p
            v = VERIFIEES.get((iso, r["adresse"]))
            if v and m.distance(r["p"], v["faux"]) < 50:
                r["p"] = tuple(v["juste"])
                deplaces.append(v["adresse"])
            r["v"] = villes.nom(r)
            if iso in ("FRA", "MCO"):                 # la même page, en français
                r["url"] = r["url"].replace("starbucks.co.uk/", "starbucks.fr/")
            if not r["url"] or len(r["url"]) > 200:
                r["url"] = SITES.get(iso) or "https://www.starbucks.com/store-locator?map=%.5f,%.5f,16z" % (r["p"][1], r["p"][0])
        liste.sort(key=lambda r: (m.sans_accents(r["v"][0]), r["rue"]))
        points[iso] = []
        for r in liste:
            if r["v"] not in rang:
                rang[r["v"]] = len(noms)
                noms.append(r["v"][0] if r["v"][0] == r["v"][1] else list(r["v"]))
            rue = r["rue"] if len(r["rue"]) <= 48 else r["rue"][:46].rsplit(" ", 1)[0] + "…"
            points[iso].append([round(r["p"][0], 5), round(r["p"][1], 5), rang[r["v"]], rue])
        for k in range(0, len(liste), PAQUET):
            m.ecrire(os.path.join(dossier, "%s-%d.json" % (iso, k // PAQUET)),
                     [[r["adresse"], r["tel"], r["h"] or 0, r["url"]] for r in liste[k:k + PAQUET]])
        total += len(liste)
    m.ecrire(os.path.join(m.SORTIE, "starbucks.json"),
             {"paquet": PAQUET, "pays": m.PAYS_EN_PLUS, "villes": noms, "points": points})
    print("%d positions corrigées sur %d vérifiées" % (len(deplaces), len(VERIFIEES)))
    print("%d Starbucks dans %d pays et territoires" % (total, len(points)))


if __name__ == "__main__":
    main()
