from inspect_glb import *
import sys
def norm(x):return np.linalg.norm(x,axis=-1)
def dot(a,b):return (a*b).sum(axis=-1)
def hits(tris):
    lo=tris.min(1);hi=tris.max(1)
    i,j=np.where(np.triu(np.all((lo[:,None,:]<=hi[None,:,:])&(hi[:,None,:]>=lo[None,:,:]),axis=2),1))
    # noncoplanar edge through interior of a facet
    a=tris[i];b=tris[j];pairs=np.zeros(len(i),bool)
    for x,y in ((a,b),(b,a)):
        n=np.cross(y[:,1]-y[:,0],y[:,2]-y[:,0])
        for k in range(3):
            d=x[:,k-1]-x[:,k]
            det=dot(d,n)
            t=dot(y[:,0]-x[:,k],n)/np.where(abs(det)<1.e-8,1,det)
            p=x[:,k]+t[:,None]*d
            ok=(abs(det)>1.e-7)&(t>1.e-5)&(t<.99999)
            for h in range(3):
                ok&=dot(np.cross(y[:,h]-y[:,h-1],p-y[:,h-1]),n)>1.e-6*dot(n,n)
            pairs|=ok
    return list(zip(i[pairs].tolist(),j[pairs].tolist()))
def uvtest(uv):
    lo=uv.min(1);hi=uv.max(1)
    i,j=np.where(np.triu(np.all((lo[:,None,:]<hi[None,:,:])&(hi[:,None,:]>lo[None,:,:]),axis=2),1))
    a=uv[i];b=uv[j];ok=np.ones(len(i),bool)
    for m in (a,b):
        d=m-np.roll(m,1,axis=1)
        n=np.stack([d[...,1],-d[...,0]],axis=1)
        x=a@n;y=b@n
        ok&=np.all(np.minimum(x.max(1),y.max(1))-np.maximum(x.min(1),y.min(1))>1.e-4,axis=1)
    return list(zip(i[ok].tolist(),j[ok].tolist()))
def groups(v):
    # connected triangles after undoing UV splits at matching coordinates
    ids=np.unique(v.reshape(-1,v.shape[-1]),axis=0,return_inverse=True)[1].reshape(-1,3)
    lookup={};todo=set(range(len(v)))
    for i,t in enumerate(ids):
        for c in t:lookup.setdefault(c,[]).append(i)
    parts=[]
    while todo:
        group=[todo.pop()]
        for j in group:
            for k in ids[j]:
                for l in lookup[k]:
                    if l in todo:group.append(l);todo.remove(l)
        parts.append(np.array(sorted(group)))
    return parts
def clearance(uv):
    pts=uv.reshape(-1,2);ends=np.roll(uv,-1,axis=1).reshape(-1,2)
    groups_uv=groups(uv)
    indices=np.zeros(len(uv))
    for i,group in enumerate(groups_uv):indices[group]=i
    indices=indices.repeat(3)
    lo=np.minimum(pts,ends);hi=np.maximum(pts,ends)
    spots=(indices[:,None]!=indices[None,:])
    for k in range(2):spots&=(pts[:,None,k]>lo[None,:,k]-20)&(pts[:,None,k]<hi[None,:,k]+20)
    i,j=np.where(spots)
    area=abs(np.linalg.det(uv[:,1:]-uv[:,:1])).sum()/2/512**2
    if len(i):
        d=ends[j]-pts[j];u=pts[i]-pts[j]
        t=np.clip(dot(u,d)/dot(d,d),0,1)
        dist=norm(u-t[:,None]*d).min()
    else:dist=20
    print('   islands',len(groups_uv),'gap',round(dist,2),'pixels or more, coverage',round(area*100,1),'%')
    return dist

