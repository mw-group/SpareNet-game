"""Independent readback of buffers, inverse binds, and all TRS curves."""
import sys,struct,json
from PIL import Image
from io import BytesIO
import numpy as np
def read(p):
    b=open(p,'rb').read()
    assert b[:4]==b'glTF' and struct.unpack_from('<I',b,8)[0]==len(b)
    size=struct.unpack_from('<I',b,12)[0]
    doc=json.loads(b[20:20+size])
    blob=b[28+size:]
    def view(i):
        a=doc['bufferViews'][i]
        j=a.get('byteOffset',0)
        return blob[j:j+a['byteLength']]
    def acc(i):
        a=doc['accessors'][i]
        return np.frombuffer(view(a['bufferView']),{5121:'u1',5123:'<u2',5126:'<f4'}[a['componentType']]).reshape(a['count'],-1)
    return doc,acc,view
h,ha,hv=read('refs/sw-hero.glb')
g,acc,view=read('out/sw-measurer.glb')
rope,racc,rview=read('out/sw-rope.glb')
assert not 'skins' in rope and not 'animations' in rope
image=view(g['images'][0]['bufferView'])
small=rview(rope['images'][0]['bufferView'])
assert Image.open(BytesIO(small)).size==(512,64) and len(open('out/sw-rope.glb','rb').read())<60000
im=Image.open(BytesIO(image))
assert im.size==(1024,1024) and im.format=='JPEG'
assert np.array_equal(ha(h['skins'][0]['inverseBindMatrices']),acc(g['skins'][0]['inverseBindMatrices']))
def hierarchy(g):
    bones=g['skins'][0]['joints']
    def obj(i):
        n=g['nodes'][i].copy()
        if 'children' in n:n['children']=[g['nodes'][k]['name'] for k in n['children']]
        return n
    return [obj(i) for i in bones]
assert hierarchy(g)==hierarchy(h)
print('Rest TRS, inverse bind and hierarchy match hero, JPEG sizes',len(image),len(small))
def check_uv(triangles):
    # Separating axes of both triangles, allowing shared borders.
    lo=triangles.min(1)
    hi=triangles.max(1)
    i,j=np.nonzero(np.triu((lo[:,0,None]<hi[:,0])&(hi[:,0,None]>lo[:,0])&
                           (lo[:,1,None]<hi[:,1])&(hi[:,1,None]>lo[:,1]),1))
    def split(x,y):
        edge=(np.roll(x,1,axis=1)-x)[:,:,None,:]
        def cross(v):
            d=v[:,None]-x[:,:,None]
            return edge[...,0]*d[...,1]-edge[...,1]*d[...,0]
        t,z=cross(y),cross(x)
        return ((t.min(2)>=z.max(2)-1e-5)|(t.max(2)<=z.min(2)+1e-5)).any(1)
    hits=~(split(triangles[i],triangles[j])|split(triangles[j],triangles[i]))
    assert not hits.any(),('overlapping texture islands',hits.sum())
    a,b,c=triangles.transpose(1,0,2)
    u,v=b-a,c-a
    area=abs(u[:,0]*v[:,1]-u[:,1]*v[:,0])*.5
    assert area.min()>1.e-4
    print('UV area in pixels',round(area.sum()),'overlap',hits.sum())
def check_mesh(g,acc):
    charts=[]
    total=0
    for mesh in g['meshes']:
        p=mesh['primitives'][0]
        f=acc(p['indices']).reshape(-1,3)
        a={k:acc(i) for k,i in p['attributes'].items()}
        vs=a['POSITION']
        charts.append(a['TEXCOORD_0'][f]*([1024,1024] if 'skins' in g else [512,64]))
        assert np.isfinite(vs).all() and len(vs)>f.max()
        assert np.allclose(np.linalg.norm(a['NORMAL'],axis=1),1,atol=1e-5)
        assert all((a['TEXCOORD_0']>=0).flatten()) and np.max(a['TEXCOORD_0'])<=1
        assert 'COLOR_0' not in a
        if 'WEIGHTS_0' in a:
            assert np.allclose(a['WEIGHTS_0'].sum(1),1) and a['WEIGHTS_0'].shape[1]<=4
        if mesh['name']=='line':
            assert (a['JOINTS_0']==0).all()
            assert np.allclose(np.unique(vs[vs[:,2]==vs[:,2].max()],axis=0).mean(0),[0,.02,.9],atol=1e-6)
        if mesh['name']=='sw-rope':
            assert vs[:,2].min()==0 and vs[:,2].max()==2
            assert np.allclose(np.unique(vs[vs[:,2]==0,:2],axis=0),np.unique(vs[vs[:,2]==2,:2],axis=0))
        # Count islands after welding UV cuts.
        vv,idx=np.unique(vs,axis=0,return_inverse=True)
        fi=idx.flatten()[f];ids=list(range(len(vv)))
        def root(i):
            while i!=ids[i]:i=ids[i]
            return i
        for i,j,k in fi:
            ids[root(i)]=root(j)
            ids[root(k)]=root(j)
        count=len(set(root(i) for i in ids))
        triangles=vv[fi];a1,a2,a3=triangles.transpose(1,0,2)
        area=np.linalg.norm(np.cross(a2-a1,a3-a1),axis=1)*5e5
        assert area.min()>1e-5
        print(mesh['name'],len(f),'triangles',count,'shells','minimum area',round(area.min(),2),'mm2')
        total+=len(f)
    check_uv(np.concatenate(charts))
    return total
