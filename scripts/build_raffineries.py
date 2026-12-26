#!/usr/bin/env python3
"""
LA CARTE DES RAFFINERIES DE PÉTROLE (rubrique Industrie)
========================================================

Demande d'Antonin (26/12/2026) : toutes les raffineries de pétrole et leur
propriétaire, y compris les anciennes (fermées), sur le modèle des hôtels.

Ce script lit deux tables faites à la main, faciles à corriger :
  scripts/raffineries-liste.txt          les raffineries
  scripts/raffineries-proprietaires.txt  les propriétaires
et écrit le fichier que la carte lit : data/raffineries/raffineries.json.

POUR CORRIGER : changer la ligne dans la table, relancer ce script.
UN LOGO : déposer data/raffineries/logos/<code>.svg (ou .png), relancer ce
script. Sans logo, le nom du propriétaire est écrit sur la tuile.

SOURCES (relevé du 26/12/2026)
  Liste de départ : Wikipédia, « List of oil refineries ». Les projets dont le
  chantier n'a pas commencé et les lignes en double sont laissés de côté.
  Positions, capacités, raffineries absentes de Wikipédia (surtout en Chine) :
  Climate TRACE (CC BY 4.0), OpenStreetMap, Wikipédia, Wikidata.
  États-Unis : registre officiel de l'EIA au 1er janvier 2026.
  Propriétaires changés récemment : vérifiés un par un dans la presse.
"""

import json
import os
import re

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)
DOSSIER = os.path.join(RACINE, "data", "raffineries")

# Les territoires qui ne sont pas dans data/pays.json. Curaçao et la Martinique
# ont deux drapeaux, comme Aruba : leur État puis le leur (Antonin, 26/12/2026).
PAYS_EN_PLUS = {
    "ABW": {"fr": "Aruba", "en": "Aruba", "d": "🇦🇼"},
    "CUW": {"fr": "Curaçao", "en": "Curaçao", "d": "🇳🇱🇨🇼"},
    "MTQ": {"fr": "Martinique", "en": "Martinique", "d": "🇫🇷🇲🇶"},
    "PRI": {"fr": "Porto Rico", "en": "Puerto Rico", "d": "🇵🇷"},
    "VIR": {"fr": "Îles Vierges des États-Unis", "en": "United States Virgin Islands", "d": "🇺🇸🇻🇮"},
}


# « S:DZ » -> « État algérien » / « Algerian state ».
ETATS = {
    "AO": ("angolais", "Angolan"),
    "AR": ("argentin", "Argentine"),
    "AZ": ("azerbaïdjanais", "Azerbaijani"),
    "BD": ("bangladais", "Bangladeshi"),
    "BH": ("bahreïnien", "Bahraini"),
    "BO": ("bolivien", "Bolivian"),
    "BR": ("brésilien", "Brazilian"),
    "BY": ("bélarusse", "Belarusian"),
    "CD": ("congolais", "Congolese"),
    "CG": ("congolais", "Congolese"),
    "CI": ("ivoirien", "Ivorian"),
    "CL": ("chilien", "Chilean"),
    "CM": ("camerounais", "Cameroonian"),
    "CN": ("chinois", "Chinese"),
    "CO": ("colombien", "Colombian"),
    "CR": ("costaricien", "Costa Rican"),
    "CU": ("cubain", "Cuban"),
    "DE": ("allemand", "German"),
    "DO": ("dominicain", "Dominican"),
    "DZ": ("algérien", "Algerian"),
    "EC": ("équatorien", "Ecuadorian"),
    "EG": ("égyptien", "Egyptian"),
    "GA": ("gabonais", "Gabonese"),
    "GH": ("ghanéen", "Ghanaian"),
    "ID": ("indonésien", "Indonesian"),
    "IN": ("indien", "Indian"),
    "IR": ("iranien", "Iranian"),
    "JM": ("jamaïcain", "Jamaican"),
    "KE": ("kényan", "Kenyan"),
    "KW": ("koweïtien", "Kuwaiti"),
    "KZ": ("kazakh", "Kazakh"),
    "LK": ("sri-lankais", "Sri Lankan"),
    "LY": ("libyen", "Libyan"),
    "MM": ("birman", "Myanmar"),
    "MN": ("mongol", "Mongolian"),
    "MR": ("mauritanien", "Mauritanian"),
    "MX": ("mexicain", "Mexican"),
    "MY": ("malaisien", "Malaysian"),
    "NE": ("nigérien", "Nigerien"),
    "NG": ("nigérian", "Nigerian"),
    "NO": ("norvégien", "Norwegian"),
    "OM": ("omanais", "Omani"),
    "PE": ("péruvien", "Peruvian"),
    "PK": ("pakistanais", "Pakistani"),
    "PL": ("polonais", "Polish"),
    "PY": ("paraguayen", "Paraguayan"),
    "QA": ("qatarien", "Qatari"),
    "RU": ("russe", "Russian"),
    "SA": ("saoudien", "Saudi"),
    "SD": ("soudanais", "Sudanese"),
    "SN": ("sénégalais", "Senegalese"),
    "SR": ("surinamais", "Surinamese"),
    "SS": ("sud-soudanais", "South Sudanese"),
    "TD": ("tchadien", "Chadian"),
    "TH": ("thaïlandais", "Thai"),
    "TN": ("tunisien", "Tunisian"),
    "TT": ("trinidadien", "Trinidadian"),
    "TZ": ("tanzanien", "Tanzanian"),
    "UY": ("uruguayen", "Uruguayan"),
    "UZ": ("ouzbek", "Uzbek"),
    "VE": ("vénézuélien", "Venezuelan"),
    "VN": ("vietnamien", "Vietnamese"),
    "ZA": ("sud-africain", "South African"),
    "ZM": ("zambien", "Zambian"),
}


