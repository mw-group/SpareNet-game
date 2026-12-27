from asset import *
from PIL import Image, ImageDraw, ImageFont,ImageFilter
import io
from pixels import image,lib,ptr
atlas=np.array(Image.open(io.BytesIO(view(6))).convert('L'))
F=np.vstack((m.f,b.f+len(m.p)));uv=np.vstack([m.uv,b.uv])
def skin(D):return np.vstack([deform(m,D),deform(b,D)])
def drawpose(P,w,h,angle=0,el=4,span=None,mid=None,dist=None,aa=2,sil=False):
 R=rot(Z,angle)@rot(X,-el)
 if mid is None:
  Q=P@R;mid=R@((Q.min(0)+Q.max(0))/2)
  if span is None:span=max(np.ptp(Q[:,0]),np.ptp(Q[:,2])*w/h)*1.07
 A=image(P,F,uv,atlas,(aa*w,aa*h),angle,el,w*aa/span,mid,dist)
 L=np.full(A.shape,3,np.uint8) if sil else np.clip(A,0,255).astype(np.uint8)
 im=Image.fromarray(L);im.putalpha(Image.fromarray(((A>=0)*255).astype('uint8')))
 return im.resize((w,h),Image.Resampling.LANCZOS)
def grid(frames,angles,fn='tmp/test.png',w=400,h=380):
 im=Image.new('RGB',(w*len(angles),h*len(frames)),(203,200,194))
 for j,D in enumerate(frames):
  P=skin(D)
  for i,ang in enumerate(angles):
   tile=drawpose(P,w,h,ang)
   im.paste(tile,(i*w,j*h),tile.getchannel('A'))
 im.save(fn)
if __name__=='__main__':
 grid(list(starts.values()),[0,85,180,-38])
