"""Run node blender.mjs make.py in this directory.
Blender supplies modeling, bind frames, mesh normals, UV layers and Emission renders.
The atlas and proof sheet helpers use the local Python 3 with NumPy and Pillow.
Optional flags after -- include test, hands, motion, audit, roundtrip and fast (cached textures).
Authoring coordinates are millimetres right, forward, up. The writer converts to glTF metres.
"""
import bpy, os, sys, subprocess, shutil, math, json, struct
from pathlib import Path
import numpy as np
from mathutils import Vector, Matrix, Quaternion, geometry
from math import pi, sin, cos, radians, sqrt, atan2
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
sys.path.insert(0,str(ROOT))
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print('BUILD',ROOT, args,shutil.which('python3'),flush=True)
import bmesh
for subfolder in ('tmp','out'):Path(subfolder).mkdir(exist_ok=True)
if 'roundtrip' in args:
    for name in ('vm-rifle-carbine','w-rifle-carbine','arms-police','arms-robber'):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.context.scene.render.fps=30
        bpy.ops.import_scene.gltf(filepath=str(ROOT/'out'/(name+'.glb')),import_pack_images=True,disable_bone_shape=True)
        meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
        arm=[o for o in bpy.context.scene.objects if o.type=='ARMATURE']
        print('meshes',[(m.name,m.hide_viewport,m.hide_render) for m in meshes])
        print('Read',name,len(meshes),sum(len(o.data.polygons) for o in meshes),'tris',len(arm),'rigs',[a.name for a in bpy.data.actions])
        assert len(arm)==(name!='w-rifle-carbine')
        assert len(bpy.data.actions)==(11 if name.startswith('vm-') else 0)
        assert all(m.data.uv_layers and not m.data.color_attributes for m in meshes)
        assert all(len(r.data.bones)==49 for r in arm)
        print('Packed',[(im.name,tuple(im.size),bool(im.packed_file)) for im in bpy.data.images])
        if name.startswith('vm-'):
            for ac in bpy.data.actions:
                print('Clip',ac.name,tuple(ac.frame_range))
    sys.exit()
def helper(script):
    subprocess.run(['python3',script],check=True)
if 'fast' not in args:helper('paint.py')
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
V=Vector
def norm(v):return V(v).normalized()
def mix(a,b,t):return a+(b-a)*t
def rot(axis,angle):return Matrix.Rotation(radians(angle),3,axis)
def tr(t=(0,0,0),r=None):
    m=r.to_4x4() if r is not None else Matrix.Identity(4)
    m.translation=V(t)
    return m
def about(p,r):return tr(p,r)@tr(-V(p))
def rect(x,y,w,h):
    return [(x,y),(x+w,y),(x+w,y+h),(x,y+h)]
def area(path):
    return sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(path,path[1:]+path[:1]))
def inset(path,amt):
    out=[]
    for i,b in enumerate(path):
        a=V(b)-V(path[i-1]);c=V(path[(i+1)%len(path)])-V(b)
        p=a.normalized()+c.normalized()
        q=V((-p.y,p.x))*amt/max(.53,1+a.normalized().dot(c.normalized()))
        out.append(V(b)+q)
    return out
class Shell:
    def __init__(self,name,bone='gun'):
        self.name=name;self.p=[];self.f=[];self.weights=[];self.bone=bone;self.uv=[]
    def vert(self,p,w=None):
        self.p.append(V(p));self.weights.append(w or {self.bone:1});return len(self.p)-1
    def face(self,f,uv):
        assert len(f)==len(uv)
        self.f.append(list(f));self.uv.append(list(uv))
    def band(self,a,b,x,y,w,h,closed=True):
        n=len(a) if closed else len(a)-1
        for i in range(n):
            j=(i+1)%len(a)
            self.face([a[i],a[j],b[j],b[i]],rect(x+i*w/n,y,w/n,h))
    def cap(self,ids,fun):
        self.face(ids,[fun(*self.p[i]) for i in ids])
    def tri(self):return sum(len(f)-2 for f in self.f)
    def mesh(self):
        me=bpy.data.meshes.new(self.name)
        me.from_pydata(self.p,[],self.f)
        uv=me.uv_layers.new(name='Baked')
        flat=np.array([[(u+.5)/1024,1-(v+.5)/1024] for a in self.uv for u,v in a],'f')
        assert np.all(flat>=0) and np.all(flat<=1),(self.name,flat.min(0),flat.max(0))
        uv.data.foreach_set('uv',flat.ravel())
        bm=bmesh.new();bm.from_mesh(me)
        bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        for f in bm.faces:f.smooth=True
        for e in bm.edges:e.smooth=e.calc_face_angle(0)<.82
        print(self.name,len(bm.faces),'open',sum(not e.is_manifold for e in bm.edges),'degenerate',sum(f.calc_area()<.0001 for f in bm.faces))
        bm.to_mesh(me);bm.free();me.update()
        self.me=me
        return self
    def join(self,sub):
        j=len(self.p);self.p+=sub.p;self.weights+=sub.weights
        self.f.extend([[i+j for i in f] for f in sub.f]);self.uv+=sub.uv
# Extruded contours with mitred bevels, perimeter trim and inset openings
def contour(s,paths,depth,bev,uv,axis=0,at=0,poly=False):
    paths=[list(reversed(p)) if (area(p)>0)!=(i==0) else p for i,p in enumerate(paths)]
    ends=[[],[]];prev=0
    def vec(p,h):
        if axis==1:
            # Flared dovetail at the base and taper towards the blade
            shape=max(0,min(1,(42-p[1])/15))
            return (p[0],at+h*(1+shape*1.35),p[1]+.11)
        return (h+at,*p)
    for path in paths:
        face=inset(path,bev)
        rings=[(-depth+bev,path),(depth-bev,path)]
        if bev:rings=[(-depth,face)]+rings+[(depth,face)]
        for j,(h,curve) in enumerate(rings):
            ids=[s.vert(vec(p,h)) for p in curve]
            if j==0:ends[0].append(ids)
            if j==len(rings)-1:ends[1].append(ids)
            if j:
                for k,p in enumerate(path):
                    l=(k+1)%len(ids);q=path[l]
                    side=V(q)-V(p)
                    up=side.x/side.length
                    f=[prev[k],prev[l],ids[l],ids[k]]
                    if bev and j!=2:
                        # share a few pixels of the painted silhouette
                        s.face(f,[uv(*u) for u in (last[k],last[l],curve[l],curve[k])])
                    else:
                        x=572 if poly else 12
                        y=862+int(42-27*up)
                        w=min(420,side.length*2.6)
                        if axis==1 and k!=0 and abs(q[1]-p[1])>.72:
                            s.face(f,[(60+197*(s.p[id].y-at+15)/30,870+max(0,min(105,(65-s.p[id].z)*2.45))) for id in f])
                        elif s.name=='gun-lower' and abs(q[0]-p[0])==78:
                            # underside and four walls of the empty well
                            rect0=[s.p[l] for l in f]
                            bottom=[];top=[]
                            for a,b,c in rect0:
                                b=109+(36 if b>109 else -36)
                                a=12.6 if a>0 else -12.6
                                bottom.append(s.vert((a,b,-65-(b-70)*5/78)))
                                top.append(s.vert((a,b,-29)))
                            s.band(f,bottom,17,973,397,8)
                            s.band(bottom,top,573,968,399,32)
                            s.face(top,rect(915,739,43,54))
                        else:s.face(f,rect(x+(k*53)%max(1,int(425-w)),y,w,min(71,depth*4.55)))
            last=curve;prev=ids
    for sets in ends:
        flat=sum(sets,[])
        chains=[[V((s.p[i][0 if axis else 1],s.p[i][2],0)) for i in ring] for ring in sets]
        tris=geometry.tessellate_polygon(chains)
        for t in tris:
            f=[flat[i] for i in t];s.cap(f,lambda r,d,z:uv(r if axis else d,z))
