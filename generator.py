#!/usr/bin/env python3
"""Génère puzzles.json : des grilles à solution unique, classées en 16 niveaux."""
import json, random

N_LEVELS, PER_LEVEL = 16, 100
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
    """Retourne jusqu'à `limit` solutions (backtracking, case la plus contrainte d'abord)."""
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
    """Difficulté : (blocages, déductions avancées, cases vides)."""
    g, stuck, hidden = puzzle[:], 0, 0
    while 0 in g:
        cand = {i: candidates(g, i) for i in range(81) if not g[i]}
        singles = [(i, c[0]) for i, c in cand.items() if len(c) == 1]
        if singles:  # une seule valeur possible dans la case
            for i, d in singles:
                g[i] = d
            continue
        for unit in UNITS:  # un chiffre n'a qu'une place dans la zone
            for d in range(1, 10):
                places = [i for i in unit if i in cand and d in cand[i]]
                if len(places) == 1 and not g[places[0]]:
                    g[places[0]] = d
                    hidden += 1
                    break
            else:
                continue
            break
        else:  # ces deux techniques ne suffisent plus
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

if __name__ == "__main__":
    total = N_LEVELS * PER_LEVEL
    results = []
    for n in range(1, total + 1):
        results.append(make_puzzle())
        if n % 100 == 0:
            print(f"{n}/{total} grilles", flush=True)
    results.sort()  # de la plus facile à la plus difficile
    levels = [[{"p": p, "s": s} for _, p, s in results[k * PER_LEVEL:(k + 1) * PER_LEVEL]]
              for k in range(N_LEVELS)]
    with open("puzzles.json", "w") as f:
        json.dump(levels, f, separators=(",", ":"))
    print("puzzles.json créé")