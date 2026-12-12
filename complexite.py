import math
import os
import random
import sys
import time

import function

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
    # Pendant une mesure, les fonctions de function.py ne doivent rien afficher :
    # le temps d'affichage fausserait les mesures. On remplace temporairement print et
    # afficher_tableau dans le module function par des fonctions vides, puis on les remet.
    def __enter__(self):
        function.print = lambda *args, **kwargs: None
        self.afficher_tableau = function.afficher_tableau
        function.afficher_tableau = lambda *args, **kwargs: None

    def __exit__(self, *erreur):
        del function.print
        function.afficher_tableau = self.afficher_tableau
