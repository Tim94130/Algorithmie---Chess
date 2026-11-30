/*
 * reines.c - Sujet D : placement de caméras (problème des N reines)
 *
 * Un parking fait N x N places. On doit poser N caméras :
 *   - une seule caméra par ligne ;
 *   - jamais deux caméras sur la même colonne ;
 *   - jamais deux caméras sur la même diagonale.
 *
 * Lancement :
 *     ./reines <algorithme> <N>          cherche UN placement
 *     ./reines <algorithme> <N> tout     compte TOUS les placements
 *
 * Algorithmes :
 *     naif         backtracking naïf (fiche E1)
 *     tableaux     backtracking avec tableaux d'occupation (fiche E2)
 *     minconflits  réparation au hasard (fiche E3), pas d'option tout
 *
 * Compilation (depuis le dossier c/) :
 *     gcc -std=c11 -O2 -Wall -Wextra -o reines reines.c commun.c
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "commun.h"

/* On refuse les N trop grands pour ne jamais planter (mémoire, récursion). */
#define N_MAX 20000

/* Graine fixe du hasard : avec la même graine, on obtient le même résultat. */
#define GRAINE 42

/* Limites de min-conflits avant d'abandonner. */
#define MAX_ESSAIS 50                 /* nombre de nouveaux départs au hasard */

/* ------------------------------------------------------------------ */
/* Variables partagées par toutes les fonctions                        */
/* ------------------------------------------------------------------ */

static int N;                   /* taille du parking */
static int *colonne_de;         /* colonne_de[ligne] = colonne de la caméra de cette ligne */
static long long noeuds;        /* nombre de caméras posées (ou de déplacements) */
static long long nombre_solutions;
static int mode_tout;           /* 1 si on compte tous les placements, 0 sinon */

/* ================================================================== */
/* Approche 1 : backtracking naïf (fiche E1)                           */
/* ================================================================== */

/* Renvoie 1 si la case (ligne, colonne) est attaquée par une caméra
   déjà posée sur une ligne du dessus. On les regarde toutes une par une. */
static int attaquee(int ligne, int colonne)
{
    for (int l = 0; l < ligne; l++) {
        int c = colonne_de[l];
        /* même colonne, ou même diagonale (écart de colonnes = écart de lignes) */
        if (c == colonne || abs(c - colonne) == ligne - l) {
            return 1;
        }
    }
    return 0;
}

/* Pose une caméra sur la ligne "ligne", puis sur les suivantes.
   Renvoie 1 quand on a trouvé un placement et qu'il faut tout arrêter. */
static int placer_naif(int ligne)
{
    if (ligne == N) {                  /* toutes les lignes ont une caméra */
        if (mode_tout) {
            nombre_solutions++;        /* on compte et on continue à chercher */
            return 0;
        }
        return 1;                      /* un seul placement demandé : on arrête */
    }

    for (int colonne = 0; colonne < N; colonne++) {
        if (!attaquee(ligne, colonne)) {
            colonne_de[ligne] = colonne;   /* on pose la caméra */
            noeuds++;
            if (placer_naif(ligne + 1)) {
                return 1;                  /* solution trouvée plus bas : on remonte */
            }
            /* sinon on essaie la colonne suivante (retour en arrière) */
        }
    }
    return 0;                          /* aucune colonne ne marche sur cette ligne */
}

/* ================================================================== */
/* Approche 2 : backtracking avec tableaux d'occupation (fiche E2)     */
/* ================================================================== */

/* Trois tableaux de "booléens" (0 = libre, 1 = occupé). */
static char *colonne_occupee;   /* taille N */
static char *diag1_occupee;     /* taille 2N-1, indice ligne + colonne */
static char *diag2_occupee;     /* taille 2N-1, indice ligne - colonne + N - 1 */

static int placer_tableaux(int ligne)
{
    if (ligne == N) {                  /* même traitement que l'approche 1 */
        if (mode_tout) {
            nombre_solutions++;
            return 0;
        }
        return 1;
    }

    for (int colonne = 0; colonne < N; colonne++) {
        int d1 = ligne + colonne;
        int d2 = ligne - colonne + N - 1;

        /* Trois lectures de tableau suffisent : plus besoin de boucle. */
        if (!colonne_occupee[colonne] && !diag1_occupee[d1] && !diag2_occupee[d2]) {
            /* on pose la caméra et on marque ce qu'elle occupe */
            colonne_occupee[colonne] = 1;
            diag1_occupee[d1] = 1;
            diag2_occupee[d2] = 1;
            colonne_de[ligne] = colonne;
            noeuds++;

            int trouve = placer_tableaux(ligne + 1);

            /* on enlève la caméra (on libère ses cases) */
            colonne_occupee[colonne] = 0;
            diag1_occupee[d1] = 0;
            diag2_occupee[d2] = 0;

            if (trouve) {
                return 1;
            }
        }
    }
    return 0;
}

