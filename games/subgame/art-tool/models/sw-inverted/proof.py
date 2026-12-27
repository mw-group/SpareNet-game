import ctypes as ct,os,subprocess
from PIL import Image,ImageDraw,ImageFont
from form import *
if not os.path.isfile('tmp/raster.dylib') or os.path.getmtime('raster.c')>os.path.getmtime('tmp/raster.dylib'):
    os.environ["TMPDIR"]=os.path.abspath("tmp")
    subprocess.run(['clang','-O3','-shared','raster.c','-o','tmp/raster.dylib'],check=True)
lib=ct.CDLL(os.path.abspath('tmp/raster.dylib'))
def ptr(a):return ct.c_void_p(a.ctypes.data)
def triangles(m):
    f=[];g=[]
    for q,n in zip(m.f,m.group):
        for i in range(1,len(q)-1):f.append((q[0],q[i],q[i+1]));g.append(n)
    return np.array(f,np.int32),np.array(g)
def crosses(p,f,g,verbose=False):
    pairs=np.empty((100000,2),np.int32)
    p=np.ascontiguousarray(p,float)
    n=lib.hits(len(f),ptr(p),ptr(f),ptr(pairs))
    if verbose:
        for i,j in pairs[:min(12,n)]:print(g[i],f[i],g[j],f[j])
    return Counter(str(g[i])+'/'+str(g[j]) for i,j in pairs[:n])
def render(p,f,uv,tex,size,dir,up,scale=None,centre=None,bg=144,ss=2):
    w,h=size
    y=unit(np.cross(dir,np.cross(up,dir)));x=unit(np.cross(y,dir))
    pos=p@np.array([x,-y,unit(dir)]).T
    if centre is None:centre=(pos.min(0)+pos.max(0))*.5
    if scale is None:scale=.92*min(np.array(size)/np.ptp(pos[:,:2],axis=0))
    pos[:,:2]=(pos[:,:2]-centre[:2])*scale*ss+V(w,h)*ss*.5
    z=np.full((h*ss,w*ss),-100.,float);dst=np.full_like(z,bg,dtype='uint8')
    pos=np.ascontiguousarray(pos);f=np.ascontiguousarray(f,np.int32);uv=np.ascontiguousarray(uv,float)
    lib.draw(w*ss,h*ss,len(f),ptr(pos),ptr(f),ptr(uv),ptr(tex),len(tex),ptr(dst),ptr(z))
    return Image.fromarray(dst).resize((w,h),Image.Resampling.LANCZOS)
def study(m):
    f,g=triangles(m)
    im=Image.new('L',(1600,1750),154)
    for i,(n,t,dir,up) in enumerate([('clings',0,-Z,-Y),('turn',0,-Y-Z,-Y),('clings',0,X-.26*Z,Z),('clings',0,Z,-Y),('clasps',0,-Y,Z),('clasps',0,X,Z),('hang',0,-Y,Z),('hug',0,-Y,Z),('flag',0,-Y,Z),('crawls',0,-Z,-Y),('crawls',6,-Z,-Y),('crawls',11,-Z,-Y)]):
        p=m.deformed(pose(n,t));a,b,c=p[f].transpose(1,0,2)
        v=np.cross(b-a,c-a);v/=np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1e-10)
        v=abs(v@unit(dir*.7+.36*up-.3*X))
        tex=np.arange(256,dtype='uint8')[None,:].repeat(256,axis=0)
        tone=np.array([22 if x=='mane' or x.startswith(('hand','foot')) else 75 for x in g])+(v*110)
        uv=np.array([np.repeat(tone[:,None],3,axis=1)/256,np.ones((len(f),3))*.5]).transpose(1,2,0)
        print(n,t,p[:,2].max(),crosses(p,f,g,i==0))
        im.paste(render(p,f,uv,tex,(400,580),dir,up),((i%4)*400,(i//4)*580))
    im.save('tmp/check.png')
if __name__=='__main__':study(model())
