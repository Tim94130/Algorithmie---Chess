"""
reines.py - Sujet D : placement de caméras (problème des N reines)

Même programme que c/reines.c, écrit en Python, avec les mêmes noms.

Lancement :
    python python/reines.py <algorithme> <N>          cherche UN placement
    python python/reines.py <algorithme> <N> tout     compte TOUS les placements

Algorithmes :
    naif         backtracking naïf (fiche E1)
    tableaux     backtracking avec tableaux d'occupation (fiche E2)
    minconflits  réparation au hasard (fiche E3), pas d'option tout
"""

import sys
import time

N_MAX = 20000      # on refuse les N trop grands pour ne jamais planter
GRAINE = 42        # graine fixe du hasard
MAX_ESSAIS = 50    # min-conflits : nombre de nouveaux départs au hasard

# ------------------------------------------------------------------
# Variables partagées par toutes les fonctions
# ------------------------------------------------------------------
N = 0
colonne_de = []        # colonne_de[ligne] = colonne de la caméra de cette ligne
noeuds = 0             # nombre de caméras posées (ou de déplacements)
nombre_solutions = 0
mode_tout = False      # True si on compte tous les placements


def erreur(message):
    """Affiche ERREUR + message sur stderr, puis arrête avec le code 1."""
    print("ERREUR " + message, file=sys.stderr)
    sys.exit(1)


def texte_vers_entier(texte):
    """Renvoie l'entier écrit dans texte, ou None s'il n'est pas valide.
    On accepte seulement des chiffres, avec un signe + ou - au début."""
    chiffres = texte[1:] if texte[:1] in ("+", "-") else texte
    if chiffres == "" or not all(c in "0123456789" for c in chiffres):
        return None
    return int(texte)


# ==================================================================
# Approche 1 : backtracking naïf (fiche E1)
# ==================================================================

def attaquee(ligne, colonne):
    """True si la case est attaquée par une caméra déjà posée au-dessus.
    On les regarde toutes une par une."""
    for l in range(ligne):
        c = colonne_de[l]
        # même colonne, ou même diagonale (écart de colonnes = écart de lignes)
        if c == colonne or abs(c - colonne) == ligne - l:
            return True
    return False


def placer_naif(ligne):
    """Pose une caméra sur cette ligne puis sur les suivantes.
    Renvoie True quand on a trouvé un placement et qu'il faut tout arrêter."""
    global noeuds, nombre_solutions
    if ligne == N:                     # toutes les lignes ont une caméra
        if mode_tout:
            nombre_solutions += 1      # on compte et on continue à chercher
            return False
        return True                    # un seul placement demandé : on arrête

    for colonne in range(N):
        if not attaquee(ligne, colonne):
            colonne_de[ligne] = colonne    # on pose la caméra
            noeuds += 1
            if placer_naif(ligne + 1):
                return True                # solution trouvée plus bas : on remonte
            # sinon on essaie la colonne suivante (retour en arrière)
    return False                       # aucune colonne ne marche sur cette ligne


# ==================================================================
# Approche 2 : backtracking avec tableaux d'occupation (fiche E2)
# ==================================================================

colonne_occupee = []   # taille N
diag1_occupee = []     # taille 2N-1, indice ligne + colonne
diag2_occupee = []     # taille 2N-1, indice ligne - colonne + N - 1


def placer_tableaux(ligne):
    global noeuds, nombre_solutions
    if ligne == N:                     # même traitement que l'approche 1
        if mode_tout:
            nombre_solutions += 1
            return False
        return True

    for colonne in range(N):
        d1 = ligne + colonne
        d2 = ligne - colonne + N - 1

        # Trois lectures de tableau suffisent : plus besoin de boucle.
        if not colonne_occupee[colonne] and not diag1_occupee[d1] and not diag2_occupee[d2]:
            # on pose la caméra et on marque ce qu'elle occupe
            colonne_occupee[colonne] = True
            diag1_occupee[d1] = True
            diag2_occupee[d2] = True
            colonne_de[ligne] = colonne
            noeuds += 1

            trouve = placer_tableaux(ligne + 1)

            # on enlève la caméra (on libère ses cases)
            colonne_occupee[colonne] = False
            diag1_occupee[d1] = False
            diag2_occupee[d2] = False

            if trouve:
                return True
    return False


# ==================================================================
# Approche 3 : min-conflits (fiche E3)
# ==================================================================

# Petit générateur de hasard écrit à la main (même formule qu'en C).
# Ainsi le C et le Python tirent les mêmes nombres et affichent
# le même placement.
etat_hasard = GRAINE


