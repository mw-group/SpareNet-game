"""Layout and tabletop camera work, using only the reimported set."""
from studio import *
import json
from math import pi
import random
from bpy_extras.object_utils import world_to_camera_view
def figure(pos,angle):
    # Anonymous human scale reference. Swept cross-sections, in metres.
    T=Matrix.Translation(pos) @ Matrix.Rotation(radians(angle),4,'Z')
    def cloth(rgb):
        m=bpy.data.materials.new('silhouette')
        m.use_nodes=True;n=m.node_tree.nodes;n.clear()
        e=n.new('ShaderNodeEmission')
        e.inputs[0].default_value=tuple(((v+.055)/1.055)**2.4 for v in [q/255 for q in rgb])+(1,)
        m.node_tree.links.new(e.outputs[0],n.new('ShaderNodeOutputMaterial').inputs[0])
        return m
    ink=cloth((24,22,21));coat=cloth((31,29,27));fold=cloth((41,38,35))
    def part(profiles,mat=ink,N=10):
        V=[];F=[]
        for j,(x,y,z,w,d) in enumerate(profiles):
            for i in range(N):
                t=i*2*pi/N
                V.append((x+w*cos(t),y+d*sin(t),z))
                a=(j-1)*N+i;b=(j-1)*N+(i+1)%N
                if j:F.append((a,b,b+N,a+N))
        F+=[tuple(range(N))[::-1],tuple(range(len(V)-N,len(V)))]
        me=bpy.data.meshes.new('study')
        me.from_pydata(V,[],F);me.materials.append(mat)
        ob=bpy.data.objects.new('study',me);sc.collection.objects.link(ob)
        ob.matrix_world=T
    for i in (-1,1):
        x=.145*i;y=.085*i
        part([(x,y+.052,0,.068,.137),(x,y+.056,.069,.068,.14),(x,y,.122,.059,.082),(x,y,.223,.071,.078),
              (i*.14,y*.83,.267,.074,.079),(i*.135,y*.76,.29,.063,.078),(i*.125,y*.6,.36,.075,.079),
              (i*.118,y*.43,.477,.068,.077),(i*.115,y*.55,.51,.079,.084),(i*.107,y*.49,.53,.073,.08),
              (i*.095,y*.17,.73,.095,.114),(i*.085,0,.92,.105,.113)])
        part([(i*.305,.071,.733,.024,.025),(i*.314,.079,.782,.042,.056),(i*.316,.065,.85,.039,.05),
              (i*.307,.057,.889,.037,.049),(i*.29,.0,1.045,.065,.074),(i*.28,-.018,1.144,.061,.058),
              (i*.287,.02,1.168,.068,.079),(i*.264,.019,1.255,.077,.095),(i*.232,.013,1.39,.089,.098),
              (i*.194,.0,1.477,.082,.084),(i*.16,0,1.507,.037,.043)])
    part([(0,-.018,.805,.239,.174),(0,-.026,.878,.217,.166),(0,-.004,1.065,.164,.123),(0,0,1.101,.178,.129),
         (0,0,1.139,.161,.126),(0,0,1.327,.222,.14),(0,0,1.44,.239,.14),(0,0,1.505,.16,.106),
         (0,.029,1.56,.082,.091),(0,.043,1.618,.066,.077)],coat)
    part([(0,-.079,1.238,.01,.067),(0,-.07,1.383,.171,.087),(0,-.058,1.472,.224,.129),(0,-.035,1.531,.19,.129),(0,-.01,1.57,.109,.107)],fold)
    part([(0,.073,1.539,.058,.078),(0,.055,1.613,.094,.129),(0,.048,1.708,.115,.121),(0,.043,1.768,.088,.104),(0,.056,1.796,.031,.04)])
    for i in range(9):
        a=2*pi*i/9
        part([(.072*cos(a),.04+.072*sin(a),1.669,.042,.054),(.09*cos(a),.052+.09*sin(a),1.731,.043,.045),
              (.105*cos(a+.36),.04+.106*sin(a+.36),1.8-.021*((i+1)%3),.002,.002)],ink,5)
