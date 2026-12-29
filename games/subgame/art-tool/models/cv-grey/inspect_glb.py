import numpy as np
import json,struct,io
from collections import defaultdict,Counter
from pathlib import Path
from PIL import Image
def inspect(path='out/cv-grey.glb'):
    data=Path(path).read_bytes()
    assert struct.unpack_from('<4sII',data)==(b'glTF',2,len(data))
    glen=struct.unpack_from('<I',data,12)[0]
    g=json.loads(data[20:20+glen])
    buf=memoryview(data)[28+glen:]
    def view(idx):
        v=g['bufferViews'][idx]
        i=v.get('byteOffset',0)
        return buf[i:i+v['byteLength']]
    def read(idx):
        a=g['accessors'][idx]
        return np.frombuffer(view(a['bufferView']),{5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
    assert len(g['images'])==len(g['materials'])==1
    assert 'uri' not in g['images'][0]
    assert 'animations' not in g and 'cameras' not in g
    im=Image.open(io.BytesIO(view(g['images'][0]['bufferView'])))
    assert im.size==(1024,1024) and im.format=='JPEG'
    nodes=g['nodes']
    plan=json.load(open('out/plan.json'))
    assert {n['name'] for n in nodes}=={s['object'] for s in plan['solids']+plan['ramps']}
    edges=defaultdict(list)
    objects={}
    tri=[]
    tri2=[]
    for n in nodes:
        assert set(n)=={'name','mesh'}
        for prim in g['meshes'][n['mesh']]['primitives']:
            assert set(prim['attributes'])=={'POSITION','NORMAL','TEXCOORD_0'}
            vert,nrm,uv=[read(prim['attributes'][k]) for k in ('POSITION','NORMAL','TEXCOORD_0')]
            assert uv.min()>=0 and uv.max()<=1
            idx=read(prim['indices']).reshape(-1,3)
            tr=vert[idx]
            norms=np.cross(tr[:,1]-tr[:,0],tr[:,2]-tr[:,0])
            assert (norms*nrm[idx[:,0]]).sum(1).min()>0
            for t in tr:
                pts=[tuple(round(float(x),5) for x in p) for p in t]
                for a,b in zip(pts,pts[1:]+pts[:1]):edges[tuple(sorted((a,b)))].append((len(tri),a>b,n['name']))
                tri.append(t)
                tri2.append(tuple(sorted(pts)))
    assert len(set(tri2))==len(tri2)
    assert len(tri)<=6000
    print('triangles',len(tri),'objects',len(nodes),'cover',sum(n['name'].startswith('cover') for n in nodes))
    bad=[(edge,l) for edge,l in edges.items() if len(l)!=2 or l[0][1]==l[1][1]]
    print('edge count histogram',Counter(map(len,edges.values())),'bad',len(bad))
    for item in bad[:14]:print(item)
    def shells(separate):
        parent=list(range(len(tri)))
        def parentOf(i):
            while i!=parent[i]:
                parent[i]=parent[parent[i]];i=parent[i]
            return i
        for e,l in edges.items():
            for m in l[1:]:
                if not separate or m[2]==l[0][2]:parent[parentOf(m[0])]=parentOf(l[0][0])
        return len({parentOf(i) for i in range(len(tri))})
    print('components (welded, by object)',shells(False),shells(True))
    check_routes(tri,plan)
    return len(tri),shells(True),shells(False),len(bad)

def check_routes(tri,plan):
    # Query actual rendered triangles, including parts where the box proxy has a bevel.
    # Validate the route support surfaces, overhead clearance and sight lines independently.
    tri=np.asarray(tri,dtype=np.float64)
    v=tri[:,0]
    e1=tri[:,1]-v
    e2=tri[:,2]-v
    normal=np.cross(e1,e2)
    def hits(start,delta):
        p=np.cross(delta,e2)
        det=np.einsum('ij,ij->i',e1,p)
        ok=np.abs(det)>1e-10
        inv=1/np.where(ok,det,1)
        s=start-v
        u=inv*np.einsum('ij,ij->i',s,p)
        q=np.cross(s,e1)
        a=inv*(q@delta)
        t=inv*np.einsum('ij,ij->i',q,e2)
        return ok&(u>=-1e-7)&(a>=-1e-7)&(u+a<=1.0000001)&(t>=0)&(t<=1)
    for r in plan['sights']:
        a,b=np.asarray(r['points'])
        assert not hits(a,b-a).any(),r
    samples=set()
    for way in plan['ways']:
        points=np.array(way['points'])
        ds=np.linalg.norm(np.diff(points,axis=0),axis=1)
        assert abs(ds.sum()-way['length'])<.001
        assert abs(ds.sum()/5-way['time'])<.0001
        for a,b,d in zip(points,points[1:],ds):
            samples.update(map(tuple,np.round(np.linspace(a,b,int(d*40)+2),6)))
    x,y,z=np.array(list(samples)).T
    floor=np.zeros_like(y,dtype=bool)
    for i in np.where(abs(normal[:,1])>1e-9)[0]:
        lo,hi=tri[i].min(axis=0),tri[i].max(axis=0)
        ids=np.flatnonzero((x>=lo[0]-1e-6)&(x<=hi[0]+1e-6)&(z>=lo[2]-1e-6)&(z<=hi[2]+1e-6))
        if not len(ids):continue
        u=x[ids]-v[i,0];w=z[ids]-v[i,2]
        d=-normal[i,1]
        a=(u*e2[i,2]-w*e2[i,0])/d
        b=(w*e1[i,0]-u*e1[i,2])/d
        mask=(a>=-1e-5)&(b>=-1e-5)&(a+b<=1.00001)
        height=v[i,1]+a[mask]*e1[i,1]+b[mask]*e2[i,1]-y[ids[mask]]
        assert not np.any((height>.0001)&(height<1.7999)),(i,tri[i])
        if normal[i,1]>0:floor[ids[mask][abs(height)<.0001]]=True
    assert floor.all(),(np.sum(~floor),np.column_stack((x,y,z))[~floor][:5])
    print('GLB walk surfaces and headroom verified at',len(samples),'route samples. Clear rays:',len(plan['sights']))

if __name__=='__main__':inspect()
