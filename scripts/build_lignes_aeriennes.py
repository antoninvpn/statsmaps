#!/usr/bin/env python3
"""
build_lignes_aeriennes.py — la carte « Lignes aériennes » (rubrique Voyage).

Écrit data/lignes-aeriennes/lignes.json, que lit assets/js/lignes-aeriennes.js.

POUR COMMENCER (demande d'Antonin, 21 décembre 2026) : les destinations de
Paris-Charles de Gaulle (CDG) et, pour chacune, les compagnies qui y vont.
Puis Paris-Orly (ORY), ajouté le 22 décembre 2026 : mêmes fiches ADP.
Puis Paris-Beauvais (BVA) et Nice (NCE), le même jour : leurs sites officiels.

D'OÙ VIENNENT LES DONNÉES :
  - les DESTINATIONS et les COMPAGNIES : le site officiel de Paris Aéroport
    (Groupe ADP), parisaeroport.fr/fr/passagers/vols/destinations/cdg, et la
    fiche de chaque destination (compagnies et terminal). La liste est la même
    pour les deux aéroports, et chaque fiche donne pour chaque compagnie
    « Paris-CDG Terminal 2E » et/ou « Paris-ORY Orly 3 » : c'est ce qui range
    une ligne à CDG ou à Orly. Le site a une
    protection contre les robots : il a été lu dans le navigateur, comme un
    visiteur, et recopié dans scripts/lignes-aeriennes-cdg.json (choix
    d'Antonin : c'est la source qui fait foi) ;
  - pour BEAUVAIS : le site officiel aeroportparisbeauvais.com/vols/destinations
    et la fiche de chaque destination, qui nomme l'aéroport (code entre
    parenthèses) et les compagnies (« Ryanair et Wizz Air proposent des vols… »).
    Recopié dans scripts/lignes-aeriennes-bva.json. Pas de terminal par ligne ;
  - pour NICE : le site officiel nice.aeroport.fr/vols/compagnies-aeriennes,
    qui donne pour chaque compagnie son terminal (1 ou 2) et ses villes. Les
    villes à plusieurs aéroports (Londres, Paris, New York, Istanbul) sont
    réparties d'après Wikipédia et la page « Vol Nice-Londres » du site.
    Recopié dans scripts/lignes-aeriennes-nce.json ;
  - les LIGNES À VENIR (pointillés) : Wikipédia (« Paris Charles de Gaulle
    Airport », section Airlines and destinations, mentions « begins … ») et,
    « Paris Orly Airport » pour Orly, et, pour la Syrie, l'annonce de l'aviation civile syrienne (voir A_VENIR) ;
  - les NOMS des aéroports et des villes (français, anglais), leur POSITION,
    les NOMS et LOGOS des compagnies : Wikidata et Wikimedia Commons, avec
    OurAirports (domaine public) quand Wikidata n'a pas la position. Tout cela
    est gardé dans scripts/lignes-aeriennes-references.json.

UTILISATION
    python3 scripts/build_lignes_aeriennes.py               # refait lignes.json
    python3 scripts/build_lignes_aeriennes.py --references  # relit Wikidata,
                    OurAirports et Commons (noms, positions, logos), puis refait
"""

import csv
import io
import json
import os
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.request

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ADP = os.path.join(RACINE, "scripts", "lignes-aeriennes-cdg.json")  # CDG et Orly
BVA = os.path.join(RACINE, "scripts", "lignes-aeriennes-bva.json")
NCE = os.path.join(RACINE, "scripts", "lignes-aeriennes-nce.json")
# Les relevés « simples » : chaque compagnie de la fiche fait une ligne.
RELEVES_SIMPLES = (("BVA", BVA), ("NCE", NCE))
REFERENCES = os.path.join(RACINE, "scripts", "lignes-aeriennes-references.json")
DOSSIER = os.path.join(RACINE, "data", "lignes-aeriennes")
LOGOS = os.path.join(DOSSIER, "logos")
SORTIE = os.path.join(DOSSIER, "lignes.json")

AGENT = {"User-Agent": "StatsMaps/1.0 (+https://statsmaps.com)"}
SPARQL = "https://query.wikidata.org/sparql"
OURAIRPORTS = "https://davidmegginson.github.io/ourairports-data/airports.csv"

