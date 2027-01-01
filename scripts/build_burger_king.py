#!/usr/bin/env python3
"""
LES BURGER KING DU MONDE (carte Restauration), et les HUNGRY JACK'S d'Australie
==============================================================================

Demande d'Antonin (01/01/2027), à partir de la liste Wikipédia « List of
countries with Burger King franchises » et de https://www.burgerking.fr/restaurants.
Même principe que build_kfc.py ; les outils viennent de build_mcdonalds.py.

SOURCES
  - All The Places (licence CC0), relevé du 26/12/2026 des sites officiels de
    Burger King (ROBOTS). Le robot « burger_king » couvre 19 pays d'un coup ;
    pour la France, c'est la liste même de burgerking.fr (655 restaurants) ;
  - OpenStreetMap (ODbL) : les autres pays, et de quoi compléter les fiches ;
  - Overture Maps (base libre, relevé du 16/12/2026), lu une fois :
    restauration-burger-king-overture.json. Un restaurant n'en est ajouté que
    s'il est assez sûr (SUR), loin de tous les autres, et tant que le pays ne
    dépasse pas le nombre attendu (ATTENDU) ;
  - GeoNames (CC BY 4.0) : le nom des villes ; Natural Earth : les pays.
  ATTENDU : le décompte officiel de Restaurant Brands International, pays par
  pays, au 31/12/2025 ; Wikipédia pour les pays ouverts depuis.

CAS PARTICULIERS
  - Australie : la marque s'y appelle Hungry Jack's (le nom Burger King était
    déjà pris). C'est une autre chaîne sur la carte ;
  - Russie : toujours ouverts (environ 920), sans le soutien de la marque.
    OpenStreetMap seulement : aucun site russe lu, aucun lien russe ;
  - Chine : le site donne les positions dans le système chinois (GCJ-02),
    converties ; relevé du 12/12/2026, celui du 26 est vide ;
  - Uruguay : les positions du site sont fausses de 1 à 50 km ; remises à leur
    place par le numéro de rue, avec Overture et OpenStreetMap ;
  - Israël et Fidji : le site ne donne aucune position, donc OpenStreetMap et Overture ;
  - Hong Kong : un seul restaurant, à l'aéroport ;
  - horaires : depuis fin novembre le robot « burger_king » perd les jeudis, et
    le relevé du 26 décembre a les horaires de Noël. Pour chaque jour, on garde
    l'horaire le plus fréquent des relevés ordinaires (NORMALES). Pas d'horaires
    pour l'Afrique du Sud, les Émirats, l'Arabie saoudite, l'Irlande et la
    Nouvelle-Zélande : leurs jeudis ne sont dans aucun relevé.

LAISSÉS DE CÔTÉ : les pays d'où la marque est partie (Pakistan, Jordanie,
Sainte-Lucie…), Antigua (sur Wikipédia, mais plus dans le décompte officiel), et
les faux Burger King (Algérie, Népal, Laos, Angola, Tchad…).

ÉCRIT data/restauration/burgerking.json et hungryjacks.json (les points), et
data/restauration/<chaîne>/<pays>-<n>.json (les fiches, par paquets de 400).

Relancer : python3 scripts/build_burger_king.py, puis build_restauration.py et
build_pages.py. (--telecharger reprend OpenStreetMap ; pour un relevé All The
Places plus récent, changer RELEVE et vider .cache-burger-king/atp.)
"""

import collections
import json
import os
import re
import shutil
import sys
import unicodedata
import urllib.parse

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import build_mcdonalds as m  # noqa: E402
import build_starbucks as s  # noqa: E402

s.CACHE = os.path.join(ICI, ".cache-burger-king")
RELEVE = "2026-12-26-13-32-33"
ATP = "https://alltheplaces-data.openaddresses.io/runs/%s/output/%s.geojson"
# « burger_king » d'abord : quand deux robots lisent le même pays, le second ne fait que compléter.
ROBOTS = ["burger_king"] + ["burger_king_" + c for c in (
    "bd be_lu bo bs cn co cy cz dk do ee_lt_lv eg es_pt fi fj fr gh gt hn hr hu il in it jp kr ma mn mt mx my "
    "no ph pr py qa ro se sg th tr tw uy vn").split()] + ["hungry_jacks"]
