# Unlit orthographic proofs with layout type in the same Workbench pass.
def sheet():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 sc=bpy.context.scene;sc.render.engine='BLENDER_WORKBENCH'
 shading=sc.display.shading;shading.light='FLAT';shading.color_type='TEXTURE';shading.show_specular_highlight=False
 sc.view_settings.view_transform='Standard'
 sc.render.film_transparent=True
 sc.display.render_aa='16'
 W,H=1600,1470
 sc.render.resolution_x=W*2;sc.render.resolution_y=H*2;sc.render.resolution_percentage=100
 ca=bpy.data.cameras.new('layout');ca.type='ORTHO';ca.ortho_scale=W/1000
 cam=bpy.data.objects.new('layout',ca);sc.collection.objects.link(cam);sc.camera=cam;cam.location=(W/2000,H/2000,10)
 mat=bpy.data.materials.new('proof');mat.use_nodes=True
 node=mat.node_tree.nodes.new('ShaderNodeTexImage')
 node.image=bpy.data.images.load(os.path.abspath('tmp/coat.jpg'))
 mat.node_tree.nodes.active=node
 def label(msg,x,y,sz,color='143f4b',align='CENTER',space=1.02,bold=.012):
  txt=bpy.data.curves.new('type','FONT');txt.align_x=align;txt.align_y='CENTER'
  txt.size=sz/1000;txt.body=msg;txt.space_character=space;txt.offset=sz/1000*bold
  ob=bpy.data.objects.new('type',txt);sc.collection.objects.link(ob)
  ob.location=(x/1000,(H-y)/1000,3)
  color=bpy.data.materials.new(color);rgb=col(color.name.split('.')[0])/255
  color.diffuse_color=(*np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4),1)
  txt.materials.append(color)
 label('Snowball Fight',104,53,61,'114751','LEFT',1.02,.019)
 label('COCOA    /    MOTION SHEET',1556,42,26,'114751','RIGHT',1.08,.017)
 label('21 ACTIONS    •    30 FPS    •    UNLIT',1556,76,18,'675475','RIGHT',1.11,.012)
 splits=[0,648,1059,H]
 shots=[('',0,0,2),('',0,90,2),('',0,180,7),('',0,-38,11),
        ('knead',13,-42,12),('throw',8,26,6),('fall-back',10,-24,10),('fall-front',11,60,-6),
        ('dizzy',12,7,6),('run',15,-63,5),('glad',65,-13,12),('sad',16,-16,8)]
 shadows=[]
 for i,(key,f,a,e) in enumerate(shots):
  row=i//4
  P=(posed(key,f) if key else xyz)@camera(a,e).T
  b=P.min(0);c=P.max(0)
  wmin=359 if row==0 else 352
  hmin=467 if row==0 else 302
  scale=min(wmin/(c[0]-b[0]),hmin/(c[1]-b[1]))
  cx=206+396*(i%4);cy=(splits[row+1]-80 if row else 579)
  air={'fall-back':10,'fall-front':12,'run':8,'glad':9}.get(key,0)
  shadows.append((cx,cy,air,(c[0]-b[0])*scale))
  P=P*scale
  P[:,0]+=cx-(c[0]+b[0])*scale/2
  P[:,1]+=H-cy+air-b[1]*scale
  mob('proof',P/1000,tr,atlasuv,mat)
  if not key:label(['FRONT','SIDE','BACK','THREE-QUARTER'][i],cx,614,19,'655174','CENTER',1.14,.015)
  else:
   label(key,cx,cy+34,31,'124955','CENTER',1.02,.012)
   label('F%02d'%(f+1),cx,cy+62,16,'925559','CENTER',1.14,.012)
 sc.render.filepath=os.path.abspath('tmp/stage.png')
 bpy.ops.render.render(write_still=True)
 img=bpy.data.images.load(sc.render.filepath)
 rgba=np.empty((H*2,W*2,4),dtype='f')
 img.pixels.foreach_get(rgba.ravel())
 rgba=rgba[::-1]
 alpha=rgba[:,:,3]
 fg=rgba[:,:,:3]*alpha[:,:,None]
 fg=fg.reshape(H,2,W,2,3).mean((1,3))*255
 alpha=alpha.reshape(H,2,W,2).mean((1,3))
 y,x=np.mgrid[:H,:W].astype('f')
 bg=mix('ffefd9','f8dccf',clamp(y/1000))
 for i in range(3):
  y0=splits[i];y1=splits[i+1];b=y1-(70 if i==0 else 78)
  grad=ss(y0,y0+158,y)*ss(y1,y1-148,y)
  bg=mix(bg,'fff3e3',.70*grad)
  t=(x/W if i!=1 else 1-x/W)
  bg=mix(bg,mix('e5bdd4','c9b8e0',t),ga((y-b)/93)*.86)
  if i>0:
   bg=mix(bg,'fff2de',ss(2,0,abs(y-y0)))
   bg=mix(bg,'c48580',ss(1.5,.4,abs(y-y0-6))*((x%17)<9)*(x>32)*(x<1566)*.53)
 for cx,cy,air,w in shadows:
  bg=mix(bg,'865686',ga((x-cx)/(.33*w))*ga((y-cy)/17)*(.37-air*.005))
  bg=mix(bg,'613d64',ga((x-cx)/(.22*w))*ga((y-cy)/8)*(.28-air*.006))
 rng=np.random.default_rng(267)
 for pos in rng.uniform([10,102],[1590,H-23],(476,2)):
  a,b=pos
  if any(abs(s-b)<78 for s in splits[1:]):continue
  r=rng.uniform(.65,2.2)
  yy,xx=int(b),int(a);sl=np.s_[yy-9:yy+10,xx-9:xx+10];X=x[sl]-a;Y=y[sl]-b
  d=length(X,Y);v=ss(r+.6,r-.55,d)*.86
  if r>2.03:v=np.maximum(v,ss(.99,.25,np.minimum(abs(X),abs(Y)))*ss(10,1,d))
  bg[sl]=mix(bg[sl],'fffdf2',v)
 # embroidered snowflake
 sl=np.s_[:102,:102];X=x[sl]-60;Y=y[sl]-53
 for i in range(6):
  a=pi*i/3;xx=X*cos(a)+Y*sin(a);yy=Y*cos(a)-X*sin(a)
  v=stroke(xx,yy,(0,0),(0,32),1.45,.6)
  for sg in [-1,1]:
   for d,w in [(14,8),(24,6)]:v=np.maximum(v,stroke(xx,yy,(0,d),(sg*w,d+w*.7),1.24,.5))
  bg[sl]=mix(bg[sl],'bc4040',v)
 bg=bg+rng.standard_normal((H,W,1))*2.6
 pix=np.ones((H,W,4),dtype='f')
 pix[:,:,:3]=clamp((fg+bg*(1-alpha[:,:,None]))/255)[::-1]
 canvas=bpy.data.images.new('Cocoa sheet',W,H,float_buffer=True,alpha=False)
 canvas.colorspace_settings.name='Non-Color'
 canvas.pixels.foreach_set(pix.ravel())
 sc.view_settings.view_transform='Raw';sc.render.image_settings.color_mode='RGB'
 canvas.save_render(os.path.abspath('out/sheet.png'),scene=sc)
sheet()
