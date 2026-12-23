"""Rebuild the singer from the two painted studies.  node blender.mjs make.py"""
import bpy, bmesh, sys, os, math, json, struct
from math import sin,cos,pi,exp,sqrt
from mathutils import Vector,Matrix,Quaternion
import numpy as np
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
for folder in ('out','tmp'):
    (root/folder).mkdir(exist_ok=True)
sys.path.insert(0,str(root))
sys.dont_write_bytecode=True
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=30
scene.view_settings.view_transform='Standard'
scene.view_settings.look='None'
S=1.72/1008
tau=pi*2
# Sculpture coordinates in the full-height study. Heights run down from the crown.
def loc(x,y,h):return (x*S,y*S,(1008-h)*S)
def tab(t,vals):
    return float(np.interp(t,[a for a,b in vals],[b for a,b in vals]))
def lerp(x,y,u):return x*(1-u)+y*u
def g(a,b):return exp(-(a/b)**2)
V=[]; F=[]; islands=[]; uvs=[]; tags=[]
def vert(x,y,h,part='dress'):
    V.append((x,y,h));tags.append(part);return len(V)-1
# Pixel centres on a 1k sheet; all borders have room for filtered colour bleed.
boxes={'skirt':(6,6,1018,412),'head':(6,426,494,718),'torso':(508,426,1018,547),
    'stole':(508,561,1018,718),'skin':(382,732,793,908),'neck':(807,732,1018,840),
    'hem':(382,922,793,1018)}
for s,x in [(-1,6),(1,194)]:
    boxes['arm'+str(s)]=(x,732,x+174,1018)
    x=807 if s<0 else 920
    boxes['thumb'+str(s)]=(x,854,x+98,1018)
def face(area,pts):
    f,u=zip(*[(p[0],(p[1],p[2])) for p in pts])
    F.append(f);uvs.append(u);islands.append(area)
def ring(ids,v):
    return [(idx,i/len(ids),v if np.isscalar(v) else v[i]) for i,idx in enumerate(ids)]
def close(r):return r+[(r[0][0],1,r[0][2])]
def strip(area,r,q,loop=True,skip=()):
    if loop:r,q=close(r),close(q)
    i=j=0
    while i<len(r)-1 or j<len(q)-1:
        a=r[i+1][1] if i+1<len(r) else 2
        b=q[j+1][1] if j+1<len(q) else 2
        if abs(a-b)<1e-6:
            poly=[r[i],q[j],q[j+1],r[i+1]]
        elif a<b:poly=[r[i],q[j],r[i+1]]
        else:poly=[r[i],q[j],q[j+1]]
        if i not in skip:face(area,poly)
        if a<=b+1e-6:i+=1
        if b<=a+1e-6:j+=1
def loft(area,rs):
    for a,b in zip(rs,rs[1:]):strip(area,a,b)
def lid(area,r,p,v):
    for i,(a,b) in enumerate(zip(r,close(r)[1:])):
        face(area,[a,b,(p,(i+.5)/len(r),v)])
def full(n):return [-pi+i*tau/n for i in range(n)]
def ids(r):return [p[0] for p in r]
def shape(t,k=1):
    a,b=sin(t),-cos(t)
    return math.copysign(abs(a)**k,a), math.copysign(abs(b)**k,b)

