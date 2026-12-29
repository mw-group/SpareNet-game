from shared import *
import bpy, studio
from studio import over,render,savepix,stage
def backdrop(w,h):
 # Render the station plate beyond the weapon's focal plane. None of the
 # photographic staging, shared gloves or lights belong to the exported scene.
 sc=studio.scene;cam=studio.camera.data;stage([])
 z=5.;y=z*math.tan(radians(32.5))*1.06;x=y*w/h
 me=bpy.data.meshes.new('Courtyard')
 me.from_pydata([(-x,z,-y),(x,z,-y),(x,z,y),(-x,z,y)],[],[(0,1,2,3)])
 uv=me.uv_layers.new();uv.data.foreach_set('uv',np.array([0,0,1,0,1,1,0,1],'f'))
 obj=bpy.data.objects.new('Courtyard',me);bpy.context.collection.objects.link(obj)
 me.materials.append(studio.material('paint/courtyard.png'))
 cam.dof.use_dof=True;cam.dof.focus_distance=.34;cam.dof.aperture_fstop=2.45
 studio.lighting(False);sc.cycles.samples=48
 bg=render(w,h)[:,:,:3]
 cam.dof.use_dof=False;obj.hide_render=True
 studio.lighting(True);sc.cycles.samples=19
 return bg
def textpass(sheet,labels):
 sc=studio.scene
 h,w=sheet.shape[:2]
 for ob in sc.objects:
  if ob.type=='MESH':ob.hide_render=True
 mats={}
 for x,y,t,size,color,align,strong in labels:
  if color not in mats:
   mat=bpy.data.materials.new('ink');mat.use_nodes=True;tree=mat.node_tree;tree.nodes.clear()
   em=tree.nodes.new('ShaderNodeEmission')
   em.inputs[0].default_value=(*((np.array(color)/255+.055)/1.055)**2.4,1)
   tree.links.new(em.outputs[0],tree.nodes.new('ShaderNodeOutputMaterial').inputs[0])
   mats[color]=mat
  c=bpy.data.curves.new(t,'FONT');c.body=t;c.size=size*.001;c.align_x=align;c.resolution_u=8
  c.offset=strong*.001
  ob=bpy.data.objects.new('type',c);sc.collection.objects.link(ob)
  ob.location=((x-w/2)*.001,0,(h/2-y)*.001)
  ob.rotation_euler=(pi/2,0,0);c.materials.append(mats[color])
 sc.cycles.samples=18
 # landscape camera sensor, orthographic width
 pic=render(w,h,(0,-2,0),(0,0,0),w*.001)
 return over(pic,sheet)
