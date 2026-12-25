import bpy,os,sys
from mathutils import Euler, Matrix, Vector
from math import radians,pi
import numpy as np
def scene(w,h,span,path,painted=True):
    s=bpy.context.scene
    s.render.engine='BLENDER_WORKBENCH'
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100
    sh=s.display.shading
    sh.light='FLAT' if painted else 'STUDIO'
    sh.color_type='TEXTURE' if painted else 'SINGLE'
    sh.show_shadows=False
    sh.show_cavity=not painted;sh.show_specular_highlight=False
    sh.show_object_outline=False
    s.display.render_aa='8'
    s.view_settings.view_transform='Standard'
    s.world=bpy.data.worlds.new('wash')
    s.world.color=(.19,.181,.171)
    s.render.film_transparent=False
    s.render.image_settings.file_format='PNG';s.render.filepath=os.path.abspath(path)
    data=bpy.data.cameras.new('proof');data.type='ORTHO';data.ortho_scale=span
    camera=bpy.data.objects.new('proof',data);s.collection.objects.link(camera)
    camera.location=(0,-40,0);camera.rotation_euler=(pi/2,0,0)
    s.camera=camera
    return s
def show(ob,x,z,turn=0,pitch=0,scale=1,cen=(0,0,2.1),pos=None):
    dup=bpy.data.objects.new('proof',ob.data if pos is None else ob.data.copy())
    if pos is not None:
        dup.data.vertices.foreach_set('co',pos.astype('f').ravel())
        dup.data.update()
    bpy.context.collection.objects.link(dup)
    R=Euler((radians(pitch),0,0)).to_matrix()@Euler((0,0,radians(turn))).to_matrix()
    dup.rotation_euler=R.to_euler();dup.scale=(scale,)*3
    dup.location=Vector((x,0,z))-scale*(R@Vector(cen))
    return dup
def render(obs):
    for ob in obs:ob.hide_render=True
    flat='fast' not in sys.argv
    scene(1940,1000,18.2,'tmp/view.png',flat)
    for i,ob in enumerate(obs):
        for j,turn in enumerate([0,-90,180,-38]):
            show(ob,4.55*(j-1.5),2.29*(1-2*i),turn,0 if j!=3 else -5,1,(0,-.48 if j==1 and i==0 else 0,2.1))
    bpy.ops.render.render(write_still=True)

def portraits(obs):
    """Pair both temples with their reverse and a player's view of the chin."""
    import bmesh
    for ob in obs:ob.hide_render=True
    painted='fast' not in sys.argv
    scene(1800,930,4.26,'tmp/heads.png' if painted else 'tmp/clay.png',painted)
    for i,(form,angle,tilt) in enumerate([(0,0,0),(0,-45,0),(0,-90,0),(0,-135,0),
                                        (1,180,0),(1,105,0),(1,43,-18),(1,0,-18)]):
        x=(i%4-1.5)*1.065;z=(.5-i//4)*1.1
        obj=show(obs[form],x,z,angle,tilt,1,(0,-.522,3.788))
        obj.data=obj.data.copy()
        bm=bmesh.new();bm.from_mesh(obj.data)
        R=obj.rotation_euler.to_matrix()
        for n,offset in [((1,0,0),.53),((-1,0,0),.53),((0,0,-1),.55)]:
            bmesh.ops.bisect_plane(bm,geom=[*bm.verts,*bm.edges,*bm.faces],
                 plane_co=Vector((0,-.522,3.788))+R.transposed()@Vector(n)*offset,
                 plane_no=R.transposed()@Vector(n),clear_outer=True)
        bm.to_mesh(obj.data);bm.free()
    bpy.ops.render.render(write_still=True)

def poses(ms,obs,geometry):
    from moves import sample,test_pose,skin,Pose
    from mathutils.bvhtree import BVHTree
    from collections import Counter
    for ob in obs:ob.hide_render=True
    scene(1800,1760,27,'tmp/motion.png',True)
    geom=[geometry(m,o) for m,o in zip(ms,obs)]
    tests=[('idle',0,-30),('walk',0,-39),('walk',13,-50),('walk',34,43),('float',24,-5),('raise',0,-16),('floor',0,-31),('level',0,0),('lift',0,0),('flight',0,-10),('spindle',0,0),(.7,0,0),(.4,0,0),(.4,0,-81),('float',64,-66)]
    for i,(name,time,turn) in enumerate(tests):
        index=int(name in ['flight','spindle','float'])
        P,N,F,W,ids,lab,uv=geom[index]
        if type(name)==float:
            f=Pose();f.gut(scales=(name,)*3)
        else:f=sample(name,time) if name in ('walk','idle','float') else test_pose(name)
        pos=skin(P,W,f)
        tree=BVHTree.FromPolygons(pos.tolist(),F.tolist(),all_triangles=True)
        hits=[(a,b) for a,b in tree.overlap(tree) if a<b and not set(F[a])&set(F[b])]
        stats=Counter('-'.join(sorted([lab[a],lab[b]])) for a,b in hits)
        print(name,time,'min z',round(pos[:,2].min(),3),'hits',len(hits),stats.most_common(8))
        show(obs[index],(i%4-1.5)*6.69,6.25*(1.5-i//4),turn,0,.77 if name in ('level','flight') else 1,(0,-.2,2.85 if name=='raise' else 2.14),pos)
    bpy.ops.render.render(write_still=True)

def game(obs):
    s=scene(1000,700,1,'tmp/play.png')
    cam=s.camera;cam.data.type='PERSP'
    cam.data.lens=24
    for i,ob in enumerate(obs):
        for o in obs:o.hide_render=True
        ob.hide_render=False
        for y in [5.1,14.,3.6]:
            x=0 if y>4 else -2.2
            cam.location=(x,-y,1.8)
            cam.rotation_euler=(Vector((0,-.39,2.04))-cam.location).to_track_quat('-Z','Y').to_euler()
            s.render.filepath=os.path.abspath(f'tmp/play{i}-{int(y)}.png')
            bpy.ops.render.render(write_still=True)
