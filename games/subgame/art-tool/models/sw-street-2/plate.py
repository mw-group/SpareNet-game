"""Staging only. Each asset on these proof plates comes from the GLB reader."""
import bpy
from mathutils import Vector
import numpy as np
from math import pi,sin,cos
from pathlib import Path
from read import read_model,rot
from forms import Model,xy,W,G,O,H,T,D,A,I,K,L,N,R,ring,rect,proj,fit
import forms
sc=bpy.context.scene
sc.render.engine='BLENDER_WORKBENCH'
s=sc.display.shading
s.light='FLAT'
s.color_type='TEXTURE'
s.show_shadows=False
s.show_cavity=False
s.show_specular_highlight=False
s.show_object_outline=False
sc.display.render_aa='8'
sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('paper');sc.world=w
mat=bpy.data.materials.new('set')
mat.use_nodes=True
shader=mat.node_tree.nodes['Principled BSDF']
texnode=mat.node_tree.nodes.new('ShaderNodeTexImage')
mat.node_tree.links.new(texnode.outputs[0],shader.inputs['Base Color'])
cam=bpy.data.cameras.new('glass')
co=bpy.data.objects.new('glass',cam);sc.collection.objects.link(co)
sc.camera=co
cam.clip_start=.01;cam.clip_end=160
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.compression=8
sc.render.resolution_x=1600
def emit(v,f,uv,name):
    me=bpy.data.meshes.new(name)
    me.from_pydata(v,[],f)
    u=me.uv_layers.new()
    u.data.foreach_set('uv',np.array(uv,dtype=np.float32).ravel())
    me.materials.append(mat)
    ob=bpy.data.objects.new(name,me);sc.collection.objects.link(ob)
    return ob
def asset(name,x=0,y=0,z=0,degrees=0,cell=None):
    v,u,f,jpg=read_model(name)
    if not texnode.image:
        Path('tmp/base.jpg').write_bytes(jpg)
        texnode.image=bpy.data.images.load(str(Path('tmp/base.jpg').resolve()))
    assert Path('refs/lane.jpg').read_bytes()==jpg
    if cell:
        a,b,c,d,az,e=cell
        v=v@rot(az,e)
        v-=(v.min(0)+v.max(0))/2
        v*=min(np.array([c,d])/np.ptp(v[:,:2],axis=0))/100
        v+=np.array([a/100,-b/100,0])
    ob=emit(v.tolist(),f.tolist(),(u[f]*[1,-1]+[0,1]).tolist(),name)
    ob.location=(x,y,z);ob.rotation_euler.z=degrees*pi/180
    return ob
