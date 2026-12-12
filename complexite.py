import builtins
import math
import os
import random
import sys
import time

import tableau
import proposition_initiale
import marche_pied


def generer_probleme_aleatoire(n):
    # Problème n x n de la fiche (3.3.1) :
    #   a_ij tiré entre 1 et 100,
    #   temp_ij tiré entre 1 et 100, puis P_i = somme de la ligne i et C_j = somme de la colonne j
    #   (le problème est donc équilibré).
    temp = [[random.randint(1, 100) for j in range(n)] for i in range(n)]
    dict_tableau = {"provisions": dict(), "commandes": dict(), "cases": dict(), "base": set()}
    for i in range(n):
        dict_tableau["provisions"]["P" + str(i + 1)] = sum(temp[i])
    for j in range(n):
        dict_tableau["commandes"]["C" + str(j + 1)] = sum(temp[i][j] for i in range(n))
    for i in range(n):
        for j in range(n):
            dict_tableau["cases"][("P" + str(i + 1), "C" + str(j + 1))] = [random.randint(1, 100), 0]
    return dict_tableau


class SansAffichage:
    # Neutralise print (dans tous les modules) et afficher_tableau
    # pour ne pas fausser les mesures de temps CPU.
    def __enter__(self):
        self.print_orig = builtins.print
        builtins.print = lambda *args, **kwargs: None

        self.aff_tableau = tableau.afficher_tableau
        self.aff_marche = marche_pied.afficher_tableau
        tableau.afficher_tableau = lambda *args, **kwargs: None
        marche_pied.afficher_tableau = lambda *args, **kwargs: None

    def __exit__(self, *erreur):
        builtins.print = self.print_orig
        tableau.afficher_tableau = self.aff_tableau
        marche_pied.afficher_tableau = self.aff_marche
