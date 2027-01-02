#!/usr/bin/env python3
"""
build_hotels.py — la carte des hôtels (rubrique Infrastructure).

Écrit data/hotels/hotels.json, que lit assets/js/hotels.js.

POUR COMMENCER (demande d'Antonin, 17 décembre 2026) : les hôtels des deux
marques du groupe Aman, AMAN et JANU, ouverts et en construction. La carte doit
servir à RÉSERVER : chaque fiche renvoie au site officiel de l'hôtel, à son
adresse e-mail, et aux grands sites de réservation (Booking.com, Agoda,
Trip.com, Expedia, Hotels.com).

D'OÙ VIENNENT LES DONNÉES (le 17/12/2026) :
  - la LISTE des hôtels et leur état (ouvert, réouverture, à venir), le lien
    officiel et l'e-mail : les sites officiels, aman.com/destinations et
    janu.com, qui font foi (choix d'Antonin) ;
  - l'ANNÉE D'OUVERTURE : le tableau « Locations » de l'article Wikipédia
    anglais « Aman Resorts » ; pour les hôtels à venir, l'année annoncée par
    aman.com ou janu.com (« Opening 2028 ») ;
  - la POSITION : OpenStreetMap et Wikidata pour les hôtels ouverts ; pour ceux
    en construction, le lieu annoncé par le site officiel (quartier, île,
    vallée), marqué « approx » parce que le terrain exact n'est pas publié.

Laissés de côté, parce que ce ne sont pas des hôtels où l'on dort : Aman Spa at
The Connaught (un spa dans un hôtel d'une autre marque), Aman Residences Tokyo
(des appartements à vendre), Amandira (un bateau).

Pour ajouter un hôtel : une ligne dans HOTELS, puis
    python3 scripts/build_hotels.py
"""

import json
import os
import shutil

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SORTIE = os.path.join(RACINE, "data", "hotels", "hotels.json")

OUVERT = "ouvert"
REOUVERTURE = "reouverture"   # fermé pour travaux, rouvre bientôt
CHANTIER = "chantier"         # pas encore ouvert

AMAN = "https://www.aman.com"
JANU = "https://www.janu.com"
BELMOND = "https://www.belmond.com"

