from collections import deque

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
    afficher_tableau(dict_tableau, lambda  cle: str(dict_tableau["cases"][cle][0]))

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

def North_Ouest(dict_tableau):
    # On travaille sur une copie : le tableau d'origine reste intact
    # (on peut ensuite lancer Balas-Hammer sur le même problème).
    dict_tableau = deepcopy(dict_tableau)
    for value in dict_tableau["cases"].values():
        value[1] = 0
    dict_tableau["base"] = set()
    nb_produit_provisions = 0
    nb_produit_commandes = 0
    i = 1
    j = 1
    provisions = dict_tableau["provisions"]
    commandes = dict_tableau["commandes"]
    cases = dict_tableau["cases"]
    while (i < len(dict_tableau["provisions"])+1):
        while (j < len(dict_tableau["commandes"])+1):
            if ("P"+str(i) == "P"+str(len(dict_tableau["provisions"])+1)):
                break
            nb_produit = min(provisions["P"+str(i)] - nb_produit_provisions,commandes["C" + str(j)] - nb_produit_commandes)
            dict_tableau["base"].add(("P" + str(i), "C" + str(j))) # la case fait partie de la proposition, même si elle vaut 0
            if(nb_produit == provisions["P"+str(i)] - nb_produit_provisions):
                cases[("P" + str(i), "C" + str(j))][1] = nb_produit
                nb_produit_provisions = 0
                nb_produit_commandes += cases[("P" + str(i), "C" + str(j))][1]
                i += 1
            elif (nb_produit == commandes["C" + str(j)] - nb_produit_commandes):
                cases[("P" + str(i), "C" + str(j))][1] = nb_produit
                nb_produit_provisions += cases[("P" + str(i), "C" + str(j))][1]
                nb_produit_commandes = 0
                j += 1
    return dict_tableau

def penalite_ligne(couts):
    # Pénalité d'une ligne (ou colonne) : écart entre les deux plus petits coûts.
    # S'il ne reste qu'une seule case, la pénalité vaut son coût (comme dans la version d'origine).
    couts = sorted(couts)
    if (len(couts) == 1):
        return couts[0]
    return couts[1] - couts[0]

def Penalite(dict_tableau):
    # Calcule les pénalités de chaque provision (ligne) et de chaque commande (colonne)
    # encore présentes dans dict_tableau, et renvoie la liste des lignes/colonnes
    # de pénalité maximale (ex : ["P2", "C3"]).
    cases = dict_tableau["cases"]
    penalite_provisions = []
    penalite_commandes = []
    # Accès direct aux cases de la ligne (ou colonne) au lieu de parcourir tout le tableau
    for p in dict_tableau["provisions"]:
        couts = [cases[(p, c)][0] for c in dict_tableau["commandes"] if (p, c) in cases]
        if (couts != []):
            penalite_provisions.append((penalite_ligne(couts), p))
    for c in dict_tableau["commandes"]:
        couts = [cases[(p, c)][0] for p in dict_tableau["provisions"] if (p, c) in cases]
        if (couts != []):
            penalite_commandes.append((penalite_ligne(couts), c))

    max = None
    penalite_max = []
    for p in penalite_provisions + penalite_commandes:
        if (max is None or max < p[0]):
            max = p[0]
            penalite_max.clear()
        if (max == p[0]):
            penalite_max.append(p[1])
    print("Pénalité maximale " + str(max) + " sur : " + ", ".join(penalite_max))
    return penalite_max

def nb_produit_provisions (dict_tableau,P):
    # Quantité déjà envoyée par la provision P (on ne parcourt que la ligne P)
    nb_provisions = 0
    for c in dict_tableau["commandes"]:
        nb_provisions += dict_tableau["cases"][(P, c)][1]
    return nb_provisions

def nb_produit_commandes(dict_tableau,C):
    # Quantité déjà reçue par la commande C (on ne parcourt que la colonne C)
    nb_commandes = 0
    for p in dict_tableau["provisions"]:
        nb_commandes += dict_tableau["cases"][(p, C)][1]
    return nb_commandes

