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
  On ne compte PAS : les bombardiers, qui auront leur propre carte (B-52,
  B-2, Il-28… ; décision d'Antonin du 22/12/2026), les avions d'école
  (L-39, M-346…), même armés, les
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
  Un pays sans aucun avion de combat s'écrit avec une liste vide, ou dans
  SANS_AVION : il apparaît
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
    # Pologne. Lu le 22/12/2026.
    # À venir : 32 F-35A commandés (22 livrés), 48 FA-50 (12 livrés, 36 FA-50PL
    # commandés). Les MiG-29 seront retirés à la fin de leurs heures de vol.
    "POL": {
        "source": "https://en.wikipedia.org/wiki/Polish_Air_Force",
        "avions": [
            ("F-35A", 22, 32),
            ("F-16C/D", 47, 47),
            ("FA-50", 12, 48),
            ("MiG-29", 10, 0),
        ],
    },
    # Corée du Nord. Lu le 22/12/2026. ATTENTION : le tableau compte des
    # avions dont beaucoup ne volent plus (« 35 (4 airworthy) » pour les
    # MiG-29, « 56 (6 airworthy) » pour les MiG-23, « 34 (10 airworthy) »
    # pour les Su-25). On garde le chiffre du tableau, comme pour les autres
    # pays. Les 80 bombardiers Il-28 ne sont pas comptés (carte à part).
    # Rien de commandé.
    "PRK": {
        "source": "https://en.wikipedia.org/wiki/Korean_People%27s_Army_Air_Force",
        "avions": [
            ("MiG-21", 26, 26),
            ("MiG-29", 35, 35),
            ("MiG-23", 56, 56),
            ("Su-25", 34, 34),
            ("Shenyang F-5 (MiG-17)", 106, 106),
            ("Shenyang J-6 (MiG-19)", 97, 97),
            ("Chengdu J-7 (MiG-21)", 30, 30),
        ],
    },
    # Australie. Lu le 22/12/2026. Les 12 EA-18G Growler sont rangés par
    # Wikipédia dans la « guerre électronique », pas dans les avions de combat.
    # Rien de commandé.
    "AUS": {
        "source": "https://en.wikipedia.org/wiki/Royal_Australian_Air_Force",
        "avions": [
            ("F/A-18F Super Hornet", 24, 24),
            ("F-35A", 72, 72),
        ],
    },
    # Canada. Lu le 22/12/2026.
    # À venir : 88 F-35 commandés (2 livrés), achetés pour REMPLACER les Hornet,
    # qui partent donc tous. 85 CF-18 « en service opérationnel » (103 en
    # inventaire) : on garde 85, le chiffre de la colonne « In service ».
    "CAN": {
        "source": "https://en.wikipedia.org/wiki/List_of_active_Canadian_military_aircraft",
        "avions": [
            ("CF-18A/B Hornet", 85, 0),
            ("F/A-18A/B Hornet (venus d'Australie)", 10, 0),
            ("F-35A (CF-35)", 2, 88),
        ],
    },
    # Mexique. Lu le 22/12/2026. Il ne reste que 3 F-5 (2 F-5E, 1 F-5F). Le
    # projet d'acheter 12 chasseurs neufs n'est pas une commande : non compté.
    "MEX": {
        "source": "https://en.wikipedia.org/wiki/Mexican_Air_Force",
        "avions": [
            ("F-5E/F", 3, 3),
        ],
    },
    # Inde : armée de l'air ET marine. Lu le 22/12/2026. La page range les
    # biplaces d'entraînement (Mirage 2000TH, Tejas biplace, Jaguar-IB) dans
    # une partie « Fighter trainers » à part : non comptés, comme les autres
    # avions d'école. Les MiG-21 sont retirés depuis 2025.
    # À venir : 141 Tejas Mk 1A et 12 Su-30MKI commandés, 26 Rafale M pour la
    # marine. Les 114 Rafale de l'armée de l'air sont « planned », pas
    # commandés : non comptés. Aucun retrait annoncé dans le tableau.
    "IND": {
        "source": "https://en.wikipedia.org/wiki/List_of_active_Indian_military_aircraft",
        "avions": [
            ("Mirage 2000H/I", 36, 36),
            ("Rafale EH/DH", 36, 36),
            ("Tejas Mk 1", 30, 30),
            ("Tejas Mk 1A", 0, 141),
            ("MiG-29B/UPG/UB", 59, 59),
            ("Su-30MKI", 258, 258 + 12),
            ("Jaguar-IM/IS", 86, 86),
            ("Rafale M (marine)", 0, 26),
            ("MiG-29K/KUB (marine)", 40, 40),
        ],
    },
    # Singapour. Lu le 22/12/2026.
    # À venir : 8 F-35A et 11 F-35B commandés.
    "SGP": {
        "source": "https://en.wikipedia.org/wiki/Republic_of_Singapore_Air_Force",
        "avions": [
            ("F-15SG", 40, 40),
            ("F-16C/D", 59, 59),
            ("F-35A", 0, 8),
            ("F-35B", 1, 12),
        ],
    },
    # Bélarus. Lu le 22/12/2026. Rien de commandé dans le tableau.
    "BLR": {
        "source": "https://en.wikipedia.org/wiki/Belarusian_Air_Force",
        "avions": [
            ("MiG-29", 32, 32),
            ("Su-30SM/SM2", 16, 16),
            ("Su-25", 25, 25),
        ],
    },
    # Royaume-Uni : RAF et Fleet Air Arm. Lu le 22/12/2026. Les F-35B sont
    # partagés entre les deux et listés deux fois sur la page : comptés une
    # seule fois. Typhoon : 111 en service (125 en inventaire, avec les
    # Tranche 1 retirés gardés pour les pièces).
    # À venir : 12 F-35A au début des années 2030 (plan d'investissement de
    # défense 2026). Les 4 derniers Tranche 1 (Malouines) sont remplacés par
    # 4 Tranche 2 : le nombre de Typhoon ne bouge pas.
    "GBR": {
        "source": "https://en.wikipedia.org/wiki/List_of_active_United_Kingdom_military_aircraft",
        "avions": [
            ("Eurofighter Typhoon", 111, 111),
            ("F-35B (RAF et marine)", 47, 47),
            ("F-35A", 0, 12),
        ],
    },
    # Moldavie. Lu le 22/12/2026. Le tableau ne liste que des transports et
    # des hélicoptères : ses derniers MiG-29 ont été vendus (aux États-Unis,
    # au Yémen, à l'Érythrée). Aucun avion de combat.
    "MDA": {
        "source": "https://en.wikipedia.org/wiki/Moldovan_Air_Force",
        "avions": [],
    },
    # Brésil : armée de l'air ET marine. Lu le 22/12/2026.
    # Les 81 Super Tucano (A-29) sont des avions d'attaque légers
    # (« COIN », contre-guérilla), rangés dans les avions de combat : comptés.
    # À venir : « 39 on order » pour le Gripen, lu comme 39 DE PLUS que les 13
    # livrés ; les F-5 et les AMX sont « being replaced by the JAS-39 Gripen ».
    "BRA": {
        "source": "https://en.wikipedia.org/wiki/List_of_active_Brazilian_military_aircraft",
        "avions": [
            ("Gripen F-39E/F", 13, 13 + 39),
            ("F-5EM", 34, 0),
            ("AMX A-1", 10, 0),
            ("A-29 Super Tucano", 81, 81),
            ("A-4KU Skyhawk (marine)", 3, 3),
        ],
    },
    # Argentine. Lu le 22/12/2026. Les A-4AR ont été retirés en mai 2026 :
    # il ne reste que les F-16 venus du Danemark. Les 11 Pampa III sont rangés
    # dans les avions de combat mais leur type est « Training » : avions
    # d'école, non comptés.
    # À venir : 12 F-16 de plus (« 12 (+12 on order) »).
    "ARG": {
        "source": "https://en.wikipedia.org/wiki/Argentine_Air_Force",
        "avions": [
            ("F-16A/B MLU", 12, 24),
        ],
    },
    # Angola. Lu le 22/12/2026. Les commandes de la page concernent des
    # hélicoptères, des avions d'école et des drones : rien pour le combat.
    "AGO": {
        "source": "https://en.wikipedia.org/wiki/National_Air_Force_of_Angola",
        "avions": [
            ("EMB 314 Super Tucano", 6, 6),
            ("MiG-23", 22, 22),
            ("Su-22", 9, 9),
            ("Su-30K", 12, 12),
        ],
    },
    # France : armée de l'Air et de l'Espace ET aéronavale. Lu le 22/12/2026.
    # La page « List of active military aircraft of the French Armed Forces »
    # recopie les tableaux des articles de chaque armée : chiffres lus dans
    # « French Air and Space Force » et « French Naval Aviation ».
    # À venir : 42 Rafale de la tranche 5 commandés. Les Mirage 2000-5F
    # partiront vers 2030, remplacés par ces Rafale. Les Mirage 2000D, tout
    # juste modernisés, restent.
    "FRA": {
        "source": "https://en.wikipedia.org/wiki/French_Air_and_Space_Force",
        "avions": [
            ("Rafale B/C", 113, 113 + 42),
            ("Mirage 2000-5F", 22, 0),
            ("Mirage 2000D (dont 50 RMV)", 52, 52),
            ("Rafale M (aéronavale)", 41, 41),
        ],
    },
    # Espagne : armée de l'Air et de l'Espace ET marine (Harrier, lus dans
    # l'article « Spanish Navy »). Lu le 22/12/2026.
    # À venir : 20 Eurofighter Tranche 4 (projet Halcón I, livrés 2026-2030)
    # et 25 Tranche 4+ (Halcón II). Aucun retrait écrit dans le tableau.
    "ESP": {
        "source": "https://en.wikipedia.org/wiki/Spanish_Air_and_Space_Force",
        "avions": [
            ("EF-18A+/M Hornet", 55, 55),
            ("EF-18B+/BM Hornet (biplace)", 12, 12),
            ("Eurofighter T1", 18, 18),
            ("Eurofighter T2", 33, 33),
            ("Eurofighter T3A", 19, 19),
            ("Eurofighter T4 et T4+", 0, 45),
            ("EAV-8B+ Harrier (marine)", 12, 12),
            ("TAV-8B Harrier biplace (marine)", 1, 1),
        ],
    },
    # Allemagne. Lu le 22/12/2026 dans « List of active equipment of the
    # German Air Force », plus récent (World Air Forces 2027, « 127 en
    # service fin 2026 ») que l'article général, qui donne encore 141
    # Eurofighter et 63 Tornado IDS. Les 21 Tornado ECR sont rangés dans les
    # « Special mission aircraft » : non comptés.
    # À venir : 34 F-35A de plus ; 38 Eurofighter Tranche 4 et 20 Tranche 5.
    # Les Tornado IDS sont remplacés par les F-35. Les 15 Eurofighter EK
    # seront transformés à partir d'appareils existants : pas d'avion en plus.
    "DEU": {
        "source": "https://en.wikipedia.org/wiki/List_of_active_equipment_of_the_German_Air_Force",
        "avions": [
            ("Eurofighter T1", 20, 20),
            ("Eurofighter T2", 76, 76),
            ("Eurofighter T3A", 31, 31),
            ("Eurofighter T4 et T5", 0, 38 + 20),
            ("Tornado IDS", 60, 0),
            ("F-35A", 1, 35),
        ],
    },
    # Grèce. Lu le 22/12/2026. Le tableau annonce lui-même « Combat aircraft
    # (216) ». Les 60 F-16V sont des F-16C/D modernisés, déjà dans les 152.
    # À venir : 20 F-35A commandés (20 de plus en option : non comptés). Les
    # F-4 Phantom « will be soon retired ».
    "GRC": {
        "source": "https://en.wikipedia.org/wiki/Hellenic_Air_Force",
        "avions": [
            ("Rafale EG/DG", 24, 24),
            ("F-16C/D (dont 60 F-16V)", 152, 152),
            ("Mirage 2000-5 Mk II", 24, 24),
            ("F-4E Phantom", 16, 0),
            ("F-35A", 0, 20),
        ],
    },
    # Roumanie. Lu le 22/12/2026. F-16 : « 64 / 67 », soit 64 en service sur
    # 67, les 3 derniers (venus de Norvège) restant à livrer. Les MiG-21 sont
    # retirés depuis 2023.
    # À venir : les 3 F-16 et 32 F-35A commandés.
    "ROU": {
        "source": "https://en.wikipedia.org/wiki/Romanian_Air_Force",
        "avions": [
            ("F-16AM/BM", 64, 67),
            ("F-35A", 0, 32),
        ],
    },
    # Norvège. Lu le 22/12/2026. Les F-16 sont partis : il ne reste que les
    # F-35A (52 achetés, tous livrés en avril 2025 ; 44 dans le tableau).
    "NOR": {
        "source": "https://en.wikipedia.org/wiki/Royal_Norwegian_Air_Force",
        "avions": [
            ("F-35A", 44, 44),
        ],
    },
    # Suède. Lu le 22/12/2026. Les 24 JAS 39A/B sont stockés (« 0 » en
    # service) ; les biplaces JAS 39D sont rangés avec les avions d'école.
    # À venir : 60 Gripen E commandés (9 livrés). Les 12 de plus sont
    # seulement « planned » : non comptés. Les Gripen C/D restent après 2030.
    "SWE": {
        "source": "https://en.wikipedia.org/wiki/Swedish_Air_Force",
        "avions": [
            ("JAS 39C Gripen", 71, 71),
            ("JAS 39E Gripen", 9, 60),
        ],
    },
    # Finlande. Lu le 22/12/2026. Les F/A-18D biplaces sont rangés avec les
    # avions d'école : non comptés.
    # À venir : 64 F-35A en tout (12 livrés, 52 commandés), achetés pour
    # remplacer les Hornet à la fin des années 2020.
    "FIN": {
        "source": "https://en.wikipedia.org/wiki/Finnish_Air_Force",
        "avions": [
            ("F/A-18C Hornet", 53, 0),
            ("F-35A", 12, 64),
        ],
    },
    # Danemark. Lu le 22/12/2026. Les F-16 ont été retirés le 18 janvier 2026
    # (ceux qui restaient sont partis en Argentine et en Ukraine).
    # F-35A : « 21+6 trainers », les 6 servant à l'entraînement aux
    # États-Unis restent des F-35A : comptés.
    # À venir : 16 F-35A commandés en 2026.
    "DNK": {
        "source": "https://en.wikipedia.org/wiki/Royal_Danish_Air_Force",
        "avions": [
            ("F-35A", 27, 27 + 16),
        ],
    },
    # Pays-Bas. Lu le 22/12/2026. Les F-16 sont partis : il ne reste que les
    # F-35A (dont 8 pour l'entraînement).
    # À venir : 5 F-35A commandés.
    "NLD": {
        "source": "https://en.wikipedia.org/wiki/Royal_Netherlands_Air_and_Space_Force",
        "avions": [
            ("F-35A", 52, 57),
        ],
    },
    # Belgique. Lu le 22/12/2026. (Le second tableau « Combat aircraft » de la
    # page est celui de 1940 : ignoré.)
    # À venir : 18 F-35A de plus (34 commandés en 2018 ; les 11 « planned »
    # ne sont pas comptés). Les F-16 sont « gradually replaced by the F-35A ».
    "BEL": {
        "source": "https://en.wikipedia.org/wiki/Belgian_Air_Force",
        "avions": [
            ("F-16A/B", 44, 0),
            ("F-35A", 16, 34),
        ],
    },
    # Slovaquie. Lu le 22/12/2026. Les MiG-29 sont retirés depuis 2022 (les
    # autres tableaux de la page sont ceux des avions retirés).
    # À venir : 4 F-16 Block 70 de plus (14 en tout).
    "SVK": {
        "source": "https://en.wikipedia.org/wiki/Slovak_Air_Force",
        "avions": [
            ("F-16C Block 70", 9, 9),
            ("F-16D Block 70", 1, 5),
        ],
    },
    # Tchéquie. Lu le 22/12/2026. Les L-159 sont des avions de combat légers,
    # rangés dans les avions de combat : comptés.
    # À venir : 24 F-35A, livrés de 2029 à 2035, choisis pour prendre la suite
    # des Gripen loués à la Suède (« after lease of the JAS 39 ends »).
    "CZE": {
        "source": "https://en.wikipedia.org/wiki/Czech_Air_Force",
        "avions": [
            ("JAS 39C Gripen (loués)", 12, 0),
            ("L-159A", 16, 16),
            ("F-35A", 0, 24),
        ],
    },
    # Albanie. Lu le 22/12/2026. « The Albanian Air Force has retired all of
    # its fixed-wing aircraft » : seulement des hélicoptères.
    "ALB": {
        "source": "https://en.wikipedia.org/wiki/Albanian_Air_Force",
        "avions": [],
    },
    # Croatie. Lu le 22/12/2026. Les MiG-21 sont partis : 12 Rafale achetés
    # d'occasion à la France. Rien de plus commandé.
    "HRV": {
        "source": "https://en.wikipedia.org/wiki/Croatian_Air_Force",
        "avions": [
            ("Rafale C F3-R", 10, 10),
            ("Rafale B F3-R", 2, 2),
        ],
    },
    # Turquie. Lu le 22/12/2026 (« List of Turkish Air Force aircraft »).
    # À venir : 40 F-16 Block 70 (contrat en cours fin 2026), 20 Eurofighter
    # Tranche 4 et 20 KAAN Block 10 commandés. Les 24 Eurofighter Tranche 3A
    # d'occasion sont seulement « planned », et les 6 F-35A restés stockés aux
    # États-Unis (la Turquie a été exclue du programme) : non comptés.
    "TUR": {
        "source": "https://en.wikipedia.org/wiki/List_of_Turkish_Air_Force_aircraft",
        "avions": [
            ("F-16C/D Block 30TM", 34, 34),
            ("F-16C/D Block 40 et 50", 172, 172),
            ("F-16C/D Block 50+", 29, 29),
            ("F-16C/D Block 70", 0, 40),
            ("Eurofighter Tranche 4", 0, 20),
            ("F-4E Terminator 2020", 30, 30),
            ("KAAN Block 10", 0, 20),
        ],
    },
    # Autriche. Lu le 22/12/2026. Le tableau annonce « Combat aircraft (15) ».
    # À venir : 12 M-346F, avions de combat légers rangés par Wikipédia dans
    # les avions de combat (même si le World Air Forces les classe parmi les
    # avions d'école) : comptés.
    "AUT": {
        "source": "https://en.wikipedia.org/wiki/Austrian_Air_Force",
        "avions": [
            ("Eurofighter Tranche 1", 15, 15),
            ("M-346F Block 20", 0, 12),
        ],
    },
    # États-Unis : armée de l'air, marine ET Marines. Lu le 22/12/2026 dans
    # trois pages : « List of active United States Air Force aircraft »,
    # « List of active United States naval aircraft » et « United States
    # Marine Corps Aviation ».
    # Armée de l'air : chasseurs (1 794) et avions d'attaque (208, dont 30
    # AC-130J). Les bombardiers (B-1, B-2, B-21, B-52) ne sont PAS comptés :
    # ils auront leur propre carte (Antonin, 22/12/2026).
    # Marine : les EA-18G Growler (guerre électronique) et les F-5 / F-16
    # « Aggressor », qui jouent l'ennemi à l'entraînement, ne sont pas comptés.
    # À venir : 161 F-35A (« between 161 and 189 on order » : le bas de la
    # fourchette), 27 Super Hornet, 303 F-35B/C des Marines. Les 267 F-15EX
    # « planned », les 273 F-35C « projected » et les 100 B-21 du programme
    # ne sont pas des commandes : non comptés.
    # Retraits (Antonin veut les retraits dans les parenthèses, 22/12/2026),
    # lus dans les articles de chaque avion faute de l'être dans les
    # tableaux : les F-15C/D (« retire their fleet of F-15C/Ds by 2026 »),
    # les A-10 (tous retirés, repoussé à 2030) et les Hornet des Marines
    # (« fully replaced by the F-35 » en 2030).
    "USA": {
        "source": "https://en.wikipedia.org/wiki/List_of_active_United_States_Air_Force_aircraft",
        "avions": [
            ("F-15C", 42, 0),
            ("F-15E", 203, 203),
            ("F-15EX", 27, 27),
            ("F-16C", 814, 814),
            ("F-22A", 183, 183),
            ("F-35A", 525, 525 + 161),
            ("OA-1K Skyraider II", 8, 8),
            ("A-10C", 170, 0),
            ("AC-130J", 30, 30),
            ("F/A-18E/F Super Hornet (marine)", 591, 591 + 27),
            ("F-35C (marine)", 91, 91),
            ("F/A-18A/C/D Hornet (Marines)", 138, 0),
            ("F-35B/C (Marines)", 127, 127 + 303),
        ],
    },
    # Portugal. Lu le 22/12/2026. Les F-16BM biplaces sont rangés avec les
    # avions d'école. Successeur « à choisir » : rien de commandé.
    "PRT": {
        "source": "https://en.wikipedia.org/wiki/Portuguese_Air_Force",
        "avions": [
            ("F-16AM", 20, 20),
        ],
    },
    # Colombie. Lu le 22/12/2026. Les AC-47T (DC-3 armés de mitrailleuses,
    # comme les AC-130J américains) et les Super Tucano (attaque légère) sont
    # rangés dans les avions de combat : comptés.
    # À venir : 17 Gripen commandés ; les Kfir sont « phasing out ».
    "COL": {
        "source": "https://en.wikipedia.org/wiki/Colombian_Aerospace_Force",
        "avions": [
            ("Gripen", 0, 17),
            ("Kfir", 16, 0),
            ("AC-47T", 6, 6),
            ("A-29 Super Tucano", 24, 24),
        ],
    },
    # Bahreïn. Lu le 22/12/2026. Le tableau ne liste que les F-16 (les F-5
    # n'apparaissent plus que dans l'organigramme des escadrons) : on suit le
    # tableau.
    "BHR": {
        "source": "https://en.wikipedia.org/wiki/Royal_Bahraini_Air_Force",
        "avions": [
            ("F-16V Viper (Block 70)", 16, 16),
            ("F-16C/D", 20, 20),
        ],
    },
    # Sri Lanka. Lu le 22/12/2026. Seuls 2 ou 3 des F-7 volent encore ; ils
    # « will be retired » quand les Kfir rénovés seront en service.
    "LKA": {
        "source": "https://en.wikipedia.org/wiki/Sri_Lanka_Air_Force",
        "avions": [
            ("Kfir C-12", 5, 5),
            ("F-7GS", 5, 0),
        ],
    },
    # Ouzbékistan. Lu le 22/12/2026. Le nombre de Su-30SM est « ? » dans le
    # tableau : non compté, faute de chiffre. J-10CE : « 6+ » (au moins six
    # vus au défilé d'août 2026). Les drones armés (TB2, Anka…) ne sont pas
    # comptés.
    # À venir : les MiG-29 sont « to be phased-out ».
    "UZB": {
        "source": "https://en.wikipedia.org/wiki/Uzbekistan_Air_and_Air_Defence_Forces",
        "avions": [
            ("J-10CE", 6, 6),
            ("MiG-29A", 26, 0),
            ("Su-25", 13, 13),
        ],
    },
    # Arménie. Lu le 22/12/2026. Les 2 Su-25 biplaces sont rangés avec les
    # avions d'école. Le second tableau (armée de l'air du Haut-Karabakh,
    # dissoute en 2023) n'est pas compté.
    "ARM": {
        "source": "https://en.wikipedia.org/wiki/Armenian_Air_Force",
        "avions": [
            ("Su-25K", 16, 16),
            ("Su-30SM", 4, 4),
        ],
    },
    # Géorgie. Lu le 22/12/2026. Partie « Attack » du tableau.
    "GEO": {
        "source": "https://en.wikipedia.org/wiki/Georgian_Air_Force",
        "avions": [
            ("Su-25", 9, 9),
        ],
    },
    # Syrie. Lu le 22/12/2026. Après la chute du régime Assad, Flight Global
    # a retiré la Syrie de son annuaire ; Wikipédia cite l'IISS (Military
    # Balance 2026) : 2 Su-22.
    "SYR": {
        "source": "https://en.wikipedia.org/wiki/Syrian_Air_Force",
        "avions": [
            ("Su-22M3/M4", 2, 2),
        ],
    },
    # Israël. Lu le 22/12/2026. Le chiffre 66 couvre deux lignes du tableau
    # (rowspan) : les F-15A/C/D ET les F-15I. La case vide est celle des
    # F-15IA, pas encore livrés.
    # À venir : 50 F-15IA et 52 F-35I commandés.
    "ISR": {
        "source": "https://en.wikipedia.org/wiki/Israeli_Air_Force",
        "avions": [
            ("F-15A/C/D et F-15I", 66, 66),
            ("F-15IA", 0, 50),
            ("F-16C/I", 173, 173),
            ("F-35I", 48, 48 + 52),
        ],
    },
    # Malte. Lu le 22/12/2026. L'escadre aérienne n'a que des avions de
    # patrouille maritime, des hélicoptères et des drones : aucun avion de
    # combat.
    "MLT": {
        "source": "https://en.wikipedia.org/wiki/Air_Wing_of_the_Armed_Forces_of_Malta",
        "avions": [],
    },
    # Iran : armée de l'air ET Gardiens de la révolution (page « Islamic
    # Revolutionary Guard Corps Aerospace Force », donnée par Antonin). Lu le
    # 22/12/2026, revérifié le 30/12/2026 (pertes de 2025 et 2026). Les 12
    # Su-30SM2 d'occasion ont été livrés en décembre 2026.
    # Pertes lues dans « List of aviation shootdowns and accidents during »
    # « the Twelve-Day War » (2025) et « the 2026 Iran war » :
    # - déjà déduites dans les tableaux : Su-24 (« after recent war losses, 18
    #   remain ») et Su-22 des Gardiens (9 - 2 = 7) ;
    # - F-14 : 32 est un chiffre de novembre 2026, donc d'après les pertes (5
    #   en 2025, puis 3 vus par satellite ou 8 selon GlobalMilitary en 2026).
    #   Si les 5 de 2025 n'y sont pas déduits, il en resterait 27 ;
    # - à déduire ici : 10 J-7 ; 1 F-4 (+ 1 écrasé le 19/02/2026 ; les 60 sont
    #   un chiffre de 2014) ; F-5 : 2 en 2025 (selon Israël) et 2 en 2026.
    # Saegheh, Kowsar et Azarakhsh (dérivés iraniens du F-5) sont rangés
    # parmi les chasseurs : comptés. Les 15 Tucano des Gardiens sont dans
    # « Trainers » : non comptés.
    "IRN": {
        "source": "https://en.wikipedia.org/wiki/List_of_aircraft_of_the_Iranian_Air_Force",
        "avions": [
            ("MiG-29", 29, 29),
            ("F-14A", 32, 32),
            ("Su-30SM2", 12, 12),
            ("Saegheh", 6, 6),
            ("Kowsar", 5, 5),
            ("Azarakhsh", 4, 4),
            ("J-7", 12 - 10, 12 - 10),
            ("Mirage F1", 17, 17),
            ("F-4D/E", 60 - 2, 60 - 2),
            ("F-5E/F", 48 - 2 - 2, 48 - 2 - 2),
            ("Su-24MK", 18, 18),
            ("Su-22 (Gardiens de la révolution)", 7, 7),
        ],
    },
    # Russie : armée de l'air ET aviation navale. Lu le 22/12/2026 dans
    # « List of active Russian military aircraft ». Les chiffres de cette page
    # se contredisent d'un tableau à l'autre ; choix faits :
    # - Armée de l'air : le tableau « Russian Air Force » (colonne « In
    #   service »). MiG-31 « 128-247 » : le bas de la fourchette (comme les
    #   F-35 américains). Su-27 « <422 » : ce 422 est le total Su-27/30/35 de
    #   Flight Global, pas un nombre de Su-27 ; on prend le détail du premier
    #   tableau (12 + 18 + 47 + 24 = 101). MiG-29 « 256 » : total MiG-29/35
    #   de Flight Global, donc 250 une fois retirés les 6 MiG-35 comptés à part.
    # - Aviation navale : seuls les nombres « in service » écrits (Su-30SM 22
    #   + 12 Su-30SM2, MiG-29K 19 + 3, MiG-31 10 + 22). Les « calculated
    #   about 48 / more than 72 » (Su-27, Su-33) sont des estimations de
    #   rédacteurs : non comptés.
    # - Bombardiers (Tu-160, Tu-95, Tu-22M) : non comptés (carte à part).
    # À venir : 78 Su-57 et 30 Su-35 commandés, 9 Su-30SM2 restants pour la
    # marine. Retraits : les Su-24 « to be replaced by the Su-34 » et les
    # MiG-29 « to be replaced by the MiG-35 ».
    "RUS": {
        "source": "https://en.wikipedia.org/wiki/List_of_active_Russian_military_aircraft",
        "avions": [
            ("Su-57", 33, 33 + 78),
            ("Su-35S", 118, 118 + 30),
            ("Su-34", 138, 138),
            ("Su-30SM/M2", 110, 110),
            ("MiG-35", 6, 6),
            ("MiG-31", 128, 128),
            ("MiG-29", 250, 0),
            ("Su-27", 101, 101),
            ("Su-25", 175, 175),
            ("Su-24M", 259, 0),
            ("Su-30SM/SM2 (marine)", 34, 34 + 9),
            ("MiG-29K (marine)", 22, 22),
            ("MiG-31 (marine)", 32, 32),
        ],
    },
    # Pays baltes. Lus le 22/12/2026. Aucun avion de combat : leur ciel est
    # gardé par des chasseurs de l'OTAN (Baltic Air Policing). En Lettonie,
    # les Super Tucano sont encore « in talks » : pas une commande.
    "LVA": {
        "source": "https://en.wikipedia.org/wiki/Latvian_Air_Force",
        "avions": [],
    },
    "EST": {
        "source": "https://en.wikipedia.org/wiki/Estonian_Air_Force",
        "avions": [],
    },
    "LTU": {
        "source": "https://en.wikipedia.org/wiki/Lithuanian_Air_Force",
        "avions": [],
    },
    # Suisse. Lu le 22/12/2026. Les F/A-18D biplaces sont rangés avec les
    # avions d'école. À venir : 30 F-35A « to be received, replacing the
    # F/A-18C/D » ; les F-5E « will be phased out in 2027 ».
    "CHE": {
        "source": "https://en.wikipedia.org/wiki/Swiss_Air_Force",
        "avions": [
            ("F-5E", 9, 0),
            ("F/A-18C", 25, 0),
            ("F-35A", 0, 30),
        ],
    },
    # Hongrie. Lu le 22/12/2026. Le tableau donne 17 Gripen (un écrasé le
    # 24/08/2026). L'organigramme parle encore de 12 C + 2 D + 4 C commandés :
    # on suit le tableau, qui ne signale plus de commande.
    "HUN": {
        "source": "https://en.wikipedia.org/wiki/Hungarian_Air_Force",
        "avions": [
            ("JAS 39C/D Gripen", 17, 17),
        ],
    },
    # Bulgarie. Lu le 22/12/2026. F-16 Block 70 : « 6/10 » et « 2/6 » (livrés
    # sur commandés), donc 8 aujourd'hui et 16 plus tard. Les MiG-29 sont
    # « being replaced by 16 F-16 » : retirés dans le chiffre futur.
    "BGR": {
        "source": "https://en.wikipedia.org/wiki/Bulgarian_Air_Force",
        "avions": [
            ("F-16C/D Block 70", 8, 16),
            ("MiG-29", 12, 0),
            ("Su-25K", 5, 5),
        ],
    },
    # Irlande. Lu le 22/12/2026. Aucun avion de combat depuis 1999 (retrait
    # des Fouga Magister) : c'est la Royal Air Force qui intervient dans son
    # ciel. Seulement des avions d'école (PC-9M), de transport et de
    # patrouille.
    "IRL": {
        "source": "https://en.wikipedia.org/wiki/Irish_Air_Corps",
        "avions": [],
    },
    # Serbie. Lu le 22/12/2026. MiG-29SM : 10 (« 1 lost in 2026 »). À venir :
    # 12 Rafale F4 commandés. Aucun retrait écrit pour les MiG-29 et les Orao.
    "SRB": {
        "source": "https://en.wikipedia.org/wiki/Serbian_Air_Force_and_Air_Defence",
        "avions": [
            ("MiG-29SM", 10, 10),
            ("Rafale F4", 0, 12),
            ("J-22 Orao", 17, 17),
        ],
    },
    # Corée du Sud. Lu le 22/12/2026. Les FA-50 (chasseurs légers dérivés de
    # l'avion d'école T-50) sont rangés dans les avions de combat : comptés.
    # KF-21 Boramae : 1 en service (les 6 prototypes ne comptent pas).
    # À venir : 20 F-35A et 20 KF-21 commandés. Aucun retrait écrit pour les
    # KF-5 dans le tableau.
    "KOR": {
        "source": "https://en.wikipedia.org/wiki/Republic_of_Korea_Air_Force",
        "avions": [
            ("KF-5E/F", 61, 61),
            ("F-15K", 59, 59),
            ("KF-16C/U", 118, 118),
            ("KF-16D", 49, 49),
            ("F-35A", 40, 40 + 20),
            ("KF-21 Boramae", 1, 1 + 20),
            ("FA-50", 60, 60),
        ],
    },
    # Chine : armée de l'air ET aviation navale. Lu le 22/12/2026 dans « List
    # of active People's Liberation Army Air Force aircraft » (la page de
    # l'armée de l'air y renvoie) et « People's Liberation Army Navy Air
    # Force ». Fourchettes (J-11 « 440 - 450 », J-16 « 330-450 ») : le bas,
    # comme ailleurs. « 57+ », « 50+ », « 4+ » : le nombre écrit.
    # Bombardiers H-6 (219+) non comptés (carte à part).
    # À venir : aucune commande chiffrée. Les J-8 sont « phasing out » :
    # retirés. Pour les Su-27UBK et les JH-7, seuls les plus vieux partent
    # (« older airframes slowly being phased out ») : gardés.
    "CHN": {
        "source": "https://en.wikipedia.org/wiki/List_of_active_People%27s_Liberation_Army_Air_Force_aircraft",
        "avions": [
            ("J-10A/S/B/C", 236 + 77 + 55 + 240, 236 + 77 + 55 + 240),
            ("J-20A/S", 500, 500),
            ("J-8F/H", 40, 0),
            ("J-11/B/BS/BG", 440, 440),
            ("J-16", 330, 330),
            ("J-35A", 57, 57),
            ("Su-27UBK", 32, 32),
            ("Su-30MKK/MK2", 97, 97),
            ("Su-35S", 24, 24),
            ("JH-7A", 200, 200),
            ("J-11B/BS (marine)", 50, 50),
            ("J-15 / J-15T (marine)", 60 + 50, 60 + 50),
            ("J-35 (marine)", 4, 4),
        ],
    },
    # Taïwan. Lu le 22/12/2026 dans « List of equipment of the Republic of
    # China Air Force » (la page de l'armée de l'air n'a que l'organigramme).
    # Partie « Fighter aircraft », biplaces de conversion compris, comme
    # ailleurs. À venir : 54 F-16C Block 70 « on order » et 9 F-16D
    # « additional ». Aucun retrait écrit.
    "TWN": {
        "source": "https://en.wikipedia.org/wiki/List_of_equipment_of_the_Republic_of_China_Air_Force",
        "avions": [
            ("F-CK-1C/D Ching-kuo", 103 + 26, 103 + 26),
            ("Mirage 2000-5EI/DI", 43 + 9, 43 + 9),
            ("F-16A/B Block 72", 111 + 27, 111 + 27),
            ("F-16C Block 70", 5, 5 + 54),
            ("F-16D Block 70", 1, 1 + 9),
        ],
    },
    # Nouvelle-Zélande. Lue le 22/12/2026. Aucun avion de combat depuis la
    # dissolution de sa force aérienne de combat (Skyhawk) en 2001 : patrouille
    # maritime, transport, hélicoptères et avions d'école seulement.
    "NZL": {
        "source": "https://en.wikipedia.org/wiki/Royal_New_Zealand_Air_Force",
        "avions": [],
    },
    # Pakistan. Lu le 22/12/2026. Colonne « In service » (pas « Total
    # (acquired) »). À venir : 40 J-35AE, 16 J-10CE et 8 JF-17 Block 3
    # commandés. Les Mirage III, Mirage 5 et F-7PG sont « phasing out » :
    # retirés dans le chiffre futur.
    "PAK": {
        "source": "https://en.wikipedia.org/wiki/List_of_active_Pakistan_Air_Force_aircraft",
        "avions": [
            ("J-35AE", 0, 40),
            ("J-10CE", 20, 20 + 16),
            ("JF-17", 175, 175 + 8),
            ("F-16A/B/C/D", 75, 75),
            ("Mirage III", 49, 0),
            ("Mirage 5", 37, 0),
            ("F-7PG", 53, 0),
        ],
    },
    # Slovénie. Lue le 22/12/2026. Les 9 PC-9M Hudournik (turbopropulseurs
    # d'école armés) sont rangés dans « Combat aircraft », comme « light
    # attack aircraft » : comptés, comme les Super Tucano.
    "SVN": {
        "source": "https://en.wikipedia.org/wiki/Slovenian_Air_Force_and_Air_Defence",
        "avions": [
            ("PC-9M Hudournik", 9, 9),
        ],
    },
    # Arabie saoudite. Lue le 22/12/2026. F-15 : 210 en tout (C/D, SR et SA
    # sur une même case), dont 21 servent à l'entraînement. Les F-35 ne sont
    # qu'une vente « proposed », approuvée par les États-Unis : pas une
    # commande, non comptés.
    "SAU": {
        "source": "https://en.wikipedia.org/wiki/Royal_Saudi_Air_Force",
        "avions": [
            ("Eurofighter Typhoon", 72, 72),
            ("Tornado IDS", 81, 81),
            ("F-15C/D, F-15SR, F-15SA", 210, 210),
        ],
    },
    # Émirats arabes unis. Lus le 22/12/2026. Biplaces de conversion rangés
    # avec les avions de combat : comptés. À venir : 80 Rafale F4 et 24
    # Calidus B-250 (attaque légère) commandés. Aucun retrait écrit pour les
    # Mirage 2000.
    "ARE": {
        "source": "https://en.wikipedia.org/wiki/United_Arab_Emirates_Air_Force",
        "avions": [
            ("Mirage 2000-9", 44 + 15, 44 + 15),
            ("F-16E/F Block 60", 55 + 21, 55 + 21),
            ("Rafale F4", 0, 80),
            ("Calidus B-250", 0, 24),
        ],
    },
    # Qatar. Lu le 22/12/2026. Biplaces de conversion comptés. Les Mirage
    # 2000 et Alphajet de la « Reserve fleet » sont en réserve : non comptés,
    # comme les avions stockés ailleurs. À venir : 12 Eurofighter « being
    # sold to Turkey » (la Turquie ne les compte pas encore : ils sont parmi
    # ses 24 « planned »).
    "QAT": {
        "source": "https://en.wikipedia.org/wiki/Qatar_Emiri_Air_Force",
        "avions": [
            ("Rafale EQ/DQ", 30 + 6, 30 + 6),
            ("Eurofighter Typhoon T3A", 20 + 4, 20 + 4 - 12),
            ("F-15QA", 48, 48),
        ],
    },
    # Égypte. Lue le 30/12/2026. À venir : le 54e et dernier Rafale (« 1 more
    # to be delivered by end of 2026 »). Aucun retrait écrit. Les 220 F-16
    # sont le chiffre du tableau, mais l'article dit ailleurs que 220 est le
    # total REÇU depuis 1982, dont 18 perdus : sans doute un peu trop haut.
    # Rangés dans « Trainer aircraft », donc non comptés : 53 Alpha Jet et
    # 12 AT-802U. F-15, Su-35, MiG-35 et Kaan : aucune commande ferme.
    "EGY": {
        "source": "https://en.wikipedia.org/wiki/Egyptian_Air_Force",
        "avions": [
            ("Rafale DM/EM", 53, 53 + 1),
            ("F-16C/D Block 40/52", 220, 220),
            ("MiG-29M/M2", 45, 45),
            ("Mirage 2000", 18, 18),
        ],
    },
    # Liban. Lu le 30/12/2026. Pas de chasseurs : seulement des avions
    # d'attaque légers à hélice, rangés dans « Combat aircraft », donc comptés
    # comme les Super Tucano brésiliens. Ni commande ni retrait.
    "LBN": {
        "source": "https://en.wikipedia.org/wiki/Lebanese_Air_Force",
        "avions": [
            ("AC-208 Caravan", 3, 3),
            ("A-29B Super Tucano", 6, 6),
        ],
    },
    # Islande. Lu le 30/12/2026. « Iceland does not have an air force » : ce
    # sont ses alliés de l'OTAN qui viennent surveiller son ciel à tour de
    # rôle. Leurs avions sont comptés dans leur propre pays.
    "ISL": {
        "source": "https://en.wikipedia.org/wiki/Icelandic_Air_Policing",
        "avions": [],
    },
    # Thaïlande. Lue le 30/12/2026. À venir : 4 Gripen E/F commandés (les 12
    # du tableau « Future » sont le plan complet, pas la commande) ; les F-5
    # et les Alpha Jet sont « expected to retire within 2031 » : retirés dans
    # le chiffre futur. Les Alpha Jet sont ici rangés dans « Combat aircraft »
    # (attaque légère) : comptés. Les 6 FA-50TH et 8 T-50TH sont dans
    # « Trainer aircraft » : non comptés. La marine n'a plus d'avion de combat.
    "THA": {
        "source": "https://en.wikipedia.org/wiki/List_of_equipment_of_the_Royal_Thai_Air_Force",
        "avions": [
            ("JAS 39C/D Gripen", 7 + 4, 7 + 4),
            ("JAS 39E/F Gripen", 0, 3 + 1),
            ("F-16A/B", 42, 42),
            ("F-5TH", 13, 0),
            ("Alpha Jet TH", 14, 0),
            ("AT-6TH Wolverine", 7, 7),
        ],
    },
    # Algérie. Lue le 30/12/2026. Su-24 et Su-34 comptés comme en Russie, y
    # compris les 3 Su-24 de reconnaissance, rangés dans « Combat aircraft ».
    # Les 14 Su-34 et les Su-35/Su-57 viennent en partie de fuites et de
    # photos satellite : chiffres fragiles. À venir : 6 Su-35 et 4 Su-57
    # « on order ». Les 40 J-10C ne sont PAS comptés : le tableau écrit « on
    # order », mais la note dit « is finalizing deal », donc rien de signé.
    # Non comptés : Yak-130, L-39 et 2 MiG-29 rangés dans « Trainer aircraft ».
    "DZA": {
        "source": "https://en.wikipedia.org/wiki/Algerian_Air_Force",
        "avions": [
            ("MiG-29C/M/M2", 46, 46),
            ("Su-24MK2", 39, 39),
            ("Su-24MRK2 (reconnaissance)", 3, 3),
            ("Su-30MKA", 72, 72),
            ("Su-34", 14, 14),
            ("Su-35", 9, 9 + 6),
            ("Su-57E", 2, 2 + 4),
        ],
    },
    # Maroc. Lu le 30/12/2026. À venir : 25 F-16V commandés (les 23 F-16
    # actuels sont modernisés, pas remplacés). Aucun retrait écrit pour les
    # F-5 et les Mirage F1. Les 19 Alpha Jet sont dans « Trainer aircraft » :
    # non comptés.
    "MAR": {
        "source": "https://en.wikipedia.org/wiki/Royal_Moroccan_Air_Force",
        "avions": [
            ("F-16C/D", 23, 23 + 25),
            ("F-5E/F", 22, 22),
            ("Mirage F1", 25, 25),
        ],
    },
    # Indonésie. Lue le 30/12/2026. Parties « Combat aircraft » et « Light
    # combat aircraft » (d'où les T-50i, comptés comme les FA-50 coréens).
    # L'armée de terre et la marine (page « List of aircraft of the
    # Indonesian National Armed Forces ») n'ont aucun avion de combat.
    # À venir : 36 Rafale, 48 Kaan, 12 M-346F et 1 KF-21 (prototype) « on
    # order ». Non comptés : J-10CE (« no known contract ») et les 11 Su-35
    # de 2018, bloqués et absents du tableau.
    "IDN": {
        "source": "https://en.wikipedia.org/wiki/List_of_equipment_of_the_Indonesian_Air_Force",
        "avions": [
            ("Rafale EI/DI", 2 + 4, 2 + 4 + 24 + 12),
            ("F-16AM/BM/C/D", 7 + 3 + 18 + 5, 7 + 3 + 18 + 5),
            ("Su-27SK/SKM", 2 + 3, 2 + 3),
            ("Su-30MK/MK2", 2 + 9, 2 + 9),
            ("Hawk 209", 21, 21),
            ("T-50i", 19, 19),
            ("EMB 314 Super Tucano", 13, 13),
            ("KF-21", 0, 1),
            ("Kaan", 0, 48),
            ("M-346F", 0, 12),
        ],
    },
    # Kazakhstan. Lu le 30/12/2026. Biplaces de conversion (4 Su-27UB, 2
    # Su-25UBM) comptés. Ni commande ni retrait d'avion de combat.
    "KAZ": {
        "source": "https://en.wikipedia.org/wiki/Kazakh_Air_Defense_Forces",
        "avions": [
            ("Su-27/Su-27UB", 20 + 4, 20 + 4),
            ("Su-30SM", 36, 36),
            ("Su-25SM/UBM", 12 + 2, 12 + 2),
        ],
    },
    # Myanmar. Lu le 30/12/2026. « 11+ » et « 36+ » : le bas de la
    # fourchette. MiG-29 : 38 dans le tableau, mais sa propre note n'en
    # détaille que 32 (et l'article en cite 32 achetés, au moins 2 perdus) :
    # sans doute un peu trop haut. À venir : 5 JF-17 commandés. Les 12
    # FTC-2000G (60 commandés) sont dans « Trainer aircraft » : non comptés,
    # comme les Yak-130 et K-8.
    "MMR": {
        "source": "https://en.wikipedia.org/wiki/Myanmar_Air_Force",
        "avions": [
            ("Su-30SME", 6, 6),
            ("JF-17 Block II", 11, 11 + 5),
            ("MiG-29", 38, 38),
            ("F-7M/FT-7", 36, 36),
            ("A-5C", 24, 24),
        ],
    },
    # Malaisie. Lue le 30/12/2026. F/A-18D : 7, l'accident du 21/08/2025 est
    # déjà déduit. À venir : 16 FA-50M commandés. Les 4 Hawk 108 sont dans
    # « Trainer aircraft » : non comptés. L'armée de terre et la marine (page
    # « List of aircraft of the Malaysian Armed Forces ») n'ont que des
    # hélicoptères et des drones.
    "MYS": {
        "source": "https://en.wikipedia.org/wiki/List_of_equipment_of_the_Royal_Malaysian_Air_Force",
        "avions": [
            ("F/A-18D Hornet", 7, 7),
            ("Su-30MKM", 18, 18),
            ("FA-50M", 2, 2 + 16),
            ("Hawk 208", 12, 12),
        ],
    },
    # Azerbaïdjan. Lu le 30/12/2026. À venir : 31 JF-17 Block 3 (40 commandés,
    # 9 livrés). Les M-346 ne sont qu'un accord préliminaire de 2020 : non
    # comptés. Aucun retrait écrit.
    "AZE": {
        "source": "https://en.wikipedia.org/wiki/Azerbaijani_Air_Forces",
        "avions": [
            ("JF-17 Block 3", 9, 9 + 31),
            ("MiG-29A/UB", 11 + 3, 11 + 3),
            ("Su-25ML/UB", 20 + 1, 20 + 1),
        ],
    },
    # Vietnam. Lu le 30/12/2026. Aucun avion de combat dans la partie
    # « Future ». Les 10 Yak-130 sont dans « Trainer » : non comptés.
    "VNM": {
        "source": "https://en.wikipedia.org/wiki/List_of_equipment_of_the_Vietnam_People's_Air_Force",
        "avions": [
            ("Su-22M4/UM3K", 16 + 9, 16 + 9),
            ("Su-27SK/UBK", 5 + 5, 5 + 5),
            ("Su-30MK2", 35, 35),
        ],
    },
    # Philippines. Lues le 30/12/2026. À venir : 12 FA-50PH et 6 A-29B
    # commandés. Les 3 AS-211 et 14 SF-260 sont dans « Trainer Aircraft » :
    # non comptés.
    "PHL": {
        "source": "https://en.wikipedia.org/wiki/List_of_equipment_of_the_Philippine_Air_Force",
        "avions": [
            ("FA-50PH", 11, 11 + 12),
            ("A-29B Super Tucano", 6, 6 + 6),
        ],
    },
    # Mongolie. Lue le 30/12/2026, dans trois langues qui se contredisent :
    # - anglais : 6 MiG-29UB, rangés en « Conversion trainer », rien d'autre ;
    # - français : 2 MiG-29UB et 4 Su-30SM ; mongol : 6 MiG-29UB et 4 Su-30SM.
    # Les Su-30SM ne sont pas crédibles : ajoutés sans source en 2026 dans ces
    # deux pages, ils viennent d'un seul article d'avril 2019, alors que
    # Jane's (cité par « Mongolian Armed Forces ») dit des MiG-29 donnés en
    # novembre 2019 qu'ils sont les seuls chasseurs du pays.
    # Les MiG-29UB (biplaces d'école) ne sont pas dans une partie « Combat
    # aircraft » : non comptés, comme les 2 MiG-29 d'école algériens. D'où 0.
    "MNG": {
        "source": "https://en.wikipedia.org/wiki/Mongolian_Air_Force",
        "avions": [],
    },
    # Bangladesh. Lu le 30/12/2026. À venir : 20 J-10CE, contrat signé le
    # 24/12/2026, livrés à partir de 2027. Ils doivent remplacer de vieux
    # avions, mais aucun retrait n'est écrit : rien n'est déduit. Les 12 Yak-130
    # et les 15 K-8W sont dans « Trainer », même s'ils servent aussi à
    # l'attaque : non comptés.
    "BGD": {
        "source": "https://en.wikipedia.org/wiki/Bangladesh_Air_Force",
        "avions": [
            ("F-7BG/BG1, FT-7", 30, 30),
            ("MiG-29B/BM/UB/UBM", 8, 8),
            ("J-10CE", 0, 20),
        ],
    },
    # Venezuela. F-16 : 3 dans le tableau, mais la page dit qu'il n'en reste
    # peut-être aucun en état. Les avions de transport qui suivent sans titre
    # dans la même partie ne sont pas comptés ; le F-16B et les K-8W sont dans «
    # Trainer ». Lu le 30/12/2026.
    "VEN": {
        "source": "https://en.wikipedia.org/wiki/Bolivarian_Military_Aviation_of_Venezuela",
        "avions": [
            ("F-16A/B", 3, 3),
            ("Su-30MK2", 14, 14),
        ],
    },
    # Pérou. À venir : 24 F-16 Block 70 commandés ; aucun retrait n'est écrit.
    # Lu le 30/12/2026.
    "PER": {
        "source": "https://en.wikipedia.org/wiki/Peruvian_Air_Force",
        "avions": [
            ("F-16C/D Block 70", 0, 24),
            ("Mirage 2000P/DP", 11, 11),
            ("MiG-29SMP/UBP", 6, 6),
            ("Su-25K", 2, 2),
        ],
    },
    # Afghanistan. Lu le 30/12/2026.
    "AFG": {
        "source": "https://en.wikipedia.org/wiki/Afghan_Air_Force",
        "avions": [
            ("EMB 314 Super Tucano", 1, 1),
        ],
    },
    # Burkina Faso. Lu le 30/12/2026.
    "BFA": {
        "source": "https://en.wikipedia.org/wiki/Burkina_Faso_Armed_Forces",
        "avions": [
            ("EMB 314 Super Tucano", 3, 3),
        ],
    },
    # Belize. Un petit avion de patrouille armé, que la page range en « Light
    # attack / COIN aircraft ». Lu le 30/12/2026.
    "BLZ": {
        "source": "https://en.wikipedia.org/wiki/Belize_Defence_Force_Air_Wing",
        "avions": [
            ("BN-2B Defender", 1, 1),
        ],
    },
    # Botswana. Lu le 30/12/2026.
    "BWA": {
        "source": "https://en.wikipedia.org/wiki/Air_Arm_Command_(Botswana)",
        "avions": [
            ("CF-5A", 15, 15),
        ],
    },
    # Chili. F-35 « under consideration » : non comptés. Les 22 A-29 Super
    # Tucano sont dans « Trainer » : non comptés. Lu le 30/12/2026.
    "CHL": {
        "source": "https://en.wikipedia.org/wiki/Chilean_Air_Force",
        "avions": [
            ("F-5E/F", 11, 11),
            ("F-16C/D et A/B MLU", 46, 46),
        ],
    },
    # Côte d'Ivoire. Les K-8 sont rangés dans la partie « Attack ». Lu le
    # 30/12/2026.
    "CIV": {
        "source": "https://en.wikipedia.org/wiki/Armed_Forces_of_the_Republic_of_Ivory_Coast",
        "avions": [
            ("K-8 Karakorum", 3, 3),
        ],
    },
    # Rép. dém. du Congo. L'accident du 17/06/2026 est signalé en note. Les 6
    # Mwari commandés sont en « Reconnaissance ». Lu le 30/12/2026.
    "COD": {
        "source": "https://en.wikipedia.org/wiki/Air_Force_of_the_Democratic_Republic_of_the_Congo",
        "avions": [
            ("Su-25", 5, 5),
        ],
    },
    # Rép. dominicaine. Lu le 30/12/2026.
    "DOM": {
        "source": "https://en.wikipedia.org/wiki/Dominican_Air_Force",
        "avions": [
            ("A-29B Super Tucano", 8, 8),
        ],
    },
    # Équateur. Lu le 30/12/2026.
    "ECU": {
        "source": "https://en.wikipedia.org/wiki/Ecuadorian_Air_Force",
        "avions": [
            ("EMB 314 Super Tucano", 17, 17),
        ],
    },
    # Érythrée. Le Su-27UB est dans « Trainer ». Lu le 30/12/2026.
    "ERI": {
        "source": "https://en.wikipedia.org/wiki/Eritrean_Air_Force",
        "avions": [
            ("Su-27SK", 1, 1),
        ],
    },
    # Éthiopie. À venir : « 6+ on order » pour le Su-35, compté 6. Lu le
    # 30/12/2026.
    "ETH": {
        "source": "https://en.wikipedia.org/wiki/Ethiopian_Air_Force",
        "avions": [
            ("MiG-23BN", 9, 9),
            ("Su-25UB", 3, 3),
            ("Su-27SK", 16, 16),
            ("Su-30K", 6, 6),
            ("Su-35", 12, 18),
        ],
    },
    # Gabon. Lu le 30/12/2026.
    "GAB": {
        "source": "https://en.wikipedia.org/wiki/Gabonese_Air_Force",
        "avions": [
            ("Mirage F1", 6, 6),
        ],
    },
    # Guinée équatoriale. 2 autres Su-25 et 2 L-39 sont dans « Trainer ». Lu le
    # 30/12/2026.
    "GNQ": {
        "source": "https://en.wikipedia.org/wiki/Armed_Forces_of_Equatorial_Guinea",
        "avions": [
            ("Su-25", 2, 2),
        ],
    },
    # Guatemala. Lu le 30/12/2026.
    "GTM": {
        "source": "https://en.wikipedia.org/wiki/Guatemalan_Air_Force",
        "avions": [
            ("PC-7", 2, 2),
            ("A-37 Dragonfly", 3, 3),
        ],
    },
    # Honduras. Les 2 F-5F sont dans « Trainer ». Lu le 30/12/2026.
    "HND": {
        "source": "https://en.wikipedia.org/wiki/Honduran_Air_Force",
        "avions": [
            ("F-5E", 1, 1),
        ],
    },
    # Irak. Les 14 Rafale sont une commande seulement « possible » : non
    # comptés. Les T-50IQ et les AC-208 sont dans « Combat aircraft ». Lu le
    # 30/12/2026.
    "IRQ": {
        "source": "https://en.wikipedia.org/wiki/Iraqi_Air_Force",
        "avions": [
            ("F-16C/D IQ", 34, 34),
            ("L-159A", 14, 14),
            ("Su-25", 19, 19),
            ("T-50IQ", 24, 24),
            ("AC-208", 2, 2),
        ],
    },
    # Jordanie. À venir : 12 F-16 Block 70. Les AC-235 et AT-802 sont en «
    # Special Mission » : non comptés. Lu le 30/12/2026.
    "JOR": {
        "source": "https://en.wikipedia.org/wiki/Royal_Jordanian_Air_Force",
        "avions": [
            ("F-16AM/BM", 62, 62),
            ("F-16C/D Block 70", 0, 12),
        ],
    },
    # Kenya. Lu le 30/12/2026.
    "KEN": {
        "source": "https://en.wikipedia.org/wiki/Kenya_Air_Force",
        "avions": [
            ("F-5EM/FM", 23, 23),
        ],
    },
    # Koweït. Les 7 F/A-18D, et les 6 F/A-18F à venir, sont dans « Trainer ».
    # Aucun retrait des vieux Hornet n'est écrit. Lu le 30/12/2026.
    "KWT": {
        "source": "https://en.wikipedia.org/wiki/Kuwait_Air_Force",
        "avions": [
            ("F/A-18C Hornet", 27, 27),
            ("F/A-18E Super Hornet", 0, 22),
            ("Eurofighter Typhoon", 20, 28),
        ],
    },
    # Libye : les DEUX armées de l'air (gouvernement de Tripoli : 29 ; camp
    # Haftar : 15, dont 4 MiG-21 et 5 MiG-29 « not in combat ready »). Mirage F1
    # et Su-22 du second, en nombre inconnu : non comptés. « 10+ » compté 10. À
    # venir : 16 JF-17. Lu le 30/12/2026.
    "LBY": {
        "source": "https://en.wikipedia.org/wiki/Libyan_Air_Force",
        "avions": [
            ("MiG-23", 6, 6),
            ("Mirage F1", 2, 2),
            ("Su-24", 4, 4),
            ("J-21 Jastreb", 1, 1),
            ("Hürkuş-C", 12, 12),
            ("L-39 Tamenhant", 10, 10),
            ("MiG-21", 4, 4),
            ("MiG-29", 5, 5),
            ("JF-17 Block 3", 0, 16),
        ],
    },
    # Mali. Les 9 MiG-21 du tableau sont « out of operation for many years » :
    # non comptés. Les 3 Super Tucano sont dans « Trainer ». Lu le 30/12/2026.
    "MLI": {
        "source": "https://en.wikipedia.org/wiki/Malian_Air_Force",
        "avions": [
            ("L-39C", 12, 12),
        ],
    },
    # Mozambique. Lu le 30/12/2026.
    "MOZ": {
        "source": "https://en.wikipedia.org/wiki/Mozambique_Air_Force",
        "avions": [
            ("MiG-21", 8, 8),
        ],
    },
    # Mauritanie. Lu le 30/12/2026.
    "MRT": {
        "source": "https://en.wikipedia.org/wiki/Mauritania_Islamic_Air_Force",
        "avions": [
            ("EMB 314 Super Tucano", 4, 4),
        ],
    },
    # Namibie. Les 2 FT-7 sont dans « Trainer ». Lu le 30/12/2026.
    "NAM": {
        "source": "https://en.wikipedia.org/wiki/Namibian_Air_Force",
        "avions": [
            ("F-7NM", 9, 9),
        ],
    },
    # Niger. Lu le 30/12/2026.
    "NER": {
        "source": "https://en.wikipedia.org/wiki/Niger_Armed_Forces",
        "avions": [
            ("Su-25", 2, 2),
        ],
    },
    # Nigeria. À venir : 24 M-346FA (version de combat). Les 12 L-39ZA sont dans
    # « Trainer ». Lu le 30/12/2026.
    "NGA": {
        "source": "https://en.wikipedia.org/wiki/List_of_equipment_of_the_Nigerian_Air_Force",
        "avions": [
            ("JF-17 Block II", 3, 3),
            ("F-7Ni/FT-7Ni", 6, 6),
            ("Alpha Jet", 13, 13),
            ("M-346FA", 0, 24),
            ("A-29B Super Tucano", 12, 12),
        ],
    },
    # Oman. Les 6 F-16D et les 8 Hawk 166 sont dans « Trainer ». Lu le
    # 30/12/2026.
    "OMN": {
        "source": "https://en.wikipedia.org/wiki/Royal_Air_Force_of_Oman",
        "avions": [
            ("Eurofighter Typhoon", 12, 12),
            ("F-16C", 17, 17),
            ("Hawk 203", 10, 10),
        ],
    },
    # Panama. Rien aujourd'hui, 4 Super Tucano commandés. Lu le 30/12/2026.
    "PAN": {
        "source": "https://en.wikipedia.org/wiki/National_Aeronaval_Service",
        "avions": [
            ("EMB 314 Super Tucano", 0, 4),
        ],
    },
    # Paraguay. À venir : 15 AT-3 donnés par Taïwan à partir de 2027. Lu le
    # 30/12/2026.
    "PRY": {
        "source": "https://en.wikipedia.org/wiki/Paraguayan_Air_Force",
        "avions": [
            ("EMB 314 Super Tucano", 6, 6),
            ("EMB 312 Tucano", 6, 6),
            ("AT-3", 0, 15),
        ],
    },
    # Soudan. Chiffres du tableau, malgré la guerre ; les MiG-21 qui «
    # pourraient » revenir en service ne sont pas comptés. Lu le 30/12/2026.
    "SDN": {
        "source": "https://en.wikipedia.org/wiki/Sudanese_Air_Force",
        "avions": [
            ("MiG-29SE", 10, 10),
            ("MiG-23MS", 4, 4),
            ("MiG-21M", 4, 4),
            ("Su-25K", 12, 12),
            ("Su-24M", 7, 7),
            ("A-5C", 20, 20),
            ("F-7M", 12, 12),
            ("F-6C", 8, 8),
        ],
    },
    # Salvador. Lu le 30/12/2026.
    "SLV": {
        "source": "https://en.wikipedia.org/wiki/Salvadoran_Air_Force",
        "avions": [
            ("A-37B", 15, 15),
        ],
    },
    # Somalie. Rien aujourd'hui ; contrat de 24 JF-17 signé en avril 2026. Lu le
    # 30/12/2026.
    "SOM": {
        "source": "https://en.wikipedia.org/wiki/Somali_Air_Force",
        "avions": [
            ("JF-17 Block 3", 0, 24),
        ],
    },
    # Tchad. Les 2 Su-25UB et les 3 Hürkuş sont dans « Trainer ». Lu le
    # 30/12/2026.
    "TCD": {
        "source": "https://en.wikipedia.org/wiki/Chadian_Air_Force",
        "avions": [
            ("Su-25", 7, 7),
        ],
    },
    # Turkménistan. Les biplaces (7 Su-25UB, 2 MiG-29UB, 2 M-346FT) sont dans «
    # Trainers ». Lu le 30/12/2026.
    "TKM": {
        "source": "https://en.wikipedia.org/wiki/Turkmen_Air_Force",
        "avions": [
            ("A-29B Super Tucano", 5, 5),
            ("M-346FA", 4, 4),
            ("MiG-29", 22, 22),
            ("Su-25", 18, 18),
        ],
    },
    # Tunisie. À venir : 4 AT-6. Les 3 F-5F sont dans « Trainer ». Lu le
    # 30/12/2026.
    "TUN": {
        "source": "https://en.wikipedia.org/wiki/Tunisian_Air_Force",
        "avions": [
            ("F-5E", 10, 10),
            ("AT-6 Texan II", 0, 4),
        ],
    },
    # Tanzanie. Les 2 FT-7 sont dans « Trainer ». Lu le 30/12/2026.
    "TZA": {
        "source": "https://en.wikipedia.org/wiki/Tanzania_Air_Force_Command",
        "avions": [
            ("F-7", 11, 11),
        ],
    },
    # Ouganda. Les 12 L-39ZA sont dans « Trainer ». Lu le 30/12/2026.
    "UGA": {
        "source": "https://en.wikipedia.org/wiki/Uganda_Air_Force",
        "avions": [
            ("Su-30", 6, 6),
        ],
    },
    # Uruguay. Lu le 30/12/2026.
    "URY": {
        "source": "https://en.wikipedia.org/wiki/Uruguayan_Air_Force",
        "avions": [
            ("A-29 Super Tucano", 2, 6),
        ],
    },
    # Afrique du Sud. Les Hawk Mk.120 sont rangés dans « Combat Aircraft ». Lu
    # le 30/12/2026.
    "ZAF": {
        "source": "https://en.wikipedia.org/wiki/List_of_aircraft_of_the_South_African_Air_Force",
        "avions": [
            ("Gripen C/D", 25, 25),
            ("Hawk Mk.120", 22, 22),
        ],
    },
    # Zimbabwe. 2 FT-7, 6 SF.260 et 4 Hawk sont dans « Trainer ». Lu le
    # 30/12/2026.
    "ZWE": {
        "source": "https://en.wikipedia.org/wiki/Air_Force_of_Zimbabwe",
        "avions": [
            ("F-7", 9, 9),
            ("SF.260", 9, 9),
        ],
    },
}


