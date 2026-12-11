"""Exact largest admissible subsets invariant under specified cube symmetries.

Python 3, standard library. Both the extremal cardinality and a witness are
computed. The full enumeration ranges over unions of orbits for each group.
"""
from itertools import combinations, permutations, product
from math import gcd
from pathlib import Path
import argparse


def parity(perm):
    return sum(a>b for a,b in combinations(perm,2))%2


GROUPS = {
    'full': lambda p,f: True,
    'coordinate-permutations': lambda p,f: not any(f),
    'rotations': lambda p,f: parity(p)==sum(f)%2,
    'even-permutations': lambda p,f: parity(p)==0,
    'even-flips': lambda p,f: sum(f)%2==0,
    'z-axis': lambda p,f: p[2]==2,
    'tetrahedral-rotations': lambda p,f: parity(p)==0 and sum(f)%2==0,
    'diagonal-axis': lambda p,f: len(set(f))==1,
}


def triples(grid):
    for a,b in combinations(grid,2):
        d = tuple(y-x for x,y in zip(a,b))
        if gcd(*d)!=1 or all(0<=x-y<=6 for x,y in zip(a,d)):
            continue
        line = []
        while all(0<=x<=6 for x in a):
            line.append(a)
            a=tuple(x+y for x,y in zip(a,d))
        yield from combinations(line,3)


def calculate(group, all_triples, executable=None):
    grid=list(product(range(7),repeat=3))
    transforms = [(p,f) for p in permutations(range(3)) for f in product(range(2),repeat=3) if group(p,f)]
    orbits = {}
    def orbit_rep(q):
        return min(tuple(6-q[i] if j else q[i] for i,j in zip(p,f)) for p,f in transforms)
    for q in grid: orbits.setdefault(orbit_rep(q),[]).append(q)
    classes = list(orbits.values())
    labels = {q:i for i,c in enumerate(classes) for q in c}
    forbidden = {tuple(sorted({labels[q] for q in tri})) for tri in all_triples}
    blocked = {t[0] for t in forbidden if len(t)==1}
    allowed = sorted(set(range(len(classes)))-blocked,key=lambda v:-len(classes[v]))
    index = {q:i for i,q in enumerate(allowed)}
    classes = [classes[q] for q in allowed]
    pairs = [0]*len(classes)
    ternary=[[] for _ in classes]
    for rule in forbidden:
        if any(q not in index for q in rule):continue
        rule=tuple(index[q] for q in rule)
        if len(rule)==2:
            a,b=rule
            pairs[a]|=1<<b
            pairs[b]|=1<<a
        else:
            a,b,c=rule
            ternary[a].append((b,c))
            ternary[b].append((a,c))
            ternary[c].append((a,b))
    weights=[len(c) for c in classes]
    if executable:
        from subprocess import check_output
        rows=[str(len(classes)), " ".join(map(str,weights))]
        for rule in sorted(forbidden):
            if all(v in index for v in rule):
                rows.append(" ".join(map(str,[len(rule)]+[index[v] for v in rule])))
        result=check_output([executable],input="\n".join(rows)+"\n",text=True)
        best,nodes,*selected=map(int,result.split())
        pts=sorted(q for i in selected for q in classes[i])
        assert len(pts)==best and len(set(pts))==best
        pointset=set(pts)
        assert not any(all(x in pointset for x in t) for t in all_triples)
        return len(transforms),len(orbits),best,nodes,pts
    best=0; best_set=0; nodes=0

    def indices(mask):
        while mask:
            bit=mask & -mask
            yield bit.bit_length()-1
            mask ^= bit

    def visit(options, conflicts, used, score):
        nonlocal best,best_set,nodes
        nodes+=1
        if score>best:
            best,best_set=score,used
        # Partition the remaining candidates into cliques of mutual conflicts.
        # Each clique contributes at most its heaviest orbit.
        remaining=options
        upper=score
        while remaining:
            clique=remaining
            first=True
            while clique:
                bit=clique & -clique
                i=bit.bit_length()-1
                if first: upper+=weights[i];first=False
                remaining^=bit
                clique &= remaining & conflicts[i]
        if upper<=best:return
        i=max(indices(options),key=lambda v: (conflicts[v]&options).bit_count()*weights[v]+weights[v])
        take=1<<i
        updated=conflicts.copy()
        for a,b in ternary[i]:
            updated[a]|=1<<b
            updated[b]|=1<<a
        visit(options&~(take|conflicts[i]),updated,used|take,score+weights[i])
        visit(options&~take,conflicts,used,score)

    visit((1<<len(classes))-1,pairs,0,0)
    pts=sorted(q for i in indices(best_set) for q in classes[i])
    assert best==len(pts)
    pointset=set(pts)
    assert not any(all(x in pointset for x in t) for t in all_triples)
    return len(transforms),len(orbits),best,nodes,pts


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('group',nargs='*',help='group names, by default all named groups')
    ap.add_argument('--witness',action='store_true',help='also display maximizers')
    args=ap.parse_args()
    ts=list(triples(list(product(range(7),repeat=3))))
    for name in args.group or list(GROUPS):
        order,orbits,m,nodes,pts=calculate(GROUPS[name],ts)
        print(name,order,orbits,m,nodes,flush=True)
        if args.witness:
            for p in pts:print(*p)

