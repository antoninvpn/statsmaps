#!/usr/bin/env python3
"""
LES McDONALD'S DU MONDE (carte Restauration)
============================================

Demande d'Antonin (26/12/2026) : tous les McDonald's, dans tous les pays de la
liste Wikipédia « List of countries with McDonald's restaurants ».

SOURCES
  - OpenStreetMap (licence ODbL) : positions, et parfois adresse et horaires ;
  - All The Places (licence CC0) : relevé hebdomadaire des sites officiels de
    McDonald's (adresse, téléphone, horaires, page du restaurant) ;
  - sites officiels lus directement : Ukraine, Indonésie, Géorgie, Honduras,
    Salvador, Nicaragua, Rép. dominicaine, Maurice ; et, recopiés à la main dans
    restauration-mcdonalds-complements.json, Moldavie, Fidji,
    Nouvelle-Calédonie ;
  - anciens relevés d'All The Places (ANCIENS) pour les pays dont le relevé du
    moment est vide ou incomplet (Afrique du Sud, Vietnam, Serbie…) ;
  - Photon (moteur d'adresses libre, données OpenStreetMap) : position des
    adresses d'Afrique du Sud et du Maroc, dont les listes officielles n'ont
    pas de coordonnées. Résultat gardé dans restauration-mcdonalds-positions.json ;
    ces points sont marqués « position approximative » ;
  - Inde (31/12/2026) : restauration-mcdonalds-inde.json, réuni une fois à partir
    d'Overture Maps (base libre, relevé du 16/12/2026, qui reprend les pages
    officielles des restaurants), de la liste de mcdindia.com (nord et est,
    donnée par Antonin) et d'OpenStreetMap ;
  - Wikipédia : la liste des pays et le nombre attendu dans chacun, qui sert
    à choisir la meilleure source pays par pays et à contrôler le résultat ;
  - GeoNames (CC BY 4.0) : le nom de la ville quand l'adresse n'en donne pas ;
  - Natural Earth : dans quel pays tombe chaque point.

Vérifié le 26/12/2026, tous les liens de l'article Wikipédia : beaucoup de
sites refusent les lectures automatiques (erreur 403 : Arabie saoudite, Koweït,
Norvège, Pakistan, Roumanie, Paraguay, La Réunion, Azerbaïdjan…) ou les
interdisent pour leur recherche de restaurants (Chine, mcdonaldsindia.com). On ne contourne
pas : OpenStreetMap et All The Places seulement, ces pays restent incomplets.
ATTENTION : mcdonaldsantilles.com (lien de Wikipédia) n'est plus à McDonald's,
c'est un blog allemand. Ne pas l'utiliser.

CE QUI EST LAISSÉ DE CÔTÉ : les pays quittés par McDonald's (Russie, Bélarus,
Kazakhstan, Sri Lanka…), les kiosques à glaces d'Amérique latine et les coins
McCafé, qui sont dans un restaurant déjà compté.

CE QUE LE SCRIPT ÉCRIT
  data/restauration/mcdonalds.json              tous les points (léger)
  data/restauration/mcdonalds/<pays>-<n>.json   les fiches, par paquets de 400,
                                                lues au clic seulement

Relancer : python3 scripts/build_mcdonalds.py
(--telecharger pour reprendre OpenStreetMap, Wikipédia, l'Ukraine et
l'Indonésie ; All The Places : changer RELEVES pour un relevé plus récent.)
"""

import collections
import html
import io
import json
import math
import os
import re
import shutil
import sys
import unicodedata
import urllib.parse
import urllib.request
import zipfile

ICI = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(ICI, ".cache-mcdonalds")
SORTIE = os.path.join(os.path.dirname(ICI), "data", "restauration")
sys.path.insert(0, ICI)
from build_hotels import ville_fr, PAYS_EN_PLUS as PAYS_HOTELS  # noqa: E402

PAQUET = 400
# Deux relevés : quand le plus récent est incomplet, on prend le précédent.
RELEVES = [("atp-12-12", "2026-12-12-13-32-53"), ("atp-12-05", "2026-12-05-13-32-33")]
ATP = "https://alltheplaces-data.openaddresses.io/runs/%s/output/%s.geojson"
ROBOTS_ATP = ["mcdonalds"] + ["mcdonalds_" + c for c in (
    "at be bg cy cz ee eg es fr gr gt hk il it jp kr latin_america lt lu lv ma mt my ph pl pt "
    "sk th tr us").split()]
# Relevés plus anciens, pour les pays mal servis par les deux derniers.
ANCIENS = [("mcdonalds", "2026-04-04-13-32-38"), ("mcdonalds_au", "2026-01-03-13-32-38"),
           ("mcdonalds_nz", "2026-04-04-13-32-38"), ("mcdonalds_pt", "2026-10-31-13-32-34"),
           ("mcdonalds_rs", "2026-07-04-13-32-25"), ("mcdonalds_si", "2026-07-04-13-32-25"),
           ("mcdonalds_za", "2026-07-04-13-32-25"), ("mcdonalds_vn", "2026-12-19-13-33-01"),
           ("mcdonalds_ma", "2026-12-19-13-33-01")]
OVERPASS = "https://overpass-api.de/api/interpreter"
NOMS = ["麦当劳", "McDonald's", "McDonald’s", "McDonalds", "Mc Donald's", "McDonald", "ماكدونالدز"]
REQUETES = {
    "osm.json": 'nwr["brand:wikidata"="Q38076"];',
    "osm_il.json": 'nwr["brand:wikidata"="Q12061542"];',      # McDonald's Israël
    "osm2.json": "(" + "".join('nwr["name"="%s"][!"brand:wikidata"];' % n for n in NOMS) +
                 'nwr["brand"="McDonald\'s"][!"brand:wikidata"];nwr["brand"="麦当劳"][!"brand:wikidata"];);',
}
AUTRES = {
    "wiki.txt": "https://en.wikipedia.org/w/index.php?title=List_of_countries_with_McDonald%27s_restaurants&action=raw",
    "ukraine.html": "https://restaurants.mcdonalds.ua/",
    "indonesie.html": "https://www.mcdonalds.co.id/location",
    "site-HND2.html": "https://www.mcdonalds.com.hn/restaurantes",
    "site-SLV2.html": "https://www.mcdonalds.com.sv/restaurantes",
    "site-NIC2.html": "https://www.mcdonalds.com.ni/restaurantes",
    "site-DOM2.html": "https://www.mcdonaldsrd.com/",
    "site-MUS.html": "https://www.mcdonalds.mu/our-location/",
    "site-GEO.json": "https://mcdonalds.ge/api/locations?limit=100",
    "ne.json": "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_admin_0_map_units.geojson",
    "cities1000.zip": "https://download.geonames.org/export/dump/cities1000.zip",
}

