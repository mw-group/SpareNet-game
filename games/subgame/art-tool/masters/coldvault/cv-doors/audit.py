"""Offline checks of the actual GLB buffers, independent of Blender."""
from pathlib import Path
import json,struct
from collections import Counter
import numpy as np
def read(file):
    content=file.read_bytes()
    magic,version,length,l1,k=struct.unpack_from('<4sIIII',content)
    assert magic==b'glTF' and version==2 and length==len(content)
    g=json.loads(content[20:20+l1])
    blob=memoryview(content)[28+l1:]
    def view(i):
        v=g['bufferViews'][i]
        return blob[v['byteOffset']:][:v['byteLength']]
    def fetch(i):
        a=g['accessors'][i]
        n={'SCALAR':1,'VEC3':3,'VEC2':2,'VEC4':4}[a['type']]
        return np.frombuffer(view(a['bufferView']),dtype={5126:'<f',5123:'<H'}[a['componentType']]).reshape(a['count'],n)
    assert len(g['images'])==3
    for item,src in zip(g['images'],['Foundry.png','Normal.jpg','ORM.jpg']):
        assert view(item['bufferView'])==Path('tmp/'+src).read_bytes()
    original=(Path("out-low")/file.name).read_bytes()
    ref=json.loads(original[20:20+struct.unpack_from('<I',original,12)[0]])
    assert len(g['nodes'])==len(ref['nodes'])
    for n,r in zip(g['nodes'],ref['nodes']):
        assert n['name']==r['name'] and np.allclose(n['translation'],r['translation'],atol=1e-6)
    assert 'cameras' not in g and 'animations' not in g
    assert all(('baseColorTexture' in m['pbrMetallicRoughness'] and m['normalTexture']['index']==1 and
                m['occlusionTexture']['index']==m['pbrMetallicRoughness']['metallicRoughnessTexture']['index']==2)
               for m in g['materials'])
    assert {m['name'] for m in g['materials']}=={m['name'] for m in ref['materials']}
    assert [im['mimeType'] for im in g['images']]==['image/png','image/jpeg','image/jpeg']
    def bounds(model):
        ranges=[]
        for node in model['nodes']:
            for p in model['meshes'][node['mesh']]['primitives']:
                a=model['accessors'][p['attributes']['POSITION']]
                ranges.append(np.asarray([a['min'],a['max']])+node['translation'])
        return np.min(ranges,axis=0)[0],np.max(ranges,axis=0)[1]
    lo,hi=bounds(g);b,t=bounds(ref)
    assert np.all(np.abs((hi-lo)/(t-b)-1)<.05),file
    assert abs(lo[1])<1e-5 and np.max(abs((hi+lo)[[0,2]]))<1e-5
    pts=[];tex=[];names=[]
    for node in g['nodes']:
        names.append(node['name'])
        for p in g['meshes'][node['mesh']]['primitives']:
            a=p['attributes'];assert sorted(a)==['NORMAL','POSITION','TANGENT','TEXCOORD_0']
            idx=fetch(p['indices']).reshape(-1,3)
            pos=fetch(a['POSITION']).astype(float)+node.get('translation',[0]*3)
            assert np.max(abs(np.linalg.norm(fetch(a['NORMAL']),axis=1)-1))<.0001
            t=fetch(a['TANGENT'])
            assert np.max(abs(np.linalg.norm(t[:,:3],axis=1)-1))<.0001
            assert np.max(abs(np.sum(t[:,:3]*fetch(a['NORMAL']),axis=1)))<.0001
            assert np.all(abs(t[:,3])==1)
            uv=fetch(a['TEXCOORD_0'])
            assert uv.min()>=0 and uv.max()<=1
            pts.append(pos[idx]);tex.append(uv[idx]*4096)
    return np.concatenate(pts)[:,:,[0,2,1]]*[1,-1,1],np.concatenate(tex),names
def dot(a,b):return np.sum(a*b,axis=-1)
def crosses(a,b):
    # Intersection in the relative interior of a triangle and an edge.
    p,q,r=[a[:,i] for i in range(3)];u=q-p;v=r-p
    N=np.cross(u,v);N=N/np.maximum(np.linalg.norm(N,axis=1)[:,None],1.e-13)
    signs=dot(b-p[:,None],N[:,None])
    found=np.zeros(len(a),bool)
    for k in range(3):
        t,s=signs[:,k-1],signs[:,k]
        factor=np.divide(t,t-s,where=abs(t-s)>1.e-12,out=np.zeros_like(t))
        x=b[:,k-1]+factor[:,None]*(b[:,k]-b[:,k-1])
        hit=(np.minimum(t,s)<-.00004)&(np.maximum(t,s)>.00004)
        for i in range(3):
            edge=a[:,i]-a[:,i-1]
            hit&=dot(np.cross(edge,x-a[:,i-1]),N)>.00004*np.linalg.norm(edge,axis=1)
        found|=hit
    return found
