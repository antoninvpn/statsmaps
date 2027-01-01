#!/usr/bin/env python3
"""
LES KFC DU MONDE (carte Restauration)
=====================================

Demande d'Antonin (01/01/2027), à partir de la liste Wikipédia « List of
countries with KFC franchises » et de https://global.kfc.com/company.
Même principe que build_starbucks.py ; les outils viennent de build_mcdonalds.py.

SOURCES
  - All The Places (licence CC0), relevé du 26/12/2026 des sites officiels de KFC
    de 26 pays (ROBOTS) ; France, Nouvelle-Zélande, Indonésie : voir ANCIENS : adresse, téléphone, horaires, page ;
  - Ukraine : restauration-kfc-ukraine.json, les 76 restaurants affichés le
    01/01/2027 par https://order.kfc.ua/kfcukraine/store-locator (lien donné par
    Antonin), relevés à la main dans le navigateur ;
  - OpenStreetMap (ODbL) : les autres pays, et de quoi compléter les fiches ;
  - Overture Maps (base libre, relevé du 16/12/2026), lu une fois pour les pays
    sans relevé officiel : restauration-kfc-overture.json. Un KFC d'Overture
    n'est ajouté que s'il est assez sûr (SUR), loin de tous les autres, et tant
    que le pays ne dépasse pas le nombre attendu (ATTENDU) ;
  - GeoNames (CC BY 4.0) : le nom des villes ; Natural Earth : les pays.
  ATTENDU : Wikipédia, le 01/01/2027.

  Overture est trié : le nom doit commencer par KFC, les bureaux, glaciers et
  annonces d'emploi sont enlevés. Pas pris pour la Chine (positions décalées de
  plusieurs centaines de mètres) ni la Turquie (restaurants d'avant 2025).

INCOMPLET : la Chine surtout (12 600 KFC, personne n'en publie la liste libre).
Les pays où il manque beaucoup de restaurants sont signalés à l'écran.

LAISSÉS DE CÔTÉ
  - Russie : KFC est parti, ses restaurants s'appellent Rostic's ;
  - Porto Rico : les 83 KFC ont fermé le 02/11/2026 (contrat rompu par Yum!) ;
    à remettre s'ils rouvrent ;
  - faux KFC, sans accord de la marque : Libye (Libya Herald), Iran, Syrie,
    Afghanistan, Congo ;
  - Turquie : tous fermés en janvier 2025, retour le 19/11/2025 : seulement les
    points d'OpenStreetMap modifiés depuis ;
  - les restaurants d'essai des sites officiels (« Test Store », ESSAIS) ;
  - États-Unis : les restaurants que le site officiel donne comme fermés.

ÉCRIT data/restauration/kfc.json (les points) et
data/restauration/kfc/<pays>-<n>.json (les fiches, par paquets de 400).

Relancer : python3 scripts/build_kfc.py, puis build_restauration.py et
build_pages.py. (--telecharger reprend OpenStreetMap ; pour un relevé All The
Places plus récent, changer RELEVE et vider .cache-kfc/atp.)
"""

import collections
import json
import os
import re
import shutil
import sys
import urllib.parse

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import build_mcdonalds as m  # noqa: E402
import build_starbucks as s  # noqa: E402

