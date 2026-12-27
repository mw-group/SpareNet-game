# Pictures: poses of hero-drink.glb with the bottle, seen from behind (a little from his left) and from his left side. No window.
import bpy, math, json, sys, os
from mathutils import Matrix, Vector, Quaternion
G='/Users/vinson/Documents/workspace/metaware/SpareNet/game/games/subgame/'; D=G+'art-tool/models/sw-flask/belt/'; job=json.load(open(D+'job.json'))
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.fps=60
bpy.ops.import_scene.gltf(filepath=D+'hero-drink.glb' if job.get('hero') is None else job['hero']); arm=next(o for o in sc.objects if o.type=='ARMATURE'); base=list(sc.objects)
def pick(body): return [o for o in base if o.type=='MESH' and '~' not in o.name and not o.name.startswith(('Icosphere','sw-')) and (o.name.startswith(('sword','part-head','part-hands')) or o.name.startswith('robe' if body=='robe' else 'part'))]
def load(path,names=None):
    old=set(sc.objects); bpy.ops.import_scene.gltf(filepath=path); new=[o for o in sc.objects if o not in old]; r=[(o.name.split('.')[0],o.data,o.matrix_world.copy()) for o in new if o.type=='MESH']; base.extend(new); return r
fl=load(D+'sw-flask.glb')
def gripto(d,o): # further down the forearm, further off its back: from the hand's axes to those of gripL
    q=json.load(open(D+'gripq.json')); return Quaternion((q[3],q[0],q[1],q[2])).inverted()@Vector((-o,-d,0))
cache={}
def thing(n):
    if n not in cache: cache[n]=[q for q in load(G+'soulwork/assets/models/%s.glb'%n) if '~' not in q[0] and q[0] not in('open','shards','print')]
    return cache[n]
for s in job['shots']:
    if s.get('shield'): thing(s['shield'].get('name','lid'))
    if s.get('right'): thing(s['right'])
for t in list(arm.animation_data.nla_tracks): arm.animation_data.nla_tracks.remove(t)
def act(n): return next(a for a in bpy.data.actions if a.name==n or a.name.startswith(n+'_'))
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1))); Ci=C.inverted()
def mat(p,q): return Matrix.Translation(Vector(p))@Quaternion((q[3],q[0],q[1],q[2])).to_matrix().to_4x4()
sits=json.load(open(D+'sits.json')); R=bpy.context.scene
inv={b.name:None for b in arm.data.bones}
W=job.get('wide',1.5); V=job['views']; put=[]
yaws={'back':math.radians(155),'side':math.radians(80),'front':math.radians(25),'rear':math.radians(180)}
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
sc.render.engine='BLENDER_WORKBENCH'; s_=sc.display.shading; s_.light='FLAT'; s_.color_type='TEXTURE'; w=bpy.data.worlds.new('w'); w.color=(.5,.49,.46); sc.world=w; s_.background_type='WORLD'; sc.view_settings.view_transform='Standard'
import numpy as np
for vi,view in enumerate(V):
    yaw=yaws[view]; right=Vector((math.cos(yaw),math.sin(yaw),0)); made=[]; spots=[]
    for i,s in enumerate(job['shots']):
        for p in arm.pose.bones: p.matrix_basis=Matrix.Identity(4)
        a=act(s['clip']); arm.animation_data.action=a
        if hasattr(arm.animation_data,'action_slot') and a.slots: arm.animation_data.action_slot=a.slots[0]
        f=s['t']*60; sc.frame_set(int(f),subframe=f%1); dg=bpy.context.evaluated_depsgraph_get(); av=arm.evaluated_get(dg); T=Matrix.Translation(right*(i*W))
        for o in pick(s.get('body','part')):
            if s.get('right') and o.name.startswith('sword'): continue
            e=o.evaluated_get(dg); c=bpy.data.objects.new('c',bpy.data.meshes.new_from_object(e,depsgraph=dg)); c.matrix_world=T@e.matrix_world; made.append(c)
        # the importer keeps the axes of a gltf node in its pose bones; the world is turned to z up
        def node(b): return T@av.matrix_world@av.pose.bones[b].matrix
        bone,key=('gripL','hand') if s.get('in')=='hand' else ('skirtB','hip'); M=node(bone)@mat(*sits[key])@Ci
        hide=set(['flask' if s.get('dry') else 'dry','salt']+['knot%d'%k for k in range(s.get('knots',4)+1,11)]+([] if key=='hip' else ['sling']))
        for n,d,mw in fl:
            if n in hide: continue
            c=bpy.data.objects.new('t',d); c.matrix_world=M@mw; made.append(c)
        spots.append(M.translation.copy())
        if s.get('right'):
            for n,d,mw in thing(s['right']): c=bpy.data.objects.new('r',d); c.matrix_world=node('gripR')@Ci@mw; made.append(c)
        if s.get('shield'):
            q=s['shield']; H=node('gripL')@Matrix.Translation(Vector(q.get('at',[0,0,0]))+gripto(q.get('lower',0),q.get('out',0)))@Matrix.Rotation(math.radians(q['turn'][2]),4,'Z')@Matrix.Rotation(math.radians(q['turn'][0]),4,'X')@Matrix.Rotation(math.radians(q['turn'][1]),4,'Y')@Ci
            for n,d,mw in thing(q.get('name','lid')): c=bpy.data.objects.new('s',d); c.matrix_world=H@mw; made.append(c)
    for c in made: sc.collection.objects.link(c)
    for o in base: o.hide_render=True
    co.rotation_euler=(math.radians(80),0,yaw); bk=co.rotation_euler.to_matrix()@Vector((0,0,1)); n=len(job['shots'])
    def shoot(name,at,scale,x,y): cam.ortho_scale=scale; co.location=at+bk*30; sc.render.resolution_x=x; sc.render.resolution_y=y; sc.render.filepath=D+name; bpy.ops.render.render(write_still=True)
    if job.get('near'): 
        for i,p in enumerate(spots): shoot('n-%d-%d.png'%(vi,i),p,job['near'],400,400)
    shoot(job.get('name','v')+'-%d.png'%vi,right*((n-1)/2*W)+Vector((0,0,.95)),n*W,n*400,int(2.0/W*400))
    for c in made: bpy.data.objects.remove(c)
