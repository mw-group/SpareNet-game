import os,sys,json,struct
import numpy as np
sys.path.insert(0,os.path.abspath('refs'))
from moves import *
def read(path):
    raw=open(path,'rb').read()
    size=struct.unpack_from('<I',raw,12)[0]
    return json.loads(raw[20:20+size]),bytearray(raw[28+size:])
def pack(g,buf,path):
    g['buffers'][0]['byteLength']=len(buf)
    j=json.dumps(g,separators=(',',':')).encode()
    j+=b' '*(-len(j)%4)
    buf+=b'\0'*(-len(buf)%4)
    with open(path,'wb') as fp:
        fp.write(struct.pack('<4sIII4s',b'glTF',2,len(j)+len(buf)+28,len(j),b'JSON'))
        fp.write(j+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
def arr(i,g,buf):
    a=g['accessors'][i];b=g['bufferViews'][a['bufferView']]
    dtype=np.dtype({5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']])
    return np.frombuffer(buf,dtype,offset=b['byteOffset'],count=b['byteLength']//dtype.itemsize).reshape(a['count'],-1)
G,B=read('refs/sw-leadback.glb')
gl2b=rx(90)
jointnames=[G['nodes'][i]['name'] for i in G['skins'][0]['joints']]
def getdata():
    data=[]
    for m in G['meshes']:
        p=m['primitives'][0]
        pos,uv,j,w=[arr(p['attributes'][k],G,B) for k in ['POSITION','TEXCOORD_0','JOINTS_0','WEIGHTS_0']]
        data.append((pos@gl2b.T,uv*[1,-1]+[0,1],j,w,arr(p['indices'],G,B).reshape(-1,3)))
    return tuple(np.vstack(x) for x in [*list(zip(*data))[:-1],(data[0][-1],data[1][-1]+len(data[0][0]))])
verts,uv,j,w,tris=getdata()
ids=np.array([list(bones).index(n) for n in jointnames])[j]
names=np.array(list(bones))
group=names[ids[np.arange(len(ids)),w.argmax(1)]]
N=len(verts)
hom=np.column_stack([verts,np.ones(N)])
# Dense weighted homogeneous rest points speed up many-frame contact tests.
weighted=np.zeros((N,len(bones),4))
for i in range(4):weighted[np.arange(N),ids[:,i]]+=hom*w[:,i,None]
W=weighted.reshape(N,-1)
def skin(f):
    return W@f.palette().transpose(0,2,1).reshape(-1,3)
def stats():
    for n in names:
        pts=verts[group==n]
        if len(pts):print(n,len(pts),pts.min(0).round(3),pts.max(0).round(3))
    for n,f in [('idle',idle(0))]+[(n,study(n)) for n in ['bow','knee','belly','back','raise']]:
        p=skin(f)
        print(n,p.min(0).round(3),p.max(0).round(3),[(a,round(float(p[group==a,2].min()),3)) for a in names if np.any(group==a) and p[group==a,2].min()<.14])
if __name__=='__main__':stats()
