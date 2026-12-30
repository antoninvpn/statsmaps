#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_regions.py — le fond de carte des régions, pour la carte des dirigeants
des régions (/dirigeants-regions/, /en/regional-leaders/).

À lancer :  python3 scripts/build_regions.py
(bibliothèque standard de Python uniquement ; à relancer seulement si l'on
ajoute un pays, ou si Natural Earth change. Le robot quotidien n'y touche pas.)

Demandée par Antonin le 13 décembre 2026 : « on commence par l'Inde,
l'Australie, le Canada, les États-Unis et la France pour l'instant ».

Source : Natural Earth, régions au 1:10m (domaine public), arrondies au
centième de degré comme data/pays.json. Mêmes choix de frontières que la carte
des pays : rien de « de fait » n'est ajouté ici.

Ce qui est fait :
  - les départements français sont fondus en régions, SANS trait entre eux ;
  - chaque territoire d'outre-mer (Porto Rico, Guam, Nouvelle-Calédonie…)
    devient une seule région, ses îles réunies ;
  - les terres inhabitées (Kerguelen, île Heard…) restent dessinées, sans
    dirigeant : elles faisaient partie de leur pays sur la carte des pays.

Écrit data/regions.json (les formes) et data/centres-regions.json (où poser
chaque visage, comme data/centres.json pour les pays).
"""

import io
import json
import os
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_geojson import corriger_demchok, recoller_le_180e_meridien  # noqa: E402
from build_centres import centres_de  # noqa: E402

RACINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SOURCE = ("https://raw.githubusercontent.com/nvkelso/natural-earth-vector"
          "/master/geojson/ne_10m_admin_1_states_provinces.geojson")
SORTIE = os.path.join(RACINE, "data", "regions.json")
SORTIE_CENTRES = os.path.join(RACINE, "data", "centres-regions.json")
DECIMALES = 2

# Les pays de data/pays.json que ce fichier remplace sur la carte des régions.
# Porto Rico y est à part (le FMI le suit à part) : ici, il est américain.
PAYS = ["USA", "CAN", "IND", "AUS", "FRA", "BRA"]   # Brésil : 13/12/2026
REMPLACES = PAYS + ["PRI"]

# Les régions françaises : Natural Earth donne les départements, chacun avec
# le nom de sa région. Code, nom français, nom anglais.
REGIONS_FRANCAISES = {
    "Auvergne-Rhône-Alpes": ("FR-ARA", "Auvergne-Rhône-Alpes", "Auvergne-Rhône-Alpes"),
    "Bourgogne-Franche-Comté": ("FR-BFC", "Bourgogne-Franche-Comté", "Bourgogne-Franche-Comté"),
    "Bretagne": ("FR-BRE", "Bretagne", "Brittany"),
    "Centre-Val de Loire": ("FR-CVL", "Centre-Val de Loire", "Centre-Val de Loire"),
    "Corse": ("FR-COR", "Corse", "Corsica"),
    "Grand Est": ("FR-GES", "Grand Est", "Grand Est"),
    "Hauts-de-France": ("FR-HDF", "Hauts-de-France", "Hauts-de-France"),
    "Île-de-France": ("FR-IDF", "Île-de-France", "Île-de-France"),
    "Normandie": ("FR-NOR", "Normandie", "Normandy"),
    "Nouvelle-Aquitaine": ("FR-NAQ", "Nouvelle-Aquitaine", "Nouvelle-Aquitaine"),
    "Occitanie": ("FR-OCC", "Occitanie", "Occitania"),
    "Pays de la Loire": ("FR-PDL", "Pays de la Loire", "Pays de la Loire"),
    "Provence-Alpes-Côte-d'Azur": ("FR-PAC", "Provence-Alpes-Côte d’Azur", "Provence-Alpes-Côte d’Azur"),
    "Guadeloupe": ("FR-GP", "Guadeloupe", "Guadeloupe"),
    "Martinique": ("FR-MQ", "Martinique", "Martinique"),
    "Guyane française": ("FR-GF", "Guyane", "French Guiana"),
    "Réunion": ("FR-RE", "La Réunion", "Réunion"),
    "Mayotte": ("FR-YT", "Mayotte", "Mayotte"),
}

# Les territoires que Natural Earth range comme des pays à part : code du
# « pays » chez Natural Earth -> (code de la région, pays, nom fr, nom en).
TERRITOIRES = {
    "PRI": ("US-PR", "USA", "Porto Rico", "Puerto Rico"),
    "GUM": ("US-GU", "USA", "Guam", "Guam"),
    "VIR": ("US-VI", "USA", "Îles Vierges des États-Unis", "U.S. Virgin Islands"),
    "ASM": ("US-AS", "USA", "Samoa américaines", "American Samoa"),
    "MNP": ("US-MP", "USA", "Îles Mariannes du Nord", "Northern Mariana Islands"),
    "NCL": ("FR-NC", "FRA", "Nouvelle-Calédonie", "New Caledonia"),
    "PYF": ("FR-PF", "FRA", "Polynésie française", "French Polynesia"),
    "SPM": ("FR-PM", "FRA", "Saint-Pierre-et-Miquelon", "Saint Pierre and Miquelon"),
    "WLF": ("FR-WF", "FRA", "Wallis-et-Futuna", "Wallis and Futuna"),
    "MAF": ("FR-MF", "FRA", "Saint-Martin", "Saint Martin"),
    "BLM": ("FR-BL", "FRA", "Saint-Barthélemy", "Saint Barthélemy"),
    "ATF": ("FR-TF", "FRA", "Terres australes et antarctiques françaises",
            "French Southern and Antarctic Lands"),
    # L'île Christmas et les îles Cocos ont le même administrateur.
    "IOA": ("AU-IOT", "AUS", "Territoires australiens de l’océan Indien",
            "Australian Indian Ocean Territories"),
    "NFK": ("AU-NF", "AUS", "Île Norfolk", "Norfolk Island"),
    "HMD": ("AU-HM", "AUS", "Îles Heard-et-MacDonald", "Heard Island and McDonald Islands"),
    "ATC": ("AU-AC", "AUS", "Îles Ashmore-et-Cartier", "Ashmore and Cartier Islands"),
    # Le glacier de Siachen, fondu dans le Ladakh (Antonin, 30/12/2026).
    "KAS": ("IN-LA", "IND", "Ladakh", "Ladakh"),
}

# Des morceaux que Natural Earth range à part, mais qui appartiennent à un État.
RATTACHES = {
    "Lord Howe Island": "AU-NSW",   # Nouvelle-Galles du Sud
    "Macquarie Island": "AU-TAS",   # Tasmanie
}
CODES = {"AU-X02~": "AU-JBT"}       # Territoire de la baie de Jervis

# Les noms de Natural Earth à corriger.
NOMS = {
    "US-DC": ("District de Columbia", "District of Columbia"),
    "US-WA": ("État de Washington", "Washington"),
    "BR-DF": ("District fédéral", "Federal District"),
}


# --- Géométrie ------------------------------------------------------------

def arrondir_anneau(anneau):
    sortie = []
    for x, y in anneau:
        p = (round(x, DECIMALES), round(y, DECIMALES))
        if not sortie or p != sortie[-1]:
            sortie.append(p)
    if sortie and sortie[0] != sortie[-1]:
        sortie.append(sortie[0])
    return sortie if len(set(sortie)) >= 3 else None


def aire_signee(anneau):
    return sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(anneau, anneau[1:])) / 2


def polygones(geometrie):
    """La géométrie arrondie : une liste de polygones [extérieur, trous…],
    l'extérieur tourné dans le sens inverse des aiguilles d'une montre."""
    brut = ([geometrie["coordinates"]] if geometrie["type"] == "Polygon"
            else geometrie["coordinates"])
    sortie = []
    for poly in brut:
        anneaux = []
        for n, a in enumerate(poly):
            a = arrondir_anneau(a)
            if not a:
                continue
            if (aire_signee(a) > 0) != (n == 0):
                a = a[::-1]
            anneaux.append(a)
        if anneaux and aire_signee(anneaux[0]) > 0:
            sortie.append(anneaux)
    return sortie


def dedans(point, anneau):
    x, y = point
    vrai = False
    for (x1, y1), (x2, y2) in zip(anneau, anneau[1:]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            vrai = not vrai
    return vrai


def fondre(liste_de_polygones):
    """Fond des polygones voisins en un seul, sans trait entre eux.

    Deux départements voisins dessinent leur frontière commune chacun dans un
    sens. On garde tous les bords, on retire ceux qui existent dans les deux
    sens (les frontières intérieures), et on rattache ce qui reste en anneaux :
    c'est le contour de la région."""
    compte = {}
    for poly in liste_de_polygones:
        for anneau in poly:
            for a, b in zip(anneau, anneau[1:]):
                if a != b:
                    compte[(a, b)] = compte.get((a, b), 0) + 1
    reste = {}
    for (a, b), n in compte.items():
        net = n - compte.get((b, a), 0)
        if net > 0:
            reste.setdefault(a, []).extend([b] * net)

    anneaux = []
    while reste:
        depart = next(iter(reste))
        anneau, point = [depart], depart
        while True:
            suivants = reste.get(point)
            if not suivants:
                break
            suivant = suivants.pop()
            if not suivants:
                del reste[point]
            anneau.append(suivant)
            point = suivant
            if point == depart:
                break
        if len(anneau) >= 4 and anneau[0] == anneau[-1]:
            anneaux.append(anneau)

    exterieurs = [[a] for a in anneaux if aire_signee(a) > 0]
    trous = [a for a in anneaux if aire_signee(a) < 0]
    exterieurs.sort(key=lambda p: aire_signee(p[0]))
    for t in trous:
        for p in exterieurs:          # du plus petit au plus grand
            if dedans(t[0], p[0]):
                p.append(t)
                break
    return exterieurs


def geometrie(polys):
    polys = [[[list(p) for p in a] for a in poly] for poly in polys]
    if len(polys) == 1:
        return {"type": "Polygon", "coordinates": polys[0]}
    return {"type": "MultiPolygon", "coordinates": polys}


# --- Le déroulé -----------------------------------------------------------

def main():
    print("Fond de carte des régions")
    print("  Téléchargement de %s ..." % SOURCE.split("/")[-1])
    req = urllib.request.Request(SOURCE, headers={"User-Agent": "StatsMaps/1.0"})
    with urllib.request.urlopen(req, timeout=300) as r:
        source = json.loads(r.read().decode("utf-8"))

    with io.open(os.path.join(RACINE, "data", "pays.json"), encoding="utf-8") as f:
        drapeaux = {e["properties"]["iso"]: e["properties"].get("d", "")
                    for e in json.load(f)["features"]}

    groupes = {}   # code -> {"pays", "fr", "en", "q", "polys": [...]}

    def ajouter(code, pays, fr, en, q, geo):
        g = groupes.setdefault(code, {"pays": pays, "fr": fr, "en": en, "q": q,
                                       "polys": [], "morceaux": 0})
        g["polys"].extend(polygones(geo))
        g["morceaux"] += 1
        if q and not g["q"]:
            g["q"] = q

    for e in source["features"]:
        p, geo = e["properties"], e["geometry"]
        if not geo:
            continue
        a3 = p["adm0_a3"]
        if p["iso_3166_2"] == "IN-LA" and corriger_demchok(geo) != 1:
            raise RuntimeError("ligne de Demchok introuvable (Ladakh)")
        if a3 == "FRA":
            code, fr, en = REGIONS_FRANCAISES[p["region"]]
            ajouter(code, "FRA", fr, en, None, geo)
        elif a3 in TERRITOIRES:
            code, pays, fr, en = TERRITOIRES[a3]
            ajouter(code, pays, fr, en, None, geo)
        elif a3 in PAYS:
            code = RATTACHES.get(p["name"]) or CODES.get(p["iso_3166_2"], p["iso_3166_2"])
            fr, en = NOMS.get(code, (p["name_fr"] or p["name"], p["name_en"] or p["name"]))
            if p["name"] in RATTACHES:
                ajouter(code, a3, None, None, None, geo)
            else:
                ajouter(code, a3, fr, en, p.get("wikidataid"), geo)

    elements = []
    for code in sorted(groupes):
        g = groupes[code]
        polys = fondre(g["polys"]) if g["morceaux"] > 1 else g["polys"]
        if not polys:
            print("  ATTENTION : %s vide" % code)
            continue
        proprietes = {"iso": code, "pays": g["pays"], "fr": g["fr"], "en": g["en"],
                      "d": drapeaux.get(g["pays"], "")}
        if g["q"]:
            proprietes["q"] = g["q"]
        elements.append({"type": "Feature", "properties": proprietes,
                         "geometry": geometrie(polys)})

    # Les îles Aléoutiennes (Alaska) sont coupées par le 180e méridien.
    soudures = recoller_le_180e_meridien(elements)
    print("  %d terre(s) recollée(s) de part et d'autre du 180e méridien." % soudures)

    with io.open(SORTIE, "w", encoding="utf-8") as f:
        json.dump({"type": "FeatureCollection", "remplace": REMPLACES, "features": elements},
                  f, separators=(",", ":"), ensure_ascii=False)
    print("  %d régions écrites dans data/regions.json (%d Ko)"
          % (len(elements), os.path.getsize(SORTIE) / 1024))
    for pays in PAYS:
        print("    %s : %d" % (pays, sum(1 for e in elements if e["properties"]["pays"] == pays)))

    centres = centres_de(elements)
    with io.open(SORTIE_CENTRES, "w", encoding="utf-8") as f:
        json.dump(centres, f, separators=(",", ":"))
    print("  Où poser les visages : data/centres-regions.json")


if __name__ == "__main__":
    main()
