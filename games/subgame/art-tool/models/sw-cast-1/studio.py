# The output GLBs are the sole source of mesh and material data here.
import mathutils as mu
from mathutils import Matrix as M
sc=bpy.context.scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
sc.render.engine='CYCLES'
sc.cycles.samples=2
sc.cycles.use_denoising=False
sc.cycles.max_bounces=0
sc.cycles.use_adaptive_sampling=False
sc.cycles.device='CPU'
sc.render.film_transparent=True
sc.view_settings.view_transform='Standard'
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGBA'
sc.render.resolution_percentage=100
sc.render.filter_size=1.25
sc.world.color=(0,0,0)
bpy.context.preferences.edit.use_global_undo=False
cam=bpy.data.cameras.new('proof')
eye=bpy.data.objects.new('proof',cam)
sc.collection.objects.link(eye)
sc.camera=eye
loaded={}
geo.clear()
shift()
def emission(tex=None,value=None):
    mat=bpy.data.materials.new('proof')
    mat.use_nodes=True
    n=mat.node_tree.nodes
    n.clear()
    out=n.new('ShaderNodeOutputMaterial')
    e=n.new('ShaderNodeEmission')
    if tex:
        t=n.new('ShaderNodeTexImage')
        t.image=tex
        mat.node_tree.links.new(t.outputs[0],e.inputs[0])
    else:e.inputs[0].default_value=(*(pow(t/255,2.2) for t in value),1)
    mat.node_tree.links.new(e.outputs[0],out.inputs[0])
    mat.cycles.emission_sampling='NONE'
    return mat
def load(k):
    global paint
    if k not in loaded:
        bpy.ops.import_scene.gltf(filepath=str(OUT/('sw-'+k+'.glb')),import_shading='FLAT')
        ob=next(t for t in bpy.context.selected_objects if t.type=='MESH')
        me=ob.data
        tex0=next(x.image for x in me.materials[0].node_tree.nodes if x.type=='TEX_IMAGE')
        if not loaded:paint=emission(tex0)
        me.materials.clear();me.materials.append(paint)
        loaded[k]=me
        bpy.data.objects.remove(ob,do_unlink=True)
    return loaded[k]
def add(me,matrix):
    ob=bpy.data.objects.new('display',me)
    sc.collection.objects.link(ob)
    ob.matrix_world=matrix
    return ob
def clear():
    for ob in list(sc.objects):
        if ob!=eye:bpy.data.objects.remove(ob,do_unlink=True)
def render(k,w,h,ss=1,samples=2):
    sc.render.resolution_x=int(w*ss)
    sc.render.resolution_y=int(h*ss)
    sc.cycles.samples=samples
    sc.render.filepath=str(TMP/(k+'.png'))
    bpy.ops.render.render(write_still=True)
def ortho(w):
    cam.type='ORTHO'
    cam.ortho_scale=w
    eye.matrix_world=M.Translation((0,0,50))
def exhibit(k,x,y,w,h,azi,alt,scale=None):
    me=load(k)
    R=M.Rotation(math.radians(alt)-pi/2,4,'X')@M.Rotation(math.radians(azi),4,'Z')
    pts=[R@v.co for v in me.vertices]
    (a,b),(c,d)=bounds(pts,(0,1))
    scale=scale or min(w/(b-a),h/(d-c))
    add(me,M.Translation((x,y,0))@M.Scale(scale,4)@M.Translation((-(a+b)/2,-(c+d)/2,0))@R)
def proofs(names,fname):
    clear();ortho(18)
    for j,k in enumerate(names):
        for i,(a,b) in enumerate([(0,0),(-90,2),(180,8),(44,31),(-130,-26),(0,75)]):
            exhibit(k,(i-2.5)*3,((len(names)-1)/2-j)*2.6,2.85,2.36,a,b)
    render(fname,1800,260*len(names),1,3)