PAYS_EN_PLUS = dict(PAYS_HOTELS)
PAYS_EN_PLUS.update({
    "REU": {"fr": "La Réunion", "en": "Réunion", "d": "🇫🇷🇷🇪"},
    "GUF": {"fr": "Guyane", "en": "French Guiana", "d": "🇫🇷🇬🇫"},
    "NCL": {"fr": "Nouvelle-Calédonie", "en": "New Caledonia", "d": "🇫🇷🇳🇨"},
    "GUM": {"fr": "Guam", "en": "Guam", "d": "🇺🇸🇬🇺"},
    "ASM": {"fr": "Samoa américaines", "en": "American Samoa", "d": "🇺🇸🇦🇸"},
    "MNP": {"fr": "Îles Mariannes du Nord", "en": "Northern Mariana Islands", "d": "🇺🇸🇲🇵"},
    "CUW": {"fr": "Curaçao", "en": "Curaçao", "d": "🇳🇱🇨🇼"},
    "SXM": {"fr": "Sint Maarten", "en": "Sint Maarten", "d": "🇳🇱🇸🇽"},
    "GIB": {"fr": "Gibraltar", "en": "Gibraltar", "d": "🇬🇧🇬🇮"},
    "JEY": {"fr": "Jersey", "en": "Jersey", "d": "🇬🇧🇯🇪"},
    "IMN": {"fr": "Île de Man", "en": "Isle of Man", "d": "🇬🇧🇮🇲"},
})

# Noms de Wikipédia que Natural Earth écrit autrement.
ISO_WIKI = {
    "United States": "USA", "U.S. Virgin Islands": "VIR", "Hong Kong": "HKG", "Macau": "MAC",
    "Bahamas": "BHS", "China": "CHN", "Serbia": "SRB", "Martinique": "MTQ", "Guadeloupe": "GLP",
    "Réunion": "REU", "French Guiana": "GUF", "Saint Martin": "MAF", "Curaçao": "CUW",
    "Czech Republic": "CZE", "Netherlands": "NLD", "Taiwan": "TWN", "Georgia": "GEO"}

# Choix de villes d'Antonin, valables dans les deux langues.
TOPONYMES = {"Kiev": "Kyiv", "Odessa": "Odesa", "Bombay": "Mumbai", "Madras": "Chennai",
             "Calcutta": "Kolkata", "Cochin": "Kochi", "Pusan": "Busan", "Canton": "Guangzhou"}
# Seulement dans leur pays : Odessa (Texas), Canton (Ohio) ou Madras (Oregon) gardent leur nom.
PAYS_TOPONYMES = {"Kyiv": "UKR", "Odesa": "UKR", "Mumbai": "IND", "Chennai": "IND", "Kolkata": "IND",
                  "Kochi": "IND", "Busan": "KOR", "Guangzhou": "CHN"}


def toponyme(ville, iso):
    choisi = TOPONYMES.get(ville)
    return choisi if choisi and PAYS_TOPONYMES[choisi] == iso else ville


# Restaurants au bord d'une frontière, que Natural Earth (trop grossier) met du
# mauvais côté. Antonin a signalé celui de Saint-Martin (26/12/2026) ; les 187
# restaurants à moins de 2 km d'une frontière ont alors été contrôlés un par un
# avec OpenStreetMap (Nominatim).
FRONTALIERS = [
    (-63.04146, 18.05329, "SXM"),      # Lower Prince's Quarter, côté néerlandais
    (-116.62556, 32.57194, "MEX"),     # Tecate
    (-122.73371, 48.99368, "USA"),     # Blaine
    (-67.28319, 45.18413, "USA"),      # Calais (Maine)
    (6.36356, 49.54668, "LUX"),        # Remich
    (5.88709, 49.63909, "BEL"),        # Sterpenich
    (5.95533, 49.47633, "FRA"),        # Audun-le-Tiche
    (5.80547, 49.54734, "FRA"),        # Mont-Saint-Martin
    (3.65919, 50.40029, "FRA"),        # Quiévrechain
    (34.96551, 29.55375, "ISR"),       # Eilat
    (55.78194, 24.22249, "ARE"),       # Al Ain
    (55.77851, 24.27434, "ARE"),       # Al Ain, Al Hili
]
# Les villes que les sources écrivent dans la langue du pays : (français, anglais).
DEUX_LANGUES = {
    "Beograd": ("Belgrade", "Belgrade"), "Wien": ("Vienne", "Vienna"), "München": ("Munich", "Munich"),
    "Köln": ("Cologne", "Cologne"), "Nürnberg": ("Nuremberg", "Nuremberg"), "Hamburg": ("Hambourg", "Hamburg"),
    "Hannover": ("Hanovre", "Hanover"), "Dresden": ("Dresde", "Dresden"), "Mainz": ("Mayence", "Mainz"),
    "Aachen": ("Aix-la-Chapelle", "Aachen"), "Regensburg": ("Ratisbonne", "Regensburg"),
    "Trier": ("Trèves", "Trier"), "Bremen": ("Brême", "Bremen"), "Braunschweig": ("Brunswick", "Brunswick"),
    "Roma": ("Rome", "Rome"), "Milano": ("Milan", "Milan"), "Napoli": ("Naples", "Naples"),
    "Torino": ("Turin", "Turin"), "Firenze": ("Florence", "Florence"), "Venezia": ("Venise", "Venice"),
    "Genova": ("Gênes", "Genoa"), "Bologna": ("Bologne", "Bologna"), "Padova": ("Padoue", "Padua"),
    "Verona": ("Vérone", "Verona"), "Palermo": ("Palerme", "Palermo"), "Mantova": ("Mantoue", "Mantua"),
    "Siracusa": ("Syracuse", "Syracuse"), "Catania": ("Catane", "Catania"),
    "Warszawa": ("Varsovie", "Warsaw"), "Kraków": ("Cracovie", "Kraków"), "Gdańsk": ("Gdansk", "Gdańsk"),
    "Praha": ("Prague", "Prague"), "București": ("Bucarest", "Bucharest"), "Lisboa": ("Lisbonne", "Lisbon"),
    "Sevilla": ("Séville", "Seville"), "Zaragoza": ("Saragosse", "Zaragoza"), "Barcelona": ("Barcelone", "Barcelona"),
    "Valencia": ("Valence", "Valencia"), "Córdoba": ("Cordoue", "Córdoba"), "Granada": ("Grenade", "Granada"),
    "København": ("Copenhague", "Copenhagen"), "Göteborg": ("Göteborg", "Gothenburg"),
    "Bruxelles": ("Bruxelles", "Brussels"), "Antwerpen": ("Anvers", "Antwerp"), "Gent": ("Gand", "Ghent"),
    "Brugge": ("Bruges", "Bruges"), "Den Haag": ("La Haye", "The Hague"), "Genève": ("Genève", "Geneva"),
    "Zürich": ("Zurich", "Zurich"), "Luzern": ("Lucerne", "Lucerne"), "Basel": ("Bâle", "Basel"),
    "Bern": ("Berne", "Bern"), "Helsinki": ("Helsinki", "Helsinki"), "Athina": ("Athènes", "Athens"),
}
# Ailleurs, ces noms sont ceux d'autres villes (Granada au Nicaragua…).
PAYS_DEUX_LANGUES = {"SRB", "AUT", "DEU", "ITA", "POL", "CZE", "ROU", "PRT", "ESP", "DNK", "SWE",
                     "BEL", "NLD", "CHE", "GRC", "FIN"}
