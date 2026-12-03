---
name: Radar Mediawan
description: Veille éditoriale bien-être, direction Tenzio nuit et cyan
colors:
  primary: "#f6f9fc"
  accent: "#00d1fb"
  action: "#f6f9fc"
  night: "#070b10"
  paper: "#0e161e"
  surface: "#101b24"
  ink: "#f6f9fc"
  muted: "#b9c3cf"
  line: "rgba(246,249,252,.12)"
  focus: "#6be7ff"
typography:
  display:
    fontFamily: "Manrope, system-ui, sans-serif"
    fontSize: "72px"
    fontWeight: 700
    lineHeight: "80px"
    letterSpacing: "-1.5px"
  headline:
    fontFamily: "Manrope, system-ui, sans-serif"
    fontSize: "28px"
    fontWeight: 650
    lineHeight: 1.25
    letterSpacing: "-0.025em"
  body:
    fontFamily: "Manrope, system-ui, sans-serif"
    fontSize: "15px"
    fontWeight: 400
    lineHeight: 1.6
  label:
    fontFamily: "Manrope, system-ui, sans-serif"
    fontSize: "12px"
    fontWeight: 600
    lineHeight: 1.6
rounded:
  panel: "26px"
  glass: "24px"
  button: "30px"
spacing:
  small: "12px"
  medium: "24px"
  gutter: "40px"
components:
  button-primary:
    backgroundColor: "{colors.action}"
    textColor: "#070b10"
    rounded: "{rounded.button}"
    padding: "12px 20px"
  input-search:
    backgroundColor: "#0e1821"
    textColor: "#edf8ff"
    rounded: "24px"
    padding: "11px 18px"
    width: "280px"
  analysis-panel:
    rounded: "{rounded.panel}"
    padding: "24px 28px"
---

## Overview

**Creative North Star: "Le signal dans la nuit"**

Le radar reprend la référence Tenzio explicitement choisie : nuit bleutée, éclairage cyan saturé, Manrope, grande typographie et scènes cinématographiques. Le code livré est la source de vérité ; aucune équivalence pixel par pixel n’est certifiée.

La caméra visible combine une image photoréaliste originale transparente et un maillage Three.js texturé légèrement déplacé pour la parallaxe du pointeur, puis la perspective CSS de la scène. Ce relief ne constitue pas un modèle volumétrique complet ni une vue à 360°. Le raster original reste le secours. Le moniteur SVG utilise les vrais sujets. PRODUCT.md et METHODS.md portent les contraintes produit et de mesure.

**Key Characteristics:**
- Nuit bleutée et éclairage cyan saturé
- Manrope et actions principales blanches
- Images détourées, relief WebGL mesuré et fluide WebGL réel
- Espace de travail lisible avec sources et limites

## Colors

