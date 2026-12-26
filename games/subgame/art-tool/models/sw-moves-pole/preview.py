"""Optional review renders. The delivery sheet uses Blender via make.py.

Run python3 preview.py ref or python3 preview.py final in the workspace.
"""
from meshio import *
import ctypes as ct,io
from PIL import Image,ImageDraw,ImageFont
import subprocess
os.makedirs('tmp',exist_ok=True)
if not os.path.exists('tmp/ras.dylib') or os.path.getmtime('raster.c')>os.path.getmtime('tmp/ras.dylib'):
    subprocess.run(['clang','-O3','-dynamiclib','raster.c','-o','tmp/ras.dylib'],
                   env=dict(os.environ,TMPDIR=os.path.abspath('tmp')),check=True)
raster=ct.CDLL(os.path.abspath('tmp/ras.dylib')).raster
def ptr(a):return ct.c_void_p(a.ctypes.data)
def prepare(gl):
    if not hasattr(gl,'textures'):gl.textures=[gl.img(i) for i in range(len(gl.g['images']))]
    gl.tex=[np.asarray(Image.open(io.BytesIO(t)).convert('RGB')) for t in gl.textures]
    return gl
def proj(az,el):
    r=yaw(az)@pitch(-el)
    return np.stack([-r@X,-r@Z,r@Y])
def draw(gl,f,az=90,el=0,w=200,h=154,sc=None,ss=2,bg=(35,43,53),cx=None,cy=.125,only=None):
    m=proj(az,el)
    objs=[(o,points(o,f)@m.T) for i,o in enumerate(gl.meshes) if only is None or i==only]
    ps=np.vstack([a for o,a in objs]);lo=ps.min(0);hi=ps.max(0)
    if sc is None:sc=min((w-10)/(hi[0]-lo[0]),(h*(1-cy)-4)/(-lo[1]))
    if cx is None:cx=(lo[0]+hi[0])/2
    pic=np.full((h*ss,w*ss,3),bg,dtype='uint8')
    z=np.full(pic.shape[:2],-100,dtype='f')
    yy=int(h*ss*(1-cy))
    pic[yy:yy+ss]+=15
    for o,a in objs:
        p=np.ascontiguousarray((a-v(cx,0,0))*v(sc*ss,sc*ss,1)+v(w*ss/2,yy,0),dtype='f')
        tex=gl.tex[o['img']]
        raster(w*ss,h*ss,ptr(pic),ptr(z),len(o['F']),ptr(o['F']),ptr(p),ptr(o['U']),tex.shape[1],tex.shape[0],ptr(tex))
    return Image.fromarray(pic).resize((w,h),Image.Resampling.LANCZOS)
if __name__=='__main__' and sys.argv[1]=='ref':
    gl=prepare(GL('refs/sw-body.glb'))
    sheet=Image.new('RGB',(8*194,6*152))
    for j,(name,(ts,data)) in enumerate(gl.clips.items()):
        for i,t in enumerate(np.linspace(0,ts[-1],8,endpoint=False)):
            im=draw(gl,gl.pose(name,t),112 if j!=4 else 74,6,194,152)
            ImageDraw.Draw(im).text((4,136),name+' '+str(round(t,2)))
            sheet.paste(im,(i*194,j*152))
    sheet.save('tmp/ref.png')
    gl=prepare(stock())
    print(max(norm(gl.pose().pos(n)-rest[n][0]) for n in bones))
    po=GL('refs/sw-pole.glb');p=po.arr(0)
    for y in np.arange(-.6,1.7,.1):
        a=p[abs(p[:,1]-y)<.05]
        if len(a):print(round(y,2),a.min(0),a.max(0))
def review(gl,name,poses,file):
    w,h=247,196
    sheet=Image.new('RGB',(w*12,h*3))
    for j,(az,el) in enumerate([(90,0),(0,4),(138,10)]):
        for i,(t,f) in enumerate(poses):
            im=draw(gl,f,az,el,w,h,ss=3,bg=(33+(i%2)*4,42+(i%2)*4,52+(i%2)*4))
            ImageDraw.Draw(im).text((6,h-19),name+'  %.3f'%t,fill=(163,197,201))
            sheet.paste(im,(i*w,j*h))
    sheet.save(file+'.png')
    sheet.resize((1776,353),Image.Resampling.LANCZOS).save(file+'-sm.png')
if __name__=='__main__' and sys.argv[1]=='review':
    from motion import *
    gl=prepare(stock())
    for n in sys.argv[3:] or duration:
        review(gl,n,[(t,sample(n,t)) for t in np.linspace(0,duration[n],12)],'tmp/'+sys.argv[2]+n)

def trajectories(gl):
    from motion import duration,travel,hits
    pic=Image.new('RGB',(1250,1110),(24,34,42));d=ImageDraw.Draw(pic)
    for i,(n,T) in enumerate(duration.items()):
        row=i//3*370;col=i%3*417
        ts=np.linspace(0,T,241)
        P=np.stack([tip(gl.pose('pole-'+n,t))+Y*travel(n,t) for t in ts])
        h0,h1=hits[n]
        for j,mode in enumerate(['plan','profile']):
            M=P[:,[1,0 if j==0 else 2]]
            if j:M[:,1]*=-1
            center=(M.min(0)+M.max(0))/2
            scale=min(118,374/max(.1,np.ptp(M[:,0])),148/max(.1,np.ptp(M[:,1])))
            q=(M-center)*scale+v(col+208,row+105+174*j)
            d.text((col+10,row+3+j*174),n+'   /   '+mode,fill=(203,220,229))
            d.line([tuple(p) for p in q],fill=(107,146,172),width=2)
            d.line([tuple(p) for p in q[(ts>=h0)&(ts<=h1)]],fill=(255,176,99),width=3)
            for x,y in q[::12]:d.ellipse((x-2,y-2,x+2,y+2),fill=(239,233,200))
    pic.save('tmp/paths.png')
if __name__=='__main__' and sys.argv[1]=='final':
    from motion import *
    gl=prepare(GL('out/sw-moves-pole.glb'))
    trajectories(gl)
    for n in duration:
        review(gl,n,[(t,gl.pose('pole-'+n,t)) for t in np.linspace(0,duration[n],12)],'tmp/final-'+n)

def game_view(gl):
    # Five-metre chase camera, 48 degree vertical field of view.
    names=list(gl.clips)
    sheet=Image.new('RGB',(1440,990))
    for i,name in enumerate(names):
        n=name[5:]
        t={'light1':.38,'light2':.32,'poke':.424,'heavy':.63,'run-hit':.45,'roll-hit':.32,'fall-hit':.079,'kill':.739,'backstab':.55}[n]
        f=gl.pose(name,t)
        pic=np.full((660,960,3),[40,54,65],dtype='uint8')
        z=np.full(pic.shape[:2],-100,dtype='f')
        M=proj(171,13)
        for o in gl.meshes:
            p=(points(o,f)-v(0,.41,.857))@M.T
            p[:,:2]*=741/(5-p[:,2:3])
            p=np.ascontiguousarray(p+v(480,330,0),dtype='f')
            tex=gl.tex[o['img']]
            raster(960,660,ptr(pic),ptr(z),len(o['F']),ptr(o['F']),ptr(p),ptr(o['U']),tex.shape[1],tex.shape[0],ptr(tex))
        im=Image.fromarray(pic).resize((480,330),Image.Resampling.LANCZOS)
        ImageDraw.Draw(im).text((9,10),name)
        sheet.paste(im,(i%3*480,i//3*330))
    sheet.save('tmp/chase.png')
if __name__=='__main__' and sys.argv[1]=='final':game_view(gl)