def lathe(s,rings,n,page,axis=1,at=(0,0),bore=False):
    x,y,w,h=page
    for i,(d,r) in enumerate(rings):
        pts=[(r*sin(j*2*pi/n),r*cos(j*2*pi/n)) for j in range(n)]
        ids=[s.vert((p+at[0],d,q+at[1]) if axis else (d,p+at[0],q+at[1])) for p,q in pts]
        if i:
            u=x+w*(i-1)/(len(rings)-1)
            span=w/(len(rings)-1)
            if bore and len(rings)>3:
                starts=[0,20,117,131,139,142,145]
                span=starts[i]-starts[i-1];u=x+starts[i-1]
            for j in range(n):
                k=(j+1)%n
                s.face([prev[j],ids[j],ids[k],prev[k]],rect(u,y+j*h/n,span,h/n))
        if i==len(rings)-1 or not i:
            r0=74 if axis==0 else (33 if bore and i else 72)
            s.face(ids,[((938 if axis==0 else 938)+p/r*r0,(599 if axis==0 else 768)+q/r*r0) for p,q in pts])
        prev=ids
def gun(low):
    parts=[]
    def part(name,bone='gun'):
        s=Shell('gun-'+name,bone);parts.append(s);return s
    s=part('upper')
    # cross-sections x,z down from the top flanges. Gated window in the starboard wall
    if not low:
        stations=[(-68,.84),(-65,1),(-58,1),(-26,1),(-21,1),(0,1),(47,1),(129,1),(139,1),(146,1.07),(160,1.07),(173,.96),(176,1),(182,1),(187,1.11),(193,1.13),(199,1.04),(209,1.07),(323,1.02),(336,1),(368,1.05),(370,1.03),(374,.85)]
        side=[(11,22),(14,19),(18,16),(20,12),(20,8),(20,-4),(20,-12),(17,-16.95),(14,-17.88)]
    else:
        stations=[(-68,1),(157,1),(182,1),(194,1.12),(366,1),(374,.85)]
        side=[(12,26),(20,13),(20,-11),(14,-17.88)]
    def uv(a,d,z,top=False):
        if top:return (6+(d+68)*649/250,205+a*3.3) if d<=182 else (6+(d-182)*513/192,465+a*3.3)
        return (6+(d+68)*649/250,6+(29-z)*144/56) if d<=182 else (6+(d-182)*513/192,261+(29-z)*149/59)
    sections=[]
    for i,(d,scale) in enumerate(stations):
        section=[(x*(scale if j else 1),d,z+(max(-8,min(0,(180-d)*.6)) if j>=len(side)-2 else 0)) for j,(x,z) in enumerate(side)]
        ring=[s.vert(p) for p in section+[(-x,d,z) for x,d,z in reversed(section)]]
        sections.append(ring)
        if i:
            last=sections[-2];a=stations[i-1][0]
            for j in range(len(ring) if low else len(ring)-1):
                if not low and ((a==47 and j==4) or j in (0,len(ring)-2)):continue
                k=(j+1)%len(ring)
                f=[last[j],ring[j],ring[k],last[k]]
                if j==len(side)-1:
                    s.face(f,rect(17+int((a+68)*.38),966,(d-a)*1.9,41))
                else:
                    s.cap(f,lambda r,u,z:uv(r,u+(.00001 if u==182 and d>182 else 0),z,j==len(ring)-1))
        if i in (0,len(stations)-1):
            s.cap(ring,lambda x,d,z:(938+2.95*x,768-2.85*z))
    if not low:
        # inset track
        frame=[sections[6][4],sections[7][4],sections[7][5],sections[6][5]]
        inner=[s.vert((11,*s.p[k][1:])) for k in frame]
        s.band(frame,inner,12,981,451,19)
        s.face(inner,rect(914,754,45,17))
        # Raised transverse rail, continuous with the forging
        for i in range(1,len(sections)):
            a,b=stations[i-1][0],stations[i][0]
            steps=[]
            for c,dt,ct in [(-68,250/24,24),(182,192/19,19)]:
                for k in range(ct):
                    p=c+(k+.5)*dt
                    if a<p-2.85 and p+2.85<b and abs(p+42)>14 and abs(p-352)>14:steps.extend([(p-2.85,22),(p-2.25,26),(p+2.25,26),(p+2.85,22)])
            if a in (-58,336):steps=[(a+.3,22),(a+.9,26),(b-.9,26),(b-.3,22)]
            edge=[[sections[i-1][-1],sections[i-1][0]]]+[[s.vert((x,t,z)) for x in (-11,11)] for t,z in steps]+[[sections[i][-1],sections[i][0]]]
            for j,below in [(0,-2),(1,1)]:
                f=[sections[i-1][below]]+[e[j] for t,e in enumerate(edge) if t%4 in (0,1)]+[sections[i][below]]
                s.cap(f,lambda r,d,z:uv(r,d+(.00001 if d==182 and b>182 else 0),z))
            for k in range(1,len(edge)):
                s.cap(edge[k-1]+edge[k][::-1],lambda r,d,z:uv(r,d+(.00001 if d==182 and b>182 else 0),z,True))
                if k%4==2:
                    for j in (0,1):s.cap([edge[h][j] for h in (k-1,k,k+1,k+2)],lambda r,d,z:uv(r,d,z))
    # lower is a single casting from tang to heel and magazine funnel
    path=[(-53,-18),(151,-18),(153,-26),(149,-62),(151,-68),(148,-70),(70,-65),(68,-67),(63,-70),(26,-70),(19,-75),(13,-89),(10,-92),(8,-106),(1,-123),(0,-134),(3,-140),(1,-146),(-5,-150),(-41,-145),(-46,-140),(-44,-126),(-26,-73),(-21,-68),(-19,-58),(-25,-50),(-46,-44)]
    inside=[(25,-40),(60,-40),(65,-45),(64,-58),(60,-63),(26,-63),(21,-58),(21,-45)]
    if low:
        path=[(-53,-18),(152,-18),(149,-69),(70,-63),(20,-66),(0,-148),(-45,-141),(-19,-54),(-45,-45)]
        inside=[(22,-40),(66,-40),(66,-59),(22,-59)]
    contour(part('lower'),[path,inside],15.8,1 if low else 1.7,lambda d,z:(6+(d+53)*1.2+max(0,d+23)*1.305,521+min(329,(-18-z)*2.51)))
    if not low:
        contour(part('trigger','trigger'),[[(35,-40.15),(41,-40.15),(38,-49),(39,-54),(44,-57),(40,-57),(34,-54),(33,-50)]],4,1,lambda a,b:(12+a*3,873+(-40-b)*4))
        s=part('carrier','slide')
        contour(s,[[(47.5,7.9),(128.5,7.9),(128.5,-3.9),(47.5,-3.9)]],3,1,lambda a,b:(531+(a-47)*1.5,263+(8-b)*5),at=15.7)
        # captive operating handle
        lathe(part('handle','lever'),[(-38,5),(-36,7),(-24,7),(-22,4),(-20.12,4)],12,(872,436,145,73),0,(71,2))
    s=part('magazine','mag')
    # baked channels follow the curve
    rings=[(109,-32,33,11,0),(109,-56,34,12,0),(109,-73,34,12,0),(110,-104,33,12,3),(113,-126,33,12,9),(119,-148,33,12,15),(127,-169,33,12,21),(139,-194,33,12,27),(140,-197,35,13,27),(143,-203,35,13,27),(144,-205,33,12,27)]
    if low:rings=[(109,-66.24,33,12,-4.34)]+[rings[i] for i in (3,5,7,9)]
    for i,(d,z,w,r,t) in enumerate(rings):
        ring=[(-r,-w+4),(-r+3,-w),(r-3,-w),(r,-w+4),(r,w-4),(r-3,w),(-r+3,w),(-r,w-4)] 
        ids=[s.vert((a,d+b*cos(radians(t)),z+b*sin(radians(t)))) for a,b in ring]
        v=6+405*(-32-z)/173
        if i:
            for j,(a,b) in enumerate(ring):
                k=(j+1)%len(ids)
                f=[prev[j],prev[k],ids[k],ids[j]]
                if abs(b-ring[k][1])>20:u=666+(b/w+1)*97.5;u2=666+(ring[k][1]/w+1)*97.5
                else:u=60+j*21;u2=u+(67 if ring[k][0]*a<0 else 9)
                if u>600:s.face(f,[(u,v0),(u2,v0),(u2,v),(u,v)])
                else:s.face(f,[(u,866+.345*(v0-6)),(u2,866+.345*(v0-6)),(u2,866+.345*(v-6)),(u,866+.345*(v-6))])
        if not i:s.face(ids,[(342+b*1.7,747+a*2.5) for a,b in ring])
        elif i==len(rings)-1:s.face(ids,[(938+a*2,768+b*1.95) for a,b in ring])
        v0=v;prev=ids
    s=part('buffer')
    lathe(s,[(-125.88,15),(-85,15),(-83,18),(-70,18),(-68.13,16)] if not low else [(-125.88,15),(-68.13,15)],8 if low else 16,(494,781,351,67))
    p=[(-267,13),(-262,22),(-139,22),(-127,16),(-126,-14),(-140,-21),(-161,-23),(-164,-36),(-177,-44),(-193,-48),(-244,-101),(-250,-111),(-264,-113),(-269,-103)]
    window=[(-238,-31),(-199,-31),(-198,-36),(-237,-74),(-241,-69)]
    if low:p=[p[i] for i in (0,1,2,3,4,6,8,10,11,12)];window=[window[i] for i in (0,1,3)]
    contour(part('stock'),[p,window],20,1.9 if low else 2.8,lambda d,z:(494+(d+270)*354/202,521+(24-z)*249/138),poly=True)
    s=part('barrel')
    lathe(s,[(374.11,12),(380,14),(386,14),(388,10),(431,10),(433,12),(441,12),(443,9),(451,9)] if not low else [(374.11,10),(451,10)],8 if low else 16,(530,421,335,89))
    lathe(part('crown'),[(451.12,11),(454,14),(494,14),(497,12),(497,8),(493,7),(475,7)] if not low else [(451.12,14),(497,14)],8 if low else 16,(872,318,145,107),bore=True)
    # back aperture, hood and front blade
    p=[(-19,26),(19,26),(19,36),(11,40),(8,46)]
    p+=[(11*cos(pi*i/(8 if low else 16)),54+11*sin(pi*i/(8 if low else 16))) for i in range(9 if low else 17)]
    p+=[(-8,46),(-11,40),(-19,36)]
    hole=[(6.7*cos(2*pi*i/(10 if low else 20)),54+6.7*sin(2*pi*i/(10 if low else 20))) for i in range(10 if low else 20)]
    contour(part('aperture'),[p,hole],6,0 if low else 1,lambda r,z:(944.5+3.64*r,47+(54-z)*3.61),1,-42)
    if not low:
        for j in (-1,1):
            lathe(part('drum'+str(j)),[(j*19.14,5),(j*21,7.8),(j*28,7.8),(j*29,6.6)],20,(872,436,145,73),0,(-42,32))
    p=[(-18,26),(18,26),(18,40),(12,60),(9,62),(8,59),(11,43),(8,40),(2,40),(1.3,54),(-1.3,54),(-2,40),(-8,40),(-11,43),(-8,59),(-9,62),(-12,60),(-18,40)]
    if low:p=[p[i] for i in (0,1,3,4,6,8,9,10,11,13,15,16)]
    contour(part('foresight'),[p],6,0 if low else .75,lambda r,z:(944.5+3.7*r,165+(62-z)*3.82),1,352)
    if low:
        for j in (-1,1):
            lathe(part('wheel'),[(j*19.14,6),(j*29,6)],8,(872,436,145,73),0,(-42,32))
        lathe(part('pull'),[(-38,6),(-20.12,6)],8,(872,436,145,73),0,(71,2))
        contour(part('trigger'),[[(35,-40.15),(42,-40.15),(38,-51),(45,-57),(34,-54)]],4,0,lambda a,b:(12+a*3,873+(-40-b)*4))
        whole=Shell('w-rifle-carbine')
        for sub in parts:
            if 'audit' in args:print(sub.name,len(whole.p))
            whole.join(sub)
        parts=[whole]
    print('Gun total',sum(s.tri() for s in parts))
    return [s.mesh() for s in parts]
