import numpy as np, json,struct,sys
def read(path):
 b=open(path,'rb').read()
 n=struct.unpack_from('<I',b,12)[0]; j=json.loads(b[20:20+n])
 return j,b[n+28:]
def acc(j,b,i):
 a=j['accessors'][i];v=j['bufferViews'][a['bufferView']]
 t={5121:'B',5123:'H',5125:'I',5126:'f'}[a['componentType']]
 d={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
 return np.ndarray((a['count'],d),t,b,v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',np.dtype(t).itemsize*d),np.dtype(t).itemsize))
if __name__=='__main__':
 j,b=read('refs/rider-goro.glb')
 for off in (0,5):
    p,c,g,w,f=[acc(j,b,i) for i in range(off,off+5)]
    p=p[:,[0,2,1]]*[1,-1,1]
    c=np.uint8(255*(c/65535)**(1/2.2))
    idx={}
    names=[j['nodes'][a]['name'] for a in j['skins'][0]['joints']]
    pix={}
    for tri in f.reshape((-1,3)):
        l=[pix.setdefault(tuple(p[t]),set([tuple(p[t])])) for t in tri]
        z=set.union(*l)
        for t in z:pix[t]=z
    for i,(v,a,h,k) in enumerate(zip(p,c,g,w)):
        idx.setdefault((names[h[k.argmax()]],min(pix[tuple(v)])),[]).append(i)
    np.set_printoptions(precision=3,suppress=True)
    for (name,col),ii in sorted(idx.items()):
        v=p[ii]
        if v[:,0].max()<0: continue
        print(name,bytes(np.uint8(c[ii].mean(0))).hex(),len(ii),v.min(0),v.max(0))
