# Données du sujet D

Le sujet D n'a pas de fichier de données : la seule donnée est la taille N du parking, donnée en argument (`./reines naif 8`).

Le hasard n'intervient que dans min-conflits. Il dépend d'une graine fixe (`GRAINE = 42`), écrite en haut de `c/reines.c` et de `python/reines.py`. Les deux langages utilisent la même petite formule de hasard, écrite à la main. Avec la même graine, ils tirent donc exactement les mêmes nombres : les mesures sont reproductibles, et le C et le Python affichent le même placement.

Les cas de mesure (les valeurs de N) sont dans `bench/cas_mesures.txt`.
