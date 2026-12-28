"""Loft and stitch low-poly panels. Coordinates in metres, Z up."""
import bpy, math, numpy as np
from mathutils import Vector
from math import cos,sin,pi,sqrt
from collections import defaultdict
V=[]; W=[]; F=[]; borders={}; sizes={}; pieces=defaultdict(int)
def vertex(pos,bone):
    V.append(Vector(pos))
    if type(bone)==str: bone={bone:1}
    W.append({b:a for b,a in bone.items() if a>0})
    return len(V)-1
def mix(a,b,f):
    return {a:1-f,b:f}
def patch(k,w,h,light=False):
    global key,lamp
    key=k
    lamp=light
    sizes[key]=(w,h)
def tri(a,b,c,u,v,w):
    if len({a,b,c})<3:return
    F.append([key,[a,b,c],[u,v,w],lamp])
    pieces[key]+=1
def quad(a,b,c,d,p,q,r,s):
    if (V[a]-V[c]).length_squared <= (V[b]-V[d]).length_squared:
        tri(a,b,c,p,q,r);tri(c,d,a,r,s,p)
    else:
        tri(a,b,d,p,q,s);tri(b,c,d,q,r,s)
def strip(rows,wrap=True,vs=None,us=None,omit=None):
    n=len(rows[0])
    if vs==None: vs=range(len(rows))
    if us==None: us=range(n+1)
    for i,(a,b) in enumerate(zip(rows,rows[1:])):
        for j in range(n if wrap else n-1):
            if omit and omit(i,j):continue
            k=(j+1)%n
            quad(a[j],a[k],b[k],b[j],(us[j],vs[i]),(us[j+1],vs[i]),(us[j+1],vs[i+1]),(us[j],vs[i+1]))
def cap(r,h,d,idx=None):
    n=len(r)
    if idx==None:
        idx=vertex(sum((V[i] for i in r),Vector())/n,W[r[0]])
    for j in range(n):
        a,b=r[j],r[(j+1)%n]
        if key in ('crown','lamp','stop'):
            axes=(0,1) if key=='crown' else (0,2)
            tri(a,b,idx,*[tuple(V[i][l] for l in axes) for i in [a,b,idx]])
        else:tri(a,b,idx,(j,h),(j+1,h),(j+.5,h+d))
    return idx
def sp(x,e):
    return math.copysign(abs(x)**e,x)
def loop(center,x,y,n,bone,e=1,ph=0):
    c=Vector(center);x=Vector(x);y=Vector(y)
    return [vertex(c+x*sp(sin(t),e)+y*sp(cos(t),e),bone) for t in ((i+ph)*pi*2/n for i in range(n))]
def lerp(a,b,t):
    return Vector(a).lerp(Vector(b),t)
def orient():
    adj=defaultdict(list)
    for i,(_,ids,_,_) in enumerate(F):
        for a,b in zip(ids,ids[1:]+ids[:1]):adj[tuple(sorted((a,b)))].append((i,a<b))
    nbr=defaultdict(list)
    for edge,lst in adj.items():
        if len(lst)!=2:
            print('bad edge',edge, [F[l[0]][0] for l in lst]); continue
        (i,a),(j,b)=lst
        nbr[i].append((j,a==b));nbr[j].append((i,a==b))
    done=set(); shells=[]
    for i in range(len(F)):
        if i in done:continue
        q=[i];flips={i:False}; done.add(i)
        vol=0
        for j in q:
            a,b,c=[V[p] for p in F[j][1]]
            vol+=a.dot(b.cross(c))*(-1 if flips[j] else 1)
            for k,r in nbr[j]:
                if k in done:
                    assert flips[k]==flips[j]^r
                    continue
                done.add(k);q.append(k);flips[k]=flips[j]^r
        for j in q:
            if flips[j]^(vol<0):F[j][1].reverse();F[j][2].reverse()
        shells.append(q)
    print('shells',len(shells),[(F[s[0]][0],len(s)) for s in shells])
    print('total',len(F),dict(pieces))
    return shells

