#!/usr/bin/env python3
"""
LES RESTAURANTS TEXAS ROADHOUSE (carte Restauration)
====================================================

Demande d'Antonin (01/01/2027), à partir de https://www.texasroadhouse.com/location.

Le site bloque les robots (contrôle de sécurité) : on ne le contourne pas. On lit
le relevé que le projet All The Places (CC0) en fait chaque semaine : adresses,
téléphones, positions et horaires sont ceux du site officiel.

  États-Unis  un restaurant ouvert a sa page de commande (« website ») ; les
              autres sont en projet, ou sont des essais informatiques : écartés.
  Ailleurs    pas de page de commande ni d'horaires ; les restaurants sans
              position sont en projet ou introuvables : écartés. Villes : ETRANGER.
  Horaires    le relevé donne une semaine précise, parfois avec un jour férié :
              on prend, jour par jour, l'horaire le plus fréquent de trois
              semaines ordinaires (SEMAINES), le plus récent s'ils diffèrent tous.
  Positions   celles du site ; celle d'OpenStreetMap à plus de 200 m (5 km au
              plus), sauf DEMENAGES ; cas vérifiés un par un : CORRIGES.

Écrit scripts/restauration-texas-roadhouse.json ; relancer ensuite
scripts/build_restauration.py et scripts/build_pages.py.
Pour une mise à jour : prendre un relevé plus récent (RELEVE) et trois semaines
sans jour férié (SEMAINES ; la semaine lue commence 3 jours après le relevé, voir
« calendars_from »). Liste : https://alltheplaces-data.openaddresses.io/runs/history.json
"""

import json
import os
import re
import urllib.parse
from collections import Counter

from build_innout import JOURS, OVERPASS, distance, lire

ICI = os.path.dirname(os.path.abspath(__file__))
RELEVE = "2026-12-26-13-32-33"
SEMAINES = ["2026-12-05-13-32-33", "2026-11-14-13-32-33", "2026-10-24-13-32-37"]
ATP = "https://alltheplaces-data.openaddresses.io/runs/%s/output/texas_roadhouse.geojson"
REQUETE = '[out:json][timeout:60];nwr["brand:wikidata"="Q7707945"]["amenity"];out center tags;'
PAGE = "https://www.texasroadhouse.com/location"
ESSAIS = 2000      # à partir de ce numéro : essais informatiques, à de fausses adresses (Hawaï, Guam)

# Le restaurant a déménagé ou vient d'ouvrir : l'adresse donne raison au site,
# OpenStreetMap a encore l'ancien bâtiment.
DEMENAGES = {"008", "010", "144", "199", "293", "327"}
# (longitude, latitude). Recensement américain pour la même adresse, ou
# OpenStreetMap (le restaurant, ou le centre commercial à l'étranger).
CORRIGES = {
    "027": (-85.653714, 40.05485),      # Anderson : le site donne le centre-ville
    "446": (-108.154848, 36.762477),    # Farmington : idem
    "343": (-87.1768112, 41.5511537),   # Portage : 15 km d'erreur
    "175": (-72.4994013, 42.0942446),   # Springfield, Mall Street
    "923": (-118.171853, 34.696321),    # Lancaster : pas de position sur le site
    "959": (-97.4196096, 35.6811888),   # Edmond : pas de position ; la rue seulement
    "712": (120.9880838, 14.5233998), "654": (121.5224929, 31.2297974),
    "789": (121.0551446, 14.5814308), "683": (121.0117654, 14.3762548),
    "606": (120.9800867, 14.5319567), "490": (54.6080985, 24.4861327),
    "915": (-99.6165208, 19.2561417),
}
APPROCHE = {"959"}

