"""Rebuild with node blender.mjs make.py
Optional passes after -- are reference, clay, quick and qa.
The source is refs/man.glb plus the original illustrated concept.png.
"""
import bpy,os,sys,math
import numpy as np
from mathutils import Vector
root=os.path.dirname(os.path.abspath(__file__))
os.chdir(root)
os.makedirs("tmp",exist_ok=True)
os.makedirs("out",exist_ok=True)
sys.path.insert(0,root)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if 'reference' in args:
    exec(open("original.py").read())
    sys.exit()
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.fps=24
bpy.ops.import_scene.gltf(filepath=os.path.abspath("refs/man.glb"))
arm=bpy.data.objects['postman']
arm.data.pose_position='REST'
import sculpt as sc
from mathutils.bvhtree import BVHTree
def check(P):
    q=[t[1] for t in sc.tri]
    tree=BVHTree.FromPolygons(P,q,all_triangles=True)
    closest={}
    for i,p in enumerate(P):
        for co,n,k,d in tree.find_nearest_range(p,.008):
            if i in q[k]:continue
            same=np.dot(n,sc.N[i])>0
            key=sc.tri[k][2],same
            if key not in closest or closest[key][0]>d:closest[key]=(round(d,5),i,q[k])
    print('near',closest)
    clashes=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(q[i])&set(q[j])]
    from collections import Counter
    print('self overlaps',len(clashes),Counter((sc.tri[i][2],sc.tri[j][2]) for i,j in clashes))
    for i,j in clashes[:14]:
        print(q[i],q[j],P[q[i]].mean(0).round(3))
check(sc.P)
if "qa" in args:
    import qa
    qa.uvcheck()
    qa.testskin()
    sys.exit()
mat=bpy.data.materials['wax']
mat.use_nodes=True
nodes=mat.node_tree.nodes
nodes.clear()
output=nodes.new('ShaderNodeOutputMaterial')
pr=nodes.new('ShaderNodeBsdfPrincipled')
pr.inputs['Roughness'].default_value=.75
mat.node_tree.links.new(pr.outputs[0],output.inputs[0])
if 'clay' not in args:
    import dye
    tex=dye.paint()
    im=nodes.new('ShaderNodeTexImage')
    im.image=tex
    mat.node_tree.links.new(im.outputs[0],pr.inputs['Base Color'])
    nodes.active=im
for name in ['body','face']:
    o=bpy.data.objects[name]
    q=[];uvs=[]
    for kind,ids,c,uv,att in sc.tri:
        if name!=kind:continue
        q.append(ids)
        uvs.extend([(x/1024,y/1024) for x,y in sc.uvs(c,uv)])
    ids=sorted(set(j for f in q for j in f))
    remap={p:i for i,p in enumerate(ids)}
    orig=o.data
    m=bpy.data.meshes.new('new')
    m.from_pydata([sc.V[p] for p in ids],[],[[remap[j] for j in f] for f in q])
    m.update()
    o.data=m
    bpy.data.meshes.remove(orig)
    m.name=name
    m.materials.append(mat)
    layer=m.uv_layers.new(name='UVMap')
    layer.uv.foreach_set('vector',np.array(uvs,dtype='f').ravel())
    for p in m.polygons:p.use_smooth=True
    m.normals_split_custom_set_from_vertices(sc.N[ids])
    for v,p in enumerate(ids):
        for bone,w in sc.W[p].items():
            if not o.vertex_groups.get(bone):o.vertex_groups.new(name=bone)
            o.vertex_groups[bone].add([v],w,'REPLACE')
    print(name,len(m.polygons),[m.name for m in o.modifiers])
bpy.context.view_layer.update()
if 'clay' not in args:
    import save
    save.export(s,arm)
s.render.engine='BLENDER_WORKBENCH'
sh=s.display.shading
if 'clay' in args:
    sh.light='STUDIO';sh.color_type='SINGLE';sh.single_color=(.7,.58,.46)
    sh.show_cavity=True;sh.cavity_type='BOTH'
else:
    sh.light='FLAT';sh.color_type='TEXTURE'
s.display.render_aa='16'
s.view_settings.view_transform='Standard'
s.render.film_transparent=True
bpy.ops.object.camera_add()
cam=s.camera=bpy.context.object
cam.data.type='ORTHO'
def render(name,az,el=0,width=720,ht=900,size=2.49,pos=(0,0,1.14)):
    cam.data.ortho_scale=size*max(width/ht,1)
    s.render.resolution_x=width;s.render.resolution_y=ht;s.render.resolution_percentage=100
    a=math.radians(az);e=math.radians(el)
    look=Vector(pos)
    cam.location=look+10*Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
    cam.rotation_euler=(look-cam.location).to_track_quat('-Z','Y').to_euler()
    s.render.filepath=os.path.abspath('tmp/'+name+'.png')
    bpy.ops.render.render(write_still=True)
for i,(az,el) in enumerate([(0,0),(90,0),(180,0),(36,6),(-90,0),(-145,29),(42,44),(-33,-18)]):render('view%d'%i,az,el)
if 'quick' in args:sys.exit()
arm.data.pose_position='POSE'
arm.animation_data.use_nla=False
for i,(a,f,az,el) in enumerate([('walk',5,-38,7),('push',5,66,6),('look',14,15,13),('cheer',25,-14,5),('bump',17,44,10),('wave',17,-26,6),('over',7,-89,0),('stand',1,-26,36),('wave',19,128,3),('walk',9,165,12),('push',5,41,37),('bump',7,25,5)]):
    arm.animation_data.action=bpy.data.actions[a]
    arm.animation_data.action_slot=arm.animation_data.action.slots[0]
    s.frame_set(f)
    render('pose%d'%i,az,el,620,730,2.56)
if 'clay' not in args:
    import validate
    validate.check()
    import showcase
    showcase.build()
