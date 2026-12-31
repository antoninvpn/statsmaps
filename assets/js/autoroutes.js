/* ==========================================================================
   autoroutes.js — le moteur de la carte des autoroutes du monde.

   Demandée par Antonin le 22 décembre 2026. Toutes les autoroutes du monde,
   d'après OpenStreetMap (voir scripts/build_autoroutes.py), en trois
   couleurs :
       VERT ...... gratuite
       JAUNE ..... à péage
       ROUGE ..... en construction (trait plein, choix d'Antonin)
       ROSE ...... projetée (ajoutée le 22/12/2026)

   Comme metro.js, elle lit deux informations sur la balise <body> :
       data-langue="fr"                → dans quelle langue
       data-base="../"                 → où trouver le dossier data/

   DEUX ÉCHELLES DE LECTURE, comme pour les métros :
     de loin ...... l'aperçu du monde entier (data/autoroutes/apercu.json),
                    chargé au démarrage : chaque autoroute aimantée sur une
                    grille de 2 km, ses deux chaussées fondues en un trait ;
     de près ...... à partir du zoom 7, le vrai tracé, à une dizaine de
                    mètres près, téléchargé par carrés de 5 degrés au moment
                    où l'on s'en approche (data/autoroutes/d/).

   Le panneau de gauche classe les pays (km, km par million d'habitants,
   part à péage, chantiers). Un clic sur un pays, dans la liste ou sur la
   carte, ouvre sa fiche : ses chiffres seuls (choix d'Antonin), pas la liste
   de ses autoroutes.

   Déroulé du fichier :
     1. Réglages
     2. Petits outils
     3. Fabrication de la carte
     4. Les tracés
     5. Le panneau de gauche
     6. La fiche d'un pays
     7. La légende
     8. Démarrage
   ========================================================================== */

