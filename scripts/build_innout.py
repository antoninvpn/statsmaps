#!/usr/bin/env python3
"""
LES RESTAURANTS IN-N-OUT BURGER (carte Restauration)
====================================================

Demande d'Antonin (26/12/2026), à partir de https://www.in-n-out.com/locations.

La liste du site officiel est servie par locations.in-n-out.com, qui ne répond
pas depuis la France. On lit donc le relevé que le projet All The Places en
fait chaque semaine (CC0) : adresses et positions officielles.
Les horaires viennent d'OpenStreetMap, restaurant par restaurant (250 m au
plus). Pour la même raison, le lien de chaque fiche mène à la page
« Locations » du site, et pas à la page du restaurant, qui ne s'ouvrirait pas.

Écrit scripts/restauration-in-n-out.json ; relancer ensuite
scripts/build_restauration.py et scripts/build_pages.py.
Pour une mise à jour : prendre un relevé plus récent (RELEVE), dont la liste
est sur https://alltheplaces-data.openaddresses.io/runs/history.json
"""

import json
import math
import os
import re
import urllib.parse
import urllib.request

ICI = os.path.dirname(os.path.abspath(__file__))
RELEVE = "2026-12-19-13-33-01"
ATP = "https://alltheplaces-data.openaddresses.io/runs/%s/output/innout.geojson" % RELEVE
OVERPASS = "https://overpass-api.de/api/interpreter"
REQUETE = '[out:json][timeout:60];nwr["brand:wikidata"="Q1205312"]["amenity"];out center tags;'
PAGE = "https://www.in-n-out.com/locations"
TEL = "+1 800-786-1000"      # le même numéro pour toute la chaîne (page « Contact » du site)
JOURS = ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]


def lire(adresse, donnees=None):
    r = urllib.request.Request(adresse, data=donnees, headers={"User-Agent": "map-data-script"})
    with urllib.request.urlopen(r, timeout=90) as f:
        return json.loads(f.read().decode("utf-8"))


def distance(a, b):
    return math.hypot((a[0] - b[0]) * math.cos(math.radians(a[1])), a[1] - b[1]) * 111195


def horaires(texte):
    """« Su-Th 10:30-01:00; Fr-Sa 10:30-01:30 » → [[0, 3, …], [4, 5, …], [6, 6, …]]
    Une écriture inconnue : pas d'horaires, plutôt que des horaires faux."""
    semaine = [None] * 7
    regle = r"(?:((?:Mo|Tu|We|Th|Fr|Sa|Su)(?:[-,](?:Mo|Tu|We|Th|Fr|Sa|Su))*) )?(\d\d:\d\d)-(\d\d:\d\d)"
    for morceau in re.split(r"\s*;\s*|,\s+", (texte or "").strip()):
        m = re.fullmatch(regle, morceau)
        if not m:
            return []
        jours = set()
        for bout in (m.group(1) or "Mo-Su").split(","):
            a, _, b = bout.partition("-")
            i, fin = JOURS.index(a), JOURS.index(b or a)
            jours.add(i)
            while i != fin:
                i = (i + 1) % 7
                jours.add(i)
        heure = int(m.group(3)[:2])
        fermeture = m.group(3) if heure <= 24 else "%02d%s" % (heure - 24, m.group(3)[2:])
        for j in jours:
            semaine[j] = (m.group(2), "00:00" if fermeture == "24:00" else fermeture)
    if None in semaine:
        return []
    h = []
    for j, (o, f) in enumerate(semaine):
        if h and h[-1][2:] == [o, f]:
            h[-1][1] = j
        else:
            h.append([j, j, o, f])
    return h


def main():
    officiels = lire(ATP)["features"]
    if len(officiels) < 440:
        raise SystemExit("ERREUR : seulement %d restaurants, relevé incomplet ?" % len(officiels))
    osm = []
    for x in lire(OVERPASS, urllib.parse.urlencode({"data": REQUETE}).encode())["elements"]:
        c = x.get("center") or x
        osm.append(((c["lon"], c["lat"]), x["tags"]))
    liste, sans = [], 0
    for x in officiels:
        p, (lon, lat) = x["properties"], x["geometry"]["coordinates"]
        rue = p["addr:street_address"].replace('""', '"').strip()
        if rue.startswith('"') and rue.endswith('"'):
            rue = rue[1:-1]
        ville = re.sub(r"^N\. ", "North ", p["addr:city"].strip())
        d, tags = min(((distance((lon, lat), q), t) for q, t in osm), key=lambda y: y[0])
        # Même numéro de rue un peu plus loin (Buckeye) : la position du site est
        # approximative, celle d'OpenStreetMap est la bonne.
        if 250 < d < 2000 and tags.get("addr:housenumber") == rue.split(" ")[0]:
            print("position d'OpenStreetMap : %s, %s (%d m)" % (rue, ville, d))
            lon, lat = min((q for q, _ in osm), key=lambda q: distance((lon, lat), q))
            d = 0
        h = horaires(tags.get("opening_hours")) if d <= 250 else []
        r = {"id": "in-n-out-" + p["ref"], "n": "In-N-Out Burger", "v": {"fr": ville, "en": ville},
             "iso": "USA", "rue": rue,
             "adresse": "%s, %s, %s %s" % (rue, ville, p["addr:state"], p["addr:postcode"]),
             "lat": round(lat, 5), "lon": round(lon, 5), "url": PAGE, "tel": TEL}
        if h:
            r["h"] = h
        else:
            sans += 1
        liste.append(r)
    liste.sort(key=lambda r: (r["v"]["fr"], r["rue"]))
    with open(os.path.join(ICI, "restauration-in-n-out.json"), "w", encoding="utf-8") as f:
        f.write("[\n" + ",\n".join(json.dumps(r, ensure_ascii=False) for r in liste) + "\n]\n")
    print("%d restaurants In-N-Out, dont %d sans horaires" % (len(liste), sans))


if __name__ == "__main__":
    main()
