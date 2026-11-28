import produit

def stockTest():
    return [
        produit.creerProduit("CAF-001", "Café moulu 250 g", "Épicerie", 4.90, 25, 10),
        produit.creerProduit("THE-002", "Thé vert", "Épicerie", 6.50, 5, 8),
        produit.creerProduit("EPO-006", "Éponges x3", "Entretien", 1.80, 10, 10),
    ]

def testAjouter():
    stock = stockTest()
    produit.ajouter(stock, produit.creerProduit("sav-004", "Savon", "Hygiène", 3.20, 12, 5))
    assert len(stock) == 4
    assert stock[3]["reference"] == "SAV-004"
    try:
        produit.ajouter(stock, produit.creerProduit("CAF-001", "Café", "Épicerie", 5, 1, 1))
        assert False, "le doublon aurait dû être refusé"
    except ValueError:
        pass

def testRechercher():
    stock = stockTest()
    assert len(produit.rechercher(stock, "ÉPICERIE")) == 2
    assert produit.rechercher(stock, "chocolat") == []


def testMouvement():
    stock = stockTest()
    assert produit.mouvement(stock, "CAF-001", 20)["quantite"] == 45
    assert produit.mouvement(stock, "CAF-001", -45)["quantite"] == 0
    try:
        produit.mouvement(stock, "CAF-001", -1)
        assert False, "la sortie aurait dû être refusée"
    except ValueError:
        pass
    try:
        produit.mouvement(stock, "XXX-999", 5)
        assert False, "la référence aurait dû être introuvable"
    except KeyError:
        pass

def testAlertes():
    references = [p["reference"] for p in produit.alertes(stockTest())]
    assert references == ["THE-002", "EPO-006"]

def testStatistiques():
    stats = produit.statistiques(stockTest())
    assert stats["nbProduits"] == 3
    assert stats["valeurTotale"] == 173.0
    assert stats["parCategorie"] == {"Épicerie": 2, "Entretien": 1}
    assert stats["plusCher"]["reference"] == "THE-002"
    assert stats["categories"] == {"Épicerie", "Entretien"}
    assert produit.statistiques([])["plusCher"] is None

def testImport():
    stock = stockTest()
    lignes = [
        {"reference": "CAF-001", "nom": "Café moulu 250 g", "categorie": "Épicerie",
         "prix": "4.90", "quantite": "30", "seuil_alerte": "10"},
        {"reference": "RIZ-011", "nom": "Riz", "categorie": "Épicerie",
         "prix": "3.15", "quantite": "18", "seuil_alerte": "5"},
        {"reference": "", "nom": "Sans référence", "categorie": "Divers",
         "prix": "1.00", "quantite": "5", "seuil_alerte": "1"},
        {"reference": "CAH-010", "nom": "Cahier A5", "categorie": "Papeterie",
         "prix": "deux euros", "quantite": "40", "seuil_alerte": "10"},
    ]
    ajoutes, misAJour, ignores = produit.importer(stock, lignes)
    assert len(ajoutes) == 1 and len(misAJour) == 1 and len(ignores) == 2
    assert produit.trouver(stock, "CAF-001")["quantite"] == 55


if __name__ == "__main__":
    testAjouter()
    testRechercher()
    testMouvement()
    testAlertes()
    testStatistiques()
    testImport()
    print("Tous les tests passent")