if 'proof' in args:
    proofs(['ladle','basin','block','trim'],'forge')
    if Path('out/sw-rack.glb').exists():proofs(['chain','molds','rack','groove'],'stone')
    if Path('out/sw-six-1.glb').exists():
        clear();ortho(12)
        for j,k in enumerate(['six-1','six-2','six-3','six-4','six-5','six-gap']):
            for i,(a,b) in enumerate([(10,15),(180,25)]):
                exhibit(k,0,(5.5-2*j-i)*.92,10.8,1.02,a,b)
        render('relics',2100,2318,1,3)
def place(k,x=0,y=0,z=0,heading=0):
    return add(load(k),M.Translation((x,y,z))@M.Rotation(math.radians(heading),4,'Z'))
def shot(from_,to,lens):
    cam.type='PERSP'
    cam.lens=lens
    cam.clip_end=250
    eye.location=from_
    eye.rotation_euler=(Vector(to)-Vector(from_)).to_track_quat('-Z','Y').to_euler()
def prop(material):
    v=[];f=[];uv=[]
    for P,U in geo:
        f.append(list(range(len(v),len(v)+len(P))));v+=P;uv+=U
    me=bpy.data.meshes.new('backdrop')
    me.from_pydata(v,[],f);me.update()
    layer=me.uv_layers.new()
    for n,q in enumerate(uv):layer.data[n].uv=q
    me.materials.append(material)
    geo.clear()
    return add(me,M.Identity(4))
def slab(x,y,z,X,Y,Z,front='rock',upper=('rock',.02,.12,.98,.63),bevel=0):
    a=rect((X-x)/2,(Y-y)/2,z,(X+x)/2,(Y+y)/2)
    b=rect((X-x)/2-bevel,(Y-y)/2-bevel,Z,(X+x)/2,(Y+y)/2)
    join(a,b,front);cap(b,upper)
def wall(x,y,z,w,h,trim):
    poly([(x,y,z),(x+w,y,z),(x+w,y,z+h),(x,y,z+h)],trim)
def silhouette(x,y,z,angle=0):
    # Simple standing scale mannequin, 1.800 m from heel to crown
    shift()
    def mass(rings):
        R=[hring(a,b,t,w,d,12) for t,a,b,w,d in rings]
        stack(R,['rock']*len(R),'lead','lead')
    mass([(.79,0,0,.111,.084),(.87,0,0,.155,.109),(.97,-.007,0,.154,.111),(1.08,-.013,0,.137,.104),(1.235,-.012,.008,.17,.12),(1.365,-.009,.018,.199,.12),(1.421,-.005,.015,.205,.098),(1.46,.004,.019,.129,.086),(1.495,.012,.026,.073,.068),(1.56,.015,.035,.069,.068)])
    mass([(1.54,.022,.106,.043,.044),(1.596,.016,.059,.084,.097),(1.679,.009,.051,.098,.117),(1.73,.006,.051,.094,.113),(1.775,.004,.048,.069,.087),(1.8,.002,.048,.028,.037)])
    for q in [-1,1]:
        mass([(1.625,.012+.09*q,.031,.017,.015),(1.672,.012+.095*q,.033,.02,.022),(1.692,.012+.09*q,.029,.013,.012)])
        mass([(.075,.171*q,-.045*q,.044,.057),(.189,.17*q,-.037*q,.045,.054),(.325,.154*q,-.022*q-.017,.071,.078),(.4,.145*q,-.015*q,.075,.082),(.493,.139*q,.023-.01*q,.067,.076),(.57,.131*q,.018,.071,.079),(.694,.109*q,-.001,.096,.108),(.828,.086*q,-.002,.10,.116),(.935,.079*q,0,.085,.088)])
        mass([(0,.182*q,.014-.047*q,.065,.146),(.046,.186*q,.026-.047*q,.064,.156),(.084,.171*q,-.036*q,.057,.098),(.137,.17*q,-.046*q,.045,.055)])
        mass([(1.438,.176*q,.019,.021,.034),(1.38,.203*q,.016,.07,.079),(1.307,.211*q,.009,.073,.075),(1.163,.237*q,-.019,.054,.056),(1.095,.247*q,-.016,.048,.053),(1.015,.249*q,-.002,.055,.064),(.891,.257*q,.031,.037,.042),(.833,.258*q,.047,.035,.039),(.791,.259*q,.053,.04,.057),(.723,.252*q,.071,.031,.041),(.708,.25*q,.075,.017,.016)])
        mass([(.814,.233*q,.084,.015,.024),(.772,.22*q,.106,.016,.021),(.752,.221*q,.117,.011,.013)])
    ob=prop(emission(value=(22,21,20)))
    ob.location=(x,y,z);ob.rotation_euler.z=math.radians(angle)
