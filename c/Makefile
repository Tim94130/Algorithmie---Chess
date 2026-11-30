# Makefile du sujet D (N reines)
#
# Tapez "make" dans le dossier c/ pour tout compiler.
# Tapez "make clean" pour supprimer les programmes compilés.

CC = gcc
CFLAGS = -std=c11 -O2 -Wall -Wextra

tout: reines vide lanceur_memoire

reines: reines.c commun.c commun.h
	$(CC) $(CFLAGS) -o reines reines.c commun.c

# Programme vide : sert à mesurer la mémoire de base du C.
vide: vide.c
	$(CC) $(CFLAGS) -o vide vide.c

# Lanceur utilisé par scripts/mesurer.py pour mesurer la mémoire
# (Linux, macOS et WSL uniquement, inutile sous Windows).
lanceur_memoire: lanceur_memoire.c
	$(CC) $(CFLAGS) -o lanceur_memoire lanceur_memoire.c

clean:
	rm -f reines reines.exe vide vide.exe lanceur_memoire
