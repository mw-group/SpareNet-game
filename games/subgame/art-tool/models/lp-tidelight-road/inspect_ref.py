import json,struct,numpy as np
from pathlib import Path
from collections import Counter
def read(f):
    b=Path(f).read_bytes()
    n=struct.unpack_from('<I',b,12)[0]
    g=json.loads(b[20:20+n])
    def arr(i):
        a=g['accessors'][i]
        v=g['bufferViews'][a['bufferView']]
        return np.frombuffer(b,dtype={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']],offset=28+n+v.get('byteOffset',0)+a.get('byteOffset',0),count=a['count']*{'VEC2':2,'VEC3':3,'SCALAR':1}[a['type']]).reshape((a['count'],-1))
    for node in g['nodes']:
        p=g['meshes'][node['mesh']]['primitives'][0]
        at={k:arr(i) for k,i in p['attributes'].items()}
        yield node['name'],g['materials'][p['material']]['name'],at,arr(p['indices']).reshape(-1,3)
def parts(p,t):
    v,ind=np.unique(p.round(5),axis=0,return_inverse=True)
    ind=ind.reshape(-1)
    root=list(range(len(v)))
    def get(i):
        while i!=root[i]:
            i=root[i]
        return i
    for x,y,z in ind[t]:
        root[get(x)]=get(y)
        root[get(z)]=get(y)
    groups={}
    for i,j in enumerate(ind):
        groups.setdefault(get(j),[]).append(i)
    return list(groups.values())
if __name__=='__main__':
    for n in ['road0','road1','road2','roadHole','light','post']:
        for name,m,a,t in read('refs/'+n+'.glb'):
            p=a['POSITION']
            c=(a['COLOR_0']**(1/2.2)*255).round().astype(int)
            pp=parts(p,t)
            print(n,name,len(pp))
            if n in ['road1','road2']:continue
            for ix in pp:
                print(len(ix),' '.join('%5.2f'%x for x in [*p[ix].min(0),*p[ix].max(0)]),'#%02x%02x%02x'%tuple(c[ix].mean(0).astype(int)))
