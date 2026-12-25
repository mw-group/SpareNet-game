"""Check published data, including the runtime skin at subframes, in glTF space."""
import numpy as np
from mathutils import Matrix,Quaternion
from publish import read
from rig import bones
from mathutils.bvhtree import BVHTree

def charts(mesh):
    pts=[];tris=[]
    for uv,faces in mesh:
        tris.extend((faces+len(pts)).tolist())
        pts.extend(uv.tolist())
    uv=np.array(pts)*1024
    tr=np.array(tris)
    parent=np.arange(len(uv))
    def root(i):
        while i!=parent[i]:
            parent[i]=parent[parent[i]]
            i=parent[i]
        return i
    edges=set()
    for f in tr:
        for i,j in zip(f,np.roll(f,1)):
            parent[root(i)]=root(j)
            e=(min(i,j),max(i,j))
            if e in edges:edges.remove(e)
            else:edges.add(e)
    # Exporters can split coincident vertices at normals or weight boundaries.
    ids={}
    for i,p in enumerate(uv):
        k=tuple(p)
        if k in ids:parent[root(i)]=root(ids[k])
        ids[k]=i
    label=np.array([root(i) for i in range(len(uv))])
    a,b=np.array(list(edges)).T
    A=uv[a];B=uv[b];delta=B-A;den=(delta**2).sum(1)
    gap=1.e3
    for i in set(label):
        q=uv[label==i];keep=(label[a]!=i)&(den>1.e-10)
        u=delta[keep];d=q[:,None,:]-A[None,keep,:]
        h=np.clip((d*u).sum(2)/den[keep],0,1)
        gap=min(gap,np.linalg.norm(d-h[:,:,None]*u,axis=2).min())
    tree=BVHTree.FromPolygons(np.column_stack([uv,np.zeros(len(uv))]).tolist(),tris,all_triangles=True)
    overlap=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(tris[i])&set(tris[j]) and not any(np.all(p==q) for p in uv[tr[i]] for q in uv[tr[j]])]
    assert gap>=8 and not overlap
    print('UV charts',len(set(label)),'nearest',round(float(gap),3),'px','overlaps',len(overlap),overlap[:4])


def topology(meshes):
    """Weld only for the check. The exported UV and object splits remain intact."""
    ids={};weight={};edges={};parent=[]
    def root(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]]
            i=parent[i]
        return i
    for name,p,tr,skin in meshes:
        index=[]
        for pt,w in zip(p,skin):
            key=tuple(pt)
            if key not in ids:
                ids[key]=len(parent)
                weight[key]=w
                parent.append(len(parent))
            else:assert np.max(abs(weight[key]-w))<1.e-6
            index.append(ids[key])
        for f in np.asarray(index)[tr]:
            for i,j in zip(f,np.roll(f,1)):
                assert i!=j and (i,j) not in edges
                edges[i,j]=name
                parent[root(i)]=root(j)
    assert all((j,i) in edges for i,j in edges)
    border=sum(name!=edges[j,i] for (i,j),name in edges.items())//2
    shells=len({root(i) for i in range(len(parent))})
    print('Joined exterior',shells,'closed shells. Shared edges at load seat',border)
    assert shells==4 and border==20

