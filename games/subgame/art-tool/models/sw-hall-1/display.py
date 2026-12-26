"""Review plates. Uses unlit camera colour for every asset, lit matte surround only."""
def flat(name,col):
    mat=bpy.data.materials.new(name)
    emit(mat,col)
    return mat

def human(x,y):
    # Plain walking scale mannequin in a short coat. Local +Y is forward.
    coal=flat('Scale','282627')
    def form(rows,n=12):
        vs=[];fs=[]
        for j,(cx,cy,z,w,d) in enumerate(rows):
            vs.extend((cx+w*math.cos(i*math.tau/n),cy+d*math.sin(i*math.tau/n),z) for i in range(n))
            if j:
                for i in range(n):
                    k=(j-1)*n+i;l=(j-1)*n+(i+1)%n
                    fs.append((k,l,l+n,k+n))
        fs+=[tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))]
        o=slab(vs,fs,coal)
        o.rotation_euler.z=.39
        o.location=(x,y,0)
    form([(0,.00,.79,.237,.14),(0,0,.98,.195,.133),(0,.013,1.095,.158,.128),(0,.015,1.27,.188,.14),
          (0,.02,1.393,.243,.148),(0,.026,1.45,.222,.121),(0,.036,1.512,.112,.082),
          (0,.038,1.58,.064,.068)])
    form([(0,.073,1.54,.063,.073),(0,.066,1.609,.098,.101),(0,.056,1.71,.099,.113),
          (0,.048,1.76,.075,.09),(0,.04,1.796,.031,.053),(0,.04,1.80,.009,.023)])
    for k in (-1,1):
        q=.114*k
        form([(q*1.69,q*1.2,.065,.048,.064),(q*1.66,q*1.3,.17,.053,.065),(q*1.51,q*.98,.323,.078,.076),
              (q*1.37,q*.83,.445,.071,.077),(q*1.23,q*.93+.032,.515,.076,.079),(q*1.04,.04*k,.735,.108,.112),(q*.89,0,.91,.114,.119)])
        form([(q*1.74,.07+q*1.25,0,.067,.132),(q*1.74,.07+q*1.25,.054,.068,.131),(q*1.65,.008+q*1.25,.13,.055,.075)])
        form([(.315*k,-q,.76,.023,.033),(.313*k,-q,.819,.039,.058),(.307*k,-q,.897,.037,.048),(.304*k,-q,.939,.052,.06),
              (.294*k,-q*.84,1.078,.062,.074),(.285*k,-q*.67,1.137,.054,.062),(.253*k,-q*.25,1.29,.073,.074),
              (.211*k,-q*.13,1.415,.074,.079),(.19*k,0,1.459,.035,.039)])
def set_matte(name,base,albedo):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    nt=mat.node_tree
    node=nt.nodes.new('ShaderNodeBsdfDiffuse')
    node.inputs[0].default_value=rgb(albedo)
    glow=emit(mat,base)
    add=nt.nodes.new('ShaderNodeAddShader')
    nt.links.new(glow.outputs[0],add.inputs[0])
    nt.links.new(node.outputs[0],add.inputs[1])
    nt.links.new(add.outputs[0],nt.nodes['Material Output'].inputs[0])
    return mat
def wall(samp):
    clear()
    sky=sc.world.node_tree.nodes['Background']
    sky.inputs[0].default_value=rgb('eee9e0')
    lp=sc.world.node_tree.nodes.new('ShaderNodeLightPath')
    sc.world.node_tree.links.new(lp.outputs['Is Camera Ray'],sky.inputs[1])
    sc.world.cycles.sampling_method='NONE'
    slab([(-20,0,0),(20,0,0),(20,0,12),(-20,0,12)],[(0,1,2,3)],set_matte('Lime','888586','e6e4e2'))
    slab([(-160,-150,0),(160,-150,0),(160,80,0),(-160,80,0)],[(0,1,2,3)],set_matte('Clay','797477','b8b3ad'))
    sun=bpy.data.lights.new('Left','SUN')
    sun.energy=3.28;sun.angle=math.radians(3.5)
    light=object_at('Left',sun)
    light.rotation_euler=Vector((.82,.83,-1.44)).to_track_quat('-Z','Y').to_euler()
    prop('sw-buttress-high',-15.1)
    for x in (-5.62,12.58):prop('sw-buttress',x)
    prop('sw-breach',2.45)
    human(-.99,-1.82)
    render('distant',1600,548,(0,-25,2.85),(0,0,5.39),fov=79.6,samples=samp)
    render('close',1600,864,(5.95,-8,1.85),(-.68,0,2.78),fov=79.5,samples=samp)
    sc.world.node_tree.nodes['Background'].inputs[0].default_value=rgb(paper)