# nom, marque, état, année, ville, pays (ISO3), lat, lon, lien officiel, e-mail
# Une position suivie de « ~ » est approximative (hôtel en construction dont le
# terrain exact n'est pas publié) : la fiche le dit.
HOTELS = [
    # --- Amériques ---------------------------------------------------------
    ("Amangiri", "aman", OUVERT, 2009, "Canyon Point", "USA", 37.0145, -111.6114, AMAN + "/resorts/amangiri", "amangirires@aman.com"),
    ("Amangani", "aman", REOUVERTURE, 1998, "Jackson Hole", "USA", 43.5040, -110.7744, AMAN + "/resorts/amangani", "amanganires@aman.com"),
    ("Aman New York", "aman", OUVERT, 2022, "New York", "USA", 40.7628, -73.9746, AMAN + "/hotels/aman-new-york", "reservations.ny@aman.com"),
    ("Aman Miami Beach", "aman", CHANTIER, 2028, "Miami Beach", "USA", 25.808606678613028, -80.12309399520628, AMAN + "/hotels/aman-miami-beach", None),
    ("Aman Beverly Hills", "aman", CHANTIER, 2028, "Beverly Hills", "USA", 34.0658, -118.4147, AMAN + "/hotels/aman-beverly-hills", None),
    ("Amansanu", "aman", CHANTIER, None, "Texas Hill Country", "USA", "~30.10", -98.60, AMAN + "/resorts/amansanu", None),
    ("Amantaru", "aman", CHANTIER, None, "Cabo Rojo", "PRI", "~18.03", -67.18, AMAN + "/amantaru", None),
    ("Amanyara", "aman", OUVERT, 2006, "Providenciales", "TCA", 21.8265, -72.3377, AMAN + "/resorts/amanyara", "amanyara@aman.com"),
    ("Janu Turks & Caicos", "janu", CHANTIER, 2030, "Providenciales", "TCA", "~21.84", -72.29, JANU + "/janu-turks-and-caicos/", "reservations@janu.com"),
    ("Amancaya", "aman", CHANTIER, None, "Exuma", "BHS", "~23.44", -75.82, AMAN + "/amancaya", None),
    ("Amanera", "aman", REOUVERTURE, 2015, "Río San Juan", "DOM", 19.6782, -70.0182, AMAN + "/resorts/amanera", "amanera.res@aman.com"),
    ("Amanvari", "aman", OUVERT, 2026, "Los Cabos", "MEX", 23.61055494754138, -109.60099733642303, AMAN + "/resorts/amanvari", "amanvari.res@aman.com"),
    # --- Europe ------------------------------------------------------------
    ("Aman Le Mélézin", "aman", OUVERT, 1992, "Courchevel", "FRA", 45.4129, 6.6362, AMAN + "/resorts/aman-le-melezin", "lemelezin@aman.com"),
    ("Aman Venice", "aman", OUVERT, 2013, "Venise", "ITA", 45.4368, 12.3320, AMAN + "/hotels/aman-venice", "amanvenice.res@aman.com"),
    ("Aman Rosa Alpina", "aman", OUVERT, 2020, "San Cassiano", "ITA", 46.5714, 11.9313, AMAN + "/resorts/aman-rosa-alpina", "rosaalpina.res@aman.com"),
    ("Aman Sveti Stefan", "aman", OUVERT, 2008, "Sveti Stefan", "MNE", 42.2558, 18.8913, AMAN + "/resorts/aman-sveti-stefan", "amansvetistefanres@aman.com"),
    ("Janu Montenegro", "janu", CHANTIER, None, "", "MNE", "~42.78", 19.26, JANU + "/destinations/", "reservations@janu.com"),
    ("Amanzoe", "aman", OUVERT, 2012, "Porto Heli", "GRC", 37.3701, 23.1168, AMAN + "/resorts/amanzoe", "amanzoe.res@aman.com"),
    ("Amanruya", "aman", OUVERT, 2011, "Bodrum", "TUR", 37.0979, 27.4444, AMAN + "/resorts/amanruya", "amanruya.res@aman.com"),
    # --- Afrique et Moyen-Orient -------------------------------------------
    ("Amanjena", "aman", OUVERT, 2000, "Marrakech", "MAR", 31.6091, -7.9332, AMAN + "/resorts/amanjena", "amanjena@aman.com"),
    ("Aman Karingani", "aman", CHANTIER, None, "Karingani", "MOZ", -24.2802, 32.1325, AMAN + "/resorts/aman-karingani", None),
    ("Amansamar", "aman", CHANTIER, None, "Wadi Safar", "SAU", "~24.73", 46.47, AMAN + "/resorts/amansamar", None),
    ("Aman Dubai", "aman", CHANTIER, None, "Dubaï", "ARE", "~25.2165", 55.2530, AMAN + "/aman-dubai", None),
    ("Janu Dubai", "janu", CHANTIER, 2029, "Dubaï", "ARE", "~25.2125", 55.2800, JANU + "/janu-dubai/", "reservations@janu.com"),
    ("Janu Al Marjan Island", "janu", CHANTIER, 2028, "Al Marjan Island", "ARE", 25.6811, 55.7433, JANU + "/janu-al-marjan-island/", "reservations@janu.com"),
    # --- Asie --------------------------------------------------------------
    ("Amanolu", "aman", CHANTIER, None, "Atoll de Vaavu", "MDV", "~3.43", 73.52, AMAN + "/resorts/amanolu", None),
    ("Aman-i-Khas", "aman", OUVERT, 2003, "Sawai Madhopur", "IND", 26.0637, 76.4412, AMAN + "/resorts/aman-i-khas", "aman-i-khasres@aman.com"),
    ("Amanbagh", "aman", OUVERT, 2005, "Alwar", "IND", 27.1689, 76.2946, AMAN + "/resorts/amanbagh", "amanbaghres@aman.com"),
    ("Amangalla", "aman", OUVERT, 2005, "Galle", "LKA", 6.0286, 80.2170, AMAN + "/resorts/amangalla", "amansrilankares@aman.com"),
    ("Amanwella", "aman", OUVERT, 2005, "Tangalle", "LKA", 6.0071, 80.7762, AMAN + "/resorts/amanwella", "amansrilankares@aman.com"),
    ("Amankora", "aman", OUVERT, 2004, "Thimphu", "BTN", 27.4786, 89.6120, AMAN + "/resorts/amankora", "amankorares@aman.com"),
    ("Amanpuri", "aman", OUVERT, 1988, "Phuket", "THA", 7.9846, 98.2762, AMAN + "/resorts/amanpuri", "amanpurires@aman.com"),
    ("Aman Nai Lert Bangkok", "aman", OUVERT, 2025, "Bangkok", "THA", 13.7463, 100.5470, AMAN + "/hotels/aman-nai-lert-bangkok", "anlb.res@aman.com"),
    ("Amansara", "aman", OUVERT, 2002, "Siem Reap", "KHM", 13.3614, 103.8672, AMAN + "/resorts/amansara", "amansarares@aman.com"),
    ("Amantaka", "aman", OUVERT, 2009, "Luang Prabang", "LAO", 19.8870, 102.1387, AMAN + "/resorts/amantaka", "amantakares@aman.com"),
    ("Amanoi", "aman", OUVERT, 2013, "Ninh Hải", "VNM", 11.7087, 109.1988, AMAN + "/resorts/amanoi", "amanoi.res@aman.com"),
    ("Aman Singapore", "aman", CHANTIER, None, "Singapour", "SGP", 1.2760, 103.8465, AMAN + "/resorts/aman-singapore", None),
    ("Amanjiwo", "aman", OUVERT, 1997, "Magelang", "IDN", -7.6318, 110.2021, AMAN + "/resorts/amanjiwo", "amanjiwo@aman.com"),
    ("Amandari", "aman", OUVERT, 1989, "Ubud", "IDN", -8.4886, 115.2447, AMAN + "/resorts/amandari", "amandari@aman.com"),
    ("Amankila", "aman", OUVERT, 1992, "Karangasem", "IDN", -8.5009, 115.5281, AMAN + "/resorts/amankila", "amankila@aman.com"),
    ("Aman Villas at Nusa Dua", "aman", OUVERT, 1992, "Nusa Dua", "IDN", -8.8052, 115.2233, AMAN + "/villas/aman-villas-at-nusa-dua", "indonesia.res@aman.com"),
    ("Amanwana", "aman", OUVERT, 1993, "Île de Moyo", "IDN", -8.2619, 117.4978, AMAN + "/resorts/amanwana", "indonesia.res@aman.com"),
    ("Amanpulo", "aman", OUVERT, 1993, "Pamalican", "PHL", 11.3558, 120.7292, AMAN + "/resorts/amanpulo", "amanpulores@aman.com"),
    ("Amandayan", "aman", OUVERT, 2015, "Lijiang", "CHN", 26.8774, 100.2307, AMAN + "/resorts/amandayan", "amandayan.res@aman.com"),
    ("Amanfayun", "aman", OUVERT, 2010, "Hangzhou", "CHN", 30.2363, 120.0974, AMAN + "/resorts/amanfayun", "amanfayun.res@aman.com"),
    ("Amanyangyun", "aman", OUVERT, 2017, "Shanghai", "CHN", 31.0375, 121.3574, AMAN + "/resorts/amanyangyun", "amanyangyun.res@aman.com"),
    ("Aman Seoul", "aman", CHANTIER, None, "Séoul", "KOR", "~37.5240", 127.0480, AMAN + "/aman-seoul", None),
    ("Aman Tokyo", "aman", OUVERT, 2014, "Tokyo", "JPN", 35.6856, 139.7654, AMAN + "/hotels/aman-tokyo", "amantokyo.res@aman.com"),
    ("Janu Tokyo", "janu", OUVERT, 2024, "Tokyo", "JPN", 35.6608, 139.7407, JANU + "/janu-tokyo/", "janutokyo.res@janu.com"),
    ("Aman Kyoto", "aman", OUVERT, 2019, "Kyoto", "JPN", 35.0501, 135.7301, AMAN + "/resorts/aman-kyoto", "amankyoto.res@aman.com"),
    ("Amanemu", "aman", OUVERT, 2016, "Shima", "JPN", 34.2944, 136.7966, AMAN + "/resorts/amanemu", "amanemu.res@aman.com"),
    ("Aman Niseko", "aman", CHANTIER, 2030, "Niseko", "JPN", "~42.8750", 140.6280, AMAN + "/resorts/aman-niseko", None),

    # === BELMOND (ajouté le 17/12/2026) ======================================
    # Liste, positions et e-mails : les pages de belmond.com/en/destinations.
    # Années : Wikipédia, quand l'article de l'hôtel la donne. Les trains et les
    # péniches de Belmond sont laissés de côté (on n'y dort pas comme à l'hôtel).
    # Milaroca et Katanchel ne sont pas encore sur belmond.com : annoncés par
    # Belmond (mediahub.belmond.com) pour 2027.
    ("Hotel Cipriani", "belmond", OUVERT, None, "Venise", "ITA", 45.427167, 12.34114, BELMOND + "/en/hotels/europe/italy/hotel-cipriani-venice", "reservations.cip@belmond.com"),
    ("Splendido", "belmond", OUVERT, 1902, "Portofino", "ITA", 44.305811, 9.21148, BELMOND + "/en/hotels/europe/italy/splendido-portofino", "reservations.spl@belmond.com"),
    ("Splendido Mare", "belmond", OUVERT, 1998, "Portofino", "ITA", 44.303349, 9.209142, BELMOND + "/en/hotels/europe/italy/splendido-mare-portofino", "reservations.spm@belmond.com"),
    ("Villa San Michele", "belmond", OUVERT, None, "Florence", "ITA", 43.8027142, 11.2984461, BELMOND + "/en/hotels/europe/italy/villa-san-michele-florence", "reservations.vsm@belmond.com"),
    ("Castello di Casole", "belmond", OUVERT, None, "Casole d’Elsa", "ITA", 43.324854, 11.084229, BELMOND + "/en/hotels/europe/italy/castello-di-casole-tuscany", "reservations.cdc@belmond.com"),
    ("Caruso", "belmond", OUVERT, 1893, "Ravello", "ITA", 40.651427, 14.612948, BELMOND + "/en/hotels/europe/italy/caruso-amalfi-coast", "reservations.car@belmond.com"),
    ("Villa Margherita", "belmond", OUVERT, None, "Ravello", "ITA", 40.651536, 14.612971, BELMOND + "/en/hotels/europe/italy/villa-margherita-amalfi-coast", "reservations.vmar@belmond.com"),
    ("Grand Hotel Timeo", "belmond", OUVERT, None, "Taormine", "ITA", 37.85265, 15.291335, BELMOND + "/en/hotels/europe/italy/grand-hotel-timeo-taormina", "reservations.ght@belmond.com"),
    ("Villa Sant’Andrea", "belmond", OUVERT, None, "Taormine", "ITA", 37.854352, 15.302774, BELMOND + "/en/hotels/europe/italy/villa-sant-andrea-taormina-mare", "reservations.vsa@belmond.com"),
    ("Romazzino", "belmond", OUVERT, None, "Costa Smeralda", "ITA", 41.099, 9.5637, BELMOND + "/en/hotels/europe/italy/romazzino-costa-smeralda", "reservations.rom@belmond.com"),
    ("La Residencia", "belmond", OUVERT, 1984, "Deià", "ESP", 39.749288, 2.649154, BELMOND + "/en/hotels/europe/spain/la-residencia-mallorca", "reservations.lrs@belmond.com"),
    ("Reid’s Palace", "belmond", OUVERT, 1891, "Funchal", "PRT", 32.640836, -16.924231, BELMOND + "/en/hotels/europe/portugal/reids-palace-madeira", "reservations.rds@belmond.com"),
    ("The Cadogan", "belmond", OUVERT, None, "Londres", "GBR", 51.497019, -0.159461, BELMOND + "/en/hotels/europe/uk/the-cadogan-london", "reservations.cad@belmond.com"),
    ("Le Manoir aux Quat’Saisons", "belmond", OUVERT, 1984, "Great Milton", "GBR", 51.716092, -1.09124, BELMOND + "/en/hotels/europe/uk/le-manoir-aux-quat-saisons-oxfordshire", "manoir.mqs@belmond.com"),
    ("La Samanna", "belmond", OUVERT, None, "Baie Longue", "MAF", 18.055964, -63.138659, BELMOND + "/en/hotels/north-america/caribbean/la-samanna-st-martin", "reservations.las@belmond.com"),
    ("Cap Juluca", "belmond", OUVERT, None, "Maundays Bay", "AIA", 18.166425, -63.141769, BELMOND + "/en/hotels/north-america/caribbean/cap-juluca-anguilla", "reservations.cap@belmond.com"),
    ("Maroma", "belmond", OUVERT, 1995, "Riviera Maya", "MEX", 20.740554, -86.965923, BELMOND + "/en/hotels/north-america/mexico/maroma-riviera-maya", "reservations.mar@belmond.com"),
    ("Casa de Sierra Nevada", "belmond", OUVERT, None, "San Miguel de Allende", "MEX", 20.912999588214745, -100.74243592040943, BELMOND + "/en/hotels/north-america/mexico/casa-de-sierra-nevada-san-miguel-de-allende", "reservations.csn@belmond.com"),
    ("Milaroca", "belmond", CHANTIER, 2027, "Riviera Nayarit", "MEX", "~21.02", -105.28, "https://mediahub.belmond.com/?p=18697", None),
    ("Katanchel", "belmond", CHANTIER, 2027, "Mérida", "MEX", "~21.027", -89.526, "https://www.hospitalitynet.org/announcement/41010413.html", None),
    ("Copacabana Palace", "belmond", OUVERT, 1923, "Rio de Janeiro", "BRA", -22.966877, -43.178995, BELMOND + "/en/hotels/south-america/brazil/copacabana-palace-rio-de-janeiro", "reservations.cop@belmond.com"),
    ("Hotel das Cataratas", "belmond", OUVERT, None, "Foz do Iguaçu", "BRA", -25.683893, -54.438679, BELMOND + "/en/hotels/south-america/brazil/hotel-das-cataratas-iguassu-falls", "reservations.cat@belmond.com"),
    ("Miraflores Park", "belmond", OUVERT, None, "Lima", "PER", -12.135146, -77.027493, BELMOND + "/en/hotels/south-america/peru/miraflores-park-lima", "perures.fits@belmond.com"),
    ("Monasterio", "belmond", OUVERT, 1995, "Cuzco", "PER", -13.510931, -71.976946, BELMOND + "/en/hotels/south-america/peru/monasterio-cusco", "concierge.mon@belmond.com"),
    ("Palacio Nazarenas", "belmond", OUVERT, 2012, "Cuzco", "PER", -13.514797, -71.976713, BELMOND + "/en/hotels/south-america/peru/palacio-nazarenas-cusco", "guestservice.naz@belmond.com"),
    ("Rio Sagrado", "belmond", OUVERT, 2009, "Vallée sacrée", "PER", -13.290215, -72.145005, BELMOND + "/en/hotels/south-america/peru/rio-sagrado-sacred-valley", "recepcion.rsg@belmond.com"),
    ("Sanctuary Lodge", "belmond", OUVERT, None, "Machu Picchu", "PER", -13.16602, -72.542983, BELMOND + "/en/hotels/south-america/peru/sanctuary-lodge-machu-picchu", "perures.fits@belmond.com"),
    ("Las Casitas", "belmond", OUVERT, None, "Canyon de Colca", "PER", -15.661144, -71.677297, BELMOND + "/en/hotels/south-america/peru/las-casitas-colca-canyon", "cdc.recepcion@belmond.com"),
    ("Mount Nelson", "belmond", OUVERT, 1899, "Le Cap", "ZAF", -33.93204, 18.411685, BELMOND + "/en/hotels/africa/south-africa/mount-nelson-cape-town", "reservations.mnh@belmond.com"),
    ("Savute Elephant Lodge", "belmond", OUVERT, None, "Parc national de Chobe", "BWA", -18.56996, 24.0549, BELMOND + "/en/lodges/africa/botswana/savute-elephant-lodge-chobe-national-park", "safaris@belmond.com"),
    ("Eagle Island Lodge", "belmond", OUVERT, None, "Delta de l’Okavango", "BWA", -19.54549, 23.04864, BELMOND + "/en/lodges/africa/botswana/eagle-island-lodge-okavango-delta", "safaris@belmond.com"),
    ("Jimbaran Puri", "belmond", OUVERT, None, "Jimbaran", "IDN", -8.771517, 115.168927, BELMOND + "/en/hotels/asia/indonesia/jimbaran-puri-bali", "info.jpb@belmond.com"),
]

