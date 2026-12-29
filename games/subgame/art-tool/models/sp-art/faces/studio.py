"""Blender side of make.py. Use the local node bridge only."""
import bpy, sys, os, math, json
from math import radians as rad
from mathutils import Matrix, Vector, Euler
import numpy as np
args=sys.argv[sys.argv.index('--')+1:]
players='lion tiger bear rabbit cat dog fox cow mouse monkey pig horse'.split()
expressions=['calm','glad','hit','sad']
red=(239,52,37)
teal=(11,156,160)
def linear(c): return tuple(((v/255+.055)/1.055)**2.4 for v in c)+(1.,)
def start(w,h,samples=1):
    global sc,cam
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.samples=samples
    sc.cycles.use_denoising=False
    sc.cycles.max_bounces=0
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    sc.render.resolution_percentage=100
    sc.render.film_transparent=True
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    sc.view_settings.view_transform='Standard'
    sc.render.dither_intensity=0
    bpy.ops.object.camera_add(location=(0,-6,0),rotation=(math.pi/2,0,0))
    cam=sc.camera=bpy.context.object
    cam.data.type='ORTHO'
def render(name):
    sc.render.filepath=os.path.abspath('tmp/'+name+'.png')
    bpy.ops.render.render(write_still=True)
def mat(name,tex=None,color=(255,255,255)):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    nt=m.node_tree;nt.nodes.clear()
    out=nt.nodes.new('ShaderNodeOutputMaterial')
    em=nt.nodes.new('ShaderNodeEmission')
    nt.links.new(em.outputs[0],out.inputs[0])
    if tex:
        t=nt.nodes.new('ShaderNodeTexImage');t.image=tex
        mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1.
        nt.links.new(t.outputs[0],mix.inputs[1]);mix.inputs[2].default_value=linear(color)
        nt.links.new(mix.outputs[0],em.inputs[0])
    else: em.inputs[0].default_value=linear(color) if any(color) else (0,0,0,1)
    return m
def update(): bpy.context.view_layer.update()
def load(name,act=None,frame=0,color=(255,255,255)):
    old=set(bpy.data.objects);prev=set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=os.path.abspath('refs/'+name+'.glb'))
    objs={o.name.split('.')[0]:o for o in set(bpy.data.objects)-old}
    a=objs['Snowball'];body=objs['body'];team=objs['team']
    for key in objs:
        if key not in ['Snowball','body','team']: objs[key].hide_render=True
    if act:
        a.animation_data.action=next(ac for ac in set(bpy.data.actions)-prev if ac.name.split('.')[0]==act)
        sc.frame_set(int(frame),subframe=frame-int(frame))
        update()
        pose={p.name:p.matrix_basis.copy() for p in a.pose.bones}
    a.animation_data_clear()
    for p in a.pose.bones:
        p.matrix_basis=pose[p.name] if act else Matrix.Identity(4)
        p.custom_shape=None
    tex=next(n.image for n in body.active_material.node_tree.nodes if n.type=='TEX_IMAGE')
    body.data.materials[0]=mat(name+' paint',tex)
    team.data.materials[0]=mat(name+' scarf',tex,color)
    team.data.materials.append(mat(name+' bobble',tex,color))
    for p in team.data.polygons: p.material_index=int(p.center.z>.79)
    update()
    return a,body,team
def rot(x,y,z):return Euler(tuple(map(rad,(x,y,z)))).to_matrix().to_4x4()
def move(x=0,y=0,z=0):return Matrix.Translation((x,y,z))
def bone(a,key,r=(0,0,0),d=(0,0,0)):
    a.pose.bones[key].matrix_basis=move(*(v*.001 for v in d))@rot(*r)
