import sys,os,json,struct
sys.path.insert(0,'refs');sys.dont_write_bytecode=True
import numpy as np
from robe_glb import GLB
h=GLB('refs/sw-hero.glb')
GL=np.array([[1,0,0],[0,0,1],[0,-1,0]])
home=np.linalg.inv(h.ibm)[:,:3,3]@GL*1000
def runs(m):
 p=m['POSITION']@GL*1000
 t=m['TEXCOORD_0']*1024;f=m['f']
 arr=np.arange(len(p))
 for a,b,c in f:
  a,b,c=arr[[a,b,c]]
  if b!=a:arr[arr==b]=a
  if c!=a:arr[arr==c]=a
 for k in sorted(set(arr),key=lambda k:np.where(arr==k)[0][0]):
  i=np.where(arr==k)[0];j=np.where(arr[f[:,0]]==k)[0]
  print(i[0],i[-1],len(i),j[0],j[-1],len(j),':',p[i].min(0).round().astype(int),p[i].max(0).round().astype(int),'uv',t[i].min(0).round().astype(int),t[i].max(0).round().astype(int))
def verts(m,a,b,st=1):
 for j in range(a,b,st):
  print(j,*(m['POSITION'][j]@GL*1000).round().astype(int),{h.joints[u]:round(float(w),2) for u,w in zip(m['JOINTS_0'][j],m['WEIGHTS_0'][j]) if w},*(m['TEXCOORD_0'][j]*1024).round().astype(int))
if __name__=='__main__':
 print(h.pic.size,h.g['materials'])
 for n,p,x in zip(h.joints,home,np.linalg.inv(h.ibm)):print(n,p.round(1), x[:3,:3].round(2) if n=='skirtB' else '')
 for m in h.models[:4]:print(m['name']);runs(m)
 d=open('refs/flask.glb','rb').read();g=json.loads(d[20:20+struct.unpack_from('I',d,12)[0]])
 for m in g['meshes'][:4]:
  a=g['accessors'][m['primitives'][0]['attributes']['POSITION']]; print(m['name'],a['min'],a['max'])
 h.pic.save('tmp/hero.png')