vm=gun(False)
world=gun(True)
def material(tex):
    mat=bpy.data.materials.new(tex);mat.use_nodes=True
    nt=mat.node_tree;nt.nodes.clear()
    col=nt.nodes.new('ShaderNodeTexImage')
    col.image=bpy.data.images.load(str(ROOT/'tmp'/tex))
    out=nt.nodes.new('ShaderNodeOutputMaterial');em=nt.nodes.new('ShaderNodeEmission')
    nt.links.new(col.outputs['Color'],em.inputs['Color']);nt.links.new(em.outputs[0],out.inputs[0])
    return mat
metal=material('carbine.jpg')
sc.render.engine='CYCLES';sc.cycles.samples=3;sc.cycles.max_bounces=0;sc.cycles.use_denoising=False
sc.render.film_transparent=True;sc.view_settings.view_transform='Standard'
sc.render.image_settings.color_mode='RGBA'
sc.render.resolution_percentage=100
cam=bpy.data.objects.new('camera',bpy.data.cameras.new('lens'))
sc.collection.objects.link(cam);sc.camera=cam
cam.data.clip_start=3;cam.data.clip_end=8000
I=Matrix.Identity(4)
def show(parts,mat,f=I):
    for s in parts:
        if not hasattr(s,'obj'):
            ob=bpy.data.objects.new(s.name,s.me);s.obj=ob
            sc.collection.objects.link(ob);ob.data.materials.append(mat)
        s.obj.hide_render=False
        if callable(f):
            pos=[f(p,w) for p,w in zip(s.p,s.weights)]
            s.me.vertices.foreach_set('co',np.array(pos,'f').ravel());s.me.update()
        else:s.obj.matrix_world=f