def same_facing(v):
    # Cast samples over each facet to find nearby stacked surfaces with parallel normals
    e=v[:,1]-v[:,0];g=v[:,2]-v[:,0]
    n=np.cross(e,g);n/=norm(n)[:,None]
    pairs=set()
    for l,r,t in [(1/3,1/3,1/3),(.76,.12,.12),(.12,.76,.12),(.12,.12,.76)]:
        s=v[:,0]*l+v[:,1]*r+v[:,2]*t
        i,j=np.where(np.triu((n@n.T>.90),1)|np.tril((n@n.T>.90),-1))
        distance=dot(v[j,0]-s[i],n[j])/dot(n[j],n[i])
        m=abs(distance)<5.999
        a=i[m];b=j[m];p=s[a]+n[a]*distance[m,None]
        yes=np.ones(len(a),bool)
        for k in range(3):
            yes&=dot(n[b],np.cross(v[b,k]-v[b,k-1],p-v[b,k-1]))>.00001
        for i,j in zip(a[yes],b[yes]):pairs.add(tuple(sorted([int(i),int(j)])))
    return pairs

def read(file,verbose):
    g=GLB(file);j=g.j
    print(file)
    assert len(j['images'])==1 and len(j['textures'])==1
    assert not {'skins','animations','cameras'} & j.keys()
    assert all(set(n)=={'name','mesh'} for n in j['nodes'])
    key=Path(file).stem[3:]
    config={'ladle':(560,['ladle','lead']),'iron':(480,['iron','sole']),
            'prop':(420,['prop']),'scale':(600,['still','swung']),'spike':(260,['spike'])}
    limit,names=config[key]
    assert names==[m['name'] for m in j['meshes']]==[n['name'] for n in j['nodes']]
    for mat in j['materials']:
        assert 'KHR_materials_unlit' in mat['extensions']
        assert mat['pbrMetallicRoughness']['baseColorTexture']['index']==0
    jpeg=g.buf(j['images'][0]['bufferView']);assert jpeg[:2]==b'\xff\xd8'
    q=jpeg.index(b'\xff\xc0')
    assert struct.unpack('>HH',jpeg[q+5:q+9])==(512,512)
    allp=[];alluv=[]
    for m in j['meshes']:
        p=m['primitives'][0]
        assert set(p['attributes'])=={'POSITION','NORMAL','TEXCOORD_0'}
        a={k:g.a(v).astype(float) for k,v in p['attributes'].items()}
        tri=g.a(p['indices']).reshape(-1,3)
        v=a['POSITION'][tri]*1000
        allp.append(v)
        uv=a['TEXCOORD_0'][tri]*512
        alluv.append(uv)
        n=a['NORMAL'][tri]
        f=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
        assert norm(f).min()>0.00001 and np.max(abs(norm(n)-1))<.001
        o=dot(f,n.mean(axis=1))/norm(f)
        bad=np.where(o<-.05)[0]
        hu=uvtest(uv)
        hv=hits(v)
        print('  ',m['name'],len(v),'avg normals reversed',len(bad),'overlapping UVs',len(hu),'intersections',len(hv),'min area',round(norm(f).min()/2,3),'mm²')
        parts=groups(v)
        print('   shells',len(parts))
        if verbose:
            for h in [hu,hv]:
                print(h[:16])
                for k in sorted(set(x for pair in h for x in pair))[:14]:print(k,v[k].round(1).tolist())
        assert not hu and not hv and not len(bad)
        assert 0<=uv.min()<=uv.max()<=512
        if m['name'] in ('sole','lead'):
            assert len(v)<=40
            assert f[:,2].min()>0
            if m['name']=='sole':assert j['materials'][p['material']]['name'].endswith('_glow')
        if m['name'] in ('still','swung'):
            if m['name']=='swung':assert abs(v[:,:,1].max()-1240)<.001
            assert len(parts)==5 and not same_facing(v)
            for part in parts:
                if len(part)!=16:continue
                w=np.unique(v[part].reshape(-1,3),axis=0)
                sub=w[np.argsort(w[:,2 if m['name']=='still' else 1])]
                length=norm(sub[:5].mean(0)-sub[5:].mean(0))
                print('   chain %.2f mm'%length)
                assert abs(length-400)<1
            assert clearance(uv)>=8
        else:assert len(parts)==1
    assert sum(map(len,allp))<=limit
    if key!='scale':
        assert clearance(np.concatenate(alluv))>=8
        assert not uvtest(np.concatenate(alluv))
        assert not hits(np.concatenate(allp)) and not same_facing(np.concatenate(allp))
if __name__=='__main__':
    for path in sorted(Path('out').glob('*.glb')): read(path,'-v' in sys.argv)
