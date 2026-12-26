"""Build with node blender.mjs make.py. No existing scene or network assets."""
import os,sys,json,struct
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from collections import Counter
from wash import *
from publish import publish,activate

def material(name,image,cut=False):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    tree=mat.node_tree;nodes=tree.nodes
    tex=nodes.new('ShaderNodeTexImage');tex.image=image
    bs=nodes.get('Principled BSDF')
    tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
    if cut:tree.links.new(tex.outputs['Alpha'],bs.inputs['Alpha'])
    nodes.active=tex
    return mat

def emission(mat):
    tree=mat.node_tree;nodes=tree.nodes
    tex=next(n for n in nodes if n.type=='TEX_IMAGE')
    n=nodes.new('ShaderNodeEmission')
    tree.links.new(tex.outputs['Color'],n.inputs[0])
    if mat.name=='hair_cut':
        step=nodes.new('ShaderNodeMath');step.operation='GREATER_THAN';step.inputs[1].default_value=.5
        tree.links.new(tex.outputs['Alpha'],step.inputs[0])
        mix=nodes.new('ShaderNodeMixShader')
        tree.links.new(step.outputs[0],mix.inputs[0])
        tree.links.new(nodes.new('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[1])
        tree.links.new(n.outputs[0],mix.inputs[2]);n=mix
    tree.links.new(n.outputs[0],nodes.get('Material Output').inputs[0])

def geometry(m,mats):
    me=bpy.data.meshes.new(m.name)
    me.from_pydata(np.array(m.p)*.001,[],m.f)
    ob=bpy.data.objects.new(m.name,me);bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mats[1] if m.name=='lamp' else mats[0])
    if m.name=='hair':ob.data.materials.append(mats[2])
    layer=me.uv_layers.new(name='Ink')
    for p,uvs,t in zip(me.polygons,m.uv,m.tex):
        p.material_index=t;p.use_smooth=True
        for i,(x,y) in zip(p.loop_indices,uvs):
            layer.data[i].uv=(x/(256 if t else 1024),1-y/(512 if t else 1024))
    for name in bones:ob.vertex_groups.new(name=name)
    for i,w in enumerate(m.w):
        for n,a in w.items():ob.vertex_groups[n].add([i],a,'REPLACE')
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bm.to_mesh(me);bm.free();me.update()
    return ob

def rig(objects):
    arm=bpy.data.objects.new('sw-guide',bpy.data.armatures.new('sw-guide'))
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active=arm;arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for n,(parent,a,b) in bones.items():
        bone=arm.data.edit_bones.new(n);bone.head=a*.001;bone.tail=b*.001
        if parent:bone.parent=arm.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    for ob in objects:
        ob.parent=arm
        ob.modifiers.new('sw-guide','ARMATURE').object=arm
    bpy.context.view_layer.update()
    return arm

def diagnose(meshes):
    m=meshes[0]
    for name in ['rest','lamp','you','give','stand','closed']:
        a=pose(name)
        P=[a.skin(me) for me in meshes]
        tree=[BVHTree.FromPolygons(p.tolist(),me.f,all_triangles=True) for me,p in zip(meshes,P)]
        hits=Counter()
        pairs=[]
        for i,j in tree[0].overlap(tree[0]):
            if i<j and not set(m.f[i])&set(m.f[j]):
                hits[m.tags[i],m.tags[j]]+=1
                pairs.append((i,j))
        lamp=tree[0].overlap(tree[3])
        print('hair contacts',name,Counter(m.tags[j] for i,j in tree[2].overlap(tree[0])))
        if name=='rest':
            for i,me in enumerate(meshes):
                selfhits=[(a,b) for a,b in tree[i].overlap(tree[i]) if a<b and not set(me.f[a])&set(me.f[b])]
                if me.name=='hair':
                    print('hair intersections',Counter((me.tags[a],me.tags[b]) for a,b in selfhits))
                    print('hair / body',Counter((me.tags[a],m.tags[b]) for a,b in tree[i].overlap(tree[0])))
                for j in range(i):
                    print('surfaces',me.name,meshes[j].name,len(tree[i].overlap(tree[j])))
                print('self',me.name,len(selfhits),selfhits[:3])
        print('check',name,'self',dict(hits),'lamp',len(lamp),lamp[:3],'feet',P[0][:,2].min(),flush=True)
        if name in ('rest','lamp','give','closed'):
            with open('tmp/'+name+'.hits','w') as fp:
                for i,j in pairs:print(i,j,m.tags[i],m.tags[j],m.f[i],m.f[j],P[0][m.f[i]].mean(0).round(1),file=fp)
                for i,j in lamp:print(i,j,'lamp',m.f[i],P[0][m.f[i]].mean(0).round(1),file=fp)

def render(arm,views):
    sc=bpy.context.scene;sc.render.engine='CYCLES'
    sc.cycles.device='CPU';sc.cycles.samples=8
    sc.cycles.use_denoising=False
    sc.cycles.max_bounces=0;sc.cycles.transparent_max_bounces=12
    sc.render.film_transparent=True
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
    sc.view_settings.view_transform='Standard'
    cam=bpy.data.objects.new('proof',bpy.data.cameras.new('proof'))
    bpy.context.collection.objects.link(cam);sc.camera=cam
    cam.data.clip_start=.01;cam.data.clip_end=50
    for name,action,w,h,x,y,z,height,yaw,pitch,*dist in views:
        activate(arm,action)
        cam.data.type='ORTHO'
        cam.data.shift_x=cam.data.shift_y=0
        R=rot(Z,-yaw)@rot(X,90-pitch)
        if name=='low':R=R@rot(Z,-2.34)
        target=v(x,y,z)*.001
        cam.rotation_euler=Matrix(R).to_euler()
        cam.location=target+R[:,2]*(dist[0] if dist else 4)
        cam.data.ortho_scale=height*.001*max(w/h,1)
        if dist:
            cam.data.type='PERSP';cam.data.sensor_fit='VERTICAL'
            cam.data.lens=cam.data.sensor_height*dist[0]/(height*.001)
            if len(dist)>1:
                cam.data.shift_x=dist[1]/height
                cam.data.shift_y=dist[2]/height
        sc.render.resolution_x=w;sc.render.resolution_y=h
        sc.render.filepath=os.path.abspath('tmp/'+name+'.png')
        bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam,do_unlink=True)

