from files import *
import ctypes,io
from PIL import Image,ImageDraw,ImageFont
lib=ctypes.CDLL('./tmp/raster.so')
lib.render.argtypes=[ctypes.c_int]*3+[ctypes.c_void_p]*6+[ctypes.c_int,ctypes.c_void_p]
def texture(gl):return np.array(Image.open(io.BytesIO(gl.im)).convert('RGB'))
def camera(a,e=5):
    return np.array([yaw(a)@X,-yaw(a)@pitch(e)@Z,-yaw(a)@pitch(e)@Y])
def draw(w,h,things,cam,scale,x=0,y=.86,base=(30,39,49),ss=2):
    w*=ss;h*=ss
    rgb=np.empty((h,w,3),'B');rgb[:]=base
    depth=np.full((h,w),-1000,'f')
    for P,F,U,tex,col in things:
        V=P@cam.T
        V[:,0]=(V[:,0]-x)*scale*ss+w/2;V[:,1]=(V[:,1]+y)*scale*ss+h/2
        args=[rgb,depth,np.ascontiguousarray(V,'f'),np.ascontiguousarray(F,'i'),np.ascontiguousarray(U,'f'),tex,np.ascontiguousarray(col,'B')]
        lib.render(w,h,len(F),*[i.ctypes.data for i in args[:-1]],len(tex),args[-1].ctypes.data)
    im=Image.fromarray(rgb)
    return im.resize((w//ss,h//ss),Image.Resampling.LANCZOS) if ss>1 else im
def refs():
    shots=[]
    for k in ['body','moves-sword','moves-maul','moves-walk']:
        g=File('refs/sw-'+k+'.glb');tex=texture(g)
        for n,(ts,d) in g.clips.items():
            if k=='moves-walk' and n not in ['run','jog','walk','guard-walk']:continue
            if k=='moves-sword' and n not in ['light1','light2','light3','heavy','run-hit','roll-hit','fall-hit']:continue
            row=Image.new('RGB',(1440,136),(30,39,49));D=ImageDraw.Draw(row)
            D.text((3,52),k+'\n'+n,fill='#dad3b0')
            for i,t in enumerate(np.linspace(0,ts[-1],12)):
                f=g.pose(n,t)
                things=[(skin(m,f),m['F'],m['U'],tex,[]) for m in g.meshes]
                row.paste(draw(112,136,things,camera(-25),61), (94+i*112,0))
            shots.append(row)
    im=Image.new('RGB',(1440,len(shots)*136))
    for i,q in enumerate(shots):im.paste(q,(0,i*136))
    im.save('tmp/refs.png')
if __name__=='__main__': refs()
