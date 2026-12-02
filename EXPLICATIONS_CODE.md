# Points Clés du Code Python - Explications Détaillées

## 🔍 Structure Globale

### Variables Globales
```python
N = 0                    # Taille du parking (NxN)
colonne_de = []          # colonne_de[ligne] = colonne où est la caméra
noeuds = 0               # Compteur de caméras posées (ou déplacements)
nombre_solutions = 0     # Pour compter TOUS les placements
mode_tout = False        # True si on veut compter toutes les solutions
```

**Pourquoi des variables globales ?**
- Simplicité : évite de passer 5+ paramètres à chaque fonction récursive
- Performance : pas de copie de données à chaque appel

---

## 🎯 ALGORITHME 1 : NAÏF

### Fonction Principale : `placer_naif(ligne)`

```python
def placer_naif(ligne):
    global noeuds, nombre_solutions
    
    # CAS DE BASE : toutes les lignes ont une caméra
    if ligne == N:
        if mode_tout:
            nombre_solutions += 1
            return False  # Continue à chercher
        return True       # Une solution suffit, on arrête
    
    # RÉCURSION : essayer chaque colonne
    for colonne in range(N):
        if not attaquee(ligne, colonne):
            colonne_de[ligne] = colonne  # Poser la caméra
            noeuds += 1
            
            if placer_naif(ligne + 1):   # Récursion sur ligne suivante
                return True
            
            # Si on arrive ici = backtracking (retour en arrière)
    
    return False  # Aucune colonne ne marche
```

**Explication ligne par ligne :**
1. **Ligne 4-8** : Si on a rempli toutes les lignes → solution trouvée !
2. **Ligne 11** : Boucle sur TOUTES les colonnes possibles (0 à N-1)
3. **Ligne 12** : Vérifier si cette position est valide
4. **Ligne 13** : Placer la caméra (backtracking = essai)
5. **Ligne 16** : Récursion : essayer de remplir la ligne suivante
6. **Ligne 17** : Si succès, propager le True vers le haut
7. **Ligne 20** : Si on sort de la boucle = échec sur cette ligne

### Fonction de Vérification : `attaquee(ligne, colonne)`

```python
def attaquee(ligne, colonne):
    # Regarder TOUTES les caméras déjà posées (lignes 0 à ligne-1)
    for l in range(ligne):
        c = colonne_de[l]
        
        # Vérifier 2 conditions d'attaque :
        # 1. Même colonne : c == colonne
        # 2. Même diagonale : abs(c - colonne) == ligne - l
        if c == colonne or abs(c - colonne) == ligne - l:
            return True
    
    return False
```

**Pourquoi `abs(c - colonne) == ligne - l` détecte les diagonales ?**

Exemple visuel :
```
   0 1 2 3
0  . . Q .   Q est en (0, 2)
1  . . . .   
2  Q . . .   Q est en (2, 0)
3  . . . .
```

Pour (0,2) et (2,0) :
- Écart de colonnes = |2 - 0| = 2
- Écart de lignes = |2 - 0| = 2
- Même écart → même diagonale ↙

**Complexité :**
- Vérification : O(N) par appel (boucle sur toutes les lignes précédentes)
- Exploration totale : O(N!) solutions possibles
- **Total : O(N! × N)**

---

## ⚡ ALGORITHME 2 : TABLEAUX

### L'Idée : Remplacer O(N) par O(1)

Au lieu de **boucler** sur toutes les caméras, on utilise **3 tableaux** :

```python
colonne_occupee = [False] * N              # Taille N
diag1_occupee = [False] * (2*N - 1)        # Diagonales ↘
diag2_occupee = [False] * (2*N - 1)        # Diagonales ↙
```

### Indices des Diagonales

**Diagonales ↘ (haut-gauche vers bas-droite) :**
```
   0 1 2 3
0 [0 1 2 3]   ligne + colonne
1 [1 2 3 4]
2 [2 3 4 5]
3 [3 4 5 6]
```
Indice : `ligne + colonne` (valeurs de 0 à 2N-2)

**Diagonales ↙ (haut-droite vers bas-gauche) :**
```
   0  1  2  3
0 [3  2  1  0]   ligne - colonne + N - 1
1 [4  3  2  1]
2 [5  4  3  2]
3 [6  5  4  3]
```
Indice : `ligne - colonne + N - 1` (pour éviter indices négatifs)