# Hors des 50 États : la ville en français, en anglais, et l'adresse remise au propre.
ETRANGER = {
    "406": ("Dubaï", "Dubai", "The Dubai Mall (LG112-2)"),
    "489": ("Dubaï", "Dubai", "City Centre Mirdif (FD002)"),
    "551": ("Dubaï", "Dubai", "Dubai Festival City (1/F)"),
    "490": ("Abou Dabi", "Abu Dhabi", "Yas Mall, G-066"),
    "672": ("Abou Dabi", "Abu Dhabi", "The Galleria Al Maryah Island"),
    "426": ("Koweït", "Kuwait City", "The Avenues Mall"),
    "488": ("Mahboula", "Mahboula", "Salem Sabah Al Salem Al Sabah St"),
    "680": ("Koweït", "Kuwait City", "Waterfront"),
    "452": ("Djeddah", "Jeddah", "Prince Mohammed Bin Abdulaziz St, Al Andalus, 23326"),
    "617": ("Djeddah", "Jeddah", "Red Sea Mall, King Abdulaziz Road"),
    "571": ("Riyad", "Riyadh", "Sidra, near Granada Center"),
    "671": ("Khobar", "Khobar", "Ajdan Walk, Prince Turki Street"),
    "572": ("Doha", "Doha", "Doha Festival City, FW-352E"),
    "603": ("Manama", "Manama", "The Avenues Mall, Ground Level"),
    "534": ("Taipei", "Taipei", "3F, No. 16, Songgao Road, 110"),
    "535": ("Taipei", "Taipei", "1F, No. 156, Section 3, Minsheng E Rd"),
    "898": ("Taipei", "Taipei", "No. 219 1-1, Sec. 2, Fuxing S. Road, Da'an District"),
    "944": ("Taipei", "Taipei", "4F, No. 505, Sec. 4, Zhongxiao E. Rd"),
    "615": ("Taichung", "Taichung", "No. 581-6, Shizheng Rd, Xitun Dist., 407"),
    "711": ("Taoyuan", "Taoyuan", "2F, No. 107, Chunde Rd"),
    "757": ("Zhubei", "Zhubei", ""),
    "654": ("Shanghai", "Shanghai", "Century Link Mall, L5-010"),
    "635": ("Pyeongtaek", "Pyeongtaek", "Camp Humphreys, 118 Anjeongsunhwan-ro"),
    "732": ("Namyangju", "Namyangju", "50 Dasansunhwan-ro"),
    "742": ("Incheon", "Incheon", "Hyundai Premium Outlet Songdo, 3F"),
    "749": ("Gimpo", "Gimpo", "110 Arayuk-ro 152beon-gil"),
    "788": ("Seongnam", "Seongnam", "20 Pangyoyeok-ro 146beon-gil, Bundang-gu"),
    "823": ("Daegu", "Daegu", "2077 Dalgubeol-daero, Jung-gu"),
    "851": ("Bucheon", "Bucheon", "Hyundai Department Store, 180 Gilju-ro"),
    "992": ("Séoul", "Seoul", "87 Ogeum-ro, Songpa-gu"),
    "599": ("Mérida", "Mérida", "Calle 50 #340 x 21 y 23, Montejo"),
    "741": ("Mérida", "Mérida", "Caucel"),
    "723": ("Mexico", "Mexico City", "Centro Comercial Santa Fe #491"),
    "825": ("Querétaro", "Querétaro", "Carretera a San Luis Potosí, Ejido Jurica"),
    "904": ("San Luis Potosí", "San Luis Potosí", "Plaza Sendero, Av. Benito Juárez, Carretera 57"),
    "915": ("Metepec", "Metepec", "Centro Comercial Galerías Metepec"),
    "790": ("Carolina", "Carolina", "5877 Ave. 65th Inf., Escorial"),
    "847": ("Bayamón", "Bayamón", "50 Avenida Los Filtros, River Town Plaza"),
    "552": ("Taguig", "Taguig", "Uptown Mall, 4/F, 11th Drive"),
    "836": ("Taguig", "Taguig", "Two Maridien Tower, Retail 1 & 2 GF"),
    "867": ("Taguig", "Taguig", "Venice Grand Canal Mall, A-110, McKinley Hill"),
    "606": ("Pasay", "Pasay", "S Maison, G/F, Conrad Hotel, Seaside Blvd"),
    "712": ("Parañaque", "Parañaque", "Ayala Malls Manila Bay, Unit G 243 D&E"),
    "820": ("Parañaque", "Parañaque", "Okada Manila, Coral Wing, B3A-B3B"),
    "882": ("Parañaque", "Parañaque", "SM City BF Parañaque, Unit 115, Dr. A. Santos Ave"),
    "670": ("Manille", "Manila", "Robinsons Manila, Pedro Gil Street, Ermita"),
    "683": ("Las Piñas", "Las Piñas", "Evia Lifestyle Center, 0021D G/F, Daang Hari Road"),
    "696": ("Makati", "Makati", "Greenbelt Mall"),
    "872": ("Makati", "Makati", "Glorietta Mall, 2nd Floor, Ayala Center"),
    "884": ("Makati", "Makati", "Ayala Malls Circuit, 4th Level"),
    "789": ("Mandaluyong", "Mandaluyong", "Shangri-La Plaza, Main Wing, Level 6, Unit 642"),
    "846": ("Pasig", "Pasig", "Estancia Mall, Kapitolyo, Ground Level 12B"),
    "885": ("Pasig", "Pasig", "Arcovia City, A1 & A2 UGF"),
    "801": ("Quezon City", "Quezon City", "Robinsons Magnolia, Level 1, Unit 110"),
    "891": ("Quezon City", "Quezon City", "TriNoma, North Avenue, EDSA"),
    "896": ("Quezon City", "Quezon City", "Ayala Malls Fairview Terraces"),
    "852": ("Angeles", "Angeles", "SM City Clark, Manuel A. Roxas Hwy, Clark Freeport"),
    "865": ("Santa Rosa", "Santa Rosa", "SM City Santa Rosa, Ground Floor"),
    "873": ("Imus", "Imus", "Ayala Malls Vermosa, Daang Hari"),
    "958": ("Kawit", "Kawit", "Evo City, CF-5, Centennial Road"),
    "897": ("Cebu", "Cebu City", "Ayala Center Cebu, Level 1, The Terraces"),
    "913": ("Cebu", "Cebu City", "The Mall at NUSTAR, Unit 207"),
    "914": ("Olongapo", "Olongapo", "Ayala Malls Harbor Point, 2F, Subic"),
}
ISO = {"AE": "ARE", "KW": "KWT", "SA": "SAU", "QA": "QAT", "BH": "BHR", "TW": "TWN", "CN": "CHN",
       "KR": "KOR", "MX": "MEX", "PR": "PRI", "PH": "PHL", "US": "USA"}


