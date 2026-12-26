"""Read the exact skeleton sample and skin from the reference GLB."""
import numpy as np, json, struct, os
from pathlib import Path
def read_glb(path):
    data=Path(path).read_bytes()
    ll=struct.unpack_from('<I',data,12)[0]
    g=json.loads(data[20:20+ll])
    def span(idx):
        b=g['bufferViews'][idx]
        i=28+ll+b.get('byteOffset',0)
        return data[i:i+b['byteLength']]
    def read(idx):
        a=g['accessors'][idx]
        k=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)[a['type']]
        return np.frombuffer(span(a['bufferView']),{5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']],count=a['count']*k,offset=a.get('byteOffset',0)).reshape(-1,k)
    return g,read,span(g['images'][0]['bufferView'])
def transform(t):
    x,y,z,w=t.get('rotation',[0,0,0,1])
    r=np.eye(4)
    r[:3,:3]=np.array([[1-2*y*y-2*z*z,2*x*y-2*w*z,2*x*z+2*w*y],[2*x*y+2*w*z,1-2*x*x-2*z*z,2*y*z-2*w*x],[2*x*z-2*w*y,2*y*z+2*w*x,1-2*x*x-2*y*y]])*t.get('scale',[1,1,1])
    r[:3,3]=t.get('translation',[0,0,0])
    return r
def ready():
    g,read,jpeg=read_glb('refs/sw-hero.glb')
    nodes=g['nodes']
    skin=g['skins'][0]
    a=next(a for a in g['animations'] if a['name']=='ready')
    for c in a['channels']:
        target=c['target']
        nodes[target['node']][target['path']]=read(a['samplers'][c['sampler']]['output'])[0].astype(float)
    world={}
    def visit(i,parent):
        n=nodes[i]
        world[i]=parent@transform(n)
        for j in n.get('children',[]): visit(j,world[i])
    for i in g['scenes'][0]['nodes']: visit(i,np.eye(4))
    M=np.stack([world[i] for i in skin['joints']])@read(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    grip=world[next(i for i,n in enumerate(nodes) if n['name']=='gripR')]
    hero=[]
    for mesh in g['meshes']:
        p=mesh['primitives'][0]; attrs=p['attributes']
        pos,uv,bones,weights=[read(attrs[key]) for key in ['POSITION','TEXCOORD_0','JOINTS_0','WEIGHTS_0']]
        mat=np.einsum('ijkl,ij->ikl',M[bones],weights)
        v=np.einsum('ijk,ik->ij',mat[:,:3,:3],pos)+mat[:,:3,3]
        if mesh['name']=='sword':
            sword=read_glb('refs/sw-sword.glb')[1](0)
            fit=np.linalg.lstsq(np.c_[sword,np.ones(len(sword))],v,rcond=None)
            # The built-in weapon has a 41 mm longitudinal offset. Keep its
            # exact roll in the ready pose, but centre our origins at gripR.
            assert np.allclose(fit[0][:3].T,grip[:3,[2,1,0]]*[1,1,-1],atol=1e-5)
            assert fit[1].max()<1e-8
        else: hero.append((v,uv,read(p['indices']).reshape(-1,3)))
    return hero,grip,jpeg
if __name__=='__main__': ready()
