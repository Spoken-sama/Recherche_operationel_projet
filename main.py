# Programme principal : menu de résolution des problèmes de transport.
# Les anciens tests de ce fichier ont été déplacés dans test.py.
from tableau import read_file, matrix_cout, matrix
from proposition_initiale import North_Ouest, Balas_Hammer, Cout_tot
from marche_pied import est_degeneree, detecter_cycle, marche_pied
import complexite

tableau = None
proposition = None # dernière proposition calculée (Nord-Ouest ou Balas-Hammer)
numero = 0
choix = -1

while (choix != 0):
    print("")
    print("===== Menu =====")
    if (tableau is not None):
        print("Problème chargé : " + str(numero))
    if (proposition is not None):
        print("Proposition actuelle : " + nom_proposition)
    print("1. Choisir un problème (1-24)")
    print("2. Afficher la matrice des coûts")
    print("3. Proposition initiale Nord-Ouest")
    print("4. Proposition initiale Balas-Hammer")
    print("5. Comparer Nord-Ouest et Balas-Hammer")
    print("6. Tester si la proposition est dégénérée")
    print("7. Détecter un cycle dans la proposition")
    print("8. Marche-pied avec potentiel")
    print("9. Étude de la complexité (problèmes aléatoires)")
    print("0. Quitter")
    saisie = input("Votre choix : ").strip()
    choix = int(saisie) if saisie.isdigit() else -1
    print("")

    if (choix in (2, 3, 4, 5) and tableau is None):
        print("Choisissez d'abord un problème (choix 1).")
        continue
    if (choix in (6, 7, 8) and proposition is None):
        print("Calculez d'abord une proposition initiale (choix 3 ou 4).")
        continue

    match choix:
        case 1:
            saisie = input("Numéro du problème (1-24) : ").strip()
            if (saisie.isdigit() and 1 <= int(saisie) <= 24):
                numero = int(saisie)
                tableau = read_file("tableau_" + str(numero) + ".txt")
                proposition = None # nouvelle proposition à calculer pour ce problème
                print("")
                print("Problème " + str(numero) + " - matrice des coûts :")
                matrix_cout(tableau)
            else:
                print("Numéro invalide.")
        case 2:
            print("Problème " + str(numero) + " - matrice des coûts :")
            matrix_cout(tableau)
        case 3:
            proposition = North_Ouest(tableau)
            nom_proposition = "Nord-Ouest"
            print("Proposition Nord-Ouest :")
            matrix(proposition)
            print("Coût total : " + str(Cout_tot(proposition)))
        case 4:
            proposition = Balas_Hammer(tableau)
            nom_proposition = "Balas-Hammer"
            print("Proposition Balas-Hammer :")
            matrix(proposition)
            print("Coût total : " + str(Cout_tot(proposition)))
        case 5:
            print("Coût Nord-Ouest   : " + str(Cout_tot(North_Ouest(tableau))))
            print("Coût Balas-Hammer : " + str(Cout_tot(Balas_Hammer(tableau))))
        case 6:
            print("Proposition " + nom_proposition + " :")
            matrix(proposition)
            est_degeneree(proposition)
        case 7:
            print("Proposition " + nom_proposition + " :")
            matrix(proposition)
            detecter_cycle(proposition)
        case 8:
            marche_pied(proposition)
        case 9:
            saisie = input("Valeurs de n séparées par des espaces (ex : 10 40 100) : ").split()
            nb = input("Nombre de mesures par valeur de n (100 par défaut) : ").strip()
            if (saisie != [] and all(v.isdigit() and int(v) > 0 for v in saisie) and (nb == "" or nb.isdigit())):
                complexite.campagne([int(v) for v in saisie], int(nb) if nb != "" else 100)
                complexite.analyser()
            else:
                print("Saisie invalide.")
        case 0:
            print("Au revoir.")
        case _:
            print("Choix invalide.")
