"""Review the exported bytes with node blender.mjs make.py and the independent numerical checks here."""
import numpy as np
from PIL import Image
from pathlib import Path
import struct,json
from survey import silhouette
from types import SimpleNamespace

def readglb(path):
    raw=path.read_bytes()
    n=struct.unpack_from('<I',raw,12)[0]
    g=json.loads(raw[20:20+n])
    def view(i):
        v=g['bufferViews'][i]
        a=28+n+v['byteOffset']
        return raw[a:a+v['byteLength']]
    def acc(i):
        a=g['accessors'][i]
        return np.frombuffer(view(a['bufferView']),dtype='<f' if a['componentType']==5126 else '<u2').reshape(a['count'],-1)
    assert view(g['images'][0]['bufferView'])==Path('refs/cast.jpg').read_bytes()
    p=g['meshes'][0]['primitives'][0]
    a=p['attributes']
    vs=acc(a['POSITION']).astype(float)[:,[0,2,1]]*[1,-1,1]
    f=acc(p['indices']).reshape(-1,3)
    uv=acc(a['TEXCOORD_0'])[f].astype(float)
    n=acc(a['NORMAL']).astype(float)[:,[0,2,1]]*[1,-1,1]
    normal=np.cross(vs[f[:,1]]-vs[f[:,0]],vs[f[:,2]]-vs[f[:,0]])
    area=np.linalg.norm(normal,axis=1)
    assert np.allclose(normal/area[:,None],n[f[:,0]],atol=.00001)
    assert uv.min()>0 and uv.max()<1
    print(path,'bounds',vs.min(0),vs.max(0))
    print('faces',len(f),'min edge',np.linalg.norm(vs[f]-vs[np.roll(f,1,1)],axis=-1).min())
    return SimpleNamespace(points=vs,faces=f,uv=uv,area=area/2,normal=normal/area[:,None])
def brightness(m):
    im=np.asarray(Image.open('refs/cast.jpg')).mean(axis=2)
    p=np.random.default_rng(17).dirichlet([1,1,1],size=800)
    i,j=(p@m.uv*1024).astype(int).transpose(2,0,1)
    ave=im[j,i].mean(axis=1)
    print('mean',np.average(ave,weights=m.area))
    for k in [0,1,2]:
        for s in [-1,1]:
            w=m.area*(s*m.normal[:,k]>.8)
            if w.sum(): print('XYZ'[k],s,round(np.average(ave,weights=w),2))
if __name__=='__main__':
    n,f=map(readglb,[Path('out/sw-rack3.glb'),Path('out/sw-rack3-far.glb')])
    for m in [n,f]:brightness(m)

def intersects(t,lo,hi):
    # Triangle vs. box separating axes, including edge cross products.
    dh=(hi-lo)*.5
    ds=t-(hi+lo)*.5
    if np.any(ds.min(0)>dh) or np.any(ds.max(0)<-dh):return False
    e=t-np.roll(t,1,0)
    ax=np.vstack([np.cross(e[0],e[1]),np.cross(e[None],np.eye(3)[:,None]).reshape(9,3)])
    p=ds@ax.T
    r=np.abs(ax)@dh
    return not(np.any(p.min(0)>r) or np.any(p.max(0)<-r))
def bearing(m,x,h,gray):
    xy=np.stack(np.meshgrid(np.linspace(x-.42,x+.42,211),np.linspace(-.2,.2,29)),axis=-1).reshape(-1,2)
    pix=np.zeros_like(xy)
    for k,tri in enumerate(m.points[m.faces]):
        if np.max(np.abs(tri[:,2]-h))>1e-5:continue
        T=np.c_[tri[:,:2],np.ones(3)]
        bary=np.c_[xy,np.ones(len(xy))]@np.linalg.inv(T)
        ok=np.all(bary>=-1e-7,axis=1)
        pix[ok]=bary[ok]@m.uv[k]
    assert np.all(pix>0)
    u,v=(pix*1024).astype(int).T
    line=gray[v,u].reshape(29,-1).mean(0)
    a=np.flatnonzero(line>80)
    if not len(a): return 0,0,0,0
    mid=((a[0]+a[-1])*.5-105)*.004
    width=(a[-1]-a[0]+1)*.004
    return mid,width,line[105],line[[0,-1]].mean()

def verify(m,near):
    pts,idx=np.unique(m.points,axis=0,return_inverse=True)
    fs=idx.reshape(-1)[m.faces]
    edge=[(a,b) for face in fs for a,b in zip(face,np.roll(face,1))]
    edges=set(edge)
    assert len(edge)==len(edges) and all((v,u) in edges for u,v in edge)
    reach={0}
    while 1:
        add={b for a,b in edges if a in reach}-reach
        if not add:break
        reach.update(add)
    assert len(reach)==len(pts)
    assert np.allclose(pts.min(0),[-4,-.4,0]) and np.allclose(pts.max(0),[4,.4,4.9])
    gray=np.asarray(Image.open('refs/cast.jpg')).mean(axis=2)
    assert len(fs)<=(260 if near else 60)
    rubs=[]
    for z in [1.05,2.35,3.65]:
        for x in [-3,-1.8,-.6,.6,1.8,3]:
            for size in [1,.75]:
                for tri in m.points[m.faces]:
                    assert not intersects(tri*[size,1,1],np.array([x*size-.30,-5,z+1e-5]),np.array([x*size+.30,.2,z+.9]))
            rubs.append(bearing(m,x,z,gray))
    print('One shell, closed. All 18 bearing planes cover the blocks. All 18 clearances free, both widths.')
    if near:
        r=np.array(rubs)
        print('Offset / light width (gray >80) / value on seat / off seat',r.min(0),r.max(0))
        assert np.max(np.abs(r[:,0]))<.025 and np.max(np.abs(r[:,1]-.5))<.05
def compare(n,f):
    for tilt in [0,12,90]:
        values=[]
        for az in range(-90,91,5):
            a,b=[silhouette(m,az,tilt,224) for m in (n,f)]
            values.append((a&b).sum()/(a|b).sum())
        print('Tilt',tilt,'front side min',*(round(q*100,1) for q in [values[18],values[-1],min(values)]))
    # Account for the different view angle of each shelf under perspective.
    for dist in [30,45]:
        values=[]
        for deg in range(-90,91,5):
            az=np.radians(deg)
            def project(m):
                p=m.points-[0,0,1.65]
                x,y,z=(p@np.array([[np.cos(az),-np.sin(az),0],[np.sin(az),np.cos(az),0],[0,0,1]])).T
                q=dist/(dist+y)
                return SimpleNamespace(points=np.column_stack([x*q,y,z*q+1.65]),faces=m.faces)
            a,b=[silhouette(project(m),0,0,200) for m in (n,f)]
            values.append((a&b).sum()/(a|b).sum())
        print('Perspective',dist,'front side min',*(round(q*100,1) for q in [values[18],values[-1],min(values)]))

if __name__=='__main__':
    verify(n,True)
    verify(f,False)
    compare(n,f)
