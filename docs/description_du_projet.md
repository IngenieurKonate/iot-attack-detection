# Description du projet

**Module :** Réseaux et protocoles de communication
**Filière :** Big Data et Intelligence Artificielle (S5), ENSA Tétouan
**Enseignante :** Prof. Ikhlass BOUKROUH
**Année universitaire :** 2026-2027

---

## 1. Sujet attribué : Projet n°4

| Élément | Valeur |
|---|---|
| Projet | Réseau d'une ville intelligente |
| Problématique IA | Détection des attaques ciblant les équipements IoT |
| Dataset à utiliser | CICIoT2023 |

### Contexte

Une collectivité territoriale souhaite développer une infrastructure de communication permettant de connecter différents services urbains, notamment :

- la gestion de la circulation,
- l'éclairage public,
- la surveillance environnementale,
- les services administratifs.

Ces services reposent sur des équipements et des systèmes connectés qui doivent échanger des informations avec différents centres de gestion et de supervision.

La collectivité souhaite disposer d'un réseau capable de faciliter la coordination des services urbains, d'assurer la disponibilité des communications et de répondre aux besoins croissants d'une ville connectée.

---

## 2. Organisation générale du projet

Le projet est organisé en deux parties, à réaliser toutes les deux par chaque groupe :

1. **Partie 1 : Conception et simulation réseau** avec Cisco Packet Tracer (prise en charge par un autre membre du groupe).
2. **Partie 2 : Intelligence artificielle appliquée aux réseaux informatiques** (objet de ce dépôt).

### Objectifs du projet

- Mobiliser les connaissances acquises en réseaux et protocoles de communication.
- Concevoir, configurer, tester et diagnostiquer une infrastructure réseau avec Cisco Packet Tracer.
- Analyser des données réseau et développer des modèles d'IA adaptés aux problématiques étudiées.
- Comparer et évaluer les performances de différentes approches de modélisation.
- Justifier les choix techniques, analyser les résultats et présenter une démarche structurée.

---

## 3. Partie 1 : Conception et simulation réseau (rappel)

Conception et simulation d'une infrastructure réseau adaptée au domaine (ville intelligente), en commençant par une analyse des besoins : zones fonctionnelles, utilisateurs, équipements, services à déployer, contraintes de communication et de sécurité.

Aspects à couvrir :

- **Conception de l'architecture :** zones fonctionnelles, choix des équipements, topologie.
- **Adressage et interconnexion :** plan d'adressage IPv4, sous-réseaux, routage.
- **Protocoles et services :** protocoles et services réseau adaptés aux besoins.
- **Réseaux sans fil et objets connectés :** intégration Wi-Fi ou IoT si le contexte le justifie.
- **Sécurité réseau :** identification des risques et mécanismes de protection.
- **Tests et validation :** vérification du fonctionnement, analyse des communications, diagnostic.

---

## 4. Partie 2 : Intelligence artificielle (notre périmètre)

Concevoir et développer une solution d'IA répondant à la problématique **« Détection des attaques ciblant les équipements IoT »**, à partir du dataset **CICIoT2023**.

Le travail doit commencer par une analyse de la problématique et du jeu de données afin d'identifier les caractéristiques étudiées, les objectifs de la modélisation et les résultats attendus. À partir de cette analyse, proposer une démarche de modélisation cohérente.

### 4.1 Aspects obligatoires

- **Analyse exploratoire et préparation des données :** présentation du jeu de données, analyse statistique, visualisation, nettoyage, traitement des valeurs manquantes et prétraitement des données.
- **Développement des modèles :** sélection, implémentation et comparaison de plusieurs approches de Machine Learning et/ou de Deep Learning adaptées à la problématique.
- **Évaluation des performances :** choix de métriques adaptées, comparaison des résultats et analyse des erreurs de prédiction.
- **Analyse critique :** discussion des résultats obtenus, des limites des approches développées et des améliorations possibles.

### 4.2 Approfondissements encouragés (bonus)

- **Optimisation des modèles :** recherche et ajustement des hyperparamètres (GridSearchCV, RandomizedSearchCV, Optuna, optimisation bayésienne, etc.).
- **Interprétation et explicabilité :** SHAP, LIME ou importance des caractéristiques pour mieux comprendre les prédictions.
- **Techniques avancées d'IA :** intégration de LLM, méthodes d'ensemble avancées, architectures de Deep Learning ou autres approches pertinentes.
- **Autres améliorations :** fonctionnalités, expérimentations ou méthodes supplémentaires améliorant la qualité et l'intérêt de la solution.

Ces approfondissements peuvent être valorisés lors de l'évaluation, **sous réserve d'une maîtrise technique démontrée, d'une justification pertinente des choix et d'une analyse approfondie des résultats**.

> **Attention :** toute technique supplémentaire non maîtrisée ou insuffisamment expliquée ne donnera lieu à aucune valorisation.

Les choix techniques seront discutés et validés progressivement, en tenant compte des remarques formulées lors des séances.

---

## 5. Livrables

Chaque groupe doit remettre :

1. **Un fichier Cisco Packet Tracer (.pkt)** contenant l'infrastructure réseau finale fonctionnelle.
2. **Le code source de la partie IA**, avec les fichiers nécessaires à son exécution et les références du jeu de données utilisé.
3. **Un rapport PDF** présentant l'analyse des besoins, la conception réseau, les configurations et les tests réalisés, la méthodologie IA ainsi que les résultats expérimentaux.

### Soutenance

Présentation finale comprenant :

- la démarche adoptée,
- les résultats obtenus,
- une démonstration pratique des réalisations.
