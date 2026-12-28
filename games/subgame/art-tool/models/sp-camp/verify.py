"""Re-read GLBs independently and check the game contract."""
from pathlib import Path
import hashlib,struct,json,numpy as np
def verify(root=Path('out')):
    hashs=set()
    limits={'flag':500,'arch':1000,'lamp':500,'bench':450,'fire':600,'sledge':600,'bunting':300}
    counts={}
    for name,budget in limits.items():
        glb=(root/(name+'.glb')).read_bytes()
        magic,ver,n,jlen,jtype=struct.unpack_from('<4sIII4s',glb,0)
        assert (magic,ver,n,jtype)==(b'glTF',2,len(glb),b'JSON')
        g=json.loads(glb[20:20+jlen])
        buf=glb[28+jlen:]
        def view(i):
            v=g['bufferViews'][i]
            return buf[v['byteOffset']:][:v['byteLength']]
        def read(i):
            a=g['accessors'][i]
            sz={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']]
            return np.frombuffer(view(a['bufferView']),dtype={5123:'<u2',5126:'<f4'}[a['componentType']]).reshape(a['count'],sz)
        assert not set(g.keys())&{'cameras','skins','animations','extensions'}
        assert len(g["images"])==len(g['textures'])==1 and g['images'][0]['mimeType']=='image/jpeg'
        raw=view(g['images'][0]['bufferView'])
        assert raw[:2]==b'\xff\xd8'
        i=raw.index(b'\xff\xc0')
        assert struct.unpack_from('>HH',raw,i+5)==(1024,1024)
        hashs.add(hashlib.sha256(raw).hexdigest())
        assert [node['name'] for node in g['nodes']].count('team')==int(name in ['arch','flag','bunting'])
        total=0;shells=0;allpts=[]
        for node in g['nodes']:
            m=g['meshes'][node['mesh']]
            assert set(node)=={'name','mesh'} and node['name']==m['name']
            for p in m['primitives']:
                assert set(p['attributes'])=={'POSITION','NORMAL','TEXCOORD_0'}
                assert 'extensions' not in p and 'targets' not in p and p['mode']==4
                mat=g['materials'][p['material']]
                assert (mat['name']=='team')==(node['name']=='team')
                assert mat['pbrMetallicRoughness']['baseColorTexture']['index']==0
                assert 'KHR_materials_unlit' in mat['extensions']
                coords,norms,uv=[read(p['attributes'][i]) for i in ['POSITION','NORMAL','TEXCOORD_0']]
                assert np.all(np.isfinite(coords)) and np.allclose(np.linalg.norm(norms,axis=1),1,atol=.0001)
                assert uv.min()>=0 and uv.max()<=1
                faces=read(p['indices']).reshape(-1,3)
                assert len(set(faces.ravel()))==len(coords)
                total+=len(faces);allpts.extend(coords)
                x=coords[faces]
                cross=np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0])
                assert np.linalg.norm(cross,axis=1).min()>1e-8
                du=uv[faces[:,1]]-uv[faces[:,0]];dv=uv[faces[:,2]]-uv[faces[:,0]]
                assert abs(du[:,0]*dv[:,1]-du[:,1]*dv[:,0]).min()>1e-12
                dots=np.einsum('ij,ij->i',cross,norms[faces].mean(1))
                if (dots<0).any():print('inspect normal',name,node['name'],np.where(dots<0)[0],x[dots<0].mean(1))
                # Join split UV vertices within each material
                components={}
                for tri in x:
                    connected=set(tuple(v) for v in tri)
                    for v in list(connected):connected.update(components.get(v,set()))
                    for v in connected:components[v]=connected
                shells+=len({id(v) for v in components.values()})
        lo=np.min(allpts,axis=0);hi=np.max(allpts,axis=0)
        assert total<=budget
        axis,target={'flag':(1,2.8),'arch':(1,3),'lamp':(1,2.4),'bench':(0,1.6),'fire':(0,1.),'sledge':(2,1.2),'bunting':(0,5)}[name]
        check=hi[axis] if axis==1 else hi[axis]-lo[axis]
        assert abs(check/target-1)<.05
        if name!='bunting':assert abs(lo[1]+.1)<1e-6
        else:assert abs(hi[1]-2.6)<.06
        print(name,total,shells,round(float(check),4))
        counts[name]=(total,shells)
    assert len(hashs)==1
    print('Common JPEG SHA256',hashs.pop())
    return counts
if __name__=='__main__':verify()
