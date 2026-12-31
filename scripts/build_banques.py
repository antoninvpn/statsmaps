#!/usr/bin/env python3
"""
LA CARTE DES BANQUES (rubrique Économie)
========================================

Demande d'Antonin (31/12/2026) : sur le modèle de la carte des raffineries,
chaque banque à l'adresse de son siège, avec son logo et ses propriétaires.

Ce script écrit le fichier que la carte lit : data/banques/banques.json.

POUR AJOUTER UNE BANQUE : un bloc dans BANQUES, son logo dans
data/banques/logos/<id>.svg (ou .png), puis relancer ce script et
build_pages.py. Sans logo, le nom est écrit sur la tuile.

  n .......... le nom courant ; o = le nom officiel complet
  qui ........ [code du propriétaire, part en %], ou [code, part, 1] quand la
               part est approximative (« environ »). On met les actionnaires
               qui ont 5 % ou plus.
  quand ...... la date de ces parts
  etat ....... e = à un État (plus de la moitié) ; m = en partie ; p = privée
  approx ..... True si le point n'est pas exactement sur l'immeuble

SOURCES (relevé du 31/12/2026)
  Sièges : sites et annonces officielles des banques. Positions : OpenStreetMap.
  Parts : DNB et Nordea (leurs sites) ; CriteriaCaixa (comptes de juin 2026) et
  rapport de gouvernance 2025 pour CaixaBank ; registre de la CNMV pour BBVA ;
  annonce officielle de BlackRock pour Danske Bank et de State Street pour
  Macquarie ; Investing.com et Market Index pour les autres banques
  australiennes et Santander ; Wikipédia pour Optima (8,9 %, sans date) ;
  sites danois pour la part d'A.P. Møller dans Danske Bank (environ 21 %).
  Erste : rapport financier 2025 (fondation : 6 % en direct + 12,59 % par une
  filiale). Banques russes, sans aucun site russe : registre mondial GLEIF
  (noms, adresses), Wikipédia (Sberbank), IntelliNews (VTB, 25/12/2026),
  Reuters (T-Technologies), Financial Times de février 2025 (Alfa-Bank).
  UBS : rapport annuel 2024 (chiffres de fin 2024). Raiffeisen : rapport 2025.
  Banco do Brasil : comptes du 30/06/2026 (2 865 417 084 actions sur
  5 730 834 040). Itaú : formulaire de référence, tableau du 19/05/2026.
  Bradesco : page « Ownership structure » de la banque, 30/09/2026.
  Intesa Sanpaolo : page « Shareholder base » de la banque, 15/10/2026.
  JPMorgan Chase, Goldman Sachs, Wells Fargo : documents d'assemblée 2026.
  First Abu Dhabi Bank : page « Share profile » de la banque. QNB : fin 2024.
  State Bank of India : Wikipédia (État), Tickertape (LIC), septembre 2026.
  Logos : Wikipédia et Wikimedia Commons ; sites officiels pour Optima et PrivatBank.

À SURVEILLER : vente possible d'une part de PrivatBank (7 % aux citoyens, ou
entrée en bourse), annoncée mais pas faite au 31/12/2026.
"""

import json
import os

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOSSIER = os.path.join(RACINE, "data", "banques")

SYDNEY = {"fr": "Sydney", "en": "Sydney"}
MELBOURNE = {"fr": "Melbourne", "en": "Melbourne"}
MOSCOU = {"fr": "Moscou", "en": "Moscow"}

