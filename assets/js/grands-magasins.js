/* ==========================================================================
   grands-magasins.js — le moteur de la carte des grands magasins, centres
   commerciaux et centres outlet (rubrique Shopping).

   Demandée par Antonin le 27 décembre 2026, sur le modèle de la carte des
   raffineries : chaque lieu est marqué par SON LOGO sur une tuile blanche, à
   tous les zooms :
     en NOIR .... il est ouvert ;
     en ROUGE ... il est fermé ;
     en ORANGE .. il est en construction.
   La fiche donne ses dates d'ouverture et de fermeture et son propriétaire.

   Données : data/grands-magasins/grands-magasins.json, écrit par
   scripts/build_grands_magasins.py (c'est là qu'on corrige).

   Déroulé du fichier :
     1. Réglages et petits outils      4. La fiche d'un lieu
     2. Le fond de carte               5. Le panneau de gauche
     3. La carte et ses logos          6. Démarrage
   ========================================================================== */

(function () {
  "use strict";

  /* --- 1. Réglages et petits outils ---------------------------------------- */

  /* Les trois états, dans l'ordre des cases à cocher. Les couleurs sont celles
     choisies par Antonin (26/12/2026). */
  var ETATS = ["o", "f", "c"];
  var COULEURS = { o: "#16191d", f: "#D3202E", c: "#E8833A" };
  /* Les trois sortes de lieux : grand magasin, centre commercial, outlet. */
  var TYPES = ["g", "c", "o"];
  var CLASSES = { o: "", f: " est-fermee", c: " est-chantier" };
  var TAILLE_LOGO = 72;        /* hauteur de la tuile, en pixels d'écran Retina */
  var ZOOM_LIEU = 16;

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

  /* L'apostrophe du clavier (') et celle du texte (’) comptent pareil : « macy's ». */
  function sansAccents(texte) {
    return String(texte || "").normalize("NFD")
      .replace(/[̀-ͯ]/g, "").replace(/’/g, "'").toLowerCase();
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
  var donnees = null;          /* data/grands-magasins/grands-magasins.json */
  var parId = {};
  var paysParIso = {};         /* "FRA" -> {fr, en, d (drapeau)} */
  var paysParDrapeau = {};     /* "🇫🇷" -> "FRA" */
  var proprios = {};           /* "total" -> {n (nom), d (drapeau), p, l (logo)} */
  var codes = [];              /* tous les propriétaires, dans l'ordre du filtre */
  var nombreDe = {};           /* "central" -> 2 lieux */
  var caches = {};             /* les propriétaires décochés */
  var etatsVus = { o: true, f: true, c: true };
  var typesVus = { g: true, c: true, o: true };
  var bulle = null;
  var choisie = null;
  var geoFrontieres = null;

  function dansLaLangue(nom) {
    return typeof nom === "string" ? nom : (nom[langue] || nom.en);
  }
  function nomDuPays(iso) { return dansLaLangue(paysParIso[iso] || iso) || iso; }
  function drapeauImage(emoji) {
    return emoji && window.StatsMapsDrapeau ? window.StatsMapsDrapeau(emoji) : "";
  }
  /* Aruba, Porto Rico… : rangés dans leur pays (voir territoires.js). */
  var TERRITOIRES = window.StatsMapsTerritoires;
  /* Un propriétaire de Curaçao : dans la liste, le drapeau des Pays-Bas ;
     dans la bulle, les deux. */
  function drapeauDuPaysDe(emoji) {
    var code = TERRITOIRES.duDrapeau(emoji);
    return code ? (paysParIso[TERRITOIRES.pays(code)] || {}).d : emoji;
  }
  function drapeauComplet(emoji) {
    return drapeauImage(TERRITOIRES.duDrapeau(emoji) ? drapeauDuPaysDe(emoji) + emoji : emoji);
  }
  function drapeauDuPays(iso) { return drapeauImage((paysParIso[iso] || {}).d); }
  function nomDe(r) { return dansLaLangue(r.n); }
  function nomDuProprio(code) { return dansLaLangue(proprios[code].n); }

  /* Un lieu se montre si son état et sa sorte sont cochés, et au moins un de
     ses propriétaires. */
  function montre(r) {
    return etatsVus[r.etat] && typesVus[r.type] && r.qui.some(function (q) { return !caches[q[0]]; });
  }

  /* « 1909-03-15 » -> « 15 mars 1909 » ; « 1894-01 » -> « janvier 1894 ». */
  function dateEcrite(date) {
    var m = date.split("-").map(Number);
    if (m.length === 1) return date;
    var options = { year: "numeric", month: "long", timeZone: "UTC" };
    if (m.length === 3) options.day = "numeric";
    return new Date(Date.UTC(m[0], m[1] - 1, m[2] || 1))
      .toLocaleDateString(langue === "en" ? "en-GB" : langue, options);
  }
  function annee(date) { return date.split("-")[0]; }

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
      /* « name_en » aussi : c'est lui que le fond emploie pour les pays et les
         villes en alphabet latin (sinon « Germany » au lieu d'« Allemagne »). */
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
  function fichierDuLogo(r) { return base + "data/grands-magasins/logos/" + r.l; }

  /* Le logo réduit à une seule teinte : ce qui est clair devient transparent,
     ce qui est foncé reste. On peut alors le peindre en noir, rouge ou orange. */
  function masque(image) {
    var l = image.width, h = image.height;
    var toile = document.createElement("canvas");
    toile.width = l; toile.height = h;
    var c = toile.getContext("2d");
    c.drawImage(image, 0, 0);
    var d = c.getImageData(0, 0, l, h), p = d.data, i, encre = 0;
    var x0 = l, y0 = h, x1 = -1, y1 = -1;
    function clarte(i) { return (0.3 * p[i] + 0.59 * p[i + 1] + 0.11 * p[i + 2]) / 255; }
    for (i = 0; i < p.length; i += 4) {
      if (p[i + 3] > 128) encre = Math.max(encre, 1 - clarte(i));
    }
    for (i = 0; i < p.length; i += 4) {
      var a = Math.pow(Math.max(0, 1 - clarte(i)) / (encre || 1), 0.55) * p[i + 3];
      if (a < 40) a = 0;
      p[i + 3] = Math.min(255, a);
      if (a) {
        var x = (i / 4) % l, y = Math.floor(i / 4 / l);
        if (x < x0) x0 = x; if (x > x1) x1 = x;
        if (y < y0) y0 = y; if (y > y1) y1 = y;
      }
    }
    if (x1 < 0) return null;
    c.putImageData(d, 0, 0);
    /* On enlève les marges vides, pour que tous les logos aient la même taille. */
    var net = document.createElement("canvas");
    net.width = x1 - x0 + 1; net.height = y1 - y0 + 1;
    net.getContext("2d").drawImage(toile, -x0, -y0);
    return net;
  }

  function chargerLogo(r) {
    if (!r.l) return Promise.resolve();
    return new Promise(function (ok) {
      var image = new Image();
      image.onload = function () { logos[r.id] = masque(image); ok(); };
      image.onerror = function () { ok(); };
      image.src = fichierDuLogo(r);
    });
  }

  /* Un nom trop long passe sur deux lignes. */
  function enLignes(nom) {
    var mots = nom.split(" ");
    if (nom.length < 11 || mots.length < 2) return [nom];
    var mieux = null;
    for (var i = 1; i < mots.length; i++) {
      var a = mots.slice(0, i).join(" "), b = mots.slice(i).join(" ");
      if (!mieux || Math.max(a.length, b.length) < Math.max(mieux[0].length, mieux[1].length)) mieux = [a, b];
    }
    return mieux;
  }

  function dessinerTuile(r) {
    var etat = r.etat, logo = logos[r.id], couleur = COULEURS[etat];
    var H = TAILLE_LOGO, marge = 5, rayon = 10, dedans = 8;
    var toile = document.createElement("canvas");
    var c = toile.getContext("2d");
    var police = "700 19px system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif";
    var l, h, lignes;
    if (logo) {
      /* Même surface pour tous : un logo carré est haut, un nom est large. */
      var rapport = logo.width / logo.height;
      h = Math.min(H - 2 * marge - 8, 46 / Math.sqrt(Math.max(rapport, 0.7)) * 1.15);
      l = h * rapport;
      if (l > 122) { l = 122; h = l / rapport; }
    } else {
      lignes = enLignes(nomDe(r));
      c.font = police;
      l = Math.max.apply(null, lignes.map(function (x) { return c.measureText(x).width; }));
    }
    var L = Math.round(Math.max(H, l + 2 * marge + 2 * dedans));
    toile.width = L; toile.height = H;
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
    if (etat !== "o") {
      c.lineWidth = 3;
      c.strokeStyle = couleur;
      c.stroke();
    }
    if (logo) {
      var calque = document.createElement("canvas");
      calque.width = Math.ceil(l); calque.height = Math.ceil(h);
      var cc = calque.getContext("2d");
      cc.imageSmoothingQuality = "high";
      cc.drawImage(logo, 0, 0, l, h);
      cc.globalCompositeOperation = "source-in";
      cc.fillStyle = couleur;
      cc.fillRect(0, 0, l, h);
      c.drawImage(calque, (L - l) / 2, (H - h) / 2);
    } else {
      c.font = police;
      c.fillStyle = couleur;
      c.textAlign = "center";
      c.textBaseline = "middle";
      lignes.forEach(function (x, i) {
        c.fillText(x, L / 2, H / 2 + 1 + (i - (lignes.length - 1) / 2) * 22);
      });
    }
    return c.getImageData(0, 0, L, H);
  }

  function nomDeLImage(r) { return "lieu-" + r.id; }
  function ajouterImages() {
    donnees.lieux.forEach(function (r) {
      var id = nomDeLImage(r);
      if (!carte.hasImage(id)) carte.addImage(id, dessinerTuile(r), { pixelRatio: 2 });
    });
  }

  /* Les fermés dessous, les chantiers dessus. */
  function lieuxGeoJSON() {
    var rang = { f: 0, o: 1, c: 2 };
    return { type: "FeatureCollection", features: donnees.lieux.filter(montre).map(function (r) {
      return { type: "Feature", geometry: { type: "Point", coordinates: [r.lon, r.lat] },
        properties: { id: r.id, image: nomDeLImage(r), ordre: rang[r.etat] } };
    }) };
  }

  function ajouterCouches() {
    /* Déjà posées (changement de thème pendant le chargement) : rien à refaire. */
    if (carte.getSource("lieux")) return;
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
    carte.addSource("lieux", { type: "geojson", data: lieuxGeoJSON() });
    carte.addLayer({
      id: "lieux", type: "symbol", source: "lieux",
      layout: {
        "icon-image": ["get", "image"],
        "icon-size": ["interpolate", ["linear"], ["zoom"], 0.5, 0.42, 4, 0.7, 8, 1],
        /* Toutes visibles, à tous les zooms (choix d'Antonin). */
        "icon-allow-overlap": true,
        "symbol-sort-key": ["get", "ordre"],
      },
    });
    if (window.StatsMapsFrontieres && fondActuel && geoFrontieres) {
      window.StatsMapsFrontieres.poser(carte, "lieux");
    }
  }

  /* Un peu plus de marge qu'ailleurs, pour que les logos du bord soient entiers. */
  function margesDeDepart() {
    var m = margesDuCadrage();
    return { top: m.top + 50, right: m.right + 40, bottom: m.bottom, left: m.left + (m.left > 100 ? 75 : 30) };
  }

  /* Au départ, on montre la zone où il y a des lieux : l'Europe pour l'instant,
     le monde quand il y en aura partout. */
  function cadreDesLieux() {
    var cadre = new maplibregl.LngLatBounds();
    donnees.lieux.forEach(function (r) { cadre.extend([r.lon, r.lat]); });
    return cadre;
  }

  function construireCarte(fond) {
    carte = new maplibregl.Map({
      container: "carte",
      style: fabriquerFond(fond),
      bounds: cadreDesLieux(),
      fitBoundsOptions: { padding: margesDeDepart(), maxZoom: 6 },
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
        '<a href="https://fr.wikipedia.org/wiki/Grand_magasin">Wikipedia</a>',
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

    carte.on("mouseenter", "lieux", function () { carte.getCanvas().style.cursor = "pointer"; });
    carte.on("mouseleave", "lieux", function () { carte.getCanvas().style.cursor = ""; });
    carte.on("click", "lieux", function (e) {
      var f = e.features && e.features[0];
      if (f) ouvrirLieu(f.properties.id, false);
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

  /* --- 4. La fiche d'un lieu ---------------------------------------- */

  function etatDe(r) {
    if (r.etat === "f") return t("gm_ferme_en").replace("{annee}", annee(r.ferme));
    return t("gm_etat_" + r.etat);
  }

  /* « 🇸🇦 PIF 40 % (🇸🇦 État saoudien) » : le propriétaire, sa
     part, puis à qui il appartient lui-même. */
  function ligneProprio(q) {
    var p = proprios[q[0]];
    var part = q[1] ? " " + q[1].toLocaleString(langue) + (langue === "fr" ? "\u00a0%" : "%") : "";
    return drapeauComplet(p.d) + echapper(dansLaLangue(p.n)) + part +
      (p.p ? ' <span class="bulle-hotel__groupe">(' + p.p.map(function (x) {
        return drapeauComplet(x[0]) + echapper(dansLaLangue(x[1]));
      }).join(", ") + ")</span>" : "");
  }

  function vignette(r, classe) {
    return r.l
      ? '<img class="' + classe + '" src="' + fichierDuLogo(r) + '" alt="">'
      /* Sans logo : le drapeau de son pays. */
      : '<span class="' + classe + ' est-sans-logo" aria-hidden="true">' + drapeauDuPays(r.iso) + '</span>';
  }

  function rubrique(clef, contenu) {
    return '<div class="bulle-hotel__titre">' + echapper(t(clef)) + '</div>' +
      '<div class="bulle-hotel__chaine">' + contenu + '</div>';
  }

  function contenuDeLaBulle(r) {
    var titre = r.etat === "f" ? "gm_dernier_proprio" : r.qui.length > 1 ? "gm_proprios" : "gm_proprio";
    return '<div class="bulle-hotel bulle-raffinerie">' +
      '<div class="bulle-hotel__entete">' +
        (r.l ? vignette(r, "bulle-hotel__logo") : "") +
        '<div><div class="bulle-hotel__nom">' + echapper(nomDe(r)) + '</div>' +
        '<div class="bulle-hotel__lieu"><span class="drapeau" aria-hidden="true">' +
          drapeauDuPays(r.iso) + drapeauImage(TERRITOIRES.drapeau(r.terr)) + '</span> ' +
          echapper(dansLaLangue(r.v) + ", " + nomDuPays(r.iso)) + '</div></div>' +
      '</div>' +
      '<div class="bulle-hotel__etat' + CLASSES[r.etat] + '">' + echapper(t("gm_type_" + r.type) + " · " + etatDe(r)) + '</div>' +
      (r.ouvert ? rubrique("gm_ouverture", echapper(dateEcrite(r.ouvert))) : "") +
      (r.ferme ? rubrique("gm_fermeture", echapper(dateEcrite(r.ferme))) : "") +
      rubrique(titre, r.qui.map(ligneProprio).join('</div><div class="bulle-hotel__chaine">')) +
      (r.adresse ? rubrique("gm_adresse", echapper(r.adresse)) : "") +
      (r.note ? '<div class="bulle-hotel__note">' + echapper(dansLaLangue(r.note)) + '</div>' : "") +
      (r.url ? '<a class="bulle-hotel__officiel bulle-marque__officiel" href="' + echapper(r.url) +
        '" target="_blank" rel="noopener">' + echapper(t("gm_site")) + '</a>' : "") +
      "</div>";
  }

  function ouvrirLieu(id, voler) {
    var r = parId[id];
    if (!r) return;
    if (bulle) bulle.remove();
    choisie = id;
    bulle = new maplibregl.Popup({ offset: 16, maxWidth: "300px", focusAfterOpen: false })
      .setLngLat([r.lon, r.lat])
      .setHTML(contenuDeLaBulle(r))
      .addTo(carte);
    bulle.on("close", function () {
      if (choisie === id) { choisie = null; dessinerListe(); }
    });
    if (voler) {
      carte.flyTo({ center: [r.lon, r.lat], zoom: Math.max(carte.getZoom(), ZOOM_LIEU),
                    padding: margesDuCadrage(), speed: 1.2 });
      if (window.innerWidth <= 860) fermerTiroir();
    }
    dessinerListe();
  }

  /* --- 5. Le panneau de gauche --------------------------------------------- */

  var panneau = {
    soustitre: document.getElementById("compteur-pays"),
    recherche: document.getElementById("recherche"),
    liste: document.getElementById("classement"),
    onglets: document.getElementById("criteres"),
    source: document.getElementById("source"),
    retour: document.getElementById("retour"),
  };

  /* Les propriétaires sont rangés par pays, dans l'ordre voulu par Antonin
     (celui des chaînes d'hôtels), puis les autres pays par nom. */
  var ORDRE_PAYS = ["🇨🇦", "🇺🇸", "🇬🇧", "🇩🇪", "🇨🇭", "🇫🇷", "🇮🇹", "🇲🇹", "🇸🇪", "🇮🇱", "🇦🇪", "🇮🇳", "🇨🇳", "🇰🇷", "🇯🇵", "🇸🇬"];
  function rangerProprios() {
    function rang(code) {
      var i = ORDRE_PAYS.indexOf(drapeauDuPaysDe(proprios[code].d));
      return i < 0 ? 900 : i;
    }
    function pays(code) { return nomDuPays(paysParDrapeau[drapeauDuPaysDe(proprios[code].d)] || ""); }
    codes = Object.keys(proprios).sort(function (a, b) {
      return rang(a) - rang(b) || pays(a).localeCompare(pays(b), langue) ||
             nomDuProprio(a).localeCompare(nomDuProprio(b), langue);
    });
  }

  function rafraichir() {
    dessinerListe();
    if (carte && carte.getSource("lieux")) carte.getSource("lieux").setData(lieuxGeoJSON());
  }

  /* Les cases, comme celles de la carte des autoroutes (Antonin, 26/12/2026) :
     à gauche l'état du lieu, avec sa couleur (c'est aussi la légende) ; à
     droite, sa sorte. « En construction » n'apparaît que s'il y en a. */
  function fabriquerCases() {
    var boite = document.createElement("div");
    boite.className = "cases-raffineries";
    function colonne(titre, valeurs, vues, texte, couleurs) {
      var col = document.createElement("div");
      col.className = "cases-autoroutes";
      col.setAttribute("role", "group");
      col.setAttribute("aria-label", t(titre));
      valeurs.forEach(function (v) {
        var l = document.createElement("label");
        l.className = "cases-autoroutes__case";
        l.innerHTML = '<input type="checkbox"' + (vues[v] ? " checked" : "") + '>' +
          (couleurs ? '<span class="cases-autoroutes__trait" style="background:' + couleurs[v] + '"></span>' : "") +
          '<span>' + echapper(t(texte(v))) + '</span>';
        l.querySelector("input").addEventListener("change", function (e) {
          vues[v] = e.target.checked;
          rafraichir();
        });
        col.appendChild(l);
      });
      boite.appendChild(col);
    }
    var etats = ETATS.filter(function (e) {
      return e !== "c" || donnees.lieux.some(function (r) { return r.etat === "c"; });
    });
    colonne("legende", etats, etatsVus, function (e) { return "gm_case_" + e; }, COULEURS);
    colonne("gm_type", TYPES, typesVus, function (g) { return "gm_case_type_" + g; });
    panneau.soustitre.parentNode.insertBefore(boite, panneau.soustitre.nextSibling);
  }

  var ouvert = false;
  var filtre = "";
  function fabriquerOnglets() {
    var o = panneau.onglets;
    o.className = "choix-chaines" + (ouvert ? " est-ouvert" : "");
    o.innerHTML = "";
    var visibles = codes.filter(function (m) { return !caches[m]; }).length;

    var ligne = document.createElement("div");
    ligne.className = "choix-chaines__ligne";
    var bouton = document.createElement("button");
    bouton.type = "button";
    bouton.className = "choix-chaines__bouton";
    bouton.setAttribute("aria-expanded", ouvert ? "true" : "false");
    bouton.innerHTML = '<span>' + echapper(t("gm_proprietaires")) + '</span>' +
      '<span class="choix-chaines__compte">' + (visibles === codes.length ? "" : visibles + "/" + codes.length) +
      '</span><span class="choix-chaines__fleche" aria-hidden="true">▾</span>';
    bouton.addEventListener("click", function () {
      ouvert = !ouvert;
      filtre = "";
      fabriquerOnglets();
    });
    ligne.appendChild(bouton);
    o.appendChild(ligne);

    if (!ouvert) return;

    function changer() { fabriquerOnglets(); rafraichir(); }
    var tout = document.createElement("div");
    tout.className = "choix-chaines__tout";
    [["hotels_tout_cocher", false], ["hotels_tout_decocher", true]].forEach(function (x) {
      var b = document.createElement("button");
      b.type = "button";
      b.textContent = t(x[0]);
      b.addEventListener("click", function () {
        codes.forEach(function (m) { caches[m] = x[1]; });
        changer();
      });
      tout.appendChild(b);
    });
    o.appendChild(tout);

    var champ = document.createElement("input");
    champ.type = "search";
    champ.className = "panneau__recherche choix-chaines__cherche";
    champ.placeholder = t("gm_chercher_proprio");
    champ.value = filtre;
    champ.setAttribute("aria-label", t("gm_chercher_proprio"));
    o.appendChild(champ);

    function seulement(liste) {
      codes.forEach(function (m) { caches[m] = liste.indexOf(m) < 0; });
      filtre = "";
      changer();
    }
    function trouves() {
      var c = sansAccents(filtre.trim());
      return codes.filter(function (m) {
        return !c || sansAccents(nomDuProprio(m) + " " + nomDuPays(paysParDrapeau[drapeauDuPaysDe(proprios[m].d)] || "")).indexOf(c) >= 0;
      });
    }
    var ul = document.createElement("ul");
    function filtrer() {
      var ok = trouves();
      ul.className = "choix-chaines__liste" + (filtre.trim() ? " est-filtre" : "");
      Array.prototype.forEach.call(ul.children, function (li) {
        li.hidden = ok.indexOf(li.getAttribute("data-m")) < 0;
      });
    }
    champ.addEventListener("input", function () { filtre = champ.value; filtrer(); });
    champ.addEventListener("keydown", function (e) {
      if (e.key === "Enter") { e.preventDefault(); var ok = trouves(); if (ok.length) seulement(ok); }
    });
    codes.forEach(function (m) {
      var li = document.createElement("li");
      li.innerHTML = '<label><input type="checkbox"' + (caches[m] ? "" : " checked") + '>' +
        '<span class="choix-chaines__nom">' + drapeauImage(drapeauDuPaysDe(proprios[m].d)) + echapper(nomDuProprio(m)) + '</span>' +
        '<span class="choix-chaines__nb">' + nombreDe[m] + '</span></label>' +
        '<button type="button" class="choix-chaines__seule">' + echapper(t("gm_seulement")) + '</button>';
      li.setAttribute("data-m", m);
      li.querySelector("input").addEventListener("change", function (e) {
        caches[m] = !e.target.checked;
        changer();
      });
      li.querySelector("button").addEventListener("click", function () { seulement([m]); });
      ul.appendChild(li);
    });
    o.appendChild(ul);
    filtrer();
  }

  function dessinerListe() {
    var cherche = sansAccents(panneau.recherche.value.trim());
    var visibles = donnees.lieux.filter(montre);
    var liste = !cherche ? visibles : visibles.filter(function (r) { return r.cherche.indexOf(cherche) >= 0; });

    var parPays = {};
    liste.forEach(function (r) { (parPays[r.iso] = parPays[r.iso] || []).push(r); });
    var pays = Object.keys(parPays).sort(function (a, b) {
      return nomDuPays(a).localeCompare(nomDuPays(b), langue);
    });
    panneau.liste.innerHTML = "";
    if (!liste.length) {
      var vide = document.createElement("li");
      vide.className = "classement__vide";
      vide.textContent = t("gm_rien_trouve");
      panneau.liste.appendChild(vide);
    }
    pays.forEach(function (iso) {
      var li = document.createElement("li");
      li.className = "classement__pays classement__pays--titre";
      li.innerHTML = '<span class="drapeau" aria-hidden="true">' + drapeauDuPays(iso) + '</span>' +
        '<span class="nom">' + echapper(nomDuPays(iso)) + '</span>' +
        '<span class="valeur">' + parPays[iso].length + '</span>';
      panneau.liste.appendChild(li);
      parPays[iso].sort(function (a, b) { return nomDe(a).localeCompare(nomDe(b), langue); })
        .forEach(function (r) { panneau.liste.appendChild(ligneLieu(r)); });
    });

    /* « 8 ouverts · 1 fermé » : on ne parle que de ce qu'il y a. */
    var n = { o: 0, f: 0, c: 0 };
    visibles.forEach(function (r) { n[r.etat]++; });
    panneau.soustitre.textContent = ETATS.filter(function (e) { return n[e]; }).map(function (e) {
      return n[e] + " " + t("gm_compte_" + e + (n[e] > 1 ? "s" : ""));
    }).join(" · ");
  }

  function ligneLieu(r) {
    var li = document.createElement("li");
    li.className = "classement__ville ligne-hotel" + (choisie === r.id ? " est-choisi" : "");
    li.innerHTML = vignette(r, "ligne-hotel__logo" + CLASSES[r.etat]) +
      '<span class="nom">' + echapper(nomDe(r)) +
        '<small>' + echapper(dansLaLangue(r.v)) + '</small></span>' +
      '<span class="valeur' + CLASSES[r.etat] + '">' +
        echapper(annee(r.ouvert || "") + (r.ferme ? "–" + annee(r.ferme) : "")) + '</span>';
    li.addEventListener("click", function () { ouvrirLieu(r.id, true); });
    return li;
  }

  function fermerTiroir() {
    var bouton = document.getElementById("bouton-panneau");
    var boite = document.getElementById("panneau");
    if (!boite || !boite.classList.contains("est-ouvert")) return;
    boite.classList.remove("est-ouvert");
    bouton.setAttribute("aria-expanded", "false");
    bouton.textContent = "☰ " + t("gm_titre");
  }

  function brancherTiroir() {
    var bouton = document.getElementById("bouton-panneau");
    var boite = document.getElementById("panneau");
    if (!bouton || !boite) return;
    bouton.textContent = "☰ " + t("gm_titre");
    bouton.addEventListener("click", function () {
      var ouvert = boite.classList.toggle("est-ouvert");
      bouton.setAttribute("aria-expanded", ouvert ? "true" : "false");
      bouton.textContent = ouvert ? "✕" : "☰ " + t("gm_titre");
    });
  }

  /* --- 6. Démarrage -------------------------------------------------------- */

  function demarrer() {
    var chargement = document.getElementById("chargement");
    chargement.textContent = t("chargement");

    var lecture = charger("data/grands-magasins/grands-magasins.json").then(function (d) {
      donnees = d;
      proprios = d.proprietaires;
      return Promise.all(d.lieux.map(chargerLogo));
    });
    Promise.all([lecture, charger("data/pays.json"), telechargerFond(),
                 charger("data/frontieres.json").catch(function () { return null; })])
      .then(function (r) {
        r[1].features.forEach(function (f) { paysParIso[f.properties.iso] = f.properties; });
        Object.keys(paysParIso).forEach(function (iso) { paysParDrapeau[paysParIso[iso].d] = iso; });
        geoFrontieres = r[3] || r[1];
        donnees.lieux.forEach(function (x) {
          parId[x.id] = x;
          TERRITOIRES.ranger(x, "iso", x.lon, x.lat);
          x.qui.forEach(function (q) { nombreDe[q[0]] = (nombreDe[q[0]] || 0) + 1; });
          /* Ce que la barre de recherche regarde : nom, ville, sorte, pays, propriétaires. */
          var p = paysParIso[x.iso] || {};
          x.cherche = sansAccents([].concat(x.n.fr || x.n, x.n.en || "", x.v.fr, x.v.en, x.adresse || "", t("gm_type_" + x.type), p.fr, p.en, TERRITOIRES.noms(x.terr), x.qui.map(function (q) {
            var o = proprios[q[0]];
            return [o].concat((o.p || []).map(function (y) { return { n: y[1] }; }))
              .map(function (y) { return dansLaLangue(y.n); }).join(" ");
          })).join(" "));
        });
        rangerProprios();

        panneau.retour.hidden = true;
        panneau.recherche.placeholder = t("gm_recherche");
        panneau.recherche.addEventListener("input", dessinerListe);
        panneau.source.hidden = true;

        fabriquerCases();
        fabriquerOnglets();
        dessinerListe();
        brancherTiroir();
        construireCarte(r[2]);
        chargement.hidden = true;
      })
      .catch(function (e) {
        console.error("[StatsMaps] grands magasins :", e);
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