# L'aéroport de départ (les autres viendront).
AEROPORTS_DEPART = {
    "CDG": {"n": {"fr": "Paris-Charles de Gaulle", "en": "Paris Charles de Gaulle"},
            "v": {"fr": "Paris", "en": "Paris"}, "iso": "FRA",
            "lat": 49.0097, "lon": 2.5479,
            "source": "https://www.parisaeroport.fr/fr/passagers/vols/destinations/cdg"},
    # Les terminaux d'Orly s'appellent « Orly 1 » à « Orly 4 » : t remplace
    # le mot « Terminal » dans la bulle.
    "ORY": {"n": {"fr": "Paris-Orly", "en": "Paris Orly"},
            "v": {"fr": "Paris", "en": "Paris"}, "iso": "FRA",
            "lat": 48.7262, "lon": 2.3652, "t": "Orly",
            "source": "https://www.parisaeroport.fr/fr/passagers/vols/destinations/ory"},
    "BVA": {"n": {"fr": "Paris-Beauvais", "en": "Paris Beauvais"},
            "v": {"fr": "Beauvais", "en": "Beauvais"}, "iso": "FRA",
            "lat": 49.4544, "lon": 2.1128,
            "source": "https://www.aeroportparisbeauvais.com/vols/destinations"},
    "NCE": {"n": {"fr": "Nice Côte d'Azur", "en": "Nice Côte d'Azur"},
            "v": {"fr": "Nice", "en": "Nice"}, "iso": "FRA",
            "lat": 43.6584, "lon": 7.2159,
            "source": "https://www.nice.aeroport.fr/vols/compagnies-aeriennes"},
}

# Ce que le site d'ADP range parmi les « compagnies » mais qui n'en est pas une.
PAS_DES_COMPAGNIES = {"ADP"}  # « Paris Aéroport » lui-même

# Les lignes que le site d'ADP liste encore mais qui n'existent pas :
# (départ, destination, compagnie) -> pourquoi.
LIGNES_RETIREES = {
    ("CDG", "IKA", "IR"): "Antonin, 21/12/2026 : Paris-Téhéran n'existe pas, ADP la liste encore.",
}

# Les lignes qui n'existent pas encore : pointillés sur la carte.
# (départ, destination, compagnie ou None, date ou année, source)
A_VENIR = [
    ("CDG", "GDL", "AM", "2027-04-13", "https://en.wikipedia.org/wiki/Paris_Charles_de_Gaulle_Airport#Airlines_and_destinations"),
    ("CDG", "BNA", "AF", "2027-05-14", "https://corporate.airfrance.com/en/news/summer-2027-air-france-serve-nashville-and-san-diego-united-states"),
    ("CDG", "SAN", "AF", "2027-05-03", "https://corporate.airfrance.com/en/news/summer-2027-air-france-serve-nashville-and-san-diego-united-states"),
    ("CDG", "CWL", "AF", "2027-07-02", "https://en.wikipedia.org/wiki/Paris_Charles_de_Gaulle_Airport#Airlines_and_destinations"),
    ("CDG", "GOA", "AF", "2027-07-03", "https://en.wikipedia.org/wiki/Paris_Charles_de_Gaulle_Airport#Airlines_and_destinations"),
    ("CDG", "NOC", "AF", "2027-06-29", "https://en.wikipedia.org/wiki/Paris_Charles_de_Gaulle_Airport#Airlines_and_destinations"),
    ("CDG", "SZG", "AF", "2027-07-02", "https://en.wikipedia.org/wiki/Paris_Charles_de_Gaulle_Airport#Airlines_and_destinations"),
    ("CDG", "SVG", "AF", "2027-06-19", "https://en.wikipedia.org/wiki/Paris_Charles_de_Gaulle_Airport#Airlines_and_destinations"),
    ("CDG", "SEA", "AS", "2027-05-26", "https://en.wikipedia.org/wiki/Paris_Charles_de_Gaulle_Airport#Airlines_and_destinations"),
    ("CDG", "AUS", "DL", "2027-03-28", "https://news.delta.com/ooh-la-la-austin-delta-launches-first-ever-service-paris"),
    ("CDG", "EMA", "LS", "2027-03-26", "https://www.travelwires.com/jet2-adds-three-new-uk-paris-routes-for-summer-2027"),
    ("CDG", "STN", "LS", "2027-03-25", "https://www.travelwires.com/jet2-adds-three-new-uk-paris-routes-for-summer-2027"),
    ("CDG", "MAN", "LS", "2027-03-25", "https://www.travelwires.com/jet2-adds-three-new-uk-paris-routes-for-summer-2027"),
    ("CDG", "DEN", "UA", "2027-05-28", "https://www.airwaysmag.com/new-post/united-10-international-destinations-2027-expansion"),
    # Syrie (Antonin, 21/12/2026) : reprise espérée début 2027, compagnie et
    # aéroport parisien pas encore annoncés.
    ("CDG", "DAM", None, "2027", "https://sana.sy/fr/syria-and-the-world/2345567/"),
    # Orly (Wikipédia « Paris Orly Airport », relu le 22/12/2026).
    ("ORY", "DUS", "EW", "2027-03-28", "https://newscloud.eurowings.com/eurowings-newscloud-ticker--16-dezember-2026/"),
    # Nice : American Airlines vers New York-JFK, 1 vol par jour en A321XLR
    # (Antonin, 22/12/2026 : premier vol au départ de Nice le 7 mai 2027).
    ("NCE", "JFK", "AA", "2027-05-07", "https://en.wikipedia.org/wiki/Nice_C%C3%B4te_d%27Azur_Airport#Airlines_and_destinations"),
    # Nice (Wikipédia « Nice Côte d'Azur Airport », relu le 22/12/2026).
    ("NCE", "GLA", "BA", "2027-05-16", "https://en.wikipedia.org/wiki/Nice_C%C3%B4te_d%27Azur_Airport#Airlines_and_destinations"),
    ("NCE", "CAI", "MS", "2027-06-01", "https://en.wikipedia.org/wiki/Nice_C%C3%B4te_d%27Azur_Airport#Airlines_and_destinations"),
    ("NCE", "DLE", "XK", "2027-06-02", "https://en.wikipedia.org/wiki/Nice_C%C3%B4te_d%27Azur_Airport#Airlines_and_destinations"),
    ("NCE", "YYZ", "AC", "2027-06-16", "https://en.wikipedia.org/wiki/Nice_C%C3%B4te_d%27Azur_Airport#Airlines_and_destinations"),
    ("ORY", "GDN", "LO", "2027-04-05", "https://pressoffice.lot.com/468511-lot-polish-airlines-launches-a-new-direct-connection-between-gdansk-and-paris-orly/"),
]

