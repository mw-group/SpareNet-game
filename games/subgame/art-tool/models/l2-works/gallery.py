import bpy,os,mathutils
from geom import *
def prepare(models):
 for o in bpy.data.objects:o.hide_render=True
 s=bpy.context.scene
 s.render.engine='BLENDER_WORKBENCH'
 s.display.shading.show_backface_culling=True;s.display.shading.light='FLAT';s.display.shading.color_type='TEXTURE'
 s.display.shading.show_cavity=False;s.display.shading.show_shadows=False
 s.display.shading.show_specular_highlight=False;s.display.shading.show_object_outline=False
 s.display.render_aa='8'
 s.render.resolution_percentage=100
 s.view_settings.view_transform='Standard'
 s.render.film_transparent=True
 s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA'
 cam=bpy.data.cameras.new('Proof');cam.type='ORTHO';cam.clip_end=50000;cam.clip_start=.01
 s.camera=bpy.data.objects.new('proof camera',cam);bpy.context.collection.objects.link(s.camera)
 s.camera.location=(0,0,7000)
 mat=bpy.data.materials.new('set');mat.use_nodes=True
 tree=mat.node_tree;tex=tree.nodes.new('ShaderNodeTexImage')
 tex.image=bpy.data.images.load(os.path.abspath('atlas.jpg'));tex.image.scale(512,512)
 tree.nodes.active=tex;tree.links.new(tex.outputs[0],tree.nodes.get('Principled BSDF').inputs[0])
 for mesh in models.values():mesh.ob.data.materials.append(mat)
def view(az,el):
 z=az*pi/180;e=el*pi/180
 return A([[cos(z),sin(z),0],[-sin(z)*sin(e),cos(z)*sin(e),cos(e)],[sin(z)*cos(e),-cos(z)*cos(e),sin(e)]])
def place(mesh,x,y,w,h,ang,under=0,fix=0):
 o=mesh.ob.copy();bpy.context.collection.objects.link(o);o.hide_render=False
 R=view(*ang);p=mesh.xyz@R.T
 above=mesh.xyz[:,2]>=under-.00001
 if len(p[above])>1:p=p[above]
 f=fix or min([w,h]/np.maximum(.0001,np.ptp(p[:,:2],axis=0)))
 o.matrix_world=mathutils.Matrix.Translation((x,-y,0))@mathutils.Matrix.Scale(f,4)@mathutils.Matrix.Translation(tuple(-(p.min(0)+p.max(0))/2))@mathutils.Matrix(R).to_4x4()
 return f
def render(w,h,path):
 sc=bpy.context.scene;sc.render.image_settings.color_mode="RGBA"
 sc.render.resolution_x=w;sc.render.resolution_y=h
 sc.camera.data.ortho_scale=max(w,h);sc.camera.location=(w/2,-h/2,7000)
 sc.render.filepath=os.path.abspath(path+'.png')
 bpy.ops.render.render(write_still=True)
 for o in list(bpy.context.scene.objects):
  if o.type!='CAMERA' and not o.hide_render:bpy.data.objects.remove(o,do_unlink=True)
def review(models,names,path,width=430,height=350):
 for j,n in enumerate(names):
  m=models[n]
  for i,angle in enumerate([(0,4),(90,5),(180,6),(-90,4),(35,24),(-130,32)]):
   place(m,(i+.5)*width,(j+.5)*height,width*.93,height*.94,angle,under=-2)
 render(width*6,len(names)*height,path)
def close(models):
 place(models['mouth'],490,367,950,635,(14,9),-2)
 place(models['gatepost'],1210,347,476,640,(18,8),-2)
 render(1460,730,'close')
