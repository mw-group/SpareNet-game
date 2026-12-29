import numpy as np,pickle
from atlas import normal
from PIL import Image
def prep():
 lo=pickle.load(open('tmp/uv.pkl','rb'));hi=pickle.load(open('tmp/high.pkl','rb'))
 with open('tmp/tris','wb') as fp:
  for i,(l,h) in enumerate(zip(lo,hi)):
   normal(h)
   for d in (l,h):
    np.array([i,len(d['f'])],np.int32).tofile(fp)
    np.concatenate([d['v'][d['f']],d['n'],d.get('uv',np.zeros((len(d['f']),3,2)))],axis=-1).astype('f').tofile(fp)
 np.array(Image.open('materials.png').convert('RGB'),np.uint8).tofile('tmp/mats')
if __name__=='__main__':prep()