def darkwash(value):
    mat=paint.copy()
    e=next(n for n in mat.node_tree.nodes if n.type=='EMISSION')
    e.inputs[1].default_value=value
    return mat
def shelves():
    clear()
    shift()
    for j in range(5):
        place('rack',0,0,2*j)
        place('six-'+str(5-j),0,0,1.05+2*j)
    wall(-20,1.38,-4,38,20,('rock',0,0,.53,.43))
    prop(darkwash(.36))
    for j in range(5):
        wall(-4.16,.426,2*j,8.32,2,('iron',0,.23,1,.54))
    prop(darkwash(.73))
    # A strip of pale lead behind the scale figure
    wall(-7.73,.98,-.44,3.62,13.4,('milk',.14,.07,.94,.99))
    prop(paint)
    for q in [-1,1]:
        x=q*4.382
        for j in range(4):
            slab(x-.393,-.26,j*3.18,x+.393,.93,j*3.18+3.17,tile('rock',j*2+int(q),.428,.08,.79),bevel=.038)
            slab(x-.506,-.388,j*3.18,x+.506,1,j*3.18+.232,'lip')
    slab(-7.8,-.65,-.6,-6.31,1.05,12.8,('rock',.26,.1,.81,.67))
    prop(darkwash(.63))
    for j in range(3):
        for q in range(6):
            x=q*3-9-(j%2)*1.55
            slab(x,-2.375*j-1.716,-.38,x+2.98,.64-2.375*j,0,'rim',tile('rock',q+j,.81,.299,.86),.016)
    wall(-8,1,-2,16,2,'milk')
    slab(-12,-19,-.48,11,5,-.392,'milk','milk')
    prop(paint)
    silhouette(-5.267,-.82,.002,-31)
    shot((-3.32,-31.1,6.91),(-.743,-.1,4.95),96)
    render('shelves',1600,1590,1.5,4)
def suspension(x,y,z,r):
    # The last repeat ends on a complete transverse link. Omit only the
    # unpaired half at the bottom of this display chain.
    if 'end' not in loaded:
        me=load('chain').copy()
        mesh=bmesh.new()
        mesh.from_mesh(me)
        end=set(v for v in mesh.verts if v.co.z<1e-5)
        todo=list(end)
        while todo:
            v=todo.pop()
            for e in v.link_edges:
                u=e.other_vert(v)
                if u not in end:
                    end.add(u)
                    todo.append(u)
        bmesh.ops.delete(mesh,geom=list(end),context='VERTS')
        mesh.to_mesh(me)
        mesh.free()
        loaded['end']=me
    x+=.006*cos(math.radians(r))
    y+=.006*sin(math.radians(r))
    for i in range(6):
        place('chain' if i else 'end',x,y,z+1.889+2*i,r)