/* ================================================================== */
/* Approche 3 : min-conflits (fiche E3)                                */
/* ================================================================== */

/* Petit générateur de hasard écrit à la main (formule classique).
   On l'écrit nous-mêmes pour que le C et le Python tirent exactement
   les mêmes nombres, et donc affichent le même placement. */
static unsigned long long etat_hasard = GRAINE;

/* Renvoie un nombre au hasard entre 0 et k - 1 (k <= 32768).
   Les derniers chiffres binaires de cette formule sont peu aléatoires :
   on les jette (division par 65536) et on garde ceux du haut. */
static int hasard(int k)
{
    etat_hasard = (etat_hasard * 1103515245ULL + 12345ULL) % 2147483648ULL;
    return (int)((etat_hasard / 65536) % (unsigned long long)k);
}

/* Compteurs : combien de caméras sur chaque colonne et chaque diagonale. */
static int *nb_colonne;     /* taille N */
static int *nb_diag1;       /* taille 2N-1 */
static int *nb_diag2;       /* taille 2N-1 */

/* Pose ou enlève la caméra de "ligne" dans les compteurs.
   ajout vaut +1 pour poser, -1 pour enlever. */
static void compter(int ligne, int colonne, int ajout)
{
    nb_colonne[colonne] += ajout;
    nb_diag1[ligne + colonne] += ajout;
    nb_diag2[ligne - colonne + N - 1] += ajout;
}

/* Nombre de caméras qui attaqueraient la case (ligne, colonne).
   La caméra de "ligne" doit avoir été enlevée des compteurs avant. */
static int conflits(int ligne, int colonne)
{
    return nb_colonne[colonne] + nb_diag1[ligne + colonne] + nb_diag2[ligne - colonne + N - 1];
}

/* Renvoie 1 si la caméra de cette ligne partage sa colonne ou une
   diagonale avec une autre caméra (compteur > 1 = elle n'est pas seule). */
static int en_conflit(int ligne)
{
    int colonne = colonne_de[ligne];
    return nb_colonne[colonne] > 1
        || nb_diag1[ligne + colonne] > 1
        || nb_diag2[ligne - colonne + N - 1] > 1;
}

/* Renvoie 1 si un placement sans conflit est trouvé. */
static int min_conflits(void)
{
    int max_deplacements = 20 * N + 100;   /* au-delà, on recommence */
    int *lignes_en_conflit = allouer((size_t)N, sizeof(int));
    int *meilleures = allouer((size_t)N, sizeof(int));
    int trouve = 0;

    for (int essai = 0; essai < MAX_ESSAIS && !trouve; essai++) {
        /* 1. On remet les compteurs à zéro. */
        memset(nb_colonne, 0, (size_t)N * sizeof(int));
        memset(nb_diag1, 0, (size_t)(2 * N - 1) * sizeof(int));
        memset(nb_diag2, 0, (size_t)(2 * N - 1) * sizeof(int));

        /* 2. Placement de départ au hasard : une caméra par ligne. */
        for (int ligne = 0; ligne < N; ligne++) {
            colonne_de[ligne] = hasard(N);
            compter(ligne, colonne_de[ligne], +1);
        }

        /* 3. On répare petit à petit. */
        for (int deplacement = 0; ; deplacement++) {
            /* On liste les lignes dont la caméra est en conflit. */
            int nb_conflits = 0;
            for (int ligne = 0; ligne < N; ligne++) {
                if (en_conflit(ligne)) {
                    lignes_en_conflit[nb_conflits] = ligne;
                    nb_conflits++;
                }
            }

            if (nb_conflits == 0) {          /* plus aucun conflit : gagné */
                trouve = 1;
                break;
            }
            if (deplacement == max_deplacements) {
                break;                       /* trop long : nouvel essai */
            }

            /* On choisit au hasard une ligne en conflit. */
            int ligne = lignes_en_conflit[hasard(nb_conflits)];

            /* On enlève sa caméra, puis on cherche les colonnes
               qui ont le moins de conflits. */
            compter(ligne, colonne_de[ligne], -1);
            int minimum = conflits(ligne, 0);
            int nb_meilleures = 0;
            for (int colonne = 0; colonne < N; colonne++) {
                int c = conflits(ligne, colonne);
                if (c < minimum) {           /* nouveau record : on repart de zéro */
                    minimum = c;
                    nb_meilleures = 0;
                }
                if (c == minimum) {          /* égalité avec le record : on l'ajoute */
                    meilleures[nb_meilleures] = colonne;
                    nb_meilleures++;
                }
            }

            /* En cas d'égalité, on choisit au hasard parmi les meilleures. */
            colonne_de[ligne] = meilleures[hasard(nb_meilleures)];
            compter(ligne, colonne_de[ligne], +1);
            noeuds++;                        /* ici, NOEUDS compte les déplacements */
        }
    }

    free(lignes_en_conflit);
    free(meilleures);
    return trouve;
}