### Code Principal

```python
def placer_tableaux(ligne):
    if ligne == N:
        # Même gestion qu'avant
        ...
    
    for colonne in range(N):
        d1 = ligne + colonne
        d2 = ligne - colonne + N - 1
        
        # VÉRIFICATION EN 3 LECTURES (au lieu d'une boucle !)
        if not colonne_occupee[colonne] and \
           not diag1_occupee[d1] and \
           not diag2_occupee[d2]:
            
            # MARQUER comme occupé
            colonne_occupee[colonne] = True
            diag1_occupee[d1] = True
            diag2_occupee[d2] = True
            colonne_de[ligne] = colonne
            noeuds += 1
            
            trouve = placer_tableaux(ligne + 1)
            
            # LIBÉRER (backtracking)
            colonne_occupee[colonne] = False
            diag1_occupee[d1] = False
            diag2_occupee[d2] = False
            
            if trouve:
                return True
    return False
```

**Points cruciaux :**
1. **Marquer AVANT** la récursion
2. **Libérer APRÈS** la récursion (backtracking)
3. **3 opérations** au lieu de N comparaisons

**Complexité :**
- Vérification : O(1) !
- Exploration : O(N!)
- **Total : O(N!)** - beaucoup plus rapide en pratique

---

## 🎲 ALGORITHME 3 : MIN-CONFLITS

### Principe Complètement Différent

Pas de backtracking ! On utilise une **heuristique de réparation**.

### Étape 1 : Compteurs de Conflits

```python
nb_colonne = [0] * N           # Nombre de caméras par colonne
nb_diag1 = [0] * (2*N - 1)     # Nombre de caméras par diag ↘
nb_diag2 = [0] * (2*N - 1)     # Nombre de caméras par diag ↙
```

**Exemple :**
```
   0 1 2 3
0  Q . . .   colonne_de[0] = 0
1  . . Q .   colonne_de[1] = 2
2  . . . Q   colonne_de[2] = 3
3  . Q . .   colonne_de[3] = 1

Compteurs :
nb_colonne = [1, 1, 1, 1]  # Une caméra par colonne (OK)
nb_diag1[1] = 2            # 2 caméras sur diag1=1 (CONFLIT !)
```

### Fonction `conflits(ligne, colonne)`

```python
def conflits(ligne, colonne):
    # Combien de caméras attaqueraient cette case ?
    return (nb_colonne[colonne] + 
            nb_diag1[ligne + colonne] + 
            nb_diag2[ligne - colonne + N - 1])
```

**Important :** On doit avoir **enlevé** la caméra de `ligne` avant d'appeler cette fonction !

### Fonction `en_conflit(ligne)`

```python
def en_conflit(ligne):
    colonne = colonne_de[ligne]
    # Une caméra est en conflit si elle n'est PAS SEULE
    # sur sa colonne ou ses diagonales (compteur > 1)
    return (nb_colonne[colonne] > 1 or
            nb_diag1[ligne + colonne] > 1 or
            nb_diag2[ligne - colonne + N - 1] > 1)
```

### Algorithme Principal

```python
def min_conflits():
    max_deplacements = 20 * N + 100
    
    # Essayer jusqu'à 50 fois
    for essai in range(MAX_ESSAIS):
        
        # 1. RÉINITIALISER les compteurs
        for i in range(N): nb_colonne[i] = 0
        for i in range(2*N-1): nb_diag1[i] = nb_diag2[i] = 0
        
        # 2. PLACEMENT ALÉATOIRE INITIAL
        for ligne in range(N):
            colonne_de[ligne] = hasard(N)
            compter(ligne, colonne_de[ligne], +1)  # Ajouter aux compteurs
        
        # 3. RÉPARATION ITÉRATIVE
        for deplacement in range(max_deplacements):
            
            # Trouver toutes les caméras en conflit
            lignes_en_conflit = []
            for ligne in range(N):
                if en_conflit(ligne):
                    lignes_en_conflit.append(ligne)
            
            # Plus de conflits = GAGNÉ !
            if len(lignes_en_conflit) == 0:
                return True
            
            # Choisir UNE caméra en conflit au hasard
            ligne = lignes_en_conflit[hasard(len(lignes_en_conflit))]
            
            # ENLEVER cette caméra des compteurs
            compter(ligne, colonne_de[ligne], -1)
            
            # Trouver la(les) meilleure(s) colonne(s)
            minimum = float('inf')
            meilleures = []
            for colonne in range(N):
                c = conflits(ligne, colonne)
                if c < minimum:
                    minimum = c
                    meilleures = [colonne]  # Nouveau record
                elif c == minimum:
                    meilleures.append(colonne)  # Égalité
            
            # DÉPLACER vers une des meilleures colonnes (au hasard)
            colonne_de[ligne] = meilleures[hasard(len(meilleures))]
            compter(ligne, colonne_de[ligne], +1)  # Remettre dans compteurs
            noeuds += 1  # Ici noeuds = nombre de déplacements
        
        # Si trop de déplacements → recommencer avec nouveau placement aléatoire
    
    return False  # Échec après 50 essais
```

