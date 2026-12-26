"""Full mesh, base-colour-only playback of our actual GLB samples."""
from field import *
import ctypes as ct,subprocess,functools
from PIL import Image,ImageDraw,ImageFont
if not os.path.exists('tmp/draw.dylib') or os.stat('draw.c').st_mtime>os.stat('tmp/draw.dylib').st_mtime:
    subprocess.run(['clang','-O3','-dynamiclib','draw.c','-o','tmp/draw.dylib'],env={**os.environ,'TMPDIR':os.path.abspath('tmp')},check=True)
draw=ct.CDLL(os.path.abspath('tmp/draw.dylib')).draw
draw.restype=None
def ptr(a):return ct.c_void_p(a.ctypes.data)
@functools.lru_cache(None)
def tex(src):
    return np.ascontiguousarray(src.image())
def layers(body,f,tool=None):
    objects=[(body.points(f),*body.meshes[0][2:],tex(body))]
    if tool:
        P,W,F,U=tool.meshes[0]
        objects.append((P@f.globalR['gripR'].T+f.pos('gripR'),F,U,tex(tool)))
    elif len(body.meshes)>1:
        objects.append((body.points(f,1),*body.meshes[1][2:],tex(body)))
    return objects
def camera(azi,elev):
    A=yaw(azi)@pitch(-elev)
    return np.array([-A@X,-A@Z,A@Y])
def render(obs,view,w,h,zoom=None,bg=(34,44,54),border=.055,ss=2,center=O,base=.93,floor=True):
    w*=ss;h*=ss
    rows=[((P-center)@view.T,F,U,T) for P,F,U,T in obs]
    P=np.vstack([p for p,*_ in rows]);mi=P.min(0);ma=P.max(0)
    z=min(w*(1-2*border)/(ma[0]-mi[0]),(base-border)*h/max(.01,-mi[1]),h*(.99-base)/max(.001,ma[1])) if not zoom else zoom*ss
    cx=np.clip(w/2,w*border-mi[0]*z,w*(1-border)-ma[0]*z)
    cy=h*base
    rgb=np.full((h,w,3),bg,dtype=np.uint8)
    if floor:
        rgb[int(cy):]=np.clip(np.array(bg)+6,0,255)
        rgb[int(cy):int(cy)+ss]=np.clip(np.array(bg)+18,0,255)
    depth=np.full((h,w),-999,dtype='f')
    for p,F,U,T in rows:
        xy=np.ascontiguousarray(p*[z,z,1]+[cx,cy,0],dtype='d')
        draw(w,h,ptr(rgb),ptr(depth),len(F),ptr(F),ptr(xy),ptr(U),T.shape[1],T.shape[0],ptr(T))
    return Image.fromarray(rgb).resize((w//ss,h//ss),Image.Resampling.LANCZOS)
def strip(body,n,view,tool=None,w=195,h=193,num=12,ss=2,cols=None,**kw):
    if cols is None:cols=num
    dest=Image.new('RGB',(cols*w,((num+cols-1)//cols)*h))
    for i,t in enumerate(np.linspace(0,body.clips[n][0][-1],num)):
        obs=layers(body,body.pose(n,t),tool)
        im=render(obs,view,w,h,ss=ss,**kw)
        dest.paste(im,(i%cols*w,i//cols*h))
    return dest
def stack(ims):
    img=Image.new('RGB',(max(i.width for i in ims),sum(i.height for i in ims)))
    y=0
    for i in ims:img.paste(i,(0,y));y+=i.height
    return img
if __name__=='__main__':
    b=File('refs/sw-body.glb');a,r,tools=refset()
    stack([strip(b,n,camera(58,6),num=9,w=180,h=171) for n in b.clips]).save('tmp/six.png')
    stack([strip(a,'roll',camera(az,el),w=157,h=179) for az,el in [(90,0),(0,0),(145,12)]]+[strip(r[n],n+'-ready',camera(135,9),w=314,h=221,num=6,tool=tools[n]) for n in names]).save('tmp/refs.png')
