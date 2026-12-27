"""Read published files again, check byte identity, mesh structure and unlit silhouette changes."""
import numpy as np,json,struct,io
from pathlib import Path
from PIL import Image,ImageDraw
from math import *
def read(path):
    f=Path('out',path+'.glb').read_bytes()
    magic,ver,l,n,js=struct.unpack_from('<4sIII4s',f)
    assert l==len(f) and magic==b'glTF' and ver==2
    doc=json.loads(f[20:20+n])
    def data(i):
        v=doc['bufferViews'][i]
        k=28+n+v['byteOffset']
        return f[k:k+v['byteLength']]
    pic=data(doc['images'][0]['bufferView'])
    assert pic==Path('tmp/set.jpg').read_bytes()
    assert doc['meshes'][0]['name']=='hard' and doc['materials'][0]['name']=='set'
    p,nr,u,tr=[np.frombuffer(data(i),'<u2' if i==3 else '<f4').reshape(-1,2 if i==2 else 3) for i in range(4)]
    assert np.allclose(np.linalg.norm(nr,axis=1),1,atol=1e-4)
    assert (u>=0).all() and (u<=1).all()
    p=p[:,[0,2,1]]*[1,-1,1]
    xyz,ix=np.unique(p,axis=0,return_inverse=True)
    return xyz,ix[tr],u[tr]*1024,pic
def view(a,b):
    a,b=radians(a),radians(b)
    return np.array([[cos(a),sin(a)*sin(b)],[-sin(a),cos(a)*sin(b)],[0,cos(b)]])
def views(size=222):
    return [view(a,b) for b in [0,27] for a in range(0,180 if b==0 else 360,45)]+[view(0,90)]
def project(x,f,scale,base,size):
    img=Image.new('1',(size,size))
    p=list(map(tuple,np.rint((x-base)*scale+(size-1)*.5).astype(int)))
    draw=ImageDraw.Draw(img)
    for a,b,c in f:draw.polygon([p[a],p[b],p[c]],fill=1)
    return np.asarray(img)
def check(a,b):
    size=360
    out=[]
    for rot in views():
        x=a[0]@rot;y=b[0]@rot
        base=(x.max(0)+x.min(0))/2;scale=(size-2)/np.ptp(x,axis=0).max()
        A=project(x,a[1],scale,base,size);B=project(y,b[1],scale,base,size)
        out.append(np.count_nonzero(A&B)/np.count_nonzero(A|B))
    return np.array(out)
def metrics(model):
    x,f,q,pic=model
    tris=x[f];diff=tris[:,1:]-tris[:,:1]
    area=np.linalg.norm(np.cross(diff[:,0],diff[:,1]),axis=1)/2
    G=diff@diff.transpose(0,2,1)
    s=np.linalg.svd(np.linalg.solve(np.linalg.cholesky(G),q[:,1:]-q[:,:1]),compute_uv=False)
    I=np.asarray(Image.open(io.BytesIO(pic)))
    values=[]
    for u in np.arange(.05,1,.1):
        for v in np.arange(.05,1-u,.1):
            i=(q[:,0]*u+q[:,1]*v+q[:,2]*(1-u-v)).astype(int)
            values.append(np.average(I[i[:,1],i[:,0],1],weights=area))
    vol=np.sum(np.cross(tris[:,0],tris[:,1])*tris[:,2])/6
    return s.min(),(s[:,0]/s[:,1]).max(),np.mean(values),vol
if __name__=='__main__':
    lines=[]
    for n,t,s in json.loads(Path('tmp/stats.json').read_text()):
        if n.endswith('far'):continue
        a=read(n);b=read(n+'-far')
        score=check(a,b)
        u,v=metrics(a),metrics(b)
        print(n,'IoU',np.rint(100*score).astype(int),round(np.mean(score),2),'light',round(u[2]),round(v[2]),'min,ratio %.1f %.2f'%(min(u[0],v[0]),max(u[1],v[1])),'vol %.4f %.4f'%(u[3],v[3]))
        lines.append((n,min(score),np.mean(score),u[2],v[2]))
    Path('tmp/metrics.json').write_text(json.dumps(lines))
