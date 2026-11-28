"""Fonctions de gestion des produits et du stock."""


def creerProduit(reference: str, nom: str, categorie: str, prix: float, quantite: int, seuilAlerte: int) -> dict:
    """Crée un produit après validation des données."""
    reference=reference.strip().upper()
    nom=nom.strip()
    categorie=categorie.strip()
    if reference=="" or nom=="" or categorie=="":
        raise ValueError("La référence, le nom et la catégorie ne peuvent pas être vides.")
    if prix<0:
        raise ValueError("Le prix ne peut pas être négatif.")
    if quantite<0 or seuilAlerte<0:
        raise ValueError("La quantité et le seuil d'alerte ne peuvent pas être négatifs.")
    return {
        "reference": reference,
        "nom": nom,
        "categorie": categorie,
        "prix": prix,
        "quantite": quantite,
        "seuilAlerte": seuilAlerte
    }

def trouver(stock: list[dict], reference: str) -> dict:
    """Cherche un produit par sa référence (insensible à la casse)."""
    for produit in stock:
        if produit["reference"] == reference.strip().upper():
            return produit
    raise KeyError(f"référence introuvable : {reference.upper()}")

def existe(stock: list[dict], reference: str) -> bool:
    """Indique si un produit avec cette référence existe dans le stock."""
    try:
        trouver(stock, reference)
        return True
    except KeyError:
        return False

def ajouter(stock: list[dict], produit: dict) -> None:
    """Ajoute un produit au stock."""
    if existe(stock, produit["reference"]):
        raise ValueError(f"la référence {produit['reference']} existe déjà")
    stock.append(produit)

def rechercher(stock: list[dict], texte: str) -> list[dict]:
    """Recherche les produits dont le nom ou la catégorie contient un texte."""
    texte = texte.lower()
    resultats = []
    for produit in stock:
        if texte in produit["nom"].lower() or texte in produit["categorie"].lower():
            resultats.append(produit)
    return resultats

def mouvement(stock: list[dict], reference: str, quantite: int) -> dict:
    """Applique une entrée (quantité positive) ou une sortie (négative) de stock."""
    produit = trouver(stock, reference)
    if produit["quantite"] + quantite < 0:
        raise ValueError(f"stock insuffisant ({produit['quantite']} disponibles)")
    produit["quantite"] = produit["quantite"] + quantite
    return produit

def supprimer(stock: list[dict], reference: str) -> dict:
    """Supprime un produit du stock."""
    produit = trouver(stock, reference)
    stock.remove(produit)
    return produit

def alertes(stock: list[dict]) -> list[dict]:
    """Liste les produits dont la quantité est inférieure ou égale au seuil d'alerte."""
    resultats = []
    for produit in stock:
        if produit["quantite"] <= produit["seuilAlerte"]:
            resultats.append(produit)
    return resultats

def trier(stock: list[dict], critere: str) -> list[dict]:
    """Retourne une copie triée du stock selon un critère."""
    if critere == "nom":
        return sorted(stock, key=lambda p: p["nom"].lower())
    if critere == "prix":
        return sorted(stock, key=lambda p: p["prix"])
    if critere == "quantite":
        return sorted(stock, key=lambda p: p["quantite"])
    raise ValueError(f"critère de tri inconnu : {critere}")


def statistiques(stock: list[dict]) -> dict:
    """Calcule des statistiques sur le stock."""
    valeurTotale = 0
    parCategorie = {}
    for produit in stock:
        valeurTotale = valeurTotale + produit["prix"] * produit["quantite"]
        categorie = produit["categorie"]
        parCategorie[categorie] = parCategorie.get(categorie, 0) + 1
    plusCher = None
    if len(stock) > 0:
        plusCher = max(stock, key=lambda p: p["prix"])
    return {
        "nbProduits": len(stock),
        "valeurTotale": round(valeurTotale, 2),
        "parCategorie": parCategorie,
        "plusCher": plusCher,
        "categories": set(parCategorie),
    }


def ligneVersProduit(ligne: dict) -> dict:
    """Convertit une ligne CSV (dictionnaire de chaînes) en produit."""
    for champ in ["reference", "nom", "categorie", "prix", "quantite", "seuil_alerte"]:
        if ligne.get(champ) is None or ligne[champ].strip() == "":
            raise ValueError(f"champ vide : {champ}")
    try:
        prix = float(ligne["prix"].replace(",", "."))
    except ValueError:
        raise ValueError(f"prix non numérique : {ligne['prix']}")
    try:
        quantite = int(ligne["quantite"])
        seuil = int(ligne["seuil_alerte"])
    except ValueError:
        raise ValueError("quantité ou seuil non entier")
    return creerProduit(ligne["reference"], ligne["nom"], ligne["categorie"], prix, quantite, seuil)


def importer(stock: list[dict], lignes: list[dict]) -> tuple[list, list, list]:
    """Importe des lignes CSV dans le stock."""
    ajoutes = []
    misAJour = []
    ignores = []
    numero = 1
    for ligne in lignes:
        numero = numero + 1
        try:
            nouveau = ligneVersProduit(ligne)
        except ValueError as erreur:
            ignores.append(f"ligne {numero} ignorée : {erreur}")
            continue
        if existe(stock, nouveau["reference"]):
            mouvement(stock, nouveau["reference"], nouveau["quantite"])
            misAJour.append((nouveau["reference"], nouveau["quantite"]))
        else:
            stock.append(nouveau)
            ajoutes.append((nouveau["reference"], nouveau["quantite"]))
    return ajoutes, misAJour, ignores
