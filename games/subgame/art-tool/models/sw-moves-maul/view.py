from asset import *
import ctypes,io
from PIL import Image,ImageDraw,ImageFont
if not os.path.isfile('tmp/draw.so') or os.stat('tmp/draw.so').st_mtime<os.stat('raster.cpp').st_mtime:
    import subprocess
    subprocess.run(['clang++','-fPIC','-shared','-std=c++17','-O3','-fmodules-cache-path='+os.path.abspath('tmp/modules'),'raster.cpp','-o','tmp/draw.so'],check=True,env=dict(os.environ,TMPDIR=os.path.abspath('tmp')))
draw=ctypes.CDLL('tmp/draw.so').draw
def ptr(a):return ctypes.c_void_p(a.ctypes.data)
def texture(asset):return np.ascontiguousarray(Image.open(io.BytesIO(asset.jpg())).convert('RGB'))
def parts(asset,other=None):
    tex=texture(asset)
    if other:return [(asset.geo[0],tex),(other.geo[0],texture(other))]
    return [(m,tex) for m in asset.geo]
def project(az,el=0):
    return (yaw(az)@pitch(-el)@np.stack([-X,-Z,Y],1)).T
def drawview(rgb,z,coords,model,view,scale,x,y):
    for P,(m,tex) in zip(coords,model):
        q=np.ascontiguousarray(P@view.T*[scale,scale,1]+[x,y,0])
        draw(rgb.shape[1],rgb.shape[0],ptr(rgb),ptr(z),len(m['F']),ptr(m['F']),ptr(q),ptr(m['TEXCOORD_0']),tex.shape[1],tex.shape[0],ptr(tex))
def cell(coords,model,view,w,h,scale=None,white=(40,49,58),base=None):
    rgb=np.full((h,w,3),white,np.uint8);z=np.full((h,w),-100.)
    P=np.concatenate(coords)@view.T;lo=P.min(0);hi=P.max(0)
    if scale is None:scale=min(.955*w/(hi[0]-lo[0]),.94*h/(hi[1]-lo[1]))
    x=w/2-(hi[0]+lo[0])*scale/2;y=h/2-(hi[1]+lo[1])*scale/2 if base is None else base
    if base:rgb[base:base+2]=[64,76,83]
    drawview(rgb,z,coords,model,view,scale,x,y)
    return Image.fromarray(rgb)
def strip(coords,model,views,columns=12,w=175,h=210,ss=2):
    im=Image.new('RGB',(w*columns,h*len(views)*((len(coords)+columns-1)//columns)))
    for a,view in enumerate(views):
        for i,ps in enumerate(coords):
            c=cell(ps,model,view,w*ss,h*ss,white=(38+4*(i%2),46+4*(i%2),54+4*(i%2)))
            im.paste(c.resize((w,h),Image.Resampling.LANCZOS),(i%columns*w,(i//columns*len(views)+a)*h))
    return im
if __name__=='__main__':
    a=body
    def sample(name,t):
        f=a.pose(name,t)
        return [skin(m,a.names,f) for m in a.geo]
    coords=[sample(name,t) for name,(ts,_) in a.clips.items() for t in np.linspace(0,ts[-1],12)]
    strip(coords,parts(a),[project(105,6)],w=136,h=146).save('tmp/ref.png')