# n = le nom ; d = le drapeau ; p = à qui il appartient lui-même.
PROPRIETAIRES = {
    "statestreet": {"n": "State Street", "d": "🇺🇸"},
    "blackrock": {"n": "BlackRock", "d": "🇺🇸"},
    "vanguard": {"n": "Vanguard", "d": "🇺🇸"},
    "norvege": {"n": {"fr": "État norvégien", "en": "Norwegian state"}, "d": "🇳🇴"},
    "fondationdnb": {"n": {"fr": "Fondation Sparebankstiftelsen DNB",
                           "en": "DNB Savings Bank Foundation"}, "d": "🇳🇴"},
    "folketrygdfondet": {"n": "Folketrygdfondet", "d": "🇳🇴",
                         "p": [["🇳🇴", {"fr": "État norvégien", "en": "Norwegian state"}]]},
    "apmoller": {"n": "A.P. Møller Holding", "d": "🇩🇰",
                 "p": [["🇩🇰", {"fr": "fondation A.P. Møller", "en": "A.P. Møller Foundation"}]]},
    "criteria": {"n": "CriteriaCaixa", "d": "🇪🇸",
                 "p": [["🇪🇸", {"fr": "fondation « la Caixa »", "en": "“la Caixa” Foundation"}]]},
    "frob": {"n": "FROB", "d": "🇪🇸",
             "p": [["🇪🇸", {"fr": "État espagnol", "en": "Spanish state"}]]},
    "ireon": {"n": "Ireon Investments", "d": "🇨🇾",
              "p": [["🇬🇷", "Motor Oil Hellas"]]},
    "raiffeisenbanken": {"n": {"fr": "Les 212 banques Raiffeisen locales", "en": "The 212 local Raiffeisen banks"}, "d": "🇨🇭"},
    "bresil": {"n": {"fr": "État brésilien", "en": "Brazilian state"}, "d": "🇧🇷"},
    "iupar": {"n": "IUPAR", "d": "🇧🇷",
              "p": [["🇧🇷", {"fr": "Itaúsa et la famille Moreira Salles", "en": "Itaúsa and the Moreira Salles family"}]]},
    "itausa": {"n": "Itaúsa", "d": "🇧🇷",
               "p": [["🇧🇷", {"fr": "familles Setubal et Villela", "en": "Setubal and Villela families"}]]},
    "cidadededeus": {"n": "Cidade de Deus Participações", "d": "🇧🇷"},
    "fundacaobradesco": {"n": {"fr": "Fondation Bradesco", "en": "Bradesco Foundation"}, "d": "🇧🇷"},
    "ncf": {"n": "NCF Participações", "d": "🇧🇷"},
    "sanpaolo": {"n": {"fr": "Fondation Compagnia di San Paolo", "en": "Compagnia di San Paolo Foundation"}, "d": "🇮🇹"},
    "cariplo": {"n": {"fr": "Fondation Cariplo", "en": "Cariplo Foundation"}, "d": "🇮🇹"},
    "fidelity": {"n": "Fidelity", "d": "🇺🇸"},
    "mubadala": {"n": "Mubadala", "d": "🇦🇪",
                 "p": [["🇦🇪", {"fr": "État d’Abou Dabi", "en": "Abu Dhabi state"}]]},
    "nahyane": {"n": {"fr": "Famille régnante d’Abou Dabi", "en": "Abu Dhabi ruling family"}, "d": "🇦🇪"},
    "qia": {"n": "Qatar Investment Authority", "d": "🇶🇦",
            "p": [["🇶🇦", {"fr": "État du Qatar", "en": "State of Qatar"}]]},
    "inde": {"n": {"fr": "État indien", "en": "Indian state"}, "d": "🇮🇳"},
    "lic": {"n": "LIC", "d": "🇮🇳",
            "p": [["🇮🇳", {"fr": "assureur de l’État indien", "en": "Indian state insurer"}]]},
    "erstestiftung": {"n": {"fr": "Fondation ERSTE", "en": "ERSTE Foundation"}, "d": "🇦🇹"},
    "russie": {"n": {"fr": "État russe", "en": "Russian state"}, "d": "🇷🇺"},
    "ttechnologies": {"n": "T-Technologies", "d": "🇷🇺",
                      "p": [["🇷🇺", {"fr": "Interros, de Vladimir Potanine, environ 41\u00a0%",
                                    "en": "Interros, owned by Vladimir Potanin, about 41%"}]]},
    "kosogov": {"n": {"fr": "Andreï Kossogov", "en": "Andrei Kosogov"}, "d": "🇷🇺"},
    "ukraine": {"n": {"fr": "État ukrainien", "en": "Ukrainian state"}, "d": "🇺🇦"},
}

