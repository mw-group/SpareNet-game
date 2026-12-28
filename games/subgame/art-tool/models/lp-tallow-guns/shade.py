"""Diffuse contact bake in the shared parameterization, with light from the
coloured glass. Samples on repeated panels are averaged across all six props."""
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import math
def contact(models,layouts,bitmap):
    n=384
    directions=[]
    for i in range(60):
        z=(i+.5)*2/60-1
        a=math.sqrt(1-z*z)
        t=i*math.pi*(3-math.sqrt(5))
        directions.append(Vector((math.sin(t)*a,z,math.cos(t)*a)))
    taps={k:np.zeros((math.ceil(h*(n/1024)),math.ceil(w*(n/1024)),3),'f') for k,(x,y,w,h,r) in layouts.items()}
    for N,F in models.items():
        tree=BVHTree.FromPolygons([p for f in F for p in f[0]],[(3*i,3*i+1,3*i+2) for i in range(len(F))],all_triangles=True)
        glass=[f[3] and f[2] not in ('gauge','bead') for f in F]
        dist=51 if N.startswith('p-ammo') else 42 if N=='gun-arc' else 29
        for points,st,k,l in F:
            if l or k in ('dark','bore','butt','pin','crimp','felt'):continue
            layer=taps[k]
            H,W=layer.shape[:2]
            a,b,c=np.asarray(st)[:,::-1 if layouts[k][4] else 1]*[W,H]-.5
            bb=b-a;cc=c-a
            det=bb[0]*cc[1]-cc[0]*bb[1]
            if abs(det)<1e-5:continue
            x0=max(0,math.ceil(min(a[0],b[0],c[0])))
            x1=min(W,math.floor(max(a[0],b[0],c[0]))+1)
            y0=max(0,math.ceil(min(a[1],b[1],c[1])))
            y1=min(H,math.floor(max(a[1],b[1],c[1]))+1)
            if x0>=x1 or y0>=y1:continue
            y,x=np.mgrid[y0:y1,x0:x1]
            u=((x-a[0])*cc[1]-(y-a[1])*cc[0])/det
            v=((y-a[1])*bb[0]-(x-a[0])*bb[1])/det
            use=(u>=0)&(v>=0)&(u+v<=1)
            A,B,C=map(Vector,points)
            normal=(B-A).cross(C-A).normalized()
            dirs=[(d,normal.dot(d)) for d in directions if normal.dot(d)>.01]
            total=sum(w for d,w in dirs)
            if total==0:continue
            for j,i,fu,fv in zip(y[use],x[use],u[use],v[use]):
                start=A+normal*.19+(B-A)*fu+(C-A)*fv
                ao=spark=0
                for ray,w in dirs:
                    _,_,id,d=tree.ray_cast(start,ray,dist)
                    if id is None:continue
                    touch=w*(1-d/dist)
                    if glass[id]:spark+=touch
                    else:ao+=touch
                layer[j,i,0]+=ao/total
                layer[j,i,1]+=spark/total
                layer[j,i,2]+=1
    def blurred(a):
        e=np.pad(a,((1,1),(1,1),(0,0)),mode='edge')
        b=e[1:-1]*2+e[:-2]+e[2:]
        return (b[:,1:-1]*2+b[:,:-2]+b[:,2:])*.0625
    for name,t in taps.items():
        X,Y,w,h,turn=layouts[name]
        a=blurred(blurred(t))
        a=a[:,:,:2]/np.maximum(.03,a[:,:,2:3])
        H,W=a.shape[:2]
        y,x=np.mgrid[0:h,0:w]
        x=np.clip((x+.5)*W/w-.5,0,W-1.001)
        y=np.clip((y+.5)*H/h-.5,0,H-1.001)
        j,i=y.astype(int),x.astype(int)
        u=(x-i)[...,None];v=(y-j)[...,None]
        q=(a[j,i]*(1-u)+a[j,i+1]*u)*(1-v)+(a[j+1,i]*(1-u)+a[j+1,i+1]*u)*v
        ao=np.minimum(.84,q[:,:,0:1])
        glow=np.minimum(.7,q[:,:,1:])
        tile=bitmap[Y:Y+h,X:X+w]
        result=tile*(1-ao*[1.04,1.09,.95])+ao*[16,8,15]+glow*[-29,85,117]
        bitmap[Y-5:Y+h+5,X-5:X+w+5]=np.pad(np.clip(result,0,255),((5,5),(5,5),(0,0)),mode='edge')
    return bitmap
