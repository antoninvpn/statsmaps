#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_dirigeants_regions.py — qui dirige chaque région (États américains,
provinces canadiennes, États indiens et australiens, régions françaises…).

À lancer :  python3 scripts/build_dirigeants_regions.py
(bibliothèque standard de Python uniquement ; un robot GitHub le lance chaque
jour, voir .github/workflows/maj-dirigeants.yml)

Demandée par Antonin le 13 décembre 2026, avec les mêmes règles que la carte
des pays (scripts/build_dirigeants.py, dont on réutilise les outils) : celui
qui dirige VRAIMENT, son visage, femme ou homme, depuis quand.

Les sources :
  Wikipédia, une liste par pays (SOURCES, plus bas) ... QUI et DEPUIS QUAND.
      Les États-Unis : la liste donnée par Antonin. Pour la France, la liste de
      Wikipédia en français.
  Wikipédia, l'encadré en haut de l'article ......... les petits territoires
      (Nouvelle-Calédonie, île Norfolk…), qui n'ont pas de liste (SPECIAUX).
  Wikidata ....... femme ou homme, le nom en français, la photo.
  Wikimedia Commons ... les photos, leurs auteurs et leurs licences.

Comment une liste est lue : dans chaque ligne d'un tableau, la RÉGION est le
premier lien qui porte le nom d'une région du pays ; la PERSONNE est le premier
autre lien vers un être humain (Wikidata le dit) ; la DATE est la première
date écrite après elle. Ainsi, une colonne ajoutée ou déplacée sur la page ne
casse rien.