# LES PAYS SANS AUCUN AVION DE COMBAT, lus le 30/12/2026 (demande d'Antonin :
# « tous les pays restants », à partir de « List of air forces »). Leur page ne
# donne que des avions de transport, d'école ou de surveillance, des
# hélicoptères ou des drones ; ou bien ils n'ont pas d'aviation militaire et ne
# sont pas dans la liste (page = « List_of_air_forces »).
# Le BURUNDI y est par décision d'Antonin (30/12/2026) : sa page cite des SF-260
# d'attaque légère, sans nombre, mais ce sont de petits avions d'école.
SANS_AVION = {
    "AND": "List_of_air_forces",
    "ATG": "Antigua_and_Barbuda_Defence_Force_Air_Wing",
    "BDI": "Burundi_National_Defence_Force",  # SF-260, sans nombre
    "BEN": "Benin_Air_Force",
    "BHS": "Royal_Bahamas_Defence_Force",
    "BIH": "Air_Force_and_Anti-Aircraft_Defence_of_Bosnia_and_Herzegovina",
    "BOL": "Bolivian_Air_Force",  # 4 K-8 d'école
    "BRB": "Barbados_Defence_Force",
    "BRN": "Royal_Brunei_Air_Force",
    "BTN": "Royal_Bhutan_Army",
    "CAF": "Central_African_Republic_Air_Force",  # 6 à 8 L-39 d'école
    "CMR": "Cameroon_Air_Force",  # 6 Alpha Jet dans « Trainer »
    "COG": "Congolese_Air_Force",  # 2 Mirage F1 retirés en 2026
    "COM": "Army_of_National_Development",
    "CPV": "Cape_Verdean_Armed_Forces",
    "CRI": "Air_Vigilance_Service",
    "CYP": "Cyprus_Air_Command",
    "DJI": "Djibouti_Air_Force",
    "DMA": "List_of_air_forces",
    "FJI": "Republic_of_Fiji_Military_Forces",
    "FSM": "List_of_air_forces",
    "GHA": "Ghana_Air_Force",  # 4 K-8 d'école
    "GIN": "Republic_of_Guinea_Armed_Forces",
    "GMB": "Gambia_Armed_Forces",  # un seul Su-25, plus en service
    "GNB": "Guinea-Bissau_Air_Force",
    "GRD": "List_of_air_forces",
    "GUY": "Guyana_Defence_Force",
    "HTI": "Haitian_Aviation_Corps",
    "JAM": "Jamaica_Defence_Force",
    "KGZ": "Kyrgyz_Air_Force",
    "KHM": "Royal_Cambodian_Air_Force",  # « All fighter planes are no longer operational »
    "KIR": "List_of_air_forces",
    "KNA": "List_of_air_forces",
    "LAO": "Lao_People's_Army_Air_Force",  # 3 Yak-130 et 4 K-8, avions d'école armés
    "LBR": "Armed_Forces_of_Liberia",
    "LCA": "List_of_air_forces",
    "LIE": "List_of_air_forces",
    "LSO": "Lesotho_Defence_Force",
    "LUX": "Luxembourg_Armed_Forces",
    "MCO": "List_of_air_forces",
    "MDG": "Malagasy_Air_Force",
    "MDV": "MNDF_Air_Corps",
    "MHL": "List_of_air_forces",
    "MKD": "North_Macedonia_Air_Brigade",
    "MNE": "Montenegrin_Air_Force",
    "MUS": "Mauritius_Police_Force",
    "MWI": "Malawian_Defence_Force",
    "NIC": "Nicaraguan_Air_Force",
    "NPL": "Nepalese_Army_Air_Service",
    "NRU": "List_of_air_forces",
    "PLW": "List_of_air_forces",
    "PNG": "Papua_New_Guinea_Defence_Force",
    "RWA": "Rwandan_Air_Force",
    "SEN": "Senegalese_Air_Force",
    "SLB": "List_of_air_forces",
    "SLE": "Republic_of_Sierra_Leone_Armed_Forces",
    "SMR": "List_of_air_forces",
    "SSD": "South_Sudan_Air_Force",
    "STP": "List_of_air_forces",
    "SUR": "Suriname_Air_Force",
    "SWZ": "Umbutfo_Eswatini_Defence_Force",
    "SYC": "Seychelles_People's_Defence_Force",
    "TGO": "Togolese_Armed_Forces",  # Alpha Jet et MB-326 d'école, stockés
    "TJK": "Tajik_Air_Force",  # 4 L-39 dans « Trainer »
    "TLS": "Timor-Leste_Defence_Force",
    "TON": "Tongan_Air_Wing",
    "TTO": "Trinidad_and_Tobago_Defence_Force",
    "TUV": "List_of_air_forces",
    "UVK": "Kosovo_Security_Force",
    "VAT": "List_of_air_forces",
    "VCT": "List_of_air_forces",
    "VUT": "Vanuatu_Police_Force",
    "WBG": "List_of_air_forces",
    "WSM": "Military_of_Samoa",
    "YEM": "Yemeni_Air_Force",  # plus aucun avion dans l'annuaire 2027, ses chasseurs sont dans « Retired »
    "ZMB": "Zambian_Air_Force",  # 6 L-15 et 15 K-8 dans « Trainer »
}