def rider():
    # Cross sections from waistband over spine, scapulae, collar to neck.
    spec=[
    # y,z, halfwidth, depth y,z, spine influence
    (.375,1.008,.181,.136,.090,.05),
    (.331,1.069,.172,.114,.102,.37),
    (.314,1.091,.185,.115,.111,.61),
    (.284,1.107,.168,.100,.098,.79),
    (.218,1.157,.150,.087,.089,.97),
    (.135,1.211,.174,.093,.101,1),
    (.066,1.263,.204,.092,.109,1),
    (.006,1.303,.211,.090,.109,1),
    (-.049,1.345,.176,.079,.095,1),
    (-.084,1.375,.103,.065,.073,1),
    (-.090,1.394,.104,.068,.073,1),
    (-.108,1.417,.081,.057,.060,1),
    (-.124,1.437,.073,.060,.040,1)]
    body=[]
    for i,(y,z,r,d,h,s) in enumerate(spec):
        row=loop((0,y,z),(r,0,0),(0,d,h),12,mix('hips','spine',s),.86 if i<10 else 1)
        for j,k in enumerate(row):
            f=min(j,12-j)
            if i==0 and f in (1,2,3,4,5):
                V[k].z-=.055*sin(f*pi/6);V[k].y+=.036*sin(f*pi/6)
                W[k]=mix('hips','thigh'+('R' if j<=6 else 'L'),.17)
            if i==0 and f==6:V[k].y-=.009;V[k].z+=.043
            if i in [6,7,8] and f in [2,3,4]:
                W[k]=mix('spine','arm'+('R' if j<=6 else 'L'),(.21,.46,.25)[i-6]*(1 if f==3 else .77))
                if i==7 and f==3: V[k].x*=.98
            # integrated speed hump
            if f<2 and 5<=i<=9:
                amp=(.008,.029,.05,.044,.003)[i-5]*(.9 if f==1 else 1)
                V[k].y+=amp*.68;V[k].z+=amp*.76
            if i>9: W[k]=mix('spine','head',[.12,.48,.86][i-10])
        body.append(row)
    patch('jacket',318,225)
    strip([[r[j%12] for j in range(-6,6)] for r in body],omit=lambda i,j:i in (6,7) and j in (2,3,8,9))
    # sleeve sockets
    for s,side in [(1,'R'),(-1,'L')]:
        def bj(i,j):return body[i][j*s%12]
        socket=[bj(7,2),bj(8,2),bj(8,3),bj(8,4),bj(7,4),bj(6,4),bj(6,3),bj(6,2)]
        arm(s,side,socket)
    # saddle seam runs between legs
    bridge=[vertex((0,y,z),'hips') for y,z in [(.266,.966),(.36,.923),(.45,.955)]]
    for s,side in [(1,'R'),(-1,'L')]:
        ring=[body[0][j*s%12] for j in range(7)]+bridge
        leg(s,side,[ring[(6-j)%10] for j in range(10)])
    helmet(body[-1])
    relax()
    tailor()
    contour()
def arm(s,side,socket):
    up='arm'+side;lo='fore'+side
    # Arm rows follow the arm from its armhole over the deltoid to the bent elbow.
    rows=[socket]
    # j0 back (y+ z+), j2 toward neck (-y+z), j4 front, j6 bottom
    # vector to j2 rotates toward outside as we round the shoulder
    data=[
    (.222,-.029,1.308, (.030,-.058,.068),(.001,.070,.061),.66,0),
    (.252,-.052,1.28, (.070,-.037,.043),(-.007,.083,.021),.91,0),
    (.275,-.077,1.242, (.071,-.027,.034),(-.010,.077,-.017),1,0),
    (.291,-.093,1.206, (.066,-.018,.032),(-.006,.062,-.031),1,0),
    (.323,-.122,1.16, (.057,-.014,.028),(-.005,.054,-.036),1,.03),
    (.350,-.145,1.119, (.057,-.009,.023),(-.004,.053,-.036),1,.18),
    (.365,-.17,1.092, (.064,.002,.014),(.006,.046,-.050),1,.47),
    (.363,-.204,1.076, (.065,.007,.008),(.005,.035,-.056),1,.79),
    (.360,-.232,1.064, (.065,-.006,.003),(.002,.027,-.063),1,.95),
    (.357,-.252,1.054, (.070,-.011,.001),(.000,.032,-.067),1,1),
    (.345,-.315,1.026, (.062,-.009,.002),(-.001,.025,-.056),1,1),
    
    (.335,-.359,1.006, (.051,-.006,.002),(-.002,.02,-.048),1,1),
    (.334,-.386,.998, (.050,-.004,0),(0,.024,-.042),1,1)]
    for i,(x,y,z,t,b,p,q) in enumerate(data):
        # orthogonalize across sleeve; rotate back vector into triceps and then elbow
        t,b=Vector(t),Vector(b)
        if i>=1 and i<=7:
            size=b.length
            b=(b-t.project(t)*b.dot(t)/t.length_squared).normalized()*size
        t.x*=s;b.x*=s
        rows.append(loop((s*x,y,z),t,b,8,mix('spine',up,p) if p<1 else mix(up,lo,q),.9))
    # Seam on inside arm
    patch('sleeve'+side,144,201)
    strip([r[6:]+r[:6] for r in rows],vs=list(range(12))+[13,14])
    glove(s,side,rows[-1])