BANQUES = [
    {"id": "commbank", "n": "Commonwealth Bank", "o": "Commonwealth Bank of Australia",
     "iso": "AUS", "v": SYDNEY, "adresse": "11 Harbour Street",
     "lat": -33.87528, "lon": 151.20295, "etat": "p", "bourse": "Sydney",
     "qui": [["statestreet", 7.1, 1], ["blackrock", 6.4, 1], ["vanguard", 6, 1]],
     "quand": "2026-08", "url": "https://www.commbank.com.au/"},

    {"id": "westpac", "n": "Westpac", "o": "Westpac Banking Corporation",
     "iso": "AUS", "v": SYDNEY, "adresse": "275 Kent Street",
     "lat": -33.86592, "lon": 151.20406, "etat": "p", "bourse": "Sydney",
     "qui": [["statestreet", 7.8, 1], ["blackrock", 6.5, 1]],
     "quand": "2026-09", "url": "https://www.westpac.com.au/"},

    {"id": "macquarie", "n": "Macquarie", "o": "Macquarie Group Limited",
     "iso": "AUS", "v": SYDNEY, "adresse": "1 Elizabeth Street",
     "lat": -33.86671, "lon": 151.21031, "etat": "p", "bourse": "Sydney",
     "qui": [["statestreet", 8.5], ["blackrock", 6.2, 1]],
     "quand": "2026-11", "url": "https://www.macquarie.com/"},

    # Depuis 2023, ANZ Group Holdings est la société de tête du groupe.
    {"id": "anz", "n": "ANZ", "o": "ANZ Group Holdings Limited",
     "iso": "AUS", "v": MELBOURNE, "adresse": "833 Collins Street, Docklands",
     "lat": -37.82209, "lon": 144.94562, "etat": "p", "bourse": "Sydney",
     "qui": [["statestreet", 7.3, 1], ["blackrock", 5.8, 1]], "quand": "2025-10",
     "note": {"fr": "ANZ Group Holdings est la société de tête. Sa banque s’appelle Australia and New Zealand Banking Group Limited.",
              "en": "ANZ Group Holdings is the parent company. Its bank is called Australia and New Zealand Banking Group Limited."},
     "url": "https://www.anz.com/"},

    {"id": "nab", "n": "NAB", "o": "National Australia Bank Limited",
     "iso": "AUS", "v": MELBOURNE, "adresse": "395 Bourke Street",
     "lat": -37.81470, "lon": 144.96224, "etat": "p", "bourse": "Sydney",
     "qui": [["statestreet", 7.8, 1], ["blackrock", 5.7, 1]],
     "quand": "2026-11", "url": "https://www.nab.com.au/"},

    {"id": "nordea", "n": "Nordea", "o": "Nordea Bank Abp",
     "iso": "FIN", "v": {"fr": "Helsinki", "en": "Helsinki"}, "adresse": "Satamaradankatu 5",
     "lat": 60.19053, "lon": 24.95448, "etat": "p", "bourse": "Helsinki, Stockholm, Copenhague/Helsinki, Stockholm, Copenhagen",
     "qui": [["blackrock", 6]], "quand": "2026-11", "url": "https://www.nordea.com/"},

    {"id": "dnb", "n": "DNB", "o": "DNB Bank ASA",
     "iso": "NOR", "v": {"fr": "Oslo", "en": "Oslo"}, "adresse": "Dronning Eufemias gate 30",
     "lat": 59.90759, "lon": 10.76007, "etat": "m", "bourse": "Oslo",
     "qui": [["norvege", 34.4], ["fondationdnb", 9.1], ["folketrygdfondet", 5.7]],
     "quand": "2026-09", "url": "https://www.dnb.no/"},

    {"id": "danske", "n": "Danske Bank", "o": "Danske Bank A/S",
     "iso": "DNK", "v": {"fr": "Copenhague", "en": "Copenhagen"}, "adresse": "Bernstorffsgade 40",
     "lat": 55.66953, "lon": 12.56975, "etat": "p", "bourse": "Copenhague/Copenhagen",
     "qui": [["apmoller", 21, 1], ["blackrock", 5.3]],
     "quand": "2026-07", "url": "https://danskebank.com/"},

    {"id": "caixabank", "n": "CaixaBank", "o": "CaixaBank, S.A.",
     "iso": "ESP", "v": {"fr": "Valence", "en": "Valencia"}, "adresse": "Calle Pintor Sorolla 2-4",
     "lat": 39.47097, "lon": -0.37282, "etat": "m", "bourse": "Madrid",
     "qui": [["criteria", 31], ["frob", 18.1]],
     "quand": "2026-06", "url": "https://www.caixabank.com/"},

    {"id": "bbva", "n": "BBVA", "o": "Banco Bilbao Vizcaya Argentaria, S.A.",
     "iso": "ESP", "v": {"fr": "Bilbao", "en": "Bilbao"}, "adresse": "Plaza de San Nicolás 4",
     "lat": 43.25983, "lon": -2.92243, "etat": "p", "bourse": "Madrid",
     "qui": [["blackrock", 7.2]], "quand": "2025-07",
     "note": {"fr": "Siège officiel. La direction travaille à Madrid.",
              "en": "Registered office. The management works in Madrid."},
     "url": "https://www.bbva.com/"},

    {"id": "santander", "n": "Santander", "o": "Banco Santander, S.A.",
     "iso": "ESP", "v": {"fr": "Santander", "en": "Santander"}, "adresse": "Paseo de Pereda 9-12",
     "lat": 43.46207, "lon": -3.80345, "etat": "p", "bourse": "Madrid",
     "qui": [["blackrock", 7.1, 1]], "quand": "2026-06",
     "note": {"fr": "Siège officiel. La direction travaille à Boadilla del Monte, près de Madrid.",
              "en": "Registered office. The management works in Boadilla del Monte, near Madrid."},
     "url": "https://www.santander.com/"},

    {"id": "optima", "n": "Optima bank", "o": "Optima bank S.A.",
     "iso": "GRC", "v": {"fr": "Maroússi (Athènes)", "en": "Marousi (Athens)"},
     "adresse": "Aigialeias 32 & Paradissou",
     "lat": 38.03635, "lon": 23.80061, "etat": "p", "bourse": "Athènes/Athens",
     "qui": [["ireon", 8.9, 1]], "url": "https://www.optimabank.gr/"},

    # Placée là où la banque travaille, à Dnipro, et non à son adresse officielle
    # de Kyiv (décision d'Antonin, 31/12/2026).
    {"id": "privatbank", "n": "PrivatBank", "o": "JSC CB “PrivatBank” (АТ КБ «ПриватБанк»)",
     "iso": "UKR", "v": {"fr": "Dnipro", "en": "Dnipro"}, "adresse": "30 Naberezhna Peremohy Street",
     "lat": 48.44799, "lon": 35.07383, "etat": "e",
     "qui": [["ukraine", 100]],
     "note": {"fr": "Adresse officielle à Kyiv depuis 2017 : 1D Hrushevskoho Street. La banque a été nationalisée en décembre 2016.",
              "en": "Registered address in Kyiv since 2017: 1D Hrushevskoho Street. The bank was nationalised in December 2016."},
     "url": "https://privatbank.ua/"},

    # Erste Group Bank AG est la société de tête ; Erste Bank, sa banque autrichienne.
    {"id": "erste", "n": "Erste Bank", "o": "Erste Group Bank AG",
     "iso": "AUT", "v": {"fr": "Vienne", "en": "Vienna"}, "adresse": "Am Belvedere 1",
     "lat": 48.18704, "lon": 16.3812, "etat": "p", "bourse": "Vienne, Prague, Bucarest/Vienna, Prague, Bucharest",
     "qui": [["erstestiftung", 18.6], ["blackrock", 5.4, 1]], "quand": "2025-12",
     "note": {"fr": "Erste Group Bank est la société de tête. Sa banque en Autriche s’appelle Erste Bank der oesterreichischen Sparkassen AG.",
              "en": "Erste Group Bank is the parent company. Its bank in Austria is called Erste Bank der oesterreichischen Sparkassen AG."},
     "url": "https://www.erstegroup.com/"},

    {"id": "sberbank", "n": "Sberbank", "o": "Sberbank of Russia (ПАО Сбербанк)",
     "iso": "RUS", "v": MOSCOU, "adresse": "19 Vavilova Street",
     "lat": 55.69994, "lon": 37.5802, "etat": "e", "bourse": "Moscou/Moscow",
     "qui": [["russie", 50]], "quand": "2026-08",
     "note": {"fr": "L’État a 50 % des actions plus une, donc la majorité, par son Fonds national de richesse.",
              "en": "The state owns 50% of the shares plus one, a majority, through its National Wealth Fund."},
     "url": "https://www.sberbank.ru/"},

    {"id": "vtb", "n": "VTB", "o": "VTB Bank (Банк ВТБ, ПАО)",
     "iso": "RUS", "v": {"fr": "Saint-Pétersbourg", "en": "Saint Petersburg"}, "adresse": "11 Degtyarny Lane",
     "lat": 59.93933, "lon": 30.38509, "etat": "e", "bourse": "Moscou/Moscow",
     "qui": [["russie", 55.8]], "quand": "2026-12",
     "note": {"fr": "Siège officiel. La direction travaille à Moscou.",
              "en": "Registered office. The management works in Moscow."},
     "url": "https://www.vtb.ru/"},

    {"id": "tbank", "n": "T-Bank", "o": "TBank JSC (АО «ТБанк»)",
     "iso": "RUS", "v": MOSCOU, "adresse": "38A 2nd Khutorskaya Street",
     "lat": 55.80505, "lon": 37.56801, "etat": "p",
     "qui": [["ttechnologies"]],
     "note": {"fr": "Anciennement Tinkoff Bank, jusqu’en 2024. C’est sa société mère, T-Technologies, qui est cotée, à Moscou.",
              "en": "Formerly Tinkoff Bank, until 2024. Its parent company, T-Technologies, is the one listed, in Moscow."},
     "url": "https://www.tbank.ru/"},

    # Part exacte non confirmée : environ 41 % en 2022, puis les 45 % rachetés.
    {"id": "alfabank", "n": "Alfa-Bank", "o": "Alfa-Bank JSC (АО «Альфа-Банк»)",
     "iso": "RUS", "v": MOSCOU, "adresse": "27 Kalanchyovskaya Street",
     "lat": 55.7749, "lon": 37.64976, "etat": "p",
     "qui": [["kosogov"]],
     "note": {"fr": "Selon le Financial Times, Mikhaïl Fridman et Piotr Aven lui ont vendu leurs 45 %. Sa part exacte n’est pas confirmée.",
              "en": "According to the Financial Times, Mikhail Fridman and Petr Aven sold him their 45%. His exact stake is not confirmed."},
     "url": "https://alfabank.ru/"},

    {"id": "ubs", "n": "UBS", "o": "UBS Group AG",
     "iso": "CHE", "v": {"fr": "Zurich", "en": "Zurich"}, "adresse": "Bahnhofstrasse 45",
     "lat": 47.37194, "lon": 8.53822, "etat": "p", "bourse": "Zurich, New York/Zurich, New York",
     "qui": [["blackrock", 5, 1], ["norvege", 5, 1]], "quand": "2024-12",
     "note": {"fr": "La banque a aussi un siège à Bâle. Elle a racheté sa rivale Credit Suisse en 2023.",
              "en": "The bank also has a head office in Basel. It took over its rival Credit Suisse in 2023."},
     "url": "https://www.ubs.com/"},

    # À ne pas confondre avec Raiffeisen Bank International (Autriche).
    {"id": "raiffeisen", "n": "Raiffeisen", "o": "Raiffeisen Schweiz Genossenschaft",
     "iso": "CHE", "v": {"fr": "Saint-Gall", "en": "St. Gallen"}, "adresse": "Raiffeisenplatz 4",
     "lat": 47.42172, "lon": 9.37311, "etat": "p",
     "qui": [["raiffeisenbanken", 100]],
     "note": {"fr": "C’est une coopérative : les banques locales appartiennent à leurs plus de 2 millions de sociétaires. Sans lien avec la Raiffeisen autrichienne.",
              "en": "It is a cooperative: the local banks belong to their more than 2 million members. Not linked to Austria’s Raiffeisen."},
     "url": "https://www.raiffeisen.ch/"},

    {"id": "bancodobrasil", "n": "Banco do Brasil", "o": "Banco do Brasil S.A.",
     "iso": "BRA", "v": {"fr": "Brasilia", "en": "Brasília"}, "adresse": "SAUN Quadra 5, Edifício Banco do Brasil",
     "lat": -15.78455, "lon": -47.87638, "etat": "e", "bourse": "São Paulo/São Paulo",
     "qui": [["bresil", 50]], "quand": "2026-06",
     "note": {"fr": "L’État a tout juste plus de la moitié des actions, donc la majorité.",
              "en": "The state owns just over half of the shares, a majority."},
     "url": "https://www.bb.com.br/"},

    # Parts du capital total, et non des seules actions avec droit de vote.
    {"id": "itau", "n": "Itaú Unibanco", "o": "Itaú Unibanco Holding S.A.",
     "iso": "BRA", "v": {"fr": "São Paulo", "en": "São Paulo"}, "adresse": "Praça Alfredo Egydio de Souza Aranha 100",
     "lat": -23.63631, "lon": -46.64191, "etat": "p", "bourse": "São Paulo, New York/São Paulo, New York",
     "qui": [["iupar", 26.3], ["itausa", 20]], "quand": "2026-05",
     "note": {"fr": "Ces deux actionnaires ont ensemble 91 % des droits de vote : ils contrôlent la banque.",
              "en": "Together these two shareholders hold 91% of the voting rights: they control the bank."},
     "url": "https://www.itau.com.br/"},

    {"id": "bradesco", "n": "Bradesco", "o": "Banco Bradesco S.A.",
     "iso": "BRA", "v": {"fr": "Osasco", "en": "Osasco"}, "adresse": "Núcleo Cidade de Deus, Vila Yara",
     "lat": -23.54752, "lon": -46.76998, "etat": "p", "bourse": "São Paulo, New York/São Paulo, New York",
     "qui": [["cidadededeus", 23.1], ["fundacaobradesco", 8.7], ["ncf", 5.4]], "quand": "2026-09",
     "note": {"fr": "Ces trois actionnaires, liés entre eux, ont ensemble 72 % des droits de vote : ils contrôlent la banque.",
              "en": "These three linked shareholders together hold 72% of the voting rights: they control the bank."},
     "url": "https://banco.bradesco/"},

    {"id": "intesa", "n": "Intesa Sanpaolo", "o": "Intesa Sanpaolo S.p.A.",
     "iso": "ITA", "v": {"fr": "Turin", "en": "Turin"}, "adresse": "Piazza San Carlo 156",
     "lat": 45.0683, "lon": 7.68233, "etat": "p", "bourse": "Milan/Milan",
     "qui": [["blackrock", 6.7], ["sanpaolo", 6.7], ["cariplo", 5.5]], "quand": "2026-10",
     "note": {"fr": "La banque a aussi un siège secondaire à Milan.",
              "en": "The bank also has a secondary office in Milan."},
     "url": "https://group.intesasanpaolo.com/"},

    {"id": "jpmorgan", "n": "JPMorgan Chase", "o": "JPMorgan Chase & Co.",
     "iso": "USA", "v": {"fr": "New York", "en": "New York"}, "adresse": "270 Park Avenue",
     "lat": 40.75598, "lon": -73.97597, "etat": "p", "bourse": "New York/New York",
     "qui": [["vanguard", 9.9], ["blackrock", 7.2, 1]], "quand": "2025-12",
     "note": {"fr": "La tour du 270 Park Avenue, le nouveau siège, a ouvert en octobre 2025.",
              "en": "The tower at 270 Park Avenue, the new headquarters, opened in October 2025."},
     "url": "https://www.jpmorganchase.com/"},

    {"id": "goldman", "n": "Goldman Sachs", "o": "The Goldman Sachs Group, Inc.",
     "iso": "USA", "v": {"fr": "New York", "en": "New York"}, "adresse": "200 West Street",
     "lat": 40.71472, "lon": -74.01443, "etat": "p", "bourse": "New York/New York",
     "qui": [["vanguard", 9.7], ["blackrock", 7.8], ["statestreet", 6.7]], "quand": "2026-03",
     "url": "https://www.goldmansachs.com/"},

    # Parts déclarées fin 2023 (Vanguard, BlackRock) et en septembre 2024 (Fidelity).
    {"id": "wellsfargo", "n": "Wells Fargo", "o": "Wells Fargo & Company",
     "iso": "USA", "v": {"fr": "San Francisco", "en": "San Francisco"}, "adresse": "333 Market Street",
     "lat": 37.79194, "lon": -122.3974, "etat": "p", "bourse": "New York/New York",
     "qui": [["vanguard", 10.4, 1], ["blackrock", 8.6, 1], ["fidelity", 6.4, 1]], "quand": "2024-09",
     "note": {"fr": "Le siège était avant au 420 Montgomery Street, dans la même ville.",
              "en": "The headquarters used to be at 420 Montgomery Street, in the same city."},
     "url": "https://www.wellsfargo.com/"},

    {"id": "fab", "n": "First Abu Dhabi Bank", "o": "First Abu Dhabi Bank P.J.S.C.",
     "iso": "ARE", "v": {"fr": "Abou Dabi", "en": "Abu Dhabi"}, "adresse": "FAB Building, Khalifa Business Park",
     "lat": 24.4287, "lon": 54.46503, "etat": "m", "bourse": "Abou Dabi/Abu Dhabi",
     "qui": [["mubadala", 37.9], ["nahyane", 17.7]], "quand": "2025-12",
     "note": {"fr": "Née en 2017 de la fusion de National Bank of Abu Dhabi et de First Gulf Bank.",
              "en": "Created in 2017 by the merger of National Bank of Abu Dhabi and First Gulf Bank."},
     "url": "https://www.bankfab.com/"},

    # Exactement la moitié, donc « en partie » et non « à un État ».
    {"id": "qnb", "n": "QNB", "o": "Qatar National Bank (Q.P.S.C.)",
     "iso": "QAT", "v": {"fr": "Doha", "en": "Doha"}, "adresse": "Al Corniche Street 810",
     "lat": 25.29023, "lon": 51.53865, "etat": "m", "bourse": "Doha/Doha",
     "qui": [["qia", 50]], "quand": "2024-12",
     "note": {"fr": "L’État a la moitié des actions, par son fonds d’investissement.",
              "en": "The state owns half of the shares, through its investment fund."},
     "url": "https://www.qnb.com/"},

    {"id": "sbi", "n": "State Bank of India", "o": "State Bank of India (SBI)",
     "iso": "IND", "v": {"fr": "Mumbai", "en": "Mumbai"}, "adresse": "State Bank Bhavan, Madame Cama Road",
     "lat": 18.92619, "lon": 72.82544, "etat": "e", "bourse": "Mumbai/Mumbai",
     "qui": [["inde", 55], ["lic", 8.2, 1]], "quand": "2026-09",
     "url": "https://sbi.bank.in/"},
]


