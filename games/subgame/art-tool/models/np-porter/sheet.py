# Unlit presentation plate: all figures below came back through the GLB decoder.
shoot('tmp/distance.png',1620,754,4.3,6,[(-40,proofs['rest'],0),(0,proofs['rest'],0),
    (95,proofs['rest'],0),(140,proofs['rest'],0),(-164,proofs['walk'],0),(10,proofs['finish'],0)])
def at_distance():
    camera=scene.camera
    camera.data.type='PERSP'
    camera.data.lens=25
    camera.location=(0,0,1.57)
    obs=[]
    for i,(depth,off,angle,k) in enumerate([(1.5,-.42,-18,'rest'),(14,0,180,'rest'),(7,1.48,-55,'walk'),(3.5,1.67,157,'rest')]):
        ob=bpy.data.objects.new('At distance',proofs[k])
        ob.location=(off,depth,0)
        ob.rotation_euler.z=radians(angle)
        scene.collection.objects.link(ob)
        obs.append(ob)
    camera.rotation_euler=(radians(77),0,0)
    scene.render.resolution_x=1600;scene.render.resolution_y=900
    scene.render.filepath=str(base/'tmp/game.png')
    bpy.ops.render.render(write_still=True)
    for ob in obs:bpy.data.objects.remove(ob,do_unlink=True)
    camera.data.type='ORTHO';camera.rotation_euler=(pi/2,0,0)
at_distance()
def plate():
    w,h=1600,1660
    unit=.002
    def place(x,z,y=0):return ((x-w/2)*unit,y,(h/2-z)*unit)
    scene.render.resolution_x=w;scene.render.resolution_y=h
    scene.camera.data.ortho_scale=max(w,h)*unit
    scene.camera.location=(0,-6,0)
    scene.cycles.samples=12
    def emission(color):
        m=bpy.data.materials.new('Gouache')
        m.use_nodes=True
        em=m.node_tree.nodes.new('ShaderNodeEmission')
        em.inputs[0].default_value=srgb(color)
        m.node_tree.links.new(em.outputs[0],m.node_tree.nodes.get('Material Output').inputs[0])
        return m,em
    def label(x,y,word,size,spacing,colour):
        c=bpy.data.curves.new('Type','FONT')
        c.body=word;c.align_x='CENTER';c.align_y='CENTER'
        c.size=size*unit;c.space_character=spacing
        c.materials.append(emission(colour)[0])
        ob=bpy.data.objects.new(word,c)
        scene.collection.objects.link(ob)
        ob.rotation_euler.x=pi/2
        ob.location=place(x,y,-.78)
    # Neutral card stock, a dark lower strip and elliptical contact pools
    x=np.arange(w)[None,:]+.5;y=np.arange(h)[:,None]+.5
    card=np.zeros((h,w,3),dtype=np.float32)
    pigment=1-((x-800)/1400)**2-((y-510)/930)**2
    card[:1014]=np.array([175,168,155])+pigment[:1014,:,None]*33
    pigment=1-((x-800)/1100)**2-((y-1360)/590)**2
    card[1014:]=np.array([49,62,63])+pigment[1014:,:,None]*25
    card[1013:1016]=[189,158,104]
    card[1017]=[136,119,90]
    for a,b in [(58,532),(1068,1542)]:
        card[48:50,a:b]=[148,132,100]
        card[53,a:b]=[169,152,119]
    for cx in (561,1039):
        for j in range(8):
            ang=j*pi/4
            X=x[:,cx-19:cx+20]-cx;Y=y[32:70]-51
            dx=X*cos(ang)+Y*sin(ang)
            dy=-X*sin(ang)+Y*cos(ang)
            f=(np.abs(dx-10)/7+np.abs(dy)/3<1)
            card[32:70,cx-19:cx+20][f]=[145,119,73]
        card[32:70,cx-19:cx+20][(X*X+Y*Y)<9]=[124,83,53]
    label(800,50,'THE NIGHT PORTER',34,1.34,[56,68,56])
    def shade(cx,cy,rx,ry,alpha):
        ya,yb=int(cy-ry*3),int(cy+ry*3+1)
        card[ya:yb]*=(1-alpha*np.exp(-((x-cx)/rx)**2-((y[ya:yb]-cy)/ry)**2))[...,None]
    def stamp(k,ang,cx,ground,height):
        ob=bpy.data.objects.new('Figure',proofs[k])
        scene.collection.objects.link(ob)
        ob.location=place(cx,ground)
        ob.rotation_euler.z=radians(ang)
        ob.scale=(height/1.74*unit,)*3
        d=height/850
        coords=np.array([v.co[:] for v in proofs[k].vertices])
        foot=coords[coords[:,2]<.018]
        proj=cx+(foot[:,0]*cos(radians(ang))-foot[:,1]*sin(radians(ang)))*height/1.74
        a,b=np.percentile(proj,[1,99]);center=(a+b)*.5
        shade(center,ground,130*d+19,12*d,.124)
        shade(center,ground,112*d,5*d,.17)
        for side in (-1,1):
            ps=proj[foot[:,0]*side>0]
            if len(ps):shade(np.mean(ps),ground,24*d+.42*np.ptp(ps),3.3*d,.32)
    for i,(cx,ang) in enumerate([(217,0),(611,-90),(1000,180),(1385,37)]):
        stamp('rest',ang,cx,971,867)
    for cx,k,angle in [(210,'stand',-19),(611,'walk',-65),(1002,'turn',-5),(1409,'bow',-65)]:
        stamp(k,angle,cx,1577,526)
        label(cx-8,1622,k.upper(),24,1.32,[234,220,188])
    paper=bpy.data.images.new('Paper',w,h,alpha=False,float_buffer=True)
    bg=np.ones((h,w,4),dtype='f')
    bg[:,:,:3]=((card[::-1]/255+.055)/1.055)**2.4
    paper.pixels.foreach_set(bg.ravel())
    geometry=bpy.data.meshes.new('Mount')
    geometry.from_pydata([place(px,py,2) for px,py in [(0,h),(w,h),(w,0),(0,0)]],[],[(0,1,2,3)])
    uv=geometry.uv_layers.new()
    for i,c in enumerate([(0,0),(1,0),(1,1),(0,1)]):uv.data[i].uv=c
    bgmat,node=emission([128,128,128])
    col=bgmat.node_tree.nodes.new('ShaderNodeTexImage')
    col.image=paper;col.extension='EXTEND'
    bgmat.node_tree.links.new(col.outputs[0],node.inputs[0])
    geometry.materials.append(bgmat)
    scene.collection.objects.link(bpy.data.objects.new('Board',geometry))
    scene.render.filepath=str(base/'out/sheet.png')
    bpy.ops.render.render(write_still=True)
plate()