def hide():
    for ob in sc.objects:
        if ob.type=='MESH':ob.hide_render=True
def render(name,w,h,c=None,eye=(0,0,0),width=850,up=(0,0,1)):
    if c is not None:
        cam.data.type='ORTHO';cam.data.ortho_scale=width
        forward=norm(V(c)-V(eye))
    else:
        cam.data.type='PERSP';cam.data.sensor_fit='VERTICAL';cam.data.lens=cam.data.sensor_height/(2*math.tan(radians(32.5)))
        forward=V((0,1,0))
    right=norm(forward.cross(V(up)))
    cam.matrix_world=tr(eye,Matrix([right,right.cross(forward),-forward]).transposed())
    sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.render.filepath=str(ROOT/'tmp'/(name+'.png'));bpy.ops.render.render(write_still=True)
    hide()
idle=tr((119,276,-131),rot('Z',12)@rot('X',1.6)@rot('Y',-6))
if 'test' in args:
    for name,pos in [('left',(-2000,115,-67)),('right',(2000,115,-67)),('oblique',(-1020,-760,550))]:
        show(vm,metal);render(name,1400,620,(0,115,-67),pos)
    show(vm,metal,idle);render('eye',1280,720)
    show(vm,metal);render('ends',650,880,(0,-30,-65),(0,-1300,-65),244)
    show(vm,metal);render('front',650,880,(0,120,-65),(0,1300,-65),244)
    show(world,metal);render('world',960,400,(0,115,-67),(-2050,260,80))
    sys.exit()
def elbow(shoulder,wrist,left):
    d=wrist-shoulder;direction=d.normalized()
    pole=V((-.54 if left else .88,-.42,-1))
    tangent=norm(pole-direction*direction.dot(pole))
    return shoulder+.508*d+tangent*sqrt(max(290**2-(d.length*.49)**2,1500))
def basis(a,b):
    a=norm(a);c=norm(a.cross(V(b)));return norm(c.cross(a)),c
hands={};joints={'view':(None,V()),'chest':('view',V((0,-60,-215)))}
names=['index','middle','ring','little','thumb']
def blend(a,b,t):
    if a==b or t<=.001:return {a:1}
    if t>=.999:return {b:1}
    return {a:1-t,b:t}
