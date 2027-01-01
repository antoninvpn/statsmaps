#!/usr/bin/env python3
"""
LA CARTE DES RESTAURANTS (rubrique Voyage)
==========================================

Demande d'Antonin (26/12/2026) : un point par restaurant, chaîne par chaîne,
en commençant par The Ivy.

Ce script réunit les chaînes ci-dessous et leurs restaurants (un fichier
scripts/restauration-<chaîne>.json par chaîne) dans un seul fichier que la
carte lit : data/restauration/restaurants.json.

Pour ajouter une chaîne :
  1. une ligne dans CHAINES ci-dessous ;
  2. son logo dans data/restauration/logos/<id>.svg ;
  3. ses restaurants dans scripts/restauration-<fichier>.json ;
  4. si sa cuisine est nouvelle, le mot « restos_cuisine_… » dans i18n.js ;
puis relancer ce script, et scripts/build_pages.py.

Un restaurant :
  n        son nom                 v         sa ville, en français et en anglais
  iso      son pays                adresse   son adresse
  lat/lon  sa position             tel       son téléphone
  h        ses horaires : [premier jour, dernier jour, ouverture, fermeture],
           lundi = 0, dimanche = 6 ; avec l'ouverture et la fermeture du
           soir à la suite s'il ferme l'après-midi
  ferme    fermé provisoirement (facultatif)
  zenchef  sa page de réservation Zenchef, s'il y en a une
  url      sa page officielle      opentable sa page de réservation, s'il y en a une

CAS PARTICULIER : McDONALD'S (39 000 restaurants), STARBUCKS (40 000) ET KFC (21 000)
  Trop nombreux pour ce fichier : ses points et ses fiches sont écrits par
  scripts/build_mcdonalds.py dans data/restauration/mcdonalds.json et
  data/restauration/mcdonalds/ (pour Starbucks : build_starbucks.py, starbucks.json
  et starbucks/ ; pour KFC : build_kfc.py, kfc.json et kfc/). Ici, sa ligne dans CHAINES a « points » (le
  fichier que la carte doit lire) à la place de « fichier ».

« couleur » : la chaîne a beaucoup de restaurants, elle est en points de cette
couleur vue de loin, et en logos de près.

« proprioPays » : le propriétaire dans certains pays, s'il change d'un pays à l'autre.

« logoPlein » : sur la carte, les logos sont peints en noir ; celui-ci n'a pas de
vide entre ses lettres, on y découpe ses couleurs claires.

SOURCES DE KFC : voir scripts/build_kfc.py (logo de 2026 : Wikimedia Commons).
SOURCES DE BURGER KING ET HUNGRY JACK'S : voir scripts/build_burger_king.py (logos :
  Wikimedia Commons, sans le fond crème, et Wikipédia).
SOURCES D'IN-N-OUT BURGER : voir scripts/build_innout.py.
SOURCES DE BUFFALO GRILL : voir scripts/build_buffalo_grill.py.
SOURCES DE QUICK : voir scripts/build_quick.py (logo : quick.be).
SOURCES DE SUPERMAC'S : voir scripts/build_supermacs.py (logo : Wikimedia Commons).
SOURCES D'EDDIE ROCKET'S : voir scripts/build_eddie_rockets.py (logo : site officiel).
SOURCES DE TEXAS ROADHOUSE : voir scripts/build_texas_roadhouse.py (logo : Wikipédia).

SOURCES DE THE IVY (relevé du 26/12/2026)
  Liste, adresses, téléphones et horaires : ivycollection.com, page par page.
  Positions : OpenStreetMap (celles du site sont parfois fausses).
  Granary Square Brasserie n'a pas « Ivy » dans son nom mais fait partie de la
  chaîne d'après son site.

SOURCES DE THE IVY ASIA (relevé du 26/12/2026)
  theivyasia.com, page par page (peu de téléphones y sont publiés) ; positions :
  OpenStreetMap, ou le lien « carte » de chaque page.
  Newcastle : le site répète les horaires de la brasserie voisine (8 h 30) ;
  horaires pris sur OpenTable et SquareMeal, qui concordent.
"""

import json
import os

ICI = os.path.dirname(os.path.abspath(__file__))
DOSSIER = os.path.join(os.path.dirname(ICI), "data", "restauration")

# The Ivy et The Ivy Asia : le même groupe.
# Majorité vendue en avril 2026 par Richard Caring à DIAFA, société liée à
# International Holding Company (Abou Dabi). Pourcentage non publié.
GROUPE_IVY = [["🇦🇪", {"fr": "DIAFA (majoritaire)", "en": "DIAFA (majority)"}],
              ["🇦🇪", "International Holding Company"]]