def shots():
    views=[('low','lamp',1180,1518,7,-59,1548.5,245,-10,-6,1.1),
           ('front','you',740,900,0,-57,1583,284,0,0,1.1),
           ('quarter','you',740,900,0,-39,1583,284,-39,0,1.1),
           ('side','you',740,900,0,-12,1583,284,-90,0,1.1),
           ('shut','closed',740,900,0,-53,1583,284,8,0,1.1)]
    for name,action,a in [('watch','lamp',0),('left','you',90),('turn','you',-35),('right','you',-90),('back','you',180),('here','you',0),('gift','give',-25),('ground','stand',0)]:
        views.append((name,action,1450,1450,148 if name=="gift" else 65 if a in (0,-35) else 0,0,856,1840,a,0))
    for name,action,a,x,y,z,h,el in [('hold','lamp',-9,0,-339,1183,267,-8),('offer','give',-16,-177,-572,1255,233,-38),('cord','give',2,-57,-100,1067,168,-6),('toes','you',-18,0,0,108,287,-4)]:
        views.append((name,action,764,536,x,y,z,h,a,el))
    for d in [2,10]:
        views.append(('d'+str(d),'lamp',982,1040,35,0,858,1040*d,0,0,d))
    views.extend([('reach','give',840,620,-172,-595,1260,206,-49,-30),
                  ('cradle','lamp',840,620,64,-343,1173,179,-32,-14),
                  ('rest','rest',830,1320,0,0,861,1860,0,0)])
    # Two calibrated perspectives and an elevated view of the crown.
    for j,angle in enumerate([(0,0),(-36,0),(-90,0),(180,0),(-18,30)]):
        yaw,pitch=angle
        views.append(('near'+str(j),'lamp',900,1020,0,10,1235 if j!=4 else 1210,1270,yaw,pitch,1.1))
        # Off-axis framing leaves the true viewing distance unchanged.
        x,y=[(50,10),(230,10),(85,15),(-158,10),(179,147)][j]
        views.append(('walk'+str(j),'lamp',970,1020,0,0,850 if j!=4 else 810,1980,yaw,pitch,2.5,x,y))
        x,y,H=[(0,14,1990),(275,14,2020),(-85,-247,2460),(-278,-35,2340),(283,380,2190)][j]
        views.append(('wide'+str(j),'lamp',1040,1040,0,0,850 if j!=4 else 810,H,90 if j==2 else yaw,pitch,1.1,x,y))
        views.append(('close'+str(j),'lamp',780,870,7,0,1588,318,yaw,pitch,1.1))
    return views

def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    os.makedirs('tmp',exist_ok=True);os.makedirs('out',exist_ok=True)
    meshes=sculpt()
    diagnose(meshes)
    if "check" in sys.argv:return
    img,cut=paint(meshes)
    saveimg('tmp/wash.jpg',img);saveimg('tmp/strand.png',cut)
    im=bpy.data.images.load(os.path.abspath('tmp/wash.jpg'))
    line=bpy.data.images.load(os.path.abspath('tmp/strand.png'))
    mats=[material('Ink',im),material('Amber_shine',im),material('hair_cut',line,True)]
    objects=[geometry(m,mats) for m in meshes]
    arm=rig(objects)
    assert sum(len(m.f) for m in meshes)<=8000 and len(bones)<=60
    publish(arm,'sw-guide')
    if 'draft' not in sys.argv:
        from distant import far
        far(arm,objects,meshes,geometry,mats)
    for mat in mats:emission(mat)
    activate(arm,'lamp')
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.preferences.filepaths.file_preview_type='NONE'
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/guide.blend'))
    preview=('low','front','side','shut','quarter','watch','right','back','gift','ground','rest',
             'toes','close0','close1','close2','close3','close4','near0','near1','near3','near4')
    render(arm,[q for q in shots() if 'draft' not in sys.argv or q[0] in preview])
build()