def glove(s,side,opening):
    # sculpted knuckles wrapping the grip, thumb on underside
    bone='fore'+side
    rows=[[opening[(4-i)%8] for i in range(8)]]
    for j in (3,4,5):
        V[opening[j]].y+=.012
    for upper,lower,width in [
        ((-.426,1.035),(-.412,1.006),.058),
        ((-.466,1.015),(-.435,.996),.061),
        ((-.485,.974),(-.449,.972),.060),
        ((-.471,.936),(-.441,.946),.055),
        ((-.443,.919),(-.427,.940),.051)]:
        row=[]
        for j in range(8):
            t=sp(cos(j*pi/4),.36)
            dx=width*sp(sin(j*pi/4),.45)
            y=(upper[0]+lower[0]+(upper[0]-lower[0])*t)*.5
            z=(upper[1]+lower[1]+(upper[1]-lower[1])*t)*.5
            row.append(vertex((s*(.339+dx),y+dx*.16,z-dx*.10),bone))
        rows.append(row)
    patch('glove'+side,110,89)
    strip(rows)
    cap(rows[-1],5,1,vertex((s*.339,-.424,.928),bone))
def leg(s,side,opening):
    hi='thigh'+side;lo='shin'+side
    rows=[opening]
    # Over haunch into thigh, knee armour, shin and boot
    data=[
    (.115,.346,.974,.092,.040,-.080,.057,.46,0),
    (.146,.248,.941,.097,.032,-.029,.089,.81,0),
    (.178,.157,.925,.093,.031,-.006,.099,.98,0),
    (.208,.066,.895,.084,.024,-.018,.093,1,0),
    (.230,-.001,.874,.078,.018,-.021,.084,1,.06),
    (.241,-.032,.867,.079,.012,-.037,.082,1,.20),
    (.250,-.061,.85,.087,.004,-.075,.063,1,.49),
    (.246,-.044,.808,.080,.001,-.087,.005,1,.78),
    (.241,-.012,.771,.069,-.003,-.066,-.033,1,.96),
    (.237,.008,.741,.070,-.004,-.060,-.041,1,1),
    (.232,.026,.723,.075,-.005,-.063,-.045,1,1),
    (.221,.092,.636,.068,-.004,-.053,-.042,1,1),
    (.213,.145,.565,.054,-.002,-.046,-.036,1,1),
    (.211,.166,.539,.058,0,-.049,-.029,1,1),
    (.209,.184,.51,.058,0,-.066,-.012,1,1),
    (.208,.161,.478,.065,0,-.106,-.006,1,1),
    (.207,.153,.451,.066,0,-.126,-.004,1,1),
    (.207,.155,.421,.066,0,-.128,-.004,1,1),
    (.207,.155,.404,.062,0,-.122,-.003,1,1)]
    for i,(x,y,z,r,d,l,h,p,q) in enumerate(data):
        row=loop((s*x,y,z),(s*r,d,0),(0,l,h),10,mix('hips',hi,p) if p<1 else mix(hi,lo,q),.65 if i>=14 else .91)
        if i in (5,6,7):
            for j in [9,0,1]:
                V[row[j]].y-=.011;V[row[j]].z+=.004
        if i==0:
            for j in (7,8): V[row[j]].x+=s*.013
        if 3<=i<=9:
            y0,z0=[(.120,.818),(.101,.810),(.085,.796),(.073,.782),(.071,.766),(.077,.749),(.087,.728)][i-3]
            V[row[5]].y=y0;V[row[5]].z=z0
            for j in (4,6):
                V[row[j]].y=y0-.021+.006*(1 if j==4 else -1);V[row[j]].z=z0+.008
        rows.append(row)
    patch('leg'+side,174,305)
    strip([r[7:]+r[:7] for r in rows])
    cap(rows[-1][7:]+rows[-1][:7],len(rows)-1,1.3)
