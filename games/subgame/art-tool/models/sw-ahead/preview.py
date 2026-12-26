from common import *
from PIL import Image,ImageFont,ImageDraw
import io,ctypes
draw=ctypes.CDLL('./tmp/raster.dylib').draw
draw.argtypes=[ctypes.c_int]*2+[ctypes.c_void_p]*2+[ctypes.c_int]+[ctypes.c_void_p]*4
g,buf=unglb('out/sw-ahead.glb')
vw=g['bufferViews'][g['images'][0]['bufferView']];offset=vw.get('byteOffset',0)
texture=np.array(Image.open(io.BytesIO(buf[offset:offset+vw['byteLength']])).convert('RGB'))
clips=motionfile(g,buf)
def unpack(m):
 p=m['primitives'][0]
 return [acc(g,buf,p['attributes'][a]) for a in ['POSITION','JOINTS_0','WEIGHTS_0','TEXCOORD_0']]+[acc(g,buf,p['indices']).astype('i').ravel()]
parts=list(map(unpack,g['meshes']))
def neutral():
 f=Frame();f.trunk(O+.96*Z,I,I,I,I,I)
 for n in names:
  if n in f.d:continue
  f.attached(n)
  if n.startswith('arm'):f.attached(n,lean(sides[n[-1]]*34))
  if n.startswith('fore'):f.attached(n,lean(sides[n[-1]]*36)@pitch(-4))
  if n=='handR':
   Q=rest['gripR'][1];D=lean(17)@pitch(36)@yaw(10)@Q
   f.attached(n,axes(D[:,0],D[:,1]-.61*D[:,2])@Q.T)
  if n.startswith('leg'):f.attached(n,lean(-sides[n[-1]]*2.9))
  if n.startswith('foot'):f.attached(n,yaw(sides[n[-1]]*7))
 return frame_local(f)
def transform_rows(A,R):
 assert np.isfinite(A).all() and np.isfinite(R).all()
 return np.einsum('ij,jk->ik',A,R)
def pose(L):
 return [(transform_rows(deform(L,P,J,W),conv),uv,F) for P,J,W,uv,F in parts]
def render(L=None,size=(480,900),bg=(154,151,145),aim=(0,0,.92),height=2,az=0,el=0,persp=0,aa=2,show=2):
 w,h=[a*aa for a in size]
 rgb=np.empty((h,w,3),dtype='u1');rgb[:]=bg;zbuf=np.full((h,w),1e6)
 rotation=yaw(az)@pitch(-el)
 if not isinstance(L,list):L=pose(neutral() if L is None else L)
 for P,uv,F in L[:show]:
  x,d,Z=transform_rows(P-aim,rotation).T
  depth=(persp if persp else 300)-d
  scale=h/height*((persp/depth) if persp else 1)
  p=np.column_stack((w*.5-x*scale,h*.5-Z*scale,depth))
  tex=uv.astype('d')
  draw(w,h,rgb.ctypes.data,zbuf.ctypes.data,len(F)//3,F.ctypes.data,p.ctypes.data,tex.ctypes.data,texture.ctypes.data)
 return Image.fromarray(rgb).resize(size,Image.Resampling.LANCZOS)
def sequence(previews,file,cols):
 w,h=previews[0].size
 page=Image.new('RGB',(w*cols,h*((len(previews)+cols-1)//cols)))
 for j,im in enumerate(previews):page.paste(im,(j%cols*w,j//cols*h))
 page.save(file)
if __name__=='__main__':
 sequence([render(az=a) for a in [0,-90,180,-35]],'tmp/views.jpg',4)
 sequence([render(size=(520,535),az=a,height=.42,aim=(0,0,1.65),bg=(35,34,32)) for a in [0,-45,-92]],'tmp/heads.png',3)
 sequence([render(sample(moves,n,moves[n][0]*t),size=(325,390),az=-26,height=2.22,aim=(0,.04,.85),el=7) for n in ['ready','run','roll','heavy','light3','rest'] for t in [0,.24,.46,.56,.75]],'tmp/check.jpg',5)
