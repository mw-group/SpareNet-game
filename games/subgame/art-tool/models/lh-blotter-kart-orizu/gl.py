import struct,json,numpy as np
def read(path):
    d=open(path,'rb').read()
    n=struct.unpack('<I',d[12:16])[0]
    return json.loads(d[20:n+20]),d[n+28:]
def accessor(g,b,i):
    a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
    dt=np.dtype({5126:'<f4',5121:'u1',5123:'<u2',5125:'<u4',5122:'<i2'}[a['componentType']])
    nc={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
    r=np.ndarray((a['count'],nc),dt,b,v.get('byteOffset',0)+a.get('byteOffset',0),(v.get('byteStride',dt.itemsize*nc),dt.itemsize))
    if a.get('normalized'):r=r/np.iinfo(dt).max
    return r
ref='refs/kart-orizu.glb'
if __name__=='__main__':
    g,b=read(ref)
    p=g['meshes'][0]['primitives'][0]
    a={n:accessor(g,b,i) for n,i in p['attributes'].items()}
    print(p)
    xyz=a['POSITION'][:,[0,2,1]]*[1,-1,1]
    colors=(np.where(a['COLOR_0']<.0031308,a['COLOR_0']*12.92,a['COLOR_0']**(1/2.4)*1.055-.055)*255).round().astype(int)
    for col in sorted(set(map(tuple,colors))):
        ix=(colors==col).all(1)
        x=xyz[ix]
        print('%02x%02x%02x'%col,ix.sum(),x.min(0).round(3),x.max(0).round(3),np.unique(a['JOINTS_0'][ix,0]))
    for an in g['animations']:
        print(an['name'])
        for s,c in zip(an['samplers'],an['channels']):
            t=accessor(g,b,s['input']).ravel()
            v=accessor(g,b,s['output'])
            print(c['target']['node'],t[[0,-1]].round(4),v.min(0).round(3),v.max(0).round(3))

target='out/lh-blotter-kart-orizu.glb'
def write(records,idx,jpg):
    # Copy the source joint transforms, inverse bind matrices, and original
    # sampled animation streams verbatim to avoid any conversion to Euler.
    g,b=read(ref); data=bytearray(); views=[]; acc=[]
    def put(raw):
        i=len(views)
        views.append({'buffer':0,'byteOffset':len(data),'byteLength':len(raw)})
        data.extend(raw);data.extend(b'\0'*(-len(data)%4))
        return i
    def add(a,typ,ct=5126,mm=False):
        entry=dict(bufferView=put(a.tobytes()),type=typ,componentType=ct,count=len(a))
        if mm:
            entry['min']=a.min(axis=0).tolist();entry['max']=a.max(axis=0).tolist()
        acc.append(entry)
        return len(acc)-1
    old={}
    def retain(k):
        if k not in old:
            a=g['accessors'][k]
            old[k]=add(accessor(g,b,k),a['type'],a['componentType'],a['type']=='SCALAR')
        return old[k]
    for sk in g['skins']:sk['inverseBindMatrices']=retain(sk['inverseBindMatrices'])
    for an in g['animations']:
        for sa in an['samplers']:
            for k in ['input','output']:sa[k]=retain(sa[k])
    f=np.asarray(records,'<f4')
    at={}
    for key,arr,typ,ct in [('POSITION',f[:,0:3],'VEC3',5126),('NORMAL',f[:,3:6],'VEC3',5126),('TEXCOORD_0',f[:,6:8],'VEC2',5126),('JOINTS_0',f[:,8:12].astype('u1'),'VEC4',5121),('WEIGHTS_0',f[:,12:16],'VEC4',5126)]:
        at[key]=add(arr,typ,ct,key=='POSITION')
    g['meshes'][0]['primitives']=[dict(attributes=at,indices=add(np.asarray(idx,'<u2'),'SCALAR',5123),material=0)]
    g['materials']=[{'name':'solid','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0,'roughnessFactor':.75}}]
    g['images']=[dict(name='Sakura',mimeType='image/jpeg',bufferView=put(jpg))]
    g['textures']=[dict(source=0)]
    g['buffers']=[dict(byteLength=len(data))];g['accessors']=acc;g['bufferViews']=views
    g['asset']=dict(version='2.0',generator='Blender / Orizu')
    header=json.dumps(g,separators=(',',':')).encode()
    header+=b' '*(-len(header)%4)
    with open(target,'wb') as out:
        out.write(struct.pack('<4sIII4s',b'glTF',2,28+len(header)+len(data),len(header),b'JSON'))
        out.write(header);out.write(struct.pack('<I4s',len(data),b'BIN\0'));out.write(data)