ANCIENS = {"burger_king_cn": "2026-12-12-13-32-53"}
NORMALES = ("2026-12-12-13-32-53", "2026-12-05-13-32-33")
NORMALES_PRINCIPAL = ("2026-12-05-13-32-33", "2026-11-21-13-32-33", "2026-10-17-13-32-31", "2026-10-03-13-32-35")
IL_Y_A_UN_AN = "2026-01-03-13-32-38"     # pour reconnaître les restaurants fermés depuis
REQUETE = ('[out:json][timeout:170][maxsize:1073741824];(nwr["brand:wikidata"="Q177054"];'
           'nwr["brand:wikidata"="Q3036373"];);out center meta;')
SUR = 0.6
# Décompte officiel (Restaurant Brands International, 31/12/2025), puis les pays ouverts depuis.
ATTENDU = {
    "ALB": 13, "AND": 4, "ARG": 112, "ARM": 5, "ABW": 4, "AUS": 480, "AUT": 63, "AZE": 7, "BHR": 1, "BGD": 8,
    "BRB": 7, "BLR": 56, "BEL": 62, "BOL": 19, "BIH": 4, "BRA": 985, "BRN": 5, "BGR": 7, "KHM": 14, "CAN": 376,
    "CYM": 5, "CHL": 91, "CHN": 1247, "COL": 43, "CRI": 49, "HRV": 8, "CUW": 3, "CYP": 22, "CZE": 65, "DNK": 63,
    "DJI": 2, "DOM": 35, "ECU": 29, "EGY": 44, "SLV": 49, "EST": 8, "ETH": 2, "FJI": 7, "FIN": 73, "FRA": 617,
    "PYF": 1, "GUF": 1, "GEO": 5, "DEU": 757, "GHA": 8, "GIB": 1, "GRC": 6, "GLP": 4, "GUM": 4, "GTM": 60,
    "GUY": 6, "HND": 45, "HKG": 1, "HUN": 63, "IND": 577, "IDN": 138, "IRQ": 16, "IRL": 50, "ISR": 18, "ITA": 315,
    "CIV": 9, "JAM": 32, "JPN": 337, "KAZ": 58, "KEN": 5, "UVK": 16, "KWT": 97, "LVA": 6, "LBN": 18, "LTU": 6,
    "LUX": 13, "MKD": 9, "MYS": 201, "MDV": 2, "MLT": 8, "MTQ": 3, "MUS": 7, "MEX": 467, "MNG": 17, "MNE": 6,
    "MAR": 41, "NLD": 68, "NCL": 3, "NZL": 79, "NIC": 4, "NGA": 25, "NOR": 113, "OMN": 10, "PAN": 31, "PRY": 43,
    "PER": 37, "PHL": 132, "POL": 78, "PRT": 214, "PRI": 160, "QAT": 23, "REU": 17, "ROU": 47, "KNA": 1,
    "SAU": 156, "SYC": 1, "SGP": 71, "SVK": 8, "SVN": 1, "ZAF": 169, "KOR": 552, "ESP": 998, "LKA": 22, "SXM": 3,
    "SUR": 2, "SWE": 113, "CHE": 92, "TWN": 106, "THA": 124, "BHS": 11, "TLS": 2, "TTO": 14, "TUN": 1, "TUR": 803,
    "ARE": 116, "GBR": 574, "USA": 6649, "URY": 28, "VEN": 15, "VNM": 20,
    # Hors du décompte officiel : Wikipédia, 01/01/2027. Îles Marshall : la base américaine de Kwajalein.
    "RUS": 920, "UZB": 9, "KGZ": 1, "GRL": 2, "FRO": 1, "SRB": 2, "MHL": 1}
# Pour ces robots, le nom du restaurant dit mieux où il est que son adresse.
PAR_NOM = {"burger_king_" + c for c in "bd bo co dk do ee_lt_lv eg gh gt hn hr jp kr ma mn mt my no ph pr qa se sg "
                                       "cn tw uy vn".split()}
