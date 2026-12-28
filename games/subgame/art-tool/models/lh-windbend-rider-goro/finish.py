import bpy,os,sys,struct,json,time
from mathutils.bvhtree import BVHTree
from form import *
from inspectref import read,acc
import paint
target='out/lh-windbend-rider-goro.glb'
reference='refs/rider-goro.glb'
def pack():
    # Maximal free rectangles, rotated for efficient packing.
    def attempt(scale):
        free=[(0,0,1024,1024)]
        loc={}
        for k,(name,w,h) in sorted(charts.items(),key=lambda p:-max(p[1][1:])):
            w,h=[max(8,round(v*scale)) for v in (w,h)]
            opts=[]
            for x,y,r,b in free:
                for p,q,rot in [(w+10,h+10,0),(h+10,w+10,1)]:
                    a,c=r-x-p,b-y-q
                    if min(a,c)>=0:opts.append((min(a,c),max(a,c),y,x,p,q,rot))
            if not opts:return
            _,_,y,x,w,h,rot=min(opts)
            loc[k]=(x+5,y+5,w-10,h-10,rot)
            rest=[];X=x+w;Y=y+h
            for a,b,c,d in free:
                if x>=c or y>=d or X<=a or Y<=b:rest.append((a,b,c,d));continue
                if x>a:rest.append((a,b,x,d))
                if y>b:rest.append((a,b,c,y))
                if X<c:rest.append((X,b,c,d))
                if Y<d:rest.append((a,Y,c,d))
            free=[]
            for i,(a,b,c,d) in enumerate(rest):
                if c-a<16 or d-b<16:continue
                if any(e<=a and f<=b and g>=c and z>=d and j!=i for j,(e,f,g,z) in enumerate(rest)):continue
                free.append((a,b,c,d))
        return loc
    for fac in np.arange(1.28,.7,-.005):
        m=attempt(fac)
        if m:
            print('scale',fac);break
    uvs=A([u for t,f,u in F])
    ids=A([t for t,f,u in F])
    coords=uvs.copy()
    for k,(x,y,w,h,rot) in m.items():
        mask=ids==k
        uv=uvs[mask]
        if charts[k][0]=='body':
            uv=uv.copy()
            uv[:,:,0]=np.interp(uv[:,:,0],range(13),[0,.45,1.15,2.67,4.26,5.16,6,6.84,7.74,9.33,10.85,11.55,12])
        low=uv.min((0,1));uu=(uv-low)/(uv.max((0,1))-low)
        if rot:uu=uu[:,:,::-1]
        coords[mask]=[x,y]+uu*[w,h]
    return coords

def analyze():
    points=A(V)
    ind=A([f for t,f,u in F]);P=points[ind]
    N=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])
    lens=np.linalg.norm(N,axis=1)
    print('minimum area',lens.min()*.5)
    n=N/lens[:,None]
    nv=np.zeros_like(points)
    for idx in range(3):
        a=P[:,idx-2]-P[:,idx];b=P[:,idx-1]-P[:,idx]
        angle=np.arctan2(lens,np.sum(a*b,axis=1))
        np.add.at(nv,ind[:,idx],n*angle[:,None])
    nv/=np.maximum(np.linalg.norm(nv,axis=1)[:,None],.0000001)
    tree=BVHTree.FromPolygons(V,ind,all_triangles=True)
    shells={i:k for k,x in enumerate(shell) for i in x}
    selfx=[(i,j) for i,j in tree.overlap(tree) if i<j and shells[i]==shells[j] and not set(ind[i])&set(ind[j])]
    print('self x',len(selfx),[(i,j,charts[F[i][0]][0]) for i,j in selfx[:30]])
    # Smooth AO at corners plus shorter range occlusion under beveled edges.
    def dirs(n):
        z=(np.arange(n)+.5)*2/n-1;r=np.sqrt(1-z*z);a=np.arange(n)*2.39996323
        return np.stack([r*np.sin(a),r*np.cos(a),z],axis=-1)
    if 'test' in sys.argv:return n,nv
    dirs1=dirs(112)
    occ=np.zeros(len(points))
    for i,(p,d) in enumerate(zip(points,nv)):
        v=dirs1@d
        for direction,l in zip(dirs1[v>0],v[v>0]):
            _,nn,idx,dist=tree.ray_cast(p+.002*d,direction,.38)
            if idx!=None:
                f=.64 if direction[2]<-.3 else 1.
                occ[i]+=l*f*(1-dist/.38)**1.6/28
    ns=nv[ind]
    # sharpen the shading of the machined parts, smooth adjacent panels
    hard=A([.52 if charts[t][0] in ('brim','fairrim','cowl','body','swing','guard','mirror','plate','stem','rod') else (.78 if charts[t][0].endswith(('A','B')) else 0) for t,f,u in F])
    ns=(1-hard[:,None,None])*ns+hard[:,None,None]*n[:,None,:]
    ns/=np.linalg.norm(ns,axis=2,keepdims=True)
    return ns,occ[ind]