NUMERO_AVANT = {"USA", "CAN", "GBR", "IRL", "FRA", "AUS", "NZL", "ZAF", "IND", "PHL", "SGP", "MYS",
                "HKG", "THA", "LUX", "MCO", "REU", "GLP", "MTQ", "GUF", "PRI", "GUM", "MAR", "EGY",
                "PAK", "JEY", "IMN", "GIB", "MLT", "ISR", "NCL", "PYF", "MAF", "VIR"}
KIOSQUE = re.compile(r"\b(CK\d*|CKR\d*|CDP|KIOSK|KIOSKO|KIOSCO|QUIOSQUE|DESSERTS?|BALCAO|BALCÃO|FECHAD[AO]|"
                     r"CERRADO|MODULO|MÓDULO|POSTRES?|HELADOS?|COLD|ICE|ISLA)\b|_DESSERT", re.I)
LATINS = {"BRA", "ARG", "CHL", "ECU", "URY", "VEN", "CRI", "PAN", "COL", "MEX", "PER", "PRI"}
SANS_SIGNES = {"IND"}      # Thāne -> Thane
ARABES = {"SAU", "EGY", "JOR", "KWT", "QAT", "BHR", "OMN", "ARE", "LBN"}
# Fermés depuis les relevés (pays, longitude, latitude) : enlevés de toutes les sources, à 150 m près.
FERMES = [
    ("FRA", 4.40008, 45.44315),      # Saint-Étienne, gare de Châteaucreux : fermé le 31/12/2026 (Antonin, presse)
]
JOURS = {"Mo": 0, "Tu": 1, "We": 2, "Th": 3, "Fr": 4, "Sa": 5, "Su": 6}


# --- 1. Télécharger ---------------------------------------------------------

def telecharger(adresse, fichier, donnees=None):
    chemin = os.path.join(CACHE, fichier)
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    if os.path.exists(chemin) and not ("--telecharger" in sys.argv and
                                       (fichier in REQUETES or fichier in
                                        ("wiki.txt", "ukraine.html", "indonesie.html")
                                        or fichier.startswith("site-"))):
        return
    print("Téléchargement :", fichier)
    r = urllib.request.Request(adresse, donnees, {"User-Agent": "Mozilla/5.0 (compatible; map-data-script)"})
    with urllib.request.urlopen(r, timeout=300) as f, open(chemin + ".tmp", "wb") as s:
        shutil.copyfileobj(f, s)
    os.replace(chemin + ".tmp", chemin)


def tout_telecharger():
    for f, q in REQUETES.items():
        q = "[out:json][timeout:280][maxsize:1073741824];" + q + "out center tags;"
        telecharger(OVERPASS, f, urllib.parse.urlencode({"data": q}).encode())
    for f, u in AUTRES.items():
        telecharger(u, f)
    for dossier, releve in RELEVES:
        for r in ROBOTS_ATP:
            telecharger(ATP % (releve, r), dossier + "/" + r + ".geojson")
    for r, releve in ANCIENS:
        telecharger(ATP % (releve, r), "anciens/%s@%s.geojson" % (r, releve))


def lire(fichier):
    with open(os.path.join(CACHE, fichier), encoding="utf-8") as f:
        return f.read()


# --- 2. Dans quel pays ? ----------------------------------------------------