# Le pays des destinations qui ne sont pas encore sur le site d'ADP.
PAYS_A_VENIR = {"AUS": "USA", "BNA": "USA", "SAN": "USA", "DEN": "USA", "SEA": "USA",
                "EMA": "GBR", "CWL": "GBR", "GOA": "ITA", "NOC": "IRL", "SVG": "NOR",
                "SZG": "AUT", "GDL": "MEX", "DAM": "SYR", "GDN": "POL",
                "GLA": "GBR", "CAI": "EGY", "DLE": "FRA", "YYZ": "CAN"}

# Les toponymes choisis par Antonin, sur toutes les cartes.
TOPONYMES_FR = {
    "Canton": "Guangzhou", "Bombay": "Mumbai", "Madras": "Chennai",
    "Calcutta": "Kolkata", "Cochin": "Kochi", "Pusan": "Busan", "Kiev": "Kyiv",
    "Odessa": "Odesa", "Biélorussie": "Bélarus", "République tchèque": "Tchéquie",
}

# Les territoires qui ne sont pas dans data/pays.json : nom et drapeau.
TERRITOIRES = {
    "GLP": {"fr": "Guadeloupe", "en": "Guadeloupe", "d": "🇫🇷🇬🇵"},
    "MTQ": {"fr": "Martinique", "en": "Martinique", "d": "🇫🇷🇲🇶"},
    "GUF": {"fr": "Guyane", "en": "French Guiana", "d": "🇫🇷🇬🇫"},
    "MYT": {"fr": "Mayotte", "en": "Mayotte", "d": "🇫🇷🇾🇹"},
    "REU": {"fr": "La Réunion", "en": "Réunion", "d": "🇫🇷🇷🇪"},
    "NCL": {"fr": "Nouvelle-Calédonie", "en": "New Caledonia", "d": "🇫🇷🇳🇨"},
    "PYF": {"fr": "Polynésie française", "en": "French Polynesia", "d": "🇫🇷🇵🇫"},
    "SXM": {"fr": "Saint-Martin (partie néerlandaise)", "en": "Sint Maarten", "d": "🇳🇱🇸🇽"},
    "FRO": {"fr": "Îles Féroé", "en": "Faroe Islands", "d": "🇩🇰🇫🇴"},
    "GRL": {"fr": "Groenland", "en": "Greenland", "d": "🇩🇰🇬🇱"},
    "GGY": {"fr": "Guernesey", "en": "Guernsey", "d": "🇬🇧🇬🇬"},
    "JEY": {"fr": "Jersey", "en": "Jersey", "d": "🇬🇧🇯🇪"},
    "SJM": {"fr": "Svalbard", "en": "Svalbard", "d": "🇳🇴"},
}
# Code à deux lettres d'ADP -> code du site, pour les territoires.
ISO2_TERRITOIRES = {"GP": "GLP", "MQ": "MTQ", "GF": "GUF", "YT": "MYT", "RE": "REU",
                    "NC": "NCL", "PF": "PYF", "AN": "SXM", "SX": "SXM", "FO": "FRO",
                    "GL": "GRL", "GG": "GGY", "JE": "JEY", "SJ": "SJM"}