Écrit data/dirigeants-regions.json et les photos dans data/dirigeants-regions/.
Si le résultat paraît cassé, rien n'est écrit : la carte garde ce qu'elle avait.
"""

import datetime
import io
import json
import os
import re
import sys
import time
import unicodedata
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_dirigeants as bd  # noqa: E402  (les outils de la carte des pays)

RACINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
REGIONS = os.path.join(RACINE, "data", "regions.json")
SORTIE = os.path.join(RACINE, "data", "dirigeants-regions.json")
PHOTOS = os.path.join(RACINE, "data", "dirigeants-regions")
CADRAGES = bd.CADRAGES
SPARQL = "https://query.wikidata.org/sparql"

# (pays, wiki, page, début, fin) : où lire. La première source qui nomme une
# région l'emporte : en Inde, le ministre en chef passe avant le lieutenant-
# gouverneur, qui ne dirige que les territoires sans assemblée élue.
SOURCES = [
    ("USA", "en", "List of current United States governors", "==State governors", "==See also"),
    ("IND", "en", "Chief minister (India)", "== Current list", "== Deputy chief minister"),
    ("IND", "en", "List of current Indian governors",
     "== List of incumbent lieutenant governors and administrators", None),
    ("CAN", "en", "List of current first ministers of Canada", "==Current first ministers", None),
    ("AUS", "en", "Premiers and chief ministers of the Australian states and territories",
     "==Current premiers", "==Female heads"),
    ("FRA", "fr", "Liste des présidents des assemblées des régions de France",
     "=== Liste ===", "=== Récapitulatif"),
    # Brésil (ajouté le 13/12/2026) : la liste en portugais donne la date
    # d'entrée en fonction, pas celle en anglais.
    ("BRA", "pt", "Lista de governadores das unidades federativas do Brasil",
     "== Atuais governadores", None),
]

# Les territoires sans liste : (article de Wikipédia en anglais, la fonction à
# chercher dans son encadré « leader_title »).
SPECIAUX = {
    "FR-NC": ("New Caledonia", r"President of the Government"),
    "FR-PF": ("French Polynesia", r"President of French Polynesia\]\]"),
    "FR-PM": ("Saint Pierre and Miquelon", r"Territorial Council|President of the Collectivity"),
    "FR-MF": ("Collectivity of Saint Martin", r"Territorial Council"),
    "FR-BL": ("Saint Barthélemy", r"Territorial Council"),
    # À Wallis-et-Futuna, c'est l'administrateur supérieur (nommé par l'État)
    # qui exerce le pouvoir exécutif, pas le président de l'Assemblée.
    "FR-WF": ("Wallis and Futuna", r"Administrator Superior"),
    "AU-NF": ("Norfolk Island", r"Administrator"),
    "AU-IOT": ("Christmas Island", r"Administrator"),
}

# Deux personnes pour une même région : celle dont la ligne contient ce mot.
# En Corse et en Martinique, c'est le président du conseil EXÉCUTIF qui
# gouverne ; le président de l'assemblée la préside seulement.
PREFERE = {"FR-COR": "exécutif", "FR-MQ": "exécutif"}

# Le nom d'une région sur Wikipédia, quand ce n'est pas celui de data/regions.json.
AUTRES_NOMS = {
    "US-DC": ["Washington, D.C.", "District of Columbia"],
    "US-VI": ["United States Virgin Islands"],
    "IN-AN": ["Andaman and Nicobar Islands"],
    "FR-PAC": ["Provence-Alpes-Côte d'Azur"],
    "FR-GF": ["Guyane"],
    "BR-DF": ["Distrito Federal"],
}

# La fonction : (anglais, français au masculin, français au féminin).
TITRE_PAR_PAYS = {
    "USA": ("Governor", "Gouverneur", "Gouverneure"),
    "IND": ("Chief Minister", "Ministre en chef", "Ministre en chef"),
    "CAN": ("Premier", "Premier ministre", "Première ministre"),
    "AUS": ("Premier", "Premier ministre", "Première ministre"),
    "FRA": ("President of the Regional Council", "Président du conseil régional",
            "Présidente du conseil régional"),
    "BRA": ("Governor", "Gouverneur", "Gouverneure"),
}
LIEUTENANT = ("Lieutenant Governor", "Lieutenant-gouverneur", "Lieutenante-gouverneure")
ADMINISTRATEUR = ("Administrator", "Administrateur", "Administratrice")
CHEF_TERRITOIRE = ("Chief Minister", "Ministre en chef", "Ministre en chef")
TERRITORIAL = ("President of the Territorial Council", "Président du conseil territorial",
               "Présidente du conseil territorial")
TITRE_PAR_REGION = {
    "US-DC": ("Mayor", "Maire", "Maire"),
    "IN-LA": LIEUTENANT, "IN-AN": LIEUTENANT,
    "IN-CH": ADMINISTRATEUR, "IN-DH": ADMINISTRATEUR, "IN-LD": ADMINISTRATEUR,
    "AU-ACT": CHEF_TERRITOIRE, "AU-NT": CHEF_TERRITOIRE,
    "AU-NF": ADMINISTRATEUR, "AU-IOT": ADMINISTRATEUR,
    "FR-COR": ("President of the Executive Council of Corsica",
               "Président du conseil exécutif de Corse", "Présidente du conseil exécutif de Corse"),
    "FR-MQ": ("President of the Executive Council of Martinique",
              "Président du conseil exécutif de Martinique",
              "Présidente du conseil exécutif de Martinique"),
    "FR-GF": ("President of the Assembly of French Guiana", "Président de l’assemblée de Guyane",
              "Présidente de l’assemblée de Guyane"),
    "FR-YT": ("President of the Departmental Council", "Président du conseil départemental",
              "Présidente du conseil départemental"),
    "FR-NC": ("President of the Government", "Président du gouvernement",
              "Présidente du gouvernement"),
    "FR-PF": ("President of French Polynesia", "Président de la Polynésie française",
              "Présidente de la Polynésie française"),
    "FR-PM": TERRITORIAL, "FR-MF": TERRITORIAL, "FR-BL": TERRITORIAL,
    "FR-WF": ("Senior Administrator", "Administrateur supérieur", "Administratrice supérieure"),
}

# Le parti (demande d'Antonin, 13/12/2026 : d'abord les États-Unis). Lu dans
# la ligne de la liste Wikipédia : le premier de ces liens après le nom.
# Ailleurs, pas encore de parti : la carte les montre en gris.
PARTIS = {
    # « {{party color|Republican Party (United States)}} », ou un lien vers le
    # parti de l'État affiché « Republican » (« [[Alabama Republican Party|Republican]] »).
    "USA": [("dem", r"Democratic Party \(United States\)|\|\s*Democratic[^\]|]*\]\]"),
            ("rep", r"Republican Party \(United States\)|\|\s*Republican[^\]|]*\]\]"),
            ("ind", r"Independent politician|\|\s*Independent[^\]|]*\]\]")],
}


def parti_de(pays, ligne):
    trouves = [(m.start(), code) for code, motif in PARTIS.get(pays, [])
               for m in [re.search(motif, ligne)] if m]
    return min(trouves)[1] if trouves else None


# Ni article ni fiche Wikidata : femme ou homme, dit à la main.
GENRES = {"Fiona McKergow": "f", "Xavier Lédée": "h"}

# Le nom en français, quand celui de Wikidata est mal choisi : un surnom à la
# place du nom (« Rocky Simpson »), une formule de politesse (« Shri »).
NOMS_FR = {"Q23761322": "R. J. Simpson", "Q7503817": "Lalduhoma",
           "Q21020005": "Daniel Vilela",
           "Q59247737": "Soldado Sampaio",
           "Q10357567": "Ratinho Júnior",
           "Q60392579": "Tarcísio de Freitas",
           "Q138774899": "Ricardo Couto"}

MOIS_FR = {m: i + 1 for i, m in enumerate(
    "janvier février mars avril mai juin juillet août septembre octobre "
    "novembre décembre".split())}
MOIS_EN = bd.MOIS
MOIS_PT = {m: i + 1 for i, m in enumerate(
    "janeiro fevereiro março abril maio junho julho agosto setembro outubro "
    "novembro dezembro".split())}

dit = bd.dit


# --- 1. Lire Wikipédia ----------------------------------------------------

def page(wiki, titre):
    if wiki == "en":
        return bd.page(titre)
    adresse = bd.WIKIPEDIA.replace("//en.", "//%s." % wiki)
    w = bd.demander(adresse, action="parse", page=titre, prop="wikitext",
                    redirects=1)["parse"]["wikitext"]
    w = re.sub(r"<!--.*?-->", "", w, flags=re.S)
    w = re.sub(r"<ref[^>/]*/>|<ref[^>]*>.*?</ref>", "", w, flags=re.S)
    # Les notes (« Nota de rodapé » en portugais) nomment l'ancien titulaire.
    while True:
        g = bd.gabarits(w, ("Nota de rodapé", "nota de rodapé", "efn", "note"))
        if not g:
            return w
        debut, _, fin, _ = g[-1]
        w = w[:debut] + w[fin:]


def norm(texte):
    """« Conseil régional d'Île-de-France » -> « ile-de-france »."""
    t = unicodedata.normalize("NFD", texte or "")
    t = "".join(c for c in t if unicodedata.category(c) != "Mn").lower()
    t = t.replace("’", "'").replace("<br>", " ").replace("<br />", " ").replace("_", " ")
    t = re.sub(r"\s*\([^)]*\)\s*$", "", t)
    t = re.sub(r"^(governor|chief minister|premier|mayor|lieutenant governor|administrator)"
               r" of (the )?", "", t)
    t = re.sub(r"^(conseil regional|conseil departemental|assemblee|collectivite territoriale)"
               r" (de la |de l'|d'|du |des |de )", "", t)
    t = re.sub(r"^the ", "", t)
    return re.sub(r"\s+", " ", t).strip()