def helmet(opening):
    front=[];back=[];coords=[]
    # local coordinates of contours on the painted face study, from chin to crown.
    # py, half width, centreline Y, temple Y, rear Y, rear lift
    table=[
        (1222,149,-.318,-.283,-.212,.030),
        (1120,269,-.355,-.248,-.066,.038),
        (1022,355,-.357,-.215,-.027,.039),
        (973,382,-.317,-.204,-.016,.035),
        (852,436,-.319,-.191,-.011,.020),
        (775,459,-.330,-.188,-.009,.010),
        (681,475,-.313,-.185,-.006,.003),
        (584,480,-.314,-.183,-.014,0),
        (475,472,-.333,-.183,-.021,0),
        (350,447,-.343,-.183,-.034,0),
        (313,436,-.350,-.183,-.039,0),
        (197,373,-.326,-.182,-.056,0),
        (91,271,-.286,-.181,-.084,0),
        (32,135,-.234,-.180,-.128,0)]
    for i,(py,width,nose,side,occ,lift) in enumerate(table):
        z=1.755-(py-5)*.000268
        a=[];b=[];uv=[]
        for j in range(-6,7):
            f=abs(j)
            # additional loops for the nose, cheek planes, inset eye sockets, and the fringe
            u=([0,.20,.41,.61,.79,.932,1] if i not in range(4,9) else [0,.135,.396,.587,.766,.921,1])[f]
            x=math.copysign(width*u,j)
            y=side+(nose-side)*(1-u*u)**(.49 if i<4 or i>=9 else .66)
            if i==5:y+=[-.008,.008,-.002,-.003,.008,.014,0][f]
            if i in (6,7):y+=[-.004,.003,.006,.000,.004,.010,0][f]
            yy=py
            if i==7:
                yy+=[49,4,-42,-54,-37,-25,0][f] if j<0 else [49,11,-65,-40,-36,-16,0][f]
                if f<=4:y-=.014
            if i==8 and f<5:y-=(.002 if j in (-3,2) else .012)
            if i in (2,3,9,10):
                yy+=(-1 if i<4 else 1)*u**3*(195 if i<4 else 124)
            if i==1: yy-=u**3*167
            if i==0:yy-=u**3*64
            if i==4:yy-=u**3*122
            if i==5:yy-=u**3*76
            if i==6:yy-=u**3*34
            if i==8:yy+=u**3*37
            if i==11:yy+=u**3*97
            if i==12:yy+=u**3*46
            if i==13:yy+=u**2*18
            a.append(vertex((x*.000299,y,z-(yy-py)*.000268),'head'))
            uv.append((627+x,yy))
        front.append(a)
        coords.append(uv)
        for j in range(-4,5):
            if abs(j)==4:b.append(a[0 if j<0 else -1]);continue
            t=j*pi/8
            q=cos(t)
            b.append(vertex((width*.000299*sin(t),side+(occ-side)*q,z+lift*q+(V[a[0]].z-z)*(1-q)),'head'))
        if i==0:
            for j in range(-3,4):
                x,y,z=[(0,-.039,1.495),(.071,-.061,1.488),(.090,-.133,1.470),(.073,-.228,1.459)][abs(j)]
                V[b[j+4]]=Vector((x if j>0 else -x,y,z))
        if i==1:
            for j in range(-3,4):
                x,y,z=[(0,-.016,1.512),(.078,-.035,1.501),(.110,-.101,1.491),(.111,-.189,1.486)][abs(j)]
                V[b[j+4]]=Vector((x if j>0 else -x,y,z))
        if i==2:
            for j in range(-3,4):
                x,y,z=[(0,-.009,1.523),(.070,-.030,1.517),(.109,-.081,1.508),(.119,-.151,1.503)][abs(j)]
                V[b[j+4]]=Vector((x if j>0 else -x,y,z))
        if i==3:
            for j in range(-3,4):
                x,y,z=[(0,-.004,1.537),(.067,-.018,1.545),(.113,-.065,1.543),(.127,-.134,1.538)][abs(j)]
                V[b[j+4]]=Vector((x if j>0 else -x,y,z))
        back.append(b)
    patch('portrait',247,296)
    for k in range(len(front)-1):
        for j in range(12):
            quad(front[k][j],front[k][j+1],front[k+1][j+1],front[k+1][j],coords[k][j],coords[k][j+1],coords[k+1][j+1],coords[k+1][j])
    patch('helm',201,167)
    strip(back,False,vs=[0,.85,1.6,2.2,2.9,3.65,4.45,5.33,6.23,7.02,7.48,8.65,9.68,10.45],us=list(range(-4,5)))
    top=front[-1]+back[-1][-2:0:-1]
    patch('crown',64,36)
    cap(top,0,1,vertex((0,-.181,1.75244140625),'head'))
    # Chin to collar. Reduce 20 edges to 12 beneath the shell.
    patch('rim',152,35)
    lower=front[0]+back[0][-2:0:-1]
    # connect loop around throat to back of the chin
    pad=opening
    # loop direction from back to right; jaw indices 16,15,...,0,19,.. 
    out=[lower[(16-j)%20] for j in range(20)]
    # Side edge of chin must reach smoothly past throat.

    for i in range(12):
        start=round(i*20/12);end=round((i+1)*20/12)
        a=i+1 if i<11 else 0
        for j in range(start,end-1):
            tri(pad[i],out[j],out[j+1],(i,1),(j*.6,2),((j+1)*.6,2))
        quad(pad[i],out[end-1],out[end%20],pad[a],(i,1),((end-1)*.6,2),(end*.6,2),(i+1,1))
