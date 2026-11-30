"""
graphiques.py - Trace les graphiques à partir du fichier CSV de mesurer.py.

Crée deux images dans le dossier results/ :
  - temps_placement.png : temps pour trouver UN placement, selon N ;
  - temps_tout.png      : temps pour compter TOUS les placements, selon N.

Une courbe par couple (langage, algorithme). L'axe du temps est en
échelle logarithmique : chaque graduation vaut 10 fois la précédente.
Les cas DEPASSEMENT n'ont pas de point.

Lancement (depuis le dossier principal) :
    python scripts/graphiques.py results/mesures.csv

Il faut la bibliothèque matplotlib :  pip install matplotlib
"""

import csv
import sys

import matplotlib
matplotlib.use("Agg")      # pas de fenêtre : on enregistre directement l'image
import matplotlib.pyplot as plt


def main():
    if len(sys.argv) != 2:
        print("utilisation : graphiques.py <fichier_csv>")
        sys.exit(1)

    # courbes[mode][(langage, algorithme)] = liste de (N, temps en ms)
    courbes = {"placement": {}, "tout": {}}

    with open(sys.argv[1], encoding="utf-8") as fichier:
        for ligne in csv.DictReader(fichier):
            if ligne["statut"] != "OK" or ligne["mesure"] != "TEMPS_MS":
                continue
            mots = ligne["cas"].split()          # ex. ["naif", "8", "tout"]
            algo = mots[0]
            n = int(mots[1])
            mode = "tout" if len(mots) == 3 else "placement"
            cle = (ligne["langage"], algo)
            courbes[mode].setdefault(cle, []).append((n, float(ligne["mediane_ms"])))

    for mode, titre in (("placement", "Trouver un placement"), ("tout", "Compter tous les placements")):
        if not courbes[mode]:
            continue
        plt.figure(figsize=(8, 5))
        for (langage, algo), points in sorted(courbes[mode].items()):
            points.sort()
            plt.plot([p[0] for p in points], [p[1] for p in points], marker="o", label=f"{algo} ({langage})")
        plt.yscale("log")
        if mode == "placement":
            plt.xscale("log")    # N va de 8 à 10 000
        plt.xlabel("N (taille du parking)")
        plt.ylabel("temps médian (ms, échelle log)")
        plt.title(titre)
        plt.grid(True, which="both", alpha=0.3)
        plt.legend()
        nom = f"results/temps_{mode}.png"
        plt.savefig(nom, dpi=120, bbox_inches="tight")
        print("Graphique enregistré :", nom)


main()
