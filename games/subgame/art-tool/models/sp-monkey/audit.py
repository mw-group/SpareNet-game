"""Independent post-build checks. Uses only the GLBs, numpy and Pillow."""
from PIL import Image
import json,struct
import numpy as np,io
from pathlib import Path
def parse(path):
    contents=Path(path).read_bytes()
    magic,ver,total,size,tag=struct.unpack_from('<4sIIII',contents)
    assert magic==b'glTF' and ver==2 and total==len(contents)
    data=json.loads(contents[20:20+size]);buf=contents[28+size:]
    def view(i):
        v=data['bufferViews'][i];a=v.get('byteOffset',0)
        return buf[a:a+v['byteLength']]
    def fetch(i):
        a=data['accessors'][i]; width={'MAT4':16,'VEC4':4,'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']]
        return np.frombuffer(view(a['bufferView']),dtype={5126:'f',5123:'H',5121:'B'}[a['componentType']],count=a['count']*width,offset=a.get('byteOffset',0)).reshape(-1,width)
    return data,view,fetch
g,b,array=parse('out/sp-monkey.glb')
r,rb,ref=parse('refs/sp-moves.glb')
assert r['nodes']==g['nodes']
for a,c in zip(g['animations'],r['animations'],strict=True):
    assert a['name']==c['name'] and a['channels']==c['channels']
    for x,y in zip(a['samplers'],c['samplers'],strict=True):
        for k in ['input','output']:assert np.array_equal(array(x[k]),ref(y[k]))
assert len(g['images'])==1
img=Image.open(io.BytesIO(b(g['images'][0]['bufferView'])))
assert img.format=='JPEG' and img.size==(1024,1024)
img.load()
print(img.format,img.size,'sheet',Image.open('out/sheet.png').size,len(g['animations']),'actions')
for m in g['meshes']:
    prim=m['primitives'][0]; d={k:array(i) for k,i in prim['attributes'].items()}
    assert all(np.isfinite(v).all() for v in d.values())
    w=d['WEIGHTS_0'];assert w.min()>=0 and np.allclose(w.sum(axis=1),1)
    assert d['JOINTS_0'].max()<42
    v=d['POSITION'];ts=array(prim['indices']).reshape(-1,3)
    x,y,z=v[ts].transpose((1,0,2))
    norm=np.cross(y-x,z-x)
    assert np.all(np.linalg.norm(norm,axis=1)>1e-11)
    a,c,e=d['TEXCOORD_0'][ts].transpose((1,0,2));u=c-a;t=e-a
    area=t[:,0]*u[:,1]-u[:,0]*t[:,1]
    print(m['name'],len(ts),'triangles',v.min(axis=0),v.max(axis=0),'uv flips',sum(area<=0),'area',area.sum()/2)
    if m['name']=='team':
        tc=np.round((a+c+e)/3*1024).astype(int)
        rgb=np.asarray(img)[tc[:,1],tc[:,0]].astype(float)
        print('team',rgb.mean(axis=0),'median saturation range',np.median(np.ptp(rgb,axis=1)))
    a,c,e=v[ts].transpose(1,0,2);face_norm=np.cross(c-a,e-a)
    face_norm/=np.linalg.norm(face_norm,axis=1)[:,None]
    dots=(face_norm*d['NORMAL'][ts].mean(axis=1)).sum(axis=1)
    print('opposing faces',len(np.where(dots<0)[0]))
# Test projected vertex clearance including the seam between the two materials
points=[];indices=[]
for m in g['meshes']:
    p=m['primitives'][0]
    indices.extend(array(p['indices']).reshape(-1,3)+len(points))
    points.extend(array(p['attributes']['POSITION']))
pos=np.asarray(points)*1000
tri=pos[np.asarray(indices)]
n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);n/=np.linalg.norm(n,axis=1)[:,None]
low=tri.min(axis=1)-6;high=tri.max(axis=1)+6
close=[]
for x in np.unique(pos,axis=0):
    hit=np.where(((high>x)&(low<x)).all(1))[0]
    a,b,c=tri[hit].transpose(1,0,2)
    local=(np.linalg.norm(tri[hit]-x,axis=2)<.00001).any(axis=1)
    mask=~local
    if not mask.any():continue
    ns=n[hit[local]].mean(axis=0)
    d=((x-a)*n[hit]).sum(1)
    for l,r in ((a,b),(b,c),(c,a)):mask&=(np.cross(r-l,x-l)*n[hit]).sum(1)>=0
    mask&=(np.abs(d)<6)&(n[hit]@ns>.6)
    for j in np.where(mask)[0]:close.append((x.round(2).tolist(),float(d[j]),int(hit[j])))
print('Same-facing projections within 6 mm',len(close),close[:8])