# Villes absentes, fausses ou mêlées au nom du restaurant : GeoNames les retrouve.
VILLES_FAUSSES = {"CHL", "NZL", "ROU", "JPN", "THA", "MNG", "ITA", "URY", "EGY", "DNK", "PRY", "TUR", "MEX", "ESP", "ARG", "VNM"}
SITE_MONDE = "https://www.bk.com/"


def bonne_url(u):
    """Seulement les sites de la marque ; jamais d'adresse russe ou biélorusse."""
    u = m.propre(u).split(";")[0]
    d = urllib.parse.urlparse(u).netloc.lower()
    return u if (u.startswith("http") and re.search(r"burger-?king|(^|\.)bk\.|hungryjacks", d)
                 and not re.search(r"\.(ru|by|su)$|burgerkingrus", d)) else ""


m.bonne_url = bonne_url

MARQUE = re.compile(r"^\W*(?:RO BK|burger\s*king\s*[®™]?|bk|hungry jack['’]?s|버거킹|漢堡王|汉堡王|バーガーキング|برجر كنج|"
                    r"เบอร์เกอร์ คิง)(?=[\W\d]|$)[\s\-–—:,|]*", re.I)
ESSAIS = re.compile(r"\b(test|canary\S*|coming soon|permanently closed|proximamente|próximamente)\b", re.I)


ABIME = re.compile("[ÃÅÈÄ][\x80-\xbf–—‘-„†-™Œ-ž€]|\ufffd")


def repare(t):
    """« FrÃ½da » -> « Frýda » (texte lu deux fois de travers), morceau par
    morceau ; un morceau irréparable est enlevé."""
    bouts = []
    for b in str(t or "").split(","):
        if ABIME.search(b):
            try:                          # les lettres que Windows-1252 n'a pas gardent leur numéro
                b = b"".join(c.encode("cp1252", "ignore") or c.encode("latin-1") for c in b).decode("utf-8")
            except UnicodeError:
                continue
        bouts.append(b)
    return m.propre(",".join(bouts))


def sans_marque(t):
    t = repare(t)
    court = m.propre(MARQUE.sub("", t))
    return m.sans_majuscules(court) if re.search(r"[^\W\d]{2}", court) else ""


def simple(t):
    return re.sub(r"\W", "", "".join(c for c in unicodedata.normalize("NFD", t.lower()) if not unicodedata.combining(c)))


def adresse_propre(t):
    """Enlève la marque, les répétitions et les faux codes postaux."""
    bouts, vus = [], set()
    for i, b in enumerate(repare(t).split(",")):
        b = m.propre(b)
        b = m.propre(MARQUE.sub("", b)) if MARQUE.match(b) else b
        if not b or simple(b) in vus or re.fullmatch(r"0{3,}|\w{4}\+\w{2,3}", b):
            continue
        vus.add(simple(b))
        bouts.append(m.sans_majuscules(b) if not re.search(r"\d", b) else b)
    return ", ".join(bouts)


def telephone(t):
    """Les sites officiels ont des numéros bouche-trous : 222222, 123456789, 0043."""
    c = re.sub(r"\D", "", t)
    return t if len(c) >= 7 and len(set(c)) > 2 and not c.endswith("123456789") else ""


def telecharger():
    for f in ("ne.json", "cities1000.zip"):
        m.telecharger(m.AUTRES[f], f)
    for r in ROBOTS:
        s.telecharger(ATP % (ANCIENS.get(r, RELEVE), r), "atp/%s.geojson" % r)
        for d in (NORMALES_PRINCIPAL if r == "burger_king" else NORMALES):
            if r != "burger_king_cn":
                s.telecharger(ATP % (d, r), "normal/%s_%s.geojson" % (r, d[:10]))
    s.telecharger(ATP % (IL_Y_A_UN_AN, "burger_king"), "normal/burger_king_%s.geojson" % IL_Y_A_UN_AN[:10])
    s.telecharger(s.OVERPASS, "osm.json", urllib.parse.urlencode({"data": REQUETE}).encode(), True)


def par_jour(h):
    """Les horaires de chaque jour (0 = lundi), la fin de nuit rattachée à la veille :
    « We 10:00-24:00; Th 00:00-02:00 » -> {2: [("10:00", "02:00")]}"""
    d = collections.defaultdict(list)
    for a, z, debut, fin in m.lire_horaires(h) or []:
        for j in range(a, z + 1):
            d[j].append((debut, fin))
    return {j: tuple(x) for j, x in d.items()}


