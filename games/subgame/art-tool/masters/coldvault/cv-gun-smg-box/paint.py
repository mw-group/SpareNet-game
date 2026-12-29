from PIL import Image
import numpy as np,os,sys,subprocess
def paint():
 with open('tmp/scan.bin','wb') as file:
  for a in (1,2):
   im=np.asarray(Image.open('art/paint%d.png'%a).convert('RGB'))
   h,w=im.shape[:2]
   assert min(h,w)>=1200
   for y in [h//4,3*h//4]:
    for x in [w//4,3*w//4]:im[y-300:y+300,x-300:x+300].tofile(file)
 subprocess.run(['bash','bake.sh'],check=True)
 for name in ['BaseColor','Normal','ORM']:
  pic=Image.frombytes('RGB',(4096,4096),open('tmp/'+name+'.raw','rb').read())
  pic.save('tmp/'+name+'.jpg',quality=95,subsampling=0)
if __name__=='__main__':paint()
