/* ==========================================================================
   territoires.js — les territoires d'outre-mer, rangés dans leur pays.

   Demande d'Antonin (26/12/2026) : sur toutes les cartes, sauf celles du FMI
   (qui compte à part Aruba, Porto Rico, Hong Kong et Macao), seuls les 197
   pays apparaissent dans les listes. Au clic, on lit le nom du PAYS, avec
   deux drapeaux : celui du pays, puis celui du territoire. Un hôtel de
   Porto Rico : « San Juan, États-Unis », 🇺🇸 et 🇵🇷.

   Chaque territoire : son pays, son drapeau (rien pour le Svalbard, qui n'a
   que celui de la Norvège), son nom (pour que la recherche « Aruba » trouve
   encore) et sa place sur la carte : un cadre [ouest, sud, est, nord], ou un
   contour pour Hong Kong et Macao, collés à la Chine.
   ========================================================================== */

(function () {
  "use strict";

  var TERRITOIRES = {
    ABW: ["NLD", "🇦🇼", "Aruba", "Aruba", [-70.1, 12.4, -69.85, 12.65]],
    CUW: ["NLD", "🇨🇼", "Curaçao", "Curaçao", [-69.2, 12, -68.7, 12.42]],
    SXM: ["NLD", "🇸🇽", "Sint Maarten (Saint-Martin)", "Sint Maarten", [-63.15, 18, -63, 18.07]],
    PRI: ["USA", "🇵🇷", "Porto Rico", "Puerto Rico", [-67.97, 17.9, -65.2, 18.55]],
    VIR: ["USA", "🇻🇮", "Îles Vierges des États-Unis", "United States Virgin Islands", [-65.1, 17.65, -64.55, 18.42]],
    GUM: ["USA", "🇬🇺", "Guam", "Guam", [144.6, 13.2, 145, 13.7]],
    ASM: ["USA", "🇦🇸", "Samoa américaines", "American Samoa", [-171.2, -14.6, -168.1, -11]],
    MNP: ["USA", "🇲🇵", "Îles Mariannes du Nord", "Northern Mariana Islands", [144.8, 14, 146.1, 20.6]],
    HKG: ["CHN", "🇭🇰", "Hong Kong", "Hong Kong", null, [[113.82, 22.13], [114.5, 22.13],
      [114.5, 22.56], [114.3, 22.565], [114.23, 22.556], [114.19, 22.556], [114.165, 22.562],
      [114.15, 22.545], [114.12, 22.535], [114.09, 22.523], [114.07, 22.517], [114.05, 22.503],
      [114.03, 22.505], [114, 22.495], [113.95, 22.475], [113.9, 22.445], [113.86, 22.42], [113.82, 22.4]]],
    MAC: ["CHN", "🇲🇴", "Macao", "Macau", null, [[113.527, 22.178], [113.535, 22.211],
      [113.549, 22.2165], [113.56, 22.212], [113.61, 22.21], [113.61, 22.1], [113.55, 22.1], [113.548, 22.16]]],
    GLP: ["FRA", "🇬🇵", "Guadeloupe", "Guadeloupe", [-61.85, 15.8, -61, 16.55]],
    MTQ: ["FRA", "🇲🇶", "Martinique", "Martinique", [-61.25, 14.35, -60.8, 14.92]],
    GUF: ["FRA", "🇬🇫", "Guyane", "French Guiana", [-54.6, 2.1, -51.6, 5.8]],
    REU: ["FRA", "🇷🇪", "La Réunion", "Réunion", [55.2, -21.4, 55.85, -20.85]],
    MYT: ["FRA", "🇾🇹", "Mayotte", "Mayotte", [45, -13.05, 45.35, -12.6]],
    NCL: ["FRA", "🇳🇨", "Nouvelle-Calédonie", "New Caledonia", [163.5, -22.8, 168.2, -19.5]],
    PYF: ["FRA", "🇵🇫", "Polynésie française", "French Polynesia", [-155, -28, -134, -7]],
    WLF: ["FRA", "🇼🇫", "Wallis-et-Futuna", "Wallis and Futuna", [-178.4, -14.6, -176, -13]],
    SPM: ["FRA", "🇵🇲", "Saint-Pierre-et-Miquelon", "Saint Pierre and Miquelon", [-56.6, 46.6, -56, 47.3]],
    /* Terres australes, îles Éparses comprises : un grand cadre, qui contient
       aussi La Réunion et Mayotte. Il doit donc rester APRÈS elles. */
    ATF: ["FRA", "🇹🇫", "Terres australes et antarctiques françaises", "French Southern and Antarctic Lands", [39, -50.5, 78.5, -11]],
    BLM: ["FRA", "🇧🇱", "Saint-Barthélemy", "Saint Barthélemy", [-62.95, 17.86, -62.78, 17.97]],
    MAF: ["FRA", "🇲🇫", "Saint-Martin", "Saint Martin", [-63.17, 18.045, -62.96, 18.14]],
    GGY: ["GBR", "🇬🇬", "Guernesey", "Guernsey", [-2.7, 49.4, -2.1, 49.75]],
    JEY: ["GBR", "🇯🇪", "Jersey", "Jersey", [-2.27, 49.15, -2, 49.27]],
    IMN: ["GBR", "🇮🇲", "Île de Man", "Isle of Man", [-4.85, 54.03, -4.3, 54.43]],
    GIB: ["GBR", "🇬🇮", "Gibraltar", "Gibraltar", [-5.37, 36.1, -5.335, 36.156]],
    BMU: ["GBR", "🇧🇲", "Bermudes", "Bermuda", [-64.95, 32.2, -64.6, 32.42]],
    CYM: ["GBR", "🇰🇾", "Îles Caïmans", "Cayman Islands", [-81.5, 19.2, -79.7, 19.8]],
    AIA: ["GBR", "🇦🇮", "Anguilla", "Anguilla", [-63.45, 18.14, -62.9, 18.62]],
    VGB: ["GBR", "🇻🇬", "Îles Vierges britanniques", "British Virgin Islands", [-64.85, 18.3, -64.25, 18.78]],
    TCA: ["GBR", "🇹🇨", "Îles Turques-et-Caïques", "Turks and Caicos Islands", [-72.5, 21.15, -71, 21.98]],
    GRL: ["DNK", "🇬🇱", "Groenland", "Greenland", [-73.5, 59.5, -11, 84]],
    FRO: ["DNK", "🇫🇴", "Îles Féroé", "Faroe Islands", [-7.7, 61.3, -6.2, 62.45]],
    SJM: ["NOR", "", "Svalbard", "Svalbard", [10, 76, 34, 81]],
  };

  function dansLeContour(x, y, contour) {
    var dedans = false;
    for (var i = 0, j = contour.length - 1; i < contour.length; j = i++) {
      var a = contour[i], b = contour[j];
      if ((a[1] > y) !== (b[1] > y) &&
          x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0]) dedans = !dedans;
    }
    return dedans;
  }

  /* Le territoire d'un lieu, ou "" : d'après son code (« ABW »), sinon
     d'après sa place, parmi les territoires de son pays seulement. */
  function trouver(iso, lon, lat) {
    if (TERRITOIRES[iso]) return iso;
    if (typeof lon !== "number" || typeof lat !== "number") return "";
    lon = ((lon + 180) % 360 + 360) % 360 - 180;
    return Object.keys(TERRITOIRES).filter(function (code) {
      var x = TERRITOIRES[code], c = x[4];
      if (x[0] !== iso) return false;
      return c ? lon >= c[0] && lon <= c[2] && lat >= c[1] && lat <= c[3]
               : dansLeContour(lon, lat, x[5]);
    })[0] || "";
  }

  var parDrapeau = {};
  Object.keys(TERRITOIRES).forEach(function (code) {
    if (TERRITOIRES[code][1]) parDrapeau[TERRITOIRES[code][1]] = code;
  });

  window.StatsMapsTerritoires = {
    trouver: trouver,

    /* Le pays d'un code : « ABW » -> « NLD », « FRA » -> « FRA ». */
    pays: function (iso) { return TERRITOIRES[iso] ? TERRITOIRES[iso][0] : iso; },

    /* Range un hôtel, un restaurant… dans son pays : « clef » est le nom de
       la case qui contient le code du pays ; le territoire va dans « terr ». */
    ranger: function (objet, clef, lon, lat) {
      var code = trouver(objet[clef], lon, lat);
      if (!code) return;
      objet.terr = code;
      objet[clef] = TERRITOIRES[code][0];
    },

    /* Le drapeau du territoire seul (« 🇵🇷 »), à mettre après celui du pays. */
    drapeau: function (code) { return TERRITOIRES[code] ? TERRITOIRES[code][1] : ""; },

    /* Le territoire d'un drapeau : « 🇨🇼 » -> « CUW ». */
    duDrapeau: function (emoji) { return parDrapeau[emoji] || ""; },

    /* Ses noms, pour la recherche. */
    noms: function (code) {
      return TERRITOIRES[code] ? TERRITOIRES[code][2] + " " + TERRITOIRES[code][3] : "";
    },
  };
})();
