"""Genere les notebooks du projet (00 constitution, 01 exploration, 02 pretraitement, 03-05 entrainement,
06 optimisation des hyperparametres, 07 demonstration).

Usage : .venv/Scripts/python scripts/build_notebooks.py
Attention : ecrase les notebooks existants dans notebooks/.
"""
import nbformat as nbf
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "notebooks"

COMMON = '''import warnings
warnings.filterwarnings("ignore")
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

plt.rcParams.update({"figure.dpi": 110, "axes.grid": True, "grid.alpha": 0.3,
                     "axes.spines.top": False, "axes.spines.right": False})
pd.set_option("display.max_columns", 50)

# Racine du projet (fonctionne que le notebook soit lance depuis notebooks/ ou depuis la racine)
PROJECT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
RAW_DIR = PROJECT / "data" / "raw" / "MERGED_CSV"
INTERIM_DIR = PROJECT / "data" / "interim"
PROC_DIR = PROJECT / "data" / "processed"
FIG_DIR = PROJECT / "reports" / "figures"
for d in (INTERIM_DIR, PROC_DIR, FIG_DIR):
    d.mkdir(parents=True, exist_ok=True)

FILES = sorted(RAW_DIR.glob("Merged*.csv"))       # les 63 fichiers du dataset global
assert FILES, f"Aucun CSV trouve dans {RAW_DIR}"
print(f"{len(FILES)} fichiers CSV dans {RAW_DIR.relative_to(PROJECT)}")

def save_fig(name):
    """Enregistre la figure courante dans reports/figures/ puis l'affiche."""
    plt.savefig(FIG_DIR / f"{name}.png", bbox_inches="tight", dpi=150)
    plt.show()'''

LOAD = '''DATASET = INTERIM_DIR / "dataset_63_fichiers.parquet"   # constitue par le notebook 00
assert DATASET.exists(), "Executer d'abord le notebook 00_constitution_dataset"
df = pd.read_parquet(DATASET)
df.shape'''

CATEGORY = '''def categorie(label):
    l = label.upper()
    if l == "BENIGN": return "Benign"
    if l.startswith("DDOS"): return "DDoS"
    if l.startswith("DOS"): return "DoS"
    if l.startswith("MIRAI"): return "Mirai"
    if l.startswith("RECON") or l == "VULNERABILITYSCAN": return "Recon"
    if "SPOOFING" in l: return "Spoofing"
    if l == "DICTIONARYBRUTEFORCE": return "BruteForce"
    return "Web"'''

GREEN, RED, BLUE, ORANGE = "#2ca02c", "#d62728", "#1f77b4", "#ff7f0e"

# Taux de detection par type d'attaque (notebooks 03 et 04)
DETECTION_TYPE = '''# Taux de detection par type d'attaque (33 types)
taux_type = att.groupby(["Categorie", "Label"])["pred"].agg(n="size", detectees_pct="mean")
taux_type["detectees_pct"] = (100 * taux_type["detectees_pct"]).round(2)
taux_type = taux_type.sort_values("detectees_pct")
taux_type.to_csv(PROJECT / "reports" / "PREFIX_detection_par_type.csv")
taux_type'''

DETECTION_TYPE_PLOT = '''couleurs_cat = dict(zip(sorted(att["Categorie"].unique()), plt.cm.tab10.colors))
t = taux_type.reset_index()
fig, ax = plt.subplots(figsize=(10, 11))
bars = ax.barh(t["Label"], t["detectees_pct"], color=[couleurs_cat[c] for c in t["Categorie"]])
ax.bar_label(bars, labels=[f"{v:.1f}% (n={n})" for v, n in zip(t["detectees_pct"], t["n"])], fontsize=7, padding=2)
ax.set(title="MODELE : taux de detection par type d'attaque (test)", xlabel="% detectees", xlim=(0, 118))
ax.grid(axis="y", visible=False)
ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=c) for c in couleurs_cat.values()],
          labels=list(couleurs_cat), title="Categorie", loc="lower right", fontsize=8)
plt.tight_layout(); save_fig("PREFIX_detection_par_type")'''


import sys
TARGETS = sys.argv[1:]   # ex: "04" pour ne regenerer que ce notebook ; vide = tous


def nb(cells, name):
    if TARGETS and not any(name.startswith(t) for t in TARGETS):
        return
    n = nbf.v4.new_notebook()
    n.cells = [nbf.v4.new_markdown_cell(c[1]) if c[0] == "md" else nbf.v4.new_code_cell(c[1]) for c in cells]
    n.metadata["kernelspec"] = {"name": "iot-venv", "display_name": "Python (iot-venv)", "language": "python"}
    nbf.write(n, OUT / name)


