# Méthode du radar

## Ce que l’on cherche

**Contenu** : thèmes, univers, formats (histoires pour dormir, ASMR…). **Consommation** : produits et pratiques discutés (créatine, magnésium…). On mesure de l’attention, pas des achats. **Talents** : créateurs publics dont le travail mérite une revue humaine ; la bio et les abonnés ne prouvent pas la qualité artistique.

## Données et dates

Bluesky : quatre périodes closes de sept jours, même requête et même limite de 100 résultats par période. Chaque post conserve son URL et sa date ; doublons d’identifiants retirés. `cursor` présent signifie qu’un plafond peut masquer des résultats : aucune croissance ni score n’est alors validé. Les nombres sont ceux des publications indexées renvoyées, pas le volume total du réseau. Les totaux `hitsTotal` non documentés ne servent pas au classement.

Mastodon : utilisations d’un hashtag sur trois jours clos, comparées aux trois précédents, dans la couverture d’une instance. Cette série reste séparée de Bluesky. Wikimedia : consultations humaines d’une page anglaise, tous pays ; deux années sont comparées à saison identique, la série contient jusqu’à trois ans. Les pages peuvent être des proxys trop larges. Europe PMC : métadonnées de publications, non évaluées médicalement et exclues du score.

APIs : https://docs.bsky.app/docs/api/ ; https://docs.joinmastodon.org/methods/tags/ ; https://doc.wikimedia.org/generated-data-platform/aqs/analytics-api/reference/page-views.html ; https://europepmc.org/RestfulWebService . Aucun scraping Reddit, TikTok ou Google Trends non officiel.

## Mathématiques simples et vérifiables

Vecteur du sujet : croissance, accélération, persistance, diversité.

- Croissance g = N récent / N précédent − 1. Base précédente >=3.
- Accélération = (N4−N3) − (N3−N2).
- Persistance courte = nombre de jours distincts actifs /7.
- Diversité = nombre d’auteurs distincts de la dernière semaine.

Normalisation entre0 et1 : min(1,max(0,g/2)), min(1,max(0,accélération/max(1,N3))), jours/7, min(1,auteurs/20).

Indice de priorité =100 × (0,40 croissance normalisée +0,15 accélération normalisée +0,25 persistance +0,20 diversité). **Poids de conception non appris, non calibrés comme probabilités.** Aucun pourcentage de chances de succès n’est annoncé.

Alerte courte : réponse comparable non plafonnée, croissance>=30%, >=8 publications, >=5 auteurs, >=3 jours actifs. Sinon veille. Une source en erreur ne vaut pas zéro. Une observation sociale de plus de36 heures ne doit pas produire d’alerte actuelle.

Projet long à étudier : alerte sociale vérifiable ET au moins730 jours Wikimedia contigus, attention annuelle en hausse>=10%, présence mensuelle, puis examen de la correspondance entre page et pratique. Une confirmation Mastodon est affichée séparément. Cela autorise une **étude**, pas une promesse que l’intérêt durera encore2–3 ans. Les délais de fabrication sont des hypothèses à valider avec Mediawan.

## Talents

Profils publics déclarant une activité de création, écriture, podcast ou coaching ET un lien au bien-être. Pas d’inférence d’expertise médicale. Suivi de l’audience Bluesky, au moins7 jours avant calcul ; base>=20 abonnés. Signal si +10% et au moins20 abonnés supplémentaires. Revue humaine du portfolio et des droits obligatoire avant proposition. Un premier relevé apparaît en veille.

## Utilité marginale

Collecter volontairement auprès d’un même participant son utilité totale ressentie U(q), sur une échelle subjective0–100, après q répétitions. Le gain apparié est ΔU(q)=U(q+1)−U(q). Le tableau affiche la moyenne des gains pour les mêmes participants aux deux niveaux. Codes P001… uniquement. Échelle exploratoire, biais d’auto-sélection et de déclaration possibles ; pas d’estimation causale.

Une baisse de ΔU peut expliquer une lassitude individuelle ; de nouveaux arrivants peuvent cependant soutenir une tendance collective. L’utilité ne détermine donc pas seule la durée de tendance. Sans relevés appariés, le produit dit qu’aucune preuve d’utilité marginale n’est disponible. Aucun paramètre de simulation arbitraire ne classe les tendances.

## Limites et validation à venir

Les réseaux suivis ont leurs propres publics et index ; le panel ne représente pas la France, TikTok ou tous les consommateurs. Les posts commerciaux, bots et homonymes nécessitent une revue. Une hausse de messages peut correspondre à une polémique ou à un danger. Les références scientifiques ne prouvent ni popularité ni sécurité.

