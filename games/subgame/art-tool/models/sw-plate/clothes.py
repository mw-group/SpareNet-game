# Pictures of the page _souls/clothes.html: the hero as he is now and in the plates, same moment, same eye. Workbench, no window.
import bpy, math, os, sys
from mathutils import Matrix, Vector
G='/Users/vinson/Documents/workspace/metaware/SpareNet/game/'; S=G+'games/subgame/'; B=S+'art-tool/build/'; OUT=G+'dist/_souls/clothes/'; os.makedirs(OUT,exist_ok=True)
ONLY=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
SHOTS=[('ready',.5,172,3.4,'sl'),('ready',.5,12,3.4,'sl'),('ready',.5,90,3.4,'sl'),('run',.2,125,3.6,'sl'),('run',.45,200,3.6,'sl'),('roll',.25,60,3.2,'sl'),('roll',.5,60,3.4,'sl'),('light1',.4,50,3.8,'sl'),('heavy',.75,50,3.9,'sl'),('great-light1',.55,30,4.4,'r'),('drink',.62,40,3.4,'slh'),('climb',.3,160,3.8,''),('rest',0,40,3.4,'sl')]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.fps=60
def load(p):
    old=set(sc.objects); bpy.ops.import_scene.gltf(filepath=p); return [o for o in sc.objects if o not in old]
objs=load(S+'soulwork/assets/models/hero.glb'); arm=next(o for o in objs if o.type=='ARMATURE')
for t in list(arm.animation_data.nla_tracks): arm.animation_data.nla_tracks.remove(t)
P={o.name.split('.')[0]:o for o in objs if o.type=='MESH' and o.name.startswith('part-') and '~' not in o.name}
new=load(B+'codex-model/sw-plate/out/sw-plate.glb'); objs+=new
for o in new:
    if o.type=='MESH' and o.name.startswith('plate-'):
        P[o.name]=o
        for m in o.modifiers:
            if m.type=='ARMATURE': m.object=arm
print(sorted(P))
def tool(p,names=None):
    n=load(p); objs.extend(n); return [(o.data,o.matrix_world.copy()) for o in n if o.type=='MESH' and not o.name.startswith('Icosphere') and (names is None or o.name in names)]
T={'s':tool(B+'sw-third/sw-sword.glb'),'l':tool(B+'sw-third/sw-lid.glb'),'r':tool(B+'sw-third/sw-greatrule.glb')}
F=S+'soulwork/assets/models/flask.glb'; T['b']=tool(F,['full','full-cord']); T['h']=tool(F,None)[:0] or [d for d in T['b'] if 'cord' not in d[0].name]
RX=lambda d:Matrix.Rotation(math.radians(d),4,'X'); UP=RX(-90)
RZ=lambda d:Matrix.Rotation(math.radians(d),4,'Z'); RY=lambda d:Matrix.Rotation(math.radians(d),4,'Y')
BEAR=lambda x,y,z,p=(0,0,0):Matrix.Translation(p)@RZ(z)@RX(x)@RY(y)
HOW={'roll':BEAR(45,0,0),'drink':BEAR(63,90,0,(.095,-.155,-.305)),'ready':BEAR(-90,90,0),'run':BEAR(-90,90,0)}  # as BEARING in soulwork/figure.ts
BELT=Matrix.Translation((.125,.0789,.0526))@RX(176); FING=Matrix.Translation((0,.0059,.0116))@RX(-27)
for o in objs: o.hide_render=True
mat=bpy.data.materials.new('g'); mat.diffuse_color=(.17,.165,.155,1); bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=.75,depth=.01,location=(0,0,-.006)); bpy.context.object.data.materials.append(mat)
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; cam.sensor_fit='VERTICAL'; cam.angle=math.radians(36)
sc.render.engine='BLENDER_WORKBENCH'; sh=sc.display.shading; sh.light='FLAT'; sh.color_type='TEXTURE'; w=bpy.data.worlds.new('w'); w.color=(.3,.29,.27); sc.world=w; sh.background_type='WORLD'; sc.view_settings.view_transform='Standard'
sc.render.resolution_x=570; sc.render.resolution_y=720; sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=88
def act(name):
    for a in bpy.data.actions:
        if a.name==name or a.name.startswith(name+'_'): return a
    raise SystemExit('no clip '+name)
SL=[('head','part-head'),('body','part-body'),('arms','part-hands'),('legs','part-legs')]
def shot(clip,t,back,D,held,plates,out):
    if ONLY and out not in ONLY: return
    for p in arm.pose.bones: p.matrix_basis=Matrix.Identity(4)
    a=act(clip); arm.animation_data.action=a
    if a.slots: arm.animation_data.action_slot=a.slots[0]
    f=t*60; sc.frame_set(int(f),subframe=f%1); dg=bpy.context.evaluated_depsgraph_get(); av=arm.evaluated_get(dg); made=[]
    for s,part in SL:
        e=P['plate-'+s if s in plates else part].evaluated_get(dg); c=bpy.data.objects.new('c',bpy.data.meshes.new_from_object(e,depsgraph=dg)); c.matrix_world=e.matrix_world; made.append(c)
    for bone,k,at in [('gripR','s',None),('gripL','l',HOW.get(clip,BEAR(0,0,-45))),('gripR','r',None),('gripL','h',FING),('skirtB','b',BELT)]:
        if k!='b' and k not in held or k=='b' and 'h' in held: continue
        for data,mw in T[k]:
            c=bpy.data.objects.new('t',data); c.matrix_world=av.matrix_world@av.pose.bones[bone].matrix@(at or Matrix.Identity(4))@UP@mw; made.append(c)
    for c in made: sc.collection.objects.link(c)
    r=math.radians(back); co.location=(-math.sin(r)*D,-math.cos(r)*D,1.75); d=Vector((0,0,1.42 if D<2 else .92))-co.location; co.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=OUT+out; bpy.ops.render.render(write_still=True)
    for c in made: bpy.data.objects.remove(c)
ALL=['head','body','arms','legs']
for i,(c,t,b,D,h) in enumerate(SHOTS):
    shot(c,t,b,D,h,[],'%02d-a.jpg'%i); shot(c,t,b,D,h,ALL,'%02d-b.jpg'%i)
for i,s in enumerate(ALL): shot('ready',.5,25,3.4,'sl',[s],'one-%d.jpg'%i)
for i,b in enumerate((12,60,172,220)): shot('ready',.5,b,1.5,'sl',ALL,'near-%d.jpg'%i)
print('all pictures done')