# Bell skirt. The flutes open up from the hip, with an extra pair of
# diagonal gathers trailing away from the posy at the waist.
sk=[]
for h,n,rx,ry,cy,amp in [
 (329,24,53,47,1,0),(352,24,66,54,2,1.5),(393,32,82,65,4,2),
 (447,32,89,72,6,3),(530,40,94,76,6,5.3),(645,48,107,84,8,8.5),
 (781,56,126,101,12,12),(895,56,150,123,16,15),
 (959,56,176,148,17,17),(993,56,197,171,19,18),(1005,56,198,172,19,18)]:
    vs=[]
    k=(h-329)/676
    for t in full(n):
        a=t+.068*sin(3*t+2.8*k)+.047*sin(t-.7)-.20*(1-k)**1.7*cos(t+.3)
        u,v=shape(a,.98)
        phase=t*14+.33*sin(t*3)+.3*sin(5*t-k*4)
        fold=(.85*cos(phase)+.26*sin(phase*.5+pi*.5)+.22*sin(5*t+k*3)+.12*sin(3*t-k))
        amount=fold*amp
        diag=(h-325)-(1.15*(52-rx*u))
        gather= (g(diag,12)*3.8-g(diag+12,8)*3+g(diag-39,16)*3.5-3.5*g(diag-22,11))*max(0,-v)**.46
        dy=(amount+gather)*v
        H=h+max(0,1-abs(h-991)/150)*(-3.8*fold+1.8*sin(5*t)) if h<1000 else 1004-3.2*fold+1.1*sin(6*t)
        vs.append(vert((rx+amount)*u+1.8*k*sin(2*pi*k),cy+ry*v+dy,min(1008,H)))
    sk.append(ring(vs,k))
loft('skirt',sk)
# Turned under, recessed hem, with no body or leg mesh hidden inside.
def hemuv(p):
    x,y,h=V[p]
    return p,.5+x/458,.5+(y-18)/396
edge=ids(sk[-1]); c=vert(0,19,977)
for a,b in zip(edge,edge[1:]+edge[:1]):face('hem',[hemuv(a),hemuv(b),hemuv(c)])

# Underlying bodice ends exactly at the lower lip of the stole.
bod=[]
for h,rx,front,back,w in [(254,68,90,49,0),(276,65,85,48,.34),(300,56,63,46,.62),(318,52,52,45,.82)]:
    vs=[]
    for t in full(24):
        u,v=shape(t,.91)
        y=v*(front if v<0 else back)
        if v<0:y+=v*max(0,1-w*1.8)*(7*g(abs(u)-.51,.3)-3.5*g(u,.2))
        ht=tab(abs(t)/pi*12,[(0,247),(2,239),(4,262),(6,260),(8,270),(10,302),(12,311)])
        ht+=6*sin(t*2)
        if t>0:ht-=12*g(t-.75,.6)
        if w==0:H=ht
        else:H=lerp(ht,329,w)
        vs.append(vert(u*rx,y,H,'bodice'))
    bod.append(ring(vs,w))
bod.append(ring(ids(sk[0]),1))
loft('torso',bod)

# Continuous fan of silk. The folds converge on the brooch at her left.
# Front, side and back spans of each loop have independently drawn profiles.
st=[]
for i,(rx,fr,ba,of,ob,vv) in enumerate([
 (84,76,52,0,0,0),(91,81,58,5,6,.075),(102,89,65,20,25,.25),
 (105,92,64,26,32,.34),(111,96,75,37,54,.52),
 (108,95,70,44,66,.63),(111,97,71,59,86,.82),
 (109,96,67,70,96,.94),(104,93,59,74,98,1)]):
    vs=[]
    for t in full(32):
        u,v=shape(t,.83)
        f=max(0,-v); back=max(0,v)
        x=rx*u
        # asymmetric lower edge and rolled over shoulders
        a=abs(t)*16/pi
        ht=tab(a,[(0,201),(2,196),(4,184),(6,169),(8,164),(10,171),(12,192),(14,211),(16,223)])
        hb=tab(a,[(0,242),(2,234),(4,238),(5,255),(6,262),(8,277),(10,282),(11,289),(12,294),(14,308),(16,321)])
        d=sin(t)*max(0,cos(t))**.55
        ht+=10*d
        hb-=23*d
        if t>0:
            pull=g(t-.625,.41)
            ht=lerp(ht,193,pull*.84);hb=lerp(hb,228,pull*.91)
        mix=lerp(of/74,ob/98,max(back,0))
        H=lerp(ht,hb,mix)
        H+=sin(mix*pi)*(5*sin(3*t+.4)+2*sin(6*t+mix))*min(1,(hb-ht)/50)
        y=fr*v if v<0 else ba*v
        y-=f*max(0,sin(t*2))*g(t-.7,.65)*(6-4*mix)
        y-=3*f*g(abs(u)-.42,.25)
        y-=3*f*g(t-.48,.2)*g(mix-.65,.29)
        vs.append(vert(x,y,H,'stole'))
    st.append(ring(vs,vv))
