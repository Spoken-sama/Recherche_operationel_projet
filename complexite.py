import builtins
import json
import os
import random
import time

import matplotlib.pyplot as plt

import tableau
import proposition_initiale
import marche_pied

FICHIER_RESULTATS = "resultats_complexite.json"
DOSSIER_GRAPHIQUES = "graphiques"
DERNIERS_RESULTATS = None


def generer_probleme_aleatoire(n):
    # Matrice temp n x n tirée entre 1 et 100 pour construire Pi et Cj (problème équilibré)
    temp = []
    for i in range(n):
        ligne = []
        for j in range(n):
            ligne.append(random.randint(1, 100))
        temp.append(ligne)

    dict_tableau = {"provisions": {}, "commandes": {}, "cases": {}, "base": set()}

    for i in range(n):
        dict_tableau["provisions"]["P" + str(i + 1)] = sum(temp[i])

    for j in range(n):
        somme_colonne = 0
        for i in range(n):
            somme_colonne += temp[i][j]
        dict_tableau["commandes"]["C" + str(j + 1)] = somme_colonne

    for i in range(n):
        for j in range(n):
            dict_tableau["cases"][("P" + str(i + 1), "C" + str(j + 1))] = [random.randint(1, 100), 0]

    return dict_tableau


class SansAffichage:
    # Coupe temporairement print et afficher_tableau pendant le chronométrage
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


def mesurer_un_probleme(n):
    pb = generer_probleme_aleatoire(n)

    with SansAffichage():
        # 1. Temps Nord-Ouest : theta_NO(n)
        debut = time.process_time()
        prop_no = proposition_initiale.North_Ouest(pb)
        theta_no = time.process_time() - debut

        # 2. Temps Balas-Hammer : theta_BH(n)
        debut = time.process_time()
        prop_bh = proposition_initiale.Balas_Hammer(pb)
        theta_bh = time.process_time() - debut

        # 3. Temps marche-pied après Nord-Ouest : t_NO(n)
        debut = time.process_time()
        marche_pied.marche_pied(prop_no)
        t_no = time.process_time() - debut

        # 4. Temps marche-pied après Balas-Hammer : t_BH(n)
        debut = time.process_time()
        marche_pied.marche_pied(prop_bh)
        t_bh = time.process_time() - debut

    return theta_no, theta_bh, t_no, t_bh


def campagne(valeurs_n, nb_mesures=100):
    global DERNIERS_RESULTATS
    valeurs_n = sorted(set(valeurs_n))

    # Charge les mesures déjà sauvegardées s'il y en a
    if os.path.exists(FICHIER_RESULTATS):
        with open(FICHIER_RESULTATS, "r", encoding="utf-8") as f:
            ancien = json.load(f)
        mesures = ancien.get("mesures", {})
    else:
        mesures = {}

    print("Lancement des mesures (" + str(nb_mesures) + " essais par taille n)...")
    for n in valeurs_n:
        if str(n) in mesures and len(mesures[str(n)]["theta_NO"]) == nb_mesures:
            print("  Taille n = " + str(n) + " : déjà calculée (ignorée)")
            continue

        print("  Taille n = " + str(n) + " :", end="", flush=True)
        debut_n = time.process_time()

        liste_theta_no = []
        liste_theta_bh = []
        liste_t_no = []
        liste_t_bh = []
        liste_tot_no = []
        liste_tot_bh = []

        for essai in range(nb_mesures):
            theta_no, theta_bh, t_no, t_bh = mesurer_un_probleme(n)
            liste_theta_no.append(theta_no)
            liste_theta_bh.append(theta_bh)
            liste_t_no.append(t_no)
            liste_t_bh.append(t_bh)
            liste_tot_no.append(theta_no + t_no)
            liste_tot_bh.append(theta_bh + t_bh)

            if (essai + 1) % 20 == 0:
                print(" " + str(essai + 1) + "/" + str(nb_mesures), end="", flush=True)

        mesures[str(n)] = {
            "theta_NO": liste_theta_no,
            "theta_BH": liste_theta_bh,
            "t_NO": liste_t_no,
            "t_BH": liste_t_bh,
            "tot_NO": liste_tot_no,
            "tot_BH": liste_tot_bh,
        }

        # Sauvegarde immédiate après chaque taille n
        toutes_les_tailles = sorted(int(k) for k in mesures.keys())
        DERNIERS_RESULTATS = {"valeurs_n": toutes_les_tailles, "mesures": mesures}
        with open(FICHIER_RESULTATS, "w", encoding="utf-8") as f:
            json.dump(DERNIERS_RESULTATS, f, indent=2)

        duree = round(time.process_time() - debut_n, 2)
        print(" -> sauvegardé (" + str(duree) + " s)")

    toutes_les_tailles = sorted(int(k) for k in mesures.keys())
    DERNIERS_RESULTATS = {"valeurs_n": toutes_les_tailles, "mesures": mesures}
    return DERNIERS_RESULTATS


