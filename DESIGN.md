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
    fontSize: "32px"
    fontWeight: 500
    lineHeight: "40px"
    letterSpacing: "-0.8px"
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
  panel: "20px"
  control: "10px"
  row: "12px"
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
    backgroundColor: "#f1f6fa06"
    textColor: "#edf8ff"
    rounded: "{rounded.control}"
    padding: "12px 16px"
    width: "272px"
  analysis-panel:
    rounded: "{rounded.panel}"
    padding: "24px 32px"
---

## Overview

**Creative North Star: "Le signal dans la nuit"**

L’application Enterprise s’ouvre directement sur le radar, avec sélection, analyse, sources et protocole d’utilité. La présentation cinématographique reste disponible via « Présentation » dans l’en-tête, puis « Retour au radar » ; ses scripts sont chargés à la première ouverture. Ce changement de priorité est autorisé, sans suppression des sections ni modification des données, API ou calculs.

La présentation reprend la référence Tenzio explicitement choisie : nuit bleutée, éclairage cyan saturé, Manrope, grande typographie et scènes cinématographiques. Le code livré est la source de vérité ; aucune équivalence pixel par pixel n’est certifiée.

La caméra visible combine une image photoréaliste originale transparente et un maillage Three.js texturé légèrement déplacé pour la parallaxe du pointeur, puis la perspective CSS de la scène. Ce relief ne constitue pas un modèle volumétrique complet ni une vue à 360°. Le raster original reste le secours. Le moniteur SVG utilise les vrais sujets. PRODUCT.md et METHODS.md portent les contraintes produit et de mesure.

**Key Characteristics:**
- Nuit bleutée et éclairage cyan saturé
- Manrope et actions principales blanches
- Images détourées, relief WebGL mesuré et fluide WebGL réel
- Radar Enterprise en premier, chrome neutre et sources lisibles

## Colors