# Les pays que data/pays.json ne connaît pas (territoires sans fond de carte à
# eux) : leur nom et leur drapeau, écrits ici.
PAYS_EN_PLUS = {
    "GGY": {"fr": "Guernesey", "en": "Guernsey", "d": "🇬🇧🇬🇬"},
    "BLM": {"fr": "Saint-Barthélemy", "en": "Saint Barthélemy", "d": "🇫🇷🇧🇱"},
    "TCA": {"fr": "Îles Turques-et-Caïques", "en": "Turks and Caicos Islands", "d": "🇬🇧🇹🇨"},
    "AIA": {"fr": "Anguilla", "en": "Anguilla", "d": "🇬🇧🇦🇮"},
    "MAF": {"fr": "Saint-Martin", "en": "Saint Martin", "d": "🇫🇷"},
    "VIR": {"fr": "Îles Vierges des États-Unis", "en": "United States Virgin Islands", "d": "🇺🇸🇻🇮"},
    "CYM": {"fr": "Îles Caïmans", "en": "Cayman Islands", "d": "🇬🇧🇰🇾"},
    "GLP": {"fr": "Guadeloupe", "en": "Guadeloupe", "d": "🇫🇷🇬🇵"},
    "MTQ": {"fr": "Martinique", "en": "Martinique", "d": "🇫🇷🇲🇶"},
    "PYF": {"fr": "Polynésie française", "en": "French Polynesia", "d": "🇫🇷🇵🇫"},
    "VGB": {"fr": "Îles Vierges britanniques", "en": "British Virgin Islands", "d": "🇬🇧🇻🇬"},
    "BMU": {"fr": "Bermudes", "en": "Bermuda", "d": "🇬🇧🇧🇲"},
}