def atlas():
    # pack rectangular charts with gutters on all four sides
    uv={}
    for k,idx,p,l in F:
        uv.setdefault(k,[]).extend(p)
    for k,p in uv.items():
        a=np.array(p)
        borders[k]=a.min(axis=0),np.maximum(np.ptp(a,axis=0),1e-6)
    def fit(scale):
        dims={k:(round(w*scale)+11,round(h*scale)+11) for k,(w,h) in sizes.items()}
        boxes=[(0,0,1024,1024)]
        layout={}
        for k,(w,h) in sorted(dims.items(),key=lambda kv:-max(kv[1])):
            choices=[]
            for x,y,p,q in boxes:
                for a,b,swap in [(w,h,False),(h,w,True)]:
                    if a<=p and b<=q:
                        choices.append((min(p-a,q-b),max(p-a,q-b),y,x,a,b,swap))
            if not choices:return None
            _,_,y,x,a,b,swap=min(choices)
            layout[k]=(x+5.5,y+5.5,w-11,h-11,swap)
            new=[]
            for u,v,p,q in boxes:
                if u>=x+a or v>=y+b or u+p<=x or v+q<=y:new.append((u,v,p,q));continue
                if x>u:new.append((u,v,x-u,q))
                if y>v:new.append((u,v,p,y-v))
                if x+a<u+p:new.append((x+a,v,u+p-x-a,q))
                if y+b<v+q:new.append((u,y+b,p,v+q-y-b))
            boxes=[]
            for m,(u,v,p,q) in enumerate(new):
                if not any(u>=i and v>=j and u+p<=i+s and v+q<=j+t and (p*q<s*t or n<m) for n,(i,j,s,t) in enumerate(new) if n!=m):
                    boxes.append((u,v,p,q))
        return layout
    for f in range(160,15,-1):
        layout=fit(f*.01)
        if layout:break
    print('atlas scale',f,'utilization',sum(w*h for x,y,w,h,s in layout.values())/1024**2)
    return layout
def st(k,uv,layout):
    x,y,w,h,swap=layout[k]
    p,d=borders[k]
    a=(np.array(uv)-p)/d*(w,h)
    if swap:a=a[:,::-1]
    return a+(x,y)

def build_objects(layout,material):
    objs=[]
    for l,name,mat in [(False,'frame','solid'),(True,'frame-light','lit_shine')]:
        subset=[f for f in F if f[-1]==l]
        if not subset:continue
        used=sorted(set(j for f in subset for j in f[1]))
        keys={j:i for i,j in enumerate(used)}
        m=bpy.data.meshes.new(name)
        m.from_pydata([V[i] for i in used],[],[[keys[i] for i in f[1]] for f in subset])
        m.update()
        attr=m.uv_layers.new(name='UVMap')
        uv=np.vstack([st(f[0],f[2],layout) for f in subset])/1024
        uv[:,1]=1-uv[:,1]
        attr.data.foreach_set('uv',np.ascontiguousarray(uv,dtype='f').ravel())
        o=bpy.data.objects.new(name,m)
        bpy.context.scene.collection.objects.link(o)
        for b in material[0].data.bones:
            g=o.vertex_groups.new(name=b.name)
            for i in used:
                if b.name in W[i]:g.add([keys[i]],W[i][b.name],'REPLACE')
        mod=o.modifiers.new('rider','ARMATURE')
        mod.object=material[0]
        o.parent=material[0]
        me=bpy.data.materials.new(mat)
        me.use_nodes=True
        tex=me.node_tree.nodes.new('ShaderNodeTexImage')
        tex.image=material[1]
        me.node_tree.nodes.active=tex
        me.node_tree.links.new(tex.outputs[0],me.node_tree.nodes.get('Principled BSDF').inputs[0])
        m.materials.append(me)
        for p in m.polygons:p.use_smooth=True
        objs.append(o)
    return objs
def check():
    from mathutils.bvhtree import BVHTree
    import collections
    tris=[f[1] for f in F]
    tree=BVHTree.FromPolygons(V,tris,all_triangles=True)
    pair=collections.defaultdict(list)
    for a,b in tree.overlap(tree):
        if a>=b or set(tris[a])&set(tris[b]):continue
        k,h=F[a][0],F[b][0]
        pair[k,h].append((F[a][2][0],F[b][2][0]))
    for key,ls in pair.items(): print('cross',key,len(ls),ls[:5])
    print('short',[(f[0],f[2][0]) for f in F if min((V[f[1][i]]-V[f[1][i-1]]).length for i in range(3))<.00799][:22])

