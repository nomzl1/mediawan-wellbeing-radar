# Mediawan · Radar bien-être

Prototype étudiant de veille éditoriale. Trois axes : **contenu**, **consommation**, **talents**. La console relie des indicateurs documentés à une proposition de média. **Mesures** affiche les observations ; **Modèle** permet de tester une simulation de décroissance de l’utilité marginale. Le classement du prototype reste estimatif.

## Ouvrir le site sur son ordinateur

**Pour l’équipe :** aucune clé API ni Docker nécessaire pour lancer la démonstration. Le code, les polices, les visuels et un relevé public daté sont inclus.


1. Télécharger le dépôt avec **Code → Download ZIP**, puis décompresser tout le dossier.
2. Installer Python **3.10 ou plus récent** si nécessaire : https://www.python.org/downloads/ . Sous Windows, cocher « Add Python to PATH ».
3. Sous Windows, double-cliquer sur **Lancer-Radar.cmd**. Sinon ouvrir un terminal dans ce dossier et taper :

```sh
python launch.py
# Sur Mac/Linux : python3 launch.py
```

Le navigateur ouvre http://127.0.0.1:8504/app.html . Garder le terminal ouvert. Aucune bibliothèque Python à installer. Les fichiers graphiques et polices sont inclus localement.

## Ce qui fonctionne

- Collecte publique Bluesky : quatre semaines closes comparées, publications et liens exacts, auteurs distincts, jours actifs.
- Mastodon : historique des hashtags depuis mastodon.social, confirmation distincte sur trois jours contre trois jours.
- Wikimedia : trois ans d’attention quotidienne, mise en contexte des sujets longs. Une page générale ne prouve pas une pratique précise.
- Europe PMC : références bibliographiques séparées des preuves de tendance.
- Découverte de mots/hashtags supplémentaires en arrière-plan ; les dossiers affichés sont filtrés selon les preuves disponibles.
- Talents : recherche de profils professionnels déclarés, vérification de leur biographie bien-être et relevés quotidiens d’abonnés. **Au moins 7 jours et une base suffisante sont nécessaires avant de parler de progression.** Pas de faux historique.
- Actualisation au démarrage puis toutes les 24 heures pendant que le serveur fonctionne. Bouton **Actualiser** pour lancer une collecte manuelle. Données et exécutions dans SQLite local.
- Console interactive : courbe → court/long terme → projet Mediawan. Les paramètres du mode Modèle sont illustratifs ; les données réelles restent séparées.
- Utilité marginale : import de mesures anonymes répétées, comparaison appariée entre q et q+1. Aucun résultat de satisfaction n’est déduit des vues.

## YouTube (facultatif)

Dans **Sources et fonctionnement**, saisir une clé YouTube Data API v3. Elle reste seulement en mémoire jusqu’à l’arrêt du serveur. Cliquer ensuite sur Actualiser.

Pour le suivi après redémarrage, la personne qui héberge peut définir `YOUTUBE_API_KEY` dans son propre environnement. Ne jamais déposer une clé dans le dépôt. Aucune clé n’est fournie dans ce projet.

YouTube fournit les vidéos et compteurs officiels, **hors score du radar** : ses conditions limitent les métriques dérivées sans autorisation spécifique. Les données API non autorisées sont purgées au-delà de 30 jours. Documentation : https://developers.google.com/youtube/terms/developer-policies .

## Comprendre les résultats

Voir [METHODS.md](METHODS.md). Un échantillon plafonné, une source indisponible ou une base trop petite ne deviennent jamais une preuve de croissance. Une ancienne observation reste datée et passe en veille si elle est trop ancienne.

Le dépôt contient un relevé public daté dans `output/engine-live.json`. Le suivi reprend les historiques publics disponibles ; les nouvelles observations sont collectées par le serveur. Les questionnaires privés restent propres à chaque ordinateur et ne sont pas fusionnés.

Serveur local arrêté : sa collecte locale s’arrête. Le workflow **GitHub Actions → Daily wellbeing radar** poursuit séparément le relevé quotidien et publie le JSON dans ce dépôt. Pour récupérer ses derniers fichiers, télécharger à nouveau le ZIP ou lancer `git pull`. Le site local reste accessible uniquement sur votre ordinateur.