def crop(m):
 # Clip the preview at the surface of the moor. Exported skirts are untouched.
 if m.xyz[:,2].min()>=0 or m.name=='sluice-wheel':return
 p=[];t=[];uv=[]
 for f,st in zip(m.xyz[m.tris],m.st):
  a=len(p)
  for j in range(3):
   l,r=f[j-1],f[j]
   if (l[2]<0)!=(r[2]<0):
    d=-l[2]/(r[2]-l[2]);p.append(l+d*(r-l));uv.append(st[j-1]+d*(st[j]-st[j-1]))
   if r[2]>=0:p.append(r);uv.append(st[j])
  if len(p)-a>=3:t.append(list(range(a,len(p))))
 clip=bpy.data.meshes.new(m.name+' preview')
 clip.from_pydata(p,[],t);clip.update()
 layer=clip.uv_layers.new()
 layer.data.foreach_set('uv',((A(uv)[np.concatenate(t)]-[0,1])*[1,-1]).astype('f').ravel())
 clip.materials.append(m.ob.data.materials[0])
 m.ob.data=clip;m.xyz=A(p)
def type_at(body,x,y,size,rgb,align='LEFT',tracking=1):
 curve=bpy.data.curves.new('label','FONT');curve.body=body;curve.size=size
 curve.align_x=align;curve.align_y='CENTER';curve.space_character=tracking;curve.resolution_u=8
 text=bpy.data.objects.new('type',curve)
 mat=bpy.data.materials.new('ink');mat.diffuse_color=(*((A(rgb)/255)**2.2),1)
 curve.materials.append(mat);text.location=(x,-y,2600)
 bpy.context.collection.objects.link(text)
def composite(file,base):
 im=bpy.data.images.load(os.path.abspath(file+'.png'))
 w,h=im.size;a=np.empty(h*w*4,'f');im.pixels.foreach_get(a)
 rgba=a.reshape(h,w,4)[::-1];return rgba[:,:,3:]*(255*rgba[:,:,:3])+(1-rgba[:,:,3:])*base
def soft(base,x,y,w,h,factor=.18):
 w=max(w,2);h=max(h,2)
 Y,X=base.shape[:2];a=max(0,int(x-w*1.9));b=min(X,int(x+w*1.9));c=max(0,int(y-h*2));d=min(Y,int(y+h*2))
 u,v=np.ogrid[c:d,a:b];shade=np.exp(-1.7*((u-y)**2/h**2+(v-x)**2/w**2))
 base[c:d,a:b]*=1-shade[:,:,None]*factor
