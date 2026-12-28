import os,json,struct
import numpy as np
from collections import Counter,defaultdict
def group_faces(index):
    # Connected components of a face list
    faces_by_point=defaultdict(set)
    for i,tri in enumerate(index):
        for j in tri:faces_by_point[j].add(i)
    seen=set()
    for i in range(len(index)):
        if i not in seen:
            stack=[i]
            group=set()
            while stack:
                j=stack.pop()
                if j not in group:
                    group.add(j)
                    for a in index[j]:stack.extend(faces_by_point[a]-group)
            seen|=group
            yield np.array(sorted(group))
def uvcheck(coords,verbose=False):
    vert,idx=np.unique(coords.reshape(-1,2),axis=0,return_inverse=True)
    idx=idx.reshape(-1,3)
    islands=[]
    for ids in group_faces(idx):
        ix=idx[ids]
        edges=np.vstack([ix[:,[i,(i+1)%3]] for i in range(3)])
        edges,cnt=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
        segment=vert[edges[cnt==1]]
        a,b=segment[:,0],segment[:,1]
        area=np.linalg.det(coords[ids,1:]-coords[ids,:1])
        if not (np.all(area>0) or np.all(area<0)):print('FLIP',ids[0],a.min(axis=0),area.min(),area.max())
        islands.append((a,b))
    mn=10000
    for i,(a,b) in enumerate(islands):
        U=b-a
        for j,(q,p) in enumerate(islands):
            if i==j: continue
            T=np.vstack([q,p])[:,None,:]-a
            d=T-U*np.clip((U*T).sum(axis=-1)/(U*U).sum(axis=-1),0,1)[:,:,None]
            dist=np.linalg.norm(d,axis=-1).min()
            mn=min(mn,dist)
            if dist<8 or verbose and dist<10:print('close',i,j,dist,a.min(axis=0),q.min(axis=0))
    print(f'{len(islands)} uv islands with {mn:.2f} px minimum separation')
    return mn
def geometry(vs,ps):
    unique,ix=np.unique(vs,axis=0,return_inverse=True)
    welded=ix.reshape(-1)[ps]
    edges=np.concatenate([welded[:,[i,(i+1)%3]] for i in range(3)])
    edges,counts=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
    print('edge uses',Counter(counts))
    assert (counts==2).all()
    # Test the reference tyre and hub envelopes against surface samples
    q=unique[welded]
    w=np.linspace(0,1,17)
    pts=np.vstack([q[:,0]*l+q[:,1]*r+q[:,2]*(1-l-r) for l in w for r in w if l+r<=1+1e-7])
    x,y,z=pts.T
    for X,Y,Z,r,depth in [(-1.115,0,-1.08,.26,.075),(1.125,0,-1.08,.26,.075),(.005,-1.75,-1.12,.22,.075)]:
        dist=np.maximum(np.sqrt((y-Y)**2+(z-Z)**2)-r,abs(x-X)-depth)
        print('tyre clearance',X,dist.min(),pts[dist.argmin()])
        assert dist.min()>0
def unpack(file):
    blob=open(file,'rb').read()
    n=struct.unpack_from('<I',blob,12)[0]
    root=json.loads(blob[20:20+n])
    return root,blob[28+n:]
def inspect(file):
    g,data=unpack(file)
    assert 'skins' not in g and 'cameras' not in g and 'animations' not in g
    assert len(g['images'])==len(g['textures'])==1
    assert len(g['nodes'])==len(g['meshes'])==len(g['materials'])==2
    im=g['images'][0]
    assert im['mimeType']=='image/jpeg'
    def chunk(i):
        b=g['bufferViews'][i]
        pos=b.get('byteOffset',0)
        return data[pos:pos+b['byteLength']]
    assert chunk(im['bufferView'])==open('paint.jpg','rb').read()
    def acc(i):
        a=g['accessors'][i]
        return np.frombuffer(chunk(a['bufferView']),{5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']]).reshape(a['count'],-1)
    uvs=[]
    triangles=[]
    positions=[]
    for node in g['nodes']:
        assert all(k not in node for k in ['translation','rotation','scale','matrix'])
        pr=g['meshes'][node['mesh']]['primitives']
        assert len(pr)==1
        pr=pr[0]
        mat=g['materials'][pr['material']]
        assert mat['pbrMetallicRoughness']['baseColorTexture']['index']==0
        assert {'hull':'solid','hull-light':'lit_shine'}[node['name']]==mat['name']
        assert 'targets' not in pr
        attr=pr['attributes']
        assert set(attr)=={'POSITION','TEXCOORD_0','NORMAL'}
        points=acc(attr['POSITION'])
        ix=acc(pr['indices']).reshape(-1,3)
        uv=acc(attr['TEXCOORD_0'])[ix]
        uv[:,:,1]=1.-uv[:,:,1]
        uvs.extend(uv*1024)
        assert np.allclose(np.linalg.norm(acc(attr['NORMAL']),axis=1),1,atol=.002)
        uniq,mi=np.unique(points,axis=0,return_inverse=True)
        groups=list(group_faces(mi.reshape(-1)[ix]))
        print(node['name'],mat['name'],len(ix),'triangles',len(groups),'shells')
        triangles.extend(ix+len(positions))
        positions.extend(points)
    vs=np.array(positions)[:,[0,2,1]]*[1,-1,1]
    ps=np.array(triangles)
    print('bounds',vs.min(0),vs.max(0),'dimensions',np.ptp(vs,axis=0))
    assert np.max(abs(np.ptp(vs,axis=0)/[10.50390625,6.9418945,2.9599609]-1))<.02
    assert len(ps)<=4000
    geometry(vs,ps)
    assert uvcheck(np.array(uvs))>=8
    print("validated GLB")