/* ================================================================== */
/* Programme principal                                                 */
/* ================================================================== */

int main(int argc, char *argv[])
{
    long long valeur;
    int trouve = 0;
    double debut, duree;

    /* 1. Vérification des arguments (avant de lancer le chronomètre). */
    if (argc != 3 && argc != 4) {
        erreur("utilisation : %s <algorithme> <N> [tout]", argv[0]);
    }

    const char *algo = argv[1];
    if (strcmp(algo, "naif") != 0 && strcmp(algo, "tableaux") != 0
        && strcmp(algo, "minconflits") != 0) {
        erreur("algorithme inconnu : %s", algo);
    }

    if (!texte_vers_entier(argv[2], &valeur)) {
        erreur("N doit etre un nombre entier : %s", argv[2]);
    }
    if (valeur < 1) {
        erreur("N doit etre superieur ou egal a 1");
    }
    if (valeur > N_MAX) {
        erreur("N est trop grand (maximum %d)", N_MAX);
    }
    N = (int)valeur;

    mode_tout = 0;
    if (argc == 4) {
        if (strcmp(argv[3], "tout") != 0) {
            erreur("option inconnue : %s (seule l'option tout existe)", argv[3]);
        }
        mode_tout = 1;
    }
    if (mode_tout && strcmp(algo, "minconflits") == 0) {
        erreur("minconflits ne sait pas compter tous les placements");
    }

    /* 2. Réservation de la mémoire (remplie de zéros). */
    colonne_de = allouer((size_t)N, sizeof(int));
    colonne_occupee = allouer((size_t)N, sizeof(char));
    diag1_occupee = allouer((size_t)(2 * N - 1), sizeof(char));
    diag2_occupee = allouer((size_t)(2 * N - 1), sizeof(char));
    nb_colonne = allouer((size_t)N, sizeof(int));
    nb_diag1 = allouer((size_t)(2 * N - 1), sizeof(int));
    nb_diag2 = allouer((size_t)(2 * N - 1), sizeof(int));
    noeuds = 0;
    nombre_solutions = 0;

    /* 3. L'algorithme, et seulement lui, est chronométré. */
    debut = chrono_ms();
    if (strcmp(algo, "naif") == 0) {
        trouve = placer_naif(0);
    } else if (strcmp(algo, "tableaux") == 0) {
        trouve = placer_tableaux(0);
    } else {
        trouve = min_conflits();
    }
    duree = chrono_ms() - debut;

    /* 4. Affichage du résultat sur stdout. */
    if (mode_tout) {
        printf("SOLUTIONS %lld\n", nombre_solutions);
    } else if (trouve) {
        printf("SOLUTION");
        for (int ligne = 0; ligne < N; ligne++) {
            printf(" %d", colonne_de[ligne]);
        }
        printf("\n");
    } else {
        printf("AUCUNE_SOLUTION\n");
    }
    printf("NOEUDS %lld\n", noeuds);
    afficher_temps("TEMPS_MS", duree);

    /* 5. On libère la mémoire. */
    free(colonne_de);
    free(colonne_occupee);
    free(diag1_occupee);
    free(diag2_occupee);
    free(nb_colonne);
    free(nb_diag1);
    free(nb_diag2);
    return 0;
}