# ---------------------------------------------------------------- 00
nb([
    ("md", "# 00. Constitution du dataset de travail\n\n"
           "Le dataset global CICIoT2023 (63 fichiers, ~45 millions de lignes) est tres desequilibre : "
           "les DDoS/DoS representent l'immense majorite des lignes, alors que certaines attaques "
           "(Web, BruteForce) n'ont que quelques milliers de lignes.\n\n"
           "**Objectif** : constituer un dataset ou toutes les attaques sont bien representees.\n\n"
           "- chacune des **7 categories d'attaque** (DDoS, DoS, Mirai, Recon, Spoofing, Web, BruteForce) "
           "recoit le **meme nombre de lignes** (`N_PAR_CATEGORIE`) ;\n"
           "- dans une categorie, ce nombre est **reparti a parts egales entre ses types d'attaque** "
           "(si un type n'a pas assez de lignes, on les prend toutes et le reste est redistribue aux autres) ;\n"
           "- on ajoute **autant de lignes Benign** que de lignes d'attaque (50 / 50) ;\n"
           "- les lignes en double, infinies ou manquantes sont retirees avant le tirage.\n\n"
           "Resultat : `data/interim/dataset_63_fichiers.parquet`, utilise par les notebooks 01 a 04."),
    ("code", COMMON),
    ("code", 'N_PAR_CATEGORIE = 12_500   # lignes par categorie d\'attaque\n'
             'SURECHANTILLON = 3          # marge pour compenser les doublons retires\n'
             'SEED = 42\n'
             'rng = np.random.default_rng(SEED)\n\n' + CATEGORY),
    ("md", "## 1. Comptage des lignes par type dans les 63 fichiers"),
    ("code", 'COUNTS = INTERIM_DIR / "comptage_labels_63_fichiers.csv"\n'
             'if COUNTS.exists():\n'
             '    counts = pd.read_csv(COUNTS, index_col=0).iloc[:, 0]\n'
             '    print("Lecture du comptage en cache")\n'
             'else:\n'
             '    counts = None\n'
             '    for f in FILES:\n'
             '        c = pd.read_csv(f, usecols=["Label"], on_bad_lines="skip")["Label"].value_counts()\n'
             '        counts = c if counts is None else counts.add(c, fill_value=0)\n'
             '    counts = counts.astype(int).sort_values(ascending=False)\n'
             '    counts.to_csv(COUNTS)\n'
             'counts.index.name = "Label"\n'
             'brut = counts.to_frame("lignes").assign(Categorie=lambda t: t.index.map(categorie))\n'
             'print(f"Total : {brut.lignes.sum():,} lignes, {len(brut)} types")\n'
             'brut'),
    ("code", 'cat_brut = brut.groupby("Categorie")["lignes"].sum().sort_values()\n'
             'fig, axes = plt.subplots(1, 2, figsize=(15, 5))\n'
             f'bars = axes[0].barh(cat_brut.index, cat_brut.values, color=["{GREEN}" if c == "Benign" else "{BLUE}" for c in cat_brut.index])\n'
             'axes[0].set_xscale("log")\n'
             'axes[0].bar_label(bars, labels=[f" {v:,}" for v in cat_brut.values], fontsize=8)\n'
             'axes[0].set(title="Dataset brut : lignes par categorie (echelle log)", xlabel="Nombre de lignes")\n'
             'axes[0].grid(axis="y", visible=False)\n'
             'part = (100 * cat_brut / cat_brut.sum()).sort_values(ascending=False)\n'
             'axes[1].bar(part.index, part.values, color="#7f7f7f")\n'
             'axes[1].set(title="Part de chaque categorie dans le dataset brut", ylabel="%")\n'
             'axes[1].tick_params(axis="x", rotation=30)\n'
             'plt.tight_layout(); save_fig("00_distribution_brute")'),
    ("md", "## 2. Pre-selection dans les 63 fichiers\n\n"
           "On parcourt chaque fichier une seule fois et on garde une fraction aleatoire de chaque type, "
           "calculee pour obtenir environ `SURECHANTILLON` fois le besoin final (toutes les lignes pour les types rares)."),
    ("code", 'def repartir(total, dispo):\n'
             '    """Repartit `total` a parts egales entre les types, plafonne par les lignes disponibles."""\n'
             '    alloc, reste = {}, total\n'
             '    ordre = sorted(dispo, key=dispo.get)          # les plus petits d\'abord\n'
             '    for i, label in enumerate(ordre):\n'
             '        part = reste // (len(ordre) - i)\n'
             '        alloc[label] = int(min(dispo[label], part))\n'
             '        reste -= alloc[label]\n'
             '    return alloc\n\n'
             'attaques = brut[brut.Categorie != "Benign"]\n'
             'besoin = {}\n'
             'for cat, g in attaques.groupby("Categorie"):\n'
             '    besoin.update(repartir(N_PAR_CATEGORIE, g["lignes"].to_dict()))\n'
             'besoin["BENIGN"] = sum(besoin.values())\n'
             'fraction = {l: min(1.0, SURECHANTILLON * n / counts[l]) for l, n in besoin.items()}\n'
             'pd.Series(fraction).sort_values().round(5).to_frame("fraction_lue")'),
    ("code", 'POOL = INTERIM_DIR / "preselection_63_fichiers.parquet"\n'
             'if POOL.exists():\n'
             '    pool = pd.read_parquet(POOL)\n'
             '    print("Lecture de la pre-selection en cache")\n'
             'else:\n'
             '    morceaux = []\n'
             '    for i, f in enumerate(FILES, 1):\n'
             '        d = pd.read_csv(f, on_bad_lines="skip", low_memory=False)\n'
             '        garder = rng.random(len(d)) < d["Label"].map(fraction).fillna(0).to_numpy()\n'
             '        d = d[garder]\n'
             '        num = d.columns.drop("Label")\n'
             '        d[num] = d[num].astype("float32")\n'
             '        d["source_file"] = f.name\n'
             '        morceaux.append(d)\n'
             '        if i % 10 == 0 or i == len(FILES):\n'
             '            print(f"  {i}/{len(FILES)} fichiers lus")\n'
             '    pool = pd.concat(morceaux, ignore_index=True)\n'
             '    pool.to_parquet(POOL, index=False)\n'
             'print(f"Pre-selection : {len(pool):,} lignes")'),
    ("md", "## 3. Nettoyage de la pre-selection"),
    ("code", 'features = [c for c in pool.columns if c not in ("Label", "source_file")]\n'
             'avant = len(pool)\n'
             'pool[features] = pool[features].replace([np.inf, -np.inf], np.nan)\n'
             'pool = pool.dropna()\n'
             'apres_nan = len(pool)\n'
             'pool = pool.drop_duplicates(subset=features + ["Label"])\n'
             'print(f"Lignes avec infini / manquant retirees : {avant - apres_nan:,}")\n'
             'print(f"Doublons retires                       : {apres_nan - len(pool):,}")\n'
             'print(f"Lignes uniques disponibles             : {len(pool):,}")'),
    ("md", "## 4. Tirage final : meme nombre de lignes par categorie"),
    ("code", 'pool["Categorie"] = pool["Label"].map(categorie)\n'
             'dispo = pool["Label"].value_counts()\n'
             'final = {}\n'
             'for cat, labels in pool.loc[pool.Categorie != "Benign"].groupby("Categorie")["Label"].unique().items():\n'
             '    final.update(repartir(N_PAR_CATEGORIE, {l: dispo[l] for l in labels}))\n'
             'final["BENIGN"] = min(sum(final.values()), dispo["BENIGN"])\n\n'
             'dataset = pd.concat([pool[pool.Label == l].sample(n=n, random_state=SEED) for l, n in final.items()])\n'
             'dataset = dataset.sample(frac=1, random_state=SEED).reset_index(drop=True)\n'
             'print(f"Dataset final : {len(dataset):,} lignes x {len(features)} variables")\n'
             'dataset["Categorie"].value_counts().to_frame("lignes")'),
    ("code", 'detail = (dataset.groupby(["Categorie", "Label"]).size().rename("lignes").to_frame()\n'
             '          .join(counts.rename("lignes_dans_les_63_fichiers"), on="Label"))\n'
             'detail'),
    ("code", 'fig, axes = plt.subplots(1, 2, figsize=(15, 5))\n'
             'c = dataset["Categorie"].value_counts()\n'
             f'bars = axes[0].bar(c.index, c.values, color=["{GREEN}" if i == "Benign" else "{ORANGE}" for i in c.index])\n'
             'axes[0].bar_label(bars, labels=[f"{v:,}" for v in c.values], fontsize=8)\n'
             'axes[0].set(title="Dataset constitue : lignes par categorie", ylabel="Lignes")\n'
             'axes[0].tick_params(axis="x", rotation=30)\n'
             'b = dataset["Label"].eq("BENIGN").map({True: "Benign", False: "Attaque"}).value_counts()\n'
             'axes[1].pie(b.values, labels=b.index, autopct="%1.1f%%", startangle=90,\n'
             f'            colors=["{RED}" if i == "Attaque" else "{GREEN}" for i in b.index])\n'
             'axes[1].set_title("Benign vs Attaque")\n'
             'plt.tight_layout(); save_fig("00_dataset_constitue")'),
    ("md", "## 5. Sauvegarde"),
    ("code", 'DATASET = INTERIM_DIR / "dataset_63_fichiers.parquet"\n'
             'dataset[features + ["Label", "source_file"]].to_parquet(DATASET, index=False)\n'
             'detail.to_csv(PROJECT / "reports" / "composition_dataset.csv")\n'
             'print("Dataset sauvegarde :", DATASET.relative_to(PROJECT), f"({DATASET.stat().st_size / 1e6:.1f} Mo)")'),
], "00_constitution_dataset.ipynb")