def hasard(k):
    """Renvoie un nombre au hasard entre 0 et k - 1 (k <= 32768).
    Les derniers chiffres binaires de cette formule sont peu aléatoires :
    on les jette (division par 65536) et on garde ceux du haut."""
    global etat_hasard
    etat_hasard = (etat_hasard * 1103515245 + 12345) % 2147483648
    return (etat_hasard // 65536) % k


# Compteurs : combien de caméras sur chaque colonne et chaque diagonale.
nb_colonne = []    # taille N
nb_diag1 = []      # taille 2N-1
nb_diag2 = []      # taille 2N-1


def compter(ligne, colonne, ajout):
    """Pose (ajout = +1) ou enlève (ajout = -1) une caméra dans les compteurs."""
    nb_colonne[colonne] += ajout
    nb_diag1[ligne + colonne] += ajout
    nb_diag2[ligne - colonne + N - 1] += ajout


def conflits(ligne, colonne):
    """Nombre de caméras qui attaqueraient la case (ligne, colonne).
    La caméra de cette ligne doit avoir été enlevée des compteurs avant."""
    return nb_colonne[colonne] + nb_diag1[ligne + colonne] + nb_diag2[ligne - colonne + N - 1]


def en_conflit(ligne):
    """True si la caméra de cette ligne n'est pas seule sur sa colonne
    ou sur une de ses diagonales (compteur > 1)."""
    colonne = colonne_de[ligne]
    return (nb_colonne[colonne] > 1
            or nb_diag1[ligne + colonne] > 1
            or nb_diag2[ligne - colonne + N - 1] > 1)


def min_conflits():
    """Renvoie True si un placement sans conflit est trouvé."""
    global noeuds
    max_deplacements = 20 * N + 100    # au-delà, on recommence

    for essai in range(MAX_ESSAIS):
        # 1. On remet les compteurs à zéro.
        for i in range(N):
            nb_colonne[i] = 0
        for i in range(2 * N - 1):
            nb_diag1[i] = 0
            nb_diag2[i] = 0

        # 2. Placement de départ au hasard : une caméra par ligne.
        for ligne in range(N):
            colonne_de[ligne] = hasard(N)
            compter(ligne, colonne_de[ligne], +1)

        # 3. On répare petit à petit.
        deplacement = 0
        while True:
            # On liste les lignes dont la caméra est en conflit.
            lignes_en_conflit = []
            for ligne in range(N):
                if en_conflit(ligne):
                    lignes_en_conflit.append(ligne)

            if len(lignes_en_conflit) == 0:     # plus aucun conflit : gagné
                return True
            if deplacement == max_deplacements:
                break                           # trop long : nouvel essai

            # On choisit au hasard une ligne en conflit.
            ligne = lignes_en_conflit[hasard(len(lignes_en_conflit))]

            # On enlève sa caméra, puis on cherche les colonnes
            # qui ont le moins de conflits.
            compter(ligne, colonne_de[ligne], -1)
            minimum = conflits(ligne, 0)
            meilleures = []
            for colonne in range(N):
                c = conflits(ligne, colonne)
                if c < minimum:                 # nouveau record : on repart de zéro
                    minimum = c
                    meilleures = []
                if c == minimum:                # égalité avec le record : on l'ajoute
                    meilleures.append(colonne)

            # En cas d'égalité, on choisit au hasard parmi les meilleures.
            colonne_de[ligne] = meilleures[hasard(len(meilleures))]
            compter(ligne, colonne_de[ligne], +1)
            noeuds += 1                         # ici, NOEUDS compte les déplacements
            deplacement += 1

    return False


# ==================================================================
# Programme principal
# ==================================================================

def main():
    global N, colonne_de, mode_tout
    global colonne_occupee, diag1_occupee, diag2_occupee
    global nb_colonne, nb_diag1, nb_diag2

    # 1. Vérification des arguments (avant de lancer le chronomètre).
    if len(sys.argv) != 3 and len(sys.argv) != 4:
        erreur("utilisation : reines.py <algorithme> <N> [tout]")

    algo = sys.argv[1]
    if algo not in ("naif", "tableaux", "minconflits"):
        erreur("algorithme inconnu : " + algo)

    valeur = texte_vers_entier(sys.argv[2])
    if valeur is None:
        erreur("N doit etre un nombre entier : " + sys.argv[2])
    if valeur < 1:
        erreur("N doit etre superieur ou egal a 1")
    if valeur > N_MAX:
        erreur(f"N est trop grand (maximum {N_MAX})")
    N = valeur

    mode_tout = False
    if len(sys.argv) == 4:
        if sys.argv[3] != "tout":
            erreur("option inconnue : " + sys.argv[3] + " (seule l'option tout existe)")
        mode_tout = True
    if mode_tout and algo == "minconflits":
        erreur("minconflits ne sait pas compter tous les placements")

    # 2. Création des tableaux (remplis de 0 / False).
    colonne_de = [0] * N
    colonne_occupee = [False] * N
    diag1_occupee = [False] * (2 * N - 1)
    diag2_occupee = [False] * (2 * N - 1)
    nb_colonne = [0] * N
    nb_diag1 = [0] * (2 * N - 1)
    nb_diag2 = [0] * (2 * N - 1)

    # Python limite la profondeur des appels récursifs (1000 par défaut).
    # On a besoin d'environ N appels imbriqués : on augmente la limite.
    sys.setrecursionlimit(N + 1000)

    # 3. L'algorithme, et seulement lui, est chronométré.
    debut = time.perf_counter()
    if algo == "naif":
        trouve = placer_naif(0)
    elif algo == "tableaux":
        trouve = placer_tableaux(0)
    else:
        trouve = min_conflits()
    duree_ms = (time.perf_counter() - debut) * 1000

    # 4. Affichage du résultat sur stdout.
    if mode_tout:
        print(f"SOLUTIONS {nombre_solutions}")
    elif trouve:
        print("SOLUTION " + " ".join(str(c) for c in colonne_de))
    else:
        print("AUCUNE_SOLUTION")
    print(f"NOEUDS {noeuds}")
    print(f"TEMPS_MS {duree_ms:.3f}", file=sys.stderr)


main()
