"""Read the actual GLB and verify geometry, UV data and ground samples."""
import json,struct
from pathlib import Path
import numpy as np

def boundary(faces):
    e=np.concatenate([faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]])
    assert len(np.unique(e,axis=0))==len(e),'duplicate oriented edges'
    e,n=np.unique(np.sort(e,axis=1),axis=0,return_counts=True)
    assert n.max()==2
    return e[n==1],e

def shell(edges,n):
    adj=[[] for _ in range(n)]
    for i,j in edges:
        adj[i].append(j)
        adj[j].append(i)
    todo=[0]
    seen=set()
    while todo:
        k=todo.pop()
        if k not in seen:
            seen.add(k)
            todo.extend(adj[k])
    assert len(seen)==n

def inspect(out):
    buf=(out/'sp-field.glb').read_bytes()
    magic,vers,size,jslen,kind=struct.unpack_from('<4sIII4s',buf)
    assert magic==b'glTF' and vers==2 and len(buf)==size and kind==b'JSON'
    d=json.loads(buf[20:20+jslen])
    raw=memoryview(buf)[28+jslen:]
    assert not any(k in d for k in ('cameras','animations','skins','extensions'))
    assert len(d['nodes'])==len(d['materials'])==len(d['images'])==len(d['meshes'])==5
    assert all(set(n)=={'mesh','name'} for n in d['nodes'])
    def view(i):
        v=d['bufferViews'][i]
        start=v.get('byteOffset',0)
        return raw[start:start+v['byteLength']]
    def attr(i):
        acc=d['accessors'][i]
        t={5123:'<u2',5125:'<u4',5126:'<f4'}[acc['componentType']]
        return np.frombuffer(view(acc['bufferView']),t,offset=acc.get('byteOffset',0)).reshape((acc['count'],-1))
    tris,points,edges=[],[],{}
    snow={}
    for node in d['nodes']:
        name=node['name']
        m=d['meshes'][node['mesh']]
        p,=m['primitives']
        mat=d['materials'][p['material']]
        assert mat['name']==m['name']==name and 'targets' not in p and 'extensions' not in p
        assert p.get('mode',4)==4
        tex=mat['pbrMetallicRoughness']['baseColorTexture']['index']
        image=d['images'][d['textures'][tex]['source']]
        assert image['mimeType']=='image/jpeg'
        jpeg=bytes(view(image['bufferView']))
        assert jpeg[:2]==b'\xff\xd8'
        offset=jpeg.index(b'\xff\xc0')
        assert struct.unpack_from('>HH',jpeg,offset+5)==(1024,1024)
        assert jpeg==(out.parent/'tmp'/(name+'.jpg')).read_bytes()
        a=p['attributes']
        assert set(a)=={'POSITION','NORMAL','TEXCOORD_0'}
        v=attr(a['POSITION']).astype('d')
        n=attr(a['NORMAL']).astype('d')
        uv=attr(a['TEXCOORD_0']).astype('d')
        assert np.isfinite(v).all() and np.all(n[:,1]>.84)
        assert min(uv.min(),1-uv.max())*1024>=7.99
        f=attr(p['indices']).astype(int).reshape((-1,3))
        bd,ee=boundary(f)
        shell(ee,len(v))
        edges[name]={tuple(sorted((tuple(v[i]),tuple(v[j])))) for i,j in bd}
        if name=='ice':
            assert np.ptp(v[:,1])==0 and np.allclose(np.ptp(v[:,[0,2]],axis=0),7,atol=.16)
        else:
            snow[name]={tuple(pt):norm for pt,norm in zip(v,n)}
        tris.append(f+sum(len(t) for t in points))
        points.append(v)
    for i,j,num in [('ground-a','ground-b',28),('ground-a','ground-c',39),('ground-c','ground-d',28),('ground-b','ground-d',39),('ground-d','ice',56)]:
        assert len(edges[i]&edges[j])==num
        if j in snow:
            diff=max(np.linalg.norm(snow[i][q]-snow[j][q]) for q in snow[i].keys()&snow[j].keys())
            assert diff<.00045,diff
    p,ix=np.unique(np.concatenate(points),axis=0,return_inverse=True)
    f=ix[np.concatenate(tris)]
    bd,e=boundary(f)
    shell(e,len(p))
    assert len(p)-len(e)+len(f)==1 and len(bd)==268 and len(f)<=9000
    tri=p[f]
    a,b,c=tri.transpose(1,0,2)
    normals=np.cross(b-a,c-a)
    assert normals[:,1].min()>0 and np.allclose(np.ptp(p,axis=0),[40,3.06,28],atol=.001)
    lengths=np.linalg.norm(tri-np.roll(tri,1,axis=1),axis=2)
    min_altitude=(np.linalg.norm(normals,axis=1)/lengths.max(axis=1)).min()
    assert min_altitude>.05
    slope=np.degrees(np.arctan2(np.hypot(normals[:,0],normals[:,2]),normals[:,1])).max()
    assert slope<28
    grid=json.loads((out/'heights.json').read_text())
    h=np.array(grid['rows'])
    assert h.shape==(57,81) and (grid['x0'],grid['z0'],grid['step'])==(-20,-14,.5)
    assert np.isfinite(h).all()
    # Intersect upward sample lines with the final triangles in glTF space.
    err=[]
    hit=np.zeros_like(h,dtype=bool)
    for (v0,v1,v2),norm in zip(tri,normals):
        t=np.array([v0,v1,v2])[:,::2]
        x0,z0=np.ceil((t.min(axis=0)+[20,14])*2).astype(int)
        x1,z1=np.floor((t.max(axis=0)+[20,14])*2).astype(int)
        if x1<x0 or z1<z0:continue
        j,i=np.mgrid[z0:z1+1,x0:x1+1]
        x=i*.5-20
        z=j*.5-14
        inside=np.ones_like(x,dtype=bool)
        for l,r in zip(t,np.roll(t,-1,axis=0)):
            inside&=((x-l[0])*(r[1]-l[1])-(z-l[1])*(r[0]-l[0]))>=-1.e-8
        if inside.any():
            plane=v0[1]-((x-v0[0])*norm[0]+(z-v0[2])*norm[2])/norm[1]
            err.append(np.abs(plane-h[j,i])[inside].max())
            hit[j[inside],i[inside]]=True
    assert max(err)<.000005 and hit[1:-1,1:-1].all()
    print('GLB checks passed. 5 shells, one joined disc, %d triangles, %.4f degrees, %.4f m minimum altitude.'%(len(f),slope,min_altitude))
    print('Grid vs GLB',hit.sum(),'samples on mesh, max error',max(err),'m. Outside corner fillets:',(~hit).sum())
    return slope
if __name__=='__main__':
    inspect(Path(__file__).resolve().parent/'out')