# ---------------------------------------------------------------- 01
nb([
    ("md", "# 01. Exploration des donnees (CICIoT2023)\n\n"
           "Objectif : comprendre la structure du dataset avant le pretraitement.\n\n"
           "Perimetre : le dataset constitue par le notebook **00** a partir des **63 fichiers** du dossier `data/raw/MERGED_CSV` "
           "(50 % Benign, et les 7 categories d'attaque a parts egales).\n\n"
           "Les figures sont enregistrees dans `reports/figures/`."),
    ("code", COMMON),
    ("md", "## 1. Chargement"),
    ("code", LOAD),
    ("code", 'print(f"Nombre de lignes   : {df.shape[0]:,}")\n'
             'print(f"Nombre de variables: {df.shape[1] - 2} + la cible Label")\n'
             'df.groupby("source_file").size().rename("lignes").to_frame()'),
    ("code", "df.head()"),
    ("md", "## 2. Les variables\n\n"
           "Chaque ligne resume une fenetre de paquets reseau. Les 39 variables sont numeriques :\n\n"
           "- **En-tetes / debit** : `Header_Length`, `Protocol Type`, `Time_To_Live`, `Rate`\n"
           "- **Flags TCP** : `fin/syn/rst/psh/ack/ece/cwr_flag_number`, `ack/syn/fin/rst_count`\n"
           "- **Protocoles presents** : `HTTP`, `HTTPS`, `DNS`, `Telnet`, `SMTP`, `SSH`, `IRC`, `TCP`, `UDP`, `DHCP`, `ARP`, `ICMP`, `IGMP`, `IPv`, `LLC`\n"
           "- **Statistiques de taille / temps** : `Tot sum`, `Min`, `Max`, `AVG`, `Std`, `Tot size`, `IAT`, `Number`, `Variance`\n"
           "- **Cible** : `Label` (type d'attaque ou `BENIGN`)"),
    ("code", 'features = [c for c in df.columns if c not in ("Label", "source_file")]\n'
             'pd.DataFrame({"type": df[features].dtypes.astype(str), "valeurs_uniques": df[features].nunique()})'),
    ("code", 'df[features].describe().T'),
    ("md", "## 3. Qualite des donnees"),
    ("code", 'qualite = pd.DataFrame({\n'
             '    "valeurs_manquantes": df[features].isna().sum(),\n'
             '    "valeurs_infinies": np.isinf(df[features]).sum(),\n'
             '})\n'
             'n_dup = df.drop(columns="source_file").duplicated().sum()\n'
             'constantes = [c for c in features if df[c].nunique() <= 1]\n'
             'print(f"Lignes dupliquees      : {n_dup:,}")\n'
             'print(f"Valeurs manquantes     : {qualite.valeurs_manquantes.sum():,}")\n'
             'print(f"Valeurs infinies       : {qualite.valeurs_infinies.sum():,}")\n'
             'print(f"Colonnes constantes    : {constantes}")\n'
             'qualite[(qualite > 0).any(axis=1)]'),
    ("md", "## 4. Distribution des types d'attaque"),
    ("code", 'counts = df["Label"].value_counts().sort_values()\n'
             'print(f"{counts.size} classes differentes")\n'
             'colors = [GREEN if l == "BENIGN" else BLUE for l in counts.index]\n'
             'fig, ax = plt.subplots(figsize=(10, 10))\n'
             'ax.barh(counts.index, counts.values, color=colors)\n'
             'ax.set_xscale("log")\n'
             'for i, v in enumerate(counts.values):\n'
             '    ax.text(v * 1.1, i, f"{v:,}", va="center", fontsize=8)\n'
             'ax.set(title="Nombre d\'elements par type d\'attaque (echelle log)", xlabel="Nombre de lignes")\n'
             'ax.grid(axis="y", visible=False)\n'
             'save_fig("01_types_attaque")'.replace("GREEN", f'"{GREEN}"').replace("BLUE", f'"{BLUE}"')),
    ("code", CATEGORY + '\n\n'
             'df["Categorie"] = df["Label"].map(categorie)\n'
             'cat = df["Categorie"].value_counts()\n'
             'binaire = df["Label"].eq("BENIGN").map({True: "Benign", False: "Attaque"}).value_counts()\n\n'
             'fig, axes = plt.subplots(1, 2, figsize=(15, 5))\n'
             f'bars = axes[0].bar(cat.index, cat.values, color=["{GREEN}" if c == "Benign" else "{ORANGE}" for c in cat.index])\n'
             'axes[0].bar_label(bars, labels=[f"{v:,}" for v in cat.values], fontsize=8)\n'
             'axes[0].set(title="Lignes par categorie d\'attaque", ylabel="Nombre de lignes")\n'
             'axes[0].tick_params(axis="x", rotation=30)\n'
             f'axes[1].pie(binaire.values, labels=binaire.index, autopct="%1.1f%%", startangle=90,\n'
             f'            colors=["{RED}" if i == "Attaque" else "{GREEN}" for i in binaire.index])\n'
             'axes[1].set_title("Benign vs Attaque")\n'
             'plt.tight_layout(); save_fig("01_categories_et_binaire")\n'
             'binaire.to_frame("lignes")'),
    ("md", "**Constat :** dans le dataset brut, le trafic `BENIGN` ne represente que ~2 % des lignes et les DDoS/DoS dominent "
           "(voir notebook 00). Le dataset constitue corrige ce probleme : **50 % Benign / 50 % Attaque**, et chaque categorie "
           "d'attaque a le meme poids, y compris les attaques rares (Web, BruteForce, Recon)."),
    ("md", "## 5. Quelques variables : Benign vs Attaque"),
    ("code", 'df["is_attack"] = (df["Label"] != "BENIGN").astype("int8")\n'
             'sample = pd.concat([g.sample(min(len(g), 20000), random_state=42)\n'
             '                    for _, g in df.groupby("is_attack")])\n'
             'feats = ["Rate", "Header_Length", "Time_To_Live", "Tot size", "IAT", "Std"]\n'
             'fig, axes = plt.subplots(2, 3, figsize=(15, 8))\n'
             'for ax, f in zip(axes.ravel(), feats):\n'
             '    data = [sample.loc[sample.is_attack == 0, f], sample.loc[sample.is_attack == 1, f]]\n'
             '    bp = ax.boxplot(data, tick_labels=["Benign", "Attaque"], showfliers=False, patch_artist=True)\n'
             f'    for patch, c in zip(bp["boxes"], ["{GREEN}", "{RED}"]):\n'
             '        patch.set_facecolor(c); patch.set_alpha(0.6)\n'
             '    ax.set_title(f)\n'
             'fig.suptitle("Distribution de quelques variables (sans valeurs extremes)")\n'
             'plt.tight_layout(); save_fig("01_boxplots_variables")'),
    ("md", "## 6. Correlations entre variables"),
    ("code", 'corr = sample[features].corr()\n'
             'fig, ax = plt.subplots(figsize=(14, 12))\n'
             'im = ax.imshow(corr.fillna(0).values, cmap="coolwarm", vmin=-1, vmax=1)\n'
             'ax.set_xticks(range(len(features)), features, rotation=90, fontsize=8)\n'
             'ax.set_yticks(range(len(features)), features, fontsize=8)\n'
             'ax.grid(False)\n'
             'fig.colorbar(im, ax=ax, shrink=0.8)\n'
             'ax.set_title("Matrice de correlation")\n'
             'plt.tight_layout(); save_fig("01_correlation")'),
    ("code", 'paires = corr.where(np.triu(np.ones(corr.shape, dtype=bool), k=1)).stack()\n'
             'paires[paires.abs() > 0.95].sort_values(ascending=False).to_frame("correlation")'),
    ("md", "## Conclusion\n\n"
           "- Dataset constitue a partir des 63 fichiers : 39 variables numeriques + 1 cible (`Label`), 34 classes (33 attaques + Benign).\n"
           "- Classes equilibrees : 50 % Benign, et les 7 categories d'attaque a parts egales.\n"
           "- Plusieurs variables sont fortement correlees (ex. `AVG` / `Tot size`), ce qui n'est pas genant pour un modele a base d'arbres.\n"
           "- Etape suivante : nettoyage (manquants, infinis, doublons) et equilibrage 50/50."),
], "01_exploration.ipynb")