class Pays:
    """Les frontières de Natural Earth, rangées par bandes d'un dixième de
    degré de latitude : on ne regarde que les segments à la hauteur du point."""
    PAS = 0.1

    def __init__(self):
        self.bandes = collections.defaultdict(lambda: collections.defaultdict(list))
        self.iso2, self.noms = {}, {}
        for f in json.loads(lire("ne.json"))["features"]:
            p = f["properties"]
            a = p["ADM0_A3"]
            if a == "FRA" and p["ISO_A3"] in ("GUF", "MTQ", "GLP", "REU", "MYT"):
                a = p["ISO_A3"]
            # Droit international : Chypre et le Sahara… comme sur le reste du site.
            a = {"CYN": "CYP", "CNM": "CYP", "ESB": "CYP", "WSB": "CYP", "USG": "CUB",
                 "PSX": "WBG", "KOS": "UVK"}.get(a, a)   # Palestine, Kosovo : les codes du site (data/pays.json)
            self.noms[p["NAME_EN"]] = a
            self.noms.setdefault(p["ADMIN"], a)
            if len(p.get("ISO_A2") or "") == 2 and p["ISO_A2"] != "-9":
                self.iso2[p["ISO_A2"]] = a
            g = f["geometry"]
            for poly in g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]:
                for anneau in poly:
                    for p1, p2 in zip(anneau, anneau[1:]):
                        s = (p1[0], p1[1], p2[0], p2[1])
                        b1 = math.floor(min(s[1], s[3]) / self.PAS)
                        for b in range(b1, math.floor(max(s[1], s[3]) / self.PAS) + 1):
                            self.bandes[b][a].append(s)
        self.iso2.update({"FR": "FRA", "NO": "NOR", "GB": "GBR", "NL": "NLD", "TW": "TWN", "RS": "SRB", "CN": "CHN", "BE": "BEL", "GE": "GEO", "PT": "PRT"})
        self.noms.update(ISO_WIKI)

    def trouver(self, x, y):
        if -5.37 < x < -5.335 and 36.1 < y < 36.1545:       # trop petit pour Natural Earth
            return "GIB"
        for lon, lat, iso in FRONTALIERS:
            if abs(y - lat) < 0.003 and distance((x, y), (lon, lat)) < 250:
                return iso
        b = math.floor(y / self.PAS)
        for a, segments in self.bandes[b].items():
            dedans = False
            for x1, y1, x2, y2 in segments:
                if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
                    dedans = not dedans
            if dedans:
                return a
        # Au bord de l'eau : le pays le plus proche, à moins de 15 km.
        mieux, dmin = None, 0.135 ** 2
        c = math.cos(math.radians(y))
        for k in (b - 1, b, b + 1):
            for a, segments in self.bandes[k].items():
                for x1, y1, x2, y2 in segments:
                    dx, dy, px, py = (x2 - x1) * c, y2 - y1, (x - x1) * c, y - y1
                    l2 = dx * dx + dy * dy
                    t = max(0, min(1, (px * dx + py * dy) / l2)) if l2 else 0
                    d = (px - t * dx) ** 2 + (py - t * dy) ** 2
                    if d < dmin:
                        mieux, dmin = a, d
        return mieux


def distance(a, b):
    return 111195 * math.hypot((a[0] - b[0]) * math.cos(math.radians(a[1])), a[1] - b[1])


class Grille:
    """Pour trouver vite les voisins d'un point."""
    def __init__(self, liste=(), pas=0.01):
        self.pas, self.cases = pas, collections.defaultdict(list)
        for r in liste:
            self.ajouter(r)

    def ajouter(self, r):
        self.cases[math.floor(r["p"][0] / self.pas), math.floor(r["p"][1] / self.pas)].append(r)

    def voisins(self, p, rayon):
        a, b = math.floor(p[0] / self.pas), math.floor(p[1] / self.pas)
        nx = math.ceil(rayon / 111195 / self.pas / max(0.1, math.cos(math.radians(p[1]))))
        ny = math.ceil(rayon / 111195 / self.pas)
        trouves = [(distance(p, r["p"]), i, r) for x in range(a - nx, a + nx + 1)
                   for y in range(b - ny, b + ny + 1) for i, r in enumerate(self.cases.get((x, y), ()))]
        return [r for d, _, r in sorted(trouves, key=lambda q: q[:2]) if d <= rayon]


# --- 3. Horaires ------------------------------------------------------------

def lire_horaires(texte):
    """« Mo-Th,Su 05:00-23:00; Fr-Sa 05:00-24:00 » -> [[0,3,…],[4,5,…],…].
    Rien si c'est plus compliqué : mieux vaut pas d'horaires que des faux."""
    if not texte:
        return None
    texte = texte.strip()
    if texte == "24/7":
        return [[0, 6, "00:00", "24:00"]]
    semaine = [None] * 7
    for regle in texte.split(";"):
        regle = regle.strip()
        if not regle or regle.startswith("PH") or regle.startswith("SH"):
            continue
        q = re.fullmatch(r"(?:((?:[A-Z][a-z](?:-[A-Z][a-z])?,?\s*)+)(?:,\s*PH)?\s+)?"
                         r"(off|closed|24/7|\d\d?:\d\d\s*-\s*\d\d?:\d\d(?:\s*,\s*\d\d?:\d\d\s*-\s*\d\d?:\d\d)*)",
                         regle.replace(",PH", "").replace("PH,", ""))
        if not q:
            return None
        jours = []
        for bout in re.split(r"[,\s]+", (q.group(1) or "Mo-Su").strip(" ,")):
            j = bout.split("-")
            if any(x not in JOURS for x in j):
                return None
            a, b = JOURS[j[0]], JOURS[j[-1]]
            jours += [x % 7 for x in range(a, b + 1 if b >= a else b + 8)]
        if q.group(2) in ("off", "closed"):
            plages = []
        elif q.group(2) == "24/7":
            plages = [("00:00", "24:00")]
        else:
            plages = [tuple(h.strip().zfill(5) for h in x.split("-")) for x in q.group(2).split(",")]
        for j in jours:
            semaine[j] = plages
    return grouper(semaine)


def recoller_minuit(semaine):
    """Les sites coupent la nuit en deux : samedi 10:00-24:00 puis dimanche
    00:00-02:00. On écrit samedi 10:00-02:00."""
    avant = [list(j or ()) for j in semaine]
    apres = [list(j) for j in avant]
    for j in range(7):
        veille = avant[j - 1]
        if (len(avant[j]) and avant[j][0][0] == "00:00" and avant[j][0][1] <= "08:00"
                and avant[j][0][1] != "00:00" and veille):
            ouvre, ferme = veille[-1]
            if ferme in ("24:00", "00:00") and ouvre != "00:00":
                apres[j - 1][-1] = (ouvre, avant[j][0][1])
                apres[j].remove(avant[j][0])
            elif ferme < ouvre:              # déjà écrit la veille
                apres[j].remove(avant[j][0])
    return apres


def grouper(semaine):
    semaine = recoller_minuit(semaine)
    h = []
    j = 0
    while j < 7:
        k = j
        while k < 6 and semaine[k + 1] == semaine[j]:
            k += 1
        for a, b in semaine[j] or ():
            if a > "24:00" or b > "30:00":
                return None
            if a == b:                       # « 00:00-00:00 » : toute la journée
                a, b = "00:00", "24:00"
            if b == "24:00" and a != "00:00":
                b = "00:00"
            h.append([j, k, a, b])
        j = k + 1
    return h or None


# --- 4. Lire chaque source ---------------------------------------------------
# Un restaurant : p (lon, lat), iso, ville, rue, adresse, tel, h, url, nom.

def propre(t):
    t = unicodedata.normalize("NFKC", html.unescape(str(t or "")))
    t = re.sub(r"\s+", " ", t).strip(" ,;")
    return "" if t.lower() in ("null", "none", "n/a", "-") else t


