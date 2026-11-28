import csv
import json
import os
from datetime import datetime

FICHIER_STOCK = "data/stock.json"
FICHIER_EXPORT = "data/export_stock.csv"
FICHIER_JOURNAL = "data/journal.log"
FICHIER_IMPORT = "import_fournisseur.csv"
COLONNES = ["reference", "nom", "categorie", "prix", "quantite", "seuil_alerte"]


def chargerStock(chemin=FICHIER_STOCK):
    try:
        with open(chemin, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return []

def sauvegarderStock(stock, chemin=FICHIER_STOCK):
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(stock, f, indent=4, ensure_ascii=False)

def exporterCsv(stock, chemin=FICHIER_EXPORT):
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLONNES, delimiter=";")
        writer.writeheader()
        for p in stock:
            ligne = {c: p[c] for c in COLONNES if c != "seuil_alerte"}
            ligne["seuil_alerte"] = p["seuilAlerte"]
            writer.writerow(ligne)

def lireCsv(chemin=FICHIER_IMPORT):
    with open(chemin, "r", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter=";"))

def ecrireJournal(action, reference, quantite, chemin=FICHIER_JOURNAL):
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(chemin, "a", encoding="utf-8") as f:
        f.write(f"{date} | {action} | {reference} | {quantite:+d}\n")