La capacité prédictive n’est pas encore validée hors échantillon. Les exécutions datées et observations sont conservées pour comparer les alertes aux volumes àJ+7 etJ+28, sans reconstruire artificiellement les décisions passées. La première version sert à repérer et documenter des signaux, pas à affirmer avec certitude quelles tendances vont réussir.

## Découverte, recherche et actualisation quotidienne

Le moteur mesure les sujets surveillés, explore huit requêtes larges bien-être, extrait des expressions et hashtags, puis mesure automatiquement jusqu’à six nouveaux candidats par passage. Il exige trois auteurs et trois textes distincts pour le repérage lexical. L’axe proposé est une règle lexicale à vérifier, pas une classification experte. Un candidat ne devient pas automatiquement une tendance. Les recherches sont échantillonnées et plafonnées ; une période plafonnée n’obtient pas de score de croissance.

La recherche « Rechercher dans les preuves collectées » utilise SQLite FTS5/BM25. Elle retrouve des extraits et produit une synthèse extractive avec références, durée observée et recommandation provenant du moteur. Il n’y a pas de LLM génératif ni d’embeddings : nous ne la présentons pas comme un RAG sémantique ou un prédicteur. Sources techniques : https://www.sqlite.org/fts5.html et https://docs.bsky.app/.

Le serveur actualise toutes les 24 h lorsqu’il fonctionne. Le workflow `.github/workflows/daily-radar.yml` programme aussi une collecte à 06:15 UTC et permet un lancement manuel. Il publie uniquement le JSON public daté ; jamais la base du questionnaire ni les clés. Les relevés d’abonnés publics déjà datés sont repris du JSON pour poursuivre le suivi sur une machine neuve. GitHub peut retarder un déclenchement planifié ; un déploiement professionnel nécessitera supervision, alertes et hébergement dédié.

## Durée et utilité marginale

Le graphique propose les quatre semaines sociales et l’historique Wikipédia mensuel disponible. Ce sont deux unités différentes, jamais additionnées. Le temps long exige au moins deux ans d’historique, sa progression et un signal social ; aucun historique ne garantit la demande pendant la fabrication d’un film.

Le questionnaire permet le calcul apparié ΔU(q)=U(q+1)−U(q). Sur au moins cinq personnes ayant quatre relevés consécutifs, on compare le gain final au premier gain positif pour les mêmes personnes : ratio moyen <50 % = lassitude rapide ; ≥80 % = bénéfice maintenu ; entre les deux = indéterminé. Ce sont des seuils exploratoires déclarés, sans validation prédictive. Une lassitude rapide bloque une recommandation longue contradictoire et favorise un test court. Un bénéfice maintenu est une corroboration, jamais une conversion en mois de demande. Sans panel : « non mesuré ». La note 0–100 est déclarative ; aucune utilité cardinale universelle ni effet causal n’est supposé.

