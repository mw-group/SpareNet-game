"""Small bilinear unlit z-buffer and independent verification render."""
import numpy as np
import sys
from PIL import Image
from math import radians,sin,cos
import form,paint,ink
def triangulate(m):
    P=m.p.copy();F=[];UV=[];tags=[]
    for f,uv,t in zip(m.f,m.uv,m.tags):
        tri=[[0,1,2]]
        if len(f)==4:
            a,b,c,d=P[f]
            tri=[[0,1,2],[2,3,0]] if np.linalg.norm(c-a)<np.linalg.norm(d-b) else [[0,1,3],[1,2,3]]
        for ids in tri:
            F.append(np.asarray(f)[ids]);UV.append(uv[ids]);tags.append(t)
    F=np.array(F);UV=np.array(UV);tags=np.array(tags)
    from collections import defaultdict
    edge=defaultdict(list)
    for idx,f in enumerate(F):
        for a,b in zip(f,np.roll(f,-1)):edge[min(a,b),max(a,b)].append((idx,1 if a<b else -1))
    sign=np.zeros(len(F),int)
    for i in range(len(F)):
        if sign[i]:continue
        sign[i]=1;q=[i]
        for j in q:
            for a,b in zip(F[j],np.roll(F[j],-1)):
                for k,s in edge[min(a,b),max(a,b)]:
                    if sign[k]:continue
                    sign[k]=s*sign[j]*(-1 if a<b else 1)
                    q.append(k)
        a,b,c=P[F[q]].transpose(1,0,2)
        if (sign[q]*(np.cross(b,c)*a).sum(1)).sum()<0:sign[q]*=-1
    F[sign<0]=F[sign<0,::-1];UV[sign<0]=UV[sign<0,::-1]
    A,B,C=P[F].transpose(1,0,2);N=np.zeros_like(P)
    n=np.cross(B-A,C-A);n/=np.linalg.norm(n,axis=1)[:,None]
    for i in range(3):np.add.at(N,F[:,i],n)
    N/=np.linalg.norm(N,axis=1)[:,None]
    return P,N,F,UV,tags
def bake(data):
    ink.wash=np.array(Image.open('concept.png'))[:,:,:3]@[.3,.57,.13]
    ink.grain=np.random.default_rng(451).normal(size=(256,256))
    pix=paint.raster(data,2)
    Image.fromarray((pix[::-1]*255+.5).astype('uint8')).save('tmp/ink.jpg',quality=99,subsampling=0)
def render(name,data,angle=0,elev=0,scale=1.67,ctr=(0,-.16,.75),w=492,h=950,dist=None,aa=2):
    w*=aa;h*=aa
    a,b=radians(angle),radians(elev)
    mat=np.array([[cos(a),sin(a),0],[sin(a)*sin(b),-cos(a)*sin(b),-cos(b)],[sin(a)*cos(b),-cos(a)*cos(b),sin(b)]])
    buf=np.full((h,w),-1e5);coords=np.zeros((h,w,2))
    for P,N,F,UV,tags in data:
        projected=(P*.001-ctr)@mat.T
        projected[:,:2]*=h/scale
        if dist:projected[:,:2]*=dist/(dist-projected[:,2:])
        projected[:,:2]+=[w/2,h/2]
        for tri,uv in zip(F,UV):
            T=projected[tri]
            q=T[:,:2]-.5
            a,b,c=q
            M=np.stack([a-c,b-c]).T
            det=np.linalg.det(M)
            if det>=-1e-8:continue
            x,y=np.maximum(0,np.ceil(q.min(0)).astype(int));X,Y=np.minimum([w-1,h-1],np.floor(q.max(0)).astype(int))
            if x>X or y>Y:continue
            jj,ii=np.mgrid[y:Y+1,x:X+1].reshape(2,-1)
            v=np.linalg.inv(M)@(np.stack([ii,jj])-c[:,None])
            v=np.array([*v,1-v.sum(0)]).T;z=v@T[:,2]
            sel=(v.min(1)>=-1e-7)&(buf[jj,ii]<z)
            if not sel.any():continue
            J,I=jj[sel],ii[sel]
            coords[J,I]=v[sel]@uv;buf[J,I]=z[sel]
    pix=np.zeros((h,w,4),np.uint8);mask=buf>-1e4
    u,v=coords[mask].T-.5;atlas=np.asarray(Image.open('tmp/ink.jpg')).astype(float)
    pix[mask,:3]=np.stack([ink.sample(chan,u,v) for chan in atlas.transpose(2,0,1)],axis=1)
    pix[mask,3]=255
    Image.fromarray(pix).resize((w//aa,h//aa),Image.Resampling.LANCZOS).save('tmp/'+name+'.png')
if __name__=='__main__':
    data=[triangulate(m) for m in [form.body(),form.stool()]]
    bake(data)
    for i,a in enumerate([0,90,180,-42,-90,135]):render('view'+str(i),data,a,0 if i<3 else 6,aa=1)
    render('face',data,-22,5,.53,(0,-.18,1.286),820,760)
