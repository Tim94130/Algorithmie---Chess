# Résumé du Projet N-Reines (Placement de Caméras)

## 🎯 Objectif du Projet

Placer **N caméras** sur un parking de **N × N places** en respectant 3 contraintes :
1. **Une caméra par ligne**
2. **Jamais deux caméras sur la même colonne**
3. **Jamais deux caméras sur la même diagonale**

## 📊 Les 3 Algorithmes Implémentés

### 1. **Naïf** (Backtracking simple)
**Principe :**
- On pose les caméras ligne par ligne (de haut en bas)
- Pour chaque ligne, on essaie toutes les colonnes (0 à N-1)
- Pour vérifier si une position est valide, **on parcourt TOUTES les caméras déjà posées**
- Si aucune colonne ne marche → retour en arrière (backtracking)

**Code clé :**
```python
def attaquee(ligne, colonne):
    # On regarde TOUTES les caméras déjà posées
    for l in range(ligne):
        c = colonne_de[l]
        # Même colonne OU même diagonale ?
        if c == colonne or abs(c - colonne) == ligne - l:
            return True
    return False
```

**Complexité :** O(N!) - Très lent pour N > 20

---

### 2. **Tableaux** (Backtracking optimisé)
**Principe :**
- **Même exploration** que Naïf (même nombre de nœuds)
- Mais utilise **3 tableaux booléens** pour savoir instantanément si une position est libre :
  - `colonne_occupee[colonne]` → cette colonne est prise ?
  - `diag1_occupee[ligne + colonne]` → diagonale ↘ occupée ?
  - `diag2_occupee[ligne - colonne + N - 1]` → diagonale ↙ occupée ?

**Code clé :**
```python
def placer_tableaux(ligne):
    for colonne in range(N):
        d1 = ligne + colonne
        d2 = ligne - colonne + N - 1
        
        # 3 lectures au lieu d'une boucle !
        if not colonne_occupee[colonne] and \
           not diag1_occupee[d1] and \
           not diag2_occupee[d2]:
            # Poser la caméra
            colonne_occupee[colonne] = True
            diag1_occupee[d1] = True
            diag2_occupee[d2] = True
            # ...récursion...
```

**Astuce mathématique :**
- Cases sur la même diagonale ↘ : même valeur de `ligne + colonne`
- Cases sur la même diagonale ↙ : même valeur de `ligne - colonne`

**Complexité :** O(N!) mais **10x plus rapide** que Naïf

---

### 3. **Min-Conflits** (Réparation heuristique)
**Principe :**
- **Pas de backtracking** ! On utilise une approche complètement différente
- **Étape 1 :** Poser N caméras au HASARD (une par ligne)
- **Étape 2 :** Réparer les conflits petit à petit :
  1. Trouver une caméra en conflit
  2. La déplacer vers la colonne qui a **le moins de conflits**
  3. Répéter jusqu'à avoir 0 conflit
- Si on est bloqué après 20×N+100 déplacements → recommencer avec un nouveau placement aléatoire
- Après 50 essais → abandonner

**Code clé :**
```python
def min_conflits():
    for essai in range(MAX_ESSAIS):
        # 1. Placement aléatoire initial
        for ligne in range(N):
            colonne_de[ligne] = hasard(N)
        
        # 2. Réparation
        while True:
            # Trouver les caméras en conflit
            lignes_en_conflit = [l for l in range(N) if en_conflit(l)]
            
            if len(lignes_en_conflit) == 0:
                return True  # Gagné !
            
            # Choisir une ligne en conflit au hasard
            ligne = lignes_en_conflit[hasard(len(lignes_en_conflit))]
            
            # Trouver la meilleure colonne (minimum de conflits)
            meilleures = []
            minimum = float('inf')
            for colonne in range(N):
                c = conflits(ligne, colonne)
                if c < minimum:
                    minimum = c
                    meilleures = [colonne]
                elif c == minimum:
                    meilleures.append(colonne)
            
            # Déplacer la caméra
            colonne_de[ligne] = meilleures[hasard(len(meilleures))]
```

**Complexité :** O(N) en moyenne - **Extrêmement rapide**, même pour N=10000 !

---

## 📈 Résultats de Performance (Python)

### Chercher UN placement

