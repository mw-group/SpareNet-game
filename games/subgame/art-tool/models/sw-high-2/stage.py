"""Presentation only. Each pass begins by importing the delivered files into an empty scene."""
clear()
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=5
scene.cycles.max_bounces=0
scene.cycles.use_denoising=False
scene.cycles.use_adaptive_sampling=False
scene.view_settings.view_transform='Standard'
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGBA'
scene.render.resolution_percentage=100
scene.render.film_transparent=True
cam=bpy.data.cameras.new('Plate')
camera=bpy.data.objects.new('Plate',cam)
scene.collection.objects.link(camera)
scene.camera=camera
def render(name,w,h):
    scene.render.resolution_x=w;scene.render.resolution_y=h
    scene.render.filepath=str(root/'tmp'/name)
    bpy.ops.render.render(write_still=True)
loaded={}
def asset(name,xyz=(0,0,0),yaw=0):
    if name not in loaded:
        bpy.ops.import_scene.gltf(filepath=str(out/('sw-'+name+'.glb')))
        ob=bpy.context.selected_objects[0]
        loaded[name]=ob.data
        nt=ob.data.materials[0].node_tree
        image=next(node for node in nt.nodes if node.type=='TEX_IMAGE')
        em=nt.nodes.new('ShaderNodeEmission')
        nt.links.new(image.outputs[0],em.inputs['Color'])
        nt.links.new(em.outputs[0],next(node for node in nt.nodes if node.type=='OUTPUT_MATERIAL').inputs[0])
    else:
        ob=bpy.data.objects.new(name,loaded[name])
        scene.collection.objects.link(ob)
    ob.location=xyz;ob.rotation_mode='XYZ';ob.rotation_euler.z=radians(yaw)
    return ob

def tiles():
    # Loose grid for the presentation sheet. A perspective view and a reverse for every LOD.
    isfar='far' in args
    scale=1.25 if isfar else 1.5
    dx=774 if not isfar else 505
    dy=400 if not isfar else 264
    cols=2 if not isfar else 3
    height=dy*(4 if not isfar else 3)
    cam.type='ORTHO';cam.ortho_scale=max(cols*dx,height)
    camera.location=(0,0,2800)
    cam.clip_end=6000
    cam.clip_start=.1
    scene.cycles.samples=4
    slots=[
        ('robe-a',(.43,-1,1.85),(-.76,-.88,-.72)),
        ('robe-b',(.45,-1,.28),(-.37,.99,-.45)),
        ('window-shut',(.265,-1,.145),(-.29,.96,-.175)),
        ('mat',(.75,-1,.68),(-.57,.87,-.6)),
        ('knot-taut',(.58,-1,.08),(-1,.38,.12)),
        ('knot-slack',(-.43,-.99,.47),(-1,.29,.42)),
        ('lamphook',(.19,-1,-.15),(-.52,.77,-.8))]
    for index,(stem,v1,v2) in enumerate(slots):
        if not isfar and index in [0,1]:
            iy=index;ix=0;cellwidth=dx*2
        elif not isfar and index in (4,5,6):
            iy=3;cellwidth=dx*2/3;ix=(index-4)*cellwidth
        elif not isfar:
            ix=(index-2)*dx;iy=2;cellwidth=dx
        else:
            ix=(index%3)*dx;iy=index//3;cellwidth=dx
            if index>=4: ix=(index-4)*dx;iy=2
            elif index>=2: ix=(index-2)*1.5*dx;iy=1;cellwidth=dx*1.5
            else: ix=index*dx*1.5;cellwidth=dx*1.5
        for half,v in enumerate((v1,v2)):
            ob=asset(stem+('-far' if isfar else ''))
            rot=Vector(v).normalized().to_track_quat('Z','Y').inverted().to_matrix()
            pts=np.array([rot@p.co for p in ob.data.vertices])
            w=cellwidth/2
            px=ix+w*(.5+half)
            if index==4:px=ix+cellwidth*(.39+.22*half)
            fac=min(w*.935/np.ptp(pts[:,0]),dy*.91/np.ptp(pts[:,1]))
            ct=Vector((pts.max(0)+pts.min(0))*.5)
            loc=Vector((px-cols*dx/2,height/2-dy*(iy+.5),0))-ct*fac
            ob.matrix_world=Matrix.Translation(loc)@rot.to_4x4()@Matrix.Scale(fac,4)
    render('distant.png' if isfar else 'close.png',round(dx*cols*scale),round(height*scale))

