"""Unlit proof plates assembled strictly from reimported glTF meshes."""
import bpy,math,sys,os,subprocess,json,time
from mathutils import Vector,Matrix
from math import sin,cos,radians,pi
from pathlib import Path
import numpy as np
sc=bpy.context.scene
models={}
def emit(im=None,value=(1,1,1),name='Ink',cull=True):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    nt=mat.node_tree;nt.nodes.clear()
    def node(k):return nt.nodes.new('ShaderNode'+k)
    def link(s,i,t,o):nt.links.new(s.outputs[i],t.inputs[o])
    out=node('OutputMaterial')
    em=node('Emission')
    if im:
        t=node('TexImage');t.image=im
        if value!=(1,1,1):
            mix=node('MixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1
            mix.inputs[2].default_value=(*value,1)
            link(t,0,mix,1);link(mix,0,em,0)
        else:link(t,0,em,0)
    else:em.inputs['Color'].default_value=(*value,1)
    if cull:
        mix=node('MixShader')
        geo=node('NewGeometry');transparent=node('BsdfTransparent')
        link(geo,'Backfacing',mix,0);link(em,0,mix,1);link(transparent,0,mix,2)
        link(mix,0,out,0)
    else:link(em,0,out,0)
    return mat
def blank(): 
    for obj in list(sc.objects):bpy.data.objects.remove(obj,do_unlink=True)
def setup():
    blank()
    for path in sorted(Path('out').glob('*.glb')):
        bpy.ops.import_scene.gltf(filepath=str(path.resolve()),merge_vertices=False)
        ob=bpy.context.selected_objects[0]
        assert ob.matrix_world==Matrix.Identity(4)
        me=ob.data
        models[path.stem[3:]]=me
        if len(models)==1:
            im=next(n.image for n in me.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
            mat=emit(im)
        me.materials.clear();me.materials.append(mat)
        bpy.data.objects.remove(ob,do_unlink=True)
    sc.render.engine='CYCLES'
    sc.cycles.device='CPU';sc.cycles.samples=2;sc.cycles.use_denoising=False
    sc.cycles.max_bounces=0;sc.cycles.transparent_max_bounces=12
    sc.cycles.filter_width=1.15
    sc.render.film_transparent=True
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
    sc.view_settings.view_transform='Standard'
    sc.view_settings.look='None'
    sc.render.resolution_percentage=100
    sc.render.threads_mode='FIXED';sc.render.threads=6
    sc.render.use_file_extension=True
def ob(me):
    obj=bpy.data.objects.new(me.name,me)
    sc.collection.objects.link(obj)
    return obj
def camera(w,h):
    c=bpy.data.cameras.new('View');o=ob(c);sc.camera=o
    sc.render.resolution_x=w;sc.render.resolution_y=h
    c.clip_end=5000;c.clip_start=.01
    return o
def snap(name):
    sc.render.filepath=str(Path('tmp',name+'.png').resolve())
    bpy.ops.render.render(write_still=True)
def plate(name,w,h,items,ss=1):
    blank()
    sc.render.film_transparent=True
    cam=camera(w*ss,h*ss)
    cam.location=(w*.5,-h*.5,1500)
    cam.data.type='ORTHO';cam.data.ortho_scale=max(w,h)
    for key,cx,cy,dx,dy,phi,theta in items:
        if key not in models:continue
        ph,th=radians(phi),radians(theta)
        rot=Matrix(((cos(ph),sin(ph),0),(-sin(th)*sin(ph),sin(th)*cos(ph),cos(th)),(sin(ph)*cos(th),-cos(ph)*cos(th),sin(th))))
        me=models[key]
        v=np.array([rot@p.co for p in me.vertices])
        center=Vector((v.max(0)+v.min(0))/2)
        s=min(dx/(np.ptp(v[:,0])+.00001),dy/(np.ptp(v[:,1])+.00001))
        M=Matrix.Translation(Vector((cx,-cy,0))-float(s)*center)@Matrix.Scale(s,4)@rot.to_4x4()
        ob(me).matrix_world=M
    snap(name)
def proof():
    for j,keys in enumerate([['housedoor','housedoor-new','window-head','window-lit','window-dark','shopwindow'],['post','tie','rope-taut','rope-slack','airsteps','under','eave']]):
        if keys[-1] not in models and j>0:continue
        items=[]
        for i,key in enumerate(keys):
            for col,(a,b) in enumerate([(0,0),(48,16),(-78,-23),(150,-28),(0,0)]):
                items.append((key+('-far' if col==4 else ''),170+col*340,157+314*i,320,292,a,b))
        plate('proof'+str(j),1700,314*len(keys),items)
def render(mode):
    setup()
    if mode=='proof':proof()
    if mode in ('all','sheet','street'):finish(mode)

def put(k,x,y,z,scale=(1,1,1),yaw=0):
    a=ob(models[k])
    a.location=(x,y,z);a.scale=scale;a.rotation_euler[2]=radians(yaw)
    return a
def face(pts,material,uv=None):
    m=bpy.data.meshes.new('Environment')
    m.from_pydata(pts,[],[list(range(len(pts)))])
    m.materials.append(material)
    if uv:m.uv_layers.new(name='map').data.foreach_set('uv',np.asarray(uv,np.float32).ravel())
    return ob(m)
def dynmat(img,level,strength=.74,dist=.44):
    mat=emit(img,(level,level,level),cull=False)
    nt=mat.node_tree
    e=next(x for x in nt.nodes if x.type=='EMISSION')
    occ=nt.nodes.new('ShaderNodeAmbientOcclusion')
    occ.samples=5;occ.inputs['Distance'].default_value=dist
    k=nt.nodes.new('ShaderNodeMath');k.operation='MULTIPLY_ADD'
    k.inputs[1].default_value=strength;k.inputs[2].default_value=1-strength
    nt.links.new(occ.outputs['AO'],k.inputs[0]);nt.links.new(k.outputs[0],e.inputs[1])
    return mat
def stage():
    global plaster,shade,soffit,paving,back,edge
    img=bpy.data.images.load(str(Path('refs/ground-plaster.jpg').resolve()),check_existing=True)
    plaster=dynmat(img,.81,.93,.69)
    shade=dynmat(img,.51,.9,.86)
    soffit=dynmat(img,.337,.84,.8)
    paving=dynmat(bpy.data.images.load(str(Path('tmp/flags.jpg').resolve()),check_existing=True),1,.84,.74)
    back=emit(img,(1.16,1.16,1.16),cull=False)
    edge=dynmat(img,.53,.79,.42)
    sc.world=bpy.data.worlds.new('Paper')
    sc.world.use_nodes=True
    sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.751,.732,.68,1)
    sc.render.film_transparent=False
def wall(x,y,z,w,h,side=False,mat=None,flip=0):
    mat=mat or (shade if side else plaster)
    dx,dy=(0,w) if side else (w,0)
    u0=(flip*.379)%1;v0=(flip*.235)%1
    u1=u0+w/(4 if int(flip)%2==0 else -4);v1=v0+h/(4.7 if not side else 4)
    return face([(x,y,z),(x+dx,y+dy,z),(x+dx,y+dy,z+h),(x,y,z+h)],mat,[(u0,v0),(u1,v0),(u1,v1),(u0,v1)])
def floor(x,y,z,w,d,mat=None,rate=4):
    face([(x,y,z),(x+w,y,z),(x+w,y+d,z),(x,y+d,z)],mat or paving,
         [(a/rate,b/(.55*rate)) for a,b in ((x,y),(x+w,y),(x+w,y+d),(x,y+d))])
def figure(x,y,yaw=0):
    # plain 1.80 m scale mannequin, high collar, boots, relaxed hands
    mats=[emit(value=(v*1.09,v,v*.92),cull=False) for v in (.007,.010,.013,.016)]
    def loft(rows,mat,segments=12):
        ps=[];fs=[]
        for i,(xx,yy,z,w,d) in enumerate(rows):
            for j in range(segments):
                a=2*pi*j/segments
                ps.append((xx+cos(a)*w,yy+sin(a)*d,z+(.026*sin(a*5)+.022*cos(a) if z==.658 else 0)))
                if i:
                    k=i*segments+j;h=i*segments+(j+1)%segments
                    fs.append((k-segments,h-segments,h,k))
        fs.extend([tuple(reversed(range(segments))),tuple(range(len(ps)-segments,len(ps)))])
        me=bpy.data.meshes.new('1.80 m');me.from_pydata(ps,[],fs);me.materials.append(mats[mat])
        a=ob(me);a.location=(x,y,0);a.rotation_euler.z=radians(yaw)
    loft([(0,0,.77,.166,.112),(0,0,.88,.18,.127),(0,0,1.01,.146,.105),(0,.014,1.20,.19,.137),(0,.02,1.36,.227,.127),(0,.022,1.425,.198,.108),(0,.034,1.48,.08,.078)],2)
    loft([(0,0,1.402,.193,.13),(0,.01,1.487,.137,.122),(0,.015,1.52,.142,.126),(0,.045,1.535,.078,.084)],1)
    loft([(0,.04,1.46,.067,.07),(0,.07,1.615,.078,.095),(0,.07,1.70,.10,.112),(0,.052,1.765,.074,.077),(0,.053,1.79,.023,.046)],2)
    loft([(0,.017,1.545,.077,.073),(0,.04,1.61,.095,.091),(0,.054,1.695,.108,.119),(0,.048,1.745,.101,.106),(-.006,.05,1.785,.067,.086),(.004,.049,1.8,.023,.053)],0)
    loft([(0,0,.658,.235,.173),(0,.002,.718,.22,.162),(0,0,.98,.166,.12),(0,0,1,.155,.11)],1)
    loft([(0,0,.958,.176,.125),(0,0,1.015,.164,.116)],0)
    for s in (-1,1):
        h=.078*s;t=.167*s
        loft([(t,h,.009,.07,.113),(t,h+.046,.017,.082,.158),(t,h+.052,.063,.079,.152),(t,h+.012,.118,.068,.089),(t,h,.158,.063,.074),(t*.94,h,.289,.079,.087),(t*.9,h,.378,.08,.086),(t*.90,h,.415,.09,.093)],0)
        loft([(t*.95,h,.31,.064,.075),(t*.88,h,.434,.079,.084),(t*.83,h+.025,.516,.086,.096),(.108*s,h*.46,.644,.10,.108),(.093*s,0,.845,.114,.12),(.074*s,0,.902,.099,.107)],2)
        loft([(.281*s,-h,.789,.035,.048),(.29*s,-h,.85,.048,.06),(.294*s,-h,.953,.038,.049),(.307*s,-h*.54,1.045,.057,.066),(.278*s,-.015,1.136,.062,.073),(.244*s,0,1.3,.078,.088),(.211*s,.017,1.387,.08,.104),(.186*s,.006,1.421,.051,.077)],1)
        loft([(.228*s,.005,1.217,.094,.102),(.22*s,.018,1.341,.094,.121),(.204*s,.023,1.397,.085,.112),(.166*s,.021,1.442,.047,.067)],2)
        loft([(.292*s,-h,.92,.046,.06),(.29*s,-h*.61,1.018,.062,.07),(.29*s,-h*.48,1.076,.067,.078)],0)
def view(w,h,eye,yaw,lens,shift,pitch=0,ss=1):
    a=camera(w*ss,h*ss)
    a.location=eye;a.rotation_euler=(radians(90+pitch),0,radians(-yaw))
    a.data.lens=lens;a.data.shift_y=shift
def cottage(j,x,y,z):
    # each facade is six by six, two storeys. Touching parts reuse the imported mesh datablocks.
    empty=j==2
    wall(x-3,y,z,6,6,flip=[1.5,2.7,2.53,1.2,4.1][j])
    for side in (-1,1):
        wall(x+3*side,y,z,5.8,6,True,flip=j+side)
        put('post',x+3*side,y,z);put('post',x+3*side,y,z+3)
        for h in (z-.22,z+2.76,z+5.75):
            put('tie',x+3.06*side,y+1.5,h,yaw=90*side)
        for h in (z,z+3):put('window-dark',x+3*side,y+1.55,h,yaw=90*side)
    floor(x-3,y,z,6,5.8,soffit)
    floor(x-3,y,z+6,6,5.8,shade)
    if z>.35:
        put('under',x,y+2,z)
        for sign in (-1,1):
            wall(x+sign*3,y+.055,0,3.6,1,True,mat=shade)
        wall(x-3,y+1.28,-.45,6,1.75,mat=back)
    for s in (-1,1):
        xx=x+1.5*s
        for hi in (z-.235,z+2.76,z+5.73):put('tie',xx,y-.015,hi)
        put('eave',xx,y,z+5.87)
        rope='rope-slack' if empty else 'rope-taut'
        for h in range(4):put(rope,x+s*2.64,y-.73,z-.155+4*h,yaw=180 if s==1 and empty else 0)
        # anchor to the projecting timber heel
        put('tie',x+s*2.64,y-.349,z-.219,(.282,3,1),90)
    if empty:
        put('housedoor-new',x,y,z);put('airsteps',x,y-.12,z)
        for a in (-1.49,1.49):put('window-dark',x+a,y,z+3)
    else:
        d=[1.28,-1.21,0,-1.23,-1.25][j]
        put('housedoor',x+d,y,z)
        put('window-'+['head','lit','','head','lit'][j],x-d,y,z)
        for n in (-1,1):
            put('window-'+('lit' if (j+n)%3==0 else 'dark'),x+n*(1.31+.13*(j%2)),y,z+3)
def panorama(ss):
    blank();stage()
    view(1600,640,(2.6,-10.6,.96),-5.2,14.48,.085,ss=ss)
    floor(-50,-18,0,100,16.45)
    for j,(y,z) in enumerate([(.52,-.52),(.22,.025),(-.76,1),(.69,-.245),(.32,-.75)]):
        x=(j-2)*6.36
        cottage(j,x,y,z)
        if z>=0:
            if j==2:
                floor(x-3.18,-1.55,0,6.36,.70)
                floor(x-3.18,-.85,0,6.36,7,edge)
            else:floor(x-3.18,-1.55,0,6.36,y+7.55)
        else:
            c=x+[1.28,-1.21,0,-1.23,-1.25][j]
            n=round(-z/.2);width=1.86
            start=y-.42-n*.326
            floor(x-3.18,-1.55,0,6.36,1.55+start)
            for side in [-1,1]:
                u=c+side*width*.5
                v=x+3.18*side
                floor(min(u,v),start,0,abs(u-v),y-start)
                wall(u,start,z,y-start,-z,True)
            h0=0
            for k in range(n):
                y0=start+k*.326
                h=z*(k+1)/n
                wall(c-.93,y0,h,1.86,h0-h,mat=shade)
                floor(c-.93,y0,h,1.86,.326 if k!=n-1 else .746)
                h0=h
            
    floor(-42,-1.55,0,26.10,7)
    floor(15.9,-1.55,0,26.10,7)
    for j in range(13):
        u=-40+7*j
        v=10+(j%4)
        level=[12,11,9,16,8,14,11,17,11,12,10,13,14][j]
        wall(u,v,-2,7,level,mat=back,flip=j)
        wall(u,v,-2,6,level,True,mat=plaster,flip=j)
        wall(u+7,v,-2,6,level,True,mat=plaster,flip=j)
    figure(-.024,-5.04,6)
    snap('street')
def passage(ss):
    blank();stage()
    view(1600,840,(1.87,-5.65,1.35),-17,22.5,.026,2,ss=ss)
    floor(-16,-10,0,32,24)
    wall(-12,1,0,8,8)
    for i,x in enumerate([-2.95,5.05]):
        wall(x-2,0,0,4,7,flip=i+3)
        side=x+(2 if not i else -2)
        wall(side,0,0,8,6,True,flip=i+6,mat=shade)
        for s in (-1,1):
            for h in (0,3):
                put('post',x+s*2,0,h)
                put('tie',x+s,0,h,(.6667,1,1))
        for b in (2,6):
            put('post',side,b,0)
            for h in (0,2.86):put('tie',side,b,h,(1.3333,1,1),90 if not i else -90)
        if not i:
            put('shopwindow',-2.65,0,1.45)
            put('window-head',-2.32,0,2.82)
            put('rope-taut',-4.23,-.3,0);put('rope-taut',-4.23,-.3,4)
        else:
            put('housedoor',4.38,0,0)
            put('window-lit',4.52,0,3)
            put('rope-taut',3.32,-.28,0)
    wall(-.95,0,3.03,4,5,flip=3.3)
    floor(-.95,0,3.03,4,8,soffit)
    put('tie',1.05,-.01,3.03,(1.33,1,1))
    for b in (2,6):put('under',1.05,b,3.03)
    put('window-lit',1.05,0,3)
    for x in (-4,2.04,8.08):
        wall(x-3,10,.02,6,9,mat=back)
        put('housedoor',x+.7,10,.02)
        put('window-head',x-1.27,10,.02)
        for h in (0,3,6):
            put('post',x-3,10,h)
            for d in (-1.5,1.5):put('tie',x+d,10,h)
    figure(.40,-1.26,45)
    snap('passage')
def finish(mode):
    scale=1 if mode=='street' else 2
    panorama(scale);passage(scale)
    if scale>1:
        catalog()
        subprocess.run(['/opt/homebrew/bin/python3','-B','audit.py'],check=True)
        subprocess.run(['/opt/homebrew/bin/python3','-B','layout.py'],check=True)
def catalog():
    # two plates of paired elevations, units in final pixels
    labels=[]
    for far in [False,True]:
        items=[]
        def pair(k,box,angles,extra=0):
            l,t,r,b=box
            name=k+('-far' if far else '')
            labels.append([name,l,b-23,r,int(far)])
            xmid=(l+r)/2
            for j,(a,c) in enumerate(angles):
                x=(l+xmid)*.5 if not j else (r+xmid)*.5
                if k in ['post','rope-slack','rope-taut']:x+=(-1 if j else 1)*6
                items.append((name,x,(t+b-29)*.5,(r-l)*.5-28-extra,b-t-71,a,c))
        a,b,c,d,e,f=(0,423,750,1065,1234,1452) if not far else (0,294,546,787,931,1100)
        for j,k in enumerate(['housedoor','housedoor-new']):
            pair(k,(800*j,a,800*j+800,b),[(0,0),(39,7)])
        for j,k in enumerate(['window-lit','window-head','window-dark']):
            pair(k,(j*1600/3,b,(j+1)*1600/3,c),[(0,0),(46,10)])
        for j,k in enumerate(['shopwindow','airsteps','under']):
            pair(k,(j*1600/3,c,(j+1)*1600/3,d),[(-7,7),(48,20)] if j==0 else [(-25,22),(147,-23)] if j==1 else [(-24,-33),(57,-53)])
        for j,k in enumerate(['post','rope-taut','rope-slack']):
            pair(k,(210*j,d,210*j+210,f),[(-10,2),(46,7)])
        pair('tie',(630,d,1600,e),[(-5,10),(46,-9)])
        pair('eave',(630,e,1600,f),[(-25,23),(34,-21)])
        plate('far' if far else 'near',1600,f,items,2)
    Path('tmp/labels.json').write_text(json.dumps(labels))
    # 1600 pixels wide, 60 degree horizontal field of view at 45 metres
    items=[]
    for row,k in enumerate(['housedoor','shopwindow','airsteps','eave','rope-slack','rope-taut','under']):
        for col,(az,el) in enumerate([(0,0),(38,9),(-45,-14),(80,4)]):
            for far in [False,True]:
                name=k+('-far' if far else '')
                a,b=radians(az),radians(el)
                R=Matrix(((cos(a),sin(a),0),(-sin(b)*sin(a),sin(b)*cos(a),cos(b)),(sin(a)*cos(b),-cos(a)*cos(b),sin(b))))
                pts=np.array([R@v.co for v in models[k].vertices])
                dx,dy=np.ptp(pts,axis=0)[:2]*30.792
                items.append((name,102+202*(col*2+far),74+148*row,dx,dy,az,el))
    plate('switch',1616,1036,items,1)
