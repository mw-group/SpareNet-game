"""Keep sampler arrays, skeleton and bind matrices bit-for-bit from the imported asset."""
import os,struct,json,copy
from inspect_glb import read_glb
from form import *
lit={'ruby','screen','lamp'}
def build_glb(source,out,tris,ns,uv,image):
    j,attr,src=read_glb(source)
    views=[];acc=[];buf=bytearray()
    def view(data):
        while len(buf)%4:buf.append(0)
        views.append(dict(buffer=0,byteOffset=len(buf),byteLength=len(data)))
        buf.extend(data)
        return len(views)-1
    remap={}
    def preserve(i):
        if i not in remap:
            a=copy.deepcopy(j['accessors'][i])
            v=j['bufferViews'][a['bufferView']]
            x=v.get('byteOffset',0)
            a['bufferView']=view(src[x:x+v['byteLength']])
            remap[i]=len(acc);acc.append(a)
        return remap[i]
    def data(ar,t,dt='f',bounds=False):
        q=np.array(ar,dtype=dt)
        a=dict(type=t,count=len(ar),componentType={'f':5126,'H':5123,'B':5121}[dt],bufferView=view(q.tobytes()))
        if bounds:a.update(min=q.min(0).tolist(),max=q.max(0).tolist())
        acc.append(a);return len(acc)-1
    skin=j['skins'][0]
    names=[j['nodes'][i]['name'] for i in skin['joints']]
    skin['inverseBindMatrices']=preserve(skin['inverseBindMatrices'])
    for a in j['animations']:
        for s in a['samplers']:
            times=attr(s['input'])
            for k in ['input','output']:s[k]=preserve(s[k])
            acc[s['input']].update(min=[float(times.min())],max=[float(times.max())])
    for index,me in enumerate(j['meshes']):
        split={};v=[];n=[];u=[];weights=[];joints=[];idx=[]
        for i,(ch,m,ix,tex) in enumerate(tris):
            if (m in lit)!=index:continue
            for k,(s,t) in zip(ix,uv[i]):
                key=k,round(s,8),round(t,8)
                if key not in split:
                    split[key]=len(v)
                    v.append(V[k][[0,2,1]]*[.001,.001,-.001])
                    n.append(ns[k][[0,2,1]]*[1,1,-1])
                    u.append((s,1-t))
                    ws=sorted([(w,names.index(b)) for b,w in W[k].items() if w>1e-7],reverse=True)
                    assert len(ws)<=4 and abs(sum(x[0] for x in ws)-1)<1e-6
                    ws+=[(0,0)]*(4-len(ws))
                    weights.append([x[0] for x in ws]);joints.append([x[1] for x in ws])
                idx.append(split[key])
        at=dict(POSITION=data(v,'VEC3',bounds=True),NORMAL=data(n,'VEC3'),TEXCOORD_0=data(u,'VEC2'),JOINTS_0=data(joints,'VEC4','B'),WEIGHTS_0=data(weights,'VEC4'))
        me['primitives']=[dict(attributes=at,material=index,indices=data(idx,'SCALAR','H'))]
    j['materials']=[dict(name=name,pbrMetallicRoughness=dict(baseColorTexture={'index':0},metallicFactor=0,roughnessFactor=1)) for name in ['solid','lit_shine']]
    j['images']=[dict(name='Blotter',bufferView=view(open(image,'rb').read()),mimeType='image/jpeg')]
    j['textures']=[dict(source=0)]
    j['accessors']=acc;j['bufferViews']=views
    j['buffers']=[dict(byteLength=len(buf))]
    while len(buf)%4:buf.append(0)
    a=json.dumps(j,separators=(',',':')).encode()
    a+=b' '*(-len(a)%4)
    b=struct.pack('<4sIII4s',b'glTF',2,len(buf)+len(a)+28,len(a),b'JSON')+a+struct.pack('<I4s',len(buf),b'BIN\0')+bytes(buf)
    open(out,'wb').write(b)
