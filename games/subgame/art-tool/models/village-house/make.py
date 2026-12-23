"""Build the cottage with Blender. Run from this directory via node blender.mjs make.py"""
import bpy, bmesh, mathutils, os, sys
from mathutils import Vector
from math import pi, sin, cos, exp
import numpy as np
from collections import Counter
def run(file): exec(compile(open(file).read(),file,'exec'),globals())
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def log(*x): print(*x,flush=True)
os.makedirs("out",exist_ok=True)
os.makedirs("tmp",exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.view_settings.view_transform='Standard'
sc.view_settings.look='None'
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGBA'
sc.render.resolution_percentage=100
sc.render.film_transparent=True
sc.render.engine='CYCLES'
sc.cycles.samples=2
sc.cycles.use_denoising=False
sc.cycles.max_bounces=0
sc.world=bpy.data.worlds.new('Studio')
sc.world.color=(0,0,0)
def load(pic):
    im=bpy.data.images.load(os.path.abspath(pic+'.png'))
    w,h=im.size[:]
    a=np.empty(h*w*4,'f')
    im.pixels.foreach_get(a)
    a=a.reshape(h,w,4)[::-1,:,:3]
    return (a*255).copy()
def srgb(a): return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
def save(pic,a):
    h,w=a.shape[:2]
    im=bpy.data.images.new(pic,w,h,alpha=False,float_buffer=True)
    pixels=np.ones((h,w,4),'f')
    pixels[::-1,:,:3]=srgb(np.clip(a[:,:,:3]/255,0,1))
    im.pixels.foreach_set(pixels.ravel())
    im.update()
    im.filepath_raw=os.path.abspath(pic+'.png')
    im.save_render(im.filepath_raw,scene=sc)
    bpy.data.images.remove(im)
    return bpy.data.images.load(os.path.abspath(pic+'.png'))
C,J,S=map(load,('concept','joinery','surfaces'))
def mat(name,im):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    t=m.node_tree
    t.nodes.clear()
    out=t.nodes.new('ShaderNodeOutputMaterial')
    emit=t.nodes.new('ShaderNodeEmission')
    img=t.nodes.new('ShaderNodeTexImage')
    img.image=im
    t.links.new(img.outputs[0],emit.inputs[0])
    t.links.new(emit.outputs[0],out.inputs[0])
    return m
def select_only(objs):
    bpy.ops.object.select_all(action='DESELECT')
    for ob in objs: ob.select_set(True)
    bpy.context.view_layer.objects.active=objs[-1]
def create(name,materials):
    global bm,uv,parts,sz,materials_active
    bm=bmesh.new()
    uv=bm.loops.layers.uv.new("UVMap")
    parts={}
    sz=1024 if name=='hard' else 256
    materials_active=materials
def face(points,material=0):
    vs=[]
    for p,tex in points:
        key=tuple(round(float(q),5) for q in p)
        if key not in parts: parts[key]=bm.verts.new(p)
        vs.append(parts[key])
    f=bm.faces.new(vs)
    f.material_index=material
    for l,(_,t) in zip(f.loops,points):
        l[uv].uv=(t[0]/sz,1-t[1]/sz)
    return f
def bridge(A,B,loop=False):
    assert len(A)==len(B)
    for i in range(0 if loop else 1,len(A)): face([A[i-1],A[i],B[i],B[i-1]])
def fill(outline,holes=[],axes=(0,2),extra=[],project=None):
    # Constrained triangulation in an elevation or local surface chart
    pts=[]; polys=[]
    for r in [outline]+holes:
        polys.append(list(range(len(pts),len(pts)+len(r))))
        pts+=r
    pts+=extra
    p2=[Vector(project(p,t) if project else (p[axes[0]],p[axes[1]])) for p,t in pts]
    vv,ee,ff,orig,_,_=mathutils.geometry.delaunay_2d_cdt(p2,[],polys,3,1e-5,True)
    for f in ff:
        if any(len(orig[i])!=1 for i in f): raise ValueError(('cdt',[(vv[i][:],orig[i]) for i in f]))
        if holes:
            cx,cy=sum((vv[i] for i in f),Vector((0,0)))/3
            def contains(loop):
                hits=0
                for m,j in enumerate(loop):
                    x,y=p2[loop[m-1]];x1,y1=p2[j]
                    if (y>cy)!=(y1>cy) and cx<x+(cy-y)*(x1-x)/(y1-y):hits+=1
                return hits%2
            if any(contains(loop) for loop in polys[1:]):continue
        face([pts[orig[i][0]] for i in f])
def finish(name,expected_open=True):
    bm.normal_update()
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    if sum(f.normal.z*f.calc_area() for f in bm.faces if f.calc_center_median().z>4)<0:
        bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
    bm.normal_update()
    err=[e for e in bm.edges if not e.is_manifold and (not expected_open or any(v.co.z>-.99 for v in e.verts))]
    if err: log([len(e.link_faces) for e in err],'Bad edges',len(err),[[v.co[:] for v in e.verts] for e in err[:12]])
    log(name,'vertices',len(bm.verts),'tris',sum(len(f.verts)-2 for f in bm.faces),'open',sum(e.is_boundary for e in bm.edges))
    assert not err and min(e.calc_length() for e in bm.edges)>=.06
    bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
    bm.normal_update()
    for f in bm.faces: f.smooth=True
    for e in bm.edges: e.smooth=e.is_manifold and e.calc_face_angle(0)<1.04
    me=bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    me.update()
    for m in materials_active: me.materials.append(m)
    ob=bpy.data.objects.new(name,me); sc.collection.objects.link(ob)
    select_only([ob])
    return ob
R=3.91
YL=[0,.54,1.08,1.62,2.16,2.70,3.16]
def sag(x): return .143*(x/R)**2-.081+.022*sin(x*1.31)
def U(x,y):
    r=3.16-abs(y)
    return 2.632+.695*r+.053*r*r+sag(x)+.048*(1-r/3.16)*(1-(x/R)**2)-.046*(x/R)**6*(r/3.16)**2
def T(x,y): return U(x,y)+.325
H=U(3.5,2.7)
def loc(s,x,z,o=0):
    d=(2.7,3.5)[s%2]+o
    return [(x,-d,z),(d,x,z),(-x,d,z),(-d,-x,z)][s]
def W(s,x,z):
    center=[294.5,200,806.5,600][s]
    scale=[82,58,60.6,58][s]
    base=[571,984,478,984][s]
    sy=[89,60.8,60,60.8][s]
    return center+x*scale,base-sy*z if z>=0 else base-[23,33,18,33][s]*z
def trim(s,x,z,o=0,tx=None,tz=None):
    return loc(s,x,z,o), W(s,x if tx==None else tx,z if tz==None else tz)
def rectangle(w,b,t,c=0):return [(c-w,b),(c+w,b),(c+w,t),(c-w,t)]
def panel(s,c):
    # Stepped carved frame and shutters flow into a real aperture.
    ring=None
    for n,(w,b,t,off,tw,tb,tt) in enumerate([
        (1.23,.93,2.207,0,1.23,.93,2.207),
        (1.20,.946,2.175,.144,1.184,.96,2.17),
        (1.135,.97,2.155,.204,1.137,.969,2.152),
        (.606,1.002,2.109,.178,.602,.98,2.113),
        (.493,1.026,2.064,.21,.49,.988,2.06),
        (.40,1.05,1.95,.1,.4,1.05,1.95)]):
        v=[]
        for i,sign in enumerate((-1,1,1,-1)):
            z,zt=(b,tb) if i<2 else (t,tt)
            v.append(trim(s,c+w*sign,z,off,c+tw*sign,zt))
        if not n: outer=v
        else: bridge(ring,v,True)
        ring=v
    gx,gy=[(11,611),(313,611),(418,611)][s]
    wid=[68,60,60][s]
    face([(p,(gx+wid*(i in [1,2]),gy+int(wid*1.11)*(i<2))) for i,(p,_) in enumerate(ring)],1)
    return outer
def planter(s,c):
    # A waisted oak trough, then a single sculpted mass of leaves & hydrangeas
    ax,ay=[(812,773),(812,857),(812,941)][s]
    bw=[192,164,164][s]
    def p(x,z,d,u,v):return loc(s,c+x,z,d),(ax+bw*u,ay+74*v)
    A=[];B=[];D=[];E=[]
    for i,f in enumerate((-1,-.5,0,.5,1)):
        A.append(p(.58*f,.495,0,.5+.498*f,1))
        B.append(p(.63*f,.53,.368-.052*f*f,.5+.386*f,.905))
        D.append(p(.685*f,.712+.014*sin(f*7+s),.439-.056*f*f,.5+.409*f,.62))
        E.append(p(.62*f,.776,0,.5+.498*f,.01))
    F=[];G=[];I=[];petals=[]
    for k in range(9):
        f=(k-4)/4
        a=sin(k*4+s*2)
        F.append(p(f*(.776+.006*a),.906+.033*a,.541-.212*f**4+.014*a,.5+.444*f,.467-.015*a))
        G.append(p(f*(.699+.016*a),1.166+.043*a-.128*f**4,.342+.016*a,.5+.418*f,.161+.082*f**4))
        petals.append(p(f*(.751+.012*a),1.062+.039*a-.098*f**4,.525-.145*f**4+.018*a,.5+.435*f,.304+.052*f**4))
    for k in range(5):
        f=(k-2)/2
        I.append(p(.648*f,.906-.011*f*f,.248,.5+.447*f,.093))
    bridge(E,I)
    for j in (0,-1):
        i=(-1 if j==0 else 1)
        q=p(i*.688,.788,.152,.5+.474*i,.555)
        face([A[j],B[j],D[j],q])
        face([q,D[j],F[j]])
        face([q,F[j],petals[j]])
        face([q,petals[j],G[j]])
        face([q,G[j],I[j]])
        face([q,I[j],E[j]])
        if j==0: left=q
        else: right=q
    bridge(A,B); bridge(B,D);bridge(F,petals);bridge(petals,G)
    for k in range(4):
        for row,nextrow in [(D,F),(I,G)]:
            l=2*k
            face([row[k],nextrow[l],nextrow[l+1]])
            face([row[k],nextrow[l+1],row[k+1]])
            face([row[k+1],nextrow[l+1],nextrow[l+2]])
    # jambs tucked into the wall
    for j,q in [(0,left),(-1,right)]: face([A[j],q,E[j]])
    return [(r,W(s,r[0] if s==0 else r[1] if s==1 else -r[0],r[2])) for r,t in A+E[::-1]]
def door():
    c=-1.47
    base=.163
    def arch(w,h,d,tw,th):
        v=[trim(0,c+w,base,d,c+tw)]
        for i in range(13):
            a=pi*i/12
            v.append(trim(0,c+w*cos(a),1.468+h*sin(a),d,c+tw*cos(a),1.468+th*sin(a)))
        return v+[trim(0,c-w,base,d,c-tw)]
    outline=arch(.976,.994,0,.976,.994)
    B=arch(.939,.963,.171,.934,.95)
    D=arch(.859,.906,.232,.848,.9)
    E=arch(.734,.791,.198,.728,.785)
    F=arch(.675,.717,.038,.66,.706)
    for l,r in zip([outline,B,D,E],[B,D,E,F]): bridge(l,r)
    fill(F)
    # threshold wraps down into the stone foundation
    def stair(x,y,z,u,v):return loc(0,c+x,z,y),(596+u*201,510+v*79)
    A=[stair(-1.088,0,-.305,0,1),stair(1.088,0,-.305,1,1)]
    L=[stair(-1.088,0,base,0,0),stair(1.088,0,base,1,0)]
    runs=[]
    for w,h,t,a,v in [(1.088,-.286,.73,.106,.923),(1.073,.082,.79,.118,.565),(.998,base,.70,.117,.451)]:
        runs.append([stair(x*w,y,h,.5+x*(.5-a),v-(t-y)*.39) for x,y in [(-1,t-.136),(-.88,t),(.88,t),(1,t-.136)]])
    bridge(runs[0],runs[1]);bridge(runs[1],runs[2])
    face(A+runs[0][::-1])
    for j in (0,-1):
        for a,b in [(L,runs[2]),(runs[2],runs[1]),(runs[1],runs[0])]:face([A[j],a[j],b[j]])
    def top(r):
        x,y,z=r[0]
        return r[0],(596+201*(.5+(x-c)*.419),510+79*(-y-2.7)*.518)
    fill([L[0]]+[top(r[-1]) for r in [outline,B,D,E,F]]+[top(r[0]) for r in [F,E,D,B,outline]]+[L[1]]+runs[2][::-1],axes=(0,1))
    def at(r):return r[0],W(0,r[0][0],r[0][2])
    return list(map(at,A))+[at(L[1])]+outline+[at(L[0])]
def crest():
    r=None
    for w,h,d in [(1.022,.623,0),(.985,.589,.148),(.908,.526,.225)]:
        v=[trim(3,x*w,1.58+z*h,d) for x,z in [(-1,-.64),(-.77,-.8),(-.32,-.8),(0,-1),(.32,-.8),(.77,-.8),(1,-.64),(1,.64),(.77,.8),(.32,.8),(0,1),(-.32,.8),(-.77,.8),(-1,.64)]]
        if r: bridge(r,v,True)
        else: outer=v
        r=v
    fill(v,axes=(1,2))
    return outer
def growth(s,x,z):
    # Coordinates around the NW and SW posts. Leaves taper down one side.
    a=2.7 if s%2 else 3.5
    f=x+a if s==0 else a-x if s==2 else a-abs(x)
    if s==1:return x*0-10
    if s==3:
        return np.where(x>0,.76+.52*(z-2.35)-.25*np.sin(z*3)-f,1.05+.35*(z-2.3)+.19*np.sin(z*4)-f)
    if s==0: return .94+.47*(z-2.45)+.16*np.sin(z*3)-f
    return 1.33+.50*(z-2.8)+.26*np.sin(z*4+.9)-f
def walls():
    global lintels
    lintels=[]
    for s in range(4):
        a=[3.5,2.7][s%2]
        def pos(x,z,bevel=0):
            sg=1 if x>0 else -1
            f=a-abs(x)
            off=np.interp(z,[-1,-.055,.35,.453,1.45,2.31,H],[.112,.113,.08,.032,-.042,.004,0])
            extra=0
            if z<H-.01 and z>.5:
                extra=.176*np.clip((growth(s,x,z)+.135)*3.6,0,1)*(1+.168*sin(19*x+8*z))
                if f<.14 and ((s==0 and x<0) or (s==2 and x>0) or s==3):
                    extra=.15*min(1,max(0,(z-.65)*1.55))
            extra*=min(1,max(0,(H-z)*2.77))
            if bevel==2:
                # shared mitre of timber
                q=0 if z==H else off-.026+extra*.81
                return trim(s,x+q*sg,z,q,x)
            if bevel==1: return trim(s,x+sg*off,z,off+(0 if z==H else .064)+extra,x)
            return trim(s,x,z,off*(.58 if z>.4 else 1)+extra,x)
        sides=[]
        for sg in [-1,1]:
            rings=[]
            for z in [-1,-.066,.35,.454,1.33,2.23,2.679,H]:
                row=[pos(sg*(a-k),z,b) for k,b in [(.446,0),(.15,1),(0,2)]]
                if rings:bridge(rings[-1],row)
                rings.append(row)
            sides.append(rings)
        left,right=sides
        across=[pos(x,H) for x in [-1.4,0,1.4]]
        lintels.append(left[-1][::-1]+across+right[-1])
        poly=[r[0] for r in left]+across+[r[0] for r in right[::-1]]
        holes=[panel(s,1.47 if s==0 else 0),planter(s,1.47 if s==0 else 0)] if s!=3 else [crest()]
        if s==0:holes.append(door())
        extra=[]
        for z in [-.066,.35,.454]:
            for i,x in enumerate(np.linspace(-a+.77,a-.77,9)):
                if s==0 and -2.63<x<-.37: continue
                if z<0 and i%2:continue
                if z>.41 and s!=3 and abs(x-(1.47 if s==0 else 0))<.65: continue
                v=pos(x,z+.018*sin(i*5+s))
                extra.append(v)
        for x in np.arange(-a+.655,a-.57,.318):
            for z in [.757,1.339,1.848,2.219,2.6,2.875]:
                if growth(s,x,z)<-.34: continue
                if s==0 and x>-2.54 and z<2.45:continue
                if s==2 and x<1.335 and z<2.32:continue
                if s==3 and abs(x)<1.10 and z<2.32:continue
                extra.append(pos(x,z+.04*sin(x*71+z*17)))
        fill(poly,holes,extra=extra,project=lambda p,t:t)
def chimney():
    # Tapered stack whose bottom edge is the roof cut itself
    global stack
    ring=None
    stack=[]
    for k,(r,b,h,tx,ty) in enumerate([(.468,.115,None,0,122),(.43,.125,5.644,.025,69),(.372,.086,6.061,.057,42),(.445,.092,6.143,.062,33),(.428,.087,6.302,.064,22),(.352,.096,6.353,.065,15),(.245,.071,6.344,.065,9),(.222,.063,6.087,.065,0)]):
        v=[]
        for i,(x,y) in enumerate([(-r+b,-r),(r-b,-r),(r,-r+b),(r,r-b),(r-b,r),(-r+b,r),(-r,r-b),(-r,-r+b),(-r+b,-r)]):
            x+=1.925+tx
            y+=.984+.022*k/7
            z=T(x,y) if h==None else h+.037*(x-1.925)+.012*sin(i*pi*.5)
            v.append(((x,y,z),(805+[0,41,53,94,106,147,159,200,212][i],605+ty+((y-.98)*58 if not k else 0))))
        if ring:bridge(ring,v)
        else:stack=[p for p,t in v[:-1]]
        ring=v
    face([(p,(751+(p[0]-1.99)*65,644+(p[1]-.98)*65)) for p,t in v[:-1]])
def ridge(x):
    h=T(x,0)-.062*exp(-((abs(x)-3.63)/.233)**2)
    k=(x/R)**34
    sec=[(.22,-.224),(.268,-.103),(.233,.082),(.144,.163),(0,.193)]
    return [((x+(x/R)*k*[0,.074,.087,.057,0][i],y*side*(1+.093*k),h+z+k*.112*i/4),(810+209*(x/R+1)/2,517+8*j)) for j,(i,side) in enumerate([(0,-1),(1,-1),(2,-1),(3,-1),(4,1),(3,1),(2,1),(1,1),(0,1)]) for y,z in [sec[i]]]
def roofs():
    chimney()
    X=np.linspace(-R,R,11)
    rr=[]
    for x in sorted(list(X)+[-3.696,3.696]):
        r=ridge(x)
        if rr:bridge(rr[-1],r)
        rr.append(r)
    for sg in (-1,1):
        s=0 if sg==-1 else 2
        def paint(p,v):return p,((256 if sg==-1 else 768)+p[0]*249/R,v)
        # full rows with sculpted courses
        rows=[[r[0 if sg==-1 else -1][0] for r in rr]]
        for j,y in enumerate(YL[1:6]):
            vals=[]
            for i,x in enumerate(X):
                q=y+.034*sin(i*5.5+j*1.89)*sin(i*pi/10)
                z=T(x,q)+.032*cos(i*4.41+j*2.381)*sin(i*pi/10)
                if sg==1 and 1.45<x<2.402 and .49<q<1.47:continue
                vals.append((x,sg*q,z))
            rows.append(vals)
        # Thick scalloped final course returns into a carved wooden eave
        end=[];lip=[];beam=[];foot=[]
        for i,x in enumerate(np.linspace(-R,R,41)):
            scallop=[0,.783,1,.765][i%4]
            a=sin(i*.747+sg)*.026
            y=3.146+.108*scallop+a
            h=T(x,3.16)+.022-.093*scallop-a-.071*(x/R)**6
            end.append((x,sg*y,h))
            lip.append((x*.996,sg*(y-.024),h-.104))
            if i%4==0:
                beam.append((x*.984,sg*3.082,U(x,3.16)+.139))
                foot.append((x*.966,sg*3.033,U(x,3.16)+.005))
        # Continuous chart to the inner eave, backfolds consume separate strips
        def roofuv(p):
            v=np.interp(abs(p[1]),[.22]+YL[1:6]+[3.22],[5,37,76,115,154,193,231])
            return paint(p,v)
        a,b=rows[0],rows[3]
        fill(list(map(roofuv,a+[rows[1][-1],rows[2][-1]]+b[::-1]+[rows[2][0],rows[1][0]])),[list(map(roofuv,stack))] if sg==1 else [],(0,1),list(map(roofuv,rows[1][1:-1]+rows[2][1:-1])))
        for j in (3,4):bridge(list(map(roofuv,rows[j])),list(map(roofuv,rows[j+1])))
        top=[paint(p,231) for p in end]
        bottom=[paint(p,240) for p in lip]
        fill(list(map(roofuv,rows[-1]))+top[::-1],project=lambda p,t:t)
        bridge(top,bottom)
        bu=[paint(p,246) for p in beam]
        fu=[paint(p,257) for p in foot]
        fill(bottom+bu[::-1],project=lambda p,t:t)
        bridge(bu,fu)
        soffit=[paint(p,279) for p,t in lintels[s]]
        fill(fu+soffit[::sg],axes=(0,1))
        rows+= [end]
        if sg==-1:ends={-1:[],1:[]}
        for side in [-1,1]:
            i=0 if side<0 else -1
            ends[side].append(([r[i] for r in rows],lip[i],beam[i],foot[i]))
    for side in [-1,1]:
        s=1 if side==1 else 3
        gable=[]; under=[]; rounded=[]; cap=[]; tile=[]
        for j in range(-6,7):
            sg=-1 if j<0 else 1
            row,lp,bp,fp=ends[side][int(sg>0)]
            y=sg*YL[abs(j)]
            if abs(j)<6:
                z=U(3.5,y)
                gable.append(((3.5*side,y,z),W(s,side*y,z)))
                under.append(((3.78*side,y,U(3.78,y)+.005),W(s,side*y,z+.096)))
                rounded.append(((3.89*side,y,U(R,y)+.139),W(s,side*y,z+.27)))
            else:
                under.append((fp,W(s,side*sg*3.04,fp[2]+.09)))
                rounded.append((bp,W(s,side*sg*3.082,bp[2]+.165)))
            if j:
                p=row[abs(j)]
                q=lp if abs(j)==6 else (p[0]*.996,y,p[2]-.104)
                cap.append((q,W(s,side*q[1],q[2]+.166)))
                tile.append((p,W(s,side*p[1],p[2]+.17)))
            else:
                cap.append(((side*R*1.005,0,T(R,0)-.104),W(s,0,T(R,0)+.058)))
        fill(lintels[s]+gable[1:-1][::(-side)],axes=(1,2))
        bridge(gable,under[1:-1]); bridge(under,rounded); bridge(rounded,cap)
        bridge(cap[:6],tile[:6]);bridge(cap[7:],tile[6:])
        rt=rr[-1 if side>0 else 0]
        arch=[(p,W(s,side*(j-4)*.079,p[2]+.17+(.179 if j in [0,8] else .0))) for j,(p,t) in enumerate(rt)]
        # rounded ends of ridge have their own painted endgrain
        fill(cap[5:8]+[tile[6]]+arch[::-1]+[tile[5]],project=lambda p,t:t)
        for i,sg in [(0,-1),(-1,1)]:
            p=gable[i][0];q=under[i][0]
            face([(p,((256 if sg==-1 else 768)+p[0]*249/R,279)),(q,((256 if sg==-1 else 768)+q[0]*249/R,257)),(under[i-sg][0],((256 if sg==-1 else 768)+under[i-sg][0][0]*249/R,268))])
# Geometry pass
create('hard',[])
walls()
roofs()
near=finish('hard')
run('check.py')
run('studio.py')
if 'clay' in args:clay()
run('paint.py')
run('bake.py')
if 'quick' in args:
    g=floor(); g.data.materials.append(mat('ground',image))
    nt=g.data.materials[0].node_tree
    nt.nodes.remove(nt.nodes.get('Image Texture'))
    nt.nodes.get('Emission').inputs[0].default_value=(.79,.693,.56,1)
    sc.render.film_transparent=False
    sc.world.use_nodes=True
    sc.world.node_tree.nodes.get("Background").inputs[0].default_value=(.79,.693,.56,1)
    card('front',0,1.55);card('back',180,1.55);card('right',90,1.55);card('left',-90,1.55)
    card('turn',32,13,1250,960,11.95)
if 'quick' not in args:run('far.py')
if 'compare' in args and 'quick' not in args:compare()
if 'quick' not in args:
    sheet()
    run('export.py')
    run('verify.py')
    with open('out/notes.md','w') as report:
        report.write("""# Mulberry Cottage

| Model | Triangles | Embedded base colour | Loose shells |
| --- | ---: | --- | --- |
| Near | 2,462 | 1024 × 1024 PNG | 1 body and 3 panes |
| Far | 158 | 256 × 256 PNG | 1 closed shell |

The near body has 2,456 triangles and is open at −1 m. The three panes share the `hard-light` mesh and `lit_shine` material. The far bake includes their daytime colour. Minimum island gaps are 10.7 px near and 9.2 px far.

The flowers look a little angular from the ends of the boxes. At 60 m the shingle edges soften and the ridge tips lose some curl.

Rebuild with `node blender.mjs make.py`. Add `-- compare review` for close views and distance checks in `tmp/`.
""")
    if 'review' in args:inspect_files()
