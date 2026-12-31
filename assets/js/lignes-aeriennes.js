/* ==========================================================================
   lignes-aeriennes.js — le moteur de la carte « Lignes aériennes »
   (rubrique Voyage).

   Pour commencer (Antonin, 21/12/2026) : les destinations de Paris-Charles
   de Gaulle (data/lignes-aeriennes/lignes.json, écrit par
   scripts/build_lignes_aeriennes.py, d'après le site officiel de Paris
   Aéroport).

   Choix d'Antonin (21/12/2026) :
     - une LIGNE COURBE de l'aéroport vers chaque ville, et un point sur la
       ville ; choisir des compagnies ne garde que leurs lignes ;
     - les LOGOS des compagnies dans la liste et dans la bulle ;
     - les lignes PAS ENCORE OUVERTES en pointillés (« à venir »).

   Déroulé du fichier :
     1. Réglages et petits outils
     2. Le fond de carte (le même que celui des hôtels)
     3. La carte, ses lignes et ses points
     4. La bulle d'une destination
     5. Le panneau de gauche (filtres et liste)
     6. Démarrage
   ========================================================================== */

(function () {
  "use strict";

  /* --- 1. Réglages et petits outils ---------------------------------------- */

  var COULEUR_LIGNE = "#3d8bfd";
  var COULEUR_AVENIR = "#E8833A";   /* l'orange des chantiers (métros, hôtels) */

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

  function drapeauImage(emoji) {
    return window.StatsMapsDrapeau ? window.StatsMapsDrapeau(emoji) : "";
  }

  var carte = null;
  var donnees = null;
  var destParId = {};
  var paysParIso = {};
  var geoFrontieres = null;
  var bulle = null;
  var destChoisie = null;

  /* L'aéroport de départ choisi : CDG au départ, ou Orly (case « Aéroports »). */
  var depart = "CDG";
  /* Les compagnies décochées dans la case « Compagnies » : au départ, toutes
     sont cochées. */
  var compagniesCachees = {};
  /* La case « À venir » : décochée, les lignes pas encore ouvertes
     disparaissent. */
  var voirAvenir = true;

  function nomDuPays(iso) {
    var p = paysParIso[iso] || {};
    return p[langue] || p.en || iso;
  }
  /* La Réunion, Hong Kong… : rangés dans leur pays (voir territoires.js). */
  var TERRITOIRES = window.StatsMapsTerritoires;
  function drapeauDuPays(iso) {
    return drapeauImage((paysParIso[iso] || {}).d);
  }
  function dansLaLangue(o) {
    return o ? (o[langue] || o.en || o.fr) : "";
  }
  function nomCompagnie(code) {
    return (donnees.compagnies[code] || {}).n || code;
  }
  function fichierLogo(code) {
    var c = donnees.compagnies[code];
    return c && c.logo ? base + "data/lignes-aeriennes/logos/" + c.logo : "";
  }
  /* Les logos sont peints d'une seule couleur (comme ceux des hôtels), sauf
     ceux dessinés sur un fond de couleur, qui deviendraient un pavé noir :
     ceux-là gardent leurs couleurs. */
  var LOGOS_EN_COULEUR = ["EK", "BA", "RJ", "ME", "PK", "MI", "SR"];
  function logoHTML(code, classe) {
    var f = fichierLogo(code);
    if (!f) return '<span class="' + classe + ' est-sans-logo">' + echapper(code) + '</span>';
    return '<span class="' + classe + '"><img class="logo-compagnie__img' +
      (LOGOS_EN_COULEUR.indexOf(code) >= 0 ? " est-en-couleur" : "") +
      '" src="' + f + '" alt="" loading="lazy"></span>';
  }

  /* Les lignes ouvertes d'une destination, et celles à venir, depuis
     l'aéroport choisi, en ne gardant que les compagnies cochées. */
  function lignesOuvertes(d) {
    return ((d.de || {})[depart] || []).filter(function (l) { return !compagniesCachees[l[0]]; });
  }
  function lignesAvenir(d) {
    if (!voirAvenir) return [];
    return ((d.av || {})[depart] || []).filter(function (l) {
      return !l.c || !compagniesCachees[l.c];
    });
  }
  function montre(d) {
    return lignesOuvertes(d).length > 0 || lignesAvenir(d).length > 0;
  }
  /* Une destination seulement « à venir » : sa ligne est en pointillés. */
  function seulementAvenir(d) {
    return !lignesOuvertes(d).length && lignesAvenir(d).length > 0;
  }

  /* --- 2. Le fond de carte (mêmes règles que hotels.js) -------------------- */

  var STYLE_PLAN = "https://tiles.openfreemap.org/styles/liberty";
  var TERRITOIRES_SANS_NOM = ["Western Sahara", "Somaliland", "Northern Cyprus",
    "Turkish Republic of Northern Cyprus", "Sahrawi Arab Democratic Republic"];
  var NOMS_CORRIGES = {
    fr: {
      "Kyiv": "Kyiv", "Odesa": "Odesa", "Chernobyl": "Chornobyl", "Chornobyl": "Chornobyl", "Mumbai": "Mumbai", "Chennai": "Chennai",
      "Kolkata": "Kolkata", "Kochi": "Kochi", "Cochin": "Kochi", "Busan": "Busan",
      "Guangzhou": "Guangzhou", "Belarus": "Bélarus", "Czechia": "Tchéquie",
      "Czech Republic": "Tchéquie",
    },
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

  /* --- 3. La carte, ses lignes et ses points ------------------------------- */

  /* Le plus court chemin entre deux points du globe (un arc de grand cercle),
     découpé en petits segments : sur la carte, il apparaît comme une courbe.
     Les longitudes restent continues (au-delà de 180°) pour que la ligne ne
     traverse pas toute la carte quand elle passe le Pacifique. */
  function arc(a, b) {
    var rad = Math.PI / 180;
    var la1 = a[1] * rad, lo1 = a[0] * rad, la2 = b[1] * rad, lo2 = b[0] * rad;
    var dist = 2 * Math.asin(Math.sqrt(Math.pow(Math.sin((la2 - la1) / 2), 2) +
      Math.cos(la1) * Math.cos(la2) * Math.pow(Math.sin((lo2 - lo1) / 2), 2)));
    if (dist < 1e-6) return [a, b];
    var n = Math.max(8, Math.round(dist / rad / 2));
    var points = [];
    var avant = null;
    for (var i = 0; i <= n; i++) {
      var f = i / n;
      var A = Math.sin((1 - f) * dist) / Math.sin(dist), B = Math.sin(f * dist) / Math.sin(dist);
      var x = A * Math.cos(la1) * Math.cos(lo1) + B * Math.cos(la2) * Math.cos(lo2);
      var y = A * Math.cos(la1) * Math.sin(lo1) + B * Math.cos(la2) * Math.sin(lo2);
      var z = A * Math.sin(la1) + B * Math.sin(la2);
      var lon = Math.atan2(y, x) / rad;
      var lat = Math.atan2(z, Math.sqrt(x * x + y * y)) / rad;
      if (avant !== null) {
        while (lon - avant > 180) lon -= 360;
        while (lon - avant < -180) lon += 360;
      }
      avant = lon;
      points.push([lon, lat]);
    }
    return points;
  }

  function departCourant() { return donnees.departs[depart]; }

  function lignesGeoJSON() {
    var o = departCourant();
    return {
      type: "FeatureCollection",
      features: donnees.destinations.filter(montre).map(function (d) {
        return {
          type: "Feature",
          properties: { id: d.id, avenir: seulementAvenir(d) ? 1 : 0,
                        choisie: d.id === destChoisie ? 1 : 0 },
          geometry: { type: "LineString", coordinates: arc([o.lon, o.lat], [d.lon, d.lat]) },
        };
      }),
    };
  }

  function pointsGeoJSON() {
    return {
      type: "FeatureCollection",
      features: donnees.destinations.filter(montre).map(function (d) {
        return {
          type: "Feature",
          properties: { id: d.id, avenir: seulementAvenir(d) ? 1 : 0,
                        nb: lignesOuvertes(d).length, nom: dansLaLangue(d.v) },
          geometry: { type: "Point", coordinates: [d.lon, d.lat] },
        };
      }),
    };
  }

  function departGeoJSON() {
    var o = departCourant();
    return { type: "FeatureCollection", features: [{ type: "Feature",
      properties: { nom: dansLaLangue(o.n) },
      geometry: { type: "Point", coordinates: [o.lon, o.lat] } }] };
  }

  function rafraichirCarte() {
    if (!carte || !carte.getSource("lignes")) return;
    carte.getSource("lignes").setData(lignesGeoJSON());
    carte.getSource("points").setData(pointsGeoJSON());
    carte.getSource("depart").setData(departGeoJSON());
  }

  function ajouterCouches() {
    var satellite = !!(fondActuel && fondActuel.satellite);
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
    carte.addSource("lignes", { type: "geojson", data: lignesGeoJSON() });
    carte.addSource("points", { type: "geojson", data: pointsGeoJSON() });
    carte.addSource("depart", { type: "geojson", data: departGeoJSON() });

    /* Les lignes ouvertes, d'un trait plein ; la ligne choisie, plus épaisse. */
    carte.addLayer({
      id: "lignes", type: "line", source: "lignes",
      filter: ["==", ["get", "avenir"], 0],
      layout: { "line-cap": "round" },
      paint: {
        "line-color": COULEUR_LIGNE,
        "line-width": ["case", ["==", ["get", "choisie"], 1], 3, 1.2],
        "line-opacity": ["case", ["==", ["get", "choisie"], 1], 1, 0.55],
      },
    });
    /* Les lignes à venir : pointillés orange. */
    carte.addLayer({
      id: "lignes-avenir", type: "line", source: "lignes",
      filter: ["==", ["get", "avenir"], 1],
      paint: {
        "line-color": COULEUR_AVENIR,
        "line-width": ["case", ["==", ["get", "choisie"], 1], 3, 1.6],
        "line-dasharray": [2, 2],
      },
    });
    carte.addLayer({
      id: "points", type: "circle", source: "points",
      paint: {
        "circle-radius": ["interpolate", ["linear"], ["zoom"], 1, 3, 5, 5, 10, 7],
        "circle-color": ["case", ["==", ["get", "avenir"], 1], "#ffffff", COULEUR_LIGNE],
        "circle-stroke-color": ["case", ["==", ["get", "avenir"], 1], COULEUR_AVENIR, "#ffffff"],
        "circle-stroke-width": 1.5,
      },
    });
    carte.addLayer({
      id: "points-noms", type: "symbol", source: "points", minzoom: 4,
      layout: {
        "text-field": ["get", "nom"], "text-size": 12, "text-offset": [0, 1.1],
        "text-anchor": "top", "text-font": ["Noto Sans Regular"],
      },
      paint: { "text-color": "#ffffff", "text-halo-color": "rgba(0,0,0,0.75)", "text-halo-width": 1.4 },
    });
    carte.addLayer({
      id: "depart", type: "circle", source: "depart",
      paint: { "circle-radius": 8, "circle-color": "#0b4fb3",
               "circle-stroke-color": "#ffffff", "circle-stroke-width": 2.5 },
    });
    if (window.StatsMapsFrontieres && fondActuel && geoFrontieres) {
      window.StatsMapsFrontieres.poser(carte, "lignes");
    }
  }

  function construireCarte(fond) {
    carte = new maplibregl.Map({
      container: "carte",
      style: fabriquerFond(fond),
      bounds: [[-125, -30], [150, 65]],
      fitBoundsOptions: { padding: margesDuCadrage() },
      minZoom: 0.5,
      maxZoom: 14,
      attributionControl: false,
      dragRotate: false,
      pitchWithRotate: false,
      renderWorldCopies: true,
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
        '<a href="https://www.parisaeroport.fr/">Paris Aéroport</a> · ' +
        '<a href="https://www.wikidata.org/">Wikidata</a> · ' +
        '<a href="https://ourairports.com/">OurAirports</a> · ' +
        '<a href="https://www.naturalearthdata.com/">Natural Earth</a> · ' +
        '<a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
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

    ["points", "lignes", "lignes-avenir"].forEach(function (couche) {
      carte.on("mouseenter", couche, function () { carte.getCanvas().style.cursor = "pointer"; });
      carte.on("mouseleave", couche, function () { carte.getCanvas().style.cursor = ""; });
      carte.on("click", couche, function (e) {
        var f = e.features && e.features[0];
        if (f) ouvrirDestination(f.properties.id, false, couche === "points" ? null : e.lngLat);
      });
    });
  }

  function changerDeFond() {
    if (!carte) return;
    telechargerFond().then(function (fond) {
      carte.once("style.load", ajouterCouches);
      carte.setStyle(fabriquerFond(fond), { diff: false });
      if (window.StatsMapsSatellite) window.StatsMapsSatellite.montrerFond(!!(fond && fond.satellite));
    });
  }

  /* --- 4. La bulle d'une destination --------------------------------------- */

  /* « 2027-05-14 » -> « 14 mai 2027 » ; « 2027 » reste « 2027 ». */
  function dateLisible(d) {
    if (!/^\d{4}-\d{2}-\d{2}$/.test(d)) return d;
    var p = d.split("-");
    return new Date(Date.UTC(+p[0], +p[1] - 1, +p[2])).toLocaleDateString(
      langue, { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" });
  }

  /* « 2A 3 » -> « Terminaux 2A et 3 » ; « 2E » -> « Terminal 2E ».
     À Orly, les terminaux s'appellent « Orly 1 » à « Orly 4 » :
     « 1 3 » -> « Orly 1 et 3 ». */
  function terminaux(texte) {
    var liste = String(texte || "").split(" ").filter(Boolean);
    if (!liste.length) return "";  /* Beauvais : pas de terminal par ligne */
    var fin = liste.length < 2 ? liste.join("") :
      liste.slice(0, -1).join(", ") + " " + t("hotels_et") + " " + liste[liste.length - 1];
    var mot = departCourant().t;
    if (mot) return mot + " " + fin;
    return t(liste.length < 2 ? "vols_terminal" : "vols_terminaux") + " " + fin;
  }

  function contenuDeLaBulle(d) {
    var o = departCourant();
    var html = '<div class="bulle-vol">' +
      '<div class="bulle-vol__ville">' + echapper(dansLaLangue(d.v)) + '</div>' +
      '<div class="bulle-vol__lieu"><span class="drapeau" aria-hidden="true">' +
        drapeauDuPays(d.iso) + drapeauImage(TERRITOIRES.drapeau(d.terr)) + '</span> ' + echapper(nomDuPays(d.iso)) + '</div>' +
      '<div class="bulle-vol__aeroport">' + echapper(dansLaLangue(d.a)) +
        ' <span class="bulle-vol__code">' + echapper(d.id) + '</span></div>' +
      '<div class="bulle-vol__titre">' + echapper(t("vols_depuis").replace("{a}", dansLaLangue(o.n))) + '</div>';
    var ouvertes = lignesOuvertes(d);
    if (ouvertes.length) {
      html += '<ul class="bulle-vol__compagnies">' + ouvertes.map(function (l) {
        return '<li>' + logoHTML(l[0], "logo-compagnie") +
          '<span class="bulle-vol__nom">' + echapper(nomCompagnie(l[0])) + '</span>' +
          '<span class="bulle-vol__terminal">' + echapper(terminaux(l[1])) + '</span></li>';
      }).join("") + '</ul>';
    }
    var avenir = lignesAvenir(d);
    if (avenir.length) {
      html += '<div class="bulle-vol__titre est-avenir">' + echapper(t("vols_a_venir")) + '</div>' +
        '<ul class="bulle-vol__compagnies">' + avenir.map(function (l) {
          var quand = /^\d{4}$/.test(l.d) ? t("vols_prevu_annee").replace("{d}", l.d)
                                          : t("vols_prevu_le").replace("{d}", dateLisible(l.d));
          return '<li>' + (l.c ? logoHTML(l.c, "logo-compagnie") : '<span class="logo-compagnie est-sans-logo">?</span>') +
            '<span class="bulle-vol__nom">' + echapper(l.c ? nomCompagnie(l.c) : t("vols_compagnie_inconnue")) +
            '<small>' + echapper(quand) + ' · <a href="' + echapper(l.src) +
            '" target="_blank" rel="noopener">' + echapper(t("vols_source")) + ' ↗</a></small></span></li>';
        }).join("") + '</ul>';
    }
    return html + '</div>';
  }

  function ouvrirDestination(id, voler, ou) {
    var d = destParId[id];
    if (!d) return;
    destChoisie = id;
    if (bulle) bulle.remove();
    bulle = new maplibregl.Popup({ offset: 10, maxWidth: "300px", focusAfterOpen: false })
      .setLngLat(ou || [d.lon, d.lat])
      .setHTML(contenuDeLaBulle(d))
      .addTo(carte);
    bulle.on("close", function () {
      if (destChoisie === id) { destChoisie = null; dessinerListe(); rafraichirCarte(); }
    });
    if (voler) {
      var o = departCourant();
      var points = arc([o.lon, o.lat], [d.lon, d.lat]);
      var b = points.reduce(function (acc, p) {
        return [[Math.min(acc[0][0], p[0]), Math.min(acc[0][1], p[1])],
                [Math.max(acc[1][0], p[0]), Math.max(acc[1][1], p[1])]];
      }, [[999, 999], [-999, -999]]);
      carte.fitBounds(b, { padding: margesDuCadrage(), maxZoom: 7, speed: 1.2 });
      if (window.innerWidth <= 860) fermerTiroir();
    }
    rafraichirCarte();
    dessinerListe();
  }

  /* --- 5. Le panneau de gauche (filtres et liste) -------------------------- */

  var panneau = {
    titre: document.getElementById("titre-panneau"),
    soustitre: document.getElementById("compteur-pays"),
    recherche: document.getElementById("recherche"),
    liste: document.getElementById("classement"),
    onglets: document.getElementById("criteres"),
    source: document.getElementById("source"),
    retour: document.getElementById("retour"),
  };

  /* Les compagnies qui partent de l'aéroport choisi, avec leur nombre de
     destinations, de la plus grande à la plus petite. */
  function compagniesDuDepart() {
    var nb = {};
    donnees.destinations.forEach(function (d) {
      ((d.de || {})[depart] || []).forEach(function (l) { nb[l[0]] = (nb[l[0]] || 0) + 1; });
      ((d.av || {})[depart] || []).forEach(function (l) { if (l.c) nb[l.c] = nb[l.c] || 0; });
    });
    return Object.keys(nb).sort(function (a, b) {
      return nb[b] - nb[a] || nomCompagnie(a).localeCompare(nomCompagnie(b), langue);
    }).map(function (c) { return [c, nb[c]]; });
  }

  var aeroportsOuvert = false;
  var compagniesOuvert = false;
  var filtreCompagnie = "";
  function changer() {
    /* Une destination que le nouvel aéroport ne dessert pas : on ferme sa bulle. */
    if (bulle && destChoisie && !montre(destParId[destChoisie])) {
      var b = bulle;
      bulle = null;
      destChoisie = null;
      b.remove();
    }
    fabriquerOnglets();
    dessinerListe();
    rafraichirCarte();
    if (bulle && destChoisie) bulle.setHTML(contenuDeLaBulle(destParId[destChoisie]));
  }

  function fabriquerOnglets() {
    var o = panneau.onglets;
    o.className = "choix-chaines" + (compagniesOuvert ? " est-ouvert" : "") + (aeroportsOuvert ? " est-ouvert-cat" : "");
    o.innerHTML = "";
    var ligne = document.createElement("div");
    ligne.className = "choix-chaines__ligne";

    /* La case « Aéroports » : CDG ou Orly. */
    var bA = document.createElement("button");
    bA.type = "button";
    bA.className = "choix-chaines__bouton choix-chaines__bouton--cat";
    bA.setAttribute("aria-expanded", aeroportsOuvert ? "true" : "false");
    bA.innerHTML = '<span>' + echapper(t("vols_aeroports")) + '</span><span class="choix-chaines__compte"></span>' +
      '<span class="choix-chaines__fleche choix-chaines__fleche--cat" aria-hidden="true">▾</span>';
    bA.addEventListener("click", function () {
      aeroportsOuvert = !aeroportsOuvert;
      if (aeroportsOuvert) compagniesOuvert = false;
      fabriquerOnglets();
    });
    ligne.appendChild(bA);

    var toutes = compagniesDuDepart();
    var visibles = toutes.filter(function (c) { return !compagniesCachees[c[0]]; }).length;
    var bC = document.createElement("button");
    bC.type = "button";
    bC.className = "choix-chaines__bouton";
    bC.setAttribute("aria-expanded", compagniesOuvert ? "true" : "false");
    bC.innerHTML = '<span>' + echapper(t("vols_compagnies")) + '</span>' +
      '<span class="choix-chaines__compte">' + (visibles === toutes.length ? "" : visibles + "/" + toutes.length) +
      '</span><span class="choix-chaines__fleche" aria-hidden="true">▾</span>';
    bC.addEventListener("click", function () {
      compagniesOuvert = !compagniesOuvert;
      if (compagniesOuvert) aeroportsOuvert = false;
      filtreCompagnie = "";
      fabriquerOnglets();
    });
    ligne.appendChild(bC);

    var avenir = document.createElement("label");
    avenir.className = "choix-chaines__chantiers";
    avenir.innerHTML = '<input type="checkbox"' + (voirAvenir ? " checked" : "") + '>' + echapper(t("vols_a_venir"));
    avenir.querySelector("input").addEventListener("change", function (e) {
      voirAvenir = e.target.checked;
      changer();
    });
    ligne.appendChild(avenir);
    o.appendChild(ligne);

    if (aeroportsOuvert) {
      var ulA = document.createElement("ul");
      ulA.className = "choix-chaines__liste choix-chaines__liste--cat";
      Object.keys(donnees.departs).forEach(function (code) {
        var a = donnees.departs[code];
        var nb = donnees.destinations.filter(function (d) { return (d.de || {})[code] && d.de[code].length; }).length;
        var li = document.createElement("li");
        li.innerHTML = '<label><input type="radio" name="depart"' + (code === depart ? " checked" : "") + '>' +
          '<span class="choix-chaines__nom">' + drapeauImage("🇫🇷") + echapper(dansLaLangue(a.n)) + ' (' + code + ')</span>' +
          '<span class="choix-chaines__nb">' + nb + '</span></label>';
        li.querySelector("input").addEventListener("change", function () { depart = code; changer(); });
        ulA.appendChild(li);
      });
      var bientot = document.createElement("li");
      bientot.className = "est-hors-categorie";
      bientot.innerHTML = '<label><span class="choix-chaines__nom">' + echapper(t("vols_autres_bientot")) + '</span></label>';
      ulA.appendChild(bientot);
      o.appendChild(ulA);
    }
    if (!compagniesOuvert) return;

    var tout = document.createElement("div");
    tout.className = "choix-chaines__tout";
    [["hotels_tout_cocher", false], ["hotels_tout_decocher", true]].forEach(function (x) {
      var b = document.createElement("button");
      b.type = "button";
      b.textContent = t(x[0]);
      b.addEventListener("click", function () {
        toutes.forEach(function (c) { compagniesCachees[c[0]] = x[1]; });
        changer();
      });
      tout.appendChild(b);
    });
    o.appendChild(tout);

    var champ = document.createElement("input");
    champ.type = "search";
    champ.className = "panneau__recherche choix-chaines__cherche";
    champ.placeholder = t("vols_chercher_compagnie");
    champ.value = filtreCompagnie;
    champ.setAttribute("aria-label", t("vols_chercher_compagnie"));
    o.appendChild(champ);

    function seulement(liste) {
      toutes.forEach(function (c) { compagniesCachees[c[0]] = liste.indexOf(c[0]) < 0; });
      filtreCompagnie = "";
      changer();
    }
    function trouvees() {
      var c = sansAccents(filtreCompagnie.trim());
      return toutes.map(function (x) { return x[0]; }).filter(function (code) {
        return !c || sansAccents(nomCompagnie(code) + " " + code).indexOf(c) >= 0;
      });
    }
    var ul = document.createElement("ul");
    ul.className = "choix-chaines__liste";
    function filtrer() {
      var ok = trouvees();
      Array.prototype.forEach.call(ul.children, function (li) {
        li.hidden = ok.indexOf(li.getAttribute("data-c")) < 0;
      });
    }
    champ.addEventListener("input", function () { filtreCompagnie = champ.value; filtrer(); });
    champ.addEventListener("keydown", function (e) {
      if (e.key === "Enter") { e.preventDefault(); var ok = trouvees(); if (ok.length) seulement(ok); }
    });

    toutes.forEach(function (x) {
      var code = x[0];
      var pays = TERRITOIRES.pays((donnees.compagnies[code] || {}).iso);
      var li = document.createElement("li");
      li.setAttribute("data-c", code);
      li.innerHTML = '<label><input type="checkbox"' + (compagniesCachees[code] ? "" : " checked") + '>' +
        logoHTML(code, "logo-compagnie logo-compagnie--petit") +
        '<span class="choix-chaines__nom">' + (pays ? drapeauDuPays(pays) : "") + echapper(nomCompagnie(code)) + '</span>' +
        '<span class="choix-chaines__nb">' + x[1] + '</span></label>' +
        '<button type="button" class="choix-chaines__seule">' + echapper(t("vols_seulement")) + '</button>';
      li.querySelector("input").addEventListener("change", function (e) {
        compagniesCachees[code] = !e.target.checked;
        changer();
      });
      li.querySelector("button").addEventListener("click", function () { seulement([code]); });
      ul.appendChild(li);
    });
    o.appendChild(ul);
    filtrer();
    if (filtreCompagnie) { champ.focus(); champ.setSelectionRange(champ.value.length, champ.value.length); }
  }

  function dessinerListe() {
    var cherche = sansAccents(panneau.recherche.value.trim());
    var liste = donnees.destinations.filter(function (d) {
      if (!montre(d)) return false;
      if (!cherche) return true;
      var noms = lignesOuvertes(d).map(function (l) { return nomCompagnie(l[0]) + " " + l[0]; });
      return sansAccents([d.id, d.v.fr, d.v.en, d.a.fr, d.a.en, nomDuPays(d.iso),
                          (paysParIso[d.iso] || {}).en, TERRITOIRES.noms(d.terr)].concat(noms).join(" ")).indexOf(cherche) >= 0;
    });

    var parPays = {};
    liste.forEach(function (d) { (parPays[d.iso] = parPays[d.iso] || []).push(d); });
    var pays = Object.keys(parPays).sort(function (a, b) {
      return nomDuPays(a).localeCompare(nomDuPays(b), langue);
    });

    panneau.liste.innerHTML = "";
    if (!liste.length) {
      var vide = document.createElement("li");
      vide.className = "classement__vide";
      vide.textContent = t("vols_rien_trouve");
      panneau.liste.appendChild(vide);
    }
    pays.forEach(function (iso) {
      var li = document.createElement("li");
      li.className = "classement__pays classement__pays--titre";
      li.innerHTML = '<span class="drapeau" aria-hidden="true">' + drapeauDuPays(iso) + '</span>' +
        '<span class="nom">' + echapper(nomDuPays(iso)) + '</span>' +
        '<span class="valeur">' + parPays[iso].length + '</span>';
      panneau.liste.appendChild(li);
      parPays[iso].sort(function (a, b) {
        return dansLaLangue(a.v).localeCompare(dansLaLangue(b.v), langue) || a.id.localeCompare(b.id);
      }).forEach(function (d) { panneau.liste.appendChild(ligneDestination(d)); });
    });

    var montrees = donnees.destinations.filter(montre);
    var nbComp = {};
    montrees.forEach(function (d) { lignesOuvertes(d).forEach(function (l) { nbComp[l[0]] = 1; }); });
    var nbC = Object.keys(nbComp).length;
    panneau.soustitre.textContent = t(nbC === 1 ? "vols_compteur_une" : "vols_compteur")
      .replace("{a}", dansLaLangue(departCourant().n))
      .replace("{n}", montrees.filter(function (d) { return !seulementAvenir(d); }).length)
      .replace("{c}", nbC);
  }

  /* Une ligne de la liste : la ville (et son aéroport en petit), puis les
     logos des compagnies qui y vont (quatre au plus, puis « +2 »). */
  function ligneDestination(d) {
    var li = document.createElement("li");
    li.className = "classement__ville ligne-vol" + (destChoisie === d.id ? " est-choisi" : "");
    var ouvertes = lignesOuvertes(d);
    var logos = ouvertes.slice(0, 4).map(function (l) {
      return logoHTML(l[0], "logo-compagnie logo-compagnie--petit");
    }).join("") + (ouvertes.length > 4 ? '<span class="ligne-vol__plus">+' + (ouvertes.length - 4) + '</span>' : "");
    if (!ouvertes.length) logos = '<span class="ligne-vol__avenir">' + echapper(t("vols_a_venir_court")) + '</span>';
    li.innerHTML =
      '<span class="nom">' + echapper(dansLaLangue(d.v)) +
        '<small>' + echapper(dansLaLangue(d.a)) + ' · ' + echapper(d.id) + '</small></span>' +
      '<span class="ligne-vol__logos">' + logos + '</span>';
    li.addEventListener("click", function () { ouvrirDestination(d.id, true); });
    return li;
  }

  function fermerTiroir() {
    var bouton = document.getElementById("bouton-panneau");
    var boite = document.getElementById("panneau");
    if (!boite || !boite.classList.contains("est-ouvert")) return;
    boite.classList.remove("est-ouvert");
    bouton.setAttribute("aria-expanded", "false");
    bouton.textContent = "☰ " + t("vols_titre");
  }

  function brancherTiroir() {
    var bouton = document.getElementById("bouton-panneau");
    var boite = document.getElementById("panneau");
    if (!bouton || !boite) return;
    bouton.textContent = "☰ " + t("vols_titre");
    bouton.addEventListener("click", function () {
      var ouvert = boite.classList.toggle("est-ouvert");
      bouton.setAttribute("aria-expanded", ouvert ? "true" : "false");
      bouton.textContent = ouvert ? "✕" : "☰ " + t("vols_titre");
    });
  }

  /* --- 6. Démarrage -------------------------------------------------------- */

  function demarrer() {
    var chargement = document.getElementById("chargement");
    chargement.textContent = t("chargement");

    Promise.all([charger("data/lignes-aeriennes/lignes.json"), charger("data/pays.json"),
                 telechargerFond(),
                 charger("data/frontieres.json").catch(function () { return null; })])
      .then(function (r) {
        donnees = r[0];
        donnees.destinations.forEach(function (d) {
          destParId[d.id] = d;
          TERRITOIRES.ranger(d, "iso", d.lon, d.lat);
        });
        r[1].features.forEach(function (f) { paysParIso[f.properties.iso] = f.properties; });
        geoFrontieres = r[3] || r[1];

        panneau.retour.hidden = true;
        panneau.recherche.placeholder = t("vols_recherche");
        panneau.recherche.addEventListener("input", dessinerListe);
        panneau.source.innerHTML = t("vols_source_pied").replace("{maj}", dateLisible(donnees.maj));

        fabriquerOnglets();
        dessinerListe();
        brancherTiroir();
        construireCarte(r[2]);
        chargement.hidden = true;
      })
      .catch(function (e) {
        console.error("[StatsMaps] lignes aériennes :", e);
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
