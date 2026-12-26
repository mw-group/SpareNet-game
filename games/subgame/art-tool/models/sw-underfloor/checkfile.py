"""Independent readback, skeleton evaluation and surface checks on the delivered binary."""
from theatre import *

import json,struct,io
from PIL import Image
def rot4(q):
    x,y,z,w=q/np.linalg.norm(q)
    return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+w*y)],
       [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
       [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def read():
    raw=open('out/sw-underfloor.glb','rb').read()
    magic,v,L,size=struct.unpack_from('<4sIII',raw)
    assert magic==b'glTF' and L==len(raw) and v==2
    g=json.loads(raw[20:20+size])
    def block(i):
        v=g['bufferViews'][i];o=28+size+v.get('byteOffset',0)
        return raw[o:o+v['byteLength']]
    def acc(i):
        a=g['accessors'][i]
        typ={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']]
        return np.frombuffer(block(a['bufferView']),dtype=typ,offset=a.get('byteOffset',0)).reshape(a['count'],-1)
    return g,acc,block
def uv_clearance(charts):
    # Measure the shortest distance from a boundary vertex to any edge
    # of another UV island after seam splits and export quantization.
    from collections import defaultdict
    uv=np.round(np.vstack(charts)*1024,4)
    edges=defaultdict(list)
    for idx,face in enumerate(uv):
        for a,b in zip(face,np.roll(face,1,axis=0)):
            edges[tuple(sorted((tuple(a),tuple(b))))].append(idx)
    adj=[[] for _ in uv]
    for ids in edges.values():
        for i in ids:adj[i].extend(ids)
    ids={}
    for i in range(len(uv)):
        if i in ids:continue
        queue=[i];ids[i]=i
        for j in queue:
            for k in adj[j]:
                if k not in ids:ids[k]=i;queue.append(k)
    boundary=[(e,ids[t[0]]) for e,t in edges.items() if len(t)==1]
    a,b=np.array([e for e,_ in boundary]).transpose(1,0,2)
    groups=np.array([i for _,i in boundary])
    r=a[:,None]-a[None,:];d=b-a
    u=np.clip((r*d[None]).sum(2)/(d*d).sum(1)[None],0,1)
    distance=np.linalg.norm(r-d[None]*u[:,:,None],axis=2)
    minimum=distance[groups[:,None]!=groups[None,:]].min()
    print(len(set(groups)),'UV islands, clearance',minimum,'px')
    assert minimum>=8
def verify():
    g,acc,block=read()
    assert len(g['images'])==len(g['textures'])==len(g['materials'])==1
    im=Image.open(io.BytesIO(block(g['images'][0]['bufferView'])))
    assert im.format=='JPEG' and im.size==(1024,1024)
    assert np.max(np.ptp(np.array(im),2))==0
    nodes=g['nodes'];names={v['name']:i for i,v in enumerate(nodes)}
    skin=g['skins'][0];ibm=acc(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    parent={ch:i for i,n in enumerate(nodes) for ch in n.get('children',[])}
    assert len(skin['joints'])==len(bones)
    for n,(pa,_,_) in bones.items():
        assert parent[names[n]]==names[pa or 'sw-underfloor']
    def global_pose(over):
        table={}
        def world(i):
            if i in table:return table[i]
            m=np.eye(4)
            n=nodes[i]
            m[:3,:3]=rot4(np.array(over.get((i,'rotation'),n.get('rotation',[0,0,0,1]))))
            m[:3,3]=over.get((i,'translation'),n.get('translation',[0,0,0]))
            if i in parent:m=world(parent[i])@m
            table[i]=m
            return m
        return np.stack([world(i) for i in skin['joints']])
    base=global_pose({})
    assert abs((base@ibm)-np.eye(4)).max()<1e-5
    meshes={'body':build().finalize(),'boards':planks()};streams={}
    charts=[]
    assert np.allclose(np.ptp(meshes['body'].V,axis=0)[1:],(.138,2.1))
    for k in sides:assert abs(norm(shoulder(k)-elbow(k))+norm(wrist(k)-elbow(k))-1)<1e-6
    for geom in g['meshes']:
        n=geom['name'];m=meshes[n]
        p,=geom['primitives']
        A={k:acc(v) for k,v in p['attributes'].items()}
        assert set(A)=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
        F=acc(p['indices']).reshape(-1,3)
        assert len(F)==len(m.F)
        P=A['POSITION'];J=A['JOINTS_0'];W=A['WEIGHTS_0']
        assert abs(W.sum(1)-1).max()<1.e-5
        P=P[:,[0,2,1]]*[1,-1,1]
        match=np.argmin(np.sum((P[:,None,:]-m.V[None,:,:])**2,2),axis=1)
        assert np.max(np.abs(P-m.V[match]))<1e-5
        D=Counter(tuple(sorted(q)) for f in match[F] for q in zip(f,np.roll(f,1)))
        assert set(D.values())=={2}
        assert len(np.unique(match))==len(m.V)
        uv=A['TEXCOORD_0']
        charts.append(uv[F])
        assert np.min(uv)>=0 and np.max(uv)<=1
        assert np.allclose(np.linalg.norm(A['NORMAL'],axis=1),1,atol=1e-5)
        print(n,len(F),'triangles',len(P),'export vertices. UV bounds',uv.min(0),uv.max(0),'influences',(W>0).sum(1).max())
        streams[n]=(match,np.column_stack((A['POSITION'],np.ones(len(P)))),J,W)
    uv_clearance(charts)
    assert {a['name'] for a in g['animations']}=={'listens','drags'}
    for anim in g['animations']:
        n=anim['name'];d={};ts=None
        for ch in anim['channels']:
            s=anim['samplers'][ch['sampler']]
            assert s['interpolation']=='LINEAR'
            ts=acc(s['input']).ravel()
            key=ch['target'];d[key['node'],key['path']]=a=acc(s['output'])
            assert np.isfinite(a).all()
            assert (abs(a[0]-a[-1]).max()<1e-6 and abs(a[1]-a[0]).max()<1e-6 and abs(a[-2]-a[-1]).max()<1e-6)
        assert set(i for i,path in d)==set(skin['joints'])
        assert np.allclose(ts,np.arange(len(ts))/30,atol=1.e-6)
        maxerror=0
        active=set()
        for (j,path),x in d.items():
            if np.ptp(x,0).max()>1e-5:active.add(nodes[j]['name'])
        print(n,len(ts),ts[-1],'active',sorted(active))
        assert 'root' not in active and (n!='drags' or active=={'board'})
        for index in range(len(ts)):
            world=global_pose({k:x[index] for k,x in d.items()})
            if n=='listens':
                assert abs(world[1,1,3]+1.3)<1e-5
            T=(world@ibm)[:,:3,:]
            sample=pose(n,index)
            for key,(match,P,J,W) in streams.items():
                V=np.einsum('ni,nijk,nk->nj',W,T[J],P)
                V=V[:,[0,2,1]]*[1,-1,1]
                if key=='body':
                    exposed=np.unique(match[V[:,2]>0])
                    if n=='drags':assert len(exposed)==0
                    else:
                        assert len(exposed)==28 and all(meshes[key].reg[i]=='handL' for i in exposed)
                maxerror=max(maxerror,abs(V-sample.positions(meshes[key])[match]).max())
        print('maximum skin error',maxerror)
        assert maxerror<.00002
if __name__=='__main__':verify()
