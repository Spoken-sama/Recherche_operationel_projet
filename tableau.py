
def read_file(file):
    nb_commandes = 0 # COLONNE : Nombre de commande différente au total
    nb_provisions = 0 # LIGNE : Nombre de provisions différent au total
    dict_commandes = dict() # prends en Key les commandes Cj et en value le nombre total de produit
    dict_provisions = dict() # prends En key les provisions Pi et en value le nombre total de produit stockable
    dict_cellule = dict() # prends en Key tuple (Pi,Cj) et en value une tableau avec comme première indice le coût de la case et le deuxième inidic le nombre au quelle on lui associe
    dict_tableau = dict() #stocke les 3 dictionnaire commandes, provision et case dans un seul dictionnaire
    string = ""
    pre_count = -2
    i = 0
    empty_case = [0,0]
    with open("Tableaux_transport/"+file,"r") as Tableau:
        for line in Tableau:
            if (not line.endswith('\n')):
                line += '\n' # sécurité : dernière ligne du fichier sans retour à la ligne
            for char in line:
                if (char == " " or char == '\n'):
                    if (string.strip() == ""):
                        string = "" # sécurité : plusieurs espaces à la suite ou ligne vide
                        continue
                    if (pre_count == -2):
                        nb_provisions = int(string)
                        string = ""
                        pre_count+=1
                        continue
                    if (pre_count == -1):
                        nb_commandes = int(string)
                        string = ""
                        pre_count+=1
                        continue
                    if (pre_count > -1 and i < nb_provisions+1):
                        if (pre_count < nb_commandes):
                            empty_case[0] = int(string)
                            dict_cellule[("P"+str(i),"C"+str(pre_count+1))] = empty_case.copy()
                        else:
                            dict_provisions["P"+str(i)] = int(string)
                        string = ""
                        pre_count+=1
                    else:
                        dict_commandes["C"+str(pre_count+1)] = int(string)
                        string = ""
                        pre_count+=1
                string += char
            pre_count = 0
            i += 1
        dict_tableau["cases"] = dict_cellule
        dict_tableau["provisions"] = dict_provisions
        dict_tableau["commandes"] = dict_commandes
        # "base" : ensemble des cases (Pi,Cj) qui forment la proposition de transport.
        # Une case de la base peut contenir 0 (proposition dégénérée) : c'est pour ça
        # qu'on ne peut pas se contenter de regarder les cases dont la quantité est > 0.
        dict_tableau["base"] = set()
        return dict_tableau


def afficher_tableau(dict_tableau, contenu):
    # Affichage générique d'un tableau de transport.
    # contenu(cle) renvoie le texte à écrire dans la case cle = (Pi,Cj).
    # La largeur des colonnes est calculée à partir du texte le plus long du tableau,
    provisions = dict_tableau["provisions"]
    commandes = dict_tableau["commandes"]
    textes = [p for p in provisions] + [c for c in commandes] + ["PROV."]
    textes += [str(v) for v in provisions.values()] + [str(v) for v in commandes.values()]
    textes += [contenu((p, c)) for p in provisions for c in commandes]
    largeur = max(len(t) for t in textes) + 2

    print(" " * largeur + "".join(c.rjust(largeur) for c in commandes) + "PROV".rjust(largeur))
    for p in provisions:
        ligne = p.ljust(largeur)
        ligne += "".join(contenu((p, c)).rjust(largeur) for c in commandes)
        ligne += str(provisions[p]).rjust(largeur)
        print(ligne)
    print("COM".ljust(largeur) + "".join(str(v).rjust(largeur) for v in commandes.values()))


def matrix_cout(dict_tableau):
    # Affiche la matrice des coûts
    afficher_tableau(dict_tableau, lambda cle: str(dict_tableau["cases"][cle][0]))


def matrix(dict_tableau):
    # Affiche la proposition de transport.
    # Les cases hors base sont affichées avec un "." pour les distinguer
    # d'une case de la base qui transporte 0 (cas dégénéré).
    base = dict_tableau.get("base", set())
    def contenu(cle):
        if (cle in base or dict_tableau["cases"][cle][1] != 0):
            return str(dict_tableau["cases"][cle][1])
        return "."
    afficher_tableau(dict_tableau, contenu)


def deepcopy(dict_tableau):
    new_dict = dict()
    new_dict["provisions"] = dict()
    new_dict["commandes"] = dict()
    new_dict["cases"] = dict()
    for key, value in dict_tableau["provisions"].items():
        new_dict["provisions"][key] = value
    for key, value in dict_tableau["commandes"].items():
        new_dict["commandes"][key] = value
    for key, value in dict_tableau["cases"].items():
        new_dict["cases"][key] = value.copy() # copie de la liste [coût, quantité], sinon elle est partagée
    new_dict["base"] = set(dict_tableau.get("base", set()))
    return new_dict
