"""Résolution des n reines par encodage propositionnel et appel à MiniSat."""

import argparse
from collections import defaultdict
from itertools import combinations

from pysat.solvers import Minisat22


def variable(i: int, j: int, n: int) -> int:
    """Identifiant SAT de la case (i, j), avec des indices à partir de zéro."""
    return i * n + j + 1


def au_plus_une(cases: list[int]) -> list[list[int]]:
    """Pour chaque paire, convertir a → ¬b en la clause ¬a ∨ ¬b."""
    return [[-a, -b] for a, b in combinations(cases, 2)]


def construire_cnf(n: int) -> list[list[int]]:
    """Construire une conjonction de clauses. Chaque liste interne est un OU."""
    if n < 1:
        raise ValueError("La taille doit être strictement positive.")

    lignes = [[] for _ in range(n)]
    colonnes = [[] for _ in range(n)]
    descendantes = defaultdict(list)
    ascendantes = defaultdict(list)

    # Chaque case appartient à une ligne, une colonne et deux diagonales.
    for i in range(n):
        for j in range(n):
            x = variable(i, j, n)
            lignes[i].append(x)
            colonnes[j].append(x)
            descendantes[i - j].append(x)
            ascendantes[i + j].append(x)

    # Au moins une reine par ligne. Combiné à l'exclusion des paires
    # sur chaque ligne, cela impose exactement n reines au total.
    clauses = lignes.copy()
    for famille in (lignes, colonnes, descendantes.values(), ascendantes.values()):
        for groupe in famille:
            clauses.extend(au_plus_une(groupe))
    return clauses


def resoudre(n: int) -> list[tuple[int, int]] | None:
    """Renvoyer les coordonnées des reines, ou None si la CNF est insatisfaisable."""
    with Minisat22(bootstrap_with=construire_cnf(n)) as solveur:
        if not solveur.solve():
            return None
        # Un littéral positif représente une case occupée.
        return sorted(divmod(x - 1, n) for x in solveur.get_model() if x > 0)


def dessiner(n: int, reines: list[tuple[int, int]]) -> str:
    """Tracer la grille avec R pour une reine et un point pour une case libre."""
    occupees = set(reines)
    return "\n".join(
        " ".join("R" if (i, j) in occupees else "." for j in range(n))
        for i in range(n)
    )


def demander_taille() -> int:
    """Redemander la taille tant que la saisie est invalide."""
    while True:
        try:
            n = int(input("Entrez le nombre de reines : "))
            if n > 0:
                return n
        except ValueError:
            pass
        print("Saisissez un entier supérieur ou égal à 1.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("n", nargs="?", type=int, help="taille de l’échiquier et nombre de reines")
    n = parser.parse_args().n
    if n is None:
        try:
            n = demander_taille()
        except (EOFError, KeyboardInterrupt):
            print("\nSaisie interrompue.")
            return
    if n < 1:
        parser.error("n doit être un entier strictement positif.")
    solution = resoudre(n)
    if solution is None:
        print(f"Aucune solution pour n = {n} (UNSAT).")
    else:
        print(f"Solution pour n = {n} (SAT)")
        print(dessiner(n, solution))


if __name__ == "__main__":
    main()
