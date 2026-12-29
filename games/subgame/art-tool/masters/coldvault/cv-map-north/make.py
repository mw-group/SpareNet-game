"""Build everything via node blender.mjs make.py. -- reuse reuses matching Cycles cache."""
import os,sys,time,hashlib
sys.path.insert(0,os.getcwd())
import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import structure as arch,decor
from math import *
start=time.time()
def log(*x):print(round(time.time()-start,1),*x,flush=True)
def B(v):return (v[0],-v[2],v[1])
sc=bpy.context.scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
sc.render.engine='CYCLES'
sc.view_settings.view_transform='Standard'
sc.cycles.device='CPU'
sc.cycles.use_denoising=False
sc.render.image_settings.color_mode='RGB'
sc.render.image_settings.color_depth='8'
sc.render.resolution_percentage=100
sc.cycles.max_bounces=2
os.makedirs('out',exist_ok=True)
os.makedirs('tmp',exist_ok=True)
if 'probe' in sys.argv:
    import probe
    probe.run()
    sys.exit(0)
if 'check' in sys.argv:
    import deliver
    deliver.validate()
    deliver.integrity()
    sys.exit(0)
from finishes import names,styles,material,getuv,samplepath,bake_all
import fixtures
if 'geometry' not in sys.argv and 'review' not in sys.argv:
    bake_all('reuse' in sys.argv)
if 'maps' in sys.argv:
    log('maps ready')
    sys.exit(0)
def mat_setup():
    for i,name in enumerate(names):
        mat=bpy.data.materials.new(name)
        if not mat.node_tree:mat.use_nodes=True
        nodes=mat.node_tree.nodes;nodes.clear()
        shader=nodes.new('ShaderNodeBsdfDiffuse')
        shader.inputs[0].default_value=((*[(.51,.48,.43),(.33,.49,.39),(.45,.45,.40),(.19,.21,.23),(.15,.27,.20),(.67,.34,.21),(.22,.20,.17),(.24,.24,.24),(.32,.26,.22),(.14,.13,.09),(.42,.41,.4),(.54,.54,.49),(.14,.13,.09)][i],1))
        mat.node_tree.links.new(shader.outputs[0],nodes.new('ShaderNodeOutputMaterial').inputs[0])
        mats.append(mat)
def assemble():
    arch.construct()
    tris=list(arch.triangulate())
    for name in arch.NAMES:
        pts={}; faces=[];uv=[];mids=[];types=[];gains=[]
        for m,p,st,g in tris:
            if m!=name:continue
            p,st=fixtures.finish_face(p,st)
            f=[]
            for q,(u,v) in p:
                f.append(pts.setdefault(q,len(pts)))
                u,v=getuv(st,u,v)
                uv.append((u,1-v))
            faces.append(f);mids.append(material(st));types.extend([st]*3);gains.extend([g]*3)
        me=bpy.data.meshes.new(name)
        me.from_pydata([B(v) for v in pts],[],faces)
        me.update()
        # Blend pipe and flange segments across the tangent direction.
        me.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
        me.set_sharp_from_angle(angle=radians(48))
        me.update()
        assert not me.validate()
        for mat in mats:me.materials.append(mat)
        me.polygons.foreach_set('material_index',np.array(mids,np.int32))
        me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.array(uv,'f').ravel())
        me.color_attributes.new(name='Light',type='FLOAT_COLOR',domain='CORNER')
        ob=bpy.data.objects.new('room-'+name,me)
        sc.collection.objects.link(ob)
        obs.append(ob)
        meta[name]=(np.array(types),np.array(gains))
        log(name,len(faces),len(pts))
    log('boundary triangles',len(tris))
    return tris
def lamp(p,kind,energy,rgb,size=.3,aim=None,yaw=0):
    light=bpy.data.lights.new('Bake',kind)
    light.energy=energy;light.color=rgb
    if kind=='AREA':
        light.shape='RECTANGLE';light.size=size;light.size_y=.34
    if kind=='POINT':light.shadow_soft_size=size
    if kind=='SUN':light.angle=.08
    obj=bpy.data.objects.new('Bake',light)
    sc.collection.objects.link(obj);obj.location=B(p)
    if aim:obj.rotation_euler=Vector(B(aim)).to_track_quat('-Z','Y').to_euler()
    else:obj.rotation_euler[2]=radians(90-yaw)
