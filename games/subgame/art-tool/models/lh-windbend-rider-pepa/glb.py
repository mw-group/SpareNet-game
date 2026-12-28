import struct,json,numpy as np
def read(path):
    f=open(path,'rb').read()
    top=20+struct.unpack_from('<I',f,12)[0]
    return json.loads(f[20:top]), f[top+8:]
def arr(g,b,i):
    a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
    dt=np.dtype({5121:'u1',5123:'<u2',5126:'<f4',5125:'<u4',5120:'i1',5122:'<i2'}[a['componentType']])
    n={'VEC3':3,'VEC4':4,'VEC2':2,'SCALAR':1,'MAT4':16}[a['type']]
    return np.ndarray(shape=(a['count'],n),dtype=dt,buffer=b,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',dt.itemsize*n),dt.itemsize))
if __name__=='__main__':
    g,b=read('refs/rider-pepa.glb')
    for m in g['meshes']:
      p=m['primitives'][0]
      v,c,j,w=[arr(g,b,p['attributes'][k]) for k in ['POSITION','COLOR_0','JOINTS_0','WEIGHTS_0']]
      print(c.dtype,c[0],j[0],w[0])
      v=np.rint(v[:,[0,2,1]]*[1000,-1000,1000]).astype('i')
      f=arr(g,b,p['indices']).reshape(-1,3)
      sets={}
      for t in f:
        s=set(t)
        for i in t:s.update(sets.get(tuple(v[i]),[]))
        for i in s:sets[tuple(v[i])]=s
      for s in {id(s):s for s in sets.values()}.values():
        a=v[list(s)]
        if a[:,0].max()<0:continue
        i=min(s);print(i,len(s),g['nodes'][g['skins'][0]['joints'][j[i,0]]]['name'],a.min(0),a.max(0),c[i,:3])
    for a in g['animations']:
      print(a['name'],[tuple((arr(g,b,s['input'])[[0,-1],0]*24).round(3))+(len(arr(g,b,s['input'])),s.get('interpolation')) for s in a['samplers'][:1]+a['samplers'][-1:]],[(c['target']['node'],c['target']['path'][:1]) for c in a['channels']])