def texel(coords,ns,occ):
    concept=bpy.data.images.load(os.path.abspath('concept.png'));concept.colorspace_settings.name='Non-Color'
    pic=np.empty(concept.size[0]*concept.size[1]*4,dtype=np.float32)
    concept.pixels.foreach_get(pic)
    paint.source=pic.reshape(concept.size[1],concept.size[0],4)[::-1,:,:3]*255
    # rasterise each island in its local coordinates. 4x coverage, then gutter extension.
    ss=2
    uv=coords*ss
    canvas=np.zeros((1024*ss,1024*ss,3),dtype=np.float32)
    mask=np.zeros(canvas.shape[:2],dtype=bool)
    for k,(name,w,h) in charts.items():
        vals=[];ys=[];xs=[]
        for i,(t,f,tu) in enumerate(F):
            if k!=t:continue
            tr=uv[i]
            a,b=np.floor(tr.min(0)).astype(int); c,d=np.ceil(tr.max(0)).astype(int)
            y,x=np.mgrid[b:d,a:c]
            xy=np.stack([x.ravel()+.5,y.ravel()+.5],axis=-1)
            bc=(xy-tr[0])@np.linalg.inv(tr[1:]-tr[0])
            bc=np.column_stack((1-bc.sum(1),bc))
            ok=np.min(bc,axis=1)>=-1.e-6
            if ok.any():
                vals.append(bc[ok]@np.column_stack((tu,A([V[j] for j in f]),ns[i],occ[i])))
                ys.append(y.ravel()[ok]);xs.append(x.ravel()[ok])
        if vals:
            val=np.vstack(vals);ys=np.concatenate(ys);xs=np.concatenate(xs)
            col=paint.color(name,*val.T)
            canvas[ys,xs]=col;mask[ys,xs]=True
    print('coverage',mask.mean())
    for _ in range(11):
        edge=~mask & (np.roll(mask,1,0)|np.roll(mask,-1,0)|np.roll(mask,1,1)|np.roll(mask,-1,1))
        for dy,dx in [(0,1),(0,-1),(1,0),(-1,0)]:
            y,x=np.nonzero(edge & np.roll(mask,(dy,dx),(0,1)))
            canvas[y,x]=canvas[(y-dy)%len(mask),(x-dx)%len(mask)]
        mask|=edge
    canvas=canvas.reshape(1024,ss,1024,ss,3).mean((1,3))
    texture=bpy.data.images.new('Goro',width=1024,height=1024,alpha=False)
    texture.colorspace_settings.name='Non-Color'
    pix=np.ones((1024,1024,4),np.float32);pix[:,:,:3]=np.clip(canvas[::-1]/255,0,1)
    texture.pixels.foreach_set(pix.ravel())
    texture.file_format='JPEG'
    texture.filepath_raw=os.path.abspath('tmp/Goro.jpg')
    sc=bpy.context.scene
    sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=100
    sc.view_settings.view_transform='Raw'
    texture.save_render(texture.filepath_raw,scene=sc)
    sc.render.image_settings.file_format='PNG'
    sc.view_settings.view_transform='Standard'
    im=bpy.data.images.load(texture.filepath_raw,check_existing=False)
    im.colorspace_settings.name='sRGB'
    return im
def bind(arm,sc,img,uv,ns):
    objs=[]
    import surfaces
    buried=surfaces.prune() | surfaces.concealed(arm,sc)
    for q,(name,matname) in enumerate([('frame','solid'),('frame-light','lit_shine')]):
        faces=[i for i,(t,f,u) in enumerate(F) if i not in buried and (charts[t][0] in ('brake','lamp'))==bool(q)]
        use=sorted(set(j for i in faces for j in F[i][1]))
        lookup={v:i for i,v in enumerate(use)}
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata([V[i] for i in use],[],[[lookup[v] for v in F[i][1]] for i in faces])
        mesh.update()
        o=bpy.data.objects.new(name,mesh);sc.collection.objects.link(o)
        for b in arm.data.bones:
            vg=o.vertex_groups.new(name=b.name)
            for i in use:
                if W[i].get(b.name,0)>0:vg.add([lookup[i]],W[i][b.name],'REPLACE')
        o.parent=arm;mod=o.modifiers.new('rider','ARMATURE');mod.object=arm
        m=bpy.data.materials.new(matname);m.use_nodes=True
        node=m.node_tree.nodes.new('ShaderNodeTexImage');node.image=img
        m.node_tree.links.new(node.outputs[0],m.node_tree.nodes.get('Principled BSDF').inputs[0])
        m.node_tree.nodes.active=node
        mesh.materials.append(m)
        layer=mesh.uv_layers.new(name='UVMap')
        layer.data.foreach_set('uv',(uv[faces].reshape(-1,2)*[1,-1]+[0,1]).astype('f').ravel())
        for p in mesh.polygons:p.use_smooth=True
        mesh.normals_split_custom_set(ns[faces].reshape(-1,3))
        objs.append(o)
    return objs