def makearm(left,rob):
    suffix='.L' if left else '.R'
    s=Shell('sleeve'+suffix)
    shift=512*int(rob)
    upper,fore,hand=[t+suffix for t in ['upper','fore','hand']]
    shoulder=V((-180 if left else 191,-55,-176))
    # palm outline and metacarpal arch, in gun coordinates
    if left:
        wp=V((-65,218,-62))
        palm=[(wp,31,24),((-54,232,-54),35,25),((-41,245,-48),40,25),((-31,256,-45),44,23),((-20,263,-44),45,21),((-9,267,-43),44,16),((0,268,-40),43,12)]
        baseB=V((0,-1,0))
        thumb=[(-49,279,-32),(-36,302,-20),(-33,315,1),(-28,320,15)]
    else:
        wp=V((49,-66,-82))
        palm=[(wp,31,24),((43,-51,-83),34,24),((37,-38,-84),38,22),((34,-26,-86),42,19),((33,-13,-88),44,17),((32,-1,-90),44,14),((29,9,-91),43,11)]
        baseB=V((0,-.24,-1)).normalized()
        thumb=[(22,-42,-54),(3,-50,-49),(-22,-37,-50),(-27,-9,-49)]
    wrist=idle@wp;el=elbow(shoulder,wrist,left)
    joints[upper]=('chest',shoulder);joints[fore]=(upper,el);joints[hand]=(fore,wrist)
    hands[suffix]=(shoulder,el,wrist)
    A=norm(wrist-el);H=norm(el-shoulder)
    # Forearm coordinate frame rotates continuously into palm
    def palmframe(j):
        if left:
            D=norm((1,.67*(1-j/6),.46*(1-j/6)))
        else:D=norm((-.42*(1-j/6),1,-.24))
        b,c=basis(D,baseB)
        if not left:c=-c
        return idle.to_3x3()@b,idle.to_3x3()@c
    B,C=palmframe(0)
    # Transport the palm frame back along the wrist, without a seam twist.
    D0=B.cross(C)*(1 if left else -1)
    q0=D0.rotation_difference(A)
    bb=q0@B;cb=q0@C
    def wristframe(f):
        t=Quaternion((1,0,0,0)).slerp(q0,f)
        return t@B,t@C
    def frames(axis):
        q=A.rotation_difference(axis)
        return q@bb,q@cb
    total=20
    def angle(i):return (i-4)*pi*.1
    def link(a,b,t0,t1,kind=0,gap=False):
        for i in range(20):
            j=(i+1)%20
            if gap and i in (16,17):continue
            k=(i-14)%20
            if kind==0:
                # two half-width gores with a common underarm seam
                p1=abs(k-10);p2=abs(k-9)
                uv=rect(6+413*p1/10,6+shift+t0,413*(p2-p1)/10,t1-t0)
            elif kind==1:uv=[(851+t,184+shift+321*u/20) for t,u in ((t0,k),(t0,k+1),(t1,k+1),(t1,k))]
            else:uv=rect(430+410*k/20,shift+6+t0,410/20,t1-t0)
            s.face([a[i],a[j],b[j],b[i]],uv)
    # wrinkled field jacket, compressed sleeve at the elbow
    cloth=[(-1.17,66),(-.86,75),(-.54,62),(-.40,62),(-.31,68),(-.24,56),(-.17,63),(-.08,59),(0,59),(.07,60),(.14,63),(.23,54),(.32,61),(.41,55)]
    if rob:cloth.extend([(.44,61),(.5,64),(.55,59),(.56,53),(.59,59),(.65,57),(.66,39)])
    else:cloth.extend([(.47,59),(.56,50),(.61,55),(.68,45),(.73,51),(.77,47),(.79,38)])
    for j,(t,r) in enumerate(cloth):
        q=max(0,min(1,.5+2.1*t))
        cen=el+((wrist-el) if t>=0 else (el-shoulder))*t
        # Constant-radius bend preserves the inside of a flexed elbow
        turn=H.angle(A)
        radius=94
        dist=radius*math.tan(.5*turn)
        length=((el-shoulder).length if t<0 else (wrist-el).length)
        u=length*t
        axis=H if t<0 else A
        if abs(u)<dist:
            normal=norm(H.cross(A));side=normal.cross(H)
            theta=(u/dist+1)*turn*.5
            axis=H*cos(theta)+side*sin(theta)
            cen=el-H*dist+radius*(H*sin(theta)+side*(1-cos(theta)))
        b,c=frames(axis)
        ids=[]
        for i in range(20):
            a=angle(i)
            ang=a+.035*sin(4*a+j*.6)
            rr=r+(3.8*cos(3*a+j*1.53)+2*sin(5*a-j*.53))*(1 if j<19 else .5)
            dr=(5.5*sin(2*a+.58*j)+4*cos(a*.999+j*.8))*(1 if j<18 else .45)
            if not left and abs(u)<dist:dr*=.27
            ids.append(s.vert(cen+rr*(b*sin(ang)*1.03+c*cos(ang)*.92)+axis*dr,blend(upper,fore,max(0,min(1,.5+t*4.5)))))
        v=[15,186,389,271,210,157,108,48,5,61,115,190,272,366,318,226,134,64,180,345,499][j]
        if j:link(prev,ids,v0,v)
        else:s.face(ids,[(110+55*sin(angle(i)),shift+118+55*cos(angle(i))) for i in range(20)])
        prev=ids;v0=v
    # Cuff profile, stepped under watch or tied bracelet
    collar=[(.69,39,11),(.76,36,43),(.835,31,82),(.876,30,100),(.886,32,105),(.894,30,109),(.944,29,143),(.955,33,155),(.97,34,162)] if rob else [(.80,46,7),(.82,43,50),(.83,35,65),(.85,33,72),(.87,35,76),(.94,34,141),(.95,32,149),(.961,34,157),(.97,34,162)]
    v0=0
    for j,(t,r,v) in enumerate(collar):
        cen=mix(el,wrist,t)
        ids=[]
        for i in range(20):
            a=angle(i)
            k=min(1,max(0,(t-.87)/.25))
            qb,qc=wristframe(1-k)
            direction=qb*sin(a)+qc*cos(a)
            turn=B*sin(a)+C*cos(a)
            ids.append(s.vert(cen+direction*r*(1-.13*cos(a)**2),blend(fore,hand,k*.42)))
        link(prev,ids,v0,v,1)
        v0=v;prev=ids
    if left and not rob:
        # watch case face sits normal to the radial side
        z=norm(V((-.34,0,1))-A*A.dot(V((-.34,0,1))))
        x=norm(A.cross(z));y=A
        center=mix(el,wrist,.918)+z*35.1
        for j,(t,r) in enumerate([(0,18),(3,21),(8,21),(10,19),(10,16.7),(9,15.8)]):
            ids=[];uv=[]
            for i in range(28):
                a=i*pi/14
                ids.append(s.vert(center+r*(x*cos(a)+y*sin(a))+z*t,{fore:1}))
                uv.append((934+min(82,r*3.94)*cos(a),89-min(82,r*3.94)*sin(a)))
            if j:
                for i in range(28):
                    k=(i+1)%28
                    s.face([ring[i],ring[k],ids[k],ids[i]],([lastUV[i],lastUV[k],uv[k],uv[i]] if j>=3 else rect(930+i*2,7+j*2,2,2)))
            if j in (0,5):s.face(ids,uv)
            ring=ids;lastUV=uv
    rows=[];v0=0
    for j,(cen,w,h) in enumerate(palm):
        cen=idle@V(cen)
        if j<3:cen+=(D0-A)*[9,5,2][j]
        b,c=palmframe(j)
        if j<3:b,c=wristframe(.48-.19*j)
        ids=[]
        u=max(0,(j-2)*.25)
        for i in range(20):
            a=angle(i)
            sign=1 if i<9 else -1
            val=(i-4) if i<=9 else (14-i)
            lo=sin(a);hi=cos(a)
            xx=mix(lo,min(1,max(-1,val/4)),u)
            yy=mix(hi,sign*(.76 if val%2==0 else 1.06) if i not in (9,19) else 0,u)
            p=cen+b*w*xx+c*h*yy
            if j>3:
                p+=idle.to_3x3()@V(((1 if left else 0),0 if left else 1,0))*(1-xx*xx)*6*u
            ids.append(s.vert(p,blend(fore,hand,min(1,.61+j*.33))))
        v=[30,57,92,129,165,205,237][j]
        link(prev,ids,v0,v,2,j in (2,3))
        rows.append(ids);prev=ids;v0=v
    # Branch fingers from the border of the metacarpals. Shared interdigital webs
    bridge={0:prev[19],4:prev[9]}
    for j in range(1,4):bridge[j]=s.vert((s.p[prev[2*j]]+s.p[prev[18-2*j]])*.5,{hand:1})
    for digit in range(5):
        prev=rows[-1]
        if digit<4:
            ring=[prev[2*digit+k] for k in (0,1,2)]+[bridge[digit+1]]+[prev[18-2*digit-k] for k in (2,1,0)]+[bridge[digit]]
            root=idle.inverted()@(sum((s.p[k] for k in ring),V())/8)
            a,b,c=root
            if left:
                ln=[-.5,0,-4,-12][digit]
                pts=[root,(25,b,-27),(32,b,-4+ln*.27),(25,b,17+ln)]
            elif digit==0:pts=[root,(31,42,-53),(18,50,-51),(-1,49,-51)]
            else:
                d=22-5.25*digit;z=c-3.4
                pts=[root,(17,d+10,z),(-15,d+10,z),(-25,d-13,z+5)]
            r=[10.7,10.65,10.4,9.45][digit]
            back=V((0,0,-1) if left else (1,0,0))
        else:
            ring=[rows[1][16],rows[2][16],rows[3][16],rows[3][17],rows[3][18],rows[2][18],rows[1][18],rows[1][17]]
            pts=thumb[:];r=12.2
            back=V((-1,0,0) if left else (0,0,1))
        pts=[idle@V(p) for p in pts]
        back=idle.to_3x3()@back
        bones=[names[digit]+str(k+1)+suffix for k in range(3)]
        for i,name in enumerate(bones):joints[name]=(bones[i-1] if i else hand,pts[i])
        prev=ring;v0=0
        # transport the back of the finger along the phalanges
        for h,(t,scale) in enumerate([(.32,1.03),(.72,.96),(.93,1.02),(1.12,1.01),(1.47,.93),(1.87,.9),(2.04,.92),(2.37,.87),(2.69,.84),(2.89,.65),(3,.32)]):
            i=min(int(t),2);u=t-i
            cen=mix(pts[i],pts[i+1],u)
            D=norm(pts[i+1]-pts[i])
            if i>0 and u<.45:D=norm(mix(norm(pts[i]-pts[i-1]),D,.5+u/.9))
            if i<2 and u>.55:D=norm(mix(D,norm(pts[i+2]-pts[i+1]),(u-.55)/.9))
            if digit==4 and t<1:
                origin=sum((s.p[v] for v in ring),V())/8
                normal=norm(sum(((s.p[v]-origin).cross(s.p[ring[m-1]]-origin) for m,v in enumerate(ring)),V()))
                if normal.dot(pts[1]-origin)<0:normal=-normal
                D=norm(mix(normal,D,t*t))
                cen=mix(origin+normal*18*t,cen,t)
            if not h:
                back=norm(back-D*back.dot(D))
                side=norm(D.cross(back))
                # match ring winding and rotate seam to the palm
                tangent=s.p[ring[3]]-s.p[ring[7]]
                if digit==4:
                    match=max(range(8),key=lambda j:sum((s.p[ring[(j+k)%8]]-cen).dot(back)*cos(k*pi/4) for k in range(8)))
                    ring=ring[match-1:]+ring[:match-1]
                    prev=ring
                    tangent=s.p[ring[3]]-s.p[ring[7]]
                spin=1 if side.dot(tangent)>0 else -1
                if digit==4:
                    spin=1 if sum((s.p[ring[k]]-cen).dot(side)*sin((k-1)*pi/4) for k in range(8))>0 else -1
            else:
                back=lastD.rotation_difference(D)@back
            side=D.cross(back)*spin
            lastD=D
            k=int(t+.5)
            wt=blend(bones[max(0,k-1)] if k else hand,bones[min(2,k)],.5+(t-k)*1.85)
            ids=[];v=t/3*251
            for j in range(8):
                a=(j-1)*pi*.25
                p=cen+r*scale*(back*cos(a)+side*sin(a)*.95)
                if digit==4 and h==0:p=mix(s.p[ring[j]]+normal*5,p,.65)
                ids.append(s.vert(p,wt))
            for j in range(8):
                k=(j+1)%8
                x=430+188*(digit==4)+(j-5)%8*177/8
                s.face([prev[j],prev[k],ids[k],ids[j]],rect(x,254+shift+v0,177/8,v-v0))
            prev=ids;v0=v
        s.face(ids,[(516+188*(digit==4)+6*cos(i*pi/4),shift+496+6*sin(i*pi/4)) for i in range(8)])
    # relaxed webs, wrist and turned cuff
    near=[set() for p in s.p]
    for f in s.f:
        for a,b in zip(f,f[1:]+f[:1]):
            near[a].add(b);near[b].add(a)
    fromPalm=rows[0][0]
    for n in range(4):
        P=s.p[:]
        for i in range(len(P)):
            if not near[i]:continue
            if 10<=i<380:amt=.225 if n<3 else .075
            elif fromPalm<=i<fromPalm+140:amt=.44
            elif 560<=i<600:amt=.36
            elif fromPalm+140<=i<fromPalm+143:amt=.4
            elif fromPalm+495<=i<fromPalm+514:amt=.45
            else:continue
            s.p[i]=mix(P[i],sum((P[v] for v in near[i]),V())/len(near[i]),amt)
    return s.mesh()
