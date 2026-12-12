# Projet SM502 : Recherche opérationnelle

Programme Python : lit un tableau de contraintes (`.txt`), construit une proposition de transport initiale (Nord-Ouest ou Balas-Hammer), puis l'optimise par la méthode du marche-pied avec potentiel.

Format d'un tableau de contraintes (`Tableaux_transport/tableau_k.txt`) : dimensions `n` (fournisseurs) et `m` (clients), `n` lignes de coûts unitaires terminées par la provision de chaque fournisseur, puis la ligne des `m` commandes des clients :

```
4 3
30 20 20 450
10 50 20 250
50 40 30 250
30 20 30 450
500 600 300
```

Les fournisseurs sont notés `P1` à `Pn` et les clients `C1` à `Cm`.

## Fichiers et étapes

| Fichier | Étapes du sujet |
|---|---|
| `tableau.py` | 1. Lecture du `.txt` et mise en mémoire — 2. Affichage aligné des tableaux et matrices |
| `proposition_initiale.py` | 3. Proposition initiale Nord-Ouest — 4. Proposition initiale Balas-Hammer — 5. Coût total |
| `marche_pied.py` | 6. Marche-pied avec potentiel : dégénérescence, cycles/connexité (BFS), potentiels, marginaux |
| `complexite.py` | 7. Étude expérimentale de la complexité dans le pire des cas (matrices aléatoires $n \times n$) |
| `main.py` | Menu principal qui enchaîne toutes les étapes |

## Pseudo-code de main.py

```text
Tant que l'utilisateur veut tester un tableau :
    t <- read_file(chemin)                             # étape 1
    matrix_cout(t)                                     # étape 2
    prop <- North_Ouest(t) ou Balas_Hammer(t)          # étapes 3 ou 4
    afficher matrix(prop) et Cout_tot(prop)            # étape 5
    Si l'utilisateur lance la résolution :
        marche_pied(prop)                              # étape 6 :
            Tant que la proposition n'est pas optimale :
                corriger cycles / non-connexité (BFS)
                calculer potentiels et coûts marginaux
                ajouter l'arête améliorante et maximiser sur le cycle
            afficher la proposition optimale et son coût
```

## Prérequis

- Python **3.10 ou plus**
- `matplotlib` (graphiques de `complexite.py`)

## Lancement

```bash
python3 main.py
```