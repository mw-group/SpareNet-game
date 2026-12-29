from PIL import Image
import numpy as np, subprocess,os,sys
def bake():
 for t in ['steel','polymer','wear']:
  a=np.asarray(Image.open('art/'+t+'.png').convert('RGB'))
  with open('tmp/'+t,'wb') as f:
   np.array(a.shape[:2],'i').tofile(f);a.tofile(f)
 with open('tmp/cage','wb') as f:
  for name in ['view','master']:
   data=np.load('tmp/'+name+'.npz')
   for n in data:
    x=data[n]
    f.write(n.encode().ljust(24,b'\0'))
    np.int32(len(x)//3).tofile(f);x.tofile(f)
   f.write(bytes(24))
 env=os.environ.copy()
 env.update(TMPDIR=os.path.abspath('tmp'),CLANG_MODULE_CACHE_PATH=os.path.abspath('tmp'))
 subprocess.check_call(['clang++','-std=c++17','-O3','-ffast-math','bake.cpp','-o','tmp/bake'],env=env)
 subprocess.check_call(['tmp/bake'])
 for key in ['albedo','normal','orm']:
  im=Image.frombytes('RGB',(4096,4096),open('tmp/'+key+'.bin','rb').read())
  im.save('tmp/'+key+'.jpg',quality=95,subsampling=0)
if __name__=='__main__':bake()