CHAINES = [
    {"id": "theivy", "n": "The Ivy", "d": "🇬🇧", "cuisine": "britannique",
     "proprio": GROUPE_IVY,
     "fichier": "restauration-the-ivy.json"},
    {"id": "theivyasia", "n": "The Ivy Asia", "d": "🇬🇧", "cuisine": "asiatique",
     "proprio": GROUPE_IVY,
     "fichier": "restauration-the-ivy-asia.json"},
    # De loin, un point de la couleur de la chaîne ; de près, son logo.
    {"id": "mcdonalds", "n": "McDonald’s", "d": "🇺🇸", "cuisine": "burgers",
     # Ce que les gens tapent dans la recherche.
     "surnoms": ["McDo", "MacDo", "McDonalds", "MacDonald"],
     "proprio": [["🇺🇸", "McDonald’s Corporation"]],
     "points": "mcdonalds", "couleur": "#FFC20E", "sansReservation": True},
    # Restaurants : scripts/build_kfc.py. Yum! Brands est cotée en bourse, sans
    # actionnaire majoritaire ; en Chine, c'est Yum China, une autre entreprise.
    # Rouge : demandé par Antonin (01/01/2027), même si In-N-Out et Supermac's le sont aussi.
    {"id": "kfc", "n": "KFC", "d": "🇺🇸", "cuisine": "poulet",
     "surnoms": ["Kentucky Fried Chicken", "PFK", "Poulet Frit Kentucky", "Kentucky"],
     "proprio": [["🇺🇸", "Yum! Brands"]],
     "points": "kfc", "couleur": "#F5002D", "sansReservation": True},
    # Restaurants : scripts/build_burger_king.py. Restaurant Brands International
    # est cotée en bourse (siège à Toronto), sans actionnaire majoritaire (3G Capital
    # est le premier). En Chine, CPE détient environ 83 % depuis 2026 ; en Russie, Burger Rus.
    {"id": "burgerking", "n": "Burger King", "d": "🇺🇸", "cuisine": "burgers",
     "surnoms": ["BK", "BurgerKing", "Burgerking", "Whopper"],
     "proprio": [["🇨🇦", "Restaurant Brands International"]],
     "proprioPays": {"CHN": [["🇨🇳", {"fr": "CPE (83 %)", "en": "CPE (83%)"}],
                             ["🇨🇦", {"fr": "Restaurant Brands International (17 %)",
                                      "en": "Restaurant Brands International (17%)"}]],
                     "RUS": [["🇷🇺", "Burger Rus"]]},
     "points": "burgerking", "couleur": "#FF8732", "sansReservation": True},
    # Le nom de Burger King en Australie, de la même couleur (demande d'Antonin, 01/01/2027). Competitive Foods Australia, à Jack Cowin.
    {"id": "hungryjacks", "n": "Hungry Jack’s", "d": "🇦🇺", "cuisine": "burgers",
     "surnoms": ["Hungry Jacks", "Burger King Australie", "Burger King Australia"],
     "proprio": [["🇦🇺", "Competitive Foods Australia"]],
     "points": "hungryjacks", "couleur": "#FF8732", "sansReservation": True, "logoPlein": True},
    # Cafés : scripts/build_starbucks.py. Cotée en bourse, sans actionnaire majoritaire.
    {"id": "starbucks", "n": "Starbucks", "d": "🇺🇸", "cuisine": "cafe",
     "surnoms": ["Starbuck", "Starbucks Coffee", "Starbucks Reserve"],
     "proprio": [["🇺🇸", "Starbucks Corporation"]],
     "points": "starbucks", "couleur": "#00A862", "sansReservation": True},
    # Restaurants : scripts/build_innout.py. Snyder : la famille fondatrice.
    {"id": "innout", "n": "In-N-Out Burger", "d": "🇺🇸", "cuisine": "burgers",
     "surnoms": ["In and Out", "InNOut", "In N Out"],
     "proprio": [["🇺🇸", "Lynsi Snyder"]],
     "couleur": "#E02A27", "sansReservation": True,
     "fichier": "restauration-in-n-out.json"},
    # Restaurants : scripts/build_buffalo_grill.py. Buffalo Grill Holdings (nom du
    # registre des entreprises, SIREN 834364911), puis TDR Capital depuis 2018.
    {"id": "buffalogrill", "n": "Buffalo Grill", "d": "🇫🇷", "cuisine": "grill",
     "surnoms": ["Buffalo"],
     "proprio": [["🇫🇷", "Buffalo Grill Holdings"], ["🇬🇧", "TDR Capital"]],
     "couleur": "#8E1B3A",
     "fichier": "restauration-buffalo-grill.json"},
    # Restaurants : scripts/build_quick.py. Chaîne née en Belgique, trois
    # entreprises selon le pays : H.I.G. Capital depuis 2021 en France, QSRP en
    # Belgique et au Luxembourg (fonds Kharis Capital), Ténor Restauration au Maroc.
    {"id": "quick", "n": "Quick", "d": "🇧🇪", "cuisine": "burgers",
     "surnoms": ["Quick Burger", "Quick Restaurant", "Giant"],
     "proprio": [["🇺🇸", "H.I.G. Capital"]],
     "proprioPays": {"BEL": [["🇧🇪", "QSRP"]], "LUX": [["🇧🇪", "QSRP"]],
                     "MAR": [["🇲🇦", "Ténor Restauration"]]},
     "couleur": "#C8102E", "sansReservation": True, "logoPlein": True,
     "fichier": "restauration-quick.json"},
    # Restaurants : scripts/build_supermacs.py. Entreprise familiale (Supermac's
    # Ireland Ltd), toujours au couple fondateur.
    {"id": "supermacs", "n": "Supermac’s", "d": "🇮🇪", "cuisine": "burgers",
     "surnoms": ["Supermacs", "Super Mac", "SuperMac’s"],
     "proprio": [["🇮🇪", {"fr": "Pat et Una McDonagh", "en": "Pat and Una McDonagh"}]],
     "couleur": "#C4161C", "sansReservation": True,
     "fichier": "restauration-supermacs.json"},
    # Restaurants : scripts/build_eddie_rockets.py. « Rocket's » en Allemagne et
    # au Danemark. Niall Fortune : le fondateur (90 %, Irish Times, 2018 ; rien
    # de plus récent trouvé, donc part non affichée).
    {"id": "eddierockets", "n": "Eddie Rocket’s", "d": "🇮🇪", "cuisine": "burgers",
     "surnoms": ["Eddie Rockets", "Rocket’s", "Rockets"],
     "proprio": [["🇮🇪", "Rocket Restaurants Limited"], ["🇮🇪", "Niall Fortune"]],
     "couleur": "#E0457B", "sansReservation": True, "logoPlein": True,
     "fichier": "restauration-eddie-rockets.json"},
    # Restaurants : scripts/build_texas_roadhouse.py. Cotée en bourse. Pas de
    # réservation en ligne, seulement une liste d'attente.
    {"id": "texasroadhouse", "n": "Texas Roadhouse", "d": "🇺🇸", "cuisine": "grill",
     "surnoms": ["Texas Road House", "Roadhouse", "TXRH"],
     "proprio": [["🇺🇸", "Texas Roadhouse, Inc."]],
     "couleur": "#8A5A2B", "sansReservation": True, "logoPlein": True,
     "fichier": "restauration-texas-roadhouse.json"},
]