def sans_majuscules(t):
    """PAMIR DRIVE -> Pamir Drive (les codes postaux restent en capitales)."""
    if len(t) < 5 or not t.isupper() or not latin(t):
        return t
    return re.sub(r"[^\W\d]+(?:['’][^\W\d]+)*", lambda m: m.group(0).capitalize()
                  if not (m.start() and t[m.start() - 1].isdigit()) else m.group(0), t)


def bonne_url(u):
    u = propre(u).split(";")[0]
    if u and not u.startswith("http"):
        u = "https://" + u
    d = urllib.parse.urlparse(u).netloc.lower()
    return u if re.search(r"mcd|macd", d) and not re.search(r"\.(ru|by|su)$", d) else ""


def fiche(t, iso):
    """D'après des étiquettes OpenStreetMap (All The Places a les mêmes)."""
    rue, num = propre(t.get("addr:street")), propre(t.get("addr:housenumber"))
    if rue and num:
        rue = num + " " + rue if iso in NUMERO_AVANT else rue + " " + num
    rue = propre(t.get("addr:street_address")) or rue
    rue = sans_majuscules(rue)
    ville, cp = sans_majuscules(propre(t.get("addr:city"))), propre(t.get("addr:postcode"))
    if ville and rue.startswith(ville + ", "):
        rue = rue[len(ville) + 2:]
    plein = propre(t.get("addr:full"))
    if not plein and rue:
        fin = (ville + ", " + propre(t.get("addr:state")) + " " + cp if iso in ("USA", "CAN", "AUS")
               else ville + " " + cp if iso in ("GBR", "IRL", "JEY", "IMN") else cp + " " + ville)
        plein = rue + (", " + propre(fin) if propre(fin) else "")
    return {
        "iso": iso, "ville": ville, "rue": rue or propre(t.get("branch")) or plein, "adresse": plein,
        "tel": propre(t.get("phone") or t.get("contact:phone")).split(";")[0].strip(),
        "h": lire_horaires(t.get("opening_hours")),
        "url": bonne_url(t.get("website") or t.get("contact:website")),
    }


def osm(pays):
    vus, liste = set(), []
    for f in REQUETES:
        for x in json.loads(lire(f))["elements"]:
            t, c = x["tags"], x.get("center") or x
            if "lon" not in c or (x["type"], x["id"]) in vus:
                continue
            if "fast_food" not in t.get("amenity", "") and not (f != "osm2.json" and t.get("amenity") == "restaurant"):
                continue
            vus.add((x["type"], x["id"]))
            iso = pays.trouver(c["lon"], c["lat"])
            liste.append(dict(fiche(t, iso), p=(c["lon"], c["lat"])))
    return liste


def features(chemin):
    if not os.path.exists(os.path.join(CACHE, chemin)):
        return []
    brut = lire(chemin)
    try:
        return json.loads(brut)["features"]
    except ValueError:                      # relevé coupé avant la fin
        liste = []
        for ligne in brut.splitlines():
            try:
                x = json.loads(ligne.strip().rstrip(","))
            except ValueError:
                continue
            if isinstance(x, dict) and x.get("type") == "Feature":
                liste.append(x)
        return liste


def all_the_places(pays):
    """Plusieurs relevés peuvent couvrir le même pays : on garde le plus
    complet ; à 3 % près, le plus récent (l'ordre de la liste)."""
    with open(os.path.join(ICI, "restauration-mcdonalds-positions.json"), encoding="utf-8") as f:
        positions = json.load(f)
    releves = [(r, d + "/" + r + ".geojson") for d, _ in RELEVES for r in ROBOTS_ATP]
    releves += [(r, "anciens/%s@%s.geojson" % (r, d)) for r, d in ANCIENS]
    meilleurs = {}
    for r, fichier in releves:
        par_pays = collections.defaultdict(list)
        for x in features(fichier):
            f = lire_atp(x, pays, positions)
            if f:
                par_pays[f["iso"]].append(f)
        for iso, liste in par_pays.items():
            if len(liste) > 1.03 * len(meilleurs.get(iso, ())):
                meilleurs[iso] = liste
    return [f for liste in meilleurs.values() for f in liste]


def lire_atp(x, pays, positions):
    t, g = x["properties"], x.get("geometry")
    if t.get("amenity") == "cafe":
        return None
    approche = False
    if g:
        p = tuple(g["coordinates"][:2])
    else:
        p, precision = positions.get("%s|%s" % (t.get("addr:country"), t.get("addr:full", "")), (None, None))
        if not p:
            return None
        p, approche = tuple(p), precision != "plus code"      # un « plus code » est exact
    annonce = pays.iso2.get(t.get("addr:country"))
    iso = pays.trouver(*p)
    # Position absurde (en mer, dans un autre pays) : on l'écarte. Les
    # territoires (Guadeloupe, Monaco…) priment sur le pays annoncé.
    if iso is None or (annonce and iso != annonce and iso not in
                       ("GLP", "MTQ", "GUF", "REU", "MCO", "LIE", "AND", "JEY", "IMN", "PRI", "GUM", "VIR", "MAF")):
        return None
    if iso in LATINS and KIOSQUE.search(t.get("name", "")):
        return None
    f = dict(fiche(t, iso), p=p, approche=approche)
    if iso in LATINS and not f["rue"]:
        f["rue"] = re.sub(r"\s*[-–]+\s*\w{2,4}\s*$|^\w{3}\s*[-–]\s*", "", propre(t.get("name"))).title()
    if iso == "ZAF":                    # « McDonald's Jabulani Mall »
        f["rue"] = re.sub(r"^McDonald.?s\s*", "", propre(t.get("name")))
        f["adresse"] = re.sub(r", South Africa$", "", f["adresse"])
    return f


def officiel(iso, p, rue, adresse, tel, h, url, ville=""):
    return {"iso": iso, "p": p, "ville": ville, "rue": propre(rue), "adresse": propre(adresse),
            "tel": propre(tel), "h": h, "url": url}


def nombre_abime(v):
    """« 12134547249498200 » pour 12.134547249498200 (site du Nicaragua)."""
    v = str(v).strip()
    if "." not in v and len(v) > 6:
        n = 3 if v.startswith("-") else 2
        v = v[:n] + "." + v[n:]
    return float(v)


