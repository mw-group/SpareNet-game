from PIL import Image
import numpy as np,subprocess,os,sys
def bake(rays):
 with open('tmp/samples.bin','wb') as h:
  for name in ['paint','wear']:
   im=Image.open(name+'.png').convert('L')
   for j in [0,627]:
    for i in [0,627]:
     t=np.asarray(im)[j+13:j+613,i+13:i+613]
     t.tofile(h)
 subprocess.run(['clang++','-std=c++17','-O3','-ffast-math','-fno-modules','bake.cpp','-o','tmp/baker'],env=dict(os.environ,TMPDIR=os.path.abspath('tmp')),check=True)
 subprocess.run(['tmp/baker',str(rays)],check=True)
 a=np.fromfile('tmp/painted.bin','B').reshape(4096,4096,10)[::-1]
 print('occupied',np.mean(a[:,:,9]==1))
 for j,(name,col) in enumerate([('color',[57,57,55]),('normal',[128,128,255]),('orm',[255,118,150])]):
  t=a[:,:,j*3:j*3+3];t[a[:,:,9]==0]=col
  Image.fromarray(t).save('tmp/'+name+'.jpg',quality=95,subsampling=0)
if __name__=='__main__':bake(int(sys.argv[1]) if len(sys.argv)>1 else 18)