# ---------------------------------------------------------------- 02
nb([
    ("md", "# 02. Pretraitement\n\n"
           "1. Chargement du dataset constitue par le notebook 00 (63 fichiers)\n"
           "2. Nettoyage : valeurs infinies, valeurs manquantes, doublons, colonnes constantes\n"
           "3. Creation de la cible binaire `is_attack` (0 = Benign, 1 = Attaque)\n"
           "4. Equilibrage **50 / 50** : toutes les lignes Benign + autant d'attaques tirees au hasard\n"
           "5. Sauvegarde en parquet dans `data/processed/`"),
    ("code", COMMON),
    ("code", LOAD + '\nprint(f"Lignes brutes : {len(df):,}")'),
    ("md", "## 1. Valeurs infinies et manquantes"),
    ("code", 'num_cols = [c for c in df.columns if c not in ("Label", "source_file")]\n'
             'n_inf = int(np.isinf(df[num_cols]).sum().sum())\n'
             'df[num_cols] = df[num_cols].replace([np.inf, -np.inf], np.nan)\n'
             'n_nan_rows = int(df.isna().any(axis=1).sum())\n'
             'print(f"Valeurs infinies remplacees par NaN : {n_inf:,}")\n'
             'print(f"Lignes contenant au moins un NaN   : {n_nan_rows:,}")\n'
             'df = df.dropna()\n'
             'print(f"Lignes restantes : {len(df):,}")'),
    ("md", "## 2. Doublons"),
    ("code", 'avant = len(df)\n'
             'df = df.drop_duplicates(subset=num_cols + ["Label"])\n'
             'print(f"Doublons supprimes : {avant - len(df):,}  ->  {len(df):,} lignes")'),
    ("md", "## 3. Colonnes constantes"),
    ("code", 'constantes = [c for c in num_cols if df[c].nunique() <= 1]\n'
             'print("Colonnes constantes supprimees :", constantes)\n'
             'df = df.drop(columns=constantes)\n'
             'features = [c for c in num_cols if c not in constantes]\n'
             'print(f"{len(features)} variables conservees")'),
    ("md", "## 4. Cible binaire"),
    ("code", CATEGORY + '\n\n'
             'df["Categorie"] = df["Label"].map(categorie)\n'
             'df["is_attack"] = (df["Label"] != "BENIGN").astype("int8")\n'
             'df["is_attack"].value_counts().rename({0: "Benign", 1: "Attaque"}).to_frame("lignes")'),
    ("md", "## 5. Equilibrage 50 / 50\n\n"
           "On garde **toutes** les lignes Benign et on tire au hasard le meme nombre de lignes d'attaque "
           "(la repartition naturelle des types d'attaque est conservee)."),
    ("code", 'benign = df[df["is_attack"] == 0]\n'
             'attack = df[df["is_attack"] == 1].sample(n=len(benign), random_state=42)\n'
             'balanced = pd.concat([benign, attack]).sample(frac=1, random_state=42).reset_index(drop=True)\n'
             'print(f"Dataset equilibre : {len(balanced):,} lignes")\n'
             'balanced["is_attack"].value_counts().rename({0: "Benign", 1: "Attaque"}).to_frame("lignes")'),
    ("code", 'fig, axes = plt.subplots(1, 2, figsize=(15, 4.5))\n'
             'b = balanced["is_attack"].map({0: "Benign", 1: "Attaque"}).value_counts()\n'
             f'bars = axes[0].bar(b.index, b.values, color=["{GREEN}" if i == "Benign" else "{RED}" for i in b.index])\n'
             'axes[0].bar_label(bars, labels=[f"{v:,}" for v in b.values])\n'
             'axes[0].set(title="Dataset equilibre : Benign vs Attaque", ylabel="Lignes")\n'
             'c = balanced.loc[balanced.is_attack == 1, "Categorie"].value_counts()\n'
             f'bars = axes[1].bar(c.index, c.values, color="{ORANGE}")\n'
             'axes[1].bar_label(bars, labels=[f"{v:,}" for v in c.values], fontsize=8)\n'
             'axes[1].set(title="Composition de la moitie Attaque", ylabel="Lignes")\n'
             'axes[1].tick_params(axis="x", rotation=30)\n'
             'plt.tight_layout(); save_fig("02_dataset_equilibre")'),
    ("md", "## 6. Sauvegarde\n\n"
           "Pas de normalisation ici : XGBoost (arbres de decision) n'est pas sensible a l'echelle des variables."),
    ("code", 'out = PROC_DIR / "balanced_binary.parquet"\n'
             'balanced[features + ["Label", "Categorie", "is_attack"]].to_parquet(out, index=False)\n'
             'print("Sauvegarde :", out.relative_to(PROJECT), f"({out.stat().st_size / 1e6:.1f} Mo)")'),
], "02_pretraitement.ipynb")

# ---------------------------------------------------------------- 03
nb([
    ("md", "# 03. Entrainement : XGBoost (Benign vs Attaque)\n\n"
           "Premier modele de reference : classification binaire sur le dataset equilibre 50/50 produit par le notebook 02."),
    ("code", COMMON + '\n\n'
             'import json, time\n'
             'from xgboost import XGBClassifier\n'
             'from sklearn.model_selection import train_test_split\n'
             'from sklearn.metrics import (accuracy_score, precision_score, recall_score, f1_score, roc_auc_score,\n'
             '                             classification_report, ConfusionMatrixDisplay, RocCurveDisplay)'),
    ("code", 'data = pd.read_parquet(PROC_DIR / "balanced_binary.parquet")\n'
             'features = [c for c in data.columns if c not in ("Label", "Categorie", "is_attack")]\n'
             'X, y = data[features], data["is_attack"]\n'
             'X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)\n'
             'print(f"Train : {len(X_train):,}   Test : {len(X_test):,}   Variables : {len(features)}")'),
    ("md", "## 1. Entrainement"),
    ("code", 'model = XGBClassifier(n_estimators=300, max_depth=8, learning_rate=0.1,\n'
             '                      subsample=0.8, colsample_bytree=0.8, tree_method="hist",\n'
             '                      eval_metric="logloss", n_jobs=-1, random_state=42)\n'
             't0 = time.time()\n'
             'model.fit(X_train, y_train, eval_set=[(X_train, y_train), (X_test, y_test)], verbose=False)\n'
             'print(f"Temps d\'entrainement : {time.time() - t0:.1f} s")'),
    ("code", 'hist = model.evals_result()\n'
             'fig, ax = plt.subplots(figsize=(8, 4))\n'
             'ax.plot(hist["validation_0"]["logloss"], label="Train")\n'
             'ax.plot(hist["validation_1"]["logloss"], label="Test")\n'
             'ax.set(title="Courbe d\'apprentissage (logloss)", xlabel="Nombre d\'arbres", ylabel="logloss")\n'
             'ax.legend(); save_fig("03_courbe_apprentissage")'),
    ("md", "## 2. Evaluation sur le jeu de test"),
    ("code", 'def evaluer(y_true, X_eval):\n'
             '    proba = model.predict_proba(X_eval)[:, 1]\n'
             '    pred = (proba >= 0.5).astype(int)\n'
             '    scores = {"accuracy": accuracy_score(y_true, pred), "precision": precision_score(y_true, pred),\n'
             '              "recall": recall_score(y_true, pred), "f1": f1_score(y_true, pred),\n'
             '              "roc_auc": roc_auc_score(y_true, proba)}\n'
             '    return pred, proba, {k: float(v) for k, v in scores.items()}\n\n'
             'pred, proba, m_test = evaluer(y_test, X_test)\n'
             'pd.Series(m_test).round(4).to_frame("Test (50/50)")'),
    ("code", 'print(classification_report(y_test, pred, target_names=["Benign", "Attaque"], digits=4))'),
    ("code", 'fig, axes = plt.subplots(1, 2, figsize=(13, 5))\n'
             'ConfusionMatrixDisplay.from_predictions(y_test, pred, display_labels=["Benign", "Attaque"],\n'
             '                                        cmap="Blues", values_format=",", ax=axes[0], colorbar=False)\n'
             'axes[0].set_title("Matrice de confusion (test 50/50)"); axes[0].grid(False)\n'
             'RocCurveDisplay.from_predictions(y_test, proba, ax=axes[1], name="XGBoost")\n'
             'axes[1].plot([0, 1], [0, 1], "k--", label="Hasard"); axes[1].legend()\n'
             'axes[1].set_title("Courbe ROC")\n'
             'plt.tight_layout(); save_fig("03_confusion_roc")'),
    ("md", "## 3. Analyse des erreurs : quelles attaques sont ratees ?"),
    ("code", 'res = data.loc[X_test.index, ["Label", "Categorie", "is_attack"]].assign(pred=pred)\n'
             'att = res[res.is_attack == 1]\n'
             'taux = att.groupby("Categorie")["pred"].agg(n="size", detectees_pct="mean")\n'
             'taux["detectees_pct"] = (100 * taux["detectees_pct"]).round(2)\n'
             'taux = taux.sort_values("detectees_pct")\n'
             'print(f"Faux positifs (Benign classe Attaque) : {int(((res.is_attack == 0) & (res.pred == 1)).sum()):,}")\n'
             'taux'),
    ("code", 'fig, ax = plt.subplots(figsize=(9, 4))\n'
             'bars = ax.barh(taux.index, taux["detectees_pct"], color="#ff7f0e")\n'
             'ax.bar_label(bars, fmt="%.1f%%", fontsize=8)\n'
             'ax.set(title="Taux de detection par categorie d\'attaque (test)", xlabel="% detectees", xlim=(0, 105))\n'
             'save_fig("03_detection_par_categorie")'),
    ("code", DETECTION_TYPE.replace("PREFIX", "03").replace("MODELE", "XGBoost")),
    ("code", DETECTION_TYPE_PLOT.replace("PREFIX", "03").replace("MODELE", "XGBoost")),
    ("md", "## 4. Importance des variables"),
    ("code", 'imp = pd.Series(model.feature_importances_, index=features).sort_values().tail(15)\n'
             'fig, ax = plt.subplots(figsize=(9, 6))\n'
             'ax.barh(imp.index, imp.values, color="teal")\n'
             'ax.set(title="Top 15 variables (importance XGBoost)", xlabel="Importance")\n'
             'save_fig("03_importance_variables")'),
    ("md", "## 5. Sauvegarde du modele et des metriques"),
    ("code", 'models_dir = PROJECT / "models"; models_dir.mkdir(exist_ok=True)\n'
             'model.save_model(models_dir / "xgb_binary.json")\n'
             'with open(PROJECT / "reports" / "metrics_xgb_binary.json", "w") as f:\n'
             '    json.dump({"test_balanced": m_test, "features": features}, f, indent=2)\n'
             'print("Modele  :", "models/xgb_binary.json")\n'
             'print("Metriques :", "reports/metrics_xgb_binary.json")'),
    ("md", "## Conclusion\n\n"
           "Voir les metriques ci-dessus. Pistes pour la suite :\n\n"
           "- comparer avec d'autres modeles (Random Forest, regression logistique, reseau de neurones) ;\n"
           "- passer a la classification multi-classe (categories puis 34 types) ;\n"
           "- ajuster le seuil de decision et les hyperparametres (RandomizedSearchCV / Optuna) ;\n"
           "- expliquer les predictions avec SHAP."),
], "03_entrainement_xgboost.ipynb")

