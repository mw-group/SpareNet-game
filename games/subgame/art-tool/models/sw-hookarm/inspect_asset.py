"""Check the exported bytes, independently evaluating the glTF hierarchy."""
import numpy as np
from mathutils import Quaternion
from publish import read
from moves import *
from check import report
from collections import Counter
from mathutils.bvhtree import BVHTree

def shells(m):
    nxt=[set() for p in m.V]
    for a,b,c in m.faces:
        nxt[a].update([b,c]);nxt[b].update([a,c]);nxt[c].update([a,b])
    used=set()
    sizes=[]
    for i in range(len(nxt)):
        if i in used:continue
        queue=[i];used.add(i)
        for n in queue:
            queue.extend(nxt[n]-used);used.update(nxt[n])
        sizes.append(len(queue))
    return sizes

def verify(meshes):
    g,buf=read('out/sw-hookarm.glb')
    def data(i):
        a=g['accessors'][i];b=g['bufferViews'][a['bufferView']]
        dtype={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        return np.frombuffer(buf,dtype=dtype,offset=b.get('byteOffset',0)+a.get('byteOffset',0),
            count=b['byteLength']//np.dtype(dtype).itemsize).reshape(a['count'],-1)
    nodes=g['nodes'];ids={n['name']:i for i,n in enumerate(nodes)}
    sk=g['skins'][0];joints=sk['joints']
    assert sk['name']=='sw-weigher' and set(nodes[i]['name'] for i in joints)==set(bones)
    assert all(ids[n] in nodes[ids[p]]['children'] for n,(p,_,_) in bones.items() if p)
    assert not g.get('cameras') and not g.get('extensionsUsed')
    assert [a['name'] for a in g['animations']]==['idle','walk']
    ib=data(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    view=g['bufferViews'][g['images'][0]['bufferView']]
    jpeg=buf[view['byteOffset']:view['byteOffset']+view['byteLength']]
    i=jpeg.index(b'\xff\xc0')
    assert jpeg[i+5:i+9]==b'\x04\x00\x04\x00'
    prim={m['name']:m['primitives'][0] for m in g['meshes']}
    tx=[];count=0;area=0
    for m in meshes:
        p=prim[m.name];a=p['attributes']
        assert set(a)=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
        weights=data(a['WEIGHTS_0'])
        assert np.max(abs(weights.sum(1)-1))<1e-5 and weights.shape[1]==4
        ix=data(p['indices']).reshape(-1,3)
        count+=len(ix)
        uv=data(a['TEXCOORD_0'])[ix].astype('d')
        tx.extend(uv)
        area+=abs(np.linalg.det(uv[:,1:]-uv[:,:1])).sum()/2
        pieces=shells(m)
        print(m.name,'triangles',len(ix),'shells by vertex count',pieces)
        assert len(ix)==len(m.faces) and len(pieces)==(5 if m.name=='body' else 2)
        if m.name=='body':
            charts=Counter(name for name,uv in m.maps)
            masses=[charts[f'mass{k}']+charts[f'plug{k}0']+charts[f'plug{k}-1'] for k in range(4)]
            print('chest triangles including caps',masses)
            assert all(0<t<=60 for t in masses)
        if m.name=='arm':
            js=data(a['JOINTS_0'])
            cw=(weights*(js==joints.index(ids['cord']))).sum(1)
            cord=np.unique(data(a['POSITION'])[cw>.9999],axis=0)
            assert len(cord)==16
    print('atlas coverage',round(area*100,2),'percent')
    assert 3050<=count<=3200 and len(prim)==2
    pts,index=np.unique(np.array(tx).reshape(-1,2),axis=0,return_inverse=True)
    assert pts.min()>=4/1024 and pts.max()<=1020/1024
    tri=index.reshape(-1,3).tolist()
    tree=BVHTree.FromPolygons(np.column_stack([pts,pts[:,0]*0]).tolist(),tri,all_triangles=True)
    assert not [(i,j) for i,j in tree.overlap(tree) if i<j and not set(tri[i])&set(tri[j])]
    def pose(channels):
        world=np.zeros((len(nodes),4,4))
        for n,(parent,_,_) in bones.items():
            i=ids[n]
            nd=nodes[i];attributes=channels.get(i,{})
            def chan(s,d):return attributes.get(s,nd.get(s,d))
            x,y,z,w=chan('rotation',(0,0,0,1))
            mat=np.eye(4)
            mat[:3,:3]=np.array(Quaternion((w,x,y,z)).to_matrix())*chan('scale',(1,1,1))
            mat[:3,3]=chan('translation',(0,0,0))
            world[i]=mat if not parent else world[ids[parent]]@mat
        return world
    bind=pose({})
    print('bind matrix error',np.max(abs(bind[joints]@ib-np.eye(4))))
    assert np.max(abs(bind[joints]@ib-np.eye(4)))<.0001
    # Move the sibling in forearm space. Measure both octagons after applying IBMs.
    for k in (1,55,60):
        tr=np.array(nodes[ids['hook']]['translation'])
        tr[1]+=(k-1)*.1
        world=pose({ids['cord']:{'scale':[1,k,1]},ids['hook']:{'translation':tr}})
        mat=world[ids['cord']]@ib[joints.index(ids['cord'])]
        cable=cord@mat[:3,:3].T+mat[:3,3]
        dist=np.linalg.norm(cable-world[ids['hook'],:3,3],axis=1)
        err=abs(np.sort(dist)[:8]-.009).max()
        print(k,'x leader, max radial error in mm',round(1000*err,4))
        assert err<.00005
    for an in g['animations']:
        name=an['name'];fn=walk if name=='walk' else idle
        tracks=[]
        targets=set()
        for c in an['channels']:
            s=an['samplers'][c['sampler']]
            t=data(s['input']).ravel()*30.
            vals=data(s['output'])
            assert s['interpolation']=='LINEAR' and vals.shape[0]==len(t) and np.all(np.diff(t)>0)
            assert abs(t[-1]-lengths[name])<.0001 and abs(t[0])<.0001
            assert np.allclose(vals[0],vals[-1],atol=1e-6)
            i=c['target']['node']
            if i==ids['root']:assert np.all(vals==vals[0])
            targets.add(i)
            tracks.append((i,c['target']['path'],vals))
        assert targets==set(joints)
        def sample(q):
            j=np.clip(t.searchsorted(q),1,len(t)-1)
            r=float((q-t[j-1])/(t[j]-t[j-1]))
            d={}
            for i,k,vals in tracks:
                a,b=vals[j-1],vals[j]
                if k=='rotation':
                    qa,qb=[Quaternion((w,x,y,z)) for x,y,z,w in (a,b)]
                    x=qa.slerp(qb,r)
                    val=[x.x,x.y,x.z,x.w]
                else:val=lerp(a,b,r)
                d.setdefault(i,{})[k]=val
            return pose(d)
        mx=0
        for frame in range(lengths[name]+1):
            p=fn(frame);state=sample(frame)
            expected=np.array([p.p[nodes[i]['name']] for i in joints])
            actual=state[joints,:3,3]*1000
            mx=max(mx,np.linalg.norm(expected[:,[0,2,1]]*[1,1,-1]-actual,axis=1).max())
        print(name,'max position error',round(mx,4),'mm')
        assert mx<.24
        if name=='walk':
            drift=[]
            for q in np.arange(0,33,.05):
                world=sample(q)
                for s,lag in [('L',0),('R',16.5)]:
                    u=(q-lag)%33
                    if u>16.65:continue
                    offset=69 if u<2.7 else -226
                    i=ids['foot'+s] if u<2.7 else ids['toe'+s]
                    shoe=world[i]@ib[joints.index(i)]
                    contact=shoe@v(sides[s]*.108,0,-offset*.001,1)
                    drift.append(length(contact[:3]*1000-v(sides[s]*108,0,691-offset-speed*u)))
            print('Worst contact error',max(drift),'mm')
            assert max(drift)<15
        collisions=Counter()
        for frame in t:
            collisions.update(report(meshes,fn(float(frame))))
        print(name,'mesh checks',collisions)
        assert not collisions
    for n in tests:assert not report(meshes,test_pose(n)),n
    print('Verified hard poses')
    return round(max(drift),1),round(area*100,2),masses