def sans_sortname(texte):
    """{{sortname|Kay|Ivey|Kay Ivey}} -> [[Kay Ivey]], pour lire les liens d'un coup."""
    for debut, _, fin, _ in reversed(bd.gabarits(texte, ("sortname",))):
        article = bd.article_de(texte[debut:fin])
        texte = texte[:debut] + "[[%s]]" % article + texte[fin:]
    return texte


LIEN = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|([^\]]*))?\]\]")


def liens(texte):
    """[(position, article, texte affiché)]"""
    return [(m.start(), m.group(1).strip(), (m.group(2) or m.group(1)).strip())
            for m in LIEN.finditer(texte)]


def date_apres(texte):
    """La première date écrite dans le texte, « AAAA-MM-JJ », ou None."""
    trouvees = []
    for m in re.finditer(r"\{\{\s*(dts|start date(?: and age)?|ayd|date)\s*\|([^{}]*)\}\}",
                         texte, re.I):
        bouts = [b.strip() for b in m.group(2).split("|") if "=" not in b]
        date = None
        if len(bouts) >= 3 and all(b.isdigit() for b in bouts[:3]):
            date = (int(bouts[0]), int(bouts[1]), int(bouts[2]))
            if m.group(1).lower() == "date":           # {{date|5|9|2024}} (fr)
                date = (date[2], date[1], date[0])
        elif len(bouts) >= 3 and bouts[1].lower() in MOIS_FR:
            date = (int(bouts[2]), MOIS_FR[bouts[1].lower()], int(bouts[0]))
        elif bouts:
            date = texte_en_date(bouts[0])
        if date:
            trouvees.append((m.start(), date))
    sans_gabarits = re.sub(r"\{\{[^{}]*\}\}", lambda m: " " * len(m.group(0)), texte)
    for m in re.finditer(r"(\d{1,2})(?:er)?\s+(%s)\s+(\d{4})" % "|".join(list(MOIS_EN) + list(MOIS_FR)),
                         sans_gabarits, re.I):
        trouvees.append((m.start(), texte_en_date(m.group(0))))
    for m in re.finditer(r"(%s)\s+(\d{1,2}),\s+(\d{4})" % "|".join(MOIS_EN), sans_gabarits):
        trouvees.append((m.start(), texte_en_date(m.group(0))))
    # « 2 de abril de 2026 », « 1.º de janeiro de 2023 » (portugais)
    for m in re.finditer(r"(\d{1,2})(?:\.?º)?\s+de\s+(%s)\s+de\s+(\d{4})" % "|".join(MOIS_PT),
                         sans_gabarits, re.I):
        trouvees.append((m.start(), (int(m.group(3)), MOIS_PT[m.group(2).lower()],
                                     int(m.group(1)))))
    trouvees = [t for t in trouvees if t[1]]
    if not trouvees:
        return None
    a, mois, j = min(trouvees)[1]
    return "%04d-%02d-%02d" % (a, mois, j)


