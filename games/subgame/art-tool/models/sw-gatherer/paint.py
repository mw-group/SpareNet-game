"""Bake wash, cast shadows, pigment and paper reserve in one diffuse map."""
from ink import paint
from pixels import *
from PIL import Image
def bake(m,b,s=1024,passes=84,plain=False):
 p=f32(np.r_[m.p,b.p]);f=i32(np.r_[m.f,b.f+len(m.p)])
 nor=f32(np.r_[m.n,b.n])
 uv=f32(np.r_[m.uv,b.uv]).reshape(-1,2)*s-.5
 pp=np.c_[uv,np.ones((len(uv),2))]
 ids=np.full((s,s),-1,'i');w=np.zeros((s,s,2),'f')
 draw(pp,np.arange(len(pp)).reshape(-1,3),np.zeros((s,s),'f'),ids,w)
 mask=ids>=0;fi=ids[mask];w=w[mask];w=f32(np.c_[w,1-w.sum(1)])
 def interp(x):return f32(np.einsum('ij,ijk->ik',w,x))
 P=interp(p[f[fi]]); N=f32(norm(interp(nor[f[fi]])))
 ST=interp(np.r_[m.coord,b.coord][fi]);Id=np.r_[m.names,b.names][fi]
 # soft ink wash / occlusion. project only the body for higher resolution
 res=1024;sc=118.;lights=np.zeros_like(P);origin=v(0,0,2.5)
 Q=f32(P-origin)
 for i in range(passes):
  z=(i+.5)*2/passes-1;a=i*2.3999632
  d=v(cos(a)*sqrt(1-z*z),sin(a)*sqrt(1-z*z),z)
  mat=f32(basis(d,Z).T[[1,2,0]])
  t=(p-origin)@mat.T;t[:,:2]=t[:,:2]*sc+res/2
  dep=np.full((res,res),-100,'f')
  draw(np.c_[t,np.ones(len(t))],f,dep)
  lib.shade(len(P),ptr(Q),ptr(N),ptr(lights),ptr(mat),ptr(dep),res,ct.c_float(sc))
 ao,tot,sun=lights.T
 ao=ao/(tot+.00001);sun=sun/(tot+.00001)
 gray=np.full((s,s),-1,'f')
 if plain:gray[mask]=ao*95+sun*170
 else:
  val=np.zeros(len(P))
  for tag in np.unique(Id):
   k=Id==tag
   val[k]=paint(tag,ST[k],P[k],N[k],ao[k],sun[k])
  from rim import reserve,upper
  rim=np.maximum(upper(P,N,Id),.86*reserve(P,N,m,b)*(Id!='tow'))
  # Keep the dry sleeve mid-toned where the rig can open the shoulder.
  garment=(Id=='winding')&(ST[:,1]<.254)
  tip=(Id=='mantle')&(ST[:,1]>.936)
  rim[garment]*=.21
  rim[tip]*=.14
  val[garment]=np.minimum(val[garment],164)
  val[tip]=np.minimum(val[tip],146)
  gray[mask]=np.clip(val+(247-val)*rim,5,253)
 print('coverage',mask.mean())
 for i in range(int(s/1024*9)):
  a,b,c,d=(np.roll(gray,step,axis) for axis in (0,1) for step in (-1,1))
  g=np.stack([a,b,c,d]);cnt=(g>=0).sum(0);use=(gray<0)&(cnt>0)
  gray[use]=(np.maximum(g,0).sum(0)/np.maximum(cnt,1))[use]
 return np.where(gray<0,43,gray)

if __name__=='__main__':
 import sys
 from control import bind
 r=bind();m=build_body(r);b=build_bundle(r)
 fast='fast' in sys.argv
 atlas=bake(m,b,1024 if fast else 1536,45 if fast else 96,'plain' in sys.argv)
 im=Image.fromarray(atlas.clip(0,255).astype('uint8')).resize((1024,1024),Image.Resampling.LANCZOS)
 # Quarter symmetry lets the engine accumulate turns without a jump at the reset.
 row=np.array(im,copy=True)
 quarters=np.array(np.split(row[693:921,5:765],4,axis=1),float)
 j=np.arange(190)/190
 mid=quarters.mean(0)
 # A loaded brush through the centre, feathered at the two ends.
 tile=mid+(quarters[1]-mid)*np.sin(np.pi*j)**.75*.82
 for i in range(4):row[693:921,5+i*190:195+i*190]=np.clip(tile,5,250)
 row[693:921,:5]=row[693:921,190:195];row[693:921,765:770]=row[693:921,5:10]
 row[689:693,:770]=row[693,:770];row[921:925,:770]=row[920,:770]
 im=Image.fromarray(row)
 im.save('tmp/wash.jpg',quality=98)
 view(m,b,np.array(im),'tmp/look.png')