def setting(num):
    clear();cam=sc.camera;cam.data.type='PERSP';cam.data.sensor_width=36;cam.data.clip_end=200
    W,H=(1600,900) if num==1 else (1600,844)
    focal,horizon,elev,az=(1230,543,2.09,18.3) if num==1 else (1220,265,3.03,0)
    cam.data.lens=36*focal/W;cam.data.shift_y=(horizon-H/2)/W
    cam.location=(8.5,-17,elev) if num==1 else (0,0,elev)
    cam.rotation_euler=(pi/2,0,radians(az))
    forward=Vector((-sin(radians(az)),cos(radians(az)),0));right=Vector((forward.y,-forward.x,0))
    def onplane(px,z):
        return cam.location.copy()+right*((px-800)*z/focal)+forward*z-Vector((0,0,elev))
    def put(n,pos,head=0,sz=1,flips=(1,1,1)):
        T=Matrix.Translation(pos)@Matrix.Rotation(radians(head),4,'Z')@Matrix.Diagonal(Vector(tuple(f*sz for f in flips)+(1,)))
        return place(n,T)
    def drop(n,u,d,rot=0,size=1):put(n,onplane(u,d),rot+az,size)
    if num==1:
        lean=Matrix.Rotation(radians(-15),4,'X')
        for j in range(3):
            for i in range(3):
                inv=[(1,1),(-1,-1),(-1,1),(-1,1),(-1,-1),(1,1),(1,-1),(1,1),(-1,-1)][3*j+i]
                ob=put('heap',(4*(i-1)+[.23,-.07,-.51][j],0,3*j+(3 if inv[1]<0 else 0)),flips=(inv[0],1,inv[1]))
                ob.matrix_world=lean@ob.matrix_world
        for i in range(3):
            ob=put('heap-top',(4*(i-1)-.51,0,9),flips=(1 if i!=1 else -1,1,1));ob.matrix_world=lean@ob.matrix_world
            put('chairs',(4*(i-1)+1.1,-5.2,0))
        drop('chair',210,8.84,8)
        drop('chair',446,8.17,51)
        figure(onplane(1266,8.16),az+6)
    else:
        for u,d,a in [(107,11.17,24),(292,17.1,-15),(444,19.1,54),(559,23,25),
                (650,29.3,-28),(747,35,49),(838,29,-18),(910,23,62),
                (1196,28,-32),(1300,21.5,33),(1389,14,-53),(1530,16,26)]:
            drop('leaf',u,d,a)
        for i in range(4):
            put('wardrobe',(.94+i*1.105,13.5+.17*i,0),8.75)
        drop('bed',390,9.26,37)
        for u,z,r,k in [(1118,9,-12,.55),(1258,8.36,-25,1),(1436,7.9,-35,.8)]:drop('clock',u,z,r,k)
        figure(onplane(746,7.47),-12)
    sc.render.resolution_x=W;sc.render.resolution_y=H
    bpy.context.view_layer.update()
    # Record projected triangles for the two soft ink washes under each object.
    polygons=[];fade={}
    for ob in list(sc.objects):
        if ob.type!='MESH':continue
        arr=np.array([ob.matrix_world@v.co for v in ob.data.vertices])
        rel=arr-np.array(cam.location)
        depth=(rel@np.array(forward)).mean()
        isman=ob.name.startswith('study')
        factor=0 if isman else (min(.17,max(0,(depth-8)*.0075)) if num==1 else min(.82,max(0,(depth-8)*.015)))
        if not isman:
            m=ob.data.materials[0].copy();ob.material_slots[0].link='OBJECT';ob.material_slots[0].material=m
            n=m.node_tree.nodes;lk=m.node_tree.links.new
            mix=n.new('ShaderNodeMixRGB');mix.inputs[0].default_value=factor
            mix.inputs[2].default_value=(.84,.792,.704,1)
            lk(n.get('Image Texture').outputs[0],mix.inputs[1]);lk(mix.outputs[0],n.get('Emission').inputs[0])
        for stretch in [0,.48]:
            if arr[:,2].min()>.7:continue
            xyz=arr.copy()
            xyz[:,0]+=xyz[:,2]*stretch;xyz[:,1]+=xyz[:,2]*stretch*.33
            delta=xyz-np.array(cam.location)
            d=delta@np.array(forward)
            p=np.column_stack((800+focal*(delta@np.array(right))/d,horizon+focal*elev/d))
            for poly in ob.data.polygons:
                v=list(poly.vertices)
                if stretch==0 and arr[v,2].min()>.33:continue
                polygons.append([int(stretch>0),float(round(1-factor,3)),np.round(p[v],2).tolist()])
    Path('tmp/shadow%d.json'%num).write_text(json.dumps([W,H,horizon,polygons]))
    render(W,H,'place%d'%num,6)
    cam.rotation_euler=(pi/2,0,0);cam.data.type='ORTHO';cam.data.shift_y=0;cam.location=(0,-35,0)
def build():
    setting(1);setting(2)
    # The near and distance catalogues use matching camera angles.
    labels=[]
    for lod in (0,1):
        scale=.715 if lod else 1
        W=1600;views=[];y=0
        for row,hh in [([('heap',810,(-9,9),(43,17)),('heap-top',790,(-12,8),(25,39))],390),
                       ([('chairs',1030,(-20,23),(150,14)),('chair',570,(-32,24),(136,11))],315),
                       ([('leaf',455,(-14,6),(145,9)),('wardrobe',547,(-20,9),(142,13)),('clock',598,(-23,7),(137,12))],442),
                       ([('bed',1600,(-29,25),(143,24))],404)]:
            x=0;h=round(hh*scale)
            for n,width,v1,v2 in row:
                m=n+('-far' if lod else '')
                for a,(yaw,pitch) in enumerate([v1,v2]):
                    center=x+width*(.5+(a-.5)*.5*(.82 if lod else .99))
                    views.append((m,center,y+h-49,(width*.5-34)*(.81 if lod else 1),h-70,yaw,pitch))
                labels.append([lod,x,width,y+h-23,'sw-'+m])
                x+=width
            y+=h
        contact(W,y,views,'gallery'+str(lod),7)
    Path('tmp/labels.json').write_text(json.dumps(labels))
    subprocess.run(['/opt/homebrew/bin/python3','page.py'],check=True)