def face(a,mood,k,name=None):
    # Jaw opening, lip corner width, lift, twist, brow height and angle, lid closure, tongue
    j,w,l,t,b,angle,close,tongue={
      'calm':(5,13,1,8,9,-9,-4,(0,-25,15)),
      'glad':(22,27,8,19,13,-11,57,(4,18,-20)),
      'hit':(24,-26,-55,-24,16,-12,58,(-5,-5,-10)),
      'sad':(2,-5,-76,-30,5,-36,16,(0,-26,15)),
      'throw':(16,18,-4,12,1,10,-8,(23,34,-11))
    }[mood]
    if name:
        # Calibrate the shared rig against different muzzle depths and eyelids.
        if mood=='calm':
            j={'cat':3,'bear':2,'dog':4,'horse':2,'mouse':3,'pig':2,'lion':4}.get(name,5)
            l=-5
            if name=='bear':j=5;l=4;w=18
            close={'bear':-21,'fox':-25,'tiger':-11,'horse':1,'cat':0}.get(name,-5)
            if name=='dog':tongue=(0,2,0)
        elif mood=='sad':
            close={'rabbit':29,'bear':4,'horse':22,'lion':9,'tiger':5,'fox':10,'cat':10}.get(name,17)
            angle=-43;b=-4
            j={'cat':3,'dog':4,'horse':7,'mouse':1}.get(name,2)
            if name=='dog':tongue=(0,-38,10)
            if name in ('fox','pig','mouse','dog','lion'):l=-67
            if name=='rabbit':l=-88;j=1;w=-9;close=27
        elif mood=='glad':
            j={'dog':15,'rabbit':25,'fox':18,'tiger':19,'lion':20,'mouse':19}.get(name,22)
            close={'rabbit':100,'dog':89,'pig':71,'mouse':72,'tiger':62,'fox':67,'cat':63,'lion':58,'monkey':78,'bear':54,'horse':87}.get(name,60)
            if name=='dog':tongue=(2,9,-12); w=13; j=11; l=2
            if name=='cat':tongue=(8,29,-22)
            if name in ('fox','horse','dog'):close=-11
            if name=='dog':j=19;w=20;tongue=(7,10,-16)
            if name=='mouse':close=82
            if name=='tiger':close=65
            if name=='rabbit':close=96
        elif mood=='hit':
            j={'dog':19,'rabbit':26,'fox':21,'pig':27,'cat':26,'mouse':20}.get(name,24)
            close={'rabbit':-12,'dog':85,'bear':44,'fox':-26,'mouse':-27,'horse':-26,'monkey':-20,'lion':56,'cow':51,'pig':-25,'tiger':57,'cat':52}[name]
            if name=='dog':tongue=(1,-4,-16); j=22; close=65
            w=-29;l=-63
            if name=='monkey': w=-50;l=-103;t=-44;j=29
            if name=='dog': w=-38; l=-50; t=-20
            if name in ('fox','tiger','lion'): w=-19;l=-53
    bone(a,'jaw',(j,0,0),(0,-j*.32,j*.34))
    bone(a,'tongue',(8,0,-13) if mood=='throw' else (-3,0,0),tongue)
    for s,key in [(1,'.L'),(-1,'.R')]:
        H=b+((5 if s==k else -4) if mood in ('calm','throw') else 0)
        bone(a,'brow'+key,(angle,-s*angle*.425,-s*angle**2*.004),(-s*.2*H,.1*H,H))
        bone(a,'lid'+key,(0,0,0),(0,close,-.02*close))
        lift=l+(4*s*k if mood=='calm' else 0)
        if name and s<0:lift+=13 if mood in ('calm','sad') else 8
        bone(a,'mouth'+key,(0,0,s*t),(w*s,lift,-w*.31))
def points(o):
    mesh=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    v=np.empty(len(mesh.vertices)*3,dtype='f')
    mesh.vertices.foreach_get('co',v)
    return v.reshape((-1,3))
