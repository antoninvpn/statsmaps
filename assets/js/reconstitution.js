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
  var dirAstre = new T.Vector3(0, 1, 0), ombreActuelle = 0, midi = false; /* midi : au sud de la ville, le soleil passe de l'autre côté pour éclairer les façades de la place Richelieu */
  function poserOmbre(force) {
    var t = astre.target.position, o = ombre, x = t.x, z = t.z;
    if (modele.ville && typeof controle !== "undefined" && controle) { var c = controle.target, d = camera.position.distanceTo(c); o = d > 330 ? 520 : d > 170 ? 300 : ombre; x = Math.max(bornes[0], Math.min(bornes[1], c.x)); z = Math.max(bornes[2], Math.min(bornes[3], c.z)); }
    if (!force && o === ombreActuelle && Math.hypot(x - t.x, z - t.z) < o * .4) return;
    ombreActuelle = o; t.set(x, 0, z); if (modele.ville) { poserLampes(t); if (!nuitActive()) { midi = z < (midi ? -165 : -200); dirAstre.set(midi ? -.42 : modele.soleil[0], .62, midi ? -.66 : modele.soleil[2]).normalize(); ciel.material.uniforms.soleil.value.copy(dirAstre); } } astre.position.copy(dirAstre).multiplyScalar(o + 110).add(t); S.camera.left = S.camera.bottom = -o; S.camera.right = S.camera.top = o; S.camera.far = o * 2 + 220; S.normalBias = (modele.ville ? .2 : .12) * Math.max(1, o / 125); S.camera.updateProjectionMatrix(); rendu.shadowMap.needsUpdate = true;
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
  /* Une ville est trop grande pour un seul bloc : on la découpe en carrés de
     240 mètres, et la carte graphique laisse de côté ceux qui sont hors du champ. */
  function carres(l) {
    var cases = {}, n = l.n, i, k; for (i = 0; i < n; i += 3) { k = Math.floor(l.p[i * 3] / 240) + "," + Math.floor(l.p[i * 3 + 2] / 240); (cases[k] = cases[k] || []).push(i); }
    /* chaque rectangle ne garde que ses quatre coins : un tiers de mémoire en moins */
    return Object.keys(cases).map(function (c) {
      var t = cases[c], m = t.length * 3, P = new Float32Array(m * 3), V = new Int8Array(m * 4), U = new Float32Array(m * 2), I = new Uint32Array(m), q = 0, j, e;
      function pareil(a, b) { return l.p[a * 3] === l.p[b * 3] && l.p[a * 3 + 1] === l.p[b * 3 + 1] && l.p[a * 3 + 2] === l.p[b * 3 + 2] && l.u[a * 2] === l.u[b * 2] && l.u[a * 2 + 1] === l.u[b * 2 + 1] && Math.abs(l.nn[a * 3] - l.nn[b * 3]) + Math.abs(l.nn[a * 3 + 1] - l.nn[b * 3 + 1]) + Math.abs(l.nn[a * 3 + 2] - l.nn[b * 3 + 2]) < .01; }
      for (j = 0; j < t.length; j++) for (e = 0; e < 3; e++) {
        var s = t[j] + e, pr = j && t[j - 1] === t[j] - 3 ? t[j - 1] : -1, deja = -1; if (pr >= 0) for (k = 0; k < 3; k++) if (pareil(s, pr + k)) { deja = I[(j - 1) * 3 + k]; break; }
        if (deja < 0) { P.set(l.p.subarray(s * 3, s * 3 + 3), q * 3); U.set(l.u.subarray(s * 2, s * 2 + 2), q * 2); for (k = 0; k < 3; k++) V[q * 4 + k] = Math.round(l.nn[s * 3 + k] * 127); deja = q++; }
        I[j * 3 + e] = deja;
      }
      var g = new T.BufferGeometry(); g.setAttribute("position", new T.BufferAttribute(P.slice(0, q * 3), 3)); g.setAttribute("normal", new T.BufferAttribute(V.slice(0, q * 4), 4, true)); g.setAttribute("uv", new T.BufferAttribute(U.slice(0, q * 2), 2)); g.setIndex(new T.BufferAttribute(I, 1)); return g;
    });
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
  if (modele.ville) controle.minDistance = .8;
  var demande = false, vol = null, photo = null, L = 1, H = 1, pret = false;
  function dessiner() { if (!demande && pret) { demande = true; requestAnimationFrame(image); } }
  /* ------------------------------------------------------ La visite à pied
     Près du sol, on se promène : un clic (ou un toucher) sur la rue y mène,
     glisser tourne la tête, la molette et les flèches font marcher. */
  var OEIL = 1.75, but = null, elan = 0, touches = {}, avantT = 0, geste = null, pince = 0, rond = null, souris = null;
  function aPied() { return !!modele.ville && pret && !vol && !photo && camera.position.y < 12; }
  function regard() { var w = camera.getWorldDirection(new T.Vector3()); return { a: Math.atan2(w.x, w.z), p: Math.asin(Math.max(-1, Math.min(1, w.y))) }; }
  function orienter(a, p) { p = Math.max(-1.35, Math.min(1.35, p)); controle.target.set(Math.sin(a) * Math.cos(p), Math.sin(p), Math.cos(a) * Math.cos(p)).multiplyScalar(6).add(camera.position); camera.lookAt(controle.target); }
  function permis(x, z, y) { return x > bornes[0] && x < bornes[1] && z > bornes[2] && z < bornes[3] && (!modele.sec || modele.sec(x, z)) && !bloque({ x: x, y: y, z: z }); }
  /* L'endroit désigné : on suit le regard pas à pas jusqu'au sol ou à un mur. */
  function designe(ex, ey) {
    var q = rendu.domElement.getBoundingClientRect(), v = new T.Vector3((ex - q.left) / q.width * 2 - 1, 1 - (ey - q.top) / q.height * 2, .5).unproject(camera).sub(camera.position).normalize(), p = camera.position.clone(), d = 0, loin = camera.position.y < 12 ? 260 : 900, pas, libre = null;
    while (d < loin) {
      pas = camera.position.y < 12 ? .4 : Math.max(.5, (p.y - 20) * .5); p.addScaledVector(v, pas); d += pas;
      var x = Math.floor(p.x + GX0), z = Math.floor(p.z + GZ0), dur = x >= 0 && z >= 0 && x < GN && z < GN && grille[z * GN + x] > p.y;
      if (dur || p.y <= 0) { p.y = 0; break; }
    }
    if (d >= loin) return null;
    /* un mur ou un toit : on s'arrête au plus proche endroit où l'on tient debout */
    if (permis(p.x, p.z, OEIL)) return p;
    for (var r = 1; r < 16; r += .8) for (var k = 0, n = Math.ceil(r * 5); k < n; k++) { var s = k % 2 ? -1 : 1, a = Math.atan2(-v.x, -v.z) + s * Math.ceil(k / 2) * 2 * Math.PI / n; if (permis(p.x + r * Math.sin(a), p.z + r * Math.cos(a), OEIL)) return p.set(p.x + r * Math.sin(a), 0, p.z + r * Math.cos(a)); }
    return libre;
  }
  function pasA(dx, dz) { /* un pas, en glissant le long des murs */
    var c = camera.position, y = c.y + Math.sign(OEIL - c.y) * Math.min(Math.abs(OEIL - c.y), Math.hypot(dx, dz) * .6), ok = false;
    [[dx, dz], [dx, 0], [0, dz]].some(function (q) { if (!q[0] && !q[1]) return false; if (permis(c.x + q[0], c.z + q[1], y)) { c.set(c.x + q[0], y, c.z + q[1]); return (ok = true); } if (permis(c.x + q[0], c.z + q[1], c.y)) { c.x += q[0]; c.z += q[1]; return (ok = true); } return false; });
    return ok;
  }
  function marcher(t) {
    var dt = Math.min(.1, (t - (avantT || t - 16)) / 1000), r = regard(), c = camera.position, bouge = false; avantT = t;
    var av = (touches.haut ? 1 : 0) - (touches.bas ? 1 : 0), tr = (touches.gauche ? 1 : 0) - (touches.droite ? 1 : 0);
    if (tr) { r.a += tr * 1.5 * dt; bouge = true; }
    if (av) { but = null; elan = av * (touches.vite ? 14 : 6.5); }
    if (but) {
      var dx = but.x - c.x, dz = but.z - c.z, d = Math.hypot(dx, dz), v = Math.max(3.5, Math.min(38, but.v0 * 1.15)) * Math.min(1, .25 + d / 6) * dt;
      if (d < .15 || !pasA(dx / d * Math.min(v, d), dz / d * Math.min(v, d))) but = null;
      bouge = true;
    } else if (Math.abs(elan) > .15) {
      var l = elan * dt, n = Math.max(1, Math.ceil(Math.abs(l) / .6)), ok = true; for (var i = 0; i < n && ok; i++) ok = pasA(Math.sin(r.a) * l / n, Math.cos(r.a) * l / n);
      if (!ok) elan = 0; else if (!av) elan *= Math.pow(.02, dt); bouge = true;
    }
    if (bouge) { orienter(r.a, r.p); dessiner(); } else { avantT = 0; elan = 0; }
  }
  function allerLa(p) {
    if (!p) return; indice(false);
    if (aPied()) { but = { x: p.x, z: p.z, v0: Math.hypot(p.x - camera.position.x, p.z - camera.position.z) }; elan = 0; avantT = 0; marquer(null); dessiner(); return; }
    /* depuis le ciel, on descend tout droit dans la rue, en regardant du côté le plus dégagé */
    var a0 = regard().a, a1 = a0, mieux = -1; for (var k = 0; k < 24; k++) { var a = a0 + k * Math.PI / 12, d = 0; while (d < 90 && permis(p.x + Math.sin(a) * d, p.z + Math.cos(a) * d, OEIL)) d += 1.5; d *= .75 + .25 * Math.cos(a - a0); if (d > mieux) { mieux = d; a1 = a; } }
    aller({ pos: [p.x, OEIL, p.z], cible: [p.x + 20 * Math.sin(a1), 3.4, p.z + 20 * Math.cos(a1)], fov: 62, pres: true, droit: true, nom: {} });
  }
  function indice(oui) { var e = $("indice"); if (e) e.hidden = !oui || !modele.ville; }
  /* Si l'appareil peine pendant qu'on bouge, on baisse un peu la netteté. */
  var rythme = [0, 0, 0];
  function alleger(t) {
    var d = t - rythme[0]; rythme[0] = t; if (!modele.ville || photo || document.hidden || d > 400 || !(vol || but || Math.abs(elan) > .15)) return;
    rythme[1] += d; if (++rythme[2] < 24) return;
    var q = rendu.getPixelRatio(); if (rythme[1] / rythme[2] > 34 && q > 1) { rendu.setPixelRatio(Math.max(1, q * .8)); }
    rythme[1] = rythme[2] = 0;
  }
  function image(t) {
    demande = false; alleger(t); var pr = modele.ville && camera.position.y < 14 ? .3 : 1; if (camera.near !== pr) { camera.near = pr; camera.updateProjectionMatrix(); }
    if (vol) {
      var k = Math.min(1, (t - (vol.t0 || (vol.t0 = t))) / vol.duree), e = k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
      /* on tourne autour du bâtiment plutôt que de le traverser */
      controle.target.lerpVectors(vol.c0, vol.c1, e);
      var s = { r: vol.a.r + (vol.b.r - vol.a.r) * e, a: vol.a.a + vol.da * e, y: vol.a.y + (vol.b.y - vol.a.y) * e + vol.saut * Math.sin(Math.PI * e) };
      if (vol.droit) camera.position.lerpVectors(vol.p0, vol.p1, e); else camera.position.set(s.r * Math.sin(s.a) + pivot[0], s.y, s.r * Math.cos(s.a) + pivot[1]); camera.fov = vol.f0 + (vol.f1 - vol.f0) * e; cadrer(e); camera.lookAt(controle.target); rouler(e);
      if (k >= 1) { vol = null; controle.enabled = !photo; }
      dessiner();
    } else if (aPied()) { controle.enabled = false; marcher(t); } else if (controle.enabled && controle.update()) dessiner();
    if (!vol && !photo && !aPied()) { var bas = modele.sol(camera.position.x, camera.position.z) + 1.2; if (camera.position.y < bas) { camera.position.y = bas; } var d = controle.target; d.set(Math.max(bornes[0], Math.min(bornes[1], d.x)), Math.max(-4, Math.min(36, d.y)), Math.max(bornes[2], Math.min(bornes[3], d.z)));
      if (grille) { if (!bloque(camera.position)) sur = { p: camera.position.clone(), c: d.clone() }; else if (sur) { /* on s'arrête juste devant le mur */
        var p1 = camera.position.clone(), c1 = d.clone(), part2 = 1; do { part2 -= .125; camera.position.lerpVectors(sur.p, p1, part2); } while (part2 > 0 && bloque(camera.position));
        d.lerpVectors(sur.c, c1, part2); camera.lookAt(d); sur = { p: camera.position.clone(), c: d.clone() };
      } }
    }
    if (modele.ville && !vol) { poserOmbre(false); if (rond) rond.visible = !!souris && !geste && !photo; } ciel.position.copy(camera.position); camera.updateMatrixWorld(); rendu.render(scene, camera);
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
    photo = v.photo ? v : null; placerPhoto(); if (photo) indice(false);
    if (!photo && L / H < 1.2) { var k = Math.min(2.7, 1.2 / (L / H)); if (!v.pres) { p1.sub(c1).multiplyScalar(k).add(c1); } else f1 = Math.min(70, f1 * k * .85); }
    controle.enabled = false; but = null; elan = 0; marquer(v); sur = grille && !bloque(p1) ? { p: p1.clone(), c: c1.clone() } : null;
    if (tout || window.matchMedia("(prefers-reduced-motion: reduce)").matches) { camera.position.copy(p1); controle.target.copy(c1); camera.fov = f1; vol = null; cadrer(1); camera.updateProjectionMatrix(); camera.lookAt(c1); rouler(1); controle.enabled = !photo; dessiner(); return; }
    var a = cyl(camera.position), b = cyl(p1), da = b.a - a.a; while (da > Math.PI) da -= 2 * Math.PI; while (da < -Math.PI) da += 2 * Math.PI;
    vol = { droit: v.droit, p0: camera.position.clone(), p1: p1, a: a, b: b, da: da, d0: decale.slice(), c0: controle.target.clone(), c1: c1, f0: camera.fov, f1: f1, duree: 1400 + 900 * Math.min(2, Math.abs(da)), saut: modele.ville ? (function (e) { return Math.max(Math.min(30, .75 * e), Math.min(90, .25 * e)); })(Math.hypot(p1.x - camera.position.x, p1.z - camera.position.z)) : Math.min(26, Math.abs(da) * 14) };
    dessiner();
  }

  /* ------------------------------------------ La souris, le doigt, le clavier */
  if (modele.ville) (function () {
    var toile = rendu.domElement, pts = {};
    /* le repère rond posé sur le pavé, sous la souris */
    var pr = [], rn = 40; [[.55, .72], [0, .16]].forEach(function (q) { for (var i = 0; i < rn; i++) { var a = i / rn * 2 * Math.PI, c = (i + 1) / rn * 2 * Math.PI, A = [q[0] * Math.sin(a), 0, q[0] * Math.cos(a)], B = [q[1] * Math.sin(a), 0, q[1] * Math.cos(a)], C = [q[1] * Math.sin(c), 0, q[1] * Math.cos(c)], E = [q[0] * Math.sin(c), 0, q[0] * Math.cos(c)]; pr = pr.concat(A, B, C, A, C, E); } });
    var gr = new T.BufferGeometry(); gr.setAttribute("position", new T.Float32BufferAttribute(pr, 3)); rond = new T.Mesh(gr, new T.MeshBasicMaterial({ color: "#ffffff", transparent: true, opacity: .95, depthWrite: false, side: T.DoubleSide, fog: false, toneMapped: false })); rond.renderOrder = 5; rond.frustumCulled = false; rond.visible = false; scene.add(rond);
    function viser(e) {
      if (!pret || photo || vol || e.pointerType === "touch") { souris = null; return; }
      souris = designe(e.clientX, e.clientY); if (souris) { rond.position.set(souris.x, .24, souris.z); rond.scale.setScalar(Math.max(1, camera.position.distanceTo(souris) / 26)); } toile.style.cursor = souris ? "pointer" : ""; dessiner();
    }
    toile.addEventListener("pointerdown", function (e) {
      if (photo) { aller({ pos: camera.position.toArray(), cible: controle.target.toArray(), fov: 60, pres: true, nom: {} }, true); return; }
      pts[e.pointerId] = [e.clientX, e.clientY]; var n = Object.keys(pts).length; pince = 0;
      geste = n === 1 ? { x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, t: performance.now(), clic: e.button === 0, loin: 0 } : geste && Object.assign(geste, { clic: false });
      if (aPied()) { e.stopImmediatePropagation(); toile.setPointerCapture(e.pointerId); but = null; }
    }, true);
    toile.addEventListener("pointermove", function (e) {
      if (!geste) { viser(e); return; }
      if (!pts[e.pointerId]) return; pts[e.pointerId] = [e.clientX, e.clientY]; geste.loin = Math.max(geste.loin, Math.hypot(e.clientX - geste.x0, e.clientY - geste.y0)); if (!aPied()) return;
      var k = Object.keys(pts); if (k.length > 1) { var d = Math.hypot(pts[k[0]][0] - pts[k[1]][0], pts[k[0]][1] - pts[k[1]][1]); if (pince) elan = Math.max(-16, Math.min(16, elan + (d - pince) * .25)); pince = d; dessiner(); return; }
      if (geste.loin < 5) return; var q = camera.fov * Math.PI / 180 / H * 1.15, r = regard(); orienter(r.a + (e.clientX - geste.x) * q, r.p + (e.clientY - geste.y) * q); geste.x = e.clientX; geste.y = e.clientY; marquer(null); dessiner();
    });
    function fin(e) {
      if (!pts[e.pointerId]) return; delete pts[e.pointerId]; if (Object.keys(pts).length) return; var g = geste; geste = null;
      if (g && g.clic && g.loin < 6 && performance.now() - g.t < 600 && e.type === "pointerup" && !vol && !photo) allerLa(designe(e.clientX, e.clientY)); else if (e.type === "pointerup") viser(e);
    }
    ["pointerup", "pointercancel"].forEach(function (n) { window.addEventListener(n, fin); });
    toile.addEventListener("pointerleave", function () { souris = null; dessiner(); });
    toile.addEventListener("wheel", function (e) { if (!aPied()) return; e.preventDefault(); e.stopImmediatePropagation(); indice(false); but = null; var d = -e.deltaY * (e.deltaMode ? 30 : 1); elan = Math.max(-22, Math.min(22, elan + d * .055)); marquer(null); dessiner(); }, { capture: true, passive: false });
    var NOMS = { ArrowUp: "haut", ArrowDown: "bas", ArrowLeft: "gauche", ArrowRight: "droite", KeyW: "haut", KeyS: "bas", KeyA: "gauche", KeyD: "droite", ShiftLeft: "vite", ShiftRight: "vite" };
    window.addEventListener("keydown", function (e) { var n = NOMS[e.code]; if (!n || e.metaKey || e.ctrlKey || e.altKey || /^(INPUT|SELECT|TEXTAREA)$/.test(e.target.tagName) || !aPied()) return; touches[n] = true; if (n !== "vite") { e.preventDefault(); indice(false); marquer(null); dessiner(); } });
    window.addEventListener("keyup", function (e) { if (NOMS[e.code]) touches[NOMS[e.code]] = false; }); window.addEventListener("blur", function () { touches = {}; });
  })();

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
      if (modele.ville) { carres(b.lots[nom]).forEach(function (g) { var m = new T.Mesh(g, mat[nom]); m.castShadow = !/^(gravier|allee|gazon|pave|eau|solV|cour|rail|ballast)$/.test(nom); m.receiveShadow = true; scene.add(m); }); return; }
      var m = new T.Mesh(geometrie(b.lots[nom]), mat[nom]); m.castShadow = !/^(gravier|allee|gazon|devise)$/.test(nom); m.receiveShadow = true; scene.add(m);
    });
  }, terrain, foret, function () { if (modele.ville) relever(b.lots); }]), fait = 0;
  (function suite() {
    if (fait < etapes.length) { etapes[fait++](); attente.textContent = Math.round(100 * fait / etapes.length) + " %"; setTimeout(suite, 0); return; }
    pret = true; taille(); aller(modele.vues[0], true); eclairer(); attente.hidden = true; indice(true);
  })();
  window.Reconstitution = { scene: scene, camera: camera, rendu: rendu, aller: aller, controle: controle, batisseur: b, bloque: function () { return !!grille && bloque(camera.position); } };
})();
