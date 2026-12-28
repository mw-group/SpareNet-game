import numpy as np
import model as m
def check(me,tree):
    from mathutils import Vector
    from mathutils.geometry import closest_point_on_tri
    p=np.array(m.verts)
    f=np.array(m.faces)
    a,b,c=p[f].transpose(1,0,2)
    def norm(x):return x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-8)
    n=np.array([a.normal[:] for a in me.polygons])
    hits=[]
    neighbours=[set() for k in p]
    for F in f:
        for I in F:neighbours[I].update(F)
    lo=p[f].min(1)-4.01;hi=p[f].max(1)+4.01
    def where(i):return m.tags[i]+str(np.round(np.mean(m.field[i],axis=0),1))
    for i,u in enumerate(p):
        if not neighbours[i]:continue
        for j in np.flatnonzero(((u>=lo)&(u<=hi)).all(1)):
            if any(k in neighbours[i] for k in f[j]):continue
            d=(closest_point_on_tri(Vector(u),Vector(a[j]),Vector(b[j]),Vector(c[j]))-Vector(u)).length
            if d<=4:
                hits.append((round(d,2),round(float(np.dot(me.vertices[i].normal,n[j])),2),np.round(u),where(j)))
    print('4mm',len(hits))
    for h in hits[:16]:print(h)
    thin=[]
    for i,mid in enumerate((a+b+c)/3):
        hit=tree.ray_cast(Vector(mid-.2*n[i]),-Vector(n[i]),7.8)
        if hit[2]!=None and not set(f[i])&set(f[hit[2]]) and n[hit[2]]@n[i]<-.6:
            thin.append((round(hit[3],2),where(i),where(hit[2])))
    print('8mm',len(thin),thin[:16])
