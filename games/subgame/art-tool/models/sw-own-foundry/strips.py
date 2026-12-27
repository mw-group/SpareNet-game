from asset import *
from PIL import Image,ImageDraw,ImageFont
import ctypes,subprocess,io
if not os.path.exists('tmp/raster.dylib') or os.stat('tmp/raster.dylib').st_mtime<os.stat('raster.c').st_mtime:
    subprocess.run(['clang','-O3','-dynamiclib','raster.c','-o','tmp/raster.dylib'],env=dict(os.environ,TMPDIR=os.path.abspath('tmp')),check=True)
lib=ctypes.CDLL('./tmp/raster.dylib')
def ptr(x):return x.ctypes.data_as(ctypes.c_void_p)
def prepare(a):
    for j,m in enumerate(a.meshes):
        m['tex']=np.ascontiguousarray(Image.open(io.BytesIO(a.img(min(j,len(a.g['images'])-1)))).convert('RGB'))
        m['uv']=np.ascontiguousarray(m['U'],dtype='f')
        m['F']=np.ascontiguousarray(m['F'])
    return a
prepare(body)
weps=[prepare(File(k)) for k in ['ladle','prop','leadcutter','kindlingaxe']]
def frame(f,i,t):
    P=[(body.meshes[0],points(body.meshes[0],f))]
    if i==1 and t>.720001:
        for m in weps[i].meshes:P.append((m,v(0,1.2,.45)+m['P']@np.array([[-1,0,0],[0,0,1],[0,1,0]])))
    else:
        for j,m in enumerate(weps[i].meshes):
            if j==1 and t>.78:continue
            P.append((m,prop(m,f)))
    return P
def project(fs,az,elev):
    cam=yaw(az)@pitch(-elev)
    mat=cam@np.stack([-X,-Z,Y],1)
    return [[(m,p@mat) for m,p in f] for f in fs]
def strip(fs,az=90,elev=4,w=210,h=245,bg=(39,48,57),aa=2,fit=False,grid=False):
    views=project(fs,az,elev)
    bounds=np.array([(p.min(0),p.max(0)) for p in [np.vstack([a[1] for a in fr]) for fr in views]])
    x1,y1,_=bounds[:,0].min(0);x2,y2,_=bounds[:,1].max(0)
    W,H=w*aa,h*aa
    widest=max(bounds[:,1,0]-bounds[:,0,0]) if fit else x2-x1
    scale=min(.935*W/widest,.928*H/(y2-y1))
    sheet=Image.new('RGB',(w*len(views),h))
    for j,fr in enumerate(views):
        center=(bounds[j,0,0]+bounds[j,1,0])/2 if fit else (x1+x2)/2
        off=v(W*.5-center*scale,H*.5-(y1+y2)*scale*.5,0)
        canvas=np.empty((H,W,3),dtype='uint8');canvas[:]=np.array(bg)+(j%2)*3
        buf=np.full((H,W),-1e6,'f')
        if grid:canvas[int(off[1]):int(off[1])+aa]=np.add(bg,15)
        for m,p in fr:
            V=np.ascontiguousarray(p*scale+off,dtype='f')
            tex=m['tex'];th,tw=tex.shape[:2]
            lib.draw(W,H,ptr(canvas),ptr(buf),len(m['F']),ptr(m['F']),ptr(V),ptr(m['uv']),tw,th,ptr(tex))
        sheet.paste(Image.fromarray(canvas).resize((w,h),Image.Resampling.LANCZOS),(j*w,0))
    return sheet
def stack(rows):
    img=Image.new('RGB',(max(a.width for a in rows),sum(a.height for a in rows)),(25,31,39));y=0
    for r in rows:img.paste(r,(0,y));y+=r.height
    return img
def ref():
    frames=[]
    for f in [body,prepare(File('moves-pole')),base,sources['axe']]:
        for name,(ts,d) in f.clips.items():
            if f!=body and not name.endswith('heavy'):continue
            poses=[]
            for t in np.linspace(0,ts[-1],10):
                p=f.pose(name,t)
                poses.append([(m,points(m,p)) for m in f.meshes] if len(f.meshes)>1 else frame(p,2 if f==base else 3,t))
            row=strip(poses,115,9,159,169,fit=True)
            ImageDraw.Draw(row).text((5,4),name,font=ImageFont.load_default(size=15),fill='white')
            frames.append(row)
    stack(frames).save('tmp/references.jpg',quality=95)
if __name__=='__main__' and 'ref' in sys.argv:ref()
from choreography import names,ends,hits,stops
def review(gl,tag):
    for i,n in enumerate(names):
        times=np.linspace(0,ends[i],12)
        frames=[frame(gl.pose(n,t),i,t) for t in times]
        rows=[]
        for angle_,el in [(90,3),(0,3),(146,11)]:
            rows.append(strip(frames,angle_,el,204,254,fit=True,grid=True))
        img=stack(rows)
        img.save(f'tmp/{tag}-{i}.jpg',quality=96)
        img.resize((1620,504),Image.Resampling.LANCZOS).save(f'tmp/s{i}.jpg',quality=93)
if __name__=='__main__' and 'ref' not in sys.argv:
    gl=File('out/sw-own-foundry.glb')
    review(gl,sys.argv[1])
