from pathlib import Path
import numpy as np
import bpy,struct,json,hashlib
def export(m,s):
    ref=m.refs[s.key][0];name=ref['nodes'][0]['name'];mat=ref['materials'][0]['name']
    me=s.me
    p=np.array([v.co[:] for v in me.vertices]);n=np.array([v.normal[:] for v in me.vertices])
    ids=np.array([lp.vertex_index for lp in me.loops])
    uv=np.array([d.uv[:] for d in me.uv_layers[0].data])*[1,-1]+[0,1]
    v,idx=np.unique(np.c_[ids,uv],axis=0,return_inverse=True)
    sel=v[:,0].astype('i')
    img=Path('galley.jpg').read_bytes()
    b=bytearray();acc=[];views=[]
    def add(data):
        while len(b)%4:b.append(0)
        views.append(dict(buffer=0,byteOffset=len(b),byteLength=len(data)));b.extend(data)
    # Explicit packing keeps a byte-identical image, object names and a single sampler.
    for x,kind,dtype,code in [(p[sel][:,[0,2,1]]*[1,1,-1],'VEC3','<f4',5126),(n[sel][:,[0,2,1]]*[1,1,-1],'VEC3','<f4',5126),(v[:,1:],'VEC2','<f4',5126),(idx.ravel(),'SCALAR','<u2',5123)]:
        data=x.astype(dtype)
        acc.append(dict(bufferView=len(views),componentType=code,count=len(data),type=kind))
        if len(views)==0:acc[0].update(min=data.min(0).tolist(),max=data.max(0).tolist())
        add(data.tobytes())
    add(img)
    g=dict(asset=dict(version='2.0',generator='Galley / Blender 5.1'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(name=name,mesh=0)],meshes=[dict(name=name,primitives=[dict(attributes=dict(POSITION=0,NORMAL=1,TEXCOORD_0=2),material=0,indices=3)])],accessors=acc,bufferViews=views,buffers=[dict(byteLength=len(b))],textures=[dict(source=0)],images=[dict(name='Galley',mimeType='image/jpeg',bufferView=4)],materials=[dict(name=mat,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=.75))])
    j=json.dumps(g,separators=(',',':')).encode()
    j+=b' '*(-len(j)%4);b+=b'\0'*(-len(b)%4)
    Path('out',s.key+'.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(b)+len(j)+28,len(j),b'JSON')+j+struct.pack('<I4s',len(b),b'BIN\0')+b)
def deliver(m,shapes):
    for s in shapes:export(m,s)
    data={k:m.readglb('out/'+k+'.glb') for k in m.order}
    from audit import check
    check(m,data)
    m.preview(data,[(20,37),(-153,28)],'draft.png',sz=510,cw=392,ch=222,samples=5,img='galley.jpg')
    if "draft" in m.args:return
    from layout import sheet
    sheet(m,data)
