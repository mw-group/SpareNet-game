"""Format, atlas, winding, sockets and budget checks on the actual output."""
from read import *
from collections import Counter
import forms
def audit(name,limit):
    raw=Path('out/sw-'+name+'.glb').read_bytes()
    magic,version,total,head=struct.unpack_from('<4s3I',raw)
    assert (magic,version,total)==(b'glTF',2,len(raw))
    doc=json.loads(raw[20:20+head])
    assert len(doc['materials'])==len(doc['meshes'])==len(doc['textures'])==len(doc['images'])==1
    assert doc['materials'][0]['name']=='set' and doc['meshes'][0]['name']=='hard'
    assert set(doc['meshes'][0]['primitives'][0]['attributes'])=={'NORMAL','POSITION','TEXCOORD_0'}
    assert doc['nodes']==[dict(name='hard',mesh=0)]
    v,u,f,jpg=read_model(name)
    assert len(f)<=limit and jpg==Path('refs/lane.jpg').read_bytes()
    assert u.min()>=0 and u.max()<=1 and np.isfinite(u).all()
    t=v[f]
    n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
    assert (np.linalg.norm(n,axis=-1)>1e-9).all()
    uv=u[f]
    a=uv[:,1]-uv[:,0];b=uv[:,2]-uv[:,0]
    assert np.min(abs(a[:,0]*b[:,1]-a[:,1]*b[:,0]))>1e-12
    w,g=np.unique(v,axis=0,return_inverse=True)
    edges=Counter((a,b) for i,j,k in g[f] for a,b in [(i,j),(j,k),(k,i)])
    assert max(edges.values())==1
    open_edges=[(w[i],w[j]) for i,j in edges if (j,i) not in edges]
    if name.startswith('sheet-small') or name=='chute':
        axis,dist=(0,2) if name.startswith('sheet-small') else (1,2)
        def section(level):
            return set(tuple(sorted(tuple(np.delete(p,axis)) for p in e)) for e in open_edges if all(v[axis]==level for v in e))
        assert section(-dist)==section(dist) and len(section(dist))*2==len(open_edges)
    elif name.startswith('hand'):
        assert len(open_edges)==6 and all(abs(v[1]-.1)<1e-5 for e in open_edges for v in e)
        return set(tuple(v) for e in open_edges for v in e)
    elif name.startswith('landgate'):
        assert len(open_edges)==4 and all(v[1]==0 for e in open_edges for v in e)
    elif name=='chute-far':
        assert n.sum(0)[2]>0 and doc['materials'][0]['doubleSided']
    else:assert len(open_edges)==0
if __name__=='__main__':
    for name,(_,near,far) in forms.models.items():
        assert audit(name,near)==audit(name+'-far',far)
    print('Passed GLB structure, JPEG, attributes, triangle limits, UV range, nondegenerate triangles and boundary checks.')
