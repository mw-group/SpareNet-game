import numpy as np,json,struct,collections,sys
def load(path):
    d=open(path,'rb').read()
    n=struct.unpack_from('<I',d,12)[0]
    g=json.loads(d[20:20+n])
    def acc(i):
        a=g['accessors'][i]
        b=g['bufferViews'][a['bufferView']]
        t={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']]
        return np.frombuffer(d,dtype=t,count=a['count']*dict(SCALAR=1,VEC3=3,VEC2=2,VEC4=4)[a['type']],offset=28+n+b.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],-1)
    p=g['meshes'][0]['primitives'][0]
    return g,{a:acc(i) for a,i in p['attributes'].items()},acc(p['indices']).reshape(-1,3)
def shells(verts,F):
    _,ii=np.unique(np.round(verts,5),axis=0,return_inverse=True)
    ii=ii.flatten()
    parent=list(range(len(verts)))
    def root(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]]
            i=parent[i]
        return i
    for a,b,c in ii[F]:
        j=root(a)
        for i in (b,c):parent[root(i)]=j
    groups=collections.defaultdict(list)
    for i,j in enumerate(ii[F[:,0]]): groups[root(j)].append(i)
    return list(groups.values())
def rgb(c):return '#%02x%02x%02x'%tuple(np.round(np.where(c<=.0031308,12.92*c,1.055*c**(1/2.4)-.055)*255).astype(int))
g,at,F=load('refs/room3.glb')
v=at['POSITION'][:,[0,2,1]]*[1,-1,1]
C=at['COLOR_0']
groups=shells(v,F)
if __name__=='__main__':
    print(len(groups),collections.Counter(map(len,groups)))
    print(collections.Counter(map(rgb,C)).most_common(60))
    for i,ind in enumerate(groups):
        k=F[ind].flatten()
        a=v[k]
        print(i,len(ind),np.round(a.min(axis=0),3),np.round(a.max(axis=0),3),' '.join([rgb(c) for c in np.unique(C[k],axis=0)][:8]))
