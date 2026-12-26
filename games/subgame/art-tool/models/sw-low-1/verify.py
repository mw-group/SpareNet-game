"""Read back the GLBs without Blender; check actual welded surfaces and projections."""
import numpy as np, struct,json,sys,io,math
from collections import Counter,defaultdict
from PIL import Image,ImageDraw
from pathlib import Path
R=Path(__file__).resolve().parent
O=R/'out';T=R/'tmp'
files=[('halfdoor',60,12),('lowwindow',60,12),('brace',60,12),('lowsign',44,12),('load',120,20),('oldfloor',200,24),('pane',40,8),('pane-clean',40,8),('pane-dark',40,8)]
norm=lambda a:np.linalg.norm(a,axis=-1)
ref=None
def validate_geo(n,vs,uv,tex,ar,border,xyz):
    # Reject any proper edge through another triangle.
    e=vs[:,1]-vs[:,0];f=vs[:,2]-vs[:,0]
    for c in range(3):
        d=(vs[:,(c+1)%3]-vs[:,c])[:,None,:]
        h=np.cross(d,f)
        det=(h*e).sum(axis=-1)
        offset=vs[:,None,c,:]-vs[:,0]
        cross=np.cross(offset,e)
        inv=1/np.where(abs(det)>1e-8,det,1)
        u=(offset*h).sum(axis=-1)*inv
        w=(cross*d).sum(axis=-1)*inv
        t=(cross*f).sum(axis=-1)*inv
        bad=(abs(det)>1e-8)&(u>1e-6)&(w>1e-6)&(u+w<.999999)&(t>1e-6)&(t<.999999)
        assert not bad.any(), (n,np.where(bad))
    root=n.removesuffix('-far')
    limits={'halfdoor':(.75,-.12,0,0,1.35),'lowwindow':(.80,-.20,0,.15,1.35),'brace':(.30,-.30,.30,0,3.50),
        'lowsign':(.45,-.04,.35,.30,.95),'load':(1.,-.6,.6,0,1.),'oldfloor':(1.5,-1.5,1.5,-.05,.08)}
    x,y,Y,z,Z=limits.get(root,(.60,-.4,.4,-.05,.03))
    assert np.allclose(xyz.min(axis=0),[-x,y,z]) and np.allclose(xyz.max(axis=0),[x,Y,Z])
    assert norm(vs-np.roll(vs,1,axis=1)).min()>.03999,n
    edge=xyz[[i for i,j in border]]
    if root in ('halfdoor','lowwindow','lowsign'):assert len(edge)==4 and np.allclose(edge[:,1],Y)
    if root in ('oldfloor','load'):assert len(edge)==0
    if root=='brace':assert len(edge)==8 and np.allclose(abs(edge[:,:2]),.3) and np.allclose(np.sort(edge[:,2]),[0]*4+[3.5]*4)
    if root.startswith('pane'):assert len(edge)==6
    bary=np.random.default_rng(42).dirichlet([1,1,1],size=1536)
    pixels=np.einsum('ik,jkl->jil',bary,uv).astype(int)
    lum=np.asarray(tex)[pixels[:,:,1],pixels[:,:,0]].mean(axis=(1,2))
    return round(float(np.average(lum,weights=ar)),2)