s.CACHE = os.path.join(ICI, ".cache-kfc")
RELEVE = "2026-12-26-13-32-33"
ATP = "https://alltheplaces-data.openaddresses.io/runs/%s/output/kfc_%s.geojson"
ROBOTS = "at au ca cz de es fr gb gr hk hr hu id in it jp my nl nz ph pl rs sg th us za".split()
# Le relevé du 26 décembre est incomplet (France : 326 au lieu de 415), vide
# (Nouvelle-Zélande) ou sans positions (Indonésie) : on prend le dernier bon.
ANCIENS = {"fr": "2026-12-19-13-33-01", "nz": "2026-12-05-13-32-33", "id": "2026-07-04-13-32-25"}
# Le relevé du 26 décembre donne les horaires de la semaine de Noël : les horaires
# viennent de relevés d'une semaine ordinaire.
NORMALES = ("2026-12-12-13-32-53", "2026-12-05-13-32-33")
REQUETE = '[out:json][timeout:170][maxsize:1073741824];nwr["brand:wikidata"="Q524757"];out center meta;'
FAUX = {None, "RUS", "PRI", "LBY", "IRN", "SYR", "AFG", "COD"}
RETOUR_TURQUIE = "2025-11-19"
SUR = 0.6
# Pays sans relevé officiel : le nombre de KFC d'après Wikipédia.
ATTENDU = {
    "DZA": 5, "AGO": 9, "BWA": 16, "EGY": 164, "SWZ": 10, "GAB": 5, "GHA": 34, "CIV": 6, "KEN": 39, "LSO": 8,
    "MDG": 3, "MWI": 3, "MUS": 22, "MAR": 39, "MOZ": 12, "NAM": 22, "NGA": 24, "REU": 5, "RWA": 1, "SEN": 3,
    "SDN": 8, "TZA": 9, "TUN": 11, "UGA": 23, "ZMB": 7, "ZWE": 10, "AZE": 31, "BHR": 24, "BGD": 47, "BRN": 17,
    "CHN": 12600, "KHM": 13, "IRQ": 20, "ISR": 19, "JOR": 27, "KAZ": 70, "KWT": 66, "KGZ": 20,
    "LBN": 23, "MAC": 5, "MDV": 1, "MNG": 12, "MMR": 36, "NPL": 32, "OMN": 36, "PAK": 152, "PSX": 15, "QAT": 39,
    "SAU": 220, "KOR": 190, "LKA": 62, "TWN": 153, "TJK": 9, "ARE": 151, "UZB": 27, "VNM": 136, "YEM": 1,
    "ATG": 3, "ARG": 45, "ABW": 4, "BHS": 13, "BRB": 12, "BOL": 3, "BRA": 60, "CYM": 3, "CHL": 97, "COL": 79,
    "CRI": 43, "CUW": 7, "DMA": 1, "DOM": 27, "ECU": 180, "SLV": 7, "GUF": 4, "GRD": 4, "GLP": 5, "GTM": 7,
    "GUY": 5, "HND": 15, "JAM": 42, "MTQ": 1, "NIC": 4, "PAN": 44, "PRY": 3, "PER": 140, "KNA": 1, "LCA": 4,
    "SXM": 4, "VCT": 2, "SUR": 6, "TTO": 60, "VIR": 5, "URY": 7, "VEN": 25, "ALB": 11, "ARM": 14, "BLR": 91,
    "BEL": 21, "BIH": 6, "BGR": 40, "CYP": 26, "DNK": 1, "EST": 10, "FIN": 8, "GEO": 20, "ISL": 8, "IRL": 35,
    "KOS": 13, "LVA": 9, "LTU": 12, "LUX": 2, "MLT": 4, "MDA": 4, "MNE": 1, "MKD": 8, "NOR": 1, "PRT": 82,
    "ROU": 112, "SVK": 17, "SVN": 5, "SWE": 25, "CHE": 17, "TUR": 36, "BMU": 1, "MEX": 393,
    "GUM": 8, "MNP": 1}
# La page à ouvrir quand un restaurant n'a pas la sienne.
SITES = {"CAN": "https://www.kfc.ca/", "HKG": "https://www.kfchk.com/", "ITA": "https://www.kfc.it/ristoranti",
         "MYS": "https://kfc.com.my/", "NLD": "https://www.kfc.nl/", "SGP": "https://www.kfc.com.sg/",
         "THA": "https://www.kfc.co.th/", "IDN": "https://order.kfcku.co.id/id"}


def bonne_url(u):
    """Seulement les sites de KFC ; jamais d'adresse russe ou biélorusse."""
    u = m.propre(u).split(";")[0]
    d = urllib.parse.urlparse(u).netloc.lower()
    return u if u.startswith("http") and "kfc" in d and not re.search(r"\.(ru|by|su)$", d) else ""


m.bonne_url = bonne_url


def nom_de_lieu(branche):
    """« KFC - Aeroporto Fiumicino » -> « Aeroporto Fiumicino »."""
    b = m.propre(re.sub(r"^\W*KFC\b[\s\-–—:,]*|[\s\-–—]*\bKFC$", "", m.propre(branche), flags=re.I))
    return m.sans_majuscules(b)


# Les faux restaurants et les fermetures que les sites officiels gardent dans leurs listes.
ESSAIS = re.compile(r"\b(test|generic store|low lab|mid lab|high lab|permanently closed|chickenland)\b", re.I)


