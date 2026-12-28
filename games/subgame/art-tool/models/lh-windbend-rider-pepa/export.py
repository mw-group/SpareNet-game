from build import *
from glb import read,arr,struct,json
def write(file,data,img):
    # Preserve sampled glTF tracks directly. Repack only the chunks used by the skeleton.
    old,b=read('refs/rider-pepa.glb')
    g={k:v for k,v in old.items() if k in ['nodes','scenes','scene','skins','animations']}
    g.update(asset={'version':'2.0','generator':'Windbend | Pepa / Blender 5.1'},accessors=[],bufferViews=[],meshes=[],materials=[],textures=[dict(source=0)])
    blob=bytearray()
    def view(raw):
        idx=len(g['bufferViews'])
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(blob),byteLength=len(raw)))
        blob.extend(raw);blob.extend(b'\0'*(-len(blob)%4))
        return idx
    def acc(a,tp,ct=5126,box=False):
        a=np.ascontiguousarray(a,dtype={5126:'<f4',5123:'<u2',5121:'u1'}[ct])
        out=dict(bufferView=view(a.tobytes()),componentType=ct,type=tp,count=len(a))
        if box:out.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        g['accessors'].append(out)
        return len(g['accessors'])-1
    remap={}
    def oldacc(i):
        if i not in remap:
            remap[i]=acc(arr(old,b,i),old['accessors'][i]['type'],box=old['accessors'][i]['type']=='SCALAR')
        return remap[i]
    skin=g['skins'][0]
    bones=[g['nodes'][k]['name'] for k in skin['joints']]
    skin['inverseBindMatrices']=oldacc(skin['inverseBindMatrices'])
    for a in g['animations']:
        for s in a['samplers']:
            s['input']=oldacc(s['input']);s['output']=oldacc(s['output'])
    g['images']=[dict(bufferView=view(img),name='Pepa',mimeType='image/jpeg')]
    P,T,N,n=data
    def convert(x):return x[:,[0,2,1]]*[1,1,-1]
    for j,(mesh,mat) in enumerate([('frame','solid'),('frame-light','lit_shine')]):
        g['materials'].append(dict(name=mat,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=.78)))
        inds=[];look={};vert=[];uv=[];weights=[];joints=[]
        for k,(tri,tex,st,patch) in enumerate(F):
            if patches[patch]['name'].endswith('Light')!=bool(j):continue
            for vi,p in zip(tri,tex):
                key=(vi,*p.round(5))
                if key not in look:
                    look[key]=len(vert)
                    vert.append(vi);uv.append(p/1024)
                    w=sorted(W[vi].items(),key=lambda t:-t[1])
                    assert len(w)<=4 and abs(sum(W[vi].values())-1)<.00001
                    joints.append([bones.index(t[0]) for t in w]+[0]*(4-len(w)))
                    weights.append([t[1] for t in w]+[0]*(4-len(w)))
                inds.append(look[key])
        at=dict(POSITION=acc(convert(P[vert])/1000,'VEC3',box=True),NORMAL=acc(convert(N[vert]),'VEC3'),TEXCOORD_0=acc(uv,'VEC2'),JOINTS_0=acc(joints,'VEC4',5121),WEIGHTS_0=acc(weights,'VEC4'))
        g['meshes'].append(dict(name=mesh,primitives=[dict(attributes=at,indices=acc(inds,'SCALAR',5123),material=j)]))
    g['buffers']=[dict(byteLength=len(blob))]
    header=json.dumps(g,separators=(',',':')).encode()
    header+=b' '*(-len(header)%4)
    with open(file,'wb') as f:
        f.write(struct.pack('<4s3I4s',b'glTF',2,len(header)+len(blob)+28,len(header), b'JSON')+header+struct.pack('<I4s',len(blob),b'BIN\0')+blob)
