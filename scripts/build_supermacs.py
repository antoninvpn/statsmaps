#!/usr/bin/env python3
"""
LES RESTAURANTS SUPERMAC'S (carte Restauration, Irlande)
========================================================

Demande d'Antonin (01/01/2027), à partir de https://supermacs.ie/stores/.

Le robots.txt du site refuse les robots d'IA : on ne parcourt pas ses pages. On
lit le relevé que le projet All The Places (CC0) en fait chaque semaine :
adresses, positions, téléphones et horaires y sont ceux du site officiel.
Quand OpenStreetMap place le même restaurant entre 80 et 200 m plus loin, on
prend sa position, dessinée sur le bâtiment (vérifié pour Talbot Street, dont
les numéros de rue lui donnent raison).

Écrit scripts/restauration-supermacs.json ; relancer ensuite
scripts/build_restauration.py et scripts/build_pages.py.
Pour une mise à jour : prendre un relevé plus récent (RELEVE), dont la liste
est sur https://alltheplaces-data.openaddresses.io/runs/history.json
"""

import html
import json
import os
import re
import urllib.parse

from build_innout import JOURS, OVERPASS, distance, lire

ICI = os.path.dirname(os.path.abspath(__file__))
RELEVE = "2026-12-26-13-32-33"
ATP = "https://alltheplaces-data.openaddresses.io/runs/%s/output/supermacs_ie.geojson" % RELEVE
REQUETE = '[out:json][timeout:50];nwr["brand:wikidata"="Q7643750"]["amenity"];out center tags;'

# Deux pages du site pour le même restaurant (33 Newcastle Road, H91 NT2K).
DOUBLONS = {"newcastle-road"}

# Les villes, de la plus précise à la plus générale : la première trouvée dans
# l'adresse est la bonne (« Main Street, Loughrea, Co. Galway » → Loughrea).
VILLES = """Tullow|Clarecastle|Tuamgraney|Shannon|Ennis|Kildorrery|Little Island|Cobh|Youghal
Ballyhea|Charleville|Mitchelstown|Mallow|Fermoy|Balbriggan|Donabate|Blackrock|Loughrea|Tuam
Headford|Kiltullagh|Ballinasloe|Craughwell|Oughterard|Spiddal|Oranmore|Gort|Portumna|Athenry
Clifden|Killarney|Kill|Monasterevin|Maynooth|Ballacolla|Portlaoise|Carrick-On-Shannon
Drogheda|Charlestown|Ballindine|Ballinrobe|Ballina|Westport|Ballyhaunis|Claremorris|Castlebar
Kells|Trim|Navan|Carrickmacross|Birr|Edenderry|Ferbane|Tullamore|Collooney|Moneygall|Thurles
Roscrea|Nenagh|Clonmel|Kinnegad|Mullingar|Ballinalack|Moate|Athlone
Carlow|Cork|Donegal|Dublin|Galway|Kilkenny|Limerick|Longford|Roscommon|Sligo|Tipperary
Waterford|Wexford""".replace("\n", "|").split("|")
# Le nom d'une rue ou d'une station-service contient celui d'une autre ville.
VILLES_A_PART = {"loughrea-service-station": "Loughrea", "roscommon-town": "Roscommon",
                 "cross-street": "Galway"}


def ville_de(page, adresse):
    if page in VILLES_A_PART:
        return VILLES_A_PART[page]
    # Les rues portent souvent le nom de la ville voisine (« Athlone Road ») : on les retire.
    texte = re.sub(r"[\w’'. ]+ (?:Road|Rd|Street|St)\b\.?", " ", adresse)
    for v in VILLES:
        if re.search(r"(?<![\w-])%s\b" % re.escape(v), texte, re.I):
            return v.replace("-On-", "-on-")
    for v in VILLES:
        if re.search(r"(?<![\w-])%s\b" % re.escape(v), adresse, re.I):
            return v.replace("-On-", "-on-")
    raise SystemExit("ERREUR : ville inconnue pour %s (%s)" % (page, adresse))


def horaires(texte):
    """« Sa 00:00-01:00,11:00-24:00 » : la première plage est la fin de la nuit
    du vendredi ; elle devient l'heure de fermeture du vendredi. Une écriture
    inattendue : pas d'horaires, plutôt que des horaires faux."""
    journee, nuit = [None] * 7, [None] * 7
    for morceau in re.split(r"\s*;\s*", (texte or "").strip()):
        m = re.fullmatch(r"([A-Za-z,-]+) ([\d:,-]+)", morceau)
        if not m:
            return []
        for bout in m.group(1).split(","):
            a, _, b = bout.partition("-")
            for j in range(JOURS.index(a), JOURS.index(b or a) + 1):
                for plage in m.group(2).split(","):
                    o, f = plage.split("-")
                    if o == "00:00" and f < "07:00":
                        nuit[j] = f
                    elif journee[j]:
                        return []
                    else:
                        journee[j] = (o, f)
    h = []
    for j in range(7):
        suite = nuit[(j + 1) % 7]
        if not journee[j]:
            if suite:
                return []
            continue
        o, f = journee[j]
        if suite and f != "24:00":
            return []
        f = suite or ("00:00" if f == "24:00" else f)
        if h and h[-1][1] == j - 1 and h[-1][2:] == [o, f]:
            h[-1][1] = j
        else:
            h.append([j, j, o, f])
    return h


def main():
    officiels = lire(ATP)["features"]
    if len(officiels) < 105:
        raise SystemExit("ERREUR : seulement %d restaurants, relevé incomplet ?" % len(officiels))
    osm = []
    for x in lire(OVERPASS, urllib.parse.urlencode({"data": REQUETE}).encode())["elements"]:
        c = x.get("center") or x
        osm.append((c["lon"], c["lat"]))
    if len(osm) < 90:
        raise SystemExit("ERREUR : seulement %d restaurants dans OpenStreetMap" % len(osm))
    liste = []
    for x in officiels:
        p, (lon, lat) = x["properties"], x["geometry"]["coordinates"]
        page = p["website"].rstrip("/").split("/")[-1]
        if page in DOUBLONS:
            continue
        adresse = re.sub(r"\s+", " ", p["addr:full"]).replace("O' C", "O'C").replace("'", "’").strip()
        ville = ville_de(page, adresse)
        proche = min(osm, key=lambda q: distance((lon, lat), q))
        d = distance((lon, lat), proche)
        if 80 < d < 200:
            print("position d'OpenStreetMap : %s (%d m)" % (page, d))
            lon, lat = proche
        r = {"id": "supermacs-" + page, "n": "Supermac’s", "v": {"fr": ville, "en": ville},
             "iso": "IRL", "rue": adresse.split(",")[0], "adresse": adresse,
             "lat": round(lat, 5), "lon": round(lon, 5), "url": p["website"]}
        tel = re.sub(r"<[^>]+>", "", html.unescape(p.get("phone") or "")).strip()
        if tel:
            r["tel"] = re.sub(r"^0", "+353 ", tel)
        h = horaires(p.get("opening_hours"))
        if h:
            r["h"] = h
        else:
            print("sans horaires : %s (%s)" % (page, p.get("opening_hours")))
        liste.append(r)
    liste.sort(key=lambda r: (r["v"]["fr"], r["rue"]))
    with open(os.path.join(ICI, "restauration-supermacs.json"), "w", encoding="utf-8") as f:
        f.write("[\n" + ",\n".join(json.dumps(r, ensure_ascii=False) for r in liste) + "\n]\n")
    print("%d restaurants Supermac's" % len(liste))


if __name__ == "__main__":
    main()