def analyser(resultats=None):
    if resultats is None:
        if DERNIERS_RESULTATS is not None:
            resultats = DERNIERS_RESULTATS
        elif os.path.exists(FICHIER_RESULTATS):
            with open(FICHIER_RESULTATS, "r", encoding="utf-8") as f:
                resultats = json.load(f)
        else:
            print("Aucun résultat trouvé. Lancez d'abord campagne().")
            return

    os.makedirs(DOSSIER_GRAPHIQUES, exist_ok=True)
    valeurs_n = resultats["valeurs_n"]
    mesures = resultats["mesures"]

    series = [
        ("theta_NO", "theta_NO(n) - Nord-Ouest"),
        ("theta_BH", "theta_BH(n) - Balas-Hammer"),
        ("t_NO", "t_NO(n) - Marche-pied (NO)"),
        ("t_BH", "t_BH(n) - Marche-pied (BH)"),
        ("tot_NO", "(theta_NO + t_NO)(n) - Total NO"),
        ("tot_BH", "(theta_BH + t_BH)(n) - Total BH"),
    ]

    # Calcul des valeurs maximales (enveloppe supérieure) pour chaque série et chaque n
    pires_cas = {}
    print("\n========== Valeurs maximales (pire des cas) ==========")
    for cle, titre in series:
        liste_max = []
        for n in valeurs_n:
            temps_n = mesures[str(n)][cle]
            liste_max.append(max(temps_n))
        pires_cas[cle] = liste_max
        print(titre + " : " + str([round(v, 5) for v in liste_max]))

    # 1. Nuages de points (section 3.3.3)
    fig1, axes1 = plt.subplots(2, 3, figsize=(15, 8))
    fig1.suptitle("Nuages de points des temps CPU (100 essais par n)")
    for idx in range(len(series)):
        cle, titre = series[idx]
        ax = axes1[idx // 3][idx % 3]

        xs = []
        ys = []
        for n in valeurs_n:
            for temps in mesures[str(n)][cle]:
                xs.append(n)
                ys.append(temps)

        ax.scatter(xs, ys, alpha=0.45, s=14)
        ax.set_title(titre)
        ax.set_xlabel("Taille n")
        ax.set_ylabel("Temps CPU (s)")
        ax.grid(True, linestyle="--", alpha=0.4)

    fig1.tight_layout()
    fig1.savefig(os.path.join(DOSSIER_GRAPHIQUES, "1_nuages_de_points.png"), dpi=200)

    # 2. Courbes du pire des cas (section 3.3.4)
    fig2, axes2 = plt.subplots(2, 3, figsize=(15, 8))
    fig2.suptitle("Complexité dans le pire des cas (maximum des 100 essais)")
    for idx in range(len(series)):
        cle, titre = series[idx]
        ax = axes2[idx // 3][idx % 3]

        ax.plot(valeurs_n, pires_cas[cle], marker="o", linewidth=2, color="red")
        ax.set_title(titre)
        ax.set_xlabel("Taille n")
        ax.set_ylabel("Temps max (s)")
        ax.grid(True, linestyle="--", alpha=0.4)

    fig2.tight_layout()
    fig2.savefig(os.path.join(DOSSIER_GRAPHIQUES, "2_pires_cas.png"), dpi=200)

    # 3. Ratio (t_NO + theta_NO) / (t_BH + theta_BH) (section 3.3.5)
    ratios = []
    for i in range(len(valeurs_n)):
        tot_no = pires_cas["tot_NO"][i]
        tot_bh = pires_cas["tot_BH"][i]
        if tot_bh > 0:
            ratios.append(tot_no / tot_bh)
        else:
            ratios.append(0.0)

    fig3, ax3 = plt.subplots(figsize=(8, 5))
    ax3.plot(valeurs_n, ratios, marker="s", linewidth=2, color="green")
    ax3.axhline(1.0, color="black", linestyle="--", linewidth=1)
    ax3.set_title("Rapport (t_NO + theta_NO) / (t_BH + theta_BH) dans le pire des cas")
    ax3.set_xlabel("Taille n")
    ax3.set_ylabel("Ratio NO / BH")
    ax3.grid(True, linestyle="--", alpha=0.4)

    fig3.tight_layout()
    fig3.savefig(os.path.join(DOSSIER_GRAPHIQUES, "3_comparaison_ratio.png"), dpi=200)

    print("\nGraphiques sauvegardés dans le dossier '" + DOSSIER_GRAPHIQUES + "/'.")
    plt.show()


if __name__ == "__main__":
    # Décommenter campagnes() pour générer le JSON
    if not os.path.exists(FICHIER_RESULTATS):
        campagne([10, 25, 40, 60, 80, 100, 150], nb_mesures=100)
    analyser()
