"""Run with node blender.mjs make.py . Optional argument quick reuses the painted JPEG."""
import os,sys,json,struct,math
from math import cos,sin,pi,sqrt
import bpy,bmesh,numpy as np
from mathutils import Vector,Matrix
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
sys.path.insert(0,str(root))
sys.dont_write_bytecode=True
import paint
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for d in ('tmp','out'): Path(d).mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.view_settings.view_transform='Standard'
scene.render.image_settings.file_format='JPEG'
scene.render.image_settings.quality=97
if 'quick' not in args or not Path('tmp/atlas.jpg').is_file():
    art=paint.paint().astype('f')/255
    rgba=np.ones((1024,1024,4),'f')
    rgba[:,:,:3]=np.where(art<.04045,art/12.92,((art+.055)/1.055)**2.4)[::-1]
    img=bpy.data.images.new('Handpaint',1024,1024,float_buffer=True)
    img.pixels.foreach_set(rgba.ravel())
    img.save_render(str(root/'tmp/atlas.jpg'),scene=scene)
    Path('tmp/tiles.json').write_text(json.dumps(paint.tiles))
tiles=json.loads(Path('tmp/tiles.json').read_text())
image=bpy.data.images.load(str(root/'tmp/atlas.jpg'))
materials=[]
for name in ['Winter walnut','Alabaster_shine']:
    mat=bpy.data.materials.new(name); mat.use_nodes=True
    nodes=mat.node_tree.nodes
    tex=nodes.new('ShaderNodeTexImage');tex.image=image
    nodes.active=tex
    mat.node_tree.links.new(tex.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])
    materials.append(mat)
models={}
budgets=dict(bed=800,**{'bed-used':900},wardrobe=700,night=300,nightlamp=250,seat=400,mirror=300,door=500,frame=250,window=600,sconce=300,rail=200,vase=250,basin=500)
def uv(name,u,v):
    x,y,w,h=tiles[name]
    return ((x+.5+(w-1)*u)/1024,1-(y+.5+(h-1)*(1-v))/1024)
def box(a=0,b=0,c=1,d=1):return [(a,b),(c,b),(c,d),(a,d)]
def turn(a=0,b=0,c=1,d=1):return [(a,b),(a,d),(c,d),(c,b)]
class Part:
    def __init__(self,name,origin=(0,0,0),lit=0):
        self.name=name;self.origin=Vector(origin);self.verts=[];self.faces=[];self.uvs=[];self.lit=lit
    def pt(self,x,y,z):
        self.verts.append((float(x),float(y),float(z)))
        return len(self.verts)-1
    def face(self,vs,t,coords=None):
        if coords is None:coords=box()
        assert len(vs)==len(coords)
        self.faces.append(tuple(vs))
        self.uvs.append([uv(t,*p) for p in coords])
    def q(self,i,j,k,l,t,coords=None):
        self.face([i,j,k,l],t,coords)
    def band(self,r,s,t,v0=0,v1=1,rep=1,off=0):
        n=len(r)
        assert n==len(s)
        for i in range(n):
            j=(i+1)%n
            u=((i+off)*rep%n)/n
            self.q(r[i],r[j],s[j],s[i],t,box(u,v0,u+rep/n,v1))
    def cap(self,r,t='inner',axes=(0,1),region=(0,0,1,1)):
        p=np.array([self.verts[i] for i in r])[:,list(axes)]
        u,v,x,y=region
        p=(p-p.min(0))/np.maximum(np.ptp(p,0),1e-7)*(x-u,y-v)+(u,v)
        self.face(r,t,p)
    def bake(self):
        me=bpy.data.meshes.new(self.name)
        me.from_pydata([Vector(v)-self.origin for v in self.verts],[],self.faces)
        me.update()
        layer=me.uv_layers.new(name='Paint')
        for f,us in zip(me.polygons,self.uvs):
            for l,u in zip(f.loop_indices,us):layer.data[l].uv=u
        bm=bmesh.new();bm.from_mesh(me)
        bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY')
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        for f in bm.faces:f.smooth=True
        for e in bm.edges:
            if e.is_manifold and e.calc_face_angle()>.97:e.smooth=False
        bm.to_mesh(me);bm.free()
        me.materials.append(materials[self.lit]);me.update()
        ob=bpy.data.objects.new(self.name,me);ob.location=self.origin
        scene.collection.objects.link(ob)
        ob.hide_render=True
        return ob
def add(key,*parts):
    models[key]=[p.bake() for p in parts]
    n=sum(len(o.data.polygons) for o in models[key])
    print(key,n,'of',budgets[key],flush=True)
def sp(x,p):
    return math.copysign(abs(x)**p,x)
def ring(p,n,x,y,z,rx,ry,pow=1,start=0):
    return [p.pt(x+rx*sp(sin((i+start)*2*pi/n),pow),y-ry*sp(cos((i+start)*2*pi/n),pow),z) for i in range(n)]
