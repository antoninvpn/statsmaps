#!/usr/bin/env python3
"""
LES RESTAURANTS EDDIE ROCKET'S (carte Restauration)
===================================================

Demande d'Antonin (01/01/2027), à partir de https://www.eddierockets.ie/locations
(son robots.txt autorise ces pages), en vérifiant s'il y en a hors d'Irlande.

  Irlande et Newry (Royaume-Uni) : le site officiel, une page par restaurant :
  adresse, téléphone, horaires, et la position du lien « Open in Google Maps ».
  Le site écrit souvent « 11:30PM » pour une ouverture à 11 h 30 : corrigé.

  Allemagne et Danemark : la même entreprise, sous le nom « Rocket's », dans des
  villages Center Parcs (HORS_IRLANDE) : rocketshamburgers.de et centerparcs.dk ;
  positions OpenStreetMap. Fermés, d'après les recherches du 01/01/2027 :
  Leipzig (absent du site de la galerie de la gare), Angleterre, pays de Galles,
  Espagne (Wikipédia).

Écrit scripts/restauration-eddie-rockets.json ; relancer ensuite
scripts/build_restauration.py et scripts/build_pages.py.
"""

import html
import json
import os
import re
import time
import urllib.error
import urllib.request

ICI = os.path.dirname(os.path.abspath(__file__))
SITE = "https://www.eddierockets.ie/"
JOURS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
VILLES = ["Blackrock", "Stillorgan", "Swords", "Citywest", "Arklow", "Athlone", "Carlow", "Celbridge",
          "Drogheda", "Kilkenny", "Killarney", "Mullingar", "Naas", "Newbridge", "Newry", "Portlaoise",
          "Tullamore", "Waterford"]

# La page de Phibsborough est vide : adresse, horaires et position d'OpenStreetMap.
PHIBSBOROUGH = {"v": {"fr": "Dublin", "en": "Dublin"}, "iso": "IRL", "rue": "Phibsborough Road",
                "adresse": "Phibsborough Road, Dublin 7", "lat": 53.36238, "lon": -6.27309,
                "h": [[0, 6, "12:00", "22:00"]]}
HORS_IRLANDE = [
    {"id": "eddie-rockets-allgau", "n": "Rocket’s", "v": {"fr": "Leutkirch im Allgäu", "en": "Leutkirch im Allgäu"},
     "iso": "DEU", "rue": "Center Parcs Park Allgäu",
     "adresse": "Center Parcs Park Allgäu, Allgäuallee 40, 88299 Leutkirch im Allgäu",
     "lat": 47.78362, "lon": 10.06303, "url": "https://www.rocketshamburgers.de/allgaeu",
     "tel": "+49 756 19095405", "h": [[0, 6, "11:30", "20:30"]]},
    {"id": "eddie-rockets-nordborg", "n": "Rocket’s", "v": {"fr": "Nordborg", "en": "Nordborg"},
     "iso": "DNK", "rue": "Center Parcs Nordborg Resort",
     "adresse": "Center Parcs Nordborg Resort, Resortet 1, 6430 Nordborg", "lat": 55.04602, "lon": 9.82153,
     "url": "https://www.centerparcs.dk/dk-da/danmark/fp_NO_naturresort-park-nordborg-resort/restauranter"},
]


class SansSuivre(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a):
        return None


def lire(adresse):
    r = urllib.request.Request(adresse, headers={"User-Agent": "map-data-script"})
    with urllib.request.urlopen(r, timeout=30) as f:
        return f.read().decode("utf-8")


def position(lien):
    """Le lien court de la page mène à une adresse qui contient la position."""
    try:
        urllib.request.build_opener(SansSuivre).open(
            urllib.request.Request(lien, headers={"User-Agent": "curl/8"}), timeout=20)
    except urllib.error.HTTPError as e:
        m = re.search(r"!3d(-?[\d.]+)!4d(-?[\d.]+)", e.headers.get("Location") or "")
        if m:
            return round(float(m.group(1)), 5), round(float(m.group(2)), 5)
    raise SystemExit("ERREUR : pas de position dans %s" % lien)


