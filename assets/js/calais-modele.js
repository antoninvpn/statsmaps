/* ==========================================================================
   calais-modele.js — Calais-Nord au printemps 1940

   Première étape (02/01/2027) : la place d'Armes, avec l'ancien hôtel de ville
   devenu musée, son beffroi, la tour du Guet et les maisons autour.

   D'où viennent les mesures : la tour du Guet, toujours debout, donne
   l'échelle ; quatre photos (1883, vers 1895, vers 1910 et 1929) donnent le
   reste par le calcul. Les rues viennent d'un plan du XIXe siècle.

   Le reste de Calais-Nord est dans calais-nord.js.

   On regarde l'hôtel de ville depuis la place : x va vers la droite (l'ouest),
   y vers le haut, z vers la place (le nord). Le point zéro est le coin du
   beffroi, au bord de la rue Royale. Tout est en mètres.
   ========================================================================== */
(function () {
  "use strict";
  var F = window.Formes, PI = Math.PI, graine = 11;
  function h() { graine = (graine * 16807) % 2147483647; return graine / 2147483647; }
  function entre(a, b) { return a + (b - a) * h(); }
  function parmi(t) { return t[Math.floor(h() * t.length)]; }

  /* --- Les mesures retrouvées sur les photos ----------------------------- */
  var W = 28, B = 7.9, D = 8, YB = 4, ZT = 2.9, Y1 = 12.6, YM = 8.35, Y2 = 17.1, Y3 = 23;
  var GX = -44, GZ = -1, G1 = 21.7, G2 = 35;
  var COIN = [-34.4, 14.2], BIAIS = 1.4;

  /* ------------------------------------------------ L'hôtel de ville (1740) */
  function hotelDeVille(b) {
    var L = W, prof = 12, xs = [], i;
    for (i = 0; i < 7; i++) xs.push(-L + 2.35 + i * (L - 4.5) / 6);
    /* les deux étages, en petits moellons */
    b.facade("moellon", F.rect(-L, 0, YB, Y1), [].concat(
      xs.map(function (x) { return [F.arc(x - .72, x + .72, YB + .02, 7.65, .42, 6), { c: 2, r: 4, p: .3, bois: "cadre", tour: .22, tourMat: "pierreG", tableau: "pierreG" }]; }),
      xs.map(function (x) { return [F.arc(x - .58, x + .58, 9.25, 11.15, .36, 6), { c: 2, r: 3, p: .3, bois: "cadre", tour: .2, tourMat: "pierreG", tableau: "pierreG" }]; })));
    xs.forEach(function (x) { b.boite("pierreG", x - .95, x + .95, 8.98, 9.22, 0, .28, true); b.boite("pierreG", x - .62, x + .62, 8.55, 8.95, 0, .12, true); b.boite("pierreG", x - .14, x + .14, 7.65, 8, 0, .2, true); });
    b.boite("pierreG", -L - .1, .05, YM - .1, YM + .1, 0, .14, true);
    b.boite("pierreG", -L - .25, .1, Y1 - .5, Y1 - .15, 0, .25, true); b.boite("pierreG", -L - .5, .3, Y1 - .15, Y1 + .1, -.2, .55);
    b.boite("moellon", -B - .25, -B + .15, YB, Y1 - .5, 0, .07, true); b.boite("pierreG", -L, -L + .4, YB, Y1 - .5, 0, .08, true);
    /* les côtés et l'arrière */
    b.pan([-L, -prof], [-L, 0], function (w) { b.facade("moellon", F.rect(-w, w, 0, Y1), etages(w, 3, [[1, 3.2], [5, 7.4], [9.2, 11.1]], .6)); });
    b.pan([-B, -prof], [-L, -prof], function (w) { b.facade("moellon", F.rect(-w, w, 0, Y1), etages(w, 5, [[1, 3.2], [5, 7.4], [9.2, 11.1]], .6)); });
    b.pan([0, -prof], [-B, -prof], function (w) { b.mur("moellon", F.rect(-w, w, 0, Y1), [], 0); });
    /* le rez-de-chaussée, avancé sur la place : sept arcades et une terrasse */
    b.place(0, 0, ZT, 0, function () {
      b.facade("moellon", F.rect(-L, 0, 0, YB - .35), xs.map(function (x, k) {
        return k === 3 ? [F.arc(x - 1.2, x + 1.2, 0, 3.3, .85, 10), { verre: "noir", p: 1.2, tour: .22, tourMat: "pierreG", tableau: "pierreG" }]
          : [F.arc(x - 1.25, x + 1.25, .95, 3.2, .62, 8), { c: 6, r: 4, p: .35, bois: "cadre", tour: .2, tourMat: "pierreG", tableau: "pierreG" }];
      }));
      for (i = 0; i <= 7; i++) { var x = i === 0 ? -L + .35 : i === 7 ? -.35 : (xs[i - 1] + xs[i]) / 2; b.boite("pierreG", x - .34, x + .34, 0, .85, 0, .34, true); b.boite("moellon", x - .26, x + .26, .85, YB - .6, 0, .2, true); b.boite("pierreG", x - .34, x + .34, YB - .62, YB - .38, 0, .3, true); }
      b.boite("pierreG", -L - .2, .2, YB - .38, YB - .2, -.1, .3); b.boite("pierreG", -L - .35, .35, YB - .2, YB, -ZT, .48);
      rampe(b, [[-L - .2, .3], [.2, .3]], YB, .95);
      b.place(xs[3], YB + .95, .3, 0, function () { b.boite("pierreG", -.9, .9, -.95, .25, -.35, .35); b.boite("blanc", -.5, .5, .25, .6, -.3, .3); buste(b, 0, .6, 0); });
      b.quad("ens:MUSÉE|#4a4335|#d8c27a", [xs[3] - .9, YB - .3, .52], [xs[3] + .9, YB - .3, .52], [xs[3] + .9, YB - .02, .52], [xs[3] - .9, YB - .02, .52], [[0, 0], [1, 0], [1, 1], [0, 1]]);
    });
    b.pan([0, ZT], [0, 0], function (w) { b.mur("moellon", F.rect(-w, w, 0, YB), [], 0); b.relief("pierreG", F.arc(-w + .5, w - .5, .6, 3.1, .5, 8), 0, .08); });
    b.pan([-L, 0], [-L, ZT], function (w) { b.mur("moellon", F.rect(-w, w, 0, YB), [], 0); });
    rampe(b, [[.2, ZT + .2], [.2, .2]], YB, .95); rampe(b, [[-L - .2, .2], [-L - .2, ZT + .2]], YB, .95);
    /* le comble à la Mansart, ses lucarnes, et la grande verrière du musée */
    var yb = Y1 + 2.1, yf = Y1 + 4.3, r = .75, x0 = -L - .3, x1 = -B, zm = -prof / 2;
    b.quad("ardoise", [x0, Y1 + .1, .3], [x1, Y1 + .1, .3], [x1, yb, -r], [x0 + r, yb, -r]);
    b.quad("ardoise", [x0, Y1 + .1, -prof - .3], [x0, Y1 + .1, .3], [x0 + r, yb, -r], [x0 + r, yb, -prof + r]);
    b.quad("ardoise", [x1, Y1 + .1, -prof - .3], [x0, Y1 + .1, -prof - .3], [x0 + r, yb, -prof + r], [x1, yb, -prof + r]);
    b.quad("ardoise", [x0 + r, yb, -r], [x1, yb, -r], [x1, yf, zm], [x0 + 5.2, yf, zm]);
    b.quad("ardoise", [x1, yb, -prof + r], [x0 + r, yb, -prof + r], [x0 + 5.2, yf, zm], [x1, yf, zm]);
    b.tri("ardoise", [x0 + r, yb, -prof + r], [x0 + r, yb, -r], [x0 + 5.2, yf, zm]);
    function zt(y) { return -r - (y - yb) / (yf - yb) * (-r - zm); }
    b.quad("verriere", [x0 + 6, yb + .7, zt(yb + .7) + .12], [x1 - 2.4, yb + .7, zt(yb + .7) + .12], [x1 - 2.4, yf - .12, zt(yf - .12) + .12], [x0 + 6, yf - .12, zt(yf - .12) + .12]);
    for (i = 0; i <= 18; i++) { var xv = x0 + 6 + i * (x1 - 2.4 - x0 - 6) / 18; b.quad("zinc", [xv - .04, yb + .7, zt(yb + .7) + .15], [xv + .04, yb + .7, zt(yb + .7) + .15], [xv + .04, yf - .1, zt(yf - .1) + .15], [xv - .04, yf - .1, zt(yf - .1) + .15]); }
    xs.slice(0, 5).forEach(function (x) {
      b.place(x, 0, .1, 0, function () {
        b.facade("pierreG", F.arc(-.85, .85, Y1 + .1, yb + .1, .55, 8), [[F.arc(-.5, .5, Y1 + .4, yb - .25, .32, 6), { c: 2, r: 2, p: .12, bois: "cadre", tableau: "pierreG" }]]);
        b.tranche("ardoise", F.arc(-.95, .95, Y1 + .1, yb + .2, .58, 8), -1.1, .12);
      });
    });
    b.boite("brique", x0 + 1, x0 + 2.1, yb - .5, yf + 1.5, -prof + 1.2, -prof + 2.4); mitres(b, x0 + 1.55, yf + 1.5, -prof + 1.8, 2);
    /* l'ange à la trompette, au bout du faîte */
    b.place(x0 + 5.2, yf, zm, 0, function () { b.cyl("zinc", 0, 0, .22, .08, 0, .7, 8); b.cyl("zinc", 0, 0, .13, .1, .7, 1.45, 8); b.boite("zinc", -.45, .1, 1.1, 1.35, -.05, .05); b.boite("zinc", 0, .75, 1.38, 1.46, -.04, .04); });
  }
  function etages(w, n, ys, l) {
    var f = []; ys.forEach(function (y) { for (var i = 0; i < n; i++) { var x = -w + (i + .5) * 2 * w / n; f.push([F.arc(x - l, x + l, y[0], y[1], .3, 5), { c: 2, r: 3, p: .22, bois: "cadre", appui: true }]); } }); return f;
  }
  function buste(b, x, y, z) { b.place(x, y, z, 0, function () { b.cyl("blanc", 0, 0, .14, .36, 0, .42, 8); b.cyl("blanc", 0, 0, .36, .1, .42, .66, 8); b.cyl("blanc", 0, 0, .12, .19, .62, .82, 8); b.cyl("blanc", 0, 0, .19, .07, .82, 1.06, 8); }); }
  /* balustrade à petits balustres */
  function rampe(b, pts, y, ht) {
    for (var i = 0; i < pts.length - 1; i++) b.pan(pts[i], pts[i + 1], function (w) {
      b.boite("pierreG", -w, w, y, y + .16, -.14, .14); b.boite("pierreG", -w, w, y + ht - .14, y + ht, -.17, .17);
      var n = Math.round(2 * w / .36), k, m = Math.max(1, Math.round(2 * w / 4));
      for (k = 0; k < n; k++) b.cyl("pierreG", -w + (k + .5) * 2 * w / n, 0, .05, .085, y + .16, y + ht - .14, 5);
      for (k = 0; k <= m; k++) { var x = -w + k * 2 * w / m; b.boite("pierreG", x - .2, x + .2, y, y + ht + .03, -.19, .19); }
    });
  }

  /* --------------------------------------------- Le beffroi, gothique flamand */
  function niche(b, x, y0, y1, z) { /* un socle en bas, un dais sculpté en haut */
    z = z || 0; b.cyl("pierreG", x, z + .12, .05, .3, y0, y0 + .5, 6); b.boite("pierreG", x - .32, x + .32, y0 + .5, y0 + .62, z, z + .42, true);
    b.cyl("pierreG", x, z + .14, .1, .3, y1 - 1.9, y1 - 1.5, 6); b.cyl("pierreG", x, z + .14, .3, .27, y1 - 1.5, y1 - 1.15, 6); b.cyl("pierreG", x, z + .14, .2, .17, y1 - 1.15, y1 - .7, 6); b.cyl("pierreG", x, z + .12, .17, .02, y1 - .7, y1, 6);
    b.boite("pierreG", x - .06, x + .06, y0 + .6, y1 - 1.5, z, z + .1, true);
  }
  function anneau(b, x, y, r, e, z) { b.mur("pierreG", F.octo(x, y, r, r), [F.octo(x, y, r - e, r - e)], z); }
  /* une haute baie à meneaux ; « haut » : hauteur du réseau de pierre */
  function baie(x, l, y0, y1, r, haut) { return { c: F.rect(x - l, x + l, y0, y1), o: { c: 2, r: r, p: .4, e: .08, bois: "pierreG", tableau: "pierreG", tour: .12, tourMat: "pierreG" }, x: x, l: l, y1: y1, haut: haut }; }
  function poseBaies(b, mat, contour, liste) {
    b.facade(mat, contour, liste.map(function (q) { return [q.c, q.o]; }));
    liste.forEach(function (q) {
      if (!q.haut) return; var z = -.3, y = q.y1 - q.l;
      if (q.haut === 2) { anneau(b, q.x, y, q.l, .09, z); for (var k = 0; k < 6; k++) { var a = k * PI / 3; b.latte("pierreG", [q.x, y], [q.x + q.l * Math.cos(a), y + q.l * Math.sin(a)], .07, z - .02, z + .02); } anneau(b, q.x, y, q.l * .5, .07, z); }
      else [-1, 1].forEach(function (s) { anneau(b, q.x + s * q.l / 2, q.y1 - q.l / 2, q.l / 2, .07, z); });
      b.latte("pierreG", [q.x - q.l, y - q.l - .1], [q.x - q.l / 2, y - .55], .08, z, z + .03); b.latte("pierreG", [q.x - q.l / 2, y - .55], [q.x, y - q.l - .1], .08, z, z + .03);
      b.latte("pierreG", [q.x, y - q.l - .1], [q.x + q.l / 2, y - .55], .08, z, z + .03); b.latte("pierreG", [q.x + q.l / 2, y - .55], [q.x + q.l, y - q.l - .1], .08, z, z + .03);
    });
  }
  function horloge(b, y, r) {
    var n = 28, i, u = function (a) { return [[.5 + .5 * Math.sin(a), .5 + .5 * Math.cos(a)], [r * Math.sin(a), y + r * Math.cos(a), .14]]; };
    for (i = 0; i < n; i++) { var p = u(2 * PI * i / n), q = u(2 * PI * (i + 1) / n); b.tri("horloge", [0, y, .14], q[1], p[1], [[.5, .5], q[0], p[0]]); b.quad("pierreG", p[1], q[1], [q[1][0] * 1.14, y + (q[1][1] - y) * 1.14, .05], [p[1][0] * 1.14, y + (p[1][1] - y) * 1.14, .05]); }
  }
  function octogone(r) { var p = []; for (var i = 0; i < 8; i++) { var a = PI / 8 + i * PI / 4; p.push([r * Math.sin(a), r * Math.cos(a)]); } return p; }
  /* chaque face d'un étage à huit pans ; fn(demi-largeur, numéro) */
  function pans(b, r, fn) { var p = octogone(r); for (var i = 0; i < 8; i++) b.pan(p[(i + 7) % 8], p[i], function (w) { fn(w, i); }); }
  function pinacle(b, x, z, y0, y1, e) { b.cyl("pierreG", x, z, e, e * .8, y0, y1 - .75, 6); b.cyl("pierreG", x, z, e * .8, e * 1.7, y1 - .75, y1 - .5, 6); b.cyl("pierreG", x, z, e * 1.7, e * .7, y1 - .5, y1 - .3, 6); b.cyl("pierreG", x, z, e * .9, .02, y1 - .3, y1, 6); }

  function beffroi(b) {
    var cx = -B / 2, cz = -D / 2;
    /* côté rue Royale : du gothique du sol au sommet */
    b.pan([0, 0], [0, -D], function (w) {
      var g = w * .46;
      poseBaies(b, "pierreG", F.rect(-w, w, 0, Y1 - 1), [baie(-g, .62, 1.9, 5.75, 4, 0), baie(g, .62, 1.9, 5.75, 4, 0), baie(-g, .62, 6.25, 10.7, 4, 1), baie(g, .62, 6.25, 10.7, 4, 1)]);
      b.boite("pierreG", -w - .1, w + .1, 5.85, 6.1, 0, .22, true); b.boite("pierreG", -w - .1, w + .1, 0, 1, 0, .16, true);
      [-w * .86, 0, w * .86].forEach(function (x) { niche(b, x, 6.2, 10.4); b.cyl("pierreG", x, .1, .05, .26, 5.3, 5.85, 6); });
      [-g, g].forEach(function (x) { b.boite("affiches", x - 1, x + 1, .25, 1.75, 0, .2, true); });
      b.boite("pierreG", -w - .3, w + .3, Y1 - 1.05, Y1 - .75, -.3, .55);
    });
    b.balustrade([[.45, .3], [.45, -D - .3]], Y1 - .75, .85, "pierreG", .5);
    /* au sud et à l'est, des murs simples jusqu'aux toits voisins */
    b.pan([0, -D], [-B, -D], function (w) { b.mur("pierreG", F.rect(-w, w, 0, Y1), [], 0); });
    /* les deux grands étages : mêmes baies sur les quatre côtés */
    b.place(cx, 0, cz, 0, function () {
      for (var i = 0; i < 4; i++) b.place(0, 0, 0, i * PI / 2, function () {
        var w = (i % 2 ? D : B) / 2, e = (i % 2 ? B : D) / 2, g = w * .4;
        b.place(0, 0, e, 0, function () {
          poseBaies(b, "pierreG", F.rect(-w, w, Y1 - .6, Y2), [baie(-g, .58, Y1 + .55, Y2 - .45, 3, 1), baie(g, .58, Y1 + .55, Y2 - .45, 3, 1)]);
          poseBaies(b, "pierreG", F.rect(-w, w, Y2, Y3), [baie(-g, .58, Y2 + .3, Y3 - 1.3, 3, 2), baie(g, .58, Y2 + .3, Y3 - 1.3, 3, 2)]);
          [-w * .8, 0, w * .8].forEach(function (x) { niche(b, x, Y1 + .25, Y2 - .1); }); [-w * .8, w * .8].forEach(function (x) { niche(b, x, Y2 + 1.4, Y3 - .7); });
          b.boite("pierreG", -w - .22, w + .22, Y2 - .1, Y2 + .12, 0, .24, true); b.boite("pierreG", -w - .25, w + .25, Y3 - .45, Y3 - .2, 0, .25, true); b.boite("pierreG", -w - .42, w + .42, Y3 - .2, Y3 + .05, -.3, .45);
          if (i < 2) horloge(b, Y2 + 1.45, .68);
          if (i === 0) { b.boite("bois", -.42, .42, Y2 + 2.3, Y2 + 2.45, 0, .5, true); b.boite("noir", -.34, .34, Y2 + 2.45, Y2 + 3.1, 0, .35, true); b.cyl("bois", 0, .2, .55, .04, Y2 + 3.1, Y2 + 3.55, 6); }
        });
        /* les dais d'angle, en biais */
        b.place(w, 0, e, PI / 4, function () { niche(b, 0, Y1 + .25, Y2 - .1, -.1); niche(b, 0, Y2 + .3, Y3 - .7, -.1); });
      });
      b.quad("zinc", [-B / 2, Y3, D / 2], [B / 2, Y3, D / 2], [B / 2, Y3, -D / 2], [-B / 2, Y3, -D / 2]);
      /* la couronne : trois étages à huit pans, de plus en plus étroits */
      pans(b, 3.75, function (w) { b.mur("pierreG", F.rect(-w, w, Y3, 24.9), [], 0); [-.62, 0, .62].forEach(function (q) { b.mur("pierreO", F.arc(q * w - w * .25, q * w + w * .25, Y3 + .5, 24.6, .25, 5), [], .03); }); b.boite("pierreG", -w, w, 24.75, 24.95, 0, .2, true); });
      b.cyl("zinc", 0, 0, 3.9, 2.75, 24.95, 25.6, 8, PI / 8, PI * 2 + PI / 8, true);
      etageAjoure(2.7, 25.6, 28.3); b.cyl("zinc", 0, 0, 3, 2.2, 28.3, 29.3, 8, PI / 8, PI * 2 + PI / 8, true);
      etageAjoure(2.15, 29.3, 32.4); b.boite("pierreG", -1.9, 1.9, 32.35, 32.5, -1.9, 1.9);
      pans(b, 2.35, function (w) { b.boite("pierreG", -w, w, 32.4, 32.62, -.12, .12); b.boite("pierreG", -w, w, 33.6, 33.8, -.12, .12); for (var k = 0; k < 4; k++) { var x = -w + (k + .5) * w / 2; b.boite("pierreG", x - .05, x + .05, 32.6, 33.6, -.05, .05); b.latte("pierreG", [x - w / 4, 32.65], [x + w / 4, 33.1], .07, -.04, .04); } });
      octogone(3.75).forEach(function (p, i) { var q = octogone(2.85)[i]; pinacle(b, p[0], p[1], 24.9, 29.2, .2); arcB(p, q, 27, 27.5); });
      octogone(2.85).forEach(function (p, i) { var q = octogone(2.25)[i]; pinacle(b, p[0], p[1], 28, 32.1, .18); arcB(p, q, 30.4, 31); });
      octogone(2.35).forEach(function (p) { pinacle(b, p[0], p[1], 32.3, 34.9, .15); });
      /* la lanterne, le bulbe de plomb, la boule et la girouette */
      pans(b, 1.25, function (w) { b.mur("pierreG", F.rect(-w, w, 32.5, 35.1), [F.arc(-w * .6, w * .6, 33, 34.7, .3, 5)], 0); });
      b.disque("zinc", 0, 0, 0, 1.5, 35.1, 8, PI / 8, PI * 2 + PI / 8);
      b.tour("zinc", 0, 35.1, 0, [[1.5, 0], [1.48, .45], [1.2, .95], [.75, 1.35], [.38, 1.75], [.2, 2.3], [.1, 2.9], [.09, 3]], 16);
      b.tour("zinc", 0, 38, 0, [[.05, 0], [.3, .16], [.34, .34], [.3, .5], [.06, .7], [.05, 4.3]], 10); b.boite("zinc", -.03, .75, 41.5, 41.95, -.02, .02); b.boite("zinc", -.45, .45, 40, 40.06, -.03, .03);
    });
    function etageAjoure(r, y0, y1) {
      pans(b, r, function (w) { var m = .08; b.mur("pierreG", F.rect(-w, w, y0, y1), [F.arc(-w * .74, -m, y0 + .35, y1 - .45, .3, 5), F.arc(m, w * .74, y0 + .35, y1 - .45, .3, 5)], 0); b.mur("pierreG", F.rect(-w, w, y0, y1), [F.arc(-w * .74, -m, y0 + .35, y1 - .45, .3, 5), F.arc(m, w * .74, y0 + .35, y1 - .45, .3, 5)], -.25); b.boite("pierreG", -w * .74, w * .74, (y0 + y1) / 2 - .06, (y0 + y1) / 2 + .06, -.18, -.06); b.boite("pierreG", -w, w, y1 - .2, y1, 0, .18, true); });
      octogone(r).forEach(function (p) { b.cyl("pierreG", p[0], p[1], .16, .14, y0, y1, 6); });
      b.cyl("bois", 0, 0, .3, .3, y0, y1, 6);
    }
    function arcB(p, q, y0, y1) { var s = Math.atan2(p[0] - q[0], p[1] - q[1]), d = Math.hypot(p[0] - q[0], p[1] - q[1]); b.place(q[0], 0, q[1], s, function () { b.quad("pierreG", [0, y1, 0], [0, y1 + .18, 0], [0, y0 + .18, d], [0, y0, d]); b.quad("pierreG", [-.09, y1 + .18, 0], [.09, y1 + .18, 0], [.09, y0 + .18, d], [-.09, y0 + .18, d]); }); }
    /* la haute cheminée de brique posée derrière la couronne */
    b.boite("brique", -1.9, -1, Y3, 27.2, -D + .2, -D + 1.1); mitres(b, -1.45, 27.2, -D + .65, 1);
  }

  /* ----------------------------------------------------- La tour du Guet */
  function tourDuGuet(b) {
    b.place(GX, 0, GZ, 0, function () {
      var s = 3.7, t = 4.5, i;
      for (i = 0; i < 4; i++) b.place(0, 0, 0, i * PI / 2, function () {
        b.quad("guet", [-t, 0, t], [t, 0, t], [s, G1, s], [-s, G1, s]);
        /* deux contreforts par face, qui s'amincissent en montant */
        [-1, 1].forEach(function (k) { var x = k * 3.1; b.quad("guet", [x - .6, 0, 5.5], [x + .6, 0, 5.5], [x + .5, 19.6, s + .06], [x - .5, 19.6, s + .06]); b.quad("guet", [x + .6, 0, 5.5], [x + .6, 0, t], [x + .5, 19.6, s], [x + .5, 19.6, s + .06]); b.quad("guet", [x - .6, 0, t], [x - .6, 0, 5.5], [x - .5, 19.6, s + .06], [x - .5, 19.6, s]); });
        b.place(0, 0, s + .12, 0, function () { b.facade("guet", F.rect(-.95, .95, 17.1, 19.4), [[F.rect(-.5, .5, 17.5, 19), { c: 2, r: 3, p: .2, bois: "cadre", tour: .2, tourMat: "pierreG", tableau: "pierreG" }]]); b.tranche("guet", F.rect(-.95, .95, 17.1, 19.4), -.6, 0); });
        b.boite("pierreG", -s - .25, s + .25, G1 - .5, G1 - .2, s - .2, s + .25); b.boite("pierreG", -s - .5, s + .5, G1 - .2, G1 + .05, s - .5, s + .55);
      });
      b.quad("dalle", [-s, G1 + .05, s], [s, G1 + .05, s], [s, G1 + .05, -s], [-s, G1 + .05, -s]);
      grille(b, [[-s - .3, s + .3], [s + .3, s + .3], [s + .3, -s - .3], [-s - .3, -s - .3], [-s - .3, s + .3]], G1 + .05, 1.15);
      /* le fût à huit pans */
      var et = [[3.2, 3.02, G1, 26.4], [2.98, 2.82, 26.4, 30.9], [2.8, 2.68, 30.9, G2 - .5]];
      et.forEach(function (e, n) {
        b.cyl("guet", 0, 0, e[0], e[1], e[2], e[3], 8, PI / 8, PI * 2 + PI / 8, true); b.cyl("pierreG", 0, 0, e[1] + .12, e[1] + .12, e[3] - .1, e[3] + .1, 8, PI / 8, PI * 2 + PI / 8, true);
        octogone(1).forEach(function (p, k) { b.place(0, 0, 0, PI / 8 + k * PI / 4, function () { if (n < 2 || k % 2) b.boite(k % 2 ? "pierreG" : "guet", -.34, .34, e[2], e[3] - .3, e[1] - .4, e[0] + .1); }); });
        for (var k = 0; k < 4; k++) b.place(0, 0, 0, k * PI / 2, function () {
          var z = e[1] * Math.cos(PI / 8) + .16;
          b.place(0, 0, z, 0, function () {
            if (n === 1) { b.facade("pierreG", F.rect(-.75, .75, 28.4, 30.7), [[F.arc(-.55, -.06, 28.7, 30.4, .25, 5), { c: 1, r: 3, p: .15, bois: "cadre", tableau: "pierreG" }], [F.arc(.06, .55, 28.7, 30.4, .25, 5), { c: 1, r: 3, p: .15, bois: "cadre", tableau: "pierreG" }]]); b.tranche("pierreG", F.rect(-.75, .75, 28.4, 30.7), -.5, 0); }
            else { var y = n ? 32.4 : 23.6; b.facade("pierreG", F.rect(-.5, .5, y - .2, y + 1.1), [[F.rect(-.3, .3, y, y + .9), { c: 1, r: 2, p: .12, bois: "cadre", tableau: "pierreG" }]]); b.tranche("pierreG", F.rect(-.5, .5, y - .2, y + 1.1), -.5, 0); }
          });
        });
      });
      b.cyl("pierreG", 0, 0, 2.75, 3, G2 - .5, G2, 8, PI / 8, PI * 2 + PI / 8, true); b.disque("dalle", 0, 0, 0, 3, G2, 8, PI / 8, PI * 2 + PI / 8);
      var o = octogone(2.85); grille(b, o.concat([o[0]]).reverse(), G2, 1.05);
      /* la lanterne de l'ancien phare, sous son chapeau de cuivre vert */
      b.cyl("guet", 0, 0, 1.75, 1.75, G2, G2 + .8, 12, 0, PI * 2, true); b.cyl("vitreG", 0, 0, 1.7, 1.7, G2 + .8, 38.2, 12, 0, PI * 2, true);
      for (i = 0; i < 12; i++) b.cyl("fer", 1.72 * Math.sin(i * PI / 6), 1.72 * Math.cos(i * PI / 6), .05, .05, G2 + .8, 38.2, 4);
      b.cyl("fer", 0, 0, 1.74, 1.74, 36.9, 37, 12); b.cyl("cuivre", 0, 0, 2.05, 2.05, 38.1, 38.3, 16); b.cyl("cuivre", 0, 0, 2.05, .35, 38.3, 39.3, 16); b.cyl("cuivre", 0, 0, .35, .4, 39.3, 39.55, 10); b.disque("cuivre", 0, 0, 0, .4, 39.55, 10);
    });
  }
  function grille(b, pts, y, ht) {
    for (var i = 0; i < pts.length - 1; i++) b.pan(pts[i], pts[i + 1], function (w) {
      b.boite("fer", -w, w, y + ht - .05, y + ht, -.03, .03); b.boite("fer", -w, w, y + .1, y + .14, -.02, .02); b.boite("fer", -w - .04, -w + .04, y, y + ht + .2, -.04, .04);
      for (var n = Math.max(2, Math.round(2 * w / .9)), k = 0; k < n; k++) { var a = -w + k * 2 * w / n, c = a + 2 * w / n; b.latte("fer", [a, y + .1], [c, y + ht], .035, -.01, .01); b.latte("fer", [a, y + ht], [c, y + .1], .035, -.01, .01); }
    });
  }

  /* ------------------------------------------------------------ Les maisons */
  function mitres(b, x, y, z, n) { for (var i = 0; i < n; i++) { var u = x + (i - (n - 1) / 2) * .38, t = .55 + .3 * ((i * 7) % 3) / 2; b.cyl("mitre", u, z, .13, .1, y, y + t, 7); } }
  function cheminee(b, x, y0, y1, z, l) { b.boite("brique", x - .32, x + .32, y0, y1, z - l / 2, z + l / 2); b.boite("brique", x - .38, x + .38, y1 - .25, y1, z - l / 2 - .06, z + l / 2 + .06); b.place(x, 0, z, PI / 2, function () { mitres(b, 0, y1, 0, Math.max(1, Math.round(l / .45))); }); }
  /* Une maison sur la place. Origine : milieu de la façade, au sol.
     o.n travées, o.e étages, o.y hauteur du toit, o.mur, o.toit, o.ens enseignes */
  function maison(b, w, o) {
    var l = w / 2, n = o.n || Math.max(2, Math.round(w / 2.4)), e = o.e || 2, y = o.y || 9.5, d = o.d || 9, r0 = o.rez || 3.3, pas = (y - r0 - .25) / e, f = [], i, k, mur = o.mur || "cr1", hr = o.hr || 3.6, toit = o.toit || "panne";
    for (k = 0; k < e; k++) for (i = 0; i < n; i++) {
      var x = -l + (i + .5) * w / n, y0 = r0 + k * pas + pas * (k === 0 && o.grand ? .12 : .24), y1 = r0 + (k + 1) * pas - pas * .14, q = Math.min(.55, w / n * .27), op = { c: 2, r: 3, p: .18, bois: "cadre", appui: true, tour: o.cadre ? .16 : 0, tourMat: o.cadre };
      f.push([o.arc ? F.arc(x - q, x + q, y0, y1, .16, 4) : F.rect(x - q, x + q, y0, y1), op]);
      if (o.volets) [-1, 1].forEach(function (s) { b.boite(o.volets, x + s * (q + .26) - .24, x + s * (q + .26) + .24, y0, y1, 0, .06, true); });
    }
    (o.arcades || []).forEach(function (q) { f.push([F.arc(q - 1.05, q + 1.05, 0, 2.9, 1.05, 10), { verre: "noir", p: .7 }]); });
    b.facade(mur, F.rect(-l, l, 0, y), f);
    if (!o.nu) b.quad(o.flanc || "brique", [l, 0, 0], [l, 0, -d], [l, y, -d], [l, y, 0]), b.quad(o.flanc || "brique", [-l, 0, -d], [-l, 0, 0], [-l, y, 0], [-l, y, -d]);
    b.quad("brique", [l, 0, -d], [-l, 0, -d], [-l, y, -d], [l, y, -d]);
    b.boite(o.cadre || "blanc", -l, l, r0 - .1, r0 + .08, 0, .1, true);
    for (k = 1; k < e; k++) if (o.bandeaux !== false) b.boite(o.cadre || mur, -l, l, r0 + k * pas - .06, r0 + k * pas + .06, 0, .06, true);
    b.boite(o.cadre || "blanc", -l, l, y - .22, y, 0, .28, true);
    /* le toit */
    if (o.parapet) { b.boite(mur, -l, l, y, y + .25, -.3, .12); rampe(b, [[-l + .1, -.05], [l - .1, -.05]], y + .25, .7); }
    if (o.pignon) { /* pignon sur rue */
      b.tri(mur, [-l, y, 0], [l, y, 0], [0, y + hr, 0]);
      b.quad(toit, [l + .15, y - .1, .2], [l + .15, y - .1, -d], [0, y + hr + .05, -d], [0, y + hr + .05, .2]); b.quad(toit, [-l - .15, y - .1, -d], [-l - .15, y - .1, .2], [0, y + hr + .05, .2], [0, y + hr + .05, -d]);
    } else {
      var zf = .32, zr = -d / 2, c = o.croupe || 0, pente = (hr) / (zf - zr), fx = function (v) { return zf - (v - y) / pente; };
      b.quad(toit, [-l, y, zf], [l, y, zf], [l - (c === 1 || c === 2 ? d / 2 : 0), y + hr, zr], [-l + (c === -1 || c === 2 ? d / 2 : 0), y + hr, zr]);
      b.quad(toit, [l, y, -d], [-l, y, -d], [-l + (c === -1 || c === 2 ? d / 2 : 0), y + hr, zr], [l - (c === 1 || c === 2 ? d / 2 : 0), y + hr, zr]);
      if (c === 1 || c === 2) b.tri(toit, [l, y, zf], [l, y, -d], [l - d / 2, y + hr, zr]); else b.tri("brique", [l, y, 0], [l, y, -d], [l, y + hr, zr]);
      if (c === -1 || c === 2) b.tri(toit, [-l, y, -d], [-l, y, zf], [-l + d / 2, y + hr, zr]); else b.tri("brique", [-l, y, -d], [-l, y, 0], [-l, y + hr, zr]);
      (o.lucarnes || []).forEach(function (x) { lucarne(b, x, y + .25, fx, toit); });
    }
    (o.chem || [l - .35]).forEach(function (x) { cheminee(b, x, y, y + hr + 1.5, -d / 2 + (o.pignon ? 1.5 : .2), o.gros || 1.5); });
    /* la boutique */
    if (o.bout) {
      var a = o.bout.a === undefined ? -l + .15 : o.bout.a, z = o.bout.b === undefined ? l - .15 : o.bout.b, m = o.bout.m || "boisV", nb = Math.max(2, Math.round((z - a) / 1.5)), p = Math.floor(nb / 2);
      b.boite(m, a, z, 2.72, r0 - .1, 0, .22, true); b.boite(m, a - .05, z + .05, r0 - .12, r0, 0, .38, true);
      for (i = 0; i < nb; i++) { var u = a + i * (z - a) / nb, v = u + (z - a) / nb; b.boite(m, u, u + .13, 0, 2.72, 0, .17, true); if (i !== p) b.boite(m, u, v, 0, .55, 0, .13, true); b.quad(i === p ? "porteV" : "vitrine", [u + .1, i === p ? 0 : .55, .08], [v, i === p ? 0 : .55, .08], [v, 2.72, .08], [u + .1, 2.72, .08], [[0, 0], [1, 0], [1, 1], [0, 1]]); }
      b.boite(m, z - .13, z, 0, 2.72, 0, .17, true);
      if (o.bout.t) enseigne(b, o.bout.t, a + .2, z - .2, 2.76, r0 - .14, .24);
      if (o.bout.store) b.quad(o.bout.store, [a, 2.3, 1.7], [z, 2.3, 1.7], [z, 2.95, .25], [a, 2.95, .25]), b.quad(o.bout.store, [a, 2.05, 1.7], [z, 2.05, 1.7], [z, 2.3, 1.7], [a, 2.3, 1.7]);
    }
    (o.ens || []).forEach(function (t) { enseigne(b, t[0], t[1], t[2], t[3], t[4], .1); });
  }
  function enseigne(b, t, x0, x1, y0, y1, z) { b.quad("ens:" + t + "|" + ((x1 - x0) / (y1 - y0)).toFixed(1), [x0, y0, z], [x1, y0, z], [x1, y1, z], [x0, y1, z], [[0, 0], [1, 0], [1, 1], [0, 1]]); }
  function lucarne(b, x, y, zf, toit) {
    b.place(x, 0, 0, 0, function () {
      var z = zf(y) + .05, l = .55, yh = y + 1.05;
      b.place(0, 0, z, 0, function () { b.facade("cadre", F.rect(-l, l, y, yh), [[F.rect(-l + .1, l - .1, y + .1, yh - .08), { c: 2, r: 2, p: .06, bois: "cadre" }]]); });
      [1, -1].forEach(function (s) { b.tri("zinc", [s * l, y, z], [s * l, yh, z], [s * l, yh, zf(yh)]); b.quad(toit, [0, yh + .42, z + .15], [s * (l + .15), yh - .05, z + .15], [s * (l + .15), yh - .05, zf(yh)], [0, yh + .42, zf(yh + .42)]); });
      b.tri("cadre", [-l, yh, z], [l, yh, z], [0, yh + .4, z]);
    });
  }
  /* Une suite de maisons le long d'une ligne, de gauche à droite vue de la rue. */
  function rangee(b, p, q, liste) {
    var dx = q[0] - p[0], dz = q[1] - p[1], L = Math.hypot(dx, dz), t = 0; dx /= L; dz /= L;
    liste.forEach(function (o) { var a = [p[0] + dx * t, p[1] + dz * t], c = [p[0] + dx * (t + o.w), p[1] + dz * (t + o.w)]; t += o.w; b.pan(a, c, function () { if (o.rue) FAC.maison(b, o.w / 2, FAC.hasardeuse(o.w, o.rue)); else if (o.detail) FAC.maison(b, o.w / 2, o); else maison(b, o.w, o); }); });
  }
  function banale(w) { return { w: w, rue: 1 }; } /* une maison inventée, dans le goût de ses voisines */
  function remplir(b, p, q, debut) { var L = Math.hypot(q[0] - p[0], q[1] - p[1]), l = debut || [], t = l.reduce(function (s, o) { return s + o.w; }, 0), reste = L - t, n = Math.max(0, Math.round(reste / 7.2)); for (var i = 0; i < n; i++) l.push(banale(reste / n)); rangee(b, p, q, l); }

  /* Les maisons que les photos montrent, puis celles qu'on devine. */
  function maisonsDeLaPlace(b) {
    var c = COIN, e = c[0], z = c[1], s = [Math.cos(BIAIS), -Math.sin(BIAIS)];
    /* au sud, à gauche de l'hôtel de ville : en partant de l'est */
    var sud = [
      { w: 8.6, n: 3, e: 3, y: 11.2, mur: "cr4", cadre: "blanc", parapet: true, toit: "panne", hr: 3, chem: [4], rez: 2.9, bout: { m: "boisB", t: "RESTAURANT|#3c3a36|#e9e0c8", store: 0 }, ens: [["RESTAURANT|#4a4641|#efe8d6", -4, 4, 8.15, 8.65], ["RESTAURANT DAVOUST|#4a4641|#efe8d6", -4, 4, 5.4, 5.9]] },
      { w: 6.4, n: 3, e: 3, y: 10.6, mur: "cr6", cadre: "cr3", toit: "panne", hr: 3.2, arc: true, chem: [2.9], lucarnes: [0], rez: 2.9, bout: { m: "boisN", t: "CAFÉ JULES|#2a2521|#efe6cf", store: "storeR" }, ens: [["AMICALE TAXIS|#ece5d2|#2a2622", -3, 3, 5.35, 5.9]] },
      { w: 16.4, n: 7, e: 2, y: 8.5, mur: "cr1", cadre: "cr3", toit: "panne", hr: 4.4, arc: true, bandeaux: true, lucarnes: [-5, -1.2, 3.6], chem: [-1.9, 7.8], gros: 1.8, rez: 3, arcades: [1.6, 4.2, 6.8], bout: { a: -8, b: -.2, m: "boisV", t: "COMPTOIR D’ALIMENTATION|#26302a|#e9dfbf" }, ens: [["LA RUCHE|#f0ead8|#2a2622", -7.4, -.6, 5.35, 6]] }];
    var t = sud.reduce(function (a, o) { return a + o.w; }, 0), x1 = e - 7;
    rangee(b, [x1 - t, z], [x1, z], sud);
    remplir(b, [-112, z + 1], [x1 - t, z], []);
    /* la maison d'angle, sous sa grande croupe de tuiles */
    var d = 6.6, y = 10.3, A = [e, z], A0 = [e - 7, z], A1 = [e + s[0] * d, z + s[1] * d], A2 = [e - 7 + s[0] * d, z + s[1] * d], faite = [e - 3.2, y + 5.2, z - d + .6];
    b.pan(A0, A, function (w) { angle(w, 3, "ÉPICERIE DE CHOIX|#2b2723|#efe6cf"); }); b.pan(A, A1, function (w) { angle(w, 3, "VINS & EAUX-DE-VIE|#2b2723|#efe6cf"); });
    function angle(w, n, t) {
      var f = [], k, i; for (k = 0; k < 2; k++) for (i = 0; i < n; i++) { var x = -w + (i + .5) * 2 * w / n; f.push([F.rect(x - .5, x + .5, 3.9 + k * 2.3, 5.55 + k * 2.3), { c: 2, r: 3, p: .18, bois: "cadre", appui: true }]); }
      for (i = 0; i < n; i++) { x = -w + (i + .5) * 2 * w / n; f.push([F.rect(x - .5, x + .5, 8.55, 9.8), { c: 2, r: 2, p: .18, bois: "cadre", appui: true }]); }
      b.facade("cr2", F.rect(-w, w, 0, y), f); [3.3, 5.85, 8.2].forEach(function (v) { b.boite("blanc", -w, w, v - .07, v + .07, 0, .1, true); }); b.boite("blanc", -w - .1, w + .1, y - .25, y, 0, .3, true);
      for (i = 0; i < 20; i++) [-1, 1].forEach(function (q) { if (i % 2) b.boite("blanc", q * (w - .35) - .33, q * (w - .35) + .33, 3.5 + i * .33, 3.8 + i * .33, 0, .05, true); });
      b.boite("boisN", -w + .5, w - .5, 2.72, 3.2, 0, .24, true); for (i = 0; i < 4; i++) { var u = -w + .5 + i * (2 * w - 1) / 4; b.boite("boisN", u, u + .14, 0, 2.72, 0, .16, true); b.quad("vitrine", [u + .1, .5, .07], [u + (2 * w - 1) / 4, .5, .07], [u + (2 * w - 1) / 4, 2.72, .07], [u + .1, 2.72, .07], [[0, 0], [1, 0], [1, 1], [0, 1]]); }
      b.boite("boisN", -w + .5, w - .5, 0, .5, 0, .12, true); enseigne(b, t, -w + .8, w - .8, 2.78, 3.14, .26);
    }
    b.tri("panne", [A0[0], y, A0[1] + .3], [A[0] + .3, y, A[1] + .3], faite); b.tri("panne", [A[0] + .3, y, A[1] + .3], [A1[0] + .3, y, A1[1]], faite); b.tri("panne", [A1[0] + .3, y, A1[1]], [A2[0], y, A2[1]], faite); b.tri("panne", [A2[0], y, A2[1]], [A0[0], y, A0[1] + .3], faite);
    b.quad("brique", [A2[0], 0, A2[1]], [A0[0], 0, A0[1]], [A0[0], y, A0[1]], [A2[0], y, A2[1]]); cheminee(b, A0[0] + .2, y - 1, y + 5.6, z - 5.4, 2.2); cheminee(b, A1[0] - 1.4, y, y + 4, A1[1] + 1.2, 1.2);
    /* la petite rue entre ces maisons et l'hôtel de ville */
    rangee(b, A1, [A1[0] + s[0] * 30, A1[1] + s[1] * 30], [
      { w: 7, n: 4, e: 3, y: 10.1, mur: "cr5", cadre: "cr3", toit: "panne", hr: 4.6, arc: true, lucarnes: [-1], chem: [-3.8, 3.8], gros: 2, rez: 2.9, volets: "voletG", d: 7 }, { w: 8, n: 4, e: 3, y: 9.9, mur: "pierreG", toit: "panne", hr: 3.8, arc: true, lucarnes: [1], rez: 2.9, d: 6.5 }]);
    /* à l'ouest, le long de la rue Royale */
    var o0 = [9.4, 4.2], o1 = [16.6, 58];
    remplir(b, o0, o1, [
      { w: 4.6, n: 2, e: 2, y: 8.6, mur: "cr2", cadre: "blanc", pignon: true, hr: 2.2, toit: "panne", chem: [2], bout: { m: "boisR", t: "FRITURE|#5c231c|#f0e2bd" }, ens: [["RESTAURANT|#d8ccb0|#5a3a28", -1.9, 1.9, 5.8, 6.2]] },
      { w: 9.4, n: 5, e: 2, y: 8.8, mur: "cr1", cadre: "blanc", toit: "panne", hr: 4.2, croupe: 2, lucarnes: [0], bout: { m: "boisN", t: "AU BON MARCHÉ|#26231f|#efe6cf", store: "storeE" }, ens: [["AU BON MARCHÉ|#26231f|#f3ecd9", -4.6, 4.6, 8.3, 8.95], ["BLANC   NOUVEAUTÉS   MODES|#26231f|#f3ecd9", -4.6, 4.6, 5.65, 6.15]] },
      { w: 6.2, n: 2, e: 2, y: 9, mur: "blanc", toit: "ardoise", hr: 4, croupe: 2, d: 6, lucarnes: [], cadre: "blanc", bout: { m: "boisV", t: "CAFÉ|#25332b|#efe6cf", store: "storeE" } },
      { w: 6.8, n: 2, e: 2, y: 9, mur: "cr6", toit: "panne", hr: 4.4, lucarnes: [0], cadre: "blanc", bout: { m: "boisR", t: "CAFÉ-BAR|#5a1f1b|#f0e2bd" }, ens: [["BAR CHANTECLER|#33302c|#efe6cf", -3.3, 3.3, 5.85, 6.35]] },
      { w: 6.6, n: 2, e: 2, y: 9.8, mur: "cr3", cadre: "blanc", toit: "ardoise", hr: 4.6, lucarnes: [-1.3, 1.3], bout: { m: "boisB", t: "AUTO-LOCATION|#22303c|#efe6cf" }, ens: [["AUTO-LOCATION|#3a3f42|#efe6cf", -3, 3, 6.2, 6.65]] },
      { w: 7.2, n: 3, e: 3, y: 10.8, mur: "brique", cadre: "pierreG", toit: "ardoise", hr: 4, lucarnes: [0], bout: { m: "boisN", t: "GRAND CAFÉ|#2b2622|#efdca8" } }]);
    b.pan([26.6, 9.8], [12.6, 5.6], function (w) { maison(b, 2 * w, { d: 6, n: 5, e: 2, y: 9, mur: "cr3", toit: "panne", bout: { m: "boisV" } }); });
    /* rue Royale, juste derrière le beffroi */
    remplir(b, [.9, -12.8], [1.3, -25], []);
    /* au nord et à l'est : façades inventées, faute de photo */
    remplir(b, [9, 75], [-38, 85], []);
    /* le coin de la rue de la Mer, d'après la carte LL 166 */
    rangee(b, [-38, 85], [-52, 88], [
      { detail: true, w: 7.2, y: 10.6, rez: 3.5, e: 2, n: 3, mur: "cr3", mou: "blanc", toit: "ardoise", chem: [1], chapeau: true, bout: { m: "boisN", t: "ÉPICERIE CENTRALE|#26231f|#efe6cf", store: "storeE" } },
      { detail: true, w: 7.1, y: 7.4, rez: 3.5, e: 1, n: 3, mur: "cr1", mou: "blanc", toit: "ardoise", hr: 4.4, lucarnes: [0], volets: "voletP2", chaines: true, chem: [1], bout: { m: "boisV", store: "storeR" } }]);
    remplir(b, [-62, 86.5], [-112, 98], [
      { detail: true, w: 8.2, y: 10.4, rez: 3.6, e: 2, n: 3, mur: "cr3", mou: "blanc", toit: "panne", hr: 4, lucarnes: [0], chaines: true, chem: [1, -1], gros: 1.1, bout: { m: "boisN", t: "RESTAURANT – CAFÉ BOULONNAIS|#26231f|#efe6cf" } },
      { detail: true, w: 5, y: 9.6, rez: 3.5, e: 2, n: 2, mur: "cr6", mou: "blanc", toit: "panne", balcons: [[0, 0, 1]], lucarnes: [], bout: { m: "boisR", t: "RESTAURANT|#5a1f1b|#f0e2bd" } }]);
    remplir(b, [-116, 90], [-119, 24], []);
  }

  var RAILS = [[4.2, -14], [0, -80], [-5, -159], [-15.6, -206], [-23.4, -232], [-33, -280], [-47, -325], [-59, -358], [-72, -420], [-84, -484]];

  /* --- Les rues alentour : des îlots relevés sur le plan ancien ----------- */
  function P(u, v) { return [-44 - (u - 584) * .713, -4 - (v - 382) * .713]; }
  var ILOTS = [
    [220, 203, 250, 197, 270, 268, 237, 273], [268, 187, 300, 185, 323, 265, 288, 270], [318, 180, 350, 172, 378, 258, 340, 264], [368, 168, 418, 157, 447, 276, 385, 262], [430, 153, 470, 145, 500, 268, 448, 270],
    [487, 150, 530, 135, 562, 246, 512, 259], [543, 133, 580, 127, 612, 234, 572, 244], [592, 125, 632, 122, 662, 222, 622, 231], [648, 118, 690, 112, 722, 202, 675, 220], [700, 112, 737, 105, 772, 192, 740, 200], [750, 103, 785, 98, 820, 172, 782, 187], [795, 97, 835, 93, 870, 155, 832, 172], [850, 92, 905, 88, 930, 130, 880, 152],
    [205, 297, 340, 290, 358, 378, 220, 390], [352, 287, 435, 297, 428, 361, 370, 364], [440, 298, 484, 302, 486, 361, 440, 361],
    [232, 420, 272, 412, 300, 490, 288, 545, 283, 630, 270, 632], [285, 408, 360, 395, 365, 430, 340, 540, 305, 540, 303, 480], [372, 392, 435, 390, 402, 490, 405, 540, 450, 720, 365, 735, 345, 560],
    [447, 386, 505, 384, 515, 600, 549, 698, 460, 722, 418, 540, 413, 490], [521, 412, 552, 412, 580, 610, 552, 618], [567, 412, 612, 408, 705, 655, 562, 695, 557, 635, 592, 625], [630, 406, 668, 404, 752, 642, 718, 652], [683, 403, 722, 401, 806, 632, 764, 642], [738, 400, 818, 398, 910, 605, 822, 628],
    [694, 236, 750, 220, 825, 375, 800, 380, 758, 382, 698, 384], [757, 218, 820, 202, 905, 360, 900, 402, 835, 380], [832, 195, 875, 180, 972, 385, 970, 440, 918, 405, 915, 350], [885, 175, 950, 160, 1010, 340, 965, 350],
    [575, 722, 880, 640, 893, 686, 582.2, 746.7], [385, 780, 545, 735, 546.6, 770, 497, 785, 495, 805, 390, 832], [272, 795, 355, 778, 365, 830, 285, 855]];
  /* conv : la règle qui change les points en mètres ; porche : le côté où
     s'ouvre l'hôtel de Guise ; petit : les maisons basses des pêcheurs */
  function ilot(b, l, conv, porche, petit) {
    var p = [], i, aire = 0; for (i = 0; i < l.length; i += 2) p.push((conv || P)(l[i], l[i + 1]));
    for (i = 0; i < p.length; i++) { var q = p[(i + 1) % p.length]; aire += p[i][0] * q[1] - q[0] * p[i][1]; } if (aire < 0) p.reverse();
    NORD.plat(b, "cour", p, [], .35); if (!petit) remises(b, p);
    for (i = 0; i < p.length; i++) cote(b, p[(i + 1) % p.length], p[i], porche, petit);
  }
  /* un côté d'îlot : les coins connus, leurs voisins, puis des maisons inventées */
  function cote(b, a, c, porche, petit) {
    var L = Math.hypot(a[0] - c[0], a[1] - c[1]), M = [(a[0] + c[0]) / 2, (a[1] + c[1]) / 2], g = NORD.coinPris(a, c), d = NORD.coinPris(c, a), s0 = g.l, s1 = L - d.l, O = NORD.ouest;
    function poser(s, t, fn) { b.pan([a[0] + (c[0] - a[0]) * s / L, a[1] + (c[1] - a[1]) * s / L], [a[0] + (c[0] - a[0]) * t / L, a[1] + (c[1] - a[1]) * t / L], fn); }
    /* le trottoir et sa bordure, tout le long */
    if (!petit) b.pan(a, c, function (w) { var t = passante(M[0], M[1]) === 2 ? 2 : 1.7; b.boite("dalle", -w - t * .7, w + t * .7, 0, .13, 0, t, true); b.boite("pierreO", -w - t * .7, w + t * .7, 0, .135, t, t + .16, true); });
    else if (L < 14) return; /* au Courgain, le bout des rangées est un simple pignon */
    function connue(o) { return function (w) { if (o.fn) o.fn(b, w); else FAC.maison(b, w, o); }; }
    if (porche && Math.hypot(M[0] - porche[0], M[1] - porche[1]) < 3) { NORD.guise(b, a, c); return; }
    if (Math.hypot(M[0] - O.m[0], M[1] - O.m[1]) < 1) { var k0 = L / O.liste.reduce(function (t, o) { return t + o.w; }, 0), t0 = 0; O.liste.forEach(function (o) { poser(t0, t0 + o.w * k0, connue(o)); t0 += o.w * k0; }); return; }
    g.suite.forEach(function (o) { poser(s0, s0 + o.w, connue(o)); s0 += o.w; }); d.suite.forEach(function (o) { poser(s1 - o.w, s1, connue(o)); s1 -= o.w; });
    if (s1 - s0 < (petit ? 6 : g.l || d.l ? 4 : 9)) return;
    for (var n = Math.max(1, Math.round((s1 - s0) / 7)), k = 0; k < n; k++) (function (s, t) { var u = (s + t) / 2 / L, X = a[0] + (c[0] - a[0]) * u, Z = a[1] + (c[1] - a[1]) * u; if (NORD.vides.some(function (q) { return Math.hypot(q[0] - X, q[1] - Z) < q[2]; })) return; poser(s, t, function (w) { if (petit) FAC.pecheur(b, w); else FAC.maison(b, w, FAC.hasardeuse(2 * w, passante(X, Z))); }); })(s0 + (s1 - s0) * k / n, s0 + (s1 - s0) * (k + 1) / n);
  }
  /* 2 : rue Royale ; 1 : les places et leurs abords ; 0 : une rue tranquille */
  function passante(x, z) {
    for (var i = 0; i < RAILS.length - 1; i++) { var p = RAILS[i], q = RAILS[i + 1], dx = q[0] - p[0], dz = q[1] - p[1], t = Math.max(0, Math.min(1, ((x - p[0]) * dx + (z - p[1]) * dz) / (dx * dx + dz * dz))); if (Math.hypot(x - p[0] - dx * t, z - p[1] - dz * t) < 10) return 2; }
    return (x > -125 && x < 30 && z > 5 && z < 110) || Math.hypot(x + 45, z + 320) < 75 || (z < 20 && z > -40 && x > -170 && x < 40) ? 1 : 0;
  }
  /* Le fond des cours : ateliers, remises et petits murs, posés au hasard. */
  function remises(b, p) {
    var r = NORD.rentre(p, 11), x0 = Infinity, x1 = -x0, z0 = x0, z1 = -x0; r.forEach(function (q) { x0 = Math.min(x0, q[0]); x1 = Math.max(x1, q[0]); z0 = Math.min(z0, q[1]); z1 = Math.max(z1, q[1]); });
    for (var x = x0; x < x1; x += 10.5) for (var z = z0; z < z1; z += 10.5) {
      var u = x + h() * 4, v = z + h() * 4, t = h(); if (t < .14 || !NORD.dedans(u, v, r) || !NORD.dedans(u + 1, v + 1, p)) continue;
      if (t < .36) { b.quad("gazon", [u - 4, .39, v + 3.4], [u + 4, .39, v + 3.4], [u + 4, .39, v - 3.4], [u - 4, .39, v - 3.4]); if (t < .23 && b.arbres.length < 420) b.arbres.push([u, v, entre(5, 8)]); continue; }
      (function (l, d, y, a, m, toit) { b.place(u, 0, v, a, function () { b.boite(m, -l, l, .3, y, -d, d); b.quad(toit, [-l - .2, y, d + .2], [l + .2, y, d + .2], [l + .2, y + d * .7, 0], [-l - .2, y + d * .7, 0]); b.quad(toit, [l + .2, y, -d - .2], [-l - .2, y, -d - .2], [-l - .2, y + d * .7, 0], [l + .2, y + d * .7, 0]); [-l, l].forEach(function (s) { b.tri(m, [s, y, d], [s, y, -d], [s, y + d * .65, 0]); }); }); })(entre(1.8, 4.2), entre(1.6, 2.6), entre(2.4, 4.6), entre(-.35, .1) + (t > .7 ? PI / 2 : 0), parmi(["brique", "cr4", "cr5"]), t < .8 ? "panne" : "ardoise");
    }
  }
  /* ------------------------------------------------- La place elle-même */
  function trottoir(b, pts, y) { var haut = pts.map(function (p) { return [p[0], y || .14, p[1]]; }); b.poly("dalle", haut); for (var i = 0; i < pts.length; i++) { var p = pts[i], q = pts[(i + 1) % pts.length]; b.quad("dalle", [p[0], 0, p[1]], [q[0], 0, q[1]], [q[0], y || .14, q[1]], [p[0], y || .14, p[1]]); } }
  function laPlace(b) {
    var x, i;
    trottoir(b, [[-31, 11.5], [2.2, 11.5], [2.2, -12.5], [-31, -12.5]]); trottoir(b, [[6, 4], [9.9, 4], [17.1, 58], [13.3, 58]]); trottoir(b, [[-112, 18.4], [-32.6, 17.4], [-32.6, 13], [-112, 13]]);
    trottoir(b, [[-32.6, 17.4], [-30.6, 15.5], [-27.9, -1], [-33, 0], [-35, 14]]); trottoir(b, [[9, 75.5], [-52, 88.5], [-52.7, 85.6], [8.3, 72.6]]); trottoir(b, [[-62, 87], [-112, 98.5], [-112.8, 95.5], [-62.8, 84]]); trottoir(b, [[-116, 90], [-113, 90], [-116, 24], [-119, 24]]);
    /* les voies du tramway : vers la rue Royale */
    [[4.2, -14], [3, 2], [3.5, 20], [5, 42], [6, 62], [6.6, 80]].reduce(function (p, q) { [-.72, .72, 2.1, 3.54].forEach(function (d) { b.quad("rail", [p[0] - d - .05, .012, p[1]], [q[0] - d - .05, .012, q[1]], [q[0] - d + .05, .012, q[1]], [p[0] - d + .05, .012, p[1]]); }); return q; });
    RAILS.reduce(function (p, q) { [-.72, .72, 2.1, 3.54].forEach(function (d) { b.quad("rail", [p[0] - d - .05, .03, p[1]], [q[0] - d - .05, .03, q[1]], [q[0] - d + .05, .03, q[1]], [p[0] - d + .05, .03, p[1]]); }); return q; });
    tram(b, 2.2, 14, .03); tram(b, 6, 71, .05); tram(b, -37.5, -296, .28); tram(b, -15.8, -206, .22);
    [[-38.5, -283], [-15.5, -262], [-55, -276], [-75, -271], [-31, -306], [-44, -350], [-70, -405]].forEach(function (p) { lampadaire(b, p[0], p[1]); });
    /* les deux monuments à buste, devant l'hôtel de ville */
    [-24.6, -6.3].forEach(function (u) { b.place(u, .14, 9, 0, function () { b.boite("blanc", -1.3, 1.3, 0, .25, -1.3, 1.3); b.boite("blanc", -.95, .95, .25, .6, -.95, .95); b.boite("blanc", -.55, .55, .6, 3, -.5, .5); b.boite("blanc", -.65, .65, 3, 3.2, -.6, .6); buste(b, 0, 3.2, 0); }); });
    kiosque(b, -61.5, 54);
    for (i = 0; i < 9; i++) b.voiture(-99 + i * 6.3 + (i % 3) * .5, 0, 21.4, PI / 2 * (i % 4 === 3 ? -1 : 1) + .05 * (i % 2), ["voitureB", "voitureC", "voitureN", "voitureA", "voitureN", "voitureB"][i % 6]);
    b.voiture(-18, 0, 15, PI / 2, "voitureN"); b.voiture(3.5, 0, -40, 0, "voitureB");
    [[5.6, 12], [9, 30], [12.6, 54], [-28, 12.6], [-4, 12.6], [-58, 19.2], [-88, 19.2]].forEach(function (p) { lampadaire(b, p[0], p[1]); }); [[-31, 41], [-106, 42]].forEach(function (p) { candelabre(b, p[0], p[1]); });
  }
  function tram(b, x, z, a) {
    b.place(x, 0, z, a, function () {
      b.boite("noir", -.8, .8, .25, .6, -3.2, 3.2); b.boite("tramB", -1.05, 1.05, .6, 1.55, -4.3, 4.3); b.boite("tramB", -1.05, 1.05, 2.65, 2.95, -4.3, 4.3); b.boite("tramT", -1.2, 1.2, 2.95, 3.1, -4.5, 4.5); b.boite("tramB", -.7, .7, 3.1, 3.4, -3, 3); b.boite("tramT", -.85, .85, 3.4, 3.48, -3.2, 3.2); b.boite("vitreG", -.99, .99, 1.55, 2.65, -4.24, 4.24);
      for (var i = 0; i <= 8; i++) [-1, 1].forEach(function (s) { var u = -4.3 + i * 8.5 / 8; b.boite("tramB", s * 1.02 - .05, s * 1.02 + .05, 1.55, 2.65, u, u + .12); }); [-1, 1].forEach(function (s) { [-1, -.36, .3, .94].forEach(function (u) { b.boite("tramB", u, u + .08, 1.55, 2.65, s * 4.26 - .05, s * 4.26 + .05); }); b.cyl("lanterne", 0, s * 4.32, .13, .13, 1.1, 1.3, 8); });
      b.place(0, 0, 0, 0, function () { b.quad("fer", [-.03, 3.45, 0], [.03, 3.45, 0], [.03, 5.7, -3], [-.03, 5.7, -3]); });
    });
  }
  function kiosque(b, x, z) {
    b.place(x, 0, z, .1, function () {
      var r = 4.7; pans(b, r, function (w) { b.boite("kiosque", -w, w, 0, 1.75, -.15, 0); [-.66, 0, .66].forEach(function (q) { b.boite("cr3", q * w - w * .27, q * w + w * .27, .4, 1.4, 0, .05, true); }); b.boite("kiosque", -w, w, 1.75, 1.9, -.2, .12); b.boite("kiosque", -w, w, 2.65, 2.78, -.08, .06); for (var k = 0; k < 14; k++) { var u = -w + (k + .5) * w / 7; b.boite("kiosque", u - .06, u + .06, 1.9, 2.65, -.03, .03); } b.boite("kiosque", -w * 1.1, w * 1.1, 5.35, 5.75, .25, .33); for (k = 0; k < 9; k++) { u = -w * 1.1 + (k + .5) * w * 2.2 / 9; b.tri("kiosque", [u - .12 * w, 5.35, .29], [u + .12 * w, 5.35, .29], [u, 5.05, .29]); } });
      b.disque("porte", 0, 0, 0, r, 1.85, 8, PI / 8, PI * 2 + PI / 8);
      octogone(r - .1).forEach(function (p, i) { b.cyl("kiosque", p[0], p[1], .11, .09, 1.9, 5.5, 8); var q = octogone(r + .5)[i]; b.cyl("kiosque", q[0], q[1], .3, .02, 5.7, 6.5, 4); });
      b.cyl("kiosqueT", 0, 0, r + .75, .5, 5.7, 7.6, 8, PI / 8, PI * 2 + PI / 8, true); b.cyl("kiosque", 0, 0, .12, .02, 7.5, 8.8, 6);
    });
  }
  function lampadaire(b, x, z) { b.place(x, .1, z, 0, function () { b.cyl("fer", 0, 0, .2, .09, 0, .8, 8); b.cyl("fer", 0, 0, .07, .05, .8, 3.3, 8); b.boite("fer", -.3, .3, 3, 3.05, -.03, .03); b.cyl("lanterne", 0, 0, .15, .26, 3.35, 3.85, 6); b.cyl("fer", 0, 0, .3, .05, 3.85, 4.15, 6); }); }
  function candelabre(b, x, z) { b.place(x, 0, z, 0, function () { b.cyl("fer", 0, 0, .32, .16, 0, 1.3, 8); b.cyl("fer", 0, 0, .13, .08, 1.3, 8.6, 8); b.boite("fer", -.9, .9, 7.3, 7.38, -.04, .04); [-.9, .9].forEach(function (u) { b.cyl("lanterne", u, 0, .18, .28, 6.5, 6.9, 10); b.cyl("fer", u, 0, .36, .08, 6.9, 7.3, 10); }); }); }

  /* Le reste de Calais-Nord emprunte les mêmes outils. */
  var FAC = window.Facades({ h: h, entre: entre, parmi: parmi });
  var NORD = window.CalaisNord({ FAC: FAC, h: h, entre: entre, parmi: parmi, P: P, octogone: octogone, pans: pans, lucarne: lucarne, buste: buste, trottoir: trottoir });

  /* ------------------------------------------------------------ Le tout */
  window.BATIMENT = {
    ville: true, sec: NORD.sec, sol: function () { return 0; }, libre: function () { return false; },
    /* ce qui change par rapport à un bâtiment isolé dans sa forêt */
    centre: [-45, 25], ombre: 125, bornes: [-640, 800, -480, 330], brume: [400, 1050], loin: 620,
    soleil: [.72, .62, .5],
    lampes: [[-12, 5, 14, 70, 34], [5, 5, 16, 60, 30], [-34, 5, 21, 60, 32], [-64, 5, 24, 60, 34], [-92, 5, 24, 60, 34], [-31, 7, 41, 90, 44], [-106, 7, 42, 90, 44], [7, 5, 40, 60, 32],
      /* les autres quartiers : seules les huit lampes les plus proches s'allument */
      [-262, 6, -128, 80, 46], [-262, 6, -52, 80, 46], [-330, 6, -125, 80, 46], [-340, 6, -45, 80, 46], [-240, 6, -90, 80, 46], [-318, 7, 232, 90, 50], [-352, 7, 226, 90, 50], [-262, 7, 262, 90, 50], [-215, 6, 232, 70, 44], [-170, 6, 232, 70, 44], [-125, 6, 236, 70, 44], [-41, 5, -140, 50, 30], [-42, 5, -165, 50, 30], [-18, 5, -232, 70, 40], [-32, 5, -232, 60, 36], [-36, 5, -262, 70, 40], [-52, 5, -268, 60, 36], [-72, 6, -345, 80, 46], [-84, 6, -385, 80, 46], [-7, 5, -60, 60, 36], [-3, 5, -110, 60, 36], [-10, 5, -170, 60, 36], [392, 6, -139, 80, 46], [366, 5, -130, 60, 40]],
    vues: [
      { nom: { fr: "Vue du ciel", en: "From the sky" }, pos: [96, 150, 232], cible: [-130, 0, -40], fov: 50 },
      { nom: { fr: "Place d’Armes", en: "Place d’Armes" }, pos: [4, 33, 84], cible: [-32, 8, 2], fov: 52 },
      { nom: { fr: "Hôtel de ville", en: "Town hall" }, pos: [-16, 6, 62], cible: [-16, 13.5, 0], fov: 48, pres: true },
      { nom: { fr: "Beffroi", en: "Belfry" }, pos: [26, 30, 34], cible: [-4, 23, -4], fov: 46, pres: true },
      { nom: { fr: "Tour du Guet", en: "Watchtower" }, pos: [-76, 27, 52], cible: [-45, 19, 2], fov: 46, pres: true },
      { nom: { fr: "Rue Royale", en: "Rue Royale" }, pos: [6.5, 2.4, 44], cible: [-1, 9.5, 0], fov: 56, pres: true },
      { nom: { fr: "Notre-Dame", en: "Notre-Dame" }, pos: [-236, 27, -168], cible: [-290, 18, -86], fov: 56, pres: true },
      { nom: { fr: "Phare", en: "Lighthouse" }, pos: [-322, 28, 172], cible: [-337, 25, 262], fov: 60, pres: true },
      { nom: { fr: "Courgain", en: "Courgain" }, pos: [-205, 34, 205], cible: [-165, 0, 300], fov: 58, pres: true },
      { nom: { fr: "Hôtel de Guise", en: "Hôtel de Guise" }, pos: [-42.5, 2, -150], cible: [-42, 5.5, -175], fov: 60, pres: true },
      { nom: { fr: "Place Richelieu", en: "Place Richelieu" }, pos: [-58, 7, -352], cible: [-32, 8, -270], fov: 58, pres: true },
      { nom: { fr: "Hôtel des Postes", en: "Post office" }, pos: [-55, 3.2, -336], cible: [-17, 7.5, -307], fov: 60, pres: true },
      { nom: { fr: "Grand Hôtel", en: "Grand Hôtel" }, pos: [-60, 3, -313], cible: [-37, 9.5, -362], fov: 62, pres: true },
      { nom: { fr: "Citadelle", en: "Citadel" }, pos: [352, 15, -98], cible: [425, 5, -152], fov: 58, pres: true },
      /*PHOTOS*/
      {"nom": {"fr": "Place d’Armes, vers 1895", "en": "Place d’Armes, c. 1895"}, "pos": [12.67, 8.08, 59.77], "cible": [-8.33, 12.74, 3.75], "photo": {"src": "data/patrimoine/calais/place-1895.jpg", "petite": "data/patrimoine/calais/place-1895-petite.jpg", "l": 1165, "h": 864, "fov": 46.074, "roulis": 0.01894, "dx": 0.00129, "dy": 0.02997, "page": "https://commons.wikimedia.org/wiki/File:La_Place_d%27Armes%2C_Calais%2C_France-LCCN2001697610.jpg", "credit": "Photochrom Print Collection, Library of Congress — Wikimedia Commons"}},
      {"nom": {"fr": "Place d’Armes, 1929", "en": "Place d’Armes, 1929"}, "pos": [-100.71, 2.03, 87.36], "cible": [-56.97, 3.61, 46.32], "photo": {"src": "data/patrimoine/calais/place-1929.jpg", "petite": "data/patrimoine/calais/place-1929-petite.jpg", "l": 1226, "h": 772, "fov": 31.834, "roulis": -0.00236, "dx": 0.00245, "dy": 0.19226, "page": "https://commons.wikimedia.org/wiki/File:Calais%2C_la_Place_d%27Armes_et_le_beffroi_-_btv1b53218901p.jpg", "credit": "Agence Rol, BnF / Gallica — Wikimedia Commons"}},
      {"nom": {"fr": "Le musée, vers 1910", "en": "The museum, c. 1910"}, "pos": [8.01, 4.87, 56.63], "cible": [-17.66, 11.03, 2.75], "photo": {"src": "data/patrimoine/calais/musee-1910.jpg", "petite": "data/patrimoine/calais/musee-1910-petite.jpg", "l": 1270, "h": 741, "fov": 42.084, "roulis": -0.01235, "dx": 0.00079, "dy": 0.04417, "page": "https://commons.wikimedia.org/wiki/File:LL_73_-_CALAIS_-_Le_Mus%C3%A9e_et_la_Rue_Royale.JPG", "credit": "Carte postale LL — Wikimedia Commons"}},
      {"nom": {"fr": "Beffroi, vers 1883", "en": "Belfry, c. 1883"}, "pos": [58.16, 2.47, 7.63], "cible": [-0.04, 1.31, -6.92], "photo": {"src": "data/patrimoine/calais/beffroi-1883.jpg", "petite": "data/patrimoine/calais/beffroi-1883-petite.jpg", "l": 1126, "h": 1482, "fov": 48.536, "roulis": 0.00154, "dx": 0.00799, "dy": 0.25818, "page": "https://commons.wikimedia.org/wiki/File:Gezicht_op_de_Rue_des_Barricades_en_de_klokkentoren_van_het_stadhuis_van_Calais_Calais%2C_Le_Beffroi_%26_la_Rue_des_Barricades_%28titel_op_object%29%2C_RP-F-2001-7-1219B-35.jpg", "credit": "Neurdein, Rijksmuseum — Wikimedia Commons"}},
      {"nom": {"fr": "Vue du clocher, 1908", "en": "From the church tower, 1908"}, "pos": [-296.7, 35.08, -79.02], "cible": [-283.23, 35.08, -20.55], "photo": {"src": "data/patrimoine/calais/panorama-1908.jpg", "petite": "data/patrimoine/calais/panorama-1908-petite.jpg", "l": 1190, "h": 766, "fov": 35.3, "roulis": 0.00033, "dx": 0.0, "dy": -0.24891, "page": "https://commons.wikimedia.org/wiki/File:Panorama_vers_les_jet%C3%A9es.jpg", "credit": "Carte postale, 1908 — Wikimedia Commons"}},
      {"nom": {"fr": "Place Richelieu, début 20e siècle", "en": "Place Richelieu, early 1900s"}, "pos": [-56.91, 3.61, -362.47], "cible": [-40.62, 3.61, -304.72], "photo": {"src": "data/patrimoine/calais/place-poste.jpg", "petite": "data/patrimoine/calais/place-poste-petite.jpg", "l": 1280, "h": 730, "fov": 24.721, "roulis": 0.01406, "dx": 0.0, "dy": 0.15478, "page": "https://commons.wikimedia.org/wiki/File:LL_37_-_CALAIS_-_La_Place_de_la_Poste.jpg", "credit": "Carte postale LL — Wikimedia Commons"}},
      {"nom": {"fr": "Hôtel des Postes, début 20e siècle", "en": "Post office, early 1900s"}, "pos": [-58.04, 1.45, -341.1], "cible": [-8.22, 1.45, -307.68], "photo": {"src": "data/patrimoine/calais/hotel-des-postes.jpg", "petite": "data/patrimoine/calais/hotel-des-postes-petite.jpg", "l": 1280, "h": 742, "fov": 35.809, "roulis": 0.01891, "dx": 0.0, "dy": 0.09886, "page": "https://commons.wikimedia.org/wiki/File:LL_8_-_CALAIS_-_La_Poste.JPG", "credit": "Carte postale LL — Wikimedia Commons"}},
      {"nom": {"fr": "Rue Royale, avant 1940", "en": "Rue Royale, pre-1940"}, "pos": [-41.26, 15.54, -344.27], "cible": [-39.84, 15.54, -284.29], "photo": {"src": "data/patrimoine/calais/rue-royale-1930.jpg", "petite": "data/patrimoine/calais/rue-royale-1930-petite.jpg", "l": 1280, "h": 808, "fov": 21.496, "roulis": 0.01761, "dx": 0.0, "dy": -0.25112, "page": "https://commons.wikimedia.org/wiki/File:CAP_29_-_CALAIS_-_Perspective_de_la_Rue_Royale_-_Le_Beffroi.JPG", "credit": "Carte postale CAP — Wikimedia Commons"}}
    ],
    construire: function () {
      var b = new window.Batisseur();
      b.arbres = []; b.taches = [function () { hotelDeVille(b); }, function () { beffroi(b); }, function () { tourDuGuet(b); }, function () { graine = 77; maisonsDeLaPlace(b); }, function () { laPlace(b); }, function () { graine = 5; ILOTS.slice(0, 16).forEach(function (l) { ilot(b, l); }); }, function () { var g = [P(592, 625), P(557, 635)]; ILOTS.slice(16).forEach(function (l) { ilot(b, l, null, [(g[0][0] + g[1][0]) / 2, (g[0][1] + g[1][1]) / 2]); }); }].concat(NORD.taches(b, ilot, function (n) { graine = n; }), [function () { graine = 91; NORD.entree(b); NORD.salle(b); }]);
      return b;
    }
  };
})();
