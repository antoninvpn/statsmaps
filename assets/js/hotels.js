/* ==========================================================================
   hotels.js — le moteur de la carte des hôtels (rubrique Infrastructure).

   Pour commencer, les hôtels des marques AMAN et JANU, ouverts et en
   construction (data/hotels/hotels.json, écrit par scripts/build_hotels.py).

   Chaque hôtel est marqué par le LOGO DE SA MARQUE sur une tuile blanche :
   « AMAN » ou le « J » de Janu, en noir s'il est ouvert, en ORANGE s'il est
   en construction (le orange des chantiers de la carte des métros).

   LA CARTE SERT À RÉSERVER (demande d'Antonin, 17/12/2026) : un clic sur un
   hôtel ouvre une bulle avec son site officiel, son adresse e-mail, et les
   grands sites de réservation (Booking.com, Agoda, Trip.com, Expedia,
   Hotels.com), qui s'ouvrent sur la recherche de cet hôtel.

   Le fond est le même que celui des métros : photo satellite (Esri) ou plan
   (OpenFreeMap), au choix du visiteur (interrupteur en bas à droite).

   Déroulé du fichier :
     1. Réglages et petits outils
     2. Le fond de carte
     3. La carte et ses logos
     4. La bulle d'un hôtel (les liens de réservation)
     5. Le panneau de gauche (la liste)
     6. Démarrage
   ========================================================================== */