def heure(texte, ouverture):
    h, m, moment = re.fullmatch(r"(\d+):0?(\d\d)(AM|PM)", texte).groups()
    h = int(h)
    if h == 12:
        h = 0 if moment == "AM" else 12
    elif h < 12 and moment == "PM":
        h += 12
    if ouverture and h == 23:
        h = 11
    return "%02d:%s" % (h, m)


def horaires(texte):
    h = []
    for j, jour in enumerate(JOURS):
        m = re.search(jour + r"\s+(CLOSED|(\S+)\s+–\s+(\S+))", texte)
        if not m:
            raise SystemExit("ERREUR : horaires de %s" % texte[:80])
        if m.group(1) == "CLOSED":
            continue
        o, f = heure(m.group(2), True), heure(m.group(3), False)
        if h and h[-1][1] == j - 1 and h[-1][2:] == [o, f]:
            h[-1][1] = j
        else:
            h.append([j, j, o, f])
    return h


def main():
    accueil = lire(SITE + "locations")
    pages = sorted(set(re.findall(r'href="/([a-z-]+)#sk-lightbox', accueil)) | {"naas"})
    if len(pages) < 30:
        raise SystemExit("ERREUR : seulement %d pages" % len(pages))
    liste = []
    for page in pages:
        r = {"id": "eddie-rockets-" + page, "n": "Eddie Rocket’s", "url": SITE + page}
        code = lire(SITE + page)
        time.sleep(0.5)
        lien = re.search(r"https://maps\.app\.goo\.gl/\w+", code)
        if not lien:
            if page != "phibsborough":
                raise SystemExit("ERREUR : page vide : %s" % page)
            liste.append(dict(r, **PHIBSBOROUGH))
            continue
        t = re.sub(r"<(script|style|header|footer).*?</\1>", " ", code, flags=re.S)
        t = re.sub(r"[ \xa0]+", " ", html.unescape(re.sub(r"<[^>]+>", "\n", t)))
        t = re.sub(r"\s*\n\s*", "\n", t)
        adresse = re.search(r"\nEddie Rocket’s [^\n]+\n([^\n]+)\n", t).group(1)
        adresse = adresse.replace("Dublin22", "Dublin 22").replace("Dundrum 16", "Dublin 16").replace("'", "’")
        adresse = re.sub(r",(?=\S)", ", ", adresse)
        # Pas de lettre O dans les codes postaux irlandais : c'est un zéro.
        adresse = re.sub(r"(?<= )([A-Z]\d\d) (\w{4})$", lambda m: m.group(1) + " " + m.group(2).replace("O", "0"), adresse)
        tel = re.search(r"Call\s+(0[\d ]+)", t).group(1).strip()
        newry = page == "newry"
        ville = "Dublin" if re.search(r"Dublin \d", adresse) else next(v for v in VILLES if v in adresse)
        lat, lon = position(lien.group(0))
        r.update({"v": {"fr": ville, "en": ville}, "iso": "GBR" if newry else "IRL",
                  "rue": adresse.split(",")[0], "adresse": adresse, "lat": lat, "lon": lon,
                  "tel": ("+44 " if newry else "+353 ") + tel[1:], "h": horaires(t)})
        liste.append(r)
    liste += HORS_IRLANDE
    liste.sort(key=lambda r: (r["iso"], r["v"]["fr"], r["rue"]))
    with open(os.path.join(ICI, "restauration-eddie-rockets.json"), "w", encoding="utf-8") as f:
        f.write("[\n" + ",\n".join(json.dumps(r, ensure_ascii=False) for r in liste) + "\n]\n")
    print("%d restaurants Eddie Rocket's" % len(liste))


if __name__ == "__main__":
    main()
