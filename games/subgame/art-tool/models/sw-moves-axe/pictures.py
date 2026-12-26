from glbio import *
from PIL import Image,ImageDraw,ImageFont
import ctypes as ct,subprocess
if not os.path.exists('tmp/draw.dylib') or os.stat('tmp/draw.dylib').st_mtime<os.stat('draw.c').st_mtime:
    subprocess.check_call(['clang','-shared','-O3','draw.c','-o','tmp/draw.dylib'],env=dict(os.environ,TMPDIR=os.path.abspath('tmp')))
draw=ct.CDLL(os.path.abspath('tmp/draw.dylib')).draw
draw.argtypes=[ct.c_int,ct.c_int,ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_void_p]
def camera(a,tilt=0):
    return (yaw(a)@pitch(tilt)@np.array([X,-Z,-Y]).T)
def setup(gl):
    gl.texture=np.array(Image.open(io.BytesIO(gl.tex)).convert('RGB'))
def frame(gl,f,w,h,scale,a=90,tilt=0,off=0,base=.12,bg=(239,237,232),weapon=True,black=False,sup=2):
    w*=sup;h*=sup;s=scale*sup
    im=np.full((h,w,3),bg,'B')
    z=np.full((h,w),-100,'f')
    cam=camera(a,tilt)
    def paint(M,F,U,tex):
        p=np.ascontiguousarray(np.c_[(M@cam)*v(s,s,1)+v(w/2-off*s,h-base*s,0),U],dtype='d')
        if black:tex=np.full((len(F),3),19,'B')
        draw(w,h,im.ctypes.data,z.ctypes.data,len(F),F.ctypes.data,p.ctypes.data,len(tex) if tex.ndim==3 else 0,tex.ctypes.data)
    for m in gl.meshes[:(2 if weapon else 1)]:
        paint(points(m,f),m[2],m[3],gl.texture)
    if weapon and len(gl.meshes)==1:
        from prop import axe
        M,F,T=axe(f)
        paint(M,F,np.zeros((len(M),2)),T)
    return Image.fromarray(im).resize((w//sup,h//sup),Image.Resampling.LANCZOS)
def references():
    for file in ['body','moves-sword','moves-maul','moves-walk']:
        gl=Glb(file);setup(gl)
        names=list(gl.clips)
        im=Image.new('RGB',(1380,154*len(names)),'white')
        for i,n in enumerate(names):
            for j,t in enumerate(np.linspace(0,gl.clips[n][0][-1],12)):
                im.paste(frame(gl,gl.pose(n,t),115,154,66,110 if file=='body' else 22,6,weapon=file=='body',black=file!='body'),(j*115,154*i))
            ImageDraw.Draw(im).text((4,154*i+2),n,fill='#8b3831')
        im.save('tmp/'+file+'.png')
if __name__=='__main__' and 'ref' in sys.argv:references()
