from gl import *
from PIL import Image,ImageDraw,ImageFont
import ctypes as ct, io
draw=ct.CDLL(os.path.abspath('tmp/render.dylib')).draw
def tex(gl):return np.array(Image.open(io.BytesIO(gl.img)).convert('RGB'))
def camera(a,e=0):
 return np.array([X,-Z,-Y])@pitch(-e)@yaw(-a)
def render(data,w,h,scale,view,center,aa=2):
    col=np.zeros((h*aa,w*aa,4),np.uint8);z=np.full(col.shape[:2],-100,np.float32)
    def ptr(A):return ct.c_void_p(A.ctypes.data)
    for p,uv,tr,im in data:
        P=(p-center)@view.T*(aa*scale)+v(w,h,0)*aa*.5
        P[:,2]/=aa*scale
        d=np.ascontiguousarray(np.c_[P,uv][tr],dtype=np.float32)
        draw(w*aa,h*aa,ptr(col),ptr(z),len(d),ptr(d),im.shape[1],im.shape[0],ptr(im))
    return Image.fromarray(col).resize((w,h),Image.Resampling.LANCZOS)
def scene(gl,ms,im,n=None,t=0):
    w=gl.world(n,t)
    return [(gl.skin(w,m),m[1],m[2],im) for m in ms]
def originals():
    g=GL('refs/sw-body');ms=[g.mesh(i) for i in range(2)];im=tex(g)
    page=Image.new('RGB',(1560,6*206),'#263339');d=ImageDraw.Draw(page)
    for i,(a,tracks) in enumerate(g.an.items()):
        d.text((8,i*206+4),a,fill='#ffdc87',font=ImageFont.load_default(size=14))
        for k,t in enumerate(np.linspace(0,next(iter(tracks.values()))[0][-1],10)):
            el=render(scene(g,ms,im,a,t),156,206,78,camera(68,6),v(0,.06,1))
            page.paste(el,(156*k,i*206),el)
    page.save('tmp/accepted.png')
if __name__=='__main__':originals()