def lathe(p,profile,n,t='gold',x=0,y=0,base=True,top=True,pow=1,rep=1,off=0,xf=None):
    # each row holds height, radius, value of the light ramp, optional Y radius and center
    rings=[]
    for i,row in enumerate(profile):
        z,r,v=row[:3]
        ry=row[3] if len(row)>3 else r
        cx,cy=row[4:6] if len(row)>4 else (x,y)
        b=ring(p,n,cx,cy,z,r,ry,pow,off)
        if xf:
            for j,l in enumerate(b):p.verts[l]=xf(i,j,*p.verts[l])
        if i:p.band(rings[-1],b,t,profile[i-1][2],v,rep)
        rings.append(b)
    if base:p.cap(rings[0],t,region=(.13,.12,.73,.24))
    if top:p.cap(rings[-1],t,region=(.11,.64,.84,.96))
    return rings
def sweep(p,path,n=8,t='gold',base=False,top=True,seed=(1,0,0),v0=.12,v1=.96,rep=1):
    # Parallel transport of the section through the spout / bracket / lever
    pts=[Vector(v[:3]) for v in path];u=Vector(seed);rings=[]
    for i,center in enumerate(pts):
        d=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
        w=d.cross(u).normalized();u=w.cross(d).normalized()
        r=[p.pt(*(center+path[i][3]*(u*sin(j*2*pi/n)-w*cos(j*2*pi/n)))) for j in range(n)]
        v=path[i][4] if len(path[i])>4 else v0+i*(v1-v0)/(len(path)-1)
        if i:p.band(rings[-1],r,t,prev,v,rep)
        prev=v;rings.append(r)
    if base:p.cap(rings[0],t,tuple(np.argsort(np.ptp([p.verts[l] for l in rings[0]],0))[-2:]))
    if top:p.cap(rings[-1],t,tuple(np.argsort(np.ptp([p.verts[l] for l in rings[-1]],0))[-2:]),(.14,.69,.64,.94))
    return rings
def knob(p,x,y,z,r,mount):
    path=[(x,y,z,r,.05),(x,y-.012,z,r*.52,.21),(x,y-.023,z,r*.9,.64),(x,y-.035,z,r*.64,.98)]
    tap=sweep(p,path,6)
    recess(p,mount,[tap[0]])
def panel(p,x,y,z,w,h,d,t='board',back='board',bevel=.012,mir=False):
    # Front panel facing -Y, with a eased, chamfered edge and real return.
    rings=[]
    for yy,s in [(y+d,bevel*.5),(y+d-bevel*.5,0),(y+bevel,0),(y,bevel)]:
        a=w/2-s;b=h/2-s;k=bevel
        r=[p.pt(x+i,yy,z+j) for i,j in [(-a+k,-b),(a-k,-b),(a,-b+k),(a,b-k),(a-k,b),(-a+k,b),(-a,b-k),(-a,-b+k)]]
        if rings:
            for j in range(8):
                l=(j+1)%8
                co=[turn(.01,0,.11,1),turn(.16,0,.26,1),turn(.49,0,.69,1)][len(rings)-1]
                p.q(rings[-1][j],rings[-1][l],r[l],r[j],'trim',co)
        rings.append(r)
    if t:p.cap(rings[-1],t,(0,2),(1,0,0,1) if mir else (0,0,1,1))
    if back:p.cap(rings[0],back,(0,2))
    return rings

def cabinet_base(p,w,d,z,t,foot,flare=.017,side='trim',sag=0):
    # Continuous apron with open corner sockets. Grow the legs out of its four corners.
    a=w/2;b=d/2
    def loop(A,B,Z,th=t):
        return [p.pt(i,j,Z) for i,j in [(-A+.008,-B+.008),(-A+th,-B),(A-th,-B),(A-.008,-B+.008),(A,-B+th),(A,B-th),(A-.008,B-.008),(A-th,B),(-A+th,B),(-A+.008,B-.008),(-A,B-th),(-A,-B+th)]]
    r=loop(a,b,z)
    inner=[]
    for k,(sx,sy) in enumerate([(-1,-1),(1,-1),(1,1),(-1,1)]):
        q=k*3
        inner.append(p.pt(sx*(a-t),sy*(b-t),z))
        neck=[r[(q-1)%12],r[q],r[q+1],inner[-1]]
        for h,scale,off in foot:
            c=a-t/2+off*flare;e=b-t/2+off*flare;f=t*.5*scale
            s=[p.pt(sx*(c+dx*f),sy*(e+dy*f),h) for dx,dy in [(1,-1),(.89,.89),(-1,1),(-1,-1)]]
            if k%2:s=s[::-1];s=s[1:]+s[:1] # rotate to put outer corner second
            p.band(neck,s,'flute',.09+.86*p.verts[neck[0]][2]/z,.09+.86*h/z)
            neck=s
        p.cap(neck)
    p.cap(inner)
    for k in range(4):p.q(r[3*k+1],r[3*k+2],inner[(k+1)%4],inner[k],'inner')
    def layer(r,A,B,Z,front=side,flank=side,back=None,ran=(.04,.95),th=t,curve=None,skip=()):
        s=loop(A/2,B/2,Z,th)
        if curve:
            for j,vid in enumerate(s):
                x,y,_=p.verts[vid];p.verts[vid]=(x,y,Z+curve(x,y))
        for j in range(12):
            if j in skip:continue
            l=(j+1)%12
            tex=(front if j==1 else (back or flank) if j==7 else flank) if j%3==1 else 'post'
            co=box()
            if tex=='trim':co=turn(ran[0],0,ran[1],1)
            elif tex=='post':co=box(.02 if j%3==0 else .34,.08,.68 if j%3==0 else .96,.98)
            elif tex=='board' and Z-p.verts[r[j]][2]<.12:co=box(.1,.28,.85,.45)
            p.q(r[j],r[l],s[l],s[j],tex,co)
        return s
    return r,layer
