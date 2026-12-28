import json, struct
import numpy as np
from pathlib import Path
root = Path(__file__).resolve().parent
names = [f'{n}{i}' for n in ('posy','tuft','edge','bed') for i in range(2 if n=='bed' else 4)] + ['reed']
limit = dict(zip(names,[330,330,280,170,280,280,170,170,160,160,160,160,240,240,380]))

def linear(rgb):
    s = np.asarray(rgb)/255.
    return np.where(s<=.04045,s/12.92, ((s+.055)/1.055)**2.4)

def srgb(c):
    c=np.clip(c,0,1)
    return np.where(c<=.0031308,c*12.92,c**(1/2.4)*1.055-.055)*255

class GLB:
    def __init__(self,name,folder='refs'):
        data=(root/folder/(name+'.glb')).read_bytes()
        assert data[0:4]==b'glTF' and len(data)==struct.unpack_from('<I',data,8)[0]
        end=20+struct.unpack_from('<I',data,12)[0]
        self.j=j=json.loads(data[20:end])
        self.buf=data[end+8:]
        self.pr=j['meshes'][0]['primitives'][0]
        self.attr={k:self.access(v) for k,v in self.pr['attributes'].items()}
        self.tri=self.access(self.pr['indices']).reshape(-1,3)
        self.v=self.attr['POSITION'][:,[0,2,1]].astype(float)*[1,-1,1]
        self.lo=self.v.min(0)
        self.hi=self.v.max(0)
        self.d=self.hi-self.lo
    def view(self,i):
        b=self.j['bufferViews'][i]
        p=b.get('byteOffset',0)
        return self.buf[p:p+b['byteLength']]
    def access(self,i):
        a=self.j['accessors'][i]
        dt={5123:'<u2',5125:'<u4',5126:'<f4',5121:'u1'}[a['componentType']]
        v=np.frombuffer(self.view(a['bufferView']),dtype=dt, offset=a.get('byteOffset',0)).reshape(a['count'],-1)
        if a.get('normalized',False): v=v/np.iinfo(dt).max
        return v

def components(v,tri):
    inv=np.unique(v.round(5),axis=0,return_inverse=True)[1].reshape(-1)
    parent=list(range(len(v)))
    def get(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]]
            i=parent[i]
        return i
    for a,b,c in inv[tri]:
        parent[get(b)]=get(a)
        parent[get(c)]=get(a)
    grp={}
    for i,k in enumerate(inv):grp.setdefault(get(k),[]).append(i)
    return list(grp.values())

if __name__=='__main__':
    for name in names:
        f=GLB(name)
        c=srgb(f.attr['COLOR_0']).round().astype(int)
        print(name,f.d.round(3),f.lo.round(3),f.hi.round(3))
        for ids in components(f.v,f.tri):
            v=f.v[ids];co=c[ids]
            print(len(ids),((v.max(0)+v.min(0))*.5).round(3),np.ptp(v,0).round(3),' '.join('%02x%02x%02x'%tuple(rgb[:3]) for rgb in np.unique(co,axis=0))[:100])