# THE RITZ-CARLTON (ajouté le 17/12/2026) : ses 124 adresses, avec leur
# position et leur page, sont recopiées de la carte « Hotels & Resorts » de
# ritzcarlton.com dans scripts/hotels-ritz-carlton.json (Ritz-Carlton Reserve,
# la lodge de Wolgan Valley et le camp du Masai Mara compris ; les yachts et
# les résidences à vendre, non). Le site ne donne ni e-mail ni année
# d'ouverture, et n'annonce aucun hôtel en construction.
RITZ_CARLTON = os.path.join(RACINE, "scripts", "hotels-ritz-carlton.json")

# TAJ (ajouté le 17/12/2026) : ses 102 hôtels, avec position et e-mail, sont
# recopiés des fiches de tajhotels.com dans scripts/hotels-taj.json. Quelques
# positions fausses sur le site ont été corrigées avec OpenStreetMap
# (Andamans, Theog, Surajkund, Taj Samudra, Fateh Prakash, les deux hôtels de
# Londres) ; Gangtey reste approximatif. Années : Wikipédia, quand il les donne.
TAJ = os.path.join(RACINE, "scripts", "hotels-taj.json")

# SIX SENSES (IHG, ajouté le 17/12/2026) : 28 hôtels ouverts et 6 ouvertures
# annoncées (2027-2028), d'après sixsenses.com, avec l'e-mail de réservation de
# chaque hôtel. Positions OpenStreetMap ; pour AMAALA et les projets, position
# approchée. Les résidences privées seules sont laissées de côté.
SIX_SENSES = os.path.join(RACINE, "scripts", "hotels-six-senses.json")

# ROSEWOOD (ajouté le 17/12/2026) : 42 hôtels ouverts et 15 bientôt (ouverture ou
# réouverture), d'après la liste du site rosewoodhotels.com et sa page de contacts
# (e-mails). Les entrées cachées du site sont laissées de côté.
ROSEWOOD = os.path.join(RACINE, "scripts", "hotels-rosewood.json")

# SHANGRI-LA (ajouté le 17/12/2026) : 91 hôtels ouverts et 1 en construction
# (Songtei Kyoto), avec position et e-mail lus sur la fiche de chaque hôtel
# (shangri-la.com). Marque Shangri-La seulement : Traders, Kerry et JEN, ainsi
# que les appartements et résidences, sont laissés de côté.
SHANGRI_LA = os.path.join(RACINE, "scripts", "hotels-shangri-la.json")

# WALDORF ASTORIA (ajouté le 17/12/2026) : les 45 adresses de hilton.com, moins
# les Residences Costa Rica (au même endroit que l'hôtel). Positions lues sur la
# fiche de chaque hôtel. Pas d'e-mail (Hilton n'en publie pas) ni d'années (les
# dates données sont celles de l'entrée dans la marque).
WALDORF = os.path.join(RACINE, "scripts", "hotels-waldorf-astoria.json")

# MANDARIN ORIENTAL (ajouté le 17/12/2026) : les 53 hôtels du menu « Our Hotels &
# Resorts » de mandarinoriental.com (ouverts et annoncés), position et e-mail lus
# sur la fiche de chaque hôtel. Années de Wikipédia, seulement pour les hôtels
# ouverts directement sous la marque.
MANDARIN = os.path.join(RACINE, "scripts", "hotels-mandarin-oriental.json")

# CORINTHIA (ajouté le 17/12/2026) : 11 hôtels ouverts et 10 projets de
# corinthia.com. Le site ne donne pas de positions : OpenStreetMap pour les
# hôtels ouverts, positions approchées pour les projets.
CORINTHIA = os.path.join(RACINE, "scripts", "hotels-corinthia.json")

# OETKER HOTELS (ajouté le 17/12/2026) : les 12 hôtels de oetkerhotels.com,
# position (lien de carte) et e-mail lus sur la fiche de chaque hôtel.
OETKER = os.path.join(RACINE, "scripts", "hotels-oetker.json")

# CHEVAL BLANC (LVMH, ajouté le 17/12/2026) : 7 maisons de chevalblanc.com et le
# projet de Naïa Island à Dubaï (2029). Pas de page Wikipédia.
CHEVAL_BLANC = os.path.join(RACINE, "scripts", "hotels-cheval-blanc.json")

# THE LANGHAM (ajouté le 17/12/2026) : 14 The Langham et 4 Langham Place
# ouverts, 12 The Langham annoncés (langhamhotels.com). Cordis laissé de côté.
LANGHAM = os.path.join(RACINE, "scripts", "hotels-langham.json")

# THE PENINSULA (ajouté le 18/12/2026) : les 12 hôtels de peninsula.com.
PENINSULA = os.path.join(RACINE, "scripts", "hotels-peninsula.json")

# BVLGARI (ajouté le 18/12/2026) : 9 hôtels ouverts et 5 projets de bulgarihotels.com.
BVLGARI = os.path.join(RACINE, "scripts", "hotels-bvlgari.json")

# FAIRMONT (ajouté le 18/12/2026) : 94 hôtels de fairmont.com, sans les résidences.
FAIRMONT = os.path.join(RACINE, "scripts", "hotels-fairmont.json")

# AIRELLES (ajouté le 18/12/2026) : les 8 hôtels d'airelles.com (sans les villas privées).
AIRELLES = os.path.join(RACINE, "scripts", "hotels-airelles.json")

