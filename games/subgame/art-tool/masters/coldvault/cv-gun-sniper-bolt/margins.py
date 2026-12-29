"""Conservative pixel-space gutter check over individual UV charts at master size."""
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from ref import GL
def check(name):
 g=GL('out/'+name+'.glb')
 atlas=np.zeros((4096,4096),dtype=np.uint16)
 ct=0
 for m in g.j['meshes']:
  p=m['primitives'][0];i=g.arr(p['indices']).reshape(-1,3)
  uv=g.arr(p['attributes']['TEXCOORD_0'])*4096
  coords,ids=np.unique(uv.round(3),axis=0,return_inverse=True)
  faces=ids.flatten()[i]
  a=faces.ravel();b=np.roll(faces,1,axis=1).ravel()
  c=np.arange(len(coords))
  while True:
   old=c.copy()
   np.minimum.at(c,a,c[b]);np.minimum.at(c,b,c[a])
   c=c[c]
   if np.array_equal(c,old):break
  for root in np.unique(c[a]):
   ct+=1
   tri=uv[i[c[faces[:,0]]==root]]
   x,y=np.floor(tri.min((0,1))).astype(int)-8
   rx,ry=np.ceil(tri.max((0,1))).astype(int)+8
   assert x>=0 and y>=0 and rx<=4096 and ry<=4096
   im=Image.new('L',(rx-x,ry-y))
   d=ImageDraw.Draw(im)
   for f in tri-[x,y]:d.polygon(f.ravel().tolist(),fill=255)
   # Expand each polygon raster with a square 8 px border.
   mask=np.asarray(im)>0
   for axis in [0,1]:
    mask=np.logical_or.reduce([np.roll(mask,k,axis=axis) for k in range(-8,9)])
   used=atlas[y:ry,x:rx]
   conflict=(used>0)&mask
   if conflict.any():
    print('Check',m['name'],ct,np.unique(used[conflict]),x,y,rx,ry,conflict.sum())
   used[mask]=ct
 print(name,ct,'UV islands')
if __name__=='__main__':
 for kind in ['vm','w']:check(kind+'-sniper-bolt')