def portrait(name,size,mask):
    start(size,size,3 if size>512 else 2)
    a,body,team=load(name,'idle',19)
    idle={p.name:p.matrix_basis.copy() for p in a.pose.bones}
    for p in a.pose.bones:
        p.matrix_basis=Matrix.Identity(4)
    # Leave the tail out of the shoulder vignette
    import bmesh
    bm=bmesh.new();bm.from_mesh(body.data)
    groups={g.index for g in body.vertex_groups if g.name.startswith('tail')}
    tails={v.index for v in body.data.vertices if any(g.group in groups and g.weight>.2 for g in v.groups)}
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.index in tails],context='VERTS')
    bm.to_mesh(body.data);bm.free()
    for o in [body,team]:
        bm=bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000005)
        bm.to_mesh(o.data); bm.free()
        sub=o.modifiers.new('plush','SUBSURF')
        sub.levels=1
        sub.render_levels=2
        sub.quality=2
        sub.use_limit_surface=False
        sub.uv_smooth='PRESERVE_BOUNDARIES'
    black=mat('black',color=(0,0,0));white=mat('white')
    paint,scarf,pom=body.active_material,*team.data.materials
    i=players.index(name)
    k=[1,-1,1,-1,-1,1,-1,1,1,-1,1,-1][i]
    data={}
    record=[]
    for mood in expressions:
        bone(a,'chest',(0,-k*10,0))
        bone(a,'neck')
        for p in a.pose.bones:
            if p.name.startswith(('arm','shoulder','hand','thumb','fingers')):
                hold=(mood=='sad' and name in ('lion','rabbit','mouse','tiger','pig','monkey','cat','cow','bear','dog'))
                p.matrix_basis=idle[p.name] if hold else Matrix.Identity(4)
        update()
        for s,key in [(-1,'.R'),(1,'.L')]:
            if not hold:
                dx={'calm':.43,'glad':.95,'hit':.73,'sad':.21}[mood]
                if name in ('mouse','monkey'): dx=.18
                aim_bone(a,'arm1'+key,'hand'+key,(s*dx,-.33,-1))
            else:
                rel=a.pose.bones['arm1'+key]
                rel.matrix=move(*rel.head)@rot(22 if s<0 else 7,0,0)@move(*(-rel.head))@rel.matrix
                update()
        tilt,pitch,yaw={
          'calm':(4*k,0,3*k),
          'glad':(-7*k,-9,-5*k),
          'hit':(11*k,-12,8*k),
          'sad':(-6*k,7,-4*k)
        }[mood]
        tilt*=[1.05,.9,.85,1.06,.78,1.12,1.15,.82,1.38,.98,.85,1.15][i]
        if mood=='calm':
            pitch={'cat':-4,'bear':-5,'lion':-3,'tiger':-4,'cow':4,'horse':-1,'mouse':1}.get(name,-2)
        if mood=='glad':pitch=-6
        if mood=='sad':pitch=5
        if mood=='hit':pitch=-10
        bone(a,'head',(pitch,yaw+k*10,tilt))
        face(a,mood,k,name)
        for s in [1,-1]:
            key='.L' if s==1 else '.R'
            droop=dict(calm=-1,glad=6,hit=14,sad=-22)[mood]
            if name=='rabbit' and s<0:
                droop=dict(calm=-40,glad=-36,hit=-40,sad=-43)[mood]
                bone(a,'ear2'+key,(-44,-14,14))
            if name=='dog' and s>0:droop=dict(calm=-1,glad=14,hit=-12,sad=-24)[mood]
            bone(a,'ear1'+key,(0,0,s*droop))
        update()
        v=np.concatenate((points(body),points(team)))
        v=v[v[:,2]>.595]
        lo=v.min(axis=0);hi=v.max(axis=0)
        record.append((mood,lo,hi,{p.name:p.matrix_basis.copy() for p in a.pose.bones}))
    floor=.472 if name in ('tiger','rabbit','cat','dog','fox','horse','pig') else .493
    top=max(hi[2] for _,lo,hi,_ in record)
    span=max(hi[0]-lo[0] for _,lo,hi,_ in record)
    width=float(max(span,top-floor)*1.064)
    for mood,lo,hi,bones in record:
        for key,basis in bones.items():a.pose.bones[key].matrix_basis=basis
        update()
        mid=np.clip(0,hi[0]-.469*width,lo[0]+.469*width)
        cam.data.ortho_scale=float(width)
        cam.location.x=float(mid)
        cam.location.z=float(min((top+floor)*.5,hi[2]-width*.433))
        if name in ('mouse','monkey'):
            cam.location.z+=.056 if name=="mouse" else .043
        head=a.pose.bones['head']
        def mark(x,y,z):
            p=head.matrix@Vector((x,y,z))
            return [round((.5+(p.x-mid)/width)*512,2),round((.5+(cam.location.z-p.z)/width)*512,2)]
        level=[.21,.21,.18,.24,.201,.238,.19,.255,.23,.212,.21,.25][i]
        data[mood]=dict(width=float(width),eye=mark(0,level,.29),left=mark(-.131,level,.266),right=mark(.131,level,.266),nose=mark(0,level-.055,.35),chin=mark(0,.06,.31),scarf=[float((.5-mid/width)*512),float((.5+(cam.location.z-.48)/width)*512)])
        fn=name+'-'+mood
        render(fn)
        if mask:
            body.data.materials[0]=black;team.data.materials[0]=white;team.data.materials[1]=black
            render(fn+'-mask')
            body.data.materials[0]=paint;team.data.materials[0]=scarf;team.data.materials[1]=pom
    with open('tmp/'+name+'.json','w') as f:json.dump(data,f,indent=2,default=float)
