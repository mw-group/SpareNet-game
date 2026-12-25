from data import *
from PIL import Image, ImageDraw, ImageFont
import ctypes as ct, io
draw=ct.CDLL(os.path.abspath('tmp/proj.so')).draw
draw.argtypes=[ct.c_int]*3+[ct.c_void_p]*6
draw.restype=None
atlas=np.ascontiguousarray(Image.open(io.BytesIO(view(g['images'][0]['bufferView']))).convert('RGB'))
def proj(p,w,h,angle=0,el=0,centre=(0,-.55,2.08),dist=0,span=5.0):
    if isinstance(angle,tuple): # above the player
        D=unit(np.array(centre)-angle)
        R=unit(np.cross(D,Z))
        M=np.array([R,np.cross(R,D),-D])
        dist=np.linalg.norm(np.array(centre)-angle)
    else:
        M=np.array([X,Z,-Y])@pitch(el)@yaw(-angle)
    q=(p-centre)@M.T
    q[:,2]=1/(1-q[:,2]/dist) if dist else 1/(10-q[:,2])
    q[:,:2]*=np.array([1,-1])*(h/span)
    if dist:q[:,:2]*=q[:,2:3]
    q[:,:2]+=v(w/2,h/2)
    return np.ascontiguousarray(q,dtype='d')
def render(p,m=0,w=440,h=440,aa=2,**kw):
    F,U=meshes[m][1::2]
    xy=proj(p,w*aa,h*aa,**kw)
    img=np.zeros((h*aa,w*aa,4),'u1')
    depth=np.zeros(img.shape[:2],'f')
    draw(w*aa,h*aa,len(F),*[a.ctypes.data for a in [xy,F,U,atlas,img,depth]])
    im=Image.fromarray(img)
    return im.resize((w,h),Image.Resampling.LANCZOS) if aa>1 else im
def paste(im,p,x,y):
    im.paste(p,(x,y),p)
if __name__=='__main__':
    im=Image.new('RGB',(1500,1000),'#deeceb')
    for i,a in enumerate([0,90,180,-32,0,90]):
        paste(im,render(deform(idle(0),i>=4),int(i>=4),500,500,angle=a,span=4.8),i%3*500,i//3*500)
    im.save('tmp/source.png')