def amerique_centrale(iso, fichier, indicatif, url):
    JOURS_ES = ["lunes", "martes", "miercoles", "jueves", "viernes", "sabado", "domingo"]
    page = json.loads(html.unescape(re.search(r'data-page="([^"]+)"', lire(fichier)).group(1)))
    liste = []
    for r in page["props"]["restaurants"]:
        semaine = [[] for _ in range(7)]
        for bloc in r["horarios"]:
            if bloc["name"] == "Restaurante":
                for x in bloc["horarios"]:
                    j = sans_accents(x["description"]).strip()
                    if j in JOURS_ES and x["active"] and x["start_time"] and x["end_time"]:
                        semaine[JOURS_ES.index(j)] = [(x["start_time"][:5], x["end_time"][:5])]
        nom = re.sub(r"^McDonald.?s\s*", "", r["name"])
        liste.append(officiel(iso, (nombre_abime(r["longitude"]), nombre_abime(r["latitude"])), nom,
                              r["address"], "%s %s" % (indicatif, r["phone"]) if r["phone"] else "",
                              grouper(semaine), url))
    return liste


def georgie():
    liste = []
    for x in json.loads(lire("site-GEO.json"))["items"]:
        p = x["location"]["coordinates"]
        if len(p) == 2:                    # un restaurant (Batoumi) n'a pas de position
            liste.append(officiel("GEO", tuple(p), x["address"]["en"], x["address"]["en"],
                                  "+995 " + x["phoneNumber"].strip(), None, "https://mcdonalds.ge/"))
    return liste


def republique_dominicaine():
    """Le site donne un lien Google Maps par restaurant, avec sa position. Les
    « Centros de postres » (comptoirs à glaces), à la fin, sont laissés de côté."""
    liste = []
    page = lire("site-DOM2.html")
    for lien, nom in re.findall(r'<a [^>]*href="([^"]*maps[^"]*)"[^>]*>(.*?)</a>', page, re.S):
        nom = propre(re.sub(r"<[^>]+>", "", nom)).strip("| ")
        if "maps/search" in lien:           # le premier comptoir à glaces
            break
        q = re.search(r"!3d(-?[\d.]+)!4d(-?[\d.]+)", lien)
        if q:
            liste.append(officiel("DOM", (float(q[2]), float(q[1])), nom, "", "", None, "https://www.mcdonaldsrd.com/"))
    return liste


def maurice():
    page = lire("site-MUS.html")
    texte = re.sub(r"(?s)<(script|style|svg).*?</\1>", " ", page)
    texte = propre(re.sub(r"<[^>]+>", " ", texte)).replace("’", "'")
    liste = []
    for m in re.finditer(r'"title":\s*(?:&quot;|")(.*?)(?:&quot;|"),\s*"item_type".*?'
                         r'"marker_latitude":\s*"(-?[\d.]+)",\s*"marker_longitude":\s*"(-?[\d.]+)"', page, re.S):
        nom = propre(m[1]).replace("\\u2019", "'").replace("’", "'")
        bloc = re.search(re.escape(nom) + r"[^:]{0,60}?, Mauritius\s*([\d ]*?)\s*\|?\s*Opening Hours(.{0,420})", texte)
        h, tel = None, ""
        if bloc:
            tel = bloc[1].strip()
            jours = re.findall(r"(?:Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)day (\d\d:\d\d) . (\d\d:\d\d)", bloc[2])[:7]
            h = grouper([[j] for j in jours]) if len(jours) == 7 else None
        rue = re.sub(r"^McDonald's\s*", "", nom)
        liste.append(officiel("MUS", (float(m[3]), float(m[2])), rue, rue + ", Mauritius",
                              "+230 " + tel if tel else "", h, "https://www.mcdonalds.mu/our-location/"))
    return liste


def complements():
    with open(os.path.join(ICI, "restauration-mcdonalds-complements.json"), encoding="utf-8") as f:
        return [officiel(r["iso"], tuple(r["p"]), r["rue"], r["adresse"], r["tel"], lire_horaires(r["oh"]),
                         r["url"], r["ville"]) for r in json.load(f)]


VILLES_INDE = {"New Delhi": "Delhi", "Dwarka": "Delhi", "Sahibzada Ajit Singh Nagar": "Mohali", "Gurgaon": "Gurugram"}


def inde(o):
    """La liste réunie à la main ; OpenStreetMap donne la position exacte et les
    horaires quand il a le même restaurant à moins de 250 m."""
    with open(os.path.join(ICI, "restauration-mcdonalds-inde.json"), encoding="utf-8") as f:
        liste = json.load(f)
    exacts, flous = [], []
    for r in liste:
        x = officiel("IND", tuple(r["p"]), rue_courte(r["adresse"]), r["adresse"], r["tel"], None,
                     "https://mcdindia.com/", VILLES_INDE.get(r["ville"], r["ville"]))
        x["approche"] = bool(r.get("approche"))
        (flous if x["approche"] else exacts).append(x)
    maries, seuls, autres = marier([dict(x, approche=False) for x in exacts], o)
    tout = maries + seuls + flous
    g = Grille(tout)
    return tout + [r for r in autres if not g.voisins(r["p"], 300)]


def rue_courte(adresse):
    """Dans une longue adresse indienne, le morceau utile : le centre
    commercial, la station ou la rue, pas « Shop No. 12, Ground Floor »."""
    morceaux = [propre(x) for x in re.split(r"[,.](?=\s|[A-Z])", adresse) if len(propre(x)) > 4]
    for motif in (r"\b(mall|plaza|cinema|metro|airport|railway|station|complex|cent(er|re)|square|walk|building|tower|market)\b",
                  r"\b(road|rd|marg|highway|nh|street|expressway|nagar|sector|village)\b"):
        for x in morceaux:
            if re.search(motif, x, re.I) and not re.match(r"(shop|unit|plot)\b[^a-z]*(no)?[^a-z]*$", x, re.I):
                return x
    utiles = [x for x in morceaux if not re.search(r"\b(floor|shop|unit|plot|gr flr)\b", x, re.I)]
    return (utiles or morceaux or [adresse])[0]


