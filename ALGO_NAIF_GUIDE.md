# Algorithme NAÏF - Guide Simplifié pour Présentation

## 🎯 Principe en 3 Phrases

1. On place les caméras **ligne par ligne** de haut en bas
2. Pour chaque ligne, on **essaie toutes les colonnes** (0 à N-1)
3. Si on est bloqué, on **revient en arrière** (backtracking)

---

## 📊 Exemple Visuel (N=4)

```
Étape 1: Ligne 0, colonne 0
   0 1 2 3
0 [Q . . .]   ✅ OK, on pose la caméra
1 [. . . .]
2 [. . . .]
3 [. . . .]

Étape 2: Ligne 1, essayer colonne 0
   0 1 2 3
0 [Q . . .]
1 [X . . .]   ❌ Même colonne que ligne 0 → NON
   
Étape 3: Ligne 1, essayer colonne 1
   0 1 2 3
0 [Q . . .]
1 [. X . .]   ❌ Même diagonale → NON
   
Étape 4: Ligne 1, essayer colonne 2
   0 1 2 3
0 [Q . . .]
1 [. . Q .]   ✅ OK, on pose la caméra
2 [. . . .]
...et ainsi de suite
```

---

## 💻 Le Code (25 lignes seulement !)

### Fonction Principale : `placer_naif(ligne)`

```python
def placer_naif(ligne):
    global noeuds, nombre_solutions
    
    # 1️⃣ CAS DE BASE : Toutes les lignes remplies ?
    if ligne == N:
        if mode_tout:
            nombre_solutions += 1  # Compter cette solution
            return False           # Continuer à chercher
        return True                # Une solution suffit

    # 2️⃣ ESSAYER CHAQUE COLONNE
    for colonne in range(N):
        # 3️⃣ VÉRIFIER si la position est valide
        if not attaquee(ligne, colonne):
            # 4️⃣ POSER la caméra
            colonne_de[ligne] = colonne
            noeuds += 1
            
            # 5️⃣ RÉCURSION sur la ligne suivante
            if placer_naif(ligne + 1):
                return True
            
            # 6️⃣ Si on arrive ici = BACKTRACKING automatique
            # (Python retire automatiquement la caméra en sortant de la boucle)
    
    # 7️⃣ Aucune colonne ne marche sur cette ligne
    return False
```

### Fonction de Vérification : `attaquee(ligne, colonne)`

```python
def attaquee(ligne, colonne):
    # Parcourir TOUTES les caméras déjà posées (lignes 0 à ligne-1)
    for l in range(ligne):
        c = colonne_de[l]
        
        # Vérifier 2 conditions d'attaque :
        if c == colonne:                      # 1. Même colonne ?
            return True
        if abs(c - colonne) == ligne - l:     # 2. Même diagonale ?
            return True
    
    return False  # Position libre !
```

---

## 🔑 Points Clés à Retenir

### 1. Comment ça détecte les diagonales ?

**Règle mathématique simple :**
- Même diagonale ↘ : **écart de colonnes = écart de lignes**

**Exemple :**
```
   0 1 2 3
0  . . Q .   Q en (0, 2)
1  . . . .
2  Q . . .   Q en (2, 0)

Écart colonnes = |2 - 0| = 2
Écart lignes   = |2 - 0| = 2
Même écart → même diagonale ↙
```

**Formule :** `abs(colonne1 - colonne2) == abs(ligne1 - ligne2)`

### 2. Pourquoi `noeuds` ?

```python
noeuds += 1  # Chaque fois qu'on POSE une caméra
```
- Compte le **nombre de tentatives de placement**
- Permet de mesurer le **travail fait** par l'algorithme
- Exemple : pour N=8, naïf fait ~113 tentatives

### 3. Le Backtracking, c'est quoi ?

```python
for colonne in range(N):
    if not attaquee(ligne, colonne):
        colonne_de[ligne] = colonne    # Essai
        if placer_naif(ligne + 1):     # Ça marche ?
            return True
        # Si on arrive ici = essai suivant (backtracking)
```

**Analogie :** C'est comme un labyrinthe
- Tu avances (récursion)
- Si c'est un cul-de-sac → tu reviens en arrière
- Tu essaies un autre chemin

---

## 📝 Ce qu'il faut dire à l'oral

### Introduction (30 secondes)
> "L'algorithme naïf est l'approche la plus simple : un backtracking classique. On pose les caméras ligne par ligne, et pour chaque position, on vérifie si elle est attaquée en parcourant toutes les caméras déjà placées. Si on est bloqué, on revient en arrière."