loft('stole',st)
# two open armholes between the bust and the lower roll
aa=ring(ids(st[-1]),0)
bb=ring(ids(bod[0]),.14)
for i,j,p,q in [(0,5,0,4),(11,21,8,16),(27,32,20,24)]:
    a=close(aa)[i:j+1];b=close(bb)[p:q+1]
    a=[(k,lerp(p/24,q/24,l/(j-i)),0) for l,(k,u,v) in enumerate(a)]
    b=[(k,u,0) for k,u,v in b]
    # assign the narrow underside its own strip above the bodice
    a=[(k,u,-.09) for k,u,v in a]
    strip('torso',a,b,False)

# Exposed shoulders, clavicles, neck
ch=[]
for h,n,rx,fr,ba,cy,vv in [(142,16,25,26,25,-5,0),(151,16,30,30,28,-4,.18),(158,24,49,39,36,-2,.39),(166,32,75,63,44,0,.69)]:
    vs=[]
    for t in full(n):
        u,v=shape(t,.93)
        drop=(abs(v)**2 * (30 if v>0 else 19))*vv**2
        vs.append(vert(rx*u,cy+(fr if v<0 else ba)*v,h+drop,'chest'))
    ch.append(ring(vs,vv))
ch.append(ring(ids(st[0]),1));loft('skin',ch)
print('clothes',len(V))
# Head. A continuous section drawing from nasal ridge, orbital, cheek and
# temporal planes to rolled waves and the asymmetric knot at the nape.
Hscale=.253
def hp(x,y,h):return vert(x*Hscale,(y-835)*Hscale,(h-126)*Hscale,'head')
head=[]
def hring(h,coords,vs=None):
    head.append(ring([hp(*p) for p in coords],(h-126)/538 if vs is None else vs))
def pairring(h,fn):
    a=fn(-1);b=fn(1)
    return [(x,y,h+dh) for x,y,dh in a[::-1]+b[1:-1]]
crown=hp(-24,764,126)
for h,n,x0,y0,rx,ry in [(144,12,-22,765,91,90),(176,18,-22,762,138,153),(217,22,-21,752,173,201)]:
    hring(h,[(x0+rx*sin(t),y0-ry*cos(t)+sin(2*t)*9,h-10*sin(2*t)) for t in full(n)])
# Widths of each side of the coiffure, with a wave breaking over one brow
left=[(230,185),(260,212),(295,240),(335,259),(361,254),(382,243),(399,239),(420,237),(440,251),(465,242),(489,226),(520,213),(558,184),(590,147),(620,110)]
right=[(230,161),(260,170),(295,174),(335,204),(361,212),(382,211),(399,207),(420,195),(440,197),(465,191),(489,177),(520,173),(558,148),(590,131),(620,108)]
# height, half face width, bridge, nose depth, nose half width, orbit,
# cheek, temple, side roll, bun width, bun depth
sections=[
 (254,127,550,0,10,556,561,602,698,132,965),
 (294,135,561,0,10,566,577,621,708,135,978),
 (337,137,564,0,10,569,580,630,715,142,993),
 (369,139,571,6,12,579,591,644,734,151,1011),
 (393,140,580,12,16,595,600,664,765,156,1030),
 (416,140,570,21,20,589,594,652,784,160,1045),
 (442,142,554,39,24,583,587,648,799,160,1053),
 (465,139,529,51,27,582,593,656,806,156,1056),
 (481,134,537,42,32,583,605,670,809,147,1051),
 (498,128,561,12,30,589,616,683,815,139,1040),
 (523,122,553,15,22,590,631,695,827,131,1035),
 (543,117,564,10,22,594,641,703,837,123,1021),
 (565,111,569,4,22,602,655,720,847,116,1010),
 (591,94,567,1,20,604,660,732,860,105,988),
 (610,73,576,0,20,611,669,745,865,85,959)]
