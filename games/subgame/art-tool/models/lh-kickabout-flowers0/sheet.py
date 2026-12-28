# One orthographic board, 2x supersampled. All characters come directly from the
# evaluated skin after reopening the shipped GLB.
columns=[(223,0),(568,90),(928,180),(1366,-38)]
selections=[('run',6,40,10),('catch',5,-31,14),('kick',4,-34,9),('slide',10,-39,16),('sprint',5,-30,18),('cheer',10,16,4)]
def photo():
 objects=[]
 shadows=[]
 body.hide_render=True
 W,H=1600,1152
 scale=390
 def place(obj,x,z,s):
  obj.scale=(s/scale,)*3
  obj.location=obj.location*s/scale+Vector(((x-W/2)/scale,0,(H/2-z)/scale))
  objects.append(obj)
 for x,a in columns:
  o,b=duplicate(None,1,a)
  place(o,x,713-b[2]*scale*.5,scale)
  print('column',x,scale*b[0])
  shadows.append((x+(31 if a==90 else 0),713,100,11))
 for i,(act,fr,az,el) in enumerate(selections):
  o,b=duplicate(act,fr,az,el)
  x=134+i*266.4
  s=min(284/b[2],249/b[0],202)
  place(o,x,1083-b[2]*s*.5,s)
  print('card',act,fr,s*b[0],s*b[2])
  shadows.append((x,1081,76,8))
 cam.location=(0,-8,0)
 cam.rotation_euler=(pi/2,0,0)
 cam.data.ortho_scale=W/scale
 render('proof',W*2,H*2)
 for o in objects:o.hide_render=True
 for i,(name,*_) in enumerate(selections):
  font=bpy.data.curves.new('Label','FONT')
  font.body=name.upper();font.align_x='CENTER';font.align_y='CENTER'
  font.size=26/scale;font.space_character=1.39
  label=bpy.data.objects.new('label',font);scene.collection.objects.link(label)
  label.rotation_euler=(pi/2,0,0);label.location=((134+i*266.4-W/2)/scale,0,(H/2-1114)/scale)
 render('type',W*2,H*2)
 def readpixels(n):
  img=bpy.data.images.load(os.path.abspath(n+'.png'))
  a=np.empty(W*H*16,dtype=np.float32)
  img.pixels.foreach_get(a)
  a=a.reshape(H*2,W*2,4)[::-1]
  a[:,:,:3]*=a[:,:,3:4]
  return a.reshape(H,2,W,2,4).mean((1,3))
 ink=readpixels('type')[:,:,3,None]
 models=readpixels('proof')
 Y,X=np.mgrid[:H,:W]
 tone=1-((X-800)/1730)**2-((Y-336)/1060)**2
 bg=np.array([231,230,220])+tone[:,:,None]*np.array([16,16,16])
 bg[766:]=np.array([200,216,205])+np.exp(-((X[766:]-780)/980)**2-((Y[766:]-1140)/388)**2)[:,:,None]*np.array([30,23,26])
 bg[765:767]=[190,199,183]
 for x,y,w,h in shadows:
  for rad,alpha in [(1.75,.058),(.83,.13)]:
   bg*=1-alpha*np.exp(-((X-x)/(rad*w))**2-((Y-y)/(rad*h))**2)[:,:,None]
 bg=bg*(1-ink)+ink*np.array([48,76,76])
 rgb=models[:,:,:3]+bg/255*(1-models[:,:,3,None])
 rgba=np.ones((H,W,4),np.float32);rgba[:,:,:3]=rgb[::-1]
 end=bpy.data.images.new('Player board',W,H,alpha=False)
 end.pixels.foreach_set(rgba.ravel())
 end.file_format='PNG';end.filepath_raw=os.path.abspath('out/sheet.png');end.save()
photo()
