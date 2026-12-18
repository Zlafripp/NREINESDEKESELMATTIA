"""Contrôles de l'encodage, du modèle et de l'affichage."""

import subprocess
import sys
import unittest
from pathlib import Path
from itertools import combinations

from pysat.solvers import Minisat22

from reines import au_plus_une, construire_cnf, dessiner, resoudre


class TestReines(unittest.TestCase):
    def lancer(self, *arguments, saisie=""):
        script = Path(__file__).with_name("reines.py")
        return subprocess.run([sys.executable, str(script), *arguments],
                              input=saisie, capture_output=True, text=True, check=True).stdout

    def test_saisie_interactive(self):
        sortie = self.lancer(saisie="\nabc\n-1\n0\n4\n")
        self.assertEqual(sortie.count("Entrez le nombre de reines"), 5)
        self.assertIn("Solution pour n = 4 (SAT)", sortie)

    def test_saisie_impossible(self):
        self.assertIn("UNSAT", self.lancer(saisie="3\n"))

    def test_argument_direct(self):
        self.assertTrue(self.lancer("8").startswith("Solution pour n = 8 (SAT)"))

    def test_paires(self):
        self.assertEqual(au_plus_une([1, 2, 3]), [[-1, -2], [-1, -3], [-2, -3]])

    def test_taille_cnf(self):
        self.assertEqual(len(construire_cnf(4)), 80)
        self.assertEqual(len(construire_cnf(8)), 736)

    def test_tailles_invalides(self):
        for n in (-1, 0):
            with self.assertRaises(ValueError):
                resoudre(n)

    def test_une_case(self):
        self.assertEqual(resoudre(1), [(0, 0)])

    def test_impossibles(self):
        for n in (2, 3):
            self.assertIsNone(resoudre(n))

    def test_solutions(self):
        # Vérifier géométriquement les attaques sans réutiliser l'encodage.
        for n in range(4, 17):
            with self.subTest(n=n):
                reines = resoudre(n)
                self.assertIsNotNone(reines)
                self.assertEqual(len(reines), n)
                for i, j in reines:
                    self.assertTrue(0 <= i < n and 0 <= j < n)
                for (i, j), (k, l) in combinations(reines, 2):
                    self.assertNotEqual(i, k)
                    self.assertNotEqual(j, l)
                    self.assertNotEqual(abs(i - k), abs(j - l))

    def test_nombre_de_solutions(self):
        # Aucune variable auxiliaire, donc un modèle correspond à une grille.
        for n, attendu in [(4, 2), (8, 92)]:
            with Minisat22(bootstrap_with=construire_cnf(n)) as solveur:
                self.assertEqual(sum(1 for _ in solveur.enum_models()), attendu)

    def test_affichage(self):
        self.assertEqual(dessiner(4, [(0, 1), (1, 3), (2, 0), (3, 2)]),
                         ". R . .\n. . . R\nR . . .\n. . R .")


if __name__ == "__main__":
    unittest.main()
