import numpy as np,struct,json
class Glb:
 def __init__(self,p):
  f=open(p,'rb').read()
  i=struct.unpack_from('<I',f,12)[0]+20
  self.j=json.loads(f[20:i])
  self.buf=f[i+8:]
 def acc(self,i):
  a=self.j['accessors'][i];v=self.j['bufferViews'][a['bufferView']]
  dt={5126:'f',5121:'B',5123:'H',5125:'I'}[a['componentType']]
  d=np.dtype(dt)
  n={'SCALAR':1,'VEC3':3,'VEC2':2,'VEC4':4,'MAT4':16}[a['type']]
  c=np.ndarray((a['count'],n),dtype=d,buffer=self.buf,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',n*d.itemsize),d.itemsize))
  return c/np.iinfo(d).max if a.get('normalized',False) else c
if __name__=='__main__':
 g=Glb('refs/rider-suzu.glb');j=g.j
 for a in j['animations']:
  print(a['name'],[(j['nodes'][c['target']['node']]['name'],c['target']['path'][0],s['input'],len(g.acc(s['input'])),g.acc(s['input'])[-1,0].item()) for c,s in zip(a['channels'],a['samplers'])])
 for mi in (0,5):
  pos=g.acc(mi)[:,[0,2,1]]*[1,-1,1]
  col=g.acc(mi+1);bones=g.acc(mi+2)[:,0];ids=g.acc(mi+4).reshape(-1,3)
  links={}
  for tri in ids:
   a,b,c=[tuple(pos[k]) for k in tri]
   for x in (a,b,c): links.setdefault(x,set()).update((a,b,c))
  while links:
   l=set([next(iter(links))]);vis=set()
   while l:
    x=l.pop();vis.add(x);l|=links.pop(x)-vis
   ix=np.array([tuple(x) in vis for x in pos])
   pp=pos[ix]
   if pp[:,0].max()<0:continue
   print('/'.join(j['nodes'][j['skins'][0]['joints'][b]]['name'] for b in set(bones[ix])),len(vis),'#%02x%02x%02x'%tuple((np.max(col[ix],0)**(1/2.2)*255).astype(int)),*(str(np.round(a*1000).astype(int)) for a in (pp.min(0),pp.max(0),pp.mean(0))))
