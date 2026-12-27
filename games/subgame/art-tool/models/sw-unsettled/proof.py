import ctypes as ct
import numpy as np
from PIL import Image,ImageDraw
from pathlib import Path
from motion import *
from readglb import File
def prep():
    import subprocess
    import os;os.environ["TMPDIR"]=os.path.abspath("tmp")
    if not Path('tmp/unlit.dylib').exists() or Path('unlit.c').stat().st_mtime>Path('tmp/unlit.dylib').stat().st_mtime:
        subprocess.run(['clang','-O3','-shared','unlit.c','-o','tmp/unlit.dylib'],check=True)
    return ct.CDLL('./tmp/unlit.dylib').draw
draw=prep()
class Renderer:
    def __init__(self,g,control=False):
        self.file=g
        self.T=np.array(g.tex)
        self.F=np.ascontiguousarray(g.f,np.int32)
        self.uv=np.ascontiguousarray(g.uv[g.f],float)
        self.m=model()
        from itertools import product
        lookup={tuple(np.round(p*1.e5).astype(int)):i for i,p in enumerate(self.m.p)}
        old=g.p[:,[0,2,1]]*[1,-1,1]
        keys=np.round(old*1.e5).astype(int)
        self.ids=np.array([lookup[tuple(k)] if tuple(k) in lookup else np.argmin(np.linalg.norm(self.m.p-p,axis=1)) for k,p in zip(keys,old)])
        print('max bind difference',np.max(abs(old-self.m.p[self.ids])),flush=True)
    def skin(self,pose):
        return pose.skin(self.m)[self.ids]
    def show(self,pts,size,view=0,elev=0,scale=None,focus=None,aa=2,bottom=None,distance=None):
        w,h=size
        R=rx(elev)@rz(view)
        p=pts@R.T
        if scale is None:scale=min((w-6)/np.ptp(p[:,0]),(h-6)/np.ptp(p[:,2]))
        if focus is None:focus=.5*(p.max(0)+p.min(0))
        else:focus=R@focus
        xy=(p-focus)[:,[0,2,1]]*[scale,-scale,-1]
        if distance is not None:xy[:,:2]*=distance/(distance-xy[:,2,None])
        xy[:,0]+=w/2;xy[:,1]+=h/2
        if bottom is not None:xy[:,1]+=bottom-xy[:,1].max()
        xyz=np.ascontiguousarray(xy*[aa,aa,1],float)
        rgb=np.zeros((h*aa,w*aa,4),np.uint8)
        draw(w*aa,h*aa,len(self.F),*[ct.c_void_p(a.ctypes.data) for a in [xyz,self.F,self.uv,self.T,rgb]])
        return Image.fromarray(rgb).resize(size,Image.Resampling.LANCZOS)
def study():
    r=Renderer(File('tmp/base.glb'))
    out=Image.new('RGB',(1800,1970),(164,159,151))
    shapes=[lies(0,r.m),floats(0,r.m),floats(70,r.m),*[walks(j,r.m) for j in (0,14,37)],*[stress(j,r.m) for j in tests]]
    for j,pose in enumerate(shapes):
        p=r.skin(pose)
        if j<3:
            for i,(view,elev) in enumerate([(0,10),(180,25),(180,86)]):
                im=r.show(p,(580,330),view,elev)
                out.paste(im,(600*i,335*j),im)
        elif j<6:
            for i,yaw in enumerate([0,-75]):
                im=r.show(p,(289,438),yaw,5)
                out.paste(im,((j-3)*600+i*295,1008),im)
        else:
            im=r.show(p,(350,465),[25,100,-115,70,22][j-6],55 if j==10 else 9)
            out.paste(im,((j-6)*360,1470),im)
    out.save('tmp/poses.jpg',quality=94)
if __name__=='__main__':study()