def labels(title,x,left,right,z,mat):
    cu=bpy.data.curves.new('Caption','FONT')
    cu.body=title
    cu.align_x='CENTER'
    cu.align_y='CENTER'
    cu.size=.393
    cu.space_character=1.18
    cu.materials.append(mat)
    o=object_at('Caption',cu,(x,0,z))
    o.rotation_euler.x=math.pi/2
    l=.130*len(title)+.08
    for a,b in [(left,x-l),(x+l,right)]:
        slab([(a,.02,z-.011),(b,.02,z-.011),(b,.02,z+.011),(a,.02,z+.011)],[(0,1,2,3)],mat)
def row(far,samp):
    clear()
    suf='-far' if far else ''
    k=.86 if far else 1.
    w=30.0
    angle=8.0
    sz=565 if far else 645
    # Rotate display rigs around their own centres so that the labels stay level.
    for name,left,right,rot,s in [
            ('sw-buttress',-14.54,-6.7,[2,-55],1.09),
            ('sw-buttress-high',-6.15,.95,[-3,55],.845),
            ('sw-breach',1.53,14.54,[-6,44],1.075)]:
        for i,a in enumerate(rot):
            x=left+(right-left)*(.25+.50*i)
            if name=='sw-breach':x+=(.19 if i else .12)
            depth={'sw-buttress':.86,'sw-buttress-high':.99,'sw-breach':.51}[name]
            o=prop(name+suf,x,0,a,s*k)
            o.location.x-=math.sin(math.radians(a))*depth*s*k
            o.location.y=math.cos(math.radians(a))*depth*s*k
            o.location.z=.46
            # Trim the hidden, below-ground part only on the display copies.
            import bmesh
            bm=bmesh.new();bm.from_mesh(o.data)
            bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],
                     dist=1e-6,plane_co=(0,0,0),plane_no=(0,0,1),clear_inner=True)
            da=o.data.copy()
            bm.to_mesh(da);bm.free()
            o.data=da
            from mathutils import Matrix
            o.rotation_euler=(Matrix.Rotation(math.radians(angle),3,'X') @ Matrix.Rotation(math.radians(a),3,'Z')).to_euler()
        labels(name+suf,(left+right)*.5,left,right,-.38,flat('Ink','4a423d'))
    z=w*.5*sz/1600-1.09
    render('reduced' if far else 'normal',1600,sz,(0,-26,z),(0,0,z),w,samples=samp)

def sheet():
    # Place the four Cycles renders without resampling them.
    panels=[]
    for n in ['distant','close','normal','reduced']:
        im=bpy.data.images.load(str(tmp/(n+'.png')),check_existing=False)
        w,h=im.size
        px=np.empty((h,w,4),dtype='f');im.pixels.foreach_get(px.ravel())
        panels.append(np.where(px<.04045,px/12.92,((px+.055)/1.055)**2.4))
    line=np.tile(np.float32(rgb('756d65')),(2,w,1))
    allpx=np.concatenate([panels[3],line,panels[2],line,panels[1],line,panels[0]])
    im=bpy.data.images.new('Contact sheet',w,len(allpx),alpha=False,float_buffer=True)
    im.pixels.foreach_set(allpx.ravel())
    im.save_render(str(out/'sheet.png'),scene=sc)
