import numpy as np,os,json,subprocess
from PIL import Image
def bake():
 for k in ['drill','cutter']:
  for l in ['high','view']:
   d=np.load('tmp/'+k+l+'.npz');tri=d['f']
   vertices=np.column_stack([d['x'],d['n'],d['uv']*4096,d['c']]).astype('f')
   np.column_stack([vertices[tri].reshape(-1,27),np.column_stack([d['m'],d['p']]).astype('i').view('f')]).tofile('tmp/'+k+l+'.bin')
 with open('tmp/scans.rgb','wb') as out:
  for file in ['surfaces','patina']:
   img=Image.open('art/'+file+'.png').convert('RGB');assert img.size==(1254,1254)
   out.write(img.tobytes())
 open('tmp/labels.txt','w').write(''.join(f[1]+'\n' for f in json.load(open('tmp/names.json'))))
 os.environ['TMPDIR']=os.path.abspath('tmp')
 subprocess.run(['clang++','-std=c++17','-O3','bake.cpp','-o','tmp/baker'],check=True)
 subprocess.run(['tmp/baker'],check=True)
 a=np.fromfile('tmp/maps.raw','u1').reshape(4096,4096,3,3)
 for j,f in enumerate(['color','normal','orm']):
  Image.fromarray(a[::-1,:,j,:]).save('tmp/'+f+'.jpg',quality=95,subsampling=0)
if __name__=='__main__':bake()
