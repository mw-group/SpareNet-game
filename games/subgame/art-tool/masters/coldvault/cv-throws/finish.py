import os
os.environ["TMPDIR"]=os.path.abspath("tmp")
import numpy as np
from PIL import Image
import sys,subprocess
for name in ['swatch','patina']:
 im=Image.open(name+'.png').convert('RGB')
 with open('tmp/'+name+'.rgb','wb') as f:
  np.array(im.size,'i').tofile(f);f.write(im.tobytes())
subprocess.run(['clang++','-O3','-std=c++17','kiln.cpp','-o','tmp/kiln'],check=True)
subprocess.run(['./tmp/kiln',sys.argv[1]],check=True)
a=np.memmap('tmp/maps.rgb',dtype='B',mode='r',shape=(4096,4096,3,3))
for i,key in enumerate(['base','normal','orm']):
 b=np.array(a[:,:,i,:])
 for n,(u,v,w,h,rot) in enumerate(np.load('tmp/flameuv.npy')):
  y,x=np.mgrid[v-9:v+h+10,u-9:u+w+10]
  t,q=((1-(x-u)/w,(y-v)/h) if rot else ((y-v)/h,(x-u)/w))
  val=np.clip(t+np.sin(q*10+2*t)*.11+np.cos(q*21-5*t)*.06,0,1)
  if n:val[:]=1
  if i==0:b[y,x]=np.stack((251-val*20,202-val*167,55-val*51),-1)
  else:b[y,x]=[128,128,255] if i==1 else [255,222,0]
 Image.fromarray(b).save('tmp/'+key+'.jpg',quality=95,subsampling=0,optimize=True)
