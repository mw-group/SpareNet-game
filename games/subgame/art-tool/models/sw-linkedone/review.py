import numpy as np
from PIL import Image,ImageDraw
from math import cos,sin,radians
def proj(V,angle,elev):
    r=radians(angle);e=radians(elev)
    right=np.array([cos(r),sin(r),0.])
    eye=np.array([sin(r)*cos(e),-cos(r)*cos(e),sin(e)])
    return V@np.stack([right,np.cross(eye,right),eye],1)
def raster(V,F,uv,tex,angle,elev,width,height,bg=183,scale=None,mode='texture',aa=2):
    P=proj(V,angle,elev)
    if scale==None:scale=min(((width-22)/(np.ptp(P[:,0])+1e-9)),(height-20)/(np.ptp(P[:,1])+1e-9))
    P=(P-(P.max(0)+P.min(0))/2)*scale
    P[:,1]*=-1
    P[:,:2]+=[width/2,height/2]
    P*=aa;w=width*aa;h=height*aa
    zbuf=np.full((h,w),-1e6)
    canvas=np.zeros((h,w,3),np.uint8)+np.uint8(bg)
    T=P[F];N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])
    normal=N/np.maximum(1e-8,np.linalg.norm(N,axis=1,keepdims=True))
    rect=np.concatenate([np.maximum(0,np.floor(T[:,:,:2].min(1))),np.minimum([w,h],np.ceil(T[:,:,:2].max(1)))],axis=1).astype(int)
    for i in np.where(N[:,2]<-1e-5)[0]:
        l,t,r,b=rect[i]
        if l>=r or t>=b:continue
        A,B,C=T[i]
        Y=np.arange(t,b)[:,None]+.5-A[1];X=np.arange(l,r)+.5-A[0]
        U=((C[1]-A[1])*X-(C[0]-A[0])*Y)/N[i,2]
        Q=((B[0]-A[0])*Y-(B[1]-A[1])*X)/N[i,2]
        dep=A[2]+U*(B[2]-A[2])+Q*(C[2]-A[2])
        D=zbuf[t:b,l:r]
        mask=(U>=-1e-7)&(Q>=-1e-7)&(U+Q<=1.0000001)&(dep>D)
        if not mask.any():continue
        D[mask]=dep[mask]
        if mode=='texture':
            a,b1,c=uv[i]
            tx,ty=(a+U[mask,None]*(b1-a)+Q[mask,None]*(c-a)-.5).T
            x=tx.astype(int);y=ty.astype(int)
            dx=(tx-x)[:,None];dy=(ty-y)[:,None]
            col=(tex[y,x]*(1-dx)+tex[y,x+1]*dx)*(1-dy)+(tex[y+1,x]*(1-dx)+tex[y+1,x+1]*dx)*dy
        elif mode=='clay':
            col=np.clip(117+normal[i]@np.array([45,66,-60]),30,246)
        else:col=5
        canvas[t:b,l:r][mask]=col
    return Image.fromarray(canvas).resize((width,height),Image.Resampling.LANCZOS)
def contacts(V,F):
    T=V[F]
    lo=T.min(1);hi=T.max(1)
    both=(hi[:,None,0]>=lo[:,0])&(lo[:,None,0]<=hi[:,0])
    for d in [1,2]:both&=(hi[:,None,d]>=lo[:,d])&(lo[:,None,d]<=hi[:,d])
    i,j=np.where(both)
    m=~(F[i,:,None]==F[j,None,:]).any(axis=(1,2));i=i[m];j=j[m]
    A=T[i];B=T[j]; n=np.cross(B[:,1]-B[:,0],B[:,2]-B[:,0])
    dist=((A-B[:,:1])*n[:,None]).sum(2)
    cross=(dist*np.roll(dist,-1,axis=1))<0
    k,l=np.where(cross);q=(l+1)%3
    w=dist[k,l]/(dist[k,l]-dist[k,q])
    p=A[k,l]+(A[k,q]-A[k,l])*w[:,None]
    u=B[k]-p[:,None]
    hit=((np.cross(u,np.roll(u,-1,axis=1))*n[k,None]).sum(2)>0).all(1)
    return list(set(tuple(sorted(pair)) for pair in zip(i[k[hit]].tolist(),j[k[hit]].tolist())))
if __name__=='__main__':
    from garment import *
    import sys
    m=create()
    mode='clay' if 'clay' in sys.argv else 'texture'
    tex=None if mode=='clay' else np.array(Image.open('paint.jpg').convert('RGB'),float)
    import collections
    def check(V):
        hits=contacts(V,m.F)
        return collections.Counter(tuple(sorted([m.tags[m.F[i,0]],m.tags[m.F[j,0]]])) for i,j in hits)
    if 'all' in sys.argv:
        for n in ['rest','curl','roll','brace','reach','lies','crawls']:
            hits=collections.Counter()
            for t in range(0,dur.get(n,1),3 if n=='lies' else 1):
                V=m.V if n=='rest' else m.deform(pose(n,t))
                hits.update(check(V))
            print(n,hits)
        pairs=contacts(m.V,m.F)
        for i,j in pairs[:20]:print(i,m.F[i],j,m.F[j])
    cases=[('rest',0,0,17),('rest',0,45,21),('rest',0,90,10),('rest',0,135,35),('rest',0,180,35),('rest',0,-52,59),('rest',0,-90,20),('rest',0,90,89)]
    if 'moves' in sys.argv:
        cases=[(n,0,45,35) for n in ['brace','reach','roll','curl']]+[('crawls',t,40,30) for t in range(0,33,3)]
    w=740;h=445
    sheet=Image.new('RGB',(w*2,h*((len(cases)+1)//2)))
    for i,(n,t,a,e) in enumerate(cases):
        V=m.V if n=='rest' else m.deform(pose(n,t))
        sheet.paste(raster(V,m.F,m.uv,tex,a,e,w,h,198 if i%4<2 else 31,mode=mode),((i%2)*w,(i//2)*h))
    sheet.save('tmp/'+('moving' if 'moves' in sys.argv else mode)+'.png')