def Balas_Hammer(dict_tableau):
    # Affiche à chaque étape l'arête choisie et la matrice de la proposition.
    # On travaille sur une copie : le tableau d'origine reste intact.
    dict_tableau = deepcopy(dict_tableau)
    for value in dict_tableau["cases"].values():
        value[1] = 0
    dict_tableau["base"] = set()
    etape = 0
    produit_total = 0
    provisions = dict_tableau["provisions"]
    commandes = dict_tableau["commandes"]
    cases = dict_tableau["cases"]
    new_dict = deepcopy(dict_tableau)
    for value in commandes.values():
        produit_total += value
    for value in provisions.values():
        produit_total += value
    while(len(new_dict["cases"]) > 1 ):
        case = []  # stocke cout et nombre et coordonne de la cellule
        etape += 1
        print("--- Balas-Hammer : étape " + str(etape) + " ---")
        for penalite in Penalite(new_dict):
            colonne = 0
            ligne = 0
            if (penalite[0] == 'P'):
                ligne = 1
            if(penalite[0] == 'C'):
                colonne = 1
            if(ligne):
                reste = provisions[penalite] - nb_produit_provisions(dict_tableau,penalite) # constant dans la boucle
                for commande in new_dict["commandes"]:
                    if (case == []):
                        case = [cases[(penalite,commande)][0], reste, (penalite,commande)]
                    if(case[0]>=cases[(penalite,commande)][0]):
                        if(case[0] == cases[(penalite,commande)][0]):
                            if(case[1] < reste):
                                case[0] = cases[(penalite, commande)][0]
                                case[1] = reste
                                case[2] = (penalite, commande)
                        else:
                            case[0] = cases[(penalite, commande)][0]
                            case[1] = reste
                            case[2] = (penalite,commande)
            if(colonne):
                reste = commandes[penalite] - nb_produit_commandes(dict_tableau,penalite) # constant dans la boucle
                for provision in new_dict["provisions"]:
                    if (case == []):
                        case = [cases[(provision,penalite)][0], reste, (provision,penalite)]
                    if(case[0]>=cases[(provision,penalite)][0]):
                        if(case[0] == cases[(provision,penalite)][0]):
                            if(case[1] < reste):
                                case[0] = cases[(provision, penalite)][0]
                                case[1] = reste
                                case[2] = (provision, penalite)
                        else:
                            case[0] = cases[(provision, penalite)][0]
                            case[1] = reste
                            case[2] = (provision,penalite)

        cases[case[2]][1] = min(provisions[case[2][0]]-nb_produit_provisions(dict_tableau,case[2][0]),commandes[case[2][1]]-nb_produit_commandes(dict_tableau,case[2][1]))
        temp = cases[case[2]][1]
        dict_tableau["base"].add(case[2])
        print("Arête choisie : (" + case[2][0] + "," + case[2][1] + ") de coût " + str(case[0]) + " -> on y met " + str(temp))
        matrix(dict_tableau)
        print("")
        supp = []

        if ( commandes[case[2][1]] - nb_produit_commandes(dict_tableau, case[2][1]) + temp == provisions[case[2][0]] - nb_produit_provisions(dict_tableau, case[2][0]) + temp ):
            for commande in new_dict["commandes"]:
                supp.append((case[2][0], commande))
            del new_dict["provisions"][case[2][0]]

            for provision in new_dict["provisions"]:
                supp.append((provision, case[2][1]))
            del new_dict["commandes"][case[2][1]]
        else:
            if (cases[case[2]][1] == commandes[case[2][1]] - nb_produit_commandes(dict_tableau, case[2][1]) + temp):
                for provision in new_dict["provisions"]:
                    supp.append((provision, case[2][1]))
                del new_dict["commandes"][case[2][1]]
            if (cases[case[2]][1] == provisions[case[2][0]] - nb_produit_provisions(dict_tableau, case[2][0]) + temp ):
                for commande in new_dict["commandes"]:
                    supp.append((case[2][0], commande))
                del new_dict["provisions"][case[2][0]]
        """print(supp)"""
        for i in supp:
            del new_dict["cases"][i]
        """print(supp)
        matrix(new_dict)
        print(new_dict)"""
    # Il reste au plus une case : on y met ce qui reste à transporter
    for missing in new_dict["cases"].keys():
        cases[missing][1] = min(provisions[missing[0]]-nb_produit_provisions(dict_tableau,missing[0]),commandes[missing[1]]-nb_produit_commandes(dict_tableau,missing[1]))
        dict_tableau["base"].add(missing)
        print("--- Balas-Hammer : dernière case ---")
        print("Arête restante : (" + missing[0] + "," + missing[1] + ") de coût " + str(cases[missing][0]) + " -> on y met " + str(cases[missing][1]))
        matrix(dict_tableau)
        print("")
    return dict_tableau