# RED CARNATION (ajouté le 18/12/2026) : les 14 hôtels de redcarnationhotels.com.
RED_CARNATION = os.path.join(RACINE, "scripts", "hotels-red-carnation.json")
# Regent (IHG) : 10 hôtels ouverts du site ihg.com/regent + projets de Wikipédia.
REGENT = os.path.join(RACINE, "scripts", "hotels-regent.json")
# Park Hyatt (Hyatt) : liste hyatt.com collée par Antonin (le site bloque les robots).
PARK_HYATT = os.path.join(RACINE, "scripts", "hotels-park-hyatt.json")
# St. Regis (Marriott) : fichier officiel marriott_properties_XR.
ST_REGIS = os.path.join(RACINE, "scripts", "hotels-st-regis.json")
# Hôtels Barrière : liste et fiches de hotelsbarriere.com.
BARRIERE = os.path.join(RACINE, "scripts", "hotels-barriere.json")
# JW Marriott (Marriott) : fichier officiel marriott_properties_JW.
JW_MARRIOTT = os.path.join(RACINE, "scripts", "hotels-jw-marriott.json")
# Kempinski : liste du site officiel kempinski.com/fr/destinations.
KEMPINSKI = os.path.join(RACINE, "scripts", "hotels-kempinski.json")
# Kimpton (IHG) : page Destinations + plan du site ihg.com + « Nouvelles ouvertures ».
KIMPTON = os.path.join(RACINE, "scripts", "hotels-kimpton.json")
# W Hotels (Marriott) : whotels.com/our-hotels + fichier officiel marriott_properties_WH.
W_HOTELS = os.path.join(RACINE, "scripts", "hotels-w.json")
# Conrad (Hilton) : hilton.com « Conrad Hotel Locations ».
CONRAD = os.path.join(RACINE, "scripts", "hotels-conrad.json")
# Dan Hotels : danhotels.com (positions OpenStreetMap, le site n'en donne pas).
DAN = os.path.join(RACINE, "scripts", "hotels-dan.json")
# Curio Collection (Hilton) : hilton.com « Curio Hotel Locations ».
CURIO = os.path.join(RACINE, "scripts", "hotels-curio.json")
# Holiday Inn (IHG) : plan du site IHG, fiche de chaque hôtel.
HOLIDAYINN = os.path.join(RACINE, "scripts", "hotels-holiday-inn.json")
# Banyan Tree : banyantree.com/hotels (positions dans la page).
BANYANTREE = os.path.join(RACINE, "scripts", "hotels-banyan-tree.json")
# Oberoi : oberoihotels.com/destinations (positions dans la page).
OBEROI = os.path.join(RACINE, "scripts", "hotels-oberoi.json")
# Rocco Forte : roccofortehotels.com (menu des hôtels et pages des hôtels).
ROCCOFORTE = os.path.join(RACINE, "scripts", "hotels-rocco-forte.json")
# B&B Hotels : carte du site hotel-bb.com (positions) et fiches des hôtels.
BBHOTELS = os.path.join(RACINE, "scripts", "hotels-bb.json")
# Holiday Inn Express : plan du site IHG (fiches en anglais).
HOLIDAYINNEXPRESS = os.path.join(RACINE, "scripts", "hotels-holiday-inn-express.json")
# Maybourne : maybourne.com/en/hotels et Wikipédia.
MAYBOURNE = os.path.join(RACINE, "scripts", "hotels-maybourne.json")
# The Pig : thepighotel.com/our-pigs.
THEPIG = os.path.join(RACINE, "scripts", "hotels-the-pig.json")
# Exclusive Collection : exclusive.co.uk/our-collection.
EXCLUSIVE = os.path.join(RACINE, "scripts", "hotels-exclusive.json")
# Iconic Hotels : iconichotelsresorts.com/the-collection (sans les « Partner Hotels »).
ICONIC = os.path.join(RACINE, "scripts", "hotels-iconic.json")
# Autograph Collection : fichier Marriott marriott_properties_AK.
AUTOGRAPH = os.path.join(RACINE, "scripts", "hotels-autograph.json")
# Sofitel : sofitel.accor.com (plan du site + fiche de chaque hôtel).
SOFITEL = os.path.join(RACINE, "scripts", "hotels-sofitel.json")
# Holiday Inn Club Vacations : holidayinnclub.com (resorts en multipropriété).
HOLIDAYINNCLUB = os.path.join(RACINE, "scripts", "hotels-holiday-inn-club.json")
# Grand Hyatt : liste hyatt.com collée par Antonin (20/12/2026).
GRANDHYATT = os.path.join(RACINE, "scripts", "hotels-grand-hyatt.json")
# ibis Styles : plan du site Accor (all.accor.com, fiches hôtels), 21/12/2026.
IBISSTYLES = os.path.join(RACINE, "scripts", "hotels-ibis-styles.json")
# ibis budget : plan du site Accor (all.accor.com, fiches hôtels), 21/12/2026.
IBISBUDGET = os.path.join(RACINE, "scripts", "hotels-ibis-budget.json")
# ibis : plan du site Accor (all.accor.com, fiches hôtels), 21/12/2026.
IBIS = os.path.join(RACINE, "scripts", "hotels-ibis.json")
# Le Méridien : fichier Marriott marriott_properties_MD (21/12/2026).
LEMERIDIEN = os.path.join(RACINE, "scripts", "hotels-le-meridien.json")
# Westin : fichier Marriott marriott_properties_WI (21/12/2026).
WESTIN = os.path.join(RACINE, "scripts", "hotels-westin.json")
# Hastings Hotels : hastingshotels.com/our-hotels (21/12/2026).
HASTINGS = os.path.join(RACINE, "scripts", "hotels-hastings.json")
# Wanda Reign : wandahotels.com (21/12/2026).
WANDAREIGN = os.path.join(RACINE, "scripts", "hotels-wanda-reign.json")
# Jumeirah : jumeirah.com/en/stay (21/12/2026).
JUMEIRAH = os.path.join(RACINE, "scripts", "hotels-jumeirah.json")
# hotelF1 : fiches all.accor.com (21/12/2026).
HOTELF1 = os.path.join(RACINE, "scripts", "hotels-hotelf1.json")
# NIHI : nihi.com (21/12/2026).
NIHI = os.path.join(RACINE, "scripts", "hotels-nihi.json")
# HILTON : hilton.com, fichier hotel-summary-extract.json (21/12/2026).
HILTON = os.path.join(RACINE, "scripts", "hotels-hilton.json")
# CANOPY by Hilton : même fichier hilton.com, code PY (22/12/2026).
CANOPY = os.path.join(RACINE, "scripts", "hotels-canopy.json")
# DOUBLETREE by Hilton : même fichier hilton.com, code DT (22/12/2026).
DOUBLETREE = os.path.join(RACINE, "scripts", "hotels-doubletree.json")
# MAMA SHELTER : fr.mamashelter.com (23/12/2026).
MAMA_SHELTER = os.path.join(RACINE, "scripts", "hotels-mama-shelter.json")
# THE HOXTON : thehoxton.com (23/12/2026).
HOXTON = os.path.join(RACINE, "scripts", "hotels-hoxton.json")
# SCANDIC : scandichotels.com (25/12/2026).
SCANDIC = os.path.join(RACINE, "scripts", "hotels-scandic.json")
# HOLIDAY INN - THE NIU (IHG et NOVUM Hospitality) : fiches ihg.com (26/12/2026).
HOLIDAYINNNIU = os.path.join(RACINE, "scripts", "hotels-holiday-inn-niu.json")
# FAENA : faena.com (27/12/2026).
FAENA = os.path.join(RACINE, "scripts", "hotels-faena.json")
# WARNER HOTELS : warnerhotels.co.uk (27/12/2026).
WARNER = os.path.join(RACINE, "scripts", "hotels-warner.json")
# VOCO (IHG) : fiches ihg.com (28/12/2026).
VOCO = os.path.join(RACINE, "scripts", "hotels-voco.json")
# MERCURE et GRAND MERCURE (Accor) : fiches all.accor.com (02/01/2027).
MERCURE = os.path.join(RACINE, "scripts", "hotels-mercure.json")
GRAND_MERCURE = os.path.join(RACINE, "scripts", "hotels-grand-mercure.json")
# NOVOTEL (Accor) : fiches all.accor.com (02/01/2027).
NOVOTEL = os.path.join(RACINE, "scripts", "hotels-novotel.json")
# LES 8 MARQUES DE LOTTE : lottehotel.com (23/12/2026), un fichier par marque.
LOTTE = [(m, os.path.join(RACINE, "scripts", "hotels-lotte-%s.json" % m))
         for m in ("signiel", "grandlotte", "lottehotel", "artvillas", "l7", "lottecity", "lotteresort", "breev")]
