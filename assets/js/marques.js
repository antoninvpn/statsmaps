/* ==========================================================================
   marques.js — le moteur de la carte des marques (rubrique Shopping).

   Demande d'Antonin (23/12/2026) : un logo par marque, posé sur son SIÈGE,
   là où elle est dirigée (data/marques/marques.json, écrit par
   scripts/build_marques.py). Les boutiques viendront plus tard.

   Même présentation que la carte des hôtels (hotels.js), dont viennent le
   fond de carte et les styles. Tout ce qui concerne une marque est dans le
   fichier de données : pour en ajouter une, rien à changer ici.

   Déroulé du fichier :
     1. Réglages et petits outils
     2. Le fond de carte
     3. La carte et ses logos
     4. La bulle d'une marque
     5. Le panneau de gauche (filtres et liste)
     6. Démarrage
   ========================================================================== */

(function () {
  "use strict";

  /* --- 1. Réglages et petits outils ---------------------------------------- */

  var HAUTEUR_TUILE = 72;      /* en pixels d'écran Retina : 36 à l'affichage */
  var ZOOM_SIEGE = 13;         /* le zoom auquel on arrive sur un siège */

  /* L'ordre des pays dans la liste des marques : celui de la carte des hôtels,
     avec en plus l'Irlande et la Norvège. */
  var ORDRE_PAYS = ["🇨🇦", "🇺🇸", "🇬🇧", "🇮🇪", "🇮🇸", "🇳🇴", "🇸🇪", "🇩🇰", "🇩🇪", "🇧🇪", "🇨🇭", "🇫🇷", "🇪🇸", "🇮🇹", "🇲🇹", "🇺🇦", "🇮🇱", "🇦🇪", "🇮🇳", "🇨🇳", "🇰🇷", "🇯🇵", "🇹🇭", "🇸🇬", "🇧🇷"];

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
  var marques = [];            /* la liste de marques.json */
  var marqueParId = {};
  var paysParIso = {};         /* "FRA" -> {fr, en, d (drapeau)} */
  var geoFrontieres = null;
  var bulle = null;
  var choisie = null;
  /* Ce qui est décoché dans les cases « Marques » et « Catégories ». */
  var marquesCachees = {};
  var categoriesCachees = {};

  function montre(m) {
    return !marquesCachees[m.id] && !categoriesCachees[m.cat];
  }

  /* Un texte écrit une fois pour toutes, ou traduit ({fr: …, en: …}). */
  function traduit(texte) {
    return typeof texte === "string" ? texte : (texte[langue] || texte.en);
  }

  function drapeau(emoji) {
    return emoji && window.StatsMapsDrapeau ? window.StatsMapsDrapeau(emoji) : "";
  }

  function nomDuPays(iso) {
    var p = paysParIso[iso] || {};
    return p[langue] || p.en || iso;
  }

  function fichierDuLogo(m) {
    return base + "data/marques/logos/" + m.id + ".svg";
  }

  /* --- 2. Le fond de carte (le même que hotels.js) ------------------------- */

  var STYLE_PLAN = "https://tiles.openfreemap.org/styles/liberty";

  var TERRITOIRES_SANS_NOM = ["Western Sahara", "Somaliland", "Northern Cyprus",
    "Turkish Republic of Northern Cyprus", "Sahrawi Arab Democratic Republic"];

  /* Les toponymes choisis par Antonin (voir metro.js). */
  var NOMS_CORRIGES = {
    fr: {
      "Kyiv": "Kyiv", "Odesa": "Odesa", "Mumbai": "Mumbai", "Chennai": "Chennai",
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
         sinon la marque n'aurait qu'une tuile blanche. */
      var essais = 0;
      image.onerror = function () {
        essais += 1;
        if (essais > 3) { ok(); return; }
        setTimeout(function () { image.src = fichierDuLogo(m) + "?essai=" + essais; }, 300 * essais);
      };
      image.src = fichierDuLogo(m);
    });
  }

  /* Le logo d'une marque, en noir sur une tuile blanche aux coins arrondis.
     Sa taille suit sa forme : un sigle (LV) prend toute la hauteur, un nom
     écrit sur une ligne s'étale en largeur. */
  function dessinerTuile(m) {
    var image = logos[m.id];
    var H = HAUTEUR_TUILE, marge = 5, rayon = 10, interieur = 9;
    var rapport = image ? image.width / image.height : 1;
    var h = H - 2 * marge - 2 * interieur;
    var l = h * rapport;
    var largeurMax = 1.9 * H;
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
      cc.globalCompositeOperation = "source-in";
      cc.fillStyle = "#16191d";
      cc.fillRect(0, 0, l, h);
      c.drawImage(calque, (L - l) / 2, (H - h) / 2);
    }
    return c.getImageData(0, 0, L, H);
  }

  /* Plusieurs marques ont leur siège dans la même ville : vus de loin, leurs
     logos seraient exactement l'un sur l'autre. On les range alors en petite
     grille, et ils reprennent leur vraie place quand on s'approche. */
  var decalages = {};
  /* Marques à moins de 250 m (BOSS et HUGO ; Estée Lauder, Clinique et Aerin) : de
     près aussi, leurs logos restent l'un au-dessus de l'autre. */
  var ecartsDePres = {};
  /* Range ensemble les marques à moins de « km » kilomètres de la première. */
  function regrouper(liste, km) {
    var groupes = [];
    liste.forEach(function (m) {
      var groupe = groupes.filter(function (g) {
        var dx = (g[0].lon - m.lon) * Math.cos(m.lat * Math.PI / 180);
        var dy = g[0].lat - m.lat;
        return Math.sqrt(dx * dx + dy * dy) * 111 < km;
      })[0];
      if (groupe) groupe.push(m); else groupes.push([m]);
    });
    return groupes;
  }

  function calculerDecalages() {
    decalages = {};
    ecartsDePres = {};
    var villes = regrouper(marques.filter(montre), 85);
    villes.forEach(function (ville) {
      /* Paris (plus de 9 marques) : quatre lignes au plus, vers la gauche, pour ne
         cacher ni Londres ni Milan. */
      var grande = ville.length > 9 && !ville.some(function (m) { return m.id === "ralphlauren"; });
      /* Petits réglages pour que les groupes voisins ne se cachent pas. */
      var contient = function (id) { return ville.some(function (m) { return m.id === id; }); };
      var londres = contient("burberry"), barcelone = contient("bershka"),
        newYork = contient("ralphlauren");
      var hauteur = grande ? 20 : londres ? -18 : newYork ? 85 : contient("armani") ? -6 :
        contient("bvlgari") ? 18 :
        contient("boss") ? -20 : barcelone ? 28 : 0;
      var cote = londres ? 24 : newYork ? 30 : 0;
      var colonnes = grande ? Math.ceil(ville.length / 4) : londres || barcelone ? 1 :
        Math.ceil(Math.sqrt(ville.length / 3));
      var lignes = Math.ceil(ville.length / colonnes);
      regrouper(ville, 0.25).forEach(function (voisines) {
        if (voisines.length < 2) return;
        voisines.forEach(function (m, i) {
          ecartsDePres[m.id] = [0, (i - (voisines.length - 1) / 2) * 37 +
                                   (voisines.length === ville.length ? hauteur : 0)];
        });
      });
      ville.forEach(function (m, i) {
        decalages[m.id] = [
          ((i % colonnes) - (colonnes - 1) / 2) * 82 + cote - (grande ? 50 + (colonnes - 3) * 41 : 0),
          (Math.floor(i / colonnes) - (lignes - 1) / 2) * 37 + hauteur];
      });
    });
    /* Suisse : sans ce petit décalage, ces logos sont cachés par ceux de Milan. */
    if (decalages.rolex) decalages.rolex = [-50, 27];
    if (decalages.patekphilippe) decalages.patekphilippe = [-50, 66];
    if (decalages.weleda) decalages.weleda = [-86, 38];
    if (decalages.mulberry) decalages.mulberry = [-20, 0];   /* sinon sous Aspinal */
    if (decalages.thebodyshop) decalages.thebodyshop = [-130, -20];   /* sinon sous Balenciaga */
    if (decalages.babor && decalages.martine) decalages.babor = [37, 0];
    if (decalages.headshoulders) decalages.headshoulders = [-10, 24];   /* sinon sur Abercrombie */
    /* Londres a déjà une colonne pleine : celui-ci va en mer du Nord. */
    if (decalages.thomaspink && decalages.burberry) decalages.thomaspink = [106, -84];
    /* Lille est sous les logos de Paris : Kiabi prend la place libre en bas à droite. */
    if (decalages.kiabi && decalages.guerlain) decalages.kiabi = [-67, 132];
    /* Côte ouest américaine : villes trop proches, on range les logos à la main. */
    if (decalages.arcteryx && decalages.aritzia && decalages.lululemon) {
      decalages.lululemon = [-41, -74];
      decalages.aritzia = [41, -74];
      decalages.arcteryx = [-41, -37];
      if (decalages.viberg) decalages.viberg = [41, -49];
      if (decalages.paulaschoice) decalages.paulaschoice = [0, -24];
    }
    if (decalages.skims && decalages.cecred && decalages.fentybeauty) {
      decalages.skims[1] += 26;
      decalages.cecred[1] += 26;
      if (decalages.patagonia) decalages.patagonia = [-82, 10];
    }
  }

  var TAILLES = [[0.5, 0.55], [4, 0.75], [8, 1]];   /* zoom, taille du logo */
  var ECARTS = [[9, 1], [12, 0]];                   /* zoom, part du décalage */
  function auZoom(paliers, zoom) {
    if (zoom <= paliers[0][0]) return paliers[0][1];
    for (var i = 1; i < paliers.length; i++) {
      var a = paliers[i - 1], b = paliers[i];
      if (zoom <= b[0]) return a[1] + (b[1] - a[1]) * (zoom - a[0]) / (b[0] - a[0]);
    }
    return paliers[paliers.length - 1][1];
  }

  function decalageDesLogos() {
    var expression = ["interpolate", ["linear"], ["zoom"]];
    ECARTS.forEach(function (e) {
      var choix = ["match", ["get", "id"]];
      Object.keys(decalages).forEach(function (id) {
        choix.push(id, ["literal", decalages[id].map(function (d, axe) {
          return d * e[1] + (ecartsDePres[id] || [0, 0])[axe] * (1 - e[1]);
        })]);
      });
      choix.push(["literal", [0, 0]]);
      expression.push(e[0], choix.length > 3 ? choix : choix[2]);
    });
    return expression;
  }

  function marquesGeoJSON() {
    return {
      type: "FeatureCollection",
      features: marques.filter(montre).map(function (m) {
        return { type: "Feature", properties: { id: m.id },
                 geometry: { type: "Point", coordinates: [m.lon, m.lat] } };
      }),
    };
  }

  function ajouterCouches() {
    var satellite = !!(fondActuel && fondActuel.satellite);
    marques.forEach(function (m) {
      if (!carte.hasImage("marque-" + m.id)) {
        carte.addImage("marque-" + m.id, dessinerTuile(m), { pixelRatio: 2 });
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
    calculerDecalages();
    carte.addSource("marques", { type: "geojson", data: marquesGeoJSON() });
    carte.addLayer({
      id: "marques", type: "symbol", source: "marques",
      layout: {
        "icon-image": ["concat", "marque-", ["get", "id"]],
        "icon-size": ["interpolate", ["linear"], ["zoom"]].concat(
          TAILLES[0], TAILLES[1], TAILLES[2]),
        "icon-offset": decalageDesLogos(),
        "icon-allow-overlap": true,
      },
    });
    if (window.StatsMapsFrontieres && fondActuel && geoFrontieres) {
      window.StatsMapsFrontieres.poser(carte, "marques");
    }
  }

  /* Après une case cochée ou décochée. */
  function redessinerCarte() {
    if (!carte || !carte.getSource("marques")) return;
    calculerDecalages();
    carte.setLayoutProperty("marques", "icon-offset", decalageDesLogos());
    carte.getSource("marques").setData(marquesGeoJSON());
    if (choisie && !montre(marqueParId[choisie]) && bulle) bulle.remove();
  }

  /* Au départ, la carte est cadrée sur la région où il y a le plus de sièges :
     cadrée sur le monde entier, les logos d'Europe seraient les uns sur les
     autres. Un siège isolé (Vancouver) se trouve par la liste ou en dézoomant. */
  function cadre() {
    var ici = [];
    marques.forEach(function (centre) {
      var autour = marques.filter(function (m) {
        return Math.abs(m.lon - centre.lon) < 25 && Math.abs(m.lat - centre.lat) < 15;
      });
      if (autour.length > ici.length) ici = autour;
    });
    var lons = ici.map(function (m) { return m.lon; });
    var lats = ici.map(function (m) { return m.lat; });
    return [[Math.min.apply(null, lons) - 2, Math.min.apply(null, lats) - 1],
            [Math.max.apply(null, lons) + 2, Math.max.apply(null, lats) + 1]];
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

    carte.on("mouseenter", "marques", function () { carte.getCanvas().style.cursor = "pointer"; });
    carte.on("mouseleave", "marques", function () { carte.getCanvas().style.cursor = ""; });
    carte.on("click", "marques", function (e) {
      var f = e.features && e.features[0];
      if (f) ouvrirMarque(f.properties.id, false);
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

  /* --- 4. La bulle d'une marque -------------------------------------------- */

  /* « 56,4 % 🇸🇬 Challice, 🇸🇬 Ong Beng Seng et 37 % 🇬🇧 Frasers Group » : une
     part (ou une précision, « minorité ») ouvre un nouveau propriétaire,
     précédé de « et » ; sans part, c'est le propriétaire du précédent. */
  function proprietaires(m) {
    /* « 40 % A, 40 % B et 20 % C », ou « Groupe, 40 % A et 20 % B ». */
    var dernier = m.proprio.length - 1;
    return m.proprio.map(function (p, i) {
      var part = !p[2] ? "" : typeof p[2] === "number"
        ? p[2].toLocaleString(langue) + (langue === "fr" ? "\u00a0% " : "% ")
        : traduit(p[2]) + " ";
      var avant = i === 0 ? "" : p[2] && i === dernier ? " " + t("hotels_et") + " " : ", ";
      return avant + echapper(part) + drapeau(p[0]) + echapper(traduit(p[1]));
    }).join("");
  }

  /* « Zara (1975-) » : l'année de lancement, quand elle est donnée. */
  function nomEtDate(m) {
    return m.n + (m.depuis ? " (" + m.depuis + "-)" : "");
  }

  function ligneDeBulle(titre, contenu) {
    return '<div class="bulle-hotel__chaine">' + echapper(t(titre)) + " " + contenu + '</div>';
  }

  function contenuDeLaBulle(m) {
    return '<div class="bulle-hotel">' +
      '<div class="bulle-hotel__entete">' +
        '<img class="bulle-hotel__logo bulle-marque__logo" src="' + fichierDuLogo(m) + '" alt="">' +
        '<div class="bulle-hotel__nom">' + echapper(nomEtDate(m)) + '</div>' +
      '</div>' +
      ligneDeBulle("marques_siege", drapeau((paysParIso[m.iso] || {}).d) +
        echapper(traduit(m.v) + ", " + nomDuPays(m.iso))) +
      ligneDeBulle("marques_proprietaire", proprietaires(m)) +
      ligneDeBulle("marques_categorie", echapper(t("marques_cat_" + m.cat))) +
      '<a class="bulle-hotel__officiel bulle-marque__officiel" href="' + echapper(traduit(m.url)) +
        '" target="_blank" rel="noopener">' + echapper(t("marques_site_officiel")) + ' ↗</a></div>';
  }

  /* La bulle suit le logo, y compris quand il est décalé (voir plus haut). */
  function placerLaBulle() {
    if (!bulle || !choisie) return;
    var z = carte.getZoom();
    var loin = auZoom(ECARTS, z), part = auZoom(TAILLES, z);
    var pres = ecartsDePres[choisie] || [0, 0];
    var d = (decalages[choisie] || [0, 0]).map(function (v, axe) {
      return v * loin + pres[axe] * (1 - loin);
    });
    var x = d[0] * part, y = d[1] * part, v = 18, h = 26;
    bulle.setOffset({
      "top": [x, y + v], "top-left": [x, y + v], "top-right": [x, y + v],
      "bottom": [x, y - v], "bottom-left": [x, y - v], "bottom-right": [x, y - v],
      "left": [x + h, y], "right": [x - h, y], "center": [x, y],
    });
  }

  function ouvrirMarque(id, voler) {
    var m = marqueParId[id];
    if (!m || !carte) return;
    if (bulle) bulle.remove();
    choisie = id;
    bulle = new maplibregl.Popup({ maxWidth: "300px", focusAfterOpen: false })
      .setLngLat([m.lon, m.lat])
      .setHTML(contenuDeLaBulle(m))
      .addTo(carte);
    placerLaBulle();
    bulle.on("close", function () {
      if (choisie === id) { choisie = null; dessinerListe(); }
    });
    if (voler) {
      carte.flyTo({ center: [m.lon, m.lat], zoom: Math.max(carte.getZoom(), ZOOM_SIEGE),
                    padding: margesDuCadrage(), speed: 1.2 });
      /* Sur téléphone, le panneau couvre la carte : on le referme. */
      if (window.innerWidth <= 860) fermerTiroir();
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

  /* Les catégories des marques de la carte, dans l'ordre du fichier. */
  function categories() {
    return marques.map(function (m) { return m.cat; }).filter(function (c, i, tout) {
      return tout.indexOf(c) === i;
    });
  }

  /* Par pays d'origine (l'ordre d'Antonin), puis par nom. */
  function marquesRangees() {
    function rang(m) {
      var i = ORDRE_PAYS.indexOf(m.d);
      return i < 0 ? 900 : i;
    }
    return marques.slice().sort(function (a, b) {
      return rang(a) - rang(b) || a.n.localeCompare(b.n, langue);
    });
  }

  var caseOuverte = "";        /* "cat", "marques" ou rien */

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
    var cats = categories();
    o.className = "choix-chaines" + (caseOuverte === "marques" ? " est-ouvert" : "") +
      (caseOuverte === "cat" ? " est-ouvert-cat" : "");
    o.innerHTML = "";
    var ligne = document.createElement("div");
    ligne.className = "choix-chaines__ligne";
    ligne.appendChild(boutonDeCase("cat", "marques_categories",
      cats.filter(function (c) { return !categoriesCachees[c]; }).length, cats.length));
    ligne.appendChild(boutonDeCase("marques", "marques_titre",
      marques.filter(function (m) { return !marquesCachees[m.id]; }).length, marques.length));
    o.appendChild(ligne);
    if (!caseOuverte) return;

    var ul = document.createElement("ul");
    ul.className = "choix-chaines__liste" + (caseOuverte === "cat" ? " choix-chaines__liste--cat" : "");
    if (caseOuverte === "cat") {
      cats.forEach(function (c) {
        var nb = marques.filter(function (m) { return m.cat === c; }).length;
        ul.appendChild(ligneDeCase(!categoriesCachees[c],
          '<span class="choix-chaines__nom">' + echapper(t("marques_cat_" + c)) + '</span>' +
          '<span class="choix-chaines__nb">' + nb + '</span>',
          function (oui) { categoriesCachees[c] = !oui; }));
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
        marques.forEach(function (m) { marquesCachees[m.id] = x[1]; });
        changer();
      });
      tout.appendChild(b);
    });
    o.appendChild(tout);
    marquesRangees().forEach(function (m) {
      var li = ligneDeCase(!marquesCachees[m.id],
        '<img class="ligne-hotel__logo" src="' + fichierDuLogo(m) + '" alt="">' +
        '<span class="choix-chaines__nom">' + drapeau(m.d) + echapper(m.n) + '</span>',
        function (oui) { marquesCachees[m.id] = !oui; });
      if (categoriesCachees[m.cat]) li.className = "est-hors-categorie";
      var seule = document.createElement("button");
      seule.type = "button";
      seule.className = "choix-chaines__seule";
      seule.textContent = t("hotels_seulement");
      seule.addEventListener("click", function () {
        marques.forEach(function (x) { marquesCachees[x.id] = x.id !== m.id; });
        changer();
      });
      li.appendChild(seule);
      ul.appendChild(li);
    });
    o.appendChild(ul);
  }

  function dessinerListe() {
    var cherche = sansAccents(panneau.recherche.value.trim());
    var liste = marques.filter(function (m) {
      return montre(m) && (!cherche || sansAccents([m.n, m.proprio.map(function (p) { return traduit(p[1]); }).join(" "), traduit(m.v), m.v.en, nomDuPays(m.iso),
        (paysParIso[m.iso] || {}).en].join(" ")).indexOf(cherche) >= 0);
    });
    /* Par pays du siège (ordre alphabétique de la langue), puis par nom. */
    var parPays = {};
    liste.forEach(function (m) { (parPays[m.iso] = parPays[m.iso] || []).push(m); });

    panneau.liste.innerHTML = "";
    if (!liste.length) {
      var vide = document.createElement("li");
      vide.className = "classement__vide";
      vide.textContent = t("marques_rien_trouve");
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
        '<span class="valeur">' + parPays[iso].length + '</span>';
      panneau.liste.appendChild(li);
      parPays[iso].sort(function (a, b) { return a.n.localeCompare(b.n, langue); })
        .forEach(function (m) { panneau.liste.appendChild(ligneMarque(m)); });
    });

    var n = marques.filter(montre).length;
    panneau.soustitre.textContent =
      t(n > 1 ? "marques_compteur" : "marques_compteur_un").replace("{n}", n);
  }

  function ligneMarque(m) {
    var li = document.createElement("li");
    li.className = "classement__ville ligne-hotel" + (choisie === m.id ? " est-choisi" : "");
    li.innerHTML =
      '<img class="ligne-hotel__logo ligne-marque__logo" src="' + fichierDuLogo(m) + '" alt="">' +
      '<span class="nom">' + echapper(nomEtDate(m)) + '<small>' + echapper(traduit(m.v)) + '</small></span>';
    li.addEventListener("click", function () { ouvrirMarque(m.id, true); });
    return li;
  }

  function fermerTiroir() {
    var bouton = document.getElementById("bouton-panneau");
    var boite = document.getElementById("panneau");
    if (!boite || !boite.classList.contains("est-ouvert")) return;
    boite.classList.remove("est-ouvert");
    bouton.setAttribute("aria-expanded", "false");
    bouton.textContent = "☰ " + t("marques_titre");
  }

  function brancherTiroir() {
    var bouton = document.getElementById("bouton-panneau");
    var boite = document.getElementById("panneau");
    if (!bouton || !boite) return;
    bouton.textContent = "☰ " + t("marques_titre");
    bouton.addEventListener("click", function () {
      var ouvert = boite.classList.toggle("est-ouvert");
      bouton.setAttribute("aria-expanded", ouvert ? "true" : "false");
      bouton.textContent = ouvert ? "✕" : "☰ " + t("marques_titre");
    });
  }

  /* --- 6. Démarrage -------------------------------------------------------- */

  function demarrer() {
    var chargement = document.getElementById("chargement");
    chargement.textContent = t("chargement");

    Promise.all([
      charger("data/marques/marques.json").then(function (d) {
        marques = d.marques;
        marques.forEach(function (m) { marqueParId[m.id] = m; });
        return Promise.all(marques.map(chargerLogo));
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
        panneau.recherche.placeholder = t("marques_recherche");
        panneau.recherche.addEventListener("input", dessinerListe);

        fabriquerFiltres();
        dessinerListe();
        brancherTiroir();
        construireCarte(r[2]);
        chargement.hidden = true;
      })
      .catch(function (e) {
        console.error("[StatsMaps] marques :", e);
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