def jour_perdu(texte):
    """« Fr 06:00-24:00; Sa 00:00-05:00; Su … » : le samedi, ouvert 24 h sur 24, a été perdu par le relevé."""
    h = par_jour(texte)
    return any(j not in h and re.search(r"(^|[;,\s])%s\b" % n, texte or "")
               for j, n in enumerate("Mo Tu We Th Fr Sa Su".split()))


def cle(t):
    """Le même numéro de restaurant sert parfois dans plusieurs pays."""
    return t.get("addr:country"), t.get("ref")


def horaires_normaux(robot):
    """Pour chaque jour, l'horaire le plus fréquent des relevés ordinaires (à égalité, le plus récent)."""
    vus = collections.defaultdict(lambda: collections.defaultdict(list))
    for d in (NORMALES_PRINCIPAL if robot == "burger_king" else NORMALES):
        try:
            for x in s.lire("normal/%s_%s.geojson" % (robot, d[:10]))["features"]:
                texte = x["properties"].get("opening_hours")
                if robot != "burger_king" and jour_perdu(texte):
                    vus[cle(x["properties"])] = {}
                    continue
                for j, h in par_jour(texte).items():
                    vus[cle(x["properties"])][j].append((d[5:7] == "10", h))
        except (FileNotFoundError, ValueError):       # relevé vide cette semaine-là
            pass
    resultat = {}                                     # {} : horaires abîmés, on n'en donne pas
    for ref, t in vus.items():
        if not ref[1]:
            continue
        h = {j: [x for _, x in t[j]] for j in t}
        h = {j: max(h[j], key=h[j].count) for j in h}
        # Le jeudi ne vient que d'octobre : s'il y était pareil au mercredi ou au
        # vendredi, il suit leurs horaires d'aujourd'hui.
        octobre = {j: [x for o, x in t[j] if o] for j in t}
        if robot == "burger_king" and octobre.get(3):
            for j in (2, 4):
                if octobre.get(j) and octobre[j][0] == octobre[3][0]:
                    h[3] = h[j]
                    break
        resultat[ref] = h
    return resultat


def groupes(h):
    """{0: [("10:00", "22:00")], …} -> [[0, 6, "10:00", "22:00"]], comme lire_horaires."""
    liste = []
    if len(h) < 2:                        # « lundi » tout seul : incomplet
        return None
    for j in sorted(h):
        for debut, fin in h[j]:
            avant = next((x for x in liste if x[1] == j - 1 and x[2:] == [debut, fin] and len(h[j]) == len(h[j - 1])), None)
            if avant:
                avant[1] = j
            else:
                liste.append([j, j, debut, fin])
    return liste or None