def main():
    # Tous les pays des autres cartes, d'abord SANS chiffre : ils apparaissent
    # ainsi dans la liste « donnée non disponible » du panneau, au lieu d'en
    # disparaître (le moteur ne range que les pays présents dans le fichier).
    autres = json.load(open(os.path.join(RACINE, "data", "population.json"),
                            encoding="utf-8"))["valeurs"]
    # Aruba, Porto Rico, Hong Kong et Macao font partie de leur État sur
    # cette carte (Antonin, 22/12/2026) : pas de ligne à part pour eux.
    valeurs = {iso: {} for iso in autres
               if iso not in ("ABW", "PRI", "HKG", "MAC")}
    futur = {}
    for iso, pays in sorted(AVIONS.items()):
        aujourdhui = sum(a for _, a, _ in pays["avions"])
        demain = sum(f for _, _, f in pays["avions"])
        valeurs[iso] = {str(ANNEE): aujourdhui}
        if demain != aujourdhui:
            futur[iso] = demain
    for iso in SANS_AVION:
        assert iso not in AVIONS, iso
        valeurs[iso] = {str(ANNEE): 0}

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
        # « Wikipédia » tout court : demande d'Antonin du 30/12/2026.
        "source": {"fr": "Wikipédia",
                   "en": "Wikipedia"},
        "source_url": "https://en.wikipedia.org/wiki/List_of_air_forces",
        "valeurs": dict(sorted(valeurs.items())),
        # La ligne de la légende pour les pays à zéro, coloriés en noir
        # ("zero" dans assets/js/carte.js).
        "legende_zero": {"fr": "Aucun avion de combat", "en": "No combat aircraft"},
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
    for iso in sorted([*AVIONS, *SANS_AVION], key=lambda i: -valeurs[i][str(ANNEE)]):
        print("  %s : %d%s" % (iso, valeurs[iso][str(ANNEE)],
                               " (%d)" % futur[iso] if iso in futur else ""))
    print("  %d pays en tout, dont %d sans chiffre" % (len(valeurs), sum(1 for v in valeurs.values() if not v)))
    print("  Écrit dans data/avions-de-combat.json")


if __name__ == "__main__":
    main()
