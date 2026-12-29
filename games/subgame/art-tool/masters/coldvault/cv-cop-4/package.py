"""Assemble the Blender meshes, reusing the original glTF skeleton and animation accessors byte-for-byte."""
import numpy as np,json,struct,os
def read(file):
    f=open(file,'rb')
    assert f.read(4)==b'glTF';f.seek(12)
    size,t=struct.unpack('<II',f.read(8));g=json.loads(f.read(size));f.read(8)
    return g,f.read()
def go(far):
    from PIL import Image
    g,data=read('refs/cv-moves.glb')
    views=g['bufferViews'];acc=g['accessors'];binary=bytearray()
    g['bufferViews']=[];g['accessors']=[];g['materials']=[];g['images']=[];g['textures']=[];g['samplers']=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)]
    g['asset']=dict(version="2.0",generator="Blender 5.1 / Canyon detective")
    def store(data):
        n=len(data)
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(binary),byteLength=n))
        binary.extend(data);binary.extend(bytes(-n%4))
        return len(g['bufferViews'])-1
    existing={}
    def copy(i):
        if i in existing:return existing[i]
        a=acc[i].copy();v=views[a['bufferView']];b=v.get('byteOffset',0)
        a['bufferView']=store(data[b:b+v['byteLength']])
        g['accessors'].append(a);existing[i]=len(g['accessors'])-1
        return existing[i]
    skin=g['skins'][0];skin['inverseBindMatrices']=copy(skin['inverseBindMatrices'])
    if far:del g['animations']
    else:
        for a in g['animations']:
            for s in a['samplers']:
                for k in ['input','output']:s[k]=copy(s[k])
    def add(arr,kind='f',bounds=False):
        ar=arr.astype(kind)
        assert np.isfinite(ar).all()
        q=dict(bufferView=store(ar.tobytes()),count=len(ar),type='SCALAR' if arr.ndim==1 else 'VEC'+str(arr.shape[1]),componentType={'f':5126,'u1':5121,'u2':5123}[kind])
        if bounds:q.update(min=ar.min(0).tolist(),max=ar.max(0).tolist())
        g['accessors'].append(q);return len(g['accessors'])-1
    mesh=dict(np.load('tmp/'+('far' if far else 'low')+'.npz'))
    bones=json.load(open('tmp/pages.json'))['bones']
    joints=np.array([[g['nodes'][j]['name'] for j in skin['joints']].index(b) for b in bones])
    P=mesh['vert'].copy();P[:,2]-=P[:,2].min()
    P[:,2]*=1780/P[:,2].max()
    def axes(p):return p[:,[0,2,1]]*np.array([1,1,-1])
    pr=[]
    for m in range(1 if far else 2):
        triangles=mesh['tri'];mat=mesh['mat']
        choose=np.ones(len(mat),bool) if far else mat==m
        loops=triangles[choose].ravel()
        uv=mesh['uv'][loops].copy();uv[:,1]=1-uv[:,1]
        if far:
            h=np.repeat(mat[choose],3)==1
            uv[:,1]=np.where(h,.75+.25*uv[:,1],.75*uv[:,1])
        key=np.c_[mesh['ids'][loops],uv]
        _,pick,idx=np.unique(key,axis=0,return_index=True,return_inverse=True)
        i=mesh['ids'][loops[pick]]
        assert mesh['weight'][i].sum(1).min()>.999
        attrs=dict(POSITION=add(axes(P[i])*.001,bounds=True),NORMAL=add(axes(mesh['n'][i])),TEXCOORD_0=add(uv[pick]),JOINTS_0=add(joints[mesh['joints'][i]],'u1'),WEIGHTS_0=add(mesh['weight'][i]))
        pr.append(dict(attributes=attrs,material=m,indices=add(idx.ravel(),'u2')))
        name=['body','head'][m]
        for k,suffix in enumerate(('Base Color','Normal','ORM')):
            path='tmp/%d_%d.jpg'%(m,k)
            if far:
                im=Image.new('RGB',(1024,1024))
                for j,ht in enumerate((768,256)):
                    im.paste(Image.open('tmp/small%d_%d.png'%(j,k)).resize((1024,ht),Image.Resampling.LANCZOS),(0,768*j))
                path='tmp/far%d.jpg'%k;im.save(path,quality=95,subsampling=0)
            g['textures'].append(dict(sampler=0,source=len(g['images'])))
            g['images'].append(dict(name=name+' '+suffix,mimeType='image/jpeg',bufferView=store(open(path,'rb').read())))
        g['materials'].append(dict(name=name,pbrMetallicRoughness=dict(baseColorTexture=dict(index=m*3),metallicRoughnessTexture=dict(index=m*3+2)),occlusionTexture=dict(index=m*3+2,strength=.56),normalTexture=dict(index=m*3+1)))
    g['meshes']=[dict(name='body',primitives=pr)];g['buffers']=[dict(byteLength=len(binary))]
    doc=json.dumps(g,separators=(',',':')).encode();doc+=b' '*(-len(doc)%4)
    with open('out/cv-cop-4'+('-far' if far else '')+'.glb','wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,len(doc)+len(binary)+28,len(doc),b'JSON'));f.write(doc)
        f.write(struct.pack('<I4s',len(binary),b'BIN\0'));f.write(binary)
if __name__=='__main__':go(False);go(True)