# Les aéroports qu'ADP range dans un pays et qui sont dans une île à part.
AEROPORT_TERRITOIRE = {"GCI": "GGY", "JER": "JEY"}


def lire_json(chemin):
    with open(chemin, encoding="utf-8") as f:
        return json.load(f)


def ecrire_json(chemin, donnees, compact=False):
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin, "w", encoding="utf-8") as f:
        if compact:
            json.dump(donnees, f, ensure_ascii=False, separators=(",", ":"))
        else:
            json.dump(donnees, f, ensure_ascii=False, indent=1, sort_keys=True)


def sans_accents(s):
    return unicodedata.normalize("NFD", s or "").encode("ascii", "ignore").decode().lower()


def demander(url, essais=4):
    for i in range(essais):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=120) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            if i == essais - 1:
                raise
            print("  … nouvel essai (%s)" % e)
            time.sleep(5 * (i + 1))


def sparql(requete):
    data = demander(SPARQL + "?format=json&query=" + urllib.parse.quote(requete))
    return json.loads(data)["results"]["bindings"]


def valeur(b, k):
    return b.get(k, {}).get("value")


# --------------------------------------------------------------- RÉFÉRENCES

def references_aeroports(codes):
    """Pour chaque code IATA : nom de l'aéroport et de sa ville (fr, en),
    position. Wikidata d'abord, OurAirports pour ce qui manque."""
    res = {}
    for i in range(0, len(codes), 150):
        lot = codes[i:i + 150]
        q = """SELECT ?iata ?a ?aFr ?aEn ?vFr ?vEn ?coord WHERE {
          VALUES ?iata { %s }
          ?a wdt:P238 ?iata . FILTER NOT EXISTS { ?a wdt:P576 [] }
          OPTIONAL { ?a wdt:P625 ?coord }
          OPTIONAL { ?a rdfs:label ?aFr FILTER(lang(?aFr)="fr") }
          OPTIONAL { ?a rdfs:label ?aEn FILTER(lang(?aEn)="en") }
          OPTIONAL { ?a wdt:P931 ?v .
                     OPTIONAL { ?v rdfs:label ?vFr FILTER(lang(?vFr)="fr") }
                     OPTIONAL { ?v rdfs:label ?vEn FILTER(lang(?vEn)="en") } }
        }""" % " ".join('"%s"' % c for c in lot)
        for b in sparql(q):
            c = valeur(b, "iata")
            r = res.setdefault(c, {"wd": valeur(b, "a").rsplit("/", 1)[1]})
            if r["wd"] != valeur(b, "a").rsplit("/", 1)[1]:
                continue  # deux fiches pour un code : on garde la première
            for k in ("aFr", "aEn", "vFr", "vEn"):
                if valeur(b, k) and k not in r:
                    r[k] = valeur(b, k)
            m = re.match(r"Point\(([-\d.]+) ([-\d.]+)\)", valeur(b, "coord") or "")
            if m and "lat" not in r:
                r["lon"], r["lat"] = round(float(m.group(1)), 4), round(float(m.group(2)), 4)
        time.sleep(1)

    print("  OurAirports…")
    texte = demander(OURAIRPORTS).decode("utf-8")
    for l in csv.DictReader(io.StringIO(texte)):
        c = l["iata_code"]
        if c in codes and l["type"] in ("large_airport", "medium_airport", "small_airport"):
            r = res.setdefault(c, {})
            r.setdefault("oa", l["name"])
            r.setdefault("vOa", l["municipality"])
            if "lat" not in r:
                r["lat"], r["lon"] = round(float(l["latitude_deg"]), 4), round(float(l["longitude_deg"]), 4)
    return res


