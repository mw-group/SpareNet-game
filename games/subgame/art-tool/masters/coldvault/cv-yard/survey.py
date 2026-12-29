import numpy as np,json,sys,struct
from pathlib import Path
def read(p):
    b=p.read_bytes()
    n=struct.unpack_from('<I',b,12)[0]
    d=json.loads(b[20:20+n])
    def a(i):
        t=d['accessors'][i]
        r=d['bufferViews'][t['bufferView']]
        return np.frombuffer(b,dtype={5126:'<f4',5123:'<u2'}[t['componentType']],offset=n+28+r['byteOffset'],count=r['byteLength']//{5126:4,5123:2}[t['componentType']]).reshape(t['count'],-1)
    for m in d['meshes'][0]['primitives']:
        ix=a(m['indices']).reshape(-1,3)
        t=m['attributes']
        xyz=a(t['POSITION'])[ix].astype(float)[:,:,[0,2,1]]*[1,-1,1]
        uv=a(t['TEXCOORD_0'])[ix].astype(float)*4096
        yield xyz,uv,m['material']
def rates(xyz,uv):
    a,b=(xyz[:,1:]-xyz[:,:1]).transpose(1,0,2)
    area=np.linalg.norm(np.cross(a,b),axis=-1)/2
    c,d=(uv[:,1:]-uv[:,:1]).transpose(1,0,2)
    sa=abs(c[:,0]*d[:,1]-c[:,1]*d[:,0])/2
    return area,np.sqrt(sa/area)*.01
def quant(a,r,qs=(.1,.5,.9)):
    i=np.argsort(r)
    return np.round(r[i[np.searchsorted(np.cumsum(a[i]),np.array(qs)*a.sum())]],2)
def keys(uv,tiles):
    x,y=uv.mean(1).T;keys=np.full(len(uv),'?','U20')
    for k,(i,j,w,h,_) in tiles.items():
        keys[(x>i)&(x<i+w)&(y>j)&(y<j+h)]=k
    return keys
