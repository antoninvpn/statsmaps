#!/usr/bin/env python3
"""
LES RESTAURANTS BUFFALO GRILL (carte Restauration)
==================================================

Demande d'Antonin (26/12/2026), à partir de
https://www.buffalo-grill.fr/nos-restaurants

  Liste et positions : la carte de cette page (elle ne montre que les
      restaurants qui existent encore ; les pages de ceux qui ont fermé pour
      de bon restent en ligne, on ne les lit pas).
  Adresse, téléphone, réservation Zenchef, fermeture provisoire : la page de
      chaque restaurant.
  Horaires : le site refuse de les donner à un robot (erreur 403, on
      n'insiste pas). On prend ceux que le projet All The Places y a relevés
      le 12/12/2026, dernier relevé complet (celui du 19/12 est tronqué).
  Nom des villes, avec les accents : geo.api.gouv.fr (service de l'État).
  Positions comparées à OpenStreetMap ; voir POSITIONS.

Les pages sont gardées dans scripts/.cache-buffalo-grill/ : effacer ce dossier
pour une mise à jour. Premier passage : environ 5 minutes.
Écrit scripts/restauration-buffalo-grill.json ; relancer ensuite
scripts/build_restauration.py et scripts/build_pages.py.
"""

import html
import json
import os
import re
import time
import unicodedata
import urllib.request

ICI = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(ICI, ".cache-buffalo-grill")
SITE = "https://www.buffalo-grill.fr/nos-restaurants"
ATP = ("https://alltheplaces-data.openaddresses.io/runs/2026-12-12-13-32-53/"
       "output/buffalo_grill_fr.geojson")
JOURS = ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]

# Le site place mal ceux-ci (contrôle du 26/12/2026). Castres : à 27 km, dans
# un champ ; position de la Base adresse nationale. Les autres : à plus de
# 300 m du bâtiment dessiné dans OpenStreetMap.
POSITIONS = {
    "castres": (2.19427, 43.590286),
    "draguignan-trans-en-provence": (6.47597, 43.51419),
    "mulhouse-kingersheim": (7.31704, 47.78890),
    "dunkerque-grande-synthe": (2.28412, 51.00561),
    "carpentras": (5.03049, 44.04338),
    "saint-mard": (2.68419, 49.03929),
    "bourges": (2.43849, 47.09556),
    "cosne-cours-sur-loire": (2.91772, 47.38325),
    "thonon-les-bains-margencel": (6.42207, 46.34577),
    "lyon-beynost": (4.99868, 45.82316),
    "montbeliard": (6.81026, 47.50247),
    "metz-jouy-aux-arches": (6.10272, 49.07919),
    "avrainville": (2.23368, 48.56950),
}


def lire(adresse, nom):
    chemin = os.path.join(CACHE, nom)
    if not os.path.exists(chemin):
        r = urllib.request.Request(adresse, headers={"User-Agent": "map-data-script"})
        with urllib.request.urlopen(r, timeout=60) as f:
            texte = f.read().decode("utf-8")
        with open(chemin, "w", encoding="utf-8") as f:
            f.write(texte)
        time.sleep(0.3)
    with open(chemin, encoding="utf-8") as f:
        return f.read()


def propre(x):
    if isinstance(x, list):
        x = " ".join(x)
    return re.sub(r"\s+", " ", html.unescape(html.unescape(x or ""))).strip()


def simple(x):
    x = unicodedata.normalize("NFD", x.lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in x if not unicodedata.combining(c)))


def adresses(page):
    """Les adresses que la page donne aux moteurs de recherche : la première
    est complète, la dernière n'a que la rue."""
    trouvees = []
    for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S):
        try:
            j = json.loads(x, strict=False)
        except ValueError:
            continue
        for y in j.get("@graph", [j]):
            if y.get("@type") in ("Restaurant", "LocalBusiness") and y.get("address"):
                trouvees.append(y)
    return trouvees


def horaires(texte):
    """« Mo-Th 11:30-15:00,18:00-22:00; … » → [[0, 3, "11:30", "15:00", "18:00", "22:00"], …]"""
    semaine = [None] * 7
    for regle in (texte or "").split("; "):
        if not regle:
            return []
        jours, heures = regle.split(" ")
        if heures == "closed":
            continue
        for bout in jours.split(","):
            a, _, b = bout.partition("-")
            for j in range(JOURS.index(a), JOURS.index(b or a) + 1):
                semaine[j] = [h for plage in heures.split(",") for h in plage.split("-")]
    # Lamballe, « 8 h – 18 h » tous les jours : sans le soir, pas crédible.
    if semaine[0] == ["08:00", "18:00"]:
        return []
    # Ouvert un ou deux jours par semaine : une erreur, pas de vrais horaires.
    if sum(1 for s in semaine if s) < 4 or any(s and len(s) > 4 for s in semaine):
        return []
    h = []
    for j, s in enumerate(semaine):
        if s and h and h[-1][1] == j - 1 and h[-1][2:] == s:
            h[-1][1] = j
        elif s:
            h.append([j, j] + s)
    return h


