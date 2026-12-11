"""Enumerate cube symmetry subgroups up to conjugacy and optimize their orbits."""
import argparse
import csv
import runpy
from itertools import permutations, product
from pathlib import Path

module = runpy.run_path(str(Path(__file__).with_name('symmetry.py')))
calculate, triples = module['calculate'], module['triples']
motions = [(p,f) for p in permutations(range(3)) for f in product(range(2),repeat=3)]
matrix = []
for p,f in motions:
    row = []
    for q,g in motions:
        pq = tuple(q[i] for i in p)
        fg = tuple((f[j]+g[i])%2 for j,i in enumerate(p))
        row.append(motions.index((pq,fg)))
    matrix.append(row)
inverse = [row.index(0) for row in matrix]


def extend(subgroup, element):
    group = set(subgroup)
    frontier = [element]
    generators = set(subgroup)|{element}
    while frontier:
        g=frontier.pop()
        if g not in group:
            group.add(g)
            frontier.extend(matrix[g][x] for x in generators if matrix[g][x] not in group)
    # For a subgroup extended on the right, seed its coset as well.
    frontier = [matrix[x][element] for x in subgroup]
    while frontier:
        g=frontier.pop()
        if g not in group:
            group.add(g)
            frontier.extend(matrix[g][x] for x in generators if matrix[g][x] not in group)
    return frozenset(group)


def all_classes():
    trivial=frozenset([0])
    groups={trivial}
    pending=[trivial]
    while pending:
        g=pending.pop()
        for i in set(range(48))-g:
            h=extend(g,i)
            if h not in groups:
                groups.add(h)
                pending.append(h)
    assert all(matrix[a][b] in g for g in groups for a in g for b in g)
    reps={}
    for g in groups:
        conjugates = {tuple(sorted(matrix[matrix[x][h]][inverse[x]] for h in g)) for x in range(48)}
        reps[min(conjugates)] = len(conjugates)
    assert sum(reps.values())==len(groups)
    return sorted(reps,key=lambda h: (-len(h),h))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--min-order',type=int,default=8)
    parser.add_argument('--one',type=int,help='run only one class number')
    parser.add_argument('--executable', help='optional path to compiled orbit_search')
    parser.add_argument('--witness',action='store_true',help='also print maximizing coordinates')
    args=parser.parse_args()
    with Path(__file__).with_name('symmetry-results.csv').open() as fp:
        published={int(row['class_id']):row for row in csv.DictReader(fp)}
    ts=list(triples(list(product(range(7),repeat=3))))
    for i,g in enumerate(all_classes()):
        if (args.one is not None and i!=args.one) or len(g)<args.min_order:continue
        group={motions[j] for j in g}
        order,orbits,m,nodes,points=calculate(lambda p,f:(p,f) in group,ts,args.executable)
        if i in published:
            row=published[i]
            assert (order,orbits,m,nodes)==tuple(int(row[k]) for k in ('order','point_orbits','maximum','search_nodes'))
            assert ','.join(map(str,g))==row['motions']
        print(i,order,orbits,m,nodes,','.join(map(str,g)),flush=True)
        if m>=75 or args.witness:
            for p in points:print(*p)

