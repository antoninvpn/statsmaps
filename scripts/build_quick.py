#!/usr/bin/env python3
"""
LES RESTAURANTS QUICK (carte Restauration)
==========================================

Demande d'Antonin (01/01/2027), à partir des sites officiels :
  France      https://www.quick.fr/restaurants
  Belgique    https://www.quick.be/fr/restaurants (Luxembourg compris)
  Maroc       https://www.quick.ma (liste chargée par toutes ses pages)

  Horaires de France, de Belgique et du Luxembourg : ceux que le projet All The
      Places a lus sur ces mêmes sites le 12/12/2026 ; le 01/01/2027, les sites
      montraient les horaires du Nouvel An.
  Rues et villes de France (le site écrit tout en majuscules) : service
      d'adresses de l'État (data.geopf.fr) et geo.api.gouv.fr.
  Positions comparées à OpenStreetMap et au service d'adresses ; voir POSITIONS.

LAISSÉS DE CÔTÉ
  - 3 cuisines qui ne font que de la livraison (« DarkKitchen ») ;
  - « Lab 997 » et « Lab 999 » : les cuisines d'essai du siège ;
  - Aire de Vémars Est : sans horaires sur le site, et absent des restaurants
    de l'aire d'autoroute : sans doute pas encore ouvert ;
  - Tunisie : 2 restaurants, fermés d'après Wikipédia et Tripadvisor ;
    Antilles, Réunion, Nouvelle-Calédonie : aucun sur le site officiel.

Les réponses sont gardées dans scripts/.cache-quick/ : effacer ce dossier pour
une mise à jour (et changer la date de ATP). Écrit
scripts/restauration-quick.json ; relancer ensuite
scripts/build_restauration.py et scripts/build_pages.py.
"""

import hashlib
import json
import os
import re
import time
import unicodedata
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import build_mcdonalds as m

ICI = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(ICI, ".cache-quick")
ATP = "https://alltheplaces-data.openaddresses.io/runs/2026-12-12-13-32-53/output/quick_%s.geojson"
LAISSES = {"lab-997", "lab-999", "aire-de-vemars-est"}

# Mal placés par le site. OpenStreetMap, ou (Sens, Saint-Pierre-du-Mont,
# Charleville-Mézières, Compiègne) la position de leur adresse.
POSITIONS = {
    "center-parcs-poitiers": (0.012876, 47.092662),
    "nice-lingostiere": (7.188590, 43.726797),
    "auxerre": (3.573430, 47.814177),
    "ales": (4.092806, 44.106396),
    "pontarlier": (6.333453, 46.910472),
    "saint-etienne-centre-2": (4.392907, 45.423231),
    "lannion": (-3.461466, 48.745272),
    "dunkerque-saint-pol": (2.353799, 51.026130),
    "sens": (3.291613, 48.175025),
    "saint-pierre-du-mont": (-0.487533, 43.866840),
    "charleville-mezieres": (4.706126, 49.739836),
    "compiegne": (2.779286, 49.405226),
}

# Le nom de la ville en français et en anglais (Belgique).
VILLES = {
    "Bruxelles": ("Bruxelles", "Brussels"), "Anvers": ("Anvers", "Antwerp"), "Gand": ("Gand", "Ghent"),
    "Bruges": ("Bruges", "Bruges"), "Sint-Andries": ("Bruges", "Bruges"), "Lierre": ("Lierre", "Lier"),
    "Vilvorde": ("Vilvorde", "Vilvoorde"), "Belgrade": ("Namur", "Namur"), "Champion": ("Namur", "Namur"),
    "Esch": ("Esch-sur-Alzette", "Esch-sur-Alzette"), "Marche en Famenne": ("Marche-en-Famenne",) * 2,
    "Berchem": ("Anvers", "Antwerp"), "Wilrijk": ("Anvers", "Antwerp"), "Sint-Amandsberg": ("Gand", "Ghent"),
    "Sint-Denijs-Westrem": ("Gand", "Ghent"), "Rocourt": ("Liège", "Liège"),
}
MAROC = {"Saidia": "Saïdia", "CASABLANCA": "Casablanca"}
NOMS_MAROC = {"49": "Masurel", "50": "Ryad Square", "51": "Harhoura", "52": "Kénitra", "53": "Tanger Med",
              "54": "Saïdia", "55": "Targa", "56": "Guéliz"}
ADRESSES_MAROC = {"49": "Angle boulevard Yacoub El Mansour et rue Socrate, Maârif",
                  "51": "T-Gallery, R322, Témara"}