def Cout_tot(dict_tableau):
    total = 0
    for value in dict_tableau["cases"].values():
        total += value[0]*value[1]
    return total


def construire_graphe(dict_tableau):
    # Renvoie la liste d'adjacence : graphe["P1"] = ["C1", "C3"], graphe["C1"] = ["P1", "P2"], ...
    graphe = dict()
    for p in dict_tableau["provisions"]:
        graphe[p] = []
    for c in dict_tableau["commandes"]:
        graphe[c] = []
    for (p, c) in dict_tableau["base"]:
        graphe[p].append(c)
        graphe[c].append(p)
    for sommet in graphe:
        graphe[sommet].sort(key=lambda s: (s[0], int(s[1:]))) # ordre fixe : P1, P2, ... / C1, C2, ...
    return graphe


def est_degeneree(dict_tableau):
    # Une proposition non dégénérée est un arbre : elle a exactement n + m - 1 arêtes.
    # Renvoie True si le nombre d'arêtes de la base est différent de n + m - 1.
    nb_aretes = len(dict_tableau["base"])
    nb_attendu = len(dict_tableau["provisions"]) + len(dict_tableau["commandes"]) - 1
    degeneree = (nb_aretes != nb_attendu)
    print("Nombre d'arêtes : " + str(nb_aretes) + " (n + m - 1 = " + str(nb_attendu) + ")")
    if (nb_aretes < nb_attendu):
        print("La proposition est dégénérée : il manque " + str(nb_attendu - nb_aretes) + " arête(s).")
    elif (nb_aretes > nb_attendu):
        print("La proposition est dégénérée : il y a " + str(nb_aretes - nb_attendu) + " arête(s) en trop, donc au moins un cycle.")
    else:
        print("La proposition n'est pas dégénérée.")
    return degeneree


def arete(sommet1, sommet2):
    # Renvoie la case (Pi,Cj) qui relie deux sommets, quel que soit leur ordre
    if (sommet1[0] == "P"):
        return (sommet1, sommet2)
    return (sommet2, sommet1)


def detecter_cycle(dict_tableau):
    # Parcours en largeur du graphe de la proposition.
    # En découvrant les voisins d'un sommet, si on retombe sur un sommet déjà visité
    # qui n'est pas le parent du sommet courant, alors il existe un cycle.
    # Renvoie le cycle sous forme de liste de cases [(Pi,Cj), ...] dans l'ordre du parcours,
    # ou None si la proposition est acyclique.
    graphe = construire_graphe(dict_tableau)
    parent = dict()
    for depart in graphe:
        if (depart in parent):
            continue # sommet déjà atteint par un parcours précédent (graphe non connexe)
        parent[depart] = None
        file = deque([depart])
        while (len(file) > 0):
            sommet = file.popleft()
            for voisin in graphe[sommet]:
                if (voisin not in parent):
                    parent[voisin] = sommet
                    file.append(voisin)
                elif (voisin != parent[sommet]):
                    cycle = reconstruire_cycle(parent, sommet, voisin)
                    afficher_cycle(cycle)
                    return cycle
    print("La proposition est acyclique.")
    return None


def reconstruire_cycle(parent, sommet1, sommet2):
    # sommet1 et sommet2 sont reliés par une arête et ont déjà été visités.
    # On remonte les parents de chacun jusqu'à leur premier ancêtre commun :
    # sommet1 -> ... -> ancêtre commun -> ... -> sommet2 -> sommet1 forme le cycle.
    chemin1 = [sommet1]
    while (parent[chemin1[-1]] is not None):
        chemin1.append(parent[chemin1[-1]])
    chemin2 = [sommet2]
    while (chemin2[-1] not in chemin1):
        chemin2.append(parent[chemin2[-1]])
    ancetre = chemin2[-1]
    sommets = chemin1[:chemin1.index(ancetre) + 1] + chemin2[-2::-1]
    cycle = []
    for k in range(len(sommets)):
        cycle.append(arete(sommets[k], sommets[(k + 1) % len(sommets)]))
    return cycle