def examine(path,detail=False):
    p,uv,names=read(path)
    e=p[:,1:]-p[:,0:1];u=uv[:,1:]-uv[:,0:1]
    A=np.linalg.norm(np.cross(e[:,0],e[:,1]),axis=1)/2
    U=abs(np.linalg.det(u))/2
    density=np.sqrt(U/np.maximum(A,1.e-10))
    bad=(U<.00001)|(A<1.e-9)
    centers=p.mean(axis=1)
    hi=p.max(axis=1);lo=p.min(axis=1)
    pairs=[]
    for i in range(0,len(p),120):
        hit=np.ones((min(120,len(p)-i),len(p)),bool)
        for k in range(3):hit&=(hi[i:i+120,None,k]>=lo[None,:,k])&(lo[i:i+120,None,k]<=hi[None,:,k])
        a,b=np.nonzero(hit);a+=i
        f=a<b
        a,b=a[f],b[f]
        mask=crosses(p[a],p[b])|crosses(p[b],p[a])
        pairs+=list(zip(a[mask],b[mask]))
    print(path.stem,names,len(p),'bad',bad.sum(),'cross',len(pairs),'density',round(np.sqrt(U.sum()/A.sum())),'large low',round(A[(density<1200)&(A>.035)].sum(),2))
    if detail:
        print(Counter((int(a//200),int(b//200)) for a,b in pairs).most_common(30))
        def pts(x):return str(tuple(round(float(a),3) for a in x))
        for i in np.where(bad)[0][:6]:print('DEGEN',i,pts(centers[i]),A[i],U[i])
        for i,j in pairs[:12]:print('cross',i,j,pts(centers[i]),pts(centers[j]))
        for i in np.where((density<1200)&(A>.035))[0][:5]:print('Lo',i,pts(centers[i]),round(density[i]))
    print("min edge",np.linalg.norm(p-np.roll(p,1,axis=1),axis=2).min(),"low density",round(A[(density<1200)&(A>.035)].sum(),2))
    assert np.min(np.linalg.norm(p-np.roll(p,1,axis=1),axis=2))>=.00799,path
    assert not bad.any() and not pairs,path
    assert np.all(density[A>.035]>=1200),path

    return len(p),names


def close_faces(p):
    # Test nearby parallel triangles for positive overlapping area in their common projection.
    A=p[:,1]-p[:,0];B=p[:,2]-p[:,0];N=np.cross(A,B);N/=np.linalg.norm(N,axis=1)[:,None]
    hi=p.max(1);lo=p.min(1)
    violations=[]
    for i in range(len(A)):
        near=np.all((hi[i]+.005>lo[i+1:])&(lo[i]-.005<hi[i+1:]),axis=1)
        if not near.any():continue
        j=i+1+np.where(near)[0]
        j=j[abs(dot(N[i],N[j]))>.999995]
        if not len(j):continue
        d=abs(dot(N[i],p[j,0]-p[i,0]))
        j=j[(d<.00001)|((d<.00499)&(dot(N[i],N[j])>0))]
        if not len(j):continue
        mask=np.ones(len(j),bool)
        for t in [np.repeat(p[i:i+1],len(j),0),p[j]]:
            for k in range(3):
                ax=np.cross(N[i],t[:,k]-t[:,k-1])
                ax/=np.linalg.norm(ax,axis=1)[:,None]
                a=dot(ax[:,None],p[i]);b=dot(ax[:,None],p[j])
                mask&=(b.min(1)<a.max(1)-.00002)&(a.min(1)<b.max(1)-.00002)
        violations.extend((i,int(k)) for k in j[mask])
    return violations
def swing(path):
    content=path.read_bytes()
    l=struct.unpack_from('<I',content,12)[0];g=json.loads(content[20:20+l])
    p,_,_=read(path);n=sum(g['accessors'][prim['indices']]['count']//3 for prim in g['meshes'][0]['primitives'])
    cx,cz,cy=g['nodes'][1]['translation'];pivot=np.array([cx,-cy,cz])
    f=p[:n];hi=f.max(1);lo=f.min(1)
    for a in [1,3,6,9,12,16,22,33,50,70,90,103]:
        c,s=np.cos(np.radians(a)),np.sin(np.radians(a))
        q=(p[n:]-pivot)@np.array([[c,s,0],[-s,c,0],[0,0,1]])+pivot
        h=q.max(1);b=q.min(1)
        overlap=np.ones((len(f),len(q)),bool)
        for i in range(3):overlap&=(hi[:,None,i]>b[None,:,i])&(lo[:,None,i]<h[None,:,i])
        i,j=np.where(overlap)
        ok=crosses(f[i],q[j])|crosses(q[j],f[i])
        assert not ok.any(),(path,a,ok.sum())

if __name__=='__main__':
    import sys
    files=[Path('out/'+n+'.glb') for n in sys.argv[1:]] or sorted(Path('out').glob('*.glb'))
    for file in files:
        examine(file,True)
        p=read(file)[0];hits=close_faces(p)
        for a,b in hits[:4]:print('parallel',len(hits),a,b,p[a].mean(0),p[b].mean(0))
        assert not hits,file
        if file.stem in ('vault-door','safe-cage'):swing(file)