Les formats suggérés sont adaptés aux activités documentaire, séries, cinéma et digital de Mediawan (https://www.mediawan.com/en/mediawan). Les délais sont nos hypothèses de fabrication à valider avec le client, pas des délais officiels du groupe. Les sujets santé sont des angles d’enquête ; le radar ne recommande pas la consommation de produits.

Pour les talents, le suivi distingue aussi une progression récente et une présence durable : cette dernière nécessite au moins 180 jours, 26 relevés et une progression de 10 % sur 90 jours, en plus du contrôle de fraîcheur. Elle peut justifier l’étude d’une collaboration ou d’un documentaire à horizon de fabrication 3–12 mois, pas une garantie pour un film à trois ans.

La recherche est volontairement bornée aux références collectées. Elle utilise des synonymes français/anglais explicites (ex. sommeil → sleep/dormir), pas un modèle sémantique. Les textes copiés et les expressions manifestement parasites sont filtrés au repérage ; la qualité des regroupements reste à auditer par une personne.

## Version centrée sur l’utilité estimée — règle du prototype

L’écran principal affiche seulement les dossiers disposant d’une trajectoire de bénéfice documentée. La découverte et les API continuent en arrière-plan ; les dossiers sans cette information sont masqués. Un axe peut donc être vide. Les blocs de recherche documentaire, état moteur et explication générale ont été retirés de la vue principale.

La classification visible est une **orientation éditoriale estimative**, pas une durée collective démontrée : maintien du bénéfice par séance → piste longue à étudier ; érosion rapportée → format court conseillé. Ce choix du prototype n’a pas été validé comme modèle prédictif. Il ne faut pas le présenter comme une conséquence nécessaire de la théorie microéconomique.

- **Soupir cyclique et méditation de pleine conscience** : calcul original sur les données anonymisées de Balban et al. (2023), Dryad DOI 10.5061/dryad.mpg4f4r0v, archive https://zenodo.org/records/7531489, licence CC0. L’indicateur est le gain PANAS positif après − avant chaque séance ; il sert de proxy du bénéfice d’un usage. Pour comparer les semaines, les mêmes personnes doivent avoir au moins deux séances chronométrées ≥4 minutes dans chacune des quatre semaines. Moyennes individuelles puis moyenne de groupe, bootstrap apparié exploratoire. Les résultats décrivent 28 jours, sans établir une durée de tendance ni une causalité chez le public Mediawan. La sélection des personnes complètes peut biaiser les résultats. La sensibilité utilisant tous les timers est fournie.
- **Magnésium glycinate** : trois récits publics repérés manuellement, deux d’érosion et un de maintien. Codage qualitatif, échantillon de convenance non représentatif ; aucun score U(q), aucune pente numérique ni pourcentage de consommateurs attribué. Les récits concernent des durées différentes : on ne calcule pas une vitesse commune de lassitude. Le court terme affiché est une orientation de production prudente, pas une preuve sur la durée du marché ou un effet clinique.

Les forums contiennent des témoignages, parfois contradictoires. Ils ne prouvent pas l’efficacité ou la sécurité d’un produit. Les dates, URL et paragraphes sont dans output/forum-references.json. Il n’existe toujours pas de connecteur de collecte automatique Reddit : liens manuellement repérés uniquement. Les travaux scientifiques sont identifiés séparément.

Reproduire le calcul : `python public_benefit.py --download`. Il télécharge l’archive publique CC0 et régénère output/public-benefit.json ; le SHA256, le groupe d’origine et la méthode sont conservés. Les données individuelles de l’étude ne sont pas incluses dans le dépôt de l’application, seulement les agrégats. Les questionnaires privés ne sont jamais publiés.

## Console interactive et nouvelles propositions

La console est une aide à la décision éditoriale. En mode Mesures, elle montre des indicateurs de bénéfice ou d’appréciation observés, qui ne sont pas une mesure cardinale universelle de l’utilité. Son orientation éditoriale reste une règle exploratoire du prototype. En mode Modèle, les paramètres sont illustratifs : m(q)=100 exp(−k(q−1)), U(N)=Σm(q) pour q=1..N, lim U=100/(1−exp(−k)). Le seuil k≥0,2 donne « court » ; sinon « long ». Les presets utilisent k=0,6 et k=0,06. Ce seuil est une convention de démonstration, pas un résultat empirique. Les répétitions ne sont jamais transformées en jours ou années de marché. Les calculs de la simulation actuellement affichée sont séparés des données réelles dans Sources et calculs.

Clips émotionnels : analyse descriptive indépendante du CSV public Figshare 25000364, Schoeller et al., CC BY 4.0. L’ordre réel de visionnage est reconstruit avec FL_24_DO. 90 lignes complètes sur 91 donnent une note moyenne de 5,58 au premier rang et 4,52 au sixième (−18,9 %). Les vidéos sont différentes et l’article décrit 58 participants : cette analyse ne reproduit donc pas l’échantillon publié. Le modèle exponentiel des six moyennes est un ajustement descriptif, sans validation hors échantillon. Cet indicateur ne prouve ni un effet clinique ni la durée d’une tendance collective. Reproduction : python chills_benefit.py --download. Données agrégées, méthode, hash et référence dans output/chills-benefit.json ; pas de données individuelles publiées dans l’application.

Les projets proposés sont des concepts originaux non commandés par Mediawan : collection sociale, décryptage, enquête numérique, documentaire, fiction ou test de voix selon le sujet et le scénario. Les délais de fabrication sont des hypothèses à valider avec Mediawan. La piste fiction sur la méditation est aussi contextualisée par les enquêtes NHIS du NCCIH (États-Unis, 2002/2022), qui ne mesurent pas l’audience française d’un film.

Talents : trois profils publics sont retenus pour leur production déclarée (méditations audio, danse somatique, yoga nidra), avec propositions d’audition ou portrait. La progression n’est pas encore démontrée et aucune utilité marginale n’est inventée pour leurs spectateurs. Leur présence dans l’axe Talents correspond à du repérage, pas à une prévision certaine de célébrité.