(function () {
  "use strict";

  /* --- 1. Réglages --------------------------------------------------------- */

  /* Les trois couleurs choisies par Antonin le 22/12/2026. */
  /* Chantiers en ROUGE plein (Antonin, 22/12/2026 : d'abord orange en
     pointillés, puis orange plein, puis rouge). */
  /* Projets en ROSE plein (Antonin, 22/12/2026). */
  var COULEURS = ["#22A84F", "#F5C400", "#E0302B", "#E86FB0"];  /* gratuit, péage, chantier, projet */
  var GRATUIT = 0, PEAGE = 1, CHANTIER = 2, PROJET = 3;

  /* À partir de ce zoom, l'aperçu cède la place aux vrais tracés. */
  var ZOOM_DETAIL = 7;
  /* Dès que le détail se voit, on peut cliquer sur une autoroute. */
  var ZOOM_CLIC = ZOOM_DETAIL - 0.4;

  /* Même fond que les métros : photo satellite (Esri), sinon OpenFreeMap. */
  var STYLE_PLAN = "https://tiles.openfreemap.org/styles/liberty";

  var TERRITOIRES_SANS_NOM = ["Western Sahara", "Somaliland", "Northern Cyprus",
    "Turkish Republic of Northern Cyprus", "Sahrawi Arab Democratic Republic"];

  /* Les quatre façons de classer les pays, dans l'ordre des onglets.
       clef ....... le champ du fichier data/autoroutes/monde.json
       texte ...... la clef du libellé dans i18n.js                        */
  var CRITERES = [
    { clef: "km", texte: "autoroutes_par_km", long: "autoroutes_long_km" },
    { clef: "kmh", texte: "autoroutes_par_habitant", long: "autoroutes_long_habitant" },
    { clef: "pp", texte: "autoroutes_par_peage", long: "autoroutes_long_peage" },
    { clef: "kmc", texte: "autoroutes_par_chantiers", long: "autoroutes_long_chantiers" },
  ];

  /* --- 2. Petits outils ---------------------------------------------------- */

  var corps = document.body;
  var langue = corps.getAttribute("data-langue") || "fr";
  var base = corps.getAttribute("data-base") || "./";
  var tousLesTextes = window.StatsMapsTextes || {};
  var textes = tousLesTextes[langue] || tousLesTextes.fr || {};

  function t(clef) {
    return textes[clef] !== undefined ? textes[clef] : clef;
  }

  var LOCALE = langue + "-u-nu-latn";

  function formater(valeur, decimales) {
    if (valeur === null || valeur === undefined) return "—";
    var texte = new Intl.NumberFormat(LOCALE, {
      minimumFractionDigits: 0,
      maximumFractionDigits: decimales || 0,
    }).format(valeur);
    return texte.replace(/ /g, " ");
  }

  function sansAccents(texte) {
    return String(texte || "")
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .toLowerCase();
  }

  function echapper(texte) {
    return String(texte === null || texte === undefined ? "" : texte)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;")
      .replace(/>/g, "&gt;").replace(/"/g, "&quot;");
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
  var monde = null;          /* data/autoroutes/monde.json */
  var paysParIso = {};       /* "FRA" -> {nom, drapeau, cadre} */
  var chiffresParIso = {};   /* "FRA" -> ses chiffres */
  var apercu = null;         /* l'aperçu, en GeoJSON */
  var carres = {};           /* "45_0" -> ses tracés, une fois téléchargés */
  var demandes = {};
  var carresExistants = {};
  var critere = CRITERES[0];
  var paysChoisi = null;
  var bulle = null;

  /* --- 3. Fabrication de la carte ------------------------------------------ */

  function themeSombre() {
    var m = /#?([0-9a-f]{2})([0-9a-f]{2})([0-9a-f]{2})/i.exec(couleurCSS("--fond"));
    if (!m) return false;
    return parseInt(m[1], 16) + parseInt(m[2], 16) + parseInt(m[3], 16) < 300;
  }

  var stylesTelecharges = {};
  function telechargerStyle() {
    var veut = !window.StatsMapsSatellite || window.StatsMapsSatellite.veutLeSatellite();
    var cle = veut ? "satellite" : "plan";
    if (!stylesTelecharges[cle]) {
      var satellite = window.StatsMapsSatellite && veut
        ? window.StatsMapsSatellite.telecharger(langue, true)
        : Promise.reject(new Error(veut ? "pas de fond satellite" : "plan choisi"));
      stylesTelecharges[cle] = satellite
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
    return stylesTelecharges[cle];
  }

  /* Les noms que le fond écrit à la russe ou à l'ancienne (mêmes règles que
     la carte des métros, décisions d'Antonin du 15 et du 16/12/2026). */
  var NOMS_CORRIGES = {
    fr: {
      "Kyiv": "Kyiv", "Odesa": "Odesa", "Chernobyl": "Chornobyl", "Chornobyl": "Chornobyl", "Mumbai": "Mumbai", "Chennai": "Chennai",
      "Kolkata": "Kolkata", "Kochi": "Kochi", "Cochin": "Kochi", "Busan": "Busan",
      "Guangzhou": "Guangzhou", "Belarus": "Bélarus",
      "Czechia": "Tchéquie", "Czech Republic": "Tchéquie",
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

  var fondActuel = null;
  function fabriquerFond(fond) {
    fondActuel = fond;
    if (!fond) {
      return {
        version: 8, name: "StatsMaps", sources: {},
        layers: [{ id: "mer", type: "background",
                   paint: { "background-color": couleurCSS("--fond-carte") } }],
      };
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
        var sansTerritoires = ["!", ["in", ["coalesce", ["get", "name:en"], ""],
                                     ["literal", TERRITOIRES_SANS_NOM]]];
        couche.filter = couche.filter ? ["all", couche.filter, sansTerritoires]
                                      : sansTerritoires;
      }
      return couche;
    });
    return style;
  }

  var CADRAGE_MONDE = [[-179, -56], [179, 81]];

  function margesDuCadrage() {
    var large = window.innerWidth > 860;
    var placeDuPanneau = large ? 340 : 24;
    var droiteAGauche = document.documentElement.dir === "rtl";
    return {
      top: 24,
      right: droiteAGauche ? placeDuPanneau : 24,
      bottom: large ? 90 : 120,
      left: droiteAGauche ? 24 : placeDuPanneau,
    };
  }

  var geoPaysGarde = null, geoFrontieresGarde = null;

  function construireCarte(geoPays, fond, geoFrontieres) {
    geoPaysGarde = geoPays;
    geoFrontieresGarde = geoFrontieres;
    carte = new maplibregl.Map({
      container: "carte",
      style: fabriquerFond(fond),
      bounds: CADRAGE_MONDE,
      fitBoundsOptions: { padding: margesDuCadrage() },
      minZoom: 0.5,
      maxZoom: 16,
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
      brancherInteractions();
      chargerCeQuOnVoit();
      dessinerLegende();
    });

    carte.on("moveend", chargerCeQuOnVoit);
  }

  /* L'épaisseur des autoroutes selon le zoom : un fil de loin, un vrai
     ruban de près. */
  function epaisseur(facteur) {
    var f = facteur || 1;
    return ["interpolate", ["exponential", 1.5], ["zoom"],
      1, 0.7 * f, 4, 1.3 * f, ZOOM_DETAIL, 2 * f, 10, 2.8 * f, 13, 4 * f, 16, 6 * f];
  }

  /* L'aperçu s'efface pendant que le détail apparaît : aucune coupure. */
  function disparition() {
    return ["interpolate", ["linear"], ["zoom"], ZOOM_DETAIL - 0.5, 1, ZOOM_DETAIL + 0.3, 0];
  }
  function apparition() {
    return ["interpolate", ["linear"], ["zoom"], ZOOM_DETAIL - 0.5, 0, ZOOM_DETAIL + 0.3, 1];
  }

  var COULEUR_SELON_ETAT = ["match", ["get", "s"],
    PEAGE, COULEURS[PEAGE], CHANTIER, COULEURS[CHANTIER], PROJET, COULEURS[PROJET],
    COULEURS[GRATUIT]];

  /* Les couches du site, posées sur le fond. Rappelée à chaque changement de
     fond (satellite / plan), qui efface tout ce qui était posé dessus. */
  function ajouterCouches() {
    var satellite = !!(fondActuel && fondActuel.satellite);
    carte.addSource("pays", { type: "geojson", data: geoPaysGarde, promoteId: "iso" });
    carte.addSource("frontieres", { type: "geojson", data: geoFrontieresGarde || geoPaysGarde });
    carte.addSource("apercu", { type: "geojson", data: apercu || videGeoJSON() });
    carte.addSource("detail", { type: "geojson", data: detailGeoJSON(), tolerance: 0.3 });

    /* Les pays, invisibles, pour qu'un clic sur la carte ouvre leur fiche. */
    carte.addLayer({
      id: "pays-clic", type: "fill", source: "pays",
      paint: fondActuel ? { "fill-color": "#000", "fill-opacity": 0 }
                        : { "fill-color": couleurCSS("--pays-sans-donnee"), "fill-opacity": 0.55 },
    });
    carte.addLayer({
      id: "pays-contour", type: "line", source: "frontieres",
      paint: fondActuel ? {
        "line-color": satellite ? "rgba(255, 255, 255, 0.75)" : "#7d8699",
        "line-width": ["interpolate", ["linear"], ["zoom"], 1, 0.6, 6, 1.3, 12, 2],
        "line-opacity": ["interpolate", ["linear"], ["zoom"], 1, 0.9, 12, 0.75],
      } : { "line-color": couleurCSS("--contour-pays"), "line-width": 0.4 },
    });
    /* Pas de contour épais autour du pays choisi : il était tiré des
       contours SIMPLIFIÉS du site, et coupait les lacs et les vallées au
       zoom d'un pays (remarque d'Antonin, 22/12/2026). Seules restent les
       frontières, précises de près (frontieres-fines.js), comme sur la
       carte des métros. */

    /* Sur une photo, les noms des lieux restent au-dessus des autoroutes. */
    var sousLesNoms;
    if (satellite) {
      var noms = fondActuel.layers.filter(function (c) { return c.type === "symbol"; });
      if (noms.length) sousLesNoms = noms[0].id;
    }

    /* Sur une photo, un liseré sombre sous chaque autoroute : sans lui, le
       jaune se perdait dans les champs et le vert dans les forêts. */
    if (satellite) {
      carte.addLayer({
        id: "apercu-lisere", type: "line", source: "apercu",
        filter: filtreDesEtats(TOUS_LES_ETATS),
        layout: { "line-cap": "round", "line-join": "round" },
        paint: { "line-color": "rgba(10, 14, 20, 0.55)", "line-width": epaisseur(2.2),
                 "line-opacity": disparition() },
      }, sousLesNoms);
      carte.addLayer({
        id: "detail-lisere", type: "line", source: "detail", minzoom: ZOOM_DETAIL - 0.6,
        filter: filtreDesEtats(TOUS_LES_ETATS),
        layout: { "line-cap": "round", "line-join": "round" },
        paint: { "line-color": "rgba(10, 14, 20, 0.55)", "line-width": epaisseur(2),
                 "line-opacity": apparition() },
      }, sousLesNoms);
    }

    /* Les projets et les chantiers d'abord (le chantier par-dessus le
       projet), SOUS les autoroutes ouvertes : là où une autoroute est
       prolongée, c'est celle qui roule qu'on veut voir en entier. Tout en
       trait plein (choix d'Antonin, 22/12/2026). */
    carte.addLayer({
      id: "apercu-futur", type: "line", source: "apercu",
      filter: filtreDesEtats(FUTURS),
      layout: { "line-cap": "round", "line-join": "round", "line-sort-key": ["-", 0, ["get", "s"]] },
      paint: { "line-color": COULEUR_SELON_ETAT, "line-width": epaisseur(1.1),
               "line-opacity": disparition() },
    }, sousLesNoms);
    carte.addLayer({
      id: "apercu", type: "line", source: "apercu",
      filter: filtreDesEtats(OUVERTS),
      layout: { "line-cap": "round", "line-join": "round" },
      paint: { "line-color": COULEUR_SELON_ETAT, "line-width": epaisseur(),
               "line-opacity": disparition() },
    }, sousLesNoms);
    carte.addLayer({
      id: "detail-futur", type: "line", source: "detail", minzoom: ZOOM_DETAIL - 0.6,
      filter: filtreDesEtats(FUTURS),
      layout: { "line-cap": "round", "line-join": "round", "line-sort-key": ["-", 0, ["get", "s"]] },
      paint: { "line-color": COULEUR_SELON_ETAT, "line-width": epaisseur(1.05),
               "line-opacity": apparition() },
    }, sousLesNoms);
    carte.addLayer({
      id: "detail", type: "line", source: "detail", minzoom: ZOOM_DETAIL - 0.6,
      filter: filtreDesEtats(OUVERTS),
      layout: { "line-cap": "round", "line-join": "round" },
      paint: { "line-color": COULEUR_SELON_ETAT, "line-width": epaisseur(),
               "line-opacity": apparition() },
    }, sousLesNoms);
    /* Une bande invisible et large, pour toucher une autoroute du doigt
       (seulement celles qui sont cochées). */
    carte.addLayer({
      id: "detail-clic", type: "line", source: "detail", minzoom: ZOOM_CLIC,
      filter: filtreDesEtats(TOUS_LES_ETATS),
      paint: { "line-color": "#000", "line-opacity": 0, "line-width": 14 },
    });

    if (window.StatsMapsFrontieres && fondActuel) {
      window.StatsMapsFrontieres.poser(carte, "apercu-futur");
    }
  }

  /* --- Les cases à cocher ---------------------------------------------------

     Quatre cases dans le panneau de gauche, une par état, qui servent aussi
     de légende (demande d'Antonin, 22/12/2026 : la légende de droite est
     retirée). Décocher une case efface ces autoroutes de la carte. */
  var OUVERTS = [GRATUIT, PEAGE];
  var FUTURS = [CHANTIER, PROJET];
  var TOUS_LES_ETATS = [GRATUIT, PEAGE, CHANTIER, PROJET];
  var coches = {};
  TOUS_LES_ETATS.forEach(function (e) { coches[e] = true; });

  function filtreDesEtats(groupe) {
    var gardes = groupe.filter(function (e) { return coches[e]; });
    return ["in", ["get", "s"], ["literal", gardes]];
  }

  function appliquerLesCoches() {
    if (!carte) return;
    [["apercu-lisere", TOUS_LES_ETATS], ["detail-lisere", TOUS_LES_ETATS],
     ["apercu-futur", FUTURS], ["apercu", OUVERTS], ["detail-futur", FUTURS],
     ["detail", OUVERTS], ["detail-clic", TOUS_LES_ETATS]].forEach(function (c) {
      if (carte.getLayer(c[0])) carte.setFilter(c[0], filtreDesEtats(c[1]));
    });
    if (bulle) { bulle.remove(); bulle = null; }
  }

  function fabriquerCases() {
    var boite = document.createElement("div");
    boite.className = "cases-autoroutes";
    boite.setAttribute("role", "group");
    boite.setAttribute("aria-label", t("legende"));
    var libelles = ["autoroutes_leg_gratuite", "autoroutes_leg_peage",
                    "autoroutes_leg_chantier", "autoroutes_leg_projet"];
    TOUS_LES_ETATS.forEach(function (e) {
      var l = document.createElement("label");
      l.className = "cases-autoroutes__case";
      var c = document.createElement("input");
      c.type = "checkbox";
      c.checked = coches[e];
      c.addEventListener("change", function () {
        coches[e] = c.checked;
        appliquerLesCoches();
      });
      var trait = document.createElement("span");
      trait.className = "cases-autoroutes__trait";
      trait.style.background = COULEURS[e];
      var texte = document.createElement("span");
      texte.textContent = t(libelles[e]);
      l.appendChild(c);
      l.appendChild(trait);
      l.appendChild(texte);
      boite.appendChild(l);
    });
    panneau.soustitre.parentNode.insertBefore(boite, panneau.soustitre.nextSibling);
  }

  /* --- 4. Les tracés ------------------------------------------------------- */

  function videGeoJSON() {
    return { type: "FeatureCollection", features: [] };
  }

  /* Les fichiers donnent chaque trait sous la forme
     [état, (ref,) x0, y0, dx1, dy1, …] en unités de la grille : on les
     remet en degrés. */
  function decoder(ligne, debut, pas) {
    var x = ligne[debut], y = ligne[debut + 1];
    var points = [[x * pas, y * pas]];
    for (var i = debut + 2; i < ligne.length; i += 2) {
      x += ligne[i];
      y += ligne[i + 1];
      points.push([x * pas, y * pas]);
    }
    return points;
  }

  function apercuGeoJSON(d) {
    return {
      type: "FeatureCollection",
      features: d.l.map(function (l) {
        return { type: "Feature", properties: { s: l[0] },
                 geometry: { type: "LineString", coordinates: decoder(l, 1, d.g) } };
      }),
    };
  }

  function carreGeoJSON(d) {
    return d.l.map(function (l) {
      return { type: "Feature", properties: { s: l[0], r: l[1] },
               geometry: { type: "LineString", coordinates: decoder(l, 2, d.q) } };
    });
  }

  /* Les carrés de 5° visibles à l'écran, avec une marge d'un carré. */
  function carresVisibles() {
    var pas = monde.pas || 5;
    var v = carte.getBounds();
    var liste = [];
    var x0 = Math.floor(v.getWest() / pas) - 1, x1 = Math.floor(v.getEast() / pas) + 1;
    var y0 = Math.floor(v.getSouth() / pas) - 1, y1 = Math.floor(v.getNorth() / pas) + 1;
    for (var x = x0; x <= x1; x++) {
      for (var y = y0; y <= y1; y++) {
        var tour = 360 / pas;
        var xx = ((x + tour / 2) % tour + tour) % tour - tour / 2;
        var cle = (y * pas) + "_" + (xx * pas);
        if (carresExistants[cle]) liste.push(cle);
      }
    }
    return liste;
  }

  /* Seuls les carrés à l'écran vont dans la source : après un long voyage,
     la carte n'a pas à redessiner toute l'Europe pour montrer le Japon. */
  var carresAffiches = [];
  function detailGeoJSON() {
    var features = [];
    carresAffiches.forEach(function (cle) {
      if (carres[cle]) features = features.concat(carres[cle]);
    });
    return { type: "FeatureCollection", features: features };
  }

  function redessinerLeDetail() {
    var source = carte && carte.getSource("detail");
    if (source) source.setData(detailGeoJSON());
  }

  function chargerCeQuOnVoit() {
    if (!carte || !monde || carte.getZoom() < ZOOM_DETAIL - 0.7) return;
    carresAffiches = carresVisibles();
    redessinerLeDetail();
    carresAffiches.forEach(function (cle) {
      if (carres[cle] || demandes[cle]) return;
      demandes[cle] = charger("data/autoroutes/d/" + cle + ".json")
        .then(function (d) {
          carres[cle] = carreGeoJSON(d);
          if (carresAffiches.indexOf(cle) >= 0) redessinerLeDetail();
        })
        .catch(function (e) {
          console.warn("[StatsMaps] autoroutes :", e.message);
          demandes[cle] = null;
        });
    });
  }

  function brancherInteractions() {
    carte.on("mousemove", function (e) {
      var dessus = carte.getZoom() >= ZOOM_CLIC &&
        carte.queryRenderedFeatures(e.point, { layers: ["detail-clic"] }).length;
      var pays = carte.queryRenderedFeatures(e.point, { layers: ["pays-clic"] });
      carte.getCanvas().style.cursor =
        dessus || (pays.length && chiffresParIso[TERRITOIRES.pays(pays[0].properties.iso)]) ? "pointer" : "";
    });
    carte.on("click", function (e) {
      if (carte.getZoom() >= ZOOM_CLIC) {
        var routes = carte.queryRenderedFeatures(e.point, { layers: ["detail-clic"] });
        if (routes.length) {
          ouvrirBulle(routes[0].properties, e.lngLat);
          return;
        }
      }
      if (bulle) { bulle.remove(); bulle = null; }
      var pays = carte.queryRenderedFeatures(e.point, { layers: ["pays-clic"] });
      var iso = pays.length && pays[0].properties.iso;
      /* Hong Kong, Porto Rico, Martinique… : la fiche du pays, avec aussi le
         drapeau du territoire où l'on a cliqué (voir territoires.js). */
      var ici = e.lngLat.wrap();
      var terr = TERRITOIRES.trouver(iso, ici.lng, ici.lat);
      iso = TERRITOIRES.pays(iso);
      if (iso && chiffresParIso[iso]) {
        if (iso !== paysChoisi || terr !== terrChoisi) ouvrirPays(iso, false, terr);
      } else if (paysChoisi) {
        fermerPays();
      }
    });
  }

  var TERRITOIRES = window.StatsMapsTerritoires;
  var terrChoisi = "";   /* le territoire où l'on a cliqué, ou rien */

  /* La petite bulle d'une autoroute : son numéro et son état. */
  function ouvrirBulle(p, ou) {
    if (bulle) bulle.remove();
    var etat = Number(p.s);
    var mots = [t("autoroutes_gratuite"), t("autoroutes_a_peage"), t("autoroutes_en_construction"),
                t("autoroutes_projetee")];
    var ref = p.r ? String(p.r).split(";").join(" · ") : t("autoroutes_une_autoroute");
    bulle = new maplibregl.Popup({ closeButton: false, offset: 8, maxWidth: "240px" })
      .setLngLat(ou)
      .setHTML(
        '<div class="bulle-autoroute">' +
        '<span class="bulle-autoroute__trait" style="background:' + COULEURS[etat] + '"></span>' +
        "<b>" + echapper(ref) + "</b>" +
        '<span class="bulle-autoroute__etat">' + echapper(mots[etat] || "") + "</span></div>")
      .addTo(carte);
  }

  /* --- 5. Le panneau de gauche --------------------------------------------- */

  var panneau = {
    titre: document.getElementById("titre-panneau"),
    soustitre: document.getElementById("compteur-pays"),
    recherche: document.getElementById("recherche"),
    liste: document.getElementById("classement"),
    onglets: document.getElementById("criteres"),
    source: document.getElementById("source"),
    retour: document.getElementById("retour"),
  };
  panneau.titreDeLaPage = panneau.titre.textContent;

  function fabriquerOnglets() {
    panneau.onglets.innerHTML = "";
    CRITERES.forEach(function (c) {
      var b = document.createElement("button");
      b.type = "button";
      b.className = "onglet";
      b.textContent = t(c.texte);
      b.setAttribute("aria-selected", c === critere ? "true" : "false");
      b.addEventListener("click", function () {
        critere = c;
        fabriquerOnglets();
        dessinerClassement();
      });
      panneau.onglets.appendChild(b);
    });
  }

  function nomDuPays(iso) {
    return (paysParIso[iso] || {})[langue] || (paysParIso[iso] || {}).en || iso;
  }

  function drapeauDuPays(iso) {
    return window.StatsMapsDrapeau((paysParIso[iso] || {}).d);
  }

  /* Le chiffre d'un pays pour le critère choisi, tel qu'il s'écrit. */
  function valeur(p, clef) {
    var v = p[clef];
    if (clef === "pp") return formater(v || 0, v && v < 1 ? 1 : 0) + " %";
    if (v === null || v === undefined || v === 0) return "—";
    if (clef === "kmh") return formater(v, v < 10 ? 1 : 0) + " km";
    return formater(v) + " km";
  }

  /* Dans l'onglet Péage, TOUS les pays qui ont des autoroutes, même à 0 %
     (la Belgique, l'Allemagne… : demande d'Antonin, 22/12/2026). À égalité,
     le pays qui a le plus de kilomètres passe devant. */
  function paysClasses(clef) {
    var garder = clef === "pp"
      ? function (p) { return (p.km || 0) > 0; }
      : function (p) { return (p[clef] || 0) > 0; };
    return monde.pays.filter(garder).sort(function (a, b) {
      return (b[clef] || 0) - (a[clef] || 0) || (b.km || 0) - (a.km || 0);
    });
  }

  function dessinerClassement() {
    var recherche = sansAccents(panneau.recherche.value.trim());
    var liste = panneau.liste;
    liste.innerHTML = "";
    var pays = paysClasses(critere.clef);
    var rangs = {};
    pays.forEach(function (p, i) { rangs[p.iso] = i + 1; });
    if (recherche) {
      pays = pays.filter(function (p) {
        return sansAccents(nomDuPays(p.iso)).indexOf(recherche) >= 0;
      });
    }
    if (!pays.length) {
      liste.innerHTML = '<li class="vide">' + echapper(t("autoroutes_rien_trouve")) + "</li>";
    }
    pays.forEach(function (p) {
      var li = document.createElement("li");
      li.className = "classement__pays";
      li.innerHTML =
        '<span class="rang">' + formater(rangs[p.iso]) + "</span>" +
        '<span class="drapeau" aria-hidden="true">' + drapeauDuPays(p.iso) + "</span>" +
        '<span class="nom">' + echapper(nomDuPays(p.iso)) + "</span>" +
        '<span class="valeur">' + echapper(valeur(p, critere.clef)) + "</span>";
      li.addEventListener("click", function () { ouvrirPays(p.iso, true); });
      liste.appendChild(li);
    });
    var total = monde.pays.reduce(function (s, p) { return s + (p.km || 0); }, 0);
    panneau.soustitre.textContent =
      formater(monde.pays.filter(function (p) { return p.km > 0; }).length) + " " +
      t("autoroutes_pays") + " · " + formater(total) + " km";
  }

  /* --- 6. La fiche d'un pays ----------------------------------------------- */

  function ouvrirPays(iso, voler, terr) {
    var p = chiffresParIso[iso];
    if (!p) return;
    paysChoisi = iso;
    terrChoisi = terr || "";
    if (voler) volerVersPays(iso);
    dessinerFichePays(p);
    var boite = document.getElementById("panneau");
    if (boite && window.innerWidth <= 860 && !boite.classList.contains("est-ouvert")) {
      document.getElementById("bouton-panneau").click();
    }
  }

  function fermerPays() {
    paysChoisi = null;
    panneau.retour.hidden = true;
    panneau.titre.textContent = panneau.titreDeLaPage;
    panneau.recherche.hidden = false;
    panneau.onglets.hidden = false;
    dessinerClassement();
  }

  function chiffre(texte, mot, couleur) {
    return '<span class="fiche__chiffre">' +
      '<b class="nombre"' + (couleur ? ' style="color:' + couleur + '"' : "") + ">" +
      echapper(texte) + "</b><i>" + echapper(mot) + "</i></span>";
  }

  /* La fiche : les chiffres du pays, et son rang pour chacun. Pas de liste
     des autoroutes (choix d'Antonin, 22/12/2026). */
  function dessinerFichePays(p) {
    panneau.titre.textContent = nomDuPays(p.iso);
    panneau.soustitre.innerHTML =
      '<span class="drapeau" aria-hidden="true">' + drapeauDuPays(p.iso) +
      window.StatsMapsDrapeau(TERRITOIRES.drapeau(terrChoisi)) + "</span>";
    panneau.recherche.hidden = true;
    panneau.onglets.hidden = true;
    panneau.retour.hidden = false;

    var h = ['<li class="fiche">', '<div class="fiche__chiffres">'];
    h.push(chiffre(formater(p.km) + " km", t("autoroutes_d_autoroute")));
    if (p.kmh) h.push(chiffre(valeur(p, "kmh"), t("autoroutes_par_million")));
    h.push(chiffre(valeur(p, "pp"), t("autoroutes_a_peage"), p.pp ? "#b8930a" : ""));
    if (p.kmc) {
      h.push(chiffre(formater(p.kmc) + " km", t("autoroutes_en_construction"), COULEURS[CHANTIER]));
    }
    if (p.kmj) {
      h.push(chiffre(formater(p.kmj) + " km", t("autoroutes_en_projet"), "#d4569b"));
    }
    h.push("</div>");

    /* Les phrases : la part gratuite et à péage en kilomètres, et le rang
       du pays dans chaque classement. */
    var gratuit = Math.max(0, (p.km || 0) - (p.kmp || 0));
    h.push('<p class="fiche__phrase">' + echapper(
      t("autoroutes_phrase_partage")
        .replace("{g}", formater(gratuit))
        .replace("{p}", formater(p.kmp || 0))) + "</p>");
    CRITERES.forEach(function (c) {
      if (!p[c.clef] && !(c.clef === "pp" && p.km)) return;
      var classes = paysClasses(c.clef);
      var rang = classes.indexOf(p) + 1;
      if (rang <= 0) return;
      h.push('<p class="fiche__phrase">' + echapper(
        t("autoroutes_rang")
          .replace("{critere}", t(c.long))
          .replace("{rang}", rang === 1 ? t("autoroutes_ordinal_1")
                                        : t("autoroutes_ordinal").replace("{n}", formater(rang)))
          .replace("{sur}", formater(classes.length))) + "</p>");
    });
    h.push("</li>");
    panneau.liste.innerHTML = h.join("");
  }

  function volerVersPays(iso) {
    var cadre = (paysParIso[iso] || {}).c;
    if (!cadre || !carte) return;
    carte.fitBounds([[cadre[0], cadre[1]], [cadre[2], cadre[3]]],
                    { padding: margesDuCadrage(), maxZoom: 8 });
  }

  function brancherTiroir() {
    var bouton = document.getElementById("bouton-panneau");
    var boite = document.getElementById("panneau");
    if (!bouton || !boite) return;
    bouton.textContent = "☰ " + t("autoroutes_titre");
    bouton.addEventListener("click", function () {
      var ouvert = boite.classList.toggle("est-ouvert");
      bouton.setAttribute("aria-expanded", ouvert ? "true" : "false");
      bouton.textContent = ouvert ? "✕" : "☰ " + t("autoroutes_titre");
    });
  }

  /* --- 7. La légende ------------------------------------------------------- */

  function dessinerLegende() {
    var legende = document.getElementById("legende");
    if (!legende) return;
    function ligne(couleur, texte, pointilles) {
      return '<div class="legende__ligne"><span class="legende__trait' +
        (pointilles ? " legende__trait--pointille" : "") +
        '" style="border-top-color:' + couleur + ';border-top-width:3.5px"></span>' +
        echapper(texte) + "</div>";
    }
    legende.innerHTML =
      '<div class="legende__titre">' + echapper(t("legende")) + "</div>" +
      ligne(COULEURS[GRATUIT], t("autoroutes_leg_gratuite")) +
      ligne(COULEURS[PEAGE], t("autoroutes_leg_peage")) +
      ligne(COULEURS[CHANTIER], t("autoroutes_leg_chantier")) +
      '<div class="legende__note">' + echapper(t("autoroutes_leg_zoom")) + "</div>";
  }

  /* --- 8. Démarrage -------------------------------------------------------- */

  function demarrer() {
    var chargement = document.getElementById("chargement");
    chargement.textContent = t("chargement");

    charger("data/autoroutes/apercu.json")
      .then(function (d) {
        apercu = apercuGeoJSON(d);
        if (carte && carte.getSource("apercu")) carte.getSource("apercu").setData(apercu);
      })
      .catch(function (e) { console.error("[StatsMaps] aperçu autoroutes :", e); });

    Promise.all([charger("data/autoroutes/monde.json"), charger("data/pays.json"),
                 telechargerStyle(),
                 charger("data/frontieres.json").catch(function () { return null; })])
      .then(function (r) {
        monde = r[0];
        monde.pays.forEach(function (p) { chiffresParIso[p.iso] = p; });
        (monde.carres || []).forEach(function (c) { carresExistants[c] = true; });
        r[1].features.forEach(function (f) { paysParIso[f.properties.iso] = f.properties; });

        panneau.recherche.placeholder = t("autoroutes_recherche");
        panneau.retour.textContent = t("autoroutes_retour");
        panneau.retour.hidden = true;
        panneau.retour.addEventListener("click", fermerPays);
        panneau.recherche.addEventListener("input", dessinerClassement);
        panneau.source.innerHTML = t("autoroutes_source").replace("{date}",
          new Intl.DateTimeFormat(langue, { day: "numeric", month: "long", year: "numeric" })
            .format(new Date(monde.maj + "T12:00:00")));

        fabriquerCases();
        fabriquerOnglets();
        dessinerClassement();
        brancherTiroir();
        construireCarte(r[1], r[2], r[3]);
        chargement.hidden = true;
      })
      .catch(function (e) {
        console.error("[StatsMaps] autoroutes :", e);
        chargement.textContent = t("erreur");
      });
  }

  /* Satellite ou plan, clair ou sombre : le nouveau fond efface les couches
     du site, on les repose dès qu'il est prêt. */
  function changerDeFond() {
    if (!carte || !geoPaysGarde) return;
    telechargerStyle().then(function (fond) {
      carte.once("style.load", function () {
        ajouterCouches();
        if (paysChoisi) ouvrirPays(paysChoisi, false);
        dessinerLegende();
      });
      carte.setStyle(fabriquerFond(fond), { diff: false });
      if (window.StatsMapsSatellite) window.StatsMapsSatellite.montrerFond(!!(fond && fond.satellite));
    });
  }
  window.addEventListener("statsmaps:theme", changerDeFond);

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", demarrer);
  } else {
    demarrer();
  }
})();
