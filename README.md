# Bracelet intelligent de détection et de prévention des risques d'arrêt cardiaque

Ce projet de Machine Learning s'articule autour d'un bracelet connecté qui collecte des signaux physiologiques (ECG, fréquence cardiaque…). L'apprentissage automatique sert à **détecter des anomalies cardiaques** et à **repérer les situations à risque**, pour pouvoir déclencher une alerte.

Le projet suit la méthode **CRISP-DM**. La phase actuelle couvre la compréhension du besoin, l'exploration et la préparation des données, puis la modélisation d'un premier objectif : **regrouper les patients en profils cardiaques** par clustering (K-Means, CAH de Ward, DBSCAN).

## Objectifs

Chaque objectif métier (BO, *Business Objective*) est traduit en objectif Data Science (DSO, *Data Science Objective*).

| Réf. | Objectif métier | Objectif Data Science | Type | Statut |
|---|---|---|---|---|
| BO1/DSO1 | Personnaliser la surveillance selon le profil cardiaque | Segmenter les patients en profils homogènes | Non supervisé – clustering | **Réalisé (cette phase)** |
| BO2/DSO2 | Détecter automatiquement les tracés cardiaques anormaux pour déclencher une alerte | Classifier chaque ECG : normal / anormal | Supervisé – classification binaire | Phases suivantes |
| BO3/DSO3 | Identifier le type d'anomalie pour adapter le niveau d'alerte | Classifier l'ECG parmi 5 catégories : NORM, MI, STTC, CD, HYP | Supervisé – classification multiclasse | Phases suivantes |
| BO4/DSO4 | Évaluer le vieillissement cardiovasculaire | Régression : estimer l'« âge cardiaque » à partir de l'ECG | Supervisé – régression | Phases suivantes |

Pour s'y retrouver :