def aim_bone(a,key,tip,vec):
    b=a.pose.bones[key]
    direction=(a.pose.bones[tip].head-b.head).normalized()
    target=a.matrix_world.to_3x3().inverted()@Vector(vec).normalized()
    b.matrix=move(*b.head)@direction.rotation_difference(target).to_matrix().to_4x4()@move(*(-b.head))@b.matrix
    update()
def player(name,act,f,c,yaw=0,pitch=0,bank=0,mood=None):
    a,body,team=load(name,act,f,c)
    if mood:face(a,mood,1)
    a.rotation_euler=(0,0,0)
    a.matrix_world=rot(pitch,0,0)@rot(0,bank,0)@rot(0,0,yaw)
    update()
    if name=='cat':
        aim_bone(a,'arm1.R','hand.R',(-1,-.12,.33))
        aim_bone(a,'arm1.L','hand.L',(1,-.5,.3))
    verts=np.concatenate((points(body),points(team)))@np.array(a.matrix_world.to_3x3()).T
    return a,verts
def ball(x,y,z,r,m,ratio=(1,1,1)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=r,location=(x,y,z))
    o=bpy.context.object;o.scale=ratio;o.data.materials.append(m)
    return o
def block(x,y,z,w,d,h,m,bevel=.0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z))
    o=bpy.context.object
    for v in o.data.vertices:v.co=Vector((v.co.x*w,v.co.y*d,v.co.z*h))
    if bevel:
        q=o.modifiers.new('Rounded','BEVEL');q.width=bevel;q.segments=3
    o.data.materials.append(m)
    return o
