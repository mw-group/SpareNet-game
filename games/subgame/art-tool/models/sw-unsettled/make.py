"""Run with node blender.mjs make.py."""
import os,sys
sys.path.insert(0,os.getcwd())
import bpy,bmesh
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from form import *
from pathlib import Path
import struct,json
from time import perf_counter
start=perf_counter()
def log(*args):print('%.1f'%(perf_counter()-start),*args,flush=True)
def geometry(m):
    bm=bmesh.new()
    zones=list(dict.fromkeys(m.zone))
    region=bm.faces.layers.int.new('region')
    original=bm.verts.layers.int.new('source')
    verts=[]
    for j,p in enumerate(m.p):
        a=bm.verts.new(p);a[original]=j;verts.append(a)
    bridges={idx:points[:4] for idx,start,points in m.lift}
    skip=set(q for idx,start,points in m.lift for q in range(start,start+6))
    for i,f in enumerate(m.face):
        if i in skip:continue
        if i in bridges:f=bridges[i]
        q=bm.faces.new([verts[j] for j in f]);q[region]=1+zones.index(m.zone[i]) if i not in bridges else 10000+i
    bmesh.ops.delete(bm,geom=[x for x in bm.verts if not x.link_faces],context='VERTS')
    for e in bm.edges:e.seam=tuple(sorted(p[original] for p in e.verts)) in m.seam
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    log('surface',len(bm.verts),'manifold issues',sum(not e.is_manifold for e in bm.edges),'volume',bm.calc_volume(signed=True))
    mesh=bpy.data.meshes.new('body')
    bm.to_mesh(mesh);bm.free()
    ob=bpy.data.objects.new('body',mesh)
    bpy.context.collection.objects.link(ob)
    ob.select_set(True);bpy.context.view_layer.objects.active=ob
    mesh.uv_layers.new(name='Paint')
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.unwrap(method='ANGLE_BASED',margin=.001)
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.average_islands_scale()
    bpy.ops.object.mode_set(mode='OBJECT')
    uv=mesh.uv_layers.active.data
    for po in mesh.polygons:
        name=zones[(mesh.attributes['region'].data[po.index].value-1)%len(zones)]
        if name=='head':
            for li in po.loop_indices:uv[li].uv*=1.51
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.uv.pack_islands(rotate=True,margin=.005,shape_method='AABB')
    bpy.ops.object.mode_set(mode='OBJECT')
    bm=bmesh.new();bm.from_mesh(mesh)
    uv=bm.loops.layers.uv.active
    original=bm.verts.layers.int['source'];region=bm.faces.layers.int['region']
    vs={a[original]:a for a in bm.verts}
    for f in bm.faces:
        for corner in f.loops:corner[uv].uv.y*=.915
    for j,(idx,start,pts) in enumerate(m.lift):
        q=next(f for f in bm.faces if f[region]==10000+idx)
        a,b,c,d,e,f,g=pts
        reverse=any(l.vert[original]==b and l.link_loop_next.vert[original]==a for l in q.loops)
        bm.faces.remove(q)
        for key in [e,f,g]:
            vs[key]=bm.verts.new(m.p[key]);vs[key][original]=key
        # Each curling edge opens into a six-sided fan and a folded return
        xy={a:(1,47),e:(10,28),f:(28,28),b:(39,47),c:(32,76),d:(6,76),g:(20,52)}
        for fi in [idx,*range(start,start+6)]:
            tri=m.face[fi];tri=tri[::-1] if reverse else tri
            face=bm.faces.new([vs[x] for x in tri])
            face[region]=zones.index(m.zone[fi])+1
            for l in face.loops:
                key=l.vert[original]
                u,w=xy[key]
                if fi==idx and key in (a,b):u,w=(3 if key==a else 36,1)
                if reverse:u=39-u
                l[uv].uv=((584.13+48.25*j+u)/1024,(943.11+w)/1024)
    log('complete volume',bm.calc_volume(signed=True),'manifold issues',sum(not e.is_manifold or not e.is_contiguous for e in bm.edges))
    bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
    bm.normal_update();bm.to_mesh(mesh)
    mesh.update()
    bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
    tr=BVHTree.FromBMesh(bm)
    hit=[(i,j) for i,j in tr.overlap(tr) if i<j and not set(bm.faces[i].verts)&set(bm.faces[j].verts)]
    tight=[]
    src=bm.verts.layers.int['source']
    for a in bm.verts:
        for p,n,i,d in tr.find_nearest_range(a.co,.006):
            if n.dot(a.normal)<.6 or a in bm.faces[i].verts or any(x.other_vert(a) in bm.faces[i].verts for x in a.link_edges):continue
            tight.append((a[src],[x[src] for x in bm.faces[i].verts],round(d,4)))
    log('rest crossings',len(hit),[[[v[src] for v in bm.faces[q].verts] for q in h] for h in hit[:8]],'close',len(tight),tight[:10])
    bm.free()
    ids=np.array([v.value for v in mesh.attributes['source'].data])
    F=np.array([p.vertices[:] for p in mesh.polygons])
    S=np.array([zones[x.value-1] for x in mesh.attributes['region'].data])
    N=np.array([v.normal[:] for v in mesh.vertices])
    UV=np.array([u.uv[:] for u in mesh.uv_layers.active.data]).reshape(-1,3,2)
    from audituv import layout
    UV=layout(F,UV,S,ids)
    mesh.uv_layers.active.data.foreach_set('uv',UV.astype('f').ravel())
    mesh.update()
    areas=(UV[:,1,0]-UV[:,0,0])*(UV[:,2,1]-UV[:,0,1])-(UV[:,1,1]-UV[:,0,1])*(UV[:,2,0]-UV[:,0,0])
    log('triangles',len(F),'UV area',round(sum(abs(areas))/2,3),'folds',sum(areas<0),ids[F[areas<0]][:8])
    for n in bones:ob.vertex_groups.new(name=n)
    for j,index in enumerate(ids):
        for n,w in m.w[index].items():ob.vertex_groups[n].add([j],float(w),'REPLACE')
    for p in mesh.polygons:p.use_smooth=True
    for attr in ['source','region']:mesh.attributes.remove(mesh.attributes[attr])
    np.savez('tmp/cut.npz',ids=ids,F=F,N=N,S=S,UV=UV)
    return ob,ids,F,N,S,UV