NOMS = {"paris-place-de-clichy-chabert": "Paris place de Clichy", "le-kremlin-bicetre-okb": "Le Kremlin-Bicêtre",
        "cc-qwartz": "Qwartz", "rosny-di-2": "Rosny", "rosny-cc": "Rosny 2", "aulnay-cc": "Aulnay Parinor",
        "valenciennes-petite-foret": "Valenciennes - Petite-Forêt", "merignac": "Mérignac",
        "montbeliard": "Montbéliard", "etampes": "Étampes", "etrembieres": "Étrembières", "evreux": "Évreux",
        "belle-epine": "Belle Épine", "epinal": "Épinal", "eragny": "Éragny", "ecully": "Écully", "echirolles-2": "Échirolles 2",
        "epinay-sur-seine": "Épinay-sur-Seine", "saint-denis-cv": "Saint-Denis centre-ville",
        "angouleme-cv": "Angoulême centre-ville", "poitiers-cv": "Poitiers centre-ville",
        "center-parcs-normandie-bois-francs": "Center Parcs Normandie",
        "pontault-combault-les-arpents": "Pontault-Combault", "aire-de-fabregues": "Aire de Fabrègues"}
# Adresses que le site écrit mal (fautes, répétitions).
ADRESSES = {
    "rosny-cc": "Centre Commercial Rosny 2, porte 6, 186 Avenue du Général de Gaulle",
    "dijon-quetigny": "Pôle Commercial du Grand Quetigny, 2-6 Rue des Chalands",
    "sartrouville": "Avenue Robert Schuman", "gonfreville": "Centre Commercial Leclerc",
    "toulouse-mirail": "Centre Commercial Toulouse Mirail Basso-Cambo, Place Édouard Bouillères",
    "saint-nazaire-trignac": "Boulevard Georges Brassens, ZAC Route des Grands Champs",
    "roubaix": "4-6 Boulevard Gambetta", "nancy-mazagran": "10-12 Rue Mazagran",
    "pontoise": "29 Chaussée Jules César", "angouleme-cv": "Place de l'Hôtel de Ville",
    "lyon-part-dieu": "Centre Commercial Westfield La Part-Dieu, 3e étage, 17 Rue du Docteur Bouchut",
    "lievin": "Angle de la Rue du Maréchal Leclerc et du 32 Rue François Courtin",
    "reims-chateau-d-eau": "Angle de l'Avenue du Général Bonaparte et de l'Avenue d'Épernay",
    "center-parcs-poitiers": "Center Parcs, Domaine du Bois aux Daims",
    "center-parcs-normandie-bois-francs": "Center Parcs, Domaine des Bois-Francs",
    "creil": "Rue de la Révolution Française", "creil-nogent-sur-oise": "232 Avenue de l'Europe",
    "marseille-grand-littoral": "Centre Commercial Grand Littoral, 11 Avenue de Saint-Antoine",
    "orleans-place-d-arc": "Centre Commercial Place d'Arc", "marseille-vieux-port": "31 Quai des Belges",
    "westfield-les-4-temps-la-defense": "Centre Commercial Westfield Les 4 Temps, 15 Le Parvis",
    "paris-barbes": "1-3 Rue de Clignancourt", "meaux-victoire": "71-81 Avenue de la Victoire",
}

# Au bord d'une autre commune, ou code postal d'entreprise.
COMMUNES = {"montpellier-le-cres": ("34920", "Le Crès"), "westfield-les-4-temps-la-defense": ("92800", "Puteaux")}
JOURS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def lire(url, nom=None):
    os.makedirs(CACHE, exist_ok=True)
    chemin = os.path.join(CACHE, nom or hashlib.md5(url.encode()).hexdigest() + ".json")
    if not os.path.exists(chemin):
        r = urllib.request.Request(url, headers={"User-Agent": "map-data-script"})
        for essai in range(4):
            try:
                with urllib.request.urlopen(r, timeout=12) as f:
                    texte = f.read()
                break
            except OSError:
                if essai == 3:
                    raise
                time.sleep(1 + essai)
        with open(chemin, "wb") as f:
            f.write(texte)
    with open(chemin, encoding="utf-8") as f:
        return f.read()


