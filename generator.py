#!/usr/bin/env python3
"""Génère à la demande une grille à solution unique, du niveau 1 à 16."""
import json, random
from bisect import bisect_left

# Difficulté maximale des niveaux 1 à 15 : (blocages, déductions, cases vides)
BOUNDS = [
    (0, 0, 32),
    (0, 0, 34),
    (0, 0, 36),
    (0, 0, 37),
    (0, 0, 39),
    (0, 0, 41),
    (0, 0, 43),
    (0, 0, 46),
    (0, 0, 48),
    (0, 0, 53),
    (0, 4, 57),
    (0, 9, 51),
    (0, 14, 54),
    (1, 10, 49),
    (2, 9, 58),
]
ROW = [i // 9 for i in range(81)]
COL = [i % 9 for i in range(81)]
BOX = [(i // 27) * 3 + (i % 9) // 3 for i in range(81)]
UNITS = [[i for i in range(81) if kind[i] == n] for kind in (ROW, COL, BOX) for n in range(9)]
PEERS = [[j for j in range(81) if j != i and (ROW[i] == ROW[j] or COL[i] == COL[j] or BOX[i] == BOX[j])] for i in range(81)]

def candidates(g, i):
    used = 0
    for j in PEERS[i]:
        used |= 1 << g[j]
    return [d for d in range(1, 10) if not used >> d & 1]

def solve(g, limit=2):
    best, options = None, None
    for i in range(81):
        if not g[i]:
            c = candidates(g, i)
            if best is None or len(c) < len(options):
                best, options = i, c
                if len(c) < 2:
                    break
    if best is None:
        return [g[:]]
    found = []
    random.shuffle(options)
    for d in options:
        g[best] = d
        found += solve(g, limit - len(found))
        g[best] = 0
        if len(found) >= limit:
            break
    return found

def rate(puzzle, solution):
    g, stuck, hidden = puzzle[:], 0, 0
    while 0 in g:
        cand = {i: candidates(g, i) for i in range(81) if not g[i]}
        singles = [(i, c[0]) for i, c in cand.items() if len(c) == 1]
        if singles: 
            for i, d in singles:
                g[i] = d
            continue
        for unit in UNITS:  
            for d in range(1, 10):
                places = [i for i in unit if i in cand and d in cand[i]]
                if len(places) == 1 and not g[places[0]]:
                    g[places[0]] = d
                    hidden += 1
                    break
            else:
                continue
            break
        else:
            i = min(cand, key=lambda k: len(cand[k]))
            g[i] = solution[i]
            stuck += 1
    return (stuck, hidden, puzzle.count(0))

def make_puzzle():
    solution = solve([0] * 81, 1)[0]
    puzzle, clues, target = solution[:], 81, random.randint(22, 50)
    for i in random.sample(range(81), 81):
        if clues <= target:
            break
        keep, puzzle[i] = puzzle[i], 0
        if len(solve(puzzle)) == 1:
            clues -= 1
        else:
            puzzle[i] = keep
    return rate(puzzle, solution), "".join(map(str, puzzle)), "".join(map(str, solution))

def new_grid(level):
    while True:
        rating, puzzle, solution = make_puzzle()
        if bisect_left(BOUNDS, rating) + 1 == level:
            return json.dumps({"p": puzzle, "s": solution})

if __name__ == "__main__":
    print(new_grid(8))