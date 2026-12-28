import numpy as np,json,struct
from collections import Counter
def data(f):
 b=open(f,'rb').read()
 l=struct.unpack_from('<I',b,12)[0]
 j=json.loads(b[20:20+l])
 def arr(a):
    v=j['accessors'][a]; buf=j['bufferViews'][v['bufferView']]
    n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[v['type']]
    return np.frombuffer(b,dtype={5126:'<f',5123:'<H',5125:'<I'}[v['componentType']],offset=l+28+buf.get('byteOffset',0)+v.get('byteOffset',0),count=n*v['count']).reshape(-1,n)
 return j,arr
def components(V,T):
 parent=list(range(len(V)))
 def root(i):
    while i!=parent[i]:
        parent[i]=parent[parent[i]]
        i=parent[i]
    return i
 D={}
 for i,v in enumerate(V):
    p=tuple(v.round(5))
    if p in D:parent[i]=D[p]
    else:D[p]=i
 for a,b,c in T:
    parent[root(a)]=parent[root(b)]=root(c)
 S={}
 for i in range(len(V)):S.setdefault(root(i),[]).append(i)
 return list(S.values())
if __name__=='__main__':
 j,arr=data('refs/room0.glb')
 for m in j['meshes']:
    p=m['primitives'][0]
    V=arr(p['attributes']['POSITION'])[:,[0,2,1]]*[1,-1,1]
    C=arr(p['attributes']['COLOR_0'])
    T=arr(p['indices']).reshape(-1,3)
    groups=components(V,T)
    print(m['name'],len(groups))
    def f(v):return ' '.join('%6.3f'%x for x in v)
    for i,g in enumerate(groups):
        print('%3d'%i,len(g),f(V[g].min(0)),'|',f(V[g].max(0)),'#%02x%02x%02x'%tuple(np.uint8(255*C[g].mean(0)**(1/2.2))))