def section(s):
    side=sd
    R=tab(h,left if s<0 else right)
    wave=(g(h-318,69) if s<0 else g(h-318,47)*.22)
    # part at the hairline, undercut at the ear
    lift=(g(h-256,28)+g(h-305,48)*.32) if s>0 else (g(h-261,36)+g(h-305,55)*.63)
    pts=[(0,nose,0)]
    if h>=337 and h<=565:
        pts.extend([(15,nose+dp*.38+1,1),(32,nose+dp*.84+3,4*g(h-470,15))])
    else:pts.append((.20*r,nose+dp+2,0))
    pts.extend([(.455*r,eye-9*lift,2*sin(h*.02)),(.69*r,cheek-27*wave,-4*wave),(.89*r,lerp(cheek,temple,.47)-53*wave,-8*wave)])
    pts.append((r,temple-49*wave,-9*wave))
    if h<590:
        side+=69*g(h-466,91)
        R=lerp(R,r+24,.49*g(h-457,85))
        pts.extend([(r+.17*(R-r),lerp(temple,side,.37)-43*wave,0),
            (r+.46*(R-r),lerp(temple,side,.64)-46*wave,-12*wave)])
    pts.append((R,side-32*wave,0))
    pts.append((R*.93,lerp(side,end,.36),4))
    if h>330:pts.append((.47*R+.34*bun,lerp(side,end,.64),-1))
    pts.extend([(.81*bun,lerp(side,end,.84),1),(.46*bun,lerp(side,end,.96),4),(0,end,6)])
    return [(s*x,y,z) for x,y,z in pts]
for h,r,nose,dp,nw,eye,cheek,temple,sd,bun,end in sections:
    hring(h,pairring(h,section))
hring(629,pairring(629,lambda s:[(0,620,0),(s*32,627,-1),(s*60,659,-5),(s*87,725,-19),(s*100,793,-20),(s*92,859,-13),(s*62,912,-6),(s*34,944,0),(0,950,0)]))
# Underside of jaw and bun blended back into a shorter neck loop.
topneck=[vert(21.3*sin(t),-11-22*cos(t),128+3*cos(t)**2,'neck') for t in full(16)]
head.append(ring(topneck,1))
loft('head',head);lid('head',head[0],crown,0)
neck=[ring(topneck,0)]
for hh,cy,rx in [(133,-9,22.4),(138,-7,23.8)]:
    neck.append(ring([vert(rx*sin(t),cy-24*cos(t),hh+1.5*cos(t)**2*(hh<136),'neck') for t in full(16)],.39 if hh==133 else .71))
