# Démonstration du radar — 5 minutes

1. Ouvrir le radar : les trois axes sont Contenu, Consommation, Talents. La liste montre le statut réel, pas une promesse de succès.
2. Cliquer Actualiser. Le serveur interroge les API, conserve le dernier résultat valide et recalcule les alertes. Attendre la fin du suivi de collecte (environ deux minutes lors du premier essai, variable).
3. Ouvrir une alerte récente. Montrer les quatre semaines, Pourquoi ce classement et les liens exacts. Expliquer : progression + auteurs différents + diffusion sur plusieurs jours. Un petit échantillon ou un plafond de recherche ne reçoit pas de classement trompeur.
4. Cliquer Historique long. Il montre les consultations Wikipédia mensuelles quand elles existent. Une série courte ne prouve pas une durée longue. Si aucun sujet ne remplit les conditions longues, le radar le dit. Cela évite d'engager un film sur une simple pointe récente.
5. Montrer Projet Mediawan : signal rapide → capsule ou entretien test ; historique durable corroboré → étude documentaire ou série. Les délais de fabrication sont des hypothèses à valider avec Mediawan.
6. Ouvrir la recherche de preuves, taper sommeil ou peptides. Les extraits et liens proviennent de la collecte, avec une synthèse extractive. Ce moteur n'est pas un LLM omniscient.
7. Montrer Talents : suivi public des créateurs. Un premier compteur ne démontre pas une émergence. Le radar accumule les relevés ; sept jours minimum avant son premier calcul de progression.
8. Utilité marginale : ΔU = utilité totale après la prochaine répétition − utilité totale avant. Sur le même groupe, un gain qui s'effondre suggère une lassitude ; un gain maintenu soutient la répétition. Sans questionnaire rempli, afficher « non mesuré ». Ne pas importer de faux répondants pendant la démonstration.
9. GitHub → Actions → Daily wellbeing radar : montrer le dernier passage, son résultat et sa date. Le serveur local n'a pas besoin de rester ouvert pour ce passage GitHub. Les clones récupèrent le dernier JSON publié.

## Réponses simples au jury

- **Que prédit-il ?** Il classe des signaux à examiner. Aucune probabilité de succès ou date de fin validée : il faut une évaluation rétrospective pour cela.
- **Pourquoi des API publiques ?** Collecte reproductible et référencée. Bluesky pour les discussions, Mastodon pour une corroboration locale, Wikimedia pour le contexte historique, Europe PMC pour repérer les travaux scientifiques. YouTube est un connecteur optionnel qui exige une clé et affiche les compteurs officiels séparément.
- **Pourquoi pas tous les réseaux ?** Pas d'accès approuvé à Reddit ou TikTok. Nous ne les présentons pas comme connectés et ne contournons pas leurs conditions.
- **C'est un RAG ?** Recherche documentaire BM25 et restitution extractive sourcée, sans modèle génératif dans cette version. Un RAG sémantique avec LLM est une extension possible ; il ne remplacera pas les mesures de tendance.
- **Impact mesuré ?** Mesures vérifiées : sujets suivis, références indexées, délai de collecte et taux de réussite des sources dans le relevé. Le temps économisé chez Mediawan et la qualité prédictive ne sont pas encore mesurés.
- **Coût ?** Pas de modèle payant ni de dépendance Python externe. Les quotas, le stockage et les minutes GitHub restent soumis aux conditions de chaque service ; aucun coût d'entreprise nul garanti.
- **Prochaines étapes ?** Panel volontaire et consenti, vérification éditoriale des talents, sources supplémentaires autorisées, données françaises, évaluation chronologique sans fuite d'information, puis pilote Mediawan avec comparaison du temps de veille et des alertes utiles.
