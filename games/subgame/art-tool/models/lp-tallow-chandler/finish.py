import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import sin,cos,sqrt
import sculpture as S
def distribute(mesh):
    # Hemisphere visibility of the original continuous manifold
    N=104
    pattern=[]
    for i in range(N):
        t=(i+.5)/N
        angle=i*2.39996323
        pattern.append((cos(angle)*sqrt(t),sin(angle)*sqrt(t),sqrt(1-t)))
    tree=BVHTree.FromPolygons(S.v,[f[0] for f in S.faces],all_triangles=True)
    mult=[]
    for i,p in enumerate(S.v):
        n=mesh.vertices[i].normal
        n=Vector((n.x,-n.y,-n.z)).normalized()
        U=n.orthogonal().normalized()
        V=n.cross(U)
        org=Vector(p)+n*.9
        oc=0
        for x,y,z in pattern:
            hit=tree.ray_cast(org,U*x+V*y+n*z,142)
            if hit[0] is not None:oc+=(1-hit[-1]/142)**1.35
        oc/=N
        tx,tz,ty=p
        high=(1-oc)**.4
        oc=min(.8,oc)
        # warm overhead key; bounced light from the pool below
        light=1.016-.147*n.z+.034*n.y-.028*n.x
        if ty<300:
            light=1.022-.091*n.z+.018*n.y
        light=min(1.14,light)
        if ty<90:light+=.04
        gain=np.array([light,light,light])*(1-oc*np.array([.54,.69,.67]))
        mult.append(gain)
    return np.array(mult)
def coords(f):
    x,y,w,h=S.charts[f[1]]
    return np.array([np.array((x+u[0]*w,y+u[1]*h)) for u in f[2]])
def shade(atlas,mesh):
    mult=distribute(mesh)
    gain=np.ones_like(atlas)
    for f in S.faces:
        if f[3]=='glow':continue
        xy=coords(f)
        x,y=np.floor(xy.min(0)).astype(int)
        u,t=np.ceil(xy.max(0)).astype(int)
        j,i=np.mgrid[y+.5:t,x+.5:u]
        w=np.dstack((i,j,np.ones_like(i)))@np.linalg.inv(np.column_stack([xy,np.ones(3)]))
        inside=w.min(2)>-.0001
        gain[y:t,x:u][inside]=w[inside]@mult[f[0]]
    light=atlas*gain
    # Gently compress the brightest pigments
    bright=np.maximum(light-229,0)
    return light-bright*.57
def weld(atlas):
    # Blend the last few texels across the parametric charts.
    lines={}
    for f in S.faces:
        p=coords(f)
        for k in range(3):
            i,j=f[0][k-1],f[0][k]
            a,b=p[k-1],p[k]
            if i>j:i,j,a,b=j,i,b,a
            lines.setdefault((i,j),[]).append((a,b,f[1]))
    out=atlas.copy()
    best=np.full((1024,1024),1e6)
    def at(pt):
        x,y=pt.T
        return atlas[y.astype(int),x.astype(int)]
    for e,((a,b,n),(c,d,m)) in lines.items():
        if np.allclose(a,c) and np.allclose(b,d):continue
        if 'fire' in m or 'fire' in n:continue
        brush=6.
        if 'boot' in m or 'boot' in n or 'lining' in n or 'lining' in m:brush=2.
        if m=='coat' and n=='skirt' or n=='coat' and m=='skirt':brush=2
        if 'digit' in m or 'digit' in n:brush=4.5
        for A,B,M,C,D,N in [(a,b,n,c,d,m),(c,d,m,a,b,n)]:
            x,y,w,h=S.charts[M]
            r,s,k,l=S.charts[N]
            x0,y0=np.maximum(np.floor(np.minimum(A,B)-brush).astype(int),[x,y])
            x1,y1=np.minimum(np.ceil(np.maximum(A,B)+brush).astype(int),[x+w,y+h])
            Y,X=np.mgrid[y0:y1,x0:x1]
            rel=np.dstack((X+.5,Y+.5))-A
            t=np.clip((rel@(B-A))/np.dot(B-A,B-A),0.,1.)
            dist=np.linalg.norm(rel-t[:,:,None]*(B-A),axis=2)
            keep=(dist<=brush)&(dist<best[Y,X])
            if not np.any(keep):continue
            xx,yy=X[keep],Y[keep]
            pct=t[keep][:,None]
            best[yy,xx]=dist[keep]
            rt=np.clip(dist[keep,None]/brush,0.,1.)
            rt=1-rt*rt*(3-2*rt)
            h1=at(np.clip(A+(B-A)*pct,[x+.51,y+.51],[x+w-.51,y+h-.51]))
            h2=at(np.clip(C+(D-C)*pct,[r+.51,s+.51],[r+k-.51,s+l-.51]))
            col=atlas[yy,xx]
            out[yy,xx]=col*(1-rt)+rt*(h1+h2)*.5
    for k,(x,y,w,h) in S.charts.items():
        reg=out[y:y+h,x:x+w]
        out[y-6:y+h+6,x-6:x+w+6]=np.pad(reg,((6,6),(6,6),(0,0)),'edge')
    return out