(function () {
  "use strict";

  /* --- 1. Réglages et petits outils ---------------------------------------- */

  var COULEUR_CHANTIER = "#E8833A";

  /* Propriétaires d'Ennismore : texte d'Antonin (23/12/2026). Accor rachète les
     minoritaires en trois fois, de janvier 2027 à janvier 2028 : à mettre à jour. */
  var ENNISMORE = [["🇬🇧", "Ennismore"], ["🇫🇷", "Accor", { fr: "majorité environ 55,7\u00a0%", en: "majority, about 55.7%," }, ","],
                   ["🇬🇧🇮🇳", "Sharan Pasricha", { fr: "minorité", en: "minority" }],
                   ["🇶🇦", { fr: "qatarien via Q Lifestyle Company Ltd", en: "Qatari, via Q Lifestyle Company Ltd" }, { fr: "investissement", en: "investment" }]];

  /* Les marques de la carte, et pour chacune la ligne « Chaîne » de la fiche :
     le pays de son siège, puis son propriétaire entre parenthèses (choix
     d'Antonin, 17/12/2026). Aman et Janu : siège à Baar (Suisse), propriété
     de Vladislav Doronin. Belmond : siège à Londres, propriété de LVMH. */
  var MARQUES = ["aman", "janu", "belmond", "ritz", "taj", "raffles", "clubmed", "fourseasons", "dorchester", "imperial", "intercontinental", "luxurycollection", "sixsenses", "rosewood", "shangrila", "waldorf", "mandarin", "corinthia", "oetker", "chevalblanc", "langham", "peninsula", "bvlgari", "fairmont", "airelles", "redcarnation", "regent", "parkhyatt", "stregis", "barriere", "jwmarriott", "kempinski", "kimpton", "w", "conrad", "dan", "curio", "holidayinn", "banyantree", "oberoi", "roccoforte", "bbhotels", "holidayinnexpress", "maybourne", "thepig", "exclusive", "iconic", "autograph", "sofitel", "holidayinnclub", "grandhyatt", "ibisstyles", "ibisbudget", "ibis", "lemeridien", "westin", "hastings", "wandareign", "jumeirah", "hotelf1", "nihi", "hilton", "canopy", "hyattregency", "bdhotels", "jkhotels", "nobu", "doubletree", "mamashelter", "hoxton", "signiel", "grandlotte", "lottehotel", "artvillas", "l7", "lottecity", "lotteresort", "breev", "scandic", "holidayinnniu", "faena", "warner", "voco", "mercure", "grandmercure", "novotel", "independant"];
  /* Les hôtels indépendants (hors chaîne) ont chacun leur logo (h.l) et leurs
     propriétaires (h.p) ; dans la case « Chaînes », ils sont tous ensemble. */
  var LOGOS_INDEPENDANTS = ["ritzparis", "ritzlondon", "summerpalace", "shebara", "desertrock", "eurohostel", "estelle",
    /* Les hôtels de la chaîne BD Hotels ont chacun leur logo. */
    "bowery", "ludlow", "marlton", "chelsea", "maritime", "mercer", "greenwich", "pod",
    /* Ceux de JK Hotel Group aussi. */
    "sunsettower", "hotel850"];
  function logoDe(h) { return h.l || h.m; }
  function nomDeLaChaine(m) {
    return m === "independant" ? t("hotels_independant") : (CHAINES[m].chaine || CHAINES[m].nom);
  }
  function nomDuProprio(nom) {
    return typeof nom === "string" ? nom : (nom[langue] || nom.en);
  }
  var CHAINES = {
    /* Les propriétaires, entre parenthèses et dans l'ordre : Aman et Janu
       appartiennent au groupe Aman, lui-même à Vladislav Doronin. Belmond :
       Royaume-Uni puis Bermudes, où est enregistrée Belmond Ltd. */
    aman: { nom: "Aman", d: "🇨🇭", proprio: [["🇨🇭", "Aman"], ["🇷🇺", "Vladislav Doronin"]] },
    janu: { nom: "Janu", d: "🇨🇭", proprio: [["🇨🇭", "Aman"], ["🇷🇺", "Vladislav Doronin"]] },
    belmond: { nom: "Belmond", d: "🇬🇧🇧🇲", proprio: [["🇫🇷", "LVMH"]] },
    /* Siège à Chevy Chase (Maryland), filiale de Marriott International. */
    ritz: { nom: "Ritz-Carlton", chaine: "The Ritz-Carlton", d: "🇺🇸",
            proprio: [["🇺🇸", "Marriott International"]] },
    taj: { nom: "Taj", chaine: "Taj Hotels", d: "🇮🇳",
           proprio: [["🇮🇳", "Indian Hotels Company Limited"], ["🇮🇳", "Tata Group"]] },
    /* Née à Singapour (le Raffles Hotel), filiale du groupe français Accor. */
    raffles: { nom: "Raffles", d: "🇸🇬", proprio: [["🇫🇷", "Accor"]] },
    clubmed: { nom: "Club Med", d: "🇫🇷", proprio: [["🇨🇳", "Fosun International"]] },
    /* Siège à Toronto. Un 3e élément donne la part du capital : il ouvre un
       nouveau groupe de propriétaires, précédé de « et » (Antonin, 17/12/2026). */
    fourseasons: { nom: "Four Seasons", d: "🇨🇦",
                   proprio: [["🇺🇸", "Cascade Investment", 71.25], ["🇺🇸", "Bill Gates"],
                             ["🇸🇦", "Kingdom Holding Company", 23.75],
                             ["🇸🇦", "Al Waleed bin Talal Al Saud"]] },
    /* Siège à Londres, appartient au fonds souverain du Brunei. */
    dorchester: { nom: "Dorchester", chaine: "Dorchester Collection", d: "🇬🇧",
                  proprio: [["🇧🇳", "Brunei Investment Agency"], ["🇧🇳", "Hassanal Bolkiah"]] },
    /* Siège à Tokyo ; Mitsui Fudosan en détient 33,16 % (Antonin, 17/12/2026). */
    imperial: { nom: "Imperial Hotel", d: "🇯🇵",
                proprio: [["🇯🇵", "Mitsui Fudosan", 33.16], ["🇯🇵", "Mitsui"]] },
    /* Siège en Angleterre (IHG, Denham) (Antonin, 17/12/2026). */
    intercontinental: { nom: "InterContinental", d: "🇬🇧", proprio: [["🇬🇧", "IHG Hotels & Resorts"]] },
    /* Marque de Marriott, comme The Ritz-Carlton (Antonin, 17/12/2026). */
    luxurycollection: { nom: "The Luxury Collection", d: "🇺🇸", proprio: [["🇺🇸", "Marriott International"]] },
    sixsenses: { nom: "Six Senses", d: "🇬🇧", proprio: [["🇬🇧", "IHG Hotels & Resorts"]] },
    rosewood: { nom: "Rosewood", d: "🇨🇳🇭🇰", proprio: [["🇨🇳🇭🇰", "Rosewood Hotel Group"], ["🇨🇳🇭🇰", "Chow Tai Fook"]] },
    shangrila: { nom: "Shangri-La", d: "🇨🇳🇭🇰", proprio: [["🇨🇳🇭🇰", "Kerry Properties"]] },
    waldorf: { nom: "Waldorf Astoria", d: "🇺🇸", proprio: [["🇺🇸", "Hilton Worldwide"]] },
    mandarin: { nom: "Mandarin Oriental", d: "🇨🇳🇭🇰", proprio: [["🇨🇳🇭🇰", "Jardine Matheson Holdings Limited"]] },
    corinthia: { nom: "Corinthia", d: "🇲🇹", proprio: [["🇲🇹", "Corinthia Group of Companies"]] },
    oetker: { nom: "Oetker Hotels", d: "🇩🇪", proprio: [["🇩🇪", "Dr. Oetker"]] },
    chevalblanc: { nom: "Cheval Blanc", d: "🇫🇷", proprio: [["🇫🇷", "LVMH"]] },
    langham: { nom: "The Langham", d: "🇨🇳🇭🇰", proprio: [["🇨🇳🇭🇰", "Great Eagle Holdings"]] },
    peninsula: { nom: "The Peninsula", d: "🇨🇳🇭🇰", proprio: [["🇨🇳🇭🇰", "Hongkong and Shanghai Hotels"], ["🇨🇳🇭🇰", { fr: "famille Kadoorie", en: "Kadoorie family" }]] },
    bvlgari: { nom: "Bvlgari", d: "🇮🇹", ensemble: true, proprio: [["🇫🇷", "LVMH"], ["🇺🇸", "Marriott International"]] },
    fairmont: { nom: "Fairmont", d: "🇨🇦", proprio: [["🇫🇷", "Accor"]] },
    airelles: { nom: "Airelles", d: "🇫🇷", proprio: [["🇫🇷", "LOV Hôtel"], ["🇫🇷", "LOV Group"]] },
    redcarnation: { nom: "Red Carnation", d: "🇬🇧", proprio: [["🇬🇧", { fr: "famille Tollman", en: "Tollman family" }]] },
    regent: { nom: "Regent", d: "🇬🇧", proprio: [["🇬🇧", "IHG Hotels & Resorts"]] },
    grandhyatt: { nom: "Grand Hyatt", cat: "premium", d: "🇺🇸", proprio: [["🇺🇸", "Hyatt"]] },
    hyattregency: { nom: "Hyatt Regency", cat: "premium", d: "🇺🇸", proprio: [["🇺🇸", "Hyatt"]] },
    /* BD Hotels (New York) : une seule chaîne, mais chaque hôtel garde son logo
       (h.l), ses propriétaires (h.p) et, pour les Pod, sa catégorie (h.cat) :
       Luxe, sauf les Pod en Essentiel (Antonin, 22/12/2026). */
    bdhotels: { nom: "BD Hotels", d: "🇺🇸", proprio: [["🇺🇸", "Richard Born"], ["🇺🇸", "Ira Drukier", null, "et"]] },
    jkhotels: { nom: "JK Hotel Group", d: "🇺🇸", proprio: [["🇺🇸", "Jeff Klein"]] },
    /* Nobu : texte d'Antonin (22/12/2026). Blackstone a la part minoritaire
       venue de Crown Resorts. */
    nobu: { nom: "Nobu Hotels", d: "🇺🇸",
            proprio: [["🇺🇸", "Nobu Hospitality"], ["🇯🇵", "Nobu Matsuhisa", { fr: "majorité", en: "majority" }, ","],
                      ["🇺🇸", "Robert De Niro"], ["🇺🇸🇮🇱", "Meir Teper"],
                      ["🇺🇸", "Blackstone", { fr: "minorité", en: "minority" }]] },
    /* Mêmes propriétaires pour Mama Shelter et The Hoxton (Antonin, 23/12/2026). */
    mamashelter: { nom: "Mama Shelter", d: "🇫🇷", cat: "premium", proprio: ENNISMORE },
    scandic: { nom: "Scandic Hotels", d: "🇸🇪", cat: "essentiel", proprio: [["🇸🇪", "Scandic Hotels Group"]] },
    hoxton: { nom: "The Hoxton", d: "🇬🇧", cat: "premium", proprio: ENNISMORE },
    /* Les 8 marques de Lotte ; luxe ou premium : choix de Claude, à la demande d'Antonin (23/12/2026). */
    signiel: { nom: "Signiel", d: "🇰🇷", proprio: [["🇰🇷", "Lotte Corporation"]] },
    grandlotte: { nom: "The Grand Lotte", d: "🇰🇷", proprio: [["🇰🇷", "Lotte Corporation"]] },
    lottehotel: { nom: "Lotte Hotels", d: "🇰🇷", proprio: [["🇰🇷", "Lotte Corporation"]] },
    artvillas: { nom: "Art Villas", d: "🇰🇷", proprio: [["🇰🇷", "Lotte Corporation"]] },
    l7: { nom: "L7 Hotels", d: "🇰🇷", cat: "premium", proprio: [["🇰🇷", "Lotte Corporation"]] },
    lottecity: { nom: "Lotte City Hotels", d: "🇰🇷", cat: "premium", proprio: [["🇰🇷", "Lotte Corporation"]] },
    lotteresort: { nom: "Lotte Resort", d: "🇰🇷", cat: "premium", proprio: [["🇰🇷", "Lotte Corporation"]] },
    breev: { nom: "Breev", d: "🇰🇷", cat: "premium", proprio: [["🇰🇷", "Lotte Corporation"]] },
    parkhyatt: { nom: "Park Hyatt", d: "🇺🇸", proprio: [["🇺🇸", "Hyatt"]] },
    stregis: { nom: "St. Regis", d: "🇺🇸", proprio: [["🇺🇸", "Marriott International"]] },
    barriere: { nom: "Barrière", d: "🇫🇷", proprio: [["🇫🇷", "Groupe Barrière"]] },
    jwmarriott: { nom: "JW Marriott", d: "🇺🇸", proprio: [["🇺🇸", "Marriott International"]] },
    /* Marque allemande, siège à Genève : la majorité est à la famille de
       Khalifa bin Salman Al Khalifa (Bahreïn), la minorité au Crown Property
       Bureau, c'est-à-dire la famille royale thaïlandaise (Antonin, 18/12/2026). */
    kempinski: { nom: "Kempinski", d: "🇩🇪🇨🇭",
                 proprio: [["🇧🇭", { fr: "famille de Khalifa bin Salman Al Khalifa", en: "Khalifa bin Salman Al Khalifa family" }, { fr: "majorité", en: "majority" }],
                           ["🇹🇭", "Crown Property Bureau", { fr: "minorité", en: "minority" }],
                           ["🇹🇭", { fr: "famille royale thaïlandaise", en: "Thai royal family" }]] },
    /* Née à San Francisco, propriété d'IHG (Antonin, 18/12/2026). */
    kimpton: { nom: "Kimpton", d: "🇺🇸", proprio: [["🇬🇧", "IHG Hotels & Resorts"]] },
    w: { nom: "W Hotels", d: "🇺🇸", proprio: [["🇺🇸", "Marriott International"]] },
    conrad: { nom: "Conrad", chaine: "Conrad Hotels", d: "🇺🇸", proprio: [["🇺🇸", "Hilton Worldwide"]] },
    /* Dan Hotels Ltd, elle-même à Federmann Enterprises (Antonin, 18/12/2026). */
    /* Antonin, 20/12/2026 : « 51 % famille Forte et 49 % Public Investment Fund,
       gouvernement saoudien, Mohammed bin Salman ». */
    /* Antonin, 20/12/2026 : catégorie Économique (d'abord Essentiel) ; « majorité Goldman Sachs (division
       Merchant Banking) et minorité ATP ». */
    bbhotels: { nom: "B&B Hotels", cat: "economique", d: "🇫🇷",
                proprio: [["🇺🇸", { fr: "Goldman Sachs (division Merchant Banking)", en: "Goldman Sachs (Merchant Banking Division)" }, { fr: "majorité", en: "majority" }],
                          ["🇩🇰", "Arbejdsmarkedets Tillægspension (ATP)", { fr: "minorité", en: "minority" }]] },
    /* Antonin, 20/12/2026 : « Regis Maybourne (UK) Ltd, Hamad bin Khalifa Al Thani » ; The Connaught, The Berkeley, The Emory et Saint-Germain : Constellation Hotels Holding Limited, Hamad bin Jassim bin Jaber Al Thani (champ « p » de chaque hôtel). */
    /* Antonin, 20/12/2026 : « Home Grown Hotels Limited, The Pig Hotel Group Limited,
       75% ou plus KSL Capital Partners et minorité Robin Hutson ». */
    /* Antonin, 20/12/2026 : « Pecorelli family (Giuseppe Pecorelli, Penny Pecorelli, Danny Pecorelli) ». */
    /* Antonin, 20/12/2026 : « London & Regional Properties, Ian Livingstone et Richard Livingstone ». */
    iconic: { nom: "Iconic Hotels", d: "🇬🇧",
              proprio: [["🇬🇧", "London & Regional Properties"], ["🇬🇧", "Ian Livingstone"],
                        ["🇬🇧", "Richard Livingstone", null, "et"]] },
    /* Antonin, 21/12/2026 : « majorité Burch Creative Capital, J. Christopher Burch et minorité James McBride ». */
    hilton: { nom: "Hilton", chaine: "Hilton Hotels & Resorts", d: "🇺🇸", cat: "premium", proprio: [["🇺🇸", "Hilton Worldwide"]] },
    canopy: { nom: "Canopy", chaine: "Canopy by Hilton", d: "🇺🇸", cat: "premium", proprio: [["🇺🇸", "Hilton Worldwide"]] },
    doubletree: { nom: "DoubleTree", chaine: "DoubleTree by Hilton", d: "🇺🇸", cat: "premium", proprio: [["🇺🇸", "Hilton Worldwide"]] },
    nihi: { nom: "NIHI", d: "🇺🇸",
            proprio: [["🇺🇸", "Burch Creative Capital", { fr: "majorité", en: "majority" }],
                      ["🇺🇸", "J. Christopher Burch"],
                      ["🇿🇦", "James McBride", { fr: "minorité", en: "minority" }]] },
    jumeirah: { nom: "Jumeirah", d: "🇦🇪", proprio: [["🇦🇪", "Dubai Holding Hospitality"], ["🇦🇪", "Dubai Holding"], ["🇦🇪", "Mohammed bin Rashid Al Maktoum"]] },
    wandareign: { nom: "Wanda Reign", d: "🇨🇳", proprio: [["🇨🇳", "Wanda Hotels & Resorts"], ["🇨🇳", "Wanda Group"]] },
    /* Antonin, 21/12/2026 : « famille Hastings (Howard Hastings, Julie Hastings, Aileen Martin, Allyson McKimm) ». */
    hastings: { nom: "Hastings Hotels", d: "🇬🇧",
                proprio: [["🇬🇧", { fr: "famille Hastings", en: "Hastings family" }],
                          ["🇬🇧", "Howard Hastings", null, "("],
                          ["🇬🇧", "Julie Hastings"],
                          ["🇬🇧", "Aileen Martin"],
                          ["🇬🇧", "Allyson McKimm", null, null, ")"]] },
    exclusive: { nom: "Exclusive Collection", d: "🇬🇧",
                 proprio: [["🇬🇧🇮🇹", { fr: "famille Pecorelli", en: "Pecorelli family" }],
                           ["🇬🇧🇮🇹", "Giuseppe Pecorelli", null, "("],
                           ["🇬🇧🇮🇹", "Penny Pecorelli"],
                           ["🇬🇧🇮🇹", "Danny Pecorelli", null, null, ")"]] },
    thepig: { nom: "The Pig", d: "🇬🇧",
              proprio: [["🇬🇧", "Home Grown Hotels Limited"], ["🇬🇧", "The Pig Hotel Group Limited"],
                        ["🇺🇸", "KSL Capital Partners", { fr: "75 % ou plus", en: "75% or more" }, ","],
                        ["🇬🇧", "Robin Hutson", { fr: "minorité", en: "minority" }]] },
    maybourne: { nom: "Maybourne", d: "🇬🇧", proprio: [["🇬🇧", "Regis Maybourne (UK) Ltd"], ["🇶🇦", "Hamad bin Khalifa Al Thani"]] },
    roccoforte: { nom: "Rocco Forte", chaine: "Rocco Forte Hotels", d: "🇬🇧",
                  proprio: [["🇬🇧🇮🇹", { fr: "famille Forte", en: "Forte family" }, 51],
                            ["🇸🇦", "Public Investment Fund", 49],
                            ["🇸🇦", { fr: "gouvernement de l'Arabie saoudite", en: "Government of Saudi Arabia" }],
                            ["🇸🇦", "Mohammed bin Salman"]] },
    /* Antonin, 20/12/2026 : « The Oberoi Group, 32.1% East India Hotels Limited ». */
    oberoi: { nom: "Oberoi", d: "🇮🇳", virgule: true, proprio: [["🇮🇳", "The Oberoi Group"], ["🇮🇳", "East India Hotels Limited", 32.1]] },
    banyantree: { nom: "Banyan Tree", d: "🇸🇬", proprio: [["🇸🇬", "Banyan Group Limited"]] },
    holidayinn: { nom: "Holiday Inn", cat: "essentiel", d: "🇺🇸", proprio: [["🇬🇧", "IHG Hotels & Resorts"]] },
    /* Antonin, 20/12/2026 : nouvelle catégorie Économique. */
    holidayinnexpress: { nom: "Holiday Inn Express", cat: "economique", d: "🇺🇸", proprio: [["🇬🇧", "IHG Hotels & Resorts"]] },
    /* Antonin, 20/12/2026 : Essentiel, propriétaire « juste IHG Hotels & Resorts ». */
    holidayinnclub: { nom: "Holiday Inn Club Vacations", cat: "essentiel", d: "🇺🇸", proprio: [["🇬🇧", "IHG Hotels & Resorts"]] },
    /* Fondé par Alan Faena et Len Blavatnik ; Accor est partenaire, pas propriétaire (2021). */
    faena: { nom: "Faena", d: "🇦🇷", proprio: [["🇦🇷", "Faena Group"], ["🇦🇷", "Alan Faena"], ["🇬🇧🇺🇸", "Len Blavatnik"]] },
    /* Les 4 « Warner Comfort » sont en Essentiel (« cat » de l'hôtel). */
    warner: { nom: "Warner Hotels", d: "🇬🇧", cat: "premium", proprio: [["🇺🇸", "Blackstone"]] },
    voco: { nom: "voco", d: "🇬🇧", cat: "premium", proprio: [["🇬🇧", "IHG Hotels & Resorts"]] },
    /* Marque commune d'IHG (Holiday Inn) et de NOVUM Hospitality (the niu, Hambourg). */
    holidayinnniu: { nom: "Holiday Inn - the niu", cat: "essentiel", d: "🇩🇪", proprio: [["🇬🇧", "IHG Hotels & Resorts"], ["🇩🇪", "NOVUM Hospitality"]] },
    ibisstyles: { nom: "ibis Styles", cat: "essentiel", d: "🇫🇷", proprio: [["🇫🇷", "Accor"]] },
    hotelf1: { nom: "hotelF1", cat: "economique", d: "🇫🇷", proprio: [["🇫🇷", "Accor"]] },
    ibisbudget: { nom: "ibis budget", cat: "economique", d: "🇫🇷", proprio: [["🇫🇷", "Accor"]] },
    ibis: { nom: "ibis", cat: "essentiel", d: "🇫🇷", proprio: [["🇫🇷", "Accor"]] },
    mercure: { nom: "Mercure", cat: "essentiel", d: "🇫🇷", proprio: [["🇫🇷", "Accor"]] },
    grandmercure: { nom: "Grand Mercure", cat: "premium", d: "🇫🇷", proprio: [["🇫🇷", "Accor"]] },
    novotel: { nom: "Novotel", cat: "essentiel", d: "🇫🇷", proprio: [["🇫🇷", "Accor"]] },
    sofitel: { nom: "Sofitel", d: "🇫🇷", proprio: [["🇫🇷", "Accor"]] },
    lemeridien: { nom: "Le Méridien", cat: "premium", d: "🇺🇸", proprio: [["🇺🇸", "Marriott International"]] },
    westin: { nom: "Westin", d: "🇺🇸", cat: "premium", proprio: [["🇺🇸", "Marriott International"]] },
    autograph: { nom: "Autograph Collection", cat: "premium", d: "🇺🇸", proprio: [["🇺🇸", "Marriott International"]] },
    curio: { nom: "Curio Collection", cat: "premium", d: "🇺🇸", proprio: [["🇺🇸", "Hilton Worldwide"]] },
    dan: { nom: "Dan Hotels", d: "🇮🇱", proprio: [["🇮🇱", "Dan Hotels Ltd"], ["🇮🇱", "Federmann Enterprises Ltd"]] },
    independant: { nom: "Indépendant", d: "", proprio: [] },
  };

  /* Les logos sont des SVG, sauf celui de Ritz-Carlton (une image PNG). */
  function fichierDuLogo(marque) {
    return base + "data/hotels/logos/" + marque + (marque === "ritz" || marque === "langham" || marque === "dan" || marque === "oberoi" || marque === "thepig" || marque === "desertrock" || marque === "wandareign" || marque === "marlton" || marque === "maritime" || marque === "mercer" || marque === "sunsettower" || marque === "hotel850" || marque === "nobu" || marque === "eurohostel" || marque === "signiel" || marque === "grandlotte" || marque === "lottehotel" || marque === "artvillas" || marque === "l7" || marque === "lottecity" || marque === "lotteresort" || marque === "breev" ? ".png" : ".svg");
  }
  var TAILLE_LOGO = 72;        /* hauteur de la tuile, en pixels d'écran Retina */
  var ZOOM_HOTEL = 13;         /* le zoom auquel on arrive sur un hôtel */

  var corps = document.body;
  var langue = corps.getAttribute("data-langue") || "fr";
  var base = corps.getAttribute("data-base") || "./";
  var tousLesTextes = window.StatsMapsTextes || {};
  var textes = tousLesTextes[langue] || tousLesTextes.fr || {};

  function t(clef) {
    return textes[clef] !== undefined ? textes[clef] : clef;
  }

  function echapper(texte) {
    return String(texte === null || texte === undefined ? "" : texte)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;")
      .replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }

  function sansAccents(texte) {
    return String(texte || "").normalize("NFD")
      .replace(/[̀-ͯ]/g, "").toLowerCase();
  }

  function couleurCSS(nom) {
    return getComputedStyle(document.documentElement).getPropertyValue(nom).trim();
  }

  function charger(chemin) {
    return fetch(base + chemin, { cache: "no-cache" }).then(function (r) {
      if (!r.ok) throw new Error(chemin + " : " + r.status);
      return r.json();
    });
  }

  var carte = null;
  var donnees = null;          /* data/hotels/hotels.json */
  var hotelParId = {};
  var paysParIso = {};         /* "FRA" -> {fr, en, d (drapeau)} */
  /* Les chaînes décochées dans la case « Chaînes » (Antonin, 17/12/2026) :
     au départ, toutes sont cochées. */
  var chainesCachees = {};
  /* La case « En construction », à côté du bouton « Chaînes » : décochée,
     les hôtels en chantier disparaissent de la carte et de la liste
     (Antonin, 18/12/2026). Cochée au départ. */
  var voirChantiers = true;
  /* Trois catégories (Antonin, 20/12/2026) : Curio en premium, Holiday Inn en
     essentiel, toutes les autres chaînes (et les indépendants) en luxe.
     Économique (Antonin, 20/12/2026) : Holiday Inn Express et B&B Hotels.
     Auberge de jeunesse (Antonin, 23/12/2026) : West Village Eurohostel. */
  var CATEGORIES = ["luxe", "premium", "essentiel", "economique", "auberge"];
  function categorie(m) { return (CHAINES[m] && CHAINES[m].cat) || "luxe"; }
  /* La catégorie d'un hôtel : la sienne s'il en a une (les Pod), sinon celle de sa chaîne. */
  function categorieDe(h) { return h.cat || categorie(h.m); }
  var categoriesCachees = {};
  /* La case « Labels » (Antonin, 21/12/2026) : rien de coché = tous les
     hôtels ; un label coché = seulement les hôtels qui l'ont. Plus tard :
     clés Michelin, étoiles, diamants… */
  var LABELS = ["lhw", "slh", "hha", "hhw"];
  var labelsCoches = {};
  function aLesLabelsCoches(h) {
    /* Plusieurs labels cochés = les hôtels qui les ont TOUS (Antonin, 22/12/2026). */
    return LABELS.every(function (l) { return !labelsCoches[l] || (h.lab || []).indexOf(l) >= 0; });
  }
  function montre(h) {
    return !chainesCachees[h.m] && !categoriesCachees[categorieDe(h)] && aLesLabelsCoches(h) && (voirChantiers || h.e !== "chantier");
  }
  var bulle = null;
  var geoFrontieres = null;

  function nomDuPays(iso) {
    var p = paysParIso[iso] || {};
    return p[langue] || p.en || iso;
  }

  /* Aruba, Porto Rico… : rangés dans leur pays (voir territoires.js). */
  var TERRITOIRES = window.StatsMapsTerritoires;
  function drapeauDuPays(iso) {
    return window.StatsMapsDrapeau ? window.StatsMapsDrapeau((paysParIso[iso] || {}).d) : "";
  }

  function villeDe(h) {
    return h.v ? (h.v[langue] || h.v.en || h.v.fr) : "";
  }

  /* --- 2. Le fond de carte (mêmes règles que metro.js) --------------------- */

  var STYLE_PLAN = "https://tiles.openfreemap.org/styles/liberty";

  var TERRITOIRES_SANS_NOM = ["Western Sahara", "Somaliland", "Northern Cyprus",
    "Turkish Republic of Northern Cyprus", "Sahrawi Arab Democratic Republic"];

  /* Les toponymes choisis par Antonin (voir metro.js). */
  var NOMS_CORRIGES = {
    fr: {
      "Kyiv": "Kyiv", "Odesa": "Odesa", "Chernobyl": "Chornobyl", "Chornobyl": "Chornobyl", "Mumbai": "Mumbai", "Chennai": "Chennai",
      "Kolkata": "Kolkata", "Kochi": "Kochi", "Cochin": "Kochi", "Busan": "Busan",
      "Guangzhou": "Guangzhou", "Belarus": "Bélarus", "Czechia": "Tchéquie",
      "Czech Republic": "Tchéquie",
    },
    de: { "Guangzhou": "Guangzhou" }, es: { "Guangzhou": "Guangzhou" },
    it: { "Guangzhou": "Guangzhou" }, pt: { "Guangzhou": "Guangzhou" },
    pl: { "Guangzhou": "Guangzhou" }, tr: { "Guangzhou": "Guangzhou" },
  };

  function nomDansLaLangue(expression) {
    if (Array.isArray(expression)) {
      /* « name_en » aussi : c'est lui que le fond emploie pour les noms en
         lettres latines (sinon « Germany » sur la carte française). */
      if (expression[0] === "get" && (expression[1] === "name:latin" || expression[1] === "name_en")) {
        var nom = ["coalesce", ["get", "name:" + langue], ["get", expression[1]]];
        var corriges = NOMS_CORRIGES[langue];
        if (!corriges) return nom;
        var match = ["match", ["get", "name:en"]];
        Object.keys(corriges).forEach(function (en) { match.push(en, corriges[en]); });
        match.push(nom);
        return match;
      }
      return expression.map(nomDansLaLangue);
    }
    return expression;
  }

  var fonds = {};
  function telechargerFond() {
    var veut = !window.StatsMapsSatellite || window.StatsMapsSatellite.veutLeSatellite();
    var cle = veut ? "satellite" : "plan";
    if (!fonds[cle]) {
      var satellite = window.StatsMapsSatellite && veut
        ? window.StatsMapsSatellite.telecharger(langue, true)
        : Promise.reject(new Error("plan choisi"));
      fonds[cle] = satellite
        .catch(function (e) {
          if (veut) console.warn("[StatsMaps] satellite :", e.message);
          return fetch(STYLE_PLAN).then(function (r) {
            if (!r.ok) throw new Error(STYLE_PLAN + " : " + r.status);
            return r.json();
          });
        })
        .catch(function (e) {
          console.error("[StatsMaps] fond de carte :", e);
          return null;
        });
    }
    return fonds[cle];
  }

  var fondActuel = null;
  function fabriquerFond(fond) {
    fondActuel = fond;
    if (!fond) {
      return { version: 8, name: "StatsMaps", sources: {},
        layers: [{ id: "mer", type: "background",
                   paint: { "background-color": couleurCSS("--fond-carte") } }] };
    }
    var style = JSON.parse(JSON.stringify(fond));
    delete style.satellite;
    style.layers = style.layers.filter(function (couche) {
      return couche["source-layer"] !== "boundary";
    }).map(function (couche) {
      if (couche.layout && couche.layout["text-field"]) {
        couche.layout["text-field"] = nomDansLaLangue(couche.layout["text-field"]);
      }
      if (couche["source-layer"] === "place") {
        var sans = ["!", ["in", ["coalesce", ["get", "name:en"], ""],
                         ["literal", TERRITOIRES_SANS_NOM]]];
        couche.filter = couche.filter ? ["all", couche.filter, sans] : sans;
      }
      return couche;
    });
    return style;
  }

  function margesDuCadrage() {
    var large = window.innerWidth > 860;
    var place = large ? 340 : 24;
    var rtl = document.documentElement.dir === "rtl";
    return { top: 24, right: rtl ? place : 24, bottom: large ? 90 : 120, left: rtl ? 24 : place };
  }

  /* --- 3. La carte et ses logos -------------------------------------------- */

  /* Les deux logos, chargés une fois (des SVG : nets à toutes les tailles). */
  var logos = {};
  function chargerLogo(marque) {
    return new Promise(function (ok) {
      var image = new Image();
      image.onload = function () { logos[marque] = image; ok(); };
      image.onerror = function () { ok(); };
      image.src = fichierDuLogo(marque);
    });
  }

  /* La tuile d'un hôtel : le logo de sa marque sur un carré blanc aux coins
     arrondis, en noir (ouvert) ou en orange (en construction). Dessinée deux
     fois plus grande qu'affichée, pour rester nette sur un écran Retina. */
  function dessinerTuile(marque, chantier) {
    var image = logos[marque];
    var H = TAILLE_LOGO, marge = 5, rayon = 10, interieur = 9;
    var rapport = image ? image.width / image.height : 1;
    /* « AMAN » est écrit en largeur : sa tuile est plus large que haute. */
    /* Le « J » de Janu et le lion de Ritz-Carlton (sur deux lignes) prennent
       toute la hauteur ; les noms écrits sur une ligne, un peu moins. */
    var hLogo = marque === "janu" || marque === "estelle" || marque === "doubletree" || marque === "ritz" || marque === "taj" || marque === "raffles" || marque === "fourseasons" || marque === "imperial" || marque === "intercontinental" || marque === "luxurycollection" || marque === "sixsenses" || marque === "shangrila" || marque === "waldorf" || marque === "mandarin" || marque === "dan" || marque === "holidayinn" || marque === "banyantree" || marque === "bbhotels" || marque === "holidayinnexpress" || marque === "holidayinnniu" || marque === "thepig" || marque === "ritzparis" || marque === "ritzlondon" || marque === "summerpalace" || marque === "bdhotels" || marque === "ludlow" || marque === "chelsea" || marque === "maritime" || marque === "greenwich" || marque === "pod" || marque === "jkhotels" || marque === "sunsettower" || marque === "hotel850" || marque === "breev" || marque === "lottecity" ? H - 2 * marge - 6
              : (H - 2 * marge - 2 * interieur) * 0.62;
    /* « BELMOND » est très large : on le limite en largeur. */
    if (hLogo * rapport > 1.9 * H) hLogo = 1.9 * H / rapport;
    var L = Math.round(Math.max(H, hLogo * rapport + 2 * marge + 2 * interieur));
    var toile = document.createElement("canvas");
    toile.width = L;
    toile.height = H;
    var c = toile.getContext("2d");
    var x0 = marge, y0 = marge, x1 = L - marge, y1 = H - marge;
    c.beginPath();
    c.moveTo(x0 + rayon, y0);
    c.arcTo(x1, y0, x1, y1, rayon);
    c.arcTo(x1, y1, x0, y1, rayon);
    c.arcTo(x0, y1, x0, y0, rayon);
    c.arcTo(x0, y0, x1, y0, rayon);
    c.closePath();
    c.shadowColor = "rgba(0, 0, 0, 0.35)";
    c.shadowBlur = 4;
    c.shadowOffsetY = 1;
    c.fillStyle = "#ffffff";
    c.fill();
    c.shadowColor = "transparent";
    if (chantier) {
      c.lineWidth = 3;
      c.strokeStyle = COULEUR_CHANTIER;
      c.stroke();
    }
    if (image) {
      var l = hLogo * rapport, h = hLogo;
      /* Le logo est peint dans sa couleur sur une petite toile à part : on
         garde sa forme et on remplace le noir par l'orange des chantiers. */
      var calque = document.createElement("canvas");
      calque.width = Math.ceil(l);
      calque.height = Math.ceil(h);
      var cc = calque.getContext("2d");
      cc.drawImage(image, 0, 0, l, h);
      cc.globalCompositeOperation = "source-in";
      cc.fillStyle = chantier ? COULEUR_CHANTIER : "#16191d";
      cc.fillRect(0, 0, l, h);
      c.drawImage(calque, (L - l) / 2, (H - h) / 2);
    }
    return c.getImageData(0, 0, L, H);
  }

  function ajouterImages() {
    MARQUES.filter(function (m) { return m !== "independant"; }).concat(LOGOS_INDEPENDANTS).forEach(function (marque) {
      [false, true].forEach(function (chantier) {
        var id = "hotel-" + marque + (chantier ? "-chantier" : "");
        if (!carte.hasImage(id)) carte.addImage(id, dessinerTuile(marque, chantier), { pixelRatio: 2 });
      });
    });
  }

  function hotelsGeoJSON() {
    return {
      type: "FeatureCollection",
      features: donnees.hotels.filter(function (h) {
        return montre(h);
      }).map(function (h) {
        return {
          type: "Feature",
          properties: {
            id: h.id,
            image: "hotel-" + logoDe(h) + (h.e === "chantier" ? "-chantier" : ""),
            /* Les hôtels ouverts passent devant ceux en construction. */
            ordre: h.e === "chantier" ? 1 : 0,
          },
          geometry: { type: "Point", coordinates: [h.lon, h.lat] },
        };
      }),
    };
  }

  function ajouterCouches() {
    var satellite = !!(fondActuel && fondActuel.satellite);
    ajouterImages();
    if (geoFrontieres) {
      carte.addSource("frontieres", { type: "geojson", data: geoFrontieres });
      carte.addLayer({
        id: "pays-contour", type: "line", source: "frontieres",
        paint: {
          "line-color": satellite ? "rgba(255, 255, 255, 0.75)" : "#7d8699",
          "line-width": ["interpolate", ["linear"], ["zoom"], 1, 0.6, 6, 1.3, 12, 2],
          "line-opacity": ["interpolate", ["linear"], ["zoom"], 1, 0.9, 12, 0.75],
        },
      });
    }
    carte.addSource("hotels", { type: "geojson", data: hotelsGeoJSON() });
    carte.addLayer({
      id: "hotels", type: "symbol", source: "hotels",
      layout: {
        "icon-image": ["get", "image"],
        "icon-size": ["interpolate", ["linear"], ["zoom"], 0.5, 0.55, 4, 0.75, 8, 1],
        /* Toujours tous visibles, même serrés (Bali, Tokyo) : on vient ici
           pour trouver un hôtel, aucun ne doit disparaître. */
        "icon-allow-overlap": true,
        "symbol-sort-key": ["get", "ordre"],
      },
    });
    if (window.StatsMapsFrontieres && fondActuel && geoFrontieres) {
      window.StatsMapsFrontieres.poser(carte, "hotels");
    }
  }

  function construireCarte(fond) {
    carte = new maplibregl.Map({
      container: "carte",
      style: fabriquerFond(fond),
      bounds: [[-150, -40], [160, 60]],
      fitBoundsOptions: { padding: margesDuCadrage() },
      minZoom: 0.5,
      maxZoom: 17,
      attributionControl: false,
      dragRotate: false,
      pitchWithRotate: false,
    });
    carte.touchZoomRotate.disableRotation();

    var boite = document.getElementById("carte");
    boite.classList.add("en-attente");
    var montrer = function () { boite.classList.remove("en-attente"); };
    carte.once("idle", montrer);
    setTimeout(montrer, 4000);

    carte.addControl(new maplibregl.NavigationControl({ showCompass: false }), "top-right");
    carte.addControl(new maplibregl.AttributionControl({
      compact: true,
      customAttribution:
        '<a href="https://www.naturalearthdata.com/">Natural Earth</a> · ' +
        '<a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> · ' +
        '<a href="https://www.wikidata.org/">Wikidata</a>',
    }), "bottom-right");

    carte.on("error", function (e) {
      console.error("[StatsMaps] carte :", (e && e.error && e.error.message) || e);
    });

    carte.on("load", function () {
      if (window.StatsMapsSatellite) {
        window.StatsMapsSatellite.ajouterMention();
        window.StatsMapsSatellite.ajouterInterrupteur(
          { titre: t("fond_titre"), satellite: t("fond_satellite"), plan: t("fond_plan") },
          changerDeFond);
        window.StatsMapsSatellite.montrerFond(!!(fond && fond.satellite));
      }
      ajouterCouches();
    });

    carte.on("mouseenter", "hotels", function () { carte.getCanvas().style.cursor = "pointer"; });
    carte.on("mouseleave", "hotels", function () { carte.getCanvas().style.cursor = ""; });
    carte.on("click", "hotels", function (e) {
      var f = e.features && e.features[0];
      if (f) ouvrirHotel(f.properties.id, false);
    });
  }

  /* Satellite ou plan : le nouveau fond efface les couches, on les repose. */
  function changerDeFond() {
    if (!carte) return;
    telechargerFond().then(function (fond) {
      carte.once("style.load", ajouterCouches);
      carte.setStyle(fabriquerFond(fond), { diff: false });
      if (window.StatsMapsSatellite) window.StatsMapsSatellite.montrerFond(!!(fond && fond.satellite));
    });
  }

  /* --- 4. La bulle d'un hôtel (les liens de réservation) ------------------- */

  /* « aman-tokyo », « luang-prabang » : un nom écrit comme dans une adresse. */
  function enAdresse(texte) {
    return sansAccents(texte).replace(/&/g, " ").replace(/[^a-z0-9]+/g, "-")
      .replace(/^-|-$/g, "");
  }

  /* Le code du pays à deux lettres (« jp »), lu dans son drapeau (🇯🇵). */
  function code2(iso) {
    var lettres = Array.from((paysParIso[iso] || {}).d || "");
    if (lettres.length < 2) return "";
    return String.fromCharCode(97 + lettres[0].codePointAt(0) - 0x1f1e6,
                               97 + lettres[1].codePointAt(0) - 0x1f1e6);
  }

  /* Les sites de réservation, ouverts sur la recherche de l'hôtel par son nom
     et sa ville : aucun ne donne d'adresse fixe par hôtel sans inscription à
     son programme de partenaires.
     ATTENTION (vérifié le 17/12/2026) : Aman vend surtout en direct, et ses
     hôtels manquent souvent sur ces sites. Booking.com, Expedia et Hotels.com
     montrent alors les hôtels de la ville. Agoda n'a pas de recherche par
     nom : on vise l'adresse de la page de l'hôtel, et Agoda retombe sur les
     hôtels de la ville s'il ne le vend pas. Trip.com passe par sa recherche
     générale (sa recherche d'hôtels ne trouve rien par le nom). */
  function liensDeReservation(h) {
    var ville = h.v ? (h.v.en || h.v.fr) : "";
    var q = encodeURIComponent(h.n + (ville ? " " + ville : ""));
    var qNom = encodeURIComponent(h.n);
    var agoda = ville && code2(h.iso)
      ? "https://www.agoda.com/" + enAdresse(h.n) + "/hotel/" + enAdresse(ville) + "-" +
        code2(h.iso) + ".html"
      : "https://www.agoda.com/";
    /* Dans l'ordre alphabétique, chacun précédé du drapeau du pays de son
       siège (demande d'Antonin, 17/12/2026) : Agoda à Singapour, Booking.com
       à Amsterdam, Expedia et Hotels.com (même groupe) à Seattle, Trip.com à
       Shanghai. Agoda et Booking.com appartiennent à l'américain Booking
       Holdings : on l'écrit entre parenthèses, avec son drapeau. Les drapeaux
       sont les images du site (drapeaux.js), jamais des émojis. */
    return [
      ["Agoda", agoda, "🇸🇬", ["🇺🇸", "Booking Holdings"]],
      ["Booking.com", "https://www.booking.com/searchresults.html?ss=" + q +
        "&lang=" + (langue === "en" ? "en-gb" : langue), "🇳🇱",
        ["🇺🇸", "Booking Holdings"]],
      ["Expedia", "https://www.expedia.com/Hotel-Search?destination=" + q, "🇺🇸"],
      ["Hotels.com", "https://www.hotels.com/Hotel-Search?destination=" + q, "🇺🇸"],
      ["Trip.com", "https://www.trip.com/global-search/searchlist/search?keyword=" + qNom, "🇨🇳"],
    ];
  }

  function drapeauImage(emoji) {
    return window.StatsMapsDrapeau ? window.StatsMapsDrapeau(emoji) : "";
  }

  function etatDe(h) {
    if (h.e === "chantier") {
      return h.a ? t("hotels_prevu").replace("{annee}", h.a) : t("hotels_chantier_sans_date");
    }
    if (h.e === "reouverture") return t("hotels_reouverture");
    return h.a ? t("hotels_ouvert_en").replace("{annee}", h.a) : "";
  }

  function contenuDeLaBulle(h) {
    var lieu = [villeDe(h), nomDuPays(h.iso)].filter(Boolean).join(", ");
    var html = '<div class="bulle-hotel">' +
      '<div class="bulle-hotel__entete">' +
        '<img class="bulle-hotel__logo bulle-hotel__logo--' + logoDe(h) + '" src="' + fichierDuLogo(logoDe(h)) +
          '" alt="' + echapper(h.l ? h.n : CHAINES[h.m].nom) + '">' +
        '<div><div class="bulle-hotel__nom">' + echapper(h.n) + '</div>' +
        '<div class="bulle-hotel__lieu"><span class="drapeau" aria-hidden="true">' +
          drapeauDuPays(h.iso) + drapeauImage(TERRITOIRES.drapeau(h.terr)) + '</span> ' + echapper(lieu) + '</div></div>' +
      '</div>' +
      /* La chaîne, suisse (siège à Baar), et son propriétaire entre
         parenthèses, comme Booking Holdings plus bas (Antonin, 17/12/2026). */
      /* Un hôtel indépendant : son nom puis son propriétaire, « Ritz Paris (🇪🇬 Famille Al-Fayed) ». */
      '<div class="bulle-hotel__chaine">' + (h.m === "independant" ? echapper(h.n) :
        echapper(t("hotels_chaine")) + " " + drapeauImage(CHAINES[h.m].d) + echapper(nomDeLaChaine(h.m))) +
        ' <span class="bulle-hotel__groupe">(' + (h.p || CHAINES[h.m].proprio).map(function (p, i) {
          /* La part est un pourcentage (Four Seasons) ou un mot, « majorité » /
             « minorité » (Kempinski, Antonin, 18/12/2026). */
          var part = !p[2] ? "" : typeof p[2] === "number" ?
            p[2].toLocaleString(langue) + (langue === "fr" ? "\u00a0% " : "% ") : nomDuProprio(p[2]) + " ";
          /* « ensemble » : deux propriétaires côte à côte, pas l'un au-dessus de
             l'autre, donc « et » plutôt qu'une virgule (Bvlgari : LVMH et Marriott). */
          /* « virgule » : toujours une virgule, même devant une part
             (Oberoi : « The Oberoi Group, 32,1 % East India Hotels Limited »). */
          /* p[3] === "," : virgule devant ce propriétaire même s'il a une part
             (The Pig : « …, 75 % ou plus KSL Capital Partners et minorité Robin Hutson »). */
          /* p[3] === "(" : ouvre une parenthèse (membres d'une famille, Exclusive
             Collection) ; p[4] === ")" la referme après ce propriétaire. */
          /* p[3] === "et" : « et » devant ce propriétaire même sans part
             (Iconic : « …, Ian Livingstone et Richard Livingstone »). */
          var avant = i === 0 ? "" : p[3] === "(" ? " (" : p[3] === "et" ? " " + t("hotels_et") + " " : CHAINES[h.m].virgule || p[3] === "," ? ", " :
            (p[2] || CHAINES[h.m].ensemble ? " " + t("hotels_et") + " " : ", ");
          return avant + echapper(part) + drapeauImage(p[0]) + echapper(nomDuProprio(p[1])) + (p[4] === ")" ? ")" : "");
        }).join("") + ')</span></div>' +
      /* La catégorie de l'hôtel (Antonin, 23/12/2026). */
      '<div class="bulle-hotel__chaine">' + echapper(t("hotels_categorie")) + " " + echapper(t("hotels_cat_" + categorieDe(h))) + '</div>' +
      /* Les labels de l'hôtel (The Leading Hotels of the World…). */
      (h.lab ? '<div class="bulle-hotel__chaine">' + echapper(t("hotels_label")) + " " +
        h.lab.map(function (l) { return echapper(t("hotels_label_" + l)); }).join(", ") + '</div>' : "") +
      '<div class="bulle-hotel__etat' + (h.e === "chantier" ? " est-chantier" : "") + '">' +
        echapper(etatDe(h)) +
        (h.approx ? (etatDe(h) ? ' · ' + echapper(t("hotels_approx")) : echapper(t("hotels_approx").charAt(0).toUpperCase() + t("hotels_approx").slice(1))) : "") + '</div>' +
      /* Pas de bouton quand l'hôtel n'a pas de site à lui (Summer Palace Hotel). */
      (h.url ? '<a class="bulle-hotel__officiel" href="' + echapper(h.url) +
        '" target="_blank" rel="noopener">' + echapper(t("hotels_site_officiel")) + ' ↗</a>' : "");
    if (h.mail) {
      html += '<a class="bulle-hotel__mail" href="mailto:' + echapper(h.mail) + '">✉ ' +
        echapper(h.mail) + '</a>';
    }
    if (h.e !== "chantier") {
      html += '<div class="bulle-hotel__titre">' + echapper(t("hotels_reserver_sur")) + '</div>' +
        '<div class="bulle-hotel__sites">' +
        liensDeReservation(h).map(function (s) {
          return '<a href="' + echapper(s[1]) + '" target="_blank" rel="noopener">' +
            drapeauImage(s[2]) + echapper(s[0]) +
            (s[3] ? '<span class="bulle-hotel__groupe">(' + drapeauImage(s[3][0]) +
              echapper(s[3][1]) + ')</span>' : "") + '</a>';
        }).join("") + '</div>';
    } else {
      html += '<div class="bulle-hotel__note">' + echapper(t("hotels_pas_encore")) + '</div>';
    }
    return html + "</div>";
  }

  var hotelChoisi = null;
  function ouvrirHotel(id, voler) {
    var h = hotelParId[id];
    if (!h) return;
    hotelChoisi = id;
    if (bulle) bulle.remove();
    bulle = new maplibregl.Popup({ offset: 16, maxWidth: "300px", focusAfterOpen: false })
      .setLngLat([h.lon, h.lat])
      .setHTML(contenuDeLaBulle(h))
      .addTo(carte);
    bulle.on("close", function () {
      if (hotelChoisi === id) { hotelChoisi = null; dessinerListe(); }
    });
    if (voler) {
      carte.flyTo({ center: [h.lon, h.lat], zoom: Math.max(carte.getZoom(), h.approx ? 9 : ZOOM_HOTEL),
                    padding: margesDuCadrage(), speed: 1.2 });
      /* Sur téléphone, le panneau couvre la carte : on le referme. */
      if (window.innerWidth <= 860) fermerTiroir();
    }
    dessinerListe();
  }

  /* --- 5. Le panneau de gauche (la liste) ---------------------------------- */

  var panneau = {
    titre: document.getElementById("titre-panneau"),
    soustitre: document.getElementById("compteur-pays"),
    recherche: document.getElementById("recherche"),
    liste: document.getElementById("classement"),
    onglets: document.getElementById("criteres"),
    source: document.getElementById("source"),
    retour: document.getElementById("retour"),
  };

  /* La case « Chaînes » : un bouton qui déplie la liste des chaînes, chacune
     avec sa case à cocher, son logo et son nombre d'hôtels. On coche celles
     qu'on veut voir sur la carte et dans la liste (Antonin, 17/12/2026). */
  var chainesOuvert = false;
  var categoriesOuvert = false;
  var labelsOuvert = false;
  var filtreChaine = "";
  function fabriquerOnglets() {
    var o = panneau.onglets;
    o.className = "choix-chaines" + (chainesOuvert ? " est-ouvert" : "") + (categoriesOuvert ? " est-ouvert-cat" : "") + (labelsOuvert ? " est-ouvert-lab" : "");
    o.innerHTML = "";

    /* La case « Catégories », à gauche de « Chaînes ». */
    var nbCat = CATEGORIES.filter(function (c) { return !categoriesCachees[c]; }).length;
    var boutonCat = document.createElement("button");
    boutonCat.type = "button";
    boutonCat.className = "choix-chaines__bouton choix-chaines__bouton--cat" + (nbCat < CATEGORIES.length ? " est-filtre" : "");
    boutonCat.setAttribute("aria-expanded", categoriesOuvert ? "true" : "false");
    boutonCat.innerHTML = '<span>' + echapper(t("hotels_categories")) + '</span>' +
      '<span class="choix-chaines__compte"></span><span class="choix-chaines__fleche choix-chaines__fleche--cat" aria-hidden="true">▾</span>';
    boutonCat.addEventListener("click", function () {
      categoriesOuvert = !categoriesOuvert;
      if (categoriesOuvert) { chainesOuvert = false; labelsOuvert = false; }
      fabriquerOnglets();
    });
    var visibles = MARQUES.filter(function (m) { return !chainesCachees[m]; }).length;

    var bouton = document.createElement("button");
    bouton.type = "button";
    bouton.className = "choix-chaines__bouton";
    bouton.setAttribute("aria-expanded", chainesOuvert ? "true" : "false");
    bouton.innerHTML = '<span>' + echapper(t("hotels_chaines")) + '</span>' +
      '<span class="choix-chaines__compte">' + (visibles === MARQUES.length ? ""
        : visibles + "/" + MARQUES.length) + '</span><span class="choix-chaines__fleche" aria-hidden="true">▾</span>';
    bouton.addEventListener("click", function () {
      chainesOuvert = !chainesOuvert;
      if (chainesOuvert) { categoriesOuvert = false; labelsOuvert = false; }
      filtreChaine = "";
      fabriquerOnglets();
    });

    function changer() {
      fabriquerOnglets();
      dessinerListe();
      if (carte && carte.getSource("hotels")) carte.getSource("hotels").setData(hotelsGeoJSON());
    }
    var ligne = document.createElement("div");
    ligne.className = "choix-chaines__ligne";
    ligne.appendChild(boutonCat);
    ligne.appendChild(bouton);

    /* La case « Labels », à droite de « Chaînes ». */
    var nbLab = LABELS.filter(function (l) { return labelsCoches[l]; }).length;
    var boutonLab = document.createElement("button");
    boutonLab.type = "button";
    boutonLab.className = "choix-chaines__bouton choix-chaines__bouton--lab" + (nbLab ? " est-filtre" : "");
    boutonLab.setAttribute("aria-expanded", labelsOuvert ? "true" : "false");
    boutonLab.innerHTML = '<span>' + echapper(t("hotels_labels")) + '</span>' +
      '<span class="choix-chaines__compte"></span><span class="choix-chaines__fleche choix-chaines__fleche--lab" aria-hidden="true">▾</span>';
    boutonLab.addEventListener("click", function () {
      labelsOuvert = !labelsOuvert;
      if (labelsOuvert) { chainesOuvert = false; categoriesOuvert = false; }
      fabriquerOnglets();
    });
    ligne.appendChild(boutonLab);
    var chantiers = document.createElement("label");
    chantiers.className = "choix-chaines__chantiers";
    chantiers.innerHTML = '<input type="checkbox"' + (voirChantiers ? " checked" : "") + '>' +
      echapper(t("hotels_en_construction"));
    chantiers.querySelector("input").addEventListener("change", function (e) {
      voirChantiers = e.target.checked;
      changer();
    });
    ligne.appendChild(chantiers);
    o.appendChild(ligne);

    if (categoriesOuvert) {
      var ulCat = document.createElement("ul");
      ulCat.className = "choix-chaines__liste choix-chaines__liste--cat";
      CATEGORIES.forEach(function (c) {
        var nb = donnees.hotels.filter(function (h) { return categorieDe(h) === c; }).length;
        var li = document.createElement("li");
        li.innerHTML = '<label><input type="checkbox"' + (categoriesCachees[c] ? "" : " checked") + '>' +
          '<span class="choix-chaines__nom">' + echapper(t("hotels_cat_" + c)) + '</span>' +
          '<span class="choix-chaines__nb">' + nb + '</span></label>';
        li.querySelector("input").addEventListener("change", function (e) {
          categoriesCachees[c] = !e.target.checked;
          changer();
        });
        ulCat.appendChild(li);
      });
      o.appendChild(ulCat);
    }
    if (labelsOuvert) {
      var ulLab = document.createElement("ul");
      ulLab.className = "choix-chaines__liste choix-chaines__liste--cat";
      LABELS.forEach(function (l) {
        var nb = donnees.hotels.filter(function (h) { return (h.lab || []).indexOf(l) >= 0; }).length;
        var li = document.createElement("li");
        li.innerHTML = '<label><input type="checkbox"' + (labelsCoches[l] ? " checked" : "") + '>' +
          '<span class="choix-chaines__nom">' + echapper(t("hotels_label_" + l)) + '</span>' +
          '<span class="choix-chaines__nb">' + nb + '</span></label>';
        li.querySelector("input").addEventListener("change", function (e) {
          labelsCoches[l] = e.target.checked;
          changer();
        });
        ulLab.appendChild(li);
      });
      o.appendChild(ulLab);
    }
    if (!chainesOuvert) return;
    var tout = document.createElement("div");
    tout.className = "choix-chaines__tout";
    [["hotels_tout_cocher", false], ["hotels_tout_decocher", true]].forEach(function (x) {
      var b = document.createElement("button");
      b.type = "button";
      b.textContent = t(x[0]);
      b.addEventListener("click", function () {
        MARQUES.forEach(function (m) { chainesCachees[m] = x[1]; });
        changer();
      });
      tout.appendChild(b);
    });
    o.appendChild(tout);

    /* Une ligne pour écrire la chaîne cherchée : la liste se réduit à mesure ;
       « seule » (ou Entrée) n'affiche que celle-là (Antonin, 18/12/2026). */
    var champ = document.createElement("input");
    champ.type = "search";
    champ.className = "panneau__recherche choix-chaines__cherche";
    champ.placeholder = t("hotels_chercher_chaine");
    champ.value = filtreChaine;
    champ.setAttribute("aria-label", t("hotels_chercher_chaine"));
    o.appendChild(champ);

    function seulement(liste) {
      MARQUES.forEach(function (m) { chainesCachees[m] = liste.indexOf(m) < 0; });
      filtreChaine = "";
      changer();
    }
    function trouvees() {
      var c = sansAccents(filtreChaine.trim());
      return ordreDesChaines().filter(function (m) {
        return !c || sansAccents(nomDeLaChaine(m) + " " + CHAINES[m].nom).indexOf(c) >= 0;
      });
    }

    var ul = document.createElement("ul");
    ul.className = "choix-chaines__liste" + (filtreChaine.trim() ? " est-filtre" : "");
    function filtrer() {
      var ok = trouvees();
      ul.className = "choix-chaines__liste" + (filtreChaine.trim() ? " est-filtre" : "");
      Array.prototype.forEach.call(ul.children, function (li) {
        li.hidden = ok.indexOf(li.getAttribute("data-m")) < 0;
      });
    }
    champ.addEventListener("input", function () { filtreChaine = champ.value; filtrer(); });
    champ.addEventListener("keydown", function (e) {
      if (e.key === "Enter") { e.preventDefault(); var ok = trouvees(); if (ok.length) seulement(ok); }
    });

    ordreDesChaines().forEach(function (m) {
      var nb = donnees.hotels.filter(function (h) { return h.m === m; }).length;
      var li = document.createElement("li");
      li.innerHTML = '<label><input type="checkbox"' + (chainesCachees[m] ? "" : " checked") + '>' +
        (m === "independant" ? '<span class="ligne-hotel__logo"></span>'
          : '<img class="ligne-hotel__logo ligne-hotel__logo--' + m + '" src="' + fichierDuLogo(m) + '" alt="">') +
        '<span class="choix-chaines__nom">' + drapeauImage(CHAINES[m].d) + echapper(nomDeLaChaine(m)) + '</span>' +
        '<span class="choix-chaines__nb">' + nb + '</span></label>' +
        '<button type="button" class="choix-chaines__seule">' + echapper(t("hotels_seulement")) + '</button>';
      li.setAttribute("data-m", m);
      if (donnees.hotels.every(function (h) { return h.m !== m || categoriesCachees[categorieDe(h)]; })) li.className = "est-hors-categorie";
      li.querySelector("input").addEventListener("change", function (e) {
        chainesCachees[m] = !e.target.checked;
        changer();
      });
      li.querySelector("button").addEventListener("click", function () { seulement([m]); });
      ul.appendChild(li);
    });
    o.appendChild(ul);
    filtrer();
    if (filtreChaine) { champ.focus(); champ.setSelectionRange(champ.value.length, champ.value.length); }
  }

  /* Dans la case « Chaînes », les chaînes sont rangées par pays (celui du
     premier drapeau), dans l'ordre voulu par Antonin (18/12/2026), puis par
     nom ; les indépendants en dernier. */
  var ORDRE_PAYS = ["🇨🇦", "🇺🇸", "🇦🇷", "🇬🇧", "🇸🇪", "🇩🇪", "🇨🇭", "🇫🇷", "🇮🇹", "🇲🇹", "🇮🇱", "🇦🇪", "🇮🇳", "🇨🇳", "🇰🇷", "🇯🇵", "🇸🇬"];
  function ordreDesChaines() {
    function rang(m) {
      if (m === "independant") return 999;
      var d = CHAINES[m].d || "";
      var i = ORDRE_PAYS.indexOf(d.slice(0, 4));
      /* Antonin, 21/12/2026 : les chaînes juste chinoises (Wanda) avant
         celles de Hong Kong (🇨🇳🇭🇰). */
      if (d === "🇨🇳") return i - 0.5;
      return i < 0 ? 900 : i;
    }
    return MARQUES.slice().sort(function (a, b) {
      return rang(a) - rang(b) || nomDeLaChaine(a).localeCompare(nomDeLaChaine(b), langue);
    });
  }

  function dessinerListe() {
    var cherche = sansAccents(panneau.recherche.value.trim());
    var liste = donnees.hotels.filter(function (h) {
      if (!montre(h)) return false;
      if (!cherche) return true;
      return sansAccents([h.n, villeDe(h), h.v && h.v.en, nomDuPays(h.iso),
                          (paysParIso[h.iso] || {}).en, TERRITOIRES.noms(h.terr)].join(" ")).indexOf(cherche) >= 0;
    });

    /* Par pays (dans l'ordre alphabétique de la langue), puis par nom. */
    var parPays = {};
    liste.forEach(function (h) { (parPays[h.iso] = parPays[h.iso] || []).push(h); });
    var pays = Object.keys(parPays).sort(function (a, b) {
      return nomDuPays(a).localeCompare(nomDuPays(b), langue);
    });

    panneau.liste.innerHTML = "";
    if (!liste.length) {
      var vide = document.createElement("li");
      vide.className = "classement__vide";
      vide.textContent = t("hotels_rien_trouve");
      panneau.liste.appendChild(vide);
    }
    pays.forEach(function (iso) {
      var li = document.createElement("li");
      li.className = "classement__pays classement__pays--titre";
      li.innerHTML = '<span class="drapeau" aria-hidden="true">' + drapeauDuPays(iso) + '</span>' +
        '<span class="nom">' + echapper(nomDuPays(iso)) + '</span>' +
        '<span class="valeur">' + parPays[iso].length + '</span>';
      panneau.liste.appendChild(li);
      parPays[iso].sort(function (a, b) { return a.n.localeCompare(b.n, langue); })
        .forEach(function (h) { panneau.liste.appendChild(ligneHotel(h)); });
    });

    var n = donnees.hotels.filter(montre);
    var ouverts = n.filter(function (h) { return h.e !== "chantier"; }).length;
    panneau.soustitre.textContent =
      t("hotels_compteur").replace("{n}", ouverts).replace("{c}", n.length - ouverts);
  }

  function ligneHotel(h) {
    var li = document.createElement("li");
    li.className = "classement__ville ligne-hotel" + (hotelChoisi === h.id ? " est-choisi" : "");
    var etat = h.e === "chantier" ? (h.a ? String(h.a) : t("hotels_bientot"))
             : h.e === "reouverture" ? t("hotels_reouverture_court") : "";
    li.innerHTML =
      '<img class="ligne-hotel__logo ligne-hotel__logo--' + logoDe(h) +
        (h.e === "chantier" ? " est-chantier" : "") + '" src="' + fichierDuLogo(logoDe(h)) +
        '" alt="">' +
      '<span class="nom">' + echapper(h.n) +
        (villeDe(h) ? '<small>' + echapper(villeDe(h)) + '</small>' : "") + '</span>' +
      '<span class="valeur' + (h.e === "chantier" ? " est-chantier" : "") + '">' +
        echapper(etat) + '</span>';
    li.addEventListener("click", function () { ouvrirHotel(h.id, true); });
    return li;
  }

  function fermerTiroir() {
    var bouton = document.getElementById("bouton-panneau");
    var boite = document.getElementById("panneau");
    if (!boite || !boite.classList.contains("est-ouvert")) return;
    boite.classList.remove("est-ouvert");
    bouton.setAttribute("aria-expanded", "false");
    bouton.textContent = "☰ " + t("hotels_titre");
  }

  function brancherTiroir() {
    var bouton = document.getElementById("bouton-panneau");
    var boite = document.getElementById("panneau");
    if (!bouton || !boite) return;
    bouton.textContent = "☰ " + t("hotels_titre");
    bouton.addEventListener("click", function () {
      var ouvert = boite.classList.toggle("est-ouvert");
      bouton.setAttribute("aria-expanded", ouvert ? "true" : "false");
      bouton.textContent = ouvert ? "✕" : "☰ " + t("hotels_titre");
    });
  }

  /* --- 6. Démarrage -------------------------------------------------------- */

  function demarrer() {
    var chargement = document.getElementById("chargement");
    chargement.textContent = t("chargement");

    Promise.all([charger("data/hotels/hotels.json"), charger("data/pays.json"),
                 telechargerFond(),
                 charger("data/frontieres.json").catch(function () { return null; }),
                 chargerLogo("aman"), chargerLogo("janu"), chargerLogo("belmond"), chargerLogo("ritz"), chargerLogo("taj"), chargerLogo("raffles"), chargerLogo("clubmed"), chargerLogo("fourseasons"), chargerLogo("dorchester"), chargerLogo("imperial"), chargerLogo("intercontinental"), chargerLogo("luxurycollection"), chargerLogo("sixsenses"), chargerLogo("rosewood"), chargerLogo("shangrila"), chargerLogo("waldorf"), chargerLogo("mandarin"), chargerLogo("corinthia"), chargerLogo("oetker"), chargerLogo("chevalblanc"), chargerLogo("langham"), chargerLogo("peninsula"), chargerLogo("bvlgari"), chargerLogo("fairmont"), chargerLogo("airelles"), chargerLogo("redcarnation"), chargerLogo("regent"), chargerLogo("parkhyatt"), chargerLogo("stregis"), chargerLogo("barriere"), chargerLogo("jwmarriott"), chargerLogo("kempinski"), chargerLogo("kimpton"), chargerLogo("w"), chargerLogo("conrad"), chargerLogo("dan"), chargerLogo("curio"), chargerLogo("holidayinn"), chargerLogo("banyantree"), chargerLogo("oberoi"), chargerLogo("roccoforte"), chargerLogo("bbhotels"), chargerLogo("holidayinnexpress"), chargerLogo("maybourne"), chargerLogo("thepig"), chargerLogo("exclusive"), chargerLogo("iconic"), chargerLogo("autograph"), chargerLogo("sofitel"), chargerLogo("holidayinnclub"), chargerLogo("grandhyatt"), chargerLogo("ibisstyles"), chargerLogo("ibisbudget"), chargerLogo("ibis"), chargerLogo("lemeridien"), chargerLogo("westin"), chargerLogo("hastings"), chargerLogo("wandareign"), chargerLogo("jumeirah"), chargerLogo("hotelf1"), chargerLogo("nihi"), chargerLogo("hilton"), chargerLogo("canopy"), chargerLogo("hyattregency"), chargerLogo("bdhotels"), chargerLogo("bowery"), chargerLogo("ludlow"), chargerLogo("marlton"), chargerLogo("chelsea"), chargerLogo("maritime"), chargerLogo("mercer"), chargerLogo("greenwich"), chargerLogo("pod"), chargerLogo("jkhotels"), chargerLogo("sunsettower"), chargerLogo("hotel850"), chargerLogo("nobu"), chargerLogo("doubletree"), chargerLogo("mamashelter"), chargerLogo("hoxton"), chargerLogo("signiel"), chargerLogo("grandlotte"), chargerLogo("lottehotel"), chargerLogo("artvillas"), chargerLogo("l7"), chargerLogo("lottecity"), chargerLogo("lotteresort"), chargerLogo("breev"), chargerLogo("scandic"), chargerLogo("holidayinnniu"), chargerLogo("faena"), chargerLogo("warner"), chargerLogo("voco"), chargerLogo("mercure"), chargerLogo("grandmercure"), chargerLogo("novotel"), chargerLogo("estelle"), chargerLogo("eurohostel"), chargerLogo("ritzparis"), chargerLogo("ritzlondon"), chargerLogo("summerpalace"), chargerLogo("shebara"), chargerLogo("desertrock")])
      .then(function (r) {
        donnees = r[0];
        donnees.hotels.forEach(function (h) {
          hotelParId[h.id] = h;
          TERRITOIRES.ranger(h, "iso", h.lon, h.lat);
        });
        r[1].features.forEach(function (f) { paysParIso[f.properties.iso] = f.properties; });
        geoFrontieres = r[3] || r[1];

        panneau.retour.hidden = true;
        panneau.recherche.placeholder = t("hotels_recherche");
        panneau.recherche.addEventListener("input", dessinerListe);
        panneau.source.hidden = true; // sources déjà citées ailleurs sur le site

        fabriquerOnglets();
        dessinerListe();
        brancherTiroir();
        construireCarte(r[2]);
        chargement.hidden = true;
      })
      .catch(function (e) {
        console.error("[StatsMaps] hôtels :", e);
        chargement.textContent = t("erreur");
      });
  }

  window.addEventListener("statsmaps:theme", changerDeFond);

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", demarrer);
  } else {
    demarrer();
  }
})();