neck.append(ring(ids(ch[0]),1));loft('neck',neck)
print('through neck',len(V))
# Relaxed arms, softly flexed elbows. The hand flattens in the palm, a separate
# thumb grows out of a six-edge opening. Finger joints are painted on the fan.
arms={}
for s in [-1,1]:
    def sideidx(a,k):return k if s>0 else (-k)%len(a)
    path=[bb[sideidx(bb,i)][0] for i in [18,17,16]]+[aa[sideidx(aa,i)][0] for i in range(21,28)]+[bb[sideidx(bb,i)][0] for i in [20,19]]
    area='arm'+str(s)
    ar=[ring(path,0)]
    features=[]
    for h,x,y,rx,ry,tw,n in [
     (290,90,2,18.8,21,0,10),(313,91,6,18,19.5,0,10),
     (333,94,8,18.5,20,.06,10),(351,98,5,19.6,21,.1,10),
     (377,103,-2,19.5,20.4,.13,10),(419,109,-16,14.9,16,.22,10),
     (450,111,-27,11,13.6,.26,10),(464,112,-31,11.5,14.3,.32,8),
     (481,115,-37,12,19.6,.43,8),(504,117,-41,10.1,21,.44,8),
     (520,116,-45,9.5,20,.53,8),(538,112,-51,7.9,18.3,.55,8),
     (548,107,-54,5.6,14.8,.61,8)]:
        pts=[]
        # left wrist slightly farther forward than right
        y-=max(h-335,0)*.035*s
        for i in range(n):
            a=tau*i/n-pi/2
            u,v=shape(a,.81 if h>=475 else 1)
            xx,yy=u*rx,v*ry
            xx+=max(0,(h-476)/60)*v*v*.1
            H=h-((v+.22)**2)*max(0,(h-500)/50)*7.8+1.4*g(h-548,5)*abs(v)
            pts.append(vert(s*(x+xx*cos(tw)+yy*sin(tw)),y-xx*sin(tw)+yy*cos(tw),H,'arm'+str(s)))
        ar.append(ring(pts,.12+.844*(h-290)/261))
        features.append((h,x,y,rx,ry))
    for i in range(len(ar)-1):strip(area,ar[i],ar[i+1],skip=(1,2) if i==9 else ())
    lid(area,ar[-1],vert(s*104,-58-7*s,552.7,'arm'+str(s)),1.)
    arms[s]=features
    th='thumb'+str(s)
    hole=[ar[9][i][0] for i in (1,2,3)]+[ar[10][j][0] for j in (3,2,1)]
    tr=[ring(hole,0)]
    for j,(x,y,h,rx,ry) in enumerate([(103.5,-65,496,7.15,5.8),(99.9,-70.5,505.5,6.5,6.35),(97.4,-71.5,518.2,5.2,5.5)]):
        pts=[]
        for k in range(6):
            a=tau*(k-1)/6
            pts.append(vert(s*(x+sin(a)*rx),y-6*s-ry*cos(a),h-[7.8,3.95,1.5][j]*cos(a),'hand'+str(s)))
        tr.append(ring(pts,[.32,.58,.87][j]))
    loft(th,tr);lid(th,tr[-1],vert(97.1*s,-70-6*s,523.2,'hand'+str(s)),1)
# Keep a margin over the little rolled underside of the shawl
uvs=[[(u,(v+.09)/1.09 if a=='torso' else v) for u,v in vs] for vs,a in zip(uvs,islands)]
# Relax abrupt changes in curvature on the section lines. Control smoothing
# along rows separately from smoothing across folds.
def relax(rs,w,times=1):
    for _ in range(times):
        old=np.array(V)
        for row in rs:
            for j,(idx,_,_) in enumerate(row):
                x,y,h=V[idx]
                a=(old[row[j-1][0]]+old[row[(j+1)%len(row)][0]])*.5
                V[idx]=tuple(lerp(old[idx],a,w(x,y,h)))
