"""Sew unequal rows. Each stitch carries its own location in the original
pattern. Match columns first so that intact joint loops keep their quads.
"""
import numpy as np

def join(m,name,lo,hi,axis=1):
    i=j=0
    def emit(*corners):
        m.poly(name,[p for p,s,t in corners],[(s,t) for p,s,t in corners])
    while i+1<len(lo) or j+1<len(hi):
        a,b=lo[i],hi[j]
        x=lo[i+1] if i+1<len(lo) else None
        y=hi[j+1] if j+1<len(hi) else None
        if x and y and abs(x[axis]-y[axis])<1e-7 and abs(a[axis]-b[axis])<1e-7:
            if np.linalg.norm(m.V[a[0]]-m.V[y[0]]) <= np.linalg.norm(m.V[b[0]]-m.V[x[0]]):
                emit(a,x,y,b)
            else:
                emit(x,y,b,a)
            i+=1
            j+=1
        elif x and (not y or x[axis]+a[axis] < y[axis]+b[axis]):
            emit(a,x,b)
            i+=1
        else:
            emit(a,y,b)
            j+=1

def cloth(m,name,w,h,rings,steps,skip=None,open=False,trim=None,longer=()):
    """Shorten a circuit with trim[row] or span a straight run in longer.

    A run (row, start, end) skips the interior stations of that row.
    Indices can continue around the UV seam, leaving its two sides split.
    """
    m.sizes[name]=(w,h)
    trim=trim or {}
    n=len(rings[0])-int(open)
    # A longer strip runs along the seam, preserving the entire cross
    # section. Its ends meet their neighbours in three triangles.
    filled=set()
    for i,start,end in longer:
        for j in range(start,end+1):
            for r in (i-1,i,i+1):
                assert j%len(rings[r]) not in trim.get(r,()),(name,r,j)
        for j in range(start,end):
            u=j%n
            def column(k):
                rows=(i-1,i,i+1) if k in (start,end) else (i-1,i+1)
                return [(rings[r][k%len(rings[r])],(u+k-j)/n,steps[r]) for r in rows]
            join(m,name,column(j+1),column(j),2)
            for r in (i-1,i):
                assert (r,u) not in filled
                filled.add((r,u))
    for i,(a,b) in enumerate(zip(rings,rings[1:])):
        assert len(a)==len(b)
        def span(r,l,k):
            row=rings[r]
            assert l not in trim.get(r,()) and k not in trim.get(r,()),(name,r,l,k)
            return [(row[q%len(row)],q/n,steps[r]) for q in range(l,k+1) if q not in trim.get(r,())]
        l=0
        for k in range(n+1):
            if k==n or (i,k) in filled or skip and skip(i,k):
                if k>l:join(m,name,span(i,l,k),span(i+1,l,k))
                l=k+1