# HYATT REGENCY : liste hyatt.com collée par Antonin (22/12/2026).
HYATTREGENCY = os.path.join(RACINE, "scripts", "hotels-hyatt-regency.json")
BDHOTELS = os.path.join(RACINE, "scripts", "hotels-bd-hotels.json")
JKHOTELS = os.path.join(RACINE, "scripts", "hotels-jk-hotels.json")
NOBU = os.path.join(RACINE, "scripts", "hotels-nobu.json")

# HÔTELS INDÉPENDANTS (hors chaîne, ajoutés le 17/12/2026) : le Ritz Paris et le
# Ritz London (sans lien avec Ritz-Carlton), et le Summer Palace Hotel de Pékin
# (l'ancien Aman Summer Palace, sans site à lui : pas de bouton « site officiel »). Chacun a son logo (« l ») et ses
# propriétaires (« p ») ; sur la carte, ils sont rangés sous « Indépendant ».
INDEPENDANTS = os.path.join(RACINE, "scripts", "hotels-independants.json")

# Les marques dont la liste est dans un fichier à part.
# RAFFLES (ajouté le 17/12/2026) : 25 hôtels ouverts et 6 annoncés, d'après
# raffles.com, dans scripts/hotels-raffles.json. Le site ne donne pas de
# positions : elles viennent d'OpenStreetMap (approximatives quand l'hôtel
# n'y est pas). Années : le tableau de Wikipédia, ou l'année d'origine des
# hôtels historiques (Singapour 1887, Varsovie 1857…).
RAFFLES = os.path.join(RACINE, "scripts", "hotels-raffles.json")

# Les marques dont la liste est dans un fichier à part.
# CLUB MED (ajouté le 17/12/2026) : ses 60 villages, villas, chalets et
# lodge, avec leur position, tirés de la recherche de clubmed.fr (circuits et
# croisières laissés de côté), plus 2 villages en rénovation et 7 ouvertures
# annoncées (page « Nouveautés »). Ni e-mail ni année sur le site.
CLUB_MED = os.path.join(RACINE, "scripts", "hotels-club-med.json")

# Les marques dont la liste est dans un fichier à part.
# FOUR SEASONS (ajouté le 17/12/2026) : 142 hôtels ouverts, avec position
# (page « Getting here ») et e-mail (page « Contact ») lus sur fourseasons.com,
# et 21 ouvertures annoncées (« New openings »), placées à peu près. Laissés de
# côté : le bateau Four Seasons Explorer, la Residence Club de San Diego et les
# résidences privées seules. Pas d'année : ni le site ni Wikipédia n'en donnent.
FOUR_SEASONS = os.path.join(RACINE, "scripts", "hotels-four-seasons.json")

# DORCHESTER COLLECTION (ajouté le 17/12/2026) : 10 hôtels ouverts et 2 annoncés
# (The Alba à Dubaï, Tokyo), d'après dorchestercollection.com. Positions
# OpenStreetMap. Les résidences privées seules sont laissées de côté.
DORCHESTER = os.path.join(RACINE, "scripts", "hotels-dorchester.json")

# IMPERIAL HOTEL (ajouté le 17/12/2026) : Tokyo, Osaka, Kamikochi et Kyoto,
# d'après imperialhotel.co.jp. Les hôtels hawaïens « affiliés » sont laissés de côté.
IMPERIAL = os.path.join(RACINE, "scripts", "hotels-imperial.json")

# INTERCONTINENTAL (ajouté le 17/12/2026) : 222 hôtels ouverts et 4 « Ouverture
# prochaine », avec position et e-mail lus sur la fiche de chaque hôtel (ihg.com).
# Pas d'année : le site n'en donne pas. Laissés de côté : un Holiday Inn Express
# rangé par erreur dans la liste, et le Parisian Macao (marque « IC Alliance »).
INTERCONTINENTAL = os.path.join(RACINE, "scripts", "hotels-intercontinental.json")

# THE LUXURY COLLECTION (Marriott, ajouté le 17/12/2026) : 118 hôtels ouverts et 5
# ouvertures annoncées, d'après la liste officielle du site de la marque (fichier
# marriott_properties_LC). Année gardée seulement pour les hôtels récents : pour
# les anciens, Marriott donne la date d'entrée dans la marque (souvent 1994).
LUXURY_COLLECTION = os.path.join(RACINE, "scripts", "hotels-luxury-collection.json")

# Les marques dont la liste est dans un fichier à part.
LISTES = [("ritz", RITZ_CARLTON), ("taj", TAJ), ("raffles", RAFFLES), ("clubmed", CLUB_MED),
          ("fourseasons", FOUR_SEASONS), ("dorchester", DORCHESTER), ("imperial", IMPERIAL),
          ("intercontinental", INTERCONTINENTAL), ("luxurycollection", LUXURY_COLLECTION),
          ("sixsenses", SIX_SENSES), ("rosewood", ROSEWOOD), ("shangrila", SHANGRI_LA), ("waldorf", WALDORF), ("mandarin", MANDARIN), ("corinthia", CORINTHIA), ("oetker", OETKER), ("chevalblanc", CHEVAL_BLANC), ("langham", LANGHAM), ("peninsula", PENINSULA), ("bvlgari", BVLGARI), ("fairmont", FAIRMONT), ("airelles", AIRELLES), ("redcarnation", RED_CARNATION), ("regent", REGENT), ("parkhyatt", PARK_HYATT), ("stregis", ST_REGIS), ("barriere", BARRIERE), ("jwmarriott", JW_MARRIOTT), ("kempinski", KEMPINSKI), ("kimpton", KIMPTON), ("w", W_HOTELS), ("conrad", CONRAD), ("dan", DAN), ("curio", CURIO), ("holidayinn", HOLIDAYINN), ("banyantree", BANYANTREE), ("oberoi", OBEROI), ("roccoforte", ROCCOFORTE), ("bbhotels", BBHOTELS), ("holidayinnexpress", HOLIDAYINNEXPRESS), ("maybourne", MAYBOURNE), ("thepig", THEPIG), ("exclusive", EXCLUSIVE), ("iconic", ICONIC), ("autograph", AUTOGRAPH), ("sofitel", SOFITEL), ("holidayinnclub", HOLIDAYINNCLUB), ("grandhyatt", GRANDHYATT), ("ibisstyles", IBISSTYLES), ("ibisbudget", IBISBUDGET), ("ibis", IBIS), ("lemeridien", LEMERIDIEN), ("westin", WESTIN), ("hastings", HASTINGS), ("wandareign", WANDAREIGN), ("jumeirah", JUMEIRAH), ("hotelf1", HOTELF1), ("nihi", NIHI), ("hilton", HILTON), ("canopy", CANOPY), ("hyattregency", HYATTREGENCY), ("bdhotels", BDHOTELS), ("jkhotels", JKHOTELS), ("nobu", NOBU), ("doubletree", DOUBLETREE), ("mamashelter", MAMA_SHELTER), ("hoxton", HOXTON), *LOTTE, ("scandic", SCANDIC), ("holidayinnniu", HOLIDAYINNNIU), ("faena", FAENA), ("warner", WARNER), ("voco", VOCO), ("mercure", MERCURE), ("grandmercure", GRAND_MERCURE), ("novotel", NOVOTEL), ("independant", INDEPENDANTS)]