def rail():
    p=Part('np-rail')
    b,layer=cabinet_base(p,.859,.299,.681,.065,[(.519,.85,.56),(.095,.57,-.72),(0,.69,.25)],flare=.016)
    for j in [1,2,7,8]:
        x,y,z=p.verts[b[j]]
        p.verts[b[j]]=(x,y,z-.025)
    b=layer(b,.837,.292,.751,'frieze','trim')
    b=layer(b,.90,.34,.771,ran=(.08,.39))
    b=layer(b,.884,.327,.8,ran=(.4,.85))
    p.cap(b,'board')
    add('rail',p)
def night():
    p=Part('np-night')
    b,layer=cabinet_base(p,.425,.346,.114,.052,[(.076,.92,.22),(.031,.65,-.19),(0,.72,.22)],flare=.012)
    b=layer(b,.414,.344,.145,ran=(.05,.4))
    b=layer(b,.409,.343,.355,'night','side','board')
    b=layer(b,.411,.343,.544,'drawer','side','board')
    knob(p,0,-.1715,.4495,.027,p.faces[-11])
    b=layer(b,.46,.382,.566,ran=(.05,.49))
    b=layer(b,.445,.37,.6,ran=(.45,.98))
    p.cap(b,'board')
    add('night',p)
def wardrobe():
    p=Part('np-wardrobe')
    b,layer=cabinet_base(p,1.144,.53,.139,.098,[(.088,.9,.24),(.031,.64,-.13),(0,.71,.23)])
    b=layer(b,1.122,.519,.203,ran=(.01,.44))
    b=layer(b,1.105,.518,.24,ran=(.41,.9))
    s=layer(b,1.105,.518,1.804,'inner','side','side',skip=(1,))
    a=[b[1],b[2],s[2],s[1]]
    r=[p.pt(p.verts[i][0],.224,p.verts[i][2]) for i in a]
    for j in range(4):
        l=(j+1)%4;p.q(a[j],a[l],r[l],r[j],'inner',box() if j%2==0 else turn())
    p.face(r,'inner',turn())
    mounts=[p.faces[-2],p.faces[-4]]
    rail=sweep(p,[(-.4545,-.023,1.632,.019),(.4545,-.023,1.632,.019)],10,seed=(0,1,0),top=False,v0=.34,v1=.78)
    recess(p,mounts[0],[rail[0]],(1,2))
    recess(p,mounts[1],[rail[1]],(1,2))
    b=layer(s,1.143,.52,1.831,ran=(.05,.5))
    # raised pediment, crown follows arch at front and rear
    def cornice(old,W,D,Z,amount,t,last=False):
        nonlocal arc
        q=layer(old,W,D,Z,ran=(.29,.9),skip=(1,7))
        fresh=[]
        for j in [1,7]:
            u,v=q[j],q[j+1]
            x,y,_=p.verts[u]
            c=[u]+[p.pt(x*(1-k/4),y,Z+amount*(1-cos(k*pi/4))*.5) for k in range(1,8)]+[v]
            fresh.append(c)
            if arc:
                m=arc[j==7]
                for i in range(8):
                    co=box(i/8,0,(i+1)/8,1) if t!='trim' else turn(.34,i/8,.93,(i+1)/8)
                    p.q(m[i],m[i+1],c[i+1],c[i],t,co)
            else:
                for k in range(8):p.face([old[j],c[k],c[k+1]],t,[(0,0),(k/8,1),((k+1)/8,1)])
                p.face([old[j],old[j+1],c[-1]],t,[(0,0),(1,0),(1,1)])
        arc=fresh
        return q
    arc=None
    b=cornice(b,1.154,.521,1.876,.056,'board')
    b=cornice(b,1.162,.534,1.941,.077,'frieze')
    b=cornice(b,1.20,.528,1.975,.075,'trim')
    for k in range(8):p.q(arc[0][k],arc[0][k+1],arc[1][7-k],arc[1][8-k],'board',box(k/8,0,(k+1)/8,1))
    for j in (2,8):p.cap([b[(j+i)%12] for i in range(6)],'board')
    doors=[]
    for side,name in [(-1,'left'),(1,'right')]:
        m=Part(name,(side*.473,-.303,.223))
        door=panel(m,side*.239,-.303,1.022,.468,1.594,.042,'armoire','side',.013,side==1)
        knob(m,side*.06,-.303,1.00,.031,door[-1])
        doors.append(m)
    add('wardrobe',p,*doors)
exec(Path('holes.py').read_text())
exec(Path('build.py').read_text())