def hall():
    clear()
    shift()
    for k,(x,y,z,r) in enumerate([(-4.766,-1.602,3.426,43),(-3.17,3.29,1.523,-24),(-.526,7.01,3.952,26)]):
        place('ladle',x,y,z,r)
        suspension(x,y,z,r)
    for i in range(3):place('trim',1.42+i*2,3.375,0)
    place('basin',3.92,-1.204,0)
    place('block',.468,-.236,0,-8)
    slab(-30,-20,-1.12,28,26,-.36,'milk','milk')
    prop(paint)
    for j in range(4):
        for k in range(4):
            x=-.46+j*2.62
            y=-3.2+k*2.455
            slab(x,y,-.377,x+2.617,y+2.451,0, 'rim',tile('rock',j+3*k,.665,.408,.815),.028)
    for j in range(4):
        x=-10.4+j*2.68
        slab(x,-7.6,-.54,x+2.67,-3.86+.205*sin(4*j),.024,'rim',tile('rock',j,.776,.532,.88),.039)
    for j in range(2):
        slab(-3.06+j*1.29,-4.38,-.401,-1.78+j*1.29,-2.616,0, 'rim',tile('rock',j,.7,.43,.96),.017)
    prop(darkwash(.65))
    for j in range(8):
        x=-22+j*6.7
        wall(x,12,-.4,6.73,11,tile('iron',j,.775,.01,.766))
        slab(x-.89,9.4,-.46,x+.89,12,12,tile('rock',j,.42,.01,.77),bevel=.41)
        slab(x-1.27,9.01,-.41,x+1.27,12,2.296,tile('rock',j,.56,.01,.73),bevel=.29)
        slab(x-1.31,8.89,2.29,x+1.31,12,2.59,tile('rim',j,.657))
        slab(x-1.31,8.89,5.73,x+1.31,12,6.02,tile('rim',j,.657))
    for j in range(5):
        slab(-14,10-4*j,-.39,-11+j*.046,13.98-4*j,18,tile('rock',j,.47,.02,.87))
    prop(darkwash(.287))
    for j in range(11):
        x=-17+j*3.42
        slab(x,8.41,-.41,x+3.419,11,.121+.092*cos(j),tile('rock',j,.71,.11,.96),tile('rock',j,.72,.4,.88),bevel=.18)
        slab(x-.64,9.4,.094,x+2.781,11,.618+.078*sin(j),tile('rock',j,.642,.14,.8),tile('rock',j,.59,.12,.69),bevel=.09)
    prop(darkwash(.816))
    silhouette(-1.91,-2.994,.005,33)
    shot((6.05,-18.97,6.41),(.036,1.662,2.595),45.6)
    render('hall',1600,932,1.5,4)
if 'stages' in args:
    shelves()
    hall()
def catalog(far=False):
    suffix='-far' if far else ''
    panels=[]
    def plate(k,x,y,w,h,a,b):
        panels.append((k+suffix,x,y,w,h,a,b))
    legends=[]
    def grid(k,x,y,w,h,a,b,u,v):
        plate(k,x+10,y+6,w/2-20,h-52,a,b)
        plate(k,x+w/2+10,y+6,w/2-20,h-52,u,v)
        legends.append(('sw-'+k+suffix,x,y+h-32,w))
    for i in range(6):
        k='six-'+(str(i+1) if i<5 else 'gap')
        grid(k,0,i*190,1600,190,7,13,-169,21)
    grid('rack',0,1140,1600,310,-8,8,157,19)
    grid('ladle',0,1450,800,418,26,20,-135,-29)
    grid('block',800,1450,505,418,-28,32,139,11)
    grid('chain',1305,1450,295,418,14,5,104,13)
    grid('trim',0,1868,800,348,-28,27,146,14)
    grid('basin',800,1868,800,348,17,30,152,18)
    grid('molds',0,2216,864,384,-25,36,154,20)
    grid('groove',864,2216,736,384,23,61,139,52)
    # Orthographic render in two plates for a bounded memory footprint
    for n,(top,bot) in enumerate([(0,1140),(1140,2600)]):
        clear();ortho(16)
        for k,x,y,w,h,a,b in panels:
            if top<=y<bot:exhibit(k,(x+.5*w-800)/100,((bot+top)*.5-y-.5*h)/100,w/100,h/100,a,b)
        render('panels'+suffix+str(n),1600,bot-top,1.5,3)
    Path('tmp/labels'+suffix+'.json').write_text(json.dumps(legends))
def distant():
    clear();ortho(45)
    for j,k in enumerate(['six-1','six-2','six-3','six-4','six-5','six-gap','rack','trim','basin','block','chain','groove','ladle','molds']):
        x=-16.875+11.25*(j%4)
        y=14-j//4*9
        for f in [0,1]:
            exhibit(k+('-far' if f else ''),x,y-3.9*f,10,3.2,19,17,1)
    render('distance',1600,1280,1,6)