def main():
    with open(os.path.join(RACINE, "data", "pays.json"), encoding="utf-8") as f:
        monde = {p["properties"]["iso"] for p in json.load(f)["features"]}
    logos = {f.rsplit(".", 1)[0]: f for f in sorted(os.listdir(os.path.join(DOSSIER, "logos")))
             if not f.startswith(".")}
    vus = set()
    for x in BANQUES:
        if (x["id"] in vus or x["etat"] not in "emp" or x["iso"] not in monde
                or any(q[0] not in PROPRIETAIRES for q in x["qui"])):
            raise SystemExit("bloc à revoir : " + x["id"])
        vus.add(x["id"])
        # « Copenhague/Copenhagen » : le français, puis l'anglais.
        if "/" in x.get("bourse", ""):
            fr, en = x["bourse"].split("/")
            x["bourse"] = {"fr": fr, "en": en}
        if x["id"] in logos:
            x["l"] = logos[x["id"]]
    servis = {q[0] for x in BANQUES for q in x["qui"]}
    with open(os.path.join(DOSSIER, "banques.json"), "w", encoding="utf-8") as f:
        json.dump({"maj": "2026-12-31",
                   "proprietaires": {k: v for k, v in PROPRIETAIRES.items() if k in servis},
                   "banques": BANQUES}, f, ensure_ascii=False, separators=(",", ":"))
    print("%d banques, dont %d avec logo" % (len(BANQUES), sum("l" in x for x in BANQUES)))


if __name__ == "__main__":
    main()