def texte_en_date(t):
    m = re.search(r"(\d{1,2})(?:er)?\s+([A-Za-zéû]+)\s+(\d{4})", t)
    if m:
        mois = MOIS_EN.get(m.group(2).capitalize()) or MOIS_FR.get(m.group(2).lower())
        return (int(m.group(3)), mois, int(m.group(1))) if mois else None
    m = re.search(r"([A-Za-z]+)\s+(\d{1,2}),\s+(\d{4})", t)
    if m and m.group(1).capitalize() in MOIS_EN:
        return (int(m.group(3)), MOIS_EN[m.group(1).capitalize()], int(m.group(2)))
    return None


def lire_liste(pays, wiki, titre, debut, fin, alias):
    """{région : [(articles candidats, date, texte de la ligne)]}"""
    w = page(wiki, titre)
    i = w.index(debut)
    if fin:
        j = w.index(fin, i)
    else:   # jusqu'au titre suivant du même niveau
        m = re.search(r"\n==[^=]", w[i + 3:])
        j = i + 3 + m.start() if m else len(w)
    morceau = w[i:j]
    sortie = {}
    for tableau in re.findall(r"\{\|.*?\n\|\}", morceau, flags=re.S):
        for cases in bd.grille(tableau):
            ligne = sans_sortname("\n| ".join(cases))
            tous = liens(ligne)
            region = next((alias[norm(x)] for _, a, t in tous for x in (a, t)
                           if norm(x) in alias), None)
            if not region:
                continue
            candidats = []
            for pos, article, texte in tous:
                if norm(article) in alias or norm(texte) in alias:
                    continue
                if re.match(r"(file|image|fichier|ficheiro|arquivo|list of|liste des|lista de|"
                            r"category|categoria):?", article, re.I):
                    continue
                if article not in [c[1] for c in candidats]:
                    candidats.append((pos, article))
            if candidats:
                sortie.setdefault(region, []).append((candidats[:4], ligne))
    return sortie


def lire_encadre(article, motif):
    """(article de la personne ou son nom, article de la fonction), d'après
    l'encadré « leader_titleN / leader_nameN » d'un article de Wikipédia."""
    w = bd.page(article)
    titres = dict(re.findall(r"\|\s*leader_title(\d)\s*=\s*([^\n]*)", w))
    noms = dict(re.findall(r"\|\s*leader_name(\d)\s*=\s*([^\n]*)", w))
    for n, titre in sorted(titres.items()):
        if re.search(motif, titre) and n in noms:
            nom = sans_sortname(noms[n])
            l = liens(nom)
            fonction = liens(titre)
            return ((l[0][1] if l else bd.sans_liens(nom)),
                    fonction[0][1] if fonction else None)
    return None, None


# --- 2. Wikidata ----------------------------------------------------------

def humains(qids):
    """Ceux des identifiants qui désignent un être humain."""
    sortie = set()
    for paquet in bd.par_paquets(qids, 200):
        requete = ("SELECT ?q WHERE { VALUES ?q { %s } ?q wdt:P31 wd:Q5 }"
                   % " ".join("wd:" + q for q in paquet))
        d = bd.demander(SPARQL, query=requete)
        sortie.update(r["q"]["value"].rsplit("/", 1)[1] for r in d["results"]["bindings"])
        time.sleep(1)
    return sortie


