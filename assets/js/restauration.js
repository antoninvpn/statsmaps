/* ==========================================================================
   restauration.js — le moteur de la carte des restaurants (rubrique Voyage).

   Demande d'Antonin (26/12/2026) : un point par restaurant, avec le logo de
   sa chaîne, en commençant par The Ivy (data/restauration/restaurants.json,
   écrit par scripts/build_restauration.py).

   Un clic ouvre une bulle : adresse, chaîne et propriétaire, cuisine,
   horaires, téléphone, site officiel et réservation.

   Les très grandes chaînes (McDonald's et Starbucks : 40 000 chacune, KFC : 22 000) ont leur propre
   fichier de points, et leurs fiches arrivent au clic, par paquets : voir
   scripts/build_mcdonalds.py, build_starbucks.py et build_kfc.py. De loin, elles sont en points de couleur ; le
   logo apparaît en s'approchant.

   Même présentation que les cartes des marques et des hôtels. Tout ce qui
   concerne une chaîne ou un restaurant est dans le fichier de données : pour
   en ajouter, rien à changer ici.

   Déroulé du fichier :
     1. Réglages et petits outils
     2. Le fond de carte
     3. La carte et ses logos
     4. La bulle d'un restaurant
     5. Le panneau de gauche (filtres et liste)
     6. Démarrage
   ========================================================================== */