def lignes(nom):
    with open(os.path.join(ICI, nom), encoding="utf-8") as f:
        return [l.rstrip("\n") for l in f if l.strip() and l[0] != "#"]


def drapeau(code):
    return "".join(chr(0x1F1E6 + ord(c) - 65) for c in code)


def deux_langues(texte):
    """« Alger/Algiers » -> {"fr": "Alger", "en": "Algiers"} ; sinon le texte."""
    if "/" in texte:
        fr, en = texte.split("/")
        return {"fr": fr, "en": en}
    return texte


def pays_du_monde():
    with open(os.path.join(RACINE, "data", "pays.json"), encoding="utf-8") as f:
        return {p["properties"]["iso"]: p["properties"] for p in json.load(f)["features"]}


def parents(texte):
    """« AE Mubadala;S:FR » -> [[drapeau, nom], …]. « S:FR » = l'État français."""
    if texte.startswith("{"):
        fr, en = texte.strip("{}").split("/")
        a, b = re.split(r", (?=[A-Z]{2} )", fr), re.split(r", (?=[A-Z]{2} )", en)
        r = []
        for x, y in zip(a, b):
            if re.match(r"[A-Z]{2} ", x):
                r.append([drapeau(x[:2]), x[3:] if x[3:] == y[3:] else {"fr": x[3:], "en": y[3:]}])
            else:
                r.append(["", {"fr": x, "en": y}])
        return r
    r = []
    for x in filter(None, texte.split(";")):
        if x.startswith("S:"):
            fr, en = ETATS[x[2:]]
            r.append([drapeau(x[2:]), {"fr": "État " + fr, "en": en + " state"}])
        else:
            r.append([drapeau(x[:2]), x[3:]])
    return r


# Qui contrôle chaque propriétaire : « E » un État, « M » un État en partie,
# « ? » non connu, « » privé (la dernière colonne de la table).
CONTROLE = {}


def a_l_etat(q):
    """À qui est la raffinerie : « e » à un État (plus de la moitié), « m » en
    partie, « p » privée, « ? » non connu. Sans parts écrites, on suppose des
    parts égales ; la part qui manque compte comme privée."""
    seul = 100 / len(q)
    publics = sum((x[1] if len(q) > 1 and len(x) > 1 else seul) for x in q if CONTROLE[x[0]] == "E")
    if publics > 50:
        return "e"
    if publics or any(CONTROLE[x[0]] == "M" for x in q):
        return "m"
    return "?" if any(CONTROLE[x[0]] == "?" for x in q) else "p"


def main():
    monde = pays_du_monde()
    logos = {}
    for f in sorted(os.listdir(os.path.join(DOSSIER, "logos"))):
        logos[f.rsplit(".", 1)[0]] = f

    proprios = {}
    for l in lignes("raffineries-proprietaires.txt"):
        code, d, nom, parent, etat = (l.split("|") + [""])[:5]
        if code in proprios:
            raise SystemExit("propriétaire en double : " + code)
        p = {"n": deux_langues(nom.strip("{}")), "d": drapeau(d)}
        pp = parents(parent)
        if pp:
            p["p"] = pp
        CONTROLE[code] = etat or ("E" if "S:" in parent else "")
        if code in logos:
            p["l"] = logos[code]
        proprios[code] = p

    raffineries, vus = [], set()
    for l in lignes("raffineries-liste.txt"):
        i, iso, nom, qui, etat, annee, lat, lon, approx, cap = l.split(";")
        if i in vus or etat not in "ofc":
            raise SystemExit("ligne à revoir : " + l)
        if iso not in monde and iso not in PAYS_EN_PLUS:
            raise SystemExit("pays inconnu : " + l)
        vus.add(i)
        q = []
        for x in qui.split("+"):
            code, _, part = x.partition(" ")
            if code not in proprios:
                raise SystemExit("propriétaire inconnu : " + l)
            q.append([code, float(part)] if part else [code])
        r = {"id": i, "n": deux_langues(nom), "iso": iso, "q": q, "e": etat, "g": a_l_etat(q),
             "lat": round(float(lat), 4), "lon": round(float(lon), 4)}
        if annee:
            r["a"] = int(annee)
        if approx:
            r["approx"] = 1
        if cap:
            r["c"] = int(cap)
        raffineries.append(r)

    servis = {q[0] for r in raffineries for q in r["q"]}
    proprios = {k: v for k, v in proprios.items() if k in servis}
    with open(os.path.join(DOSSIER, "raffineries.json"), "w", encoding="utf-8") as f:
        json.dump({"maj": "2026-12-26", "pays": PAYS_EN_PLUS, "proprietaires": proprios,
                   "raffineries": raffineries}, f, ensure_ascii=False, separators=(",", ":"))
    n = {e: sum(r["e"] == e for r in raffineries) for e in "ofc"}
    print("%d raffineries : %d en service, %d fermées, %d en construction ; "
          "%d propriétaires, dont %d avec logo"
          % (len(raffineries), n["o"], n["f"], n["c"], len(proprios),
             sum("l" in p for p in proprios.values())))
    print("À un État : %d, en partie : %d, privées : %d, non connu : %d"
          % tuple(sum(r["g"] == g for r in raffineries) for g in "emp?"))


if __name__ == "__main__":
    main()
