"""Run node blender.mjs make.py to build and check all deliverables.
Optional review modes after -- include ref, clay, preview, poses, game and test.
"""
import bpy, os, sys, math, numpy as np
from mathutils import Vector, Matrix
from math import sin,cos,pi
root=os.path.abspath(os.path.dirname(__file__))
os.chdir(root)
sys.path.insert(0,root)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
full=not set(args)-{'--'}
os.makedirs('tmp',exist_ok=True)
os.makedirs('out',exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=24
bpy.ops.import_scene.gltf(filepath=root+'/refs/pell.glb',bone_heuristic='BLENDER')
rig=next(o for o in sc.objects if o.type=='ARMATURE')
body=next(o for o in sc.objects if o.type=='MESH')
rig.data.pose_position='REST'
def render(file, w,h,target,ortho,color='VERTEX'):
    sc.render.engine='BLENDER_WORKBENCH'
    sc.display.render_aa='16'
    sh=sc.display.shading
    sh.light=('STUDIO' if color=='SINGLE' else 'FLAT');sh.color_type=color;sh.show_specular_highlight=False
    sc.world=bpy.data.worlds.new('world')
    sc.world.color=(.71,.75,.76)
    sh.background_type='WORLD'
    sc.view_settings.view_transform='Standard'
    cam=bpy.data.cameras.new('cam')
    ob=bpy.data.objects.new('cam',cam)
    sc.collection.objects.link(ob)
    ob.location=target;ob.rotation_euler=(pi/2,0,0);cam.type='ORTHO';cam.ortho_scale=ortho
    sc.camera=ob
    sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.resolution_percentage=100
    sc.render.filepath=root+'/'+file
    bpy.ops.render.render(write_still=True)
if 'ref' in args:
    print(rig,body,body.matrix_world,rig.matrix_world)
    for b in rig.data.bones:print(b.name,b.head_local[:],b.tail_local[:])
    print([(a.name,a.frame_range[:]) for a in bpy.data.actions])
    print(body.data.color_attributes.keys())
    for i,a in enumerate([0,90,180,-90,-35,145]):
        o=bpy.data.objects.new('v',body.data)
        sc.collection.objects.link(o)
        o.matrix_world=Matrix.Translation(((i%3-1)*1.22,0,-(i//3)*1.8)) @ Matrix.Rotation(math.radians(a),4,'Z') @ body.matrix_world
    body.hide_render=True
    render('tmp/ref.png',1200,1200,(0,-6,-.07),3.72)
else:
    import form as m, bmesh
    from mathutils.bvhtree import BVHTree
    from collections import Counter
    m.build()
    me=bpy.data.meshes.new('Pell')
    me.from_pydata(m.V,[],m.F)
    me.update()
    uv=me.uv_layers.new(name='UVMap')
    for poly,tex in zip(me.polygons,m.T):
        poly.use_smooth=True
        for i,(x,y) in zip(poly.loop_indices,tex):uv.data[i].uv=x/1024,1-y/1024
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bm.to_mesh(me);bm.free();me.update()
    body.data=me
    body.vertex_groups.clear()
    groups={b.name:body.vertex_groups.new(name=b.name) for b in rig.data.bones}
    for i,weights in enumerate(m.W):
        for name,wt in weights.items():groups[name].add([i],wt/sum(weights.values()),'REPLACE')
    mat=bpy.data.materials['wax']
    me.materials.append(mat)
    def check(pos):
        faces=[tuple(p.vertices) for p in me.loop_triangles]
        tree=BVHTree.FromPolygons(pos,faces,all_triangles=True,epsilon=1e-6)
        prob=[(i,j) for i,j in tree.overlap(tree) if i<j and not (set(faces[i])&set(faces[j]))]
        cat=lambda i:m.K[me.loop_triangles[i].polygon_index]
        print('collisions',len(prob),Counter((cat(i),cat(j)) for i,j in prob))
        with open('tmp/check.txt','w') as h:
            for i,j in prob:
                for k in [i,j]:
                    print(cat(k),faces[k],np.array([pos[v] for v in faces[k]]).mean(0).round(3),file=h,end='   ')
                print(file=h)
        print('minimum rest edge', min((me.vertices[i].co-me.vertices[j].co).length for i,j in [e.vertices for e in me.edges]))
        if full:assert not prob
    check(m.V)
    def texture(name):
        im=bpy.data.images.load(root+'/'+name)
        nodes=mat.node_tree.nodes;nodes.clear()
        node=nodes.new('ShaderNodeTexImage');node.image=im
        bs=nodes.new('ShaderNodeBsdfPrincipled')
        out=nodes.new('ShaderNodeOutputMaterial')
        mat.node_tree.links.new(node.outputs[0],bs.inputs[0])
        mat.node_tree.links.new(bs.outputs[0],out.inputs[0])
        nodes.active=node;node.select=True
        return im
    def show(mode):
        objs=[]
        for i,a in enumerate([0,90,180,37]):
            o=bpy.data.objects.new('v',me)
            sc.collection.objects.link(o);objs.append(o)
            o.matrix_world=Matrix.Translation(((i-1.5)*1.12,0,0)) @ Matrix.Rotation(math.radians(0 if i!=3 else 9),4,'X') @ Matrix.Rotation(math.radians(a),4,'Z')
        body.hide_render=True
        render('tmp/'+mode+'.png',1800,720,(0,-6,.83),4.55,mode)
        for o in objs:bpy.data.objects.remove(o,do_unlink=True)
        body.hide_render=False
    import studio
    if full or set(args)&{'bake','export','preview','poses','game'}:
        studio.save(studio.bake(me),root+"/tmp/atlas.jpg","JPEG")
    if 'clay' in args:
        show('SINGLE')
    if 'preview' in args:
        texture('tmp/atlas.jpg');show('TEXTURE')
    def pose(action,frame):
        rig.data.pose_position='POSE'
        rig.animation_data.use_nla=False
        rig.animation_data.action=None
        for b in rig.pose.bones:b.matrix_basis=Matrix.Identity(4)
        act=bpy.data.actions[action]
        rig.animation_data.action=act;rig.animation_data.action_slot=act.slots[0]
        sc.frame_set(int(frame),subframe=float(frame-int(frame)))
        dg=bpy.context.evaluated_depsgraph_get()
        posed=body.evaluated_get(dg)
        return np.array([v.co[:] for v in posed.data.vertices])
    def display(pos,deg,tilt,loc,scale):
        mesh=me.copy()
        mesh.vertices.foreach_set('co',pos.astype('f').ravel())
        mesh.update()
        obj=bpy.data.objects.new('pose',mesh)
        sc.collection.objects.link(obj)
        basis=Matrix.Rotation(math.radians(tilt),4,'X') @ Matrix.Rotation(math.radians(deg),4,'Z')
        coords=pos @ np.array(basis.to_3x3()).T
        middle=(coords.max(0)+coords.min(0))*.5
        obj.matrix_world=Matrix.Translation(loc) @ Matrix.Scale(scale,4) @ Matrix.Translation(-Vector(middle)) @ basis
    if 'poses' in args:
        texture('tmp/atlas.jpg')
        print(rig.animation_data,body.modifiers[:])
        tests=[('cheer',19,0,0),('wave',19,-20,4),('walk',1,143,23),('sit',29,20,1),('pick',11,42,9),('fish',39,32,7),('work',9,33,6),('reel',13,34,5),('stand',11,0,0),('talk',25,-19,8)]
        for i,(a,t,d,b) in enumerate(tests):
            pos=pose(a,t)
            print(a,t,pos.min(0),pos.max(0))
            display(pos,d,b,((i%5-2)*1.53,0,(.5-i//5)*1.94),1)
        body.hide_render=True
        render('tmp/poses.png',2000,1012,(0,-6,0),7.67,'TEXTURE')
    if 'test' in args or full:
        for action in list(bpy.data.actions):
            t0,t1=action.frame_range
            inds=np.array([name for name in m.K])
            fs=[tuple(p.vertices) for p in me.loop_triangles]
            tris=inds[[p.polygon_index for p in me.loop_triangles]]
            cases=Counter()
            for fr in np.arange(int(t0),round(t1)+.5,.5):
                pos=pose(action.name,fr)
                tree=BVHTree.FromPolygons(pos,fs,all_triangles=True)
                cf=Counter(tuple(sorted([str(tris[i]).rstrip('L'),str(tris[j]).rstrip('L')])) for i,j in tree.overlap(tree) if i<j and not set(fs[i])&set(fs[j]))
                cases=cases|cf
            print('Triangle intersection check',action.name,dict(cases))
            if full:assert not cases, (action.name,cases)
    if 'near' in args:
        tag={v:k for f,k in zip(m.F,m.K) for v in f}
        print('orphans',set(range(len(m.V)))-set(tag))
        faces=[tuple(p.vertices) for p in me.loop_triangles];occ=[set(v) for v in faces]
        geom=BVHTree.FromPolygons(m.V,faces,all_triangles=True)
        groups={}
        for i in tag:
            for co,n,j,d in geom.find_nearest_range(m.V[i],.006):
                if i in occ[j]:continue
                if n.dot(me.vertices[i].normal)<.5:continue
                groups[i]=min(groups.get(i,(1,0)),(d,j))
        print('close',len(groups))
        for i,(d,j) in sorted(groups.items(),key=lambda k:k[1])[:30]:print(i,tag[i],round(d,5),faces[j],np.round(m.V[i],3))
        for key in ('bow','trim'):
            geom=BVHTree.FromPolygons(m.V,[f for f,k in zip(m.F,m.K) if k not in ('frame','frameL','trim','bow')])
            ds=sorted([(geom.find_nearest(m.V[i])[3],i) for i,k in tag.items() if k==key])
            print(key,ds[:6])
    if 'export' in args or full:
        import glbio
        glbio.write(body)
        import audit
    if 'sheet' in args or 'moments' in args or full:
        import glbio
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc=bpy.context.scene
        sc.render.fps=24
        bpy.ops.import_scene.gltf(filepath=root+'/'+glbio.target,bone_heuristic='BLENDER')
        rig=next(o for o in sc.objects if o.type=='ARMATURE')
        body=next(o for o in sc.objects if o.type=='MESH')
        me=body.data;mat=me.materials[0]
        im=next(n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE')
        im.select=True;mat.node_tree.nodes.active=im
        assert tuple(im.image.size)==(1024,1024)
        rest=np.array([v.co[:] for v in me.vertices])
        if 'moments' in args:
            increments=[('walk',5,151,28),('walk',13,146,28),('wave',27,16,3),('wave',23,10,5),('fish',5,49,7),('fish',63,48,9),('pick',9,40,0),('sit',25,-26,9),('cheer',11,-18,7),('cheer',25,14,2)]
            for i,(a,t,d,b) in enumerate(increments):
                display(pose(a,t),d,b,((i%5-2)*1.36,0,(.5-i//5)*1.96),1)
            body.hide_render=True
            render('tmp/moments.png',1640,952,(0,-6,0),6.86,'TEXTURE')
        else:
            import sheet
            sheet.board(sc,body,rest,pose,display,render,root)
    if 'game' in args:
        texture('tmp/atlas.jpg')
        sc.render.engine='BLENDER_WORKBENCH'
        sc.display.render_aa='16'
        sh=sc.display.shading;sh.light='FLAT';sh.color_type='TEXTURE'
        sc.world=bpy.data.worlds.new('sky');sc.world.color=(.40,.57,.42)
        sh.background_type='WORLD'
        sc.view_settings.view_transform='Standard'
        cam=bpy.data.cameras.new('player')
        camob=bpy.data.objects.new('player',cam)
        sc.collection.objects.link(camob);sc.camera=camob
        cam.lens=44
        sc.render.resolution_x=900;sc.render.resolution_y=800;sc.render.resolution_percentage=100
        for clip,frame,dist,angle,az,ht in [('talk',13,2.5,6,9,1.022),('walk',5,6,33,154,.77),('walk',13,9,39,182,.77),('wave',41,2.5,5,-12,1.01)]:
            pose(clip,frame)
            angle,az=map(math.radians,(angle,az))
            look=Vector((0,0,ht))
            camob.location=look+dist*Vector((sin(az)*cos(angle),-cos(az)*cos(angle),sin(angle)))
            camob.rotation_euler=(look-camob.location).to_track_quat('-Z','Y').to_euler()
            sc.render.filepath=root+'/tmp/'+clip+str(frame)+'.png'
            bpy.ops.render.render(write_still=True)