(function () {
  "use strict";

  /* --- 1. Réglages et petits outils ---------------------------------------- */

  var HAUTEUR_TUILE = 72;      /* en pixels d'écran Retina : 36 à l'affichage */
  var ZOOM_LOGOS = 10;         /* grandes chaînes : des points avant, le logo après */
  var LONGUE_LISTE = 400;      /* au-delà, les pays de la liste sont repliés */
  var LIGNES_PAR_PAYS = 200;   /* et un pays déplié montre au plus tant de lignes */
  var ZOOM_RESTAURANT = 15;    /* le zoom auquel on arrive sur un restaurant */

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
      .replace(/[̀-ͯ]/g, "").toLowerCase()
      .replace(/[‘’´`]/g, "'");   /* « McDonald’s » et « McDonald's » */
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
  var chaines = [];            /* les chaînes de restaurants.json */
  var chaineParId = {};
  var restaurants = [];        /* les restaurants de restaurants.json */
  var restaurantParId = {};
  var paysParIso = {};         /* "FRA" -> {fr, en, d (drapeau)} */
  var geoFrontieres = null;
  var bulle = null;
  var choisi = null;
  /* Ce qui est décoché dans les cases « Cuisines » et « Chaînes ». */
  var chainesCachees = {};
  var cuisinesCachees = {};

  function chaineDe(r) {
    return chaineParId[r.c];
  }

  function montre(r) {
    return !chainesCachees[r.c] && !cuisinesCachees[chaineDe(r).cuisine];
  }

  /* Un texte écrit une fois pour toutes, ou traduit ({fr: …, en: …}). */
  function traduit(texte) {
    return typeof texte === "string" ? texte : (texte[langue] || texte.en);
  }

  function drapeau(emoji) {
    return emoji && window.StatsMapsDrapeau ? window.StatsMapsDrapeau(emoji) : "";
  }

  /* Aruba, Porto Rico… : rangés dans leur pays (voir territoires.js). */
  var TERRITOIRES = window.StatsMapsTerritoires;

  function nomDuPays(iso) {
    var p = paysParIso[iso] || {};
    return p[langue] || p.en || iso;
  }

  function fichierDuLogo(c) {
    return base + "data/restauration/logos/" + c.id + ".svg";
  }

  /* --- 2. Le fond de carte (le même que hotels.js) ------------------------- */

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
         lettres latines (sinon « United Kingdom » sur la carte française). */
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

  var logos = {};
  function chargerLogo(m) {
    return new Promise(function (ok) {
      var image = new Image();
      image.onload = function () { logos[m.id] = image; ok(); };
      /* Connexion coupée en route : on réessaie trois fois avant de renoncer,
         sinon la chaîne n'aurait qu'une tuile blanche. */
      var essais = 0;
      image.onerror = function () {
        essais += 1;
        if (essais > 3) { ok(); return; }
        setTimeout(function () { image.src = fichierDuLogo(m) + "?essai=" + essais; }, 300 * essais);
      };
      image.src = fichierDuLogo(m);
    });
  }

  /* Le logo d'une chaîne, en noir sur une tuile blanche aux coins arrondis.
     Sa taille suit sa forme : un sigle prend toute la hauteur, un nom
     écrit sur une ligne s'étale en largeur. */
  function dessinerTuile(m) {
    var image = logos[m.id];
    var H = HAUTEUR_TUILE, marge = 5, rayon = 10, interieur = 9;
    var rapport = image ? image.width / image.height : 1;
    var h = H - 2 * marge - 2 * interieur;
    var l = h * rapport;
    var largeurMax = 2.4 * H;   /* « THE IVY » est très long */
    if (l > largeurMax) { l = largeurMax; h = l / rapport; }
    var L = Math.round(Math.max(H, l + 2 * marge + 2 * interieur));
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
    if (image) {
      /* On garde la forme du logo et on la peint en noir. */
      var calque = document.createElement("canvas");
      calque.width = Math.ceil(l);
      calque.height = Math.ceil(h);
      var cc = calque.getContext("2d");
      cc.drawImage(image, 0, 0, l, h);
      if (m.logoPlein) {
        /* Un logo sans vide entre ses lettres (Texas Roadhouse) ferait une
           tache noire : ses couleurs claires deviennent transparentes. */
        var pixels = cc.getImageData(0, 0, calque.width, calque.height), d = pixels.data;
        for (var i = 0; i < d.length; i += 4) {
          var clarte = (0.3 * d[i] + 0.59 * d[i + 1] + 0.11 * d[i + 2]) / 255;
          d[i + 3] *= Math.max(0, Math.min(1, (0.72 - clarte) / 0.25));
        }
        cc.putImageData(pixels, 0, 0);
      }
      cc.globalCompositeOperation = "source-in";
      cc.fillStyle = "#16191d";
      cc.fillRect(0, 0, l, h);
      c.drawImage(calque, (L - l) / 2, (H - h) / 2);
    }
    return c.getImageData(0, 0, L, H);
  }

  var TAILLES = [[0.5, 0.55], [4, 0.75], [8, 1]];   /* zoom, taille du logo */
  function auZoom(paliers, zoom) {
    if (zoom <= paliers[0][0]) return paliers[0][1];
    for (var i = 1; i < paliers.length; i++) {
      var a = paliers[i - 1], b = paliers[i];
      if (zoom <= b[0]) return a[1] + (b[1] - a[1]) * (zoom - a[0]) / (b[0] - a[0]);
    }
    return paliers[paliers.length - 1][1];
  }

  /* Les restaurants d'un même bâtiment ou voisins de porte (The Ivy et The
     Ivy Asia le sont souvent) sont rangés l'un au-dessus de l'autre, sinon un
     seul se verrait. */
  var decalages = {};
  /* Les voisins possibles d'un restaurant : ceux des cases d'à côté (un
     millième de degré, 110 m), et pas les 39 000. */
  function rangerParCase(liste) {
    var cases = {};
    liste.forEach(function (r) {
      var cle = Math.floor(r.lon * 1000) + "/" + Math.floor(r.lat * 1000);
      (cases[cle] = cases[cle] || []).push(r);
    });
    return function (r) {
      var x = Math.floor(r.lon * 1000), y = Math.floor(r.lat * 1000), autour = [];
      for (var i = x - 2; i <= x + 2; i++) {
        for (var j = y - 1; j <= y + 1; j++) {
          var ici = cases[i + "/" + j];
          if (ici) autour = autour.concat(ici);
        }
      }
      return autour.sort(function (a, b) { return a.rang - b.rang; });
    };
  }

  function memeBatiment(a, b) {
    var dx = (a.lon - b.lon) * Math.cos(a.lat * Math.PI / 180), dy = a.lat - b.lat;
    return Math.sqrt(dx * dx + dy * dy) * 111000 < 40;   /* mètres */
  }

  function calculerDecalages() {
    decalages = {};
    var visibles = restaurants.filter(montre);
    var autour = rangerParCase(visibles);
    visibles.forEach(function (r) {
      var voisins = autour(r).filter(function (v) { return memeBatiment(r, v); });
      if (voisins.length < 2) return;
      decalages[r.id] = (voisins.indexOf(r) - (voisins.length - 1) / 2) * 37;
    });
  }

  function restaurantsGeoJSON() {
    calculerDecalages();
    return {
      type: "FeatureCollection",
      features: restaurants.filter(montre).map(function (r) {
        return { type: "Feature", properties: { id: r.id, c: r.c, g: chaineDe(r).couleur ? 1 : 0,
                                               /* m : pour mêler les points des chaînes */
                                               m: (r.rang * 7919) % 1009,
                                               o: [0, decalages[r.id] || 0] },
                 geometry: { type: "Point", coordinates: [r.lon, r.lat] } };
      }),
    };
  }

  function ajouterCouches() {
    var satellite = !!(fondActuel && fondActuel.satellite);
    chaines.forEach(function (c) {
      if (!carte.hasImage("chaine-" + c.id)) {
        carte.addImage("chaine-" + c.id, dessinerTuile(c), { pixelRatio: 2 });
      }
    });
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
    carte.addSource("restaurants", { type: "geojson", data: restaurantsGeoJSON() });
    /* Les grandes chaînes vues de loin : un point par restaurant. */
    var couleurs = ["match", ["get", "c"]];
    chaines.forEach(function (c) { if (c.couleur) couleurs.push(c.id, c.couleur); });
    couleurs.push("#ffffff");
    carte.addLayer({
      id: "restaurants-points", type: "circle", source: "restaurants", maxzoom: ZOOM_LOGOS,
      filter: ["==", ["get", "g"], 1],
      /* Mêlés : sinon la dernière chaîne lue cacherait toutes les autres. */
      layout: { "circle-sort-key": ["get", "m"] },
      paint: {
        "circle-color": couleurs.length > 3 ? couleurs : "#ffffff",
        "circle-radius": ["interpolate", ["linear"], ["zoom"], 1, 1.3, 4, 2.2, 7, 4, 10, 7],
        "circle-stroke-color": "#3a2a00",
        "circle-stroke-width": ["interpolate", ["linear"], ["zoom"], 1, 0.15, 4, 0.5, 8, 1],
      },
    });
    carte.addLayer({
      id: "restaurants-grandes", type: "symbol", source: "restaurants", minzoom: ZOOM_LOGOS,
      filter: ["==", ["get", "g"], 1],
      layout: {
        "icon-image": ["concat", "chaine-", ["get", "c"]],
        "icon-size": ["interpolate", ["linear"], ["zoom"], 10, 0.65, 14, 1],
        "icon-offset": ["array", "number", 2, ["get", "o"]],
        "icon-allow-overlap": true,
      },
    });
    carte.addLayer({
      id: "restaurants", type: "symbol", source: "restaurants",
      filter: ["==", ["get", "g"], 0],
      layout: {
        "icon-image": ["concat", "chaine-", ["get", "c"]],
        "icon-size": ["interpolate", ["linear"], ["zoom"]].concat(
          TAILLES[0], TAILLES[1], TAILLES[2]),
        "icon-offset": ["array", "number", 2, ["get", "o"]],
        "icon-allow-overlap": true,
      },
    });
    if (window.StatsMapsFrontieres && fondActuel && geoFrontieres) {
      window.StatsMapsFrontieres.poser(carte, "restaurants-points");
    }
  }

  /* Après une case cochée ou décochée. */
  function redessinerCarte() {
    if (!carte || !carte.getSource("restaurants")) return;
    carte.getSource("restaurants").setData(restaurantsGeoJSON());
    if (choisi && !montre(restaurantParId[choisi]) && bulle) bulle.remove();
  }

  /* Au départ, le monde s'il y a une chaîne mondiale ; sinon la région où il
     y a le plus de restaurants. */
  function cadre() {
    if (chaines.some(function (c) { return c.points; })) return [[-125, -42], [155, 64]];
    var ici = [];
    restaurants.forEach(function (centre) {
      var autour = restaurants.filter(function (r) {
        return Math.abs(r.lon - centre.lon) < 25 && Math.abs(r.lat - centre.lat) < 15;
      });
      if (autour.length > ici.length) ici = autour;
    });
    var lons = ici.map(function (r) { return r.lon; });
    var lats = ici.map(function (r) { return r.lat; });
    return [[Math.min.apply(null, lons) - 1, Math.min.apply(null, lats) - 0.5],
            [Math.max.apply(null, lons) + 1, Math.max.apply(null, lats) + 0.5]];
  }

  function construireCarte(fond) {
    carte = new maplibregl.Map({
      container: "carte",
      style: fabriquerFond(fond),
      bounds: cadre(),
      fitBoundsOptions: { padding: margesDuCadrage(), maxZoom: 6 },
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
        '<a href="https://www.alltheplaces.xyz/">All The Places</a> · ' +
        '<a href="https://overturemaps.org/">Overture Maps</a> · ' +
        '<a href="https://www.geonames.org/">GeoNames</a>',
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

    var COUCHES = ["restaurants", "restaurants-grandes", "restaurants-points"];
    COUCHES.forEach(function (couche) {
      carte.on("mouseenter", couche, function () { carte.getCanvas().style.cursor = "pointer"; });
      carte.on("mouseleave", couche, function () { carte.getCanvas().style.cursor = ""; });
    });
    /* Un seul écouteur pour les trois couches : celle du dessus l'emporte. */
    carte.on("click", function (e) {
      var couches = COUCHES.filter(function (c) { return carte.getLayer(c); });
      if (!couches.length) return;
      var f = carte.queryRenderedFeatures(e.point, { layers: couches })[0];
      if (!f) {
        /* De loin, les points sont minuscules : on prend le plus proche du
           clic, à 9 pixels au plus. */
        var x = e.point.x, y = e.point.y, dmin = Infinity;
        carte.queryRenderedFeatures([[x - 9, y - 9], [x + 9, y + 9]], { layers: couches })
          .forEach(function (g) {
            var p = carte.project(g.geometry.coordinates);
            var d = Math.pow(p.x - x, 2) + Math.pow(p.y - y, 2);
            if (d < dmin) { dmin = d; f = g; }
          });
      }
      if (f) ouvrirRestaurant(f.properties.id, false);
    });
    carte.on("zoom", placerLaBulle);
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

  /* --- 4. La bulle d'un restaurant ----------------------------------------- */

  /* Quick n'a pas le même propriétaire en France, en Belgique et au Maroc. */
  function proprioDe(c, iso) {
    return (c.proprioPays && c.proprioPays[iso]) || c.proprio;
  }

  /* « 🇦🇪 DIAFA (majoritaire), 🇦🇪 International Holding Company » : du plus
     proche au plus lointain. Un nombre en troisième position est une part. */
  function proprietaires(c, iso) {
    return proprioDe(c, iso).map(function (p) {
      var part = !p[2] ? "" : p[2].toLocaleString(langue) + (langue === "fr" ? "\u00a0% " : "% ");
      return echapper(part) + drapeau(p[0]) + echapper(traduit(p[1]));
    }).join(", ");
  }

  function ligneDeBulle(titre, contenu) {
    return '<div class="bulle-hotel__chaine">' + echapper(t(titre)) + " " + contenu + '</div>';
  }

  /* Les horaires sont écrits [premier jour, dernier jour, ouverture, fermeture],
     lundi = 0, avec l'ouverture et la fermeture du soir à la suite si le
     restaurant ferme l'après-midi. Les noms des jours viennent du navigateur, dans sa langue. */
  function nomDuJour(j) {
    /* Le 1er janvier 2024 était un lundi. */
    return new Date(Date.UTC(2024, 0, 1 + j))
      .toLocaleDateString(langue, { weekday: "short", timeZone: "UTC" });
  }

  function horaires(r) {
    if (!r.h || !r.h.length) return "";
    return '<div class="bulle-hotel__titre">' + echapper(t("restos_horaires")) + '</div>' +
      '<table class="bulle-resto__horaires">' + r.h.map(function (x) {
        var jours = nomDuJour(x[0]) + (x[1] !== x[0] ? " – " + nomDuJour(x[1]) : "");
        return '<tr><th scope="row">' + echapper(jours) + '</th><td>' +
          echapper(x[2] === "00:00" && x[3] === "24:00" ? t("restos_jour_et_nuit")
                                                        : x[2] + " – " + x[3] + (x[4] ? ", " + x[4] + " – " + x[5] : "")) + '</td></tr>';
      }).join("") + '</table>' +
      '<div class="bulle-resto__note">' + echapper(t("restos_horaires_note")) + '</div>';
  }

  function contenuDeLaBulle(r) {
    var c = chaineDe(r);
    return '<div class="bulle-hotel">' +
      '<div class="bulle-hotel__entete">' +
        '<img class="bulle-hotel__logo bulle-marque__logo" src="' + fichierDuLogo(c) + '" alt="">' +
        '<div><div class="bulle-hotel__nom">' + echapper(r.n) + '</div>' +
        '<div class="bulle-hotel__lieu">' + drapeau((paysParIso[r.iso] || {}).d) + drapeau(TERRITOIRES.drapeau(r.terr)) + " " +
          echapper(traduit(r.v) + ", " + nomDuPays(r.iso)) + '</div></div>' +
      '</div>' +
      ligneDeBulle("restos_chaine", drapeau(c.d) + echapper(c.n) +
        ' <span class="bulle-hotel__groupe">(' + proprietaires(c, r.iso) + ')</span>') +
      ligneDeBulle("restos_cuisine", echapper(t("restos_cuisine_" + c.cuisine))) +
      (r.adresse ? ligneDeBulle("restos_adresse", '<span dir="auto">' + echapper(r.adresse) + '</span>') : "") +
      (r.tel ? ligneDeBulle("restos_tel", '<a href="tel:' + echapper(r.tel.replace(/\s/g, "")) + '">' +
        echapper(r.tel) + '</a>') : "") +
      (r.ferme ? '<div class="bulle-resto__note">' + echapper(t("restos_ferme")) + '</div>' : "") +
      horaires(r) +
      (r.approche ? '<div class="bulle-resto__note">' + echapper(t("restos_approche")) + '</div>' : "") +
      (r.lot && r.complet && !r.adresse && !r.h ? '<div class="bulle-resto__note">' +
        echapper(t("restos_position_seule")) + '</div>' : "") +
      (!r.url ? "" : '<a class="bulle-hotel__officiel bulle-marque__officiel" href="' + echapper(r.url) +
        '" target="_blank" rel="noopener">' + echapper(t(c.sansReservation ? "restos_site_seul" : "restos_site_officiel")) + ' ↗</a>') +
      /* OpenTable appartient à Booking Holdings, comme Booking.com et Agoda. */
      (r.opentable ? '<div class="bulle-hotel__titre">' + echapper(t("restos_reserver_sur")) + '</div>' +
        '<div class="bulle-hotel__sites"><a href="' + echapper(r.opentable) +
        '" target="_blank" rel="noopener">' + drapeau("🇺🇸") + 'OpenTable' +
        '<span class="bulle-hotel__groupe">(' + drapeau("🇺🇸") + 'Booking Holdings)</span></a></div>' : "") +
      /* Zenchef : le service de réservation que Buffalo Grill utilise. */
      (r.zenchef ? '<div class="bulle-hotel__titre">' + echapper(t("restos_reserver_table")) + '</div>' +
        '<div class="bulle-hotel__sites"><a href="' + echapper(r.zenchef) +
        '" target="_blank" rel="noopener">' + drapeau("🇫🇷") + 'Zenchef</a></div>' : "") +
      '</div>';
  }

  /* La bulle s'écarte du logo, dont la taille change avec le zoom. */
  function placerLaBulle() {
    if (!bulle || !choisi) return;
    var part = auZoom(TAILLES, carte.getZoom());
    var y = (decalages[choisi] || 0) * part, v = 18 * part, h = 44 * part;
    bulle.setOffset({
      "top": [0, y + v], "top-left": [0, y + v], "top-right": [0, y + v],
      "bottom": [0, y - v], "bottom-left": [0, y - v], "bottom-right": [0, y - v],
      "left": [h, y], "right": [-h, y], "center": [0, y],
    });
  }

  /* Après un clic sur un logo près du bord, la carte glisse juste assez pour
     que la fiche soit visible en entier. */
  function montrerTouteLaBulle() {
    var b = bulle.getElement().getBoundingClientRect();
    var c = carte.getContainer().getBoundingClientRect();
    var m = margesDuCadrage(), bas = 50;
    var dx = Math.max(0, b.right - (c.right - m.right)) || Math.min(0, b.left - (c.left + m.left));
    var dy = Math.max(0, b.bottom - (c.bottom - bas)) || Math.min(0, b.top - (c.top + m.top));
    if (dx || dy) carte.panBy([dx, dy], { duration: 300 });
  }

  /* La fiche d'un restaurant d'une grande chaîne : lue au premier clic, avec
     celles de son paquet. */
  var paquets = {};
  function completer(r) {
    if (!r.lot || r.complet) return Promise.resolve(r);
    if (!paquets[r.lot]) {
      paquets[r.lot] = charger("data/restauration/" + r.lot + ".json");
      paquets[r.lot].catch(function () { delete paquets[r.lot]; });
    }
    return paquets[r.lot].then(function (fiches) {
      var f = fiches[r.place];
      r.adresse = f[0]; r.tel = f[1]; r.h = f[2]; r.url = f[3]; r.approche = !!f[4]; r.complet = true;
      return r;
    });
  }

  /* Les points d'une grande chaîne (fichier de build_mcdonalds.py) deviennent
     des restaurants comme les autres. */
  function ajouterGrandeChaine(c, d) {
    var villes = d.villes.map(function (v) {
      return typeof v === "string" ? { fr: v, en: v } : { fr: v[0], en: v[1] };
    });
    Object.keys(d.points).forEach(function (iso) {
      d.points[iso].forEach(function (p, i) {
        restaurants.push({ id: c.id + "-" + iso + "-" + i, c: c.id, n: c.n,
          iso: TERRITOIRES.pays(iso), terr: TERRITOIRES.trouver(iso),
          lon: p[0], lat: p[1], v: villes[p[2]], rue: p[3],
          lot: c.points + "/" + iso + "-" + Math.floor(i / d.paquet), place: i % d.paquet });
      });
    });
  }

  function ouvrirRestaurant(id, voler) {
    var r = restaurantParId[id];
    if (!r || !carte) return;
    if (bulle) bulle.remove();
    choisi = id;
    bulle = new maplibregl.Popup({ maxWidth: "310px", focusAfterOpen: false })
      .setLngLat([r.lon, r.lat])
      .setHTML(contenuDeLaBulle(r))
      .addTo(carte);
    placerLaBulle();
    if (r.lot && !r.complet) {
      completer(r).then(function () {
        if (choisi !== id || !bulle) return;
        bulle.setHTML(contenuDeLaBulle(r));
        if (!voler) montrerTouteLaBulle();
      }).catch(function (e) { console.error("[StatsMaps] fiche :", e); });
    }
    bulle.on("close", function () {
      if (choisi === id) { choisi = null; dessinerListe(); }
    });
    if (voler) {
      carte.flyTo({ center: [r.lon, r.lat], zoom: Math.max(carte.getZoom(), ZOOM_RESTAURANT),
                    /* Plus haut que le milieu : la fiche, longue, s'ouvre dessous. */
                    offset: [0, -Math.round(carte.getContainer().clientHeight * 0.22)],
                    padding: margesDuCadrage(), speed: 1.2 });
      /* Sur téléphone, le panneau couvre la carte : on le referme. */
      if (window.innerWidth <= 860) fermerTiroir();
    } else {
      montrerTouteLaBulle();
    }
    dessinerListe();
  }

  /* --- 5. Le panneau de gauche (filtres et liste) -------------------------- */

  var panneau = {
    soustitre: document.getElementById("compteur-pays"),
    recherche: document.getElementById("recherche"),
    liste: document.getElementById("classement"),
    onglets: document.getElementById("criteres"),
    source: document.getElementById("source"),
    retour: document.getElementById("retour"),
  };

  /* Bien plus rapide que localeCompare sur des milliers de lignes. */
  var comparer = new Intl.Collator(langue).compare;

  /* Les types de cuisine présents sur la carte, dans l'ordre du fichier. */
  function cuisines() {
    return chaines.map(function (c) { return c.cuisine; }).filter(function (c, i, tout) {
      return tout.indexOf(c) === i;
    });
  }

  /* Les chaînes sont rangées par pays, dans l'ordre voulu par Antonin (le même
     que sur la carte des marques, voir ORDRE_PAYS dans marques.js), puis par nom. */
  var ORDRE_PAYS = ["🇨🇦", "🇺🇸", "🇮🇪", "🇬🇧", "🇮🇸", "🇳🇴", "🇸🇪", "🇫🇮", "🇩🇰", "🇩🇪", "🇳🇱", "🇧🇪", "🇨🇭", "🇫🇷", "🇪🇸", "🇵🇹", "🇮🇹", "🇲🇹", "🇺🇦", "🇮🇱", "🇦🇪", "🇮🇳", "🇨🇳", "🇰🇷", "🇯🇵", "🇹🇭", "🇸🇬", "🇦🇺", "🇧🇷"];
  function ordreDesChaines() {
    function rang(c) {
      var i = ORDRE_PAYS.indexOf(c.d.slice(0, 4));
      return i < 0 ? 900 : i;
    }
    return chaines.slice().sort(function (a, b) {
      return rang(a) - rang(b) || a.n.localeCompare(b.n, langue);
    });
  }

  function nombre(garder) {
    return restaurants.filter(garder).length;
  }

  var filtreChaine = "";       /* ce qui est écrit dans la case « Chaînes » */
  var caseOuverte = "";        /* "cat" (cuisines), "chaines" ou rien */

  function changer() {
    fabriquerFiltres();
    dessinerListe();
    redessinerCarte();
  }

  function boutonDeCase(nom, titre, visibles, total) {
    var b = document.createElement("button");
    b.type = "button";
    b.className = "choix-chaines__bouton" + (nom === "cat" ? " choix-chaines__bouton--cat" : "");
    b.setAttribute("aria-expanded", caseOuverte === nom ? "true" : "false");
    b.innerHTML = '<span>' + echapper(t(titre)) + '</span><span class="choix-chaines__compte">' +
      (visibles === total ? "" : visibles + "/" + total) + '</span>' +
      '<span class="choix-chaines__fleche' + (nom === "cat" ? " choix-chaines__fleche--cat" : "") +
      '" aria-hidden="true">▾</span>';
    b.addEventListener("click", function () {
      caseOuverte = caseOuverte === nom ? "" : nom;
      filtreChaine = "";
      fabriquerFiltres();
    });
    return b;
  }

  function ligneDeCase(cochee, contenu, quandChange) {
    var li = document.createElement("li");
    li.innerHTML = '<label><input type="checkbox"' + (cochee ? " checked" : "") + '>' +
      contenu + '</label>';
    li.querySelector("input").addEventListener("change", function (e) {
      quandChange(e.target.checked);
      changer();
    });
    return li;
  }

  function fabriquerFiltres() {
    var o = panneau.onglets;
    var types = cuisines();
    o.className = "choix-chaines" + (caseOuverte === "chaines" ? " est-ouvert" : "") +
      (caseOuverte === "cat" ? " est-ouvert-cat" : "");
    o.innerHTML = "";
    var ligne = document.createElement("div");
    ligne.className = "choix-chaines__ligne";
    ligne.appendChild(boutonDeCase("cat", "restos_cuisines",
      types.filter(function (c) { return !cuisinesCachees[c]; }).length, types.length));
    ligne.appendChild(boutonDeCase("chaines", "restos_chaines",
      chaines.filter(function (c) { return !chainesCachees[c.id]; }).length, chaines.length));
    o.appendChild(ligne);
    if (!caseOuverte) return;

    var ul = document.createElement("ul");
    ul.className = "choix-chaines__liste" + (caseOuverte === "cat" ? " choix-chaines__liste--cat" : "");
    if (caseOuverte === "cat") {
      types.forEach(function (c) {
        ul.appendChild(ligneDeCase(!cuisinesCachees[c],
          '<span class="choix-chaines__nom">' + echapper(t("restos_cuisine_" + c)) + '</span>' +
          '<span class="choix-chaines__nb">' +
            nombre(function (r) { return chaineDe(r).cuisine === c; }).toLocaleString(langue) + '</span>',
          function (oui) { cuisinesCachees[c] = !oui; }));
      });
      o.appendChild(ul);
      return;
    }

    var tout = document.createElement("div");
    tout.className = "choix-chaines__tout";
    [["hotels_tout_cocher", false], ["hotels_tout_decocher", true]].forEach(function (x) {
      var b = document.createElement("button");
      b.type = "button";
      b.textContent = t(x[0]);
      b.addEventListener("click", function () {
        chaines.forEach(function (c) { chainesCachees[c.id] = x[1]; });
        changer();
      });
      tout.appendChild(b);
    });
    o.appendChild(tout);

    /* Une ligne pour écrire la chaîne cherchée, comme sur la carte des hôtels
       (Antonin, 26/12/2026) : la liste se réduit à mesure ; « seule » (ou
       Entrée) n'affiche que celle-là. */
    var champ = document.createElement("input");
    champ.type = "search";
    champ.className = "panneau__recherche choix-chaines__cherche";
    champ.placeholder = t("hotels_chercher_chaine");
    champ.value = filtreChaine;
    champ.setAttribute("aria-label", t("hotels_chercher_chaine"));
    o.appendChild(champ);

    function seulement(liste) {
      chaines.forEach(function (c) { chainesCachees[c.id] = liste.indexOf(c.id) < 0; });
      filtreChaine = "";
      changer();
    }
    /* Sans les espaces ni les apostrophes : « mcdonalds » trouve McDonald’s. */
    function simple(texte) { return sansAccents(texte).replace(/[\s'.&-]/g, ""); }
    function trouvees() {
      var cherche = simple(filtreChaine);
      return chaines.filter(function (c) {
        return !cherche || [c.n].concat(c.surnoms || []).some(function (n) {
          return simple(n).indexOf(cherche) >= 0;
        });
      }).map(function (c) { return c.id; });
    }
    function filtrer() {
      var ok = trouvees();
      ul.className = "choix-chaines__liste" + (filtreChaine.trim() ? " est-filtre" : "");
      Array.prototype.forEach.call(ul.children, function (li) {
        li.hidden = ok.indexOf(li.getAttribute("data-c")) < 0;
      });
    }
    champ.addEventListener("input", function () { filtreChaine = champ.value; filtrer(); });
    champ.addEventListener("keydown", function (e) {
      if (e.key !== "Enter") return;
      e.preventDefault();
      var ok = trouvees();
      if (ok.length && filtreChaine.trim()) seulement(ok);
    });

    ordreDesChaines()
      .forEach(function (c) {
        var li = ligneDeCase(!chainesCachees[c.id],
          '<img class="ligne-hotel__logo" src="' + fichierDuLogo(c) + '" alt="">' +
          '<span class="choix-chaines__nom">' + drapeau(c.d) + echapper(c.n) + '</span>' +
          '<span class="choix-chaines__nb">' +
            nombre(function (r) { return r.c === c.id; }).toLocaleString(langue) + '</span>',
          function (oui) { chainesCachees[c.id] = !oui; });
        li.setAttribute("data-c", c.id);
        if (cuisinesCachees[c.cuisine]) li.className = "est-hors-categorie";
        var seule = document.createElement("button");
        seule.type = "button";
        seule.className = "choix-chaines__seule";
        seule.textContent = t("hotels_seulement");
        seule.addEventListener("click", function () { seulement([c.id]); });
        li.appendChild(seule);
        ul.appendChild(li);
      });
    o.appendChild(ul);
    filtrer();
    if (filtreChaine) { champ.focus(); champ.setSelectionRange(champ.value.length, champ.value.length); }
  }

  /* Tout ce que la recherche regarde : nom, chaîne, propriétaires, adresse… */
  function motsDe(r) {
    if (!r.mots) r.mots = ecrireMots(r);
    return r.mots;
  }

  function ecrireMots(r) {
    var c = chaineDe(r), p = paysParIso[r.iso] || {};
    return sansAccents([r.n, c.n, (c.surnoms || []).join(" "), proprioDe(c, r.iso).map(function (x) { return traduit(x[1]); }).join(" "),
      t("restos_cuisine_" + c.cuisine), traduit(r.v), r.v.en, r.rue || r.adresse,
      nomDuPays(r.iso), p.en, TERRITOIRES.noms(r.terr)].join(" "));
  }

  /* « starbucks nice » : une chaîne et une ville ensemble (Antonin, 30/12/2026).
     Chaque mot écrit doit commencer un mot du restaurant, dans n'importe quel
     ordre ; ainsi « nice » ne trouve pas « Venice ». */
  function enMots(texte) {
    return " " + texte.replace(/[\s'(),.;:\/·-]+/g, " ").trim();
  }

  function correspond(r, cherche, mots) {
    if (motsDe(r).indexOf(cherche) >= 0) return true;
    if (mots.length < 2) return false;
    if (!r.enMots) r.enMots = enMots(motsDe(r));
    return mots.every(function (m) { return r.enMots.indexOf(" " + m) >= 0; });
  }

  var paysOuverts = {};        /* les pays dépliés d'une longue liste */

  function dessinerListe() {
    var cherche = sansAccents(panneau.recherche.value.trim());
    var mots = enMots(cherche).trim().split(" ");
    var liste = restaurants.filter(function (r) {
      return montre(r) && (!cherche || correspond(r, cherche, mots));
    });
    /* Par pays (ordre alphabétique de la langue), puis par ville et par nom. */
    var parPays = {};
    liste.forEach(function (r) { (parPays[r.iso] = parPays[r.iso] || []).push(r); });

    var longue = liste.length > LONGUE_LISTE;
    panneau.liste.innerHTML = "";
    if (!liste.length) {
      var vide = document.createElement("li");
      vide.className = "classement__vide";
      vide.textContent = t("restos_rien_trouve");
      panneau.liste.appendChild(vide);
    }
    Object.keys(parPays).sort(function (a, b) {
      return nomDuPays(a).localeCompare(nomDuPays(b), langue);
    }).forEach(function (iso) {
      var li = document.createElement("li");
      li.className = "classement__pays classement__pays--titre";
      li.innerHTML = '<span class="drapeau" aria-hidden="true">' +
        drapeau((paysParIso[iso] || {}).d) + '</span>' +
        '<span class="nom">' + echapper(nomDuPays(iso)) + '</span>' +
        '<span class="valeur">' + parPays[iso].length.toLocaleString(langue) +
          (longue ? (paysOuverts[iso] ? " ▴" : " ▾") : "") + '</span>';
      panneau.liste.appendChild(li);
      if (longue) {
        li.className += " est-repliable";
        li.setAttribute("role", "button");
        li.setAttribute("tabindex", "0");
        li.setAttribute("aria-expanded", paysOuverts[iso] ? "true" : "false");
        var basculer = function () { paysOuverts[iso] = !paysOuverts[iso]; dessinerListe(); };
        li.addEventListener("click", basculer);
        li.addEventListener("keydown", function (e) {
          if (e.key === "Enter" || e.key === " ") { e.preventDefault(); basculer(); }
        });
        if (!paysOuverts[iso]) return;
      }
      var reste = longue ? parPays[iso].length - LIGNES_PAR_PAYS : 0;
      parPays[iso].sort(function (a, b) {
        return comparer(traduit(a.v), traduit(b.v)) || comparer(a.n, b.n) ||
          comparer(a.rue || "", b.rue || "");
      }).slice(0, longue ? LIGNES_PAR_PAYS : undefined)
        .forEach(function (r) { panneau.liste.appendChild(ligneRestaurant(r)); });
      if (reste > 0) {
        var encore = document.createElement("li");
        encore.className = "classement__vide";
        encore.textContent = t("restos_encore").replace("{n}", reste.toLocaleString(langue));
        panneau.liste.appendChild(encore);
      }
    });

    var n = nombre(montre);
    panneau.soustitre.textContent =
      t(n > 1 ? "restos_compteur" : "restos_compteur_un").replace("{n}", n.toLocaleString(langue));
  }

  function ligneRestaurant(r) {
    var li = document.createElement("li");
    li.className = "classement__ville ligne-hotel" + (choisi === r.id ? " est-choisi" : "");
    li.innerHTML =
      '<img class="ligne-hotel__logo ligne-marque__logo" src="' + fichierDuLogo(chaineDe(r)) + '" alt="">' +
      '<span class="nom">' + echapper(r.n) + '<small dir="auto">' +
        echapper(traduit(r.v) + (r.rue ? " · " + r.rue : "")) + '</small></span>';
    li.addEventListener("click", function () { ouvrirRestaurant(r.id, true); });
    return li;
  }

  function fermerTiroir() {
    var bouton = document.getElementById("bouton-panneau");
    var boite = document.getElementById("panneau");
    if (!boite || !boite.classList.contains("est-ouvert")) return;
    boite.classList.remove("est-ouvert");
    bouton.setAttribute("aria-expanded", "false");
    bouton.textContent = "☰ " + t("restos_titre");
  }

  function brancherTiroir() {
    var bouton = document.getElementById("bouton-panneau");
    var boite = document.getElementById("panneau");
    if (!bouton || !boite) return;
    bouton.textContent = "☰ " + t("restos_titre");
    bouton.addEventListener("click", function () {
      var ouvert = boite.classList.toggle("est-ouvert");
      bouton.setAttribute("aria-expanded", ouvert ? "true" : "false");
      bouton.textContent = ouvert ? "✕" : "☰ " + t("restos_titre");
    });
  }

  /* --- 6. Démarrage -------------------------------------------------------- */

  function demarrer() {
    var chargement = document.getElementById("chargement");
    chargement.textContent = t("chargement");

    Promise.all([
      charger("data/restauration/restaurants.json").then(function (d) {
        chaines = d.chaines;
        restaurants = d.restaurants;
        /* Porto Rico avec les États-Unis, etc. (les grandes chaînes : ajouterGrandeChaine). */
        restaurants.forEach(function (r) { TERRITOIRES.ranger(r, "iso", r.lon, r.lat); });
        chaines.forEach(function (c) { chaineParId[c.id] = c; });
        return Promise.all(chaines.map(chargerLogo).concat(
          chaines.filter(function (c) { return c.points; }).map(function (c) {
            return charger("data/restauration/" + c.points + ".json")
              .then(function (points) { ajouterGrandeChaine(c, points); });
          })));
      }).then(function () {
        restaurants.forEach(function (r, i) { r.rang = i; restaurantParId[r.id] = r; });
      }),
      charger("data/pays.json"),
      telechargerFond(),
      charger("data/frontieres.json").catch(function () { return null; }),
    ])
      .then(function (r) {
        r[1].features.forEach(function (f) { paysParIso[f.properties.iso] = f.properties; });
        geoFrontieres = r[3] || r[1];

        panneau.retour.hidden = true;
        panneau.source.hidden = true;
        panneau.recherche.placeholder = t("restos_recherche");
        panneau.recherche.addEventListener("input", dessinerListe);

        fabriquerFiltres();
        dessinerListe();
        brancherTiroir();
        construireCarte(r[2]);
        chargement.hidden = true;
      })
      .catch(function (e) {
        console.error("[StatsMaps] restauration :", e);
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
