# The Blender meshes share texels including across files. Write the single exact
# JPEG byte stream verbatim, split corners only on UV or normal discontinuities.
def save_model(name,me,jpg):
    data=bytearray()
    views=[];acc=[];nodes=[];meshes=[];mats=[]
    def view(payload,kind=None):
        while len(data)%4:data.append(0)
        v=dict(buffer=0,byteOffset=len(data),byteLength=len(payload))
        if kind:v['target']=kind
        views.append(v);data.extend(payload)
        return len(views)-1
    def pack(a,k):
        idx=k=='SCALAR'
        a=np.asarray(a,dtype='<u2' if idx else '<f4')
        ac=dict(bufferView=view(a.tobytes(),34963 if idx else 34962),componentType=5123 if idx else 5126,
                count=len(a),type=k)
        if not idx:
            ac['min']=a.min(0).tolist();ac['max']=a.max(0).tolist()
        acc.append(ac)
        return len(acc)-1
    def rot(co):return co.x,co.z,-co.y
    for slot,label,matname in [(0,'hard','set'),(1,'hard-light','lit_shine')]:
        P=[];N=[];U=[];I=[];table={}
        for f in me.polygons:
            if f.material_index!=slot:continue
            for j in f.loop_indices:
                l=me.loops[j]
                p=rot(me.vertices[l.vertex_index].co)
                norm=rot(me.corner_normals[j].vector)
                u,v=me.uv_layers[0].data[j].uv
                t=(u,1.-v)
                key=(p,norm,t)
                if key not in table:
                    table[key]=len(P)
                    P.append(p);N.append(norm);U.append(t)
                I.append(table[key])
        if not I:continue
        attrs=dict(POSITION=pack(P,'VEC3'),NORMAL=pack(N,'VEC3'),TEXCOORD_0=pack(U,'VEC2'))
        prim=dict(attributes=attrs,indices=pack(I,'SCALAR'),material=slot)
        nodes.append(dict(mesh=len(meshes),name=label))
        meshes.append(dict(name=label,primitives=[prim]))
        mats.append(dict(name=matname,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0.),extensions={'KHR_materials_unlit':{}}))
    images=[dict(bufferView=view(jpg),name='Valley',mimeType='image/jpeg')]
    d=dict(asset=dict(version='2.0',generator='Valley Post | Blender 5.1'),extensionsUsed=['KHR_materials_unlit'],
           scene=0,scenes=[dict(nodes=list(range(len(nodes))))],nodes=nodes,meshes=meshes,
           materials=mats,images=images,textures=[dict(source=0)],buffers=[dict(byteLength=len(data))],bufferViews=views,accessors=acc)
    while len(data)%4:data.append(0)
    hdr=json.dumps(d,separators=(',',':')).encode()
    hdr+=b' '*(-len(hdr)%4)
    with open('out/'+name+'.glb','wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(data)+len(hdr),len(hdr),b'JSON'))
        f.write(hdr);f.write(struct.pack('<I4s',len(data),b'BIN\0'));f.write(data)
def density():
    for n,(P,T) in soup.items():
        if '-far' in n:continue
        e,f=(P[:,1:]-P[:,:1]).transpose(1,0,2)
        g,h=(T[:,1:]-T[:,:1]).transpose(1,0,2)
        area=np.linalg.norm(np.cross(e,f),axis=1)
        px=np.sqrt(abs(g[:,0]*h[:,1]-g[:,1]*h[:,0])/np.maximum(1e-8,area))
        bad=(px<69.99)&(P[:,:,2].max(1)>0)
        unit=Counter()
        for i in np.where(bad)[0]:
            a,b=T[i].mean(0)
            k=next((key for key,(x,y,w,t) in TILES.items() if x-.01<a<x+w+.01 and y-.01<b<y+t+.01),'?')
            unit[k]+=round(area[i]*.5,2)
        log('UV',n,'under 70',sum(bad),'min',round(min(px),1),{k:round(t,1) for k,t in unit.items()})
density()
with open('tmp/art.jpg','rb') as f:jpeg=f.read()
for label,mesh in models.items():
    save_model(label,mesh,jpeg)