relax(head[1:4],lambda x,y,h:.30)
relax(head[4:-1],lambda x,y,h:.23*min(1,max(0,(abs(x)-10)/18))+.07*(y>0))
relax(st,lambda x,y,h:.26)
relax(bod[:-1],lambda x,y,h:.21)
relax(ch[1:-1],lambda x,y,h:.34)
def fairing():
    adjacent=[set() for _ in V]
    for f in F:
        for i,j in zip(f,f[1:]+f[:1]):
            adjacent[i].add(j);adjacent[j].add(i)
    for _ in range(2):
        old=np.array(V)
        for i,(x,y,h) in enumerate(old):
            tag=tags[i]
            k=0
            if tag=='head':
                k=.21*min(1,max(0,(abs(x)-16)/15))+.04*(y>0)
                if h<6:k=0
            if tag=='stole':k=.28+.21*g(x,62)*g(y+90,29)
            if tag=='bodice':k=.18
            if tag.startswith('arm') and h<437:k=.27 if h>300 else .135
            if tag.startswith('arm') and h>460:k=.16 if h<534 else .055
            if tag.startswith('hand') and h<514:k=.14
            if tag=='neck':k=.25
            if k:
                target=old[list(adjacent[i])].mean(axis=0)
                V[i]=tuple(lerp(old[i],target,k))
    # Distribute tight edge loops over a minimum of 8 mm.
    edges=np.array([(i,j) for i,a in enumerate(adjacent) for j in a if i<j])
    xyz=np.array(V)
    for _ in range(50):
        d=xyz[edges[:,1]]-xyz[edges[:,0]]
        length=np.linalg.norm(d,axis=1)
        use=length<.00805/S
        offset=d[use]*(.43*(.00805/S/length[use]-1))[:,None]
        np.add.at(xyz,edges[use,0],-offset);np.add.at(xyz,edges[use,1],offset)
    V[:]=xyz.tolist()
fairing()
me=bpy.data.meshes.new('body')
me.from_pydata([loc(*p) for p in V],[],F);me.update()
body=bpy.data.objects.new('body',me)
bpy.context.collection.objects.link(body)
bpy.context.view_layer.objects.active=body
body.select_set(True)
uv=me.uv_layers.new(name='Paint')
for poly,vs,area in zip(me.polygons,uvs,islands):
    x,y,X,Y=boxes[area]
    for j,(u,v) in zip(poly.loop_indices,vs):
        uv.data[j].uv=(lerp(x,X,u)/1024,1-lerp(y,Y,v)/1024)
    poly.use_smooth=True
bm=bmesh.new();bm.from_mesh(me)
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
print('mesh',len(V),sum(len(f)-2 for f in F),'nonmanifold',len([e for e in bm.edges if not e.is_manifold]),'vol',bm.calc_volume(signed=True))
bm.to_mesh(me);bm.free()
me.update();me.calc_loop_triangles()
from mathutils.bvhtree import BVHTree
def crossings(mesh,show=True):
    tris=[tuple(t.vertices) for t in mesh.loop_triangles]
    tree=BVHTree.FromPolygons([v.co for v in mesh.vertices],tris,all_triangles=True)
    bad=[(a,b) for a,b in tree.overlap(tree) if a<b and not set(tris[a]).intersection(tris[b])]
    if show:
        print('crossings',len(bad))
        for a,b in bad[:20]:print([(i,tags[i],tuple(round(c) for c in V[i])) for i in tris[a]+tris[b]])
    return bad
crossings(me)
def module(filename):
    exec(compile(open(filename+'.py').read(),filename+'.py','exec'),globals())
if 'check' not in args:
    module('paint')
    module('motion')
    module('verify')
    module('show')
    if 'preview' not in args:
        (root/'out/notes.md').write_text(f"""# The singer

- `body` is 1.72 m tall, with {len(me.loop_triangles):,} triangles in one connected shell and no loose pieces.
- One embedded 1024 × 1024 JPEG supplies Base Color. The 11 UV islands cover 89% of the atlas with a 14 px gap.
- 21 bones, up to four weights per vertex, sampled at 30 fps. Loop `stand` (4 s) and `walk` (1.2 s at 0.8 m/s). Play `turn` (3 s) once and hold its last pose. The 2.5 s `bow` returns to rest.

The floor-length hem conceals the feet, so I left out shoes and checked planting on the foot bones. I'm least happy with the grouped fingertips in close-up and the way the pearls flatten when seen head-on.

Rebuild with `node blender.mjs make.py` from the project folder. The two painted studies are source assets.
""")