def render(file,h,eye=None,aim=None,lens=34):
    sc.render.resolution_y=h
    if eye:
        cam.type='PERSP'
        cam.lens=lens;cam.sensor_width=36
        co.location=eye;co.rotation_euler=(Vector(aim)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
        w.color=(.852,.836,.794)
    else:
        cam.type='ORTHO';cam.ortho_scale=max(16,h/100)
        co.location=(8,-h/200,23);co.rotation_euler=(0,0,0)
        w.color=(.762,.732,.675) if 'near' in file else (.688,.653,.589)
    sc.render.filepath=str(Path('tmp/'+file+'.png').resolve())
    bpy.ops.render.render(write_still=True)
    for ob in list(sc.objects):
        if ob.type=='MESH':bpy.data.objects.remove(ob,do_unlink=True)
def parts(far):
    import layout
    for name,a,b,c,d,az,e in layout.cells(far):
        asset(name,cell=(a,b,c,d,az,e))
    render('far' if far else 'near',layout.height(far))
def scenery(m):
    vs=[];fs=[];us=[]
    for f,uv in m.faces:
        fs.append(list(range(len(vs),len(vs)+len(f))))
        vs+=f;us+=[(a/1024,1-b/1024) for a,b in uv]
    return emit(vs,fs,us,'surround')
def subject(x,y,yaw):
    m=Model()
    def shape(profile,ink):
        loops=[ring(a,b,h,w,d,16) for h,w,d,a,b in profile]
        m.loft(loops,lambda j,i:ink,(ink,ink))
    shadow=(822,317,839,346);ink=(365,212,394,300);coat=(186,970,193,1001)
    shape([(.765,.234,.156,0,0),(.88,.21,.136,0,0),(1.05,.16,.111,0,0),(1.17,.167,.133,0,.006),(1.36,.228,.151,0,.027),(1.45,.212,.139,0,.035),(1.51,.112,.114,0,.044)],ink)
    shape([(1.397,.155,.138,0,.035),(1.475,.12,.14,0,.039),(1.54,.149,.14,0,.04)],coat)
    shape([(1.49,.08,.081,0,.057),(1.56,.077,.09,0,.065),(1.58,.069,.083,0,.105),(1.62,.089,.113,0,.077),(1.68,.1,.115,0,.069),(1.73,.097,.112,0,.056),(1.775,.079,.083,0,.05),(1.8,.041,.043,0,.046)],shadow)
    shape([(1.627,.019,.016,0,.18),(1.637,.018,.031,0,.184),(1.678,.011,.018,0,.169)],shadow)
    for k in (-1,1):
        def side(p,col):shape([(h,w,d,k*a,b) for h,w,d,a,b in p],col)
        side([(.069,.056,.063,.19,0),(.32,.074,.083,.16,.014),(.469,.08,.096,.146,.027),(.521,.094,.097,.139,.037),(.688,.104,.112,.12,.007),(.86,.116,.127,.105,0),(.941,.09,.116,.096,0)],ink)
        side([(.0,.082,.156,.189,.055),(.05,.083,.158,.19,.058),(.098,.071,.108,.186,.015),(.178,.066,.073,.178,.0),(.338,.084,.086,.16,.014),(.377,.091,.09,.157,.025)],shadow)
        side([(.801,.042,.058,.285,.063),(.881,.06,.067,.283,.064),(.957,.06,.062,.285,.042),(1.081,.081,.086,.301,.002),(1.175,.065,.073,.288,-.018),(1.339,.085,.099,.249,.011),(1.406,.086,.096,.218,.027),(1.457,.057,.064,.2,.033)],ink)
        side([(.748,.029,.036,.28,.104),(.77,.04,.049,.284,.094),(.828,.046,.054,.286,.087),(.896,.035,.041,.286,.054)],shadow)
    ob=scenery(m);ob.location=(x,y,0);ob.rotation_euler.z=yaw*pi/180
def block(m,x,y,z,w,d,h,front=W,upper=O,side=G):
    a=xy(x,y,z,w,d);b=xy(x,y,z+h,w,d)
    for i in range(4):
        f=forms.edge(a,i)+forms.edge(b,i)[::-1]
        sw=front if i%2==0 else side
        m.face(f,sw)
    m.face(a,D);m.face(b,upper)
def street(m,w=12):
    for j in range(-8,23):
        for i in range(-w,w):
            a,b=535+(i+j*3)%5*96,504+((i*5+j*37)%2)*80
            f=xy(i*1.14+j%2*.55,.89*j,-.002,1.14,.89)
            u=rect((a,b,a+96,b+80))
            m.face(f,u if (i+j)%2 else u[::-1])
def wall(m,x,y,z,width,height,side=0):
    f=[(-width/2,0,0),(width/2,0,0),(width/2,0,height),(-width/2,0,height)]
    def local(a):
        return [(x+i,y+j,z+k) if not side else (x-j*side,y-i*side,z+k) for i,j,k in a]
    def face(a,b,z0,z1,d,sw):
        m.face(local([(a,d,z0),(b,d,z0),(b,d,z1),(a,d,z1)]),rect(sw))
    for j in range(height//3):
        for i in range(width//3):
            left=3*i-width/2
            face(left,left+3,j*3,j*3+3,0,[(317,505,398,826),(395,674,313,437),(325,476,395,776)][(i+j)%3])
            if j>0 and (j+i)%4!=0 and not (width==18 and i==4):
                face(left+.79,left+2.21,j*3+.75,j*3+2.38,-.04,(535,8,770,236) if (j+i)%3 else (534,251,772,483))
            face(left,left+.17,j*3,j*3+3,-.08,W)
            face(left,left+3,j*3+2.76,j*3+3,-.1,H)
    face(-width/2,width/2,0,.265,-.085,H)
    face(-width/2,width/2,height-.35,height,-.17,G)
def court():
    m=Model();street(m,6)
    for sign in [-1,1]:
        wall(m,sign*5.25,5,0,24,12,-sign)
        for j in range(4):
            y=-2+5.2*j
            block(m,5.017*sign,y,0,.245,.224,12,W,O,G)
            block(m,4.84*sign,y+.17,0,.136,.105,13.3,R,T,R)
            for h in (2.8,5.8,8.8,11.8):
                block(m,5*sign,y,h,.649,5.2,.227,G,W,H)
    for j,(y,offset) in enumerate([(1.3,-.42),(5.375,.54),(9.45,-.18)]):
        for i,h in enumerate([[1.22,.39,1.14],[.28,1.7,.64],[1.04,.5,1.65]][j]):
            x=(i-1)*3.03-1.1+offset
            asset('sheet',x+2.2 if (i+j)%2 else x,y,h,180 if (i+j)%2 else 0)
            block(m,x+1.1,y,h+8.806,2.6,.064,.059,G)
            for q in [x+.08,x+2.11]:block(m,q,y,h+8.855,.059,.059,12.37-h-8.85,R,T,R)
        block(m,0,y,12.365,10.55,.21,.214,W)
    wall(m,0,15,0,12,9)
    scenery(m)
    subject(-1.46,-.83,-4)
    render('court',1020,(.98,-7.58,1.29),(.1,3,4.625),18.6)
def market():
    m=Model();street(m,16)
    wall(m,5.9,10.5,0,18,6)
    wall(m,-8.4,13.6,0,15,3)
    wall(m,-9,18,0,24,9)
    wall(m,-3.9,12.06,0,3,6,1)
    wall(m,14.94,4.5,0,12,6,-1)
    for x in [-3,3,9,14.67]:
        block(m,x,10.32,0,.28,.28,6.18)
        block(m,x-.26,10.02,0,.14,.14,6.92,R,O,R)
    for j in (0,3,6):
        block(m,6,10.24,j,18,.595,.197,G)
    asset('landgate',5.84,10.375,0)
    asset('lasts',-.31,9.84,.81)
    asset('board',6.324,6.47,0,-8)
    asset('bell',10.35,6.5,0,79)
    asset('horn',1.879,.92,0,-47)
    asset('housescale',-5.02,3.65,0,61)
    scenery(m);subject(-2.31,-4.34,-7)
    render('market',828,(1.19,-14.64,1.46),(1.1,4.5,3.23),27.9)
def shop():
    m=Model()
    street(m,10)
    block(m,0,.27,0,2,.3,1.302,G,H,D)
    block(m,0,-.091,1.29,2.2,.827,.11,G,D,W)
    block(m,0,.22,1.398,2,.166,.64,K,D,D)
    for sign in [-1,1]:
        block(m,sign*.563,.08,1.398,.112,.227,1.23,W,G,G)
    asset('hand',0,0,1.4)
    scenery(m);subject(-.054,-.758,-5)
    render('shop',794,(1.672,-.531,2.415),(-.01,-.37,1.583),58)

def distance():
    # 45 m at a horizontal field of view of 70 degrees, 1600 px viewport.
    # A single contact plate uses orthographic scale at that depth.
    names=['sheet','sheet-short','sheet-small','horn','housescale','bell','landgate','chute','lasts','grindstone','hand','board']
    for i,name in enumerate(names):
        az,el=(63,6) if name in ('housescale','bell') else (24,13)
        orig=read_model(name)[0]@rot(az,el)
        spans=np.ptp(orig,axis=0)*1600/(90*np.tan(np.radians(35)))
        for j in range(2):
            q=name+('-far' if j else '')
            v=read_model(q)[0]@rot(az,el)
            d=np.ptp(v,axis=0)/np.ptp(orig,axis=0)*spans
            asset(q,cell=(200+400*(i%4)+(j-.5)*min(234,spans[0]+34),133+260*(i//4),d[0],d[1],az,el))
    render('distance',780)
