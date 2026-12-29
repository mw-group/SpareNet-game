from pathlib import Path
import json,struct,math,sys
import numpy as np
from PIL import Image
limits={'desk':700,'desk-down':700,'computer':800,'chair':500,'cabinet':500,'locker':500,'fume':900,'bench-lab':900,'extinguisher':300,'plant-dead':300,'board':300,'screen':300}
refs={'desk':(1.6,.8,.76),'desk-down':(1.6,.76,.8),'cabinet':(.5,.6,1.35),'locker':(1.2,.5,1.9),'computer':(1.8,.8,1.9),'bench-lab':(2.4,.8,1),'fume':(1.5,.8,2.2),'board':(1.8,.568,1.9)}
tiles=json.load(open('tiles.json'))
def check(name,limit):
    raw=Path('out/'+name+'.glb').read_bytes()
    magic,v,ll,jj,code=struct.unpack_from('<4s4I',raw)
    assert magic==b'glTF' and v==2 and ll==len(raw) and code==0x4e4f534a
    doc=json.loads(raw[20:20+jj]);B=raw[28+jj:]
    assert len(doc['nodes'])==len(doc['materials'])==len(doc['meshes'])==len(doc['images'])==1
    assert set(doc['meshes'][0]['primitives'][0]['attributes'])=={'POSITION','TEXCOORD_0','NORMAL'}
    assert set(doc['nodes'][0])=={'mesh','name'}
    def view(i):
        buf=doc['bufferViews'][i]
        return B[buf['byteOffset']:buf['byteOffset']+buf['byteLength']]
    assert view(doc['images'][0]['bufferView'])==Path('enamel.jpg').read_bytes()
    def stream(i):
        a=doc['accessors'][i]
        return np.frombuffer(view(a['bufferView']),'<u2' if i==3 else '<f4').reshape(a['count'],-1).astype(int if i==3 else float)
    P,N,T,F=map(stream,range(4));P=P[:,[0,2,1]]*[1,-1,1]
    assert np.isfinite(P).all() and np.isfinite(T).all() and T.min()>=0 and T.max()<=1
    assert abs(P[:,2].min())<1e-5 and abs(P[:,:2].min(0)+P[:,:2].max(0)).max()<1e-5
    if name in refs:assert np.max(np.abs(np.ptp(P,0)/refs[name]-1))<.05
    f=F.reshape(-1,3);p=P[f];uv=T[f]*1024
    assert np.max(abs(np.linalg.norm(N,axis=1)-1))<.0001
    U=uv[:,1:]-uv[:,:1];W=p[:,1:]-p[:,:1]
    A=np.linalg.norm(np.cross(W[:,0],W[:,1]),axis=1)*.5
    au=np.abs(np.linalg.det(U))*.5
    assert A.min()>1e-9 and au.min()>1e-6,(name,au.min(),A.min())
    _,ids=np.unique(P,axis=0,return_inverse=True)
    tris=ids.reshape(-1)[f]
    assert len(np.unique(np.sort(tris,axis=1),axis=0))==len(f)
    in_tile=np.zeros(len(f),bool)
    for x,y,w,h in tiles.values():
        in_tile|=np.all((uv[:,:,0]>x)&(uv[:,:,0]<x+w)&(uv[:,:,1]>y)&(uv[:,:,1]<y+h),axis=1)
    assert in_tile.all(),(name,'UV outside atlas swatch')
    den=np.sqrt(au/A)/100
    print(name,len(f),'of',limit,'triangles, lowest area-based texels/cm',round(den.min(),3))
    assert den.min()>=5 and len(f)<=limit
    return len(f),np.ptp(P,axis=0),den.min()

if __name__=='__main__':
    assert Image.open('enamel.jpg').size==(1024,1024)
    stats=json.load(open('tmp/count.json'))
    data={}
    for name,(n,ns,dims) in stats.items():
        tri,d,minimum=check(name,limits[name])
        assert tri==n and max(abs(d-dims))<.0001
        data[name]=minimum
    assert stats.keys()==limits.keys()
    lines=['# Offices and laboratory','',
        'One shared 1024 × 1024 sRGB JPEG, quality 97, embedded byte-for-byte in all 12 GLBs. Each uses the unlit Patina material. UVs reuse mirrored panels and trim with at least eight pixels between distinct swatches.',
        '', 'Shells count edge-connected surfaces in Blender before UV and normal splits. Dimensions are width × depth × height in metres.','',
        '| Model | Triangles / limit | Shells | Dimensions |','|---|---:|---:|---|']
    for name,(n,ns,dims) in stats.items():
        dim=' × '.join(f'{x:.3f}' for x in dims)
        lines.append(f'| {name} | {n} / {limits[name]} | {ns} | {dim} |')
    lines += ['',f'The lowest per-triangle texture density is {min(data.values()):.2f} px/cm, calculated from UV area and surface area.',
        '', 'The cabinet depth includes the open drawer. I chose the chair, monitor, plant and extinguisher sizes and the board depth. The wired glass and the view behind it are painted opaque.',
        '', '## What still shows up close','',
        'Mirrored wear repeats on the steel panels. The plant’s double-sided leaves look angular in profile, and the shelf recess could use deeper shadows.','']
    Path('out/notes.md').write_text('\n'.join(lines))