def debut_de_fonction(personne, fonction):
    """La date d'entrée en fonction, d'après Wikidata (P39, sans date de fin)."""
    if not personne or not fonction:
        return None
    e = bd.demander(bd.WIKIDATA, action="wbgetentities", ids=personne,
                    props="claims")["entities"].get(personne, {})
    for c in e.get("claims", {}).get("P39", []):
        v = c.get("mainsnak", {}).get("datavalue", {}).get("value", {})
        q = c.get("qualifiers", {})
        if v.get("id") == fonction and "P582" not in q and "P580" in q:
            t = q["P580"][0].get("datavalue", {}).get("value", {}).get("time", "")
            if re.match(r"\+\d{4}-\d\d-\d\d", t) and t[6:8] != "00" and t[9:11] != "00":
                return t[1:11]
    return None


# --- 3. Le déroulé --------------------------------------------------------

def main():
    with io.open(REGIONS, encoding="utf-8") as f:
        regions = {e["properties"]["iso"]: e["properties"] for e in json.load(f)["features"]}

    alias_par_pays = {}
    for code, p in regions.items():
        noms = [p["fr"], p["en"]] + AUTRES_NOMS.get(code, [])
        for n in noms:
            if n:
                alias_par_pays.setdefault(p["pays"], {})[norm(n)] = code

    dit("→ Wikipédia : qui dirige chaque région ?")
    lignes = {}
    for pays, wiki, titre, debut, fin in SOURCES:
        lu = lire_liste(pays, wiki, titre, debut, fin, alias_par_pays[pays])
        dit("  %s : %d régions" % (titre, len(lu)))
        for region, l in lu.items():
            lignes.setdefault(region, l)

    articles = {a for l in lignes.values() for cands, _ in l for _, a in cands}
    qids = {}
    for wiki in ("en", "fr", "pt"):
        reste = [a for a in articles if a not in qids]
        adresse = bd.WIKIPEDIA
        bd.WIKIPEDIA = adresse.replace("//en.", "//%s." % wiki)
        try:
            qids.update(bd.identifiants(reste))
        finally:
            bd.WIKIPEDIA = adresse
    vrais = humains({q for q in qids.values()})

    retenus = {}   # région -> (qid ou None, nom, date, article de la fonction)
    partis = {}    # région -> "dem", "rep"…
    for region, l in lignes.items():
        mot = PREFERE.get(region)
        l = sorted(l, key=lambda x: mot not in x[1]) if mot else l
        cands, ligne = l[0]
        if mot:
            # La personne dont la case dit « exécutif ».
            cands = sorted(cands, key=lambda c: mot not in ligne[c[0]:c[0] + 200])
        for pos, article in cands:
            q = qids.get(article)
            if q in vrais:
                retenus[region] = (q, article, date_apres(ligne[pos:]), None)
                partis[region] = parti_de(regions[region]["pays"], ligne[pos:])
                break

    dit("→ Wikipédia : les petits territoires")
    for region, (article, motif) in SPECIAUX.items():
        try:
            nom, fonction = lire_encadre(article, motif)
        except Exception as ex:
            dit("  %s : illisible (%s)" % (region, ex))
            continue
        if not nom:
            dit("  %s : personne trouvée dans l'encadré" % region)
            continue
        q = bd.identifiants([nom]).get(nom)
        fq = bd.identifiants([fonction]).get(fonction) if fonction else None
        retenus[region] = (q, nom, debut_de_fonction(q, fq) if q else None, fq)
        time.sleep(1)

    manquent = sorted(set(regions) - set(retenus))
    dit("  %d régions lues ; sans dirigeant : %s" % (len(retenus), ", ".join(manquent) or "aucune"))

    dit("→ Wikidata : femme ou homme, nom, photo")
    infos = bd.fiches([q for q, _, _, _ in retenus.values() if q])
    images = bd.photos([n for i in infos.values() for n in i["photos"]])
    propre = lambda n: (n or "").replace("_", " ")
    for q, i in infos.items():
        bonne = lambda n: (images.get(propre(n)) and images[propre(n)]["vignette"]
                           and not images[propre(n)]["russe"])
        bonnes = [n for n in i["photos"] if n and bonne(n)]
        if not bonnes:
            autres = bd.autres_photos(i["wikis"])
            images.update(bd.photos([n for n in autres if propre(n) not in images]))
            bonnes = [n for n in autres if bonne(n)]
        i["photo"] = bonnes[0] if bonnes else None

    ancien = {}
    if os.path.exists(SORTIE):
        with io.open(SORTIE, encoding="utf-8") as f:
            ancien = json.load(f).get("regions", {})
    cadrages = {}
    if os.path.exists(CADRAGES):
        with io.open(CADRAGES, encoding="utf-8") as f:
            cadrages = json.load(f)

    os.makedirs(PHOTOS, exist_ok=True)
    sortie, sans_date, sans_photo, sans_parti = {}, [], [], []
    for region, (q, article, date, _) in sorted(retenus.items()):
        i = infos.get(q, {}) if q else {}
        g = i.get("g") or GENRES.get(article)
        en, fr_m, fr_f = TITRE_PAR_REGION.get(region) or TITRE_PAR_PAYS[regions[region]["pays"]]
        fiche = {
            "q": q, "fr": NOMS_FR.get(q) or i.get("fr") or article, "en": i.get("en") or article,
            "g": g, "ne": i.get("ne"),
            "titre": {"en": en, "fr": fr_f if g == "f" else fr_m},
            "depuis": date,
        }
        if partis.get(region):
            fiche["parti"] = partis[region]
        elif regions[region]["pays"] in PARTIS:
            sans_parti.append(region)
        if not date:
            sans_date.append(region)
        image = images.get(propre(i.get("photo"))) if q else None
        if image and image["vignette"]:
            nom = "%s.jpg" % q
            chemin = os.path.join(PHOTOS, nom)
            grande = os.path.join(PHOTOS, "g-" + nom)
            meme = (ancien.get(region, {}).get("photo") or {}).get("page") == image["page"]
            deja = meme and os.path.exists(chemin) and os.path.exists(grande)
            if deja or (bd.telecharger_photo(image["vignette"], chemin) and
                        bd.telecharger_photo(image["vignette"].replace("/250px-", "/500px-"), grande)):
                fiche["photo"] = {"page": image["page"], "auteur": image["auteur"],
                                  "licence": image["licence"]}
                if image["page"] in cadrages:
                    fiche["photo"]["visage"] = cadrages[image["page"]]
        if "photo" not in fiche:
            sans_photo.append(region)
        sortie[region] = fiche

    dit("  sans date :", ", ".join(sans_date) or "aucune")
    dit("  sans photo :", ", ".join(sans_photo) or "aucune")
    dit("  sans parti (États-Unis) :", ", ".join(sans_parti) or "aucun")
    dit("  femme/homme inconnu :", ", ".join(k for k, v in sortie.items() if not v["g"]) or "aucun")

    # Le garde-fou : mieux vaut une carte d'hier qu'une carte cassée.
    attendus = max(120, int(len(ancien) * 0.95))
    if len(sortie) < attendus:
        sys.exit("✗ Résultat suspect (%d régions) : rien n'est écrit." % len(sortie))
    changes = [k for k, v in sortie.items() if k in ancien and ancien[k]["q"] != v["q"]]
    # Début janvier, beaucoup changent pour de vrai : les gouverneurs élus en
    # novembre aux États-Unis, ceux du Brésil le 6 janvier (années paires + 1).
    aujourdhui = datetime.date.today()
    limite = 60 if aujourdhui.month == 1 and aujourdhui.day <= 20 else 15
    if len(changes) > limite and "--force" not in sys.argv:
        sys.exit("✗ %d dirigeants changent d'un coup (%s) : rien n'est écrit. "
                 "Si c'est normal : relancer avec --force." % (len(changes), ", ".join(changes)))

    utiles = {p + f["q"] + ".jpg" for f in sortie.values() if f.get("photo") for p in ("", "g-")}
    for nom in os.listdir(PHOTOS):
        if nom.endswith(".jpg") and nom not in utiles:
            os.remove(os.path.join(PHOTOS, nom))
    if sortie == ancien:
        dit("✓ Rien n'a changé.")
        return
    with io.open(SORTIE, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"maj": datetime.date.today().isoformat(), "regions": sortie}, f,
                  ensure_ascii=False, indent=0, sort_keys=True)
    dit("✓ %d régions écrites dans data/dirigeants-regions.json" % len(sortie))


if __name__ == "__main__":
    main()
