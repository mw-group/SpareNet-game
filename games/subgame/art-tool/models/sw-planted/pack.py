"""glTF container helpers, shared by the publisher and the independent proof reader."""
import json,struct,numpy as np
def read(path):
    with open(path,'rb') as fp:
        magic,v,size,n,t=struct.unpack('<4sIII4s',fp.read(20))
        assert magic==b'glTF' and v==2
        g=json.loads(fp.read(n));size,t=struct.unpack('<I4s',fp.read(8))
        return g,bytearray(fp.read(size))
def save(g,b,path):
    g['buffers'][0]['byteLength']=len(b)
    s=json.dumps(g,separators=(',',':')).encode()
    s+=b' '*(-len(s)%4);b.extend(b'\0'*(-len(b)%4))
    with open(path,'wb') as fp:
        fp.write(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(b),len(s),b'JSON')+s+struct.pack('<I4s',len(b),b'BIN\0')+b)
def add(g,b,x,kind):
    a=np.asarray(x,dtype='<f4')
    b.extend(b'\0'*(-len(b)%4))
    g['bufferViews'].append(dict(buffer=0,byteOffset=len(b),byteLength=a.nbytes))
    b.extend(a.tobytes())
    desc=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(a),componentType=5126)
    if kind=='SCALAR':desc.update(min=[float(a.min())],max=[float(a.max())])
    g['accessors'].append(desc)
    return len(g['accessors'])-1