- **Supervisé** : le modèle apprend à partir d'exemples dont on connaît déjà la bonne réponse (ici, le diagnostic posé par un cardiologue).
- **Non supervisé** : aucune réponse n'est fournie, le modèle cherche seul des groupes de patients qui se ressemblent.
- **Les 5 catégories** : NORM (ECG normal), MI (infarctus du myocarde), STTC (anomalies du segment ST et de l'onde T), CD (troubles de la conduction), HYP (hypertrophie).

## Données

Deux jeux de données publics, tous deux diffusés par **PhysioNet** sous licence **CC BY 4.0** :

| Jeu de données | Version | Contenu |
|---|---|---|
| PTB-XL | 1.0.3 | 21 799 ECG 12 dérivations provenant de 18 869 patients, avec des diagnostics validés par des cardiologues |
| PTB-XL+ | 1.0.1 | Caractéristiques 12SL calculées pour chaque ECG (783 colonnes par ECG) |

Seuls les **fichiers CSV** sont utilisés. Les signaux ECG bruts ne sont ni téléchargés ni exploités.

Fichiers attendus dans `data/raw/` :

| Fichier | Taille | Contenu |
|---|---|---|
| `ptbxl_database.csv` | ~6,3 Mo | Métadonnées des ECG : âge, sexe, codes diagnostiques SCP |
| `scp_statements.csv` | ~9,5 Ko | Correspondance code diagnostique → superclasse (NORM, MI, STTC, CD, HYP) |
| `12sl_features.csv` | ~89 Mo | Caractéristiques des ECG : fréquence cardiaque, intervalles PR, QRS, QT/QTc, axes… |
| `feature_description.csv` | ~18 Ko | Dictionnaire décrivant chaque caractéristique |

## Structure du projet

```
.
├── README.md                              # Ce fichier
├── Projet_ML_Bracelet_Cardiaque.ipynb     # Notebook principal (toute l'analyse)
├── Presentation_Bracelet_Cardiaque.pptx   # Présentation du projet
├── download_data.py                       # Script de téléchargement des données
├── requirements.txt                       # Dépendances Python (versions figées)
├── data/
│   └── raw/                               # Fichiers CSV PTB-XL et PTB-XL+ (non versionnés)
└── .venv/                                 # Environnement Python local (non versionné)
```

Les données (`data/raw/`) et l'environnement (`.venv/`) ne sont pas stockés dans le dépôt : ils se recréent avec les commandes ci-dessous.

## Démarrage rapide

Depuis la racine du projet, quatre commandes suffisent :

```bash
uv venv .venv --python 3.11                          # 1. créer l'environnement
uv pip install --python .venv/bin/python -r requirements.txt   # 2. installer les dépendances
.venv/bin/python download_data.py                    # 3. télécharger les données
.venv/bin/jupyter lab                                # 4. ouvrir le notebook
```

Le détail de chaque étape suit.

## Installation

Prérequis : [uv](https://docs.astral.sh/uv/), un gestionnaire d'environnements et de paquets Python. Le projet utilise **Python 3.11**.

```bash
# 1. Créer l'environnement virtuel
uv venv .venv --python 3.11

# 2. Installer les dépendances (versions figées dans requirements.txt)
uv pip install --python .venv/bin/python -r requirements.txt
```

Sans uv, avec Python 3.11 et pip :

```bash
python3.11 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## Téléchargement des données

Le script `download_data.py` récupère les 4 fichiers CSV depuis PhysioNet (environ 100 Mo au total) et les place dans `data/raw/` :

```bash
.venv/bin/python download_data.py
```

Ce que fait le script :

- il télécharge uniquement les fichiers **manquants ou invalides** : un fichier déjà présent et correct est ignoré ;
- il **vérifie chaque fichier** (taille et empreinte SHA-256), pour garantir que les données sont exactement celles utilisées dans le notebook ;
- il **réessaie automatiquement** (3 tentatives) en cas de coupure réseau ;
- il n'utilise que la bibliothèque standard de Python : aucune installation supplémentaire n'est nécessaire.

Options utiles :

```bash
.venv/bin/python download_data.py --force              # tout retélécharger
.venv/bin/python download_data.py --dest autre/dossier # choisir un autre dossier
.venv/bin/python download_data.py --help               # afficher l'aide
```

Le serveur PhysioNet peut être lent : le téléchargement complet prend quelques minutes, surtout pour `12sl_features.csv` (environ 89 Mo).

## Utilisation

Lancer JupyterLab :

```bash
.venv/bin/jupyter lab
# ou bien
source .venv/bin/activate
jupyter lab
```

Ouvrir ensuite `Projet_ML_Bracelet_Cardiaque.ipynb` et exécuter les cellules dans l'ordre.

Pour exécuter tout le notebook sans interface (les résultats sont enregistrés dans le fichier) :

```bash
.venv/bin/jupyter nbconvert --to notebook --execute --inplace Projet_ML_Bracelet_Cardiaque.ipynb
```

## Démarche CRISP-DM

CRISP-DM (*Cross-Industry Standard Process for Data Mining*) découpe un projet de données en six phases. On revient souvent sur une phase précédente quand on apprend quelque chose de nouveau.

| Phase | Question posée | Statut |
|---|---|---|
| 1. Compréhension métier | Quel problème veut-on résoudre, et pourquoi ? | **Cette phase** |
| 2. Compréhension des données | Que contiennent les données, et quelle est leur qualité ? | **Cette phase** |
| 3. Préparation des données | Comment rendre les données exploitables par un modèle ? | **Cette phase** |
| 4. Modélisation | Quel modèle répond le mieux à l'objectif ? | **Cette phase** pour le DSO1 (clustering) |
| 5. Évaluation | Le modèle répond-il vraiment au besoin métier ? | Phases suivantes |
| 6. Déploiement | Comment intégrer le modèle dans le bracelet ? | Phases suivantes |

La préparation des données (section 3 du notebook) suit cinq activités :

```
Data Cleaning → Data Transforms → Feature Engineering → Feature Selection → ACP
```

| Activité | Ce qui est fait |
|---|---|
| Data Cleaning | 1 ECG par patient, âge 300 → 90, doublons et colonnes constantes vérifiés, valeurs manquantes imputées par la médiane, valeurs aberrantes plafonnées (1er et 99e percentiles) |
| Data Transforms | Encodage (one-hot, ordinal, label), transformation logarithmique testée, standardisation z-score |
| Feature Engineering | Indicateur « onde P absente », angle QRS-T frontal |
| Feature Selection | Filtres non supervisés de faible variance et de forte corrélation |
| ACP | Critères de Kaiser, de la variance cumulée et du coude, cercle des corrélations, carte des individus |

Dans cette phase, la modélisation porte sur le **DSO1** : segmenter les patients en profils homogènes. Trois algorithmes de clustering sont comparés :

- **K-Means** : répartit les patients en *k* groupes, chacun organisé autour d'un centre moyen.
- **CAH (Classification Ascendante Hiérarchique) avec le critère de Ward** : fusionne pas à pas les groupes les plus proches, en limitant l'augmentation de la dispersion à l'intérieur des groupes.
- **DBSCAN** : forme des groupes à partir des zones denses de points et isole les points atypiques comme du « bruit ».

Comme il n'y a pas de « bonne réponse » en non supervisé, la qualité des groupes se mesure avec trois indicateurs :

| Indicateur | Ce qu'il mesure | Meilleur quand… |
|---|---|---|
| Silhouette | Chaque point est-il plus proche de son groupe que des autres ? (entre -1 et 1) | plus élevé |
| Davies-Bouldin | Ressemblance moyenne entre chaque groupe et son voisin le plus proche | plus bas |
| Calinski-Harabasz | Rapport entre la séparation des groupes et leur compacité | plus élevé |

Les DSO2, DSO3 et DSO4 seront modélisés dans les phases suivantes.

## Résultats de la segmentation (DSO1)

Les trois algorithmes sont comparés sur le même échantillon de 5 000 patients, stratifié par diagnostic :

| Algorithme | Clusters | Silhouette ↑ | Davies-Bouldin ↓ | Calinski-Harabasz ↑ | Affecte un nouveau patient |
|---|---|---|---|---|---|
| **K-Means (k = 5)** | 5 | **0,142** | **1,805** | **689,8** | oui |
| CAH Ward (k = 5) | 5 | 0,097 | 1,995 | 514,1 | non |
| DBSCAN (eps = 1,70) | 2 + 3,3 % de bruit | découpage dégénéré : un seul grand groupe | | | non |

**K-Means (k = 5) est retenu.** Il fait mieux que la CAH sur les trois indicateurs, il traite les 18 869 patients en une fraction de seconde, et c'est le seul des trois qui peut affecter instantanément un nouvel utilisateur du bracelet à un profil. Il fait émerger 5 profils cardiaques :

| Profil | Part | Description |
|---|---|---|
| A | 28,1 % | Jeunes, ECG le plus souvent normal |
| B | 31,7 % | Âge intermédiaire, fréquence cardiaque plus lente |
| C | 26,4 % | Âgés, fréquence cardiaque plus rapide |
| D | 8,1 % | Troubles de la conduction : QRS large, QTc long (profil à surveiller en priorité) |
| E | 5,7 % | Repolarisation anormale (axe T très dévié), onde P souvent absente |

Les silhouettes restent modestes (0,11 à 0,16) : les patients forment un continuum plutôt que des groupes bien séparés.

Vérifications complémentaires :

- **K-Means « from scratch »** (NumPy) : il retrouve exactement la partition de scikit-learn (indice de Rand ajusté, ARI = 1,000).
- **Accord entre algorithmes** (ARI) : 0,376 entre K-Means et la CAH, qui retrouvent les mêmes grands profils, et environ 0 pour DBSCAN.
- **Accord avec les diagnostics** (ARI) : faible (0,111 pour K-Means). C'est attendu, car les profils décrivent des ECG et non des maladies.
- **Tests de sensibilité** : avec une transformation logarithmique (ARI 0,812) ou sur 5 composantes de l'ACP (ARI 0,882), les profils changent peu, donc le modèle de référence est conservé.

Le détail et l'interprétation complète se trouvent dans la section 4 du notebook. La section 1.4.1 indique, pour chaque objectif, les fichiers CSV et les colonnes utilisés.

## Références

- Wagner P., Strodthoff N., Bousseljot R., Samek W., Schaeffter T. (2022). *PTB-XL, a large publicly available electrocardiography dataset* (version 1.0.3). PhysioNet. https://doi.org/10.13026/kfzx-aw45
- Wagner P. et al. (2020). *PTB-XL, a large publicly available electrocardiography dataset*. Scientific Data, 7:154. https://doi.org/10.1038/s41597-020-0495-6
- Strodthoff N. et al. (2023). *PTB-XL+, a comprehensive electrocardiographic feature dataset* (version 1.0.1). PhysioNet. https://doi.org/10.13026/g6h6-7g88
- Strodthoff N. et al. (2023). *PTB-XL+, a comprehensive electrocardiographic feature dataset*. Scientific Data, 10:279. https://doi.org/10.1038/s41597-023-02153-8
- Goldberger A. et al. (2000). *PhysioBank, PhysioToolkit, and PhysioNet*. Circulation, 101(23):e215–e220.

## Avertissement

Ce projet a une vocation **pédagogique et de recherche**. Les modèles et résultats présentés **ne constituent en aucun cas un diagnostic médical** et ne remplacent pas l'avis d'un professionnel de santé.
