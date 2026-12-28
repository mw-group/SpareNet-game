import bpy, os, sys, math, json, struct
from mathutils import Vector, Matrix
import numpy as np
from math import pi, sin, cos, atan2, exp, sqrt
root=os.path.dirname(os.path.realpath(__file__))
os.chdir(root)
os.makedirs("out",exist_ok=True)
os.makedirs("tmp",exist_ok=True)
sys.path.insert(0,root)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def read_glb(path):
    raw=open(path,'rb').read()
    end=20+struct.unpack_from('<I',raw,12)[0]
    return json.loads(raw[20:end]),raw[end+8:]
def render(objs,name,w,h,scale,attribute=False,perspective=None):
    s=bpy.context.scene
    for o in list(s.objects): o.hide_render=o not in objs
    cam=bpy.data.cameras.new('viewer')
    c=bpy.data.objects.new('viewer',cam)
    s.collection.objects.link(c)
    s.camera=c
    c.location=(0,-6,0)
    c.rotation_euler=(pi/2,0,0)
    cam.type='ORTHO'
    cam.ortho_scale=scale
    if perspective:
        cam.type='PERSP'
        cam.sensor_fit='VERTICAL'
        cam.lens=cam.sensor_height/(2*math.tan(math.radians(perspective[1]/2)))
        c.location.y=-perspective[0]
    s.render.engine='BLENDER_WORKBENCH'
    sh=s.display.shading
    sh.light='FLAT'
    sh.color_type='VERTEX' if attribute else 'TEXTURE'
    s.world.color=(0.18,0.23,0.28)
    s.display.render_aa='16'
    s.view_settings.view_transform='Standard'
    s.render.resolution_percentage=100
    s.render.resolution_x,s.render.resolution_y=w,h
    s.render.image_settings.file_format='PNG'
    s.render.filepath=os.path.join(root,name+'.png')
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(c, do_unlink=True)
    for o in s.objects: o.hide_render=False
def panel(obj,angle,x,z,size=1,pitch=0):
    o=bpy.data.objects.new('view',obj.data)
    bpy.context.scene.collection.objects.link(o)
    o.matrix_world=Matrix.Translation((x,0,z)) @ Matrix.Rotation(pitch,4,'X') @ Matrix.Rotation(angle,4,'Z') @ Matrix.Scale(size,4)
    return o
def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.world=bpy.data.worlds.new('world')
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(path),bone_heuristic='BLENDER')
    arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
    return bpy.data.objects['soft'],arm
ref='refs/man0.glb'
soft,arm=load(ref)
if 'ref' in args:
    print(soft.matrix_world,arm.matrix_world)
    for b in arm.data.bones: print(b.name,list(round(x,4) for x in b.head_local),list(round(x,4) for x in b.tail_local))
    print([a.name for a in bpy.data.actions])
    print(soft.data.color_attributes.keys(),soft.data.color_attributes.active_color)
    render([panel(soft,a,(i-2)*.87,-.74) for i,a in enumerate([0,pi/2,pi,-pi/2,pi/4])],'tmp/ref',2000,740,4.35,True)
def pose(obj,arm,name,frame):
    anim=arm.animation_data
    anim.use_nla=False
    anim.action=bpy.data.actions[name]
    anim.action_slot=anim.action.slots[0]
    bpy.context.scene.frame_set(frame)
    bpy.context.view_layer.update()
    return bpy.data.objects.new(name,bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get())))
if 'inspect' in args:
    v=np.array([list(pt.co) for pt in soft.data.vertices])
    for low in np.arange(.0,1.47,.025):
        pts=v[(v[:,2]>=low)&(v[:,2]<low+.025)]
        if len(pts)==0: continue
        print(round(low,3),*(np.round(p,3) for p in [pts.min(0),pts.max(0)]),end=' ')
        hand=pts[np.abs(pts[:,0])>.27]
        if len(hand)>0:
            print(np.round(hand.min(0),3),np.round(hand.max(0),3))
        else: print()
    panels=[]
    for i,n in enumerate(['idle','ready','smash','fore','back','serve']):
        p=pose(soft,arm,n,int(bpy.data.actions[n].frame_range[1]*.5))
        for j,a in enumerate([0,pi/2]):
            panels.append(panel(p,a,(i-2.5)*1.3,.1-j*1.78))
        for bone in ['handL','handR']:
            m=arm.pose.bones[bone].matrix @ arm.data.bones[bone].matrix_local.inverted()
            print(n,bone,'xyz',np.round(m @ Vector((-.33 if 'L' in bone else .33,0,.40)),3),np.round(m.to_3x3(),3))
    render(panels,'tmp/poses',1800,840,7.8,True)
