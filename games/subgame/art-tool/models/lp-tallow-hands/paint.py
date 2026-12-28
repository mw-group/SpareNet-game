from forms import *
import numpy as np
from mathutils.bvhtree import BVHTree

clip=lambda t:np.clip(t,0,1)
def mix(a,b,t):
    t=np.asarray(t)[...,None]
    return a*(1-t)+np.asarray(b)*t
def bell(x,c,w):
    return np.exp(-((x-c)/w)**2)
def sample(data,u,v):
    xyz=data['xyz'];ts=data['ts']
    a=np.interp(u,ts,np.arange(len(ts)))
    i=np.minimum(a.astype(int),len(ts)-2);q=a-i
    b=v*xyz.shape[1]
    j=b.astype(int)%xyz.shape[1];r=b-np.floor(b)
    l=(j+1)%xyz.shape[1]
    def interp(g):
        return mix(g[i,j],g[i,l],r)
    def lerp(g):
        return mix(mix(g[i,j],g[i,l],r),mix(g[i+1,j],g[i+1,l],r),q)
    # angle weighted normals in atlas space
    dir=norm(np.diff(xyz,axis=0))
    t=norm(np.roll(xyz,-1,1)-np.roll(xyz,1,1))
    p=lerp(xyz)
    n=norm(np.cross(norm(interp(dir)),norm(lerp(t))))
    d=norm(np.concatenate((dir[0:1],dir))+np.concatenate((dir,dir[-1:])))
    smooth=norm(lerp(np.cross(d,t)))
    sgn=1 if np.mean(np.sum(np.cross(d,t)*(xyz-xyz.mean(1)[:,None,:]),axis=-1))>0 else -1
    n*=sgn;smooth*=sgn
    return p,n,smooth,a,i,q
from details import *

def occlusion(data,bvh,u,v):
    h,w=u.shape
    ny,nx=max(5,int(h/4)),max(6,int(w/4))
    V,U=np.mgrid[0:1:complex(0,ny),0:1:complex(0,nx)]
    p,fn,sn,*_=sample(data,U,V)
    n=norm(mix(fn,sn,.46))
    dirs=[]
    rays=62
    for k in range(rays):
        z=(k+.5)/rays*2-1
        a=k*2.39996
        dirs.append((sin(a)*sqrt(1-z*z),cos(a)*sqrt(1-z*z),z))
    d=np.array(dirs)
    out=[]
    for pos,no in zip((p+2.3*n).reshape(-1,3),n.reshape(-1,3)):
        o=0;origin=tuple(pos)
        for k,val in enumerate(no@d.T):
            if val<.075:continue
            t=bvh.ray_cast(origin,dirs[k],98)[3]
            if t is not None and t>1.5:o+=val/(1+.035*t)
        out.append(o*4/rays)
    a=np.reshape(out,(ny,nx))
    # periodic softening
    a=(4*a+np.roll(a,1,0)+np.roll(a,-1,0)+np.roll(a,1,1)+np.roll(a,-1,1))/8
    x=u*(nx-1);y=v*(ny-1)
    i=np.minimum(x.astype(int),nx-2);j=np.minimum(y.astype(int),ny-2)
    s=x-i;t=y-j
    return ((1-s)*a[j,i]+s*a[j,i+1])*(1-t)+((1-s)*a[j+1,i]+s*a[j+1,i+1])*t

def strip(data,u,v,bvh):
    style=data['style']
    p,fn,sn,a,i,q=sample(data,u,v)
    skin=style in ('digit','thumb','palm')
    n=norm(mix(fn,sn,.94 if skin or style=='sleeve' else .45))
    l=clip(n@norm([.35,-.47,.82])*.55+.52)
    h,w=u.shape
    grain=noise(u*w*.59,v*h*.59)
    cloud=noise(u*w*.064,v*h*.061)+.5*noise(u*w*.124,v*h*.119)
    brush=noise(u*w*.089,v*h*.32+.8*cloud)
    if style=='sleeve':rgb=fabric(u,v,a,l,grain,cloud,brush)
    elif skin:rgb=flesh(data,u,v,p,n,a,l,grain,cloud,brush)
    elif style=='bead':rgb=ramp(.76+.26*l,brass)
    else:rgb=metalwork(data,u,v,a,i,q,p,n,sn,l,grain,cloud,brush)
    if bvh and style not in ['bead','cable','sleeve','rail']:
        ao=occlusion(data,bvh,u,v)
        if data['tags']:
            ao*=np.where(np.array([t.startswith('lit') for t in data['tags']])[i],.1,1.)
        rgb*=1-clip(ao[...,None]*([.81,1.02,1.14] if skin else [1.07,1.12,1.03]))*.93
    return rgb

def bake(ms,ao):
    tex=np.zeros((1024,1024,3),np.float32)+[40,35,40]
    trees={}
    if ao:
        for m in ms[::-1]:
            b=BVHTree.FromPolygons(m.v,[f for _,f,*_ in m.faces])
            for part,f,key,_ in m.faces:
                trees[key]=b
    for key,data in atlas.items():
        x,y,w,h,r=data['rect']
        v,u=np.mgrid[0:h,0:w]
        u=clip((u-5.5)/(w-12));v=clip((v-5.5)/(h-12))
        rgb=disk(data['style'],u,v) if data.get('disk') else strip(data,u,v,trees.get(key))
        if r:rgb=rgb.transpose(1,0,2)
        tex[y:y+rgb.shape[0],x:x+rgb.shape[1]]=rgb
    harmonize(tex,ms[0])
    assert np.isfinite(tex).all()
    return np.clip(tex,0,255)

def harmonize(tex,m):
    # Match the diffuse tone across the irregular webs at the base of the fingers.
    from studio import tuv
    pairs={}
    changes={}
    for part,f,key,uv in m.faces:
        if part!='hands' or key in ['coat','tips','sleeve_end']:continue
        for j,b in enumerate(f):
            a=f[j-1]
            edge=tuple(sorted((a,b)))
            line=np.array([tuv(key,*uv[j-1]),tuv(key,*uv[j])])*1024-.5
            if b<a:line=line[::-1]
            if edge not in pairs:
                pairs[edge]=key,line
                continue
            other,old=pairs[edge]
            if np.linalg.norm(old-line)<1e-3:continue
            for k,A,B in [(key,line,old),(other,old,line)]:
                x,y,w,h,r=atlas[k]['rect']
                if r:w,h=h,w
                l,t=np.maximum([x,y],np.floor(A.min(0)-12)).astype(int)
                R,bm=np.minimum([x+w,y+h],np.ceil(A.max(0)+13)).astype(int)
                v,u=np.mgrid[t:bm,l:R]
                p=np.stack([u,v],-1)
                q=clip(((p-A[0])@(A[1]-A[0]))/max(1e-4,np.sum((A[1]-A[0])**2)))
                on=A[0]+q[...,None]*(A[1]-A[0])
                that=B[0]+q[...,None]*(B[1]-B[0])
                dist=np.linalg.norm(p-on,axis=-1)
                weight=bell(dist,0,6.5)
                def read(points):
                    x,y=np.rint(points).astype(int).transpose(2,0,1)
                    return tex[y,x]
                delta=.5*(read(that)-read(on))*weight[...,None]
                changes.setdefault(k,[]).append((np.s_[t:bm,l:R],delta,weight))
    total=np.zeros_like(tex);weights=np.zeros(tex.shape[:2])
    for changeset in changes.values():
        for sub,delta,weight in changeset:
            total[sub]+=delta;weights[sub]+=weight
    tex+=total/np.maximum(weights,1)[...,None]
