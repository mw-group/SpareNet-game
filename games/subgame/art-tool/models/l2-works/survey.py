import struct,json,numpy as np,glob
def unpack(path):
 b=open(path,'rb').read(); k=struct.unpack_from('<I',b,12)[0]; j=json.loads(b[20:20+k]);d=b[28+k:]
 def get(i):
  a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];return np.frombuffer(d,{5126:'f',5123:'H',5125:'I',5121:'B'}[a['componentType']],a['count']*{'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']],v.get('byteOffset',0)+a.get('byteOffset',0))
 p=j['meshes'][0]['primitives'][0]; P=get(p['attributes']['POSITION']).reshape(-1,3)[:,[0,2,1]]*[1,-1,1];F=get(p['indices']).reshape(-1,3)
 return P,F,j,d,get
def components(P,F):
 keys,I=np.unique(P.round(4),axis=0,return_inverse=True);s=np.arange(len(keys));F=I.flatten()[F]
 for a,b,c in F:
  l,m,n=s[[a,b,c]];s[(s==m)|(s==n)]=l
 return [(keys[s==i],(s[F[:,0]]==i).sum()) for i in np.unique(s)]
def show(P):
 return ' '.join('%g..%g'%(a,b) for a,b in zip(P.min(0).round(3),P.max(0).round(3)))
if __name__=='__main__':
 for f in sorted(glob.glob('refs/*.glb')):
  P,F,j,d,get=unpack(f);print(f,len(F),show(P),j['nodes'][0].get('translation',''))
  for p,n in components(P,F):print(' ',n,show(p))