police=[makearm(left,False) for left in (True,False)]
robber=[makearm(left,True) for left in (True,False)]
clothmat=material('arms.jpg')
if 'hands' in args:
    for t,arms in [('p',police),('r',robber)]:
        show(vm,metal,idle);show(arms,clothmat);render(t+'eye',1600,900)
        for name,x,y,z in [('out',-1200,120,35),('in',1200,120,45),('below',-20,200,-1500),('high',-650,-450,700)]:
            show(arms,clothmat);render(t+name,960,570,(10,205,-305),(x,y,z),825)
        for name,x in [('grip',-1050),('clutch',1050)]:
            show(vm,metal,idle);show(arms,clothmat)
            render(t+name,1150,580,(74,398,-240),(x,408,-132),620)
    sys.exit()
# rest at idle, additive matrices map rest-world positions into each pose
joints['gun']=('view',idle@V((0,0,-82)))
for k,pt in {'slide':(18,112,0),'mag':(0,110,-59),'mag2':(0,110,-59),'trigger':(0,38,-42),'hammer':(0,-19,-25),'lever':(-25,71,2),'part1':(0,182,0),'part2':(0,-137,0),'muzzle':(0,497,0),'port':(20,93,2)}.items():joints[k]=('gun',idle@V(pt))
clips={'idle':90,'run':18,'draw':21,'away':12,'fire':13,'aim-in':6,'aim-idle':60,'aim-fire':22,'reload':72,'reload-empty':91,'look':90}
loops=['idle','run','aim-idle']
def smooth(t):
    t=min(1,max(0,t));return t*t*(3-2*t)
def keys(i,*kf):
    for (a,x),(b,y) in zip(kf,kf[1:]):
        if i<=b:return mix(x,y,smooth((i-a)/(b-a)))
    return kf[-1][1]
def lerp(a,b,t):
    return tr(mix(a.translation,b.translation,t),a.to_quaternion().slerp(b.to_quaternion(),t).to_matrix())