if not set(args)&{'inspect','ref'}:
    import sculpt as sc
    sc.build(soft)
    import mathutils
    from collections import Counter
    def check(mesh,detail=False):
        verts=[v.co*1000 for v in mesh.vertices]
        mesh.calc_loop_triangles()
        tr=[list(t.vertices) for t in mesh.loop_triangles]
        reg=[sc.regions[t.polygon_index] for t in mesh.loop_triangles]
        tree=mathutils.bvhtree.BVHTree.FromPolygons(verts,tr,all_triangles=True)
        errors=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(tr[i])&set(tr[j])]
        print('intersections',len(errors),Counter((reg[i],reg[j]) for i,j in errors))
        def loc(i):return tuple(round(x) for x in sum((verts[k] for k in tr[i]),Vector())/3)
        if detail:
            for i,j in errors[::-1][:65]: print(reg[i],loc(i),reg[j],loc(j))
        edge=np.array([math.dist(verts[i],verts[j]) for i,j in (e.vertices for e in mesh.edges)])
        for e,l in zip(mesh.edges,edge):
            if l<4: print('short',tuple([np.round(verts[i],2) for i in e.vertices]))
        assert not errors, 'Mesh intersects itself at rest'
        print('edges',np.round(np.percentile(edge,[0,1,5,90,99,100]),2),'sub 4',sum(edge<4))
    check(soft.data,'check' in args)
    if 'space' in args or not args:
        import qa
        qa.spacing(soft.data,sc.regions)
    if 'qa' in args:
        import qa
        qa.test(soft,arm,sc.regions,1 if "all" in args else 3)
    def views(name,attr=False):
        render([panel(soft,a,(i-2)*.88,-.746) for i,a in enumerate([0,pi/2,pi,-pi/2,-.59])],'tmp/'+name,2200,800,4.4,attr)
    if 'clay' in args or 'check' in args:
        lay=soft.data.color_attributes.new(name='T',type='FLOAT_COLOR',domain='POINT')
        for i,v in enumerate(soft.data.vertices):
            d=.37+.23*v.normal.z-.18*v.normal.y-.13*v.normal.x
            lay.data[i].color=(d,d,d,1)
        views('clay',True)
        render([panel(soft,a,(i-1)*.23,-.416) for i,a in enumerate([0,1.57,3.6])],'tmp/hand',1320,460,.69,True)
    else:
        import palette
        tex=palette.bake(soft.data,sc.regions,2048 if 'fine' in args or not args else 1024)
        mat=bpy.data.materials['wax']
        nt=mat.node_tree
        nt.nodes.clear()
        out=nt.nodes.new('ShaderNodeOutputMaterial')
        bsdf=nt.nodes.new('ShaderNodeBsdfPrincipled')
        img=nt.nodes.new('ShaderNodeTexImage')
        img.image=tex
        nt.nodes.active=img
        nt.links.new(img.outputs[0],bsdf.inputs[0])
        nt.links.new(bsdf.outputs[0],out.inputs[0])
        soft.data.materials.append(mat)
        views('preview')
        render([panel(soft,a,(i-1)*.61,-1.205) for i,a in enumerate([0,-.78,2.6])],'tmp/portrait',1950,680,1.83)
        def motionviews(prefix):
            panels=[]
            for i,a in enumerate(bpy.data.actions):
                for j,t in enumerate([.08,.36,.58,.83]):
                    p=pose(soft,arm,a.name,round(a.frame_range[1]*t))
                    panels.append(panel(p,0,(i%6-2.5)*1.42,(3-j-(i//6)*4)*1.75+.08))
            for i in range(2):
                group=panels[i*24:i*24+24]
                for o in group:o.location.z+=7*i-3.5
                render(group,'tmp/'+prefix+str(i),1920,1600,8.52)
        if 'motion' in args:motionviews('acts')

        if 'closeup' in args:
            panels=[]
            for i,(name,frame) in enumerate([('cheer',15),('glad',9),('chop',9),('fore',9),('smash',6),('ready',8)]):
                p=pose(soft,arm,name,frame)
                print(name)
                for bone in ['armL','foreL','handL']:
                    m=arm.pose.bones[bone].matrix @ arm.data.bones[bone].matrix_local.inverted()
                    rel=arm.pose.bones['head'].matrix @ arm.data.bones['head'].matrix_local.inverted()
                    print(bone,(rel.inverted() @ m) @ Vector((-.33 if bone=='handL' else -.27,0,.42 if bone=='handL' else .67)))
                for j,a in enumerate([1.25,2.67]):
                    panels.append(panel(p,a,(i%3-1)*1.48,-.065-j*1.7-(i//3)*3.4))
            render(panels[:6],'tmp/upper0',1720,1370,4.44)
            for o in panels[6:]:o.location.z+=3.4
            render(panels[6:],'tmp/upper1',1720,1370,4.44)

        if not args or 'publish' in args:
            import deliver
            deliver.export(soft,read_glb,ref)
            deliver.verify(read_glb,ref)
            soft,arm=load(deliver.target)
            print('Reopened',soft.name,arm.name,[a.name for a in bpy.data.actions])
            views('from_file')

            import studio
            studio.game(soft,arm,panel,pose,render)
            studio.sheet(soft,arm,panel,pose,render)