def ukraine():
    m = re.search(r'const geoJson = JSON\.parse\((".*?[^\\]")\);', lire("ukraine.html"), re.S)
    liste = []
    for r in json.loads(json.loads(m.group(1)))["restaurants"]:
        s = [[tuple(x.split("-"))] if x and "-" in x else [] for x in r.get("worktime") or [None] * 7]
        # Relevé la semaine de Noël : jeudi 24 et vendredi 25 avaient des
        # horaires de fête. On leur donne ceux du mercredi.
        s[3] = s[4] = s[2]
        liste.append({"iso": "UKR", "p": (float(r["longitude"]), float(r["latitude"])), "ville": "",
                      "rue": propre(r["address"]), "adresse": propre(r["address"]) + ", " + propre(r["city"]),
                      "tel": re.sub(r"^800", "0 800", propre(r.get("telephone"))), "h": grouper(s),
                      "url": "https://restaurants.mcdonalds.ua/" + r["slug"]})
    return liste


def indonesie(pays):
    m = re.search(r"var geojson = (\[\{.*?\}\]);?\s*\n", lire("indonesie.html"), re.S)
    liste = []
    for x in json.JSONDecoder().raw_decode(lire("indonesie.html"), m.start(1))[0][0]["features"]:
        q = x["properties"]
        # Le site écrit parfois « -3.975.034 » pour -3.975034.
        try:
            p = tuple(float(re.sub(r"(?<=\.)(\d+)\.", r"\1", str(c).strip(" ,"))) for c in x["geometry"]["coordinates"])
        except ValueError:
            continue
        if pays.trouver(*p) != "IDN":
            continue
        h = re.match(r"(\d\d)[:.](\d\d)\s*-\s*(\d\d)[:.](\d\d)", q.get("hours") or "")
        tous = (q.get("days") or "").lower().replace(" ", "") == "senin-minggu"
        liste.append({"iso": "IDN", "p": p, "ville": "",
                      "rue": propre(re.sub(r"^McDonald.?s\s*", "", q["merchant"])), "adresse": propre(q["crossStreet"]),
                      "tel": propre(q.get("telephone")),
                      "h": grouper([[(h[1] + ":" + h[2], h[3] + ":" + h[4])]] * 7) if h and tous else None,
                      "url": "https://www.mcdonalds.co.id/location"})
    return liste


def wikipedia(pays):
    t = lire("wiki.txt")
    s = t[t.index("== Countries and territories with at"):t.index("== Former locations")]
    attendu = {}
    for ligne in re.split(r"\n\|-[^\n]*", s)[1:]:
        cases = [x.strip() for x in re.split(r"\n\s*\|(?!\})", ligne)]
        nom = re.search(r"\[\[(?:[^\]|]*\|)?([^\]]+)\]\]", ligne)
        for x in cases[3:7]:
            q = re.fullmatch(r"(?:[^|]*\|)?\s*([\d,]+)\s*(?:<ref.*|\{\{.*)?", x, re.S)
            if q and nom:
                attendu[pays.noms.get(nom.group(1), nom.group(1))] = int(q.group(1).replace(",", ""))
                break
    return attendu


# --- 5. Réunir ----------------------------------------------------------------

def sans_doubles(liste, rayon):
    g, gardes = Grille(), []
    # Les fiches les plus remplies d'abord.
    for r in sorted(liste, key=lambda r: -sum(bool(r[k]) for k in ("adresse", "tel", "h", "url"))):
        if not g.voisins(r["p"], rayon):
            g.ajouter(r)
            gardes.append(r)
    return gardes


def marier(officiels, o):
    """Apparie les deux listes (moins de 250 m). Position d'OpenStreetMap,
    renseignements du site officiel, complétés par OpenStreetMap."""
    g, pris, maries, seuls = Grille(o), set(), [], []
    # Positions approximatives : la paire la plus proche d'abord. Au-delà d'un
    # kilomètre, c'est sans doute le même restaurant mais ce n'est pas sûr : on
    # garde le point d'OpenStreetMap sans lui donner l'adresse officielle.
    flous = [r for r in officiels if r.get("approche")]
    paires = sorted(((distance(r["p"], v["p"]), i, id(v), r, v) for i, r in enumerate(flous)
                     for v in g.voisins(r["p"], 2500)), key=lambda q: q[:3])
    faits = set()
    for d, i, _, r, v in paires:
        if i in faits or id(v) in pris:
            continue
        faits.add(i)
        pris.add(id(v))
        maries.append(dict({k: r[k] or v[k] for k in v}, p=v["p"]) if d < 1000 else v)
    seuls = [r for i, r in enumerate(flous) if i not in faits]
    for r in officiels:
        if r.get("approche"):
            continue
        v = next((x for x in g.voisins(r["p"], 250) if id(x) not in pris), None)
        if v is None:
            seuls.append(r)
            continue
        pris.add(id(v))
        m = {k: r[k] or v[k] for k in v}
        m["p"] = v["p"]
        maries.append(m)
    return maries, seuls, [x for x in o if id(x) not in pris]


def choisir(iso, officiels, o, attendu):
    """La combinaison la plus proche du nombre attendu ; à égalité (à 4 %
    près), la liste officielle seule."""
    maries, seuls, autres = marier(officiels, o)
    # Un restaurant isolé d'une liste, à moins de 400 m d'un déjà pris, est
    # presque toujours le même, mal placé.
    g = Grille(maries + autres)
    seuls_nets = [r for r in seuls if not g.voisins(r["p"], 400)]
    g = Grille(maries + seuls)
    autres_nets = [r for r in autres if not g.voisins(r["p"], 400)]
    choix = [("site officiel", maries + seuls), ("OpenStreetMap", maries + autres),
             ("les deux", maries + seuls + autres_nets), ("les deux", maries + autres + seuls_nets)]
    choix = [c for c in choix if c[1]] or choix[:1]
    ecarts = [max(0, abs(len(c) - attendu) / attendu - 0.04) for _, c in choix]
    return choix[ecarts.index(min(ecarts))]


# --- 6. Les villes -------------------------------------------------------------

def latin(t):
    return bool(t) and all("LATIN" in unicodedata.name(c, "") for c in t if c.isalpha())


