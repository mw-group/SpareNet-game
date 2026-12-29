from surface import *
import sys,os,time
import pigment
from PIL import Image
def unit(v):
 return v/np.maximum(1.e-6,np.linalg.norm(v,axis=-1,keepdims=True))
def bake(size):
 time0=time.time()
 pigment.images={n:np.array(Image.open('paint/'+n+'.png').convert('RGB')) for n in ['materials','portrait','jacket','shell','back','denim','seat']}
 ao=np.load('tmp/rays.npz')
 V,W,C,F,L=assemble();pack(C)
 # angle-weighted normals of the target cage
 lf=np.array(F);vn=np.zeros_like(V)
 for i in range(3):
  a,b,d=[V[lf[:,(i+j)%3]] for j in range(3)]
  w=unit(b-a);v1=unit(d-a)
  np.add.at(vn,lf[:,i],unit(np.cross(w,v1))*np.arccos(np.clip((w*v1).sum(1),-1,1))[:,None])
 vn=unit(vn)
 for m in [0,1]:
  pixels=np.zeros((3,size,size,3),np.uint8)
  pixels[1,:]=[128,128,255];pixels[2,:]=[255,155,0]
  for ci,c in enumerate(C):
   if c['material']!=m:continue
   x,y,w,h=c['rect']
   s=size/4096
   ax=int(np.floor((x-9)*s));bx=int(np.ceil((x+w+9)*s))
   ay=int(np.floor((y-9)*s));by=int(np.ceil((y+h+9)*s))
   u=clip01(((np.arange(ax,bx)+.5)/s-x)/w)
   t=clip01(((np.arange(ay,by)+.5)/s-y)/h)
   r=np.interp(t,c['v'],np.arange(len(c['v']))).astype('f')
   b=np.interp(u,c['u'],np.arange(len(c['u']))).astype('f')
   U,T=np.meshgrid(u,t);J,I=np.meshgrid(b,r)
   # The dense parametric surface is evaluated directly at texel centers.
   # Each tile is a high-resolution sculpt. Transfer by the known correspondence.
   P=sculpt(c,r,b)
   A=spline(spline(ao['arr_%d'%ci],b*2,1,.065),r*2,0,.065)
   color,shade,height,rough,metal=pigment.shade(c,P,J,I,U,T)
   occ=np.clip(A,.2,1)
   if s==1:
    du=np.gradient(P,axis=1);dv=np.gradient(P,axis=0)
    nu=unit(du);nv=unit(dv)
    N=unit(np.cross(nu,nv))*(-1 if c['flip'] else 1)
    # signed normal curvature from the high subdivision limit
    def bend(axis,D):
     span=max(2,min(23,int(s*w/c['w']*5)))
     t=np.roll(D,span,axis=axis)-np.roll(D,-span,axis=axis)
     return np.sum(N*t,axis=-1)
    curve=np.clip(bend(0,nv)+bend(1,nu),-.95,.94)
    guard=np.minimum.reduce([U*w,T*h,(1-U)*w,(1-T)*h])
    curve*=np.clip(guard/16,0,1)
    H=P+height[...,None]*N
    # normal bake for the relief in an orthonormal tangent frame
    dHu=np.sum(np.gradient(H,axis=1)*N,axis=-1)
    dHv=np.sum(np.gradient(H,axis=0)*N,axis=-1)
    S=dHu/np.maximum(.18,np.linalg.norm(du,axis=-1))
    B=dHv/np.maximum(.18,np.linalg.norm(dv,axis=-1))
    k=np.sum(nu*nv,axis=-1)
    B=(B-k*S)/np.sqrt(np.maximum(.35,1-k*k))
    # Transfer the smooth high normal relative to the interpolated
    # low normals on each of the two triangles of a cage quad.
    low=vn[c['ids']]
    ir=np.minimum(r.astype('i'),len(low)-2)[:,None];ic=np.minimum(b.astype('i'),low.shape[1]-2)[None,:]
    fr=r[:,None]-ir;fc=b[None,:]-ic
    if c['flip']:
     a1=1-fr;fr=a1
     ir=ir+1;ds=-1
    else:ds=1
    fr=fr.astype('f');fc=fc.astype('f')
    Ln=unit(low[ir,ic]*(1-np.maximum(fr,fc))[...,None]+low[ir+ds,ic+1]*np.minimum(fr,fc)[...,None]+low[ir,ic+1]*np.maximum(0,fc-fr)[...,None]+low[ir+ds,ic]*np.maximum(0,fr-fc)[...,None])
    delta=(N-Ln)*.66
    su=np.sum(nu*delta,axis=2)
    sv=(np.sum(nv*delta,axis=2)-k*su)/np.sqrt(np.maximum(.35,1-k*k))
    normals=unit(np.stack([np.clip(su,-.41,.41)-S,np.clip(sv,-.41,.41)-B,np.ones_like(S)],axis=-1))
    del Ln,delta,su,sv
    wear=np.clip(curve*.123,-.14,.14)
    shade=shade*(1+wear);occ*=np.minimum(1,1+wear*.85)
    rough=rough-curve*13
    pixels[1,ay:by,ax:bx]=np.clip(normals*127.5+128,0,255).astype('B')
    pixels[2,ay:by,ax:bx,0]=occ*255
    pixels[2,ay:by,ax:bx,1]=np.clip(rough,0,255)
    pixels[2,ay:by,ax:bx,2]=metal
    del du,dv,H,nu,nv,N,normals
   mult=(.16+.84*occ**.83)*shade
   pixels[0,ay:by,ax:bx]=np.clip(pigment.mul(color,mult),0,255)
  for j,n in enumerate(['color','normal','orm'] if s==1 else ['color']):
   Image.fromarray(pixels[j,::-1]).save('tmp/%s%d.jpg'%(n,m),quality=95,subsampling=0)
  print('maps',m,size,'seconds',time.time()-time0,flush=True)
def clip01(x):return np.clip(x,0,1).astype('f')
if __name__=='__main__':bake(int(sys.argv[1]) if len(sys.argv)>1 else 4096)
