from inspectglb import *
from collections import Counter
from hashlib import sha256
from pathlib import Path
def bounds(fn):
 a=np.vstack([v for name,v,f,g in read(fn)])
 return a.min(0),a.max(0)
def diag(fn):
 ref=fn.replace('out','refs').replace('-far','')
 a,b=bounds(ref);c,d=bounds(fn)
 print('\n',fn,'bounds',np.round(c,3),np.round(d,3),'size ratio',np.round((d-c)/(b-a),3))
 data=Path(fn).read_bytes()
 k=struct.unpack_from('<I',data,12)[0];doc=json.loads(data[20:20+k])
 base=k+28
 view=doc['bufferViews'][doc['images'][0]['bufferView']]
 img=data[base+view['byteOffset']:][:view['byteLength']]; assert img==Path('atlas.jpg').read_bytes()
 for index,(name,v,f,groups) in enumerate(read(fn)):
  m=doc['meshes'][index];p=m['primitives'][0]
  def get(i):
   ac=doc['accessors'][i];bv=doc['bufferViews'][ac['bufferView']]
   n={'SCALAR':1,'VEC2':2,'VEC3':3}[ac['type']]
   return np.frombuffer(data,dtype='H' if ac['componentType']==5123 else 'f',count=n*ac['count'],offset=base+bv['byteOffset']).reshape(-1,n)
  idx=get(p['indices']).reshape(-1,3);uv=get(p['attributes']['TEXCOORD_0'])[idx]*1024
  tri=v[f];cross=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);area=np.linalg.norm(cross,axis=1)
  tuv=uv[:,1:]-uv[:,0:1]
  ua=np.abs(np.linalg.det(tuv));ppm=(ua/np.maximum(area,1e-10))**.5
  print(' ',name,len(f),'tris',len(groups),'shells','deg',sum(area<1e-7),sum(ua<1e-6),'ppm min/median',np.round(np.percentile(ppm,[0,50])),'below70',sum(ppm<70))
  E=Counter((a,b) for tri in f for a,b in zip(tri,np.roll(tri,-1)))
  for g in groups:
   dup=[(i,j) for i,j in E if i in g and E[i,j]>1]
   bdy=[(i,j) for i,j in E if i in g and E[j,i]==0]
   sel=[i for i,t in enumerate(f) if t[0] in g]
   vol=(np.sum((tri[sel,0]-v[list(g)].mean(0))*cross[sel]))/6
   print(' ',len(g),'verts',len(bdy),'open',len(dup),'bad',round(vol,5),'vol')
   if 'verbose' in sys.argv and dup:print(' bad',[(list(v[i]),list(v[j])) for i,j in dup[:5]])
  if 'verbose' in sys.argv:
   print(' low densities at ',[(int(ppm[i]),np.round(tri[i].mean(0),3).tolist()) for i in np.argsort(ppm)[:10]])
if __name__=='__main__':
 for fn in sorted(glob.glob('out/*.glb')):diag(fn)