if 'gallery' in args:
    catalog()
    catalog(True)
    distant()

def studies():
    # Read back only the last two castings, preserving the actual UV seams.
    def part(row,idx,far):
        obj=load('six-'+str(row)+('-far' if far else '')).copy()
        m=bmesh.new()
        m.from_mesh(obj)
        x=centres[idx]
        bmesh.ops.delete(m,geom=[v for v in m.verts if abs(v.co.x-x)>.46],context='VERTS')
        for v in m.verts:v.co.x-=x
        m.to_mesh(obj)
        m.free()
        key='detail_'+str((row,idx,far))
        loaded[key]=obj
        return key
    angles=[(0,0),(90,0),(-90,4),(180,6),(18,23),(-45,-21)]
    clear()
    ortho(16.2)
    for i,(a,b) in enumerate(angles):
        for j in [-1,0,1]:
            R=M.Rotation(math.radians(b)-pi/2,4,'X')@M.Rotation(math.radians(a),4,'Z')
            add(load('chain'),M.Translation(((i-2.5)*2.70,0,0))@M.Scale(2.58,4)@R@M.Translation((0,0,j*2-1)))
    render('links',1728,1152,1,5)
    clear();ortho(18)
    for j,(n,idx) in enumerate([(1,4),(2,4),(1,5),(2,5),(3,5)]):
        key=part(n,idx,False)
        for i,(a,b) in enumerate(angles):
            exhibit(key,(i-2.5)*3,(2-j)*3,2.8,2.82,a,b,2.99)
    render('newcasts',1980,1650,1,4)
    clear();ortho(18)
    for j,(n,idx) in enumerate([(1,4),(2,4),(1,5),(2,5),(3,5)]):
        key=part(n,idx,True)
        for i,(a,b) in enumerate(angles):
            exhibit(key,(i-2.5)*3,(2-j)*3,2.8,2.82,a,b,2.99)
    render('smallcasts',1500,1250,1,3)
    clear();ortho(8.4)
    for j in range(6):
        for i in range(2):
            k=part(1+j//2,4+i,j%2)
            exhibit(k,(i-.5)*1.41,(2.5-j)*1.43,1.33,1.28,11,13,1.53)
        for i in [0,1]:
            a=load('six-'+str(1+j//2)+('-far' if j%2 else ''))
            add(a,M.Translation(((-1 if i==0 else 1)*2.83,(2.5-j)*1.43-.13,0))@M.Scale(.354,4)@M.Rotation(math.radians(-80 if i==0 else -106),4,'X')@M.Rotation(math.radians(0 if i==0 else 24),4,'Z'))
    render('reduction',1320,1350,1,4)
if 'studies' in args:studies()

def closeup():
    # A closer look at only the revised parts, from the delivered files.
    clear()
    shift()
    load('chain')
    wall(-6,1.4,-1,12,6,('milk',.08,.02,.9,.98))
    prop(paint)
    wall(-1.175,.55,-1,6,6,('iron',.024,.038,.847,.619))
    prop(darkwash(.7))
    for k in range(3):
        h=2.26-k*1.03
        me=load('six-'+str(k+1)).copy()
        bm=bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.x<1.21],context='VERTS')
        bm.to_mesh(me)
        bm.free()
        add(me,M.Translation((-2.21,0,h)))
        slab(-1.104,-.394,h-.136,2.45,.429,h,'lip','shelf',.009)
    slab(-1.224,-.261,-1,-1.093,.452,5,tile('rock',1,.145,.072,.87))
    prop(paint)
    for x,r,h in [(-1.594,31,-.159),(1.612,72,.142)]:
        for j in range(-1,3):place('chain',x,-.66,h+2*j,r)
    ortho(3.86)
    eye.matrix_world=M.Translation((-.011,0,1.58))@M.Rotation(math.radians(83),4,'X')@M.Translation((0,0,35))
    render('revisions',1600,1290,1,8)
if 'detail' in args:closeup()