def donnees(page):
    return json.loads(re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', page, re.S).group(1))


def liste(x, cle):
    """La liste de restaurants, où qu'elle soit dans les données de la page."""
    if isinstance(x, list) and len(x) > 20 and isinstance(x[0], dict):
        if cle in x[0] or cle in x[0].get("attributes", {}):
            return x
    for v in x if isinstance(x, list) else x.values() if isinstance(x, dict) else ():
        r = liste(v, cle)
        if r:
            return r


def simple(x):
    x = unicodedata.normalize("NFD", (x or "").lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in x if not unicodedata.combining(c)))


SIGLES = {"ZAC", "ZA", "ZI", "CC", "RN", "RD", "CD", "SNCF", "BP", "II", "III", "ET"}
PETITS = {"de", "du", "des", "la", "le", "les", "et", "d", "l", "à", "a", "sur", "sous", "en", "au", "aux"}


def casse(x):
    """« CENTRE COMMERCIAL AUCHAN » -> « Centre Commercial Auchan »."""
    x = re.sub(r"\s+", " ", x or "").strip(" ,-")
    def mot(q):
        w = q.group(0)
        if not w.isupper() or (w in SIGLES and w != "ET") or (len(w) == 1 and w not in "DL"):
            return w
        return w.lower() if w.lower() in PETITS and q.start() else w.capitalize()
    return re.sub(r"[^\W\d_]+", mot, x)


def rue_officielle(texte, cp, ville):
    """La rue écrite proprement par le service d'adresses, si elle y est."""
    texte = re.sub(r"\s+", " ", texte or "").strip(" ,-")
    if not re.search(r"(?i)\b(rue|av|avenue|bd|boulevard|route|all[ée]e|place|chemin|quai|cours|impasse|sente)\b", texte):
        return None
    r = json.loads(lire("https://data.geopf.fr/geocodage/search?limit=1&q="
                        + urllib.parse.quote("%s %s %s" % (texte, cp, ville))))["features"]
    q = r and r[0]["properties"]
    if q and q["score"] >= 0.8 and q["postcode"][:2] == cp[:2] and q["type"] in ("housenumber", "street"):
        numero = re.match(r"\d+(?:\s?bis)?(?=[ ,])", texte)
        nom = q["name"][0].upper() + q["name"][1:]
        if q["type"] == "street" and numero:                 # rue trouvée, mais pas le numéro
            nom = numero.group(0) + " " + nom
        return nom, r[0]["geometry"]["coordinates"], q["type"]


def telephone(x, indicatif):
    x = re.sub(r"\D", "", x or "")
    x = re.sub("^(00)?" + indicatif, "", x).lstrip("0")
    if indicatif == "32" and len(x) in (8, 9):
        if len(x) == 9:                                     # un portable
            return "+32 %s %s %s %s" % (x[:3], x[3:5], x[5:7], x[7:])
        n = 1 if x[0] in "2349" else 2
        r = x[n:]
        return "+32 %s %s" % (x[:n], " ".join([r[:3], r[3:5], r[5:]] if n == 1 else [r[:2], r[2:4], r[4:]]))
    return "+%s %s" % (indicatif, " ".join(re.findall(r"\d{1,2}", x))) if 5 < len(x) < 10 else ""


def releves(nom, cle):
    return {cle(f["properties"]): m.lire_horaires(f["properties"].get("opening_hours"))
            for f in json.loads(lire(ATP % nom, nom + ".json"))["features"]}


def france():
    pages = [x["attributes"] for x in liste(donnees(lire("https://www.quick.fr/restaurants", "fr.html")), "lat")]
    horaires = releves("fr", lambda p: p["website"].rsplit("/", 1)[1])

    def un(x):
        slug = x["slug"]
        if x["type"] == "DarkKitchen" or slug in LAISSES:
            return None
        lon, lat = POSITIONS.get(slug, (x["lng"], x["lat"]))
        cp = x["postalCode"].strip()
        commune = json.loads(lire("https://geo.api.gouv.fr/communes?lat=%s&lon=%s&fields=nom,codesPostaux" % (lat, lon)))[0]
        ville = commune["nom"]
        if slug in COMMUNES:
            cp, ville = COMMUNES[slug]
        elif cp not in commune["codesPostaux"] and simple(ville) != simple(x["city"]):
            print("  à vérifier : %s, %s %s, mais la position est à %s" % (x["name"], cp, x["city"], ville))
        a1, a2 = x["address1"], x["address2"]
        q1, q2 = rue_officielle(a1, cp, x["city"]), rue_officielle(a2, cp, x["city"])
        if q1:
            rue = entiere = q1[0]
        elif q2:
            rue, entiere = q2[0], casse(a1) + ", " + q2[0]
        else:
            rue = entiere = casse(a1)
        if slug in ADRESSES:
            rue = entiere = ADRESSES[slug]
        entiere = entiere[0].upper() + entiere[1:]
        h = horaires.get(slug)
        if slug not in horaires:
            semaine = []
            for j in JOURS:
                q = re.fullmatch(r"(\d\d:\d\d) - (\d\d:\d\d)", x["dining" + j])
                semaine.append([(q.group(1), q.group(2))] if q else None)
            h = m.grouper(semaine)
        nom = NOMS.get(slug, re.sub(r"\s+", " ", x["name"]).strip())
        return {"id": "quick-" + slug, "n": "Quick " + nom, "v": {"fr": ville, "en": ville}, "iso": "FRA",
                "rue": rue, "adresse": "%s, %s %s" % (entiere, cp, ville), "lat": round(lat, 6), "lon": round(lon, 6),
                "url": "https://www.quick.fr/restaurants/" + slug, "h": h}
    with ThreadPoolExecutor(4) as ex:
        return [r for r in ex.map(un, pages) if r]