def relax():
    nbr=defaultdict(set)
    for k,idx,uv,l in F:
        for a,b in zip(idx,idx[1:]+idx[:1]):
            nbr[a].add(b);nbr[b].add(a)
    for t in range(7):
        out={}
        for i,ns in nbr.items():
            x,y,z=V[i]
            f=0
            if .825<z<1.134 and y>.14 and abs(x)<.228:f=.38 if t<3 else .06
            if 1.156<z<1.40 and .118<abs(x)<.296 and y<.12:f=.48 if t<3 else .08
            if .717<z<.88 and y<.12 and abs(x)>.13:f=.29 if t<3 else 0
            if f:out[i]=V[i].lerp(sum((V[j] for j in ns),Vector())/len(ns),f)
        for i,p in out.items():V[i]=p
def tailor():
    def edit(k,changes,side=1):
        for part,idx,uv,l in F:
            if k!=part:continue
            for q,i in zip(uv,idx):
                u,v=q
                if k=='jacket':u=abs(u-6)
                if v not in changes or u>=len(changes[v]):continue
                val=changes[v][u]
                if val==None:continue
                x,y,z=val
                V[i]=Vector(((1 if V[i].x>=0 else -1)*x/1000,y/1000,z/1000))
    edit('jacket',{
      0:[(0,510,1021),(97,489,1019),(164,445,1014),(190,373,1012),(166,303,1016),(98,254,1023),(0,235,1017)],
      1:[(0,474,1149),(95,459,1136),(154,413,1110),(172,349,1079),(132,286,1053),(71,241,1040),(0,211,1036)],
      2:[(0,442,1194),(97,423,1189),(159,378,1152),(167,330,1104),(143,273,1080),(78,219,1061),(0,188,1049)],
      3:[None,None,None,None,None,(79,190,1071),(0,169,1056)]})
    for side in 'RL':
        edit('leg'+side,{
        0:[(0,455,931),(0,355,914),(0,271,966)],
        1:[(66,368,911),(48,306,934),(54,259,971),(102,226,1004),(163,247,1004),(196,317,975),(196,395,947),(163,453,940),(91,471,924),(51,451,919),(66,368,911)],
        2:[(91,250,892),(79,202,938),(100,183,981),(147,188,1008),(207,214,994),(233,258,958),(232,311,910),(194,339,889),(145,339,878),(107,302,877),(91,250,892)]})
# All chassis stations are laid out at the bind positions of the original hubs.
def bike():
    mainframe()
    nose()
    for s,side in [(-1,'L'),(1,'R')]:
        fairing(s,side)
        gear(s,side)
        patch('peg'+side,46,29)
        pegs=[loop((s*x,.222,.389),(0,.038,0),(0,0,.016),4,'frame',.57,.5) for x in (.142,.262)]
        strip(pegs)
        cap(pegs[0],0,-.25);cap(pegs[-1],1,.25)
    pipe()
    bracket()
def mainframe():
    # integrated engine, monocoque, tank, saddle, and rear cowl
    # y, deck z, upper beam width, side keyline z, crank width, keel z
    rows=[]
    for i,(y,top,w,h,b,z) in enumerate([
        (-.462,.973,.060,.903,.051,.830),
        (-.376,.986,.113,.829,.092,.715),
        (-.298,1.012,.134,.799,.108,.471),
        (-.237,1.027,.151,.768,.144,.369),
        (-.128,1.036,.153,.748,.156,.329),
        (-.012,1.027,.148,.728,.136,.333),
        (.088,.988,.116,.690,.128,.342),
        (.149,.953,.086,.694,.103,.376),
        (.190,.933,.078,.727,.098,.514),
        (.241,.918,.078,.755,.079,.682),
        (.32,.908,.071,.786,.076,.747),
        (.427,.912,.077,.821,.075,.783),
        (.51,.938,.115,.836,.086,.804),
        (.566,.968,.117,.876,.092,.816),
        (.637,.983,.108,.889,.094,.842),
        (.77,1.019,.101,.923,.086,.885),
        (.913,1.038,.093,.979,.071,.948),
        (.958,1.038,.077,.994,.062,.966)]):
        points=[(0,top),(.72*w,top-.009),(w,top-(top-h)*.32),(.96*w,h+.012),(.94*b,h-.009),(b,z+(h-z)*.31),(.75*b,z+.007),(0,z)]
        if 6<=i<=11:
            # leg recesses on the sides of the spine
            for j in [1,2,3]:points[j]=(points[j][0]*(.87 if i<10 else .77),points[j][1])
        r=[vertex((x,y,z),'frame') for x,z in points]+[vertex((-x,y,z),'frame') for x,z in points[-2:0:-1]]
        rows.append(r[7:]+r[:7])
    patch('bikeBody',282,240)
    strip(rows)
    cap(rows[0],0,-.86)
    patch('stop',60,38,True)
    cap(rows[-1],17,1.1,vertex((0,.970,1.009),'frame'))