def bake(m,ids,F,N,S,UV):
    size=1024
    image=bpy.data.images.load(os.path.abspath('concept.png'))
    data=np.empty(1536*1024*4,dtype=np.float32)
    image.pixels.foreach_get(data)
    img=(data.reshape(1024,1536,4)[::-1,:,:3]@np.array([.27,.61,.12]))*255
    face=bpy.data.images.load(os.path.abspath('sixty.png'))
    w,h=face.size
    buf=np.empty(4*w*h,dtype=np.float32)
    face.pixels.foreach_get(buf)
    faces=buf.reshape(h,w,4)[::-1,:,:3]@np.array([.27,.61,.12])*255
    new=bpy.data.images.load(os.path.abspath('old_river.png'))
    new.pixels.foreach_get(data)
    river=(data.reshape(1024,1536,4)[::-1,:,:3]@np.array([.27,.61,.12]))*255
    from atlas import paint
    canvas=paint(m,ids,F,N,S,UV,img,faces,river)
    tex=bpy.data.images.new('Ash and loam',width=size,height=size,alpha=False)
    tex.pixels.foreach_set(np.dstack((np.clip(canvas/255,0,1),np.ones((size,size)))).astype('f').ravel())
    tex.file_format='JPEG';tex.filepath_raw=os.path.abspath('tmp/silt.jpg')
    tex.save(quality=98)
    mat=bpy.data.materials.new('Silt')
    mat.use_nodes=True
    nodes=mat.node_tree.nodes
    source=nodes.new('ShaderNodeTexImage');source.image=tex
    bs=nodes.get('Principled BSDF')
    bs.inputs['Roughness'].default_value=1
    mat.node_tree.links.new(source.outputs['Color'],bs.inputs['Base Color'])
    return mat

def rig(ob):
    bpy.ops.object.select_all(action='DESELECT')
    name='sw-unsettled'
    rig=bpy.data.objects.new(name,bpy.data.armatures.new(name))
    bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active=rig;rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for n,(parent,p,q) in bones.items():
        bone=rig.data.edit_bones.new(n)
        bone.head=p;bone.tail=q
        bone.align_roll(Vector((0,0,1) if n.startswith(('root','foot')) else (0,-1,0)))
        if parent:bone.parent=rig.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    ob.parent=rig;ob.modifiers.new(name,'ARMATURE').object=rig
    sc=bpy.context.scene;sc.render.fps=30;sc.frame_start=0;sc.frame_end=150
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=os.path.abspath('tmp/base.glb'),export_format='GLB',export_animations=False,export_yup=True,export_image_format='JPEG',export_jpeg_quality=98,export_skins=True,export_attributes=False,export_normals=True,export_texcoords=True,export_all_influences=False,export_rest_position_armature=True)
    np.save('tmp/basis.npy',np.array([b.matrix_local.to_3x3() for n in bones for b in [rig.data.bones[n]]]))
    return rig

def views(ob):
    scene=bpy.context.scene
    scene.render.engine='BLENDER_WORKBENCH'
    scene.display.shading.light='FLAT';scene.display.shading.color_type='TEXTURE'
    scene.display.shading.show_object_outline=False
    scene.display.shading.show_specular_highlight=False
    scene.view_settings.view_transform='Standard'
    scene.render.resolution_percentage=100
    scene.render.resolution_x=2200;scene.render.resolution_y=1760
    scene.render.image_settings.file_format='PNG'
    cam=bpy.data.cameras.new('view');cam.type='ORTHO';cam.ortho_scale=4.68
    obj=bpy.data.objects.new('camera',cam);scene.collection.objects.link(obj)
    obj.location=(0,-10,1.8);obj.rotation_euler.x=pi/2;scene.camera=obj
    scene.world=bpy.data.worlds.new('studio')
    scene.world.color=(.34,.32,.29)
    scene.display.shading.background_type='WORLD'
    ob.hide_render=True
    for j,r in enumerate([0,90,180,-34,45,135,225,270]):
        n=bpy.data.objects.new('study',ob.data);scene.collection.objects.link(n)
        n.location.x=1.15*(j%4-1.5);n.location.z=1.845 if j<4 else .025
        n.rotation_euler.z=math.radians(r)
    scene.render.filepath=os.path.abspath('tmp/rotation.png')
    bpy.ops.render.render(write_still=True)

if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    m=model();ob,*cut=geometry(m)
    ob.data.materials.append(bake(m,*cut))
    log('painted')
    armature=rig(ob)
    import perform
    perform.publish(armature)
    log('export')
    views(ob);log('complete')