def references_compagnies(compagnies):
    """Pour chaque compagnie (code IATA à 2 caractères ou OACI à 3 lettres) :
    nom, pays (code à 2 lettres) et fichier du logo sur Wikimedia Commons."""
    res = {}
    for prop, longueur in (("P229", 2), ("P230", 3)):
        codes = sorted(c for c in compagnies if len(c) == longueur)
        if not codes:
            continue
        q = """SELECT ?code ?c ?nom ?logo ?pays ?fin WHERE {
          VALUES ?code { %s }
          ?c wdt:%s ?code .
          OPTIONAL { ?c wdt:P576 ?fin }
          OPTIONAL { ?c rdfs:label ?nom FILTER(lang(?nom)="en") }
          OPTIONAL { ?c wdt:P154 ?logo }
          OPTIONAL { ?c wdt:P17 ?p . ?p wdt:P297 ?pays }
        }""" % (" ".join('"%s"' % c for c in codes), prop)
        candidats = {}
        for b in sparql(q):
            candidats.setdefault(valeur(b, "code"), {}).setdefault(valeur(b, "c"), b)
        for code, fiches in candidats.items():
            nom_adp = sans_accents(compagnies[code])

            vides = {"airlines", "airways", "air", "lines", "airline", "ltd", "sa", "gmbh", "intl"}
            mots_adp = set(re.findall(r"[a-z0-9]+", nom_adp)) - vides

            def note(b):
                nom = sans_accents(valeur(b, "nom") or "")
                mots = set(re.findall(r"[a-z0-9]+", nom)) - vides
                commun = len(mots & mots_adp)
                # « United Airlines » plutôt que « United Express » : le moins
                # de mots en trop.
                return (0 if valeur(b, "fin") else 1, commun, -len(mots - mots_adp),
                        1 if valeur(b, "logo") else 0)
            b = max(fiches.values(), key=note)
            if note(b)[1] == 0:
                continue  # aucune fiche ne ressemble au nom donné par ADP
            r = {"wd": valeur(b, "c").rsplit("/", 1)[1], "nom": valeur(b, "nom")}
            if valeur(b, "logo"):
                r["logo"] = urllib.parse.unquote(valeur(b, "logo").rsplit("/", 1)[1])
            if valeur(b, "pays"):
                r["pays"] = valeur(b, "pays")
            res[code] = r
        time.sleep(1)
    return res


def telecharger_logos(compagnies_ref):
    os.makedirs(LOGOS, exist_ok=True)
    for code, r in sorted(compagnies_ref.items()):
        fichier = r.get("logo")
        if not fichier:
            continue
        ext = ".svg" if fichier.lower().endswith(".svg") else ".png"
        cible = os.path.join(LOGOS, code + ext)
        r["fichier"] = code + ext
        if os.path.exists(cible):
            continue
        url = "https://commons.wikimedia.org/wiki/Special:FilePath/" + urllib.parse.quote(fichier)
        if ext == ".png":
            url += "?width=400"
        try:
            data = demander(url)
        except Exception as e:  # noqa: BLE001
            print("  logo %s : %s" % (code, e))
            r.pop("fichier")
            continue
        with open(cible, "wb") as f:
            f.write(data)
        time.sleep(0.5)


def faire_references():
    adp = lire_json(ADP)
    toutes = adp["destinations"] + [d for _, c in RELEVES_SIMPLES for d in lire_json(c)["destinations"]]
    codes = sorted(set(d["iata"] for d in toutes) | set(a[1] for a in A_VENIR))
    compagnies = {}
    for d in toutes:
        for c in d["compagnies"]:
            compagnies[c["code"]] = c["nom"]
    noms_a_venir = {"AM": "Aeromexico", "AF": "Air France", "AS": "Alaska Airlines",
                    "DL": "Delta Air Lines", "LS": "Jet2.com", "UA": "United Airlines"}
    for x in A_VENIR:
        if x[2] and x[2] not in compagnies:
            compagnies[x[2]] = noms_a_venir.get(x[2], x[2])
    print("Wikidata : %d aéroports…" % len(codes))
    aeroports = references_aeroports(codes)
    print("Wikidata : %d compagnies…" % len(compagnies))
    comp = references_compagnies(compagnies)
    print("Logos (Wikimedia Commons)…")
    telecharger_logos(comp)
    ecrire_json(REFERENCES, {"aeroports": aeroports, "compagnies": comp})


