import numpy as np
from math import pi,cos,sin
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from collections import Counter
import time
def raster(M,f,SS,ao=False):
    st=time.time()
    P=np.array([v.co[:] for v in M.vertices])
    N=np.array([v.normal[:] for v in M.vertices])
    F=np.array(f.faces)
    U=np.array(f.uv)
    s=int(1024*SS)
    xyz=np.zeros((s,s,3),dtype='f')
    norm=np.zeros_like(xyz)
    ID=np.full((s,s),-1,np.int32)
    conflicts=[]
    tree=BVHTree.FromPolygons(P.tolist(),F.tolist(),all_triangles=True)
    crosses=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(F[i])&set(F[j])]
    print('intersections',Counter((f.parts[i],f.parts[j]) for i,j in crosses))
    if crosses:
        open('tmp/overlap.log','w').write('\n'.join(str((i,j,f.parts[i],f.parts[j],*P[F[i]].mean(0).round(3).tolist())) for i,j in crosses))
    print('dimensions',P.min(0),P.max(0))
    for i,((a,b,c),l) in enumerate(zip(U*SS,F)):
        x,y=np.ceil(np.minimum(np.minimum(a,b),c)-.5).astype(int)
        x1,y1=np.floor(np.maximum(np.maximum(a,b),c)-.5).astype(int)
        if x>x1 or y>y1:continue
        dy,dx=np.mgrid[y:y1+1,x:x1+1]
        d1=b-a;d2=c-a
        det=d1[0]*d2[1]-d1[1]*d2[0]
        if abs(det)<1.e-6:print('null UV',i);continue
        h=dx+.5-a[0];v=dy+.5-a[1]
        wb=(d2[1]*h-d2[0]*v)/det
        wc=(d1[0]*v-d1[1]*h)/det
        wa=1-wb-wc
        mask=np.minimum(np.minimum(wb,wc),wa)
        m=mask>=-1e-6
        x=dx[m];y=dy[m]
        e=(ID[y,x]!=-1)&(mask[m]>1e-5)
        if e.any():conflicts.append((i,ID[y,x][e][0]))
        ID[y,x]=i
        w=np.stack([wa[m],wb[m],wc[m]],axis=1)
        xyz[y,x]=w@P[l];norm[y,x]=w@N[l]
    print('rasterized',s,(ID!=-1).mean(), 'uv conflicts',len(conflicts),conflicts[:10])
    assert not conflicts and not crosses
    norm/=np.maximum(1e-7,np.linalg.norm(norm,axis=2,keepdims=True))
    if ao:
        # cosine-weighted ambient visibility, temper the falloff for painted shadow
        dirs=[Vector((cos(2.4*i)*sin(np.arccos(1-2*(i+.5)/60)),sin(2.4*i)*sin(np.arccos(1-2*(i+.5)/60)),1-2*(i+.5)/60)) for i in range(60)]
        for o in dirs:o.freeze()
        lut=np.zeros((s,s),np.float32)
        cast=tree.ray_cast
        for y,x in zip(*np.where(ID>=0)):
            p=Vector(xyz[y,x]); n=Vector(norm[y,x])
            p=p+n*.003
            total=occ=0.
            for d in dirs:
                cosi=n.dot(d)
                if cosi<.045:continue
                total+=cosi
                t=cast(p,d,.46)[3]
                if t is not None:occ+=cosi*(1.-t/.46)**3
            lut[y,x]=occ/max(total,.01)
        np.save('tmp/ao.npy',dilate(lut,ID>=0,4))
        print('AO',time.time()-st)
        return
    from pigment import paint
    tex=np.zeros((s,s,3),'f')
    lut=np.load('tmp/ao.npy') if __import__('os').path.exists('tmp/ao.npy') else np.zeros((256,256))
    fac=s//len(lut)
    lookup=np.arange(s)/fac+.5/fac-.5
    frac=lookup%1
    a=np.clip(np.floor(lookup).astype(int),0,len(lut)-2)
    b=a+1
    lut=lut[:,a]*(1-frac)+lut[:,b]*frac
    lut=lut[a,:]*(1-frac[:,None])+lut[b,:]*frac[:,None]
    for name in dict.fromkeys(f.parts):
        wh=(np.array(f.parts)[ID]==name)&(ID>=0)
        y,x=np.where(wh)
        for i in range(0,len(x),200000):
            ix=(y[i:i+200000],x[i:i+200000])
            xy=(np.array([ix[1],ix[0]])+.5)/SS
            tex[ix]=paint(name,*xyz[ix].T,*norm[ix].T,*xy,lut[ix])
    if SS>1:
        tex=dilate(tex,ID>=0,SS)
        tex=tex.reshape(1024,SS,1024,SS,3).mean((1,3))
        mask=(ID>=0).reshape(1024,SS,1024,SS).any((1,3))
    else:mask=ID>=0
    print('paint',time.time()-st)
    return dilate(tex,mask,8)
def dilate(x,mask,steps):
    img=x.copy()
    img[~mask]=0.
    mask=mask.copy()
    for _ in range(steps):
        v=np.zeros(mask.shape,dtype='f')
        nxt=np.zeros_like(x)
        for d in [(-1,0),(1,0),(0,-1),(0,1)]:
            v+=np.roll(mask,d,axis=(0,1))
            nxt+=np.roll(img,d,axis=(0,1))
        q=(~mask)&(v>0)
        img[q]=nxt[q]/(v[q,None] if img.ndim==3 else v[q])
        mask|=q
    return img
