#!/usr/bin/env python3
"""
LA CARTE DES CENTRALES NUCLÉAIRES (rubrique Industrie)
======================================================

Demande d'Antonin (31/12/2026) : les centrales nucléaires du monde sur le
modèle de la carte des raffineries, les fermées en rouge.

Ce script lit trois tables faites à la main, faciles à corriger :
  scripts/centrales-nucleaires-liste.txt          les centrales
  scripts/centrales-nucleaires-proprietaires.txt  les propriétaires
  scripts/centrales-nucleaires-constructeurs.txt  les constructeurs qui ne
                                                  possèdent aucune centrale
et écrit le fichier que la carte lit :
  data/centrales-nucleaires/centrales.json.

POUR CORRIGER : changer la ligne dans la table, relancer ce script.
UN LOGO : déposer data/centrales-nucleaires/logos/<code>.svg (ou .png),
relancer ce script. Sans logo, le nom du propriétaire est écrit sur la tuile.

SOURCES (relevé du 31/12/2026)
  Wikipédia : « List of nuclear power stations » (lien donné par Antonin),
  « List of commercial nuclear reactors » (d'après PRIS, l'inventaire de
  l'AIEA) et l'article de chaque centrale. Changements de propriétaire de 2026
  vérifiés dans la presse (Borssele, Hinkley Point B, Hunterston B, Belgique).
"""

import json
import os

from build_raffineries import ETATS, deux_langues, drapeau, lignes, pays_du_monde
import build_raffineries

RACINE = build_raffineries.RACINE
DOSSIER = os.path.join(RACINE, "data", "centrales-nucleaires")

# Les pays absents de la table des raffineries.
ETATS.update({
    "AM": ("arménien", "Armenian"),
    "BE": ("belge", "Belgian"),
    "BG": ("bulgare", "Bulgarian"),
    "CA": ("canadien", "Canadian"),
    "CZ": ("tchèque", "Czech"),
    "ES": ("espagnol", "Spanish"),
    "FI": ("finlandais", "Finnish"),
    "FR": ("français", "French"),
    "GB": ("britannique", "British"),
    "HR": ("croate", "Croatian"),
    "HU": ("hongrois", "Hungarian"),
    "IT": ("italien", "Italian"),
    "JP": ("japonais", "Japanese"),
    "KR": ("sud-coréen", "South Korean"),
    "LT": ("lituanien", "Lithuanian"),
    "RO": ("roumain", "Romanian"),
    "SE": ("suédois", "Swedish"),
    "SI": ("slovène", "Slovenian"),
    "TW": ("taïwanais", "Taiwanese"),
    "UA": ("ukrainien", "Ukrainian"),
    "US": ("américain", "US"),
})


def main():
    monde = pays_du_monde()
    logos = {}
    for f in sorted(os.listdir(os.path.join(DOSSIER, "logos"))):
        logos[f.rsplit(".", 1)[0]] = f

    proprios = {}
    for l in lignes("centrales-nucleaires-proprietaires.txt"):
        code, d, nom, parent, etat = (l.split("|") + [""])[:5]
        if code in proprios:
            raise SystemExit("propriétaire en double : " + code)
        p = {"n": deux_langues(nom.strip("{}")), "d": drapeau(d)}
        pp = build_raffineries.parents(parent)
        if pp:
            p["p"] = pp
        build_raffineries.CONTROLE[code] = etat or ("E" if "S:" in parent else "")
        if code in logos:
            p["l"] = logos[code]
        proprios[code] = p

    # Les constructeurs : ceux de leur table, et les propriétaires qui en ont
    # aussi construit (Rosatom, CNNC, EDF…).
    batisseurs = {}
    for l in lignes("centrales-nucleaires-constructeurs.txt"):
        code, d, nom = l.split("|")
        if code in batisseurs or code in proprios:
            raise SystemExit("constructeur en double : " + code)
        batisseurs[code] = {"n": deux_langues(nom.strip("{}")), "d": drapeau(d)}
    for code, p in proprios.items():
        batisseurs[code] = {k: v for k, v in p.items() if k != "l"}

    centrales, vus = [], set()
    for l in lignes("centrales-nucleaires-liste.txt"):
        i, iso, nom, qui, etat, annee, debut, lat, lon, approx, reacteurs, cap, note, par = l.split(";")
        if i in vus or etat not in "ofc":
            raise SystemExit("ligne à revoir : " + l)
        if iso not in monde:
            raise SystemExit("pays inconnu : " + l)
        vus.add(i)
        q = []
        for x in qui.split("+"):
            code, _, part = x.partition(" ")
            if code not in proprios:
                raise SystemExit("propriétaire inconnu : " + l)
            q.append([code, float(part)] if part else [code])
        r = {"id": i, "n": deux_langues(nom), "iso": iso, "q": q, "e": etat, "g": build_raffineries.a_l_etat(q),
             "r": [int(x) for x in reacteurs.split("/")],
             "lat": round(float(lat), 4), "lon": round(float(lon), 4)}
        # Aucun réacteur ne tourne, mais tous ne sont pas fermés : « À l'arrêt ».
        if etat == "o" and not r["r"][0] and r["r"][1]:
            r["e"] = "s"
        if annee:
            r["a"] = int(annee)
        if debut:
            r["d"] = int(debut)
        if note:
            r["note"] = note
        r["par"] = par.split("+")
        if not all(x in batisseurs for x in r["par"]):
            raise SystemExit("constructeur inconnu : " + l)
        if approx:
            r["approx"] = 1
        if cap:
            r["c"] = int(cap)
        centrales.append(r)

    servis = {q[0] for r in centrales for q in r["q"]}
    proprios = {k: v for k, v in proprios.items() if k in servis}
    servis = {x for r in centrales for x in r["par"]}
    batisseurs = {k: v for k, v in batisseurs.items() if k in servis}
    with open(os.path.join(DOSSIER, "centrales.json"), "w", encoding="utf-8") as f:
        json.dump({"maj": "2026-12-31", "proprietaires": proprios,
                   "constructeurs": batisseurs,
                   "centrales": centrales}, f, ensure_ascii=False, separators=(",", ":"))
    n = {e: sum(r["e"] == e for r in centrales) for e in "osfc"}
    print("%d centrales : %d en service, %d à l'arrêt, %d fermées, %d en construction ; "
          "%d propriétaires, dont %d avec logo"
          % (len(centrales), n["o"], n["s"], n["f"], n["c"], len(proprios),
             sum("l" in p for p in proprios.values())))
    print("À un État : %d, en partie : %d, privées : %d, non connu : %d"
          % tuple(sum(r["g"] == g for r in centrales) for g in "emp?"))


if __name__ == "__main__":
    main()