# ---------------------------------------------------------------- 04
nb([
    ("md", "# 04. Entrainement : Random Forest (Benign vs Attaque)\n\n"
           "Second modele, entraine sur **le meme dataset et le meme decoupage** que XGBoost (notebook 03), "
           "pour pouvoir comparer les deux approches de maniere equitable."),
    ("code", COMMON + '\n\n'
             'import json, time, joblib\n'
             'from sklearn.ensemble import RandomForestClassifier\n'
             'from sklearn.model_selection import train_test_split\n'
             'from sklearn.metrics import (accuracy_score, precision_score, recall_score, f1_score, roc_auc_score,\n'
             '                             classification_report, ConfusionMatrixDisplay, RocCurveDisplay)'),
    ("code", 'data = pd.read_parquet(PROC_DIR / "balanced_binary.parquet")\n'
             'features = [c for c in data.columns if c not in ("Label", "Categorie", "is_attack")]\n'
             'X, y = data[features], data["is_attack"]\n'
             'X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)\n'
             'print(f"Dataset : {data.shape[0]:,} lignes x {len(features)} variables")\n'
             'print(f"Train : {len(X_train):,}   Test : {len(X_test):,}")'),
    ("md", "## 1. Entrainement\n\n"
           "Random Forest : ensemble d'arbres de decision entraines en parallele sur des sous-echantillons "
           "(bagging), la prediction finale est un vote majoritaire. Pas besoin de normaliser les variables."),
    ("code", 'model = RandomForestClassifier(n_estimators=200, max_depth=None, min_samples_leaf=1,\n'
             '                               n_jobs=-1, random_state=42)\n'
             't0 = time.time()\n'
             'model.fit(X_train, y_train)\n'
             'train_time = time.time() - t0\n'
             'print(f"Temps d\'entrainement : {train_time:.1f} s")'),
    ("md", "## 2. Evaluation sur le jeu de test"),
    ("code", 'def evaluer(y_true, X_eval):\n'
             '    proba = model.predict_proba(X_eval)[:, 1]\n'
             '    pred = (proba >= 0.5).astype(int)\n'
             '    scores = {"accuracy": accuracy_score(y_true, pred), "precision": precision_score(y_true, pred),\n'
             '              "recall": recall_score(y_true, pred), "f1": f1_score(y_true, pred),\n'
             '              "roc_auc": roc_auc_score(y_true, proba)}\n'
             '    return pred, proba, {k: float(v) for k, v in scores.items()}\n\n'
             'pred, proba, m_test = evaluer(y_test, X_test)\n'
             'pd.Series(m_test).round(4).to_frame("Test (50/50)")'),
    ("code", 'print(classification_report(y_test, pred, target_names=["Benign", "Attaque"], digits=4))'),
    ("code", 'fig, axes = plt.subplots(1, 2, figsize=(13, 5))\n'
             'ConfusionMatrixDisplay.from_predictions(y_test, pred, display_labels=["Benign", "Attaque"],\n'
             '                                        cmap="Greens", values_format=",", ax=axes[0], colorbar=False)\n'
             'axes[0].set_title("Matrice de confusion (test 50/50)"); axes[0].grid(False)\n'
             'RocCurveDisplay.from_predictions(y_test, proba, ax=axes[1], name="Random Forest")\n'
             'axes[1].plot([0, 1], [0, 1], "k--", label="Hasard"); axes[1].legend()\n'
             'axes[1].set_title("Courbe ROC")\n'
             'plt.tight_layout(); save_fig("04_confusion_roc")'),
    ("md", "## 3. Analyse des erreurs : quelles attaques sont ratees ?"),
    ("code", 'res = data.loc[X_test.index, ["Label", "Categorie", "is_attack"]].assign(pred=pred)\n'
             'att = res[res.is_attack == 1]\n'
             'taux = att.groupby("Categorie")["pred"].agg(n="size", detectees_pct="mean")\n'
             'taux["detectees_pct"] = (100 * taux["detectees_pct"]).round(2)\n'
             'taux = taux.sort_values("detectees_pct")\n'
             'print(f"Faux positifs (Benign classe Attaque) : {int(((res.is_attack == 0) & (res.pred == 1)).sum()):,}")\n'
             'taux'),
    ("code", 'fig, ax = plt.subplots(figsize=(9, 4))\n'
             'bars = ax.barh(taux.index, taux["detectees_pct"], color="#2ca02c")\n'
             'ax.bar_label(bars, fmt="%.1f%%", fontsize=8)\n'
             'ax.set(title="Random Forest : taux de detection par categorie (test)", xlabel="% detectees", xlim=(0, 105))\n'
             'save_fig("04_detection_par_categorie")'),
    ("code", DETECTION_TYPE.replace("PREFIX", "04").replace("MODELE", "Random Forest")),
    ("code", DETECTION_TYPE_PLOT.replace("PREFIX", "04").replace("MODELE", "Random Forest")),
    ("md", "## 4. Importance des variables"),
    ("code", 'imp = pd.Series(model.feature_importances_, index=features).sort_values().tail(15)\n'
             'fig, ax = plt.subplots(figsize=(9, 6))\n'
             'ax.barh(imp.index, imp.values, color="#2ca02c")\n'
             'ax.set(title="Top 15 variables (importance Random Forest)", xlabel="Importance (Gini)")\n'
             'save_fig("04_importance_variables")'),
    ("md", "## 5. Comparaison avec XGBoost"),
    ("code", 'xgb = json.load(open(PROJECT / "reports" / "metrics_xgb_binary.json"))\n'
             'comp = pd.DataFrame({"XGBoost": xgb["test_balanced"], "Random Forest": m_test}).round(4)\n'
             'comp'),
    ("code", 'metrics = list(m_test)\n'
             'x = np.arange(len(metrics)); w = 0.38\n'
             'fig, ax = plt.subplots(figsize=(10, 5))\n'
             'b1 = ax.bar(x - w/2, [xgb["test_balanced"][m] for m in metrics], w, label="XGBoost", color="#1f77b4")\n'
             'b2 = ax.bar(x + w/2, [m_test[m] for m in metrics], w, label="Random Forest", color="#2ca02c")\n'
             'ax.bar_label(b1, fmt="%.3f", fontsize=8); ax.bar_label(b2, fmt="%.3f", fontsize=8)\n'
             'ax.set_xticks(x, metrics); ax.set_ylim(0.8, 1.0); ax.legend(loc="upper left")\n'
             'ax.set_title("XGBoost vs Random Forest (jeu de test)")\n'
             'plt.tight_layout(); save_fig("04_comparaison_xgb_rf")'),
    ("md", "## 6. Sauvegarde du modele et des metriques"),
    ("code", 'models_dir = PROJECT / "models"; models_dir.mkdir(exist_ok=True)\n'
             'joblib.dump(model, models_dir / "rf_binary.joblib", compress=3)\n'
             'with open(PROJECT / "reports" / "metrics_rf_binary.json", "w") as f:\n'
             '    json.dump({"test_balanced": m_test, "train_time_s": train_time, "features": features}, f, indent=2)\n'
             'comp.to_csv(PROJECT / "reports" / "comparaison_xgb_rf.csv")\n'
             'print("Modele, metriques et comparaison sauvegardes")'),
    ("md", "## Conclusion\n\n"
           "Le tableau de comparaison ci-dessus resume les performances des deux modeles sur le meme jeu de test. "
           "Le tableau des taux de detection par categorie montre si les attaques rares (Web, BruteForce, Recon) "
           "sont mieux detectees grace au nouveau dataset equilibre."),
], "04_entrainement_random_forest.ipynb")

