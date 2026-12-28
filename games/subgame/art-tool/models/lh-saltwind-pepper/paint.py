import bpy,math,os,time
import numpy as np
from collections import defaultdict
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from math import pi
def raster(P,N,T,n):
    # Generate pixel footprints and barycentric interpolants in batches per chart.
    w=n*1024
    parts=defaultdict(list)
    mask=np.zeros(w*w,np.uint8)
    labels=np.zeros(w*w,np.int32)
    for it,(ids,uv,k) in enumerate(T):
        a,b,c=np.array(uv)*n
        e=b-a
        f=c-a
        det=e[0]*f[1]-e[1]*f[0]
        if abs(det)<1e-6: print('degenerate UV',k,uv); continue
        x0,y0=np.floor(np.minimum(np.minimum(a,b),c)).astype(int)
        x1,y1=np.ceil(np.maximum(np.maximum(a,b),c)).astype(int)
        v,u=np.ogrid[y0:y1,x0:x1]
        u=u+.50037-a[0]
        v=v+.50011-a[1]
        s=(u*f[1]-v*f[0])/det
        t=(v*e[0]-u*e[1])/det
        ok=(s>=0)&(t>=0)&(s+t<1)
        yy,xx=np.nonzero(ok)
        if not len(yy):continue
        ij=(yy+y0)*w+(xx+x0)
        mask[ij]+=1
        labels[ij]=it
        s=s[ok].astype('f')
        t=t[ok].astype('f')
        coeff=np.stack([1-s-t,s,t],1)
        parts[k].append((it,ij,coeff))
    print('coverage',np.mean(mask>0),'overlap',np.sum(mask>1))
    for j in np.unique(labels[mask>1])[:10]:print('overlap',T[j])
    for k,items in parts.items():
        batches=[]
        for i,address,coeff in items:
            ids=T[i][0]
            batches.append((address,coeff@P[ids],coeff@N[ids]))
            if sum(len(x[0]) for x in batches)>=200000:
                yield k, *(np.concatenate(xx) for xx in zip(*batches))
                batches=[]
        if batches:yield k, *(np.concatenate(xx) for xx in zip(*batches))

def ao(P,N,T):
    # Two-scale contact shadow. Accumulate cosine-weighted rays on the sculpt.
    bvh=BVHTree.FromPolygons(P,[t[0] for t in T],all_triangles=True)
    ao=[]
    m=160
    w=np.arange(m)+.5
    z=1-2*w/m
    x=np.sqrt(1-z*z)
    d=rgb(x*np.cos(w*2.39996323),x*np.sin(w*2.39996323),z)
    for p,n in zip(P,N):
        dots=d@n
        start=Vector(p+n*.006)
        s=0
        for v,weight in zip(d[dots>0],dots[dots>0]):
            dist=bvh.ray_cast(start,Vector(v),1.4)[-1]
            if dist:s+=weight*(.25/(1+dist*2)+.75/(1+dist*7))
        ao.append(min(1,4*s/m))
    return np.array(ao)
def check(P,T):
    bvh=BVHTree.FromPolygons(P,[t[0] for t in T],all_triangles=True)
    hits=[(i,j) for i,j in bvh.overlap(bvh) if i<j and not set(T[i][0])&set(T[j][0])]
    print('intersections',len(hits))
    for i,j in hits[:4]: print(T[i][2],T[j][2],P[T[i][0]].round(3),P[T[j][0]].round(3))
def sat(x):return np.clip(x,0,1)
def rgb(*a):return np.stack(np.broadcast_arrays(*a),axis=-1)
def mix(a,b,t):
    return a+(np.asarray(b,dtype='f')-a)*np.asarray(t,dtype='f')[...,None]
def paint(P,N,T,draft):
    check(P,T)
    N=np.column_stack((N,ao(P,N,T)))
    n=1 if draft else 3
    m=1024*n
    pixels=np.zeros((m*m,4),np.float32)
    for k,idx,pos,norm in raster(P.astype('f'),N.astype('f'),T,n):
        u,v=(idx%m+.5).astype('f')/n,(idx//m+.5).astype('f')/n
        occ=norm[:,3]
        norm=norm[:,:3]
        norm=norm/np.maximum(.0001,np.linalg.norm(norm,axis=1))[:,None]
        if draft:
            x,y,z=pos.T
            c=np.array([239,57,33],dtype='f')
            if k=='body':
                c=mix(c,[241,221,186],((abs(z-.05*y)<.114)|(y< -2.84)))
                c=mix(c,[55,141,194],(y>-1.16)&(y<1.41)&(z>.415)&(abs(y-.32)>.06))
            if k in ('wing','under','fin','stab'):c=mix(c,[255,222,185],(abs(x)>3.10)|(z>1.04)|((abs(x)>1.01)&(y>2)))
            if k=='light':c=mix(c,[24,239,182],x<0)
            col=c*(.73+.28*norm[:,2:3]-.14*norm[:,1:2]+.08*norm[:,0:1])
        else:
            from liveries import brush
            col=brush(k,u,v,pos,norm,occ)
        pixels[idx,:3]=col
        pixels[idx,3]=1
    pix=pixels.reshape(1024,n,1024,n,4).sum(axis=(1,3))
    active=pix[:,:,3]>0
    pix[active,:3]/=pix[active,3:4]
    c=pix[:,:,:3]
    for a in range(16):
        count=np.zeros(active.shape,np.float32)
        new=np.zeros_like(c)
        for delta in [(0,-1),(0,1),(-1,0),(1,0)]:
            new+=np.roll(c,delta,axis=(0,1))
            count+=np.roll(active,delta,axis=(0,1))
        add=(count>0)&~active
        c[add]=new[add]/count[add,None]
        active|=add
    # Lightly accentuate painted lines before bilinear filtering.
    c[~active]=[141,39,31]
    adjacent=sum(np.roll(c,d,axis=a) for a in (0,1) for d in (1,-1))
    c+=np.clip(.32*(c-adjacent*.25),-9,9)
    c[:]=np.clip(c/255,0,1)
    c[:]=np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)
    pix[:,:,3]=1
    im=bpy.data.images.new('Lacquer',width=1024,height=1024,alpha=False,float_buffer=True)
    im.pixels.foreach_set(pix.ravel())
    sc=bpy.context.scene
    sc.view_settings.view_transform='Standard'
    sc.render.dither_intensity=0
    settings=sc.render.image_settings
    settings.file_format='JPEG'
    settings.color_mode='RGB'
    settings.quality=100
    fn=os.path.abspath('tmp/Pepper.jpg')
    im.save_render(fn,scene=sc)
    settings.file_format='PNG'
    return bpy.data.images.load(fn)
