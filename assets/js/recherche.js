/* ==========================================================================
   recherche.js — la barre de recherche de l'accueil (24 décembre 2026)

   Elle trouve une CARTE du site et y mène directement. La liste des cartes est
   déjà écrite dans la page (par scripts/build_pages.py) : rien à télécharger,
   rien n'est envoyé nulle part.

   Chaque ligne porte son nom, sa rubrique, et des mots cachés (data-mots) :
   « chasseurs » mène aux avions de combat et
   « Zara » aux marques.
   ========================================================================== */

(function () {
  "use strict";

  var boite = document.getElementById("recherche-cartes");
  if (!boite) return;
  var champ = boite.querySelector("input");
  var liste = boite.querySelector("ul");
  var vide = boite.querySelector(".recherche__vide");

  /* Sans accents, sans majuscules : « metro » trouve « Métros ». */
  function simplifier(texte) {
    return texte.toLowerCase().replace(/œ/g, "oe").normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "").replace(/[^a-z0-9]+/g, " ").trim();
  }

  /* Les petits mots qui ne disent rien de la carte cherchée. */
  var IGNORES = " carte cartes map maps monde world du de des d la le les l un une en et the of a an in and pays ";

  var cartes = [].map.call(liste.children, function (ligne, rang) {
    var lien = ligne.querySelector("a");
    return {
      ligne: ligne,
      lien: lien,
      rang: rang,
      nom: simplifier(ligne.querySelector(".recherche__nom").textContent).split(" "),
      mots: simplifier(ligne.getAttribute("data-mots")).split(" ")
    };
  });

  /* Le nombre de fautes de frappe entre ce qui est tapé et le DÉBUT d'un mot. */
  function fautes(tape, mot) {
    var avant = [], i, j;
    for (j = 0; j <= mot.length; j++) avant[j] = j;
    for (i = 1; i <= tape.length; i++) {
      var ici = [i];
      for (j = 1; j <= mot.length; j++) {
        ici[j] = Math.min(avant[j] + 1, ici[j - 1] + 1,
          avant[j - 1] + (tape.charAt(i - 1) === mot.charAt(j - 1) ? 0 : 1));
      }
      avant = ici;
    }
    return Math.min.apply(null, avant);
  }

  function contient(mots, tape, tolerance) {
    return mots.some(function (mot) {
      return tolerance ? fautes(tape, mot) <= tolerance : mot.indexOf(tape) === 0;
    });
  }

  /* 0 = la carte ne correspond pas. Un mot trouvé dans le nom compte plus
     qu'un mot caché. */
  function note(carte, tapes, avecFautes) {
    var total = 0;
    for (var i = 0; i < tapes.length; i++) {
      var tape = tapes[i];
      var tolerance = !avecFautes || tape.length < 4 ? 0 : tape.length < 7 ? 1 : 2;
      if (carte.nom[0].indexOf(tape) === 0) total += 4;
      else if (contient(carte.nom, tape, tolerance)) total += 3;
      else if (contient(carte.mots, tape, tolerance)) total += 1;
      else return 0;
    }
    return total;
  }

  function chercher(tapes, avecFautes) {
    return cartes.map(function (carte) {
      return { carte: carte, note: note(carte, tapes, avecFautes) };
    }).filter(function (r) { return r.note > 0; })
      .sort(function (a, b) { return b.note - a.note || a.carte.rang - b.carte.rang; })
      .map(function (r) { return r.carte; });
  }

  var trouvees = [];
  var choisie = -1;

  function choisir(numero) {
    choisie = numero;
    trouvees.forEach(function (carte, i) {
      carte.lien.setAttribute("aria-selected", i === numero ? "true" : "false");
    });
    if (numero >= 0) {
      champ.setAttribute("aria-activedescendant", trouvees[numero].lien.id);
      trouvees[numero].ligne.scrollIntoView({ block: "nearest" });
    } else {
      champ.removeAttribute("aria-activedescendant");
    }
  }

  function fermer() {
    liste.hidden = true;
    vide.hidden = true;
    champ.setAttribute("aria-expanded", "false");
    choisir(-1);
  }

  function afficher() {
    var texte = simplifier(champ.value);
    if (!texte) { trouvees = []; fermer(); return; }

    var tapes = texte.split(" ").filter(function (mot) {
      return IGNORES.indexOf(" " + mot + " ") < 0;
    }).map(function (mot) {
      /* « aéroports » doit trouver « aéroport ». */
      return mot.length > 3 ? mot.replace(/s$/, "") : mot;
    });

    trouvees = chercher(tapes, false);
    if (!tapes.length) trouvees = cartes.slice();
    if (!trouvees.length) trouvees = chercher(tapes, true);

    cartes.forEach(function (carte) { carte.ligne.hidden = true; });
    trouvees.forEach(function (carte) {
      carte.ligne.hidden = false;
      liste.appendChild(carte.ligne);
    });
    liste.hidden = !trouvees.length;
    vide.hidden = !!trouvees.length;
    champ.setAttribute("aria-expanded", trouvees.length ? "true" : "false");
    liste.scrollTop = 0;
    choisir(trouvees.length ? 0 : -1);
  }

  champ.addEventListener("input", afficher);
  champ.addEventListener("focus", afficher);

  champ.addEventListener("keydown", function (evenement) {
    var touche = evenement.key;
    if ((touche === "ArrowDown" || touche === "ArrowUp") && trouvees.length) {
      evenement.preventDefault();
      if (liste.hidden) { afficher(); return; }
      var pas = touche === "ArrowDown" ? 1 : -1;
      choisir((choisie + pas + trouvees.length) % trouvees.length);
    } else if (touche === "Enter" && !evenement.isComposing) {
      evenement.preventDefault();
      if (!liste.hidden && choisie >= 0) trouvees[choisie].lien.click();
    } else if (touche === "Escape") {
      fermer();
    }
  });

  document.addEventListener("click", function (evenement) {
    if (!boite.contains(evenement.target)) fermer();
  });
  boite.addEventListener("focusout", function (evenement) {
    if (evenement.relatedTarget && !boite.contains(evenement.relatedTarget)) fermer();
  });

  /* Sans ce fichier, la barre ne servirait à rien : c'est lui qui la montre. */
  fermer();
  boite.hidden = false;
})();