| N | Naïf | Tableaux | Min-Conflits |
|---|------|----------|--------------|
| 8 | 0.34 ms | 0.12 ms | 0.15 ms |
| 12 | 1.9 ms | 0.46 ms | 1.6 ms |
| 16 | 128 ms | 19.8 ms | 0.37 ms |
| 20 | **3209 ms** | 482 ms | 0.89 ms |
| 100 | ❌ | ❌ | **8.5 ms** |
| 1000 | ❌ | ❌ | **318 ms** |

### Compter TOUS les placements

| N | Naïf | Tableaux | Min-Conflits |
|---|------|----------|--------------|
| 4 | 0.03 ms | 0.03 ms | ❌ |
| 8 | 7.4 ms | 2.2 ms | ❌ |
| 10 | 191 ms | 47 ms | ❌ |
| 12 | **6303 ms** | **1269 ms** | ❌ |

**Observations :**
- **Tableaux** est ~3x plus rapide que **Naïf**
- **Min-Conflits** domine pour les grands N (N > 20)
- **Min-Conflits** ne peut pas compter tous les placements (heuristique)

---

## 🔧 Points Techniques Importants

### 1. Générateur de Hasard Personnalisé
Pour que C et Python donnent le **même résultat**, on a implémenté notre propre générateur :
```python
def hasard(k):
    global etat_hasard
    etat_hasard = (etat_hasard * 1103515245 + 12345) % 2147483648
    return (etat_hasard // 65536) % k  # On ignore les bits faibles
```
- Graine fixe : 42
- Formule classique (Linear Congruential Generator)

### 2. Limite de Récursion Python
Python limite la profondeur d'appels récursifs (1000 par défaut). Pour N grand :
```python
sys.setrecursionlimit(N + 1000)
```

### 3. Validation des Entrées
Le programme est robuste :
- N doit être entre 1 et 20 000
- Toute erreur affiche `ERREUR ...` et quitte avec le code 1

---

## 🎓 Ce qu'on a Appris

1. **Backtracking** : technique classique d'exploration exhaustive
2. **Optimisation** : un simple changement de structure de données (tableaux booléens) → gain de 10x
3. **Heuristiques** : parfois mieux de "réparer" que de "construire parfaitement"
4. **Trade-offs** : Min-Conflits est ultra-rapide mais ne trouve pas TOUTES les solutions

---

## 📁 Structure du Projet

```
python/
  ├── reines.py          # Les 3 algorithmes
  └── verifier.py        # Vérifie qu'une solution est valide
bench/
  ├── cas_demo.txt       # Cas de test rapides
  └── cas_mesures.txt    # Tous les cas (certains longs)
scripts/
  ├── comparer.py        # Compare 2 implémentations
  ├── mesurer.py         # Mesure temps et mémoire
  └── graphiques.py      # Génère les graphiques
results/
  ├── mesures_demo.csv   # Données de performance
  ├── temps_placement.png  # Graphique UN placement
  └── temps_tout.png       # Graphique TOUS placements
```

---

## 💡 Questions Fréquentes du Prof

**Q: Pourquoi Tableaux est plus rapide que Naïf s'ils explorent le même espace ?**
- **R:** Même nombre de nœuds, mais vérification O(1) vs O(N) par nœud

**Q: Min-Conflits peut-il échouer ?**
- **R:** Oui ! Pour N=2 et N=3, il retourne `AUCUNE_SOLUTION` (pas de solution possible)

**Q: Quelle est la complexité spatiale ?**
- **R:** Naïf: O(N), Tableaux: O(N), Min-Conflits: O(N)

**Q: Pourquoi ne pas toujours utiliser Min-Conflits ?**
- **R:** Ne trouve qu'UNE solution, pas toutes. Ne garantit pas l'optimalité.

**Q: Comment comptez-vous les "nœuds" ?**
- **R:** Naïf/Tableaux = nombre de caméras posées, Min-Conflits = nombre de déplacements

---

## 🚀 Commandes de Démonstration

```bash
# Tester les 3 algorithmes
python python/reines.py naif 8
python python/reines.py tableaux 8
python python/reines.py minconflits 100

# Comparer naif et tableaux
python scripts/comparer.py --cmd1 "python python/reines.py naif" \
  --cmd2 "python python/reines.py tableaux" --cas tests/cas_socle.txt

# Mesurer et générer graphiques
python scripts/mesurer.py --cmd "python python/reines.py" \
  --langage Python --cas bench/cas_demo.txt --sortie results/mesures.csv
python scripts/graphiques.py results/mesures.csv
```
