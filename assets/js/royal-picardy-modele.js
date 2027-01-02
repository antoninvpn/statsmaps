/* ==========================================================================
   royal-picardy-modele.js — le plan du Royal Picardy, étage par étage

   Le Touquet-Paris-Plage, 1929-1968. Architectes : Louis Debrouwer et Pierre
   Drobecq. Mesures tirées de :
     - la vue aérienne IGN 1950-1965 (échelle au sol : 82 m entre les centres
       des deux tours, environ 104 m de façade) ;
     - la photo de face de 1929 (hauteurs des étages, des toits, des cheminées) ;
     - les photos de détail de 1929-1930 (Phébus, sur Wikimedia Commons).
   Aucun plan coté n'a été retrouvé : tout est donc à un mètre près environ, et
   les parties arrière, peu photographiées, sont en partie déduites.

   Repères : x = 0 au milieu de la façade, z = 0 au nu du grand corps, z positif
   vers la place de l'Hermitage, y = 0 au seuil du rez-de-chaussée.
   ========================================================================== */
(function () {
  "use strict";
  var F = window.Formes, PI = Math.PI;
  var COUR = -4.25, JARDIN = -2.05;      // niveaux du sol derrière et devant
  var TX = 41, TZ = -7.75;               // centre des tours
  function lisse(a, b, x) { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); }
  function sol(x, z) {
    var y = JARDIN + (COUR - JARDIN) * lisse(4, -22, z), r = Math.hypot(x, z + 10);
    return y + lisse(95, 170, r) * (2.5 * Math.sin(x * .03) * Math.cos(z * .035) + 1.5);
  }

  /* ---------------------------------------------- Le grand corps (façade) */
  /* f = true : côté place ; false : côté jardins. x0..x1 : étendue. */
  function grandCorps(b, baies, x0, x1, f) {
    var fen = [];
    /* rez-de-chaussée */
    if (f) {
      baies.forEach(function (x) { fen.push([F.arc(x - 1.55, x + 1.55, 0.25, 5.3, 1.15), { c: 6, r: 1, p: 0.5, e: .1, verre: "vitreA" }]); });
      [8.4, 26.7].forEach(function (x) { fen.push([F.rect(x - .5, x + .5, 0.05, 2.5), { c: 2, r: 3, tour: .16 }]); fen.push([F.losange(x - .32, 4.3, .3, .62), { c: 1, r: 1, tour: .13 }]); fen.push([F.losange(x + .32, 4.3, .3, .62), { c: 1, r: 1, tour: .13 }]); });
      fen.push([F.ogive(28.1, 29.1, 0.3, 4.2, 1), { c: 2, r: 4, tour: .2 }]);
      b.facade("pierre", F.rect(x0, x1, 0, 7.1), fen);
      baies.forEach(function (x) {
        b.encadre(F.arc(x - 1.55, x + 1.55, 3.6, 5.3, 1.15), 0.34, "brique", 0.1);
        /* la grande pointe de bois dans chaque baie */
        b.latte("bois", [x - 1.5, 2.2], [x, 4.15], 0.2, -.5, -.3); b.latte("bois", [x + 1.5, 2.2], [x, 4.15], 0.2, -.5, -.3);
        b.boite("bois", x - 1.5, x + 1.5, 2.1, 2.28, -.5, -.3); [-.75, .75].forEach(function (d) { b.boite("bois", x + d - .05, x + d + .05, .3, 2.2, -.5, -.36); });
        [x - 2.05, x + 2.05].forEach(function (p) { b.boite("blanc", p - .48, p + .48, 0, 3.85, 0, .1, true); b.boite("blanc", p - .22, p + .22, 0, 3.6, .1, .24, true); b.boite("blanc", p - .32, p + .32, 3.5, 3.75, .1, .32, true); });
        b.boite("noir", x - 1.05, x - .95, 5.95, 6.55, 0, .01); b.boite("noir", x + .95, x + 1.05, 5.95, 6.55, 0, .01);
      });
    } else {
      baies.forEach(function (x) { fen.push([F.arc(x - 1.2, x + 1.2, 0.6, 4.8, 1.1), { c: 4, r: 4, tour: .2, verre: "vitreA" }]); });
      b.facade("enduit", F.rect(x0, x1, -4.4, 7.1), fen);
    }
    b.boite("blanc", x0, x1, 7.1, 7.45, -.1, .26);
    /* premier étage : bande de brique, oriels sous petit pignon */
    fen = [];
    if (f) fen.push([F.rect(8.0, 8.8, 7.9, 9.1), { c: 2, r: 3, tour: .12 }], [F.rect(26.3, 27.1, 7.9, 9.1), { c: 2, r: 3, tour: .12 }]);
    else baies.forEach(function (x) { fen.push([F.arc(x - 1.15, x - .1, 7.7, 9.3, .35), { c: 2, r: 3, tour: .1 }], [F.arc(x + .1, x + 1.15, 7.7, 9.3, .35), { c: 2, r: 3, tour: .1 }]); });
    b.facade(f ? "brique" : "losBrique", F.rect(x0, x1, 7.4, 9.7), fen);
    b.creneaux(x0, x1, 9.35, 0.28, 0.16);
    if (f) baies.forEach(function (x) { oriel(b, x, 7.5); });
    /* deuxième et troisième étages : crépi clair, fenêtres par paires */
    fen = [];
    baies.forEach(function (x) { paire(fen, x, 10.3, 12.55, 13.25, 16.05); });
    (f ? [7.95, 26.6] : [8.2, 26.4]).forEach(function (x) { [11.5, 14.7].forEach(function (y) { fen.push([F.octo(x, y, .36, .5), { c: 2, r: 2, tour: .1, tourMat: "bois", p: .12 }]); fen.push([F.rect(x + .75, x + 1, y - .5, y + .5), { c: 1, r: 2, p: .15 }]); }); });
    fen.push([F.rect(28.5, 29.3, 10.3, 12.4), { c: 2, r: 4, tour: .1 }], [F.ogive(28.5, 29.3, 13.4, 16, .6), { c: 2, r: 4, tour: .1 }]);
    b.facade("enduit", F.rect(x0, x1, 9.7, 16.7), fen);
    attique(b, baies, x0, x1);
  }
  function paire(fen, x, a0, a1, b0, b1) {
    [-1, 1].forEach(function (s) {
      var m = x + s * .7;
      fen.push([F.rect(m - .48, m + .48, a0, a1), { c: 2, r: 4, tour: .1, fleurs: true }]);
      fen.push([F.ogive(m - .46, m + .46, b0, b1, .75), { c: 2, r: 4, tour: .1, balcon: .95 }]);
    });
  }
  /* corniche, petit étage à colombages, sous le toit */
  function attique(b, baies, x0, x1) {
    b.boite("blanc", x0, x1, 16.6, 17.0, -.5, .42); b.boite("blanc", x0, x1, 17.0, 17.55, .1, .3);
    baies.forEach(function (x) { b.boite("blanc", x - 1.3, x + 1.3, 16.3, 17.0, 0, .62); b.balustrade([[x - 1.3, .5], [x + 1.3, .5]], 17.0, .62, "blanc", .4); });
    var fen = baies.map(function (x) { return [F.rect(x - .8, x + .8, 17.3, 18.75), { c: 6, r: 2, p: .1 }]; });
    b.place(0, 0, -.45, 0, function () {
      b.facade("enduit", F.rect(x0, x1, 16.9, 19), fen);
      for (var x = x0 + .3; x < x1; x += .42) if (baies.every(function (m) { return Math.abs(m - x) > .95; })) b.boite("bois", x - .07, x + .07, 17, 19, 0, .06, true);
    });
  }
  /* oriel : petite loge de trois vitres sur un socle en gradins */
  function oriel(b, x, y) {
    b.place(x, y, 0, 0, function () {
      [[.55, .35, -1.35, -1.0], [.85, .6, -1.0, -.62], [1.15, .85, -.62, -.25], [1.4, 1.08, -.25, .05]].forEach(function (g) {
        var l = g[0], s = g[1]; var p = [[-l, 0], [-l * .62, s], [l * .62, s], [l, 0]];
        for (var i = 0; i < 3; i++) b.pan(p[i], p[i + 1], function (w) { b.boite("blanc", -w, w, g[2], g[3], -.6, 0); });
        b.poly("blanc", [[p[0][0], g[3], 0], [p[1][0], g[3], s], [p[2][0], g[3], s], [p[3][0], g[3], 0]]);
      });
      b.fleurs(-1, 1, .08, .8, 1.05); b.fleurs(-1.25, -.8, .08, .2, .6); b.fleurs(.8, 1.25, .08, .2, .6);
      var q = [[-.98, 0], [-.6, .72], [.6, .72], [.98, 0]];
      for (var i = 0; i < 3; i++) b.pan(q[i], q[i + 1], function (w) { b.facade("blanc", F.rect(-w, w, .05, 2.15), [[F.rect(-w + .1, w - .1, .4, 2.0), { c: w > .5 ? 3 : 1, r: 3, p: .08 }]]); });
      b.quad("tuile", [-1.25, 1.95, 0], [-.72, 2.0, .98], [0, 2.95, .8], [0, 3.1, 0]); b.quad("tuile", [1.25, 1.95, 0], [.72, 2.0, .98], [0, 2.95, .8], [0, 3.1, 0]);
      b.place(0, 0, .86, 0, function () { b.relief("blanc", [[-.66, 2.02], [.66, 2.02], [0, 2.95]], -.1, .03); b.latte("bois", [-.74, 1.97], [0, 3.02], .13, 0, .1); b.latte("bois", [.74, 1.97], [0, 3.02], .13, 0, .1); });
    });
  }
  /* le grand toit du corps principal */
  var K = .765;
  function zToit(y) { return .35 - (y - 18.9) * K; }
  function toitCorps(b, baies) {
    b.quad("tuile", [2, 18.9, .35], [31.5, 18.9, .35], [21, 28.7, -7.15], [2, 28.7, -7.15]);
    b.boite("bois", 6, 31, 18.78, 18.92, -.5, .36);
    baies.forEach(function (x) { b.lucarne(x, 1.08, 18.7, 21.3, 23.1, .42, zToit, {}); });
    [8.6, 12.8, 17, 21].forEach(function (x) { b.chien(x, .78, 23.5, .62, zToit, K); });
    [6.2, 10.1, 14.2, 18.3].forEach(function (x) { b.chien(x, .78, 25.9, .55, zToit, K); });
  }

  /* -------------------------------------------- Le pavillon d'entrée */
  function pavillon(b) {
    var plan = [[-7.2, 0], [-7.2, 1.9], [-6.3, 3.1], [-4.5, 4.3], [-3, 5], [-2.3, 5.15], [-1.2, 5.85], [1.2, 5.85], [2.3, 5.15], [3, 5], [4.5, 4.3], [6.3, 3.1], [7.2, 1.9], [7.2, 0]];
    for (var i = 0; i < 13; i++) (function (i) {
      b.pan(plan[i], plan[i + 1], function (w) {
        var lat = i === 1 || i === 3 || i === 9 || i === 11, bow = i >= 5 && i <= 7, fen = [];
        if (i === 2 || i === 10) fen.push([F.rect(-.45, .45, .1, 2.4), { c: 2, r: 3, tour: .15 }], [F.losange(0, 4.6, .36, .7), { c: 1, r: 1, tour: .14 }]);
        if (i === 6) fen.push([F.arc(-.95, .95, .05, 4, .9), { c: 4, r: 4, p: .4, verre: "vitreA" }]);
        b.facade("pierre", F.rect(-w, w, -.2, 6.9), fen);
        b.boite("blanc", -w - .1, w + .1, 6.9, 7.3, -.2, .28); b.creneaux(-w, w, 6.45, .32, .2);
        fen = [];
        if (bow) {
          var c = i === 6, l = c ? .92 : .36;
          [[7.9, 10.1], [10.9, 13.0], [13.7, 16.2]].forEach(function (e, n) { fen.push([(n === 2 ? F.ogive(-l, l, e[0], e[1], c ? .6 : .7) : F.rect(-l, l, e[0], e[1])), { c: c ? 4 : 2, r: 4, tour: .1, fleurs: n === 0, balcon: n === 2 ? .9 : 0 }]); });
          b.facade("blanc", F.rect(-w, w, 7.2, 16.7), fen);
          [10.25].forEach(function (yy) { b.boite("losBrique", -l, l, yy, yy + .5, 0, .05); });
          b.boite("blanc", -w, -w + .16, 7.3, 16.6, 0, .14, true); b.boite("blanc", w - .16, w, 7.3, 16.6, 0, .14, true);
        } else if (lat) {
          [[8.4, 9.7], [11.2, 12.6], [14.2, 15.6]].forEach(function (e) { fen.push([F.ogive(-.2, .2, e[0], e[1], .25), { c: 1, r: 3, tour: .1 }]); });
          b.facade("losEnduit", F.rect(-w, w, 7.2, 16.7), fen);
        } else b.facade("pierre", F.rect(-w, w, 7.2, 16.7), []);
        b.boite("blanc", -w - .15, w + .15, 16.6, 17.0, -.4, .4); b.boite("blanc", -w, w, 17, 17.25, .05, .3);
      });
    })(i);
    b.poly("blanc", plan.slice(1, 13).map(function (p) { return [p[0], 17, p[1]]; }));
    b.balustrade(plan.slice(3, 11).map(function (p) { return [p[0], p[1] + .15]; }), 17.2, .7, "blanc", .45);
    

    /* grand pignon blanc */
    b.place(0, 0, 3.5, 0, function () {
      var c = [[-3.7, 17], [3.7, 17], [3.7, 20.2], [2.75, 20.7], [2.75, 22.6], [3.15, 22.6], [0, 28], [-3.15, 22.6], [-2.75, 22.6], [-2.75, 20.7], [-3.7, 20.2]];
      b.facade("blanc", c, [
        [F.rect(-1.25, 1.25, 17.3, 19.3), { c: 6, r: 3 }],
        [F.arc(-1.5, 1.5, 20.1, 23.5, 1.2), { c: 6, r: 4, p: .5, balcon: .95, tour: .22 }],
        [F.ogive(-.62, -.1, 24.5, 25.9, .4), { c: 1, r: 2, tour: .08 }], [F.ogive(.1, .62, 24.5, 25.9, .4), { c: 1, r: 2, tour: .08 }]]);
      b.tranche("blanc", c, -.5, 0);
      [-1, 1].forEach(function (s) {
        b.lisere("blanc", s > 0 ? [[3.15, 22.6], [0, 28]] : [[0, 28], [-3.15, 22.6]], .28, -.1, .16);
        [21.2, 22, 22.9].forEach(function (y, n) { b.boite("pierre", s > 0 ? 1.85 + n * .05 : -2.5, s > 0 ? 2.5 : -1.85 - n * .05, y, y + .5, 0, .05, true); });
        b.tour("blanc", s * 3.25, 20.3, 0, [[.3, 0], [.18, .25], [.42, .7], [.42, 1.2], [.2, 1.5], [.08, 1.8]], 10);
      });
      b.tour("blanc", 0, 27.9, -.05, [[.16, 0], [.08, .3], [.2, .5], [.02, .8]], 8);
      b.quad("tuile", [0, 27.7, -.1], [3.9, 21.1, -.1], [3.9, 21.1, -5], [0, 27.7, -5]); b.quad("tuile", [0, 27.7, -.1], [-3.9, 21.1, -.1], [-3.9, 21.1, -5], [0, 27.7, -5]);
    });
    /* le toit raide du pavillon et, au-dessus, le petit étage */
    [-1, 1].forEach(function (s) {
      b.quad("tuile", [s * 7.1, 18.6, 2], [s * 7.1, 18.6, -12.3], [s * 3.6, 28.6, -10.5], [s * 3.6, 28.6, .6]);
      b.tri("tuile", [s * 7.1, 18.6, 2], [s * 3.6, 28.6, .6], [s * 3, 18.6, 3.2]); b.tri("tuile", [s * 3, 18.6, 3.2], [s * 3.6, 28.6, .6], [s * 0, 28.6, .9]); b.tri("tuile", [s * 3, 18.6, 3.2], [0, 28.6, .9], [0, 18.6, 3.2]);
      b.boite("enduit", s > 0 ? 3.4 : -6.4, s > 0 ? 6.4 : -3.4, 17, 18.7, .5, 2.2);
      b.place(s * 4.95, 0, 0, 0, function () { b.chien(0, .5, 20.4, .6, function (y) { return 2.75 - (y - 18.6) * .24; }, .24); });
    });
    b.boite("blanc", -3.6, 3.6, 28.2, 28.6, -2, 1); b.balustrade([[-3.5, -1.2], [-3.5, .9], [3.5, .9], [3.5, -1.2]], 28.6, .9, "blanc", .5);
    b.place(0, 0, -1.6, 0, function () {
      b.facade("enduit", [[-2.9, 28], [2.9, 28], [2.9, 30.4], [0, 33.4], [-2.9, 30.4]], [[F.arc(-.95, .95, 28.7, 30.7, .8), { c: 4, r: 3, tour: .15 }]]);
      b.latte("bois", [-1.6, 30.9], [0, 32.4], .12, 0, .06); b.latte("bois", [1.6, 30.9], [0, 32.4], .12, 0, .06); b.latte("bois", [0, 31.2], [0, 33.2], .12, 0, .06);
      [-1, 1].forEach(function (s) {
        b.quad("enduit", [s * 2.9, 28, 0], [s * 2.9, 28, -9], [s * 2.9, 30.4, -9], [s * 2.9, 30.4, 0]);
        b.quad("tuile", [0, 33.5, .5], [s * 3.5, 29.85, .5], [s * 3.5, 29.85, -11], [0, 33.5, -11]); b.latte("bois", [s * 3.5, 29.8], [0, 33.45], .2, .42, .52);
      });
    });
    [-1, 1].forEach(function (s) { cheminee(b, s * 4.15, -12.8); });
    porche(b);
  }
  function cheminee(b, x, z) {
    b.boite("brique", x - 1.5, x + 1.5, 23, 30.2, z - 1.5, z + 1.5); b.boite("blanc", x - 1.65, x + 1.65, 30.2, 30.5, z - 1.65, z + 1.65);
    b.cyl("brique", x, z, 1.3, 1.25, 30.5, 34, 20); b.cyl("brique", x, z, 1.42, 1.42, 33.7, 34.05, 20); b.cyl("brique", x, z, 1.3, 1.5, 34.05, 34.5, 20); b.cyl("brique", x, z, 1.5, 1.5, 34.5, 34.75, 20); b.disque("noir", x, z, 0, 1.5, 34.7, 20);
  }
  /* le porche où s'arrêtaient les voitures */
  function porche(b) {
    b.place(0, 0, 10.7, 0, function () {
      var c = [[-2.75, 0], [2.75, 0], [2.75, 3.9], [3.15, 3.9], [0, 8.9], [-3.15, 3.9], [-2.75, 3.9]], baie = F.arc(-1.75, 1.75, 0.01, 3.9, 1.25, 16);
      var trous = [baie, F.ogive(-.2, .2, 7, 7.9, .35), F.rect(-.78, -.14, 5.75, 6.55), F.rect(.14, .78, 5.75, 6.55)];
      b.mur("blanc", c, trous, 0); b.mur("blanc", c, trous, -.5); b.tranche("blanc", c, -.5, 0);
      trous.forEach(function (t) { b.tranche("blanc", t.slice().reverse(), -.5, 0); });
      b.encadre(baie, .22, "blanc", .12); b.lisere("blanc", [[3.15, 3.9], [0, 8.9]], .34, -.6, .17); b.lisere("blanc", [[0, 8.9], [-3.15, 3.9]], .34, -.6, .17);
      b.relief("blanc", F.octo(0, 5.15, .42, .46), 0, .2); b.relief("blanc", F.octo(0, 5.15, .27, .3), 0, .28); b.boite("blanc", -.09, .09, 5.6, 7, 0, .13, true); b.tour("blanc", 0, 8.75, -.25, [[.1, 0], [.18, .22], [.02, .6]], 8);
      b.quad("devise", [-1.45, 4.22, .03], [1.45, 4.22, .03], [1.45, 4.54, .03], [-1.45, 4.54, .03], [[0, 0], [1, 0], [1, 1], [0, 1]]);
      [-1, 1].forEach(function (s) { b.boite("blanc", s * 2.1 - .17, s * 2.1 + .17, 0, 2.7, 0, .24); b.boite("blanc", s * 2.1 - .24, s * 2.1 + .24, 2.65, 2.9, 0, .32); });
      /* la lanterne sous la voûte */
      b.boite("fer", -.03, .03, 4.2, 5.4, -2, -1.94); b.boite("lanterne", -.2, .2, 3.6, 4.15, -2.17, -1.77); b.boite("fer", -.24, .24, 4.15, 4.25, -2.21, -1.73);
    });
    b.deuxCotes(function () {
      /* côtés ouverts : l'allée passe dessous */
      b.place(2.75, 0, 8.1, PI / 2, function () {
        var a = F.arc(-1.75, 1.75, .01, 3.9, 1.05, 14), m = F.rect(-2.6, 2.6, 0, 5); b.mur("blanc", m, [a], 0); b.mur("blanc", m, [a], -.4); b.tranche("blanc", a.slice().reverse(), -.4, 0); b.encadre(a, .2, "blanc", .09);
        b.boite("blanc", -1.15, 1.15, 5, 5.5, -.4, .1); b.relief("blanc", F.rect(-.75, .75, 4.15, 4.95), 0, .1);
      });
      b.quad("tuile", [0, 7.4, 10.3], [2.9, 4.95, 10.3], [2.9, 4.95, 5], [0, 7.4, 5]); b.quad("blanc", [0, 4.6, 10.6], [2.7, 4.6, 10.6], [2.7, 4.6, 5], [0, 4.6, 5]);
      /* pinacle */
      b.boite("blanc", 2.85, 3.35, 0, 4, 10.1, 10.6); b.boite("blanc", 2.9, 3.3, 4, 5.9, 10.15, 10.55); b.boite("blanc", 2.82, 3.38, 5.8, 6, 10.07, 10.63); b.cyl("blanc", 3.1, 10.35, .36, .1, 6, 7.1, 4, PI / 4, PI * 2.25, true); b.tour("blanc", 3.1, 7, 10.35, [[.08, 0], [.17, .2], [.02, .5]], 8);
      /* petit abri rond en tuiles */
      b.cyl("tuile", 4.2, 9.9, 1.25, 1.08, 2.5, 3.4, 14); b.cyl("tuile", 4.2, 9.9, 1.45, .08, 3.35, 4.75, 14); b.tour("bois", 4.2, 4.7, 9.9, [[.08, 0], [.11, .15], [.02, .45]], 8);
      b.boite("blanc", 3.5, 3.8, 0, 3.2, 10.3, 10.6); b.boite("blanc", 4.75, 5.05, 0, 3.2, 10.3, 10.6); b.boite("blanc", 3.4, 5.2, 0, .12, 9, 10.8); b.boite("vitreA", 3.6, 4.9, .15, 2.4, 9.3, 9.36);
      /* jardinières et murets de l'escalier */
      b.boite("pierre", 8.6, 13, JARDIN, .55, 12.4, 14.4); b.boite("blanc", 8.5, 13.1, .55, .7, 12.3, 14.5); b.fleurs(8.8, 12.8, .72, 12.5, 13.3); b.fleurs(8.8, 12.8, .72, 13.4, 14.2);
      b.boite("pierre", 10.2, 13.6, JARDIN, -.7, 14.4, 18.4); b.boite("blanc", 10.1, 13.7, -.7, -.55, 14.4, 18.5); b.fleurs(10.4, 13.4, -.5, 14.8, 15.8); b.fleurs(10.4, 13.4, -.5, 16.6, 17.8);
    });
    for (var i = 0; i < 12; i++) b.boite("marche", -8.6 - i * .14, 8.6 + i * .14, JARDIN, -i * .171, 12.4, 13 + i * .48, true);
  }

  /* -------------------------------------------------------- Les tours */
  function tour(b) {
    var A = 10.9, c11 = Math.cos(PI / 16), R = A / c11, lx = R * Math.sin(PI / 16);
    for (var k = 0; k < 8; k++) {
      if (k !== 6) b.place(0, 0, 0, k * PI / 4, function () { travee(b, k % 2 === 0, A, lx); });
      b.place(0, 0, 0, k * PI / 4 + PI / 8, function () { panneau(b, A, lx); });
    }
    /* toit octogonal, coupé par une terrasse avec sa verrière */
    b.cyl("tuile", 0, 0, 10.7, 5.75, 19.5, 30, 8, -PI / 8, PI * 15 / 8, true);
    b.cyl("blanc", 0, 0, 6, 6, 29.8, 30.15, 8, -PI / 8, PI * 15 / 8, true); b.disque("blanc", 0, 0, 0, 6, 30.12, 8, -PI / 8, PI * 15 / 8);
    b.cyl("verriere", 0, 0, 4.7, .15, 30.3, 31.7, 16, 0, PI * 2, true); b.cyl("blanc", 0, 0, 4.8, 4.8, 30.1, 30.35, 16);
    for (var i = 0; i < 16; i++) b.place(0, 0, 0, i * PI / 8, function () { b.quad("blanc", [-.06, 30.36, 4.72], [.06, 30.36, 4.72], [.02, 31.76, .15], [-.02, 31.76, .15]); });
    var bal = []; for (i = 0; i <= 8; i++) bal.push([5.85 * Math.sin(-PI / 8 + i * PI / 4), 5.85 * Math.cos(-PI / 8 + i * PI / 4)]);
    b.balustrade(bal, 30.15, 1.1, "blanc", .9);
  }
  function pansBow(l, a) { return [[-l, a], [-1.3, a + 1], [1.3, a + 1], [l, a]]; }
  /* une travée saillante ; blanche à pignon de bois, ou losangée à pignon de brique */
  function travee(b, blanche, A, lx) {
    var p = pansBow(lx, A), i;
    /* rez-de-chaussée : grande baie en arc aux pointes de pierre */
    b.place(0, 0, A + .35, 0, function () {
      var baie = F.arc(-1.85, 1.85, .15, 5.35, 1.25, 14);
      b.mur("blanc", F.rect(-lx - .1, lx + .1, -.1, 7.1), [baie], 0); b.tranche("blanc", baie.slice().reverse(), -.7, 0); b.mur("vitreG", baie, [], -.62);
      b.encadre(baie, .3, "blanc", .14);
      [-1.85, -.68, .68, 1.85].forEach(function (x) { b.boite("blanc", x - .13, x + .13, 0, 3.15, -.62, .12); });
      b.boite("blanc", -2, 2, 3.05, 3.3, -.62, .2); b.boite("blanc", -1.85, 1.85, 0, .55, -.62, 0);
      [[-1.75, -.95, -.45, 4.35], [-.75, 0, .75, 5.0], [.45, .95, 1.75, 4.35]].forEach(function (t) { b.latte("blanc", [t[0], 3.3], [t[1], t[3]], .22, -.6, .08); b.latte("blanc", [t[2], 3.3], [t[1], t[3]], .22, -.6, .08); });
      for (var x = -1.5; x < 1.6; x += .33) b.boite("bois", x - .02, x + .02, .5, 3.1, -.6, -.55);
      [1.2, 2.2].forEach(function (y) { b.boite("bois", -1.8, 1.8, y - .02, y + .02, -.6, -.55); });
    });
    /* socle du balcon, en encorbellement */
    [[6.1, .25, .5], [6.45, .5, .75], [6.8, .85, .92], [7.15, 1.1, 1]].forEach(function (g) {
      var q = pansBow(lx, A).map(function (t) { return [t[0] * g[2], A - .2 + (t[1] - A) * 1.25 * g[1] + .35]; });
      for (i = 0; i < 3; i++) b.pan(q[i], q[i + 1], function (w) { b.boite("blanc", -w - .05, w + .05, g[0], g[0] + .36, -1, 0); });
      b.poly("blanc", q.map(function (t) { return [t[0], g[0] + .36, t[1]]; }));
    });
    b.fleurs(-1.2, 1.2, 7.5, A + 1.2, A + 1.5);
    /* trois étages */
    for (i = 0; i < 3; i++) (function (i) {
      b.pan(p[i], p[i + 1], function (w) {
        var c = i === 1, fen = [], et = [[7.95, 9.85], [10.95, 12.95], [13.95, 16.1]];
        if (blanche) {
          et.forEach(function (e) { (c ? [-.82, 0, .82] : [0]).forEach(function (x) { fen.push([F.rect(x - .33, x + .33, e[0], e[1]), { c: 2, r: 4 }]); }); });
          b.facade("blanc", F.rect(-w, w, 7.3, 16.7), fen);
          [10.1, 13.1].forEach(function (y) { b.boite("losBrique", -w + .2, w - .2, y, y + .6, 0, .04, true); });
          [-w + .08, w - .08].forEach(function (x) { b.boite("blanc", x - .1, x + .1, 7.3, 16.6, 0, .12, true); });
        } else {
          if (c) et.forEach(function (e, n) { [-.42, .42].forEach(function (x) { fen.push([n === 2 ? F.ogive(x - .36, x + .36, e[0], e[1] - .1, .35) : F.rect(x - .36, x + .36, e[0], e[1] - .1), { c: 2, r: 4, tour: .1, appui: true }]); }); });
          b.facade("losEnduit", F.rect(-w, w, 7.3, 16.7), fen);
          b.creneaux(-w, w, 10.15, .2, .1);
        }
        b.boite("blanc", -w - .15, w + .15, 16.6, 17.0, -.5, .4); b.boite("blanc", -w - .05, w + .05, 17, 17.4, .1, .28);
      });
    })(i);
    b.poly("blanc", p.map(function (t) { return [t[0], 17, t[1]]; }));
    if (blanche) pignonBois(b, A); else pignonBrique(b, A);
  }
  function pignonBois(b, A) {
    b.place(0, 0, A - .3, 0, function () {
      b.facade("blanc", [[-3, 17], [3, 17], [3, 21.4], [3.5, 22], [0, 29.4], [-3.5, 22], [-3, 21.4]], [
        [F.rect(-1.1, -.4, 21.9, 23.3), { c: 2, r: 3 }], [F.rect(-.32, .32, 21.9, 23.3), { c: 2, r: 3 }], [F.rect(.4, 1.1, 21.9, 23.3), { c: 2, r: 3 }],
        [F.rect(-.62, -.05, 25.2, 26.4), { c: 2, r: 2 }], [F.rect(.05, .62, 25.2, 26.4), { c: 2, r: 2 }]]);
      b.boite("bois", -2.05, 2.05, 24.5, 24.68, 0, .08, true); b.boite("bois", -.05, .05, 26.4, 29, 0, .08, true);
      [-1, 1].forEach(function (s) {
        b.latte("bois", [s * 1.75, 24.7], [s * .75, 27.3], .11, 0, .07); b.latte("bois", [s * .75, 26.6], [0, 28.2], .11, 0, .07); b.latte("bois", [s * 1.2, 24.6], [s * 1.2, 26.4], .1, 0, .07);
        b.quad("tuile", [0, 29.5, .55], [s * 3.95, 21.2, .55], [s * 3.95, 21.2, -6], [0, 29.5, -9]); b.latte("bois", [s * 3.95, 21.15], [0, 29.45], .24, .46, .58);
        b.quad("blanc", [s * 3, 17, 0], [s * 3, 17, -3], [s * 3, 22, -3], [s * 3, 22, 0]);
        b.tour("blanc", s * 3.1, 21, .1, [[.3, 0], [.16, .2], [.4, .6], [.4, 1.05], [.18, 1.3], [.02, 1.6]], 10);
      });
      /* la loge ronde sous son petit toit */
      for (var i = 0; i < 5; i++) { var a = -PI * .42 + i * PI * .168, d = a + PI * .168; b.pan([2 * Math.sin(a), 2 * Math.cos(a) - .3], [2 * Math.sin(d), 2 * Math.cos(d) - .3], function (w) { b.facade("blanc", F.rect(-w, w, 17, 20), [[F.rect(-w + .12, w - .12, 17.9, 19.6), { c: 2, r: 3, p: .1 }]]); }); }
      b.cyl("tuile", 0, -.3, 2.35, 1.75, 19.9, 20.8, 14, -PI / 2, PI / 2); b.cyl("tuile", 0, -.3, 1.75, .3, 20.8, 21.35, 14, -PI / 2, PI / 2);
    });
  }
  function pignonBrique(b, A) {
    b.place(0, 0, A + .1, 0, function () {
      b.facade("brique", [[-2.3, 17], [2.3, 17], [2.3, 20.8], [0, 25.2], [-2.3, 20.8]], [[F.arc(-1, 1, 17.9, 20.4, .95), { c: 4, r: 4, tour: .2, balcon: .7 }], [F.losange(0, 22.6, .28, .5), { c: 1, r: 1, tour: .1 }]]);
      b.lisere("blanc", [[2.3, 20.8], [0, 25.2]], .22, -.35, .1); b.lisere("blanc", [[0, 25.2], [-2.3, 20.8]], .22, -.35, .1);
      [-1, 1].forEach(function (s) {
        b.quad("brique", [s * 2.3, 17, 0], [s * 2.3, 17, -3], [s * 2.3, 20.8, -3], [s * 2.3, 20.8, 0]);
        b.quad("tuile", [0, 25, -.2], [s * 2.6, 20.1, -.2], [s * 2.6, 20.1, -5], [0, 25, -6]); b.boite("blanc", s * 2.3 - .2, s * 2.3 + .2, 20.6, 21.1, -.35, .14);
      });
      b.tour("blanc", 0, 25, -.1, [[.14, 0], [.08, .3], [.18, .5], [.02, .8]], 8);
    });
  }
  function panneau(b, A, lx) {
    b.place(0, 0, A, 0, function () {
      /* petite porte sous un auvent de tuiles */
      b.place(0, 0, .35, 0, function () {
        b.facade("blanc", F.rect(-lx - .1, lx + .1, -.1, 7.1), [[F.ogive(-.6, .6, .05, 3.1, .9), { c: 2, r: 4, tour: .2 }], [F.arc(-.95, .95, 4.3, 5.9, .9), { c: 4, r: 2, tour: .2 }]]);
        [-1, 1].forEach(function (s) { [[4.9, .5], [5.5, .8], [6.1, .55]].forEach(function (q) { b.boite("brique", s > 0 ? 1.3 : -1.3 - q[1], s > 0 ? 1.3 + q[1] : -1.3, q[0], q[0] + .55, 0, .05, true); }); b.boite("blanc", s * .95 - .13, s * .95 + .13, 0, 3.3, 0, .85); });
        b.cyl("tuile", 0, 0, 1.55, 1.25, 3.1, 4.0, 10, -PI / 2, PI / 2); b.cyl("tuile", 0, 0, 1.3, .15, 4.0, 5.1, 10, -PI / 2, PI / 2);
      });
      b.boite("blanc", -lx, lx, 7.05, 7.5, -.2, .62);
      var fen = [];
      [[8.1, 9.65], [11.1, 12.65], [14.1, 15.65]].forEach(function (e) {
        fen.push([F.rect(-.72, -.06, e[0], e[1]), { c: 2, r: 3, appui: true }], [F.rect(.06, .72, e[0], e[1]), { c: 2, r: 3, appui: true }]);
        [-1.5, 1.5].forEach(function (x) { fen.push([F.rect(x - .13, x + .13, e[0] + .1, e[1] - .2), { c: 1, r: 1, p: .2, verre: "noir", tableau: "pierre" }]); });
      });
      b.facade("pierre", F.rect(-lx, lx, 7.3, 16.7), fen);
      [8.1, 11.1, 14.1].forEach(function (y) { b.boite("blanc", -1, 1, y + 1.55, y + 1.8, 0, .1, true); b.boite("blanc", -1, -.72, y, y + 1.55, 0, .07, true); b.boite("blanc", .72, 1, y, y + 1.55, 0, .07, true); });
      b.boite("blanc", -lx - .15, lx + .15, 16.6, 17, -1.2, .4); b.boite("blanc", -lx, lx, 17, 17.4, .1, .28);
      b.place(0, 0, -.8, 0, function () {
        b.facade("enduit", F.rect(-lx, lx, 17, 19.6), [[F.rect(-1.0, -.25, 17.5, 19.1), { c: 2, r: 3 }], [F.rect(.25, 1.0, 17.5, 19.1), { c: 2, r: 3 }]]);
        b.boite("bois", -lx, lx, 19.35, 19.5, 0, .6);
        b.quad("tuile", [-lx, 19.3, .75], [lx, 19.3, .75], [lx * .8, 21.6, -1.2], [-lx * .8, 21.6, -1.2]);
      });
      /* petite lucarne pointue, plus haut dans le toit */
      b.place(0, 0, -4.1, 0, function () { b.mur("blanc", [[-.5, 24.2], [.5, 24.2], [0, 26]], [], 0); b.boite("noir", -.16, .16, 24.4, 25.1, 0, .02); [-1, 1].forEach(function (s) { b.quad("tuile", [0, 26.2, .2], [s * .75, 24, .2], [s * .75, 24, -1], [0, 26.2, -2]); }); });
    });
  }
  /* terrasse ronde, bastions et passerelles */
  function terrasse(b) {
    var R = 15.2, a0 = -1.05, a1 = PI + .35, pts = [], i, n = 40;
    b.cyl("pierre", 0, 0, R + .15, R, -5, 0, n, a0, a1); b.disque("dalle", 0, 0, 9, R, 0, n, a0, a1);
    for (i = 0; i <= n; i++) { var a = a0 + (a1 - a0) * i / n; pts.push([(R - .1) * Math.sin(a), (R - .1) * Math.cos(a)]); }
    b.balustrade(pts, 0, .95, "blanc", .6);
    [-.62, .1, .78, 1.45, 2.1, 2.8].forEach(function (a) {
      b.place(18.6 * Math.sin(a), 0, 18.6 * Math.cos(a), a, function () {
        b.cyl("pierre", 0, 0, 2.25, 2.1, -5, -.5, 18); b.disque("dalle", 0, 0, 0, 1.9, -.9, 18); b.cyl("pierre", 0, 0, 1.75, 1.75, -.95, -.5, 18); b.disque("blanc", 0, 0, 1.7, 2.2, -.45, 18); b.cyl("blanc", 0, 0, 2.2, 2.2, -.55, -.45, 18);
        b.boite("pierre", -.7, .7, -3.2, -.3, -3.6, -1.8);
        table(b, 0, -.9, 0, true);
      });
    });
    [-.3, .45, 1.1, 1.8, 2.45].forEach(function (a) { table(b, 13.2 * Math.sin(a), 0, 13.2 * Math.cos(a), true); });
  }
  function table(b, x, y, z, nu) {
    b.cyl("blanc", x, z, .5, .5, y + .68, y + .73, 12); b.disque("blanc", x, z, 0, .5, y + .73, 12); b.cyl("blanc", x, z, .05, .05, y, y + (nu ? .7 : 2.5), 6); if (!nu) b.cyl("parasol", x, z, 1.25, .04, y + 2.1, y + 2.6, 8, 0, PI * 2, true);
    [0, 2.1, 4.2].forEach(function (a) { b.place(x, y, z, a, function () { b.boite("blanc", -.22, .22, .4, .45, .75, 1.2); b.boite("blanc", -.22, .22, .45, .95, 1.17, 1.22); b.boite("blanc", -.2, -.15, 0, .4, .8, 1.15); b.boite("blanc", .15, .2, 0, .4, .8, 1.15); }); });
  }

  /* ------------------------------------- Le corps arrière et le grand hall */
  var KA = .55;
  function corpsArriere(b) {
    /* l'aile centrale qui relie la façade au grand hall */
    b.deuxCotes(function (cote) {
      b.place(6.2, 0, -23.6, PI / 2, function () {
        var fen = [], baies = [-3.2, 1.4, 6];
        baies.forEach(function (x) { paire(fen, x, 10.3, 12.4, 13.3, 16); fen.push([F.arc(x - 1.1, x - .1, 7.4, 9, .3), { c: 2, r: 3 }], [F.arc(x + .1, x + 1.1, 7.4, 9, .3), { c: 2, r: 3 }]); });
        b.facade("enduit", F.rect(-9.4, 9.4, -4.4, 16.7), fen); attique(b, baies, -9.4, 9.4);
        var k = .7, zf = function (y) { return .5 - (y - 18.9) * k; };
        b.quad("tuile", [-9.4, 18.9, .5], [9.4, 18.9, .5], [9.4, 28.7, -6.3], [-9.4, 28.7, -6.3]);
        baies.slice(0, 2).forEach(function (x) { b.lucarne(x, 1.05, 18.7, 21.2, 23, .5, zf, {}); });
        [-4, -.3, 3.4].forEach(function (x) { b.chien(x, .8, 23.6, .6, zf, k); b.chien(x + 1, .8, 25.9, .5, zf, k); });
        /* la haute cage d'escalier vitrée */
        b.place(-7.2, 0, .8, 0, function () { b.facade("enduit", [[-1.9, 4], [1.9, 4], [1.9, 27.5], [0, 30], [-1.9, 27.5]], [[F.arc(-1, 1, 12, 25.5, 1, 10), { c: 4, r: 14, p: .35, tour: .15 }]]); b.boite("enduit", -1.9, 1.9, 4, 27.4, -4, -.5); [-1.9, 1.9].forEach(function (x) { b.quad("enduit", [x, 4, 0], [x, 4, -.5], [x, 27.5, -.5], [x, 27.5, 0]); }); });
      });
    });
    b.boite("brique", -1.4, 5.2, 20, 32.6, -33.4, -29.4); b.boite("blanc", -1.5, 5.3, 32.6, 32.85, -33.5, -29.3); b.boite("brique", -2.9, -1.0, 24, 35.6, -33.2, -31); b.boite("blanc", -3, -.9, 35.6, 35.85, -33.3, -30.9);
    b.place(5.2, 0, -31.4, PI / 2, function () { [-.55, .55].forEach(function (x) { b.boite("blanc", x - .35, x + .35, 28.2, 30.2, 0, .04); }); });

    /* l'enseigne sur le toit, lisible depuis l'est */
    b.place(-.3, 0, -21.6, -PI / 2, function () { b.quad("enseigne", [-7.2, 29.2, 0], [7.2, 29.2, 0], [7.2, 31.6, 0], [-7.2, 31.6, 0], [[0, 0], [1, 0], [1, 1], [0, 1]]); for (var x = -7; x <= 7; x += 2) b.boite("fer", x - .04, x + .04, 28.3, 31.4, -.12, -.06); });

    /* le bloc du grand hall */
    var zc = -45, l = 8.6;
    var plan = [[l, -34], [l, -55], [6.4, -57.4], [-6.4, -57.4], [-l, -55], [-l, -34], [-6.2, -33], [6.2, -33]].map(function (p) { return p; });
    for (var i = 0; i < 8; i++) b.pan(plan[i], plan[(i + 1) % 8], function (w) {
      var fen = []; if (w > 1.5 && i !== 6) for (var x = -w + 1.2; x < w - .8; x += 2.1) [[6.5, 8.3], [9.7, 11.6], [12.9, 15.2]].forEach(function (e) { fen.push([F.rect(x - .38, x + .38, e[0], e[1]), { c: 2, r: 4, tour: .09 }]); });
      b.facade("enduit", F.rect(-w, w, -4.4, 16.7), fen); b.boite("blanc", -w - .1, w + .1, 16.6, 17, -.4, .35);
      fen = []; for (x = -w + 1; x < w - .7; x += 1.7) fen.push([F.rect(x - .4, x + .4, 17.5, 18.7), { c: 2, r: 2 }]);
      b.facade("enduit", F.rect(-w, w, 17, 19.2), fen);
    });
    /* son toit très haut, percé de rangées de fenêtres */
    var e = plan.slice(0, 8).map(function (p) { return [p[0] * 1.07, 19, zc + (p[1] - zc) * 1.05]; }), s1 = [0, 37.2, -39], s2 = [0, 37.2, -50.5];
    b.quad("tuile", e[0], e[1], s2, s1); b.tri("tuile", e[1], e[2], s2); b.tri("tuile", e[2], e[3], s2); b.tri("tuile", e[3], e[4], s2); b.quad("tuile", e[4], e[5], s1, s2); b.tri("tuile", e[5], e[6], s1); b.tri("tuile", e[6], e[7], s1); b.tri("tuile", e[7], e[0], s1);
    b.deuxCotes(function () {
      b.place(9.2, 0, -45, PI / 2, function () {
        var k = 9.2 / 18.2, zf = function (y) { return -(y - 19) * k; };
        [[21.5, [-7.6, 7.6]], [24.6, [-6.4, 6.4]], [27.6, [-5.2, 5.2]], [30.3, [-3.5, 0, 3.5]], [32.8, [-2, 2]]].forEach(function (r) { r[1].forEach(function (x) { b.chien(x, .85, r[0], .7, zf, k); }); });
      });
      facadeHall(b);
    });
    b.place(0, 0, -58.3, PI, function () {
      var k = .46, zf = function (y) { return .1 - (y - 19) * k; };
      [[21.6, [-4.6, 4.6]], [24.6, [-3.9, 3.9]], [27.6, [-3.1, 3.1]]].forEach(function (r) { r[1].forEach(function (x) { b.chien(x, .7, r[0], .65, zf, k); }); });
      /* la tour d'escalier, côté parc */
      var p = [[-2.5, -1], [-2.5, .9], [-1.5, 2], [1.5, 2], [2.5, .9], [2.5, -1]];
      for (var i = 0; i < 5; i++) b.pan(p[i], p[i + 1], function (w) {
        var fen = [], c = w > 1.2; [0, 3.4, 6.8, 10.2, 13.6].forEach(function (y) { (c ? [-.75, 0, .75] : [0]).forEach(function (x) { fen.push([F.ogive(x - .26, x + .26, y + .5, y + 2.6, .3), { c: 1, r: 4, tour: .07 }]); }); });
        b.facade("enduit", F.rect(-w, w, -4.4, 17), fen); b.boite("blanc", -w - .1, w + .1, 17, 17.4, -.3, .25);
        [3.1, 6.5, 9.9].forEach(function (y) { b.boite("losBrique", -w + .1, w - .1, y, y + .45, 0, .04, true); });
      });
      b.place(0, 0, 1.4, 0, function () {
        b.facade("enduit", [[-1.9, 17], [1.9, 17], [1.9, 24.5], [0, 28.8], [-1.9, 24.5]], [[F.rect(-.7, -.05, 18, 19.6), { c: 2, r: 3 }], [F.rect(.05, .7, 18, 19.6), { c: 2, r: 3 }], [F.rect(-.35, .35, 21.5, 23.3), { c: 2, r: 4 }]]);
        for (var x = -1.2; x <= 1.3; x += .4) b.latte("bois", [x, 24.5], [x * .5, 24.5 + (1.9 - Math.abs(x)) * 1.9], .1, 0, .06);
        [-1, 1].forEach(function (s) { b.quad("enduit", [s * 1.9, 17, 0], [s * 1.9, 17, -5], [s * 1.9, 24.5, -7], [s * 1.9, 24.5, 0]); b.quad("tuile", [0, 29, .5], [s * 2.4, 23.5, .5], [s * 2.4, 23.5, -6], [0, 29, -7]); });
      });
      [-4.4, 4.4].forEach(function (x) { porcheJardin(b, x); });
    });
  }
  function porcheJardin(b, x) {
    b.place(x, COUR, 2.2, 0, function () {
      var a = F.arc(-.95, .95, .01, 3, .95); b.mur("enduit", [[-1.7, 0], [1.7, 0], [1.7, 2.9], [0, 5.9], [-1.7, 2.9]], [a], 0); b.tranche("enduit", a.slice().reverse(), -.6, 0); b.mur("noir", a, [], -.6);
      [-1, 1].forEach(function (s) { b.quad("enduit", [s * 1.7, 0, 0], [s * 1.7, 0, -3], [s * 1.7, 2.9, -3], [s * 1.7, 2.9, 0]); b.quad("tuile", [0, 6.1, .2], [s * 2, 2.5, .2], [s * 2, 2.5, -3], [0, 6.1, -3]); });
    });
  }
  /* façade du hall sur les jardins latéraux, avec son pignon flamand */
  function facadeHall(b) {
    b.place(8.5, 0, -45, PI / 2, function () {
      [-6.6, 6.6].forEach(function (x) {
        b.cyl("pierre", x, .3, 2.5, 2.4, -4.4, 16.6, 8, -PI / 8, PI * 15 / 8, true); b.cyl("blanc", x, .3, 2.7, 2.7, 16.5, 17, 8, -PI / 8, PI * 15 / 8, true); b.cyl("enduit", x, .3, 2.35, 2.35, 17, 20.4, 8, -PI / 8, PI * 15 / 8, true);
        b.cyl("tuile", x, .3, 3, 1.5, 20.2, 23.4, 8, -PI / 8, PI * 15 / 8, true); b.cyl("bois", x, .3, 1.35, 1.35, 23.3, 24, 8, -PI / 8, PI * 15 / 8, true); b.cyl("tuile", x, .3, 1.9, .05, 23.9, 27, 8, -PI / 8, PI * 15 / 8, true); b.tour("bois", x, 26.8, .3, [[.06, 0], [.16, .3], [.02, 1]], 8);
        for (var j = -1; j <= 1; j++) b.place(x, 0, .3, j * PI / 4, function () {
          [6.2, 9.6, 13].forEach(function (y) { b.place(0, 0, 2.34, 0, function () { b.boite("blanc", -.42, .42, y - .1, y + 2.3, -.1, .05); b.fenetre(F.rect(-.32, -.03, y, y + 2.2), { c: 1, r: 4, p: -.07 }); b.fenetre(F.rect(.03, .32, y, y + 2.2), { c: 1, r: 4, p: -.07 }); }); });
          b.place(0, 0, 2.2, 0, function () { b.relief("bois", F.losange(0, 18.9, .3, .55), 0, .05); });
        });
      });
      /* la grande verrière de la cage d'escalier */
      b.place(0, 0, 1, 0, function () {
        var fen = [];
        [-2.5, 0, 2.5].forEach(function (x) { [-.68, 0, .68].forEach(function (d) { fen.push([F.ogive(x + d - .28, x + d + .28, 13.1, 15.8, .25), { c: 1, r: 4 }], [F.rect(x + d - .28, x + d + .28, 9.5, 12.1), { c: 1, r: 4 }], [F.rect(x + d - .28, x + d + .28, 7.0, 8.6), { c: 1, r: 3 }]); }); });
        b.facade("blanc", F.rect(-4.2, 4.2, 5, 16.7), fen);
        [-2.5, 0, 2.5].forEach(function (x) { b.boite("losBrique", x - .95, x + .95, 12.3, 12.9, 0, .04, true); b.boite("losBrique", x - .95, x + .95, 8.7, 9.3, 0, .04, true); });
        b.boite("blanc", -4.3, 4.3, 16.6, 17, -.6, .35); b.balustrade([[-1.6, .2], [1.6, .2]], 17, .7, "blanc", .45);
        var g = F.flamand(4.1, 17, 25.3); b.facade("brique", g, [[F.arc(-.55, .55, 20, 22, .55), { c: 2, r: 4, tour: .25 }], [F.rect(-1.4, -.78, 20, 21.5), { c: 2, r: 4, tour: .12 }], [F.rect(.78, 1.4, 20, 21.5), { c: 2, r: 4, tour: .12 }], [F.rect(-1.4, 1.4, 17.4, 19.3), { c: 6, r: 4, tour: .2 }], [F.losange(0, 23.4, .24, .42), { c: 1, r: 1, tour: .1 }]]);
        b.tranche("blanc", g, -.5, 0); b.lisere("blanc", g.slice(1), .3, -.5, .14); b.tour("blanc", 0, 25.2, -.15, [[.2, 0], [.1, .3], [.3, .7], [.02, 1.1]], 10);
        [-1, 1].forEach(function (s) { b.quad("tuile", [0, 24.7, -.3], [s * 3, 18.6, -.3], [s * 3, 18.6, -4], [0, 24.7, -8]); });
      });
      /* l'entrée des jardins, en pierre */
      b.place(0, 0, 3.2, 0, function () {
        b.facade("pierre", F.rect(-4.9, 4.9, -4.4, 6.2), [[F.arc(-1.35, 1.35, COUR + .02, -1.6, .8), { c: 2, r: 1, verre: "porte", bois: "porte" }], [F.arc(-1.35, 1.35, -.3, 2.7, 1), { c: 6, r: 4, p: .6, balcon: .9, verre: "vitreA" }], [F.rect(-1.1, 1.1, 3.9, 5.3), { c: 6, r: 3, tour: .12 }], [F.ogive(-3.6, -2.8, .2, 3.9, .7), { c: 2, r: 5, tour: .14 }], [F.ogive(2.8, 3.6, .2, 3.9, .7), { c: 2, r: 5, tour: .14 }], [F.rect(-3.5, -2.9, -3.2, -2), { c: 2, r: 2, tour: .1 }], [F.rect(2.9, 3.5, -3.2, -2), { c: 2, r: 2, tour: .1 }]]);
        [-4.9, 4.9].forEach(function (x) { b.quad("pierre", [x, -4.4, 0], [x, -4.4, -4], [x, 6.2, -4], [x, 6.2, 0]); });
        b.boite("blanc", -5.1, 5.1, 6.1, 6.4, -4, .25); b.balustrade([[-5, -2.4], [-5, .05], [5, .05], [5, -2.4]], 6.4, .85, "blanc", .6);
      });
    });
  }

  /* ------------------------------------------------------ Les deux ailes */
  function aile(b) {
    var L = 47.4, l = 6.2;
    b.place(8.2, 0, -51, PI * 137 / 180, function () {
      [1, -1].forEach(function (s) {
        b.place(s * l, 0, L / 2 - .5, s * PI / 2, function () {
          var h = L / 2 - .5, fen = [], br = [], bas = [], att = [], A = [-17.7, -6.8, -1.6, 9, 14.4].map(function (v) { return -s * v; }), P = [-12.2, 3.6].map(function (v) { return -s * v; }), x;
          for (x = -h + 2.2; x < h - 1; x += 3.15) bas.push([(Math.round((x + h) / 3.15) % 3 === 2 ? F.arc(x - 1.2, x + 1.2, COUR + .02, -1.15, .75) : F.rect(x - 1.25, x + 1.25, COUR + .02, -1.6)), { c: 4, r: 1, verre: "porte", bois: "porte", p: .35 }]);
          A.forEach(function (x) { paire(fen, x, 2.95, 5.2, 6.0, 8.9); att.push([F.rect(x - .95, x + .95, 10.95, 12.3), { c: 6, r: 2, p: .1 }]); });
          fen.push([F.rect(-s * 20.6 - .48, -s * 20.6 + .48, 2.95, 5.2), { c: 2, r: 4, tour: .1 }], [F.ogive(-s * 20.6 - .46, -s * 20.6 + .46, 6, 8.9, .75), { c: 2, r: 4, tour: .1, balcon: .95 }]);
          P.forEach(function (x) { [-1.5, 1.5].forEach(function (d) { fen.push([F.rect(x + d - .32, x + d + .32, 3.1, 4.9), { c: 2, r: 3, tour: .08 }], [F.rect(x + d - .32, x + d + .32, 6.5, 8.3), { c: 2, r: 3, tour: .08 }]); }); [-.45, .45].forEach(function (d) { fen.push([F.rect(x + d - .13, x + d + .13, 3.4, 4.7), { c: 1, r: 2 }], [F.rect(x + d - .13, x + d + .13, 6.8, 8.1), { c: 1, r: 2 }]); br.push([F.rect(x + d * 2 - .28, x + d * 2 + .28, .3, 1.5), { c: 2, r: 2, tour: .08 }]); }); att.push([F.rect(x - .4, x + .4, 11.1, 12.3), { c: 2, r: 2, p: .1 }]); });
          b.facade("pierre", F.rect(-h, h, -4.5, -.45), bas); b.boite("blanc", -h, h, -.5, -.2, -.1, .22);
          b.facade("losBrique", F.rect(-h, h, -.25, 2.3), br); b.creneaux(-h, h, 1.95, .24, .15);
          A.forEach(function (x) { b.place(0, 0, 0, 0, function () { oriel(b, x, -.35); }); });
          b.facade("enduit", F.rect(-h, h, 2.3, 9.8), fen);
          P.forEach(function (x) { [-1.5, 1.5].forEach(function (d) { b.encadre(F.losange(x + d, 5.7, .22, .36), .1, "brique", .05); }); });
          b.boite("blanc", -h, h, 9.7, 10.1, -.4, .36); b.boite("blanc", -h, h, 10.1, 10.6, .05, .25);
          A.forEach(function (x) { b.boite("blanc", x - 1.3, x + 1.3, 9.4, 10.1, 0, .58); b.balustrade([[x - 1.3, .46], [x + 1.3, .46]], 10.1, .6, "blanc", .4); });
          b.place(0, 0, -.35, 0, function () {
            b.facade("enduit", F.rect(-h, h, 10, 12.9), att);
            for (x = -h + .2; x < h; x += .45) if (A.every(function (m) { return Math.abs(m - x) > 1.15; }) && P.every(function (m) { return Math.abs(m - x) > .6; })) b.boite("bois", x - .08, x + .08, 10.1, 12.9, 0, .06, true);
            A.forEach(function (m) { b.latte("bois", [m - 2, 10.3], [m - 1.1, 12.7], .12, .01, .07); b.latte("bois", [m + 2, 10.3], [m + 1.1, 12.7], .12, .01, .07); });
          });
          var k = (l + .6) / 9.3, zf = function (y) { return .6 - (y - 12.7) * k; }, bout = s > 0 ? -1 : 1;
          var g = bout < 0 ? [-h - .6, -h + 10.3] : [h + .6, h - 10.3], r = bout < 0 ? h : -h;
          b.quad("tuile", [g[0], 12.7, .6], [r, 12.7, .6], [r, 22, -l], [g[1], 22, -l]); b.boite("bois", -h, h, 12.6, 12.75, -.4, .6);
          A.forEach(function (x, i) { if (Math.abs(x - g[0]) > 5) b.lucarne(x, 1.0, 13.1, 15.3, 17, zf(13.1) + .2, zf, { bas: .35 }); });
          P.concat([-4.2, 11.7].map(function (v) { return -s * v; })).forEach(function (x) { if (Math.abs(x - g[0]) > 5) b.chien(x, 1.0, 13.9, .7, zf, k); });
          for (x = -h + 5; x < h - 4; x += 5.4) b.chien(x, .9, 17.3, .6, zf, k);
        });
      });
      b.tri("tuile", [-l - .6, 12.7, L - .4], [l + .6, 12.7, L - .4], [0, 22, L - 11.3]);
      bout(b, L - .5, l);
    });
  }
  /* le bout de l'aile : pignon flamand, loggia et rotonde */
  function bout(b, L, l) {
    b.place(0, 0, L, 0, function () {
      var fen = [[F.rect(-1.2, 1.2, 2.9, 4.9), { c: 6, r: 3 }]];
      [-4.9, 4.9].forEach(function (x) { fen.push([F.rect(x - .5, x + .5, 2.9, 5.3), { c: 2, r: 5, tour: .1 }], [F.ogive(x - .5, x + .5, 6.1, 9, .8), { c: 2, r: 4, tour: .1, balcon: .95 }]); });
      [-2.5, 2.5].forEach(function (x) { fen.push([F.rect(x - .4, x + .4, 2.9, 4.7), { c: 2, r: 3, tour: .08 }], [F.rect(x - .42, x + .42, 6.4, 8.2), { c: 2, r: 3, tour: .1 }]); });
      b.facade("pierre", F.rect(-l, l, -4.5, -.4), []); b.facade("losBrique", F.rect(-l, l, -.45, 2.3), []); b.boite("blanc", -l, l, -.5, -.2, 0, .22); b.creneaux(-l, l, 1.95, .24, .15);
      b.facade("enduit", F.rect(-l, l, 2.3, 9.8), fen);
      var q = [[-1.5, 0], [-1, .8], [1, .8], [1.5, 0]]; for (var i = 0; i < 3; i++) b.pan(q[i], q[i + 1], function (w) { b.facade("blanc", F.rect(-w, w, 5.9, 9.4), [[F.rect(-w + .12, w - .12, 6.5, 8.6), { c: w > .6 ? 4 : 1, r: 4, p: .1 }]]); });
      b.poly("blanc", q.map(function (t) { return [t[0], 5.9, t[1]]; })); b.boite("blanc", -1.7, 1.7, 9.3, 9.6, 0, 1); b.balustrade([[-1.6, .1], [-1.3, .9], [1.3, .9], [1.6, .1]], 9.6, .8, "blanc", .4);
      b.facade("enduit", F.rect(-l, l, 9.7, 12.9), [[F.rect(-5.3, -4.5, 10.8, 12.3), { c: 2, r: 3, tour: .08 }], [F.rect(4.5, 5.3, 10.8, 12.3), { c: 2, r: 3, tour: .08 }]]);
      b.boite("blanc", -l, l, 9.7, 10.05, 0, .32);
      b.place(0, 0, .25, 0, function () {
        b.facade("enduit", F.rect(-3.9, 3.9, 9.7, 13.2), [[F.arc(-1.2, 1.2, 10.4, 12.9, .8), { c: 6, r: 4, tour: .2 }], [F.rect(-2.9, -2.1, 10.7, 12.4), { c: 2, r: 4, tour: .1 }], [F.rect(2.1, 2.9, 10.7, 12.4), { c: 2, r: 4, tour: .1 }]]);
        var g = F.flamand(3.9, 13.2, 19.3); b.facade("brique", g, [[F.arc(-.5, .5, 14.2, 15.9, .5), { c: 2, r: 4, tour: .28 }], [F.losange(0, 17.5, .2, .36), { c: 1, r: 1, tour: .08 }]]);
        b.tranche("blanc", g, -.5, 0); b.lisere("blanc", g.slice(1), .34, -.5, .14); b.tour("blanc", 0, 19.2, -.15, [[.2, 0], [.1, .3], [.32, .7], [.3, .95], [.02, 1.3]], 10);
        [-1, 1].forEach(function (s) { b.quad("tuile", [0, 18.4, -.3], [s * 3.9, 12.9, -.3], [s * 3.9, 12.9, -4], [0, 18.4, -9]); b.quad("enduit", [s * 3.9, 9.7, 0], [s * 3.9, 9.7, -1], [s * 3.9, 13.2, -1], [s * 3.9, 13.2, 0]); });
      });
      /* rotonde de pierre et ses deux escaliers */
      var n = 9, r = 4.6, pts = [];
      for (i = 0; i <= n; i++) { var a = -PI / 2 + PI * i / n; pts.push([r * Math.sin(a), r * .8 * Math.cos(a)]); }
      for (i = 0; i < n; i++) b.pan(pts[i], pts[i + 1], function (w) {
        var c = i === 4; b.facade("pierre", F.rect(-w, w, -4.5, 1.9), c ? [[F.arc(-w + .08, w - .08, COUR + .02, -1.6, .6), { c: 2, r: 1, verre: "porte", bois: "porte" }], [F.ogive(-.4, .4, -.7, 1.5, .5), { c: 2, r: 4, tour: .1 }]] : [[F.ogive(-.62, -.1, -.7, 1.5, .5), { c: 1, r: 4, tour: .08 }], [F.ogive(.1, .62, -.7, 1.5, .5), { c: 1, r: 4, tour: .08 }]]);
        b.boite("blanc", -w - .1, w + .1, 1.85, 2.15, -.3, .25);
      });
      b.poly("dalle", pts.map(function (p) { return [p[0], 2.15, p[1]]; })); b.balustrade(pts, 2.15, .9, "blanc", .5);
      [-1, 1].forEach(function (s) {
        for (i = 0; i < 12; i++) b.boite("marche", s > 0 ? 3.4 : -5.6, s > 0 ? 5.6 : -3.4, -4.5, -1.3 - i * .245, 1.6 + i * .34, 1.95 + i * .34);
        b.boite("pierre", s > 0 ? 3 : -5.9, s > 0 ? 5.9 : -3, -4.5, -1.1, 0, 1.65);
        b.place(s * 5.75, 0, 0, PI / 2, function () { b.relief("pierre", [[0, -4.5], [0, -.3], [-1.7, -.3], [-5.8, -3.4], [-5.8, -4.5]], -.18, .18); b.latte("blanc", [0, -.25], [-1.75, -.25], .16, -.26, .26); b.latte("blanc", [-1.7, -.25], [-5.8, -3.35], .16, -.26, .26); });
      });
    });
  }

  /* ------------------------- Les galeries vitrées et les cours couvertes */
  function galerie(b) {
    var p = [32.6, -16.6], q = [11.3, -37.2];
    b.pan(p, q, function (w) {
      var n = 9, e = 2 * w / n, haut = [], bas = [];
      for (var i = 0; i < n; i++) { var x = -w + e * (i + .5); haut.push([F.rect(x - e / 2 + .32, x + e / 2 - .32, .1, 3.3), { c: 4, r: 4, verre: "vitreA", p: .35 }]); [-.75, .75].forEach(function (d) { bas.push([F.rect(x + d - .42, x + d + .42, -3, -1.2), { c: 2, r: 3, tour: .08 }]); }); }
      b.facade("pierre", F.rect(-w, w, -4.5, -.3), bas); b.boite("blanc", -w, w, -.45, -.1, 0, .25);
      b.facade("blanc", F.rect(-w, w, -.2, 3.9), haut);
      for (i = 0; i < n; i++) b.jardiniere(-w + e * i + .5, -w + e * (i + 1) - .5, .1, 0);
      b.quad("tuile", [-w, 3.8, .5], [w, 3.8, .5], [w, 5.2, -4.2], [-w, 5.2, -4.2]); b.boite("blanc", -w, w, 3.7, 3.9, -.2, .45);
    });
    b.poly("zinc", [[6.2, 5, -14.3], [32.5, 5, -14.3], [32.5, 5, -16.5], [11.3, 5, -37], [6.2, 5, -33]]);
    /* la verrière des salons, entre les galeries */
    var c = [13.2, -20.5]; b.cyl("verriere", c[0], c[1], 5, 1, 5.1, 7.4, 8, 0, PI * 2, true); b.cyl("blanc", c[0], c[1], 5.1, 5.1, 5, 5.3, 8, 0, PI * 2, true); b.cyl("blanc", c[0], c[1], 1, .05, 7.4, 7.8, 8, 0, PI * 2, true);
  }

  /* ------------------------------------------- Jardins, allées, rampes */
  var GZ = 34, GR = 21;                       // centre et rayon du jardin rond
  function niveauRampe(t) { t = Math.abs(t); return JARDIN * lisse(.42, 1.35, t) + .03; } // t : angle depuis le porche
  function jardins(b) {
    var n = 96, i, he = function (s) { return niveauRampe(PI - s); };
    b.disque("allee", 0, GZ, GR + .5, GR + 8, he, n, 0, PI * 2);
    for (i = 0; i < n; i++) { // murets de soutènement de la rampe
      var s = PI * 2 * i / n, t = PI * 2 * (i + 1) / n; if (he(s) < JARDIN + .1 && he(t) < JARDIN + .1) continue;
      var dedans = Math.abs(PI - (s + t) / 2) < .55, ext = Math.abs(PI - (s + t) / 2) < .62;
      [[GR + .5, dedans, .75], [GR + 8, ext, .0]].forEach(function (g) {
        if (g[1]) return; var r = g[0], A = [r * Math.sin(s), GZ + r * Math.cos(s)], B2 = [r * Math.sin(t), GZ + r * Math.cos(t)];
        b.quad("pierre", [A[0], -2.4, A[1]], [B2[0], -2.4, B2[1]], [B2[0], he(t) + g[2], B2[1]], [A[0], he(s) + g[2], A[1]]);
        if (g[2]) { var r2 = r + .4, C = [r2 * Math.sin(s), GZ + r2 * Math.cos(s)], D = [r2 * Math.sin(t), GZ + r2 * Math.cos(t)]; b.quad("blanc", [A[0], he(s) + g[2], A[1]], [B2[0], he(t) + g[2], B2[1]], [D[0], he(t) + g[2], D[1]], [C[0], he(s) + g[2], C[1]]); b.quad("pierre", [C[0], he(s), C[1]], [D[0], he(t), D[1]], [D[0], he(t) + g[2], D[1]], [C[0], he(s) + g[2], C[1]]); }
      });
    }
    b.disque("gravier", 0, GZ, 0, GR + .6, JARDIN + .02, 64);
    b.boite("dalle", -8.6, 8.6, -.3, .02, 5, 12.5);
    b.quad("dalle", [-1, JARDIN + .06, 56], [1, JARDIN + .06, 56], [1, JARDIN + .06, 18.5], [-1, JARDIN + .06, 18.5]);
    b.deuxCotes(function () {
      /* deux demi-lunes de gazon bordées de fleurs */
      var g = [], a; for (a = .42; a <= 2.35; a += .06) g.push([19.6 * Math.sin(a), GZ + 19.6 * Math.cos(a)]);
      [[13.2, 21], [12.2, 24.5], [8.2, 27], [6.4, 31], [6, 36], [6.6, 42], [7.2, 48]].forEach(function (q) { g.push(q); });
      var V = g.map(function (q) { return [q[0], -q[1]]; });
      b.place(0, 0, 0, 0, function () {
        var f = window.THREE.ShapeUtils.triangulateShape(V.map(function (q) { return new window.THREE.Vector2(q[0], q[1]); }), []);
        f.forEach(function (t) { var P = t.map(function (k) { return [g[k][0], JARDIN + .12, g[k][1]]; }); b.tri("gazon", P[0], P[1], P[2]); });
      });
      for (var j = 0; j < g.length; j++) { var q = g[j], h = g[(j + 1) % g.length]; b.pan(q, h, function (w) { b.boite("blanc", -w, w, JARDIN - .1, JARDIN + .16, -.08, .08); }); }
      for (a = .7; a < 2.4; a += .075) b.place(20.3 * Math.sin(a), 0, GZ + 20.3 * Math.cos(a), a, function () { b.boite("haie", -.8, .8, JARDIN, JARDIN + .35, -.45, .45); b.fleurs(-.75, .75, JARDIN + .36, -.3, .3); });
      [[11, 30], [10.5, 42]].forEach(function (c) { b.cyl("haie", c[0], c[1], 1.5, 1.3, JARDIN, JARDIN + .35, 16); b.disque("haie", c[0], c[1], 0, 1.3, JARDIN + .35, 16); for (a = 0; a < 6.2; a += .8) b.place(c[0], 0, c[1], a, function () { b.fleurs(-.4, .4, JARDIN + .35, .5, 1); }); });
      [[6.4, 23, 0], [9.4, 24.2, 1], [4.4, 33, 1], [4.6, 39, 0], [5, 45, 1]].forEach(function (c) { table(b, c[0], JARDIN, c[1], !!c[2]); });
      /* piliers et jardinières de l'entrée */
      [[7.6, 62.5]].forEach(function (c) { b.cyl("pierre", c[0], c[1], 2.3, 2.3, -2.4, -.9, 6, 0, PI * 2, true); b.disque("haie", c[0], c[1], 0, 2.3, -.95, 6); b.cyl("blanc", c[0], c[1], 2.4, 2.4, -1, -.85, 6, 0, PI * 2, true); for (a = 0; a < 6.2; a += .6) b.place(c[0], 0, c[1], a, function () { b.fleurs(-.6, .6, -.9, .8, 1.7); }); b.tour("blanc", c[0], -.9, c[1], [[.2, 0], [.12, .35], [.36, .55], [.5, .85], [.36, 1.15], [.02, 1.3]], 14); });
      b.boite("pierre", 13.8, 15.4, -2.4, -.9, 58.2, 59.8); b.boite("blanc", 13.7, 15.5, -.9, -.75, 58.1, 59.9); b.boite("blanc", 14.1, 15.1, -.75, .7, 58.5, 59.5);
      for (a = 0; a < 4; a++) b.place(14.6, 0, 59, a * PI / 2, function () { b.relief("blanc", [[-.6, .6], [.6, .6], [0, 1.6]], .35, .56); b.place(0, 0, .505, 0, function () { b.mur("noir", F.ogive(-.25, .25, -.55, .5, .3), [], 0); }); });
      b.cyl("blanc", 14.6, 59, .62, .08, .7, 2.5, 4, PI / 4, PI * 2.25, true); b.tour("blanc", 14.6, 2.45, 59, [[.07, 0], [.17, .2], [.02, .5]], 8);
      /* terrasse devant le grand corps */
      b.boite("pierre", 7.6, 29.5, -2.6, -.01, 0, 3.4); b.quad("dalle", [7.2, 0.01, 3.4], [30, 0.01, 3.4], [30, 0.01, 0], [7.2, 0.01, 0]); b.balustrade([[13.6, 3.3], [28.5, 3.3]], 0, .9, "blanc", .6);
      [11.2, 15.2, 19.2, 23.2].forEach(function (x) { b.boite("pierre", x + 1.5, x + 2.5, 0, .6, .5, 1.3); b.tour("feuillage", x + 2, .6, .9, [[.06, 0], [.06, 1.1], [.5, 1.25], [.62, 1.7], [.45, 2.15], [.02, 2.3]], 10); });
      [13.2, 17.3, 21.4, 25].forEach(function (x) { table(b, x, 0, 2.0, true); });
      /* la route qui contourne la tour et rejoint la cour */
      ruban(b, "allee", [[16, 57], [26, 43], [27.5, 26], [33, 18.5], [43, 16.8], [56, 13.2], [64.6, 3], [67, -9], [63, -21], [55, -30], [44, -38]], 6.4);
      ruban(b, "allee", [[17, 52], [13, 62], [11, 72], [10, 84]], 8);
      b.poly("gravier", [[0, COUR + .06, -60], [14, COUR + .06, -60], [14, COUR + .06, -40], [0, COUR + .06, -40]]);
      b.poly("gravier", [[9, COUR + .05, -36], [33, COUR + .05, -17.5], [56, COUR + .05, -21], [66, COUR + .05, -24], [66, COUR + .05, -31], [62, COUR + .05, -40], [56.5, COUR + .05, -49], [50, COUR + .05, -58], [44, COUR + .05, -67], [38, COUR + .05, -71], [9, COUR + .05, -52]]);
    });
    b.quad("gravier", [-16, JARDIN + .03, 53], [-12, JARDIN + .03, 86], [12, JARDIN + .03, 86], [16, JARDIN + .03, 53]);
    b.quad("allee", [-170, JARDIN + .05, 97], [170, JARDIN + .05, 97], [170, JARDIN + .05, 84], [-170, JARDIN + .05, 84]);
    b.quad("gravier", [-22, JARDIN + .04, 155], [22, JARDIN + .04, 155], [26, JARDIN + .04, 96], [-26, JARDIN + .04, 96]);
    /* drapeaux sur les tours */
    b.place(TX, 0, TZ, 0, function () { mats(b); }); b.place(-TX, 0, TZ, 0, function () { mats(b); });
    /* quelques voitures de 1930 */
    [[22.6, 17.5, .9, "voitureA"], [-25.2, 22, -.35, "voitureB"], [-60, 10.5, 2.3, "voitureA"], [-34, 90, 1.57, "voitureC"], [30, -36, .8, "voitureB"], [-34, -33, -.6, "voitureC"], [-37, -36.5, -.6, "voitureA"]].forEach(function (c) {
      var y = sol(c[0], c[1]) + .1, d = Math.hypot(c[0], c[1] - GZ); if (d < GR + 8 && d > GR) y = niveauRampe(PI - Math.abs(Math.atan2(c[0], c[1] - GZ))); voiture(b, c[0], y, c[1], c[2], c[3]);
    });
  }
  function mats(b) {
    [[-5.4, "drapeauFR"], [5.4, "drapeauUK"]].forEach(function (m) { b.cyl("blanc", m[0], 0, .07, .04, 30.1, 37.2, 6); b.quad(m[1], [m[0] + .05, 35.5, 0], [m[0] + 2.45, 35.45, .25], [m[0] + 2.45, 37, .25], [m[0] + .05, 37.05, 0], [[0, 0], [1, 0], [1, 1], [0, 1]]); });
  }
  function ruban(b, mat, pts, l) {
    var P = [], i, k, n = 8;
    for (i = 0; i < pts.length - 1; i++) for (k = 0; k < n; k++) {
      var a = pts[Math.max(0, i - 1)], c = pts[i], d = pts[i + 1], e = pts[Math.min(pts.length - 1, i + 2)], t = k / n;
      P.push([0, 1].map(function (j) { return .5 * (2 * c[j] + (d[j] - a[j]) * t + (2 * a[j] - 5 * c[j] + 4 * d[j] - e[j]) * t * t + (3 * c[j] - a[j] - 3 * d[j] + e[j]) * t * t * t); }));
    }
    P.push(pts[pts.length - 1]);
    var bords = P.map(function (p, i) { var q = P[Math.min(P.length - 1, i + 1)], o = P[Math.max(0, i - 1)], dx = q[0] - o[0], dz = q[1] - o[1], d = Math.hypot(dx, dz); var nx = -dz / d * l / 2, nz = dx / d * l / 2; return [[p[0] + nx, p[1] + nz], [p[0] - nx, p[1] - nz]]; });
    function h(p) { return [p[0], sol(p[0], p[1]) + .07, p[1]]; }
    for (i = 0; i < bords.length - 1; i++) {
      b.quad(mat, h(bords[i][0]), h(bords[i + 1][0]), h(bords[i + 1][1]), h(bords[i][1]));
      if (l < 7) [0, 1].forEach(function (s) { if (Math.hypot(bords[i][s][0], bords[i][s][1] - GZ) < GR + 8.4 || bords[i][s][1] < -20) return; b.pan(bords[i][s], bords[i + 1][s], function (w) { var y = h(bords[i][s])[1]; b.boite("pierre", -w, w, y - .5, y + .18, -.12, .12); }); });
    }
  }
  function voiture(b, x, y, z, a, c) {
    b.place(x, y, z, a, function () {
      [-.78, .78].forEach(function (s) { [-1.45, 1.35].forEach(function (p) { b.place(s, .38, p, PI / 2, function () { b.relief("pneu", F.octo(0, 0, .4, .4), -.09, .09); b.relief("blanc", F.octo(0, 0, .2, .2), -.1, .1); }); b.boite("pneu", s - .2, s + .2, .78, .84, p - .55, p + .55); }); b.boite("pneu", s - .16, s + .16, .42, .48, -1, 1); });
      b.boite(c, -.62, .62, .5, 1.05, -2, .55); b.boite(c, -.45, .45, .5, 1.12, .55, 2); b.boite("fer", -.4, .4, .52, 1.15, 2, 2.05);
      b.boite("noir", -.63, .63, 1.05, 1.62, -1.8, .45); b.boite("pneu", -.68, .68, 1.62, 1.76, -1.95, .65); [-1.85, -.7, .45].forEach(function (p) { b.boite(c, -.65, .65, 1.05, 1.64, p - .06, p + .06); });
      [-.45, .45].forEach(function (s) { b.cyl("fer", s, 2, .14, .14, .9, 1.14, 8); });
    });
  }

  /* ------------------------------------------------------------ Le tout */
  window.RoyalPicardy = {
    sol: sol,
    /* y a-t-il la place d'un arbre ici ? */
    libre: function (x, z) {
      var a = Math.abs(x);
      /* la place de l'Hermitage, dégagée devant l'hôtel */
      if (z > 45 && z < 160 && a < 66 - (z - 45) * .3) return false;
      if (Math.abs(z - 88.5) < 8) return false;
      if (Math.hypot(a, z - GZ) < GR + 11) return false;
      if (z > 20 && z < 85 && a < 22) return false;
      if (Math.hypot(a - TX, z - TZ) < 32 && !(Math.hypot(a - TX, z - TZ) > 29.5)) return false;
      /* la trouée devant la tour, pour la voir en entier depuis la vue « Tour » */
      var t = Math.max(0, Math.min(1, ((a - 76) * -33 + (z - 40) * -45) / 3114));
      if (Math.hypot(a - 76 + 33 * t, z - 40 + 45 * t) < 15) return false;
      if (z < 15 && z > -98 && a < 68 - Math.max(0, -z - 45) * .25) return false;
      return true;
    },
    construire: function (etape) {
      var b = new window.Batisseur(), baies = [11, 15.1, 19.2, 23.3];
      var taches = [
        function () { b.deuxCotes(function () { grandCorps(b, baies, 7.2, 30.6, true); toitCorps(b, baies); }); pavillon(b); },
        function () { b.place(0, 0, -14.3, PI, function () { b.deuxCotes(function () { grandCorps(b, baies, 6, 30.6, false); toitCorps(b, baies); }); }); b.deuxCotes(function () { b.tri("tuile", [31.5, 18.9, .35], [31.5, 18.9, -14.65], [21, 28.7, -7.15]); }); },
        function () { b.deuxCotes(function () { b.place(TX, 0, TZ, 0, function () { tour(b); terrasse(b); }); }); },
        function () { corpsArriere(b); },
        function () { b.deuxCotes(function () { aile(b); galerie(b); }); },
        function () { jardins(b); }
      ];
      if (etape !== undefined) { taches[etape](); return b; }
      b.taches = taches; return b;
    }
  };
})();

