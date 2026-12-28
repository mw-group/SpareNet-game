# Plan the atlas by visual importance. Rectangles are separated by a minimum
# ten-texel gutter. Channels are painted directly to colour, in sRGB space.
atlas={
 'face':(7,7,552,296),'nape':(570,7,447,172),'brow':(570,190,447,87),
 'chin':(570,287,447,18),
 'carapace':(7,316,335,324),'vest':(353,316,374,279),
 'armR':(738,316,134,218),'armL':(883,316,134,218),
 'pombase':(353,606,206,18),'tail':(738,545,92,95),
 'thumbL':(840,545,82,64),'thumbR':(933,545,82,64),
 'cap':(7,651,433,175),'binding':(451,651,566,89),'scarf':(451,751,566,75),
 'bootL':(7,837,180,118),'bootR':(198,837,180,118),
 'soleL':(389,837,60,91),'soleR':(460,837,60,91),
 'pom':(531,837,119,80),'curl':(662,837,128,128),'tie':(801,837,106,118),
 'knot':(918,837,99,99),'knotface':(923,947,70,70)}
for j in range(6):atlas['digit'+'LR'[j//3]+str(j%3)]=(7+68*j,966,57,51)
uvs=mesh.uv_layers.new(name='Paint')
uvraw={key:np.array([p for i,part in enumerate(parts) if part==key for p in U[i]]) for key in atlas}
bounds={key:(arr.min(axis=0),arr.ptp(axis=0) if hasattr(arr,'ptp') else np.ptp(arr,axis=0)) for key,arr in uvraw.items()}
for i,p in enumerate(mesh.polygons):
    key=parts[i]
    x0,y0,w,h=atlas[key];lo,d=bounds[key]
    local=dict(zip(F[i],U[i]))
    for j,k in zip(p.loop_indices,p.vertices):
        u,t=(np.array(local[k])-lo)/d
        uvs.data[j].uv=((x0+u*w)/1024,(y0+t*h)/1024)
mesh.update()
# Bake a soft, warm occlusion pass with a cosine weighted hemisphere.
def shade_samples():
    tree=BVHTree.FromPolygons(V,F)
    samples=[]
    for i in range(112):
        a=i*2.399963; r=sqrt((i+.5)/112)
        samples.append(Vector((cos(a)*r,sin(a)*r,sqrt(1-r*r))))
    ao=[]
    for i,p in enumerate(V):
        n=mesh.vertices[i].normal.normalized()
        rot=n.to_track_quat('Z','Y')
        accum=0
        for ray in samples:
            hit=tree.ray_cast(p+n*1.2,rot@ray,167)
            if hit[0]!=None:accum+=(1-hit[3]/167)**1.65
        ao.append(accum/len(samples))
    return ao
cavity=shade_samples()
# pass surface samples to the painter
mesh.calc_loop_triangles()
coords=np.zeros((1024,1024,9),np.float32)
idx=np.full((1024,1024),-1,np.int32)
palette=list(atlas)
bad=Counter()
inv=defaultdict(Counter)
for tri in mesh.loop_triangles:
    part=parts[tri.polygon_index]
    a=np.array([uvs.data[j].uv[:] for j in tri.loops])*1024
    x,y=np.floor(a.min(axis=0)).astype(int)
    X,Y=np.ceil(a.max(axis=0)).astype(int)
    d=a[1:]-a[0]
    det=np.linalg.det(d)
    inv[part][np.sign(det)]+=1
    if det<=0 and part=='face':print('flip',tri.polygon_index,[tuple(round(f) for f in V[k]) for k in tri.vertices])
    if abs(det)<1.e-6:continue
    iy,ix=np.mgrid[y:Y,x:X]
    bc=np.stack([ix+.5-a[0,0],iy+.5-a[0,1]],axis=-1)@np.linalg.inv(d)
    bary=np.concatenate([1-bc.sum(axis=-1,keepdims=True),bc],axis=-1)
    ok=bary.min(axis=-1)>-1.e-7
    iy,ix=iy[ok],ix[ok]
    faceidx=tri.polygon_index
    pts=np.array([(cavity[k],*V[k],*mesh.vertices[k].normal,*U[faceidx][F[faceidx].index(k)]) for k in tri.vertices])
    coords[iy,ix]=bary[ok]@pts
    idx[iy,ix]=palette.index(part)
print('UV triangles facing different ways',[(k,v) for k,v in inv.items() if len(v)>1], 'coverage',np.mean(idx>=0))
def loadim(path):
    img=bpy.data.images.load(os.path.abspath(path));w,h=img.size
    data=np.empty(w*h*4,np.float32);img.pixels.foreach_get(data)
    return data.reshape(h,w,4)[::-1,:,:3]*255
def saveim(path,data,fmt='PNG',quality=97):
    img=bpy.data.images.new(path,data.shape[1],data.shape[0],alpha=False,float_buffer=False)
    p=np.ones(data.shape[:2]+(4,),np.float32);p[:,:,:3]=np.maximum(0,np.minimum(data/255,1))
    img.pixels.foreach_set(p.ravel());img.update()
    sc.render.image_settings.file_format=fmt;sc.render.image_settings.quality=quality
    sc.render.image_settings.color_mode='RGB'
    sc.view_settings.view_transform='Standard'
    img.save_render(filepath=os.path.abspath(path),scene=sc)
    bpy.data.images.remove(img)
source=loadim('concept.png')
def sample(x,y):
    # Bicubic projection of the newly painted model sheet
    def coeff(u):
        f=u-np.floor(u);ff=f*f;fff=f*ff
        return [-.5*f+ff-.5*fff,1-2.5*ff+1.5*fff,.5*f+2*ff-1.5*fff,-.5*ff+.5*fff]
    result=0
    for j,q in enumerate(coeff(y)):
        for i,p in enumerate(coeff(x)):
            result=result+source[y.astype(int)+j-1,x.astype(int)+i-1]*(p*q)[:,None]
    return result
def s(a,b,x):
    C=np.clip((x-a)/(b-a),0,1)
    return C*C*(3-2*C)
def blend(c,d,f):return c+(np.asarray(d)-c)*f[:,None]
def tint(base,k):return np.array(base)*k[:,None]
def G(q):return np.exp(-q*q)
def band(x,w,h):return s(w+h,w-h,np.abs(x))
def rgb(r,g,b):return np.stack([r,g,b],axis=-1)
exec(open('colors.py').read())
texture=np.zeros((1024,1024,3),np.float32)
for i,key in enumerate(palette):
    mask=idx==i
    ao=coords[mask,0]
    c=paint(key,*coords[mask,1:].T)
    falloff=.63 if key=='face' else 1
    texture[mask]=c*np.exp(-ao[:,None]*np.array([.91,1.14,.94])[None,:]*falloff)
# pad each chart by iterated dilation to prevent mip bleed
mask=idx>=0
for _ in range(23):
    grow=mask.copy()
    for ax in [0,1]:
        for d in [1,-1]:
            fill=np.roll(mask,d,axis=ax)&~grow
            texture[fill]=np.roll(texture,d,axis=ax)[fill];grow|=fill
    mask=grow
texture[~mask]=[138,158,57]
saveim('tmp/galley.jpg',texture,'JPEG',97)
img=bpy.data.images.load(os.path.abspath('tmp/galley.jpg'))
if not mat.node_tree:mat.use_nodes=True
nd=mat.node_tree;nd.nodes.clear()
tx=nd.nodes.new('ShaderNodeTexImage');tx.image=img
prin=nd.nodes.new('ShaderNodeBsdfPrincipled')
nd.links.new(tx.outputs[0],prin.inputs['Base Color']);nd.links.new(prin.outputs[0],nd.nodes.new('ShaderNodeOutputMaterial').inputs[0])
nd.nodes.active=tx;tx.select=True
