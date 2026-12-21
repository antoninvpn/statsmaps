#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_avions_combat.py — la carte du nombre d'avions de combat par pays.

Ce que fait ce script, en une phrase :
il additionne, pays par pays, les avions de combat recopiés plus bas (AVIONS)
et écrit data/avions-de-combat.json au même format que les cartes du FMI, pour
que le moteur des cartes de pays (assets/js/carte.js) l'affiche comme le PIB
par habitant.

À lancer :  python3 scripts/build_avions_combat.py
Aucune installation nécessaire (bibliothèque standard de Python uniquement).

D'OÙ VIENNENT LES CHIFFRES (demande d'Antonin du 22 décembre 2026)
  Le tableau des appareils en service de l'article Wikipédia (en anglais) de
  l'armée de l'air de chaque pays. Ces tableaux recopient presque tous le
  « World Air Forces » de Flight Global, l'annuaire de référence.

CE QU'ON COMPTE
  Tout ce que Wikipédia range dans la partie « Combat aircraft » du tableau :
  chasseurs, avions multirôles, avions d'attaque, y compris leurs versions
  biplaces d'entraînement (F-15DJ, F-2B…) et de guerre électronique (Tornado
  ECR), qui restent des avions de combat. Marine comprise (F-35B et Harrier
  italiens).
  On ne compte PAS : les avions d'école (L-39, M-346…), même armés, les
  hélicoptères (même d'attaque), les drones, les avions de transport, de
  ravitaillement et de surveillance.

LE CHIFFRE ENTRE PARENTHÈSES (demande d'Antonin du 22/12/2026)
  Le nombre d'avions de combat UNE FOIS les livraisons et les retraits prévus
  terminés : « 331 (430) ». On ne compte que ce que le tableau de Wikipédia
  donne comme commandé (« on order », « to be delivered ») ou comme en cours
  de remplacement (« being replaced »). Les simples intentions — les 100 Rafale
  ukrainiens « sur dix ans », le successeur du F-2 japonais vers 2035 — ne
  comptent pas. Un pays dont le chiffre ne bouge pas n'a pas de parenthèses.

POUR AJOUTER UN PAYS
  Une entrée dans AVIONS : son code à trois lettres (celui de data/pays.json),
  l'adresse de la page lue, et la liste de ses avions :
      (modèle, nombre aujourd'hui, nombre une fois commandes et retraits faits)
  Un pays sans aucun avion de combat s'écrit avec une liste vide : il apparaît
  alors avec « 0 » (et non en gris, qui veut dire « pas de donnée »).
"""

import json
import os

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SORTIE = os.path.join(RACINE, "data", "avions-de-combat.json")

# L'année des chiffres : le « World Air Forces 2026 » de Flight Global, que
# citent les pages Wikipédia lues en décembre 2026.
ANNEE = 2026

AVIONS = {
    # Japon : Force aérienne d'autodéfense. Lu le 22/12/2026.
    # À venir : 99 F-35 commandés (« 1+98 on order »). Aucun retrait commandé :
    # le successeur du F-2 (GCAP) n'arrivera que vers 2035.
    "JPN": {
        "source": "https://en.wikipedia.org/wiki/Japan_Air_Self-Defense_Force",
        "avions": [
            ("F-15J", 155, 155),
            ("F-15DJ (biplace)", 44, 44),
            ("F-35A/B", 47, 47 + 99),
            ("F-2A", 62, 62),
            ("F-2B (biplace)", 23, 23),
        ],
    },
    # Cuba : le tableau ne liste plus AUCUN avion de combat en service (les
    # MiG-29 et MiG-21 sont passés dans les appareils retirés). Seuls restent
    # des transports, des hélicoptères et 4 avions d'école L-39 (1 en état de
    # voler). Lu le 22/12/2026.
    "CUB": {
        "source": "https://en.wikipedia.org/wiki/Cuban_Revolutionary_Air_and_Air_Defense_Force",
        "avions": [],
    },
    # Ukraine : Wikipédia prévient que les chiffres sont incertains depuis
    # l'invasion russe (le dernier décompte fiable date de 2021). Lu le
    # 22/12/2026.
    # À venir : « environ 85 » F-16 en tout, et « 4 à 14 » Mirage 2000 de plus
    # (on garde le bas de la fourchette). Les 100 Rafale signés en novembre
    # 2025 « sur dix ans » sont une intention, pas une commande : non comptés.
    "UKR": {
        "source": "https://en.wikipedia.org/wiki/Ukrainian_Air_Force",
        "avions": [
            ("F-16", 39, 85),
            ("MiG-29", 45, 45),
            ("Su-24", 13, 13),
            ("Su-25", 17, 17),
            ("Su-27", 23, 23),
            ("Mirage 2000", 6, 6 + 4),
        ],
    },
    # Italie : armée de l'air ET marine. Lu le 22/12/2026.
    # À venir : F-35A 60 + 15 = 75 ; F-35B de l'armée de l'air 15 + 5 = 20 ;
    # F-35B de la marine 15 + 5 = 20. Les 24 Eurofighter Tranche 4 remplacent
    # autant de Tranche 1 (le nombre ne bouge pas). Les Tornado (« being
    # replaced by the F-35 ») et les Harrier (« being replaced by the F-35B »)
    # s'en vont.
    "ITA": {
        "source": "https://en.wikipedia.org/wiki/List_of_active_Italian_military_aircraft",
        "avions": [
            ("F-35A (armée de l'air)", 43, 75),
            ("F-35B (armée de l'air)", 5, 20),
            ("Eurofighter F-2000A et TF-2000A", 89, 89),
            ("Tornado IDS", 19, 0),
            ("Tornado ECR (guerre électronique)", 12, 0),
            ("Tornado IDS (biplace d'entraînement)", 4, 0),
            ("F-35B (marine)", 8, 20),
            ("AV-8B+ Harrier (marine)", 11, 0),
        ],
    },
}


def main():
    # Tous les pays des autres cartes, d'abord SANS chiffre : ils apparaissent
    # ainsi dans la liste « donnée non disponible » du panneau, au lieu d'en
    # disparaître (le moteur ne range que les pays présents dans le fichier).
    autres = json.load(open(os.path.join(RACINE, "data", "population.json"),
                            encoding="utf-8"))["valeurs"]
    valeurs = {iso: {} for iso in autres}
    futur = {}
    for iso, pays in sorted(AVIONS.items()):
        aujourdhui = sum(a for _, a, _ in pays["avions"])
        demain = sum(f for _, _, f in pays["avions"])
        valeurs[iso] = {str(ANNEE): aujourdhui}
        if demain != aujourdhui:
            futur[iso] = demain

    vide = {"fr": "", "en": ""}
    contenu = {
        "indicateur": "avions-de-combat",
        "titre": {"fr": "Avions de combat", "en": "Combat aircraft"},
        "unite": vide,
        "unite_longue": {
            "fr": "avions de combat en service",
            "en": "combat aircraft in service",
        },
        "decimales": 0,
        "pic": False,
        "annees": [ANNEE],
        "derniere_annee_reelle": ANNEE,
        # La source propre à cette carte (les autres cartes citent le FMI).
        "source": {"fr": "Wikipédia, d’après Flight Global (World Air Forces 2026)",
                   "en": "Wikipedia, from Flight Global (World Air Forces 2026)"},
        "source_url": "https://www.flightglobal.com/defence/world-air-forces",
        "valeurs": dict(sorted(valeurs.items())),
        # Le chiffre entre parenthèses, et la phrase qui l'explique (légende).
        "futur": futur,
        "note_futur": {
            "fr": "(entre parenthèses) : une fois les livraisons et les retraits prévus terminés",
            "en": "(in brackets): once planned deliveries and retirements are complete",
        },
    }
    with open(SORTIE, "w", encoding="utf-8") as f:
        json.dump(contenu, f, ensure_ascii=False, separators=(",", ":"))

    print("Carte des avions de combat (%d)" % ANNEE)
    for iso in sorted(AVIONS, key=lambda i: -valeurs[i][str(ANNEE)]):
        print("  %s : %d%s" % (iso, valeurs[iso][str(ANNEE)],
                               " (%d)" % futur[iso] if iso in futur else ""))
    print("  %d pays en tout, dont %d sans chiffre" % (len(valeurs), len(valeurs) - len(AVIONS)))
    print("  Écrit dans data/avions-de-combat.json")


if __name__ == "__main__":
    main()
