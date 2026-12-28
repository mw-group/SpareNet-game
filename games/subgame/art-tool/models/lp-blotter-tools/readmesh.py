import json,struct,numpy as np
from pathlib import Path
names='pencil pencil2 brushes jar inkwell scissors stapler sharpener tape tapeup tube eraser'.split()
limits=dict(zip(names,[190,190,690,900,360,620,240,250,560,730,370,200]))
def glb(path):
    b=Path(path).read_bytes()
    n=struct.unpack_from('<I',b,12)[0]
    d=json.loads(b[20:20+n])
    buf=b[28+n:]
    def view(i):
        v=d['bufferViews'][i];s=v.get('byteOffset',0)
        return buf[s:s+v['byteLength']]
    def acc(i):
        a=d['accessors'][i]
        dt={5123:'<u2',5125:'<u4',5126:'<f4',5121:'u1'}[a['componentType']]
        arr=np.frombuffer(view(a['bufferView']),dt,count=a['count']*{'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
        return arr/np.iinfo(arr.dtype).max if a.get('normalized') else arr
    p=d['meshes'][0]['primitives'][0]
    at={k:acc(v) for k,v in p['attributes'].items()}
    return d,at,acc(p['indices']).reshape(-1,3),view
def ref(name):
    _,at,t,_=glb('refs/'+name+'.glb')
    return at['POSITION'],t,at['COLOR_0']
def shells(v,t):
    eq={}
    def root(a):
        if eq[a]!=a: eq[a]=root(eq[a])
        return eq[a]
    keys=list(map(tuple,v))
    for k in keys:eq[k]=k
    for i,j,k in t:
        a,b,c=map(root,(keys[i],keys[j],keys[k]))
        eq[b]=a;eq[c]=a
    sets={}
    for i,k in enumerate(keys):sets.setdefault(root(k),[]).append(i)
    return list(sets.values())
def srgb(c):
    return np.where(c<.0031308,c*12.92,1.055*c**(1/2.4)-.055)
if __name__=='__main__':
    for name in names:
        v,t,c=ref(name)
        print(name)
        for ii in shells(v,t):
            x=v[ii];cols,ct=np.unique((srgb(c[ii])*255).round().astype(int),axis=0,return_counts=True)
            print(' '.join('%.2f/%.2f'%(a,b) for a,b in zip(x.min(0),x.max(0))), ' '.join('%02x%02x%02x'%tuple(cols[i]) for i in ct.argsort()[::-1][:6]))