# --------------------------------------------------------------- CONSTRUCTION

def iso3_par_iso2():
    """« FR » -> « FRA », lu dans les drapeaux de data/pays.json."""
    res = {}
    for f in lire_json(os.path.join(RACINE, "data", "pays.json"))["features"]:
        p = f["properties"]
        lettres = [chr(ord(ch) - 0x1F1E6 + 65) for ch in p.get("d", "")]
        if len(lettres) == 2:
            res.setdefault("".join(lettres), p["iso"])
    res.update({"XK": "UVK", "HK": "HKG", "MO": "MAC"})
    return res


def joli(nom):
    """« LONDRES-HEATHROW » -> « Londres-Heathrow » (quand Wikidata n'a rien)."""
    petits = {"de", "du", "des", "la", "le", "les", "et", "d", "l"}
    mots = re.split(r"(\W+)", nom.lower())
    return "".join(m if (m in petits and i) else m[:1].upper() + m[1:] for i, m in enumerate(mots))


def toponyme(nom):
    return TOPONYMES_FR.get(nom, nom)


MOTIFS_TERMINAUX = {
    "CDG": re.compile(r"Paris-CDG Terminal\s*([0-9][A-Z]?)"),
    "ORY": re.compile(r"Paris-ORY Orly\s*([0-9])"),
}


def terminaux(texte, depart):
    """« Paris-CDG Terminal 2A / Paris-ORY Orly 4 » -> ["2A"] pour CDG, ["4"] pour ORY."""
    return [m.group(1) for m in MOTIFS_TERMINAUX[depart].finditer(texte)]


# Les compagnies dont le nom anglais de Wikidata ne convient pas (ou absent).
NOMS_COMPAGNIES = {
    "SR": "Sundair", "4M": "Mavi Gök Airlines", "Q4": "Euroairlines",
    "HFL": "Leaf Lease & Fly", "CAT": "Copenhagen AirTaxi", "ARN": "Aeronexus",
    "TUI": "TUIfly", "X3": "TUIfly", "STW": "Southwind Airlines", "2S": "Southwind Airlines",
    "SRA": "Saudia Royal Aviation", "LOG": "Loganair", "VJC": "Vietjet",
    "6E": "IndiGo", "KK": "Leav Aviation", "C3": "Trade Air", "H4": "HiSky",
    "TW": "Trinity Airways", "B4": "Beond", "XY": "flynas",
    "UA": "United Airlines", "AC": "Air Canada", "EK": "Emirates",
    "D8": "Norwegian", "DY": "Norwegian", "W4": "Wizz Air", "W6": "Wizz Air",
    "W9": "Wizz Air UK", "LY": "El Al", "ME": "Middle East Airlines",
    "MS": "EgyptAir", "NH": "ANA (All Nippon Airways)", "TU": "Tunisair",
    "J2": "Azerbaijan Airlines", "SE": "XL Airways", "OG": "Play",
    "GQ": "Sky Express", "FB": "Bulgaria Air", "NE": "Nesma Airlines",
    "NMA": "Nesma Airlines", "2E": "ETF Airways", "2F": "ETF Airways",
    "4O": "Air Montenegro", "BM": "Medsky Airways", "MNS": "Medsky Airways",
    "PAP": "Polaris Aviation Group", "Z9": "Polaris Aviation Group",
    "4V": "Sky Up Nistru", "4D": "Flyyo", "A2": "Animawings", "BQ": "SkyAlps",
    "IR": "Iran Air", "TG": "Thai Airways", "LXE": "Amelia", "8R": "Amelia",
    "ARL": "Airlec", "HOT": "Valletta Airlines", "3F": "FlyOne Armenia",
    "S4": "Azores Airlines", "DNU": "DOT LT", "HC": "Air Sénégal",
    "KLJ": "KlasJet", "F4": "Fly4 Airlines", "SS": "Corsair", "TO": "Transavia France", "HV": "Transavia",  # TO = filiale d'Air France (Orly) ; HV = filiale de KLM (Pays-Bas)
   
    "G3": "Gol", "LX": "Swiss", "QF": "Qantas", "B6": "JetBlue",
    "DE": "Condor", "GR": "Aurigny", "CY": "Cyprus Airways", "TX": "Air Caraïbes", "CAJ": "Air Caraïbes Atlantique",
    "FR": "Ryanair", "OE": "Lauda", "PQ": "SkyUp",
    "BT": "airBaltic", "WF": "Widerøe", "U5": "SkyUp Malta", "BJ": "Nouvelair", "A9": "Georgian Airways",
}