class Villes:
    def __init__(self, pays):
        self.g = Grille(pas=0.1)
        with zipfile.ZipFile(os.path.join(CACHE, "cities1000.zip")) as z:
            for ligne in io.TextIOWrapper(z.open("cities1000.txt"), encoding="utf-8"):
                c = ligne.split("\t")
                if c[7] in ("PPLX", "PPLH", "PPLQ", "PPLW"):   # quartiers, villes disparues
                    continue
                self.g.ajouter({"p": (float(c[5]), float(c[4])), "n": c[1], "pop": int(c[14] or 0),
                                "iso": pays.iso2.get(c[8])})

    def pres_de(self, r):
        """Une grande ville s'étend plus loin qu'un village : on compare la
        distance au rayon que sa population laisse supposer."""
        mieux, score = "", 9e9
        for v in self.g.voisins(r["p"], 30000):
            if v["iso"] != r["iso"] and v["iso"] and r["iso"] not in PAYS_EN_PLUS:
                continue
            s = distance(r["p"], v["p"]) / (600 + 12 * math.sqrt(v["pop"]))
            if s < score:
                mieux, score = v["n"], s
        return mieux

    def nom(self, r):
        v = r["ville"]
        if not latin(v) or len(v) > 40 or re.search(r"\d", v):
            v = self.pres_de(r)
        elif v.isupper() or v.islower():
            v = re.sub(r"(^|[\s\-'’(/])(\w)", lambda m: m.group(1) + m.group(2).upper(), v.lower())
            if r["iso"] in ("FRA", "REU", "GLP", "MTQ", "GUF"):
                v = re.sub(r"(?<=[\s-])(Sur|Sous|De|Du|Des|La|Le|Les|En|Et|Aux?|Lès)(?=[\s-])",
                           lambda m: m.group(1).lower(), v)
        if r["iso"] in ARABES | SANS_SIGNES:              # Ḩalwān -> Halwan
            v = "".join(c for c in unicodedata.normalize("NFD", v) if not unicodedata.combining(c))
        if r["iso"] in PAYS_DEUX_LANGUES and v in DEUX_LANGUES:
            return DEUX_LANGUES[v]
        v = toponyme(v, r["iso"])
        fr = toponyme(ville_fr(v, r["iso"]), r["iso"])
        return (fr, v)


# --- 7. Écrire -----------------------------------------------------------------

def main():
    tout_telecharger()
    pays = Pays()
    attendu = wikipedia(pays)
    print("Wikipédia : %d pays et territoires, %d restaurants" % (len(attendu), sum(attendu.values())))
    o, a = collections.defaultdict(list), collections.defaultdict(list)
    ecartes = collections.Counter()
    for r in osm(pays):
        if r["iso"] in attendu:
            o[r["iso"]].append(r)
        else:
            ecartes[r["iso"]] += 1
    for r in all_the_places(pays):
        if r["iso"] in attendu:
            a[r["iso"]].append(r)
    a["UKR"], a["IDN"], a["GEO"] = ukraine(), indonesie(pays), georgie()
    a["DOM"], a["MUS"] = republique_dominicaine(), maurice()
    a["HND"] = amerique_centrale("HND", "site-HND2.html", "+504", "https://www.mcdonalds.com.hn/restaurantes")
    a["SLV"] = amerique_centrale("SLV", "site-SLV2.html", "+503", "https://www.mcdonalds.com.sv/restaurantes")
    a["NIC"] = amerique_centrale("NIC", "site-NIC2.html", "+505", "https://www.mcdonalds.com.ni/restaurantes")
    for r in complements():
        a[r["iso"]].append(r)
    for iso, lon, lat in FERMES:
        for source in (o, a):
            source[iso] = [r for r in source[iso] if distance(r["p"], (lon, lat)) > 150]
    print("Laissés de côté (pas dans la liste) :", dict(ecartes))

    villes = Villes(pays)
    dossier = os.path.join(SORTIE, "mcdonalds")
    shutil.rmtree(dossier, ignore_errors=True)
    os.makedirs(dossier)
    noms, rang, points, total = [], {}, {}, 0
    print("%-4s %7s %7s  %s" % ("pays", "attendu", "carte", "source"))
    for iso in sorted(attendu, key=lambda i: -attendu[i]):
        # Deux fois le même point dans une source (kiosque, doublon) : 25 m.
        # Amérique latine : 60 m, le restaurant et ses comptoirs.
        liste_o = sans_doubles(o[iso], 25)
        source, liste = choisir(iso, sans_doubles(a[iso], 60 if iso in LATINS else 25), liste_o, attendu[iso])
        if iso == "IND":
            source, liste = "liste réunie", inde(liste_o)
        n = len(liste)
        print("%-4s %7d %7d  %s%s" % (iso, attendu[iso], n, source,
              "   <-- écart" if abs(n - attendu[iso]) > max(3, 0.12 * attendu[iso]) else ""))
        if not n:
            continue
        # Le site du pays, pour les restaurants dont on n'a pas la page.
        sites = collections.Counter("/".join(r["url"].split("/")[:3 + (urllib.parse.urlparse(r["url"]).netloc == "www.mcdonalds.com")])
                                    for r in liste if r["url"] and not re.search("delivery|order", r["url"]))
        site = sites.most_common(1)[0][0] if sites else "https://www.mcdonalds.com"
        for r in liste:
            r["v"] = villes.nom(r)
            if not r["url"] or len(r["url"]) > 200:
                r["url"] = site.rstrip("/") + "/"
        liste.sort(key=lambda r: (sans_accents(r["v"][0]), r["rue"]))
        points[iso] = []
        for r in liste:
            if r["v"] not in rang:
                rang[r["v"]] = len(noms)
                noms.append(r["v"][0] if r["v"][0] == r["v"][1] else list(r["v"]))
            rue = r["rue"] if len(r["rue"]) <= 48 else r["rue"][:46].rsplit(" ", 1)[0] + "…"
            points[iso].append([round(r["p"][0], 5), round(r["p"][1], 5), rang[r["v"]], rue])
        for k in range(0, n, PAQUET):
            ecrire(os.path.join(dossier, "%s-%d.json" % (iso, k // PAQUET)),
                   [[r["adresse"], r["tel"], r["h"] or 0, r["url"]] + ([1] if r.get("approche") else [])
                    for r in liste[k:k + PAQUET]])
        total += n
    ecrire(os.path.join(SORTIE, "mcdonalds.json"),
           {"paquet": PAQUET, "pays": PAYS_EN_PLUS, "villes": noms, "points": points})
    print("%d McDonald's dans %d pays et territoires (%d attendus)" % (total, len(points), sum(attendu.values())))


def sans_accents(t):
    return "".join(c for c in unicodedata.normalize("NFD", t) if not unicodedata.combining(c)).lower()


def ecrire(chemin, donnees):
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(donnees, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")


if __name__ == "__main__":
    main()
