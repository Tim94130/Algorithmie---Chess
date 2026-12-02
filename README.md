# Projet d'algorithmie comparative - Sujet D : placement de caméras (N reines)

Placer N caméras sur un parking de N × N places, sans que deux caméras soient sur la même ligne, la même colonne ou la même diagonale.

- Langages : **C** et **Python**
- Socle : `naif` (fiche E1) et `tableaux` (fiche E2)
- Approfondissement : `minconflits` (fiche E3) et le vérificateur

## Organisation

```
c/          reines.c (les 3 algorithmes), commun.c/.h (kit), vide.c, lanceur_memoire.c, Makefile
python/     reines.py (les 3 algorithmes), verifier.py, vide.py
data/       pas de fichier de données pour le sujet D (voir data/LISEZMOI.md)
tests/      cas_tests.txt (C contre Python), cas_socle.txt (naif contre tableaux)
bench/      cas_mesures.txt, cas_vide.txt
scripts/    comparer.py, mesurer.py (fournis), graphiques.py
results/    mesures CSV et graphiques
docs/       rapport et support d'oral
```

## 1. Installer

Il faut gcc, make et Python 3.11 ou plus récent (+ matplotlib pour les graphiques).

```
sudo apt install gcc make python3 python3-matplotlib      # Linux / WSL
```

Selon le système, la commande Python s'appelle `python3` ou `python`.

## 2. Compiler le C

```
cd c
make
cd ..
```

Sans make : `gcc -std=c11 -O2 -Wall -Wextra -o c/reines c/reines.c c/commun.c`

## 3. Lancer

```
c/reines naif 8                        # un placement
c/reines tableaux 8 tout               # nombre total de placements
c/reines minconflits 1000              # min-conflits
python3 python/reines.py naif 8        # même chose en Python
```

Sortie attendue pour `naif 8` :

```
SOLUTION 0 4 7 5 2 6 1 3
NOEUDS 113
```

Le temps (`TEMPS_MS ...`) est écrit sur la sortie d'erreur.

## 4. Tester

```
# Le C et le Python donnent-ils la même sortie ? (39 cas)
python3 scripts/comparer.py --cmd1 "c/reines" --cmd2 "python3 python/reines.py" --cas tests/cas_tests.txt

# naif et tableaux donnent-ils la même sortie ?
python3 scripts/comparer.py --cmd1 "c/reines naif" --cmd2 "c/reines tableaux" --cas tests/cas_socle.txt
python3 scripts/comparer.py --cmd1 "python3 python/reines.py naif" --cmd2 "python3 python/reines.py tableaux" --cas tests/cas_socle.txt

# Le placement de min-conflits est-il valide ?
c/reines minconflits 1000 | python3 python/verifier.py 1000
python3 python/reines.py minconflits 1000 | python3 python/verifier.py 1000
```

## 5. Mesurer

```
python3 scripts/mesurer.py --cmd "c/reines" --langage C --cas bench/cas_mesures.txt --sortie results/mesures.csv
python3 scripts/mesurer.py --cmd "python3 python/reines.py" --langage Python --cas bench/cas_mesures.txt --sortie results/mesures.csv

# Mémoire de base de chaque langage (programme vide)
python3 scripts/mesurer.py --cmd "c/vide" --langage C --cas bench/cas_vide.txt --sortie results/memoire_base.csv
python3 scripts/mesurer.py --cmd "python3 python/vide.py" --langage Python --cas bench/cas_vide.txt --sortie results/memoire_base.csv

# Graphiques (créés dans results/)
python3 scripts/graphiques.py results/mesures.csv
```

Les mesures Python prennent du temps : certains cas dépassent 60 secondes et sont notés `DEPASSEMENT`. C'est un résultat, à commenter dans le rapport.

## Comment marchent les trois approches

**naif** : on pose une caméra par ligne, de haut en bas, en essayant les colonnes de 0 à N − 1. Pour savoir si une case est libre, on regarde **toutes** les caméras déjà posées (même colonne ? même diagonale ?). Si aucune colonne ne marche, on revient à la ligne d'avant (retour en arrière).

