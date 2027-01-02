/* ==========================================================================
   calais-facades.js — les façades détaillées de Calais-Nord

   Un seul outil, mur(), dessine n'importe quelle façade de ville : fenêtres en
   retrait avec petits-bois, encadrements, volets, balcons, bandeaux, corniches,
   boutiques, stores… On lui dit seulement combien d'étages et de travées, et
   dans quel goût. Les réglages des maisons connues viennent des cartes postales
   anciennes ; les autres sont tirés au hasard dans le même esprit.
   ========================================================================== */
window.Facades = function (O) {
  "use strict";
  var F = window.Formes, PI = Math.PI, h = O.h, entre = O.entre, parmi = O.parmi, UV = [[0, 0], [1, 0], [1, 1], [0, 1]];
  function plan(b, m, x0, x1, y0, y1, z, uv) { b.quad(m, [x0, y0, z], [x1, y0, z], [x1, y1, z], [x0, y1, z], uv); }
  /* un mur plein, percé de rangées de fenêtres : rang = [y0, y1, [[x0, x1]…]] */
  function percer(b, m, l, y0, y1, rangs) {
    var y = y0; rangs.forEach(function (r) { if (r[0] > y + .01) plan(b, m, -l, l, y, r[0], 0); var x = -l; r[2].forEach(function (q) { if (q[0] > x + .005) plan(b, m, x, q[0], r[0], r[1], 0); x = q[1]; }); if (x < l - .005) plan(b, m, x, l, r[0], r[1], 0); y = r[1]; });
    if (y < y1 - .01) plan(b, m, -l, l, y, y1, 0);
  }
  /* une fenêtre rectangulaire : vitre à petits-bois, tableau, encadrement */
  function fenetre(b, x, q, y0, y1, o) {
    var z = -.17, s = .05, t = o.tour || 0, m = o.mou, x0 = x - q, x1 = x + q;
    plan(b, h() < .5 ? "fenA" : "fen", x0, x1, y0, y1, z, UV);
    b.quad(m, [x0, y0, s], [x0, y0, z], [x0, y1, z], [x0, y1, s]); b.quad(m, [x1, y0, z], [x1, y0, s], [x1, y1, s], [x1, y1, z]); b.quad(m, [x0, y1, z], [x1, y1, z], [x1, y1, s], [x0, y1, s]);
    if (t) {
      plan(b, m, x0 - t, x0, y0, y1, s); plan(b, m, x1, x1 + t, y0, y1, s); plan(b, m, x0 - t, x1 + t, y1, y1 + t * 1.25, s);
      b.quad(m, [x0 - t, y0, 0], [x0 - t, y0, s], [x0 - t, y1 + t, s], [x0 - t, y1 + t, 0]); b.quad(m, [x1 + t, y0, s], [x1 + t, y0, 0], [x1 + t, y1 + t, 0], [x1 + t, y1 + t, s]);
    }
    if (o.cle) b.boite(m, x - .13, x + .13, y1 - .02, y1 + t * 1.25 + .12, 0, .11, true);
    if (o.chapeau) b.boite(m, x0 - t - .1, x1 + t + .1, y1 + t * 1.25, y1 + t * 1.25 + .12, 0, .2, true);
    if (o.fronton) { var a = y1 + t * 1.25 + .12; b.tri(m, [x0 - t - .1, a, .16], [x1 + t + .1, a, .16], [x, a + .42, .16]); b.quad(m, [x0 - t - .1, a, 0], [x0 - t - .1, a, .18], [x, a + .44, .18], [x, a + .44, 0]); b.quad(m, [x1 + t + .1, a, .18], [x1 + t + .1, a, 0], [x, a + .44, 0], [x, a + .44, .18]); }
    b.boite(m, x0 - t - .06, x1 + t + .06, y0 - .12, y0, 0, .15, true);
    if (o.volets) [-1, 1].forEach(function (k) { var c = x + k * (q + t + .03 + q * .5), d = q * .5; plan(b, o.volets, c - d, c + d, y0, y1, .07, [[0, 0], [1, 0], [1, 2], [0, 2]]); var e = c + k * d; b.quad(o.volets, [e, y0, 0], [e, y0, .07], [e, y1, .07], [e, y1, 0]); });
    if (o.appuiFer) { plan(b, "ferro", x0, x1, y0, y0 + .5, .02, [[0, 0], [q * 3, 0], [q * 3, 1], [0, 1]]); }
  }
  /* un balcon de fer forgé sur sa dalle de pierre */
  function balcon(b, x0, x1, y, m) {
    var s = .62, H = .95, n = (x1 - x0) / .6; b.boite(m, x0 - .1, x1 + .1, y - .16, y, 0, s + .06, true); [x0 + .15, x1 - .15].forEach(function (x) { b.boite(m, x - .1, x + .1, y - .5, y - .16, 0, .38, true); });
    plan(b, "ferro", x0, x1, y, y + H, s, [[0, 0], [n, 0], [n, 1], [0, 1]]); [x0, x1].forEach(function (x) { b.quad("ferro", [x, y, 0], [x, y, s], [x, y + H, s], [x, y + H, 0], UV); }); b.boite("fer", x0 - .03, x1 + .03, y + H, y + H + .05, s - .04, s + .03, true);
  }
  /* la boutique : soubassement, pilastres, vitrines, porte, enseigne, store */
  function boutique(b, a, z, y, o) {
    var m = o.m || "boisV", ye = y - .62, n = Math.max(2, Math.round((z - a) / 1.7)), p = o.porte === undefined ? Math.floor(n / 2) : o.porte, i;
    for (i = 0; i <= n; i++) { var x = a + i * (z - a) / n; b.boite(m, x - .08, x + .08, 0, ye, 0, .2, true); if (i === n) break; var u = x + .08, v = a + (i + 1) * (z - a) / n - .08;
      if (i === p) { b.quad("porteB", [u, 0, .02], [v, 0, .02], [v, 2.2, .02], [u, 2.2, .02], UV); plan(b, "etalage", u, v, 2.2, ye, .02, [[0, .7], [.4, .7], [.4, 1], [0, 1]]); }
      else { b.boite(m, u, v, 0, .55, 0, .14, true); plan(b, m, u + .12, v - .12, .1, .46, .17); var d = h() * .6; plan(b, "etalage", u, v, .55, ye, .07, [[d, 0], [d + .4, 0], [d + .4, 1], [d, 1]]); } }
    b.boite(m, a - .1, z + .1, ye, y - .1, 0, .28, true); b.boite(m, a - .16, z + .16, y - .1, y + .02, 0, .42, true);
    if (o.t) enseigne(b, o.t, a + .1, z - .1, ye + .05, y - .15, .3); else if (!o.nu) { var k = Math.floor(h() * 32), c = k % 2, r = Math.floor(k / 2), L = Math.min(z - a - .3, 4.6) / 2, M = (a + z) / 2; plan(b, "panneaux", M - L, M + L, ye + .06, y - .15, .3, [[c / 2, 1 - (r + 1) / 16], [(c + 1) / 2, 1 - (r + 1) / 16], [(c + 1) / 2, 1 - r / 16], [c / 2, 1 - r / 16]]); }
    if (o.store) { var h0 = 2.25, s = o.sortie || 1.5; b.quad(o.store, [a, h0, s], [z, h0, s], [z, ye, .26], [a, ye, .26], [[0, 0], [(z - a) / 2, 0], [(z - a) / 2, 1], [0, 1]]); plan(b, o.store, a, z, h0 - .22, h0, s, [[0, 0], [(z - a) / 2, 0], [(z - a) / 2, .2], [0, .2]]); [a, z].forEach(function (x) { b.tri(o.store, [x, h0, s], [x, ye, .26], [x, h0, .26]); }); }
  }
  function enseigne(b, t, x0, x1, y0, y1, z) { plan(b, "ens:" + t + "|" + ((x1 - x0) / (y1 - y0)).toFixed(1), x0, x1, y0, y1, z, UV); }
  /* un rez-de-chaussée d'habitation : porte, imposte, fenêtres, soubassement */
  function habitation(b, l, y, o) {
    var n = Math.max(2, o.n), p = o.porte === undefined ? (h() < .5 ? 0 : n - 1) : o.porte, r = [], i, pas = 2 * l / n, q = Math.min(.52, pas * .25), y0 = 1, y1 = y - .75; for (i = 0; i < n; i++) { var x = -l + (i + .5) * pas; r.push([x - q, x + q]); }
    percer(b, o.murB || o.mur, l, 0, y, [[y0, y1, r]]);
    for (i = 0; i < n; i++) { x = -l + (i + .5) * pas; if (i === p) { b.quad("porteB", [x - q - .02, 0, .02], [x + q + .02, 0, .02], [x + q + .02, 2.15, .02], [x - q - .02, 2.15, .02], UV); plan(b, "fen", x - q, x + q, 2.15, y1, .02, [[0, .75], [1, .75], [1, 1], [0, 1]]); [-1, 1].forEach(function (s) { b.boite(o.mou, x + s * (q + .1) - .1, x + s * (q + .1) + .1, 0, y1, 0, .1, true); }); b.boite(o.mou, x - q - .3, x + q + .3, y1, y1 + .22, 0, .2, true); b.boite("pierreO", x - q - .2, x + q + .2, 0, .16, 0, .42, true); } else fenetre(b, x, q, y0, y1, { mou: o.mou, tour: o.tour, volets: pas > 2.1 ? o.voletsB : 0 }); }
    b.boite("pierreO", -l, l, 0, .55, 0, .07, true);
  }
  /* LA façade. Origine : milieu, au sol. o.y hauteur du mur, o.rez hauteur du
     rez-de-chaussée, o.e étages, o.n travées ; le reste est facultatif. */
  function mur(b, l, o) {
    var y = o.y, r0 = o.rez || 3.4, e = o.e === undefined ? 2 : o.e, n = o.n || Math.max(1, Math.round(2 * l / 2.3)), m = o.mur, mou = o.mou || "blanc", pas = (y - r0 - .45) / e, larg = 2 * l / n, q = o.q || Math.min(.56, larg * (o.volets ? .17 : .25)), rangs = [], k, i;
    for (k = 0; k < e; k++) { var y0 = r0 + k * pas + (o.hautes ? .28 : .55), y1 = r0 + (k + 1) * pas - .38, xs = []; for (i = 0; i < n; i++) { var x = -l + (i + .5) * larg; xs.push([x - q, x + q]); } rangs.push([y0, y1, xs]); }
    percer(b, m, l, r0, y, rangs);
    rangs.forEach(function (r, k) { r[2].forEach(function (c, i) { var bow = o.bow && o.bow.indexOf(k + ":" + i) >= 0; fenetre(b, (c[0] + c[1]) / 2, q, r[0], r[1], { mou: mou, tour: o.tour === undefined ? .15 : o.tour, cle: o.cle, chapeau: o.chapeau && k === 0, fronton: o.fronton && k === 0, volets: bow ? 0 : o.volets, appuiFer: o.appuiFer && !(o.balcons || []).some(function (t) { return t[0] === k; }) }); }); });
    (o.balcons || []).forEach(function (t) { var a = -l + (t[1] + .5) * larg - q - .3, c = -l + (t[2] + .5) * larg + q + .3; balcon(b, a, c, rangs[t[0]][0] - .12, mou); });
    for (k = 1; k < e; k++) if (o.bandeaux !== false) b.boite(mou, -l, l, r0 + k * pas - .07, r0 + k * pas + .07, 0, .09, true);
    b.boite(mou, -l, l, r0 - .08, r0 + .1, 0, .14, true);
    if (o.chaines) for (k = 0; r0 + k * .42 < y - .5; k++) [-1, 1].forEach(function (s) { var a = k % 2 ? .28 : .46; plan(b, mou, s > 0 ? l - a : -l, s > 0 ? l : -l + a, r0 + .12 + k * .42, r0 + .5 + k * .42, .035); });
    if (o.pilastres) for (i = 0; i <= n; i++) { var u = Math.max(-l + .16, Math.min(l - .16, -l + i * larg)); b.boite(mou, u - .16, u + .16, r0 + .1, y - .5, 0, .1, true); b.boite(mou, u - .22, u + .22, y - .72, y - .5, 0, .16, true); }
    if (o.denticules) for (k = Math.round(l * 2 / .5), i = 0; i < k; i++) { u = -l + (i + .5) * 2 * l / k; b.boite(mou, u - .1, u + .1, y - .48, y - .3, 0, .22, true); }
    b.boite(mou, -l, l, y - .5, y - .36, 0, .12, true); b.boite(mou, -l, l, y - .28, y, 0, o.corniche || .34, true); b.boite("zinc", -l, l, y, y + .1, .14, (o.corniche || .34) + .06, true);
    if (o.descente) b.boite("zinc", o.descente * (l - .12) - .05, o.descente * (l - .12) + .05, 0, y - .3, .1, .2, true);
    if (o.bout) { plan(b, m, -l, l, 0, r0, 0); var a = o.bout.a === undefined ? -l + .2 : o.bout.a, z = o.bout.b === undefined ? l - .2 : o.bout.b; boutique(b, a, z, r0 - .1, o.bout); if (o.bout.allee) { u = o.bout.allee > 0 ? l - .65 : -l + .65; b.quad("porteB", [u - .45, 0, .03], [u + .45, 0, .03], [u + .45, 2.3, .03], [u - .45, 2.3, .03], UV); } } else if (o.plein) plan(b, m, -l, l, 0, r0, 0); else habitation(b, l, r0, { n: n, mur: m, murB: o.murB, mou: mou, tour: o.tour === undefined ? .15 : o.tour, voletsB: o.voletsB, porte: o.porte });
    (o.ens || []).forEach(function (t) { enseigne(b, t[0], t[1], t[2], t[3], t[4], .12); });
  }
  /* --- Les toits ------------------------------------------------------- */
  function lucarne(b, x, y, zf, toit, grande) {
    var l = grande ? .62 : .5, H = grande ? 1.55 : 1.05, z = zf(y) + .06, yh = y + H;
    plan(b, "cadre", x - l, x + l, y, yh, z); plan(b, h() < .4 ? "fenA" : "fen", x - l + .12, x + l - .12, y + .14, yh - .1, z + .02, [[0, 0], [1, 0], [1, .5], [0, .5]]);
    [1, -1].forEach(function (s) { b.tri("zinc", [x + s * l, y, z], [x + s * l, yh, z], [x + s * l, yh, zf(yh)]); b.quad(toit, [x, yh + .42, z + .15], [x + s * (l + .16), yh - .04, z + .15], [x + s * (l + .16), yh - .04, zf(yh)], [x, yh + .42, zf(yh + .42)]); }); b.tri("cadre", [x - l, yh, z], [x + l, yh, z], [x, yh + .42, z]);
  }
  function souche(b, x, z, y0, y1, a, c) { b.boite("brique", x - a, x + a, y0, y1, z - c, z + c, false); b.boite("pierreO", x - a - .07, x + a + .07, y1 - .16, y1, z - c - .07, z + c + .07); for (var n = Math.max(2, Math.round(Math.max(a, c) * 2 / .42)), i = 0; i < n; i++) { var u = ((i + .5) / n - .5) * 2; b.cyl("mitre", x + (a > c ? u * a * .92 : 0), z + (a > c ? 0 : u * c * .92), .13, .1, y1, y1 + .5 + .25 * (i % 2), 5); } }
  function deuxPans(b, l, d, y, hr, t, o) {
    var zf = .36, zr = -d / 2, k = hr / (zf - zr), fx = function (v) { return zf - (v - y - .05) / k; }, y0 = y + .05;
    b.quad(t, [-l, y0, zf], [l, y0, zf], [l, y + hr, zr], [-l, y + hr, zr]); b.quad(t, [l, y0, -d - .2], [-l, y0, -d - .2], [-l, y + hr, zr], [l, y + hr, zr]); b.boite("mitre", -l, l, y + hr - .05, y + hr + .08, zr - .12, zr + .12);
    [[l, 1], [-l, -1]].forEach(function (s) { if (s[1] > 0) b.tri("brique", [l, y, 0], [l, y, -d], [l, y + hr, zr]); else b.tri("brique", [-l, y, -d], [-l, y, 0], [-l, y + hr, zr]); });
    (o.lucarnes || []).forEach(function (x) { lucarne(b, x, y + .35, fx, t); }); return fx;
  }
  /* un comble brisé : pan raide percé de lucarnes, puis terrasson */
  function brise(b, l, d, y, hr, t, o) {
    var z0 = .1, z1 = -1.15, yb = y + hr, zr = -d / 2, yr = yb + 1.1, fx = function (v) { return z0 - (v - y) / hr * (z0 - z1); };
    b.quad(t, [-l, y, z0], [l, y, z0], [l, yb, z1], [-l, yb, z1]); b.quad("zinc", [-l, yb, z1], [l, yb, z1], [l, yr, zr], [-l, yr, zr]); b.quad("zinc", [l, yb, -d - z1], [-l, yb, -d - z1], [-l, yr, zr], [l, yr, zr]); b.quad(t, [l, y, -d], [-l, y, -d], [-l, yb, -d - z1], [l, yb, -d - z1]); b.boite("zinc", -l, l, yb - .08, yb + .08, z1 - .02, z1 + .14, true);
    [-1, 1].forEach(function (s) { var p = [[s * l, y, 0], [s * l, y, -d], [s * l, yb, -d - z1], [s * l, yr, zr], [s * l, yb, z1]]; b.poly("brique", s > 0 ? p : p.reverse()); });
    (o.lucarnes || []).forEach(function (x) { lucarne(b, x, y + .25, fx, t, true); }); return yr;
  }
  /* le corps de la maison, derrière la façade */
  function corps(b, l, d, y) { b.quad("brique", [l, 0, -d], [-l, 0, -d], [-l, y, -d], [l, y, -d]); b.quad("brique", [l, 0, 0], [l, 0, -d], [l, y, -d], [l, y, 0]); b.quad("brique", [-l, 0, -d], [-l, 0, 0], [-l, y, 0], [-l, y, -d]); }
  /* Une maison entière dans une rangée. */
  function maison(b, l, o) {
    var d = o.d || 8.5, y = o.y; mur(b, l, o); corps(b, l, d, y); var haut = y + (o.hr || 3.4);
    if (o.brise) haut = brise(b, l, d, y, o.hr || 2.9, "ardoise", o); else deuxPans(b, l, d, y, o.hr || 3.4, o.toit || "panne", o);
    (o.chem || [1]).forEach(function (s) { souche(b, s * (l - .36), -d / 2 + .3, y, haut + 1.3, .34, o.gros || .8); });
  }
  /* Une maison tirée au hasard. rue : 2 = rue Royale, 1 = rue commerçante, 0 = rue tranquille */
  function hasardeuse(w, rue) {
    var t = h(), br = t < (rue === 2 ? .18 : .36), royale = rue === 2, e = royale ? (h() < .75 ? 3 : 2) : h() < .62 ? 2 : h() < .3 ? 1 : 3, rez = royale ? entre(3.5, 3.9) : entre(3.1, 3.6), n = Math.max(2, Math.round(w / (royale ? 2.2 : 2.45))), y = rez + e * entre(2.75, 3.15) + .45, l = w / 2;
    var o = { y: y, rez: rez, e: e, n: n, mur: br ? parmi(["brique", "brique", "briqueJ"]) : parmi(royale ? ["cr1", "cr3", "cr3", "cr4", "cr2", "cr6", "pierreG"] : ["cr1", "cr2", "cr3", "cr4", "cr5", "cr6"]), mou: br ? parmi(["pierreG", "blanc"]) : parmi(["blanc", "cr3", "pierreG"]), d: entre(7.8, 9), hr: entre(3, 4.1), toit: h() < .6 ? "panne" : "ardoise", descente: h() < .5 ? 1 : -1, corniche: entre(.28, .45) };
    if (br) { o.cle = h() < .6; o.chaines = h() < .7; o.denticules = h() < .4; } else { o.chapeau = h() < .45; o.volets = !o.chapeau && h() < .5 ? parmi(["voletP", "voletP2", "voletP3"]) : 0; o.chaines = h() < .25; }
    if (!o.volets) o.appuiFer = h() < .55; o.voletsB = h() < .5 ? parmi(["voletP", "voletP2", "voletP3"]) : 0; o.hautes = royale || h() < .3;
    if (royale && h() < .45 || h() < .1) o.balcons = [n > 2 && h() < .6 ? [0, 0, n - 1] : [0, Math.floor(n / 2), Math.floor(n / 2)]];
    if (h() < (royale ? .2 : .07)) { o.brise = true; o.hr = 2.7; }
    o.lucarnes = h() < .7 ? (w > 6 && h() < .6 ? [-l * .48, l * .48] : [0]) : []; o.chem = h() < .55 ? [1] : [1, -1];
    if (rue && h() < (royale ? .97 : .75) || h() < .14) o.bout = { m: parmi(["boisV", "boisN", "boisR", "boisB", "boisN"]), store: h() < (royale ? .5 : .25) ? parmi(["storeE", "storeR", "storeE"]) : 0, allee: w > 6.4 && h() < .5 ? 1 : 0 }; if (o.bout && o.bout.allee) o.bout.b = l - 1.3;
    return o;
  }
  /* Les maisons basses des pêcheurs : chaux, soubassement goudronné, volets. */
  function pecheur(b, l) {
    var y = entre(3.3, 3.8), et = h() < .3, H = et ? y + 2.5 : y, d = 4.9, m = h() < .45 ? "brique" : parmi(["cr1", "cr3", "cr4", "cr6"]), n = l > 3.2 ? 3 : 2, p = Math.floor(h() * n), v = h() < .7 ? parmi(["voletP", "voletP2", "voletP3"]) : 0, pas = 2 * l / n, r = [], i; for (i = 0; i < n; i++) { var x = -l + (i + .5) * pas; r.push([x - .43, x + .43]); }
    percer(b, m, l, 0, H, [[.95, 2.35, r]].concat(et ? [[y + .25, y + 1.65, r]] : [])); for (i = 0; i < n; i++) { x = -l + (i + .5) * pas; if (i === p) { b.quad("porteB", [x - .44, 0, .02], [x + .44, 0, .02], [x + .44, 2.1, .02], [x - .44, 2.1, .02], UV); plan(b, "fen", x - .43, x + .43, 2.1, 2.36, .02, [[0, .8], [1, .8], [1, 1], [0, 1]]); b.boite("pierreO", x - .5, x + .5, 0, .14, 0, .34, true); } else fenetre(b, x, .43, .95, 2.35, { mou: "blanc", tour: .09, volets: pas > 1.9 ? v : 0 }); if (et) fenetre(b, x, .43, y + .25, y + 1.65, { mou: "blanc", tour: .09 }); }
    plan(b, "noir", -l, l, 0, .48, .025); b.boite("blanc", -l, l, H - .14, H, 0, .2, true); corps(b, l, d, H); deuxPans(b, l, d, H, 2.5, h() < .85 ? "panne" : "ardoise", { lucarnes: !et && h() < .6 ? [0] : [] }); souche(b, l - .32, -d / 2, H, H + 3.4, .28, .42);
  }
  /* Un bâtiment d'angle : c le coin, p et q les bouts des deux rues, l1 et l2
     les longueurs bâties. o.a et o.b : les deux façades. Rend le toit. */
  function angle(b, c, p, q, o) {
    function vers(t, d) { var l = Math.hypot(t[0] - c[0], t[1] - c[1]); return [c[0] + (t[0] - c[0]) / l * d, c[1] + (t[1] - c[1]) / l * d]; }
    var u = vers(p, o.l1), v = vers(q, o.l2), d = [u[0] + v[0] - c[0], u[1] + v[1] - c[1]], t = [c, u, d, v], s = 0, i; for (i = 0; i < 4; i++) { var g = t[(i + 1) % 4]; s += t[i][0] * g[1] - g[0] * t[i][1]; } var noms = ["a", "", "", "b"]; if (s < 0) { t.reverse(); noms = ["", "", "a", "b"]; } /* côtés : c-u = a, v-c = b */
    for (i = 0; i < 4; i++) (function (i) { b.pan(t[(i + 1) % 4], t[i], function (w) { var f = o[noms[i]]; if (f) mur(b, w, f); else if (o.dos) mur(b, w, o.dos); else plan(b, "brique", -w, w, 0, o.y, 0); if (noms[i] && o.fn) o.fn(b, w, noms[i]); }); })(i);
    var m = [(c[0] + d[0]) / 2, (c[1] + d[1]) / 2], y = o.y;
    function ret(k) { return t.map(function (r) { var x = m[0] - r[0], z = m[1] - r[1], l = Math.hypot(x, z); return [r[0] + x / l * k * 1.38, r[1] + z / l * k * 1.38]; }); }
    function bande(mat, A, ya, B, yb) { for (var i = 0; i < 4; i++) { var j = (i + 1) % 4; b.quad(mat, [A[j][0], ya, A[j][1]], [A[i][0], ya, A[i][1]], [B[i][0], yb, B[i][1]], [B[j][0], yb, B[j][1]]); } }
    if (o.brise) { bande("ardoise", ret(-.1), y, ret(1.1), y + o.hr); bande("zinc", ret(1), y + o.hr, ret(Math.min(o.l1, o.l2) * .42), y + o.hr + 1.1); b.poly("zinc", ret(Math.min(o.l1, o.l2) * .42).reverse().map(function (r) { return [r[0], y + o.hr + 1.1, r[1]]; })); }
    else bande(o.toit || "panne", ret(-.4), y + .05, ret(Math.min(o.l1, o.l2) * .44), y + o.hr), b.poly(o.toit || "panne", ret(Math.min(o.l1, o.l2) * .44).reverse().map(function (r) { return [r[0], y + o.hr, r[1]]; }));
    for (i = 0; i < 4; i++) (function (i) { var f = o[noms[i]]; if (f && f.lucarnes) b.pan(t[(i + 1) % 4], t[i], function () { var k = o.brise ? 1.2 / o.hr : (Math.min(o.l1, o.l2) * .44) / o.hr; f.lucarnes.forEach(function (x) { lucarne(b, x, y + .35, function (v) { return .25 - (v - y) * k; }, o.brise ? "ardoise" : o.toit || "panne", o.brise); }); }); })(i);
    (o.chem || []).forEach(function (r) { var x = c[0] + (u[0] - c[0]) * r[0] + (v[0] - c[0]) * r[1], z = c[1] + (u[1] - c[1]) * r[0] + (v[1] - c[1]) * r[1]; b.place(x, 0, z, Math.atan2(-(u[1] - c[1]), u[0] - c[0]), function () { souche(b, 0, 0, y, y + o.hr + (r[2] || 2), r[3] || .9, r[4] || .36); }); });
    return { m: m, t: t, u: u, v: v, d: d };
  }
  return { plan: plan, mur: mur, maison: maison, hasardeuse: hasardeuse, pecheur: pecheur, angle: angle, enseigne: enseigne, souche: souche, lucarne: lucarne, balcon: balcon, boutique: boutique, UV: UV };
};