def pose(name,i):
    count=clips[name]
    u=i/count
    f=u*2*pi
    bend=sin(f*.5)**2
    G=idle.copy();S=L=T=H=0;M=I;grab=0;bolt=0;spread=0
    def held(r,d,z,yaw=0,pitch=0,bank=0):
        return tr((r,d,z),rot('Z',yaw)@rot('X',pitch)@rot('Y',bank))
    if name=='idle':
        G=tr((1.4*sin(f),1.2*bend,3.1*bend),rot('X',.29*bend)@rot('Y',.28*sin(f)))@idle
    if name=='run':
        stride=sin(f)
        G=lerp(idle,held(128+31*stride,251+19*sin(f*2),-155+19*cos(2*f),38+6*stride,-9+2*cos(f*2),-21+7*stride),smooth(bend*3.3))
    if name in ('away','draw'):
        t=keys(i,(0,0),(4 if name=='draw' else 8,1),(count,0))
        G=lerp(idle,held(170,172,-255,7,-37,26),t)
    if name.startswith('aim'):
        t=keys(i,(0,0),(min(count//2,6),1),(max(count//2,count-6),1),(count,0))
        G=lerp(idle,held(.35*sin(f) if name=='aim-idle' else 0,220,-54-.26*sin(f),0,0,0),t)
    if name in ['fire','aim-fire']:
        k=i-(6 if name=='aim-fire' else 0)
        aimed=name=='aim-fire'
        kick=keys(k,(0,0),(2,1),(4,.7),(8,.21),(12,0))
        S=keys(k,(0,0),(1,1),(2,.73),(4,0));H=S
        T=keys(k,(0,0),(1,1),(5,.92),(9,0))
        G=G@tr((3*kick,-43*kick,9*kick),rot('X',(3.8 if aimed else 6.4)*kick)@rot('Y',-3*kick))
    if name.startswith('reload'):
        empty=name.endswith('empty')
        t=keys(i,(0,0),(13,1),(49,.93),(count-11,.7),(count,0))
        G=lerp(idle,held(153,330,-76,18,12,28),t)
        # rock the well towards the camera, counter motion on seating
        shove=keys(i,(0,0),(42,0),(46,1),(50,0))
        G=G@tr((0,-3*shove,9*shove),rot('X',-3*shove))
        grab=keys(i,(0,0),(6,.14),(14,1),(49,1),(62,0))
        spread=keys(i,(0,0),(8,1),(14,0),(48,0),(55,1),(65,0))
        M=lerp(I,tr((0,2,-69)),keys(i,(14,0),(18,1),(42,1),(46,0)))
        under=keys(i,(18,0),(28,1),(33,1),(42,0))
        M=lerp(M,held(-96,-70,-380,12,4,-10),under)
        if empty:
            bolt=keys(i,(51,0),(62,1),(72,1),(85,0))
            L=keys(i,(62,0),(68,1),(70,1),(73,0))
            S=L
    if name=='look':
        t=keys(i,(0,0),(19,1),(38,1),(58,1),(72,.93),(90,0))
        k=keys(i,(34,0),(59,1))
        G=lerp(idle,lerp(held(133,337,-54,55,7,28),held(90,291,-91,33,25,-63),k),t)
    inv=idle.inverted()
    delta=G@inv
    def at(a):return G@a@inv
    values={'view':I,'chest':I,'gun':delta,'slide':at(tr((0,-63*S,0))),'mag':at(M),'mag2':delta,
        'trigger':at(about((0,38,-42),rot('X',-19*T))),'hammer':at(about((0,-19,-25),rot('X',-39*H))),
        'lever':at(tr((0,-64*L,0))),'part1':delta,'part2':delta,'muzzle':delta,'port':delta}
    for side,(shoulder,original,wrist) in hands.items():
        left=side=='.L'
        Q=delta
        if left:
            if grab:
                grip=tr((-33,147,-137),rot('X',14)@rot('Z',90)@rot('X',90))@tr((0,-268,40))
                # blend using a point on the palm as pivot
                p=V((-8,265,-44))
                g=lerp(tr(p),M@grip@tr(p),grab)@tr(-p)
                Q=at(tr((-84*spread,-18*spread,-55*spread))@g)
            if bolt:
                catch=tr((-81,39-64*L,-21),rot('Y',35))@tr((0,-268,40))
                Q=lerp(Q,at(catch),bolt)
                Q=tr((-68*sin(bolt*pi),0,-42*sin(bolt*pi)))@Q
        goal=Q@wrist
        new=elbow(shoulder,goal,left)
        upper=about(shoulder,(original-shoulder).rotation_difference(new-shoulder).to_matrix())
        fore=tr(new,(wrist-original).rotation_difference(goal-new).to_matrix())@tr(-original)
        if left and name.startswith('reload'):
            restaxis=norm(wrist-original)
            rel=(fore.to_quaternion().inverted()@Q.to_quaternion()).normalized()
            twist=2*atan2(restaxis.dot(V((rel.x,rel.y,rel.z))),rel.w)
            fore=fore@about(original,Quaternion(restaxis,twist*.73).to_matrix())
            if 'angles' in args:print(i,round(math.degrees(twist)),round((fore@wrist-goal).length))
        values['upper'+side]=upper;values['fore'+side]=fore;values['hand'+side]=Q
        for digit in names:
            h=Q.copy()
            for num in range(1,4):
                b=digit+str(num)+side
                curl=0
                axis='Y'
                if left:
                    axis='Y'
                    if digit!='thumb':curl=(13*spread-15*grab-5*bolt) if num>1 else 4*spread
                    else:
                        axis='Y';curl=spread*6+grab*(72 if num==1 else -2)
                elif digit=='index':
                    axis='Z';curl=6*T
                if curl:h=h@about(joints[b][1],idle.to_3x3()@rot(axis,curl)@idle.to_3x3().inverted())
                values[b]=h
    return values
if "angles" in args:
    for i in range(92):pose("reload-empty",i)
    sys.exit()
def skin(pose):
    return lambda p,w:sum(((pose[b]@p)*a for b,a in w.items()),V())
def game(name,i,file,w=1200,arms=police):
    vals=pose(name,i);fn=skin(vals)
    show(vm,metal,lambda p,w:fn(idle@p,w));show(arms,clothmat,fn)
    render(file,w,w*9//16)
if 'motion' in args:
    sc.cycles.samples=2
    for name,ii in {'idle':[0],'run':[5,9,13],'fire':[2],'aim-in':[3],'look':[25,47,65],'reload':[7,14,18,21,29,39,43,47,53,57],'reload-empty':[57,62,69,75,79]}.items():
        for i in ii:game(name,i,name+str(i),864)
    sys.exit()
# Build shared reference bones in Blender. The data writer below takes bind matrices
# directly from the armature, without a lossy intermediate animation conversion.
def skeleton():
    arm=bpy.data.armatures.new('Field')
    obj=bpy.data.objects.new('Field',arm);sc.collection.objects.link(obj)
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for name,(parent,p) in joints.items():
        b=arm.edit_bones.new(name);b.head=p
        children=[k for k,(par,point) in joints.items() if par==name]
        if name.split('.')[0] in ('upper','fore') or name.endswith(('1.L','2.L','1.R','2.R')):
            b.tail=joints[children[0]][1]
        elif name.startswith('hand.'):b.tail=joints['middle1'+name[-2:]][1]
        elif name.endswith(('3.L','3.R')):b.tail=p+norm(p-joints[parent][1])*19
        else:b.tail=p+V((0,28 if name=='view' else 15,0))
        if parent:b.parent=arm.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    return {key:arm.bones[key].matrix_local.copy() for key in joints}
bind=skeleton()
axis=Matrix(((-1,0,0),(0,0,1),(0,1,0)))
def convert(t):
    m=axis.to_4x4()@t
    m.translation=m.translation*.001
    return m
rest={k:convert(v) for k,v in bind.items()}
def local(mats,b):
    par=joints[b][0]
    return mats[par].inverted()@mats[b] if par else mats[b]
def quat(m):
    q=m.to_quaternion().normalized()
    return [q.x,q.y,q.z,q.w]
def export(filename,parts,tex,animated=False,skinned=True):
    data=bytearray()
    root={'asset':{'version':'2.0','generator':'Quarry / Blender 5.1'},'extensionsUsed':['KHR_materials_unlit'],
        'scene':0,'scenes':[{'nodes':[]}],'nodes':[],'meshes':[],'bufferViews':[],'accessors':[],
        'materials':[{'name':'Parkerized' if tex=='carbine' else 'Field kit','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0},'extensions':{'KHR_materials_unlit':{}}}],
        'textures':[{'source':0}]}
    nodes=root['nodes'];scene=root['scenes'][0]['nodes']
    def buf(raw):
        start=len(data);data.extend(raw);data.extend(b'\0'*(-len(data)%4))
        root['bufferViews'].append({'buffer':0,'byteOffset':start,'byteLength':len(raw)})
        return len(root['bufferViews'])-1
    def ac(values,kind,dtype='f',bounds=False):
        v=np.array(values,dtype=dtype)
        item={'bufferView':buf(v.tobytes()),'componentType':{'f':5126,'H':5123,'B':5121}[dtype],'type':kind,'count':len(values)}
        if bounds:
            item['min']=v.reshape(len(v),-1).min(axis=0).tolist()
            item['max']=v.reshape(len(v),-1).max(axis=0).tolist()
        root['accessors'].append(item)
        return len(root['accessors'])-1
    root['images']=[{'name':tex,'mimeType':'image/jpeg','bufferView':buf(Path('tmp/'+tex+'.jpg').read_bytes())}]
    idx={b:i for i,b in enumerate(joints)}
    if skinned:
        for k,(parent,p) in joints.items():
            m=local(rest,k)
            nodes.append({'name':k,'translation':list(m.translation),'rotation':quat(m)})
            if parent:nodes[idx[parent]].setdefault('children',[]).append(idx[k])
            else:scene.append(idx[k])
        root['skins']=[{'inverseBindMatrices':ac([v.inverted().transposed() for v in rest.values()],'MAT4'),'skeleton':0,'joints':list(idx.values())}]
    for i,s in enumerate(parts):
        positions=[];normals=[];uvs=[];groups=[];weights=[];dedup={};indices=[]
        base=idle if animated else I if skinned else tr((0,0,90))
        me=s.me
        for l in me.loops:
            vi=l.vertex_index
            n=norm(axis@base.to_3x3()@me.corner_normals[l.index].vector)
            if n.length<.99999:raise ValueError((s.name,l.index,n))
            u,v=me.uv_layers.active.data[l.index].uv
            key=(vi,u,v,*[round(q,5) for q in n])
            if key not in dedup:
                dedup[key]=len(positions)
                positions.append(axis@(base@s.p[vi])*.001)
                normals.append(n);uvs.append((u,1-v))
                if skinned:
                    wts=s.weights[vi]
                    assert len(wts)<=4 and abs(sum(wts.values())-1)<1.e-6
                    groups.append(([idx[b] for b in wts]+[0]*4)[:4])
                    weights.append((list(wts.values())+[0]*4)[:4])
            indices.append(dedup[key])
        attributes={'POSITION':ac(positions,'VEC3',bounds=True),'NORMAL':ac(normals,'VEC3'),'TEXCOORD_0':ac(uvs,'VEC2')}
        if skinned:
            attributes['WEIGHTS_0']=ac(weights,'VEC4');attributes['JOINTS_0']=ac(groups,'VEC4','B')
        root['meshes'].append({'name':s.name,'primitives':[{'indices':ac(indices,'SCALAR','H'),'attributes':attributes,'material':0}]})
        scene.append(len(nodes));nodes.append({'mesh':i,'name':s.name})
        if skinned:nodes[-1]['skin']=0
    if animated:
        root['animations']=[]
        for name,count in clips.items():
            channels=[];samplers=[]
            time=ac(np.arange(count+1)/30,'SCALAR',bounds=True)
            frames=[]
            for i in range(count+1):
                vals=pose(name,i)
                mats={b:convert(vals[b]@bind[b]) for b in joints}
                frames.append({b:local(mats,b) for b in joints})
            for b in joints:
                trans=np.array([vec[b].translation for vec in frames])
                rots=np.array([quat(vec[b]) for vec in frames])
                for i in range(1,len(rots)):
                    if rots[i-1]@rots[i]<0:rots[i]*=-1
                assert np.linalg.norm(trans[0]-trans[-1])<1.e-5 and abs(rots[-1]@rots[0])>.99999,(name,b)
                for values,path,typ in [(trans,'translation','VEC3'),(rots,'rotation','VEC4')]:
                    # One sample per frame, including constant tracks for reliable clip switching
                    channels.append({'target':{'node':idx[b],'path':path},'sampler':len(samplers)})
                    samplers.append({'input':time,'output':ac(values,typ),'interpolation':'LINEAR'})
            root['animations'].append({'name':name,'channels':channels,'samplers':samplers,'extras':{'loop':name in loops,'fps':30}})
    root['buffers']=[{'byteLength':len(data)}]
    header=json.dumps(root,separators=(',',':')).encode()
    header+=b' '*(-len(header)%4)
    with open('out/'+filename+'.glb','wb') as f:
        f.write(struct.pack('<4s4I',b'glTF',2,28+len(header)+len(data),len(header),0x4e4f534a))
        f.write(header);f.write(struct.pack('<I4s',len(data),b'BIN\0'));f.write(data)
    print(filename,len(data)+len(header))
sets={'vm-rifle-carbine':vm,'w-rifle-carbine':world,'arms-police':police,'arms-robber':robber}
if 'pics' not in args and 'audit' not in args:
    for file,parts in sets.items():export(file,parts,'arms' if file.startswith('arms') else 'carbine',parts==vm,parts!=world)
if 'export' in args:sys.exit()
def sleeveview(s,file,index):
    # Choose a long-side orthographic plate, including full shoulder cut
    side=s.name[-2:];base,el,wrist=hands[side]
    left=side=='.L'
    center=(base+wrist)*.5
    along=norm(wrist-base)
    seen=norm(V((-.5,0,1)) if left else V((1,-.1,.31)))
    if index>=2:seen=norm((el-center).cross(along))
    if index>=4:seen=norm(el-center)
    if index%2:seen=-seen
    up=norm(seen.cross(along))
    if index%2:up=-up
    right=norm(up.cross(seen))
    P=np.array(s.p);view=np.array([right,up,seen])
    loc=P@view.T
    center=V(view.T@((loc.min(0)+loc.max(0))/2))
    size=loc.max(0)-loc.min(0)
    show([s],clothmat)
    render(file,1260,round(1260*(size[1]+20)/(size[0]+20)),center,center+seen*1120,size[0]+20,up)
if 'armsview' in args:
    for i in range(6):
        for j,s in enumerate(police):sleeveview(s,'arm'+str(j)+str(i),i)
    sys.exit()
if 'audit' in args:
    from mathutils.bvhtree import BVHTree
    import itertools
    def treeof(s):
        return BVHTree.FromPolygons(s.p,[p.vertices[:] for p in s.me.polygons],all_triangles=True)
    for a,b in itertools.combinations(vm,2):
        col=treeof(a).overlap(treeof(b))
        if col:print('contact',a.name,b.name,len(col))
    for s in vm+world+police+robber:
        mz=s.me
        tris=[set(p.vertices) for p in mz.polygons]
        tree=BVHTree.FromPolygons(s.p,[p.vertices[:] for p in mz.polygons],all_triangles=True)
        overlap=[(min(tris[i]),min(tris[j])) for i,j in tree.overlap(tree) if i<j and not tris[i]&tris[j]]
        print(s.name,len(overlap),sorted(set((min(i,j)//20,max(i,j)//20) for i,j in overlap)))
    sys.exit()
sc.cycles.samples=8
for j,parts in enumerate([vm,world]):
    for k,eye in enumerate(([(-1800,115,-68),(1500,-590,242)] if not j else [(-1300,692,197),(1900,115,-68)])):
        show(parts,metal)
        render('plate%d%d'%(j,k),1570,680,(0,115,-71),eye,809)
for j,parts in enumerate([police,robber]):
    for i,s in enumerate(parts):
        for side in range(2):sleeveview(s,'sleeve%d%d%d'%(j,i,side),side)
for no,(act,frame) in enumerate([('idle',38),('run',9),('fire',2),('aim-idle',30),('reload',18),('reload',44),('reload-empty',67),('look',24)]):
    game(act,frame,'view'+str(no),1536)
helper('sheet.py')
helper('report.py')