def officiels(pays, o):
    par_pays, ecartes = collections.defaultdict(list), collections.Counter()
    for robot in ROBOTS:
        normaux, ici = horaires_normaux(robot), collections.defaultdict(list)
        if robot == "burger_king":
            en_octobre = {cle(x["properties"]) for d in NORMALES_PRINCIPAL if d[5:7] == "10"
                          for x in s.lire("normal/burger_king_%s.geojson" % d[:10])["features"]}
        for x in s.lire("atp/%s.geojson" % robot)["features"]:
            t, g = x["properties"], x.get("geometry")
            if "end_date" in t or ESSAIS.search(" ".join(str(t.get(k)) for k in ("branch", "name", "addr:full", "addr:city"))):
                ecartes[robot, "essai ou fermé"] += 1
                continue
            if not g:
                ecartes[robot, "sans position"] += 1
                continue
            p = tuple(g["coordinates"][:2])
            if robot == "burger_king_cn":
                p = s.depuis_gcj(*p)
            iso = s.pays_du_point(pays, p, pays.iso2.get(t.get("addr:country")))
            if iso not in ATTENDU:
                ecartes[robot, "position fausse"] += 1
                continue
            h = normaux.get(cle(t)) if normaux else par_jour(t.get("opening_hours"))
            # Un jour absent est un jour de fermeture, sauf un jeudi tout seul ou un
            # restaurant absent des relevés d'octobre, les seuls à avoir les jeudis.
            if h and 3 not in h and robot == "burger_king" and (cle(t) not in en_octobre or (2 in h and 4 in h)):
                ecartes[robot, "horaires incomplets"] += 1
                h = None
            t = {k: repare(v) if k.startswith("addr:") else v for k, v in t.items()}
            f = dict(m.fiche(dict(t, opening_hours=None), iso), p=p, h=groupes(h or {}))
            f["adresse"] = adresse_propre(f["adresse"])
            f["tel"] = telephone(f["tel"])
            nom = sans_marque(t.get("branch") or t.get("name"))
            rue = sans_marque(t.get("addr:street_address")) or sans_marque(f["adresse"])
            f["rue"] = (nom or rue) if robot in PAR_NOM else rue
            if robot not in PAR_NOM and not re.search(r"\d", f["rue"].split(",")[0]) and robot != "burger_king":
                f["rue"] = ", ".join(f["rue"].split(",")[:2])      # « Via Andrea Solari, 3 »
            elif robot != "burger_king" and robot not in PAR_NOM:
                f["rue"] = f["rue"].split(",")[0]
            if robot == "burger_king_fr":             # « 2 Imp. Betelgeuse, 44470 Carquefou - 44470 CARQUEFOU »
                q = re.match(r"^(.*?)\s+-\s+(\d{5})\s+(.+)$", repare(t.get("addr:full")))
                if q:
                    f["ville"] = m.sans_majuscules(q.group(3))
                    f["rue"] = m.sans_majuscules(m.propre(re.sub(r",?\s*%s\b.*$" % q.group(2), "", q.group(1))).strip(" ,-"))
                    f["adresse"] = "%s, %s %s" % (f["rue"], q.group(2), f["ville"])
            if iso == "IND":
                f["rue"] = m.rue_courte(f["adresse"])
            if iso == "HND":
                f["ville"] = re.sub(r" D\.?C\.?$", "", f["ville"], flags=re.I)
            if iso in VILLES_FAUSSES or re.search(r"\d|\s-\s|^(Praha|Dublin) \d|,", f["ville"]):
                f["ville"] = ""
            if robot == "burger_king_uy":
                f["numeros"] = set(re.findall(r"\d{3,4}", f["adresse"]))
            f["ref"] = t.get("ref")
            ici[iso].append(f)
        for iso, liste in ici.items():
            if par_pays[iso]:                         # un autre robot a déjà ce pays
                # Même numéro de restaurant ou même téléphone à deux endroits : un seul
                # restaurant ; la bonne position est celle qu'OpenStreetMap confirme.
                g, sur_place = m.Grille(par_pays[iso]), m.Grille(o[iso])
                refs, neufs = {r["ref"]: r for r in par_pays[iso]}, []
                for r in liste:
                    meme = refs.get(r["ref"]) if robot == "burger_king_es_pt" else None
                    if meme:
                        if not sur_place.voisins(meme["p"], 250) and sur_place.voisins(r["p"], 250):
                            meme["p"] = r["p"]
                            ecartes[robot, "position corrigée"] += 1
                    elif not g.voisins(r["p"], 300) and not any(
                            r["tel"] and x["tel"] == r["tel"] for x in g.voisins(r["p"], 5000)):
                        neufs.append(r)
                liste = neufs
                ecartes[robot, "ajoutés à l'autre robot, " + iso] = len(liste)
            par_pays[iso] += liste
    for liste in par_pays.values():
        for r in liste:
            del r["ref"]
    print("Écartés :", dict(ecartes))
    return par_pays


def osm(pays):
    par_pays, ecartes = collections.defaultdict(list), collections.Counter()
    for x in s.lire("osm.json")["elements"]:
        t, c = x["tags"], x.get("center") or x
        if "lon" not in c or not re.search("cafe|restaurant|fast_food|food_court", t.get("amenity", "")):
            ecartes["sans restaurant"] += 1
            continue
        p = (c["lon"], c["lat"])
        iso = pays.trouver(*p)
        if iso not in ATTENDU:
            ecartes[iso] += 1
            continue
        f = dict(m.fiche(t, iso), p=p)
        f["tel"] = telephone(f["tel"])
        if f["h"] and len({j for x in f["h"] for j in range(x[0], x[1] + 1)}) < 2:
            f["h"] = None
        par_pays[iso].append(dict(f, date=x["timestamp"]))
    for iso, liste in par_pays.items():
        liste.sort(key=lambda r: r["date"], reverse=True)          # les plus récents d'abord
    print("OpenStreetMap, laissés de côté :", dict(ecartes))
    return par_pays


