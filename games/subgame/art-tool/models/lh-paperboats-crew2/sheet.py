def swatch(hexcolor):
    if hexcolor in colors:return colors[hexcolor]
    m=bpy.data.materials.new(hexcolor)
    t,e=emit(m)
    c=np.array(list(bytes.fromhex(hexcolor)))/255
    e.inputs[0].default_value=(*np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4),1)
    colors[hexcolor]=m
    return m
def plane(verts,color,z=-1600):
    me=bpy.data.meshes.new('Paper')
    me.from_pydata([(x,-y,z) for x,y in verts],[],[list(range(len(verts)))])
    ob=bpy.data.objects.new('Paper',me)
    sc.collection.objects.link(ob)
    me.materials.append(swatch(color))
def rect(x,y,w,h,c,z):
    plane([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],c,z)
def label(x,y,s,sz,c,align='CENTER',space=1.2):
    f=bpy.data.curves.new('Label','FONT')
    f.body=s
    f.align_x=align;f.align_y='CENTER'
    f.space_character=space;f.size=sz;f.resolution_u=12
    ob=bpy.data.objects.new('Label',f);ob.location=(x,-y,1550)
    sc.collection.objects.link(ob)
    f.materials.append(swatch(c))
def shot(x,y,w,h,a,t,name=None,frame=0):
    pos=deformed(name,frame/24)*1000 if name else P
    ca,sa,ct,st=cos(math.radians(a)),sin(math.radians(a)),cos(math.radians(t)),sin(math.radians(t))
    basis=np.array([[ca,sa,0],[-sa*st,ca*st,ct],[sa*ct,-ca*ct,st]])
    screen=pos@basis.T
    width,height=np.ptp(screen,axis=0)[:2]
    scale=min(w/width,h/height)
    print('shot',name,frame,int(width*scale),int(height*scale))
    center=(screen.min(axis=0)+screen.max(axis=0))*.5
    points=(screen-center)*scale+[x,-y,0]
    # Use the precise export triangulation even in a strongly bent pose
    me=bpy.data.meshes.new('Shot')
    me.from_pydata(points,[],tri.tolist())
    layer=me.uv_layers.new()
    uv=np.array([v.uv[:] for v in mesh.uv_layers.active.data],'f')
    layer.data.foreach_set('uv',uv[triloop].ravel())
    me.materials.append(oldmat)
    ob=bpy.data.objects.new('Shot',me)
    sc.collection.objects.link(ob)
def sheet():
    global colors
    colors={}
    for o in list(sc.objects):
        if o!=sc.camera:o.hide_render=True
    cam=sc.camera
    cam.location=(800,-850,3500);cam.rotation_euler=(0,0,0)
    cam.data.clip_end=8000;cam.data.clip_start=1
    cam.data.ortho_scale=1700
    sc.cycles.samples=28
    sc.cycles.filter_width=1.25
    sc.render.resolution_x=1600;sc.render.resolution_y=1700
    sc.render.image_settings.color_mode='RGB'
    sc.render.filepath=os.path.abspath('out/sheet.png')
    ink='29304C';green='507071'
    rect(-2,-2,1604,1704,'FCF7EC',-1800)
    rect(-2,1110,1604,596,'DFEEEA',-1750)
    rect(50,713,1500,2,'E7DFD4',-1700)
    plane([(58,52),(83,26),(101,51)],'FFB345')
    plane([(84,26),(89,53),(76,53)],'FE7F38',-1599)
    plane([(47,47),(119,47),(103,64),(62,64)],'DE4930',-1598)
    label(139,46,'PAPERBOATS',28,ink,'LEFT',1.34)
    label(1550,46,'BUMBLEBEE   /   CREW  2',23,green,'RIGHT',1.23)
    shot(800,381,1480,624,38,17,'wait',10)
    shot(357,890,620,313,0,0)
    shot(800,890,304,298,90,0)
    shot(1243,890,620,314,180,10)
    for x,s in [(357,'FRONT'),(800,'PROFILE'),(1243,'BACK')]:label(x,1061,s,21,green,space=1.31)
    for i,(s,f,a,t) in enumerate([('row',11,158,46),('glanceL',15,-41,14),('left',9,-172,47),('cheer',8,0,6),('hit',7,29,18),('wait',41,-24,13)]):
        x=284+(i%3)*516;y=1243+(i//3)*285
        shot(x,y,459,226,a,t,s,f)
        label(x,y+132,s,24,ink,space=1.08)
    bpy.ops.render.render(write_still=True)
sheet()
