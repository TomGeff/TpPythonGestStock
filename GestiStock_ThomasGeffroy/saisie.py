def demanderTexte(message):
    while True:
        texte = input(message).strip()
        if texte != "":
            return texte
        print("Ce champ ne peut pas être vide.")

def demanderEntier(message):
    while True:
        try:
            return int(input(message))
        except ValueError:
            print("Ce n'est pas un nombre entier, recommencez.")

def demanderEntierPositif(message):
    while True:
        valeur = demanderEntier(message)
        if valeur >= 0:
            return valeur
        print("La valeur doit être positive ou nulle.")

def demanderReel(message, mini):
    while True:
        try:
            valeur = float(input(message).replace(",", "."))
        except ValueError:
            print("Ce n'est pas un nombre.")
            continue
        if valeur > mini:
            return valeur
        print(f"La valeur doit dépasser {mini}.")

def demanderOuiNon(message):
    while True:
        reponse = input(message).strip().lower()
        if reponse == "o":
            return True
        if reponse == "n":
            return False
        print("Répondez par o ou n.")