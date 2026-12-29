import bpy,json,numpy as np
from mathutils import Vector,Matrix
from math import *
def rifle():
 # studio prop, local Y is up and Z is downrange at hold.R
 parts=[];mats=[]
 for a in [(.027,.032,.037,1),(.074,.078,.082,1),(.136,.055,.025,1),(.019,.017,.016,1)]:
  m=bpy.data.materials.new('Gauge');m.diffuse_color=a
  m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=a
  m.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.66 if len(mats)<2 else .05
  mats.append(m)
 def part(x,y,z,w,h,d,mat=0,a=0,rad=False):
  if rad:bpy.ops.mesh.primitive_cylinder_add(vertices=16)
  else:bpy.ops.mesh.primitive_cube_add()
  ob=bpy.context.object
  ob.dimensions=(w,h,d);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
  ob.rotation_euler[0]=a;ob.location=(x,y,z);ob.data.materials.append(mats[mat])
  mod=ob.modifiers.new('radius','BEVEL');mod.width=min(w,h,d)*.17;mod.segments=2
  parts.append(ob)
 part(0,.069,.032,.05,.071,.218);part(0,.105,.038,.042,.018,.205,1)
 part(0,.08,.251,.048,.056,.224,2)
 part(0,.093,.42,.025,.025,.19,0,0,True);part(0,.093,.511,.034,.034,.054,1,0,True)
 part(0,.112,.347,.014,.047,.023);part(0,.14,.347,.008,.019,.008)
 part(0,.119,-.016,.024,.021,.04)
 part(0,-.009,-.007,.035,.111,.044,3,.22)
 part(0,.001,.104,.037,.154,.062,1,-.14);part(0,-.084,.123,.038,.04,.064,0,-.36)
 part(0,.065,-.151,.037,.056,.154,2,.059);part(0,.053,-.226,.04,.078,.024,3)
 part(0,.004,.037,.015,.009,.054);part(0,.016,.061,.014,.033,.011)
 for i in range(5):part(0,.082,.25+i*.019,.05,.043,.006,3)
 bpy.ops.object.select_all(action='DESELECT')
 for p in parts:p.select_set(True)
 bpy.ops.object.convert(target='MESH');bpy.ops.object.join()
 prop=bpy.context.object
 for v in prop.data.vertices:v.co=prop.matrix_world@v.co
 prop.matrix_world=Matrix.Identity(4)
 return prop
def fitting(rig,prop):
 prop.matrix_world=rig.matrix_world@rig.pose.bones['hold.R'].matrix
 bpy.context.view_layer.update()
def fit(cam,objects,angle,elev,aspect,crop=1.1):
 # use the skinned points for a tight frame
 R=cam.rotation_euler.to_matrix()
 vs=[]
 for ob in objects:
  ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
  v=np.empty(len(ev.data.vertices)*3,np.float32);ev.data.vertices.foreach_get('co',v)
  vs.append((v.reshape(-1,3)@np.array(ev.matrix_world.to_3x3()).T+np.array(ev.matrix_world.translation))@np.array(R))
 V=np.vstack(vs);center=R@Vector((V.max(0)+V.min(0))*.5)
 w,h,d=V.max(0)-V.min(0)
 cam.location=center+R@Vector([0,0,6])
 cam.data.ortho_scale=max(w/aspect,h)*crop*max(1,aspect)
def checks(import_rig,camera,action,frame,render):
 rig=import_rig('out/cv-rob-3.glb');ob=next(x for x in bpy.context.scene.objects if x.type=='MESH')
 prop=rifle()
 sc=bpy.context.scene;sc.render.engine='BLENDER_WORKBENCH';sc.render.film_transparent=True
 sc.view_settings.view_transform='Standard'
 cam=camera()
 s=sc.display.shading;s.light='STUDIO';s.color_type='TEXTURE';s.show_cavity=True;s.cavity_type='WORLD';s.show_object_outline=False
 for m in ob.data.materials:
  n=m.node_tree.nodes;n.active=next(x for x in n if x.type=='TEX_IMAGE' and 'color' in x.image.name)
 names=[]
 for k,a in enumerate(bpy.data.actions):
  names.append(a.name)
  for j,f in enumerate((.18,.52,.86)):
   action(rig,a,f);fitting(rig,prop)
   an=[-48,32,118][j]
   frame(cam,an,7);fit(cam,[ob,prop],an,7,.8)
   render('pose%d_%d'%(k,j),224,280)
 json.dump(names,open('tmp/poses.json','w'))
