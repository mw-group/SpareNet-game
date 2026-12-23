from inspect_glb import *
from trims import *
from pathlib import Path
import hashlib,io
from PIL import Image
from collections import Counter
def verify():
 hashes=set();lines=[]
 for k in ['house-a','house-b','winder','wheel','pump','beam']:
  vref=read('refs/m2-'+k+'.glb')[0];ref=np.ptp(vref,axis=0)
  for suf in (['','-far'] if k!='beam' else ['']):
   nm=k+suf
   v,f,q,j,d=read('out/m2-'+nm+'.glb');a=j['bufferViews'][j['images'][0]['bufferView']]
   jpg=d[a['byteOffset']:a['byteOffset']+a['byteLength']];hashes.add(hashlib.sha256(jpg).hexdigest())
   b=Image.open(io.BytesIO(jpg));assert b.size==(1024,1024) and b.format=='JPEG'
   assert j['meshes'][0]['name']=='hard' and j['materials'][0]['name']=='set' and set(q)=={'POSITION','NORMAL','TEXCOORD_0'}
   uv=q['TEXCOORD_0']*1024
   s,t,r=v[f].transpose((1,0,2))
   m,n,l=uv[f].transpose((1,0,2))
   aa=np.linalg.norm(np.cross(t-s,r-s),axis=-1)
   U=n-m;V=l-m
   bb=abs(U[:,0]*V[:,1]-V[:,0]*U[:,1])
   densities=np.sqrt(bb/np.maximum(.0000000001,aa))
   vis=v[f][:,:,2].max(axis=1)>.005
   ratio=np.ptp(v,axis=0)/ref
   ng=len(shells(v,f));lines.append((nm,len(f),ng))
   ok=np.zeros(len(f),bool)
   for key,(x,y,w,h) in areas.items():
    ok|=np.all(np.all((uv[f]>=[x+4,y+4])&(uv[f]<=[x+w-4,y+h-4]),2),1)
   P,I=np.unique(v,axis=0,return_inverse=True)
   edges=Counter((a,b) for F in I[f] for a,b in zip(F,np.roll(F,1)))
   dup=sum(v>1 for v in edges.values());border=sum(1 for a,b in edges if (b,a) not in edges)
   print('%s %d tris %d shells size'%(nm,len(f),ng),np.round(ratio,3),'low',sum((densities<69.999)&vis) if not suf else '', 'uv outside',sum(~ok),'degen',sum(aa<1e-6),sum(bb<1e-5),'boundary',border,'duplicate',dup)
   if (~ok).any():print(uv[f][~ok][:2])
   if (densities[vis]<70).any() and not suf:print('low',[(round(densities[i],1),s[i].round(2)) for i in np.flatnonzero((densities<70)&vis)[:4]])
 print('atlases',hashes)
 return lines
if __name__=='__main__':verify()