def main():
    chaines, restaurants, vus = [], [], set()
    for c in CHAINES:
        logo = os.path.join(DOSSIER, "logos", c["id"] + ".svg")
        if not os.path.exists(logo):
            raise SystemExit("ERREUR : il manque le logo %s" % logo)
        if "points" in c:
            chaines.append(c)
            print("%s : voir build_%s.py" % (c["n"], c["points"]))
            continue
        with open(os.path.join(ICI, c["fichier"]), encoding="utf-8") as f:
            liste = json.load(f)
        for r in liste:
            if r["id"] in vus:
                raise SystemExit("ERREUR : deux restaurants s'appellent « %s »" % r["id"])
            vus.add(r["id"])
            restaurants.append(dict(r, c=c["id"]))
        chaines.append({k: v for k, v in c.items() if k != "fichier"})
        print("%s : %d restaurants" % (c["n"], len(liste)))
    with open(os.path.join(DOSSIER, "restaurants.json"), "w", encoding="utf-8") as f:
        json.dump({"chaines": chaines, "restaurants": restaurants}, f,
                  ensure_ascii=False, separators=(",", ":"))
        f.write("\n")
    print("%d restaurants écrits dans data/restauration/restaurants.json" % len(restaurants))


if __name__ == "__main__":
    main()
