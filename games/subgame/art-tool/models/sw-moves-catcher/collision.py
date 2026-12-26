from asset import *
from mathutils.bvhtree import BVHTree
from collections import defaultdict,Counter
def part(f):
    n=list(B)[W[f].sum(0).argmax()]
    if n.startswith('hair'):return 'hair'
    if n.startswith(('hand','fingers','thumb')):return 'palm'+n[-1]
    if n.startswith('fore'):return n
    if n.startswith('arm'):return 'upper'+n[-1]
    if n.startswith('shoulder'):return 'socket'+n[-1]
    if n.startswith(('head','jaw')):return 'head'
    if n.startswith(('neck','spine','chest')):return 'core'
    if n=='hips':return 'belt'
    if n in ['apron','skirtB']:return 'train' if n=='skirtB' else n
    if n.startswith(('foot','toe')):return 'boot'+n[-1]
    return n
tags=[part(f) for f in F]
fs=FV.tolist()
sets=[set(f) for f in fs]
def hits(q):
    tree=BVHTree.FromPolygons(q[index].tolist(),fs,all_triangles=True)
    return [(i,j) for i,j in tree.overlap(tree) if i<j and not sets[i]&sets[j]]
def summary(Q,times):
    pairs=defaultdict(list)
    for t,q in zip(times,Q):
        cy=Counter(tuple(sorted([tags[i],tags[j]])) for i,j in hits(q))
        for k,count in cy.items():pairs[k].append((t,count))
    return pairs