def semaine(texte):
    """« Mo-Th 15:00-22:00; Fr,Sa 11:00-23:00 » → un horaire (ou None) par jour."""
    jours = [None] * 7
    for morceau in (texte or "").split("; "):
        m = re.fullmatch(r"([A-Za-z,-]+) (\d\d:\d\d)-(\d\d:\d\d)", morceau)
        if not m:
            continue
        for bout in m.group(1).split(","):
            a, _, b = bout.partition("-")
            for j in range(JOURS.index(a), JOURS.index(b or a) + 1):
                jours[j] = (m.group(2), "00:00" if m.group(3) == "24:00" else m.group(3))
    return jours


def horaires(semaines):
    """Un jour sans horaire dans les trois semaines : pas d'horaires du tout."""
    h = []
    for j in range(7):
        vus = [s[j] for s in semaines if s[j]]
        if not vus:
            return []
        compte = Counter(vus)
        o, f = max(vus, key=lambda x: (compte[x], -vus.index(x)))
        if h and h[-1][2:] == [o, f]:
            h[-1][1] = j
        else:
            h.append([j, j, o, f])
    return h


def main():
    officiels = lire(ATP % RELEVE)["features"]
    anciens = [{x["properties"]["ref"]: x["properties"].get("opening_hours") for x in lire(ATP % s)["features"]}
               for s in SEMAINES]
    osm = []
    for x in lire(OVERPASS, urllib.parse.urlencode({"data": REQUETE}).encode())["elements"]:
        c = x.get("center") or x
        osm.append((c["lon"], c["lat"]))
    if len(officiels) < 820 or len(osm) < 580:
        raise SystemExit("ERREUR : relevé incomplet (%d, %d)" % (len(officiels), len(osm)))
    liste, sans, osm_pris = [], [], 0
    for x in officiels:
        p = x["properties"]
        ref, pays = p["ref"], p["addr:country"]
        rue = re.sub(r"^TXR#\d+ ", "", (p.get("addr:street_address") or "").strip())
        if int(ref) >= ESSAIS or (pays == "US" and not p.get("website")):
            continue
        if not x["geometry"] and ref not in CORRIGES:
            print("sans position, écarté : %s" % p["name"])
            continue
        if ref in CORRIGES:
            lon, lat = CORRIGES[ref]
        else:
            lon, lat = x["geometry"]["coordinates"]
            proche = min(osm, key=lambda q: distance((lon, lat), q))
            if pays == "US" and ref not in DEMENAGES and 200 < distance((lon, lat), proche) < 5000:
                lon, lat = proche
                osm_pris += 1
        if pays == "US":
            ville = ville_en = p["addr:city"].strip()
            adresse = "%s, %s, %s %s" % (rue, ville, p["addr:state"], p.get("addr:postcode", ""))
        else:
            if ref not in ETRANGER:
                raise SystemExit("ERREUR : %s (%s) manque dans ETRANGER" % (p["name"], ref))
            ville, ville_en, rue = ETRANGER[ref]
            adresse = ", ".join(a for a in (rue, ville_en) if a)
        r = {"id": "texas-roadhouse-" + ref, "n": "Texas Roadhouse", "v": {"fr": ville, "en": ville_en},
             "iso": ISO[pays], "adresse": adresse.replace("'", "’").strip(),
             "lat": round(lat, 5), "lon": round(lon, 5), "url": PAGE}
        if rue:
            r["rue"] = rue.replace("'", "’")
        if len(re.sub(r"\D", "", p.get("phone") or "")) >= 10 and p["phone"].startswith("+"):
            r["tel"] = p["phone"]
        if ref in APPROCHE:
            r["approche"] = True
        if pays == "US":
            h = horaires([semaine(a.get(ref)) for a in anciens])
            if h:
                r["h"] = h
            else:
                sans.append(ville)
        liste.append(r)
    liste.sort(key=lambda r: (r["iso"], r["v"]["fr"], r.get("rue", "")))
    with open(os.path.join(ICI, "restauration-texas-roadhouse.json"), "w", encoding="utf-8") as f:
        f.write("[\n" + ",\n".join(json.dumps(r, ensure_ascii=False) for r in liste) + "\n]\n")
    print("%d restaurants Texas Roadhouse, %d positions d'OpenStreetMap, sans horaires : %s"
          % (len(liste), osm_pris, sans))
    print(Counter(r["iso"] for r in liste))


if __name__ == "__main__":
    main()
