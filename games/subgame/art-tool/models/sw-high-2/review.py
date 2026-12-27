# Read the actual exported GLBs into an empty Blender, then photograph them with flat emission.
clear()
from mathutils.bvhtree import BVHTree
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=3
scene.cycles.max_bounces=0
scene.cycles.use_denoising=False
scene.cycles.use_adaptive_sampling=False
scene.view_settings.view_transform='Standard'
scene.world=bpy.data.worlds.new('Paper')
scene.world.color=(.69,.648,.578)
scene.render.image_settings.file_format='PNG'
scene.render.resolution_percentage=100
cam=bpy.data.cameras.new('Check')
cam.type='ORTHO'
co=bpy.data.objects.new('Check',cam)
scene.collection.objects.link(co)
scene.camera=co
co.location=(0,0,20)
def series(target,names,views,wide,high,width):
    dx=2.25;dy=dx*high/wide
    w=dx*len(views);h=dy*len(names)
    cam.ortho_scale=w
    scene.render.resolution_x=width
    scene.render.resolution_y=round(width*h/w)
    for j,name in enumerate(names):
        bpy.ops.import_scene.gltf(filepath=str(out/('sw-'+name+'.glb')))
        part=bpy.context.selected_objects[0]
        ob=part.data
        coords=[v.co.copy() for v in ob.vertices]
        tr=[list(p.vertices) for p in ob.polygons]
        tree=BVHTree.FromPolygons(coords,tr,all_triangles=True)
        clashes=[(a,b) for a,b in tree.overlap(tree) if a<b and not(set(tuple(coords[t]) for t in tr[a]) & set(tuple(coords[t]) for t in tr[b]))]
        print('CHECK',name,'overlaps',len(clashes),clashes[:12])
        mat=ob.materials[0]
        nt=mat.node_tree
        image=next(node for node in nt.nodes if node.type=='TEX_IMAGE')
        em=nt.nodes.new('ShaderNodeEmission')
        nt.links.new(image.outputs[0],em.inputs['Color'])
        nt.links.new(em.outputs[0],next(node for node in nt.nodes if node.type=='OUTPUT_MATERIAL').inputs[0])
        for i,v in enumerate(views):
            v=Vector(v).normalized()
            obj=bpy.data.objects.new(name,ob)
            scene.collection.objects.link(obj)
            rot=v.to_track_quat('Z','Y').inverted().to_matrix()
            pts=np.array([rot@p for p in coords])
            s=min(dx*.93/max(.0001,np.ptp(pts[:,0])),dy*.89/max(.0001,np.ptp(pts[:,1])))
            center=Vector((pts.min(0)+pts.max(0))*.5)
            pos=Vector((dx*(.5+i)-w/2,h/2-dy*(.5+j),0))-center*s
            obj.matrix_world=Matrix.Translation(pos)@rot.to_4x4()@Matrix.Scale(s,4)
        bpy.data.objects.remove(part,do_unlink=True)
    scene.render.filepath=str(root/'tmp'/target)
    bpy.ops.render.render(write_still=True)
if 'detail' in args:
    series('detail.png',[a for a in args if a not in ['detail','build']],[(.24,-1,.19),(-.28,1,-.12),(.9,-.53,.15)],525,376,1794)
else:
    series('review.png',[n for n,*_ in models],[(0,-1,0),(0,1,0),(.01,-.02,1),(1,.01,0),(.7,-1,-.61)],385,215,1925)