def main():
    os.makedirs(CACHE, exist_ok=True)
    accueil = lire(SITE, "carte.html")
    reglages = json.loads(re.search(
        r'<script type="application/json" data-drupal-selector="drupal-settings-json">(.*?)</script>',
        accueil, re.S).group(1))
    points = reglages["leaflet"]["leaflet-map-view-restaurants-page-1"]["features"]
    releve = {f["properties"]["ref"]: f["properties"]
              for f in json.loads(lire(ATP, "atp.json"))["features"]}
    slugs = {r: p["website"].rsplit("/", 1)[1] for r, p in releve.items()}
    slugs["1218"] = "saint-witz"
    liste, sans = [], []
    for p in points:
        ref = p["entity_id"]
        slug = slugs[ref]
        page = lire(SITE + "/" + slug, slug + ".html")
        if 'data-restaurant="%s"' % ref not in page or "fermé définitivement" in page:
            raise SystemExit("ERREUR : page inattendue pour %s" % slug)
        fiches = adresses(page)
        a = fiches[0]["address"]
        rue, entiere = propre(fiches[-1]["address"].get("streetAddress")), propre(a["streetAddress"])
        reste = entiere[len(rue):].strip(" -") if entiere.startswith(rue) else ""
        m = re.search(r" (Quartier|Lotissement)$", rue)      # coupé au mauvais endroit
        if m and reste:
            rue, reste = rue[:m.start()], m.group(1) + " " + reste
        if simple(reste) == simple(rue):
            reste = ""
        cp, ville = propre(a["postalCode"]), propre(a["addressLocality"])
        lon, lat = p["lon"], p["lat"]
        commune = json.loads(lire("https://geo.api.gouv.fr/communes?lat=%s&lon=%s&fields=nom,codesPostaux"
                                  % (lat, lon), "commune-%s.json" % ref))
        if commune and simple(commune[0]["nom"]) == simple(ville):
            ville = commune[0]["nom"]
        elif commune and cp in commune[0]["codesPostaux"]:
            print("ville : %s → %s" % (ville, commune[0]["nom"]))
            ville = commune[0]["nom"]
        lon, lat = POSITIONS.get(slug, (lon, lat))
        nom = propre(re.search(r'aria-label="([^"]*)"', p["icon"]["html"]).group(1))
        tel = re.sub(r"[^\d+]", "", fiches[0].get("telephone") or "")
        tel = re.sub(r"^(?:\+33|0033|0)0?(\d)(\d\d)(\d\d)(\d\d)(\d\d)$", r"+33 \1 \2 \3 \4 \5",
                     tel)
        r = {"id": "buffalo-grill-" + slug.lower(), "n": nom, "v": {"fr": ville, "en": ville},
             "iso": "FRA", "rue": rue,
             "adresse": ", ".join(x for x in (rue, reste, cp + " " + ville) if x),
             "lat": round(float(lat), 5), "lon": round(float(lon), 5), "tel": tel,
             "url": SITE + "/" + slug}
        h = horaires(releve.get(ref, {}).get("opening_hours"))
        ferme = "Votre restaurant est actuellement fermé" in page
        if ferme:
            r["ferme"] = True
        elif h:
            r["h"] = h
        else:
            sans.append(nom)
        z = re.search(r"https://bookings\.zenchef\.com/results\?[^\"']+", page)
        if z and not ferme:
            r["zenchef"] = html.unescape(z.group(0))
        liste.append(r)
    liste.sort(key=lambda r: simple(r["n"]))
    with open(os.path.join(ICI, "restauration-buffalo-grill.json"), "w", encoding="utf-8") as f:
        f.write("[\n" + ",\n".join(json.dumps(r, ensure_ascii=False) for r in liste) + "\n]\n")
    print("%d restaurants, %d fermés provisoirement, %d réservables, sans horaires : %s"
          % (len(liste), sum("ferme" in r for r in liste), sum("zenchef" in r for r in liste), sans))


if __name__ == "__main__":
    main()