def stage(fmt):
    import random
    rng=random.Random(84)
    W,H={'wide':(1600,900),'square':(1200,1200),'tall':(900,1600)}[fmt]
    start(W,H,3)
    cam.data.ortho_scale=max(W,H)*.01
    cam.location=(W/200,-40,H/200)
    def paper(c):return mat('Gouache',color=c)
    ice=paper((187,176,213));pale=paper((255,236,218));lilac=paper((222,204,223));white=paper((255,249,235))
    rose=paper((245,210,199));light=paper((255,217,154));gold=paper((255,245,196))
    pine=paper((59,111,117));wall=paper((225,132,97));shadow=paper((200,168,186))
    def sph(x,y,z,r,c,rc=1):return ball(x*.01,y,(H-z)*.01,.01*r,c,(1,.15,rc))
    def rect(x,y,z,w,h,c,b=0):return block(x*.01,y,(H-z)*.01,w*.01,.12,h*.01,c,b*.01)
    def cone(x,z,w,h,y,c):
        bpy.ops.mesh.primitive_cone_add(vertices=16,radius1=w*.005,radius2=.01,depth=h*.01,location=(x*.01,y,(H-z-h*.5)*.01))
        o=bpy.context.object;o.scale.y=.2;o.data.materials.append(c)
    def ground():
        rect(W/2,17,H*.5,W*1.2,H*1.2,paper((254,217,186)))
        sun={'wide':.41,'square':.47,'tall':.51}[fmt]
        sph(sun*W,16,H*.31,min(W,H)*.048,gold)
        for k in (-.06,.23,.70,1.05):
            sph(W*k,15,H*.49,W*.38,lilac,.21 if fmt=='wide' else .4)
        rect(W/2,13,H*.76,W*1.2,H*.65,pale)
        for j in (0,1):
            for i in range(4):
                x=W*(.14+.075*i+.39*j)
                r=min(W,H)*rng.uniform(.043,.076)
                z=H*.44+rng.uniform(-.03,.02)*H
                rect(x,12,z-r*.34,r,r*.7,wall)
                cone(x,z-r*1.3,r*1.53,r*.73,11.7,white)
                for q in (-1,1):rect(x+r*q*.24,11.8,z-.33*r,.14*r,.24*r,gold)
        for k in (.015,.073,.13,.34,.54,.78,.89,.96,1.02):
            r=H*(rng.uniform(.22,.32) if k<.08 or k>.88 else rng.uniform(.09,.16))
            x=W*k;z=H*.466
            for i in range(3):
                cone(x,z-r*(.55+.225*i),r*(.58-.102*i),r*.55,11-i*.3,pine)
                cone(x,z-r*(.61+.225*i),r*(.59-.102*i),r*.53,10.81-i*.3,white)
        sph(.02*W,9,H*.65,W*.62,rose,.16 if fmt=='wide' else .29)
        sph(.98*W,9,H*.66,W*.62,rose,.16 if fmt=='wide' else .29)
        rect(.5*W,8,.85*H,1.3*W,.42*H,pale)
    ground()
    for ob in list(sc.objects):
        if fmt!='wide' and ob.type=='MESH' and ob.location.y<16:
            ob.location.z+=H*(.00135 if fmt=='tall' else .00086)
    
    layout={
    'wide':[
    # centre x, bottom y, height
     (402,837,578),(1180,794,450),(776,613,304),
     (104,470,155),(589,451,124),(926,458,133),(1500,546,164),(1074,401,117)],
    'square':[
     (336,1121,592),(909,988,419),(612,686,327),
     (123,564,169),(368,478,129),(806,515,131),(1100,579,147),(938,471,132)],
    'tall':[
     (405,1509,680),(640,931,368),(208,844,320),
     (52,679,107),(351,662,136),(562,572,124),(790,584,135),(457,583,105)]}[fmt]
    placements=[
      ('cat','throw',3.5,red,15,6,4,'throw'),
      ('bear','fall-back',8,teal,-31,22,35,'hit'),
      ('rabbit','knead',21,teal,-16,7,-2,'calm'),
      ('tiger','carry-run',3,red,16,6,0,'calm'),
      ('pig','run',5,red,42,3,0,'glad'),
      ('dog','run',1,teal,-30,2,0,'calm'),
      ('fox','throw',4,teal,-35,8,0,'calm'),
      ('mouse','throw',2,red,-20,4,0,'glad')]
    for i,((cx,bottom,height),opts) in enumerate(zip(layout,placements)):
        a,v=player(*opts)
        if i==0:
            bone(a,'tongue',(11,-5,-19),(28,61,-20))
            a.pose.bones['tongue'].scale=(1.23,1.38,1.)
        sf=height/np.ptp(v[:,2])*.01
        mid=(v[:,0].min()+v[:,0].max())*.5
        a.scale=(sf,sf,sf)
        a.location=(cx*.01-mid*sf,[-12,-6,1,5,6,6,5,6][i],(H-bottom)*.01-v[:,2].min()*sf)
        update()
        def at(key,xyz=(0,0,0)):
            vec=a.matrix_world@a.pose.bones[key].matrix@Vector(xyz)
            return np.array((vec.x*100,vec.y,H-vec.z*100))
        loc=at('hold.R');other=at('hand.L');head=at('head',(0,.23,.33))
        print('layout',fmt,opts[0],loc,at('hand.R'),other,head)
        if i==0:
            hand=at('hand.R')
            sph(hand[0]-height*.05,hand[1]-.5,hand[2]-height*.094,height*.099,white)
        if i in (6,7):sph(*loc,height*.094,white)
        if i==1:
            sph(head[0]-12,-9.6,head[2],height*.11,white,.76)
            for n in range(18):
                t=rng.random()*6.28; r=height*rng.uniform(.11,.26)
                if math.sin(t)<.18 or math.cos(t)>.26:sph(head[0]+r*math.cos(t),-9.8,head[2]+r*math.sin(t)*.72,rng.uniform(.006,.03)*height,white)
        if i==2:
            mid=(at('hand.R')+other)*.5
            sph(mid[0],mid[1]-.12,mid[2]-height*.038,height*.073,white)
            w=height*1.13
            for n in range(4):
                x=cx+(n-1.5)*w*.25
                rect(x,-1,bottom+height*.018,w*.246,height*.24,lilac,6)
                sph(x,-1.4,bottom-height*.106,w*.149,white,.40)
            for n in range(3):sph(cx+(1.0+n*.52)*height*.25,-1.55,bottom-height*(.17+.056*(n%2)),height*.068,white)
        if i<2:
            sph(cx+height*.11,-3,bottom+height*(.056 if i==1 else 0),height*.48,ice,.1)
            sph(cx+height*.04,-3.6,bottom+height*(.05 if i==1 else 0),height*.32,shadow,.09)
    render('stage-'+fmt)
if args[0]=='stage':
    for fmt in args[1:]:stage(fmt)

if args[0]=='portraits':
    for name in args[3:]:portrait(name,int(args[1]),int(args[2]))
