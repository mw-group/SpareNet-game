from PIL import Image
import numpy as np,sys,subprocess
if __name__=='__main__':
 a=np.array(Image.open('materials.png').convert('RGB'))
 for j in (0,1):
  for i in (0,1):
   b=a[12+j*627:612+j*627,12+i*627:612+i*627].astype('f')
   (b-b.mean((0,1))).astype('f').tofile('tmp/tile'+str(i+2*j))
 if len(sys.argv)>1:subprocess.run(['sh','compile.sh',sys.argv[1]],check=True)
 for i in range(3):
  im=Image.frombytes('RGB',(4096,4096),open(f'tmp/p{i}','rb').read()).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
  im.save(f'tmp/map{i}.jpg',quality=95,subsampling=0)
  if i==0:im.thumbnail((980,980));im.save('tmp/atlas.png')
