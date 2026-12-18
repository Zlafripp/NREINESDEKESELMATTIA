# Résolveur du problème des n reines

Le programme place exactement n reines sur une grille de n × n cases. Il traduit les règles en forme normale conjonctive (CNF), puis demande à MiniSat 2.2, via la bibliothèque Python PySAT, de trouver un modèle.

## Installation et exécution

Utiliser Python 3.10 ou plus récent (tests effectués avec Python 3.12). Ouvrir un terminal dans le dossier du projet et exécuter les commandes suivantes. Sous Windows, remplacer `python` par `py` si nécessaire.

```sh
python -m pip install -r requirements.txt
python reines.py
```

Saisir le nombre de reines puis appuyer sur Entrée. Si la saisie est vide ou invalide, le programme redemande une valeur. Pour fournir directement la taille, utiliser par exemple `python reines.py 8`.

Une lettre R représente une reine et un point représente une case libre. Voici une sortie obtenue pour quatre reines.

```text
Entrez le nombre de reines : 4
Solution pour n = 4 (SAT)
. . R .
R . . .
. . . R
. R . .
```

Le fichier [exemples.txt](exemples.txt) contient les sorties pour n = 1, 2, 3, 4 et 8. Plusieurs grilles peuvent être valides pour la même taille. Pour n = 2 et n = 3, le solveur conclut à l'insatisfaisabilité (UNSAT). Le programme refuse les tailles nulles, négatives ou non entières.

## 1. Modélisation propositionnelle

On numérote les lignes de haut en bas et les colonnes de gauche à droite, de 0 à n − 1. La variable booléenne $x_{i,j}$ est vraie si et seulement si une reine occupe la case $(i,j)$.

Pour un ensemble de cases $G$, on impose que deux cases distinctes ne soient jamais occupées simultanément. Chaque paire non ordonnée est prise une seule fois.

$$
A(G) = \bigwedge_{\{a,b\}\subseteq G,\ a\ne b} (x_a \rightarrow \neg x_b)
$$

L'implication suffit dans un seul sens car elle exclut précisément le cas où les deux variables sont vraies.

| Groupe G | Cases du groupe | Règle |
| --- | --- | --- |
| Ligne | même indice i | au plus une reine |
| Colonne | même indice j | au plus une reine |
| Diagonale descendante ↘ | même différence i − j | au plus une reine |
| Diagonale ascendante ↗ | même somme i + j | au plus une reine |

Pour imposer l'existence de n reines, on exige au moins une reine dans chaque ligne.

$$
E = \bigwedge_{i=0}^{n-1}\left(\bigvee_{j=0}^{n-1}x_{i,j}\right)
$$

Si $\mathcal{G}$ regroupe toutes les lignes, colonnes et diagonales, la formule complète est

$$
F = E \land \bigwedge_{G\in\mathcal{G}} A(G).
$$

**Pourquoi exactement n reines ?** Chaque ligne contient au moins une reine grâce à E et au plus une grâce à A. Il y a donc une reine dans chacune des n lignes. Réciproquement, toute solution de n reines sans attaque occupe nécessairement les n lignes et vérifie F.

## 2. Passage en CNF

Une CNF est une conjonction de clauses. Chaque clause est une disjonction de littéraux. L'élimination de l'implication donne la même clause que la loi de De Morgan appliquée à l'interdiction d'une paire.

$$
(x_a \rightarrow \neg x_b) \equiv (\neg x_a \lor \neg x_b) \equiv \neg(x_a \land x_b)
$$

E est déjà une conjonction de clauses positives. Après substitution, toute la formule est en CNF sans devoir appliquer la distributivité.

Dans [reines.py](reines.py), la fonction `variable` attribue à la case $(i,j)$ l'entier $i n + j + 1$. Un signe négatif code la négation. Pour n = 4, la première ligne doit contenir une reine, ce qui donne la clause `[1, 2, 3, 4]`. Les cases (0, 0) et (1, 1) partagent une diagonale, donc `[-1, -6]` interdit de les occuper ensemble.

La fonction `au_plus_une` génère les clauses binaires. La fonction `construire_cnf` les ajoute aux n clauses d'existence. Pour n = 8, les 64 variables produisent 736 clauses, dont 8 d'existence, 224 de lignes, 224 de colonnes et 280 de diagonales. Le nombre de clauses croît en $O(n^3)$ avec cet encodage par paires.

## 3. Résolution et lecture du modèle

La fonction `resoudre` transmet la CNF à MiniSat. Si aucune affectation ne vérifie toutes les clauses, elle renvoie `None`. Sinon, elle garde les entiers positifs du modèle. Pour chaque entier positif k, `divmod(k - 1, n)` retrouve la ligne et la colonne. Par exemple, pour n = 4, le modèle dont les variables vraies sont 3, 5, 12 et 14 donne la grille ci-dessus.

## Vérification

```sh
python -m unittest -v
```

Les tests de [test_reines.py](test_reines.py) contrôlent notamment les tailles invalides, les cas n = 1 à 3 et les solutions de 4 à 16. Ils vérifient les attaques en comparant directement les coordonnées des reines. Un test énumère tous les modèles pour retrouver les 2 solutions de taille 4 et les 92 de taille 8, rotations et symétries comprises. L'exécution normale s'arrête à la première solution.
