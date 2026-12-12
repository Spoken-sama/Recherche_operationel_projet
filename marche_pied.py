from collections import deque
from tableau import deepcopy, afficher_tableau, matrix
from proposition_initiale import Cout_tot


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
