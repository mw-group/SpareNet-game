from math import *
from mathutils import Matrix,Vector
import bpy
# In the bind pose the socket faces along +Z. This prop is for motion review only.
def rifle():
 vv=[];ff=[];ids=[]
 def loft(profile,w,m):
  a=len(vv);n=len(profile)
  for d in [-1,1]:
   for u,z in profile:vv.append((w*d*.0005,-z*.001,u*.001))
  ff.extend([list(range(a,a+n))[::-1],list(range(a+n,a+2*n))]);ids.extend([m,m])
  for i in range(n):
   j=(i+1)%n;ff.append([a+i,a+j,a+j+n,a+i+n]);ids.append(m)
 def barrel(x1,x2,h,r,m):
  a=len(vv)
  for x in [x1,x2]:
   for i in range(12):
    t=i*pi/6;vv.append((r*sin(t)*.001,-(h+r*cos(t))*.001,x*.001))
  for i in range(12):
   j=(i+1)%12;ff.append([a+i,a+j,a+j+12,a+i+12]);ids.append(m)
  ff.extend([list(range(a,a+12))[::-1],list(range(a+12,a+24))]);ids.extend([m,m])
 loft([(-255,0),(-117,32),(-62,33),(-62,79),(-143,82),(-175,78),(-246,78)],39,1)
 loft([(-257,-9),(-245,-8),(-236,82),(-251,82)],44,0)
 loft([(-77,26),(-70,86),(-43,94),(103,92),(128,71),(128,36),(80,30),(0,26)],47,0)
 loft([(-67,58),(116,58),(104,75),(-60,78)],52,2)
 loft([(-54,-62),(-13,-64),(18,31),(-25,33)],30,1)
 loft([(36,39),(50,-48),(69,-102),(129,-84),(106,-37),(99,39)],30,2)
 for x in (54,65,76,87):
  loft([(x,20),(x+6,21),(x+26,-75),(x+21,-77)],33,0)
 barrel(90,406,74,11,2);barrel(401,447,74,15,0)
 loft([(119,41),(262,48),(287,67),(282,88),(130,89)],50,1)
 for x in [143,163,183,203,223,243]:loft([(x,68),(x+11,68),(x+11,80),(x,80)],52,0)
 loft([(275,59),(303,63),(309,117),(298,117),(281,89)],19,0)
 loft([(-47,91),(-10,92),(-16,117),(-38,117)],26,0)
 for x in [129,270,322,375,405]:barrel(x,x+8,74,14,0)
 mesh=bpy.data.meshes.new('ReviewProp');mesh.from_pydata(vv,[],ff)
 prop=bpy.data.objects.new('rifle',mesh);bpy.context.scene.collection.objects.link(prop)
 for i,c in enumerate([(.031,.037,.042,1),(.118,.052,.025,1),(.069,.074,.072,1)]):
  m=bpy.data.materials.new('fitting');m.diffuse_color=c;m.roughness=.45;m.metallic=.65 if i!=1 else .12
  m.use_nodes=True;shader=m.node_tree.nodes.get('Principled BSDF')
  shader.inputs['Base Color'].default_value=c
  shader.inputs['Metallic'].default_value=m.metallic
  shader.inputs['Roughness'].default_value=.5
  mesh.materials.append(m)
 for p,k in zip(mesh.polygons,ids):p.material_index=k
 mod=prop.modifiers.new('radius','BEVEL');mod.width=.0026;mod.segments=2
 return prop
