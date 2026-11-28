"""GestiStock : menu de l'application. Lancement : python main.py"""

import produit as produits
import saisie
import stockage

MENU = """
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
0. Quitter"""


def afficherTableau(liste: list[dict]) -> None:
    """Affiche les produits dans un tableau aligné."""
    print(f"{'Référence':<10} {'Nom':<25} {'Catégorie':<15} {'Prix':>10} {'Quantité':>9}")
    print("-" * 73)
    for p in liste:
        print(f"{p['reference']:<10} {p['nom']:<25} {p['categorie']:<15} "
              f"{p['prix']:>8.2f} € {p['quantite']:>9}")


def menuAjouter(stock: list[dict]) -> None:
    """Saisit un produit et l'ajoute au stock."""
    reference = saisie.demanderTexte("Référence : ").upper()
    if produits.existe(stock, reference):
        print(f"La référence {reference} existe déjà.")
        return
    nom = saisie.demanderTexte("Nom : ")
    categorie = saisie.demanderTexte("Catégorie : ")
    prix = saisie.demanderReel("Prix : ", 0)
    quantite = saisie.demanderEntierPositif("Quantité : ")
    seuil = saisie.demanderEntierPositif("Seuil d'alerte : ")
    try:
        produit = produits.creerProduit(reference, nom, categorie, prix, quantite, seuil)
        produits.ajouter(stock, produit)
    except ValueError as erreur:
        print(f"Erreur : {erreur}")
        return
    stockage.sauvegarderStock(stock)
    stockage.ecrireJournal("AJOUT", reference, quantite)
    print(f"Produit {reference} ajouté.")


def menuLister(stock: list[dict]) -> None:
    """Affiche le stock, trié si l'utilisateur le demande."""
    if len(stock) == 0:
        print("Stock vide")
        return
    print("Tri : 1. nom  2. prix  3. quantité  (Entrée : aucun)")
    choix = input("Votre choix : ").strip()
    if choix == "1":
        afficherTableau(produits.trier(stock, "nom"))
    elif choix == "2":
        afficherTableau(produits.trier(stock, "prix"))
    elif choix == "3":
        afficherTableau(produits.trier(stock, "quantite"))
    else:
        afficherTableau(stock)


def menuRechercher(stock: list[dict]) -> None:
    """Recherche un texte dans le nom ou la catégorie."""
    texte = saisie.demanderTexte("Texte à rechercher : ")
    resultats = produits.rechercher(stock, texte)
    if len(resultats) == 0:
        print("Aucun produit trouvé.")
    else:
        afficherTableau(resultats)


def menuMouvement(stock: list[dict]) -> None:
    """Enregistre une entrée (+20) ou une sortie (-5) de stock."""
    reference = saisie.demanderTexte("Référence : ")
    quantite = saisie.demanderEntier("Quantité (+20 ou -5) : ")
    try:
        produit = produits.mouvement(stock, reference, quantite)
    except KeyError as erreur:
        print(f"Erreur : {erreur}")
        return
    except ValueError as erreur:
        print(f"Sortie refusée : {erreur}")
        return
    stockage.sauvegarderStock(stock)
    if quantite >= 0:
        stockage.ecrireJournal("ENTREE", produit["reference"], quantite)
    else:
        stockage.ecrireJournal("SORTIE", produit["reference"], quantite)
    print(f"Nouveau stock de {produit['reference']} : {produit['quantite']}")


def menuSupprimer(stock: list[dict]) -> None:
    """Supprime un produit après confirmation."""
    reference = saisie.demanderTexte("Référence : ")
    try:
        produit = produits.trouver(stock, reference)
    except KeyError as erreur:
        print(f"Erreur : {erreur}")
        return
    if saisie.demanderOuiNon(f"Supprimer {produit['nom']} ? (o/n) : "):
        produits.supprimer(stock, reference)
        stockage.sauvegarderStock(stock)
        stockage.ecrireJournal("SUPPRESSION", produit["reference"], -produit["quantite"])
        print("Produit supprimé.")
    else:
        print("Suppression annulée.")


def menuAlertes(stock: list[dict]) -> None:
    """Affiche les produits en alerte."""
    liste = produits.alertes(stock)
    if len(liste) == 0:
        print("Aucun produit en alerte.")
    else:
        afficherTableau(liste)


def menuStatistiques(stock: list[dict]) -> None:
    """Affiche les statistiques du stock."""
    stats = produits.statistiques(stock)
    print(f"Nombre de produits : {stats['nbProduits']}")
    print(f"Valeur totale du stock : {stats['valeurTotale']:.2f} €")
    print("Produits par catégorie :")
    for categorie, nombre in stats["parCategorie"].items():
        print(f"  {categorie:<15} {nombre}")
    if stats["plusCher"] is not None:
        plusCher = stats["plusCher"]
        print(f"Produit le plus cher : {plusCher['nom']} ({plusCher['prix']:.2f} €)")
    print(f"Catégories : {stats['categories']}")


def menuExporter(stock: list[dict]) -> None:
    """Exporte le stock en CSV."""
    stockage.exporterCsv(stock)
    print(f"Stock exporté dans {stockage.FICHIER_EXPORT}")


def menuImporter(stock: list[dict]) -> None:
    """Importe le fichier fournisseur."""
    try:
        lignes = stockage.lireCsv()
    except FileNotFoundError:
        print(f"Fichier {stockage.FICHIER_IMPORT} introuvable.")
        return
    ajoutes, misAJour, ignores = produits.importer(stock, lignes)
    for message in ignores:
        print(message)
    for reference, quantite in ajoutes + misAJour:
        stockage.ecrireJournal("IMPORT", reference, quantite)
    stockage.sauvegarderStock(stock)
    print(f"{len(ajoutes)} ajouté(s), {len(misAJour)} mis à jour, {len(ignores)} ignoré(s).")


def main() -> None:
    """Charge le stock puis affiche le menu jusqu'au choix 0."""
    stock = stockage.chargerStock()
    while True:
        print(MENU)
        choix = input("Votre choix : ").strip()
        if choix == "1":
            menuAjouter(stock)
        elif choix == "2":
            menuLister(stock)
        elif choix == "3":
            menuRechercher(stock)
        elif choix == "4":
            menuMouvement(stock)
        elif choix == "5":
            menuSupprimer(stock)
        elif choix == "6":
            menuAlertes(stock)
        elif choix == "7":
            menuStatistiques(stock)
        elif choix == "8":
            menuExporter(stock)
        elif choix == "9":
            menuImporter(stock)
        elif choix == "0":
            print("Fermeture de l'application.")
            break
        else:
            print("Choix inconnu.")


if __name__ == "__main__":
    main()
