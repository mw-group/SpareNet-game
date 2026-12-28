"""The model is built as a two-manifold in metres. Material boundaries are cut at export."""
import bpy, math, os
from collections import defaultdict
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from math import sin,cos,pi,tau
from layout import uv
from triangulate import good_tris
class Sculpture:
    def __init__(self):
        self.v=[]; self.lookup={}; self.faces=[]
        self.mat='solid'
    def idx(self,p):
        key=tuple(round(x,6) for x in p)
        if key not in self.lookup:
            self.lookup[key]=len(self.v)
            self.v.append(Vector(key))
        return self.lookup[key]
    def face(self,ps,k,us):
        ii=[self.idx(p) for p in ps]
        if len(set(ii))!=len(ii):raise ValueError((ps,k,us))
        self.faces.append([ii,self.mat,[uv(k,x,y) for x,y in us]])
    def band(self,a,b,i,j,k,x,X,y,Y):
        self.face([a[i],a[j],b[j],b[i]],k,[(x,y),(X,y),(X,Y),(x,Y)])
    def strip(self,a,b,k,y=1,Y=0,reps=1,skip=(),offset=0):
        n=len(a)
        for i in range(n):
            if i in skip:continue
            f=((i+offset)*reps)%n/n
            self.band(a,b,i,(i+1)%n,k,f,f+reps/n,y,Y)
    def fan(self,r,pt,k,y,Y,reps=1):
        n=len(r)
        for i in range(n):
            u=(i*reps)%n/n
            self.face([r[i],r[(i+1)%n],pt],k,[(u,y),(u+reps/n,y),(u+reps/n/2,Y)])
    def poly(self,ps,k,us):
        for t in tessellate_polygon([[Vector(p) for p in ps]]):
            self.face([ps[i] for i in t],k,[us[i] for i in t])
    def orient(self):
        edges=defaultdict(list)
        for fi,(ii,m,u) in enumerate(self.faces):
            for a,b in zip(ii,ii[1:]+ii[:1]):
                edges[min(a,b),max(a,b)].append((fi,a<b))
        bad=[(list(self.v[a]),list(self.v[b]),e) for (a,b),e in edges.items() if len(e)!=2]
        if bad:raise ValueError(('open',len(bad),bad[:10]))
        adj=defaultdict(list)
        for pair in edges.values():
            (f,a),(g,b)=pair
            adj[f].append((g,a==b));adj[g].append((f,a==b))
        flips={}
        shells=0
        for i in range(len(self.faces)):
            if i in flips:continue
            shells+=1
            flips[i]=False
            group=[i]
            for f in group:
                for g,s in adj[f]:
                    flag=s!=flips[f]
                    if g in flips:
                        assert flips[g]==flag
                    else:
                        flips[g]=flag;group.append(g)
            vol=0.
            for f in group:
                p=[self.v[j] for j in self.faces[f][0]]
                vol+=sum(p[0].dot(a.cross(b)) for a,b in zip(p[1:],p[2:]))*(-1 if flips[f] else 1)
            for f in group:
                if flips[f]!=(vol<0):
                    self.faces[f][0].reverse();self.faces[f][2].reverse()
        print('joined shells',shells,'triangles',sum(len(f[0])-2 for f in self.faces))
    def emit(self,name):
        self.orient()
        tex=bpy.data.images.load(os.path.abspath('tmp/Tidelight.jpg'))
        for m,obname in [('wax','soft'),('solid','hard'),('lit_shine','hard-light')]:
            fs=[(p,us) for p,fm,us in self.faces if m==fm]
            if not fs:continue
            used=sorted(set(i for p,_ in fs for i in p))
            ii={i:j for j,i in enumerate(used)}
            mesh=bpy.data.meshes.new('hard.001' if m=='lit_shine' and name=='post' else 'hard' if m=='lit_shine' else obname)
            mesh.from_pydata([self.v[i] for i in used],[],[[ii[i] for i in p] for p,_ in fs])
            layer=mesh.uv_layers.new()
            layer.data.foreach_set('uv',[f for p,us in fs for u in us for f in u])
            if mesh.validate():raise ValueError('bad mesh')
            mesh.update()
            obj=bpy.data.objects.new(obname,mesh)
            bpy.context.collection.objects.link(obj)
            mat=bpy.data.materials.new(m)
            mat.use_nodes=True
            mat.use_backface_culling=True
            nt=mat.node_tree
            bs=nt.nodes.get('Principled BSDF')
            im=nt.nodes.new('ShaderNodeTexImage')
            im.image=tex
            nt.links.new(im.outputs['Color'],bs.inputs['Base Color'])
            mesh.materials.append(mat)
        bpy.ops.export_scene.gltf(filepath=os.path.abspath('out/'+name+'.glb'),export_format='GLB',export_image_format='AUTO',export_vertex_color='NONE',export_normals=True,export_yup=True,export_apply=True,export_texcoords=True,export_materials='EXPORT')
def circle(n,r,z,angle=0,cx=0):
    return [(cx+r*cos(i*tau/n+angle),r*sin(i*tau/n+angle),z) for i in range(n)]