if 'review' in sys.argv:
    import review
    review.run(B,sc,lamp)
    sys.exit(0)
def bake():
    if not sc.world.node_tree:sc.world.use_nodes=True
    bg=sc.world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value=(.55,.73,1,1);bg.inputs[1].default_value=.86
    lamp((0,0,15),'SUN',3.6,(1,.59,.27),aim=(.82,-.43,-1.5))
    for x,y,z,yaw in decor.tubes:
        lamp((x,y,z),'AREA',54 if y<3 else 112 if y<4.5 else 206,(.66,1,.87),1.8,yaw=yaw)
        lamp((x,y-.08,z),'POINT',16,(.58,1,.77),.49)
    for x,y,z,yaw in decor.bulbs:
        lamp((x,y,z),'POINT',88 if y>3 else 66,(1,.46,.129),.23)
    for x,y in ((25,0),(-25,0),(4.6,3)):
        lamp((x,y+1.5,-9.75),'AREA',258,(1,.71,.4),2.68,(0,-.4,-1))
    for p in [(-21.5,2.98,-17.96),(-13.79,2.66,-12.72),(-15.21,3.14,-16.75),(14.12,2.44,-10.26),(-10.86,3.68,-10.23),(17.25,3,-12)]:
        lamp(p,'POINT',28,(.5,.93,.88),.41)
    for ob in obs:ob.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]
    sc.cycles.samples=9 if 'draft' in sys.argv else 112
    sc.cycles.diffuse_bounces=1
    sc.render.bake.target='VERTEX_COLORS'
    log('baking',sc.cycles.samples)
    bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},target='VERTEX_COLORS')
    raw={}
    for ob in obs:
        me=ob.data;c=np.zeros((len(me.loops),4),'f')
        me.color_attributes['Light'].data.foreach_get('color',c.ravel())
        raw[me.name]=c[:,:3]
        log('illumination',me.name,np.percentile(c[:,:3],[1,10,25,50,75,90,99]))
    np.savez(cache,**raw)
    return raw
mats=[];obs=[];meta={}
mat_setup()
if 'geometry' in sys.argv:
    import audit
    arch.construct()
    T=list(arch.triangulate())
    print('Game triangles',len(T))
    audit.audit(T)
    sys.exit(0)