def nose():
    # faceted brow rolls into the windscreen
    rows=[]
    for y,top,wide,mid,under in [(-.944,.986,.080,.947,.907),(-.905,1.012,.106,.952,.865),(-.809,1.076,.136,.973,.786),(-.728,1.115,.151,.945,.762),(-.659,1.126,.147,.921,.764),(-.601,1.101,.120,.903,.796),(-.542,1.046,.083,.929,.826),(-.467,1.003,.063,.951,.894)]:
        pts=[(0,top),(wide*.71,top-.006),(wide,mid+.026),(wide*.94,mid-.023),(wide*.73,under+.009),(0,under)]
        r=[vertex((x,y,z),'fork') for x,z in pts]+[vertex((-x,y,z),'fork') for x,z in pts[-2:0:-1]]
        rows.append(r[5:]+r[:5])
    patch('bikeCowl',194,144)
    strip(rows)
    cap(rows[-1],7,.63)
    patch('lamp',71,40,True)
    cap(rows[0],0,-1,vertex((0,-.952,.945),'fork'))
    patch('screen',100,91)
    rows=[]
    for y,z,r,t in [(-.667,1.142,.091,.015),(-.650,1.161,.106,.020),(-.568,1.247,.120,.019),(-.538,1.269,.104,.014)]:
        row=[]
        for a,b in [(-1,0),(-.74,-.95),(0,-1.7),(.74,-.95),(1,0),(.74,.11),(0,-.46),(-.74,.11)]:
            row.append(vertex((a*r,y+b*t,z-.021*a*a),'fork'))
        rows.append(row)
    strip(rows)
    for row,j,d in [(rows[0],0,-.38),(rows[-1],3,.38)]:
        for m in range(3):
            quad(row[m],row[m+1],row[7-m],row[(8-m)%8],(m,j),(m+1,j),(m+1,j+d),(m,j+d))
        tri(row[3],row[4],row[5],(3,j),(4,j),(3,j+d))
    patch('fender',106,131)
    rows=[]
    for a in [math.degrees(math.asin((.74-1.03076171875)/.400)),-30,-7,21,34]:
        t=a*pi/180
        rows.append([vertex((x*(1.095 if a==21 else 1),-.74+r*sin(t),.33+r*cos(t)),'fork') for x,r in [(-.063,.369),(-.052,.390),(0,.400),(.052,.390),(.063,.369),(.048,.357),(0,.365),(-.048,.357)]])
    strip(rows);cap(rows[0],0,-.28);cap(rows[-1],4,.28)
def fairing(s,side):
    # perimeter of swept fairing, sculpted lateral ridge
    profile=[
    (-.598,.880,.184),(-.509,.907,.206),(-.307,.937,.231),(-.163,.915,.214),(-.128,.868,.191),
    (-.156,.788,.194),(-.071,.689,.195),(-.017,.597,.187),(-.177,.520,.194),
    (-.267,.414,.178),(-.322,.430,.166),(-.345,.566,.187),(-.435,.748,.205)]
    rows=[]
    for frac,offset in [(1,-.042),(1,-.014),(.90,.002),(.62,.021)]:
        row=[]
        for i,(y,z,x) in enumerate(profile):
            # ridge progresses at a different rate around the nose
            cy,cz=-.286,.751
            xx=x+offset if frac<1 or offset>-.03 else max(x+offset,.158 if i<9 else .136)
            if i in (4,5):xx-=max(0,(1-frac))*.04
            row.append(vertex((s*xx,cy+(y-cy)*frac,cz+(z-cz)*frac),'frame'))
        rows.append(row)
    patch('trim'+side,132,32)
    strip(rows[:2])
    patch('fin'+side,195,181)
    # use profile coordinates for painted side panels
    def uv(i):return tuple(V[i][1:])
    for a,b in zip(rows[1:],rows[2:]):
        for i in range(len(a)):
            ix=[a[i-1],a[i],b[i],b[i-1]]
            quad(*ix,*map(uv,ix))
    for r,index,kt in [(rows[3],.226,'fin'),(rows[0],.162,'inner')]:
        if kt=='inner':patch('inner'+side,88,74)
        c=vertex((s*index,-.286,.751),'frame')
        for i in range(len(r)):
            t=[r[i-1],r[i],c]
            tri(*t,*map(uv,t))