# Les villes que Wikidata nomme mal (une région, une commune voisine…) :
# code de l'aéroport -> (français, anglais).
VILLES = {
    "ACE": ("Lanzarote", "Lanzarote"), "AUS": ("Austin", "Austin"),
    "BEN": ("Benghazi", "Benghazi"), "BEY": ("Beyrouth", "Beirut"),
    "BRU": ("Bruxelles", "Brussels"), "CAY": ("Cayenne", "Cayenne"),
    "CLT": ("Charlotte", "Charlotte"), "CWL": ("Cardiff", "Cardiff"),
    "DFW": ("Dallas", "Dallas"), "DTW": ("Détroit", "Detroit"),
    "EMA": ("East Midlands", "East Midlands"), "ICN": ("Séoul", "Seoul"),
    "JRO": ("Kilimandjaro", "Kilimanjaro"), "KEF": ("Reykjavik", "Reykjavík"),
    "KIX": ("Osaka", "Osaka"), "MJI": ("Tripoli", "Tripoli"),
    "MNL": ("Manille", "Manila"), "MRU": ("Île Maurice", "Mauritius"),
    "MSP": ("Minneapolis", "Minneapolis"), "NCL": ("Newcastle", "Newcastle"),
    "NOC": ("Knock", "Knock"), "OSL": ("Oslo", "Oslo"),
    "RMU": ("Murcie", "Murcia"), "RSI": ("Mer Rouge", "Red Sea"),
    "SCQ": ("Saint-Jacques-de-Compostelle", "Santiago de Compostela"),
    "SNN": ("Shannon", "Shannon"), "SXM": ("Saint-Martin", "Sint Maarten"),
    "TOS": ("Tromsø", "Tromsø"), "TPE": ("Taipei", "Taipei"),
    "LPA": ("Grande Canarie", "Gran Canaria"), "ZNZ": ("Zanzibar", "Zanzibar"),
    "DEL": ("Delhi", "Delhi"), "SPX": ("Gizeh", "Giza"),
    "DZA": ("Mayotte (Dzaoudzi)", "Mayotte (Dzaoudzi)"),
    "RUN": ("Saint-Denis de La Réunion", "Saint-Denis, Réunion"),
    "PPT": ("Papeete", "Papeete"), "EZE": ("Buenos Aires", "Buenos Aires"),
    # Beauvais (22/12/2026)
    "MXP": ("Milan", "Milan"), "TSR": ("Timișoara", "Timișoara"),
    "FSC": ("Figari", "Figari"), "TSF": ("Trévise (Venise)", "Treviso (Venice)"),
    "PMI": ("Palma de Majorque", "Palma de Mallorca"),
    # Nice (22/12/2026)
    "FRA": ("Francfort", "Frankfurt"), "BVE": ("Brive", "Brive"),
}
AEROPORTS_NOMS = {
    "PPT": ("aéroport international de Tahiti-Faa'a", "Faa'a International Airport"),
    "NBJ": ("aéroport international Dr António Agostinho Neto", "Dr. António Agostinho Neto International Airport"),
    "FIH": ("aéroport international de N'djili", "N'djili International Airport"),
}