def telecharger():
    for r in ROBOTS:
        s.telecharger(ATP % (ANCIENS.get(r, RELEVE), r), "atp/kfc_%s.geojson" % r)
        for d in NORMALES:
            if r != "id":
                s.telecharger(ATP % (d, r), "normal/%s_%s.geojson" % (r, d[:10]))
    s.telecharger(s.OVERPASS, "osm.json", urllib.parse.urlencode({"data": REQUETE}).encode(), True)


def horaires_normaux(robot):
    h = {}
    for d in reversed(NORMALES):
        try:
            for x in s.lire("normal/%s_%s.geojson" % (robot, d[:10]))["features"]:
                if x["properties"].get("opening_hours"):
                    h[x["properties"]["ref"]] = x["properties"]["opening_hours"]
        except (FileNotFoundError, ValueError):       # relevé vide cette semaine-là
            pass
    return h


def officiels(pays):
    par_pays, ecartes = collections.defaultdict(list), collections.Counter()
    for robot in ROBOTS:
        normaux, changes = horaires_normaux(robot), 0
        for x in s.lire("atp/kfc_%s.geojson" % robot)["features"]:
            t, g = x["properties"], x.get("geometry")
            if "end_date" in t:
                ecartes[robot, "fermé"] += 1
                continue
            if ESSAIS.search("%s %s %s" % (t.get("branch"), t.get("name"), t.get("ref"))):
                ecartes[robot, "essai ou fermé"] += 1
                continue
            n = normaux.get(t.get("ref"))
            if n and n != t.get("opening_hours"):
                t, changes = dict(t, opening_hours=n), changes + 1
            p = tuple(g["coordinates"][:2]) if g else None
            iso = s.pays_du_point(pays, p, pays.iso2.get(t.get("addr:country"))) if p else None
            if iso in FAUX:
                ecartes[robot, "position fausse"] += 1
                continue
            f = dict(m.fiche(t, iso), p=p)
            branche = nom_de_lieu(t.get("branch") or t.get("name"))
            if branche and iso not in ("USA", "CAN", "FRA", "DEU") and (iso != "JPN"):
                f["rue"] = branche
            if iso == "JPN":                          # « 守山市 » : GeoNames donne le nom latin
                f["rue"] = branche or f["rue"]
                f["ville"] = ""
            if robot == "fr":                         # « … Carcassonne 11000 »
                f["adresse"] = re.sub(r"^(.*\S) %s (\d{5})$" % re.escape(f["ville"]),
                                      lambda q: "%s, %s %s" % (q.group(1).rstrip(" ,"), q.group(2), f["ville"]), f["adresse"])
            if iso == "ZAF" and f["ville"].islower():
                f["adresse"] = f["adresse"].replace(f["ville"], f["ville"].title())
            if iso == "THA":
                f["ville"] = re.sub(r" Province$", "", f["ville"])
                f["rue"] = re.sub(r"\s*\((DT|Dt)\)", "", f["rue"]).replace("Ptt", "PTT")
            if iso == "IND":
                f["rue"] = m.rue_courte(f["adresse"])
            par_pays[iso].append(f)
        if changes:
            ecartes[robot, "horaires de Noël remplacés"] = changes
    print("Écartés :", dict(ecartes))
    return par_pays


def osm(pays):
    par_pays, ecartes = collections.defaultdict(list), collections.Counter()
    for x in s.lire("osm.json")["elements"]:
        t, c = x["tags"], x.get("center") or x
        if "lon" not in c or not re.search("cafe|restaurant|fast_food|food_court", t.get("amenity", "")):
            ecartes["sans restaurant"] += 1
            continue
        p = (c["lon"], c["lat"])
        iso = pays.trouver(*p)
        if iso in FAUX or re.search(r"rosti?c|ростик", t.get("name", ""), re.I):
            ecartes[iso] += 1
        elif iso == "TUR" and x["timestamp"][:10] < RETOUR_TURQUIE:
            ecartes["TUR, avant le retour"] += 1
        else:
            par_pays[iso].append(dict(m.fiche(t, iso), p=p))
    print("OpenStreetMap, laissés de côté :", dict(ecartes))
    return par_pays


def overture(pays):
    par_pays = collections.defaultdict(list)
    with open(os.path.join(ICI, "restauration-kfc-overture.json"), encoding="utf-8") as f:
        for r in json.load(f):
            p = tuple(r["p"])
            iso = s.pays_du_point(pays, p, pays.iso2.get(r["pays"]))
            if iso in FAUX or r["c"] < SUR:
                continue
            par_pays[iso].append(dict(m.officiel(iso, p, m.sans_majuscules(m.propre(r["adr"])).split(",")[0],
                                                 r["adr"], r["tel"], None, bonne_url(r["web"]),
                                                 m.sans_majuscules(m.propre(r["loc"]))), c=r["c"]))
    return par_pays