/* --------------------------------------------------- Ce que montre la page */
(function () {
  "use strict";
  var R = window.RoyalPicardy;
  R.soleil = [.55, .62, .72];
  /* lanternes : x, y, z, force, portée */
  R.lampes = [[0, 4.2, 9, 60, 26], [-13, 3, 16, 70, 34], [13, 3, 16, 70, 34], [-41, 3.5, 8, 60, 30], [41, 3.5, 8, 60, 30]];
  R.vues = [
    { nom: { fr: "Vue d’ensemble", en: "Overview" }, pos: [66, 44, 112], cible: [0, 7, -12], fov: 40 },
    { nom: { fr: "Façade", en: "Façade" }, pos: [0, 6, 108], cible: [0, 12.5, 0], fov: 44 },
    { nom: { fr: "Porche", en: "Porch" }, pos: [9, 2.2, 38], cible: [0, 9.5, 4], fov: 50, pres: true },
    { nom: { fr: "Tour", en: "Tower" }, pos: [74, 3.5, 36], cible: [43, 13, -5], fov: 48, pres: true },
    { nom: { fr: "Jardins", en: "Gardens" }, pos: [56, -1.5, -38], cible: [15, 8, -47], fov: 58, pres: true },
    { nom: { fr: "Arrière", en: "Rear" }, pos: [34, 16, -138], cible: [0, 9, -52], fov: 46 },
    { nom: { fr: "Vu du ciel", en: "From above" }, pos: [0, 190, 30], cible: [0, 0, -12], fov: 46 },
    /*PHOTOS*/
    {"nom": {"fr": "Façade, 1929", "en": "Façade, 1929"}, "pos": [9.44, 1.05, 137.26], "cible": [5.03, 5.79, 77.61], "photo": {"src": "data/patrimoine/royal-picardy/facade-1929.jpg", "petite": "data/patrimoine/royal-picardy/facade-1929-petite.jpg", "l": 1251, "h": 742, "fov": 27.69, "roulis": -0.00593, "dx": -0.00537, "dy": -0.02945, "page": "https://commons.wikimedia.org/wiki/File:Le_Touquet-Paris-Plage_-_Royal_Picardy_-_1929_-_La_fa%C3%A7ade_principale.jpg", "auteur": "Phébus"}},
    {"nom": {"fr": "Tour, 1930", "en": "Tower, 1930"}, "pos": [66.04, -0.79, -47.48], "cible": [34.1, 5.29, 2.96], "photo": {"src": "data/patrimoine/royal-picardy/tour-1930.jpg", "petite": "data/patrimoine/royal-picardy/tour-1930-petite.jpg", "l": 1218, "h": 1604, "fov": 54.547, "roulis": 0.01334, "dx": -0.09595, "dy": 0.2058, "page": "https://commons.wikimedia.org/wiki/File:Le_Touquet-Paris-Plage_-_Royal_Picardy_-_Une_extr%C3%A9mit%C3%A9_de_la_fa%C3%A7ade_principale_et_le_retour_sur_un_des_jardins_lat%C3%A9raux._1930.jpg", "auteur": "Phébus"}},
    {"nom": {"fr": "Vue aérienne", "en": "Aerial view"}, "pos": [-7.43, 119.74, 225.46], "cible": [-4.7, 97.54, 169.79], "photo": {"src": "data/patrimoine/royal-picardy/ciel.jpg", "petite": "data/patrimoine/royal-picardy/ciel-petite.jpg", "l": 1864, "h": 1104, "fov": 19.619, "roulis": 0.07214, "dx": 0.00386, "dy": -0.0371, "page": "https://commons.wikimedia.org/wiki/File:H%C3%B4tel_Royal_Picardy_%28Le_Touquet%29.jpg", "auteur": null}},
    {"nom": {"fr": "Jardin, 1930", "en": "Garden, 1930"}, "pos": [59.45, -0.22, -20.4], "cible": [14.12, -1.75, -59.68], "photo": {"src": "data/patrimoine/royal-picardy/jardin-1930.jpg", "petite": "data/patrimoine/royal-picardy/jardin-1930-petite.jpg", "l": 1228, "h": 902, "fov": 53.17, "roulis": -0.00875, "dx": -0.05295, "dy": 0.25416, "page": "https://commons.wikimedia.org/wiki/File:Le_Touquet-Paris-Plage_-_Royal_Picardy_-_La_fa%C3%A7ade_arri%C3%A8re_sur_l%27un_des_jardins_lat%C3%A9raux._1930.jpg", "auteur": "Phébus"}}
  ];
  window.BATIMENT = R;
})();
