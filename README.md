# Réseau d'une ville intelligente et détection des attaques IoT

[![Vidéo de présentation du projet](https://img.youtube.com/vi/jaU6mamzBTs/maxresdefault.jpg)](https://www.youtube.com/watch?v=jaU6mamzBTs)

*Cliquer sur l'image pour voir la vidéo de présentation (3 min).*

## Description du projet

Le projet comprend deux parties, techniquement indépendantes :

- **Partie réseau** ([`Infra_reseau/`](Infra_reseau/)) : conception et simulation sous Cisco Packet Tracer du réseau de la ville de Tétouan.
- **Partie IA** (reste du dépôt) : détection des attaques visant les objets connectés.

Le [rapport](<docs/rapport/Rapport_final_Reseau d'une ville intelligente.pdf>) et la [présentation](<docs/Presentation Reseaux  Ville Intelligente.pdf>) couvrent les deux parties.

### Partie réseau

Le réseau relie l'hôtel de ville, le centre de supervision et trois quartiers, avec 12 objets connectés. Il continue de fonctionner si une liaison tombe, et protège la ville par un pare-feu, une DMZ et des listes de contrôle d'accès. Installation et tests : [README de la partie réseau](Infra_reseau/README.md).

### Partie IA

Cette partie entraîne des modèles de Machine Learning qui détectent les attaques réseau visant des objets connectés, à partir du dataset **CICIoT2023** (63 fichiers CSV, environ 45 millions de lignes, 33 types d'attaques).

Concrètement, elle :

1. **Construit un dataset de travail équilibré** de 175 000 lignes (50 % trafic normal, 50 % attaques réparties à parts égales entre 7 catégories : DDoS, DoS, Mirai, Recon, Spoofing, Web, BruteForce).
2. **Détecte les attaques** (Benign ou Attaque) avec XGBoost et Random Forest, puis compare les deux modèles. XGBoost obtient le meilleur résultat : F1 = 0,89 et ROC AUC = 0,96.
3. **Identifie la catégorie de l'attaque** détectée avec un second modèle XGBoost multiclasse (accuracy = 0,81).

## Structure du dépôt

```
iot-attack-detection/
├── Infra_reseau/    # Partie réseau : simulation Packet Tracer (.pkt) et son README
├── data/            # Données CICIoT2023 brutes et préparées (non versionnées)
├── notebooks/       # Pipeline complet, à exécuter dans l'ordre
│   ├── 00_constitution_dataset.ipynb       # Échantillonnage équilibré des 63 fichiers
│   ├── 01_exploration.ipynb                # Analyse exploratoire
│   ├── 02_pretraitement.ipynb              # Nettoyage et équilibrage 50/50
│   ├── 03_entrainement_xgboost.ipynb       # Détection binaire avec XGBoost
│   ├── 04_entrainement_random_forest.ipynb # Détection binaire avec Random Forest
│   ├── 05_classification_type_attaque.ipynb # Classification de la catégorie d'attaque
│   ├── 06_optimisation_hyperparametres.ipynb # Optimisation des hyperparamètres de XGBoost
│   └── 07_demonstration.ipynb              # Démonstration du système en 2 étapes
├── models/          # Modèles entraînés (non versionnés)
├── reports/         # Figures et métriques produites par les notebooks
├── scripts/         # build_notebooks.py : génère les notebooks
├── docs/            # Sujet, rapport final et présentation
└── requirements.txt
```

## Installation de la partie IA

1. Créer l'environnement et installer les dépendances (Python 3.12) :

   ```bash
   python -m venv .venv
   .venv\Scripts\activate        # Linux / macOS : source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. Télécharger le dossier `MERGED_CSV` de [CICIoT2023](https://www.unb.ca/cic/datasets/iotdataset-2023.html) et placer les 63 fichiers dans `data/raw/MERGED_CSV/`.

3. Exécuter les notebooks de `00` à `06` dans l'ordre. Les figures, métriques et modèles sont enregistrés dans `reports/` et `models/`.

## Installation de la partie réseau: 
voir:  [README de la partie réseau](Infra_reseau/README.md).

## Référence

- **Dataset**: E. C. P. Neto, S. Dadkhah, R. Ferreira, A. Zohourian, R. Lu, A. A. Ghorbani. *CICIoT2023: A real-time dataset and benchmark for large-scale attacks in IoT environment*. Sensors, 2023. Dataset : <https://www.unb.ca/cic/datasets/iotdataset-2023.html>

---
Bachirou KONATE, Karamo SYLLA · ENSA Tétouan, BDIA S5 · 2026-2027 (module réseau)