def ukraine():
    with open(os.path.join(ICI, "restauration-kfc-ukraine.json"), encoding="utf-8") as f:
        return [m.officiel("UKR", tuple(r["p"]), r["n"], r["adresse"], r["tel"], r["h"], r["url"], r["ville"])
                for r in json.load(f)]


def reunir(iso, a, o, v):
    if a:
        maries, seuls, autres = m.marier(a, o)
        liste, g = maries + seuls, m.Grille(maries + seuls)
        en_plus = [r for r in autres if not g.voisins(r["p"], 400)][:max(0, ATTENDU.get(iso, 0) - len(liste))]
        return "site officiel" + (" + OpenStreetMap" if en_plus else ""), liste + en_plus
    liste, g, place = list(o), m.Grille(o), ATTENDU.get(iso, 0) - len(o)
    for r in sorted(v, key=lambda r: -r["c"]):
        if place <= 0:
            break
        if g.voisins(r["p"], 400):
            continue
        r = {k: r[k] for k in r if k != "c"}
        g.ajouter(r)
        liste.append(r)
        place -= 1
    return "OpenStreetMap" + (" + Overture (%d)" % (len(liste) - len(o)) if len(liste) > len(o) else ""), liste


def main():
    telecharger()
    pays = m.Pays()
    a, o, v = officiels(pays), osm(pays), overture(pays)
    a["UKR"] = ukraine()
    villes = m.Villes(pays)
    dossier = os.path.join(m.SORTIE, "kfc")
    shutil.rmtree(dossier, ignore_errors=True)
    os.makedirs(dossier)
    noms, rang, points, total = [], {}, {}, 0
    for iso in sorted(set(a) | set(o) | set(v)):
        if iso not in ATTENDU and iso not in a:
            print("%-4s PAS DANS LA LISTE : %d laissés de côté" % (iso, len(o[iso]) + len(v[iso])))
            continue
        source, liste = reunir(iso, m.sans_doubles(a.get(iso, []), 25), m.sans_doubles(o.get(iso, []), 25), v.get(iso, []))
        if not liste:
            continue
        n, att = len(liste), ATTENDU.get(iso, 0)
        print("%-4s officiel %5d  OSM %5d  Overture %4d  carte %5d  attendu %5s  %s%s" % (
            iso, len(a.get(iso, [])), len(o.get(iso, [])), len(v.get(iso, [])), n, att or "", source,
            "   <-- écart" if att and abs(n - att) > max(3, 0.15 * att) else ""))
        sites = collections.Counter("/".join(r["url"].split("/")[:3]) for r in liste if r["url"])
        site = SITES.get(iso) or (sites.most_common(1)[0][0] + "/" if sites else "https://global.kfc.com/")
        for r in liste:
            r["v"] = villes.nom(r)
            if not re.search(r"[^\W\d]{2}", r["rue"]):     # « 8059 » tout seul
                r["rue"] = ""
            if not r["url"] or len(r["url"]) > 200:
                r["url"] = site
        liste.sort(key=lambda r: (m.sans_accents(r["v"][0]), r["rue"]))
        points[iso] = []
        for r in liste:
            if r["v"] not in rang:
                rang[r["v"]] = len(noms)
                noms.append(r["v"][0] if r["v"][0] == r["v"][1] else list(r["v"]))
            rue = r["rue"] if len(r["rue"]) <= 48 else r["rue"][:46].rsplit(" ", 1)[0] + "…"
            points[iso].append([round(r["p"][0], 5), round(r["p"][1], 5), rang[r["v"]], rue])
        for k in range(0, n, m.PAQUET):
            m.ecrire(os.path.join(dossier, "%s-%d.json" % (iso, k // m.PAQUET)),
                     [[r["adresse"], r["tel"], r["h"] or 0, r["url"]] for r in liste[k:k + m.PAQUET]])
        total += n
    m.ecrire(os.path.join(m.SORTIE, "kfc.json"),
             {"paquet": m.PAQUET, "pays": m.PAYS_EN_PLUS, "villes": noms, "points": points})
    print("%d KFC dans %d pays et territoires ; absents : %s" % (
        total, len(points), sorted(set(ATTENDU) - set(points))))


if __name__ == "__main__":
    main()