**tableaux** : exactement le même parcours, donc le même nombre de nœuds. Mais trois tableaux de cases vrai/faux disent tout de suite si la colonne et les deux diagonales sont prises. Une case est libre en 3 lectures, au lieu d'une boucle. Les cases d'une même diagonale ont la même valeur de `ligne + colonne` (diag1) ou de `ligne − colonne` (diag2, on ajoute N − 1 pour ne pas avoir d'indice négatif).

**minconflits** : on pose une caméra par ligne **au hasard**, puis on répare. À chaque étape, on prend au hasard une caméra en conflit et on la déplace vers la colonne qui a le moins de conflits (au hasard en cas d'égalité). Des compteurs par colonne et par diagonale donnent le nombre de conflits d'une case en 3 lectures. Après 20 × N + 100 déplacements sans succès, on recommence au hasard. Après 50 essais, on abandonne (`AUCUNE_SOLUTION`, c'est le cas pour N = 2 et 3). Ici, NOEUDS compte les déplacements.

**Le hasard** : le C et le Python n'ont pas le même générateur de hasard. On a donc écrit la même petite formule dans les deux langages : `etat = (etat × 1103515245 + 12345) mod 2^31`, avec la graine 42. On garde seulement les chiffres du haut (`etat / 65536`), car les derniers chiffres de cette formule sont peu aléatoires. Résultat : le C et le Python affichent le même placement. Le vérificateur reste utile pour prouver que le placement est valide.

## Choix de robustesse

- N doit être un entier ≥ 1 ; au-delà de 20 000, le programme refuse (`ERREUR N est trop grand`), pour ne jamais manquer de mémoire ni de pile de récursion ;
- toute entrée invalide affiche `ERREUR ...` sur stderr et quitte avec le code 1, sans rien écrire sur stdout.

## Machine de mesure

À compléter : processeur, mémoire, système, `gcc --version`, `python3 --version`.

## Commandes utiles pour le projet

### Tester les algorithmes

```powershell
# Se placer dans le dossier
cd "c:\Users\aymen\Downloads\OneDrive_1_02-12-2026\Solution\Algorithmie---Chess-main"

# Tester un algorithme avec Python
python python/reines.py naif 8
python python/reines.py tableaux 8
python python/reines.py minconflits 100

# Compter tous les placements possibles
python python/reines.py naif 8 tout
python python/reines.py tableaux 8 tout

# Vérifier qu'une solution est valide
python python/reines.py minconflits 100 | python python/verifier.py 100
```

### Comparer les algorithmes

```powershell
# Comparer naif et tableaux (doivent donner les mêmes résultats)
python scripts/comparer.py --cmd1 "python python/reines.py naif" --cmd2 "python python/reines.py tableaux" --cas tests/cas_socle.txt

# Comparer tous les cas de test
python scripts/comparer.py --cmd1 "python python/reines.py" --cmd2 "python python/reines.py" --cas tests/cas_tests.txt
```

### Mesurer les performances

```powershell
# Installer matplotlib pour les graphiques (si nécessaire)
pip install matplotlib

# Mesurer les performances avec un fichier de cas rapide
python scripts/mesurer.py --cmd "python python/reines.py" --langage Python --cas bench/cas_demo.txt --sortie results/mesures_demo.csv

# Mesurer avec tous les cas (long, certains dépassent 60 secondes)
python scripts/mesurer.py --cmd "python python/reines.py" --langage Python --cas bench/cas_mesures.txt --sortie results/mesures.csv

# Générer les graphiques à partir des mesures
python scripts/graphiques.py results/mesures_demo.csv
```

### Résultats

Les fichiers générés se trouvent dans le dossier `results/` :
- `mesures_demo.csv` ou `mesures.csv` : données de performance
- `temps_placement.png` : graphique pour chercher UN placement
- `temps_tout.png` : graphique pour compter TOUS les placements

## Contributeurs

- Aymen Kerrouche
- Aymen Atif