def overture(pays):
    par_pays = collections.defaultdict(list)
    with open(os.path.join(ICI, "restauration-burger-king-overture.json"), encoding="utf-8") as f:
        for r in json.load(f):
            p = tuple(r["p"])
            iso = s.pays_du_point(pays, p, pays.iso2.get(r["pays"]))
            # 0,8 tout rond en Uruguay : ce sont les positions fausses du site.
            if iso not in ATTENDU or r["c"] < SUR or (iso == "URY" and r["c"] == 0.8):
                continue
            if iso == "HKG" and p[0] > 113.95:        # seul l'aéroport reste ouvert
                continue
            if iso == "HKG":
                r = dict(r, adr="Hong Kong International Airport, Terminal 1")
            par_pays[iso].append(dict(m.officiel(iso, p, m.sans_majuscules(m.propre(r["adr"])).split(",")[0],
                                                 adresse_propre(r["adr"]), telephone(r["tel"]), None, bonne_url(r["web"]),
                                                 m.sans_majuscules(m.propre(r["loc"]))), c=r["c"]))
    return par_pays


def uruguay(a, o, v):
    """Chaque adresse officielle prend la position du restaurant d'Overture qui a le
    même numéro de rue, sinon d'OpenStreetMap à moins de 2,5 km. Sinon, rien."""
    g, liste = m.Grille(o), []
    for r in a:
        numeros = r.pop("numeros")
        pareil = [x for x in v if numeros & set(re.findall(r"\d{3,4}", x["adresse"])) and m.distance(x["p"], r["p"]) < 80000]
        if pareil:
            liste.append(dict(r, p=min(pareil, key=lambda x: m.distance(x["p"], r["p"]))["p"]))
        elif g.voisins(r["p"], 2500):
            liste.append(dict(r, approche=True))
        else:
            print("URY, position introuvable :", r["adresse"])
    return liste


def recaler(a, o):
    """Le même restaurant (même numéro de téléphone, pas partagé) est ailleurs dans
    OpenStreetMap, à moins de 3 km : on prend sa position, comme à Coquelles, où le
    site place sur une route le restaurant du terminal d'Eurotunnel."""
    def num(r):
        return re.sub(r"\D", "", r["tel"].split(",")[0])[-8:]
    na, no = collections.Counter(map(num, a)), collections.Counter(map(num, o))
    par_tel, g, n = {num(r): r for r in o}, m.Grille(o), 0
    for r in a:
        k = num(r)
        if len(k) == 8 and na[k] == 1 and no[k] == 1 and not g.voisins(r["p"], 250):
            if m.distance(r["p"], par_tel[k]["p"]) < 3000:
                r["p"], n = par_tel[k]["p"], n + 1
    return n


def sans_proches(liste, rayon):
    """Enlève les doubles, dans l'ordre de la liste."""
    g = m.Grille()
    for r in liste:
        if not g.voisins(r["p"], rayon):
            g.ajouter(r)
            yield r


def reunir(iso, a, o, v, fermes):
    """La liste officielle est presque complète (80 %) : ce qu'OpenStreetMap a en
    plus est souvent fermé. On n'en prend que ce qui y a été revu depuis 2025 et
    que le site officiel n'a pas retiré de sa liste cette année."""
    att = ATTENDU[iso]
    dates = {id(r): r.pop("date") for r in o}
    if a:
        maries, seuls, autres = m.marier(a, o)
        if len(a) >= 0.8 * att:
            autres = [r for r in autres if dates[id(r)] >= "2025" and not fermes.voisins(r["p"], 300)]
        liste, source = maries + seuls, "site officiel"
    else:
        # Un pays où OpenStreetMap a trop de restaurants en garde des fermés : on prend les plus récents.
        liste, autres, source = [], o if len(o) <= att + max(3, 0.2 * att) else o[:att], "OpenStreetMap"
    n, g = len(liste), m.Grille(liste)
    for r in autres:
        if a and (len(liste) >= att or g.voisins(r["p"], 400)):
            continue
        g.ajouter(r)
        liste.append(r)
    plus_osm = len(liste) - n
    for r in sorted(v, key=lambda r: -r["c"]):
        if len(liste) >= att:
            break
        if not g.voisins(r["p"], 400):
            r = {k: r[k] for k in r if k != "c"}
            g.ajouter(r)
            liste.append(r)
    plus_ov = len(liste) - n - plus_osm
    return source + (" + OSM (%d)" % plus_osm if a and plus_osm else "") + (" + Overture (%d)" % plus_ov if plus_ov else ""), liste


