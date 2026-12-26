"""Flat colour proofs and geometric checks, independent of display hardware."""
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from math import sin,cos,radians
from form import *
def hits(m,P=None,verbose=0):
    # Sweep triangle box pairs and test edges against opposite faces.
    if P is None:P=m.P
    T=m.T;Q=P[T];lo=Q.min(1);hi=Q.max(1)
    o=np.argsort(lo[:,2])
    ri=np.searchsorted(lo[o,2],hi[o,2],side='right')
    count=ri-np.arange(len(o))-1
    i=np.repeat(o,count)
    j=o[np.arange(len(i))+np.repeat(ri-count.cumsum(),count)]
    use=(lo[i,0]<hi[j,0])&(lo[j,0]<hi[i,0])&(lo[i,1]<hi[j,1])&(lo[j,1]<hi[i,1])
    i=i[use];j=j[use]
    use=~(T[i,:,None]==T[j,None,:]).any((1,2))
    i=i[use];j=j[use]
    def intersects(i,j):
        a,b,c=Q[i].transpose(1,0,2)
        n=np.cross(b-a,c-a)
        d=((Q[j]-a[:,None])*n[:,None]).sum(-1)
        hit=np.zeros(len(i),bool)
        for k in range(3):
            ok=np.where((d[:,k]*d[:,k-1]<0))[0]
            t=d[ok,k-1]/(d[ok,k-1]-d[ok,k])
            p=Q[j[ok],k-1]*(1-t[:,None])+Q[j[ok],k]*t[:,None]
            s=np.ones(len(ok),bool)
            for u,w in ((a,b),(b,c),(c,a)):
                s&=(np.cross(w[ok]-u[ok],p-u[ok])*n[ok]).sum(1)>0
            hit[ok]|=s
        return hit
    h=intersects(i,j)|intersects(j,i);i=i[h];j=j[h]
    tags=Counter(zip(m.labels[i].tolist(),m.labels[j].tolist()))
    if verbose:
        print('hits',len(i),tags)
        for a,b in list(zip(i,j))[:verbose]:print(m.labels[a],m.labels[b],T[a],T[b],m.U[a,:,1].min(),m.U[b,:,1].min(), Q[a].mean(0).round(3),Q[b].mean(0).round(3))
    return i,j
def sample(P,T,sz,zbuffer=True):
    # Parallel batches of screen-space barycentrics
    a,b,c=P[T,:2].transpose(1,0,2)
    e=b-a;f=c-a;det=e[:,0]*f[:,1]-e[:,1]*f[:,0]
    low=np.maximum(0,np.ceil(np.minimum(np.minimum(a,b),c))).astype(int)
    high=np.minimum(np.array(sz)-1,np.floor(np.maximum(np.maximum(a,b),c))).astype(int)
    w,h=(high-low+1).clip(0).T
    use=np.where((w*h>0)&(abs(det)>1e-9))[0]
    group=np.cumsum((w*h)[use])//1200000
    for g in np.unique(group):
        idx=use[group==g]
        l=(w*h)[idx];i=np.repeat(idx,l)
        n=np.arange(len(i))-np.repeat(l.cumsum()-l,l)
        x=low[i,0]+n%w[i];y=low[i,1]+n//w[i]
        dx=x-a[i,0];dy=y-a[i,1]
        u=(dx*f[i,1]-dy*f[i,0])/det[i];q=(dy*e[i,0]-dx*e[i,1])/det[i]
        ok=(u>=-1e-7)&(q>=-1e-7)&(u+q<=1.0000001)
        yield x[ok],y[ok],i[ok],np.stack([1-u[ok]-q[ok],u[ok],q[ok]],axis=1)
def interp(data,w):
    return np.einsum('ij,ijk->ik',w,data)
def linear(tex,x,y):
    x=x.clip(0,tex.shape[1]-1.0001);y=y.clip(0,tex.shape[0]-1.0001)
    i=x.astype(int);j=y.astype(int)
    return mix(mix(tex[j,i],tex[j,i+1],x-i),mix(tex[j+1,i],tex[j+1,i+1],x-i),y-j)
def camera(a,h=7):
    a=radians(a);h=radians(h)
    front=v(sin(a),cos(a),0)
    return np.array([v(cos(a),-sin(a),0),front*sin(h)-Z*cos(h),front*cos(h)+Z*sin(h)]).T
def geom(models):
    return np.vstack([m.P for m in models]),np.vstack([m.T+start for m,start in zip(models,np.cumsum([0]+[len(m.P) for m in models]))])
def draw(P,T,uv=None,tex=None,angle=0,el=7,size=(500,600),bg=161,aa=2,ppm=None,offset=(0,0),centre=None,mask=False):
    Q=P@camera(angle,el)
    w,h=np.array(size)*aa
    bounds=Q[:,:2].min(0),Q[:,:2].max(0)
    if ppm is None:ppm=.92*min(np.array(size)/np.maximum(bounds[1]-bounds[0],.001))
    if centre is None:centre=np.mean(bounds,0)
    Q[:,:2]=(Q[:,:2]-centre)*ppm*aa+v(w,h)/2+np.array(offset)*aa
    a,b,c=(P@camera(angle,el))[T].transpose(1,0,2);n=np.cross(b-a,c-a)
    nz=n[:,2]/np.maximum(np.linalg.norm(n,axis=1),1e-10)
    # Modeling space is left-handed relative to Blender.
    surf=np.where(nz>0)[0]
    if tex is None:
        val=np.maximum(0,nz*125-n[:,1]/np.linalg.norm(n,axis=1)*60)+50
    buf=np.full((h,w),-np.inf)
    img=np.full((h,w),bg,'uint8')
    for x,y,i,weight in sample(Q,T[surf],(w,h)):
        j=surf[i]
        z=(Q[T[j],2]*weight).sum(1)
        np.maximum.at(buf,(y,x),z)
        ok=z>=buf[y,x]
        if tex is not None:
            u,t=interp(uv[j[ok]],weight[ok]).T
            color=linear(tex,u-.5,t-.5)
        else:color=val[j[ok]]
        img[y[ok],x[ok]]=np.clip(color,0,255)
    res=Image.fromarray(img).resize(size,Image.Resampling.LANCZOS)
    if mask:return res,Image.fromarray(np.uint8(np.isfinite(buf))*255).resize(size,Image.Resampling.LANCZOS)
    return res
def turn(P,T,uv=None,tex=None,out='tmp/sculpt.png'):
    sheet=Image.new('L',(1800,1250),135)
    for a,x,y,w,h,bg in [(0,0,0,460,680,168),(90,460,0,880,680,160),(180,1340,0,460,680,168),(35,0,680,600,570,12),(138,600,680,600,570,30),(-58,1200,680,600,570,201)]:
        sheet.paste(draw(P,T,uv,tex,a,8,(w,h),bg), (x,y))
    sheet.save(out)
if __name__=='__main__':
    m=body();hits(m,verbose=25);turn(*geom([m,milk()]))
