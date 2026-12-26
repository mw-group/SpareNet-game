"""Inspect the shipped buffers, independent of the scene that wrote them."""
import json,struct,math
from pathlib import Path
import numpy as np
import bpy
from mathutils import Matrix,Quaternion
from workshop import rest_grip

def verify(name,limit,shells):
    raw=Path('out/'+name+'.glb').read_bytes()
    header=struct.unpack_from('<4sIIII',raw)
    assert header[:3]==(b'glTF',2,len(raw))
    g=json.loads(raw[20:20+header[3]])
    buf=raw[28+header[3]:]
    def view(i):
        v=g['bufferViews'][i];p=v.get('byteOffset',0)
        assert p%4==0 and p+v['byteLength']<=len(buf)
        return buf[p:p+v['byteLength']]
    def read(i):
        acc=g['accessors'][i]
        return np.frombuffer(view(acc['bufferView']),dtype={5126:'<f4',5123:'<u2'}[acc['componentType']]).reshape(acc['count'],-1)
    assert len(g['images'])==len(g['textures'])==len(g['materials'])==1
    assert 'KHR_materials_unlit' in g['materials'][0]['extensions']
    assert 'cameras' not in g and 'animations' not in g and 'extensions' not in g
    im=g['images'][0];data=view(im['bufferView'])
    assert im['mimeType']=='image/jpeg' and data[:2]==b'\xff\xd8'
    assert data==Path('tmp/'+im['name']+'.jpg').read_bytes()
    img=bpy.data.images.load(str(Path('tmp/'+im['name']+'.jpg').absolute()),check_existing=True)
    assert tuple(img.size)==(512,512)
    meshes={};num=0
    for m in g['meshes']:
        obj=m['name'];a=m['primitives'][0];attrs={s:read(i) for s,i in a['attributes'].items()}
        T=read(a['indices']).reshape(-1,3);num+=len(T)
        assert all(np.isfinite(z).all() for z in attrs.values()) and 'targets' not in a
        assert set(attrs)==({'POSITION','NORMAL','TEXCOORD_0'}|({'JOINTS_0','WEIGHTS_0'} if obj in ('line','bob') else set()))
        ps=attrs['POSITION']
        assert np.max(abs(np.linalg.norm(attrs['NORMAL'],axis=1)-1))<.0005
        uv=attrs['TEXCOORD_0'];assert uv.min()>=0 and uv.max()<=1
        A,B,D=ps[T].transpose(1,0,2)
        assert np.linalg.norm(np.cross(B-A,D-A),axis=1).min()>1e-9
        A,B,D=uv[T].transpose(1,0,2)
        uvArea=abs((B[:,0]-A[:,0])*(D[:,1]-A[:,1])-(B[:,1]-A[:,1])*(D[:,0]-A[:,0]))
        assert uvArea.min()>1.e-10
        unique,idx=np.unique(ps,axis=0,return_inverse=True)
        edge={};adj={i:set() for i in range(len(unique))}
        for tri in idx.reshape(-1)[T]:
            for a,b in zip(tri,np.roll(tri,-1)):
                assert (a,b) not in edge
                edge[a,b]=1;adj[a].add(b);adj[b].add(a)
        seams=[(a,b) for a,b in edge if (b,a) not in edge]
        assert len(seams)==(5 if obj in ('line','bob') else 0)
        shell=0
        while adj:
            stack=[next(iter(adj))];shell+=1
            while stack:stack.extend(adj.pop(stack.pop(),()))
        assert shells[obj]==shell
        meshes[obj]=attrs
        print(obj,len(T),'triangles',shell,'shells',len(seams),'open edges',len(unique),'vertices')
    assert num<=limit and set(meshes)==set(shells)
    print(name,num,'/',limit,len(data),'JPEG bytes')
    if name!='sw-plumb':
        assert len(g['nodes'])==1 and 'skins' not in g
        if name=='sw-rule':
            ps=meshes[name]['POSITION']
            assert np.allclose([ps[:,1].min(),ps[:,1].max(),np.ptp(ps[:,0])],[-.6,2.,.09])
        else:
            assert np.allclose(np.ptp(meshes[name]['POSITION'][:,0]),.54)
        return
    nodes=g['nodes'];skin=g['skins'][0]
    assert nodes[0]['name']==skin['name']=='sw-line'
    assert [nodes[j]['name'] for j in skin['joints']]==['root']+['line%d'%i for i in range(10)]+['bob']
    assert all(nodes[a]['children']==[b] for a,b in zip(skin['joints'],skin['joints'][1:]))
    assert all(('skin' in node)==(node['name'] in ['line','bob']) for node in nodes if 'mesh' in node)
    inv=read(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float)
    def pose(factors):
        # glTF composes local scales. Divide by the previous axial stretch for
        # independent segment lengths; restore a unit transform at the eye.
        transforms=[];world=np.eye(4)
        for j,i in enumerate(skin['joints']):
            node=nodes[i]
            x,y,z,w=node.get('rotation',[0,0,0,1])
            local=np.asarray(Quaternion((w,x,y,z)).to_matrix().to_4x4(),dtype=float)
            local[:3,3]=node['translation']
            current=1 if j in [0,11] else factors[j-1]
            local[:,1]*=current/(1 if j<2 else factors[j-2])
            world=world@local
            transforms.append(world)
        return np.array(transforms)
    base=pose([1]*10)
    assert np.allclose(base@inv,np.eye(4),atol=1.e-5)
    assert np.allclose(base[0,:3,3],0)
    start=np.array(rest_grip())
    assert np.allclose(base[1,:3,3],start,atol=1.e-6)
    for stretch in [[1]*10,[.1]*10,[1.1]*10,[.1,1.1]*5]:
        world=pose(stretch)
        rings=world[1:,:3,3]
        assert np.allclose(rings,start+np.outer(np.cumsum([0]+stretch)*.3,[0,0,1]),atol=1.e-5)
        def deform(m):
            v=meshes[m];j=v['JOINTS_0'][:,0]
            assert np.allclose(v['WEIGHTS_0'],[1,0,0,0])
            h=np.c_[v['POSITION'],np.ones(len(j))]
            return np.einsum('ijk,ik->ij',(world@inv)[j],h)[:,:3]
        cord=deform('line');bob=deform('bob')
        for r in rings:
            delta=cord-r;loop=np.unique(delta[abs(delta[:,2])<.00001],axis=0)
            assert len(loop)==5 and np.allclose(np.linalg.norm(loop,axis=1),.008,atol=1.e-5)
        assert np.allclose(np.ptp(bob,axis=0)[[0,2]],[.075,.248],atol=1.e-5)
        assert np.allclose(np.unique(cord[abs(cord[:,2]-rings[-1,2])<.00001],axis=0),np.unique(bob[abs(bob[:,2]-rings[-1,2])<.00001],axis=0),atol=1.e-5)
    print('rig checked at rest, 0.1, 1.1 and alternating scales')
def all_files():
    verify('sw-rule',500,{'sw-rule':1})
    verify('sw-plumb',520,{'held':2,'line':1,'bob':1})
    verify('sw-dial',420,{'sw-dial':1})
    png=Path('out/sheet.png').read_bytes()
    assert struct.unpack_from('>II',png,16)==(1600,2200)
    print('Verified GLBs and sheet')