def belgique():
    r = []
    horaires = releves("be_lu", lambda p: p["ref"])
    for x in liste(donnees(lire("https://www.quick.be/fr/restaurants", "be.html")), "latlng"):
        lux = bool(x["country_luxembourg"])
        loc = x["locality"].strip()
        fr, en = VILLES.get(loc, (loc, loc))
        rue = x["address"].replace("Bld.de", "Boulevard de").replace("Chée", "Chaussée").replace("Ave ", "Avenue ").strip()
        rue = rue[0].upper() + rue[1:]
        slug = simple(x["slug_fr"]) and x["slug_fr"]
        r.append({"id": "quick-" + ("lu-" if lux else "be-") + slug.lower(), "n": "Quick " + x["title"].replace("St.- ", "St-"),
                  "v": {"fr": fr, "en": en}, "iso": "LUX" if lux else "BEL", "rue": rue,
                  "adresse": "%s, %s%s %s" % (rue, "L-" if lux else "", x["postal_code"], VILLES["Esch"][0] if loc == "Esch" else loc),
                  "lat": round(x["latlng"]["lat"], 6), "lon": round(x["latlng"]["lng"], 6),
                  "tel": telephone(x["telephone"], "352" if lux else "32"),
                  "url": "https://www.quick.%s/fr/restaurant/%s" % ("lu" if lux else "be", urllib.parse.quote(x["slug_fr"])),
                  "h": horaires.get(str(x["id"]))})
    return r


def maroc():
    texte = lire("https://www.quick.ma/api/data/locations", "ma.txt")   # la liste suit des messages d'erreur
    r = []
    for x in json.JSONDecoder().raw_decode(texte[texte.index('[{"'):])[0]:
        ville = MAROC.get(x["city"].strip(), x["city"].strip())
        rue = ADRESSES_MAROC.get(x["id"], x["address"].strip()).replace("Mohamed V", "Mohammed V")
        t = json.loads(x["timing"])
        semaine = [[tuple(h.replace("h", "").zfill(2) + ":00" for h in t[j])]
                   for j in ("mon", "tue", "wed", "thu", "fri", "sat", "sun")]
        r.append({"id": "quick-ma-" + simple(NOMS_MAROC[x["id"]]), "n": "Quick " + NOMS_MAROC[x["id"]],
                  "v": {"fr": ville, "en": ville}, "iso": "MAR", "rue": rue, "adresse": "%s, %s" % (rue, ville),
                  "lat": x["lat"], "lon": x["lng"], "url": "https://www.quick.ma/", "h": m.grouper(semaine)})
    return r


def main():
    pays = m.Pays()
    tous = france() + belgique() + maroc()
    for r in tous:
        if pays.trouver(r["lon"], r["lat"]) != r["iso"]:
            raise SystemExit("ERREUR : %s n'est pas dans son pays" % r["n"])
        for k in ("tel", "h"):
            if not r.get(k):
                r.pop(k, None)
    with open(os.path.join(ICI, "restauration-quick.json"), "w", encoding="utf-8") as f:
        f.write("[\n" + ",\n".join(json.dumps(r, ensure_ascii=False) for r in tous) + "\n]\n")
    print("%d Quick ; sans horaires : %s" % (len(tous), [r["n"] for r in tous if "h" not in r]))


if __name__ == "__main__":
    main()
