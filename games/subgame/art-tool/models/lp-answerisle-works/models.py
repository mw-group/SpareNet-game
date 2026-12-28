"""Hand lofts. Blender coordinates in metres. Straight cut ends meet at the joints."""
from math import *
import bpy, numpy as np
from mathutils import Vector, Matrix
from paint import uv
from collections import defaultdict
import struct,json
from pathlib import Path
Z=(0,0,1); X=(1,0,0); Y=(0,1,0)
U=(0,0);V=(1,0);W=(1,1);Q=(0,1)
quad=[U,V,W,Q]
def init():
    global sets,part
    sets=defaultdict(lambda:[[],[],[],{}])
    select()
def select(name='hard'):
    global part
    part=sets[name]
def face(ps,t,coords=quad,direction=None):
    vs,fs,tx,ids=part
    ps=[tuple(round(float(n),7) for n in p) for p in ps]
    idx=[];ts=[]
    assert len(ps)==len(coords)
    for p,(a,b) in zip(ps,coords):
        if p not in ids:ids[p]=len(vs);vs.append(p)
        if ids[p] not in idx:
            idx.append(ids[p])
            ts.append(uv(t,a,b))
    if len(idx)<3:return
    if direction is not None:
        a,b,c=[Vector(vs[i]) for i in idx[:3]]
        if (b-a).cross(c-a).dot(Vector(direction))<0:idx.reverse();ts.reverse()
    fs.append(idx);tx.append(ts)
def polar(n,r,h,off=0,fn=None):
    fn=fn or (lambda x,y,z:(x,y,z))
    return [fn(r*cos(t*tau/n+off),r*sin(t*tau/n+off),h) for t in range(n)]
