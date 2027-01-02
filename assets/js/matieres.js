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
    return m;
  };
})();
