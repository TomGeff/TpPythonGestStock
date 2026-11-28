# 📦 GestiStock — Gestion de Stock en Python

## 📝 Description

GestiStock est une **application de gestion de stock** en **ligne de commande**, écrite en **Python**. Elle permet de gérer le catalogue d'un petit commerce depuis un menu interactif : ajout, recherche, mouvements de stock, alertes de réapprovisionnement et statistiques.

Les données sont enregistrées dans un fichier **JSON** à chaque modification. Chaque opération est consignée dans un **journal horodaté**. L'application peut aussi **exporter** le stock en CSV et **importer** un fichier fournisseur au format CSV.

Le code est organisé en **modules séparés** : la logique métier, la saisie utilisateur et le stockage sur disque sont indépendants. La logique métier est couverte par des tests.

---

## ⚙️ Fonctionnalités Principales

### 📋 Gestion des Produits
- **Ajout** d'un produit : référence, nom, catégorie, prix, quantité et seuil d'alerte.
- La référence est **unique** et passe automatiquement en **majuscules** (`caf-001` → `CAF-001`).
- **Liste** du stock dans un tableau aligné, avec un **tri** facultatif par nom, prix ou quantité.
- **Recherche** d'un texte dans le nom ou la catégorie, sans tenir compte des majuscules.
- **Suppression** d'un produit après confirmation (`o/n`).

### 🔄 Mouvements de Stock
- Une **entrée** est saisie en positif (`+20`) et une **sortie** en négatif (`-5`).
- Une sortie est **refusée** si elle rend le stock négatif.
- Le stock est **sauvegardé** et l'opération **journalisée** après chaque mouvement.

### ⚠️ Alertes et Statistiques
- Un produit est **en alerte** quand sa quantité est **inférieure ou égale** à son seuil d'alerte.
- Les statistiques affichent :
  - le **nombre de produits** ;
  - la **valeur totale** du stock (prix × quantité) ;
  - le **nombre de produits par catégorie** ;
  - le **produit le plus cher** ;
  - la **liste des catégories**.

### 📥 Import / Export CSV
- **Export** du stock dans `data/export_stock.csv`, avec `;` comme séparateur.
- **Import** du fichier fournisseur `import_fournisseur.csv` :
  - une **référence nouvelle** crée le produit ;
  - pour une **référence existante**, la quantité importée est **ajoutée** au stock ;
  - une **ligne invalide** est **ignorée** (champ vide, prix non numérique, quantité non entière), avec un message qui donne son numéro de ligne.
- Un **bilan** s'affiche à la fin : nombre de produits ajoutés, mis à jour et ignorés.

---

## 🏗️ Infrastructure

### Architecture du projet

```
GestiStock_ThomasGeffroy/
│
├── main.py                  → Point d'entrée, menu et affichage
├── produit.py               → Logique métier (création, recherche, mouvements, stats, import)
├── saisie.py                → Saisies clavier contrôlées (texte, entier, réel, oui/non)
├── stockage.py              → Lecture / écriture des fichiers (JSON, CSV, journal)
├── test.py                  → Tests de la logique métier
├── import_fournisseur.csv   → Fichier fournisseur à importer
│
└── data/                    → Données générées par l'application
    ├── stock.json           → Stock sauvegardé
    ├── export_stock.csv     → Export CSV du stock
    └── journal.log          → Historique des opérations
```

### Modèle de données

Un produit est représenté par un **dictionnaire**, et le stock par une **liste de produits**.

| Champ | Type | Description |
|---|---|---|
| `reference` | `str` | Identifiant unique, en majuscules |
| `nom` | `str` | Nom du produit |
| `categorie` | `str` | Catégorie du produit |
| `prix` | `float` | Prix unitaire en euros (≥ 0) |
| `quantite` | `int` | Quantité en stock (≥ 0) |
| `seuilAlerte` | `int` | Seuil de déclenchement de l'alerte (≥ 0) |

### Fichiers de données

| Fichier | Format | Rôle |
|---|---|---|
| `data/stock.json` | JSON | Stock complet, rechargé au démarrage |
| `data/export_stock.csv` | CSV (`;`) | Export du stock |
| `import_fournisseur.csv` | CSV (`;`) | Produits à importer |
| `data/journal.log` | Texte | Une ligne par opération |

Le fichier CSV d'import doit contenir l'en-tête suivant :

```
reference;nom;categorie;prix;quantite;seuil_alerte
CAF-001;Café moulu 250 g;Épicerie;4.90;30;10
```

Le journal enregistre une ligne par opération (`AJOUT`, `ENTREE`, `SORTIE`, `SUPPRESSION`, `IMPORT`) :

```
2026-11-26 22:50:12 | IMPORT | THE-002 | +20
```

### Technologies utilisées

| Technologie | Rôle |
|---|---|
| Python 3.13 | Langage principal |
| `json` | Sauvegarde du stock |
| `csv` | Import / export CSV |
| `datetime` | Horodatage du journal |
| `os` | Création du dossier `data/` |

Le projet utilise **uniquement la bibliothèque standard** de Python. Il n'a aucune dépendance externe.

---

## 🛡️ Validation des Données

### Règles de validation
Un produit est refusé (`ValueError`) si :
- la **référence**, le **nom** ou la **catégorie** est vide ;
- le **prix** est négatif ;
- la **quantité** ou le **seuil d'alerte** est négatif ;
- la **référence** existe déjà.

### Saisie contrôlée
Le module `saisie.py` redemande une valeur tant qu'elle n'est pas valide :

```python
def demanderEntier(message):
    while True:
        try:
            return int(input(message))
        except ValueError:
            print("Ce n'est pas un nombre entier, recommencez.")
```

- Les prix acceptent la **virgule** comme séparateur décimal (`4,90` est lu comme `4.90`).
- Les erreurs (référence introuvable, stock insuffisant) sont **affichées** sans arrêter l'application.

---

## ✅ Tests

Le fichier `test.py` vérifie la logique métier de `produit.py` :
- ajout d'un produit et refus d'un doublon ;
- recherche sans tenir compte des majuscules ;
- entrées, sorties et refus d'une sortie qui rendrait le stock négatif ;
- détection des produits en alerte ;
- calcul des statistiques, y compris sur un stock vide ;
- import CSV avec ajout, mise à jour et lignes ignorées.

```sh
python test.py
```

Si tous les tests réussissent, le script affiche `Tous les tests passent`.

---

## 🚀 Installation et Exécution

### Prérequis
- Python 3.9+ (testé avec Python 3.13)

### 1. Se placer dans le dossier du projet
```sh
cd GestiStock_ThomasGeffroy
```

### 2. Lancer l'application
```sh
python main.py
```

Le menu suivant s'affiche :

```
===== GestiStock =====
1. Ajouter un produit
2. Lister les produits
3. Rechercher un produit
4. Entrée / sortie de stock
5. Supprimer un produit
6. Produits en alerte
7. Statistiques
8. Exporter en CSV
9. Importer un CSV
0. Quitter
```

> L'application doit être lancée **depuis le dossier du projet**, car les chemins des fichiers de données sont relatifs.

---
