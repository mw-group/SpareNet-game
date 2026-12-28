import numpy as np,json,struct,glob
def read(path):
    raw=open(path,'rb').read();l=struct.unpack_from('<I',raw,12)[0]
    g=json.loads(raw[20:20+l])
    def access(i):
        a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
        return np.frombuffer(raw, {5126:'f',5123:'H',5125:'I',5121:'B'}[a['componentType']],a['count']*dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4)[a['type']],28+l+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],-1)
    p=g['meshes'][0]['primitives'][0]
    return g,access(p['attributes']['POSITION'])[:,[0,2,1]]*[1,-1,1],access(p['indices']).reshape(-1,3),access
def components(verts,faces):
    vu,inv=np.unique(verts.round(5),axis=0,return_inverse=True)
    inv=inv.ravel()
    labels=np.arange(len(vu))
    for a,b,c in inv[faces]:
        i,j,k=labels[[a,b,c]]
        if i!=j: labels[labels==j]=i
        if i!=k: labels[labels==k]=i
    return [np.where(labels[inv]==i)[0] for i in np.unique(labels)]
if __name__=='__main__':
    for path in sorted(glob.glob('refs/*.glb')):
        g,v,f,ac=read(path)
        print(path)
        cs=components(v,f)
        for c in cs:
            lo=v[c].min(0);hi=v[c].max(0)
            if 'palm' in path and len(c)<32 or 'pier' in path and hi[2]<1 and lo[2]>0 and hi[0]>-8:continue
            print(len(c),lo.round(2),hi.round(2))
