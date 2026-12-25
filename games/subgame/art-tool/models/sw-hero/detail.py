# Tighten the fringe over the temples by pulling locks out of the existing hair surface
def locks(m):
    for j in (0,2,3,5,9,11,13,15,17,19,22,24,26,27):
        a=14*28+j;b=14*28+(j+1)%28
        i=next(i for i,f in enumerate(m.f) if a in f and b in f and max(f)>=420)
        f=m.f.pop(i);uv=np.array(m.tex.pop(i));m.group.pop(i)
        p,q=m.p[a],m.p[b]
        h=(p+q)*.5
        t=j*2*pi/28
        depth=[16,21,26,17][j%4]
        if j in (0,2,27):depth=11
        if j==3:depth=22
        d=unit(v(h[0],h[1],0))
        pt=h+d*8+v(8 if j in (0,2,3,26,27) else (7 if h[0]>0 else -8),-3,-depth)
        if j in (5,22):pt[1]+=4
        tip=m.pt(pt,'head')
        mid=(np.mean(uv,0)*.72+(uv[f.index(a)]+uv[f.index(b)])*.14)
        for l in range(3):
            r=(l+1)%3
            m.face([f[l],f[r],tip],[uv[l],uv[r],mid],'crow')
locks(models['head'])
