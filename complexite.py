import builtins
import json
import os
import random
import time
import matplotlib.pyplot as plt

import tableau
import proposition_initiale
import marche_pied

JSON_PATH = "resultats_complexite.json"
OUT_DIR = "graphiques"


def gen_pb_equilibre(n):
    # On passe par une matrice intermédiaire temp (n x n) pour obtenir
    # des provisions Pi et commandes Cj strictement équilibrées
    temp = []
    for _ in range(n):
        ligne = []
        for _ in range(n):
            ligne.append(random.randint(1, 100))
        temp.append(ligne)

    dict_tableau = {
        "provisions": {},
        "commandes": {},
        "cases": {},
        "base": set()
    }

    for i in range(n):
        dict_tableau["provisions"][f"P{i+1}"] = sum(temp[i])

    for j in range(n):
        tot_col = 0
        for i in range(n):
            tot_col += temp[i][j]
        dict_tableau["commandes"][f"C{j+1}"] = tot_col

    # Tirage des coûts unitaires aléatoires entre 1 et 100 (quantité initiale à 0)
    for i in range(n):
        for j in range(n):
            dict_tableau["cases"][(f"P{i+1}", f"C{j+1}")] = [random.randint(1, 100), 0]

    return dict_tableau


def bench_un_tirage(n):
    pb = gen_pb_equilibre(n)

    # Neutralisation des affichages console pendant le chronométrage
    # pour éviter que les entrées/sorties faussent le temps CPU
    old_print = builtins.print
    old_aff1 = tableau.afficher_tableau
    old_aff2 = marche_pied.afficher_tableau

    builtins.print = lambda *a, **kw: None
    tableau.afficher_tableau = lambda *a, **kw: None
    marche_pied.afficher_tableau = lambda *a, **kw: None

    try:
        # 1. Construction des deux propositions initiales (theta_NO et theta_BH)
        t0 = time.process_time()
        init_no = proposition_initiale.North_Ouest(pb)
        theta_no = time.process_time() - t0

        t0 = time.process_time()
        init_bh = proposition_initiale.Balas_Hammer(pb)
        theta_bh = time.process_time() - t0

        # 2. Résolution par marche-pied avec potentiel depuis chaque proposition (t_NO et t_BH)
        t0 = time.process_time()
        marche_pied.marche_pied(init_no)
        t_no = time.process_time() - t0

        t0 = time.process_time()
        marche_pied.marche_pied(init_bh)
        t_bh = time.process_time() - t0
    finally:
        # Restauration systématique des fonctions d'affichage
        builtins.print = old_print
        tableau.afficher_tableau = old_aff1
        marche_pied.afficher_tableau = old_aff2

    return theta_no, theta_bh, t_no, t_bh


def campagne(tailles, nb_essais=100):
    # Reprise automatique depuis le JSON s'il existe déjà des paliers calculés
    mesures = {}
    if os.path.exists(JSON_PATH):
        with open(JSON_PATH, "r", encoding="utf-8") as f:
            mesures = json.load(f).get("mesures", {})

    for n in sorted(set(tailles)):
        k = str(n)
        if k in mesures and len(mesures[k]["theta_NO"]) == nb_essais:
            print(f"n={n} déjà présent dans {JSON_PATH}, ignoré.")
            continue

        print(f"Calcul pour n={n} :", end="", flush=True)
        t_debut = time.process_time()

        d = {"theta_NO": [], "theta_BH": [], "t_NO": [], "t_BH": [], "tot_NO": [], "tot_BH": []}
        for i in range(nb_essais):
            th_no, th_bh, t_no, t_bh = bench_un_tirage(n)
            d["theta_NO"].append(th_no)
            d["theta_BH"].append(th_bh)
            d["t_NO"].append(t_no)
            d["t_BH"].append(t_bh)
            d["tot_NO"].append(th_no + t_no)
            d["tot_BH"].append(th_bh + t_bh)

            if (i + 1) % 20 == 0:
                print(f" {i+1}/{nb_essais}", end="", flush=True)

        # Sauvegarde incrémentale après chaque valeur de n (utile pour les grandes tailles)
        mesures[k] = d
        payload = {"valeurs_n": sorted(int(x) for x in mesures.keys()), "mesures": mesures}
        with open(JSON_PATH, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2)

        print(f" -> sauvegardé ({round(time.process_time() - t_debut, 2)}s)")


