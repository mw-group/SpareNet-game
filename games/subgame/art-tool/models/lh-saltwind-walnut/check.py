"""Independent checks of the exported file in game coordinates. Uses NumPy."""
import struct,json
from collections import Counter
import numpy as np

def read(path):
    with open(path,'rb') as fh:B=fh.read()
    magic,version,total,n,fmt=struct.unpack_from('<4sIII4s',B)
    assert (magic,version,total,fmt)==(b'glTF',2,len(B),b'JSON')
    gl=json.loads(B[20:20+n])
    data=memoryview(B)[28+n:]
    def view(k):
        v=gl['bufferViews'][k]
        b=v.get('byteOffset',0)
        return data[b:b+v['byteLength']]
    def get(k):
        a=gl['accessors'][k]
        return np.frombuffer(view(a['bufferView']),{5123:'<u2',5125:'<u4',5126:'<f'}[a['componentType']],
            offset=a.get('byteOffset',0)).reshape(a['count'],-1)
    return gl,view,get

def components(triangles):
    parent={}
    def root(k):
        while parent.setdefault(k,k)!=k:
            parent[k]=parent[parent[k]]
            k=parent[k]
        return k
    for a,b,c in triangles:
        parent[root(b)]=root(a)
        parent[root(c)]=root(a)
    return [root(k) for k in triangles[:,0]]

def test():
    import os
    if os.path.exists('refs/walnut.glb'):
        ref,_,rg=read('refs/walnut.glb')
    else:ref=None
    doc,view,get=read('out/lh-saltwind-walnut.glb')
    assert len(doc['images'])==len(doc['textures'])==1
    jpg=bytes(view(doc['images'][0]['bufferView']))
    assert jpg[:2]==b'\xff\xd8' and jpg[-2:]==b'\xff\xd9'
    h,w=struct.unpack_from('>HH',jpg,jpg.index(b'\xff\xc0')+5)
    assert (h,w)==(1024,1024)
    print('JPEG',w,h,len(jpg),'bytes')
    assert not set(doc)&{'animations','cameras','extensionsUsed','skins'}
    assert doc['nodes']==[{'mesh':0,'name':'hull'},{'mesh':1,'name':'hull-light'}]
    allP=[];allU=[]
    assert len(doc['meshes'])==len(doc['materials'])==2
    for j,mesh in enumerate(doc['meshes']):
        prim,=mesh['primitives']
        assert not set(prim)&{'targets','extensions'}
        assert mesh['name']==['hull','hull-light'][j]
        attrs=prim['attributes']
        assert set(attrs)=={'POSITION','NORMAL','TEXCOORD_0'}
        mat=doc['materials'][prim['material']]
        assert mat['name']==['solid','lit_shine'][j]
        assert mat['pbrMetallicRoughness']['baseColorTexture']['index']==0
        p=get(attrs['POSITION']);norm=get(attrs['NORMAL']);uv=get(attrs['TEXCOORD_0'])
        if ref:
            refp=rg(ref['meshes'][j]['primitives'][0]['attributes']['POSITION'])
            assert np.max(abs(np.ptp(p,axis=0)/np.ptp(refp,axis=0)-1))<.02
        assert np.allclose(np.linalg.norm(norm,axis=1),1,atol=.0001)
        t=get(prim['indices']).reshape(-1,3)
        _,unique=np.unique(p,axis=0,return_inverse=True)
        parts=len(set(components(unique.ravel()[t])))
        assert parts==j+1
        print(mesh['name'],mat['name'],len(t),'triangles',parts,'shells',p.min(0),p.max(0))
        allP.append(p[t]);allU.append(uv[t])
    P=np.concatenate(allP).astype(float)
    U=np.concatenate(allU).astype(float)*1024
    assert len(P)<=4000
    def dedup(p):
        v,idx=np.unique(p.reshape(-1,p.shape[2]),axis=0,return_inverse=True)
        return v,idx.reshape(-1,3)
    v,ix=dedup(P)
    assert len(set(components(ix)))==1
    edges=Counter((a,b) for tri in ix for a,b in zip(tri,np.roll(tri,1)))
    assert all(edges[b,a]==n==1 for (a,b),n in edges.items())
    assert len(v)-len(edges)//2+len(P)==2
    shortest=np.min(np.linalg.norm(P-np.roll(P,1,axis=1),axis=-1))
    assert shortest>=.04
    print('Welded',len(v),'vertices, shortest edge',shortest)
    uv,i=dedup(U)
    owners=np.array(components(i))
    a=U[:,1:]-U[:,0:1]
    area=np.linalg.det(a)*.5
    assert all(np.all(area[owners==k]>0) or np.all(area[owners==k]<0) for k in set(owners))
    assert U.min()>0 and U.max()<1024
    boundary={}
    for j,f in enumerate(i):
        for a,b in zip(f,np.roll(f,1)):
            if (b,a) in boundary: del boundary[b,a]
            else:boundary[a,b]=owners[j]
    owners=np.array(list(boundary.values()))
    a,b=uv[np.array(list(boundary))].transpose(1,0,2)
    d=b-a
    nearest=1e9
    for j,x in enumerate(a):
        v=x-a
        t=((v*d).sum(1)/(d*d).sum(1)).clip(0,1)
        l=np.linalg.norm(v-d*t[:,None],axis=1)
        nearest=min(nearest,l[owners!=owners[j]].min())
    assert nearest>=8
    print(len(set(owners)),'UV islands, gap',nearest,'px, coverage',abs(area).sum()/1024**2)
    # Test all triangle pairs with intersecting UV bounding boxes by the separating axis theorem.
    lo,hi=U.min(1),U.max(1)
    ix=np.argsort(lo[:,0]);ordered=lo[ix,0]
    for i,j in enumerate(ix):
        k=ix[i+1:ordered.searchsorted(hi[j,0])]
        k=k[(lo[k,1]<hi[j,1])&(hi[k,1]>lo[j,1])]
        if not len(k):continue
        A=U[j];B=U[k]
        def separated(a,b):
            s=a-np.roll(a,1,axis=-2)
            n=s[...,::-1]*[1,-1]
            p=a@n.swapaxes(-1,-2);q=b@n.swapaxes(-1,-2)
            return np.any((p.max(-2)<=q.min(-2)+1.e-7)|(q.max(-2)<=p.min(-2)+1.e-7),axis=-1)
        assert (separated(A,B)|separated(B,A)).all(),j
    print('No UV overlaps')
if __name__=='__main__':test()

def wheel_fit():
    """Compare static geometry against the stock tyres and hubs in reference space."""
    from mathutils.bvhtree import BVHTree
    def geometry(path):
        g,_,get=read(path)
        p=g['meshes'][0]['primitives'][0]
        return get(p['attributes']['POSITION']),get(p['indices']).reshape(-1,3)
    orig,triangles=geometry('refs/walnut.glb')
    p,t=geometry('out/lh-saltwind-walnut.glb')
    new=BVHTree.FromPolygons(p.tolist(),t.tolist(),all_triangles=True)
    _,unique=np.unique(orig,axis=0,return_inverse=True)
    labels=np.array(components(unique.ravel()[triangles]))
    wheels=0
    for k in set(labels):
        f=triangles[labels==k]
        c=orig[f.ravel()]
        if c[:,1].max()>-1.28:continue
        wheels+=1
        other=BVHTree.FromPolygons(orig.tolist(),f.tolist(),all_triangles=True)
        collisions=new.overlap(other)
        print('Tyre / hub',c.min(0),c.max(0),'intersections',len(collisions))
        assert not collisions
    assert wheels==6