def material(name,tone=1,occlusion=0,tex=True):
    mat=bpy.data.materials.new(name);mat.use_nodes=True
    nt=mat.node_tree;new=nt.nodes.new;link=nt.links.new
    emit=new('ShaderNodeEmission')
    link(emit.outputs[0],next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
    if tex:
        im=new('ShaderNodeTexImage')
        im.image=next(n.image for n in list(loaded.values())[0].materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
        node=im
        if occlusion:
            ao=new('ShaderNodeAmbientOcclusion')
            ao.samples=4;ao.inputs['Distance'].default_value=occlusion
            mix=new('ShaderNodeMixRGB')
            mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.68
            link(ao.outputs[0],mix.inputs[2]);link(im.outputs[0],mix.inputs[1]);node=mix
        link(node.outputs[0],emit.inputs[0])
        emit.inputs[1].default_value=tone
    else:
        emit.inputs[0].default_value=tuple(((x/255+.055)/1.055)**2.4 for x in tone)+(1,)
    return mat

def prop(m,mat):
    mesh=bpy.data.meshes.new('Staging')
    mesh.from_pydata(m.v,[],[p for p,_ in m.faces]);mesh.update()
    uv=mesh.uv_layers.new()
    for f,(_,texcoords) in zip(mesh.polygons,m.faces):
        for k,(u,v) in zip(f.loop_indices,texcoords):
            uv.data[k].uv=(u/1024,1-v/1024)
    mesh.materials.append(mat)
    ob=bpy.data.objects.new(mat.name,mesh)
    scene.collection.objects.link(ob)
    return ob
def quad3(m,points,box=paper):
    m.face(m.ring(points),box)
def dummy(x,y):
    # Plain cut-paper value study at 1.8 metres. No facial features or skin.
    ink=material('Silhouette',(38,34,33),tex=False)
    shade=material('Turn',(48,43,41),tex=False)
    light=material('Shoulder',(59,53,49),tex=False)
    def part(points,mat):
        m=Mesh()
        for px,py,z,w,h in points:
            arr=m.ring([(x+px+w*cos(t),y+py+h*sin(t),z) for t in circ(12)])
            if z==points[0][2]:m.face(arr)
            else:m.band(prev,arr)
            prev=arr
        m.face(prev)
        prop(m,mat)
    part([(0,0,1.44,.08,.085),(0,0,1.55,.077,.076),(.002,0,1.596,.095,.099),(.005,.006,1.717,.11,.104),(.004,0,1.773,.08,.086),(0,0,1.8,.036,.038)],ink)
    part([(-.01,0,.75,.207,.132),(-.017,.01,.84,.21,.131),(-.01,.0,1.061,.151,.117),(0,.004,1.264,.201,.133),(0,-.005,1.403,.234,.117),(0,.006,1.479,.135,.115)],ink)
    part([(-.014,.0,1.258,.197,.155),(0,0,1.374,.263,.148),(.01,0,1.458,.18,.132),(.01,-.009,1.515,.134,.131)],shade)
    part([(-.034,-.129,1.271,.032,.03),(-.021,-.101,1.398,.127,.077),(0,-.045,1.494,.146,.126),(.004,-.018,1.529,.131,.111)],light)
    for k in (-1,1):
        s=.068*k
        part([(.166*k,s+.046,0,.076,.148),(.17*k,s+.047,.07,.074,.148),(.17*k,s,.115,.061,.083),(.166*k,s,.159,.057,.065),(.158*k,.73*s,.337,.072,.082),(.145*k,.42*s,.416,.067,.073),(.14*k,.014,.492,.072,.079),(.124*k,.01,.687,.092,.106),(.099*k,.0,.875,.103,.109)],ink)
        part([(.162*k,.77*s,.318,.076,.086),(.149*k,.61*s,.409,.081,.094),(.147*k,.59*s,.439,.078,.09)],shade)
        part([(.301*k,-s,.786,.022,.027),(.3*k,-s,.814,.039,.047),(.302*k,-s,.884,.04,.049),(.303*k,-s,.913,.03,.04),(.313*k,-.82*s,1.034,.049,.057),(.302*k,-.5*s,1.096,.052,.065),(.234*k,0,1.315,.072,.08),(.196*k,0,1.403,.059,.068)],ink)
        part([(.266*k,-.029,1.129,.073,.083),(.241*k,-.019,1.282,.086,.105),(.19*k,0,1.419,.062,.083)],shade)

def stonework(room):
    m=Mesh();walls=Mesh();edge=Mesh();over=Mesh()
    yend=9.15 if room else 46
    w=3.4 if room else 2
    h=4.12 if room else 5
    # Unworn pavement, larger and emptier than the marks on the ceiling.
    for j in range(0,int(yend)+1):
        for i in range(6 if room else 4):
            wid=2*w/(6 if room else 4)
            l=-w+wid*i
            r=l+wid
            rect=(551,55,784,257) if (i+j)%2 else (1018,55,784,257)
            quad3(m,[(l,j,0),(r,j,0),(r,j+1,0),(l,j+1,0)],rect)
    for s in (-1,1):
        for j in range(0,int(yend)+1,4):
            x=s*w
            coords=[(x,j,0),(x,j+4,0),(x,j+4,h),(x,j,h)]
            quad3(walls,coords,paper if (s+j//4)%2==0 else (770,72,553,246))
            for z,t,d in [(0,.169,.047),(h-.218,.218,.09)]:
                u=x-s*d
                quad3(edge,[(u,j,z),(u,j+4,z),(u,j+4,z+t),(u,j,z+t)],(554,51,1010,5))
                zh=z+t if z==0 else z
                quad3(edge,[(x,j,zh),(u,j,zh),(u,j+4,zh),(x,j+4,zh)],grey)
        if not room:
            x=s*w
            quad3(edge,[(x,0,h),(x+s*.52,0,h),(x+s*.52,yend,h),(x,yend,h)],paper)
    if room:
        win=loaded['window-shut']
        profile=sorted({(round(v.co.x,5),round(v.co.z,5)) for v in win.vertices if v.co.y<-.149},key=lambda p:atan2(p[1]-1.655,p[0]))
        def wall(x,z):return (x+.29,yend,z+.3)
        # Fit the masonry to the actual outer contour of the exported rim.
        for j,(x,z) in enumerate(profile):
            X,Z=profile[j-1]
            if X*x<0:
                hh=h-.3 if z>1.65 else -.3
                quad3(walls,[wall(-w-.29,z),wall(w-.29,z),wall(w-.29,hh),wall(-w-.29,hh)])
            else:
                ex=-w-.29 if x<0 else w-.29
                coords=[wall(X,Z),wall(x,z),wall(ex,z),wall(ex,Z)]
                walls.face(walls.ring(coords),uv=[(665+31*u,200-30*t) for u,v,t in coords])
        for j in range(4):
            x=-w+j*w/2
            quad3(over,[(x,0,h),(x+w/2,0,h),(x+w/2,yend,h),(x,yend,h)],(275,6,536,398))
        for z,t in [(0,.144),(h-.21,.21)]:
            quad3(edge,[(-w,yend-.033,z),(w,yend-.033,z),(w,yend-.033,z+t),(-w,yend-.033,z+t)],(549,327,1017,274))
    prop(m,material('Paving',1.10,.38))
    prop(walls,material('Milk lime',1.026 if room else 1.07,.37))
    prop(edge,material('Coping',1.02,.15))
    if room:prop(over,material('Old boards',1.35,.25))

def street():
    for j,(x,y,z,yaw,name) in enumerate([(-1.035,5.37,3.37,-33,'robe-a'),(1.044,6.19,3.10,-25,'robe-b'),(-.586,13.64,3.55,207,'robe-a')]):
        asset(name,(x,y,z),yaw)
        asset('knot-taut',(x,y,0))
        end=z-(.25 if name=='robe-a' else .30)
        m=Mesh()
        bottom=m.ring([(x+u,y+v,h) for u,v,h in cord(2)])
        n=math.ceil((end-2)/1.35)
        for k in range(n):
            top=m.ring([(x+u,y+v,h) for u,v,h in cord(2+(end-2)*(k+1)/n)])
            line(m,bottom,top,(end-2)/n,k)
            bottom=top
        prop(m,list(loaded.values())[0].materials[0])
        # Ring and foot used for context, excluded from both knot deliveries.
        iron=material('Buffed iron')
        base=Mesh()
        def square(z,r):return base.ring([(x+i*r,y+t*r,z) for i,t in [(-1,-1),(1,-1),(1,1),(-1,1)]])
        a=square(.004,.195);b=square(.06,.195);c=square(.078,.173)
        base.band(a,b,metal);base.band(b,c,edge)
        base.face(c,(7,699,166,879))
        last=first=None
        for t in circ(20):
            arr=base.ring([(x+.18*cos(t)+.022*cos(t)*cos(u),y+.022*sin(u),.304+.18*sin(t)+.022*sin(t)*cos(u)) for u in circ(6)])
            if last:base.band(last,arr,(15,942,91,969),repeat=3)
            else:first=arr
            last=arr
        base.band(last,first,metal,repeat=3)
        base.band(square(.078,.067),square(.155,.042),edge)
        prop(base,iron)
    dummy(.293,5.44)
    stonework(False)
    camera.location=(.04,0,1.74)
    camera.rotation_euler=(Vector((0,7.7,2.05))-camera.location).to_track_quat('-Z','Y').to_euler()
    cam.lens=25.7
def room():
    asset('window-shut',(.29,9.15,.30))
    asset('lamphook',(1.84,6.8,4.12),-16)
    asset('mat',(.909,6.67,.106),-13)
    stonework(True)
    dummy(-.999,5.78)
    camera.location=(.15,0,1.59)
    camera.rotation_euler=(Vector((.14,9.15,1.98))-camera.location).to_track_quat('-Z','Y').to_euler()
    cam.lens=26.5
def distance():
    # Side-by-side proof of the swap at game distance, five samples per pixel.
    cam.type='PERSP'
    cam.lens=34
    camera.location=(0,-45,0)
    camera.rotation_euler=(pi/2,0,0)
    for d in [1,-1]:
        for j,(stem,rot,yaw,z) in enumerate([('robe-a',-21,-24,0),('robe-b',8,-20,0),('knot-taut',0,8,-1.2),('knot-slack',23,-15,-.29),('mat',31,22,0),('window-shut',0,10,-1.65),('lamphook',-21,0,.18)]):
            ob=asset(stem+('-far' if d==-1 else ''),((j-3)*4,0,d*2.2+z),yaw)
            ob.rotation_euler.x=radians(rot)
    scene.cycles.samples=24
    render('distance.png',1600,296)
if 'distance' in args:distance()
elif 'near' in args or 'far' in args:tiles()
else:
    cam.type='PERSP'
    if 'street' in args:street()
    if 'room' in args:room()
    render('street.png' if 'street' in args else 'room.png',1600,940)