def light():
    b=Sculpture()
    b.mat='lit_shine'
    # Cut shoulders and small waist bevel catch the horizon.
    prev=None
    for z,r,v in [(-.225,.107,.81),(-.023,.270,.565),(.013,.273,.51),(.058,.259,.45),(.262,.113,.19)]:
        ring=circle(8,r,z,pi/8)
        if prev:b.strip(prev,ring,'fire',V,v,2)
        else:b.fan(ring,(0,0,-.34),'fire',v,1,2)
        prev,V=ring,v
    b.fan(prev,(0,0,.4),'fire',V,0,2)
    rings=[circle(16,r,z) for r,z in [(.29,0),(.306,.025),(.335,.021),(.345,-.006),(.323,-.029)]]
    vs=[.06,.43,.67,1,.32,.06]
    for i,a in enumerate(rings):
        b.strip(a,rings[(i+1)%5],'halo',vs[i],vs[i+1],4)
    return b

def beacon():
    b=Sculpture()
    # Octagonal timber tenon is continuous through the plinth, foot, binding, head.
    def mast(r,z):return circle(8,r,z,-pi/8)
    R=mast(.27/cos(pi/8),0)
    b.poly(R,'deep',[(.5+x*1.7,.5+y*1.7) for x,y,z in R])
    def up(r,z,k,l,h,t=1,skip=()):
        nonlocal R
        new=mast(r,z)
        b.strip(R,new,k,l,h,t,skip,offset=(4 if l==1 else 2) if k=='wood' else 0)
        R=new
    up(.276,.175,'foot',1,.13,2)
    up(.163,.237,'foot',.13,.005,2)
    up(.151,.313,'stud',1,0,2)
    up(.133,.322,'gold',.22,.02,2)
    up(.105,.888,'wood',1,.57)
    up(.14,.909,'rope',1,.85,2)
    up(.138,1.009,'rope',.85,.14,2)
    up(.107,1.03,'rope',.14,0,2)
    sc=.00051
    def gz(y):return 1.746-(y-685)*sc
    r=.103
    up(r,gz(1149),'wood',.51,.15)
    up(r,gz(770),'wood',.15,0,skip=(0,4))
    up(.14,1.718,'gold',1,.74,2)
    up(.135,1.747,'stud',1,0,2)
    up(.113,1.77,'gold',.68,.43,2)
    up(.047,1.812,'gold',.43,.1,2)
    b.fan(R,(0,0,1.83),'gold',.1,0,2)
    for sign in (-1,1):
        b.mat='solid'
        # The front and back of the carving use the same feather painting.
        # The root and the socket under the throat are shared with the mast and lantern.
        x0=r*cos(pi/8)
        def gx(i):return sign*(x0+(.457-x0)*(i-18)/(610-18))
        profile=[(18,770),(80,793),(152,767),(109,742),(133,716),(200,697),(289,714),(335,751),(378,797),(429,798),(495,764),(537,766),(567,788),(595,797),(610,831),(550,826),(514,853),(430,926),(370,945),(244,956),(162,1002),(156,1095),(91,1123),(18,1149)]
        def depth(i):
            if i in (0,len(profile)-1):return r*sin(pi/8)
            if i in (17,18):return .0215
            if i in (13,14,15):return .012
            return .026 if i in (3,4,5,12,16,21,22) else .035
        def plate(d):return [(gx(x),d*depth(i),gz(y)) for i,(x,y) in enumerate(profile)]
        a,c=plate(-1),plate(1)
        us=[((x-12)/608,(y-685)/479) for x,y in profile]
        for pp in [a,c]:
            # Triangulate in the same plane on both cheeks.
            for t in good_tris(us):
                b.face([pp[i] for i in t],'gull',[us[i] for i in t])
        for i in range(len(a)-1):
            if i==17:continue
            j=i+1
            if i in (12,13,14,15):
                b.band(a,c,i,j,'gold',.14,.65,.1,.55)
            elif i<12:
                b.face([a[i],a[j],c[j],c[i]],'gull',[(us[ii][0],us[ii][1]+h) for ii,h in [(i,.018),(j,.018),(j,.06),(i,.06)]])
            else:
                b.band(a,c,i,j,'wood',.38,.59,.4,.56)
        cx=(a[17][0]+a[18][0])/2
        sock=sorted([a[17],a[18],c[17],c[18]],key=lambda v:math.atan2(v[1],v[0]-cx))
        # Square socket into the gold cap on the bell roof.
        ang=-3*pi/4
        old=circle(8,.031,1.59,ang,cx)
        for i in range(4):
            j=(i+1)%4
            b.face([sock[i],sock[j],old[j*2],old[2*i+1],old[2*i]],'stud',[(0,0),(.33,0),(.33,1),(.17,.96),(0,1)])
        def lathe(r,z,k,v,V,reps=2,scallop=0):
            nonlocal old
            new=circle(8,r,z,ang,cx)
            if scallop:new=[(x,y,h+(-1)**i*scallop) for i,(x,y,h) in enumerate(new)]
            b.strip(old,new,k,v,V,reps)
            old=new
        lathe(.066,1.547,'roof',.03,.47)
        lathe(.126,1.521,'roof',.47,.73,scallop=.012)
        lathe(.127,1.501,'roof',.73,.90,scallop=.012)
        lathe(.078,1.50,'roof',.90,1)
        b.mat='lit_shine'
        lathe(.103,1.442,'paper',0,.21)
        lathe(.1095,1.367,'paper',.21,.49)
        lathe(.101,1.29,'paper',.49,.79)
        lathe(.067,1.24,'paper',.79,1)
        b.mat='solid'
        lathe(.084,1.227,'fin',.02,.26)
        lathe(.044,1.198,'fin',.26,.78)
        b.fan(old,(cx,0,1.182),'fin',.78,1,2)
    return b
