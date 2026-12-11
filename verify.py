"""Exact, standard-library checks for the two point lists and small exchanges."""
from array import array
from collections import Counter
from itertools import combinations, permutations, product
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read_points(filename):
    rows = (ROOT / filename).read_text().splitlines()
    points = [tuple(map(int,row.split())) for row in rows]
    assert len(set(points)) == len(points) == 74
    assert all(len(p) == 3 and all(0 <= v <= 6 for v in p) for p in points)
    return sorted(points)


def collinear(p,q,r):
    a,b,c = (q[i]-p[i] for i in range(3))
    d,e,f = (r[i]-p[i] for i in range(3))
    return b*f == c*e and c*d == a*f and a*e == b*d


def blocker_edges(p, old):
    return [(i,j) for i,j in combinations(range(len(old)),2) if collinear(p,old[i],old[j])]


def removal_sets(edges, budget):
    """List all distinct ways to cover the edges with exactly budget old points.

    The edges are disjoint. Each contributes its first endpoint, its second,
    or both. The remaining deletions take place off all the edges.
    """
    incident = {v for edge in edges for v in edge}
    assert len(incident) == 2*len(edges)
    off_edges = sorted(set(range(74))-incident)

    def extend(i, chosen):
        remaining = budget-len(chosen)
        if remaining < len(edges)-i:
            return
        if i == len(edges):
            for extra in combinations(off_edges, remaining):
                yield sorted(chosen + extra)
            return
        a,b = edges[i]
        yield from extend(i+1, chosen+(a,))
        yield from extend(i+1, chosen+(b,))
        yield from extend(i+1, chosen+(a,b))

    yield from extend(0, ())


def main():
    if not __debug__:
        raise SystemExit("Run without -O")
    old = read_points('zhuang74.txt')
    other = read_points('nishida74.txt')
    assert {(6-z,x,y) for x,y,z in old} == set(other)
    symmetries = []
    for axes in permutations(range(3)):
        for flips in product(range(2), repeat=3):
            image = frozenset(tuple(6-p[a] if f else p[a] for a,f in zip(axes,flips)) for p in old)
            symmetries.append(image)
    assert len(set(symmetries)) == 24
    assert sum(image == set(old) for image in symmetries) == 2
    assert all(not collinear(*triple) for triple in combinations(old,3))
    outside = sorted(set(product(range(7),repeat=3))-set(old))
    edges_by_site = [blocker_edges(q,old) for q in outside]
    histogram = Counter(map(len, edges_by_site))
    assert histogram == {2:3,3:14,4:43,5:50,6:58,7:50,8:27,9:10,11:8,12:5,13:1}
    print('64,824 triples checked; the two point lists are congruent.')
    print('Blocker counts:', sorted(histogram.items()))
    for r,expected in enumerate([0,0,1,2,3]):
        counts = array('H',[0]) * comb(74,r)
        for edges in edges_by_site:
            for deletion in removal_sets(edges,r):
                rank = sum(comb(v,i+1) for i,v in enumerate(deletion))
                counts[rank] += 1
        assert max(counts) == expected
        print('Removals:',r,'maximum individually addable outside sites:',expected)


if __name__ == '__main__':
    main()