### Explication du code (1 minute)
> "Le code tient en deux fonctions :
> 
> 1. **placer_naif(ligne)** : fonction récursive qui essaie chaque colonne. Si une position est libre, on pose la caméra et on passe à la ligne suivante. Si ça ne marche pas, Python fait automatiquement le backtracking en essayant la colonne suivante.
> 
> 2. **attaquee(ligne, colonne)** : parcourt toutes les caméras déjà posées et vérifie deux conditions : même colonne OU même diagonale. Pour les diagonales, j'utilise la règle mathématique simple : deux cases sont sur la même diagonale si l'écart de colonnes égale l'écart de lignes."

### Avantages/Inconvénients (30 secondes)
> "**Avantages :** Code très simple, facile à comprendre et à déboguer. Garantit de trouver toutes les solutions.
> 
> **Inconvénient :** Très lent pour N > 20 car on vérifie les mêmes contraintes encore et encore. Complexité O(N! × N)."

---

## ⚡ Démonstration Rapide

```bash
# Chercher UNE solution
python python/reines.py naif 8
# Résultat : SOLUTION 0 4 7 5 2 6 1 3
#            NOEUDS 113

# Compter TOUTES les solutions
python python/reines.py naif 8 tout
# Résultat : SOLUTIONS 92
#            NOEUDS 876
```

---

## 💡 Questions Fréquentes

**Q: Pourquoi on parcourt TOUTES les caméras à chaque vérification ?**
- **R:** Parce que c'est l'approche la plus simple ! On vérifie "bêtement" toutes les contraintes. L'algorithme Tableaux optimise ça avec des tableaux booléens.

**Q: Le backtracking est automatique ?**
- **R:** Oui ! En Python, quand la boucle `for colonne in range(N)` passe à l'itération suivante, l'ancienne valeur de `colonne_de[ligne]` est écrasée. C'est le backtracking implicite.

**Q: Complexité ?**
- **R:** 
  - Nombre de placements à explorer : O(N!)
  - Vérification par placement : O(N)
  - **Total : O(N! × N)** - exponentiel, donc très lent

**Q: Différence entre chercher UNE solution et TOUTES ?**
- **R:** Mode normal : on s'arrête dès qu'on trouve (return True). Mode "tout" : on continue l'exploration complète et on compte (nombre_solutions += 1).

---

## 🎓 Mémo Ultra-Court (à apprendre par cœur)

**Naïf = Backtracking simple**
- Ligne par ligne, essaie chaque colonne
- Vérifie en parcourant toutes les caméras posées
- Si bloqué → retour arrière
- Simple mais lent (O(N! × N))

**2 fonctions :**
1. `placer_naif(ligne)` → récursion + backtracking
2. `attaquee(ligne, colonne)` → vérifie colonne + diagonales

**Diagonales :** `abs(c1 - c2) == abs(l1 - l2)`

**Nœuds :** nombre de caméras posées (tentatives)

---

## 🎤 Script de Présentation (2 minutes)

> "Bonjour, je vais vous présenter l'algorithme naïf pour le problème des N reines.
> 
> *[Montrer le principe]*
> L'algorithme naïf utilise le backtracking. On place les caméras ligne par ligne, en essayant chaque colonne de 0 à N-1. Si on trouve une position valide, on passe à la ligne suivante. Si on est bloqué, on revient en arrière.
> 
> *[Montrer le code]*
> Le code tient en deux fonctions. La première, placer_naif, fait la récursion : elle essaie chaque colonne, vérifie si c'est valide, et si oui, appelle récursivement la ligne suivante. Le backtracking est automatique grâce à la boucle for.
> 
> La deuxième fonction, attaquee, vérifie si une position est libre. Elle parcourt toutes les caméras déjà posées et teste deux conditions : même colonne, ou même diagonale. Pour détecter les diagonales, j'utilise cette règle mathématique : deux cases sont sur la même diagonale si l'écart de colonnes égale l'écart de lignes.
> 
> *[Performance]*
> Pour N=8, l'algorithme fait 113 tentatives de placement et trouve la solution en 0.3 millisecondes. Pour compter les 92 solutions possibles, il fait 876 tentatives.
> 
> *[Conclusion]*
> L'avantage de cette approche : elle est très simple à comprendre et garantit de trouver toutes les solutions. L'inconvénient : elle est lente, car on vérifie les mêmes contraintes encore et encore. Pour N=20, ça prend déjà 3 secondes. C'est pourquoi on a développé l'algorithme Tableaux qui optimise ces vérifications."

---

## ✅ Checklist Avant la Présentation

- [ ] Je sais expliquer le principe en 3 phrases
- [ ] Je sais dessiner un exemple sur tableau
- [ ] Je connais les 2 fonctions principales
- [ ] Je sais expliquer la détection de diagonales
- [ ] Je connais la complexité : O(N! × N)
- [ ] Je peux faire une démo rapide
- [ ] Je connais les avantages/inconvénients

**Tu es prêt ! 💪**
