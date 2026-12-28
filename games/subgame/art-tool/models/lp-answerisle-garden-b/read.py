import struct,json,numpy as np
from pathlib import Path
def read(p):
    b=p.read_bytes()
    end=20+struct.unpack_from('<I',b,12)[0]
    j=json.loads(b[20:end])
    def acc(i):
        a=j['accessors'][i]
        v=j['bufferViews'][a['bufferView']]
        d=np.dtype({5126:'f',5123:'H',5125:'I',5121:'B'}[a['componentType']])
        k={'VEC3':3,'SCALAR':1,'VEC2':2,'VEC4':4}[a['type']]
        t=np.ndarray((a['count'],k),dtype=d,buffer=b,offset=end+8+v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',d.itemsize*k),d.itemsize))
        return t/(2**(8*d.itemsize)-1) if a.get('normalized') else t
    for m in j['meshes']:
        for prim in m['primitives']:
            a={k:acc(v) for k,v in prim['attributes'].items()}
            a['p']=a['POSITION'][:,[0,2,1]]*[1,-1,1]
            yield m['name'],j['materials'][prim['material']]['name'],a,acc(prim['indices']).reshape(-1,3)
def parts(pos,f):
    groups={}
    for t in f:
        g=set.union(*[groups.get(tuple(pos[i]),set()) for i in t],set(t))
        for i in g:groups[tuple(pos[i])]=g
    return [list(g) for g in dict((id(g),g) for g in groups.values()).values()]
if __name__=='__main__':
    for p in sorted(Path('refs').glob('*.glb')):
        for name,mat,a,f in read(p):
            v=a['p'];print(p,name,len(f))
            for g in parts(v,f):
                z=v[g]
                c=a['COLOR_0'][g,:3]
                print(len(g),np.round((z.max(0)+z.min(0))/2,3),np.round(np.ptp(z,0),3),'#%02x%02x%02x'%tuple((c.mean(0)**.4545*255).round().astype(int)))