**Points clés :**
1. **Placement aléatoire** : pas de garantie de solution
2. **Réparation locale** : on déplace vers le "mieux"
3. **Redémarrages multiples** : pour éviter les minimums locaux

**Complexité :**
- Par déplacement : O(N)
- Nombre de déplacements : souvent O(N)
- **Total : O(N²) en moyenne** - très rapide !

---

## 🎲 Générateur de Hasard

### Pourquoi un générateur custom ?

Pour que **C et Python donnent le même résultat** !

```python
etat_hasard = GRAINE  # 42

def hasard(k):
    global etat_hasard
    # Formule LCG (Linear Congruential Generator)
    etat_hasard = (etat_hasard * 1103515245 + 12345) % 2147483648
    
    # On divise par 65536 pour ignorer les bits de poids faible
    # (peu aléatoires avec cette formule)
    return (etat_hasard // 65536) % k
```

**Exemple :**
```python
hasard(10)  # Renvoie 7
hasard(10)  # Renvoie 3
hasard(10)  # Renvoie 2
# Toujours la même séquence avec graine=42
```

---

## 📝 Gestion des Erreurs

```python
def erreur(message):
    print("ERREUR " + message, file=sys.stderr)
    sys.exit(1)

# Validation de N
if valeur < 1:
    erreur("N doit etre superieur ou egal a 1")
if valeur > N_MAX:
    erreur(f"N est trop grand (maximum {N_MAX})")

# Validation de l'algorithme
if algo not in ("naif", "tableaux", "minconflits"):
    erreur("algorithme inconnu : " + algo)
```

---

## 🔧 Détails Techniques

### Limite de Récursion Python

```python
sys.setrecursionlimit(N + 1000)
```
Python limite les appels récursifs à ~1000 par défaut. Pour N=500, on a besoin de 500 appels imbriqués.

### Chronométrage

```python
debut = time.perf_counter()  # Haute précision
# ... algorithme ...
duree_ms = (time.perf_counter() - debut) * 1000
```

### Format de Sortie

```python
# Sur stdout (résultat)
print(f"SOLUTION {' '.join(str(c) for c in colonne_de)}")
print(f"NOEUDS {noeuds}")

# Sur stderr (temps, ne pollue pas stdout)
print(f"TEMPS_MS {duree_ms:.3f}", file=sys.stderr)
```

---

## 💡 Questions Pièges et Réponses

**Q: Pourquoi `global` partout ?**
- **R:** Pour modifier les variables dans les fonctions récursives. Sinon Python crée des copies locales.

**Q: Pourquoi `noeuds` compte des choses différentes ?**
- **R:** Naïf/Tableaux = tentatives de placement, Min-Conflits = déplacements. C'est la "mesure de travail" de chaque algo.

**Q: Min-Conflits peut boucler à l'infini ?**
- **R:** Non ! Limite de `max_deplacements = 20*N+100` par essai, et MAX_ESSAIS=50.

**Q: Que faire si N=2 ?**
- **R:** Aucune solution possible. Les 3 algos retournent `AUCUNE_SOLUTION`.

**Q: Complexité mémoire ?**
- **R:** Les 3 algos : O(N) pour stocker les positions + tableaux auxiliaires.

**Q: Pourquoi pas de `break` dans les boucles ?**
- **R:** On utilise `return True/False` pour propager le succès/échec dans la récursion.
