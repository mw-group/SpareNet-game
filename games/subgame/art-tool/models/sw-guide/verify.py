"""Read the final binary, evaluate each skin without Blender and check bind/posed positions."""
import numpy as np
import json,struct,io
from PIL import Image
from guide import sculpt,bones,pose
from distant import low
def matrix(n):
    x,y,z,w=n.get('rotation',(0,0,0,1))
    m=np.eye(4)
    r=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    m[:3,:3]=(np.eye(3)+2*w*r+2*r@r)*n.get('scale',(1,1,1))
    m[:3,3]=n.get('translation',(0,0,0))
    return m
def components(m):
    adj=[set() for _ in m.p]
    for f in m.f:
        for i in f:adj[i].update(f)
    done=set();out=[]
    for i,a in enumerate(adj):
        if not a or i in done:continue
        q=[i];done.add(i)
        for j in q:
            for k in adj[j]:
                if k not in done:done.add(k);q.append(k)
        out.append(len(q))
    return out
def registration(body,eyes):
    """Correspondences hand picked on plates.png, in the same two frames as proof.overlay."""
    from portrait import unpoint
    p=np.array([unpoint(v) for v in body.p])
    # Globe centre on the visible cap. The two halves of the face share a mould.
    iris=unpoint(eyes.p[27])
    front=[('eye inside',383,417,357),('eye outside',394,511,344),
           ('lid',387,455,334),('iris',None,460,346),
           ('nose wing',196,411,477),('nose base',207,368,487),
           ('upper lip',445,380,522),('lip seam',478,368,546),
           ('mouth corner',469,430,546),('low jaw',331,445,631),
           ('jaw angle',334,486,595),('chin',324,368,662)]
    side=[('iris',None,883,338),('lid',387,872,330),
          ('nose tip',162,794,447),('nose base',207,831,478),
          ('upper lip',445,829,514),('lip seam',478,849,535),
          ('mouth corner',469,882,540),('lower lip',477,842,551),
          ('chin',324,906,652),('jaw',330,986,637)]
    head=662.0 # visible head height on the front plate, in pixels
    for label,targets in [('front',front),('profile',side)]:
        errors={}
        for feature,i,u,v in targets:
            x,d,h=iris if i is None else p[i]
            a,b=(368+x,h) if label=='front' else (d,h-9)
            errors[feature]=round(float(np.hypot(a-u,b-v)),2)
        print('registration',label,errors,'px, max',round(max(errors.values())/head*100,2),'% of head')
        assert max(errors.values())<=.02*head