Primary : blanc pour les actions principales. Le cyan accent porte liens, sélection, courbes et illumination. Neutral : nuit pour le fond ; paper et surface pour les couches ; ink pour le texte ; muted pour le contexte ; line pour les séparations. Le fond de scène passe du noir bleuté au teal saturé (#007b92) avant son bord sombre. Les arches cyan sont décoratives. Les teintes ambre des statuts restent locales.

**The Evidence First Rule.** Les couleurs organisent les preuves ; elles ne certifient ni causalité, ni succès futur.

## Typography

**Display Font / Body Font:** Manrope locale, puis system-ui et sans-serif. Display desktop (72px/80px, 700, −1,5px), desktop compact de 1024 à 1279px (56px/64px), tablette et mobile (40px/46px). Les titres de chapitres suivent une échelle propre (48px/56px desktop, 34px/42px mobile). Les titres d’analyse utilisent 30px/38px sur tablette et 28px/36px sur mobile. Corps général (15px/1,6), textes de travail (12–14px). Les paragraphes narratifs desktop atteignent 20px/30px.

**The One Family Rule.** Manrope porte la vitrine et les données ; les chiffres comparables utilisent les chiffres tabulaires.

## Layout

Navigation horizontale fixe ; hauteur desktop (76px), mobile (112px). Au-delà de 1023px, sans mouvement réduit, une séquence sticky (580vh) fait sortir le titre puis présente consommation, contenu et talents. La caméra traverse de droite à gauche ; les chapitres occupent la partie droite. En dessous ou avec mouvement réduit, les chapitres reprennent un flux de lecture statique.

Le travail reste sous la vitrine, accessible directement par #radar-workspace. Son conteneur atteint 1240px, avec gouttières desktop (40px), liste (300px) et analyse flexible séparées de 22px ; les règles existantes à 1150/899/600px règlent la densité. Sur mobile, un sélecteur natif remplace la liste. La méthode comporte trois panneaux superposés à une image détourée sur desktop ; mobile les empile sans transformation.

## Elevation & Depth

La caméra repose sur une texture transparente appliquée à un plan Three.js subdivisé (160 × 100) et déplacé en profondeur, avec faible rotation au pointeur. Le raster est conservé en secours en cas d’erreur WebGL ; le groupe suit aussi une perspective CSS (1400px), rotation et déplacement lié au défilement. Le moniteur SVG représente une série réelle normalisée ; l’absence de série ne produit pas de courbe inventée. Le cinéaste âgé familier est conservé dans output/assets/filmmaker-original-cutout.png : détourage alpha édité par génération d’image, couche photographique et non personne volumétrique. Le titre reste au-dessus de cette couche (z-index 8). La clôture Mediawan utilise une image générée de chrome liquide ; l’ancien SVG n’est plus l’actif nominal.

Les panneaux de méthode utilisent du blanc translucide à 10 %, un flou de fond (16px), des reflets internes et une entrée décalée de .2 à 1 en échelle, avec flou d’entrée jusqu’à 4px. Le fluide du héros est une simulation WebGL réelle, distincte des arches SVG. Il répond au pointeur précis et s’arrête avec pause, mouvement réduit, onglet masqué, sortie de vue ou progression narrative. Le travail utilise maintenant des panneaux liquid glass : dégradé bleu transparent, flou de fond (24px), saturation (1,3), liserés clairs et reflet interne ; les sous-panneaux utilisent un flou (18px), recherche et sélection (16px). Les dialogues conservent leur ombre (0 32px 100px #0009).

**The Useful Depth Rule.** La profondeur appartient à la scène de présentation ; les contrôles de travail restent stables et lisibles.

## Shapes

Actions en pilules (30px), panneaux d’analyse (26px desktop, 22px mobile), panneaux de verre (24px), badges (8px) et dialogues (22px). La silhouette photographique de caméra ne constitue pas un token géométrique réutilisable. Les données sont séparées par des lignes fines et des couches graphite.

## Components

- **Buttons:** primaire blanc sur nuit, survol bleu pâle ; commandes secondaires graphite. Hauteur minimale générale (44px), action d’introduction desktop (54px). Focus visible (2px, décalage 4px).
- **Inputs:** recherche sur fond bleu-noir, rayon (24px), largeur desktop (280px), pleine largeur mobile. Sélecteur mobile natif.
- **Navigation:** axes horizontaux, état sélectionné blanc et soulignement cyan ; fond opaque flouté au-dessus du travail.
- **Analysis panel:** sujet, signal observé, proposition, historique réel ou absence d’historique explicite, preuves dépliables et protocole d’utilité observée. La sélection reçoit un dégradé bleu translucide avec liseré clair. Les cartes consomment les cas du moteur via l’API ; leurs comptes et états dépendent de la collecte, jamais d’un nombre canonique figé.
- **Horizon chip:** statut textuel cyan ou ambre ; la couleur ne remplace jamais le libellé.
- **Camera monitor:** titre, badge et courbe alimentés par radar:subject ; les chapitres peuvent choisir un cas réel correspondant à leur axe.
- **Engine status:** date de collecte, disponibilité des sources et limites lisibles ; une erreur de source ne représente pas zéro.
- **Utility evidence:** import volontaire de relevés anonymes U(q), gains appariés entre les mêmes participants à q et q+1. Sans relevés appariés, aucune preuve d’utilité disponible ; aucun résultat empirique n’est supposé et aucun paramètre arbitraire de simulation ne classe les tendances.
- **Glass steps:** trois panneaux translucides décalés sur desktop, pleins dans le flux mobile et avec mouvement réduit.
- **Closing wordmark:** image originale chrome liquide Mediawan, sans emprunt d’image à Tenzio.

Sources : simple-radar.html ; output/design-polish.css (dernières surcharges prioritaires) ; output/reference-camera.js ; output/camera-depth.js ; output/scroll-story.js ; output/radar-fluid.js ; trend_engine.py ; server.py ; METHODS.md ; README.md. Référence épinglée : https://tenzioapp.com. Build déclaré code dans .impeccable/config.local.json. Aucun fichier Figma créé. Cette passe vérifie les sources documentées, pas un nouveau cycle de tests navigateur. Les anciens résultats de tests ne certifient pas les changements actuels. L’état moteur comp du 2 décembre est archivé ; aucun gate comp, spec ou plates n’est déclaré passé.

## Do's and Don'ts

### Do:
- Do conserver les sources, dates et limites au contact des chiffres.
- Do distinguer attention publique, références scientifiques et relevés volontaires appariés d’utilité.
- Do préserver focus visible, commandes de pause et reduced-motion.

### Don't:
- Don't transformer des vues en preuve de satisfaction ou en garantie d’audience.
- Don't fabriquer une courbe lorsque l’historique manque.
- Don't présenter un relief texturé comme un modèle volumétrique complet ou une vue à 360°.

Not canonized : les alias historiques de couleur et sélecteurs de téléphone inactifs, les petites légendes à 11px, les éventuels kickers décoratifs et les anciens comptes rendus contradictoires ne sont pas des motifs à étendre. Aucune correction UI ni modification des données dans cette passe documentaire.
