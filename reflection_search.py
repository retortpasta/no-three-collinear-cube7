"""Feasibility searches that retain random reflection orbits of the 74-point set.

Optional dependencies are NumPy and SciPy. Each reported configuration is
independently checked with the integer cross-product test.
"""
import argparse
from itertools import combinations, product
from math import gcd
from pathlib import Path
from random import Random
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import csr_matrix


def all_lines(cube):
    lines = []
    for a, b in combinations(cube, 2):
        d = tuple(y-x for x,y in zip(a,b))
        if gcd(*d) != 1:
            continue
        if all(0 <= x-t <= 6 for x,t in zip(a,d)):
            continue
        line = []
        p = a
        while all(0 <= x <= 6 for x in p):
            line.append(p)
            p = tuple(x+t for x,t in zip(p,d))
        if len(line) >= 3:
            lines.append(line)
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--trials', type=int, default=40)
    parser.add_argument('--seconds', type=float, default=2)
    parser.add_argument('--seed', type=int, default=20261211)
    args = parser.parse_args()
    rng = Random(args.seed)
    cube = list(product(range(7),repeat=3))
    lines = all_lines(cube)
    reflection = lambda p: (p[0],p[2],p[1])
    reps = sorted({min(p,reflection(p)) for p in cube})
    index = {p:reps.index(min(p,reflection(p))) for p in cube}
    weight = np.array([1 if p==reflection(p) else 2 for p in reps])
    old = {tuple(map(int,l.split())) for l in
           Path(__file__).with_name('nishida74.txt').read_text().splitlines()}
    matrix = np.zeros((len(lines)+1,len(reps)),dtype=np.int8)
    for j,line in enumerate(lines):
        for p in line:
            matrix[j,index[p]] += 1
    matrix[-1] = -weight
    rhs = np.r_[np.full(len(lines),2),-75]
    constraints = LinearConstraint(csr_matrix(matrix),-np.inf,rhs)
    present = sorted({index[p] for p in old})
    statuses = {}
    for trial in range(args.trials):
        # Between 10 and 29 orbits remain compulsory for this trial.
        fixed = rng.sample(present,rng.randrange(10,30))
        lo = np.zeros(len(reps))
        lo[fixed] = 1
        small_objective = np.array([rng.uniform(-.001,.001) for _ in reps])
        ans = milp(small_objective,integrality=np.ones(len(reps)),
                   bounds=Bounds(lo,np.ones(len(reps))),constraints=constraints,
                   options={'time_limit':args.seconds,'mip_rel_gap':.2})
        statuses[ans.status] = statuses.get(ans.status,0)+1
        if ans.x is None: continue
        chosen = {p for p in cube if ans.x[index[p]] > .5}
        if len(chosen) >= 75 and all(len(chosen.intersection(line))<=2 for line in lines):
            for p in sorted(chosen): print(*p)
            return
    import sys
    print('Solver statuses (0=optimal, 1=limit, 2=infeasible):',statuses,file=sys.stderr)


if __name__ == '__main__':
    main()