def afficher_cycle(cycle):
    # Affiche le cycle sous la forme : (P1,C1) -> (P2,C1) -> (P2,C2) -> (P1,C2)
    print("Cycle détecté : " + " -> ".join("(" + p + "," + c + ")" for (p, c) in cycle))


def maximiser_sur_cycle(dict_tableau, cycle, arete_ajoutee):
    # On fait tourner le cycle pour qu'il commence par l'arête ajoutée.
    # Les cases du cycle sont alors alternativement + et - : (+, -, +, -, ...).
    # delta = plus petite quantité parmi les cases "-".
    # On ajoute delta aux cases "+", on l'enlève aux cases "-",
    # puis on retire de la base les cases "-" qui tombent à 0.
    cases = dict_tableau["cases"]
    debut = cycle.index(arete_ajoutee)
    cycle = cycle[debut:] + cycle[:debut]

    print("Conditions sur le cycle :")
    for k in range(len(cycle)):
        signe = "+" if k % 2 == 0 else "-"
        print("  (" + cycle[k][0] + "," + cycle[k][1] + ") " + signe + "  quantité actuelle : " + str(cases[cycle[k]][1]))
    delta = min(cases[cycle[k]][1] for k in range(1, len(cycle), 2))
    print("delta = " + str(delta))

    for k in range(len(cycle)):
        if (k % 2 == 0):
            cases[cycle[k]][1] += delta
        else:
            cases[cycle[k]][1] -= delta

    supprimees = [cycle[k] for k in range(1, len(cycle), 2) if cases[cycle[k]][1] == 0]
    for cle in supprimees:
        dict_tableau["base"].remove(cle)
    print("Arête(s) supprimée(s) : " + ", ".join("(" + p + "," + c + ")" for (p, c) in supprimees))


def composantes_connexes(dict_tableau):
    # Parcours en largeur répétés : chaque parcours donne un sous-graphe connexe.
    # Renvoie la liste des composantes, chacune étant une liste de sommets.
    graphe = construire_graphe(dict_tableau)
    visites = set()
    composantes = []
    for depart in graphe:
        if (depart in visites):
            continue
        composante = [depart]
        visites.add(depart)
        file = deque([depart])
        while (len(file) > 0):
            sommet = file.popleft()
            for voisin in graphe[sommet]:
                if (voisin not in visites):
                    visites.add(voisin)
                    composante.append(voisin)
                    file.append(voisin)
        composantes.append(composante)
    return composantes


def est_connexe(dict_tableau):
    # Affiche les sous-graphes connexes si la proposition n'est pas connexe
    composantes = composantes_connexes(dict_tableau)
    if (len(composantes) == 1):
        print("La proposition est connexe.")
        return True
    print("La proposition n'est pas connexe. Sous-graphes connexes :")
    for composante in composantes:
        print("  {" + ", ".join(composante) + "}")
    return False


def rendre_connexe(dict_tableau):
    # Tant que la proposition n'est pas connexe, on ajoute à la base (avec une quantité 0)
    # la case de plus petit coût qui relie deux sous-graphes différents.
    # Relier deux sous-graphes différents ne peut pas créer de cycle.
    # Les cases sont triées une seule fois par coût croissant ; on les parcourt dans cet ordre
    # et on ajoute chaque case qui relie deux sous-graphes différents, puis on fusionne ces deux sous-graphes.
    composantes = composantes_connexes(dict_tableau)
    numero = dict()
    for k in range(len(composantes)):
        for sommet in composantes[k]:
            numero[sommet] = k
    nb_composantes = len(composantes)
    candidates = sorted(dict_tableau["cases"], key=lambda cle: dict_tableau["cases"][cle][0])
    for ajout in candidates:
        if (nb_composantes == 1):
            break
        ancien, nouveau = numero[ajout[1]], numero[ajout[0]]
        if (ancien != nouveau):
            dict_tableau["base"].add(ajout)
            print("Arête ajoutée : (" + ajout[0] + "," + ajout[1] + ") de coût " + str(dict_tableau["cases"][ajout][0]))
            for sommet in numero:
                if (numero[sommet] == ancien):
                    numero[sommet] = nouveau
            nb_composantes -= 1