Enterprise : trois rôles de texte neutres (#f1f4f6, #bdc7cf, #96a6b2), séparations discrètes (#e4edf514), accent sur la courbe et la sélection. Aucun halo coloré derrière le travail. Primary : blanc pour les actions principales de présentation. Le cyan accent porte liens, sélection, courbes et illumination. Neutral : nuit pour le fond ; paper et surface pour les couches ; ink pour le texte ; muted pour le contexte ; line pour les séparations. Le fond de scène passe du noir bleuté au teal saturé (#007b92) avant son bord sombre. Les arches cyan sont décoratives. Les teintes ambre des statuts restent locales.

**The Evidence First Rule.** Les couleurs organisent les preuves ; elles ne certifient ni causalité, ni succès futur.

## Typography

**Display Font / Body Font:** Manrope locale, puis system-ui et sans-serif. Le radar Enterprise utilise des titres (32px/40px, 500, −0,8px), mobiles (28px/36px, −0,6px), noms de ligne (14px/20px, 500), métadonnées (au moins 12px, tracking 0), corps (14px/22px). Les chiffres comparables restent tabulaires. La présentation conserve display desktop (72px/80px, 700), desktop compact (56px/64px), tablette/mobile (40px/46px). Cette échelle de vitrine n’est pas appliquée au travail.

**The One Family Rule.** Manrope porte la vitrine et les données ; les chiffres comparables utilisent les chiffres tabulaires.

## Layout

Le radar est le premier écran par défaut, sans vitrine à parcourir. En-tête horizontal sticky (76px desktop, 112px jusqu’à 899px), conteneur de travail (1344px) et gouttières (32px, 20px mobile). La sélection mesure 288px, puis 256px jusqu’à 1100px, avec un écart de 24px vers l’analyse. Les lignes ont toutes 112px ; noms sur deux lignes au maximum. Jusqu’à 899px, la liste disparaît au profit du sélecteur natif. L’analyse se simplifie en une colonne jusqu’à 1100px.

La présentation facultative conserve la séquence sticky desktop (580vh), la caméra de droite à gauche, les trois chapitres, la méthode, les bandes photo et le chrome Mediawan. Les scripts WebGL et de défilement sont chargés à la demande. Les commandes de retour et d’axes ramènent au radar. Le flux statique reste utilisé sur petits écrans ou avec mouvement réduit.

## Elevation & Depth

La caméra repose sur une texture transparente appliquée à un plan Three.js subdivisé (160 × 100) et déplacé en profondeur, avec faible rotation au pointeur. Le raster est conservé en secours en cas d’erreur WebGL ; le groupe suit aussi une perspective CSS (1400px), rotation et déplacement lié au défilement. Le moniteur SVG représente une série réelle normalisée ; l’absence de série ne produit pas de courbe inventée. Le cinéaste âgé familier est conservé dans output/assets/filmmaker-original-cutout.png : détourage alpha édité par génération d’image, couche photographique et non personne volumétrique. Le titre reste au-dessus de cette couche (z-index 8). La clôture Mediawan utilise une image générée de chrome liquide ; l’ancien SVG n’est plus l’actif nominal.

Les panneaux de méthode utilisent du blanc translucide à 10 %, un flou de fond (16px), des reflets internes et une entrée décalée de .2 à 1 en échelle, avec flou d’entrée jusqu’à 4px. Le fluide du héros est une simulation WebGL réelle, distincte des arches SVG. Il répond au pointeur précis et s’arrête avec pause, mouvement réduit, onglet masqué, sortie de vue ou progression narrative. Le travail utilise seulement deux panneaux extérieurs en verre neutre : fond #e2f0f804, flou (24px), saturation (0,8), séparation discrète et aucune ombre. Graphique, fabrication, décision et outils n’ont plus de cartes imbriquées ni de flou. Les reflets et effets riches restent réservés à la présentation. Les dialogues conservent leur ombre (0 32px 100px #0009).

**The Useful Depth Rule.** La profondeur appartient à la scène de présentation ; les contrôles de travail restent stables et lisibles.

## Shapes

Dans le radar : contrôles (10px), lignes (12px), panneaux extérieurs (20px, analyse mobile 16px), statut en texte avec point discret. Dans la présentation : actions en pilules (30px), panneaux de méthode (24px). Les dialogues conservent leurs rayons existants. La silhouette photographique de caméra ne constitue pas un token géométrique réutilisable. Les données sont séparées par des lignes fines et des couches graphite.

## Components

- **Buttons:** commandes Enterprise neutres, rayon 10px, poids 500 ; actualisation (40px desktop), focus (2px, décalage 3px). Transitions nommées (160ms, cubic-bezier(.22,1,.36,1)), aucune réduction à la pression. Présentation : primaire blanc, action d’introduction desktop 54px.
- **Inputs:** recherche neutre translucide, rayon 10px, largeur 272px desktop / 232px tablette / pleine largeur mobile. Sélecteur natif affiché jusqu’à 899px.
- **Navigation:** axes horizontaux, état sélectionné blanc et soulignement cyan ; fond opaque flouté au-dessus du travail.
- **Analysis panel:** sujet, signal observé, proposition, historique réel ou absence d’historique explicite, preuves dépliables et protocole d’utilité observée. La sélection reçoit une teinte neutre discrète, sans halo ; graphique et production restent dans le même plan de lecture. Les cartes consomment les cas du moteur via l’API ; leurs comptes et états dépendent de la collecte, jamais d’un nombre canonique figé.
- **Horizon chip:** statut textuel cyan ou ambre ; la couleur ne remplace jamais le libellé.
- **Camera monitor:** titre, badge et courbe alimentés par radar:subject ; les chapitres peuvent choisir un cas réel correspondant à leur axe.
- **Engine status:** date de collecte, disponibilité des sources et limites lisibles ; une erreur de source ne représente pas zéro.
- **Utility evidence:** import volontaire de relevés anonymes U(q), gains appariés entre les mêmes participants à q et q+1. Sans relevés appariés, aucune preuve d’utilité disponible ; aucun résultat empirique n’est supposé et aucun paramètre arbitraire de simulation ne classe les tendances.
- **Glass steps:** trois panneaux translucides décalés sur desktop, pleins dans le flux mobile et avec mouvement réduit.
- **Closing wordmark:** image originale chrome liquide Mediawan, sans emprunt d’image à Tenzio.

Sources : simple-radar.html ; output/design-polish.css ; output/unslop.css (surcharges Enterprise finales) ; output/unslop.js ; output/reference-camera.js ; output/camera-depth.js ; output/scroll-story.js ; output/radar-fluid.js ; trend_engine.py ; server.py ; METHODS.md ; README.md. Référence épinglée : https://tenzioapp.com. Build déclaré code dans .impeccable/config.local.json. Aucun fichier Figma créé. Cette passe documentaire inspecte les sources. Vérification navigateur rapportée par l’agent principal : largeurs 1440, 768 et 390px sans débordement ; ouverture et retour de la présentation vérifiés via CUA. La capture native CUA n’est pas un fichier sur disque. Ces contrôles ne constituent pas une matrice exhaustive ni une nouvelle validation de tous les traitements backend. L’état moteur comp du 2 décembre est archivé ; aucun gate comp, spec ou plates n’est déclaré passé.

Méthode adaptée : **Unslop by Damir Sokolovsky**, [heydamir/unslop](https://github.com/heydamir/unslop), licence **CC BY 4.0**. Audit : .impeccable/review/unslop-audit.md. Avant → après mesuré dans le code : verre bleu flou 24px/saturation 1,3 et rayons 26px → verre neutre extérieur seul, saturation 0,8 et rayon 20px ; recherche rayon 24px/280px → rayon 10px/272px ; titre d’analyse 26px/650 hérité (tablette 30px, mobile 28px) → 32px/40px/500 desktop, 28px/36px mobile. Les anciens styles restent disponibles sous la présentation et sont supplantés dans le radar Enterprise.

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

## Recherche et mesures (3 décembre)
Le travail conserve la vue liste/analyse. Recherche documentaire repliée sous le filtre ; ouverture d’un résultat ferme la recherche et sélectionne son dossier dans le bon axe. Deux contrôles de période changent la courbe, sans mélanger les unités. Les justifications détaillées restent repliées ; l’utilité marginale expose un statut court et ouvre les mesures appariées. Ne pas remplacer un résultat absent par une simulation. Collecte quotidienne locale et workflow GitHub documentés dans METHODS.md.


## Vue centrée sur l’utilité estimée
La vue principale n’affiche plus recherche, état moteur ni guide de liaison au projet. Elle filtre les cas disposant d’une trajectoire documentée, montre l’indicateur de bénéfice estimé et l’orientation court/long, puis la proposition Mediawan. Les sources exactes, la méthode et les limites restent à un clic. Les forums ont un lien direct vers le fil et un emplacement précis ; les études ont leur archive et leurs colonnes de calcul. Ne pas dessiner de courbe numérique pour un témoignage qualitatif. La collecte API continue en arrière-plan.