def check():
    g,buf=read('out/sw-leadback.glb')
    def arr(i):
        a=g['accessors'][i];b=g['bufferViews'][a['bufferView']]
        dt=np.dtype({5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']])
        size={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
        y=np.ndarray((a['count'],size),dt,buf,b.get('byteOffset',0)+a.get('byteOffset',0),
                     (b.get('byteStride',size*dt.itemsize),dt.itemsize))
        if a.get('normalized'):return y.astype(float)/np.iinfo(dt).max
        return y
    nodes=g['nodes']
    print('nodes',len(nodes),'meshes',[n['name'] for n in g['meshes']],'material',g['materials'])
    assert len(g['meshes'])==2 and len(g['materials'])==1 and len(g['images'])==1
    assert not g.get('cameras') and not g.get('lights')
    image=g['bufferViews'][g['images'][0]['bufferView']]
    i=image.get('byteOffset',0);jpg=bytes(buf[i:i+image['byteLength']])
    assert jpg[:2]==b'\xff\xd8'
    i=jpg.index(b'\xff\xc0') if b'\xff\xc0' in jpg else jpg.index(b'\xff\xc2')
    print('jpeg',int.from_bytes(jpg[i+5:i+7],'big'),int.from_bytes(jpg[i+7:i+9],'big'),len(jpg),'bytes')
    total=0;maps=[];geometry=[]
    for node in nodes:
        if 'mesh' not in node:continue
        m=g['meshes'][node['mesh']];p=m['primitives'][0];assert len(m['primitives'])==1
        a=p['attributes']
        assert set(a)=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'} and 'targets' not in p
        tri=arr(p['indices']).reshape(-1,3)
        maps.append((arr(a['TEXCOORD_0']),tri))
        total+=len(tri)
        W=arr(a['WEIGHTS_0'])
        assert np.max(abs(W.sum(1)-1))<1.e-4 and W.shape[1]<=4
        print('mesh',node['name'],len(tri),'triangles',len(W),'vertices max influences',np.count_nonzero(W,axis=1).max())
        influences=np.zeros((len(W),len(nodes)))
        for j,w in zip(arr(a['JOINTS_0']).T,W.T):
            influences[np.arange(len(W)),np.array(g['skins'][node['skin']]['joints'])[j]]+=w
        geometry.append((m['name'],arr(a['POSITION']),tri,influences))
        if m['name']=='body':
            skin=g['skins'][node['skin']];joints=skin['joints']
            inverse=arr(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
            pos=arr(a['POSITION']);indices=arr(a['JOINTS_0']);weights=W
    assert total<=4200
    topology(geometry)
    charts(maps)
    parent={k:i for i,n in enumerate(nodes) for k in n.get('children',[])}
    def quat(q):return Quaternion((q[3],*q[:3]))
    foot_ids=[i for i,j in enumerate(joints) if nodes[j]['name'].startswith(('foot','toe'))]
    soles=(weights*np.isin(indices,foot_ids)).sum(1)>.99
    stand=np.where(soles&(abs(pos[:,1])<.002))[0]
    points=np.column_stack((pos[stand],np.ones(len(stand))))
    base=None
    for anim in g['animations']:
        name=anim['name']
        streams={}
        for channel in anim['channels']:
            t=channel['target'];s=anim['samplers'][channel['sampler']]
            assert nodes[t['node']]['name']!='root'
            tt=arr(s['input']).ravel()
            streams[t['node'],t['path']]=arr(s['output'])
        def evaluate(time):
            i=min(max(0,np.searchsorted(tt,time)-1),len(tt)-2)
            f=float(np.clip((time-tt[i])/(tt[i+1]-tt[i]),0,1))
            cache={}
            def matrix(j):
                if j in cache:return cache[j]
                n=nodes[j]
                if (j,'rotation') in streams:
                    q=streams[j,'rotation'];rot=quat(q[i]).slerp(quat(q[i+1]),f)
                else:rot=quat(n.get('rotation',[0,0,0,1]))
                m=np.eye(4);m[:3,:3]=np.array(rot.to_matrix())
                if (j,'translation') in streams:
                    p=streams[j,'translation'];m[:3,3]=p[i]*(1-f)+p[i+1]*f
                else:m[:3,3]=n.get('translation',[0,0,0])
                if j in parent:m=matrix(parent[j])@m
                cache[j]=m
                return m
            frames=np.array([matrix(j) for j in joints])@inverse
            mats=(frames[indices[stand]]*weights[stand,:,None,None]).sum(1)
            return frames,np.einsum('nij,nj->ni',mats,points)[:,:3]
        first,p0=evaluate(0);last,p1=evaluate(float(tt[-1]))
        if base is None:base=first
        print(name,len(tt),'samples',tt[-1],'loop',abs(first-last).max(),'match',abs(first-base).max())
        assert abs(first-last).max()<1.e-5 and abs(first-base).max()<1.e-5
        worst=0
        for side in [-1,1]:
            a,b=(0,3) if name=='idle' else ((0,.75) if side>0 else (.75,1.5))
            mask=side*pos[stand,0]>0
            q=evaluate(a)[1][mask]
            for time in np.linspace(a,b,int(round((b-a)*120))+1):
                r=evaluate(time)[1][mask]
                offset=np.array([0,0,-1.5*(time-a) if name=='walk' else 0])
                worst=max(worst,np.linalg.norm(r-q-offset,axis=1).max())
        print(name,'worst planted sole error mm',round(1000*worst,4),'sole vertices',len(stand))
        assert worst<.015
