from tableau import deepcopy, matrix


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


def nb_produit_provisions(dict_tableau, P):
    # Quantité déjà envoyée par la provision P (on ne parcourt que la ligne P)
    nb_provisions = 0
    for c in dict_tableau["commandes"]:
        nb_provisions += dict_tableau["cases"][(P, c)][1]
    return nb_provisions


def nb_produit_commandes(dict_tableau, C):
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
