#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_lacs.py — les grands lacs, dessinés par-dessus les pays.

À lancer :  python3 scripts/build_lacs.py
(bibliothèque standard de Python uniquement ; à relancer seulement pour
changer la liste des lacs)

Demandé par Antonin le 13 décembre 2026 : « faire apparaître les grands lacs »,
sur toutes les cartes, et pas seulement les Grands Lacs américains.

Natural Earth dessine les pays PAR-DESSUS leurs lacs : le lac Supérieur était
peint aux couleurs des États-Unis et du Canada. Les cartes posent donc ces lacs
au-dessus des pays, de la couleur de la mer (voir carte.js et dirigeants.js).

Lesquels : les lacs et les lacs de barrage de plus de 5 000 km² (une trentaine,
des Grands Lacs au lac Titicaca). Pas les lacs salés d'Australie (Eyre,
Torrens), à sec la plupart du temps.

Source : Natural Earth, lacs au 1:50m, domaine public. Écrit data/lacs.json.
"""

import io
import json
import math
import os
import urllib.request

RACINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SOURCE = ("https://raw.githubusercontent.com/nvkelso/natural-earth-vector"
          "/master/geojson/ne_50m_lakes.geojson")
SORTIE = os.path.join(RACINE, "data", "lacs.json")
SURFACE_MINIMALE = 5000      # km²
DECIMALES = 2                # comme data/pays.json
# Des lacs salés presque toujours à sec. Les autres lacs salés (Turkana,
# Issyk-Koul, Balkhach) sont bien en eau : ils restent.
A_SEC = {"Lake Eyre North", "Lake Eyre South", "Lake Torrens", "Lake Gairdner"}


def surface(anneau):
    """La surface d'un contour, en km² (approximation sphérique)."""
    s = 0.0
    for (x1, y1), (x2, y2) in zip(anneau, anneau[1:]):
        s += math.radians(x2 - x1) * (math.sin(math.radians(y1)) + math.sin(math.radians(y2)))
    return abs(s) / 2 * 6371 ** 2


def arrondir(anneau):
    sortie = []
    for x, y in anneau:
        p = [round(x, DECIMALES), round(y, DECIMALES)]
        if not sortie or p != sortie[-1]:
            sortie.append(p)
    return sortie if len(sortie) >= 4 else None


def main():
    print("Les grands lacs")
    req = urllib.request.Request(SOURCE, headers={"User-Agent": "StatsMaps/1.0"})
    with urllib.request.urlopen(req, timeout=120) as r:
        source = json.loads(r.read().decode("utf-8"))

    lacs, vus = [], set()
    for e in source["features"]:
        p, g = e["properties"], e["geometry"]
        if p.get("featurecla") not in ("Lake", "Reservoir", "Alkaline Lake") or not g:
            continue
        if p.get("name") in A_SEC:
            continue
        polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
        if sum(surface(poly[0]) for poly in polys) < SURFACE_MINIMALE:
            continue
        nom = p.get("name") or "?"
        if nom in vus:          # le lac Volta est écrit deux fois
            continue
        vus.add(nom)
        propres = []
        for poly in polys:
            # Les îles du lac (l'île Royale, Manitoulin…) restent des trous.
            anneaux = [a for a in (arrondir(a) for a in poly) if a]
            if anneaux and len(anneaux[0]) >= 4:
                propres.append(anneaux)
        lacs.append({"type": "Feature", "properties": {"nom": nom},
                     "geometry": {"type": "MultiPolygon", "coordinates": propres}})

    with io.open(SORTIE, "w", encoding="utf-8") as f:
        json.dump({"type": "FeatureCollection", "features": lacs}, f,
                  separators=(",", ":"), ensure_ascii=False)
    print("  %d lacs : %s" % (len(lacs), ", ".join(sorted(vus))))
    print("  Écrit dans data/lacs.json (%d Ko)" % (os.path.getsize(SORTIE) / 1024))


if __name__ == "__main__":
    main()