# Les villes de ritzcarlton.com (en anglais) qui s'écrivent autrement en
# français.
VILLES_FR_AMERIQUE = {"New Orleans", "Philadelphia", "St. Louis", "Montreal", "Quebec City"}


def ville_fr(ville, pays):
    """London (Ontario), Athens (Géorgie)… ne sont pas Londres et Athènes."""
    if pays in ("USA", "CAN") and ville not in VILLES_FR_AMERIQUE:
        return ville
    return VILLES_FR.get(ville, ville)


VILLES_FR = {
    "Leuven": "Louvain", "Mechelen": "Malines", "Ghent": "Gand", "Basel": "Bâle", "Bern": "Berne", "Valencia": "Valence", "Málaga": "Malaga", "Giza": "Gizeh", "Mohammedia": "Mohammédia", "Bishkek": "Bichkek", "Ha Long": "Hạ Long", "Phu Quoc": "Phú Quốc", "Salerno": "Salerne", "Sharm El Sheikh": "Charm el-Cheikh",
    "Koblenz": "Coblence", "Bologna": "Bologne", "Saarbrücken": "Sarrebruck", "Ismailia": "Ismaïlia", "Antwerp": "Anvers", "Ostend": "Ostende", "Bergamo": "Bergame", "Biel": "Bienne", "Chur": "Coire", "Kathmandu": "Katmandou", "Bukhara": "Boukhara", "Reggio Calabria": "Reggio de Calabre", "Reggio Emilia": "Reggio d’Émilie", "Haiphong": "Haïphong", "Brasília": "Brasilia", "Mysuru": "Mysore",
    "The Hague": "La Haye", "Kashgar": "Kachgar",
    "Aachen": "Aix-la-Chapelle", "Konstanz": "Constance", "Regensburg": "Ratisbonne",
    "Moscow": "Moscou", "Novosibirsk": "Novossibirsk", "Tyumen": "Tioumen", "Hanover": "Hanovre", "Cluj-Napoca": "Cluj-Napoca",
    "Sharjah": "Charjah", "Sonaisali Island": "Île Sonaisali", "Shymkent": "Chymkent", "St Paul's Bay": "San Pawl il-Baħar",
    "Algiers": "Alger", "Mainz": "Mayence", "Thessaloniki": "Thessalonique", "Dusseldorf": "Düsseldorf",
    "Edinburgh": "Édimbourg", "St Peter Port": "Saint-Pierre-Port",
    "Quebec City": "Québec", "Montreal": "Montréal", "Hamburg": "Hambourg", "Monte Carlo": "Monte-Carlo", "Tangier": "Tanger", "Kunshan": "Kunshan", "Ho Chi Minh City": "Hô Chi Minh-Ville", "Gaafu Alif Atoll": "Atoll Gaafu Alif", "Taif": "Taëf", "New Taipei": "Nouveau Taipei", "Dhaalu Atoll": "Atoll Dhaalu", "Tamuda Bay": "Baie de Tamuda", "Shaviyani Atoll": "Atoll Shaviyani", "Dresden": "Dresde", "Havana": "La Havane", "Dead Sea": "Mer Morte", "Masai Mara": "Masaï Mara", "Taormina": "Taormine", "North Ari Atoll": "Atoll Ari Nord", "Rangali Island": "Île Rangali", "Caesarea": "Césarée", "Tétouan": "Tétouan", "North Malé Atoll": "Atoll de Malé Nord", "Herceg Novi": "Herceg Novi", "Cappadocia": "Cappadoce", "Genoa": "Gênes", "Naples": "Naples", "Lindos": "Lindos", "Osa Peninsula": "Péninsule d'Osa", "Cologne": "Cologne", "Rethymno": "Réthymnon", "Galápagos": "Galápagos", "San Sebastián": "Saint-Sébastien", "Timișoara": "Timișoara", "Haifa": "Haïfa", "Grand Cayman": "Grand Caïman", "Manchester (Vermont)": "Manchester (Vermont)",
    "Cave Cay": "Cave Cay",
    "Haikou": "Haikou", "Foshan": "Foshan", "Jinan": "Jinan",
    "Flamands": "Flamands", "Noonu Atoll": "Atoll Noonu",
    "Attard": "Attard", "St Julian's": "Saint-Julian's", "Saint Petersburg": "Saint-Pétersbourg", "Tripoli": "Tripoli", "Diriyah": "Diriyah", "Kaafu Atoll": "Atoll Kaafu", "Brussels": "Bruxelles",
    "Aswan": "Assouan", "Lucerne": "Lucerne", "Mallorca": "Majorque", "Desaru": "Desaru",
    "Platte Island": "Île Platte", "Jerusalem": "Jérusalem", "Puerto Morelos": "Puerto Morelos",
    "Ulaanbaatar": "Oulan-Bator", "Addu Atoll": "Atoll d'Addu", "Yanuca Island": "Île Yanuca", "Taipei": "Taipei",
    "Shura Island": "Île Shura", "Haa Alif Atoll": "Atoll Haa Alif",
    "Malolo Island": "Île Malolo", "Félicité Island": "Île Félicité", "Lhaviyani Atoll": "Atoll Lhaviyani", "Laamu Atoll": "Atoll Laamu", "Ko Samui": "Koh Samui", "Ko Yao Noi": "Koh Yao Noi", "Con Dao": "Côn Đảo",
    "Krakow": "Cracovie", "Corfu": "Corfou", "Cusco": "Cuzco", "Tbilisi": "Tbilissi", "Yerevan": "Erevan", "Addis Ababa": "Addis-Abeba", "Santorini": "Santorin", "Salzburg": "Salzbourg", "Zakynthos": "Zante", "Chania": "La Canée", "Palma de Mallorca": "Palma de Majorque", "San Sebastian": "Saint-Sébastien",
    "Beijing": "Pékin", "Cairo": "Le Caire", "Geneva": "Genève", "Vienna": "Vienne",
    "Mexico City": "Mexico", "Singapore": "Singapour", "Dubai": "Dubaï",
    "Abu Dhabi": "Abou Dabi", "Riyadh": "Riyad", "Jeddah": "Djeddah", "Baku": "Bakou",
    "Barcelona": "Barcelone", "Macau": "Macao", "Philadelphia": "Philadelphie",
    "New Orleans": "La Nouvelle-Orléans", "St. Louis": "Saint-Louis",
    "Red Sea": "Mer Rouge", "Male": "Malé", "Xi'an": "Xi’an", "Tenerife": "Tenerife",
    "St. Thomas": "Saint-Thomas", "Bengaluru": "Bangalore", "Muscat": "Mascate",
    "Sydney": "Sydney", "Nago City": "Nago",
    "London": "Londres", "Cape Town": "Le Cap", "Frankfurt": "Francfort",
    "New Delhi": "New Delhi", "Greater Kruger": "Grand Kruger",
    "Chitwan National Park": "Parc national de Chitwan",
    "Pench National Park": "Parc national de Pench",
    "Kanha National Park": "Parc national de Kanha",
    "Panna National Park": "Parc national de Panna",
    "Jim Corbett National Park": "Parc national Jim Corbett",
    "Warsaw": "Varsovie", "Mecca": "La Mecque", "Lake Como": "Lac de Côme",
    "Siem Reap": "Siem Reap", "Phnom Penh": "Phnom Penh", "East Cape": "East Cape",
    "Marrakesh": "Marrakech", "Euboea": "Eubée", "North Malé Atoll": "Atoll de Malé Nord",
    "St. Moritz": "Saint-Moritz", "Sainte-Anne Island": "Île Sainte-Anne", "Oman": "Oman",
    "Bucharest": "Bucarest", "Edinburgh": "Édimbourg", "Guatemala City": "Guatemala", "Panama City": "Panama", "Beirut": "Beyrouth", "Fujairah": "Fujaïrah", "Tashkent": "Tachkent", "Hanoi": "Hanoï", "Da Nang": "Đà Nẵng", "Raa Atoll": "Atoll Raa", "Ras Al Khaimah": "Ras el Khaïmah", "Lhasa": "Lhassa",
    "Palermo": "Palerme", "Copenhagen": "Copenhague", "Gothenburg": "Göteborg", "Freiburg im Breisgau": "Fribourg-en-Brisgau",
    "Florence": "Florence", "Milan": "Milan", "Venice": "Venise", "Prague": "Prague",
    "Lisbon": "Lisbonne", "Seville": "Séville", "Alexandria": "Alexandrie", "Medina": "Médine",
    "Kuwait City": "Koweït", "Athens": "Athènes", "Baa Atoll": "Atoll Baa",
    "Desroches Island": "Île Desroches", "Papagayo Peninsula": "Péninsule de Papagayo",
    "Bogotá": "Bogota", "Cartagena": "Carthagène", "Hoi An": "Hội An", "Seoul": "Séoul",
    "Teton Village": "Teton Village", "Puglia": "Pouilles", "Zanzibar": "Zanzibar",
}