def construire():
    adp = lire_json(ADP)
    ref = lire_json(REFERENCES) if os.path.exists(REFERENCES) else {"aeroports": {}, "compagnies": {}}
    vers_iso3 = iso3_par_iso2()

    compagnies = {}

    def compagnie(code, nom_adp):
        if code not in compagnies:
            r = ref["compagnies"].get(code, {})
            nom = NOMS_COMPAGNIES.get(code) or r.get("nom") or joli(nom_adp or code)
            c = {"n": nom}
            if r.get("fichier"):
                c["logo"] = r["fichier"]
            if r.get("pays"):
                c["iso"] = vers_iso3.get(r["pays"]) or ISO2_TERRITOIRES.get(r["pays"]) or ""
            compagnies[code] = c
        return code

    def aeroport(code, nom_adp=None, iso2=None, pays_adp=None):
        r = ref["aeroports"].get(code, {})
        if "lat" not in r:
            return None
        iso = AEROPORT_TERRITOIRE.get(code) or ISO2_TERRITOIRES.get(iso2) or vers_iso3.get(iso2 or "")
        ville_fr = toponyme(r.get("vFr") or (joli(nom_adp) if nom_adp else r.get("vOa") or code))
        ville_en = r.get("vEn") or r.get("vOa") or ville_fr
        if code in VILLES:
            ville_fr, ville_en = VILLES[code]
        a_fr = r.get("aFr") or r.get("aEn") or r.get("oa") or code
        a_en = r.get("aEn") or r.get("oa") or code
        if code in AEROPORTS_NOMS:
            a_fr, a_en = AEROPORTS_NOMS[code]
        return {
            "id": code,
            "v": {"fr": ville_fr, "en": ville_en},
            "a": {"fr": a_fr[:1].upper() + a_fr[1:], "en": a_en},
            "iso": iso or "",
            "lat": r["lat"], "lon": r["lon"],
        }

    destinations = {}
    sans_position = []
    for d in adp["destinations"]:
        de = {}
        for depart in MOTIFS_TERMINAUX:  # CDG et Orly
            lignes = []
            for c in d["compagnies"]:
                if c["code"] in PAS_DES_COMPAGNIES or (depart, d["iata"], c["code"]) in LIGNES_RETIREES:
                    continue
                t = terminaux(c["terminal"], depart)
                if t:
                    lignes.append([compagnie(c["code"], c["nom"]), " ".join(t)])
            if lignes:
                de[depart] = sorted(lignes, key=lambda l: compagnies[l[0]]["n"].lower())
        if not de:
            continue  # fiche sans aucune compagnie (vol saisonnier, pas encore ouvert)
        a = aeroport(d["iata"], d["nom"], d["iso2"], d["pays"])
        if not a:
            sans_position.append(d["iata"])
            continue
        a["de"] = de
        destinations[d["iata"]] = a

    # Beauvais et Nice : chaque compagnie de la fiche fait une ligne
    # (terminal « 1 », « 2 », ou rien à Beauvais).
    for depart, chemin in RELEVES_SIMPLES:
        for d in lire_json(chemin)["destinations"]:
            lignes = [[compagnie(c["code"], c["nom"]), c["terminal"]] for c in d["compagnies"]
                      if (depart, d["iata"], c["code"]) not in LIGNES_RETIREES]
            if not lignes:
                continue
            a = destinations.get(d["iata"])
            if not a:
                a = aeroport(d["iata"], d["ville"], d["iso2"])
                if not a:
                    sans_position.append(d["iata"])
                    continue
                a["de"] = {}
                destinations[d["iata"]] = a
            a["de"][depart] = sorted(lignes, key=lambda l: compagnies[l[0]]["n"].lower())

    # Les lignes à venir : sur une destination existante, ou une nouvelle.
    for depart, code, comp, date, source in A_VENIR:
        a = destinations.get(code)
        if not a:
            a = aeroport(code)
            if not a:
                sans_position.append(code)
                continue
            a["iso"] = a["iso"] or PAYS_A_VENIR.get(code, "")
            a["de"] = {}
            destinations[code] = a
        a["de"].setdefault(depart, [])
        a.setdefault("av", {}).setdefault(depart, []).append(
            {"c": compagnie(comp, comp) if comp else None, "d": date, "src": source})

    sans_pays = sorted(k for k, a in destinations.items() if not a["iso"])
    if sans_pays or sans_position:
        print("ATTENTION — sans pays : %s ; sans position : %s" % (sans_pays, sans_position))

    sortie = {
        "maj": adp["date"],
        "departs": AEROPORTS_DEPART,
        "pays": TERRITOIRES,
        "compagnies": compagnies,
        "destinations": sorted(destinations.values(), key=lambda a: a["id"]),
    }
    ecrire_json(SORTIE, sortie, compact=True)
    for depart in AEROPORTS_DEPART:
        ici = [a for a in destinations.values() if depart in a["de"]]
        n_comp = len({l[0] for a in ici for l in a["de"][depart]})
        n_av = sum(len(a.get("av", {}).get(depart, [])) for a in ici)
        print("%s : %d destinations, %d compagnies, %d lignes à venir"
              % (depart, len(ici), n_comp, n_av))
    print("-> %s" % os.path.relpath(SORTIE, RACINE))


if __name__ == "__main__":
    if "--references" in sys.argv:
        faire_references()
    construire()
