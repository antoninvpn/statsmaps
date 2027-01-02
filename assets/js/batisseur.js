/* ==========================================================================
   batisseur.js — la boîte à outils du maçon

   Une reconstitution en 3D n'est faite que de petits triangles. Ce fichier
   fournit des outils plus commodes : « pose un mur percé de ces fenêtres »,
   « pose un cylindre », « pose un toit ». Le plan de chaque bâtiment, lui, est
   dans son propre fichier (royal-picardy-modele.js). Pour reconstruire un
   autre bâtiment disparu, on repart de ces mêmes outils.

   Les mesures sont en mètres. x va vers la droite, y vers le haut, z vers
   celui qui regarde la façade.
   ========================================================================== */
(function () {
  "use strict";
  var T = window.THREE;

  /* Un tas de triangles d'une même matière (pierre, tuile, verre…). */
  function Lot() { this.n = 0; this.place = 4096; this.p = new Float32Array(this.place * 3); this.nn = new Float32Array(this.place * 3); this.u = new Float32Array(this.place * 2); }
  Lot.prototype.grandir = function () {
    this.place *= 2;
    var self = this;
    ["p", "nn", "u"].forEach(function (k) { var t = new Float32Array(self[k].length * 2); t.set(self[k]); self[k] = t; });
  };

  function Batisseur() {
    this.lots = {};
    this.m = new T.Matrix4();
    this.pile = [];
    this.fenetres = 0;
  }
  var B = Batisseur.prototype;
  var v = new T.Vector3();

  B.lot = function (nom) { return this.lots[nom] || (this.lots[nom] = new Lot()); };

  /* --- Se déplacer : tout ce qui est construit dans « fn » l'est par rapport
         au point (x, y, z), tourné de « angle ». ------------------------- */
  B.place = function (x, y, z, angle, fn) {
    this.pile.push(this.m.clone());
    this.m.multiply(new T.Matrix4().makeTranslation(x, y, z)).multiply(new T.Matrix4().makeRotationY(angle || 0));
    fn.call(this, this);
    this.m = this.pile.pop();
  };
  /* Construire la même chose à droite et, en miroir, à gauche. */
  B.deuxCotes = function (fn) {
    fn.call(this, 1);
    this.pile.push(this.m.clone());
    this.m.multiply(new T.Matrix4().makeScale(-1, 1, 1));
    fn.call(this, -1);
    this.m = this.pile.pop();
  };
  /* Un pan de mur entre deux points du plan, p à gauche et q à droite quand on
     le regarde de l'extérieur. fn reçoit sa demi-largeur. */
  B.pan = function (p, q, fn) {
    var dx = q[0] - p[0], dz = q[1] - p[1];
    this.place((p[0] + q[0]) / 2, 0, (p[1] + q[1]) / 2, Math.atan2(-dz, dx), function () { fn.call(this, Math.hypot(dx, dz) / 2); });
  };

  /* --- Les briques de base ---------------------------------------------- */
  B.sommet = function (l, a, n, tu, tv) {
    if (l.n >= l.place) l.grandir();
    var i = l.n++;
    v.set(a[0], a[1], a[2]).applyMatrix4(this.m);
    l.p[i * 3] = v.x; l.p[i * 3 + 1] = v.y; l.p[i * 3 + 2] = v.z;
    v.set(n[0], n[1], n[2]).transformDirection(this.m);
    l.nn[i * 3] = v.x; l.nn[i * 3 + 1] = v.y; l.nn[i * 3 + 2] = v.z;
    l.u[i * 2] = tu; l.u[i * 2 + 1] = tv;
  };
  function normale(a, b, c) {
    var ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], wx = c[0] - a[0], wy = c[1] - a[1], wz = c[2] - a[2];
    var n = [uy * wz - uz * wy, uz * wx - ux * wz, ux * wy - uy * wx], d = Math.hypot(n[0], n[1], n[2]) || 1;
    return [n[0] / d, n[1] / d, n[2] / d];
  }
  /* Le motif (pierre, tuile) est posé à l'échelle réelle, horizontal. */
  function pose(n, p) {
    if (Math.abs(n[1]) > 0.985) return [p[0], p[2]];
    var tx = n[2], tz = -n[0], d = Math.hypot(tx, tz); tx /= d; tz /= d;
    return [p[0] * tx + p[2] * tz, p[0] * (n[1] * tz) + p[1] * (n[2] * tx - n[0] * tz) - p[2] * (n[1] * tx)];
  }
  B.tri = function (nom, a, b, c, uv, nn) {
    var l = this.lot(nom), n = normale(a, b, c), inverse = this.m.determinant() < 0;
    if (!isFinite(n[0]) || (n[0] === 0 && n[1] === 0 && n[2] === 0)) return;
    var pts = [a, b, c], ordre = inverse ? [0, 2, 1] : [0, 1, 2];
    for (var i = 0; i < 3; i++) {
      var k = ordre[i], t = uv ? uv[k] : pose(n, pts[k]);
      this.sommet(l, pts[k], nn ? nn[k] : n, t[0], t[1]);
    }
  };
  B.quad = function (nom, a, b, c, d, uv, nn) {
    this.tri(nom, a, b, c, uv && [uv[0], uv[1], uv[2]], nn && [nn[0], nn[1], nn[2]]);
    this.tri(nom, a, c, d, uv && [uv[0], uv[2], uv[3]], nn && [nn[0], nn[2], nn[3]]);
  };
  B.poly = function (nom, pts) { for (var i = 1; i < pts.length - 1; i++) this.tri(nom, pts[0], pts[i], pts[i + 1]); };

  B.boite = function (nom, x0, x1, y0, y1, z0, z1, sansDos) {
    this.quad(nom, [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]);
    this.quad(nom, [x1, y0, z1], [x1, y0, z0], [x1, y1, z0], [x1, y1, z1]);
    this.quad(nom, [x0, y0, z0], [x0, y0, z1], [x0, y1, z1], [x0, y1, z0]);
    this.quad(nom, [x0, y1, z1], [x1, y1, z1], [x1, y1, z0], [x0, y1, z0]);
    this.quad(nom, [x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1]);
    if (!sansDos) this.quad(nom, [x1, y0, z0], [x0, y0, z0], [x0, y1, z0], [x1, y1, z0]);
  };
  /* Une poutre posée à plat sur le mur, du point a au point b. */
  B.latte = function (nom, a, b, large, z0, z1) {
    var dx = b[0] - a[0], dy = b[1] - a[1], d = Math.hypot(dx, dy) || 1, nx = -dy / d * large / 2, ny = dx / d * large / 2;
    var p = [[a[0] - nx, a[1] - ny], [b[0] - nx, b[1] - ny], [b[0] + nx, b[1] + ny], [a[0] + nx, a[1] + ny]];
    this.relief(nom, p, z0, z1);
  };
  /* Un contour découpé, avec de l'épaisseur. */
  B.relief = function (nom, c, z0, z1) {
    this.mur(nom, c, [], z1); this.tranche(nom, c, z0, z1);
  };
  B.tranche = function (nom, c, z0, z1) {
    for (var i = 0; i < c.length; i++) { var a = c[i], b = c[(i + 1) % c.length]; this.quad(nom, [a[0], a[1], z1], [a[0], a[1], z0], [b[0], b[1], z0], [b[0], b[1], z1]); }
  };
  /* Un mur plat, percé de trous. */
  B.mur = function (nom, contour, trous, z) {
    var c = contour.map(function (p) { return new T.Vector2(p[0], p[1]); });
    if (T.ShapeUtils.isClockWise(c)) c.reverse();
    var h = (trous || []).map(function (t) { var r = t.map(function (p) { return new T.Vector2(p[0], p[1]); }); if (!T.ShapeUtils.isClockWise(r)) r.reverse(); return r; });
    var faces = T.ShapeUtils.triangulateShape(c, h), tous = c.concat.apply(c, h);
    for (var i = 0; i < faces.length; i++) {
      var f = faces[i].map(function (k) { return [tous[k].x, tous[k].y, z || 0]; });
      var aire = (f[1][0] - f[0][0]) * (f[2][1] - f[0][1]) - (f[2][0] - f[0][0]) * (f[1][1] - f[0][1]);
      if (aire < 0) this.tri(nom, f[0], f[2], f[1]); else this.tri(nom, f[0], f[1], f[2]);
    }
  };
  /* Cylindre ou cône ; les angles partent de la façade (z) vers la droite (x). */
  B.cyl = function (nom, cx, cz, r0, r1, y0, y1, n, a0, a1, facettes) {
    a0 = a0 || 0; a1 = a1 === undefined ? Math.PI * 2 : a1; n = n || 16;
    var pente = (r0 - r1) / (y1 - y0 || 1), long = Math.hypot(r0 - r1, y1 - y0), rm = Math.max(r0, r1);
    for (var i = 0; i < n; i++) {
      var s = a0 + (a1 - a0) * i / n, t = a0 + (a1 - a0) * (i + 1) / n;
      var A = [cx + r0 * Math.sin(s), y0, cz + r0 * Math.cos(s)], Bb = [cx + r0 * Math.sin(t), y0, cz + r0 * Math.cos(t)];
      var C = [cx + r1 * Math.sin(t), y1, cz + r1 * Math.cos(t)], D = [cx + r1 * Math.sin(s), y1, cz + r1 * Math.cos(s)];
      var ns = [Math.sin(s), pente, Math.cos(s)], nt = [Math.sin(t), pente, Math.cos(t)];
      this.quad(nom, A, Bb, C, D, [[s * rm, 0], [t * rm, 0], [t * rm, long], [s * rm, long]].map(function (q) { return [q[0], q[1] + y0]; }), facettes ? null : [ns, nt, nt, ns]);
    }
  };
  B.disque = function (nom, cx, cz, r0, r1, y, n, a0, a1) {
    a0 = a0 || 0; a1 = a1 === undefined ? Math.PI * 2 : a1; n = n || 24;
    for (var i = 0; i < n; i++) {
      var s = a0 + (a1 - a0) * i / n, t = a0 + (a1 - a0) * (i + 1) / n, f = typeof y === "function" ? y : function () { return y; };
      this.quad(nom, [cx + r1 * Math.sin(s), f(s), cz + r1 * Math.cos(s)], [cx + r1 * Math.sin(t), f(t), cz + r1 * Math.cos(t)], [cx + r0 * Math.sin(t), f(t), cz + r0 * Math.cos(t)], [cx + r0 * Math.sin(s), f(s), cz + r0 * Math.cos(s)]);
    }
  };
  /* Un objet tourné (urne, boule, épi) : une suite de [rayon, hauteur]. */
  B.tour = function (nom, cx, y, cz, profil, n) {
    for (var i = 0; i < profil.length - 1; i++) if (profil[i + 1][1] !== profil[i][1]) this.cyl(nom, cx, cz, profil[i][0], profil[i + 1][0], y + profil[i][1], y + profil[i + 1][1], n || 10);
  };

  /* --- Formes d'ouvertures : des contours, dessinés dans l'ordre -------- */
  var F = {
    rect: function (x0, x1, y0, y1) { return [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]; },
    /* en ogive pointue, comme un petit clocher */
    ogive: function (x0, x1, y0, y1, monte) { var m = (x0 + x1) / 2; monte = monte || (x1 - x0) * 0.6; return [[x0, y0], [x1, y0], [x1, y1 - monte], [x1 - (x1 - x0) * 0.12, y1 - monte * 0.62], [m, y1], [x0 + (x1 - x0) * 0.12, y1 - monte * 0.62], [x0, y1 - monte]]; },
    arc: function (x0, x1, y0, y1, monte, n) {
      var m = (x0 + x1) / 2, r = (x1 - x0) / 2, c = [[x0, y0], [x1, y0]]; monte = monte || r; n = n || 12;
      for (var i = 0; i <= n; i++) { var a = Math.PI * i / n; c.push([m + r * Math.cos(a), y1 - monte + monte * Math.pow(Math.sin(a), 0.85)]); }
      return c;
    },
    losange: function (x, y, l, h) { return [[x, y - h], [x + l, y], [x, y + h], [x - l, y]]; },
    octo: function (x, y, l, h) { var c = []; for (var i = 0; i < 8; i++) { var a = Math.PI / 8 + i * Math.PI / 4; c.push([x + l * Math.cos(a), y + h * Math.sin(a)]); } return c; },
    /* pignon flamand à volutes */
    flamand: function (w, y0, y1) {
      var p = [[1, 0], [1, .15], [.9, .17], [.86, .26], [.74, .33], [.66, .35], [.66, .44], [.56, .47], [.52, .57], [.42, .65], [.31, .68], [.31, .76], [.2, .79], [.15, .89], [.07, .93], [0, 1]], h = y1 - y0;
      var d = p.map(function (q) { return [q[0] * w, y0 + q[1] * h]; });
      return d.concat(p.slice(0, -1).reverse().map(function (q) { return [-q[0] * w, y0 + q[1] * h]; }));
    }
  };

  /* Où le contour commence et finit, sur une verticale ou une horizontale. */
  function coupe(c, val, axe) {
    var lo = Infinity, hi = -Infinity, o = 1 - axe;
    for (var i = 0; i < c.length; i++) {
      var a = c[i], b = c[(i + 1) % c.length];
      if ((a[axe] - val) * (b[axe] - val) <= 0 && a[axe] !== b[axe]) { var t = a[o] + (b[o] - a[o]) * (val - a[axe]) / (b[axe] - a[axe]); lo = Math.min(lo, t); hi = Math.max(hi, t); }
    }
    return [lo, hi];
  }

  /* --- Une fenêtre : tableau, vitre, cadre et petits-bois ----------------
     o.c / o.r : carreaux en largeur et en hauteur ; o.p : profondeur ;
     o.bois : matière du cadre ; o.tour : largeur de l'encadrement de pierre ;
     o.appui : tablette ; o.fleurs ; o.balcon : garde-corps (hauteur). ---- */
  B.fenetre = function (c, o) {
    o = o || {};
    var p = o.p === undefined ? 0.26 : o.p, z = -p, bois = o.bois || "bois", self = this;
    var xs = c.map(function (q) { return q[0]; }), ys = c.map(function (q) { return q[1]; });
    var x0 = Math.min.apply(0, xs), x1 = Math.max.apply(0, xs), y0 = Math.min.apply(0, ys), y1 = Math.max.apply(0, ys);
    this.tranche(o.tableau || "blanc", c.slice().reverse(), z, 0);
    /* une fenêtre sur deux environ est éclairée la nuit, toujours les mêmes */
    var h = Math.abs(Math.sin((++this.fenetres) * 12.9898) * 43758.5453) % 1;
    var verre = o.verre || (h < 0.5 ? "vitreA" : "vitre"), pts = c.map(function (q) { return new T.Vector2(q[0], q[1]); });
    if (T.ShapeUtils.isClockWise(pts)) pts.reverse();
    T.ShapeUtils.triangulateShape(pts, []).forEach(function (f) {
      var t = f.map(function (k) { return [pts[k].x, pts[k].y, z]; });
      self.tri(verre, t[0], t[1], t[2], t.map(function (q) { return [(q[0] - x0) / (x1 - x0), (q[1] - y0) / (y1 - y0)]; }));
    });
    if (verre === "noir") return;
    var e = o.e || 0.07, zf = z + 0.07, mx = (x0 + x1) / 2, my = (y0 + y1) / 2, kx = 1 - 2 * e / (x1 - x0), ky = 1 - 2 * e / (y1 - y0);
    for (var i = 0; i < c.length; i++) {
      var a = c[i], b = c[(i + 1) % c.length], ai = [mx + (a[0] - mx) * kx, my + (a[1] - my) * ky], bi = [mx + (b[0] - mx) * kx, my + (b[1] - my) * ky];
      this.quad(bois, [a[0], a[1], zf], [b[0], b[1], zf], [bi[0], bi[1], zf], [ai[0], ai[1], zf]);
    }
    var nc = o.c || 2, nr = o.r || 3, g, s, w;
    function barre(a0, a1, b0, b1) {
      self.quad(bois, [a0, b0, zf], [a1, b0, zf], [a1, b1, zf], [a0, b1, zf]);
    }
    for (i = 1; i < nc; i++) { g = x0 + (x1 - x0) * i / nc; s = coupe(c, g + 1e-4, 0); w = (nc % 2 === 0 && i === nc / 2) ? 0.045 : 0.02; barre(g - w, g + w, s[0], s[1]); }
    for (i = 1; i < nr; i++) { g = y0 + (y1 - y0) * i / nr; s = coupe(c, g + 1e-4, 1); barre(s[0], s[1], g - 0.02, g + 0.02); }
    if (o.tour) this.encadre(c, o.tour, o.tourMat || "blanc", o.saillie || 0.07);
    if (o.appui) this.boite("blanc", x0 - 0.15, x1 + 0.15, y0 - 0.16, y0, 0, 0.16, true);
    if (o.fleurs) this.jardiniere(x0 - 0.05, x1 + 0.05, y0 - 0.05, 0);
    if (o.balcon) this.gardeCorps(x0 - 0.12, x1 + 0.12, y0 - 0.05, o.balcon, 0.3);
  };
  /* Encadrement de pierre, autour d'une ouverture (sauf en bas). */
  B.encadre = function (c, l, mat, z) {
    var aire = 0, i; for (i = 0; i < c.length; i++) { var q = c[(i + 1) % c.length]; aire += c[i][0] * q[1] - q[0] * c[i][1]; }
    var s = aire > 0 ? 1 : -1, ymin = Math.min.apply(0, c.map(function (r) { return r[1]; }));
    for (i = 0; i < c.length; i++) {
      var a = c[i], b = c[(i + 1) % c.length], dx = b[0] - a[0], dy = b[1] - a[1], d = Math.hypot(dx, dy);
      if (d < 1e-5 || (a[1] <= ymin + 1e-4 && b[1] <= ymin + 1e-4)) continue;
      var nx = s * dy / d * l, ny = -s * dx / d * l, tx = dx / d * l * 0.3, ty = dy / d * l * 0.3;
      var k = a[1] <= ymin + 1e-4 ? 0 : 1, k2 = b[1] <= ymin + 1e-4 ? 0 : 1;
      var poly = [[a[0], a[1]], [b[0], b[1]], [b[0] + nx + tx * k2, b[1] + ny + ty * k2], [a[0] + nx - tx * k, a[1] + ny - ty * k]];
      this.relief(mat, poly, 0, z);
    }
  };
  /* Liseré posé à l'intérieur du bord d'un pignon. */
  B.lisere = function (mat, pts, l, z0, z1) {
    for (var i = 0; i < pts.length - 1; i++) {
      var a = pts[i], b = pts[i + 1], dx = b[0] - a[0], dy = b[1] - a[1], d = Math.hypot(dx, dy); if (d < 1e-5) continue;
      var nx = -dy / d * l, ny = dx / d * l;
      this.relief(mat, [[a[0] - nx * .25, a[1] - ny * .25], [b[0] - nx * .25, b[1] - ny * .25], [b[0] + nx, b[1] + ny], [a[0] + nx, a[1] + ny]], z0, z1);
    }
  };
  /* Un mur avec ses fenêtres : chacune = [contour, options]. */
  B.facade = function (mat, contour, fen) {
    this.mur(mat, contour, fen.map(function (f) { return f[0]; }), 0);
    for (var i = 0; i < fen.length; i++) this.fenetre(fen[i][0], fen[i][1]);
  };

  B.jardiniere = function (x0, x1, y, z) {
    this.boite("blanc", x0, x1, y - 0.22, y, z, z + 0.3, true);
    this.fleurs(x0, x1, y, z + 0.02, z + 0.34);
  };
  /* Des touffes de fleurs : de petites feuilles croisées. */
  B.fleurs = function (x0, x1, y, z0, z1) {
    var n = Math.max(2, Math.round((x1 - x0) / 0.28)), i;
    for (i = 0; i < n; i++) {
      var x = x0 + (x1 - x0) * (i + 0.5) / n, h = 0.24 + 0.1 * Math.abs(Math.sin(i * 7.3 + x0)), m = (z0 + z1) / 2, r = 0.2;
      this.quad("fleur", [x - r, y - 0.05, m + 0.1], [x + r, y - 0.05, m - 0.02], [x + r, y + h, m - 0.02], [x - r, y + h, m + 0.1], [[0, 0], [1, 0], [1, 1], [0, 1]]);
      this.quad("fleur", [x - r, y - 0.05, z0], [x + r, y - 0.05, z1], [x + r, y + h, z1], [x - r, y + h, z0], [[0, 0], [1, 0], [1, 1], [0, 1]]);
    }
  };
  B.gardeCorps = function (x0, x1, y, h, s) {
    this.boite("blanc", x0, x1, y - 0.18, y, 0, s + 0.06, true);
    this.boite("bois", x0, x1, y + h - 0.07, y + h, s - 0.05, s + 0.03, true);
    this.boite("bois", x0, x1, y + 0.06, y + 0.12, s - 0.03, s + 0.01, true);
    for (var n = Math.round((x1 - x0) / 0.16), i = 0; i <= n; i++) { var x = x0 + (x1 - x0) * i / n; this.boite("bois", x - 0.018, x + 0.018, y, y + h, s - 0.03, s + 0.005, true); }
    this.boite("bois", x0, x0 + 0.04, y + h - 0.07, y + h, 0, s); this.boite("bois", x1 - 0.04, x1, y + h - 0.07, y + h, 0, s);
  };
  /* Balustrade de pierre à croisillons, le long d'une ligne du plan. */
  B.balustrade = function (pts, y, h, mat, serre) {
    mat = mat || "blanc";
    for (var i = 0; i < pts.length - 1; i++) this.pan(pts[i], pts[i + 1], function (w) {
      this.boite(mat, -w, w, y, y + h * 0.16, -0.13, 0.13); this.boite(mat, -w, w, y + h * 0.84, y + h, -0.16, 0.16);
      var n = Math.max(1, Math.round(2 * w / (serre || 0.55))), p = 2 * w / n;
      for (var k = 0; k < n; k++) {
        var a = -w + k * p, b = a + p, y0 = y + h * 0.14, y1 = y + h * 0.86;
        this.latte(mat, [a + .03, y0], [b - .03, y1], 0.1, -0.06, 0.06); this.latte(mat, [a + .03, y1], [b - .03, y0], 0.1, -0.05, 0.05);
      }
    });
  };
  /* Une corniche qui suit les pans du plan. */
  B.corniche = function (pts, y0, y1, s, mat) {
    for (var i = 0; i < pts.length - 1; i++) this.pan(pts[i], pts[i + 1], function (w) { this.boite(mat || "blanc", -w - s * 0.4, w + s * 0.4, y0, y1, -0.3, s); });
  };
  /* La frise de petits créneaux sous les corniches. */
  B.creneaux = function (x0, x1, y, h, z) {
    var n = Math.round((x1 - x0) / 0.5), p = (x1 - x0) / n;
    for (var i = 0; i < n; i++) this.boite("blanc", x0 + i * p + p * .18, x0 + i * p + p * .82, y, y + h, 0, z, true);
    this.boite("blanc", x0, x1, y + h, y + h + 0.14, 0, z + 0.05, true);
  };

  /* --- Les toits --------------------------------------------------------
     zf(y) dit où passe le toit à la hauteur y. ---------------------------- */
  /* Lucarne à pignon, avec sa fenêtre et ses poutres. */
  B.lucarne = function (x, l, y0, yw, ya, z, zf, o) {
    o = o || {};
    this.place(x, 0, 0, 0, function () {
      var f = [[F.rect(-l * .68, l * .68, y0 + (o.bas || 0.45), yw - 0.05), { c: 4, r: 3, p: 0.12, appui: true }]];
      this.place(0, 0, z, 0, function () {
        this.facade("enduit", [[-l, y0], [l, y0], [l, yw], [0, ya], [-l, yw]], f);
        this.latte("bois", [-l * .5, yw + .1], [0, ya - l * .5], 0.1, 0, 0.05); this.latte("bois", [l * .5, yw + .1], [0, ya - l * .5], 0.1, 0, 0.05); this.latte("bois", [0, yw], [0, ya - .1], 0.1, 0, 0.05);
      });
      var m = (ya - yw) / l, d = 0.28, xe = l + d, ye = yw - d * m, av = z + 0.32;
      [1, -1].forEach(function (s) {
        this.tri("enduit", [s * l, y0, zf(y0)], [s * l, yw, z], [s * l, yw, zf(yw)]); this.tri("enduit", [s * l, y0, zf(y0)], [s * l, y0, z], [s * l, yw, z]);
        this.quad("tuile", [0, ya, av], [s * xe, ye, av], [s * xe, ye, Math.min(av, zf(ye))], [0, ya, zf(ya)]);
        this.latte("bois", [s * xe, ye - .05], [0, ya - .05], 0.16, av - 0.05, av + 0.02);
      }, this);
    });
  };
  /* Lucarne rampante : une longue fenêtre basse sous un toit soulevé. */
  B.chien = function (x, l, y, h, zf, k) {
    var z = zf(y) + 0.02, s = 0.18, d = h / (1 / k - s);
    this.place(x, 0, z, 0, function () { this.facade("bois", F.rect(-l, l, y, y + h), [[F.rect(-l + .07, l - .07, y + .08, y + h - .05), { c: Math.max(4, Math.round(l * 4)), r: 2, p: 0.05 }]]); });
    this.quad("tuile", [x - l - .12, y + h - .02, z + .22], [x + l + .12, y + h - .02, z + .22], [x + l + .12, y + h + s * d + .04, z - d], [x - l - .12, y + h + s * d + .04, z - d]);
    this.tri("tuile", [x + l, y, z], [x + l, y + h, z], [x + l, y + h + s * d, z - d]); this.tri("tuile", [x - l, y, z], [x - l, y + h, z], [x - l, y + h + s * d, z - d]);
  };

  /* --- Une automobile des années 1920-1930 ------------------------------ */
  B.voiture = function (x, y, z, a, c) {
    var b = this, PI = Math.PI;
    b.place(x, y, z, a, function () {
      [-.78, .78].forEach(function (s) { [-1.45, 1.35].forEach(function (p) { b.place(s, .38, p, PI / 2, function () { b.relief("pneu", F.octo(0, 0, .4, .4), -.09, .09); b.relief("blanc", F.octo(0, 0, .2, .2), -.1, .1); }); b.boite("pneu", s - .2, s + .2, .78, .84, p - .55, p + .55); }); b.boite("pneu", s - .16, s + .16, .42, .48, -1, 1); });
      b.boite(c, -.62, .62, .5, 1.05, -2, .55); b.boite(c, -.45, .45, .5, 1.12, .55, 2); b.boite("fer", -.4, .4, .52, 1.15, 2, 2.05);
      b.boite("noir", -.63, .63, 1.05, 1.62, -1.8, .45); b.boite("pneu", -.68, .68, 1.62, 1.76, -1.95, .65); [-1.85, -.7, .45].forEach(function (p) { b.boite(c, -.65, .65, 1.05, 1.64, p - .06, p + .06); });
      [-.45, .45].forEach(function (s) { b.cyl("fer", s, 2, .14, .14, .9, 1.14, 8); });
    });
  };

  window.Batisseur = Batisseur;
  window.Formes = F;
})();