# ---------------------------------------------------------------- 05
nb([
    ("md", "# 05. Classification du type d'attaque (multi-classe)\n\n"
           "Systeme de detection en **2 etapes** :\n\n"
           "1. **Modele binaire** (notebooks 03 / 04) : est-ce une attaque ?\n"
           "2. **Modele multi-classe** (ce notebook) : si oui, **quel type d'attaque** ?\n\n"
           "Le modele multi-classe est entraine **uniquement sur les lignes d'attaque** (la classe Benign est retiree), "
           "pour reconnaitre les **7 categories** : DDoS, DoS, Mirai, Recon, Spoofing, Web, BruteForce.\n\n"
           "On reprend exactement le meme decoupage train / test que le notebook 03 : "
           "le jeu de test n'a ete vu par aucun des deux modeles, ce qui permet d'evaluer le systeme complet."),
    ("code", COMMON + '\n\n'
             'import json, time\n'
             'from xgboost import XGBClassifier\n'
             'from sklearn.model_selection import train_test_split\n'
             'from sklearn.preprocessing import LabelEncoder\n'
             'from sklearn.metrics import accuracy_score, f1_score, classification_report, ConfusionMatrixDisplay'),
    ("code", 'data = pd.read_parquet(PROC_DIR / "balanced_binary.parquet")\n'
             'features = [c for c in data.columns if c not in ("Label", "Categorie", "is_attack")]\n'
             '# meme decoupage que le notebook 03 (memes parametres)\n'
             'X_train, X_test, y_train, y_test = train_test_split(data[features], data["is_attack"],\n'
             '                                                    test_size=0.2, stratify=data["is_attack"], random_state=42)\n'
             'print(f"Train : {len(X_train):,}   Test : {len(X_test):,}")'),
    ("md", "## 1. Les donnees suffisent-elles sans la classe Benign ?"),
    ("code", 'cat = data["Categorie"]\n'
             'train_att = X_train.index[y_train == 1]\n'
             'test_att = X_test.index[y_test == 1]\n'
             'volume = pd.DataFrame({"train": cat.loc[train_att].value_counts(), "test": cat.loc[test_att].value_counts()})\n'
             'volume["total"] = volume.sum(axis=1)\n'
             'print(f"Lignes d\'attaque : {len(train_att):,} en train, {len(test_att):,} en test")\n'
             'volume'),
    ("code", 'fig, ax = plt.subplots(figsize=(9, 4))\n'
             'bars = ax.bar(volume.index, volume["train"], color="#ff7f0e")\n'
             'ax.bar_label(bars, labels=[f"{v:,}" for v in volume["train"]], fontsize=8)\n'
             'ax.set(title="Lignes d\'entrainement par categorie d\'attaque", ylabel="Lignes")\n'
             'save_fig("05_volume_par_categorie")'),
    ("md", "**Conclusion :** environ 10 000 lignes d'entrainement par categorie, parfaitement equilibrees. "
           "C'est largement suffisant pour un modele a base d'arbres. Pour BruteForce, le dataset en contient deja "
           "la quasi-totalite (12 500 sur 12 522 dans les 63 fichiers) : chercher plus loin n'apporterait rien. "
           "On entraine donc directement sur ces donnees."),
    ("md", "## 2. Entrainement : XGBoost multi-classe\n\n"
           "Meme architecture que le meilleur modele binaire, avec une sortie a 7 classes (`multi:softprob`)."),
    ("code", 'encoder = LabelEncoder().fit(cat.loc[train_att])\n'
             'Xa_train, ya_train = X_train.loc[train_att], encoder.transform(cat.loc[train_att])\n'
             'Xa_test, ya_test = X_test.loc[test_att], encoder.transform(cat.loc[test_att])\n'
             'print("Classes :", list(encoder.classes_))\n\n'
             'model = XGBClassifier(objective="multi:softprob", n_estimators=300, max_depth=8, learning_rate=0.1,\n'
             '                      subsample=0.8, colsample_bytree=0.8, tree_method="hist",\n'
             '                      eval_metric="mlogloss", n_jobs=-1, random_state=42)\n'
             't0 = time.time()\n'
             'model.fit(Xa_train, ya_train, eval_set=[(Xa_train, ya_train), (Xa_test, ya_test)], verbose=False)\n'
             'train_time = time.time() - t0\n'
             'print(f"Temps d\'entrainement : {train_time:.1f} s")'),
    ("code", 'hist = model.evals_result()\n'
             'fig, ax = plt.subplots(figsize=(8, 4))\n'
             'ax.plot(hist["validation_0"]["mlogloss"], label="Train")\n'
             'ax.plot(hist["validation_1"]["mlogloss"], label="Test")\n'
             'ax.set(title="Courbe d\'apprentissage (mlogloss)", xlabel="Nombre d\'arbres", ylabel="mlogloss")\n'
             'ax.legend(); save_fig("05_courbe_apprentissage")'),
    ("md", "## 3. Evaluation du modele multi-classe (attaques du jeu de test)"),
    ("code", 'pa = model.predict(Xa_test)\n'
             'm_multi = {"accuracy": float(accuracy_score(ya_test, pa)),\n'
             '           "f1_macro": float(f1_score(ya_test, pa, average="macro")),\n'
             '           "f1_weighted": float(f1_score(ya_test, pa, average="weighted"))}\n'
             'print(pd.Series(m_multi).round(4).to_string()); print()\n'
             'print(classification_report(ya_test, pa, target_names=encoder.classes_, digits=4))'),
    ("code", 'fig, ax = plt.subplots(figsize=(9, 7))\n'
             'ConfusionMatrixDisplay.from_predictions(ya_test, pa, display_labels=encoder.classes_, normalize="true",\n'
             '                                        cmap="Oranges", values_format=".2f", ax=ax, colorbar=False)\n'
             'ax.set_title("Matrice de confusion normalisee (par classe reelle)"); ax.grid(False)\n'
             'plt.xticks(rotation=30); plt.tight_layout(); save_fig("05_confusion_multiclasse")'),
    ("code", '# Principales confusions entre categories\n'
             'conf = pd.crosstab(encoder.inverse_transform(ya_test), encoder.inverse_transform(pa),\n'
             '                   rownames=["reel"], colnames=["predit"], normalize="index")\n'
             'paires = conf.stack().rename("part").reset_index()\n'
             'paires = paires[paires.reel != paires.predit].sort_values("part", ascending=False).head(8)\n'
             'paires.assign(part=lambda t: (100 * t.part).round(1).astype(str) + " %")'),
    ("md", "### Taux de bonne classification par type d'attaque\n\n"
           "Pour chacun des 33 types : pourcentage de lignes rangees dans la bonne categorie "
           "par le modele multi-classe seul."),
    ("code", 'res_type = pd.DataFrame({"Categorie": cat.loc[test_att].to_numpy(),\n'
             '                         "Label": data.loc[test_att, "Label"].to_numpy(),\n'
             '                         "predit": encoder.inverse_transform(pa)})\n'
             'res_type["correct"] = res_type["Categorie"] == res_type["predit"]\n'
             'taux_type = res_type.groupby(["Categorie", "Label"]).agg(n=("correct", "size"), bien_classees_pct=("correct", "mean"))\n'
             'erreurs = res_type[~res_type["correct"]]\n'
             'taux_type["confondu_surtout_avec"] = erreurs.groupby(["Categorie", "Label"])["predit"].agg(lambda s: s.value_counts().index[0])\n'
             'taux_type["confondu_surtout_avec"] = taux_type["confondu_surtout_avec"].fillna("-")\n'
             'taux_type["bien_classees_pct"] = (100 * taux_type["bien_classees_pct"]).round(2)\n'
             'taux_type = taux_type.sort_values("bien_classees_pct")\n'
             'taux_type.to_csv(PROJECT / "reports" / "05_classification_par_type.csv")\n'
             'taux_type'),
    ("code", 'couleurs_cat = dict(zip(encoder.classes_, plt.cm.tab10.colors))\n'
             't = taux_type.reset_index()\n'
             'fig, ax = plt.subplots(figsize=(10, 11))\n'
             'bars = ax.barh(t["Label"], t["bien_classees_pct"], color=[couleurs_cat[c] for c in t["Categorie"]])\n'
             'ax.bar_label(bars, labels=[f"{v:.1f}% (n={n})" for v, n in zip(t["bien_classees_pct"], t["n"])], fontsize=7, padding=2)\n'
             'ax.set(title="Modele multi-classe : bonne categorie par type d\'attaque (test)", xlabel="% bien classees", xlim=(0, 118))\n'
             'ax.grid(axis="y", visible=False)\n'
             'ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=c) for c in couleurs_cat.values()],\n'
             '          labels=list(couleurs_cat), title="Categorie", loc="lower right", fontsize=8)\n'
             'plt.tight_layout(); save_fig("05_classification_par_type")'),
    ("code", 'imp = pd.Series(model.feature_importances_, index=features).sort_values().tail(15)\n'
             'fig, ax = plt.subplots(figsize=(9, 6))\n'
             'ax.barh(imp.index, imp.values, color="#ff7f0e")\n'
             'ax.set(title="Top 15 variables (XGBoost multi-classe)", xlabel="Importance")\n'
             'save_fig("05_importance_variables")'),
    ("md", "## 4. Systeme complet en 2 etapes\n\n"
           "Chaque ligne du jeu de test passe d'abord par le **modele binaire XGBoost** (notebook 03). "
           "Si elle est classee comme attaque, le **modele multi-classe** donne le type d'attaque. "
           "La prediction finale a 8 valeurs possibles : Benign + 7 categories."),
    ("code", 'binaire = XGBClassifier(); binaire.load_model(PROJECT / "models" / "xgb_binary.json")\n'
             'est_attaque = binaire.predict(X_test) == 1\n'
             'final = np.full(len(X_test), "Benign", dtype=object)\n'
             'final[est_attaque] = encoder.inverse_transform(model.predict(X_test[est_attaque]))\n'
             'vrai = cat.loc[X_test.index].to_numpy()\n'
             'm_systeme = {"accuracy": float(accuracy_score(vrai, final)),\n'
             '             "f1_macro": float(f1_score(vrai, final, average="macro"))}\n'
             'print(pd.Series(m_systeme).round(4).to_string()); print()\n'
             'print(classification_report(vrai, final, digits=4))'),
    ("code", 'ordre = ["Benign"] + list(encoder.classes_)\n'
             'fig, ax = plt.subplots(figsize=(10, 8))\n'
             'ConfusionMatrixDisplay.from_predictions(vrai, final, labels=ordre, normalize="true",\n'
             '                                        cmap="Purples", values_format=".2f", ax=ax, colorbar=False)\n'
             'ax.set_title("Systeme complet (binaire puis type d\'attaque) : matrice normalisee"); ax.grid(False)\n'
             'plt.xticks(rotation=30); plt.tight_layout(); save_fig("05_confusion_systeme_complet")'),
    ("md", "## 5. Sauvegarde"),
    ("code", 'model.save_model(PROJECT / "models" / "xgb_multiclasse_categories.json")\n'
             'with open(PROJECT / "reports" / "metrics_xgb_multiclasse.json", "w") as f:\n'
             '    json.dump({"classes": list(encoder.classes_), "multiclasse_attaques": m_multi,\n'
             '               "systeme_complet": m_systeme, "train_time_s": train_time, "features": features}, f, indent=2)\n'
             'print("Modele :", "models/xgb_multiclasse_categories.json")\n'
             'print("Metriques :", "reports/metrics_xgb_multiclasse.json")'),
    ("md", "## Conclusion\n\n"
           "Le modele multi-classe identifie le type d'attaque une fois l'attaque detectee. "
           "La matrice de confusion montre quelles categories se confondent entre elles, "
           "et l'evaluation du systeme complet montre la performance reelle de la chaine binaire puis multi-classe."),
], "05_classification_type_attaque.ipynb")

