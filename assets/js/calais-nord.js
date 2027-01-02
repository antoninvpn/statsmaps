/* ==========================================================================
   calais-nord.js — le reste de Calais-Nord au printemps 1940

   Deuxième étape (02/01/2027) : l'église Notre-Dame et sa citerne, le phare,
   le Courgain et son église, l'hôtel de Guise, l'hôtel des Postes, le parc
   Richelieu, la citadelle avec ses remparts et son fossé, les bassins, les
   voies ferrées et tous les îlots jusqu'au canal.

   D'où viennent les places : les photos aériennes de l'IGN (1950-1965 et
   aujourd'hui) pour ce qui existe encore, le plan Baedeker de 1909 pour le
   reste. Les points des listes sont en pixels de ces vues aériennes
   (69 cm par pixel) ; A() les change en mètres dans le repère de la place.

   calais-modele.js appelle CalaisNord(outils) et ajoute ces chantiers.
   ========================================================================== */
window.CalaisNord = function (O) {
  "use strict";
  var F = window.Formes, T = window.THREE, PI = Math.PI, h = O.h, entre = O.entre, parmi = O.parmi, octogone = O.octogone, pans = O.pans;
  function A(u, v) { var z = -1 - (v - 543) * .6923; return [-44 - (u - 575) * .6923 - Math.min(0, z) * .055, z]; }
  function AA(l) { var p = []; for (var i = 0; i < l.length; i += 2) p.push(A(l[i], l[i + 1])); return p; }
  function aire(p) { var s = 0; for (var i = 0; i < p.length; i++) { var q = p[(i + 1) % p.length]; s += p[i][0] * q[1] - q[0] * p[i][1]; } return s; }
  function sens(p) { return aire(p) < 0 ? p.slice().reverse() : p; } // toutes les listes tournent dans le même sens
  function dedans(x, z, p) { var c = false; for (var i = 0, j = p.length - 1; i < p.length; j = i++) if ((p[i][1] > z) !== (p[j][1] > z) && x < (p[j][0] - p[i][0]) * (z - p[i][1]) / (p[j][1] - p[i][1]) + p[i][0]) c = !c; return c; }
  /* le même contour, rentré de d mètres vers l'intérieur */
  function rentre(p, d) {
    var n = p.length, r = []; p = sens(p);
    for (var i = 0; i < n; i++) {
      var a = p[(i + n - 1) % n], b = p[i], c = p[(i + 1) % n], u = [b[0] - a[0], b[1] - a[1]], v = [c[0] - b[0], c[1] - b[1]], lu = Math.hypot(u[0], u[1]), lv = Math.hypot(v[0], v[1]);
      var m = [-u[1] / lu, u[0] / lu], k = [-v[1] / lv, v[0] / lv], s = Math.max(.35, 1 + m[0] * k[0] + m[1] * k[1]); r.push([b[0] + (m[0] + k[0]) * d / s, b[1] + (m[1] + k[1]) * d / s]);
    }
    return r;
  }
  /* un sol plat, avec des trous */
  function plat(b, nom, c, trous, y) {
    var V = function (q) { return new T.Vector2(q[0], q[1]); }, s = c.map(V); if (T.ShapeUtils.isClockWise(s)) s.reverse();
    var t = (trous || []).map(function (q) { var r = q.map(V); if (!T.ShapeUtils.isClockWise(r)) r.reverse(); return r; }), tous = s.concat.apply(s, t);
    T.ShapeUtils.triangulateShape(s, t).forEach(function (f) { var q = f.map(function (k) { return [tous[k].x, y, tous[k].y]; }); var n = (q[1][2] - q[0][2]) * (q[2][0] - q[0][0]) - (q[1][0] - q[0][0]) * (q[2][2] - q[0][2]); if (n < 0) b.tri(nom, q[0], q[2], q[1]); else b.tri(nom, q[0], q[1], q[2]); });
  }
  function ruban(b, nom, p, l, y) { for (var i = 0; i < p.length - 1; i++) { var dx = p[i + 1][0] - p[i][0], dz = p[i + 1][1] - p[i][1], d = Math.hypot(dx, dz), a = -dz / d * l / 2, c = dx / d * l / 2; plat(b, nom, [[p[i][0] + a, p[i][1] + c], [p[i + 1][0] + a, p[i + 1][1] + c], [p[i + 1][0] - a, p[i + 1][1] - c], [p[i][0] - a, p[i][1] - c]], [], y); } }
  /* chaque côté d'un contour, vu du dehors */
  function cotes(b, p, fn) { p = sens(p); for (var i = 0; i < p.length; i++) (function (i) { b.pan(p[(i + 1) % p.length], p[i], function (w) { fn(w, i); }); })(i); }

  /* ------------------------------------------------- L'eau et la terre */
  var PARADIS = [435, 127, 452, 212, 640, 172];
  var TERRE = [-1500, 180, -822, -126, -314, -383, 76, -870, 396, -527, 476, -318, 541, -310, 568, -224, 482, -127, 280, -20, -25, 147, -60, 200, -40, 275, 25, 235, 315, 135, 405, 100, 590, 48, 620, 62, 622, 92].concat(PARADIS, [638, 60, 668, 0, 690, -73, 784, -304, 1238, -148, 1269, -340, 602, -578, 281, -860, 347, -918, 562, -960, 736, -771, 1718, -433, 2784, -640, 2600, 2000, -1500, 2000]);
  var FOSSE = [-25, 370, 8, 370, 5, 600, -18, 660, -13, 755, 47, 860, 77, 950, 140, 1085, 190, 1145, 365, 1200, 385, 1232, 650, 1250, 1085, 1255, 1150, 1238, 1190, 1238, 1430, 1000, 1510, 1055, 1290, 1270, 1150, 1290, 700, 1290, 440, 1280, 380, 1265, 250, 1250, 152, 1250, 132, 1145, 87, 1050, 27, 900, -23, 820, -71, 760, -68, 640, -38, 590, -23, 400];
  var CARNOT = [1440, -10, 1739, -10, 1839, 450, 1924, 800, 1799, 830, 1729, 830, 1579, 975, 1539, 960, 1499, 920, 1559, 850, 1704, 690, 1709, 670, 1579, 220, 1529, 80];
  var FLOT = [-80, 205, -62, 285, -560, 470, -590, 440, -500, 380];
  var VILLE = [150, 420, 260, 352, 640, 240, 900, 205, 945, 165, 1060, 40, 1200, 12, 1320, 62, 1400, 140, 1490, 420, 1540, 700, 1480, 880, 1200, 1150, 1100, 1235, 380, 1195, 235, 1080, 150, 900, 110, 600];
  var ESPLANADE = [30, 400, 135, 425, 98, 600, 138, 905, 215, 1085, 175, 1125, 92, 900, 20, 740, 20, 640];
  var PARC = [597, 795, 950, 715, 1015, 905, 1000, 925, 635, 910].reduce(function (l, v, i, t) { if (i % 2) l.push(O.P(t[i - 1], v)); return l; }, []);
  function paysage(b) {
    var trous = [FOSSE, CARNOT, FLOT].map(AA);
    plat(b, "solV", AA(TERRE), trous, -.12); b.disque("eau", -45, 25, 0, 1100, -2.7, 48);
    [AA(TERRE)].concat(trous).forEach(function (p, n) { var s = aire(p) > 0 ? 1 : -1; for (var i = 0; i < p.length; i++) { var q = p[(i + 1) % p.length]; if (n || (i > 7 && i < 34)) b.quad("quai", [p[i][0], -3, p[i][1]], [q[0], -3, q[1]], [q[0], -.1, q[1]], [p[i][0], -.1, p[i][1]]); } });
    plat(b, "pave", AA(VILLE), [], 0); plat(b, "pave", AA([648, -60, 900, -60, 965, 40, 905, 170, 890, 198, 655, 225, 646, 170]), [], -.03);
    plat(b, "gazon", AA(ESPLANADE), [], -.05); plat(b, "gazon", AA([-26, 398, -40, 592, -69, 641, -72, 761, -24, 821, 26, 901, 86, 1051, 130, 1143, 90, 1112, 10, 890, -79, 905, -84, 612, -46, 592, -36, 398]), [], -.05);
    /* les voies ferrées, à la place des anciens remparts du nord et de l'est */
    var v = AA([-420, 470, -150, 388, 60, 318, 300, 258, 640, 224, 790, 214, 880, 190, 960, 122, 1040, 42, 1110, 8, 1190, 0, 1310, 48, 1395, 125, 1455, 220, 1505, 420, 1535, 600, 1562, 700, 1550, 830, 1490, 915, 1370, 1040, 1180, 1215]);
    [0, 4.4].forEach(function (d) { var p = v.map(function (q, i) { var a = v[Math.max(0, i - 1)], c = v[Math.min(v.length - 1, i + 1)], l = Math.hypot(c[0] - a[0], c[1] - a[1]); return [q[0] - (c[1] - a[1]) / l * d, q[1] + (c[0] - a[0]) / l * d]; }); ruban(b, "ballast", p, 3.4, .05 + d * .002); [-.75, .75].forEach(function (e) { ruban(b, "rail", p.map(function (q, i) { var a = p[Math.max(0, i - 1)], c = p[Math.min(p.length - 1, i + 1)], l = Math.hypot(c[0] - a[0], c[1] - a[1]); return [q[0] - (c[1] - a[1]) / l * e, q[1] + (c[0] - a[0]) / l * e]; }), .12, .1); }); });
    /* le pont Richelieu et le pont de l'Esplanade */
    pont(b, A(668, 1240), A(684, 1300), 15); pont(b, A(372, 1196), A(366, 1274), 10);
    /* l'allée d'arbres de l'Esplanade */
    for (var i = 0; i < 24; i++) { var t = i / 23, q = t < .45 ? A(128 - 26 * t / .45, 430 + 170 * t / .45) : A(102 + 100 * (t - .45) / .55, 600 + 460 * (t - .45) / .55); b.arbres.push([q[0] + 6, q[1], entre(9, 12)], [q[0] + 17, q[1] + 3, entre(9, 13)]); }
  }
  function pont(b, p, q, l) {
    b.pan(p, q, function (w) {
      b.boite("pierreO", -w, w, -.9, .06, -l / 2, l / 2); b.boite("pave", -w, w, .06, .1, -l / 2 + 1.8, l / 2 - 1.8, true);
      [-1, 1].forEach(function (s) { b.boite("fer", -w, w, .95, 1.05, s * l / 2 - .05, s * l / 2 + .05); for (var k = 0; k <= 20; k++) b.boite("fer", -w + k * w / 10 - .03, -w + k * w / 10 + .03, .05, 1, s * l / 2 - .03, s * l / 2 + .03); [-w, w].forEach(function (x) { b.boite("pierreG", x - .5, x + .5, -3, 1.5, s * l / 2 - .5, s * l / 2 + .5); }); b.boite("pierreO", -2, 2, -3, -.9, -l / 2, l / 2); });
    });
  }

  /* ------------------------------------------------ L'église Notre-Dame
     Repère de l'église : zéro au milieu du clocher, x vers la nef (l'ouest),
     z vers le nord. Mesures prises sur la vue aérienne et sur les photos. */
  function og(x, l, y0, y1, c, r, tab) { return [F.ogive(x - l, x + l, y0, y1, l * 1.5), { c: c || 2, r: r || 6, p: .45, bois: "pierreG", tableau: tab || "nef", tour: .2, tourMat: "pierreG", verre: "vitre" }]; }
  function frise(b, w, y, m) { /* la bande d'arcatures sous les toits */
    b.boite(m, -w, w, y, y + 1.15, -.1, .16, true); b.boite("pierreG", -w, w, y + 1.1, y + 1.28, -.3, .26); b.boite("pierreG", -w, w, y - .1, y + .04, 0, .24, true);
    for (var n = Math.round(2 * w / .85), k = 0; k < n; k++) { var x = -w + (k + .5) * 2 * w / n; b.mur("pierreO", F.arc(x - .27, x + .27, y + .15, y + .95, .27, 4), [], .17); }
  }
  function contrefort(b, x, y, d, m) { b.boite(m, x - .5, x + .5, 0, y * .6, 0, d, true); b.boite(m, x - .42, x + .42, y * .6, y - .9, 0, d * .6, true); b.quad("pierreG", [x - .5, y * .6, d], [x + .5, y * .6, d], [x + .5, y * .6 + .8, d * .6], [x - .5, y * .6 + .8, d * .6]); b.quad("pierreG", [x - .42, y - .9, d * .6], [x + .42, y - .9, d * .6], [x + .42, y, 0], [x - .42, y, 0]); }
  function tourelle(b, x, z, r, y0, y1, y2, m, c, n) { b.cyl(m, x, z, r, r, y0, y1, n || 8, PI / 8, PI * 2 + PI / 8, true); b.cyl("pierreG", x, z, r + .15, r + .15, y1 - .25, y1, n || 8, PI / 8, PI * 2 + PI / 8, true); b.disque(c, x, z, 0, r + .2, y1, n || 8, PI / 8, PI * 2 + PI / 8); if (y2) b.cyl(c, x, z, r + .2, .03, y1, y2, n || 8, PI / 8, PI * 2 + PI / 8, true); }
  function notreDame(b) {
    b.place(-296.7, 0, -85.4, .075, function () {
      var m = "nef", i;
      function long(x0, x1, z, s, haut, fen, butees, bas) { /* un mur de côté ; s : 1 au nord, -1 au sud */
        b.pan(s > 0 ? [x0, z] : [x1, z], s > 0 ? [x1, z] : [x0, z], function (w) { b.facade(m, F.rect(-w, w, bas || 0, haut), fen(w)); frise(b, w, haut, m); (butees || []).forEach(function (q) { contrefort(b, q * w, haut, 1.5, m); }); });
      }
      function suite(n, l, y0, y1, rond) { return function (w) { var t = []; for (var k = 0; k < n; k++) { var x = -w + (k + .5) * 2 * w / n; t.push(rond ? [F.arc(x - l, x + l, y0, y1, l, 8), { c: 3, r: 4, p: .4, bois: "fer", tableau: m, tour: .2, tourMat: "pierreG", verre: "vitre" }] : og(x, l, y0, y1)); } return t; }; }
      /* la nef et ses bas-côtés */
      [1, -1].forEach(function (s) {
        long(6, 38, s * 6.3, s, 15.8, suite(5, .95, 11.6, 14.6, true), [], 8.5);
        var z = s > 0 ? 13.5 : -15; long(6, 36.6, z, s, 9.3, suite(4, 1.25, 2.6, 7.6), [-1, -.5, 0, .5, 1]);
        b.quad("zinc", [6, 10.9, s * 6.3], [36.6, 10.9, s * 6.3], [36.6, 9.7, z], [6, 9.7, z]);
        b.pan(s > 0 ? [36.6, z] : [36.6, -6.3], s > 0 ? [36.6, 6.3] : [36.6, z], function (w) { b.facade(m, F.rect(-w, w, 0, 10.5), [og(0, 1.2, 3, 7.6)]); });
        b.quad("ardoise", [6, 16.2, s * 5.95], [37.7, 16.2, s * 5.95], [37.7, 23.5, 0], [6, 23.5, 0]);
        tourelle(b, 37.6, s * 6.5, 1.35, 0, 19.6, 24.4, m, "ardoise");
      });
      b.pan([38, 6.3], [38, -6.3], function () { b.facade(m, [[-6.3, 0], [6.3, 0], [6.3, 17.1], [0, 24.3], [-6.3, 17.1]], [og(0, 2.7, 6, 14.6, 5, 6), [F.ogive(-1.5, 1.5, 0, 4.6, 1.6), { verre: "porteV", p: .7, c: 2, r: 1, bois: "boisN", tableau: "pierreG", tour: .4, tourMat: "pierreG" }]]); });
      /* le transept sud, plus court, et le transept nord aux deux grosses tours rondes */
      [[-1, 23.5, 1.5, 0], [1, 25, 2.4, 20.6]].forEach(function (q) {
        var s = q[0], e = s * q[1], l = 6.2;
        [1, -1].forEach(function (c) {
          var p = [c * l, s * 6], r = [c * l, e]; if (c * s > 0) { var t = p; p = r; r = t; }
          b.pan(p, r, function (w) { b.facade(m, F.rect(-w, w, 0, 15.6), [og((c * s > 0 ? -1 : 1) * w * .45, 1, 4.5, 12.4)]); frise(b, w, 15.6, m); });
          b.quad("ardoise", [c * 5.9, 16, s * 5], [c * 5.9, 16, e - s * .4], [0, 23.6, e - s * .4], [0, 23.6, s * 5]);
          tourelle(b, c * 6.3, e, q[2], 0, q[3] ? 18.9 : 18.6, q[3], m, q[3] ? "ardoise" : "pierreG", q[3] ? 16 : 8);
        });
        b.pan(s > 0 ? [-l, e] : [l, e], s > 0 ? [l, e] : [-l, e], function () { b.facade(m, [[-l, 0], [l, 0], [l, 16.9], [0, 24.5], [-l, 16.9]], [og(0, 3.1, 3.6, 13.6, 6, 7)]); frise(b, 5, 15.4, m); if (s > 0) { b.mur("noir", F.ogive(-1.1, 1.1, 0, 2.9, 1), [], .05); } });
      });
      /* le chœur, sous son toit de plomb presque plat, et ses bas-côtés */
      [1, -1].forEach(function (s) {
        long(-35, -6, s * 6.5, s, 14.5, suite(4, .95, 10.2, 13.6), [], 7.5); var z = s > 0 ? 13.5 : -12.5;
        long(-35, -6, z, s, 7.9, suite(5, 1.05, 2.4, 6.6), [-1, -.6, -.2, .2, .6, 1]); b.quad("zinc", [-35, 9.6, s * 6.5], [-6, 9.6, s * 6.5], [-6, 8.3, z], [-35, 8.3, z]);
        b.pan(s > 0 ? [-35, 6.5] : [-35, z], s > 0 ? [-35, z] : [-35, -6.5], function (w) { b.facade(m, F.rect(-w, w, 0, 9.2), [og(0, 1, 2.6, 6.8)]); });
        b.quad("zinc", [-35, 15, s * 6.2], [-6, 15, s * 6.2], [-6, 16.9, 0], [-35, 16.9, 0]); tourelle(b, -35, s * 6.5, 1.2, 0, 18.6, 24.2, m, "pierreG");
      });
      b.pan([-35, -6.5], [-35, 6.5], function () { b.mur(m, [[-6.5, 0], [6.5, 0], [6.5, 15.8], [0, 17.2], [-6.5, 15.8]], [], 0); });
      b.boite(m, -15.5, -7.5, 0, 6, -22, -12.5); b.quad("zinc", [-15.7, 6.05, -22.2], [-7.3, 6.05, -22.2], [-7.3, 7.6, -12.5], [-15.7, 7.6, -12.5]); b.pan([-7.5, -22], [-15.5, -22], function () { b.facade(m, F.rect(-3.9, 3.9, 0, 5.9), [og(-1.7, .8, 1.6, 4.8), og(1.7, .8, 1.6, 4.8)]); b.boite("pierreG", -4, 4, 5.8, 6.1, -.2, .2); });
      b.tri(m, [-7.5, 6, -22], [-7.5, 6, -12.5], [-7.5, 7.6, -12.5]); b.tri(m, [-15.5, 6, -22], [-15.5, 6, -12.5], [-15.5, 7.6, -12.5]);
      /* la chapelle de la Vierge et sa coupole */
      b.place(-43, 0, 0, 0, function () {
        b.cyl(m, 0, 0, 7, 7, 0, 8.6, 12, 0, PI * 2, true); b.cyl("pierreG", 0, 0, 7.25, 7.25, 8.4, 8.8, 12, 0, PI * 2, true); b.boite(m, 3, 8.5, 0, 9, -5, 5);
        for (var k = 0; k < 7; k++) b.place(0, 0, 0, -PI * .9 + k * PI / 6 * .98 + .04, function () { b.place(0, 0, 7 * Math.cos(PI / 12) + .04, 0, function () { b.facade(m, F.rect(-1.5, 1.5, 1.6, 7.8), [og(0, .95, 2.4, 7)]); }); });
        b.tour("ardoise", 0, 0, 0, [[7.3, 8.7], [7, 10], [6.1, 11.4], [4.7, 12.6], [2.9, 13.5], [1.3, 13.9]], 24); b.cyl("blanc", 0, 0, 1.15, 1.05, 13.8, 15.8, 8); b.cyl("zinc", 0, 0, 1.4, .1, 15.8, 16.9, 8); b.cyl("fer", 0, 0, .05, .04, 16.9, 18.6, 5);
      });
      clocher(b);
    });
    /* le mur à grilles autour de l'église, les pelouses et les arbres */
    var nd = function (u, v) { return A((590 + u / 6) / .6923, (400 + v / 6) / .6923); }, tour = [[268, 268], [345, 190], [620, 178], [765, 290], [750, 370], [640, 440], [450, 560], [300, 640], [130, 462], [150, 420]].map(function (q) { return nd(q[0], q[1]); });
    plat(b, "gazon", tour, [], .05);
    cotes(b, tour, function (w, i) { if (w < 9 || i === 9) return; b.boite("nef", -w, w, 0, 1.05, -.2, .2); b.boite("pierreG", -w, w, 1.05, 1.18, -.26, .26); [1.45, 2.5].forEach(function (y) { b.boite("fer", -w, w, y, y + .05, -.02, .02); }); for (var k = 0, n = Math.round(w * 2 / .5); k <= n; k++) { var x = -w + k * 2 * w / n; if (k % 10) b.boite("fer", x - .015, x + .015, 1.15, 2.6, -.015, .015, true); else b.boite("nef", x - .32, x + .32, 0, 2.5, -.32, .32); } });
    [[700, 260], [690, 400], [560, 470], [520, 500], [290, 560], [220, 480], [480, 205]].forEach(function (q) { var p = nd(q[0], q[1]); b.arbres.push([p[0], p[1], entre(7, 10)]); });
    /* la grande citerne d'eau de 1691, un cube de pierre au pied de l'église */
    var c = [[82, 92], [160, 65], [232, 235], [150, 262]].map(function (q) { return nd(q[0], q[1]); });
    cotes(b, c, function (w, i) { b.mur("guet", F.rect(-w, w, 0, 7.4), [], 0); b.boite("pierreG", -w - .1, w + .1, 5.7, 5.95, 0, .22, true); b.boite("guet", -w, w, 7.3, 8, -.7, .05); b.boite("pierreG", -w, w, 7.95, 8.15, -.8, .15); if (w < 8) { b.mur("noir", F.arc(-3, -1.9, 0, 2.3, .5, 5), [], .04); b.mur("boisN", F.rect(1.2, 2.3, 3.9, 5.4), [], .05); b.cyl("guet", 0, 0, 1.6, 1.6, 0, 7.8, 14, -PI / 2, PI / 2); } });
    plat(b, "gazon", c, [], 7.35);
  }
  function clocher(b) {
    var m = "clocher", s = 6, H = 33, i;
    for (i = 0; i < 4; i++) b.place(0, 0, 0, i * PI / 2, function () {
      b.place(0, 0, s, 0, function () {
        var xs = [-3.35, 0, 3.35], f = xs.map(function (x) { return [F.ogive(x - .95, x + .95, 23.6, 30.6, 1.5), { verre: "noir", p: .8, tableau: m, tour: .22, tourMat: "pierreG" }]; });
        b.facade(m, F.rect(-s, s, 12, H), f);
        xs.forEach(function (x) { for (var k = 0; k < 7; k++) b.quad("zinc", [x - .9, 23.7 + k * .9, -.1], [x + .9, 23.7 + k * .9, -.1], [x + .9, 24.25 + k * .9, -.7], [x - .9, 24.25 + k * .9, -.7]); b.boite("pierreG", x - .06, x + .06, 23.6, 30, -.12, 0, true); [-.5, .5].forEach(function (e) { b.mur("pierreO", F.ogive(x + e - .34, x + e + .34, 17.6, 22.4, .6), [], .03); }); });
        [-5.6, -1.68, 1.68, 5.6].forEach(function (x) { b.boite(m, x - .42, x + .42, 12, 27, 0, .75, true); b.boite(m, x - .34, x + .34, 27, 31.1, 0, .5, true); b.boite("pierreG", x - .46, x + .46, 26.9, 27.1, 0, .8, true); });
        b.boite("pierreG", -s, s, 22.9, 23.1, 0, .3, true); b.boite("pierreG", -s, s, 16.8, 17, 0, .3, true); frise(b, s + .1, 31.5, "brique");
        [-1, 1].forEach(function (e) { b.boite("pierreG", e * 5.7 - .13, e * 5.7 + .13, 31.1, 31.35, 0, 1.5, true); });
      });
      b.place(4.75, 0, 4.75, 0, function () { b.cyl("brique", 0, 0, 1.15, 1.1, 32.7, 36.1, 8, PI / 8, PI * 2 + PI / 8, true); b.cyl("pierreG", 0, 0, 1.28, 1.28, 35.9, 36.15, 8, PI / 8, PI * 2 + PI / 8, true); b.cyl("ardoise", 0, 0, 1.3, .04, 36.15, 39.8, 8, PI / 8, PI * 2 + PI / 8, true); b.cyl("fer", 0, 0, .04, .03, 39.8, 40.8, 4); pans(b, 1.16, function (w) { b.mur("noir", F.arc(-w * .45, w * .45, 33.9, 35.4, .2, 4), [], .02); }); });
    });
    b.quad("dalle", [-s, 32.75, s], [s, 32.75, s], [s, 32.75, -s], [-s, 32.75, -s]);
    /* la pyramide de brique à huit pans, puis la petite flèche et son coq */
    b.cyl(m, 0, 0, 3.95, 2.85, 32.7, 44, 8, PI / 8, PI * 2 + PI / 8, true);
    for (i = 0; i < 8; i++) b.place(0, 0, 0, i * PI / 4, function () { [[34.2, 36.2, .5], [38, 39, .35], [41.2, 41.9, .3]].forEach(function (q, n) { if (n && i % 2) return; var z = (3.95 - (q[0] - 32.7) * .0973) * Math.cos(PI / 8) + .04; b.mur("noir", F.arc(-q[2], q[2], q[0], q[1], q[2], 6), [], z); }); });
    b.cyl("pierreG", 0, 0, 3.05, 3.05, 43.8, 44.15, 8, PI / 8, PI * 2 + PI / 8, true); b.disque("zinc", 0, 0, 0, 3, 44.15, 8, PI / 8, PI * 2 + PI / 8);
    b.cyl("ardoise", 0, 0, 1.75, .12, 44.15, 51.2, 8, PI / 8, PI * 2 + PI / 8, true); b.cyl("fer", 0, 0, .07, .04, 51.2, 53.4, 5); b.boite("fer", -.45, .45, 52, 52.07, -.03, .03); b.mur("lanterneF", [[-.5, 53.3], [.1, 53.25], [.45, 53.7], [.3, 53.95], [.05, 53.6], [-.3, 53.95]], [], 0);
  }

  /* ------------------------------------------------- Le phare (1848) */
  function phare(b) {
    var p = A(1002, 162);
    b.place(p[0], 0, p[1], .25, function () {
      var a0 = PI / 8, a1 = PI * 2 + PI / 8, i;
      b.cyl("blanc", 0, 0, 4.5, 4.3, 0, 8.4, 8, a0, a1, true); b.cyl("pierreG", 0, 0, 4.55, 4.55, 8.4, 8.8, 8, a0, a1, true); b.disque("pierreG", 0, 0, 0, 4.55, 8.8, 8, a0, a1);
      b.cyl("phareB", 0, 0, 4, 3.55, 8.8, 42, 8, a0, a1, true); b.cyl("blanc", 0, 0, 3.65, 4.15, 42, 42.9, 8, a0, a1, true); b.cyl("blanc", 0, 0, 4.15, 4.15, 42.9, 43.2, 8, a0, a1, true); b.disque("blanc", 0, 0, 0, 4.15, 43.2, 8, a0, a1);
      b.cyl("phareB", 0, 0, 3.4, 3.35, 43.2, 48.1, 8, a0, a1, true); octogone(3.42).forEach(function (q) { b.cyl("blanc", q[0], q[1], .28, .28, 43.2, 48.1, 6); });
      b.cyl("blanc", 0, 0, 3.5, 4.4, 48.1, 49.1, 8, a0, a1, true); b.disque("blanc", 0, 0, 0, 4.4, 49.15, 8, a0, a1); pans(b, 4.3, function (w) { b.boite("blanc", -w, w, 49.1, 49.3, -.2, .05); b.boite("blanc", -w, w, 50.2, 50.4, -.2, .1); for (var k = 0; k < 7; k++) { var x = -w + (k + .5) * 2 * w / 7; b.boite("blanc", x - .1, x + .1, 49.3, 50.2, -.12, 0); } });
      b.cyl("noir", 0, 0, 2.2, 2.2, 49.1, 51.2, 16); b.cyl("lanterne", 0, 0, 1.2, 1.2, 51.2, 53, 12); for (i = 0; i < 12; i++) b.boite("fer", 2.1 * Math.sin(i * PI / 6) - .05, 2.1 * Math.sin(i * PI / 6) + .05, 51.2, 53.1, 2.1 * Math.cos(i * PI / 6) - .05, 2.1 * Math.cos(i * PI / 6) + .05); b.cyl("noir", 0, 0, 2.5, .5, 53, 54.3, 16); b.tour("noir", 0, 54.2, 0, [[.1, 0], [.45, .25], [.4, .6], [.05, .8], [.03, 2.2]], 10);
      for (i = 0; i < 8; i++) b.place(0, 0, 0, i * PI / 4, function () { var c = Math.cos(PI / 8);
        if (!(i % 2)) for (var k = 0; k < 6; k++) { var y = 11 + k * 5.5, z = (4 - (y - 8.8) * .01355) * c + .03; b.place(0, 0, z, 0, function () { b.facade("blanc", F.rect(-.62, .62, y - .2, y + 1.95), [[F.rect(-.38, .38, y, y + 1.6), { p: .2, verre: "noir" }]]); b.boite("blanc", -.75, .75, y - .32, y - .18, 0, .16, true); }); }
        b.place(0, 0, 3.38 * c + .03, 0, function () { b.facade("blanc", F.rect(-.6, .6, 44.5, 47.1), [[F.rect(-.4, .4, 44.8, 46.8), { p: .15, verre: "noir" }]]); });
        if (i === 4) b.place(0, 0, 4.45 * c + .05, 0, function () { b.boite("blanc", -1.1, 1.1, 0, 4.1, -.2, .2, true); b.mur("noir", F.rect(-.7, .7, 0, 3.4), [], .22); }); });
      /* la maison des gardiens */
      b.place(-9.2, 0, 1.2, 0, function () { [[0, 4.6, 0, 5], [PI / 2, 4.6, 0, 5], [PI, 4.6, 0, 5], [-PI / 2, 4.6, 0, 5]].forEach(function (q) { b.place(0, 0, 0, q[0], function () { b.place(0, 0, 4.6, 0, function () { var f = []; [1.3, 5].forEach(function (y) { [-2.7, 0, 2.7].forEach(function (x) { f.push([F.rect(x - .5, x + .5, y, y + 1.9), { c: 2, r: 3, p: .18, bois: "cadre", appui: true, tour: .15 }]); }); }); b.facade("phareJ", F.rect(-4.6, 4.6, 0, 8.3), f); b.boite("blanc", -4.7, 4.7, 8, 8.4, 0, .35, true); b.boite("blanc", -4.6, 4.6, 4, 4.2, 0, .1, true); [-4.35, 4.35].forEach(function (x) { b.boite("blanc", x - .25, x + .25, 0, 8, 0, .08, true); }); }); b.tri("ardoise", [-4.9, 8.4, 4.9], [4.9, 8.4, 4.9], [0, 10.9, 0]); }); }); b.boite("brique", 1.4, 2.5, 9, 12, -.5, .5); });
    });
    var t = AA([955, 168, 1010, 118, 1040, 150, 1045, 185, 965, 200]); plat(b, "gazon", t, [], .05); cotes(b, t, function (w) { b.boite("blanc", -w, w, 0, .5, -.15, .15); b.boite("fer", -w, w, 1.5, 1.56, -.03, .03); for (var k = 0, n = Math.round(w * 2 / .6); k <= n; k++) b.boite("fer", -w + k * 2 * w / n - .02, -w + k * 2 * w / n + .02, .5, 1.6, -.02, .02, true); });
  }

  /* -------------------------- L'église Saint-Pierre-Saint-Paul, au Courgain */
  function egliseDuCourgain(b) {
    var p = A(903, 78);
    b.place(p[0], 0, p[1], PI + .36, function () {
      var m = "courgain", i; b.place(0, 0, 0, 0, function () {
        b.facade(m, [[-8, 0], [8, 0], [8, 7], [3.2, 13.5], [-3.2, 13.5], [-8, 7]], [og(-5.6, .7, 2, 5.6, 2, 5, m), og(5.6, .7, 2, 5.6, 2, 5, m)]); b.boite("pierreG", -8, 8, 6.6, 6.8, 0, .2, true);
        b.boite(m, -3.1, 3.1, 0, 21, -4.6, 1.6); [0, 1, 2, 3].forEach(function (k) { b.place(0, 0, -1.5, k * PI / 2, function () { b.place(0, 0, 3.12, 0, function () { b.facade(m, F.rect(-3.1, 3.1, 20.5, 28.6), [-1.7, 0, 1.7].map(function (x) { return [F.arc(x - .55, x + .55, 21.5, 26.8, .55, 6), { verre: "noir", p: .7, tableau: m }]; })); b.boite("pierreG", -3.3, 3.3, 20.3, 20.7, 0, .25, true); b.boite("pierreG", -3.3, 3.3, 28.4, 28.8, 0, .3, true); [-2.9, 2.9].forEach(function (x) { b.boite("pierreG", x - .3, x + .3, 0, 28.4, 0, .25, true); }); }); b.tri("ardoise", [-3.5, 28.8, 3.5], [3.5, 28.8, 3.5], [0, 33.4, 0]); }); });
        b.place(0, 0, 1.63, 0, function () { var r = []; for (i = 0; i < 16; i++) r.push([1.5 * Math.cos(i * PI / 8), 14 + 1.5 * Math.sin(i * PI / 8)]); b.mur("vitre", r, [], .02); b.encadre(r, .3, "pierreG", .12); b.mur("noir", F.arc(-1.2, 1.2, 0, 4.4, 1.2, 10), [], .03); b.encadre(F.arc(-1.2, 1.2, 0, 4.4, 1.2, 10), .5, "pierreG", .3); b.tri("pierreG", [-2.5, 5, .2], [2.5, 5, .2], [0, 8, .2]); });
      });
      [1, -1].forEach(function (s) {
        b.pan(s > 0 ? [8, 0] : [-8, -32], s > 0 ? [8, -32] : [-8, 0], function (w) { var f = []; for (i = 0; i < 7; i++) f.push(og(-w + (i + .5) * 2 * w / 7, .7, 2, 5, 2, 4, m)); b.facade(m, F.rect(-w, w, 0, 6.6), f); for (i = 0; i <= 7; i++) b.boite(m, -w + i * 2 * w / 7 - .3, -w + i * 2 * w / 7 + .3, 0, 5.6, 0, .8, true); });
        b.quad("ardoise", [s * 8.3, 6.4, 0], [s * 8.3, 6.4, -32], [s * 4.6, 8.6, -32], [s * 4.6, 8.6, 0]);
        b.pan(s > 0 ? [4.6, 0] : [-4.6, -32], s > 0 ? [4.6, -32] : [-4.6, 0], function (w) { var f = []; for (i = 0; i < 14; i++) f.push([F.arc(-w + (i + .5) * 2 * w / 14 - .5, -w + (i + .5) * 2 * w / 14 + .5, 9, 11, .5, 5), { c: 1, r: 2, p: .25, tableau: m, verre: "vitre" }]); b.facade(m, F.rect(-w, w, 8, 12), f); });
        b.quad("ardoise", [s * 5, 11.9, -.1], [s * 5, 11.9, -32], [0, 16.8, -32], [0, 16.8, -.1]);
      });
      b.pan([8, -32], [-8, -32], function () { b.mur(m, [[-8, 0], [8, 0], [8, 6.6], [4.6, 8.6], [4.6, 12], [0, 16.8], [-4.6, 12], [-4.6, 8.6], [-8, 6.6]], [], 0); });
    });
  }

  /* ------------------------------------ L'entrée de l'hôtel de Guise (XVe) */
  function hotelDeGuise(b, a, c) {
    b.pan(a, c, function (w) {
      var g = -w + 5.6; // le porche, dans l'axe de la rue
      b.place(g, 0, .1, 0, function () {
        var f = []; [4.9, 7.5].forEach(function (y) { [-1.1, 1.1].forEach(function (x) { f.push([F.rect(x - .44, x + .44, y, y + 1.55), { c: 2, r: 3, p: .2, bois: "cadre" }]); }); });
        f.push([F.arc(-1.45, 1.45, 0, 3.7, .9, 10), { verre: "noir", p: 2.4, tableau: "guet" }]); b.facade("guet", F.rect(-2.6, 2.6, 0, 10), f); b.encadre(F.arc(-1.45, 1.45, 0, 3.7, .9, 10), .35, "pierreO", .15); b.boite("pierreO", -2.6, 2.6, 4.2, 4.4, 0, .25, true);
        [-2.6, 2.6].forEach(function (x) { b.cyl("guet", x, .1, .95, .95, 0, 1, 8, PI / 8, PI * 2 + PI / 8, true); b.cyl("guet", x, .1, .78, .74, 1, 10.1, 8, PI / 8, PI * 2 + PI / 8, true); [1, 4.3, 8.3].forEach(function (y) { b.cyl("pierreO", x, .1, .98, .8, y, y + .25, 8, PI / 8, PI * 2 + PI / 8, true); }); b.cyl("pierreO", x, .1, .78, .98, 9.9, 10.1, 8, PI / 8, PI * 2 + PI / 8, true); b.cyl("pierreO", x, .1, .98, .16, 10.1, 11.5, 8, PI / 8, PI * 2 + PI / 8, true); b.tour("pierreO", x, 11.45, .1, [[.14, 0], [.2, .16], [.06, .32]], 8); b.boite("pierreO", x - .2, x + .2, 5.4, 7, .7, .86, true); });
      });
      [[-w, g - 2.5, "brique"], [g + 2.5, w, "cr2"]].forEach(function (q) { var l = (q[1] - q[0]) / 2; b.place((q[0] + q[1]) / 2, 0, 0, 0, function () { var f = [], n = Math.max(1, Math.round(l * 2 / 2.5)), k; [1, 4.6, 7.4].forEach(function (y, e) { for (k = 0; k < n; k++) { var x = -l + (k + .5) * 2 * l / n; f.push([F.arc(x - .5, x + .5, y, y + (e === 2 ? 1.5 : 2), .15, 4), { c: 2, r: 3, p: .18, bois: "cadre", appui: true }]); } }); b.facade(q[2], F.rect(-l, l, 0, 9.9), f); b.boite(q[2], -l, l, 6.9, 7.1, 0, .1, true); }); });
      b.quad("tuileR", [-w, 9.8, .4], [w, 9.8, .4], [w, 13.4, -4.5], [-w, 13.4, -4.5]); b.quad("tuileR", [w, 9.8, -9.4], [-w, 9.8, -9.4], [-w, 13.4, -4.5], [w, 13.4, -4.5]); b.quad("brique", [w, 0, -9], [-w, 0, -9], [-w, 9.9, -9], [w, 9.9, -9]);
      [1, -1].forEach(function (s) { b.quad("brique", [s * w, 0, 0], [s * w, 0, -9], [s * w, 9.9, -9], [s * w, 9.9, 0]); b.tri("brique", [s * w, 9.9, 0], [s * w, 9.9, -9], [s * w, 13.3, -4.5]); }); O.lucarne(b, g, 10.2, function (y) { return .4 - (y - 9.8) * 1.36; }, "tuileR"); b.boite("brique", w * .5, w * .5 + .8, 11, 15, -5.2, -3.8);
    });
  }

  /* La maison blanche à l'angle de la rue Royale et de la place Richelieu,
     sous son toit en pavillon (carte postale CAP 29). */
  function maisonDAngle(b, c, p, q) {
    function vers(t, d) { var l = Math.hypot(t[0] - c[0], t[1] - c[1]); return [c[0] + (t[0] - c[0]) / l * d, c[1] + (t[1] - c[1]) / l * d]; }
    var u = vers(p, 13.5), v = vers(q, 14.5), d = [u[0] + v[0] - c[0], u[1] + v[1] - c[1]], t = sens([c, u, d, v]), y = 10.8, m = t.reduce(function (s, r) { return [s[0] + r[0] / 4, s[1] + r[1] / 4]; }, [0, 0]), e = rentre(t, -.45);
    cotes(b, t, function (w) {
      var f = []; [4.2, 7.5].forEach(function (k) { [-.62, 0, .62].forEach(function (x) { f.push([F.rect(x * w - .62, x * w + .62, k, k + 2.2), { c: 2, r: 4, p: .2, bois: "cadre", appui: true, tour: .14 }]); }); }); b.facade("cr3", F.rect(-w, w, 0, y), f);
      b.boite("blanc", -w, w, 3.45, 3.65, 0, .18, true); b.boite("blanc", -w - .2, w + .2, y - .35, y, 0, .42, true); b.boite("blanc", -w, w, 6.95, 7.1, 0, .1, true);
      b.boite("boisN", -w + .6, w - 3.4, 2.7, 3.35, 0, .3, true); b.quad("vitrine", [-w + .9, .6, .1], [w - 3.7, .6, .1], [w - 3.7, 2.7, .1], [-w + .9, 2.7, .1], [[0, 0], [1, 0], [1, 1], [0, 1]]); b.boite("boisN", -w + .6, w - 3.4, 0, .6, 0, .16, true); for (var k = 0; k < 5; k++) { var x = -w + .6 + k * (2 * w - 4.2) / 4; b.boite("boisN", x - .1, x + .1, .6, 2.7, 0, .22, true); } b.mur("porte", F.rect(w - 2.4, w - 1.2, 0, 2.5), [], .04);
      b.quad("ens:PRODUITS ALIMENTAIRES DE CHOIX|#26231f|#efe6cf|13", [-w + 1, 2.78, .32], [w - 3.8, 2.78, .32], [w - 3.8, 3.28, .32], [-w + 1, 3.28, .32], [[0, 0], [1, 0], [1, 1], [0, 1]]);
    });
    for (var i = 0; i < 4; i++) { var a = e[(i + 1) % 4], r = e[i]; b.tri("ardoise", [a[0], y, a[1]], [r[0], y, r[1]], [m[0], y + 5.4, m[1]]); }
    b.place(m[0], 0, m[1], .3, function () { b.boite("brique", -1.6, 1.6, y + 3, y + 7.2, -.5, .5); for (var k = 0; k < 6; k++) b.cyl("mitre", -1.3 + k * .52, 0, .14, .11, y + 7.2, y + 8, 7); });
  }
  /* La grande salle aux fenêtres en arc que montre le panorama de 1908, au
     nord de l'église. Nous n'avons pas trouvé à quoi elle servait. */
  var SALLE = [-287, 24];
  function salle(b) {
    b.place(SALLE[0], 0, SALLE[1], .5, function () {
      var l = 12.5, d = 6, y = 8.4; cotes(b, [[-l, -d], [l, -d], [l, d], [-l, d]], function (w) { var n = w > 8 ? 5 : 1, f = []; for (var k = 0; k < n; k++) { var x = -w + (k + .5) * 2 * w / n; f.push([F.arc(x - 1.2, x + 1.2, 4.2, 7.2, 1.2, 9), { c: 3, r: 3, p: .35, bois: "cadre", tableau: "nef", tour: .3, tourMat: "pierreG", verre: "vitre" }]); } b.facade("nef", F.rect(-w, w, 0, y), f); b.boite("pierreG", -w, w, y - .3, y, 0, .3, true); if (n === 1) b.tri("nef", [-w, y, 0], [w, y, 0], [0, y + 5.4, 0]); });
      b.quad("panne", [-l - .3, y - .1, d + .3], [l + .3, y - .1, d + .3], [l + .3, y + 5.5, 0], [-l - .3, y + 5.5, 0]); b.quad("panne", [l + .3, y - .1, -d - .3], [-l - .3, y - .1, -d - .3], [-l - .3, y + 5.5, 0], [l + .3, y + 5.5, 0]);
    });
  }
  var coin = O.P(562, 695), VIDES = [[coin[0], coin[1], 13], [SALLE[0] - 9, SALLE[1] + 5, 8], [SALLE[0] + 9, SALLE[1] - 5, 8]];

  /* ------------------------------------------------ L'hôtel des Postes */
  function postes(b) {
    var p = sens(AA([550, 1037, 589, 1028, 596, 1075, 557, 1084])), c = A(596, 1075), m = "pierreG", hc = 9.8;
    cotes(b, p, function (w) {
      var n = Math.max(3, Math.round(w * 2 / 3.6)), f = [], k, x; for (k = 0; k < n; k++) { x = -w + 2 + (k + .5) * (2 * w - 4) / n; f.push([F.arc(x - .95, x + .95, 1.5, 4.6, .95, 8), { c: 4, r: 4, p: .35, bois: "cadre", tableau: m, tour: .25, tourMat: "pierreG" }], [F.rect(x - .65, x + .65, 6, 8.6), { c: 2, r: 3, p: .3, bois: "cadre", tableau: m }]); }
      b.facade(m, F.rect(-w, w, 0, hc), f); b.boite("pierreO", -w, w, 0, .9, 0, .18, true); [[5, 5.3, .3], [hc - .9, hc - .6, .25], [hc - .25, hc, .6]].forEach(function (q) { b.boite(m, -w - .2, w + .2, q[0], q[1], 0, q[2], true); }); for (k = 0; k <= n; k++) { x = -w + 2 + k * (2 * w - 4) / n; b.boite(m, x - .28, x + .28, 5.3, hc - .9, 0, .16, true); }
    });
    var r = rentre(p, 7.5), q = rentre(p, -.4); for (var i = 0; i < 4; i++) { var j = (i + 1) % 4; b.quad("ardoise", [q[j][0], hc, q[j][1]], [q[i][0], hc, q[i][1]], [r[i][0], hc + 3.4, r[i][1]], [r[j][0], hc + 3.4, r[j][1]]); } plat(b, "ardoise", r, [], hc + 3.4);
    b.place(c[0] + 2.4, 0, c[1] + 2.4, 0, function () { b.cyl(m, 0, 0, 4.6, 4.6, 0, hc, 20); b.cyl("pierreG", 0, 0, 4.75, 4.75, 5, 5.3, 20); b.cyl("pierreG", 0, 0, 5.1, 5.1, hc - .25, hc + .1, 20); b.cyl(m, 0, 0, 4.5, 4.5, hc, hc + 1.3, 20); b.cyl("pierreG", 0, 0, 4.75, 4.75, hc + 1.3, hc + 1.5, 20); b.tour("zinc", 0, hc + 1.4, 0, [[4.6, 0], [4.45, 1.1], [3.9, 2.4], [2.9, 3.6], [1.5, 4.4], [.9, 4.6], [.8, 5.2], [.5, 5.4], [.35, 6], [.5, 6.3], [.05, 7]], 20); for (var k = -1; k < 2; k++) b.place(0, 0, 0, -PI * .75 + k * .62, function () { b.place(0, 0, 4.63, 0, function () { b.boite("pierreG", -.95, .95, 5.8, 8.9, -.3, .06, true); b.quad("vitre", [-.65, 6, .1], [.65, 6, .1], [.65, 8.6, .1], [-.65, 8.6, .1], [[0, 0], [1, 0], [1, 1], [0, 1]]); if (k) { b.boite("pierreG", -.7, .7, 1.6, 4, -.3, .06, true); b.quad("vitre", [-.5, 1.8, .1], [.5, 1.8, .1], [.5, 3.7, .1], [-.5, 3.7, .1], [[0, 0], [1, 0], [1, 1], [0, 1]]); } else { b.boite("pierreG", -1.5, 1.5, 0, 4.4, -.4, .35, true); b.mur("porteV", F.rect(-1, 1, .3, 3.7), [], .37); b.tri("pierreG", [-1.8, 4.5, .4], [1.8, 4.5, .4], [0, 5.6, .4]); } }); }); });
  }

  /* ---------------- La citadelle : le seul morceau de muraille encore debout */
  var REMPART = [1055, 398, 1043, 592, 1000, 612, 1004, 900, 1098, 885, 1185, 1110, 1095, 1050, 820, 1085, 772, 1140, 590, 760, 462, 722, 470, 600, 645, 640, 940, 520, 935, 455];
  function citadelle(b) {
    var l = [], i; for (i = 0; i < REMPART.length; i += 2) l.push(REMPART[i] - 1083 - 6, REMPART[i + 1]);
    var p = sens(AA(l)), h0 = 7.2, r0 = rentre(p, 1.2), r1 = rentre(p, 1.9), r2 = rentre(p, 8.5), r3 = rentre(p, 20), g = A(-82, 757);
    function bande(nom, a, ya, c, yc) { for (var i = 0; i < a.length; i++) { var j = (i + 1) % a.length; b.quad(nom, [a[j][0], ya, a[j][1]], [a[i][0], ya, a[i][1]], [c[i][0], yc, c[i][1]], [c[j][0], yc, c[j][1]]); } }
    bande("rempart", p, -2.8, r0, h0 - 1); bande("pierreO", rentre(p, .95), h0 - 1, r0, h0 - .75); bande("rempart", r0, h0 - .9, r0, h0 + .6); bande("gazon", r0, h0 + .6, r1, h0 + .7); bande("gazon", r1, h0 + .7, rentre(p, 4.5), h0 - .7); bande("gazon", rentre(p, 4.5), h0 - .7, r2, h0 - .7); bande("gazon", r2, h0 - .7, r3, .1); plat(b, "gazon", p, [], -.06);
    /* les chaînes de pierre aux angles */
    p.forEach(function (q, k) { b.cyl("pierreO", r0[k][0] * .5 + q[0] * .5, r0[k][1] * .5 + q[1] * .5, .8, .5, -2.8, h0 + .6, 8); });
    /* la porte et son pont, face à la ville (vers l'est : x diminue) */
    b.place(g[0], 0, g[1], -PI / 2, function () {
      [-4.1, 4.1].forEach(function (x) { b.boite("rempart", x - 2.1, x + 2.1, -2.8, 9, -5, 2.6); for (var k = 0; k < 16; k++) [-1, 1].forEach(function (s) { b.boite("pierreO", x + s * 1.85 - .32, x + s * 1.85 + .32, -.2 + k * .58, .2 + k * .58, 2.5, 2.72, true); }); b.boite("pierreG", x - 2.35, x + 2.35, 9, 9.35, -2.1, 2.85);
        var v = [[2.25, 9.35], [1.5, 9.75], [.95, 10.5], [.65, 11.5], [.6, 12]]; v.forEach(function (a, n) { var c = v[n + 1]; if (c) for (var e = 0; e < 4; e++) b.place(x, 0, .4, e * PI / 2, function () { b.quad("pierreO", [-a[0], a[1], a[0]], [a[0], a[1], a[0]], [c[0], c[1], c[0]], [-c[0], c[1], c[0]]); }); }); b.boite("pierreG", x - .75, x + .75, 12, 12.25, -.35, 1.15); b.tour("pierreG", x, 12.2, .4, [[.2, 0], [.62, .35], [.78, .8], [.62, 1.25], [.02, 1.55]], 14); });
      b.facade("rempart", [[-2, -.1], [2, -.1], [2, 9.6], [1.4, 10.6], [-1.4, 10.6], [-2, 9.6]], [[F.arc(-1.5, 1.5, 0, 3.9, 1.1, 10), { verre: "noir", p: 3, tableau: "pierreO" }]]); b.encadre(F.arc(-1.5, 1.5, 0, 3.9, 1.1, 10), .6, "pierreO", .2); b.boite("pierreO", -1.5, 1.5, 4.7, 6.3, 0, .18, true); b.boite("rempart", -1.5, 1.5, 7.6, 8.9, 0, .7, true); for (var k = 0; k < 4; k++) b.boite("pierreO", -1.35 + k * .78, -1 + k * .78, 7.1, 7.6, 0, .7, true); [-1.75, 1.75].forEach(function (x) { b.boite("noir", x - .17, x + .17, 4.5, 8.8, 0, .05, true); });
      b.boite("rempart", -1.7, 1.7, 9, 13, -3.4, 0); [0, 1, 2, 3].forEach(function (e) { b.place(0, 0, -1.7, e * PI / 2, function () { b.tri("ardoise", [-1.95, 13, 1.95], [1.95, 13, 1.95], [0, 16, 0]); }); });
      b.boite("pave", -2.2, 2.2, -.35, .05, 0, 46); [-2.2, 2.2].forEach(function (x) { b.boite("fer", x - .04, x + .04, 1, 1.08, 2.6, 46); for (var n = 0; n < 24; n++) b.place(x, 0, 3.5 + n * 1.85, PI / 2, function () { b.boite("fer", -.03, .03, 0, 1.05, -.03, .03); b.latte("fer", [-.9, .1], [.9, 1], .05, -.01, .01); b.latte("fer", [-.9, 1], [.9, .1], .05, -.01, .01); }); }); for (k = 0; k < 7; k++) b.boite("pierreO", -2, 2, -3, -.35, 5 + k * 6.2, 6.3 + k * 6.2);
    });
    /* les casernes : leur nombre et leur place exacte sont devinés */
    [[-190, 690, 14, 62], [-235, 800, 14, 74], [-205, 930, 62, 13], [-290, 740, 13, 56]].forEach(function (q) { var c = A(q[0], q[1]); b.place(c[0], 0, c[1], .2, function () { long2(b, q[2] / 2, q[3] / 2); }); });
    for (i = 0; i < 14; i++) { var q = A(-150 - 190 * h(), 660 + 380 * h()); if (dedans(q[0], q[1], r3)) b.arbres.push([q[0], q[1], entre(8, 11)]); }
  }
  /* un long bâtiment à toit en croupe : caserne, magasin, entrepôt */
  function long2(b, a, c, y, mur, toit) {
    y = y || 8.4; mur = mur || "cr2"; toit = toit || "ardoise"; var p = [[-a, -c], [a, -c], [a, c], [-a, c]], m = Math.min(a, c), e = m * .62, f = a > c ? [[-a + m, 0], [a - m, 0]] : [[0, -c + m], [0, c - m]];
    cotes(b, p, function (w) { var n = Math.round(w * 2 / 3.4), k; b.quad(mur, [-w, 0, 0], [w, 0, 0], [w, y, 0], [-w, y, 0]); b.boite("blanc", -w, w, y - .25, y, 0, .3, true); for (k = 0; k < n; k++) [1.1, y / 2 + .5].forEach(function (v) { var x = -w + (k + .5) * 2 * w / n; b.quad("blanc", [x - .62, v - .1, .03], [x + .62, v - .1, .03], [x + .62, v + 2, .03], [x - .62, v + 2, .03]); b.quad(h() < .2 ? "vitreA" : "vitre", [x - .48, v, .05], [x + .48, v, .05], [x + .48, v + 1.9, .05], [x - .48, v + 1.9, .05], [[0, 0], [1, 0], [1, 1], [0, 1]]); }); });
    var g = f[0], d = f[1], t = y + e, A0 = [-a - .3, y, -c - .3], A1 = [a + .3, y, -c - .3], A2 = [a + .3, y, c + .3], A3 = [-a - .3, y, c + .3], G = [g[0], t, g[1]], D = [d[0], t, d[1]];
    if (a > c) { b.quad(toit, A1, A0, G, D); b.quad(toit, A3, A2, D, G); b.tri(toit, A0, A3, G); b.tri(toit, A2, A1, D); } else { b.quad(toit, A0, A3, D, G); b.quad(toit, A2, A1, G, D); b.tri(toit, A1, A0, G); b.tri(toit, A3, A2, D); }
  }
  /* les magasins généraux : de longs hangars de brique, pignon contre pignon */
  function hangar(b, l) {
    var p = sens(AA(l)), y = entre(7, 8.5);
    cotes(b, p, function (w) { b.quad("brique", [-w, 0, 0], [w, 0, 0], [w, y, 0], [-w, y, 0]); var n = Math.round(w * 2 / 9), k; for (k = 0; k < n; k++) { var x = -w + (k + .5) * 2 * w / n; b.tri("brique", [x - w / n, y, 0], [x + w / n, y, 0], [x, y + 2.6, 0]); b.mur(k % 2 ? "boisN" : "boisV", F.arc(x - 1.5, x + 1.5, 0, 3.8, .5, 5), [], .05); b.boite("pierreG", x - w / n - .25, x - w / n + .25, 0, y, 0, .2, true); } });
    plat(b, "zinc", p, [], y + .3);
  }

  /* ------------------------------------------------------ Le parc Richelieu */
  function parc(b) {
    plat(b, "gazon", PARC, [], .06); O.trottoir(b, rentre(PARC, -3), .05); var i, r = rentre(PARC, 9), c = PARC.reduce(function (s, q) { return [s[0] + q[0] / 5, s[1] + q[1] / 5]; }, [0, 0]);
    ruban(b, "allee", r.concat([r[0]]), 3.4, .09); r.forEach(function (q) { ruban(b, "allee", [q, c], 2.6, .085); }); b.disque("allee", c[0], c[1], 0, 13, .1, 28); b.disque("gazon", c[0], c[1], 0, 7, .13, 24);
    b.cyl("blanc", c[0], c[1], 1.4, 1.2, 0, 1.2, 8); b.cyl("blanc", c[0], c[1], .7, .6, 1.2, 3.2, 8); O.buste(b, c[0], 3.2, c[1]);
    var n0 = b.arbres.length; for (i = 0; i < 400 && b.arbres.length < n0 + 130; i++) { var x = c[0] + (h() - .5) * 270, z = c[1] + (h() - .5) * 170; if (!dedans(x, z, rentre(PARC, 3)) || Math.hypot(x - c[0], z - c[1]) < 15) continue; if (b.arbres.every(function (q) { return Math.hypot(q[0] - x, q[1] - z) > 7.5; })) b.arbres.push([x, z, entre(8, 14)]); }
    cotes(b, rentre(PARC, -.4), function (w) { b.boite("fer", -w, w, 1.2, 1.25, -.02, .02); for (var k = 0, n = Math.round(w * 2 / .9); k <= n; k++) b.boite("fer", -w + k * 2 * w / n - .02, -w + k * 2 * w / n + .02, .05, 1.35, -.02, .02, true); });
  }

  /* ----------------------------- Les îlots ajoutés, sur la vue aérienne */
  var EST = [
    [200, 405, 300, 378, 372, 690, 300, 712], [322, 345, 385, 332, 500, 672, 398, 700], [345, 722, 498, 690, 530, 860, 415, 880], [405, 300, 585, 262, 548, 600, 512, 612],
    [630, 258, 690, 215, 770, 310, 772, 400, 635, 425, 615, 410], [615, 455, 798, 430, 832, 558, 612, 588], [602, 632, 690, 608, 738, 808, 592, 848, 578, 780], [722, 606, 832, 575, 880, 715, 768, 775], [578, 870, 745, 838, 785, 988, 645, 1030, 604, 960], [785, 818, 895, 792, 910, 830, 888, 975, 828, 985], [762, 1030, 872, 1012, 838, 1295, 795, 1285, 675, 1075], [535, 1092, 605, 1068, 738, 1318, 535, 1270], [415, 912, 490, 892, 512, 1088, 435, 1110]
  ].map(function (l) { return l.map(function (v, i) { return i % 2 ? v / 1.6 + 50 : v / 1.6 + 850; }); });
  var SUD = [
    [655, 1100, 790, 1108, 795, 1192, 675, 1192], [815, 1112, 945, 1115, 920, 1188, 815, 1192], [1053, 950, 1150, 881, 1150, 1020, 1075, 1045], [1085, 1068, 1145, 1058, 1135, 1138, 1115, 1148], [1168, 870, 1290, 890, 1300, 918, 1250, 950, 1163, 980], [1200, 1038, 1310, 932, 1345, 965, 1242, 1072], [1155, 1050, 1188, 1050, 1228, 1085, 1180, 1138, 1155, 1128],
    [235, 1022, 372, 1012, 374, 1150, 330, 1135, 262, 1075], [395, 1022, 495, 1018, 478, 1095, 440, 1135, 396, 1148], [475, 1120, 582, 1100, 602, 1180, 450, 1185], [255, 832, 322, 818, 340, 938, 275, 952], [930, 815, 1022, 790, 1035, 832, 945, 858], [1042, 785, 1078, 776, 1088, 818, 1052, 828], [925, 765, 1038, 737, 1048, 772, 938, 802], [1046, 668, 1084, 655, 1098, 742, 1054, 758]];
  var NORD = [[925, 232, 958, 226, 985, 275, 950, 286], [985, 225, 1040, 212, 1056, 246, 1008, 260], [1070, 200, 1200, 178, 1204, 200, 1088, 230], [1050, 72, 1128, 100, 1120, 140, 1086, 150], [1142, 97, 1205, 120, 1222, 150, 1195, 178, 1108, 192, 1100, 168, 1130, 150]];
  var COURGAIN = []; (function () { for (var i = 0; i < 6; i++) { var x = 672 + i * 27, y = 62 + i * 1.5; COURGAIN.push([x, y, x + 15, y - 2, x + 21, 178 - i * 4, x + 6, 181 - i * 4]); } for (i = 0; i < 5; i++) { x = 690 + i * 34; COURGAIN.push([x, -32 + i * 4, x + 20, -36 + i * 4, x + 27, 34 + i * 4, x + 7, 40 + i * 4]); } })();
  var HANGARS = [[1090, 42, 1150, 24, 1290, 78, 1262, 108], [1310, 118, 1345, 100, 1415, 205, 1380, 225], [1385, 250, 1428, 238, 1455, 345, 1412, 352], [1418, 372, 1462, 365, 1485, 470, 1440, 478], [1445, 498, 1492, 490, 1508, 600, 1460, 606], [1448, 640, 1512, 655, 1500, 760, 1430, 755], [1395, 790, 1495, 785, 1440, 890, 1385, 905]];
  var MURS_OUEST = [[152, 480, 174, 477, 184, 590, 164, 595], [176, 628, 194, 625, 206, 690, 188, 695], [202, 905, 224, 900, 232, 985, 212, 990]];

  return {
    A: A, dedans: dedans, rentre: rentre, ilots: { est: EST, sud: SUD, nord: NORD, courgain: COURGAIN },
    taches: function (b, ilot, graine) {
      return [function () { graine(31); paysage(b); }, function () { notreDame(b); }, function () { phare(b); egliseDuCourgain(b); postes(b); }, function () { graine(41); citadelle(b); }, function () { parc(b); MURS_OUEST.forEach(function (l) { var p = AA(l), c = p.reduce(function (s, q) { return [s[0] + q[0] / 4, s[1] + q[1] / 4]; }, [0, 0]); b.place(c[0], 0, c[1], .08, function () { long2(b, 7, Math.hypot(p[1][0] - p[2][0], p[1][1] - p[2][1]) / 2, 8, "brique", "panne"); }); }); }, function () { HANGARS.forEach(function (l) { hangar(b, l); }); },
        function () { graine(51); EST.forEach(function (l) { ilot(b, l, A); }); }, function () { graine(61); SUD.concat(NORD).forEach(function (l) { ilot(b, l, A); }); }, function () { graine(71); COURGAIN.forEach(function (l) { ilot(b, l, A, null, true); }); }];
    },
    plat: plat, guise: hotelDeGuise, maisonDAngle: maisonDAngle, salle: salle, vides: VIDES
  };
};