def sheet(models):
 ink=(40,65,82);rust=(166,79,47);slate=(82,98,106)
 W=1600
 rows=[('mouth','mouth-far',406),('gatepost','gatepost-far',412),('crane','crane-far',422),('tub','tub-full',348),('rail','saw',324),('lamp','flame',395),('trough','sluice',323),('board','sluice-wheel',361)]
 titles={'mouth':'The old drift','gatepost':'Quarry gate','crane':'Slate derrick','tub':'Empty tub','tub-full':'Lost post','rail':'Narrow gauge','saw':'Cutting bench','lamp':'Fog lantern','flame':'Lamp flame','trough':'Watercourse','sluice':'Sluice frame','board':'Gate board','sluice-wheel':'Handwheel'}
 angles={'mouth':[(13,8),(-135,18)], 'gatepost':[(16,9),(-141,15)],'crane':[(59,10),(-129,18)],'tub':[(44,17),(-117,34)],'tub-full':[(23,21),(-112,28)],'rail':[(46,23),(-155,34)],'saw':[(21,13),(-132,25)],'trough':[(51,25),(-154,27)],'lamp':[(18,7),(-110,8)],'flame':[(28,2),(-123,0)],'sluice':[(14,9),(-142,15)],'board':[(21,6),(-149,9)],'sluice-wheel':[(19,6),(-128,19)]}
 H=140+sum(r[-1] for r in rows)+28
 base=np.empty((H,W,3),'f');base[:]=[253,247,232]
 base-=np.linspace(0,4,H)[:,None,None]
 base[116:119,50:-50]=[179,151,113]
 base[116:119,50:237]=rust
 type_at('Slatemoor',47,63,74,ink)
 type_at('QUARRY  WORKS',446,72,30,rust,tracking=1.24)
 type_at('VALLEY POST     /     LAND  II',1548,44,24,ink,'RIGHT',1.14)
 type_at('UNLIT     /     512 PX PREVIEW',1548,81,19,slate,'RIGHT',1.15)
 for m in models.values():crop(m)
 y=130
 for j,(a,b,h) in enumerate(rows):
  div=1066 if j<3 else 800
  base[y+h-1:y+h+1,50:-50]=[213,191,158]
  base[y+16:y+h-18,div:div+1]=[216,193,166]
  for i,(name,left,right) in enumerate([(a,52,div-33),(b,div+33,1548)]):
   m=models[name]
   type_at('%02d'%(2*j+i+1),left,y+32,22,rust)
   type_at('m2-'+name,left+46,y+31,34,ink)
   type_at(str(len(m.tris))+'  TRI',right,y+33,19,slate,'RIGHT',1.1)
   if i==0 or j>=3:
    type_at(titles[name],(right+left)*.5+22,y+31,23,slate,'CENTER')
   views=angles[a if j<3 else name]
   for idx,ang in enumerate(views):
    w=(right-left)/2;cx=left+(idx+.5)*w;cy=y+h*.5+22
    ww=w*.93;hh=h-97
    if name=='mouth-far':
     cx=(left+right)/2;cy=y+54+(h-73)*(.25+.5*idx)
     ww=346;hh=147
    if name=='flame':
     ww=136;hh=174
     cx=left+112+idx*162
    f=place(m,cx,cy,ww,hh,ang,under=-2)
    p=m.xyz@view(*ang).T
    if name not in ['flame','sluice-wheel']:
     g=m.xyz[:,2]<=m.xyz[:,2].min()+.066
     pp=(p-(p.min(0)+p.max(0))/2)*f
     feet=[g]
     if name in ['gatepost','gatepost-far','saw','sluice']:feet=[g&(m.xyz[:,0]*s>0) for s in [-1,1]]
     if name in ['tub','tub-full']:
      feet=[g&(m.xyz[:,0]*s>0)&(m.xyz[:,1]*t>0) for s in [-1,1] for t in [-1,1]]
      soft(base,cx,cy-pp[g,1].mean(),ww*.457,hh*.133,.114)
     if name in ['rail','trough']:feet=[g&(abs(m.xyz[:,1]-k)<.485) for k in np.arange(-2.5,3)]
     for foot in feet:
      if not foot.any():continue
      xmin,xmax=pp[foot,0].min(),pp[foot,0].max()
      yy=cy-pp[foot,1].min()
      width=(xmax-xmin)*.60
      depth=np.ptp(pp[foot,1])
      soft(base,cx+(xmin+xmax)/2,yy-.12*depth,width,5+.22*depth,.132)
      soft(base,cx+(xmin+xmax)/2,yy-.25*depth,width*1.27,12+.32*depth,.087)
   if name=='flame':
    # A third, assembled view registers the game-space offsets.
    u=models['lamp'];R=view(53,4);f=hh/np.ptp((u.xyz@R.T)[:,1])
    pos=A([right-155,-cy,0])-f*((u.xyz@R.T).min(0)+(u.xyz@R.T).max(0))*.5
    for obj in [m,u]:
     o=obj.ob.copy();bpy.context.collection.objects.link(o);o.hide_render=False
     o.matrix_world=mathutils.Matrix.Translation(pos)@mathutils.Matrix.Scale(f,4)@mathutils.Matrix(R).to_4x4()
    soft(base,right-144,cy+hh/2,51,8)
  y+=h
 render(W,H,'tmp/plate')
 paint.save(composite('tmp/plate',base),'out/sheet.png')
def at60(models):
 # Horizon check at 60 metres in a 1080-line, 60 degree vertical frustum.
 w=1350;h=664
 for row,(az,el) in enumerate([(0,1),(47,5),(90,1),(156,7),(-109,14)]):
  for j,(n,x) in enumerate([('mouth',124),('gatepost',620),('crane',1040)]):
   for k in range(2):
    m=models[n+('-far' if k else '')]
    place(m,x+k*(247 if j==0 else 175),69+130*row,0,0,(az,el),under=-5,fix=1080/(2*60*np.tan(pi/6)))
 render(w,h,'tmp/scale')
 paint.save(composite('tmp/scale',np.broadcast_to([253,247,232],(h,w,3))),'at60.jpg')
