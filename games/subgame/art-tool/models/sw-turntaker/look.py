import os
os.environ["TMPDIR"]=os.path.abspath("tmp")
from forms import *
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import subprocess,ctypes as ct
if not Path('tmp/draw.so').exists() or Path('tmp/draw.so').stat().st_mtime<Path('raster.c').stat().st_mtime:
    subprocess.run(['clang','-O3','-shared','-fPIC','raster.c','-o','tmp/draw.so'],check=True)
lib=ct.CDLL('./tmp/draw.so')
def ptr(a):return ct.c_void_p(a.ctypes.data)
def shot(obs,atlas,w,h,az=0,el=3,scale=None,center=None,bg=152,aa=3,sil=False,dist=None):
    W=w*aa;H=h*aa
    dep=np.full((H,W),-1e6)
    im=np.full((H,W),bg,np.uint8)
    view=np.array([X,-Z,-Y])@rx(el)@rz(-az)
    cloud=np.concatenate([p for p,f,u in obs])@view.T
    if center is None:center=(cloud.min(0)+cloud.max(0))*.5
    else:center=view@np.array(center)
    if dist is not None:
        cloud[:,:2]=(cloud[:,:2]-center[:2])/(1-(cloud[:,2:]-center[2])/dist)+center[:2]
    if scale is None:scale=min(w/np.ptp(cloud[:,0]),h/np.ptp(cloud[:,1]))*.92
    cloud[:,:2]=(cloud[:,:2]-center[:2])*scale*aa+[(W-1)/2,(H-1)/2]
    for p,f,u in obs:
        data=np.ascontiguousarray(np.dstack([cloud[f],u]),dtype='d')
        lib.draw(W,H,ptr(dep),ptr(im),len(f),ptr(data),ptr(atlas),sil)
        cloud=cloud[len(p):]
    return Image.fromarray(im).resize((w,h),Image.Resampling.LANCZOS)

def setup():
    models=build()
    def pose(name,t,special=None,show='abs'):
        f=evaluate(name,t,special)
        return [(m.deform(f),m.F,m.UV) for m in models if m.name[0] in show]
    return pose,np.ascontiguousarray(Image.open('tmp/ink.jpg').convert('L'))
def preview(pose,atlas):
    thumb=Image.new('L',(1600,1600),154)
    for i,az in enumerate([0,45,90,135,180,225,270,320]):
        obs=pose('carries',0)
        thumb.paste(shot(obs,atlas,400,530,az,5,bg=168 if i<4 else 113),(400*(i%4),530*(i//4)))
    for i,az in enumerate([0,65,155,230]):
        obs=pose('carries2',0)
        thumb.paste(shot(obs,atlas,400,530,az,4,bg=195),(400*i,1060))
    thumb.save('tmp/round.png')
    thumb=Image.new('L',(1500,1024),147)
    for i,az in enumerate([0,52,295,0,45,320]):
        obs=pose('carries' if i<3 else 'carries2',0)
        thumb.paste(shot(obs,atlas,500,512,az,1,555,(0,-.486,1.764)),(500*(i%3),512*(i//3)))
    thumb.save('tmp/heads.png')
if __name__=='__main__':preview(*setup())