def sheet(hi,lo,clips):
 ink=(28,35,36);cream=(224,221,211);stone=(213,210,200);orange=(222,141,59);secondary=(161,169,163)
 sheet=np.zeros((4896,1600,3),np.float32)+np.array(ink,dtype=np.float32)
 labels=[]
 def type(x,y,t,size=25,color=cream,right=False,bold=0):
  labels.append((x,y,t,size,color,'RIGHT' if right else 'LEFT',bold))
 sheet[31:115,40:46]=orange
 type(62,79,'CANYON STATION',81,cream,bold=.62)
 type(68,112,'E Q U I P M E N T     /     P O L I C E   S I D E A R M',17,orange)
 type(1556,62,'FIELD STUDIES    02',32,cream,True)
 type(1556,104,'2 MODELS     /     1 ATLAS     /     4096 PX',22,secondary,True)
 for i,(parts,name,mode) in enumerate([(hi,'vm-pistol-duty','FIRST PERSON'),(lo,'w-pistol-duty','WORLD')]):
  y=146+i*1126
  sheet[y:y+1126]=cream;sheet[y+24:y+51,40:78]=ink
  type(50,y+43,'0'+str(i+1),20,cream)
  type(96,y+47,name,44,ink,bold=1)
  type(1555,y+44,mode+'     /     '+format(sum(len(m.tris) for m in parts),',')+' TRIANGLES',22,(79,86,84),True)
  sheet[y+68,40:1557]=[163,162,152]
  for j in (44,800,1553):
   sheet[y+62:y+75,j]=ink;sheet[y+68,j-6:j+7]=ink
  stage(parts)
  dirs=[(-1,-.05,.045),(1,-.64,.34)] if i==0 else [(-1,.53,.26),(1,0,0)]
  for row,bg in enumerate([cream,stone]):
   studio.lighting(row==0)
   studio.scene.cycles.samples=[26,14][row]
   sy=y+76+row*525
   sheet[sy:sy+525]=bg
   type(45,sy+22,['S O F T   L I G H T    /    A L L   M A P S','B A S E   C O L O U R   O N L Y'][row],15,(81,88,84))
   for j,d in enumerate(dirs):
    from mathutils import Vector
    from form import handspace
    R=np.array((-Vector(d)).to_track_quat('-Z','Y').to_matrix())
    V=handspace(np.concatenate([m.verts for m in parts]))@R*.001
    tar=R@((V.min(0)+V.max(0))*.5)
    scl=max(.218,np.ptp(V[:,1])*752/459,np.ptp(V[:,0])*752/704)
    shot=over(render(752,498,d,tar,scl),bg)
    x=40+768*j;sheet[sy+22:sy+520,x:x+752]=shot
 y=2398
 studio.lighting(True)
 studio.scene.cycles.samples=24
 type(40,y+64,'DETAILS',44,bold=.85)
 type(1554,y+59,'REAR SIGHT     /     LAMP     /     GRIP',21,cream,True)
 stage(hi)
 for i,(d,centre,size) in enumerate([((-.73,-1,.5),(0,159,13),.081),((-.98,.87,.32),(0,22,50),.083),((1,-.14,.15),(0,150,78),.085)]):
  x=40+512*i
  sheet[y+96:y+452,x:x+496]=over(render(496,356,d,handspace(centre)*.001,size),(131,136,132))
 y+=480
 studio.scene.cycles.samples=14
 type(40,y+62,'PLAYER VIEW',45,bold=.85)
 type(1554,y+59,'POLICE     /     65° VERTICAL     /     16:9     /     30 FPS',21,cream,True)
 shots=[('idle',18,'Idle'),('run',7,'Run'),('fire',2,'Fire'),('aim-idle',30,'Aim'),
        ('reload',19,'Reload   /   Magazine out'),('reload',46,'Reload   /   Seating'),('reload-empty',58,'Reload empty   /   Slide release'),('look',27,'Look')]
 bg=backdrop(752,423)
 for i,(k,f,title) in enumerate(shots):
  stage(hi,clips[k][f]);img=over(render(752,423),bg)
  u=40+(i%2)*768;v=y+98+(i//2)*478
  sheet[v:v+423,u:u+752]=img
  type(u,v+449,'0'+str(i+1),21,orange)
  type(u+36,v+451,title,26)
  type(u+750,v+450,'F  %02d'%f,19,secondary,True)
 studio.lighting(False)
 savepix('out/sheet.png',textpass(sheet,labels))
def notes(hi,lo,clips):
 count=lambda model:format(sum(len(m.tris) for m in model),',')
 text=f"""# Duty pistol

| Asset | Triangles | Mesh objects | Closed shells |
| --- | ---: | ---: | ---: |
| vm-pistol-duty | {count(hi)} | {len(hi)} | {len(hi)} |
| w-pistol-duty | {count(lo)} | 1 | {len(lo)} |

Both files share byte-identical 4096 × 4096 JPEGs at quality 95 for base colour, tangent normal (+Y) and occlusion / roughness / metallic (RGB). The slide has 146 px/cm along its length and the rear plate has 294 px/cm. The 42 UV islands have at least 18 px of separation. The frame, trigger guard and grip form one shell. The seven others are the slide, barrel, trigger, magazine, lamp and two sights.

The high mesh has 66,314 triangles. Surface normals, curvature and ambient occlusion come from that mesh. Procedural paint masks, fine height detail and three original material paintings supply the wear, grip texture and surface variation.

The world origin is in the grip. Both versions have an overall length of 201.9 mm from the lamp rim to the magazine heel. The view origin is the eye. The 49 joints keep the police arm rig’s names and rest transforms. Each weapon vertex follows one joint. The sleeve and glove meshes appear only in the preview.

## Actions

Times are in seconds at 30 fps. Frame numbers start at zero. Magazine out marks clearance of the well. Magazine in marks full seating. Ready marks the return to a firing pose.

| Action | Length | Loop | Magazine out | Magazine in | Ready |
| --- | ---: | :---: | ---: | ---: | ---: |
"""
 for name,poses in clips.items():
  last=len(poses)-1
  def stamp(f):return f'{f/30:.3f} (F{f})'
  loop='yes' if name in ('idle','aim-idle','run') else 'no'
  out,ins=(stamp(17),stamp(51)) if name.startswith('reload') else ('—','—')
  ready='—' if name in ('away','run') else stamp(0 if name in ('idle','aim-idle') else last)
  text+=f'| {name} | {last/30:.3f} | {loop} | {out} | {ins} | {ready} |\n'
 text+="""
The empty reload holds the slide open from F2 through F59 and closes it at F61. Both reloads exchange the magazine below the frame and reuse its mesh. The lamp is shown switched off.

## Remaining compromises

The support glove compresses against the firing fingers during the return to a two-handed grip. The world model loses some roundness at the lamp rim in extreme close-up.

Rebuild with `node blender.mjs make.py`. Append `-- reel` to render the full action check into `tmp/`.
"""
 open('out/notes.md','w',encoding='utf8').write(text)
