import json,struct,numpy as np
def load(path):
 f=open(path,'rb').read()
 n=struct.unpack_from('<I',f,12)[0];return json.loads(f[20:20+n]),f[28+n:]
g,b=load('refs/sp-moves.glb')
def read(i,g=g,b=b):
 a=g['accessors'][i]; v=g['bufferViews'][a['bufferView']];return np.frombuffer(b,dict(zip(range(5120,5127),['i1','u1','i2','u2','i4','u4','f4']))[a['componentType']],a['count']*{'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']],v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],-1)
if __name__=='__main__':
 print(g['asset'],g['scenes'],g['skins'][0]['joints'])
 for i,n in enumerate(g['nodes']):print(i,n['name'], np.array(n.get('translation',[])).round(3),np.array(n.get('rotation',[])).round(3),n.get('children',''))
 for i,a in enumerate(g['animations']):
  s=a['samplers'][0];print(i,a['name'],len(a['channels']),read(s['input'])[[0,-1]].ravel(),len(read(s['input'])))