## Docker (optionnel)

```sh
docker build -t mediawan-radar .
docker run --rm -p 127.0.0.1:8504:8504 -v mediawan-radar-data:/app/data mediawan-radar
```

Puis ouvrir http://127.0.0.1:8504/app.html .

## Vérifier le moteur

```sh
python -m unittest test_trend_engine.py
```

Tests : fenêtres manquantes, plafonds, base nulle, diffusion entre auteurs, normalisation, temps long, utilité appariée et validation de la clé. Aucun accès réseau pendant ces tests.

## Fichiers et confidentialité

`server.py` : serveur local. `trend_engine.py` : collecte, historique, sélection. `utility_evidence.py` : relevés volontaires. `output/` : interface et assets. `data/` : bases locales, ignorées par Git. Aucune donnée personnelle de questionnaire, clé, PDF d’école ou historique privé n’est inclus.

Photos d’ambiance Unsplash : crédits dans `output/assets/photos/credits.html`. Les visuels détourés et le lettrage chrome sont générés ; ils ne représentent pas des collaborateurs Mediawan. Les scènes utilisent une profondeur WebGL/CSS et une simulation fluide WebGL ; pas une caméra filmée sous tous les angles. Licences des bibliothèques et de Manrope dans `output/assets/`. Interface inspirée de Tenzio, sans réutilisation de ses photos ou modèles.

## Interface entreprise · Unslop

L’application ouvre **Accueil**. Le menu sépare **Présentation** (scène animée chargée à la demande) et **Radar** (outil de décision). La vue radar garde les sujets, la courbe, l’orientation éditoriale et le projet proposé ; les sources sont à un clic.

Polissage effectué avec [Unslop](https://github.com/heydamir/unslop), par **Damir Sokolovsky (@heydamir)**, sous **CC BY 4.0** : rythme des espacements, trois rôles de texte, sélection discrète, graphique principal et suppression des cadres imbriqués. Adaptation au radar Mediawan ; Manrope, palette et visuels précédemment validés conservés. Le skill est un outil de travail, pas une dépendance nécessaire pour lancer l’application.

Le radar comprend désormais une **découverte mesurée** de nouveaux sujets, une **recherche locale dans les preuves en arrière-plan**, des historiques consultables et un calcul d’utilité marginale à partir de relevés anonymes. Le suivi des talents conserve les compteurs quotidiens ; avant sept jours, aucun taux de croissance n’est inventé.

La collecte automatique GitHub est dans **Actions → Daily wellbeing radar**. La collecte locale fonctionne tant que le serveur est ouvert. Les nouveaux chiffres apparaissent après une collecte terminée ; le dernier relevé réussi reste disponible en cas d’échec. La recherche est extractive et sourcée, sans modèle génératif payant. Voir METHODS.md pour les seuils et limites.

La vue principale est désormais centrée sur **l’utilité marginale estimée** : exemples documentés uniquement, classement court/long présenté comme estimation et média conseillé. Les données et les discussions exactes s’ouvrent en un clic. Les forums sont un repérage manuel ; leurs messages ne sont pas convertis en fausses notes de satisfaction. Les mesures d’étude sont recalculées via `python public_benefit.py --download`. Le suivi API reste actif en arrière-plan. Un axe sans exemple documenté reste vide.


## Fonctionnalité phare : courbe → horizon → projet

Dans Radar, ouvrir un sujet puis choisir **Mesures** ou **Modèle**. Le mode Mesures affiche l’indicateur réellement observé ; le mode Modèle est une simulation explicitement signalée. **Baisse rapide** / **Baisse lente** changent immédiatement la courbe, l’orientation court/long et un projet concret adapté au sujet. Ce n’est pas un système qui prouve une durée future. Sources et calculs ouvrent les références et les hypothèses du modèle.

Les nouveaux agrégats de clips émotionnels sont reproduits par `python chills_benefit.py --download`. Voir METHODS.md pour l’écart entre le nombre de lignes de l’archive et l’échantillon décrit par l’article.