def export(arm,objs):
    # Keep original bind matrices, node transforms and sampled action payloads verbatim.
    j,b=read(reference)
    data=bytearray();old=j['accessors'];ovs=j['bufferViews'];acs=j['accessors']=[];views=j['bufferViews']=[]
    def append(raw,**opts):
        data.extend(bytes((-len(data))%4))
        views.append(dict(buffer=0,byteOffset=len(data),byteLength=len(raw),**opts))
        data.extend(raw);return len(views)-1
    for a in old[10:]:
        v=ovs[a['bufferView']];off=v.get('byteOffset',0)
        a['bufferView']=append(b[off:off+v['byteLength']])
        acs.append(a)
    j['skins'][0]['inverseBindMatrices']-=10
    for a in j['animations']:
        for s in a['samplers']:
            s['input']-=10;s['output']-=10
            keys=acs[s['input']]
            view=views[keys['bufferView']]
            times=np.frombuffer(data,dtype='<f4',count=keys['count'],offset=view['byteOffset']+keys.get('byteOffset',0))
            keys.update(min=[float(times.min())],max=[float(times.max())])
            del times
    def buf(ar,t=5126,index=False):
        a=A(ar,{5126:'<f4',5123:'<u2',5121:'u1'}[t])
        item=dict(count=len(a),componentType=t,bufferView=append(a.tobytes(),target=34963 if index else 34962),type='SCALAR' if index else 'VEC'+str(a.shape[1]))
        if not index and a.shape[1]==3:
            item.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        acs.append(item);return len(acs)-1
    bones=[j['nodes'][i]['name'] for i in j['skins'][0]['joints']]
    def xyz(v):return (v[0],v[2],-v[1])
    for mi,o in enumerate(objs):
        me=o.data;uv=me.uv_layers.active.data
        ids={};p=[];norm=[];tex=[];joints=[];weights=[];inx=[]
        for l,cn in zip(me.loops,me.corner_normals):
            v=me.vertices[l.vertex_index];u,vv=uv[l.index].uv
            normal=xyz(cn.vector)
            key=(v.index,u,vv,*[round(x,4) for x in normal])
            if key not in ids:
                ids[key]=len(ids);p.append(xyz(v.co));norm.append(normal);tex.append([u,1-vv])
                g=sorted([(el.weight,bones.index(o.vertex_groups[el.group].name)) for el in v.groups],reverse=True)
                assert 0<len(g)<=4 and abs(sum(x for x,k in g)-1)<.00001
                g+=[(0.,0)]*(4-len(g));joints.append([a for w,a in g]);weights.append([w for w,a in g])
            inx.append(ids[key])
        j['meshes'][mi]['primitives']=[dict(attributes=dict(POSITION=buf(p),NORMAL=buf(norm),TEXCOORD_0=buf(tex),JOINTS_0=buf(joints,5121),WEIGHTS_0=buf(weights)),indices=buf(inx,5123,True),material=mi)]
        print(o.name,len(p),len(inx)//3)
    j['materials']=[dict(name=n,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0.,roughnessFactor=.75)) for n in ('solid','lit_shine')]
    j['images']=[dict(name='Goro',mimeType='image/jpeg',bufferView=append(open('tmp/Goro.jpg','rb').read()))]
    j['textures']=[dict(source=0)];data.extend(bytes(-len(data)%4));j['buffers']=[dict(byteLength=len(data))]
    j['asset']=dict(version='2.0',generator='Blender 5.1 / Windbend')
    js=json.dumps(j,separators=(',',':')).encode();js+=b' '*(-len(js)%4)
    open(target,'wb').write(struct.pack('<4sIII4s',b'glTF',2,len(data)+len(js)+28,len(js),b'JSON')+js+struct.pack('<I4s',len(data),b'BIN\0')+data)
def run(arm,sc,turn,setupcam,render):
    ns,occ=analyze()
    if 'test' in sys.argv:return
    coords=pack()
    image=texel(coords,ns,occ)
    objs=bind(arm,sc,image,coords/1024,ns)
    export(arm,objs)
    if 'study' in sys.argv:
        import motion
        motion.study(sc,arm,objs,setupcam,render)
    else:turn(objs)