# Build the high surface first, retaining it as a world-space projector
# for contact occlusion at the game corners. Finish detail is baked on
# its own repeating tangent charts in finishes.py.
def master():
    fixtures.high=True
    arch.construct()
    hi=[B(p) for m,f,st,g in arch.triangulate() if st!='glass' for p,_ in f]
    log('master triangles',len(hi)//3)
    tree=BVHTree.FromPolygons(hi,np.arange(len(hi)).reshape(-1,3).tolist(),all_triangles=True)
    fixtures.high=False
    arch.polys.clear()
    return tree
bvh=master()
tris=assemble()
arch.polys.clear()
cache=('tmp/hd_draft_' if 'draft' in sys.argv else 'tmp/hd_bake_')+hashlib.sha1(repr(tris).encode()).hexdigest()[:12]+'.npz'
raw=np.load(cache) if 'reuse' in sys.argv and os.path.exists(cache) else bake()
log(cache)

def arrays(me):
    V=np.empty((len(me.vertices),3),'f')
    me.vertices.foreach_get('co',V.ravel())
    idx=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',idx)
    N=np.empty((len(me.polygons),3),'f');me.polygons.foreach_get('normal',N.ravel())
    return V,idx,np.repeat(N,3,axis=0)
def process():
    # Denoise the irradiance only within each vertex's tangent plane.
    for ob in obs:
        me=ob.data
        data=raw[me.name].astype(float)
        types,gains=meta[me.name]
        V,idx,N=arrays(me);P=V[idx]
        _,group=np.unique(np.column_stack((idx,np.round(N*10))),axis=0,return_inverse=True)
        group=group.reshape(-1)
        def average(A):
            total=np.bincount(group)
            return np.stack([np.bincount(group,weights=a)/total for a in A.T],1)[group]
        data=average(data)
        smooth=np.repeat(data.reshape((-1,3,3)).mean(axis=1),3,axis=0)
        data=.56*data+.44*average(smooth)
        smooth=np.repeat(data.reshape((-1,3,3)).mean(axis=1),3,axis=0)
        data=.68*data+.32*average(smooth)
        # Cosine-weighted local contact pass, independent of smooth irradiance
        count=6 if 'draft' in sys.argv else 24
        dirs=[(cos(k*2.39996)*sqrt((k+.5)/count),sin(k*2.39996)*sqrt((k+.5)/count),sqrt(1-(k+.5)/count)) for k in range(count)]
        hit={}
        centres=np.repeat(P.reshape(-1,3,3).mean(axis=1),3,axis=0)
        for j,k in enumerate(group):
            if k in hit:continue
            n=Vector(N[j]);u=n.orthogonal().normalized();v=n.cross(u)
            orig=Vector(P[j])+n*.008+Vector(centres[j]-P[j]).normalized()*.019
            occ=0
            for dx,dy,dz in dirs:
                h=bvh.ray_cast(orig,u*dx+v*dy+n*dz,1.45)[3]
                if h is not None:occ+=1-h/1.45
            hit[k]=occ/count
        ao=np.array([hit[k] for k in group])[:,None]
        # Indirect fill and shoulder. Keep bright warm and cool pools apart.
        rgb=np.array([.179,.219,.238])+data*np.array([.665,.85,.792])
        rgb*=np.maximum(.22,1-ao*1.43)
        rgb*=gains[:,None]
        if me.name=='lab':
            rgb[types=='enamel']*=[.76,1,1.06]
        if me.name=='offices':
            rgb[types=='enamel']*=[1,.87,.81]
        rgb[types=='glass']*=1.44
        rgb[types=='amber']=[.87,.58,.33]
        rgb[(types=='recess')|(types=='annex')]=[.76,.88,.77]
        rgb[(types=='amber')&(P[:,0]<-28.8)]=[.65,.45,.29]
        rgb[types=='light']=[.84,1,.98]
        rgb[types=='gauge']*=1.29
        rgb[types=='rock']*=1.14
        rgb[types=='cast']*=.74
        rgb[types=='ceiling']*=[.72,.79,.81]
        rgb[types=='paving']*=[.86,.91,.98]
        rgb[types=='amber']=[.88,.78,.62]
        if me.name=='offices':
            slats=types=='amber'
            rgb[slats]=(.47+.24*np.cos(1.5*P[slats,0]+P[slats,1]+.38*P[slats,2]))[:,None]*[1.08,.69,.33]
        if me.name=='lab':
            rgb[types=='recess']*=[.84,.95,.9]
        # Desaturate distant ambient, strengthen contact along worn floor paths
        x,z,h=P.T
        rgb[types=='floor']*=[.82,.88,.91]
        rgb[types=='duct']*=.84
        if me.name=='vault':
            rgb[types=='enamel']*=[.68,.85,.88]
        rgb[types=='floor']*=1-.084*(np.sin(.53*x[types=='floor']+.4*z[types=='floor'])+np.cos(.27*x[types=='floor']-.43*z[types=='floor']))[:,None]
        rgb[types=='enamel']*=(1-.082*np.cos(x[types=='enamel']*.75-z[types=='enamel']*.52))[:,None]
        # Light bleeding through the blind slats
        for cx,cz in ((-22.15,-21.91),(-19.93,-14.3),(-27.1,-16.88)):
            rgb+=np.exp(-((x-cx)**2+(z+cz)**2+(h-1.7)**2)[:,None]/4.2)*[.28,.087,.002]
        # Contact shadow under the recessed steel frame and at skirting
        rgb[(types=='enamel')&(h<.20)]*=.65
        rgb[(types=='steel')&(h<.17)]*=.72
        rgb[(types=='steel')&(z>21.48)&(x>-8.7)&(x<-2.3)]*=.72
        if me.name=='vault':
            r=np.hypot(x+5.5,h-3.175)
            rgb[(r<2.88)&(z>21.21)&(types=='pewter')]*=1.44
            rgb[(r<2.3)&(z>21.21)&(types=='zinc')]*=1.23
            rgb[(r<2.3)&(z>21.21)&(types=='steel')]*=.74
            rgb[(types=='enamel')&(h>1.58)]*=[.72,.87,.78]
        # Shape the falloff from the upper clocking on the receiving ring
        rgb[(types=='rib')&(z>=21.53)]*=1.4
        rgb[(types=='enamel')&(h>3)]*=.77
        if me.name=='lab':
            rgb[(types=='glass') & (P[:,1]<16)]*=[.67,.89,1]

        # Local bounce near warm lamp cages on the cast jambs
        for x,y,z,ang in decor.bulbs:
            d2=((P-B((x,y,z)))**2).sum(1)
            rgb+=np.exp(-d2[:,None]/1.3)*[.79,.067,.032]
            hot=(d2<4)&(h>1)
            rgb[hot,2]*=1-.68*np.exp(-d2[hot]/2.8)
            rgb[hot,1]*=1-.37*np.exp(-d2[hot]/2.1)
        C=np.ones((len(idx),4),'f')
        C[:,:3]=np.clip(rgb,.220001,1)
        me.color_attributes['Light'].data.foreach_set('color',C.ravel())
        me.update()
        log('light',me.name,np.percentile(C[:,:3],[1,25,50,75,99]))
process()
# Adjacent room charts can sample a common line a few micrometres apart
# after metre-space rounding. Collapse those splits after transferring light.
import bmesh
for ob in obs:
    me=ob.data
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00012)
    bm.to_mesh(me);bm.free()
    me.update()
    me.set_sharp_from_angle(angle=radians(48))
    assert all(len(p.vertices)==3 for p in me.polygons)
    log('clean',me.name,len(me.polygons))
