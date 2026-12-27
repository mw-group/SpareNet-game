import ctypes as ct,os
from PIL import Image, ImageDraw,ImageFont
from figure import *
from check import inspect
if not os.path.exists('tmp/raster.dylib') or os.path.getmtime('raster.c')>os.path.getmtime('tmp/raster.dylib'):
    import subprocess
    subprocess.run(['clang','-O3','-dynamiclib','raster.c','-o','tmp/raster.dylib'],check=True,env=dict(os.environ,TMPDIR=os.path.abspath('tmp')))
lib=ct.CDLL(os.path.abspath('tmp/raster.dylib'))
def render(v,f,uv=None,tex=None,angle=0,pitch=0,center=V(0,0,3.75),size=(300,1600),ppm=200,dist=0,samples=2):
    x,y,h=rot(0,-pitch)@rot(2,-angle)@(v-center).T
    w,r=size
    z=y+(dist or 10)
    q=ppm*samples*((dist/z) if dist else 1)
    p=np.column_stack((w*samples*.5+x*q-.5,r*samples*.5+h*q-.5,z))
    buf=np.zeros((r*samples,w*samples,4),np.float32);dep=np.full(buf.shape[:2],np.inf,np.float32)
    face=p[f];m=len(tex) if uv is not None else 0
    if uv is None:uv=np.zeros((len(f),3,2))
    args=[np.ascontiguousarray(a,dtype='f') for a in (buf,dep,face,uv,tex)]
    lib.raster(w*samples,r*samples,len(f),0,*[ct.c_void_p(a.ctypes.data) for a in args],m,int(dist>0))
    return Image.fromarray(buf.clip(0,255).astype('uint8')).resize(size,Image.Resampling.LANCZOS)
def normal(v,f):
    t=v[f];nf=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); nf/=np.linalg.norm(nf,axis=1)[:,None]
    nv=np.zeros_like(v)
    for b in f.T:np.add.at(nv,b,nf)
    nv/=np.maximum(np.linalg.norm(nv,axis=1)[:,None],1e-9)
    return nv,nf
def test():
    v,f,t=inspect();n,flat=normal(v,f)
    im=Image.new('RGB',(1500,1600),'#bcbbb6')
    for i,ang in enumerate((0,45,90,135,180)):
        shade=(n[f]*.75+flat[:,None,:]*.25)@(rot(2,ang)@unit(V(-.52,-.72,-.61)))
        col=121+shade*85
        a=render(v,f,tex=np.repeat(col[:,:,None],3,2),angle=ang)
        im.paste(a,(i*300,0),a)
    im.save('tmp/form.jpg',quality=96)
if __name__=='__main__':test()
