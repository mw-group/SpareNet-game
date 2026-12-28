# Render the actual encoded file. The photographic ground and labels exist only
# in this fresh review scene.
def flat_material(obj,im):
    mat=bpy.data.materials.new('proof')
    nodes=mat.node_tree.nodes
    t=nodes.new('ShaderNodeTexImage');t.image=im
    nodes.active=t
    obj.data.materials.append(mat)
def paper(w,h,line,shadows):
    me=bpy.data.meshes.new('ground')
    me.from_pydata([(0,1,0),(1.6,1,0),(1.6,1,h/1000),(0,1,h/1000)],[],[[0,1,2,3]])
    uv=me.uv_layers.new()
    for i,t in enumerate([(0,0),(1,0),(1,1),(0,1)]):uv.data[i].uv=t
    paper=bpy.data.objects.new('ground',me);sc.collection.objects.link(paper)
    y,x=np.mgrid[0:h,0:w].astype('f')
    m=(y<line).astype('f')
    light=np.cos((x-.5*w)*pi/w)*.52+.4*np.cos((y-780)*pi/610)
    color=np.array([243,238,224],'f')+(np.array([-26,-10,-5],'f')*m[:,:,None])+light[:,:,None]*10
    color-=np.exp(-((y-line)/44)**2)[:,:,None]*8
    color[line-1:line+1]*=.88
    for sx,sy,r,hard in shadows:
        x0=max(0,int(sx-2.5*r));x1=min(w,int(sx+2.5*r))
        a=x[:,x0:x1]-sx;b=y[:,x0:x1]-sy
        shadow=np.exp(-((a/(r*1.16))**2+(b/(r*.17))**2))
        shadow+=1.8*np.exp(-((a/(r*.69))**2+(b/(r*.054))**2))
        color[:,x0:x1]-=shadow[:,:,None]*np.array([22,24,24])*hard
    im=bpy.data.images.new('Ivory',width=w,height=h,alpha=False)
    im.pixels.foreach_set(np.concatenate((np.clip(color,0,255)/255,np.ones_like(m[:,:,None])),2).astype('f').ravel())
    flat_material(paper,im)
def caption(title,x,y):
    t=bpy.data.curves.new(title,'FONT')
    t.body=title.upper();t.align_x='CENTER';t.align_y='CENTER'
    t.size=.025;t.space_character=1.30;t.resolution_u=6
    ob=bpy.data.objects.new('label',t);sc.collection.objects.link(ob)
    ob.rotation_euler.x=pi/2;ob.location=(x/1000,.84,y/1000)
    im=bpy.data.images.get('Ink')
    if not im:
        im=bpy.data.images.new('Ink',2,2);im.generated_color=(.225,.315,.297,1)
        im.pixels.foreach_set(np.array([.22,.32,.30,1]*4,dtype='f'))
    flat_material(ob,im)
def place(angle,cx,base,h,w,elev=0):
    ob=copy_mesh(angle,0)
    ob.matrix_world=Matrix.Rotation(-radians(elev),4,'X')@ob.matrix_world
    p=np.array([ob.matrix_world@v.co for v in ob.data.vertices])
    lo=p.min(0);hi=p.max(0)
    scale=min(h/(hi[2]-lo[2]),w/(hi[0]-lo[0]))
    t=Vector(((cx-.5*(lo[0]+hi[0])*scale)/1000,0,(base-lo[2]*scale)/1000))
    ob.matrix_world=Matrix.Translation(t)@Matrix.Scale(scale*.001,4)@ob.matrix_world
    return ob
def finalsheet():
    setup(dest)
    for m in body.data.materials:
        for t in m.node_tree.nodes:
            if t.type=='TEX_IMAGE':m.node_tree.nodes.active=t
    w=1600;h=1100
    shadows=[]
    for angle,x in [(0,249),(-90,585),(180,918),(34,1379)]:
        place(angle,x,415,643,438)
        shadows.append((x,415,105,.58))
        if angle==0 or angle==180:
            for d in [-41,41]:shadows.append((x+d,415,40,.68))
        else:shadows.append((x,415,75,.52))
    picks=[('run',12,-22),('pass',4,38),('kick',5,-34),('slide',8,34),('sprint',4,60),('cheer',13,8)]
    for ix,(a,f,r) in enumerate(picks):
        play(a,f)
        x=round((ix+.5)*w/6)
        place(r,x,68 if ix!=5 else 79,271 if ix!=5 else 263,252,5 if ix not in (2,3) else 8)
        shadows.append((x,66,77,.56 if ix!=5 else .34))
        caption(a,x,34)
    body.hide_render=True
    paper(w,h,375,shadows)
    camera(1.6,w,h,(.8,0,h/2000))
    sc.display.render_aa='32'
    shot('out/sheet.png')