def surface(mat,name):
    im=bpy.data.images.load(samplepath(name))
    nt=mat.node_tree;nd=nt.nodes;nd.clear()
    def link(a,b):nt.links.new(a,b)
    T=nd.new('ShaderNodeTexImage');T.image=im;T.extension='REPEAT'
    A=nd.new('ShaderNodeVertexColor');A.layer_name='Light'
    M=nd.new('ShaderNodeMixRGB');M.blend_type='MULTIPLY';M.inputs[0].default_value=1
    link(T.outputs[0],M.inputs[1]);link(A.outputs[0],M.inputs[2])
    L=nd.new('ShaderNodeEmission');link(M.outputs[0],L.inputs[0])
    G=nd.new('ShaderNodeNewGeometry');X=nd.new('ShaderNodeMixShader');Z=nd.new('ShaderNodeBsdfTransparent')
    link(G.outputs['Backfacing'],X.inputs[0]);link(Z.outputs[0],X.inputs[2])
    if name=='glass':
        pane=nd.new('ShaderNodeMixShader');pane.inputs[0].default_value=.41
        link(Z.outputs[0],pane.inputs[1]);link(L.outputs[0],pane.inputs[2]);link(pane.outputs[0],X.inputs[1])
    else:link(L.outputs[0],X.inputs[1])
    link(X.outputs[0],nd.new('ShaderNodeOutputMaterial').inputs[0])
