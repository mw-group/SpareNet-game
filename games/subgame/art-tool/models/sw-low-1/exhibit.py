"""Unlit proofing rig. It has no reference to the source geometry or the atlas on disk."""
from pathlib import Path
import bpy,math,sys,json
from mathutils import Vector,Matrix
from math import sin,cos,radians
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'out'
TMP=ROOT/'tmp'
NAMES=['halfdoor','lowwindow','brace','lowsign','load','oldfloor','pane','pane-clean','pane-dark']
def rgb(c):
    return tuple(((v/255+.055)/1.055)**2.4 if v>10 else v/3294.6 for v in c)+(1.,)
def ink(col=None,img=None,cull=False):
    a=bpy.data.materials.new('Proof')
    a.use_nodes=True
    nodes=a.node_tree.nodes
    link=a.node_tree.links.new
    nodes.clear()
    out=nodes.new('ShaderNodeOutputMaterial')
    e=nodes.new('ShaderNodeEmission')
    if img:
        t=nodes.new('ShaderNodeTexImage')
        t.image=img
        link(t.outputs['Color'],e.inputs['Color'])
    else:e.inputs[0].default_value=rgb(col)
    if cull:
        geo=nodes.new('ShaderNodeNewGeometry')
        mix=nodes.new('ShaderNodeMixShader')
        link(geo.outputs['Backfacing'],mix.inputs[0])
        link(e.outputs[0],mix.inputs[1])
        link(nodes.new('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[2])
        e=mix
    link(e.outputs[0],out.inputs[0])
    return a
def ingest():
    global library,paint
    library={}
    for path in sorted(OUT.glob('sw-*.glb')):
        bpy.ops.import_scene.gltf(filepath=str(path),merge_vertices=False,import_shading='NORMALS')
        obj=bpy.context.selected_objects[0]
        mesh=obj.data
        assert mesh.uv_layers and mesh.materials
        if not library:
            tex=next(t for t in mesh.materials[0].node_tree.nodes if t.type=='TEX_IMAGE')
            paint=ink(img=tex.image,cull=True)
        mesh.materials.clear()
        mesh.materials.append(paint)
        mesh.use_fake_user=True
        library[path.stem[3:]]=mesh
        bpy.data.objects.remove(obj,do_unlink=True)
    assert len(library)==18
def spawn(mesh,label='part'):
    a=bpy.data.objects.new(label,mesh)
    bpy.context.scene.collection.objects.link(a)
    return a
def setup(w,h,ortho=True,spp=4,bg=(226,220,209)):
    global W,H,CAM
    W,H=w,h
    s=bpy.context.scene
    s.render.engine='CYCLES'
    s.cycles.device='CPU'
    s.cycles.samples=spp
    s.cycles.use_denoising=False
    s.cycles.max_bounces=0
    s.cycles.transparent_max_bounces=18
    s.cycles.use_adaptive_sampling=False
    s.render.resolution_x=w
    s.render.resolution_y=h
    s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
    s.view_settings.view_transform='Standard'
    s.render.dither_intensity=0
    s.world=bpy.data.worlds.new('Paper')
    s.world.color=rgb(bg)[:3]
    s.world.use_nodes=True
    s.world.node_tree.nodes.get('Background').inputs[0].default_value=rgb(bg)
    s.render.film_transparent=False
    CAM=bpy.data.cameras.new('Camera')
    cam=spawn(CAM,'Camera')
    s.camera=cam
    if ortho:
        CAM.type='ORTHO'
        CAM.ortho_scale=max(w,h)*.01
        CAM.sensor_fit='AUTO'
        cam.location=(0,0,18)
    return cam
def render(name):
    s=bpy.context.scene
    s.render.filepath=str(TMP/(name+'.png'))
    bpy.ops.render.render(write_still=True)
def portrait(name,x,y,w,h,theta,elev,scale=None):
    a=spawn(library[name])
    ph,el=radians(theta),radians(elev)
    m=Matrix(((cos(ph),sin(ph),0),(-sin(ph)*sin(el),cos(ph)*sin(el),cos(el)),(sin(ph)*cos(el),-cos(ph)*cos(el),sin(el))))
    points=[m@v.co for v in a.data.vertices]
    u,v,z=zip(*points)
    fac=scale or min(w/max(.0001,max(u)-min(u)),h/max(.0001,max(v)-min(v)))
    offset=Vector((x-W*.5,H*.5-y,0))-(Vector((min(u),min(v),min(z)))+Vector((max(u),max(v),max(z))))*(fac/2)
    a.matrix_world=Matrix.Translation(offset*.01) @ (m*(fac*.01)).to_4x4()
def review():
    ingest()
    setup(1800,1998,spp=3)
    for i,n in enumerate(NAMES):
        for j,(p,e) in enumerate([(0,0),(90,0),(180,0),(-55,26),(33,-24),(0,70),(33,24),(33,24)]):
            if j in [6,7] and n in ('oldfloor','pane','pane-clean','pane-dark'):e=51
            portrait(n+('-far' if j==7 else ''),225*j+112,i*222+111,202,200,p,e)
    render('review')
    for a in list(bpy.context.scene.objects):
        bpy.data.objects.remove(a,do_unlink=True)
    setup(2070,350,spp=8)
    for i,n in enumerate(NAMES):
        for j in range(4):
            portrait(n+('-far' if j%2 else ''),230*i+115,88 if j<2 else 260,190,160,24,37 if i>=5 else 11,scale=32 if j<2 else 16)
            # Put each pair on opposite sides of centre.
            bpy.context.scene.objects[-1].location.x+=(.64 if j%2 else -.64) if n=="oldfloor" else (.50 if j%2 else -.50)
    render('distance')
# The following scenery is a scale jig for the catalogue, never written into a GLB.
def atmosphere(m,start=10,end=37):
    # Dry paper visible through the furthest architecture.
    nd=m.node_tree.nodes
    link=m.node_tree.links.new
    em=next(n for n in nd if n.type=='EMISSION')
    col=em.inputs[0]
    cam=nd.new('ShaderNodeCameraData')
    blend=nd.new('ShaderNodeMapRange')
    blend.inputs[1].default_value=start
    blend.inputs[2].default_value=end
    blend.inputs[4].default_value=.98
    link(cam.outputs[1],blend.inputs[0])
    mix=nd.new('ShaderNodeMixRGB')
    if col.links:link(col.links[0].from_socket,mix.inputs[1])
    else:mix.inputs[1].default_value=col.default_value
    mix.inputs[2].default_value=rgb((224,216,202))
    sq=nd.new('ShaderNodeMath')
    sq.operation='POWER'
    sq.inputs[1].default_value=1.9
    link(blend.outputs[0],sq.inputs[0])
    link(sq.outputs[0],mix.inputs[0])
    link(mix.outputs[0],col)
    return m
def part(name,x,y,z=0,angle=0):
    a=spawn(library[name])
    a.location=(x,y,z)
    a.rotation_euler.z=radians(angle)
    return a
def geo(label,v,f,material,uv=None):
    m=bpy.data.meshes.new(label)
    m.from_pydata(v,[],f)
    if uv:
        layer=m.uv_layers.new(name='UVMap')
        for i,l in enumerate(m.loops):
            layer.data[i].uv=uv[l.vertex_index]
    m.materials.append(material)
    m.update()
    return spawn(m,label)
def figure(x,y):
    # A quiet standing pose seen from the back. All dimensions are metres.
    shade=[ink(c) for c in ((16,15,15),(23,21,21),(30,28,26),(37,34,32),(44,41,38))]
    def ring(rows,c=1,n=16,flutes=0):
        v=[];f=[]
        for j,r in enumerate(rows):
            z,rx,ry,xx,yy=r[:5]
            for i in range(n):
                a=i*2*math.pi/n
                k=1+flutes*(1-j/len(rows))*(.6*cos(8*a)+.45*sin(5*a))
                dz=r[5](a,i) if len(r)>5 else 0
                v.append((x+xx*.945+(yy-.02)*.33+k*rx*cos(a),y+yy-xx*.33+k*ry*sin(a),z+dz))
                if j:
                    b=n*j+i;d=n*j+((i+1)%n)
                    f.append((b-n,d-n,d,b))
        f+=[tuple(range(n))[::-1],tuple(range(len(v)-n,len(v)))]
        return geo('Man',v,f,shade[c])
    for i in [-1,1]:
        k=i*.127
        a=.162*i
        ring([(0,.072,.143,k,a+.063),(.051,.073,.15,k,a+.067),(.091,.065,.121,k,a+.04),(.151,.055,.067,k,a),(.23,.064,.069,k*.97,a),(.321,.076,.08,k*.93,a*.84),(.395,.066,.065,k*.9,a*.76)],0)
        ring([(.28,.076,.085,k*.95,a),(.38,.087,.089,k*.915,a*.7),(.406,.081,.08,k*.904,a*.68)],2)
        ring([(.35,.067,.075,k*.9,a*.76),(.46,.074,.08,k*.88,a*.64),(.505,.088,.091,k*.86,a*.7+.03),(.535,.075,.096,k*.87,a*.72+.025),(.59,.087,.1,k*.835,a*.7+.013),(.69,.098,.111,k*.75,a*.48),(.898,.112,.118,k*.64,0),(.97,.085,.084,k*.62,0)],1 if i>0 else 0)
    ring([(.85,.17,.114,0,0),(1.064,.155,.11,-.01,0),(1.294,.192,.128,-.008,.009),(1.426,.225,.115,0,.022),(1.495,.14,.10,0,.032),(1.53,.074,.075,.006,.026)],1)
    for i in (-1,1):
        ring([(.81,.036,.044,i*.344,-i*.112),(.87,.04,.059,i*.343,-i*.10),(.926,.039,.036,i*.314,-i*.087),(1.04,.053,.06,i*.294,-i*.052),(1.143,.057,.061,i*.27,-i*.05),(1.23,.057,.067,i*.247,-i*.047),(1.385,.086,.083,i*.2,-i*.026),(1.441,.064,.06,i*.16,-i*.021)],0)
        ring([(.943,.048,.05,i*.314,-i*.087),(1.055,.06,.07,i*.293,-i*.055),(1.075,.064,.073,i*.27,-i*.05)],2)
        ring([(1.097,.061,.074,i*.27,-i*.054),(1.172,.072,.083,i*.265,-i*.049),(1.22,.064,.08,i*.252,-i*.042),(1.355,.086,.091,i*.225,-i*.032),(1.436,.075,.071,i*.181,-i*.011)],1)
    # Mitten and turned thumb seen in silhouette.
    for side in [-1,1]:
        ring([(.807,.031,.034,side*.346,-side*.118),(.829,.043,.045,side*.344,-side*.115),(.86,.041,.047,side*.34,-side*.107)],0)
        ring([(.819,.013,.014,side*.305,-side*.08),(.847,.021,.028,side*.309,-side*.089),(.888,.017,.011,side*.312,-side*.092)],0)
    # Vent in the coat, and the oblique fold of the shoulder wrap.
    ring([(.668,.249,.166,-.033,-.04,lambda a,i:.10*cos(3*a)+.038*sin(7*a)),(.954,.197,.142,-.015,-.018),(1.072,.167,.122,0,0)],1,28,.11)
    ring([(1.065,.181,.131,-.01,0),(1.113,.18,.134,-.008,0)],0)
    ring([(1.136,.274,.185,-.029,-.049,lambda a,i:.19*cos(a)-.046*sin(4*a)+.055*sin(i*4)),(1.315,.294,.182,-.01,-.015,lambda a,i:.055*cos(a)),(1.436,.248,.142,.004,.006),(1.529,.132,.118,.009,.012)],2,36,.063)
    ring([(1.36,.052,.029,.03,-.151),(1.425,.143,.111,.018,-.05),(1.502,.171,.142,.013,-.003),(1.556,.137,.132,.01,.012),(1.545,.057,.056,.01,.035)],3,22,.13)
    ring([(1.491,.068,.075,.01,.035),(1.604,.077,.079,.017,.04),(1.661,.093,.099,.02,.042),(1.735,.087,.084,.02,.04),(1.76,.049,.043,.02,.04)],1)
    ring([(1.534,.073,.092,.016,.018,lambda a,i:.022*cos(i*31.78)),(1.584,.094,.098,.015,.028),(1.65,.114,.117,.012,.028),(1.723,.115,.112,.012,.03),(1.766,.082,.084,.014,.036),(1.793,.034,.055,-.008,.034),(1.8,.01,.016,.015,.033)],0,28,.095)
    for k in range(13):
        t=2*math.pi*k/13
        u,v=cos(t),sin(t)
        ring([(1.575+.037*cos(4*t),.001,.001,.016+u*.143,.023+v*.13),(1.668+.034*sin(t),.023,.031,.015+u*.094,.03+v*.095),(1.726,.011,.02,.013+u*.084,.033+v*.083)],0,6)
def scenery_material():
    a=ink(img=next(n.image for n in paint.node_tree.nodes if n.type=='TEX_IMAGE'))
    nd=a.node_tree.nodes;link=a.node_tree.links.new
    attr=nd.new('ShaderNodeAttribute')
    attr.attribute_name='Patina'
    em=next(n for n in nd if n.type=='EMISSION')
    tx=next(n for n in nd if n.type=='TEX_IMAGE')
    mul=nd.new('ShaderNodeMixRGB')
    mul.blend_type='MULTIPLY'
    mul.inputs[0].default_value=1.
    link(tx.outputs[0],mul.inputs[1]);link(attr.outputs[0],mul.inputs[2])
    add=nd.new('ShaderNodeMixRGB')
    add.blend_type='ADD'
    add.inputs[0].default_value=1.
    link(mul.outputs[0],add.inputs[1])
    lift=nd.new('ShaderNodeAttribute')
    lift.attribute_name='Wash'
    link(lift.outputs[0],add.inputs[2])
    link(add.outputs[0],em.inputs[0])
    atmosphere(a,8.6,38)
    return a
def surface(vs,uv,light):
    k=len(scenepoints)
    scenepoints.extend(vs)
    sceneuv.extend([(u/1024,1-v/1024) for u,v in uv])
    shades.extend(light)
    scenefaces.append([k,k+1,k+2,k+3])
def street():
    import random
    import numpy as np
    global scenepoints,scenefaces,sceneuv,shades
    scenepoints=[];scenefaces=[];sceneuv=[];shades=[]
    rand=random.Random(1993)
    ingest()
    cam=setup(1600,940,False,15,(233,225,211))
    cam.location=(-.98,-5.56,1.92)
    cam.rotation_euler=(Vector((.79,3.5,1.58))-cam.location).to_track_quat('-Z','Y').to_euler()
    CAM.lens=25.5
    CAM.sensor_width=36
    atmosphere(paint,9.5,38)
    A=3.45
    post=[-1.31,5.32,11.32,17.32,23.32,29.32,35.32]
    hx,hy=-.609,1.21
    figure(hx,hy)
    # The posts meet at the cast shoe. Each pair carries one cross slab.
    for k in (-1,1):
        for j,m in enumerate(post):
            for z in (0,3.5):part('brace',k*(A-.35),m,z,0 if k<0 else -90)
            def wall(n,u,z=0):
                part(n,k*(A-(.35 if n=='lowsign' else 0)),m+u,z,-k*90)
            if k==1 or j%2:
                wall('halfdoor',1.95 if j==0 else 1.71)
                wall('lowsign',3.23 if j==0 else 3.03)
                wall('lowwindow',5.07 if j==0 else 4.58)
            else:
                wall('lowwindow',2.32)
                wall('halfdoor',4.52)
            if j<5:
                wall('lowwindow',4.32 if k==1 else 1.65,3.5)
                wall('halfdoor',1.62 if k==1 else 4.14,3.5)
    for x,y,n in [(.53,.25,'pane-clean'),(-2.45,.28,'pane-dark'),(1.9,2.31,'pane'),(.84,4.75,'pane'),(1.65,7.5,'pane-dark'),(-1.42,9.4,'pane'),(.62,11.8,'pane-dark'),(-.33,14.4,'pane'),(1.66,16.6,'pane'),(-1.6,19.8,'pane')]:
        part(n,x,y)
    loads=[(-2.23,6.34),(2.27,9.36),(-2.34,15.55),(2.35,22.2)]
    for x,y in loads:part('load',x,y,0,0 if x<0 else -90)
    # Plain planes for the street with a muted paper wash and contact underpainting.
    def backdrop_light(x,y,z):
        band=abs(x)
        ao=max(0,min(1,(A-band)/1.6))**.52
        cleft=min(abs(y-m) for m in post)
        q=(.205+.72*ao)*(.99-.23*math.exp(-.6*cleft**2))
        def touch(x,y):
            return math.exp(-x*x-y*y)
        q*=1-.54*touch((x-hx+.11)/.56,(y-hy+.13)/.24)-.26*touch((x-hx+.43)/.89,(y-hy+.52)/.66)
        for dx in (-.135,.135):q*=1-.60*touch((x-hx-dx)/.131,(y-hy-.055-dx*.7)/.205)
        if band>A-1.56:q*=1-.77*touch((band-A+.34)/.62,cleft/.44)
        for lx,ly in loads:
            if abs(y-ly)<2.35:
                lxw,lyw=(.94,.51) if lx<0 else (.51,.94)
                q*=1-.87*touch(max(0,abs(x-lx)-lxw)/.37,max(0,abs(y-ly)-lyw)/.31)
        q*=1+.235*math.exp(-.09*(y-1.9)**2)
        q*=1-.20*touch((band-A+.08)/.23,0)
        for px,py in [(.53,.25),(-2.45,.28),(1.9,2.31)]:
            q*=1-.45*touch(max(0,abs(x-px)-.536)/.172,max(0,abs(y-py)-.352)/.121)
        return (.54*q, .113*q)
    def fill(p,q,r,s,box,nx,ny,lum):
        u,t,U,B=box
        row=[]
        for j in range(ny+1):
            a=j/ny; old=row;row=[]
            for i in range(nx+1):
                b=i/nx
                at=tuple((1-a)*((1-b)*k+b*l)+a*((1-b)*m+b*n) for k,l,m,n in zip(p,q,s,r))
                row.append((at,(u+(U-u)*b,B+(t-B)*a),lum(*at)))
                if i*j:surface(*zip(old[i-1],old[i],row[i],row[i-1]))
    joint=atmosphere(ink((53,49,46)),6,31)
    geo('Bed',[(-4,-4,-.03),(4,-4,-.03),(4,36,-.03),(-4,36,-.03)],[(0,1,2,3)],joint)
    # Level courses with gently distressed flagstone edges from the same ingot wash.
    for row in range(-3,36):
        y=row*1.15-.43;Y=y+1.133
        for col in range(-3,3):
            x=col*1.93-(.8 if row%2 else .14)
            X=x+1.91
            if x>A or X< -A:continue
            x=max(-A,x);X=min(A,X)
            if X-x<.01:continue
            u=rand.randint(10,83);v=rand.randint(305,389)
            if rand.random()<.5:u,v=v,u
            w=852+82*(rand.random()<.55)
            a=rand.uniform(.88,1.14)
            fill((x,y,0),(X,y,0),(X,Y,0),(x,Y,0),(u,w+1,v,w+80),26 if row<8 else 5,16 if row<8 else 4,
                 lambda x,y,z:tuple(b*a for b in backdrop_light(x,y,z)))
    for k in (-1,1):
        x=k*A
        fill((x,-6,0),(x,post[0]-.36,0),(x,post[0]-.36,7),(x,-6,7),(425,925,736,1008),1,1,lambda *p:(.12,.009))
        for q,m in enumerate(post):
            for level in (0,3.5):
                z=level;Z=z+3.5
                x=k*A
                def wallshade(x,y,z):
                    near=min(abs(y-m),abs(y-m-6))
                    ao=.58+.42*min(1,near/1.4)
                    ao*=.61+.39*min(1,(z-level)*3.1)
                    ao*=.61+.39*min(1,(Z-z)*1.27)
                    if level==0:
                        def shadow(u,w,base,high):
                            return math.exp(-((max(0,abs(y-u-m)-w)/.123)**2+(max(0,base-z,z-high)/.095)**2))
                        if k==1 or q%2:
                            ao*=1-.68*shadow(3.27 if q==0 else 3.08,.46,.18,.88)
                            ao*=1-.51*shadow(1.95 if q==0 else 1.71,.77,0,1.34)
                            ao*=1-.58*shadow(5.07 if q==0 else 4.58,.81,.105,1.35)
                        else:
                            ao*=1-.62*shadow(2.32,.82,.10,1.35)
                            ao*=1-.53*shadow(4.52,.78,0,1.31)
                    return (.175*ao,.021*ao)
                fill((x,m-.36,z),(x,m+6.27 if q==0 else m+5.64,z),(x,m+6.27 if q==0 else m+5.64,Z),(x,m-.36,Z),(413,925,742,1008),78,48,wallshade)
                # A shallow belt course describes the buried eave at mid-height.
                if level==0:
                    h=3.49
                    ax=x-k*.56
                    fill((ax,m-.36,h-.18),(ax,m+6.27 if q==0 else m+5.64,h-.18),(ax,m+6.27 if q==0 else m+5.64,h),(ax,m-.36,h),(10,937,388,1010),2,1,lambda *p:(.5,.001))
                    fill((x,m-.36,h-.18),(x,m+6.27 if q==0 else m+5.64,h-.18),(ax,m+6.27 if q==0 else m+5.64,h-.18),(ax,m-.36,h-.18),(420,926,732,1002),2,1,lambda *p:(.17,.005))
    for i,m in enumerate(post):
        fill((-A,m,7),(A,m,7),(A,m+6,7),(-A,m+6,7),(414,920,729,1011),3,3,lambda *p:(.24,.012))
        fill((-A,m-.36,6.47),(A,m-.36,6.47),(A,m-.36,7.025),(-A,m-.36,7.025),(10,856,391,929),2,1,lambda *p:(.49,.003))
        fill((-A,m-.36,6.47),(A,m-.36,6.47),(A,m+.32,6.47),(-A,m+.32,6.47),(415,924,744,1013),3,1,lambda *p:(.124,.005))
    # Successive buried pavements turn across the distant mouth.
    for i in range(12):
        h=.23*i
        v=23.82+.48*i
        step=atmosphere(ink((76,72,68) if i%2 else (90,84,80)),9,40)
        cap=atmosphere(ink((157,149,142)),9,40)
        geo('Riser',[(-A,v,h),(A,v,h),(A,v,h+.23),(-A,v,h+.23)],[(0,1,2,3)],step)
        geo('Step',[(-A,v,h+.23),(A,v,h+.23),(A,v+.48,h+.23),(-A,v+.48,h+.23)],[(0,1,2,3)],cap)
    for i in range(6):
        step=ink((212+2*i,204+2*i,194+2*i))
        x1=-4.4+i*1.75
        y1=34.7
        z1=4.8-i*.21-.12*(i%2)
        geo('Further roofs',[(x1,y1,0),(x1+1.76,y1,0),(x1+1.76,y1,z1),(x1,y1,z1)],[(0,1,2,3)],step)
    for i in range(4):
        for j in range(3-i):
            x=-3.22+1.88*j+i*.908
            y=30.9
            z=2.58+i*.39
            fill((x,y,z),(x+1.85,y,z),(x+1.8,y,z+.36),(x+.05,y,z+.36),(10,854,389,930),2,1,lambda *p:(.68,0))
    m=geo('Jig',scenepoints,scenefaces,scenery_material(),sceneuv).data
    for i,name in enumerate(('Patina','Wash')):
        attr=m.color_attributes.new(name,'FLOAT_COLOR','POINT')
        color=np.array(shades,dtype=np.float32)[:,i,None]
        col=color*np.array([[1.06,1,.934,1]],np.float32)
        col[:,3]=1
        attr.data.foreach_set('color',col.ravel())
    render('street')
ANGLES={
    'halfdoor':((-9,5),(39,19)),
    'lowwindow':((-13,9),(38,23)),
    'brace':((-17,6),(129,14)),
    'load':((-22,13),(132,25)),
    'oldfloor':((-6,67),(27,41)),
    'lowsign':((-16,7),(37,24)),
    'pane':((-11,54),(34,23)),
    'pane-clean':((-11,54),(34,23)),
    'pane-dark':((-11,54),(34,23))
}
def catalogue():
    ingest()
    setup(1600,2250,spp=16)
    layout=[]
    def cell(n,a,b,y,h,far=False):
        end='-far' if far else ''
        width=(b-a)*.5
        margin=15 if far else 21
        boxh=h-(68 if far else 87)
        for i,(az,el) in enumerate(ANGLES[n]):
            portrait(n+end,a+(i+.5)*width+((.5-i)*width*.40 if n=="brace" else 0),y+margin+boxh*.5,width-margin*1.7,boxh,az,el)
        layout.append(('sw-'+n+end,int(a),int(b),int(y+h-(28 if far else 37)),far))
    cell('halfdoor',24,795,14,404)
    cell('lowwindow',805,1576,14,404)
    cell('lowsign',24,621,421,388)
    cell('brace',625,975,421,388)
    cell('load',979,1576,421,388)
    cell('pane',24,795,809,339)
    cell('pane-clean',805,1576,809,339)
    cell('pane-dark',24,795,1154,353)
    cell('oldfloor',805,1576,1154,353)
    for i,n in enumerate(['halfdoor','lowwindow','brace','lowsign','load','oldfloor','pane','pane-clean','pane-dark']):
        x=i%3
        cell(n,23+518*x,541+518*x,1534+234*(i//3),234,True)
    (TMP/'layout.json').write_text(json.dumps(layout))
    render('catalogue')
