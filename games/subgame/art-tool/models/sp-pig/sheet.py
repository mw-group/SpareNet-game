# Orthographic, unlit product plate. The lower contact sheet previews the
# game tint as a multiplier on the two pieces of neutral wool.
width,height=1600,1490
def lin(c):
    a=np.array(c)/255
    return np.where(a<.04045,a/12.92,((a+.055)/1.055)**2.4)
def flat(c):
    m=bpy.data.materials.new('ink')
    m.use_nodes=True
    nt=m.node_tree
    node=nt.nodes.new('ShaderNodeEmission');node.inputs[0].default_value=(*lin(c),1)
    nt.links.new(node.outputs[0],nt.nodes.get('Material Output').inputs[0])
    return m
def put(obj,x,y,z):
    scene.collection.objects.link(obj)
    obj.location=((x-width/2)*.01,(height/2-y)*.01,z)
    return obj
def label(text,x,y,size,material,align='CENTER',spacing=1.13,weight=0):
    curve=bpy.data.curves.new('Type','FONT');curve.body=text
    curve.align_x=align;curve.align_y='CENTER';curve.size=.01*size
    curve.space_character=spacing;curve.offset=weight*.01
    curve.materials.append(material)
    return put(bpy.data.objects.new('label',curve),x,y,12)
ink=flat([38,80,86]);muted=flat([136,80,87]);red=flat([213,54,49])
redteam=materials[1].copy()
nodes=redteam.node_tree
mul=nodes.nodes.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY'
mul.inputs[0].default_value=1
mul.inputs[2].default_value=(*lin([242,48,54]),1)
nodes.links.new(nodes.nodes.get('Image Texture').outputs[0],mul.inputs[1])
nodes.links.new(mul.outputs[0],next(n for n in nodes.nodes if n.type=='EMISSION').inputs[0])
rng=np.random.default_rng(597)
Y,X=np.mgrid[:height,:width].astype(np.float32)
bg=np.zeros((height,width,3),np.float32)
bg[:]=[255,242,221]
def wash(color,alpha):
    bg[:]+=np.clip(alpha,0,1)[...,None]*(np.array(color)-bg)
def halo(c,d,w,h):
    return np.exp(-((X-c)/w)**2-((Y-d)/h)**2)
wash([255,213,179],.46*halo(800,412,1370,355))
for j,d in enumerate([610,1026,1405]):
    wash([232,183,182] if j!=1 else [204,181,208],.64*halo(800,d,3000,90))
    wash([255,224,197],.51*halo(800,d-106,1900,62))
for d in (689,1090):
    wash([255,247,231],.83*np.exp(-((Y-d)/8)**2))
    wash([194,119,101],.37*(abs(Y-d)<1.3)*((X%14)<8))
for x,y,r in zip(rng.integers(0,width,210),rng.integers(85,height,210),rng.uniform(1.1,4.8,210)):
    j=slice(max(0,y-13),min(height,y+13));i=slice(max(0,x-13),min(width,x+13))
    dx=(X[j,i]-x)/r;dy=(Y[j,i]-y)/r
    k=np.exp(-dx*dx-dy*dy)
    if r>3.7:k+=np.exp(-dx*dx/2.6-dy*dy*17)+np.exp(-dx*dx*17-dy*dy/2.6)
    bg[j,i]+=np.minimum(k,.94)[...,None]*([255,254,243]-bg[j,i])
# stitched snow mark
dist=np.hypot(X-64,Y-53)
t=np.arctan2(X-64,Y-53)%(pi/3)-pi/6
p=dist*np.cos(t);q=abs(dist*np.sin(t))
wash([225,60,44],((q<2.7)&(p<26))|((abs(p-12-q)<3.2)&(q<8)&(p>10)))
label('Apricot',108,49,64,ink,'LEFT',1.01,1.28)
label('SNOWBALL  FIGHT',1551,40,23,ink,'RIGHT',1.25,.44)
label('PIG    /    11',1550,68,17,muted,'RIGHT',1.22,.14)
label('TURNAROUND',378,57,19,muted,'LEFT',1.26,.19)
wash([224,171,139],(abs(Y-56)<1.2)&(X>594)&(X<1235))
angles=[(None,0,0,0),(None,0,90,0),(None,0,180,0),(None,0,-35,7)]
moments=[('knead',11,18,9),('throw',3,-15,5),('fall-back',10,42,6),('fall-front',15,104,13),
         ('dizzy',5,-20,4),('run',2,-56,7),('glad',13,15,2),('sad',20,24,4)]
