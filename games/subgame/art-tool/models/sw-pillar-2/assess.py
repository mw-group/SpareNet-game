"""Measure silhouette from the packed mesh, including the cord and the gaps."""
import struct, json
from pathlib import Path
import numpy as np
from math import radians, cos, sin
from PIL import Image
def read(name):
    b=Path('out/'+name+'.glb').read_bytes()
    n=struct.unpack_from('<I',b,12)[0]
    js=json.loads(b[20:20+n])
    def get(i,k,d='f'):
        view=js['bufferViews'][i]
        return np.frombuffer(b,d,view['byteLength']//np.dtype(d).itemsize,28+n+view['byteOffset']).reshape(-1,k)
    f=get(3,3,'H')
    return get(0,3)[f][:,:,[0,2,1]]*[1,-1,1],get(2,2)[f]*1024
atlas=np.array(Image.open('refs/shaft.jpg')).mean(2)
def project(model,az,el):
    pos,uv=model
    a,e=radians(az),radians(el)
    r=np.array([cos(a),sin(a),0])
    b=np.array([-sin(a)*cos(e),cos(a)*cos(e),-sin(e)])
    u=np.cross(r,b)
    return pos@np.stack([r,u,b],1),uv
def render(proj,scale,box):
    p,uv=proj
    x0,y0,x1,y1=box
    z=np.full((y1-y0+2,x1-x0+2),np.inf)
    out=np.zeros_like(z)
    p=p*scale
    p[:,:,:2]+=.5
    for f,t in zip(p,uv):
        a,b,c=f; D=np.array([(b-a)[:2],(c-a)[:2]])
        if np.linalg.det(D)<=.0001: continue
        l,m=np.ceil(f[:,:2].min(0)).astype(int); r,n=np.ceil(f[:,:2].max(0)).astype(int)
        if l>=r or m>=n:continue
        j,i=np.ogrid[m:n,l:r]
        E=np.linalg.inv(D)
        q=(i-a[0])*E[0,0]+(j-a[1])*E[1,0]
        s=(i-a[0])*E[0,1]+(j-a[1])*E[1,1]
        d=a[2]+q*(b[2]-a[2])+s*(c[2]-a[2])
        reg=z[m-y0:n-y0,l-x0:r-x0]
        live=(q>=-1e-8)&(s>=-1e-8)&(s+q<=1.0000001)&(d<reg)
        reg[live]=d[live]
        uvp=(t[0]+q[live,None]*(t[1]-t[0])+s[live,None]*(t[2]-t[0])).astype(int)
        out[m-y0:n-y0,l-x0:r-x0][live]=atlas[uvp[:,1],uvp[:,0]]
    return out
def compare(name,angles,scale=130):
    near,far=[read(name+suffix) for suffix in ['','-far']]
    vals=[]
    for az,el in angles:
        pair=[project(model,az,el) for model in [near,far]]
        flat=np.vstack([p.reshape(-1,3)[:,:2] for p,uv in pair])*scale
        box=(*np.floor(flat.min(0)).astype(int),*np.ceil(flat.max(0)).astype(int))
        a,b=[render(pr,scale,box) for pr in pair]
        mask=((a>0)|(b>0))
        common=(a>0)&(b>0)
        g,h=a[a>0].mean(),b[b>0].mean()
        vals.append((az,el,round(100*common.sum()/mask.sum(),2),round(g,1),round(h,1),round(h-g,1),round(b.sum()/a.sum(),2)))
    return np.array(vals)
def report():
    # Six axes, then a ring every 15 degrees, including near-vertical views.
    angles=[(a,e) for e in range(-75,76,15) for a in range(0,360,15)]
    angles.extend([(0,-90),(0,90)])
    for name,scale in [('sw-splinters',240),('sw-lamp-hang',600)]:
        res=compare(name,angles,scale)
        print(name,len(res),'views. Worst silhouette IoU',res[res[:,2].argmin()],flush=True)
        print('Mean of absolute brightness differences',np.abs(res[:,5]).mean(),flush=True)
        print('Mean brightness near and far',res[:,3:5].mean(0),flush=True)
        axes=res[(res[:,0]%90==0)&(res[:,1]%90==0)]
        print('Six axis views (azimuth, elevation, IoU, near, far, delta, total light ratio)')
        for a in axes: print('  ',*a)
        assert res[:,2].min()>=85
if __name__=='__main__':
    report()