def read(n):
    global ref
    buf=(O/('sw-'+n+'.glb')).read_bytes()
    tag,ver,length,l,chunk=struct.unpack_from('<4sIII4s',buf)
    assert (tag,ver,length,chunk)==(b'glTF',2,len(buf),b'JSON')
    g=json.loads(buf[20:20+l])
    data=buf[28+l:]
    def view(i):
        v=g['bufferViews'][i]
        return data[v['byteOffset']:v['byteOffset']+v['byteLength']]
    tex=view(g['images'][0]['bufferView'])
    if ref is None:ref=tex
    assert ref==tex
    a=Image.open(io.BytesIO(tex))
    assert a.size==(1024,1024) and a.format=='JPEG'
    assert g['meshes'][0]['name']=='hard' and g['materials'][0]['name']=='set'
    assert len(g['nodes'])==len(g['meshes'])==len(g['materials'])==len(g['textures'])==1
    assert 'matrix' not in g['nodes'][0]
    v=np.frombuffer(view(0),dtype='<f4').reshape(-1,8).astype(float)
    ix=np.frombuffer(view(1),dtype='<u2').reshape(-1,3)
    assert np.isfinite(v).all() and np.allclose(norm(v[:,3:6]),1,atol=1e-5) and v[:,6:].min()>0 and v[:,6:].max()<1
    vs=v[ix,:3][:,:,[0,2,1]]*[1,-1,1]
    ns=v[ix,3:6][:,:,[0,2,1]]*[1,-1,1]
    uv=v[ix,6:]*1024
    d=vs[:,1:]-vs[:,:1];w=uv[:,1:]-uv[:,:1]
    no=np.cross(d[:,0],d[:,1])
    area=norm(no)/2
    assert area.min()>1e-9
    cos=np.einsum('ij,ij->i',no,ns[:,0])/norm(no)
    dens=np.sqrt(abs(np.linalg.det(w))/(2*area))
    xyz,idx=np.unique(vs.reshape(-1,3),axis=0,return_inverse=True)
    idx=idx.reshape((-1,3))
    ed=Counter((int(u),int(v)) for face in idx for u,v in zip(face,np.roll(face,-1)))
    assert max(ed.values())==1
    boundary=[k for k in ed if not ed[k[::-1]]]
    assert len(boundary)==len(set(i for i,j in boundary))
    adj=defaultdict(set)
    for i,j in ed:adj[i].add(j);adj[j].add(i)
    unseen=set(adj);shells=0
    while unseen:
        shells+=1;stack=[unseen.pop()]
        while stack:
            near=adj[stack.pop()]&unseen
            stack.extend(near);unseen-=near
    assert shells==1
    if 'details' in sys.argv:
        print(n,'bounds',xyz.min(0).round(4),xyz.max(0).round(4),'border',len(boundary),'uv density',dens.min().round(1),'worst cos',cos.min().round(2))
        for i in np.where((dens<99)|(cos<.97))[0]:print(i,dens[i].round(),cos[i].round(2),vs[i].round(3).ravel())
    val=validate_geo(n,vs,uv,a,area,boundary,xyz)
    assert min(dens)>=100 and min(cos)>.999
    return vs,uv,dict(luma=val,n=n,nt=len(ix),shells=shells,bound=len(boundary),vmin=float(dens.min()),normal=float(cos.min()))
def proj(a,theta,phi):
    t,p=map(math.radians,[theta,phi])
    s,c=math.sin(t),math.cos(t)
    return a@np.array([[c,s,0],[-s*math.sin(p),c*math.sin(p),math.cos(p)]]).T
def iou(a,b,t,p,N=850):
    a,b=proj(a,t,p),proj(b,t,p)
    lo=np.minimum(a.min((0,1)),b.min((0,1)))
    hi=np.maximum(a.max((0,1)),b.max((0,1)))
    def picture(ps):
        res=Image.new('1',(N,N));draw=ImageDraw.Draw(res)
        for f in (ps-lo)/(hi-lo)*(N-2):draw.polygon(f.round().ravel().tolist(),1)
        return np.asarray(res)
    m=picture(a);n=picture(b)
    return round(np.sum(m&n)/np.sum(m|n),4)
def check():
    lines=[]
    for name,hi,lo in files:
        a,ua,ah=read(name);b,ub,bh=read(name+'-far')
        assert ah['nt']<=hi and bh['nt']<=lo
        tests=[(0,0),(90,0),(0,90),(30,15),(45,0),(45,45),(75,0),(80,65),(140,10)]
        vals=[float(iou(a,b,*test)) for test in tests]
        assert min(vals)>=.85
        assert abs(ah['luma']-bh['luma'])<5
        if 'sweep' in sys.argv:
            # Rasterize both silhouettes into the same projection, including edge-on views.
            angles=list(range(0,360,5))+[73,77,82,277,282,284]
            elevations=[0,5,11,15,18,21,23,25,45,65,80,87,88.5,89,89.4,90]
            scores=sorted((float(iou(a,b,t,p,310)),t,p) for p in elevations for t in angles)
            worst=min((float(iou(a,b,t,p,960)),t,p) for _,t,p in scores[:12])
            print(name, 'lowest sampled overlap, azimuth, elevation',worst)
            assert worst[0]>=.85
        print(name,ah['luma'],bh['luma'],' / '.join(str(round(v*100,1)) for v in vals))
        lines.append([ah,bh,vals])
    (T/'measured.json').write_text(json.dumps(lines,indent=1))
if __name__=='__main__':check()
