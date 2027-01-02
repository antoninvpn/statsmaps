/* ==========================================================================
   matieres.js — la pierre, la brique, la tuile, le crépi…

   Aucune photo ici : chaque matière est DESSINÉE par le programme, caillou par
   caillou, dans une petite image qui se répète sur les murs à l'échelle réelle.
   Chaque dessin a son jumeau en gris, le relief, qui accroche la lumière.
   ========================================================================== */
(function () {
  "use strict";
  var T = window.THREE, N = 512, graine = 7;
  function h() { graine = (graine * 16807) % 2147483647; return graine / 2147483647; }
  function entre(a, b) { return a + (b - a) * h(); }
  function toile() { var c = document.createElement("canvas"); c.width = c.height = N; return c.getContext("2d"); }
  function hsl(t, s, l) { return "hsl(" + t + "," + s + "%," + l + "%)"; }
  function gris(v) { v = Math.round(v); return "rgb(" + v + "," + v + "," + v + ")"; }
  function grain(g, force, n) { for (var i = 0; i < n; i++) { g.fillStyle = h() < .5 ? "rgba(0,0,0," + force * h() + ")" : "rgba(255,255,255," + force * h() + ")"; var r = entre(.6, 2.4); g.fillRect(h() * N, h() * N, r, r); } }

  function assises(c, r, hauteurs, larg, peindre) {
    var y = 0, i = 0;
    while (y < N - 2) {
      var ht = Math.min(N - y, hauteurs()); if (N - y - ht < 8) ht = N - y;
      var x0 = -entre(0, 40), x = x0, fin = x0 + N;
      while (x < fin - 2) { var w = Math.min(fin - x, larg()); if (fin - x - w < 10) w = fin - x; var t = peindre(i, x, w); [0, N].forEach(function (d) { [[c, t[0]], [r, t[1]]].forEach(function (q) { q[0].fillStyle = q[1]; q[0].beginPath(); q[0].roundRect(x + d + 1.2, y + 1.2, w - 2.4, ht - 2.4, t[2]); q[0].fill(); }); }); x += w; }
      y += ht; i++;
    }
  }
  var dessins = {
    pierre: function (c, r) { // moellons bruns de Baincthun
      c.fillStyle = hsl(36, 14, 46); c.fillRect(0, 0, N, N); r.fillStyle = gris(60); r.fillRect(0, 0, N, N);
      assises(c, r, function () { return entre(17, 31); }, function () { return entre(26, 84); }, function () { var t = h(); return [t < .12 ? hsl(entre(18, 26), entre(18, 26), entre(31, 38)) : t < .3 ? hsl(entre(34, 42), entre(12, 18), entre(42, 49)) : hsl(entre(26, 36), entre(9, 16), entre(32, 42)), gris(entre(130, 220)), 4]; });
      grain(c, .16, 9000); grain(r, .25, 7000);
    },
    brique: function (c, r) {
      c.fillStyle = hsl(28, 20, 62); c.fillRect(0, 0, N, N); r.fillStyle = gris(70); r.fillRect(0, 0, N, N);
      var b = N / 24; for (var i = 0; i < 24; i++) for (var j = -1; j < 9; j++) { var x = j * N / 8 + (i % 2) * N / 16; c.fillStyle = hsl(entre(9, 18), entre(30, 42), entre(31, 41)); c.fillRect(x + 1.5, i * b + 1.5, N / 8 - 3, b - 3); r.fillStyle = gris(entre(160, 210)); r.fillRect(x + 1.5, i * b + 1.5, N / 8 - 3, b - 3); }
      grain(c, .12, 6000);
    },
    enduit: function (c, r) { c.fillStyle = hsl(42, 40, 73); c.fillRect(0, 0, N, N); r.fillStyle = gris(128); r.fillRect(0, 0, N, N); grain(c, .05, 16000); grain(r, .5, 26000); },
    blanc: function (c, r) { c.fillStyle = hsl(42, 27, 75); c.fillRect(0, 0, N, N); r.fillStyle = gris(140); r.fillRect(0, 0, N, N); grain(c, .05, 9000); grain(r, .18, 9000); for (var i = 0; i < 8; i++) { c.fillStyle = "rgba(70,55,35,.20)"; r.fillStyle = gris(70); c.fillRect(0, i * 64, N, 1.6); r.fillRect(0, i * 64, N, 2); for (var j = 0; j < 4; j++) { c.fillRect(j * 128 + (i % 2) * 64, i * 64, 1.6, 64); r.fillRect(j * 128 + (i % 2) * 64, i * 64, 2, 64); } } },
    dalle: function (c, r) { c.fillStyle = hsl(40, 14, 58); c.fillRect(0, 0, N, N); r.fillStyle = gris(80); r.fillRect(0, 0, N, N); for (var i = 0; i < 4; i++) for (var j = -1; j < 4; j++) { c.fillStyle = hsl(40, entre(12, 20), entre(66, 74)); c.fillRect(j * 128 + (i % 2) * 64 + 2, i * 128 + 2, 124, 124); r.fillStyle = gris(170); r.fillRect(j * 128 + (i % 2) * 64 + 2, i * 128 + 2, 124, 124); if (j === 3 && i % 2) { c.fillRect(-64 + 2, i * 128 + 2, 124, 124); } } grain(c, .08, 9000); },
    tuile: function (c, r) { // petites tuiles plates, brun-rouge
      c.fillStyle = hsl(12, 30, 20); c.fillRect(0, 0, N, N); var n = 16, p = N / n;
      for (var i = 0; i < n; i++) { var g = r.createLinearGradient(0, i * p, 0, (i + 1) * p); g.addColorStop(0, gris(60)); g.addColorStop(.12, gris(40)); g.addColorStop(1, gris(225)); r.fillStyle = g; r.fillRect(0, i * p, N, p);
        for (var j = -1; j <= n; j++) { var x = j * p + (i % 2) * p / 2, t = h(); c.fillStyle = t < .12 ? hsl(entre(16, 26), 16, entre(33, 38)) : hsl(entre(9, 18), entre(20, 30), entre(23, 31)); c.fillRect(x + .8, i * p + 2, p - 1.6, p - 2.5); r.fillStyle = gris(40); r.fillRect(x - .8, i * p, 1.6, p); } }
      grain(c, .14, 9000);
    },
    losBrique: function (c, r) { dessins.brique(c, r); losanges(c, r, hsl(42, 32, 78)); },
    losEnduit: function (c, r) { dessins.blanc(c, r); losanges(c, r, hsl(16, 30, 42)); },
    gravier: function (c, r) { c.fillStyle = hsl(38, 24, 66); c.fillRect(0, 0, N, N); r.fillStyle = gris(120); r.fillRect(0, 0, N, N); for (var i = 0; i < 9000; i++) { c.fillStyle = hsl(entre(28, 44), entre(10, 30), entre(50, 82)); var a = h() * N, b = h() * N, d = entre(1.5, 4.5); c.fillRect(a, b, d, d); r.fillStyle = gris(entre(90, 220)); r.fillRect(a, b, d, d); } },
    allee: function (c, r) { c.fillStyle = hsl(38, 12, 66); c.fillRect(0, 0, N, N); r.fillStyle = gris(128); r.fillRect(0, 0, N, N); grain(c, .14, 22000); grain(r, .4, 16000); },
    gazon: function (c, r) { c.fillStyle = hsl(92, 34, 31); c.fillRect(0, 0, N, N); r.fillStyle = gris(110); r.fillRect(0, 0, N, N); for (var i = 0; i < 16000; i++) { var x = h() * N, y = h() * N; c.strokeStyle = hsl(entre(78, 104), entre(28, 46), entre(22, 42)); c.beginPath(); c.moveTo(x, y); c.lineTo(x + entre(-3, 3), y - entre(3, 8)); c.stroke(); r.fillStyle = gris(entre(60, 200)); r.fillRect(x, y, 2, 4); } },
    terre: function (c, r) { c.fillStyle = gris(185); c.fillRect(0, 0, N, N); r.fillStyle = gris(128); r.fillRect(0, 0, N, N); for (var i = 0; i < 15000; i++) { c.fillStyle = gris(entre(120, 250)); c.save(); c.translate(h() * N, h() * N); c.rotate(h() * 6.3); c.fillRect(0, 0, entre(2, 9), entre(1, 2.5)); c.restore(); } grain(r, .5, 14000); },
    porte: function (c, r) { for (var i = 0; i < 8; i++) { c.fillStyle = hsl(29, entre(38, 46), entre(33, 40)); c.fillRect(i * 64, 0, 62, N); c.fillStyle = hsl(28, 40, 16); c.fillRect(i * 64 + 62, 0, 2, N); } grain(c, .15, 6000); r.fillStyle = gris(128); r.fillRect(0, 0, N, N); }
  };
  function losanges(c, r, couleur) {
    [[c, couleur, 15], [r, gris(255), 15]].forEach(function (q) { var g = q[0]; g.strokeStyle = q[1]; g.lineWidth = q[2]; for (var k = -4; k < 8; k++) { g.beginPath(); g.moveTo(k * 128, 0); g.lineTo(k * 128 + 256, N); g.stroke(); g.beginPath(); g.moveTo(k * 128, 0); g.lineTo(k * 128 - 256, N); g.stroke(); } });
  }
  function texture(ctx, couleur, metres, aniso) { var t = new T.CanvasTexture(ctx.canvas); t.wrapS = t.wrapT = T.RepeatWrapping; t.colorSpace = couleur ? T.SRGBColorSpace : T.NoColorSpace; if (metres) t.repeat.set(1 / metres, 1 / metres); t.anisotropy = aniso; return t; }

  /* Une vitre : le reflet sombre, et de chaque côté un rideau clair. */
  function vitre(allumee) {
    var c = toile(), g = c.createLinearGradient(0, 0, 0, N);
    if (allumee) { g.addColorStop(0, "#ffdf9c"); g.addColorStop(.5, "#ffc667"); g.addColorStop(1, "#d98f3a"); } else { g.addColorStop(0, "#1d2529"); g.addColorStop(1, "#3a3a36"); }
    c.fillStyle = g; c.fillRect(0, 0, N, N);
    [0, 1].forEach(function (d) { for (var i = 0; i < 9; i++) { var l = allumee ? 74 + (i % 2) * 12 : 52 + (i % 2) * 14; c.fillStyle = hsl(40, allumee ? 75 : 22, l); var x = i * 15; c.beginPath(); c.moveTo(d ? N - x : x, 0); c.lineTo(d ? N - x - 15 : x + 15, 0); c.lineTo(d ? N - x * .7 - 10 : x * .7 + 10, N); c.lineTo(d ? N - x * .7 : x * .7, N); c.fill(); } });
    return c;
  }
  function feuilles(teintes, fleurs) {
    var c = toile(); c.clearRect(0, 0, N, N);
    for (var i = 0; i < (fleurs ? 150 : 620); i++) { var a = h() * 6.3, d = Math.sqrt(h()) * 215, x = 256 + d * Math.cos(a), y = 256 + d * Math.sin(a), t = teintes[Math.floor(h() * teintes.length)]; c.fillStyle = hsl(t[0] + entre(-6, 6), t[1], t[2] + entre(-8, 8)); c.save(); c.translate(x, y); c.rotate(h() * 6.3); c.beginPath(); c.ellipse(0, 0, fleurs ? 24 : 19, fleurs ? 20 : 7, 0, 0, 6.3); c.fill(); c.restore(); }
    return c;
  }
  function texte(mots, l, ht, police, couleur) { var c = document.createElement("canvas"); c.width = l; c.height = ht; var g = c.getContext("2d"); g.fillStyle = couleur; g.font = police; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(mots, l / 2, ht / 2, l - 10); return g; }
  function drapeau(uk) {
    var c = document.createElement("canvas"); c.width = 240; c.height = 150; var g = c.getContext("2d");
    if (!uk) { ["#1f3c88", "#f4f2ea", "#c8313a"].forEach(function (k, i) { g.fillStyle = k; g.fillRect(i * 80, 0, 80, 150); }); return g; }
    g.fillStyle = "#1b2f6b"; g.fillRect(0, 0, 240, 150);
    [["#f4f2ea", 30], ["#c8313a", 10]].forEach(function (k) { g.strokeStyle = k[0]; g.lineWidth = k[1]; g.beginPath(); g.moveTo(0, 0); g.lineTo(240, 150); g.moveTo(240, 0); g.lineTo(0, 150); g.stroke(); });
    [["#f4f2ea", 50], ["#c8313a", 30]].forEach(function (k) { g.fillStyle = k[0]; g.fillRect(0, 75 - k[1] / 2, 240, k[1]); g.fillRect(120 - k[1] / 2, 0, k[1], 150); });
    return g;
  }

  window.Matieres = function (aniso) {
    var m = {}, D = T.DoubleSide;
    /* [mètres couverts par une image, relief, rugosité] */
    var reglages = { pierre: [3, 2.2, .95], brique: [1.8, 1.2, .92], enduit: [3, .7, .95], blanc: [3, .4, .85], dalle: [2.4, .8, .9], tuile: [2.6, 2.4, .85], losBrique: [2.6, 1.5, .92], losEnduit: [2.9, 1.2, .9], gravier: [3, .9, 1], allee: [5, .4, .95], gazon: [3, 1, 1], terre: [4, .8, 1], porte: [1.3, .4, .7] };
    Object.keys(reglages).forEach(function (nom) {
      var c = toile(), r = toile(), q = reglages[nom]; graine = 7 + nom.length * 131; dessins[nom](c, r);
      m[nom] = new T.MeshStandardMaterial({ map: texture(c, true, q[0], aniso), bumpMap: texture(r, false, q[0], aniso), bumpScale: q[1], roughness: q[2], side: D });
    });
    function uni(c, o) { return new T.MeshStandardMaterial(Object.assign({ color: c, roughness: .8, side: D }, o || {})); }
    m.marche = m.dalle; m.bois = uni("#57271f", { roughness: .65 }); m.fer = uni("#3b3b3a", { roughness: .5, metalness: .5 }); m.noir = uni("#15120f"); m.zinc = uni("#8a8f90", { roughness: .6, metalness: .2 }); m.pneu = uni("#191919");
    m.parasol = uni("#efe3c2"); m.voitureA = uni("#e9e2cc", { roughness: .3 }); m.voitureB = uni("#26344d", { roughness: .25 }); m.voitureC = uni("#5c1f1d", { roughness: .25 });
    m.verriere = uni("#a9bdc4", { roughness: .12, metalness: .35, emissive: "#ffca78", emissiveIntensity: 0 });
    var v = texture(vitre(false), true, 0, aniso), va = texture(vitre(true), true, 0, aniso);
    m.vitre = new T.MeshStandardMaterial({ map: v, roughness: .14, metalness: .35, side: D });
    m.vitreA = new T.MeshStandardMaterial({ map: v, roughness: .14, metalness: .35, side: D, emissiveMap: va, emissive: "#ffffff", emissiveIntensity: 0 });
    m.vitreG = new T.MeshStandardMaterial({ color: "#2b3031", roughness: .12, metalness: .4, side: D, emissive: "#ffbe63", emissiveIntensity: 0 });
    var fl = texture(feuilles([[350, 62, 50], [340, 55, 66], [5, 66, 48], [100, 32, 30], [105, 30, 26], [45, 40, 85]], true), true, 0, aniso), fe = texture(feuilles([[96, 30, 29], [88, 32, 34], [104, 28, 24]]), true, 0, aniso), pi = texture(feuilles([[118, 22, 20], [104, 24, 25], [128, 18, 17]]), true, 0, aniso);
    m.fleur = new T.MeshStandardMaterial({ map: fl, alphaTest: .45, roughness: 1, side: D });
    m.feuille = new T.MeshStandardMaterial({ map: fe, alphaTest: .4, roughness: 1, side: D }); m.aiguille = new T.MeshStandardMaterial({ map: pi, alphaTest: .4, roughness: 1, side: D });
    m.haie = uni("#3d5a2c", { roughness: 1 }); m.feuillage = uni("#365227", { roughness: 1 }); m.ecorce = uni("#5d4a3a", { roughness: 1 });
    m.lanterne = uni("#fff0cf", { emissive: "#ffc56e", emissiveIntensity: 0 });
    m.devise = new T.MeshStandardMaterial({ map: texture(texte("NEC PLVRIBVS IMPAR", 920, 100, "600 74px Georgia, serif", "#6b5a44"), true, 0, aniso), transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 });
    m.enseigne = new T.MeshStandardMaterial({ map: texture(texte("ROYAL PICARDY", 1536, 256, "700 215px Arial, sans-serif", "#1c1a19"), true, 0, aniso), alphaTest: .5, side: D });
    m.drapeauFR = uni("#ffffff", { map: texture(drapeau(false), true, 0, aniso) }); m.drapeauUK = uni("#ffffff", { map: texture(drapeau(true), true, 0, aniso) });
    m.solForet = new T.MeshStandardMaterial({ map: m.terre.map, bumpMap: m.terre.bumpMap, bumpScale: .8, vertexColors: true, roughness: 1 });
    m.nuit = function (oui) { m.vitreA.emissiveIntensity = oui ? 1.15 : 0; m.vitreG.emissiveIntensity = oui ? .95 : 0; m.verriere.emissiveIntensity = oui ? .5 : 0; m.lanterne.emissiveIntensity = oui ? 3 : 0; };
    /* Les matières d'une ville entière (calais-modele.js). Elles ne sont
       dessinées que si on les demande, pour ne pas ralentir les autres pages. */
    m.ville = function () {
      var dv = {
        crepi: function (c, r) { c.fillStyle = gris(226); c.fillRect(0, 0, N, N); r.fillStyle = gris(128); r.fillRect(0, 0, N, N); grain(c, .06, 14000); grain(r, .3, 16000); for (var i = 0; i < 26; i++) { var x = h() * N, g = c.createLinearGradient(0, 0, 0, N); g.addColorStop(0, "rgba(70,60,45,.04)"); g.addColorStop(1, "rgba(70,60,45,0)"); c.fillStyle = g; c.fillRect(x, 0, entre(3, 22), N); } },
        taille: function (c, r) { // pierre de taille blanche, noircie par le temps
          c.fillStyle = hsl(40, 12, 50); c.fillRect(0, 0, N, N); r.fillStyle = gris(70); r.fillRect(0, 0, N, N);
          for (var i = 0; i < 8; i++) for (var j = -1; j < 5; j++) { var x = j * 128 + (i % 2) * 64, t = entre(64, 76), q = entre(8, 18), g = entre(175, 205); [0].forEach(function () { c.fillStyle = hsl(40, q, t); c.fillRect(x + 1, i * 64 + 1, 126, 62); r.fillStyle = gris(g); r.fillRect(x + 2, i * 64 + 2, 124, 60); }); }
          grain(c, .13, 12000); grain(r, .2, 9000);
        },
        petitMoellon: function (c, r) { // petits moellons gris-blond, assises serrées
          c.fillStyle = hsl(38, 16, 42); c.fillRect(0, 0, N, N); r.fillStyle = gris(60); r.fillRect(0, 0, N, N);
          assises(c, r, function () { return entre(19, 24); }, function () { return entre(26, 62); }, function () { return [hsl(entre(34, 44), entre(7, 16), entre(44, 62)), gris(entre(150, 215))]; });
          grain(c, .16, 9000); grain(r, .2, 7000);
        },
        vieux: function (c, r) { // la tour du Guet : briques et pierres mêlées
          c.fillStyle = hsl(36, 14, 44); c.fillRect(0, 0, N, N); r.fillStyle = gris(70); r.fillRect(0, 0, N, N); var b = N / 20;
          for (var i = 0; i < 20; i++) for (var j = -1; j < 8; j++) { var x = j * N / 7 + (i % 2) * N / 14, t = h(); c.fillStyle = t < .25 ? hsl(entre(18, 28), entre(12, 22), entre(36, 46)) : hsl(entre(34, 44), entre(6, 14), entre(44, 60)); c.fillRect(x + 1.5, i * b + 1.5, N / 7 - 3, b - 3); r.fillStyle = gris(entre(140, 215)); r.fillRect(x + 2, i * b + 2, N / 7 - 4, b - 4); }
          grain(c, .2, 13000); grain(r, .3, 9000);
        },
        blonde: function (c, r) { // la brique de sable jaune du pays
          c.fillStyle = hsl(38, 18, 52); c.fillRect(0, 0, N, N); r.fillStyle = gris(70); r.fillRect(0, 0, N, N); var b = N / 24;
          for (var i = 0; i < 24; i++) for (var j = -1; j < 9; j++) { var x = j * N / 8 + (i % 2) * N / 16, t = h(); c.fillStyle = t < .12 ? hsl(entre(20, 28), entre(24, 36), entre(42, 54)) : hsl(entre(33, 42), entre(26, 42), entre(52, 70)); c.fillRect(x + 1.5, i * b + 1.5, N / 8 - 3, b - 3); r.fillStyle = gris(entre(150, 215)); r.fillRect(x + 2, i * b + 2, N / 8 - 4, b - 4); }
          grain(c, .16, 12000); grain(r, .25, 9000);
        },
        panneF: function (c, r) { // les pannes flamandes, grandes tuiles ondulées
          c.fillStyle = hsl(12, 34, 20); c.fillRect(0, 0, N, N); var n = 10, e = 12;
          for (var i = 0; i < n; i++) for (var j = 0; j < e; j++) {
            var x = j * N / e, y = i * N / n, l = entre(33, 41), t = entre(9, 17), k = entre(28, 40), g = c.createLinearGradient(x, 0, x + N / e, 0), q = r.createLinearGradient(x, 0, x + N / e, 0);
            g.addColorStop(0, hsl(t, k, l * .62)); g.addColorStop(.3, hsl(t, k, l * 1.12)); g.addColorStop(.7, hsl(t, k, l)); g.addColorStop(1, hsl(t, k, l * .6)); q.addColorStop(0, gris(40)); q.addColorStop(.35, gris(235)); q.addColorStop(1, gris(50));
            c.fillStyle = g; c.fillRect(x, y, N / e, N / n - 3); r.fillStyle = q; r.fillRect(x, y, N / e, N / n - 3);
          }
          grain(c, .16, 9000);
        },
        ardoiseF: function (c, r) { c.fillStyle = hsl(215, 8, 20); c.fillRect(0, 0, N, N); r.fillStyle = gris(50); r.fillRect(0, 0, N, N); for (var i = 0; i < 16; i++) for (var j = -1; j < 16; j++) { c.fillStyle = hsl(entre(205, 225), entre(5, 11), entre(30, 41)); c.fillRect(j * 32 + (i % 2) * 16 + 1, i * 32 + 1, 30, 30); r.fillStyle = gris(entre(140, 190)); r.fillRect(j * 32 + (i % 2) * 16 + 1, i * 32 + 1, 30, 30); } grain(c, .1, 6000); },
        paveF: function (c, r) { c.fillStyle = hsl(36, 9, 34); c.fillRect(0, 0, N, N); r.fillStyle = gris(40); r.fillRect(0, 0, N, N); for (var i = 0; i < 16; i++) for (var j = -1; j < 12; j++) { var x = j * N / 12 + (i % 2) * N / 24, l = entre(46, 58); c.fillStyle = hsl(entre(30, 44), entre(5, 11), l); c.fillRect(x + 2, i * 32 + 2, N / 12 - 4, 28); r.fillStyle = gris(entre(170, 230)); r.fillRect(x + 3, i * 32 + 3, N / 12 - 6, 26); } grain(c, .14, 9000); }
      };
      var rg = { crepi: [4, .5, .95], taille: [3.2, .9, .9], petitMoellon: [3.4, 1.4, .95], vieux: [1.9, 1.4, .95], blonde: [1.9, 1.1, .93], panneF: [2.5, 2.4, .85], ardoiseF: [3.2, 1, .7], paveF: [2.6, 1.3, .9] };
      Object.keys(dv).forEach(function (nom) { var c = toile(), r = toile(), q = rg[nom]; graine = 7 + nom.length * 131; dv[nom](c, r); m[nom] = new T.MeshStandardMaterial({ map: texture(c, true, q[0], aniso), bumpMap: texture(r, false, q[0], aniso), bumpScale: q[1], roughness: q[2], side: D }); });
      function teinte(nom, de, couleur) { m[nom] = m[de].clone(); m[nom].color.set(couleur); }
      teinte("pierreG", "taille", "#f1e8d4"); teinte("pierreO", "taille", "#8d8676"); teinte("moellon", "petitMoellon", "#e6dcc8"); teinte("guet", "vieux", "#fff3de");
      teinte("cr1", "crepi", "#e9dfc6"); teinte("cr2", "crepi", "#e3c99b"); teinte("cr3", "crepi", "#f3ecdc"); teinte("cr4", "crepi", "#c9c0ae"); teinte("cr5", "crepi", "#b5a98f"); teinte("cr6", "crepi", "#dcc3a8");
      teinte("briqueJ", "brique", "#e8d2a6"); teinte("mitre", "crepi", "#a5573a"); m.cour = uni("#a79c86", { roughness: 1 });
      teinte("nef", "blonde", "#f3ecdc"); teinte("clocher", "blonde", "#e9cba0"); teinte("courgain", "blonde", "#d6cbb8"); teinte("rempart", "blonde", "#cfc6b0"); teinte("phareJ", "blonde", "#f7dfae"); teinte("quai", "taille", "#8f897c"); teinte("phareB", "crepi", "#f7f2e6"); teinte("ballast", "crepi", "#7d776c"); teinte("tuileR", "panneF", "#ff9a7c");
      /* la pierre claire et fine de la Poste : des joints à peine visibles */
      var pf = toile(), i; graine = 99; pf.fillStyle = "#ddd3bd"; pf.fillRect(0, 0, N, N); for (i = 0; i < 40; i++) { pf.fillStyle = hsl(40, entre(20, 30), entre(77, 83)); pf.fillRect((i % 5) * 103 + (Math.floor(i / 5) % 2) * 51 - 51, Math.floor(i / 5) * 64, 102, 63); } grain(pf, .07, 12000);
      m.pierreP = new T.MeshStandardMaterial({ map: texture(pf, true, 4.5, aniso), roughness: .9, side: D }); m.pierreM = m.crepi.clone(); m.pierreM.color.set("#dccfb2"); m.pierreP.color.set("#dcd0b6"); m.joint = uni("#9a9079", { roughness: 1 });
      m.solV = uni("#8f8a72", { roughness: 1 }); m.eau = uni("#43564f", { roughness: .12, metalness: .25 }); m.lanterneF = uni("#b89a4a", { roughness: .4, metalness: .6 });
      m.panneF.color.set("#e0d4cc"); m.panne = m.panneF; m.ardoise = m.ardoiseF; m.pave = m.paveF;
      m.cadre = uni("#e9e4d6"); m.rail = uni("#55524c", { roughness: .35, metalness: .7 }); m.cuivre = uni("#6f9c83", { roughness: .7 }); m.voitureN = uni("#1b1c1f", { roughness: .25 });
      m.boisV = uni("#2c4636"); m.boisN = uni("#2b2622"); m.boisR = uni("#6b2a20"); m.boisB = uni("#2d4258"); m.voletV = uni("#5a7361"); m.voletG = uni("#8d9896"); m.porteV = m.noir;
      m.storeE = uni("#e6dcc2"); m.storeR = uni("#9c4433"); m.tramB = uni("#ece3c8", { roughness: .45 }); m.tramT = uni("#8b8778"); m.kiosque = uni("#dfe3dc"); m.kiosqueT = uni("#8d9591", { roughness: .6, metalness: .2 });
      m.vitrine = new T.MeshStandardMaterial({ color: "#4a4a44", roughness: .12, metalness: .35, side: D, emissive: "#ffbf6a", emissiveIntensity: 0 });
      /* --- Ce que demandent les façades détaillées ------------------------- */
      function ctx(l, ht) { var c = document.createElement("canvas"); c.width = l; c.height = ht; return c.getContext("2d"); }
      /* une fenêtre à deux vantaux et quatre rangées de carreaux, avec rideaux */
      function croisee(allumee, seulementLumiere) {
        var g = ctx(256, 512), i, k; g.drawImage(vitre(allumee).canvas, 0, 0, 256, 512);
        if (!allumee) { var d = g.createLinearGradient(0, 0, 256, 512); d.addColorStop(0, "rgba(190,210,225,.28)"); d.addColorStop(.45, "rgba(190,210,225,.04)"); d.addColorStop(1, "rgba(190,210,225,.14)"); g.fillStyle = d; g.fillRect(0, 0, 256, 512); }
        var f = seulementLumiere ? "#000000" : "#e9e4d6", o = seulementLumiere ? "#000000" : "rgba(40,34,26,.45)";
        function barre(x, y, l, t) { g.fillStyle = o; g.fillRect(x + 2, y + 3, l, t); g.fillStyle = f; g.fillRect(x, y, l, t); }
        for (i = 1; i < 4; i++) barre(0, i * 128 - 3, 256, 7); barre(116, 0, 24, 512); barre(0, 0, 16, 512); barre(240, 0, 16, 512); barre(0, 0, 256, 15); barre(0, 486, 256, 26); if (!seulementLumiere) { g.fillStyle = "rgba(40,34,26,.5)"; g.fillRect(127, 0, 2, 512); }
        return g;
      }
      var fj = texture(croisee(false), true, 0, aniso), fn = texture(croisee(true, true), true, 0, aniso);
      m.fen = new T.MeshStandardMaterial({ map: fj, roughness: .35, metalness: .12, side: D }); m.fenA = new T.MeshStandardMaterial({ map: fj, roughness: .35, metalness: .12, side: D, emissiveMap: fn, emissive: "#ffffff", emissiveIntensity: 0 });
      /* la persienne : un cadre et ses lames */
      var gp = ctx(64, 256), i; gp.fillStyle = "#dadada"; gp.fillRect(0, 0, 64, 256); for (i = 0; i < 22; i++) { gp.fillStyle = "#6d6d6d"; gp.fillRect(8, 10 + i * 11, 48, 4); gp.fillStyle = "#f4f4f4"; gp.fillRect(8, 14 + i * 11, 48, 5); } gp.fillStyle = "#dadada"; gp.fillRect(0, 122, 64, 12); gp.fillStyle = "#555"; gp.fillRect(0, 0, 2, 256); gp.fillRect(62, 0, 2, 256);
      var tp = texture(gp, true, 0, aniso); [["voletP", "#6f8a76"], ["voletP2", "#c9c7ba"], ["voletP3", "#7c8f9c"]].forEach(function (q) { m[q[0]] = new T.MeshStandardMaterial({ map: tp, color: q[1], roughness: .8, side: D }); });
      /* le fer forgé, découpé à jour */
      var gf = ctx(128, 256); gf.clearRect(0, 0, 128, 256); gf.strokeStyle = "#1d1d1c"; gf.lineWidth = 9; gf.beginPath(); [16, 48, 80, 112].forEach(function (x) { gf.moveTo(x, 0); gf.lineTo(x, 256); }); gf.stroke(); gf.lineWidth = 10; gf.beginPath(); [8, 60, 200, 248].forEach(function (y) { gf.moveTo(0, y); gf.lineTo(128, y); }); gf.stroke(); gf.lineWidth = 8; gf.beginPath(); gf.arc(32, 130, 22, 0, 7); gf.moveTo(118, 130); gf.arc(96, 130, 22, 0, 7); gf.stroke(); gf.beginPath(); gf.moveTo(0, 62); gf.lineTo(64, 198); gf.moveTo(64, 62); gf.lineTo(128, 198); gf.stroke();
      m.ferro = new T.MeshStandardMaterial({ map: texture(gf, true, 0, aniso), alphaTest: .32, roughness: .6, metalness: .3, side: D });
      /* la porte à panneaux */
      var gd = ctx(128, 256); gd.fillStyle = "#39463c"; gd.fillRect(0, 0, 128, 256); [[14, 14, 44, 92], [70, 14, 44, 92], [14, 120, 44, 60], [70, 120, 44, 60], [14, 194, 44, 48], [70, 194, 44, 48]].forEach(function (q) { gd.fillStyle = "#1e2620"; gd.fillRect(q[0], q[1], q[2], q[3]); gd.fillStyle = "#465549"; gd.fillRect(q[0] + 4, q[1] + 5, q[2] - 7, q[3] - 8); }); gd.fillStyle = "#1a201b"; gd.fillRect(62, 0, 4, 256); gd.fillStyle = "#c9a24e"; gd.beginPath(); gd.arc(74, 112, 5, 0, 7); gd.fill();
      m.porteB = new T.MeshStandardMaterial({ map: texture(gd, true, 0, aniso), roughness: .6, side: D });
      /* la vitrine : étagères et marchandises derrière la glace */
      function etalage(nuit) {
        var g = ctx(1024, 512), k, x; graine = 4711; var d = g.createLinearGradient(0, 0, 0, 512); d.addColorStop(0, nuit ? "#ffd58a" : "#3a3a36"); d.addColorStop(1, nuit ? "#c98638" : "#22211e"); g.fillStyle = d; g.fillRect(0, 0, 1024, 512);
        [190, 320, 440].forEach(function (y, r) { g.fillStyle = nuit ? "#7a4f22" : "#57493a"; g.fillRect(0, y, 1024, 9); for (x = 6; x < 1010;) { var l = entre(14, 44), ht = entre(24, r === 2 ? 88 : 96), t = entre(0, 360), c = h(); g.fillStyle = c < .5 ? hsl(entre(20, 48), entre(18, 46), nuit ? entre(48, 74) : entre(34, 66)) : hsl(t, entre(14, 34), nuit ? entre(40, 62) : entre(26, 50)); if (c < .25) { g.beginPath(); g.ellipse(x + l / 2, y - ht * .3, l / 2, ht * .3, 0, 0, 7); g.fill(); } else g.fillRect(x, y - ht, l, ht); x += l + entre(2, 12); } });
        if (!nuit) { d = g.createLinearGradient(0, 0, 1024, 512); d.addColorStop(0, "rgba(200,215,225,.25)"); d.addColorStop(.3, "rgba(200,215,225,.03)"); d.addColorStop(.6, "rgba(200,215,225,.2)"); d.addColorStop(1, "rgba(200,215,225,.05)"); g.fillStyle = d; g.fillRect(0, 0, 1024, 512); }
        g.fillStyle = nuit ? "#000" : "#2b2622"; g.fillRect(0, 84, 1024, 8); return g;
      }
      m.etalage = new T.MeshStandardMaterial({ map: texture(etalage(false), true, 0, aniso), roughness: .2, metalness: .2, side: D, emissiveMap: texture(etalage(true), true, 0, aniso), emissive: "#ffffff", emissiveIntensity: 0 }); m.vitrine = m.etalage;
      /* trente-deux enseignes de métiers, réunies dans une seule image */
      var gs = ctx(1024, 1536), FONDS = [["#26302a", "#e9dfbf"], ["#2b2622", "#efdca8"], ["#5a1f1b", "#f0e2bd"], ["#22303c", "#efe6cf"], ["#e9e0c8", "#3a2a20"], ["#1e3b2c", "#efe6cf"]];
      ["CAFÉ", "ESTAMINET", "BOULANGERIE", "PÂTISSERIE", "ÉPICERIE", "VINS & SPIRITUEUX", "BOUCHERIE", "CHARCUTERIE", "MERCERIE", "BONNETERIE", "CHAUSSURES", "CHAPELLERIE", "COIFFEUR", "TABAC", "JOURNAUX – LIBRAIRIE", "PAPETERIE", "HORLOGERIE", "BIJOUTERIE", "QUINCAILLERIE", "COUTELLERIE", "DROGUERIE", "TISSUS", "CONFECTIONS", "DENTELLES", "TAILLEUR", "CONFISERIE", "FLEURS", "POISSONNERIE", "PRIMEURS", "CYCLES", "PHOTOGRAPHIE", "RESTAURANT"].forEach(function (t, k) { var q = FONDS[(k * 5 + Math.floor(k / 6)) % 6], x = (k % 2) * 512, y = Math.floor(k / 2) * 96; gs.fillStyle = q[0]; gs.fillRect(x, y, 512, 96); gs.fillStyle = q[1]; gs.font = (k % 3 ? "700 58px Georgia, serif" : "700 56px Arial, sans-serif"); gs.textAlign = "center"; gs.textBaseline = "middle"; gs.fillText(t, x + 256, y + 50, 470); });
      m.panneaux = new T.MeshStandardMaterial({ map: texture(gs, true, 0, aniso), roughness: .8, side: D });
      /* la toile rayée des stores */
      function toileStore(nom, c1, c2) { var g = ctx(128, 64); g.fillStyle = c1; g.fillRect(0, 0, 128, 64); g.fillStyle = c2; [8, 40, 72, 104].forEach(function (x) { g.fillRect(x, 0, 14, 64); }); m[nom] = new T.MeshStandardMaterial({ map: texture(g, true, 0, aniso), roughness: 1, side: D }); }
      toileStore("storeE", "#e6dcc2", "#d2c19a"); toileStore("storeR", "#e4d3b4", "#a8452f");
      /* le cadran de l'horloge */
      var g = toile(), i; g.fillStyle = "#efe7d2"; g.fillRect(0, 0, N, N); g.translate(256, 256); g.strokeStyle = g.fillStyle = "#1f1d1a"; g.lineWidth = 8; g.beginPath(); g.arc(0, 0, 232, 0, 7); g.stroke(); g.font = "600 62px Georgia, serif"; g.textAlign = "center"; g.textBaseline = "middle";
      ["XII", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI"].forEach(function (t, k) { g.save(); g.rotate(k * Math.PI / 6); g.fillText(t, 0, -186); g.restore(); });
      [[-2.05, 120, 17], [1.1, 178, 11]].forEach(function (q) { g.save(); g.rotate(q[0]); g.fillRect(-q[2] / 2, -q[1], q[2], q[1] + 26); g.restore(); });
      m.horloge = new T.MeshStandardMaterial({ map: texture(g, true, 0, aniso), roughness: .6, side: D, emissive: "#ffdf9c", emissiveIntensity: 0 });
      /* les affiches collées au pied du beffroi */
      g = toile(); g.fillStyle = "#8d8472"; g.fillRect(0, 0, N, N); for (i = 0; i < 40; i++) { g.fillStyle = hsl(entre(30, 50), entre(10, 40), entre(62, 84)); var x = h() * 430, y = h() * 400, w = entre(50, 120), t = entre(60, 150); g.fillRect(x, y, w, t); g.fillStyle = "rgba(40,30,25,.75)"; for (var k = 0; k < 5; k++) g.fillRect(x + 8, y + 10 + k * t / 6, w * entre(.4, .8), t / 16); }
      m.affiches = new T.MeshStandardMaterial({ map: texture(g, true, 1.6, aniso), roughness: 1, side: D });
      var avant = m.nuit; m.nuit = function (oui) { avant(oui); m.etalage.emissiveIntensity = oui ? .8 : 0; m.fenA.emissiveIntensity = oui ? 1.1 : 0; m.horloge.emissiveIntensity = oui ? .5 : 0; };
    };
    /* Une enseigne peinte : « ens:TEXTE|fond|lettres|largeur sur hauteur ». */
    m.pour = function (cle) {
      if (cle.indexOf("ens:")) return null;
      var q = cle.slice(4).split("|"), r = Math.min(20, parseFloat(q[3]) || 6), c = document.createElement("canvas"); c.height = 96; c.width = Math.round(96 * r); var g = c.getContext("2d");
      g.fillStyle = q[1]; g.fillRect(0, 0, c.width, 96); g.fillStyle = q[2]; g.font = "700 64px Arial, sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; if ("letterSpacing" in g) g.letterSpacing = "3px"; g.fillText(q[0], c.width / 2, 51, c.width - 24);
      return (m[cle] = new T.MeshStandardMaterial({ map: texture(g, true, 0, aniso), roughness: .8, side: D }));
    };
    return m;
  };
})();