def validate(stem,meshes):
    s=open('out/'+stem+'.glb','rb').read()
    assert struct.unpack_from('<4sII',s)==(b'glTF',2,len(s))
    size=struct.unpack_from('<I',s,12)[0]
    g=json.loads(s[20:20+size])
    buf=s[28+size:]
    def view(idx):
        b=g['bufferViews'][idx]
        i=b.get('byteOffset',0)
        return buf[i:i+b['byteLength']]
    def acc(idx):
        a=g['accessors'][idx]
        return np.frombuffer(view(a['bufferView']),{5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']]).reshape(a['count'],-1)
    assert {m['name'] for m in g['meshes']}=={m.name for m in meshes}
    assert len(g['meshes'])==5
    skin=g['skins'][0]
    ibm=acc(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    nodes=g['nodes']
    assert {nodes[i]['name'] for i in skin['joints']}==set(bones)
    assert len(skin['joints'])==60 and skin['name']=='sw-guide'
    parents={j:i for i,x in enumerate(nodes) for j in x.get('children',[])}
    for j in skin['joints']:
        assert nodes[parents[j]]['name']==(bones[nodes[j]['name']][0] or 'sw-guide')
    assert g['extensionsUsed']==['KHR_materials_unlit']
    assert all('targets' not in p and 'extensions' not in p for m in g['meshes'] for p in m['primitives'])
    for m in g['materials']:
        assert 'KHR_materials_unlit' in m['extensions']
        tid=m['pbrMetallicRoughness']['baseColorTexture']['index']
        assert g['textures'][tid]['source']==int(m['name']=='hair_cut')
        if m['name']=='hair_cut':assert m['doubleSided'] and m['alphaMode']=='MASK' and m['alphaCutoff']==.5
    expected_images=[('image/jpeg',(1024,1024))]
    if stem=='sw-guide':expected_images.append(('image/png',(256,512)))
    assert [(im['mimeType'],Image.open(io.BytesIO(view(im['bufferView']))).size) for im in g['images']]==expected_images
    assert {a['name'] for a in g['animations']}=={'you','give','stand','lamp','closed'}
    assert 'cameras' not in g
    print(stem,[(m.name,len(m.f),components(m)) for m in meshes])
    print('images',[(im['mimeType'],Image.open(io.BytesIO(view(im['bufferView']))).size) for im in g['images']])
    for clip in [None]+g['animations']:
        nodes=[dict(n) for n in g['nodes']]
        name='rest'
        if clip:
            name=clip['name']
            assert len(clip['channels'])==120
            assert {(c['target']['node'],c['target']['path']) for c in clip['channels']}=={
                (i,path) for i in skin['joints'] for path in ('translation','rotation')}
            for c in clip['channels']:
                a=clip['samplers'][c['sampler']];t=c['target']
                assert len(acc(a['input']))==1
                nodes[t['node']][t['path']]=acc(a['output'])[0].astype(float)
        mats={}
        def visit(i,p):
            mats[i]=p@matrix(nodes[i])
            for child in nodes[i].get('children',[]):visit(child,mats[i])
        for i in g['scenes'][0]['nodes']:visit(i,np.eye(4))
        skinmats=np.array([mats[i] for i in skin['joints']])@ibm
        n=0;err=[];bounds=[]
        for mesh in g['meshes']:
            m=next(m for m in meshes if m.name==mesh['name'])
            expected=pose(name).skin(m)
            lookup={tuple((np.array(p)[[0,2,1]]*[1,1,-1]*.001).astype('f')):i for i,p in enumerate(m.p)}
            for prim in mesh['primitives']:
                attrs=prim['attributes']
                assert set(attrs)=={'POSITION','JOINTS_0','TEXCOORD_0','WEIGHTS_0','NORMAL'}
                n+=len(acc(prim['indices']))//3
                P=acc(attrs['POSITION']);A=acc(attrs['WEIGHTS_0']);J=acc(attrs['JOINTS_0'])
                assert np.allclose(A.sum(1),1,atol=.0001)
                assert np.isfinite(P).all() and np.isfinite(acc(attrs['NORMAL'])).all()
                assert np.allclose(np.linalg.norm(acc(attrs['NORMAL']),axis=1),1,atol=.001)
                uv=acc(attrs['TEXCOORD_0']);assert uv.min()>=0 and uv.max()<=1
                V=np.einsum('ni,nijk,nk->nj',A,skinmats[J],np.column_stack([P,np.ones(len(P))]))[:,:3]*1000
                bounds.append(V[:,1])
                ids=np.array([lookup.get(tuple(p),-1) for p in P])
                for j in np.where(ids<0)[0]:
                    ids[j]=np.linalg.norm(np.array(m.p)-P[j][[0,2,1]]*[1000,-1000,1000],axis=1).argmin()
                err.append(np.abs(V-expected[ids][:,[0,2,1]]*[1,1,-1]).max())
            if err[-1]>.003:print(mesh['name'],err[-1])
        print(name,n,'tris, height limits',np.round([np.min(np.concatenate(bounds)),np.max(np.concatenate(bounds))],3),'mm, skin error',round(max(err),6))
        assert max(err)<.003
        assert n==sum(len(m.f) for m in meshes)
        assert n<=(8000 if stem=='sw-guide' else 1100)
        assert abs(np.min(np.concatenate(bounds)))<.001
        if name=='rest':assert abs(np.max(np.concatenate(bounds))-1720)<.1
    return view(g['images'][0]['bufferView'])
def check_atlas(meshes):
    # Connected regions of the flat paint. Stacked mirrored shells share a
    # region. A box separation is a conservative lower bound on the gutter.
    for tex in set(t for m in meshes for t in m.tex):
        graph={}
        for m in meshes:
            for uv,t in zip(m.uv,m.tex):
                if t!=tex:continue
                q=list(map(tuple,uv))
                assert abs(np.linalg.det(np.subtract(uv[1:],uv[:1])))>1e-6
                for a in q:graph.setdefault(a,set()).update(q)
        seen=set();boxes=[]
        for a in graph:
            if a in seen:continue
            seen.add(a);island=[a]
            for b in island:
                for c in graph[b]-seen:
                    seen.add(c);island.append(c)
            boxes.append((np.min(island,0),np.max(island,0)))
        gap=min(np.linalg.norm(np.maximum(0,np.maximum(a-y,x-b)))
                for i,(a,b) in enumerate(boxes) for x,y in boxes[:i])
        print('Atlas',tex,len(boxes),'distinct regions, minimum bounding box gap',round(gap,2),'px')
        assert gap>=8

def check_cloth(meshes):
    from crossings import collisions
    from atelier import Mesh
    body,eyes,hair,lamp,cord=meshes
    both=Mesh('hand and lantern')
    both.f=body.f+[[a+len(body.p) for a in f] for f in lamp.f]
    for key in ('rest','lamp','you','give','stand','closed'):
        f=pose(key)
        hits=collisions(both,np.vstack((f.skin(body),f.skin(lamp))))
        assert not hits,(key,hits[:6])
    print('Body, sleeves and lantern clear in bind and five poses')

def check_fit(body,hair):
    """Test the visible joins on the dialogue mesh in millimetres."""
    from crossings import collisions
    from atelier import Mesh
    assert len(body.bodice[0])==24
    # The meshes share an edge along the forehead. Treat matching vertices
    # as neighbours, then check every other triangle against the hair.
    joined=Mesh('hair and body')
    index={tuple(p):i for i,p in enumerate(body.p)}
    ids=[index.get(tuple(p),i+len(body.p)) for i,p in enumerate(hair.p)]
    joined.f=body.f+[[ids[i] for i in tri] for tri in hair.f]
    for name in ('rest','lamp','you','give','stand','closed'):
        frame=pose(name)
        p=frame.skin(body)
        q=np.vstack([p,frame.skin(hair)])
        assert np.allclose(q[ids],q[len(p):],atol=.001,rtol=0)
        pairs=collisions(joined,q,range(len(body.f),len(joined.f)))
        assert not any(i<len(body.f) for i,j in pairs),name
        for side,i in body.feet.items():
            height=21 if side=='L' and name!='stand' else 0
            assert abs(p[i:i+81,2].min()-height)<.001
    print('Collar, hair clearance and toe heights verified')

def check_armholes(body):
    """Scan the front projection in the lamp pose at 1 mm intervals."""
    p=pose('lamp').skin(body)
    for distance,eye in [(1100,1330),(1100,1235),(2000,858),(np.inf,858)]:
        xy=(p[:,[0,2]]-[0,eye])/(1+p[:,1:2]/distance)+[0,eye]
        a=xy[np.asarray(body.f)]
        b=np.roll(a,1,axis=1)
        for z in range(1175,1300):
            crossing=(a[:,:,1]<z)!=(b[:,:,1]<z)
            x,y=a[crossing].T
            u,v=b[crossing].T
            intervals=(x+(u-x)*(z-y)/(v-y)).reshape(-1,2)
            for side in (1,-1):
                spans=np.sort(side*intervals,axis=1)
                spans=spans[spans[:,0].argsort()]
                start=spans[1:,0]
                end=np.maximum.accumulate(spans[:-1,1])
                assert not np.any((start>93)&(start<170)&(start>end+.001)),(distance,z,side)
    print('No front gaps between upper sleeves and bodice in lamp')

if __name__=='__main__':
    ms=sculpt()
    registration(*ms[:2])
    check_fit(ms[0],ms[2])
    check_armholes(ms[0])
    far=low(ms)
    for m in (ms,far):
        check_atlas(m)
        check_cloth(m)
    assert validate('sw-guide',ms)==validate('sw-guide-far',far)

