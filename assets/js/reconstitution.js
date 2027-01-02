/* ==========================================================================
   reconstitution.js — le moteur des bâtiments disparus

   Il prend un bâtiment (window.BATIMENT, ici royal-picardy-modele.js), le pose
   dans sa forêt, allume le soleil ou la lune selon le thème du site, et laisse
   le visiteur tourner autour. Il gère aussi les points de vue, et la
   comparaison avec les photos d'époque : la caméra se place exactement là où
   était le photographe.
   ========================================================================== */
(function () {
  "use strict";
  var T = window.THREE, modele = window.BATIMENT, langue = document.body.dataset.langue, base = document.body.dataset.base;
  var zone = document.getElementById("scene"), attente = document.getElementById("chargement");
  var $ = function (id) { return document.getElementById(id); };
  var MOTS = {
    fr: { sans: "La 3D ne peut pas s’afficher sur cet appareil : son navigateur ne prend pas en charge WebGL.", reduire: "Masquer le panneau", ouvrir: "Afficher le panneau" },
    en: { sans: "3D can’t be displayed on this device: its browser doesn’t support WebGL.", reduire: "Hide the panel", ouvrir: "Show the panel" }
  }[langue];

  var rendu;
  try { rendu = new T.WebGLRenderer({ antialias: true, powerPreference: "high-performance" }); }
  catch (e) { attente.textContent = MOTS.sans; return; }
  var petit = Math.min(screen.width, screen.height) < 760;
  rendu.setPixelRatio(Math.min(window.devicePixelRatio || 1, petit ? 1.75 : 2));
  rendu.toneMapping = T.ACESFilmicToneMapping;
  rendu.shadowMap.enabled = true; rendu.shadowMap.type = T.PCFShadowMap; rendu.shadowMap.autoUpdate = false;
  zone.appendChild(rendu.domElement);

  var scene = new T.Scene(), camera = new T.PerspectiveCamera(38, 1, 1, 1500);
  var mat = window.Matieres(Math.min(8, rendu.capabilities.getMaxAnisotropy()));
  if (modele.ville) mat.ville();
  /* ce qu'un plan peut régler : le centre de la scène, l'étendue des ombres,
     la brume, et jusqu'où le visiteur peut se promener */
  var centre = modele.centre || [0, -14], ombre = modele.ombre || 98, bornes = modele.bornes || [-90, 90, -100, 80], brume = modele.brume || [150, 620], pivot = modele.centre || [0, -25];
  scene.fog = new T.Fog("#cdd8de", brume[0], brume[1]);

  /* ------------------------------------------------------------- Le ciel */
  var ciel = new T.Mesh(new T.SphereGeometry(900, 32, 20), new T.ShaderMaterial({
    side: T.BackSide, depthWrite: false, fog: false, toneMapped: false,
    uniforms: { nuit: { value: 0 }, soleil: { value: new T.Vector3() } },
    vertexShader: "varying vec3 d; void main(){ d = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.); }",
    fragmentShader: [
      "varying vec3 d; uniform float nuit; uniform vec3 soleil;",
      "float h(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }",
      "float b(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x), mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x), f.y); }",
      "float nuage(vec2 p){ float s=0., a=.5; for(int i=0;i<6;i++){ s+=a*b(p); p=p*2.03+7.1; a*=.5; } return s; }",
      "void main(){ vec3 n=normalize(d); float e=max(n.y,0.);",
      " vec3 jour=mix(vec3(.67,.78,.86), vec3(.20,.40,.68), pow(e,.55)); float s=max(dot(n,soleil),0.); jour+=vec3(1.,.85,.6)*(pow(s,600.)*3.+pow(s,8.)*.12);",
      " vec2 p=n.xz/(n.y+.12)*1.5; float q=smoothstep(.46,.78,nuage(p))*smoothstep(.0,.16,n.y); float o=nuage(p+soleil.xz*.18); jour=mix(jour, mix(vec3(1.),vec3(.70,.75,.80),smoothstep(.4,.85,o)), q*.88);",
      " vec3 noir=mix(vec3(.060,.085,.14), vec3(.008,.014,.035), pow(e,.5)); vec2 g=n.xz/(n.y+.4)*190.; float et=step(.9965,h(floor(g)))*smoothstep(.45,.0,length(fract(g)-.5)); noir+=et*vec3(.8,.85,1.)*smoothstep(.05,.3,n.y)*(1.-q); noir=mix(noir,vec3(.05,.065,.10),q*.6);",
      " noir+=vec3(.95,.95,.85)*smoothstep(.99955,.9997,dot(n,soleil))+vec3(.25,.3,.4)*pow(s,40.)*.35;",
      " gl_FragColor=vec4(mix(jour,noir,nuit),1.);",
      " #include <colorspace_fragment>",
      "}"].join("\n")
  }));
  ciel.frustumCulled = false; scene.add(ciel);
  var astre = new T.DirectionalLight("#fff", 3), voute = new T.HemisphereLight("#fff", "#888", 1); scene.add(astre, astre.target, voute);
  astre.castShadow = true; var S = astre.shadow; S.mapSize.set(petit ? 2048 : 4096, petit ? 2048 : 4096); S.camera.left = -ombre; S.camera.right = ombre; S.camera.top = ombre; S.camera.bottom = -ombre; S.camera.near = 20; S.camera.far = 420; S.bias = -.0004; S.normalBias = .12;
  astre.target.position.set(centre[0], 0, centre[1]);
  /* les lanternes du porche et les réverbères, la nuit seulement */
  var lampes = (modele.lampes || []).slice(0, 8).map(function (l) { var p = new T.PointLight("#ffb765", 0, l[4] || 34, 1.6); p.position.set(l[0], l[1], l[2]); p.userData.force = l[3]; scene.add(p); return p; });
  var pmrem = new T.PMREMGenerator(rendu), reflets = {};

  /* Une ville a beaucoup de lampes ; on n'en allume que huit, les plus proches. */
  function poserLampes(c) {
    if ((modele.lampes || []).length <= 8) return;
    modele.lampes.slice().sort(function (a, b) { return Math.hypot(a[0] - c.x, a[2] - c.z) - Math.hypot(b[0] - c.x, b[2] - c.z); }).slice(0, 8).forEach(function (l, i) { var p = lampes[i]; p.position.set(l[0], l[1], l[2]); p.distance = l[4] || 34; p.userData.force = l[3]; if (nuitActive()) p.intensity = l[3]; });
  }
  /* Les ombres ne couvrent qu'un carré autour de ce qu'on regarde : en ville,
     ce carré se déplace avec le regard, et s'agrandit quand on prend du recul. */
  var dirAstre = new T.Vector3(0, 1, 0), ombreActuelle = 0;
  function poserOmbre(force) {
    var t = astre.target.position, o = ombre, x = t.x, z = t.z;
    if (modele.ville && typeof controle !== "undefined" && controle) { var c = controle.target, d = camera.position.distanceTo(c); o = d > 330 ? 520 : d > 170 ? 300 : ombre; x = Math.max(bornes[0], Math.min(bornes[1], c.x)); z = Math.max(bornes[2], Math.min(bornes[3], c.z)); }
    if (!force && o === ombreActuelle && Math.hypot(x - t.x, z - t.z) < o * .4) return;
    ombreActuelle = o; t.set(x, 0, z); if (modele.ville) poserLampes(t); astre.position.copy(dirAstre).multiplyScalar(o + 110).add(t); S.camera.left = S.camera.bottom = -o; S.camera.right = S.camera.top = o; S.camera.far = o * 2 + 220; S.normalBias = (modele.ville ? .2 : .12) * Math.max(1, o / 125); S.camera.updateProjectionMatrix(); rendu.shadowMap.needsUpdate = true;
  }

  function nuitActive() { return window.StatsMapsTheme.actuel() === "dark"; }
  function eclairer() {
    var n = nuitActive(), pos = n ? new T.Vector3(-.5, .62, .6) : new T.Vector3(...modele.soleil);
    pos.normalize(); ciel.material.uniforms.nuit.value = n ? 1 : 0; ciel.material.uniforms.soleil.value.copy(pos);
    dirAstre.copy(pos); astre.color.set(n ? "#9db6e8" : "#ffe9c6"); astre.intensity = n ? .55 : 3.9;
    voute.color.set(n ? "#33476e" : "#cfe2f5"); voute.groundColor.set(n ? "#1a1712" : "#8d8066"); voute.intensity = n ? .55 : .5;
    scene.fog.color.set(n ? "#0e1521" : "#c3d1d8"); rendu.toneMappingExposure = n ? 1.25 : .82; mat.nuit(n);
    lampes.forEach(function (l) { l.intensity = n ? l.userData.force : 0; });
    var cle = n ? "n" : "j";
    if (!reflets[cle]) { var petiteScene = new T.Scene(); petiteScene.add(ciel); reflets[cle] = pmrem.fromScene(petiteScene, 0, 1, 1000).texture; scene.add(ciel); }
    poserOmbre(true); scene.environment = reflets[cle]; scene.environmentIntensity = n ? .5 : .42;
    rendu.shadowMap.needsUpdate = true; dessiner();
  }

  /* --------------------------------------------------- Le sol et la forêt */
  function terrain() {
    if (modele.ville) { /* la ville apporte son propre sol et son eau */ return; }
    var n = 150, t = 520, g = new T.BufferGeometry(), p = [], u = [], c = [], ix = [], i, j;
    for (i = 0; i <= n; i++) for (j = 0; j <= n; j++) {
      var x = (j / n - .5) * t, z = (i / n - .5) * t, f = modele.libre(x, z), k = .5 + .5 * Math.sin(x * .21 + Math.sin(z * .17) * 2) * Math.cos(z * .19);
      p.push(x, modele.sol(x, z) - .14, z); u.push(x, z); if (f) c.push(.20 + .07 * k, .17 + .07 * k, .085 + .03 * k); else c.push(.17 + .05 * k, .25 + .05 * k, .075);
      if (i < n && j < n) { var a = i * (n + 1) + j; ix.push(a, a + n + 1, a + 1, a + 1, a + n + 1, a + n + 2); }
    }
    g.setAttribute("position", new T.Float32BufferAttribute(p, 3)); g.setAttribute("uv", new T.Float32BufferAttribute(u, 2)); g.setAttribute("color", new T.Float32BufferAttribute(c, 3)); g.setIndex(ix); g.computeVertexNormals();
    var m = new T.Mesh(g, mat.solForet); m.receiveShadow = true; scene.add(m);
  }
  function hasard(s) { return function () { s = (s * 16807) % 2147483647; return s / 2147483647; }; }
  /* Un arbre : un tronc, et un nuage de petites touffes de feuilles. */
  function arbre(pin, h) {
    var b = new window.Batisseur(), i, H = pin ? 1 : .96;
    b.cyl("ecorce", 0, 0, pin ? .022 : .028, .008, -.05, .8, 6);
    for (i = 0; i < (pin ? 74 : 88); i++) {
      var a = h() * 6.283, e = h(), y, r;
      if (pin) { y = .42 + e * .55; r = .2 * Math.pow(Math.sin(Math.PI * Math.min(1, .18 + e * .82)), .6) * Math.sqrt(h()); }
      else { var f = Math.acos(2 * e - 1), R = Math.pow(h(), .3); y = .6 + .34 * R * Math.cos(f); r = .27 * R * Math.sin(f); }
      var x = r * Math.sin(a), z = r * Math.cos(a), t = (pin ? .085 : .1) * (.7 + .6 * h()), t1 = h() * 6.283, t2 = (h() - .5) * 2.2;
      var ux = Math.cos(t1), uz = Math.sin(t1), vx = -uz * Math.sin(t2), vy = Math.cos(t2), vz = ux * Math.sin(t2), N0 = [x * 1.4, (y - .5) * 1.1 + .25, z * 1.4], P = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(function (q) { return [x + t * (q[0] * ux + q[1] * vx), y * H + t * q[1] * vy, z + t * (q[0] * uz + q[1] * vz)]; });
      b.quad(pin ? "aiguille" : "feuille", P[0], P[1], P[2], P[3], [[0, 0], [1, 0], [1, 1], [0, 1]], [N0, N0, N0, N0]);
    }
    return b.lots;
  }
  function geometrie(l) {
    var g = new T.BufferGeometry(), n = l.n;
    g.setAttribute("position", new T.BufferAttribute(l.p.slice(0, n * 3), 3)); g.setAttribute("normal", new T.BufferAttribute(l.nn.slice(0, n * 3), 3)); g.setAttribute("uv", new T.BufferAttribute(l.u.slice(0, n * 2), 2)); return g;
  }
  function foret() {
    var h = hasard(4242), places = [[], [], [], []], essais = 0, tous = [], max = modele.ville ? 0 : petit ? 900 : 1700;
    /* en ville, chaque arbre a sa place, choisie par le modèle */
    if (modele.ville) (b.arbres || []).forEach(function (q) { places[h() < .5 ? 2 : 3].push([q[0], q[1], q[2], h() * 6.283]); });
    while (tous.length < max && essais++ < 30000) {
      var r = Math.sqrt(h()) * 235, a = h() * 6.283, x = r * Math.sin(a), z = r * Math.cos(a) - 10; if (!modele.libre(x, z)) continue;
      var min = r < 120 ? 3.6 : 4.6, ok = true; for (var i = Math.max(0, tous.length - 900); i < tous.length && ok; i++) if (Math.hypot(tous[i][0] - x, tous[i][1] - z) < min) ok = false; if (!ok) continue;
      tous.push([x, z]); places[(h() < .58 ? 0 : 2) + (h() < .5 ? 0 : 1)].push([x, z, 8 + h() * 7.5, h() * 6.283]);
    }
    var m = new T.Matrix4(), q = new T.Quaternion(), haut = new T.Vector3(0, 1, 0), teinte = new T.Color();
    places.forEach(function (liste, k) {
      if (!liste.length) return;
      var lots = arbre(k < 2, hasard(91 + k * 7));
      Object.keys(lots).forEach(function (nom) {
        var im = new T.InstancedMesh(geometrie(lots[nom]), mat[nom], liste.length);
        liste.forEach(function (p, i) { q.setFromAxisAngle(haut, p[3]); m.compose(new T.Vector3(p[0], modele.sol(p[0], p[1]) - .2, p[1]), q, new T.Vector3(p[2] * .92, p[2], p[2] * .92)); im.setMatrixAt(i, m); var c = .82 + .36 * ((p[3] * 7) % 1); im.setColorAt(i, teinte.setRGB(c, c, c * .95)); });
        im.castShadow = true; im.receiveShadow = true; im.frustumCulled = false; scene.add(im);
      });
    });
  }

  /* -------------------------------------------------- Caméra et dessin */
  var controle = new T.OrbitControls(camera, rendu.domElement);
  controle.enableDamping = true; controle.dampingFactor = .07; controle.minDistance = 4; controle.maxDistance = modele.loin || 270; controle.maxPolarAngle = 1.62; controle.zoomToCursor = true; controle.panSpeed = .8;
  /* En ville, on ne traverse pas les maisons : une grille retient, mètre par
     mètre, la hauteur de ce qui est construit. Depuis la rue, glisser fait
     tourner la tête sur place au lieu de tourner autour d'un point lointain. */
  var grille = null, GX0 = 40 - bornes[0], GZ0 = 40 - bornes[2], GN = Math.ceil(80 + Math.max(bornes[1] - bornes[0], bornes[3] - bornes[2])), sur = null, doigts = 0;
  function relever(lots) {
    grille = new Float32Array(GN * GN);
    Object.keys(lots).forEach(function (nom) {
      if (/^(fer|lanterne|tramB|tramT|kiosque|kiosqueT|pave|cour|rail|dalle|voiture.*|pneu|eau|solV|gazon|ballast)$/.test(nom)) return;
      var l = lots[nom], p = l.p;
      for (var i = 0; i < l.n * 3; i += 9) {
        if (Math.max(p[i + 1], p[i + 4], p[i + 7]) < 4) continue;
        var c = Math.max(Math.hypot(p[i + 3] - p[i], p[i + 5] - p[i + 2]), Math.hypot(p[i + 6] - p[i], p[i + 8] - p[i + 2]), Math.hypot(p[i + 6] - p[i + 3], p[i + 8] - p[i + 5])), n = Math.ceil(c / .7) + 1;
        for (var a = 0; a <= n; a++) for (var e = 0; e <= n - a; e++) { var q = a / n, t = e / n, o = 1 - q - t, x = Math.floor(o * p[i] + q * p[i + 3] + t * p[i + 6] + GX0), z = Math.floor(o * p[i + 2] + q * p[i + 5] + t * p[i + 8] + GZ0), y = o * p[i + 1] + q * p[i + 4] + t * p[i + 7]; if (x >= 0 && z >= 0 && x < GN && z < GN && y > grille[z * GN + x]) grille[z * GN + x] = y; }
      }
    });
  }
  function bloque(p) { for (var i = -1; i <= 1; i++) for (var j = -1; j <= 1; j++) { var x = Math.floor(p.x + GX0) + i, z = Math.floor(p.z + GZ0) + j; if (x >= 0 && z >= 0 && x < GN && z < GN && grille[z * GN + x] + .8 > p.y) return true; } return false; }
  function viser(d) { /* rapproche le point regardé, sans changer la direction */
    if (!modele.ville || vol || photo || camera.position.y > 12) return;
    var w = camera.getWorldDirection(new T.Vector3()), t; do { t = camera.position.clone().addScaledVector(w, d); d *= .7; } while (d > .6 && (t.x < bornes[0] || t.x > bornes[1] || t.z < bornes[2] || t.z > bornes[3] || t.y < -4 || t.y > 36));
    controle.target.copy(t);
  }
  if (modele.ville) {
    controle.maxPolarAngle = 2.5; controle.minDistance = .8;
    rendu.domElement.addEventListener("pointerdown", function (e) { doigts++; viser(doigts > 1 || e.button ? 25 : 1.4); }, true);
    ["pointerup", "pointercancel"].forEach(function (n) { window.addEventListener(n, function () { doigts = Math.max(0, doigts - 1); }); });
    rendu.domElement.addEventListener("wheel", function () { viser(25); }, { capture: true, passive: true });
  }
  var demande = false, vol = null, photo = null, L = 1, H = 1, pret = false;
  function dessiner() { if (!demande && pret) { demande = true; requestAnimationFrame(image); } }
  function image(t) {
    demande = false;
    if (vol) {
      var k = Math.min(1, (t - (vol.t0 || (vol.t0 = t))) / vol.duree), e = k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
      /* on tourne autour du bâtiment plutôt que de le traverser */
      controle.target.lerpVectors(vol.c0, vol.c1, e);
      var s = { r: vol.a.r + (vol.b.r - vol.a.r) * e, a: vol.a.a + vol.da * e, y: vol.a.y + (vol.b.y - vol.a.y) * e + vol.saut * Math.sin(Math.PI * e) };
      camera.position.set(s.r * Math.sin(s.a) + pivot[0], s.y, s.r * Math.cos(s.a) + pivot[1]); camera.fov = vol.f0 + (vol.f1 - vol.f0) * e; cadrer(e); camera.lookAt(controle.target); rouler(e);
      if (k >= 1) { vol = null; controle.enabled = !photo; }
      dessiner();
    } else if (controle.enabled && controle.update()) dessiner();
    if (!vol && !photo) { var bas = modele.sol(camera.position.x, camera.position.z) + 1.2; if (camera.position.y < bas) { camera.position.y = bas; } var d = controle.target; d.set(Math.max(bornes[0], Math.min(bornes[1], d.x)), Math.max(-4, Math.min(36, d.y)), Math.max(bornes[2], Math.min(bornes[3], d.z)));
      if (grille) { if (!bloque(camera.position)) sur = { p: camera.position.clone(), c: d.clone() }; else if (sur) { /* on s'arrête juste devant le mur */
        var p1 = camera.position.clone(), c1 = d.clone(), part2 = 1; do { part2 -= .125; camera.position.lerpVectors(sur.p, p1, part2); } while (part2 > 0 && bloque(camera.position));
        d.lerpVectors(sur.c, c1, part2); camera.lookAt(d); sur = { p: camera.position.clone(), c: d.clone() };
      } }
    }
    if (modele.ville && !vol) poserOmbre(false); ciel.position.copy(camera.position); camera.updateMatrixWorld(); rendu.render(scene, camera);
  }
  controle.addEventListener("change", dessiner);
  controle.addEventListener("start", function () { marquer(null); dessiner(); });

  /* Le cadrage d'une photo : on décale l'image comme le soufflet des anciennes
     chambres photographiques, et on tient compte de la place du panneau. */
  var decale = [0, 0];
  function cadrer(part) {
    camera.aspect = L / H; var but;
    /* photo prise d'une fenêtre : on n'affiche pas la maison du photographe */
    camera.near = photo && photo.photo.coupe && part === 1 ? photo.photo.coupe : 1;
    if (photo) {
      var r = rectPhoto(), v = photo.photo, c = 2 * Math.atan(Math.tan(v.fov * Math.PI / 360) * H / r.h) * 180 / Math.PI;
      if (vol) vol.f1 = c; else camera.fov = c;
      but = [r.x + r.l * (.5 + v.dx) - L / 2, r.y + r.h * (.5 + v.dy) - H / 2];
    } else but = [window.innerWidth > 860 ? 180 : 0, 0]; // au milieu de ce que le panneau laisse libre
    decale = vol ? [0, 1].map(function (i) { return vol.d0[i] + (but[i] - vol.d0[i]) * part; }) : but;
    camera.setViewOffset(L, H, -decale[0], -decale[1], L, H);
  }
  function rouler(part) { if (photo) camera.rotateZ(photo.photo.roulis * part); }
  function rectPhoto() {
    var large = window.innerWidth > 860, x0 = large ? 372 : 0, y0 = large ? 62 : 58, bas = 104, l = L - x0 - (large ? 14 : 0), h = H - y0 - bas, q = photo.photo.l / photo.photo.h, w = Math.min(l, h * q);
    return { x: x0 + (l - w) / 2, y: y0 + (h - w / q) / 2, l: w, h: w / q };
  }
  function taille() {
    L = zone.clientWidth || 1; H = zone.clientHeight || 1; rendu.setSize(L, H); cadrer(1); camera.updateProjectionMatrix(); placerPhoto(); dessiner();
  }
  new ResizeObserver(taille).observe(zone);

  function cyl(p) { var x = p.x - pivot[0], z = p.z - pivot[1]; return { r: Math.hypot(x, z), a: Math.atan2(x, z), y: p.y }; }
  function aller(v, tout) {
    var p1 = new T.Vector3(...v.pos), c1 = new T.Vector3(...v.cible), f1 = v.fov || 38;
    photo = v.photo ? v : null; placerPhoto();
    if (!photo && L / H < 1.2) { var k = Math.min(2.7, 1.2 / (L / H)); if (!v.pres) { p1.sub(c1).multiplyScalar(k).add(c1); } else f1 = Math.min(70, f1 * k * .85); }
    controle.enabled = false; marquer(v); sur = grille && !bloque(p1) ? { p: p1.clone(), c: c1.clone() } : null;
    if (tout || window.matchMedia("(prefers-reduced-motion: reduce)").matches) { camera.position.copy(p1); controle.target.copy(c1); camera.fov = f1; vol = null; cadrer(1); camera.updateProjectionMatrix(); camera.lookAt(c1); rouler(1); controle.enabled = !photo; dessiner(); return; }
    var a = cyl(camera.position), b = cyl(p1), da = b.a - a.a; while (da > Math.PI) da -= 2 * Math.PI; while (da < -Math.PI) da += 2 * Math.PI;
    vol = { a: a, b: b, da: da, d0: decale.slice(), c0: controle.target.clone(), c1: c1, f0: camera.fov, f1: f1, duree: 1400 + 900 * Math.min(2, Math.abs(da)), saut: modele.ville ? (function (e) { return Math.max(Math.min(30, .75 * e), Math.min(90, .25 * e)); })(Math.hypot(p1.x - camera.position.x, p1.z - camera.position.z)) : Math.min(26, Math.abs(da) * 14) };
    dessiner();
  }

  /* ------------------------------------------------------------- Boutons */
  var boutons = [];
  function marquer(v) { boutons.forEach(function (b) { b.el.setAttribute("aria-pressed", b.v === v ? "true" : "false"); }); if (!v && photo) { photo = null; placerPhoto(); } }
  modele.vues.forEach(function (v) {
    var el = document.createElement("button"); el.type = "button"; el.className = v.photo ? "vue vue--photo" : "vue";
    if (v.photo) { var im = new Image(); im.src = base + v.photo.petite; im.alt = ""; im.loading = "lazy"; el.appendChild(im); }
    el.appendChild(document.createTextNode(v.nom[langue])); el.addEventListener("click", function () { ouvrir(false); aller(v); }); (v.photo ? $("photos") : $("vues")).appendChild(el); boutons.push({ el: el, v: v });
  });
  var calque = $("calque"), curseur = $("fondu"), reglette = $("reglette");
  function placerPhoto() {
    calque.hidden = reglette.hidden = !photo; calque.style.display = photo ? "block" : "none"; $("vues").hidden = !!photo; if (!photo) return;
    var r = rectPhoto(); calque.style.cssText = "display:" + (photo ? "block" : "none") + ";left:" + r.x + "px;top:" + r.y + "px;width:" + r.l + "px;height:" + r.h + "px;opacity:" + curseur.value / 100;
    var s = base + photo.photo.src; if (calque.getAttribute("src") !== s) { calque.src = s; calque.alt = photo.nom[langue]; }
    var l = $("credit-photo"); l.href = photo.photo.page; l.textContent = photo.photo.credit || (photo.photo.auteur ? photo.photo.auteur + ", La Construction moderne — " : "") + "Wikimedia Commons, CC BY-SA 4.0";
  }
  curseur.addEventListener("input", function () { calque.style.opacity = curseur.value / 100; });
  $("fermer-photo").addEventListener("click", function () { aller(modele.vues[0]); });
  var bp = $("bouton-panneau"), panneau = $("panneau");
  function ouvrir(oui) { panneau.classList.toggle("est-ouvert", oui); bp.setAttribute("aria-expanded", oui); bp.setAttribute("aria-label", oui ? MOTS.reduire : MOTS.ouvrir); bp.title = oui ? MOTS.reduire : MOTS.ouvrir; }
  bp.innerHTML = '<svg viewBox="0 0 20 20" width="18" height="18" aria-hidden="true"><path d="M10 9v5M10 6v.01M17.2 10a7.2 7.2 0 1 1-14.4 0 7.2 7.2 0 0 1 14.4 0Z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>';
  bp.addEventListener("click", function () { ouvrir(!panneau.classList.contains("est-ouvert")); }); ouvrir(false);
  zone.addEventListener("pointerdown", function () { ouvrir(false); if (photo) { controle.enabled = false; } });
  window.addEventListener("statsmaps:theme", function () { if (pret) eclairer(); });

  /* ------------------------------------- Le chantier, étape après étape */
  var b = modele.construire(), etapes = b.taches.concat([function () {
    Object.keys(b.lots).forEach(function (nom) {
      if (!mat[nom] && !mat.pour(nom)) { console.error("matière inconnue : " + nom); return; }
      var m = new T.Mesh(geometrie(b.lots[nom]), mat[nom]); m.castShadow = !/^(gravier|allee|gazon|devise)$/.test(nom); m.receiveShadow = true; scene.add(m);
    });
  }, terrain, foret, function () { if (modele.ville) relever(b.lots); }]), fait = 0;
  (function suite() {
    if (fait < etapes.length) { etapes[fait++](); attente.textContent = Math.round(100 * fait / etapes.length) + " %"; setTimeout(suite, 0); return; }
    pret = true; taille(); aller(modele.vues[0], true); eclairer(); attente.hidden = true;
  })();
  window.Reconstitution = { scene: scene, camera: camera, rendu: rendu, aller: aller, controle: controle, batisseur: b, bloque: function () { return !!grille && bloque(camera.position); } };
})();