def calculer_potentiels(dict_tableau):
    # Parcours en largeur de l'arbre depuis P1 : chaque arête donne le potentiel du sommet voisin.
    graphe = construire_graphe(dict_tableau)
    cases = dict_tableau["cases"]
    potentiel = {"P1": 0}
    file = deque(["P1"])
    while (len(file) > 0):
        sommet = file.popleft()
        for voisin in graphe[sommet]:
            if (voisin not in potentiel):
                if (sommet[0] == "P"):
                    potentiel[voisin] = potentiel[sommet] - cases[(sommet, voisin)][0] # E(Cj) = E(Pi) - a
                else:
                    potentiel[voisin] = potentiel[sommet] + cases[(voisin, sommet)][0] # E(Pi) = E(Cj) + a
                file.append(voisin)
    print("Potentiels :")
    print("  " + "  ".join("E(" + p + ")=" + str(potentiel[p]) for p in dict_tableau["provisions"]))
    print("  " + "  ".join("E(" + c + ")=" + str(potentiel[c]) for c in dict_tableau["commandes"]))
    return potentiel


def table_couts_potentiels(dict_tableau, potentiel):
    # Coût potentiel de la case (Pi,Cj) = E(Pi) - E(Cj)
    table = dict()
    for (p, c) in dict_tableau["cases"]:
        table[(p, c)] = potentiel[p] - potentiel[c]
    print("Table des coûts potentiels :")
    afficher_tableau(dict_tableau, lambda cle: str(table[cle]))
    return table


def table_couts_marginaux(dict_tableau, table_potentiels):
    # Coût marginal de la case (Pi,Cj) = coût - coût potentiel (vaut 0 sur les cases de la base)
    table = dict()
    for cle, value in dict_tableau["cases"].items():
        table[cle] = value[0] - table_potentiels[cle]
    print("Table des coûts marginaux :")
    afficher_tableau(dict_tableau, lambda cle: str(table[cle]))
    return table


def meilleure_arete_ameliorante(dict_tableau, table_marginaux):
    # Case hors base de coût marginal le plus négatif, ou None si tous les coûts marginaux sont >= 0
    meilleure = None
    for cle, marginal in table_marginaux.items():
        if (cle not in dict_tableau["base"] and marginal < 0):
            if (meilleure is None or marginal < table_marginaux[meilleure]):
                meilleure = cle
    return meilleure


def marche_pied(dict_tableau):
    dict_tableau = deepcopy(dict_tableau) # la proposition initiale reste intacte
    iteration = 0
    while True:
        iteration += 1
        print("")
        print("========== Marche-pied : itération " + str(iteration) + " ==========")
        matrix(dict_tableau)
        print("Coût total : " + str(Cout_tot(dict_tableau)))

        # 1. La proposition doit être un arbre (acyclique et connexe)
        est_degeneree(dict_tableau)
        cycle = detecter_cycle(dict_tableau)
        if (cycle is not None):
            maximiser_sur_cycle(dict_tableau, cycle, cycle[0])
        if (not est_connexe(dict_tableau)):
            rendre_connexe(dict_tableau)

        # 2. Potentiels et tables
        potentiel = calculer_potentiels(dict_tableau)
        potentiels = table_couts_potentiels(dict_tableau, potentiel)
        marginaux = table_couts_marginaux(dict_tableau, potentiels)

        # 3. Arête améliorante
        ajout = meilleure_arete_ameliorante(dict_tableau, marginaux)
        if (ajout is None):
            print("Tous les coûts marginaux sont positifs ou nuls : la proposition est optimale.")
            break
        print("Arête améliorante : (" + ajout[0] + "," + ajout[1] + ") de coût marginal " + str(marginaux[ajout]))
        dict_tableau["base"].add(ajout)
        cycle = detecter_cycle(dict_tableau)
        maximiser_sur_cycle(dict_tableau, cycle, ajout)

    print("")
    print("========== Proposition optimale ==========")
    matrix(dict_tableau)
    print("Coût optimal : " + str(Cout_tot(dict_tableau)))
    return dict_tableau