# ---------------------------------------------------------------- 06
nb([
    ("md", "# 06. Optimisation des hyperparametres (XGBoost binaire)\n\n"
           "Recherche aleatoire (`RandomizedSearchCV`) des hyperparametres de XGBoost pour la detection binaire :\n\n"
           "- **30 combinaisons** tirees dans l'espace de recherche ;\n"
           "- **validation croisee stratifiee a 3 plis** sur le jeu d'entrainement uniquement ;\n"
           "- **score optimise : F1** (compromis entre fausses alertes et attaques ratees).\n\n"
           "Le jeu de test (meme decoupage que les notebooks 03 et 04) n'est utilise qu'a la fin, "
           "pour comparer le modele optimise au modele de reference du notebook 03."),
    ("code", COMMON + '\n\n'
             'import json, time\n'
             'from scipy.stats import randint, uniform, loguniform\n'
             'from xgboost import XGBClassifier\n'
             'from sklearn.model_selection import train_test_split, RandomizedSearchCV, StratifiedKFold\n'
             'from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score'),
    ("code", 'data = pd.read_parquet(PROC_DIR / "balanced_binary.parquet")\n'
             'features = [c for c in data.columns if c not in ("Label", "Categorie", "is_attack")]\n'
             'X, y = data[features], data["is_attack"]\n'
             '# meme decoupage que les notebooks 03 et 04\n'
             'X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)\n'
             'print(f"Train : {len(X_train):,}   Test : {len(X_test):,}")'),
    ("md", "## 1. Espace de recherche"),
    ("code", 'espace = {\n'
             '    "n_estimators":     randint(100, 601),      # nombre d\'arbres\n'
             '    "max_depth":        randint(4, 13),         # profondeur maximale\n'
             '    "learning_rate":    loguniform(0.01, 0.3),  # pas d\'apprentissage\n'
             '    "subsample":        uniform(0.6, 0.4),      # fraction de lignes par arbre (0.6 a 1)\n'
             '    "colsample_bytree": uniform(0.6, 0.4),      # fraction de variables par arbre (0.6 a 1)\n'
             '    "min_child_weight": randint(1, 11),         # poids minimal d\'une feuille\n'
             '    "gamma":            uniform(0, 5),          # gain minimal pour couper un noeud\n'
             '}\n'
             'base = XGBClassifier(tree_method="hist", eval_metric="logloss", n_jobs=-1, random_state=42)\n'
             'recherche = RandomizedSearchCV(base, espace, n_iter=30, scoring="f1",\n'
             '                               cv=StratifiedKFold(n_splits=3, shuffle=True, random_state=42),\n'
             '                               random_state=42, n_jobs=1, verbose=1, refit=True)'),
    ("md", "## 2. Recherche"),
    ("code", 't0 = time.time()\n'
             'recherche.fit(X_train, y_train)\n'
             'duree = time.time() - t0\n'
             'print(f"Duree de la recherche : {duree / 60:.1f} min")\n'
             'print(f"Meilleur F1 en validation croisee : {recherche.best_score_:.4f}")\n'
             'meilleurs = {k: (round(float(v), 4) if isinstance(v, float) else int(v)) for k, v in recherche.best_params_.items()}\n'
             'pd.Series(meilleurs).to_frame("meilleure valeur")'),
    ("code", '# Les 10 meilleures combinaisons\n'
             'cv = pd.DataFrame(recherche.cv_results_)\n'
             'cols = [c for c in cv.columns if c.startswith("param_")] + ["mean_test_score", "std_test_score"]\n'
             'top = cv.sort_values("rank_test_score")[cols].head(10)\n'
             'top.columns = [c.replace("param_", "") for c in top.columns]\n'
             'cv.to_csv(PROJECT / "reports" / "06_resultats_recherche.csv", index=False)\n'
             'top.round(4)'),
    ("code", 'fig, ax = plt.subplots(figsize=(9, 4))\n'
             'scores = cv["mean_test_score"].sort_values().to_numpy()\n'
             'ax.plot(scores, marker="o", color="#1f77b4")\n'
             'ax.set(title="F1 en validation croisee des 30 combinaisons (triees)", xlabel="Combinaison", ylabel="F1 moyen (3 plis)")\n'
             'save_fig("06_scores_recherche")'),
    ("md", "## 3. Comparaison avec le modele de reference sur le jeu de test"),
    ("code", 'def scores(model):\n'
             '    proba = model.predict_proba(X_test)[:, 1]\n'
             '    pred = (proba >= 0.5).astype(int)\n'
             '    return {"accuracy": accuracy_score(y_test, pred), "precision": precision_score(y_test, pred),\n'
             '            "recall": recall_score(y_test, pred), "f1": f1_score(y_test, pred),\n'
             '            "roc_auc": roc_auc_score(y_test, proba)}\n\n'
             'reference = XGBClassifier(); reference.load_model(PROJECT / "models" / "xgb_binary.json")\n'
             'optimise = recherche.best_estimator_\n'
             'comp = pd.DataFrame({"Reference (notebook 03)": scores(reference), "Optimise": scores(optimise)}).astype(float)\n'
             'comp["Ecart"] = comp["Optimise"] - comp["Reference (notebook 03)"]\n'
             'comp.round(4)'),
    ("code", 'metrics = list(comp.index)\n'
             'x = np.arange(len(metrics)); w = 0.38\n'
             'fig, ax = plt.subplots(figsize=(10, 5))\n'
             'b1 = ax.bar(x - w/2, comp["Reference (notebook 03)"], w, label="Reference", color="#7f7f7f")\n'
             'b2 = ax.bar(x + w/2, comp["Optimise"], w, label="Optimise", color="#1f77b4")\n'
             'ax.bar_label(b1, fmt="%.3f", fontsize=8); ax.bar_label(b2, fmt="%.3f", fontsize=8)\n'
             'ax.set_xticks(x, metrics); ax.set_ylim(0.8, 1.0); ax.legend(loc="upper left")\n'
             'ax.set_title("XGBoost : modele de reference vs modele optimise (jeu de test)")\n'
             'plt.tight_layout(); save_fig("06_comparaison_optimisation")'),
    ("md", "## 4. Sauvegarde"),
    ("code", 'optimise.save_model(PROJECT / "models" / "xgb_binary_optimise.json")\n'
             'with open(PROJECT / "reports" / "metrics_xgb_optimise.json", "w") as f:\n'
             '    json.dump({"meilleurs_parametres": meilleurs, "f1_validation_croisee": float(recherche.best_score_),\n'
             '               "n_iter": 30, "cv": 3, "duree_min": duree / 60,\n'
             '               "test_balanced": {k: float(v) for k, v in comp["Optimise"].items()},\n'
             '               "reference_test_balanced": {k: float(v) for k, v in comp["Reference (notebook 03)"].items()}},\n'
             '              f, indent=2)\n'
             'print("Modele :", "models/xgb_binary_optimise.json")\n'
             'print("Metriques :", "reports/metrics_xgb_optimise.json")'),
    ("md", "## Conclusion\n\n"
           "Le tableau ci-dessus compare le modele optimise au modele de reference sur le meme jeu de test. "
           "Un gain faible confirme que la limite de performance vient surtout des variables du dataset, "
           "et non du reglage du modele."),
], "06_optimisation_hyperparametres.ipynb")
# ---------------------------------------------------------------- 07
nb([
    ("md", "# 07. Demonstration : le systeme de detection en 2 etapes\n\n"
           "On fait passer quelques lignes du **jeu de test** (jamais vues a l'entrainement) dans le systeme complet :\n\n"
           "1. **Modele binaire** : est-ce une attaque ?\n"
           "2. **Modele multi-classe** : si oui, quelle categorie ?\n\n"
           "Aucun entrainement ici : on charge les modeles deja sauvegardes. "
           "Avant la soutenance, executer tout le notebook une fois (`Run All`)."),
    ("code", 'import json\n'
             'from pathlib import Path\n'
             'import pandas as pd\n'
             'from sklearn.model_selection import train_test_split\n'
             'from xgboost import XGBClassifier\n\n'
             'PROJECT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()'),
    ("md", "## 1. Charger les modeles et le jeu de test"),
    ("code", 'binaire = XGBClassifier(); binaire.load_model(PROJECT / "models" / "xgb_binary.json")\n'
             'multiclasse = XGBClassifier(); multiclasse.load_model(PROJECT / "models" / "xgb_multiclasse_categories.json")\n'
             'infos = json.loads((PROJECT / "reports" / "metrics_xgb_multiclasse.json").read_text())\n'
             'classes, features = infos["classes"], infos["features"]\n\n'
             '# meme decoupage que les notebooks 03 a 06 : ces lignes n\'ont pas servi a l\'entrainement\n'
             'data = pd.read_parquet(PROJECT / "data" / "processed" / "balanced_binary.parquet")\n'
             '_, test = train_test_split(data, test_size=0.2, stratify=data["is_attack"], random_state=42)\n'
             'print(f"Jeu de test : {len(test):,} lignes, {len(features)} variables")'),
    ("md", "## 2. Le systeme complet"),
    ("code", 'def detecter(lignes):\n'
             '    """Fait passer des lignes de trafic dans les 2 etapes et compare a la vraie classe."""\n'
             '    X = lignes[features]\n'
             '    proba = binaire.predict_proba(X)[:, 1]                          # etape 1 : attaque ou non ?\n'
             '    categorie = [classes[i] for i in multiclasse.predict(X)]        # etape 2 : quelle categorie ?\n'
             '    res = pd.DataFrame({"Type reel": lignes["Label"], "Vraie classe": lignes["Categorie"],\n'
             '                        "Proba attaque": proba}, index=lignes.index)\n'
             '    # l\'etape 2 ne compte que si l\'etape 1 a detecte une attaque\n'
             '    res["Prediction"] = [c if p >= 0.5 else "Benign" for c, p in zip(categorie, proba)]\n'
             '    res["Correct"] = res["Prediction"] == res["Vraie classe"]\n'
             '    return res\n\n'
             'def afficher(res):\n'
             '    couleur = lambda ok: "background-color: #2ca02c; color: white" if ok else "background-color: #d62728; color: white"\n'
             '    return (res.style.format({"Proba attaque": "{:.1%}", "Correct": lambda ok: "oui" if ok else "non"})\n'
             '            .map(couleur, subset=["Correct"]).hide(axis="index"))\n\n'
             'resultats = detecter(test)\n'
             'print(f"Accuracy du systeme complet : {resultats[\'Correct\'].mean():.3f}")'),
    ("md", "## 3. Un cas reussi par categorie\n\n"
           "Huit lignes du jeu de test : une de trafic **Benign** et une pour chacune des **7 categories d'attaque**.\n\n"
           "Ces cas sont **choisis parmi les predictions correctes** (tirage a graine fixe), pour montrer que le systeme "
           "sait reconnaitre chaque categorie. Ils ne mesurent pas sa performance : "
           "la partie 4 montre des lignes tirees sans choix prealable, erreurs comprises."),
    ("code", 'reussis = resultats[resultats["Correct"]]\n'
             'cas = [reussis[reussis["Vraie classe"] == c].sample(1, random_state=42).index[0]\n'
             '       for c in ["Benign"] + classes]\n'
             'afficher(detecter(test.loc[cas]))'),
    ("md", "Apercu de 6 variables, sur les 39 utilisees par le modele :"),
    ("code", 'test.loc[cas].set_index("Label")[["Rate", "Number", "Tot size", "IAT", "Time_To_Live", "HTTPS"]].round(3)'),
    ("md", "## 4. Au hasard\n\n"
           "Dix lignes tirees **sans choix prealable**. Relancer la cellule donne un nouveau tirage."),
    ("code", 'afficher(detecter(test.sample(10)))'),
], "07_demonstration.ipynb")
print("Notebooks generes dans", OUT)
