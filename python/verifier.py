"""
verifier.py - Vérifie qu'un placement de caméras est valide.

Il lit la sortie d'un programme (C ou Python) et contrôle la ligne SOLUTION :
  - il y a bien N caméras, une par ligne ;
  - chaque colonne est entre 0 et N - 1 ;
  - deux caméras ne sont jamais sur la même colonne ;
  - deux caméras ne sont jamais sur la même diagonale.

Lancement (la sortie du programme est envoyée au vérificateur avec | ) :
    c/reines minconflits 1000 | python python/verifier.py 1000
    python python/reines.py minconflits 1000 | python python/verifier.py 1000

Affiche VALIDE (code 0) ou INVALIDE <raison> (code 1).
"""

import sys


def est_entier_naturel(texte):
    """True si texte ne contient que des chiffres 0 à 9 (au moins un).
    On n'utilise pas str.isdigit() : il accepte aussi '²' ou '٣',
    que int() refuse ensuite (le programme planterait)."""
    return texte != "" and all(c in "0123456789" for c in texte)


def invalide(raison):
    print("INVALIDE " + raison)
    sys.exit(1)


def main():
    if len(sys.argv) != 2 or not est_entier_naturel(sys.argv[1]) or int(sys.argv[1]) < 1:
        print("ERREUR utilisation : verifier.py <N>  (sortie du programme sur l'entree)", file=sys.stderr)
        sys.exit(1)
    n = int(sys.argv[1])

    # On cherche la ligne SOLUTION dans ce que le programme a affiché.
    colonnes = None
    for ligne in sys.stdin.read().splitlines():
        mots = ligne.split()
        if mots and mots[0] == "AUCUNE_SOLUTION":
            print("AUCUNE_SOLUTION (rien a verifier)")
            sys.exit(0)
        if mots and mots[0] == "SOLUTION":
            colonnes = mots[1:]
    if colonnes is None:
        invalide("pas de ligne SOLUTION")

    # 1. Il faut exactement N caméras.
    if len(colonnes) != n:
        invalide(f"{len(colonnes)} cameras au lieu de {n}")

    # 2. Chaque colonne est un entier entre 0 et N - 1.
    for i in range(n):
        if not est_entier_naturel(colonnes[i]) or int(colonnes[i]) >= n:
            invalide(f"colonne incorrecte sur la ligne {i} : {colonnes[i]}")
    colonnes = [int(c) for c in colonnes]

    # 3. On note les colonnes et diagonales déjà vues dans des ensembles.
    #    Si on retombe sur une valeur déjà vue, deux caméras se brouillent.
    colonnes_vues = set()
    diag1_vues = set()     # ligne + colonne
    diag2_vues = set()     # ligne - colonne
    for ligne in range(n):
        c = colonnes[ligne]
        if c in colonnes_vues:
            invalide(f"deux cameras sur la colonne {c}")
        if ligne + c in diag1_vues or ligne - c in diag2_vues:
            invalide(f"la camera de la ligne {ligne} est sur une diagonale deja occupee")
        colonnes_vues.add(c)
        diag1_vues.add(ligne + c)
        diag2_vues.add(ligne - c)

    print("VALIDE")


main()