def gear(s,side):
    patch('fork'+side,71,163)
    rows=[]
    for y,z,r in [(-.755,.30350,.032),(-.741,.334,.042),(-.707,.415,.033),(-.617,.625,.033),(-.608,.646,.038),(-.480,.942,.033)]:
        rows.append(loop((s*.106,y,z),(s*r,0,0),(0,r*.92,-r*.39),6,'fork'))
    strip(rows);cap(rows[0],0,-.54);base=rows[-1]
    patch('swing'+side,77,160)
    rows=[]
    for x,y,z,r,d in [(.125,.158,.478,.013,.042),(.119,.235,.446,.021,.051),(.118,.420,.407,.022,.052),(.112,.688,.334,.026,.0429),(.112,.732,.3231,.021,.032)]:
        rows.append(loop((s*x,y,z),(s*r,0,0),(0,0,d),6,'frame',.66))
    strip(rows);cap(rows[0],0,-.44);cap(rows[-1],4,.5)
    patch('bar'+side,52,137)
    rows=[[base[(3+i)%6] for i in range(6)]]
    rows.append(loop((s*.12,-.456,.974),(-s*.016,0,.020),(0,-.024,.007),6,'fork'))
    for x,y,z,r in [(.158,-.448,.984,.019),(.267,-.432,.98,.022),(.403,-.409,.962,.019),(.418,-.407,.960,.018)]:
        rows.append(loop((s*x,y,z),(0,0,r),(0,-r,0),6,'fork'))
    strip(rows);cap(rows[-1],5,.45)
    patch('mirror'+side,76,77)
    rows=[]
    for x,y,z,w,d in [(.242,-.439,1.011,.014,.014),(.270,-.459,1.052,.013,.012),(.355,-.464,1.124,.012,.012),(.365,-.466,1.136,.035,.020),(.464,-.462,1.171,.039,.019),(.47509765625,-.460,1.177,.027,.014)]:
        rows.append(loop((s*x,y,z),(-s*w*.62,0,w*.81) if x<.37 else (0,0,w),(0,d,0),6,'fork',.53))
    strip(rows);cap(rows[0],0,-.38);cap(rows[-1],5,.43)
def pipe():
    patch('pipe',103,245)
    rows=[]
    for x,y,z,r,h in [
        (.141,-.187,.338,.025,.024),(.149,-.127,.31702,.028,.026),(.163,.088,.3221,.031,.031),
        (.184,.255,.338,.034,.030),(.213,.415,.383,.045,.040),(.226,.464,.405,.062,.071),
        (.230,.818,.512,.060,.077),(.228,.882,.529,.058,.072),(.225,.944,.539,.048,.056),
        (.225,.956,.542,.036,.042),(.225,.920,.534,.032,.037)]:
        rows.append(loop((x,y,z),(r,0,0),(0,-.25*h,h),8,'frame',.78))
    V[rows[1][4]].z=.291015625
    strip(rows);cap(rows[0],0,-.4);cap(rows[-1],10,.7)
def bracket():
    patch('tag',91,76)
    rows=[]
    for y,z,w,d in [(.826,.905,.023,.017),(.929,.777,.021,.016),(.961,.738,.079,.013),(1.0537109375-.012*2**(-.205),.584,.080,.012)]:
        rows.append(loop((0,y,z),(w,0,0),(0,d,d*.62),4,'frame',.41,.5))
    strip(rows);cap(rows[0],0,-.22);cap(rows[-1],3,.24)

def contour():
    pointmap=defaultdict(dict)
    for part,idx,uv,l in F:
        for q,i in zip(uv,idx):pointmap[part][q]=i
    # Shape the neck-to-helmet rebate and allow the padded neck roll to compress
    for (u,v),i in pointmap['helm'].items():
        back=max(0,1-(abs(u)*.242)**2)
        if v<=2.2:
            V[i].z+=.022*back*(1-v/2.35)
            V[i].y-=.023*back*(1-v/3.6)
        f=back*max(.0,.63-v*.104)
        W[i]=mix('head','spine',f)
    for (u,v),i in pointmap['jacket'].items():
        if u==12:continue
        a=abs(u-6)
        back=max(0,1-(a*.425)**2)
        if v>=7:
            V[i].y+=back*[.014,.007,-.009,-.015,-.013,-.008][v-7]
            V[i].z+=back*[-.014,-.025,-.020,-.012,-.004,.005][v-7]
            if v>=9:
                W[i]=mix('spine','head',[.01,.07,.19,.38][v-9]*back+[.01,.17,.46,.86][v-9]*(1-back))
        if v in (2,3,4,5) and a>=4:
            V[i].z+=.036*max(0,1-abs(v-4)*.39)*(a-3)*.32
        if v==1 and a<3:V[i].z-=.016
    # weights across the deep hip crease and elbow
    for side in 'RL':
        for (u,v),i in pointmap['leg'+side].items():
            if v in (1,2,3):
                f=[.30,.64,.92][v-1]
                W[i]=mix('hips','thigh'+side,f)
            if v in (5,6,7,8,9):
                W[i]=mix('thigh'+side,'shin'+side,[.12,.32,.52,.69,.90][v-5])
        for (u,v),i in pointmap['sleeve'+side].items():
            if v in (5,6,7,8,9):
                W[i]=mix('arm'+side,'fore'+side,[.09,.28,.49,.71,.92][v-5])