def wrap(A,B,t,a=1,b=0,rep=1,rev=False,skip=(),umax=1):
    n=len(A)
    for i in range(n):
        if i in skip:continue
        j=(i+1)%n
        u=(i%(n//rep))/(n//rep)*umax;v=u+rep/n*umax
        p=[A[i],A[j],B[j],B[i]];q=[(u,a),(v,a),(v,b),(u,b)]
        if rev:p.reverse();q.reverse()
        face(p,t,q)
def lid(A,t,reverse=False,s=1,v=.5,r=.5):
    n=len(A)
    q=[(.5+s*.5*cos(i*tau/n),v+r*sin(i*tau/n)) for i in range(n)]
    face(A[::-1] if reverse else A,t,q[::-1] if reverse else q)
def lathe(n,profile,t,rep=1,off=0,fn=None,caps=''):
    # each radius, height, and vertical texture coordinate, from foot to crown
    rings=[polar(n,r,z,off,fn) for r,z,v in profile]
    for i,(a,b) in enumerate(zip(rings,rings[1:])):
        wrap(a,b,t,profile[i][2],profile[i+1][2],rep)
    if 'b' in caps:lid(rings[0],t,True)
    if 't' in caps:lid(rings[-1],t)
    return rings
def loft(path,n,r,t,rep=1,closed=False,metal=False):
    # tube in arbitrary plane, tangent interpolated along bent sweep
    points=[Vector(p) for p in path]
    ref=Vector((0,1,0)) if abs((points[-1]-points[0]).normalized().y)<.99 else Vector((1,0,0))
    if len(points)>2:ref=(points[1]-points[0]).cross(points[-1]-points[0]).normalized()
    if ref.length<.01:ref=Vector((0,1,0))
    rings=[];k=len(path)
    for i,p in enumerate(points):
        d=(points[min(k-1,i+1)]-points[max(0,i-1)]).normalized()
        b=d.cross(ref).normalized();a=b.cross(d).normalized()
        rad=r if type(r) in (float,int) else r[i]
        A=[p+rad*(a*cos(tau*j/n)+b*sin(tau*j/n)) for j in range(n)]
        if i:
            if metal:
                for j in range(n):
                    h=(j+1)%n
                    face([rings[-1][j],rings[-1][h],A[h],A[j]],t,[((i-1)/(k-1),j/n),((i-1)/(k-1),(j+1)/n),(i/(k-1),(j+1)/n),(i/(k-1),j/n)])
            else:wrap(rings[-1],A,t,1-(i-1)/(k-1),1-i/(k-1),rep)
        rings.append(A)
    if closed:lid(rings[0],t,True);lid(rings[-1],t)
    return rings
def mast(prof,ts=('timber0','timber1','timber1','timber0'),cut=.16,top=False):
    # rings in z; each section given by centre, full extents and grain station
    loops=[]
    for x,y,z,w,d,v in prof:
        corners=[(-1+cut*2,-1),(1-cut*2,-1),(1,-1+cut*2),(1,1-cut*2),(1-cut*2,1),(-1+cut*2,1),(-1,1-cut*2),(-1,-1+cut*2)] if cut else [(-1,-1),(1,-1),(1,1),(-1,1)]
        loops.append([(x+w*a/2,y+d*b/2,z) for a,b in corners])
    for j,(A,B) in enumerate(zip(loops,loops[1:])):
        for i in range(len(A)):
            k=(i+1)%len(A);a,b=(0,.13) if cut and i%2 else (.03,.97)
            s=prof[j][-1];e=prof[j+1][-1]
            face([A[i],A[k],B[k],B[i]],ts[i//2 if cut else i],[(a,s),(b,s),(b,e),(a,e)])
    if top:lid(loops[-1],'end')
    return loops
def bell():
    # outer casting folds underneath into dark hollow, then a shoulder for the striker
    prof=[(.56,-1.246,1),(.604,-1.237,.98),(.62,-1.204,.949),(.602,-1.138,.9),(.507,-1.015,.782),(.509,-.981,.75),(.504,-.952,.726),(.465,-.937,.695),(.402,-.69,.487),(.385,-.507,.301),(.407,-.484,.274),(.405,-.453,.25),(.376,-.439,.227),(.352,-.362,.167),(.276,-.277,.099),(.17,-.243,.057)]
    rings=lathe(20,prof,'bell',2)
    upper=rings[-1]
    # split the crown into a flat web and sockets for the forged eye
    def arc(r,z):return [(r*cos(i*tau/20),r*sin(i*tau/20),z) for i in range(20)]
    inner=arc(.060,-.221)
    for i in range(20):
        j=(i+1)%20
        if i not in [19,0,9,10]:
            face([upper[i],upper[j],inner[j],inner[i]],'bell',[(i%10/10,.057),(i%10/10+.1,.057),(i%10/10+.1,.025),(i%10/10,.025)])
    lid(inner,'bell',False,.07,.018,.014)
    A=[upper[19],upper[0],upper[1],inner[1],inner[0],inner[19]]
    B=[upper[11],upper[10],upper[9],inner[9],inner[10],inner[11]]
    AA=[A]
    for i in range(11):
        a=-.64+i*(pi+1.28)/10
        ring=[]
        for j in range(6):
            t=tau*(j-1)/6;r=.123+.046*cos(t)
            ring.append((r*cos(a),.055*sin(t),-.1216+r*sin(a)))
        AA.append(ring)
    AA.append(B)
    for i,(a,b) in enumerate(zip(AA,AA[1:])):
        for j in range(6):
            k=(j+1)%6
            def light_eye(m,t):
                # Darken the interior of the loop and tip the highlight toward the sky
                z=.545-.297*cos((t-.67)*pi/3)-.062*cos((m-6)*pi/6)
                return (.15+.7*m/12,z)
            face([a[j],a[k],b[k],b[j]],'gold',[light_eye(i,j),light_eye(i,k),light_eye(i+1,k),light_eye(i+1,j)])
    A=rings[0]
    for r,z,v1,v2 in [(.528,-1.214,1,.76),(.4,-1.034,.76,.46),(.215,-.65,.46,.11),(.041,-.63,.11,.02)]:
        B=arc(r,z);wrap(A,B,'dark',v1,v2,2,True);A=B
    stem=lathe(10,[(0,-1.42,.87),(.088,-1.399,.8),(.129,-1.334,.62),(.13,-1.265,.35),(.091,-1.197,.48),(.04,-1.174,.7),(.041,-.649,.84)],'gold',2)
    for i in range(10):
        j=(i+1)%10
        face([stem[-1][i],stem[-1][j],A[j*2],A[i*2+1],A[2*i]],'dark',[(0,.1),(.1,.1),(.1,0),(.05,0),(0,0)])
def lamp():
    p=[(.157,0,1),(.157,.075,.916),(.144,.106,.891),(.117,.123,.875),(.067,.357,.743),(.082,.374,.725),(.054,.423,.695),(.043,1.426,.395),(.074,1.45,.378),(.072,1.497,.362),(.062,1.58,.32),(.157,1.643,.299),(.161,1.68,.264),(.136,1.7002,.239)]
    lathe(8,p,'lamp',2,pi/8)
    select('hard-light')
    lathe(8,[(.136,1.7002,1),(.19678,2.1001,0)],'glass',8,pi/8)
    select()
    p=[(.19678,2.1001,.224),(.25,2.108,.207),(.259,2.14,.19),(.219,2.158,.178),(.134,2.227,.121),(.052,2.256,.067),(.059,2.286,.043),(.036,2.312,.021),(0,2.32,0)]
    lathe(8,p,'lamp',2,pi/8)
def vane():
    # the blade sockets and both bosses share the 12 sided root ring
    fn=lambda x,y,z:(x,-z,y)
    off=pi/3
    A,B=polar(12,.154,-.025,off,fn),polar(12,.154,.025,off,fn)
    wrap(A,B,'gold',.89,.54,skip=range(0,12,2))
    for s,C in [(-1,A),(1,B)]:
        prev=.54
        for r,z,k in [(.143,.045,.2),(.110,.054,.80),(.088,.08 if s>0 else .06,.52),(0,.1 if s>0 else .06,.21)]:
            D=polar(12,r,z*s,off,fn)
            wrap(C,D,'gold',prev,k,2,s<0)
            C=D;prev=k
    for i in range(6):
        a=pi/2+i*pi/3
        def blade(r,u,t):return (r*cos(a)-u*sin(a),t,r*sin(a)+u*cos(a))
        root=[B[i*2],B[i*2+1],A[i*2+1],A[i*2]]
        levels=[root]
        for d,w,t in [(.266,.081,.026),(.96,.208,.038),(1.023,.178,.023),(1.05,.122,.013)]:
            levels.append([blade(d,w*m,s*.019+m*t) for m,s in [(-1,-1),(1,-1),(1,1),(-1,1)]])
        tex=['cream','red'][i%2]
        for j,(C,D) in enumerate(zip(levels,levels[1:])):
            v0,v1=[1,.862,.098,.026,0][j:j+2]
            for k in range(4):
                l=(k+1)%4
                u0,u1=(0,1) if k%2==0 else (0,.062)
                face([C[k],C[l],D[l],D[k]],tex,[(u0,v0),(u1,v0),(u1,v1),(u0,v1)])
        face(levels[-1],tex,[(.1,.02),(.9,.02),(.9,0),(.1,0)])
def orient():
    # propagate orientation across welded seams, with outward choice per shell
    vs,fs,ts,ids=part
    edges=defaultdict(list)
    for i,f in enumerate(fs):
        for a,b in zip(f,f[1:]+f[:1]):
            edges[min(a,b),max(a,b)].append((i,a<b))
    links=defaultdict(list)
    for e,v in edges.items():
        if len(v)>2:raise ValueError(('non-manifold',vs[e[0]],vs[e[1]],v))
        if len(v)==2:
            (i,a),(j,b)=v
            links[i].append((j,a==b));links[j].append((i,a==b))
    done=set()
    for i in range(len(fs)):
        if i in done:continue
        q=[i];par={i:False}
        for j in q:
            done.add(j)
            for k,b in links[j]:
                if k not in par:par[k]=par[j]^b;q.append(k)
                assert par[k]==par[j]^b
        flip=sum(par.values())>len(par)/2
        centre=sum([Vector(vs[a]) for j in q for a in fs[j]],Vector())/sum([len(fs[j]) for j in q])
        vol=0
        for j in q:
            ps=[Vector(vs[a])-centre for a in fs[j]]
            for a,b in zip(ps[1:],ps[2:]):vol+=ps[0].dot(a.cross(b))*(-1 if par[j] else 1)
        if abs(vol)>1.e-7:flip=vol<0
        for j in q:
            if flip^par[j]:fs[j].reverse();ts[j].reverse()
def build(name,ref,meshobj):
    global part
    init();globals()[name]()
    fit={}
    for n,m,vs,_,_ in ref:
        fit[n]=np.array([vs.min(0),vs.max(0)])
    pts=np.vstack([lo[0] for lo in sets.values()])
    box=np.array([pts.min(0),pts.max(0)])
    refs=np.vstack(list(fit.values()))
    target=np.array([refs.min(0),refs.max(0)])
    def adjust(x):return (np.asarray(x)-box[0])*(target[1]-target[0])/(box[1]-box[0])+target[0]
    meshes=[]
    for n,m,*_ in ref:
        select(n)
        vs,fs,ts,_=part
        if name!='lamp':orient()
        verts=adjust(vs)
        if name=='lamp':
            a,b=fit['hard-light']
            cage=np.array([.19678*cos(pi/8)]*2)
            for k in [0,1]:
                verts[:,k]=np.interp(np.array(vs)[:,k],[-box[1,k],-cage[k],cage[k],box[1,k]],[target[0,k],a[k],b[k],target[1,k]])
            verts[:,2]=np.interp(np.array(vs)[:,2],[0,1.7002,2.1001,2.32],[0,a[2],b[2],target[1,2]])
        if name=='pump':
            # Preserve the head's axis as well as the whole tower envelope.
            for k,anchor in [(0,0),(1,-.30),(2,3.30)]:
                verts[:,k]=np.interp(np.asarray(vs)[:,k],[box[0,k],anchor,box[1,k]],[target[0,k],anchor,target[1,k]])
        if name=='well1':
            # keep the water boundary exactly registered between both draws
            wet=np.isclose(np.asarray(vs)[:,2],.35986) | np.isclose(np.asarray(vs)[:,2],.370117)
            verts[wet]=np.asarray(vs)[wet]
        ob=meshobj(n,verts,fs)
        me=ob.data
        if me.validate(verbose=True):raise ValueError('invalid creation '+name)
        me.update()
        uv_layer=me.uv_layers.new()
        for p,coords in zip(me.polygons,ts):
            p.use_smooth=True
            for idx,(u,v) in zip(p.loop_indices,coords):uv_layer.data[idx].uv=(u,1-v)
        me.set_sharp_from_angle(angle=radians(64))
        me.calc_loop_triangles()
        ids={};fv=[];fn=[];ft=[];ix=[]
        normals=[tuple(n.vector) for n in me.corner_normals]
        for tri in me.loop_triangles:
            for i in tri.loops:
                v=me.loops[i].vertex_index;u,t=uv_layer.data[i].uv
                key=(v,u,t,normals[i])
                if key not in ids:
                    ids[key]=len(fv);a,b,c=verts[v];fv.append((a,c,-b))
                    a,b,c=normals[i];fn.append((a,c,-b));ft.append((u,1-t))
                ix.append(ids[key])
        meshes.append((n,m,np.array(fv,'<f4'),np.array(fn,'<f4'),np.array(ft,'<f4'),np.array(ix,'<u2')))
        bpy.data.objects.remove(ob,do_unlink=True)
    return meshes
def write(name,meshes):
    # direct glTF packing to keep the JPEG byte-identical without recompression
    d=dict(extensionsUsed=['KHR_materials_unlit'],asset={'version':'2.0','generator':'Blender 5.1 / Island workshop'},scene=0,scenes=[{'nodes':list(range(len(meshes)))}],meshes=[],nodes=[],materials=[],textures=[dict(source=0)],bufferViews=[],accessors=[])
    buf=bytearray()
    def block(bs):
        d['bufferViews'].append(dict(buffer=0,byteLength=len(bs),byteOffset=len(buf)))
        buf.extend(bs);buf.extend(b'\0'*(-len(buf)%4))
        return len(d['bufferViews'])-1
    def acc(data,kind,mm=False):
        a=dict(bufferView=block(data.tobytes()),componentType=5123 if kind=='SCALAR' else 5126,type=kind,count=len(data))
        if mm:a.update(min=data.min(0).tolist(),max=data.max(0).tolist())
        d['accessors'].append(a);return len(d['accessors'])-1
    for i,(n,m,vs,ns,uvs,ix) in enumerate(meshes):
        d['nodes'].append(dict(name=n,mesh=i))
        p=dict(attributes=dict(POSITION=acc(vs,'VEC3',True),NORMAL=acc(ns,'VEC3'),TEXCOORD_0=acc(uvs,'VEC2')),indices=acc(ix,'SCALAR'),material=i)
        d['meshes'].append(dict(name=n,primitives=[p]))
        d['materials'].append(dict(name=m,extensions={'KHR_materials_unlit':{}},pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0)))
    d['images']=[dict(bufferView=block(Path('tmp/atlas.jpg').read_bytes()),mimeType='image/jpeg',name='Island')]
    d['buffers']=[dict(byteLength=len(buf))]
    s=json.dumps(d,separators=(',',':')).encode();s+=b' '*(-len(s)%4)
    Path('out/'+name+'.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(buf),len(s),b'JSON')+s+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
def octo(w,h,r):
    return [(-w+r,-h),(w-r,-h),(w,-h+r),(w,h-r),(w-r,h),(-w+r,h),(-w,h-r),(-w,-h+r)]
def plank(y,z,w,d,t,back=False):
    # Slats are joined to rails at the rectangular land left by the roundover.
    L=[]
    for i,x in enumerate([-.75,-.726,.726,.75]):
        k=1 if i in [1,2] else .79
        p=octo(w*k,d*k,.013)
        if back:p=[p[i] for i in [0,2,3,5,6,7]]

        L.append([(x,y+a,z+b) for a,b in p])
    for i,(A,B) in enumerate(zip(L,L[1:])):
        u,v=[0,.018,.982,1][i:i+2]
        for j in range(len(A)):
            l=(j+1)%len(A)
            if back:
                mat=t
                r,s=[(.85,1),(.95,.08),(.11,.04),(.01,.085),(.08,.93),(.94,1)][j]
            else:
                mat=['rail1','rail3','rail3',t,t,t,'rail0','rail1'][j]
                r,s=[(0,1),(.95,.8),(.91,.075),(0,.1),(.066,.938),(.93,1),(.04,.985),(.77,1)][j]
            join=1 if back else 0
            ax=[-.726,-.656,-.536,.536,.656,.726]
            if i==1 and j==join:
                for x0,x1 in zip(ax[::2],ax[1::2]):
                    ps=[(xq,*A[idx][1:]) for xq,idx in [(x0,j),(x0,l),(x1,l),(x1,j)]]
                    face(ps,mat,[(.5+xq/1.5,k) for (xq,_,_),k in zip(ps,[r,s,s,r])])
            elif i==1 and (l==join or j==(join+1)%len(A)):
                a=ax if j==(join+1)%len(A) else [ax[0],ax[-1]]
                b=ax if l==join else [ax[0],ax[-1]]
                face([(xq,*A[j][1:]) for xq in a]+[(xq,*A[l][1:]) for xq in b[::-1]],mat,[(.5+xq/1.5,r) for xq in a]+[(.5+xq/1.5,s) for xq in b[::-1]])
            else:face([A[j],A[l],B[l],B[j]],mat,[(u,r),(u,s),(v,s),(v,r)])
    for end,r in [(L[0],True),(L[-1],False)]:
        face(end,'end' if not back else t,[((.5+(a-y)/w*.49) if not back else (.013+(a-y)/w*.012),.5-(b-z)/d*.49) for _,a,b in end],(-1 if r else 1,0,0))
def bench():
    for y,t in [(-.158,'seat2'),(-.007,'seat3'),(.144,'seat2')]:
        plank(y,.416,.072,.037,t)
    for z,t in [(.627,'seat1'),(.806,'seat0')]:
        plank(.195,z,.031,.073 if t=='seat0' else .064,t,True)
    for s in [-1,1]:
        x=.596*s
        # Integral arched feet with a raised back. The top and front edges
        # step around mortises for each of the five boards.
        P=[(-.214,0),(-.217,.379),(-.099,.379),(-.066,.379),(.052,.379),(.085,.379),(.203,.379),(.226,.379),(.226,.576),(.226,.678),(.226,.746),(.226,.866),(.226,.925),(.25,.949),(.306,.949),(.33,.925),(.326,.379),(.235,0),(.10,0),(.087,.183),(.058,.243),(.01,.263),(-.047,.241),(-.084,.184),(-.089,0)]
        L=[[(x+k*.06,y,z) for y,z in P] for k in [-1,1]]
        for j,l in enumerate(L):
            direction=(2*j-1,0,0)
            a=l[:8]+l[16:]
            face(a,'timber0' if s==2*j-1 else 'timber1',[(.02+.39*(y+.218)/.544,1-z/.379) for _,y,z in a],direction)
            face(l[7:17],'timber1',[(.06+.88*(y-.226)/.104,1-(z-.379)/.57) for _,y,z in l[7:17]],direction)
        for i in range(len(P)):
            if i in [1,3,5,8,10,17,24]:continue
            n=(i+1)%len(P)
            p=[L[0][i],L[1][i],L[1][n],L[0][n]]
            z=P[n][1]-P[i][1]
            if z:
                v,u=(1,.02) if z>0 else (.02,1)
                if i in [7,9,11,12,14]:
                    face(p,'timber1',[(0,.63),(1,.63),(1,.365),(0,.365)])
                else:face(p,'timber0' if i in [0,15,16] else 'timber3',[(0,v),(1,v),(1,u),(0,u)])
            else:face(p,'end' if i==13 else 'rail1')
def tiledroof(L,span,ridge,eave,thick,board=False):
    # two continuous bowed slopes with a pillowed scallop cut into the eave
    rows=[]
    for side in [-1,1]:
        def edge(i):
            t=i/14;slot=(i%2)
            return ((2*t-1)*L, side*(span-(.016 if board else .045)*(1-slot)),eave+.019*(1-slot)+.009*sin(17*t))
        path=[edge(i) for i in range(15)]
        tip=[(x,side*(span-.016),z-thick) for x,y,z in path]
        ridgeLine=[(-L,0,ridge),(L,0,ridge)]
        if board:
            coords=[(0,.719),(1,.719)]
        else:coords=[(0,0),(1,0)]
        up=[ridgeLine[0],ridgeLine[1]]+path[::-1]
        tex=coords+[(i/14,1-.045*(1-i%2)) for i in range(14,-1,-1)]
        # Divide the surface into fans to avoid diagonal UV pulls
        mid=(0,0,ridge)
        for i in range(14):
            p=(i//7)
            face([[ridgeLine[0],mid,ridgeLine[1]][p+int(i%7>3)],path[i],path[i+1]],'roof',[(.5*(p+int(i%7>3)),coords[0][1]),tex[-1-i],tex[-2-i]],Z)
            face([tip[i],tip[i+1],path[i+1],path[i]],'roof',[(i/14,1),((i+1)/14,1),((i+1)/14,.965),(i/14,.965)],(0,side,0))
        for p in [0,1]:
            face([[ridgeLine[0],mid][p],[mid,ridgeLine[1]][p],path[4+7*p]],'roof',[(.5*p,coords[0][1]),(.5*(p+1),coords[0][1]),tex[-1-4-7*p]],Z)
        low=[(-.74,-.1 if side<0 else .068,1.587),(.74,-.1 if side<0 else .068,1.587)]
        rows.append((low,tip))
        for i in range(14):
            face([low[int(i>6)],tip[i],tip[i+1]],'rail3',[(int(i>6),0),(i/14,1),((i+1)/14,1)],(0,0,-1))
        face([*low,tip[7]],'rail3',[U,V,(.5,1)],(0,0,-1))
        for j in [0,1]:
            r=(L*(j*2-1),0,ridge-thick)
            face([ridgeLine[j],path[14*j],tip[14*j],r],'roof',[(.24,.89),(.87,.89),(.87,.998),(.24,.998)],(j*2-1,0,0))
            face([tip[14*j],low[j],r],'rail1',[U,V,Q],(0,0,-1))
    for j in [0,1]:
        r=(L*(j*2-1),0,ridge-thick)
        face([rows[0][0][j],rows[1][0][j],r],'rail1',[U,V,W],(0,0,-1))
def board():
    tiledroof(.9,.2495,1.712,1.58,.06,True)
    tops=[]
    for s in [-1,1]:
        tops.append(mast([(.60*s,0,-.05,.145,.157,1),(.59*s,-.016,.55,.121,.133,.11),(.59*s,-.016,.607,.142,.134,0)],('timber0','timber3','timber1','timber1'),.145)[-1])
    # broad bevelled wood frame with a recessed picture surface
    L=[];t=[]
    for y,w,h,r in [(-.102,.656,.373,.02),(-.124,.683,.4,.015),(-.124,.749,.466,.026),(-.10,.775,.49,.035),(.068,.775,.49,.035),(.09,.75,.466,.022)]:
        p=octo(w,h,r)
        L.append([(x,y,1.097+z) for x,z in p])
        t.append([(.5+x/1.55,.5-z/.98) for x,z in p])
    face(L[0],'notice',t[0],(0,-1,0));face(L[-1],'back',t[-1],Y)
    for j,(A,B) in enumerate(zip(L,L[1:])):
        for i in range(8):
            n=(i+1)%8
            if j==3 and i in [0,4]:continue
            if j<3:face([A[i],A[n],B[n],B[i]],'notice',[t[j][i],t[j][n],t[j+1][n],t[j+1][i]])
            else:
                mat='rail1' if i==0 else 'rail0' if i in [2,6] else 'rail3'
                a,b=(0,.86) if j==3 else (.86,1)
                face([A[i],A[n],B[n],B[i]],mat,[(0,a),(1,a),(1,b),(0,b)])
    # interlock post shoulders and frame
    a,b=tops
    p,q=L[3][:2];r,s=L[4][:2]
    front=[p,q,b[1],b[0],a[1],a[0]]
    rear=[r,s,b[4],b[5],a[4],a[5]]
    for ps in [front,rear,[p,a[0],a[7],a[6],a[5],r],[q,b[1],b[2],b[3],b[4],s],[a[1],b[0],b[7],b[6],b[5],a[4],a[3],a[2]]]:
        face(ps,'rail3',[(.5+x/1.5,(y+.1)/.17) for x,y,z in ps],(0,0,-1))
def pump():
    # Corner stiles meet the horizontal girts at shared edge loops.
    zs=[-.012,.116,.810,.944,1.827,1.947,3.02]
    def size(z):
        a=.582-.147*z
        return a, (.18 if z<0 else .149-.015*z)
    columns=[]
    for k in range(4):
        T=Matrix.Rotation(pi*k/2,3,'Z')
        col=[]
        for z in zs:
            a,w=size(z)
            col.append([T@Vector((a+x,-a+y,z)) for x,y in octo(w/2,w/2,.016)])
        for j,(A,B) in enumerate(zip(col,col[1:])):
            for i in range(8):
                if j in [2,4] and i in [4,6]:continue
                n=(i+1)%8
                u,v=(.01,.095) if i%2 else (0,1)
                t=('timber0' if i in [0,2] else 'timber1') if j else 'timber3'
                s=1-zs[j]/3.02;h=1-zs[j+1]/3.02
                if j==0:s=1;h=.755
                else:
                    s=.18+s*.64;h=.18+h*.64
                    if i in [2,3,7]:t='timber1'
                face([A[i],A[n],B[n],B[i]],t,[(u,s),(v,s),(v,h),(u,h)])
        columns.append(col)
    for j in [2,4]:
        for k in range(4):
            a=columns[k];b=columns[(k+1)%4]
            A=[a[j][4],a[j][5],a[j+1][5],a[j+1][4]]
            B=[b[j][7],b[j][6],b[j+1][6],b[j+1][7]]
            for i,t in enumerate(['rail1','rail3','rail0','rail2']):
                m=(i+1)%4
                face([A[i],B[i],B[m],A[m]],t,[Q,W,V,U] if i in [0,1] else quad)
    # timber cap has the four mortises open on its underside
    a,w=size(3.02);half=a+w/2
    cap=[]
    for r,z in [(half,3.02),(.216,3.115),(.195,3.142)]:
        cap.append([(x,y,z) for x,y in octo(r,r,.016)])
    for j,(A,B) in enumerate(zip(cap,cap[1:])):
        for i in range(8):
            m=(i+1)%8
            if not j and not i%2:
                face([A[i],columns[(i//2-1)%4][-1][3],columns[i//2][-1][0],A[m],B[m],B[i]],'rail2',[Q,(.18,1),(.82,1),W,V,U])
            else:face([A[i],A[m],B[m],B[i]],'rail1',[Q,W,V,U])
    for k in range(4):
        A=columns[k][-1];B=columns[(k+1)%4][-1]
        face([A[3],B[0],B[7],B[6],A[5],A[4]],'rail1',[(0,0),(1,0),(1,.18),(1,1),(0,1),(0,.18)],(0,0,-1))
    # gearbox. Blue enamel ventilated cheeks; rear neck forged into a rudder
    def section(y,w,d,r,z=3.3):
        return [(x,y,z+a) for x,a in octo(w,d,r)]
    rings=[section(y,w,d,r) for y,w,d,r in [(-.30,.087,.087,.05),(-.211,.096,.096,.056),(-.205,.135,.123,.04),(-.16,.180,.158,.052),(.30,.18,.158,.052),(.356,.128,.108,.04),(.385,.054,.055,.032),(.52,.047,.052,.023)]]
    for j,(A,B) in enumerate(zip(rings,rings[1:])):
        for i in range(8):
            m=(i+1)%8
            if i==0 and j==3:continue
            if j in [0,5,6]:
                face([A[i],B[i],B[m],A[m]],'gold',[(0,i/8),(1,i/8),(1,(i+1)/8),(0,(i+1)/8)])
            else:
                u,v={1:(0,.026),2:(.026,.087),3:(.087,.915),4:(.915,1)}[j]
                s,t=[(.87,.98),(.94,.85),(.85,.134),(.134,.05),(.075,.196),(.093,.144),(.15,.86),(.86,.94)][i]
                face([A[i],B[i],B[m],A[m]],'pump',[(u,s),(v,s),(v,t),(u,t)])
    upper=[rings[3][0],rings[3][1],rings[4][1],rings[4][0]]
    for j in range(4):
        u=upper[j];v=upper[(j+1)%4]
        a,b,c=cap[-1][2*j],cap[-1][2*j+1],cap[-1][(j*2+2)%8]
        face([a,b,v,u],'rail0',quad,Z)
        face([b,c,v],'rail1',[U,V,W],Z)
    lid(rings[0],'gold')
    # continuous tail with bevelled tip
    C=rings[-1]
    for A,u,v in [(section(.60,.029,.126,.013,3.32),0,.147),(section(1.145,.032,.227,.019,3.344),.147,.932),(section(1.2,.023,.202,.011,3.344),.932,1)]:
        for i in range(8):
            j=(i+1)%8
            s,t=(.968,.037) if i in [2,6] else (1,.934)
            face([C[i],A[i],A[j],C[j]],'tail',[(u,s),(v,s),(v,t),(u,t)])
        C=A
    lid(C,'tail',True,.09,.5,.46)
    # The covered stone bore and drive shaft
    R=lathe(8,[(.304,0,.98),(.279,.38,.633),(.216,.453,.568),(.119,.455,.45)],'stone')
    S=lathe(8,[(.119,.455,.81),(.043,.56,.36)],'gold',2)
    H=polar(8,.043,3.02)
    wrap(S[-1],H,'iron',.8,.284,2)
    for k in range(4):
        A=columns[k][-1];B=columns[(k+1)%4][-1]
        face([A[5],B[6],B[5],H[2*k+1],H[2*k],H[2*k-1]],'rail1',[(0,0),(.9,0),(1,.1),(.91,1),(.5,1),(0,1)],(0,0,-1))
def course(finished):
    # ten voussoirs per course, shared recessed arrises between neighbours
    if finished:
        rings=[(.52,.35986,.12),(.52,.565,.309),(.558,.622,.357),(.725,.624,.555),(.789,.574,.641),(.786,.369,.82),(.733,.315,.997),(.78,.264,.641),(.779,.049,.904),(.735,-.01074,.997)]
    else:
        rings=[(.449,.025,.01),(.455,.258,.295),(.517,.316,.365),(.72,.32,.557),(.783,.267,.636),(.784,.048,.911),(.717,-.01,.994)]
    L=[]
    for k,(r,z,v) in enumerate(rings):
        ring=[]
        for j in range(40):
            b=j//4
            f=[0,.129,.5,.871][j%4]
            # shift the outer row by half a brick
            shift=.5+(.5 if k>=7 else 0)
            if k==6 and finished:f=j%4*.25;shift=.5
            q=(b+f-shift)*pi/5
            groove=1 if j%4==0 else 0
            a=r+.011*sin(b*57+k*.42)+.006*sin(q*13.0+1)
            h=z+.008*sin(11*b+.26*k)+.005*cos(4*q+k)
            if finished and k==0:a=r;h=z
            elif k<=1:a+=.025*groove;h-=.015*groove
            elif k in [2,3]:
                h-=.025*groove
                if finished and b in [0,5] and not groove:h=.627
            elif k!=6:
                a-=.031*groove
                if k in [4,7]:h-=.019*groove
                else:h+=.014*groove
            if k==(9 if finished else 6):h=z
            if finished and k in [2,3] and b in [0,5] and not groove:
                side=1 if b==0 else -1
                ring.append(((.5555 if k==2 else .7205)*side,(j%4-2)*.092*side,.639 if j%4==2 else .627))
            else:ring.append((a*cos(q),a*sin(q),h))
        L.append(ring)
    for k,(A,B) in enumerate(zip(L,L[1:])):
        for j in range(40):
            i=(j+1)%40
            if finished and k==2 and j in (1,2,21,22):continue
            order=[1,2,3,0,1,3,2,0,2,0] if k>=6 else [0,2,3,1,0,1,3,2,0,2]
            p=order[j//4]
            a,b=[(p+z)/4 for z in [0,.119,.50,.881,1][j%4:j%4+2]]
            u=rings[k][2] if k!=6 else .622
            v=rings[k+1][2]
            if finished and k<6:
                u=min(.816,u);v=min(.816,v)
                if k==5:v=.85
            g,h=((j-2)%40,(i-2)%40) if k==6 else (j,i)
            face([A[g],A[h],B[i],B[j]],'stone',[(a,u),(b,u),(b,v),(a,v)])
    if not finished:
        lid(L[0],'dark',False,.92,.27,.255)
    else:
        select('hard-light')
        C=(0,0,.370117)
        for j in range(40):
            p=[C,L[0][j-1],L[0][j]]
            face(p,'water',[(.5+x/1.04,.5+y/1.04) for x,y,z in p],Z)
        select()
def well0():
    course(False)
    # fallen coping stone tangent to the unfinished ring
    def setstone(x,y,z):
        return (.781+.48*x+.879*y,-.509+.879*x-.48*y,z+.057*x)
    L=[]
    for w,d,z in [(.204,.107,-.029),(.248,.139,.013),(.244,.136,.177),(.193,.094,.244)]:
        L.append([setstone(x,y,z) for x,y in octo(w,d,.042)])
    for j,(A,B) in enumerate(zip(L,L[1:])):
        for i in range(8):
            q=(i+1)%8
            u,v=(.27,.48) if i%2==0 else (.31,.425)
            a,b=[.992,.883,.638,.56][j:j+2]
            face([A[i],A[q],B[q],B[i]],'stone',[(u,a),(v,a),(v,b),(u,b)])
    face(L[-1],'stone',[(.37+(p[0]-.78)*.345,.45+(p[1]+.509)*.328) for p in L[-1]],Z)
def bucket():
    R=lathe(10,[(.118,.734,1),(.159,.789,.86),(.187,1.003,.077),(.179,1.03,.008)],'bucket',2)
    lid(R[0],'end',True)
    A=polar(10,.137,1.03);B=polar(10,.12,.79)
    wrap(R[-1],A,'end',.13,.27);wrap(A,B,'dark',.88,.12);lid(B,'dark')
    # arched bail, ends socketed at opposite sides of the lip
    path=[(-.158*cos(i*pi/6),0,1.03+.155*sin(i*pi/6)) for i in range(7)]
    path[1]=(-.158,0,1.095);path[-2]=(.158,0,1.095)
    loft(path,5,.013,'gold',metal=True)
    # The swivel rests on the crown of the bail
    loft([(0,0,1.185+.013*sin(2*pi/5)),(0,0,1.459-.078*sin(pi/3))],5,.018,'rope',metal=True)
def well1():
    course(True)
    # turned spindle with a length of braided line spiralling around it
    fn=lambda x,y,z:(z,x,1.459+y)
    p=[(-.5555,.054),(-.523,.079),(-.484,.055),(-.133,.055),(-.119,.078),(.119,.078),(.133,.055),(.484,.055),(.523,.079),(.5555,.054)]
    R=[polar(6,r,x,0,fn) for x,r in p]
    for i,(a,b) in enumerate(zip(R,R[1:])):
        tex='gold' if i in [0,1,7,8] else ('rope' if i in [3,4,5] else 'spindle')
        for j in range(6):
            k=(j+1)%6
            face([a[j],a[k],b[k],b[j]],tex,[(0,j/6),(0,(j+1)/6),(.34 if tex=='rope' else 1,(j+1)/6),(.34 if tex=='rope' else 1,j/6)])
    bucket()
    # brass crank
    crank=loft([(.7205,0,1.459),(.771,0,1.459),(.792,-.022,1.409),(.792,-.107,1.25),(.813,-.126,1.226),(.875,-.126,1.226)],5,[.055,.042,.025,.024,.038,.032],'gold',metal=True)
    lid(crank[-1],'end')
    fitposts(R,crank)
def cloud():
    # Draw closed sections of the implicit clay volume on rays about the X axis.
    # Both the low cage and the colour bake use this same smooth field.
    import paint as P
    select('soft')
    del sets['hard']
    lobes=[(-.1,.0,-.14,1.126,.55,.357),(-.97,0,-.127,.517,.502,.389),(-.694,.083,.138,.393,.476,.417),(.034,.066,.156,.645,.618,.648),(.767,.061,.082,.453,.503,.455),(1.04,-.022,-.136,.48,.465,.371),(-.759,-.309,-.094,.38,.41,.381),(-.183,-.382,-.14,.424,.414,.4),(.484,-.362,-.049,.479,.425,.509),(-.386,-.268,.097,.341,.382,.392),(1.015,-.25,-.157,.38,.326,.33),(-.409,.347,-.119,.432,.373,.355),(.67,.309,-.093,.462,.41,.406)]
    def field(x,y,z):
        v=10.
        for a,b,c,r,s,t in lobes:
            d=(np.sqrt(((x-a)/r)**2+((y-b)/s)**2+((z-c)/t)**2)-1)*min(r,s,t)
            v=np.minimum(v,d)-np.maximum(.072-np.abs(v-d),0)**2/.288
        return v
    def surface(u,v):
        c=np.cos(pi*u)
        x=.0165-1.5035*(.86*c+.14*(1-2*u))
        a=v*pi;y0=-.011+.011*c;z0=-.1315+.0045*c
        lo=np.zeros_like(x);hi=lo+1.19
        for _ in range(16):
            d=(lo+hi)*.5
            h=field(x,y0+np.cos(a)*d,z0+np.sin(a)*d)
            lo=np.where(h<0,d,lo);hi=np.where(h<0,hi,d)
        d=np.where((u<=.00001)|(u>=.99999),0,lo)
        return x,y0+np.cos(a)*d,z0+np.sin(a)*d
    m,n=18,16
    L=np.array([[surface(np.array(i/m),np.array(2*j/n)) for j in range(n)] for i in range(m+1)])
    # Relax the cage through the saddles, preserving the two end poles
    for step in range(2):
        avg=(np.roll(L,1,1)+np.roll(L,-1,1)+np.roll(L,1,0)+np.roll(L,-1,0))/4
        L[1:-1]+=.22*(avg[1:-1]-L[1:-1])
    for i,(A,B) in enumerate(zip(L,L[1:])):
        for j in range(n):
            k=(j+1)%n
            u=i/m;s=(i+1)/m
            v=(j%(n//2))/(n//2);t=v+2/n
            face([A[j],A[k],B[k],B[j]],'sky'+str(j//(n//2)),[(u,v),(u,t),(s,t),(s,v)])
    for i in [0,1]:
        P.start('sky'+str(i),765,135*i,1024,135*(i+1))
        x,y,z=surface(P.x,P.y+i)
        d=.003
        normal=np.array([(field(x+d,y,z)-field(x-d,y,z)),(field(x,y+d,z)-field(x,y-d,z)),(field(x,y,z+d)-field(x,y,z-d))])
        a,b,c=normal/np.maximum(np.linalg.norm(normal,axis=0),1.e-6)
        occ=P.sat(1-field(x+a*.251,y+b*.251,z+c*.251)/.237)
        s=.537+.237*c-.213*a-.098*b+.245*z-.31*occ
        P.base(P.gradient(s,[(0,'acacd0'),(.29,'bfc7e6'),(.49,'e3e0f0'),(.659,'fff5e7'),(.85,'fffff7'),(1,'fffef8')]))
        h=P.noise((x+z+y)*12,(x-z)*24+3*P.noise(x*4,y*3))
        P.light(h*5.7+1.8*P.noise(x*85,y*74+z*73),(1,.96,.9))
        P.finish()
def pierced(outer,holes,mat,project,shade,direction):
    # Exact cutouts in flat joinery. tessellator takes opposite winding for holes.
    from mathutils.geometry import tessellate_polygon
    pts=[];loops=[]
    for j,ring in enumerate([outer]+holes):
        verts=[Vector(project(p)) for p in ring]
        area=sum(p.x*q.y-p.y*q.x for p,q in zip(verts,verts[1:]+verts[:1]))
        if (area>0)==bool(j):
            verts.reverse();ring=ring[::-1]
        loops.append(verts);pts.extend(ring)
    for tri in tessellate_polygon(loops):
        a=[pts[i] for i in tri]
        face(a,mat,[shade(*project(p)) for p in a],direction)
def fitposts(R,crank):
    sockets=[]
    for s in [-1,1]:
        rings=[[(.638*s+x,y,z) for x,y in [(-w,-d),(w,-d),(w,d),(-w,d)]] for z,w,d in [(.627,.0825,.092),(1.588,.0825,.092),(1.719,.090,.11)]]
        A,B,C=rings;sockets.append(C)
        for i in range(4):
            j=(i+1)%4
            mat=['timber2','timber1','timber0','timber1'][i]
            face([B[i],B[j],C[j],C[i]],mat,[(.05,.16),(.95,.16),(.99,.02),(.01,.02)])
            if i%2==0:
                face([A[i],A[j],B[j],B[i]],mat,[(.05,1),(.95,1),(.95,.16),(.05,.16)])
            else:
                holes=[]
                if i==(1 if s<0 else 3):holes.append(R[0 if s<0 else -1])
                elif s>0:holes.append(crank[0])
                rim=[A[i],(A[i][0],0,.639),A[j],B[j],B[i]]
                pierced(rim,holes,mat,lambda p:(p[1],p[2]),lambda y,z:(.5+4.75*y,1-.873*(z-.627)),(1 if i==1 else -1,0,0))
    canopy(sockets)

def canopy(sockets):
    # curved front gable carved into the underside of the overhanging canopy
    L=.875; top=2.199; base=1.719
    ridge=[(L*(j/3-1),0,top) for j in range(7)]
    facias=[]
    for s in [-1,1]:
        eave=[];lower=[];joist=[]
        for j in range(15):
            x=L*(j/7-1);k=j%2
            lift=.211*exp(-(x/.359)**2) if s<0 else 0
            y=.588-.044*(1-k)
            z=1.795+.017*(1-k)+.008*sin(4*j)+lift
            eave.append((x,s*y,z));lower.append((x,s*(y-.013),z-.067))
            joist.append((x,-.473 if s<0 else .162,1.777+lift*.905 if s<0 else 1.901))
        # fan the outer 14 scallop stations to the ridge
        for i in range(14):
            m=round((i+.5)*6/14)
            u0=i/14;u1=(i+1)/14
            face([ridge[m],eave[i],eave[i+1]],'roof',[(m/6,0),(u0,1-.045*(1-i%2)),(u1,1-.045*(i%2))],Z)
            if i<13 and m<round((i+1.5)*6/14):
                face([ridge[m],ridge[m+1],eave[i+1]],'roof',[(m/6,0),((m+1)/6,0),(u1,1-.045*(i%2))],Z)
            face([lower[i],lower[i+1],eave[i+1],eave[i]],'roof',[(u0,1),(u1,1),(u1,.96),(u0,.96)],(0,s,0))
            face([joist[i],joist[i+1],lower[i+1],lower[i]],'rail3',[(u0,0),(u1,0),(u1,1),(u0,1)],(0,0,-1))
        for j in [0,-1]:
            ax=-1 if j==0 else 1
            under=(ax*L,0,top-.067)
            face([ridge[j],eave[j],lower[j],under],'roof',[(.15,.88),(.85,.88),(.85,.99),(.15,.99)],(ax,0,0))
            face([under,lower[j],joist[j]],'rail3',[U,W,Q],(ax,0,0))
        facias.append(joist)
    A,B=facias
    for i in [0,-1]:
        ax=-1 if not i else 1
        under=(ax*L,0,top-.067)
        face([under,A[i],B[i]],'rail1',[V,W,Q],(ax,0,0))
    # rigid wooden fascia. Its two bottom corners are pulled up at the ends.
    a=[(-L,-.473,base+.036),(-.746,-.473,base),(.746,-.473,base),(L,-.473,base+.036)]
    b=[(x,.162,z) for x,y,z in a]
    front=A+a[::-1];back=B+b[::-1]
    face(front,'gable',[(.5+x/(2*L),1-(z-base)/.249) for x,y,z in front],(0,-1,0))
    face(back,'rail0',[(.5+x/(2*L),1-(z-base)/.185) for x,y,z in back],Y)
    for i in [0,-1]:
        s=-1 if not i else 1
        face([A[i],B[i],b[i],a[i]],'rail3',quad,(s,0,0))
    for i in [0,2]:face([a[i],a[i+1],b[i+1],b[i]],'rail1',quad,(0,0,-1))
    pierced([a[1],a[2],b[2],b[1]],sockets,'rail1',lambda p:p[:2],lambda x,y:(.5+x/1.5,(y+.474)/.637),(0,0,-1))
