import struct,json,numpy as np
from collections import defaultdict,Counter
def chartcheck():
    raw=open('out/encore-rin.glb','rb').read()
    magic,version,total,n,j=struct.unpack_from('<4s4I',raw)
    gl=json.loads(raw[20:n+20])
    def access(i):
        a=gl['accessors'][i]; b=gl['bufferViews'][a['bufferView']]
        ofs=28+n+b.get('byteOffset',0)+a.get('byteOffset',0)
        m={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
        return np.frombuffer(raw,dtype={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],count=m*a['count'],offset=ofs).reshape(-1,m)
    faces=[];xyz=[]
    for p in gl['meshes'][0]['primitives']:
        a=p['attributes']
        ind=access(p['indices']).reshape(-1,3)
        faces.extend(access(a['TEXCOORD_0'])[ind]*1024)
        xyz.extend(access(a['POSITION'])[ind]*1000)
    edges=defaultdict(list)
    for ix,f in enumerate(faces):
        for i in range(3):
            u=tuple(np.round(f[i],3));v=tuple(np.round(f[(i+1)%3],3))
            edges[tuple(sorted([u,v]))].append(ix)
    adj=defaultdict(set)
    for vals in edges.values():
        for i in vals:adj[i].update(vals)
    todo=set(adj);shells=[]
    while todo:
        q={todo.pop()};c=set(q)
        while q:
            q=set.union(*(adj[i] for i in q))&todo;todo-=q;c|=q
        shells.append(list(c))
    print('UV count',len(shells),sorted(map(len,shells)))
    uvs=np.asarray(faces)
    for s in sorted(shells,key=len)[:12]:
        print(len(s),np.round(uvs[s].min((0,1)),1),np.round(uvs[s].max((0,1)),1),np.round(xyz[s[0]][0]))
    pairs=[]
    for i,sh in enumerate(shells):
        a=uvs[sh].reshape(-1,2)
        for j in range(i):
            b=uvs[shells[j]].reshape(-1,2)
            if np.max(np.maximum(a.min(0)-b.max(0),b.min(0)-a.max(0)))>8:continue
            mind=1e5
            for part in range(0,len(a),128):
                ds=a[part:part+128,None,:]-b[None,:,:]
                mind=min(mind,np.sqrt(np.sum(ds**2,-1).min()))
            if mind<7.999:pairs.append((round(float(mind),3),len(sh),len(shells[j]),tuple(np.round(xyz[sh[0]][0]).astype(int).tolist())))
    print("close charts",len(pairs),sorted(pairs)[:20])
chartcheck()