# Les noms de villes écrits à la française dans la liste ci-dessus, et leur
# forme anglaise.
VILLES_EN = {
    "Venise": "Venice", "Dubaï": "Dubai", "Singapour": "Singapore",
    "Séoul": "Seoul", "Atoll de Vaavu": "Vaavu Atoll", "Île de Moyo": "Moyo Island",
    "Marrakech": "Marrakesh", "Taormine": "Taormina", "Londres": "London",
    "Cuzco": "Cusco", "Vallée sacrée": "Sacred Valley", "Canyon de Colca": "Colca Canyon",
    "Le Cap": "Cape Town", "Parc national de Chobe": "Chobe National Park",
    "Delta de l’Okavango": "Okavango Delta", "Baie Longue": "Baie Longue",
}


def creneau(nom):
    """« Aman Le Mélézin » -> « aman-le-melezin » (l'identifiant de l'hôtel)."""
    import unicodedata
    s = unicodedata.normalize("NFD", nom).encode("ascii", "ignore").decode().lower()
    return "-".join("".join(c if c.isalnum() else " " for c in s).split())


def main():
    hotels = []
    for nom, marque, etat, annee, ville, iso, lat, lon, lien, mail in HOTELS:
        approx = isinstance(lat, str)
        h = {
            "id": creneau(nom),
            "n": nom,
            "m": marque,
            "e": etat,
            "v": {"fr": ville, "en": VILLES_EN.get(ville, ville)} if ville else None,
            "iso": iso,
            "lat": float(str(lat).lstrip("~")),
            "lon": lon,
            "url": lien,
        }
        if annee:
            h["a"] = annee
        if mail:
            h["mail"] = mail
        if approx:
            h["approx"] = True
        hotels.append(h)

    for marque, fichier in LISTES:
        with open(fichier, encoding="utf-8") as f:
            for r in json.load(f)["hotels"]:
                h = {
                    "id": r.get("id") or creneau(r["n"]),  # « id » : deux hôtels du même nom
                    "n": r["n"],
                    "m": marque,
                    "e": r.get("e", OUVERT),
                    "v": {"fr": ville_fr(r["ville"], r["pays"]), "en": r["ville"]} if r["ville"] else None,
                    "iso": r["pays"],
                    "lat": r["lat"],
                    "lon": r["lon"],
                    "url": r.get("url"),
                }
                for k in ("a", "mail", "approx", "l", "p", "cat"):
                    if r.get(k):
                        h[k] = r[k]
                hotels.append(h)

    # Les labels (The Leading Hotels of the World…) : scripts/labels.json donne,
    # pour chaque label, la liste des identifiants d'hôtels qui l'ont.
    with open(os.path.join(RACINE, "scripts", "labels.json"), encoding="utf-8") as f:
        labels = json.load(f)
    parid = {h["id"]: h for h in hotels}
    for label, d in labels.items():
        for i in d["ids"]:
            if i not in parid:
                raise SystemExit("label %s : hôtel inconnu %s" % (label, i))
            parid[i].setdefault("lab", []).append(label)

    ids = [h["id"] for h in hotels]
    doublons = sorted(set(i for i in ids if ids.count(i) > 1))
    if doublons:
        raise SystemExit("identifiants en double : %s" % doublons)

    os.makedirs(os.path.dirname(SORTIE), exist_ok=True)
    with open(SORTIE, "w", encoding="utf-8") as f:
        json.dump({"maj": "2026-12-17", "pays": PAYS_EN_PLUS, "hotels": hotels},
                  f, ensure_ascii=False, separators=(",", ":"))
    n = {e: sum(1 for h in hotels if h["e"] == e) for e in (OUVERT, REOUVERTURE, CHANTIER)}
    print("%d hôtels : %d ouverts, %d en réouverture, %d en construction -> %s"
          % (len(hotels), n[OUVERT], n[REOUVERTURE], n[CHANTIER],
             os.path.relpath(SORTIE, RACINE)))


if __name__ == "__main__":
    main()