for n,mat in zip(names,mats):surface(mat,n)
log('textures')
# ten player eyes and two overhead camera positions
views=[
((-25.1,1.65,-10.45),(-26.25,1.75,-18.83),19),
((-28.8,1.65,-20.82),(-20.1,1.6,-17.85),20),
((-17.0,1.65,-12.08),(-15.9,1.62,-17),18),
((-12.58,1.65,-14.68),(-5.3,2.48,-19.34),19),
((-5.5,1.65,-13.17),(-5.5,2.83,-21.54),17),
((1.56,1.65,-21.26),(-5.17,2.31,-11.5),20),
((4.13,4.65,-10.85),(-4.38,2.68,-18.8),18),
((10.05,1.65,-15.27),(14.98,1.65,-12.39),18),
((17.14,1.65,-12.52),(17.1,1.74,-18.67),20),
((28.75,1.65,-13.35),(25.86,1.81,-16.91),17),
((-14.6,33,-6.3),(-13,1,-17.75),29),
((14.72,32,-5.55),(14.62,1,-17.81),29)]
def render():
    sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.052,.072,.08,1)
    sc.world.node_tree.nodes.get('Background').inputs[1].default_value=1
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.compression=18
    sc.cycles.samples=5 if 'draft' in sys.argv else 20
    sc.cycles.transparent_max_bounces=16
    sc.cycles.filter_width=1.15
    sc.render.resolution_x,sc.render.resolution_y=(640,360) if 'draft' in sys.argv else (1182,663)
    cam=bpy.data.objects.new('eye',bpy.data.cameras.new('eye'))
    sc.collection.objects.link(cam);sc.camera=cam
    cam.data.clip_start=.029
    for i,(pos,at,focal) in enumerate(views):
        cam.location=B(pos);cam.rotation_euler=(Vector(B(at))-Vector(B(pos))).to_track_quat('-Z','Y').to_euler();cam.data.lens=focal
        sc.render.filepath=os.path.abspath('tmp/view%02d.png'%i)
        bpy.ops.render.render(write_still=True)
        log('view',i)
if 'preview' in sys.argv:
    render()
    sys.exit(0)
import deliver
deliver.write(obs,names,arrays)
report=deliver.validate()
deliver.integrity()
if "norender" not in sys.argv and "sheetonly" not in sys.argv:render()

def sheet():
    # Corresponding panels are rendered from the same color data as the GLB.
    w,h=788,442
    W,H=1600,h*6+8*7
    buf=np.ones((H,W,4),'f');buf[:,:,:3]=(.07,.106,.106)
    for j,index in enumerate([4,8,0,1,2,3,5,6,7,9,10,11]):
        image=bpy.data.images.load(os.path.abspath('tmp/view%02d.png'%index),check_existing=False)
        image.scale(w,h)
        p=np.empty((h,w,4),'f');image.pixels.foreach_get(p.ravel())
        left=8+(j%2)*(w+8);lo=H-(j//2+1)*(h+8)
        buf[lo:lo+h,left:left+w]=p
        bpy.data.images.remove(image)
    page=bpy.data.images.new('Survey',width=W,height=H,alpha=False,float_buffer=False)
    page.pixels.foreach_set(buf.ravel())
    sc.render.image_settings.compression=45
    page.save_render(os.path.abspath('out/sheet.png'),scene=sc)
    log('sheet',W,H)
if 'norender' not in sys.argv:sheet()
def notes():
    body=f"""# North wing

{report['triangles']:,} triangles across three meshes. One connected shell each in room-offices, room-vault and room-lab. No loose shells. Thirteen repeating 2048 × 2048 sets. Each has base colour, tangent normal (+Y) and packed occlusion, roughness and metalness as embedded quality 95 JPEGs. Cycles lighting and contact shade use linear COLOR_0 from 0.22 to 1.00.

The car park stays with the sand section. The gate, bridge and canal openings meet the adjacent sections at Z = −10 m. The vault surround and radial backing are fixed. The moving leaf, lock and other loose pieces use the {len(decor.places)} placements in places.json, with yaw clockwise from north.

The exported file passed proximity checks for {len(report['solid_min_distance'])} architectural solids and center checks for nine covers. The ramp differed by at most {report['ramp_max']*100:.2f} cm at the sampled points. {report['rays']:,} rays from {report['eyes']} viewpoints found no leaks outside the three planned connections.

The observation bays have depth but the equipment at the back is a flat image. Some instrument and shelving motifs repeat. Loose cover and hanging lights are absent from the sheet.
"""
    with open('out/notes.md','w') as f:f.write(body)
notes()