def analyser():
    if not os.path.exists(JSON_PATH):
        print("Aucun fichier de résultats trouvé. Lancez d'abord campagne().")
        return

    with open(JSON_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    os.makedirs(OUT_DIR, exist_ok=True)
    valeurs_n = data["valeurs_n"]
    mesures = data["mesures"]

    infos = [
        ("theta_NO", "theta_NO(n) - Nord-Ouest"),
        ("theta_BH", "theta_BH(n) - Balas-Hammer"),
        ("t_NO", "t_NO(n) - Marche-pied (NO)"),
        ("t_BH", "t_BH(n) - Marche-pied (BH)"),
        ("tot_NO", "(theta_NO + t_NO)(n) - Total NO"),
        ("tot_BH", "(theta_BH + t_BH)(n) - Total BH"),
    ]

    # Extraction de l'enveloppe supérieure (pire des cas sur les 100 tirages)
    pires_cas = {}
    print("\n--- Pire des cas (max sur 100 essais) ---")
    for cle, nom in infos:
        vals_max = []
        for n in valeurs_n:
            vals_max.append(max(mesures[str(n)][cle]))
        pires_cas[cle] = vals_max
        print(nom, ":", [round(x, 5) for x in vals_max])

    # 1. Nuages de points de l'ensemble des tirages
    fig1, ax1 = plt.subplots(2, 3, figsize=(15, 8))
    fig1.suptitle("Nuages de points des temps CPU (100 essais par n)")
    for idx, (cle, nom) in enumerate(infos):
        sub = ax1[idx // 3][idx % 3]
        x_pts, y_pts = [], []
        for n in valeurs_n:
            for val in mesures[str(n)][cle]:
                x_pts.append(n)
                y_pts.append(val)
        sub.scatter(x_pts, y_pts, alpha=0.45, s=14)
        sub.set_title(nom)
        sub.set_xlabel("Taille n")
        sub.set_ylabel("Temps CPU (s)")
        sub.grid(True, linestyle="--", alpha=0.4)

    fig1.tight_layout()
    fig1.savefig(os.path.join(OUT_DIR, "1_nuages_de_points.png"), dpi=200)

    # 2. Courbes d'évolution dans le pire des cas
    fig2, ax2 = plt.subplots(2, 3, figsize=(15, 8))
    fig2.suptitle("Complexité dans le pire des cas (maximum des 100 essais)")
    for idx, (cle, nom) in enumerate(infos):
        sub = ax2[idx // 3][idx % 3]
        sub.plot(valeurs_n, pires_cas[cle], marker="o", linewidth=2, color="red")
        sub.set_title(nom)
        sub.set_xlabel("Taille n")
        sub.set_ylabel("Temps max (s)")
        sub.grid(True, linestyle="--", alpha=0.4)

    fig2.tight_layout()
    fig2.savefig(os.path.join(OUT_DIR, "2_pires_cas.png"), dpi=200)

    # 3. Rapport des temps totaux (Nord-Ouest + marche-pied) / (Balas-Hammer + marche-pied)
    ratios = []
    for i in range(len(valeurs_n)):
        if pires_cas["tot_BH"][i] > 0:
            ratios.append(pires_cas["tot_NO"][i] / pires_cas["tot_BH"][i])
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
    fig3.savefig(os.path.join(OUT_DIR, "3_comparaison_ratio.png"), dpi=200)
    plt.show()


if __name__ == "__main__":
    if not os.path.exists(JSON_PATH):
        campagne([10, 25, 40, 60, 80, 100, 150], nb_essais=100)
    analyser()