assert check_mesh(g,acc)<=3700 and check_mesh(rope,racc)<=120
n=g['nodes'];indices=g['skins'][0]['joints']
ib=acc(g['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
parents={j:i for i,o in enumerate(n) for j in o.get('children',[])}
def mats(a):
    a=a/np.linalg.norm(a,axis=1,keepdims=True)
    x,y,z,w=a.T
    return np.stack([1-2*y*y-2*z*z,2*x*y-2*z*w,2*x*z+2*w*y,2*x*y+2*z*w,1-2*x*x-2*z*z,2*y*z-2*w*x,2*x*z-2*y*w,2*y*z+2*w*x,1-2*x*x-2*y*y],axis=1).reshape(-1,3,3)
first=None
for clip in g['animations']:
    name=clip['name']
    frames={'talk':120,'stay':180,'pull':66,'flinch':36}[name]
    tracks={}
    for ch in clip['channels']:
        key=ch['target']
        sampler=clip['samplers'][ch['sampler']]
        assert sampler['interpolation']=='LINEAR'
        assert np.allclose(acc(sampler['input'])[:,0],np.arange(frames+1)/30)
        a=acc(sampler['output']).astype(float)
        assert np.allclose(a[0],a[-1])
        if name in ('talk','stay'):assert np.allclose(a[1]-a[0],a[-1]-a[-2])
        tracks[key['node'],key['path']]=a
    world={0:np.eye(4)}
    for i in indices:
        m=np.tile(np.eye(4),(frames+1,1,1))
        m[:,:3,:3]=mats(tracks[i,'rotation'])*np.asarray(tracks.get((i,'scale'),n[i].get('scale',[1,1,1]))).reshape(-1,1,3)
        m[:,:3,3]=tracks[i,'translation']
        world[i]=world[parents[i]]@m
    pal=np.stack([world[i] for i in indices],axis=1)@ib
    if first is None:first=pal[0]
    assert np.allclose(first,pal[0])
    assert np.allclose(pal[:,0],np.eye(4),atol=1e-6)
    for mesh in g['meshes']:
        p=mesh['primitives'][0]
        a={k:acc(i) for k,i in p['attributes'].items()}
        vs=a['POSITION']
        w,j=a['WEIGHTS_0'],a['JOINTS_0']
        skin=np.zeros((len(vs),32))
        np.add.at(skin,(np.arange(len(vs))[:,None],j),w)
        points=np.column_stack((vs,np.ones(len(vs))))
        seq=np.stack([np.einsum('ijk,ik->ij',(skin@m.reshape(32,-1)).reshape(-1,4,4),points) for m in pal])[:,:,:3]
        if mesh['name']=='body':
            foot=skin[:,[j for j,i in enumerate(indices) if n[i]['name'].startswith(('foot','toe','shin','leg'))]].sum(1)>.999
            slip=np.max(np.linalg.norm(seq[:,foot]-seq[0,foot],axis=2))*1000
            assert slip<5
            print(name,frames+1,'keys per joint, floor',round(1000*seq[:,:,1].min(),3),'mm. Leg drift',round(slip,5),'mm')
        if mesh['name']=='coil':
            # Reconstruct rings by U on the measuring span, welding only
            # the two sides of its UV cut. Test the actual exported skin.
            uv=a['TEXCOORD_0']*1024-.5
            live=(uv[:,0]<457)&(uv[:,1]>=811.99)&(uv[:,1]<880)
            rings=[]
            for x in np.unique(uv[live,0]):
                ix=np.where(live & (uv[:,0]==x))[0]
                ix=ix[np.unique(vs[ix],axis=0,return_index=True)[1]]
                assert len(ix)==6
                rings.append(seq[:,ix])
            rings=np.stack(rings,1)
            assert len(rings[0])==26
            centers=rings.mean(2)
            dist=np.linalg.norm(np.diff(centers,axis=1),axis=2)
            ratio=dist/dist[0]
            print(name,'payout, min and max segment ratio',np.round([ratio.min(),ratio.max()],4),'floor',np.round(rings[...,1].min(),5))
            assert ratio.max()<=1.15 and ratio.min()>=.85
        if mesh['name']=='line':
            assert np.allclose(seq,vs,atol=1e-6)
            cut=np.unique(vs[vs[:,2]==vs[:,2].min()],axis=0)
            miss=np.max(np.min(np.linalg.norm(rings[:,-1,:,None]-cut[None,None],axis=3),axis=2))
            print('Road join maximum separation',round(miss*1000,6),'mm')
            assert miss<1e-6
print('OK')
