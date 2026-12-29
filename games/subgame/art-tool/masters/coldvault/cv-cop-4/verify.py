from package import read
import numpy as np,json,io,collections,itertools
def buf(g,b,i):
    v=g['bufferViews'][i];a=v.get('byteOffset',0)
    return b[a:a+v['byteLength']]
def grab(g,b,i):
    a=g['accessors'][i]
    n={'MAT4':16,'VEC4':4,'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']]
    return np.frombuffer(buf(g,b,a['bufferView']),{5126:'f',5123:'u2',5121:'u1'}[a['componentType']],a['count']*n,offset=a.get('byteOffset',0)).reshape((-1,n))
def compare(g,b,ref,binref,far):
    skin=g['skins'][0]
    bones=[g['nodes'][i]['name'] for i in skin['joints']]
    assert g['nodes']==ref['nodes'] and skin['joints']==ref['skins'][0]['joints']
    assert np.array_equal(grab(g,b,skin['inverseBindMatrices']),grab(ref,binref,0))
    names={}
    if far:assert not g.get('animations',[])
    else:
        assert len(g['animations'])==len(ref['animations'])
        for a,r in zip(g['animations'],ref['animations']):
            assert a['name']==r['name'] and a['channels']==r['channels']
            assert len(a['samplers'])==len(r['samplers'])
            for s,t in zip(a['samplers'],r['samplers']):
                for key in ('input','output'):assert np.array_equal(grab(g,b,s[key]),grab(ref,binref,t[key]))
            time=grab(g,b,a['samplers'][0]['input'])
            names[a['name']]=float(time.max()-time.min())
    return bones,names
def review(g,b,far):
    from PIL import Image
    assert len(g['meshes'])==1 and g['meshes'][0]['name']=='body' and not g.get('cameras') and not g.get('extensions')
    assert len(g['images'])==(3 if far else 6)
    for m in g['images']:
        im=Image.open(io.BytesIO(buf(g,b,m['bufferView'])))
        assert im.format=='JPEG' and im.size==(1024 if far else 4096,)*2 and im.quantization[0][0]==2
    points=[];tri=[];offset=0
    for p in g['meshes'][0]['primitives']:
        assert not p.get('targets')
        attrs={k:grab(g,b,i) for k,i in p['attributes'].items()}
        assert set(attrs)==set(['POSITION','NORMAL','TEXCOORD_0','WEIGHTS_0','JOINTS_0'])
        assert np.allclose(attrs['WEIGHTS_0'].sum(1),1)
        assert np.allclose(np.linalg.norm(attrs['NORMAL'],axis=1),1,atol=.001)
        uv=attrs['TEXCOORD_0']
        assert uv.min()>=0 and uv.max()<=1
        P=attrs['POSITION'];T=grab(g,b,p['indices']).reshape(-1,3)
        assert T.max()<len(P)
        tri.append(T+offset);points.append(P);offset+=len(P)
    xyz,idx=np.unique(np.vstack(points),axis=0,return_inverse=True)
    T=idx[np.vstack(tri)]
    parent=list(range(len(xyz)))
    def root(i):
        while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
        return i
    for i,j,k in T.tolist():
        parent[root(j)]=root(i);parent[root(k)]=root(i)
    count=collections.Counter(root(i) for i,j,k in T.tolist())
    print('shells',len(count),count.most_common(4),'height',xyz[:,1].min(),xyz[:,1].max())
    assert len(T)<=(9000 if far else 40000)
    assert np.isclose(xyz[:,1].min(),0) and np.isclose(xyz[:,1].max(),1.78)
    return len(T),len(count),count.most_common(1)[0][1]
def report():
    ref,binref=read('refs/cv-moves.glb')
    g,b=read('out/cv-cop-4.glb')
    bones,actions=compare(g,b,ref,binref,False)
    t,n,m=review(g,b,False)
    fg,fb=read('out/cv-cop-4-far.glb')
    compare(fg,fb,ref,binref,True)
    tf,nf,mf=review(fg,fb,True)
    return t,n,m,tf,nf,mf,bones,actions
if __name__=='__main__':print(report())
