"""Independent glTF skin/animation readback, including frame-by-frame floor and hand contact."""
from proof import *
import io,json,struct
from types import SimpleNamespace
raw=open('out/sw-sweeper.glb','rb').read()
assert raw[:4]==b'glTF' and len(raw)==struct.unpack_from('<I',raw,8)[0]
end=20+struct.unpack_from('<I',raw,12)[0]
g=json.loads(raw[20:end]);buf=raw[end+8:]
def read(i):
    a=g['accessors'][i]
    b=g['bufferViews'][a['bufferView']]
    return np.frombuffer(buf,dtype={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],
        offset=b.get('byteOffset',0)+a.get('byteOffset',0),count=a['count']*{'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]).reshape(a['count'],-1)
assert len(g['images'])==1 and len(g['materials'])==1 and len(g['meshes'])==2
assert not g.get('cameras') and 'KHR_draco_mesh_compression' not in g.get('extensionsUsed',[])
image=g['images'][0];bv=g['bufferViews'][image['bufferView']];b0=bv['byteOffset']
tex=Image.open(io.BytesIO(buf[b0:b0+bv['byteLength']]))
assert tex.size==(1024,1024) and tex.format=='JPEG'
assert np.ptp(np.asarray(tex),axis=-1).max()==0
nodes=g['nodes']
skin=g['skins'][0];assert skin['name']=='sw-sweeper'
order=skin['joints']
ids=[next(j for j in order if nodes[j]['name']==n) for n in bones]
assert [nodes[i]['name'] for i in ids]==list(bones)
inv=read(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float)
idx=[order.index(j) for j in ids]
inv=inv[idx]
parents={k:i for i,n in enumerate(nodes) for k in n.get('children',[])}
for j,n in zip(ids,bones):
    assert nodes[parents[j]]['name']==(bones[n][0] or 'sw-sweeper')
channels={}
for a in g['animations']:
    n=a['name'];channels[n]={}
    for ch in a['channels']:
        s=a['samplers'][ch['sampler']]
        assert s['interpolation']=='LINEAR'
        ts=read(s['input']).ravel()
        assert np.allclose(ts*30,np.arange(clips[n]+1))
        k=ch['target'];assert k['node'] in ids
        array=read(s['output']).astype(float)
        channels[n][k['node'],k['path']]=array
        assert np.allclose(array[0],array[-1],atol=1e-6)
        if k['node']==ids[0]:assert np.allclose(array,array[:1])
    assert len(channels[n])==len(bones)*2
assert set(channels)==set(clips)
def palette_glb(act,t):
    world={}
    for j in ids:
        node=nodes[j]
        def val(kind,default):
            ch=channels.get(act,{}).get((j,kind))
            if ch is None:return node.get(kind,default)
            return mix(ch[int(t)],ch[min(int(t)+1,len(ch)-1)],t%1)
        x,y,z,w=unit(np.array(val('rotation',[0,0,0,1])))
        R=I+2*np.array([[-y*y-z*z,x*y-z*w,x*z+y*w],[x*y+z*w,-x*x-z*z,y*z-x*w],[x*z-y*w,y*z+x*w,-x*x-y*y]])
        M=np.eye(4);M[:3,:3]=R*node.get('scale',[1,1,1]);M[:3,3]=val('translation',O)
        world[j]=world.get(parents[j],np.eye(4))@M
    return np.array(list(world.values()))@inv
flip=turn(90)
class Game:
    def __init__(self,m):
        p=m['primitives'][0];self.name=m['name']
        assert not p.get('targets') and len(m['primitives'])==1
        a=p['attributes']
        assert set(a)=={'POSITION','NORMAL','TEXCOORD_0','WEIGHTS_0','JOINTS_0'}
        self.T=read(p['indices']).astype(int).reshape(-1,3)
        self.U=read(a['TEXCOORD_0'])[self.T].astype(float)*1024
        self.P=read(a['POSITION']).astype(float)
        self.bind=self.P@flip.T
        self.W=np.zeros((len(self.P),len(ids)))
        weights=read(a['WEIGHTS_0'])
        assert np.allclose(weights.sum(1),1,atol=1e-5)
        np.add.at(self.W,(np.arange(len(self.P))[:,None],read(a['JOINTS_0'])),weights)
        self.W=self.W[:,idx]
        normals=read(a['NORMAL'])
        assert np.max(np.abs(np.linalg.norm(normals,axis=1)-1))<.001
        print(self.name,len(self.T),'triangles, bounds',self.bind.min(0).round(4),self.bind.max(0).round(4),
              'max influences',np.sum(self.W>0,axis=1).max())
    def deformed(self,act,t):
        mat=(self.W@palette_glb(act,t).reshape(len(ids),16)).reshape(-1,4,4)
        return np.einsum('ijk,ik->ij',mat[:,:3],np.column_stack([self.P,np.ones(len(self.P))]))@flip.T
    def skin(self,d):
        if d[0] in clips or not d[0]:return self.deformed(*d)
        mat=(self.W@palette(pose(*d)).reshape(len(ids),12)).reshape(-1,3,4)
        return np.einsum('ijk,ik->ij',mat,np.column_stack([self.bind,np.ones(len(self.bind))]))
def uvcheck(models):
    # Boundaries in texture space, connected components and exact closest segment distance.
    count=0;components=[];coverage=0
    for m in models:
        uv=m.U
        coverage+=np.abs(np.linalg.det(uv[:,:2]-uv[:,2:])).sum()/2
        edges=defaultdict(list)
        for i,t in enumerate(uv):
            for j in range(3):edges[tuple(sorted((tuple(t[j]),tuple(t[j-1]))))].append(i)
        adj=defaultdict(list)
        for e,f in edges.items():
            if len(f)==2:adj[f[0]].append(f[1]);adj[f[1]].append(f[0])
            else:assert len(f)==1
        seen={}
        for i in range(len(uv)):
            if i in seen: continue
            part=[i];seen[i]=count
            for k in part:
                for j in adj[k]:
                    if j not in seen:seen[j]=count;part.append(j)
            components.append([e for e,f in edges.items() if len(f)==1 and seen.get(f[0])==count])
            count+=1
    gap=1e6
    for i,seg in enumerate(components):
        p=np.array(seg).reshape(-1,1,2)
        others=np.array([e for j,b in enumerate(components) if j!=i for e in b])
        a=others[:,0];r=others[:,1]-a
        q=p-a;h=np.clip((q*r).sum(2)/(r*r).sum(1),0,1)
        gap=min(gap,np.linalg.norm(q-h[:,:,None]*r,axis=2).min())
    print('atlas',count,'islands, minimum separation',gap,'coverage',coverage/1024**2)
    assert gap>=7.99
def validate():
    objects=sorted([Game(m) for m in g['meshes']],key=lambda m:m.name=='board')
    a,b=objects
    assert len(b.T)<=200 and len(a.T)+len(b.T)<=2600
    uvcheck(objects)
    props=b.bind[b.W[:,list(bones).index('board')]>.999]
    assert np.allclose(np.ptp(props[props[:,2]<.301],axis=0),[1.9,.14,.3],atol=.0001)
    assert np.isclose(a.bind[:,2].max(),2.6,atol=.0001)
    # Match the file's split export vertices to the control mesh by rest position
    src=build()
    def key(p):return tuple(np.round(p,5))
    for m,s in zip(objects,src):
        m.ind=np.array([np.argmin(np.linalg.norm(m.bind-p,axis=1)) for p in s.P])
        assert np.allclose(m.bind[m.ind],s.P,atol=2e-6)
    tip=np.where(a.bind[:,2]<.0001)[0];floor=np.where(b.bind[:,2]<.0001)[0]
    from test import check
    for name,n in clips.items():
        pts=np.array([a.deformed(name,t) for t in range(n+1)])
        wood=np.array([b.deformed(name,t) for t in range(n+1)])
        ground=np.abs(wood[:,floor,2]).max()
        assert ground<.0001
        board_vertices=b.W[:,list(bones).index('board')]>.999
        D=.5*(wood[:,board_vertices,1].max(1)+wood[:,board_vertices,1].min(1))
        assert np.allclose(D,-1.2 if name=='sweeps' else -.75,atol=.0001)
        cross=0;delta=0
        for t in range(n+1):
            pair=[]
            for m,s,p in zip(objects,src,[pts,wood]):
                actual=p[t,m.ind]
                delta=max(delta,np.abs(actual-s.skin(pose(name,t))).max())
                pair.append(SimpleNamespace(P=actual,T=s.T,skin=lambda d,Q=actual:Q))
            cross+=len(check(pair,None))
        print(name,'seconds',n/30,'sole plane error',ground,'intersections',cross,'max difference from controls',delta)
        assert cross==0 and delta<.01
        if name=='sweeps':
            for side,start in [('L',0),('R',24)]:
                for joint in ('foot','gown'):
                    mask=(a.W[:,list(bones).index(joint+side)]>.999)&(a.bind[:,2]<.016)
                    assert mask.any()
                    contact=pts[start:start+25,mask]
                    contact=contact-contact[:1]
                    contact[:,:,1]-=np.arange(25)[:,None]*1.6/30
                    slip=np.linalg.norm(contact,axis=2).max()
                    assert slip<.015
                    print('slip',joint+side,round(slip*1000,3),'mm')
    return objects
if __name__=='__main__':
    import proof
    proof.pose=lambda act,t:(act,t)
    proof.setup(validate(),tex.convert('L'))
    if os.path.isfile('sheet.py'):
        import sheet
        sheet.layout()