def ecrire(chaine, pays_de_la_chaine, villes):
    dossier = os.path.join(m.SORTIE, chaine)
    shutil.rmtree(dossier, ignore_errors=True)
    os.makedirs(dossier)
    noms, rang, points = [], {}, {}
    for iso, liste in pays_de_la_chaine.items():
        sites = collections.Counter("/".join(r["url"].split("/")[:3]) for r in liste if r["url"])
        site = sites.most_common(1)[0][0] + "/" if sites else SITE_MONDE
        for r in liste:
            r["v"] = tuple(n.replace(", Kosovo", "") for n in villes.nom(r))
            if not re.search(r"[^\W\d]{2}", r["rue"]):     # « 8059 » tout seul
                r["rue"] = ""
            if not r["url"] or len(r["url"]) > 200:
                r["url"] = site
        liste.sort(key=lambda r: (m.sans_accents(r["v"][0]), r["rue"]))
        points[iso] = []
        for r in liste:
            if r["v"] not in rang:
                rang[r["v"]] = len(noms)
                noms.append(r["v"][0] if r["v"][0] == r["v"][1] else list(r["v"]))
            rue = r["rue"] if len(r["rue"]) <= 48 else r["rue"][:46].rsplit(" ", 1)[0] + "…"
            points[iso].append([round(r["p"][0], 5), round(r["p"][1], 5), rang[r["v"]], rue])
        for k in range(0, len(liste), m.PAQUET):
            m.ecrire(os.path.join(dossier, "%s-%d.json" % (iso, k // m.PAQUET)),
                     [[r["adresse"], r["tel"], r["h"] or 0, r["url"]] for r in liste[k:k + m.PAQUET]])
    m.ecrire(os.path.join(m.SORTIE, chaine + ".json"),
             {"paquet": m.PAQUET, "pays": m.PAYS_EN_PLUS, "villes": noms, "points": points})
    print("%s : %d dans %d pays et territoires" % (chaine, sum(map(len, points.values())), len(points)))


def main():
    telecharger()
    pays = m.Pays()
    o, v = osm(pays), overture(pays)
    a = officiels(pays, o)
    fermes = m.Grille([{"p": tuple(x["geometry"]["coordinates"][:2])} for x in s.lire(
        "normal/burger_king_%s.geojson" % IL_Y_A_UN_AN[:10])["features"] if x.get("geometry")])
    a["URY"] = uruguay(a["URY"], o["URY"], v["URY"])
    print("Recalés sur OpenStreetMap par le téléphone :", {i: n for i in a for n in [recaler(a[i], o[i])] if n})
    villes, tout = m.Villes(pays), {}
    for iso in sorted(ATTENDU):
        source, liste = reunir(iso, m.sans_doubles(a.get(iso, []), 25), list(sans_proches(o.get(iso, []), 25)), v.get(iso, []), fermes)
        n, att = len(liste), ATTENDU[iso]
        print("%-4s officiel %5d  OSM %5d  Overture %4d  carte %5d  attendu %5s  %s%s" % (
            iso, len(a.get(iso, [])), len(o.get(iso, [])), len(v.get(iso, [])), n, att, source,
            "   <-- écart" if abs(n - att) > max(3, 0.15 * att) else ""))
        if liste:
            tout[iso] = liste
    ecrire("hungryjacks", {"AUS": tout.pop("AUS")}, villes)
    ecrire("burgerking", tout, villes)
    print("Absents :", sorted(set(ATTENDU) - set(tout) - {"AUS"}))


if __name__ == "__main__":
    main()