for idx,(name,f,az,el) in enumerate(angles+moments):
    pose(name,f)
    verts=deform()@viewpoints(math.radians(az),math.radians(el)).T
    hero=idx<4
    x0=212+(idx%4)*392
    y0=[612,1021,1412][idx//4]
    minp=verts.min(0);maxp=verts.max(0)
    factor=341 if hero else min(327/(maxp-minp)[0],287/(maxp-minp)[1])
    lift=0 if name not in ('run','fall-back','fall-front','glad') else 17
    verts[:,0]-=(maxp[0]+minp[0])/2
    verts[:,1]-=minp[1]
    verts*=factor
    verts[:,0]+=x0-width/2;verts[:,1]+=height/2-y0+lift
    part=mesh.copy()
    if not hero:part.materials[1]=redteam
    part.vertices.foreach_set('co',(.01*verts).astype(np.float32).ravel());part.update()
    scene.collection.objects.link(bpy.data.objects.new('Review',part))
    mid=np.mean(verts[verts[:,1]<verts[:,1].min()+18,0])+width/2
    mid=x0*.36+mid*.64
    wash([138,76,119],halo(x0+4,y0+3,134 if hero else 109,18)*.26)
    wash([122,56,71],halo(mid,y0+1,83 if hero else 65,8+lift*.5)*(.41-lift/70))
    if hero:
        for foot in [-1,1]:
            footp=verts[(P[:,2]<8)&(P[:,0]*foot>0)].mean(0)
            wash([115,61,80],halo(footp[0]+width/2,y0,42,5)*.52)
        label(['FRONT','PROFILE','BACK','THREE QUARTERS'][idx],x0,655,20,ink,'CENTER',1.19,.39)
    else:
        label(name.upper(),x0,y0+44,23,ink,'CENTER',1.12,.52)
        label('F %02d'%f,x0-132,y0-266,17,muted,'LEFT',1.11,.17)
bg+=rng.normal(0,1.02,(height,width,1))
saveimg('tmp/winter.png',np.flipud(bg)/255)
back=bpy.data.meshes.new('Sky')
back.from_pydata([(-8,-height*.005,0),(8,-height*.005,0),(8,height*.005,0),(-8,height*.005,0)],[],[(0,1,2,3)])
uv=back.uv_layers.new()
for i,c in enumerate([(0,0),(1,0),(1,1),(0,1)]):uv.data[i].uv=c
paper=flat([255,255,255])
tree=paper.node_tree
pic=tree.nodes.new('ShaderNodeTexImage')
pic.image=bpy.data.images.load(os.path.abspath('tmp/winter.png'));pic.extension='EXTEND'
tree.links.new(pic.outputs[0],next(n for n in tree.nodes if n.type=='EMISSION').inputs[0])
back.materials.append(paper)
put(bpy.data.objects.new('Field',back),width/2,height/2,-12)
cam=bpy.data.cameras.new('Sheet');cam.type='ORTHO';cam.ortho_scale=16
scene.camera=put(bpy.data.objects.new('orthographic',cam),width/2,height/2,30)
scene.render.engine='CYCLES'
scene.cycles.samples=16;scene.cycles.use_denoising=False;scene.cycles.max_bounces=0
scene.render.resolution_x=width;scene.render.resolution_y=height;scene.render.resolution_percentage=100
scene.view_settings.view_transform='Standard'
scene.render.filepath=os.path.abspath('out/sheet.png')
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'
bpy.ops.render.render(write_still=True)
