from pathlib import Path
import sys,struct,json,io
import numpy as np
from PIL import Image
from atlas import cells
master=['BaseColor','Normal','ORM']
images=[Path('hd/'+n+'.jpg').read_bytes() for n in master]
for b in images:
    im=Image.open(io.BytesIO(b));assert im.size==(4096,4096) and im.format=='JPEG' and im.quantization[0][0:4]==[2,1,1,2]
limits={'desk':5600,'desk-down':5600,'computer':6400,'chair':4000,'cabinet':4000,'locker':4000,'fume':7200,'bench-lab':7200,'extinguisher':2400,'plant-dead':2400,'board':2400,'screen':2400}
def read(path):
    raw=path.read_bytes()
    magic,v,ll,jj,code=struct.unpack_from('<4s4I',raw)
    assert magic==b'glTF' and v==2 and ll==len(raw) and code==0x4e4f534a
    return json.loads(raw[20:20+jj]),raw[28+jj:]
def check(name,limit):
    doc,B=read(Path('out/'+name+'.glb'))
    before,_=read(Path('out-low/'+name+'.glb'))
    assert doc['nodes']==before['nodes'] and len(doc['images'])==3
    assert list(doc['meshes'][0]['primitives'][0]['attributes'])==['POSITION','NORMAL','TEXCOORD_0','TANGENT']
    assert not set(['extensionsUsed','skins','animations','cameras']).intersection(doc)
    assert len(doc['materials'])==1
    m=doc['materials'][0]
    assert m['name']==before['materials'][0]['name'] and m['normalTexture']['index']==1 and m['occlusionTexture']['index']==m['pbrMetallicRoughness']['metallicRoughnessTexture']['index']==2
    def view(i):
        buf=doc['bufferViews'][i]
        return B[buf['byteOffset']:buf['byteOffset']+buf['byteLength']]
    for j,t in enumerate(doc['images']):assert view(t['bufferView'])==images[j]
    def stream(i):
        a=doc['accessors'][i]
        return np.frombuffer(view(a['bufferView']),'<u2' if i==3 else '<f4').reshape(a['count'],-1).astype(int if i==3 else float)
    P,N,T,F,K=map(stream,range(5))
    for a in [P,N,T,K]:assert np.isfinite(a).all()
    for a in (N,K[:,:3]):
        assert np.max(abs(np.linalg.norm(a,axis=1)-1))<.001
    assert abs(np.sum(N*K[:,:3],axis=1)).max()<.001 and (abs(K[:,3])==1).all()
    P=P[:,[0,2,1]]*[1,-1,1]
    assert T.min()>=0 and T.max()<=1
    assert abs(P[:,2].min())<1e-5 and abs(P[:,:2].min(0)+P[:,:2].max(0)).max()<1e-5
    old=before['accessors'][0]
    assert abs(np.ptp(P,0)/(np.array(old['max'])-old['min'])[[0,2,1]]-1).max()<.05
    f=F.reshape(-1,3);p=P[f];uv=T[f]*4096
    U=uv[:,1:]-uv[:,:1];W=p[:,1:]-p[:,:1]
    A=np.linalg.norm(np.cross(W[:,0],W[:,1]),axis=1)*.5
    au=np.abs(np.linalg.det(U))*.5
    _,ids=np.unique(P,axis=0,return_inverse=True)
    tris=ids.reshape(-1)[f]
    assert len(np.unique(np.sort(tris,axis=1),axis=0))==len(f)
    in_tile=np.zeros(len(f),bool)
    names=np.full(len(f),'?',object)
    for n,(x,y,w,h) in cells.items():
        mask=np.all((uv[:,:,0]>x)&(uv[:,:,0]<x+w)&(uv[:,:,1]>y)&(uv[:,:,1]<y+h),axis=1)
        in_tile|=mask;names[mask]=n
    den=np.sqrt(au/A)/100
    bad=den<12
    print(name,len(f),'min density',round(den.min(),2),'area below',round(A[bad].sum(),4),'/',round(A.sum(),3),'m², UV zero',sum(au<1.e-6),'out',sum(~in_tile))
    if 'detail' in sys.argv:
        for n in np.unique(names[bad]):
            b=bad&(names==n);k=np.argmax(A*b)
            print(n, sum(b),round(A[k],4),round(den[k],2), np.round(p[k].mean(0),3))
    else:
        assert A.min()>1e-9 and au.min()>1e-6 and in_tile.all(),(name,au.min(),A.min())
        assert den.min()>=12 and len(f)<=limit
    return len(f),np.ptp(P,axis=0),den.min()
if __name__=='__main__':
    stats=json.load(open('tmp/count.json'))
    assert stats.keys()==limits.keys()
    data={}
    for name,(n,ns,dims) in stats.items():
        tri,d,minimum=check(name,limits[name])
        assert tri==n and max(abs(d-dims))<.0001
        data[name]=minimum
    if 'detail' not in sys.argv:
        lines=['# Offices and laboratory','',
            'All twelve files embed the same three 4096 × 4096 JPEGs at quality 95. Patina uses sRGB base color, tangent-space +Y normal, and linear occlusion, roughness and metallic in R, G and B. Each distinct atlas region has ten pixels of edge dilation on each side.',
            '','Shells count edge-connected surfaces before normal and UV splits. Dimensions are width × depth × height in metres.','',
            '| Model | Triangles / limit | Shells | Dimensions |','|---|---:|---:|---|']
        for name,(n,ns,dims) in stats.items():
            dim=' × '.join(f'{x:.3f}' for x in dims)
            lines.append(f'| {name} | {n} / {limits[name]} | {ns} | {dim} |')
        lines+=['',f'Minimum area-based density is {min(data.values()):.2f} px/cm. All models are static like the supplied files. Cabinet depth includes the extended drawer.',
            '','## Close-up limitations','',
            'The wired glass is opaque and its interior has no parallax. Repeated panels share wear. The folded leaves have two visible sides and no solid thickness. The shared relief bake supplies normals and curvature. Selected panels also use contact and relief projected from the high meshes.','']
        Path('out/notes.md').write_text('\n'.join(lines))
