from scene import *
from PIL import Image,ImageFont,ImageDraw
import ctypes,functools,subprocess
if not os.path.exists('tmp/raster.so') or os.stat('tmp/raster.so').st_mtime<os.stat('raster.c').st_mtime:
    subprocess.run(['clang','-O3','-shared','-fPIC','-o','tmp/raster.so','raster.c'],env={**os.environ,'TMPDIR':os.path.abspath('tmp')},check=True)
draw=ctypes.CDLL(os.path.abspath('tmp/raster.so')).draw
draw.restype=None
def ptr(a):return ctypes.c_void_p(a.ctypes.data)
@functools.lru_cache(None)
def texture(gl):return np.asarray(Image.open(io.BytesIO(gl.image)).convert('RGB'))
def meshes(gl,name,t,f):
    for key,m in gl.meshes.items():
        yield gl.skin(f,key),m,texture(gl)
    if name in props:
        for p,m in weapon(name,t,f):yield p,m,texture(props[name])
def camera(az,el):
    right=yaw(az)@X
    depth=yaw(az)@pitch(el)@-Y
    return np.stack((right,np.cross(depth,right)*-1,depth),axis=1)
def render(items,az,el,w,h,scale=None,floor=0.92,center=None,bg=(33,42,52),aa=2,margin=.92):
    M=camera(az,el)
    pts=[p@M for p,m,tex in items]
    allp=np.vstack(pts);lo,hi=allp.min(0),allp.max(0)
    if scale is None:scale=min(w*margin/(hi[0]-lo[0]),(floor-.04)*h/-lo[1],(1-floor)*h/max(.0001,hi[1]))
    if center is None:center=.5*(hi[0]+lo[0])
    pix=np.empty((aa*h,aa*w,3),np.uint8);pix[:]=bg
    z=np.full((aa*h,aa*w),-100.,'f')
    for p,(_,m,tex) in zip(pts,items):
        p[:,:2]=(p[:,:2]*scale+[.5*w-center*scale,floor*h])*aa
        F=np.ascontiguousarray(m['F'],dtype=np.int32);uv=np.ascontiguousarray(m['U'])
        draw(w*aa,h*aa,ptr(pix),ptr(z),tex.shape[1],tex.shape[0],ptr(tex),len(F),ptr(F),ptr(p),ptr(uv))
    im=Image.fromarray(pix)
    return im.resize((w,h),Image.Resampling.LANCZOS) if aa!=1 else im
def atlas(name,gl,angles,filename,cols=12,w=212,h=260,times=None):
    if times is None:times=np.linspace(0,gl.clips[name][0][-1],cols)
    sheet=Image.new('RGB',(w*cols,len(angles)*h),(33,42,52))
    for i,t in enumerate(times):
        f=gl.pose(name,t)
        items=list(meshes(gl,name,t,f))
        for row,(a,e) in enumerate(angles):
            im=render(items,a,e,w,h)
            ImageDraw.Draw(im).text((4,4),f'{t:.3f}',font=ImageFont.load_default(size=13),fill='#a1b7ba')
            sheet.paste(im,(i*w,row*h))
    sheet.save(filename)
if __name__=='__main__':
    sh=Image.new('RGB',(12*150,7*178))
    for row,(gl,name) in enumerate([(body,n) for n in body.clips]+[(source,'heavy')]):
        for i,t in enumerate(np.linspace(0,gl.clips[name][0][-1],12)):
            im=render(list(meshes(gl,name,t,gl.pose(name,t))),-65 if row in (2,4,6) else -32,6,150,178)
            if i==0:ImageDraw.Draw(im).text((4,4),name,font=ImageFont.load_default(size=14),fill='#f6ae64')
            sh.paste(im,(i*150,row*178))
    sh.save('tmp/refs.png')
