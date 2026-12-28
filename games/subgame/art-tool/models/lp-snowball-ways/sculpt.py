import bpy, math, struct, json
from math import sin,cos,pi,floor
import numpy as np
from palette import uv
tw=pi*2
class Part:
    def __init__(self,name,material,meshname=None):
        self.name,self.mat,self.id=name,material,meshname or name
        self.faces=[]
        self.v=[]
        self.tex=[]
        self.lookup={}
    def index(self,p):
        p=tuple(round(float(q),7) for q in p)
        if p not in self.lookup:
            self.lookup[p]=len(self.v)
            self.v.append(p)
        return self.lookup[p]
    def face(self,p,k,tx,flip=False):
        if flip:p,tx=p[::-1],tx[::-1]
        f=tuple(self.index(i) for i in p)
        assert len(f)==len(set(f)),p
        self.faces.append(f)
        self.tex.extend(uv(k,*t) for t in tx)
    def mesh(self):
        m=bpy.data.meshes.new(self.id)
        m.from_pydata(self.v,[],self.faces)
        m.update()
        layer=m.uv_layers.new(name='UVMap')
        layer.uv.foreach_set('vector',np.array(self.tex,'f').ravel())
        m.polygons.foreach_set('use_smooth',np.ones(len(m.polygons),bool))
        o=bpy.data.objects.new(self.name,m)
        bpy.context.scene.collection.objects.link(o)
        m.calc_loop_triangles()
        return o

def export(name,parts):
    # Serialize the tessellated Blender loops exactly once with a shared packed JPEG.
    js=dict(asset=dict(version='2.0',generator='Blender 5.1 | Firn'),scene=0,scenes=[dict(nodes=list(range(len(parts))))],
            nodes=[],meshes=[],materials=[],accessors=[],bufferViews=[],textures=[{'source':0}],images=[])
    binary=bytearray()
    def view(data,target=None):
        while len(binary)%4:binary.append(0)
        b=dict(buffer=0,byteLength=len(data),byteOffset=len(binary))
        if target:b['target']=target
        js['bufferViews'].append(b)
        binary.extend(data)
        return len(js['bufferViews'])-1
    def acc(data,typ):
        idx=typ=='SCALAR'
        arr=np.asarray(data,'<u2' if idx else '<f4')
        a=dict(bufferView=view(arr.tobytes(),34963 if idx else 34962),componentType=5123 if idx else 5126,count=len(arr),type=typ)
        if typ=='VEC3':
            a.update(min=arr.min(0).tolist(),max=arr.max(0).tolist())
        js['accessors'].append(a)
        return len(js['accessors'])-1
    mats={}
    for j,p in enumerate(parts):
        ob=p.mesh()
        me=ob.data
        if p.mat not in mats:
            mats[p.mat]=len(mats)
            js['materials'].append(dict(name=p.mat,doubleSided=True,pbrMetallicRoughness=dict(baseColorTexture={'index':0},metallicFactor=0,roughnessFactor=.75)))
        lut={};pos=[];norm=[];tc=[];inds=[]
        for tr in me.loop_triangles:
            for li in tr.loops:
                i=me.loops[li].vertex_index
                u,v=me.uv_layers.active.uv[li].vector
                key=(i,u,v)
                if key not in lut:
                    lut[key]=len(pos)
                    x,y,z=me.vertices[i].co
                    dx,dy,dz=me.vertices[i].normal
                    pos.append((x,z,-y))
                    norm.append((dx,dz,-dy))
                    tc.append((u,1-v))
                inds.append(lut[key])
        pr=dict(attributes=dict(POSITION=acc(pos,'VEC3'),NORMAL=acc(norm,'VEC3'),TEXCOORD_0=acc(tc,'VEC2')),indices=acc(inds,'SCALAR'),material=mats[p.mat])
        js['nodes'].append(dict(name=p.name,mesh=j))
        js['meshes'].append(dict(name=p.id,primitives=[pr]))
        print(name,p.name,len(inds)//3)
        bpy.data.objects.remove(ob,do_unlink=True)
        bpy.data.meshes.remove(me)
    js['images'].append(dict(name='Firn',mimeType='image/jpeg',bufferView=view(open('tmp/atlas.jpg','rb').read())))
    js['buffers']=[dict(byteLength=len(binary))]
    while len(binary)%4:binary.append(0)
    data=json.dumps(js,separators=(',',':')).encode()
    data+=b' '*(-len(data)%4)
    with open('out/'+name+'.glb','wb') as f:
        f.write(struct.pack('<4s4I',b'glTF',2,28+len(data)+len(binary),len(data),0x4e4f534a))
        f.write(data)
        f.write(struct.pack('<I4s',len(binary),b'BIN\0'))
        f.write(binary)
def ring(n,r,z,x=0,y=0,off=0):
    return [((i+off)/n,(x+sin(tw*(i+off)/n)*r,y-cos(tw*(i+off)/n)*r,z)) for i in range(n)]
def patch(o,a,b,k,v,w,count=1,shift=0,flip=False):
    # Stitch two successive closed contours of arbitrary valence.
    def at(row,i):
        t,p=row[i%len(row)]
        return t+i//len(row),p
    i=j=0
    while i<len(a) or j<len(b):
        t,p=at(a,i);s,q=at(b,j)
        h,r=at(a,i+1);l,f=at(b,j+1)
        tx=[(t,v)];ps=[p]
        if h<l+1e-6:
            ps.append(r);tx.append((h,v));i+=1
        if l<h+1e-6:
            ps.append(f);tx.append((l,w));j+=1
        tx.append((s,w));ps.append(q)
        base=floor(sum(a*count+shift for a,_ in tx)/len(tx))
        coords=[(max(0,min(1,t*count+shift-base)),y) for t,y in tx]
        part=o(base,coords) if callable(o) else o
        part.face(ps,k,coords,flip)
def fan(o,row,c,k,v,w,flip=False,count=1):
    for i,(t,p) in enumerate(row):
        s,q=row[(i+1)%len(row)]
        if i==len(row)-1:s+=1
        l=floor((s+t)*.5*count)
        u= t*count-l
        e= s*count-l
        o.face([p,q,c],k,[(u,v),(e,v),((e+u)*.5,w)],flip)
def bottom(o,row,k,mid=(.5,.06),dx=.29,dy=.03):
    o.face([p for t,p in row],k,[(mid[0]+dx*sin(tw*t),mid[1]-dy*cos(tw*t)) for t,p in row],True)
def lamp(go):
    hard=Part('hard','all_shine.001')
    lit=Part('hard-light','all_shine','hard.001')
    nb=12 if go else 8
    f=[]
    for j,(z,r) in enumerate([(-.42,.296),(-.388,.303),(-.319,.240),(-.295,.289)]):
        rr=ring(nb,r,z)
        f.append([(t,(x*(1+.032*cos(tw*t*4)),y*(1+.032*cos(tw*t*4)),zz)) for t,(x,y,zz) in rr])
    rows=[]
    for j,(z,r) in enumerate([(-.253,.302),(-.136,.362),(.016,.38),(.167,.361),(.265,.302)]):
        row=[]
        us=[0,.225,.45,.675,.90] if go else [0,.30,.60,.90]
        for l in range(4):
            for i,u in enumerate(us):
                angle=(l+u-.45)*pi*.5
                x,y=sin(angle),-cos(angle)
                if go:
                    r2=r if i not in (0,4) else r+.009
                else:
                    r2=[.259,.296,.3,.297,.269][j]/max(abs(x),abs(y))*(.911 if i in (0,3) else 1)
                row.append(((l+u)/4,(x*r2,y*r2,z)))
        rows.append(row)
    def turn(a,off):
        return [(t,(x*cos(off)-y*sin(off),y*cos(off)+x*sin(off),z)) for t,(x,y,z) in a]
    # Align ring starts with the front left glazing seam.
    f=[turn(a,-.45*pi/2) for a in f]
    bottom(hard,f[0],'foot',(.5,.024),.32,.021)
    for a,b,v,w in zip(f,f[1:],[.06,.19,.60],[.19,.60,.71]):
        patch(hard,a,b,'foot',v,w,4)
    patch(hard,f[-1],rows[0],'foot',.71,1,4)
    for a,b,v,w in zip(rows,rows[1:],[0,.236,.514,.796],[.236,.514,.796,1]):
        patch(lambda l,ts:hard if min(t[0] for t in ts)>.89 else lit,a,b,'green' if go else 'red',v,w,4)
    brim=turn(ring(16 if go else 12,.4,.302),-.45*pi/2)
    patch(hard,rows[-1],brim,'brim',0,.36,4)
    snow=[]
    for j,(n,z,r) in enumerate([(20 if go else 16,.376,.369),(20 if go else 16,.378,.46),(20 if go else 16,.464,.425),(12 if go else 8,.578,.222)]):
        row=[]
        for t,(x,y,_) in ring(n,r,z):
            a=t*tw
            h=.035*sin(7*a+1.4)+.017*cos(4*a+1)+.016*sin(3*a-.1)+.009*cos(9*a)
            rr=1+.035*sin(5*a)+.03*cos(3*a)-.27*h
            row.append((t,(x*rr,y*rr,z+h*[.74,1,.66,.22][j])))
        if j==1:
            rr=[]
            for i,(t,p) in enumerate(row):
                if (i%5 in (1,3) if go else i%2==1):
                    prev,nxt=row[i-1][1],row[(i+1)%len(row)][1]
                    for k,q in [(-1,prev),(1,nxt)]:
                        r=tuple(.79*a+.21*b for a,b in zip(p,q))
                        rr.append((t+k*.21/len(row),r))
                else:rr.append((t,p))
            row=sorted([(t%1,p) for t,p in rr])
        snow.append(turn(row,-.45*pi/2))
    for ax in range(2):
        mi=min(p[ax] for row in snow for t,p in row)
        ma=max(p[ax] for row in snow for t,p in row)
        for row in snow:
            for i,(t,p) in enumerate(row):
                v=list(p)
                v[ax]=(v[ax]-(ma+mi)/2)*.92/(ma-mi)
                row[i]=t,tuple(v)
    patch(hard,brim,snow[0],'brim',.36,1,4)
    for a,b,v,w in zip(snow,snow[1:],[0,.27,.56],[.27,.56,.81]):
        patch(hard,a,b,'snow',v,w)
    fan(hard,snow[-1],(.012,.009,.62),'snow',.81,1)
    return hard,lit
def post():
    soft=Part('soft','wax')
    wood=Part('hard','solid')
    lights=Part('hard-light','lit_shine','hard.001')
    drift=[]
    for j,(r,z) in enumerate([(.274,-.20118),(.418,-.038),(.337,.103)]):
        row=[]
        for t,(x,y,_) in ring(12,r,z):
            f=1+.036*sin(4*tw*t)+.052*cos(3*tw*t-.6) if j!=1 else 1+.016*cos(5*tw*t)-.013*sin(3*tw*t)
            row.append((t,(x*f-.006,y*.9788+.002645,z+(.035*sin(t*tw*4+1.56)+.024*cos(t*tw*3-1))*min(j,1))))
        drift.append(row)
    bottom(soft,drift[0],'mound',(.5,.045),.38,.031)
    for i in range(2):patch(soft,drift[i],drift[i+1],'mound',(.08,.28)[i],(.28,.63)[i])
    stem=[]
    for j,(r,z) in enumerate([(.163,.158),(.165,.208),(.132,.322),(.142,.44),(.114,.474),(.095,1.606),(.114,2.120),(.142,2.233)]):
        row=[]
        for i,(x,y) in enumerate([(-.71,-1),(.71,-1),(1,-.71),(1,.71),(.71,1),(-.71,1),(-1,.71),(-1,-.71)]):
            row.append((i//2*.25+(.194 if i%2 else 0),(r*x,r*y*(.67 if j==7 else .88 if j==6 else 1),z)))
        stem.append(row)
    # The swept braces share their last rectangle with the lintel.
    def rect(x,r,d,h):return [(i*.25,(x+r*a,d*b,h)) for i,(a,b) in enumerate([(-1,-1),(1,-1),(1,1),(-1,1)])]
    h=2.317
    base=rect(0,.235,.081,h)
    stem.append(base)
    patch(soft,drift[-1],[(i/8,stem[0][(i+1)%8][1]) for i in range(8)],'mound',.63,1)
    ts=[0,.087,.166,.263,.29,.62,.78,.868,1]
    for i in range(7):patch(wood,stem[i],stem[i+1],'stem',ts[i],ts[i+1],2)
    for i in range(4):
        a=stem[-2][2*i][1];b=stem[-2][2*i+1][1];c=stem[-2][(2*i+2)%8][1]
        q=base[i][1];r=base[(i+1)%4][1]
        u0=i%2*.5
        # Keep the clasp circular by projecting the flare onto the same face.
        wood.face([a,b,r,q],'stem',[(u0+.134,.868),(u0+.254,.868),(u0+.388,1),(u0,1)])
        wood.face([b,c,r],'stem',[(u0+.388,.868),(u0+.5,.868),(u0+.446,1)])
    def beamface(ps,ax,rev=False):
        if ax==1:tex=[(x/1.103+.5,(z-h)/.118) for x,y,z in ps]
        elif ax==0:tex=[(y*.63+.293,(z-h)/.147) for x,y,z in ps]
        else:tex=[(x/1.138+.5,(y+.081)*2.36) for x,y,z in ps]
        wood.face(ps,'beam',tex,rev)
    ends=[-.534,-.235,-.118,.118,.235,.534]
    top=2.433
    edge=[(x,y,top) for y in (-.081,.081) for x in (ends if y<0 else ends[::-1])]
    for s in (-1,1):
        ps=[(-.534,s*.081,h),(-.235,s*.081,h),(.235,s*.081,h),(.534,s*.081,h)]
        for i,(a,b) in enumerate([(0,1),(1,4),(4,5)]):
            beamface(ps[i:i+2]+[(ends[t],s*.081,top) for t in range(b,a-1,-1)],1,s==1)
        x=s*.534
        beamface([(x,-.081,h),(x,.081,h),(x,.081,top),(x,-.081,top)],0,s<0)
        x=s*.44
        peg=rect(x,.032,.032,h)
        lo,hi=sorted((s*.235,s*.534))
        outer=[(lo,-.081,h),(hi,-.081,h),(hi,.081,h),(lo,.081,h)]
        for i in range(4):
            j=(i+1)%4
            beamface([outer[i],outer[j],peg[j][1],peg[i][1]],2,True)
        # Eight-sided repeating panels. A small forged neck flows into the socket.
        def glob(r,z):
            return [(t,(x+sin(t*tw-pi/4)*r,-cos(t*tw-pi/4)*r,z)) for t,_ in ring(8,r,z)]
        rr=[glob(r,z) for r,z in [(.104,1.72),(.145,1.778),(.190,1.864),(.209,2.02),(.192,2.113),(.27,2.103),(.243,2.148),(.067,2.262)]]
        rr.append(peg)
        bottom(lights,rr[0],'amber',(.5,.042),.3,.03)
        for i,(a,b) in enumerate(zip([.062,.207,.37,.71],[.207,.37,.71,1])):
            patch(lights,rr[i],rr[i+1],'amber',a,b,4)
        for i,(a,b) in enumerate(zip([0,.13,.29,.777],[.13,.29,.777,1])):
            start=len(wood.tex)
            patch(wood,rr[i+4],rr[i+5],'shade',a,b,4)
            if i==2:
                cx,cy=uv('shade',.5,b)
                wood.tex[start:]=[(cx+(x-cx)*.295 if y==cy else x,y) for x,y in wood.tex[start:]]
    # Long asymmetric pillow of snow with a lobed lower edge
    rr=[]
    for i,(dx,z,d) in enumerate([(0,top,.081),(.036,2.424,.119),(-.020,2.529,.091)]):
        r=[]
        for j,(x,y,_) in enumerate(edge):
            h0=z+(0 if i==0 else .035*sin(j*2.27+1.1)+.019*cos(j*2.8))
            if i==2 and abs(x)>.51:h0=2.507+.012*sin(j*6.79)
            if i==2 and abs(x)<.2:h0=min(2.545,h0)
            r.append((j/12,(x+dx*x/.534,math.copysign(d*(.69 if i==2 and abs(x)>.51 else 1),y),h0)))
        rr.append(r)
    for j in range(2):patch(soft,rr[j],rr[j+1],'drift',[0,.29][j],[.29,.62][j],2)
    line=[(x,0,z) for x,z in zip([-.498,-.285,-.106,.121,.281,.509],[2.53,2.565,2.58211,2.56,2.578,2.544])]
    for s in (0,1):
        r=[p for _,p in rr[-1]]
        if s:r=r[6:][::-1]
        for i in range(5):
            ps=[r[i],r[i+1],line[i+1],line[i]]
            soft.face(ps,'drift',[(x/1.118+.5,.62 if y else 1) for x,y,z in ps],s)
    for i in (0,5):
        soft.face([rr[-1][i][1],rr[-1][11-i][1],line[i]],'drift',[(.25,.6),(.51,.6),(.38,.91)],not i)
    return soft,wood,lights

def powder():
    from palette import powfield
    soft=Part('powder','solid')
    shine=Part('hard-light','lit_shine','hard')
    nx=24;ny=103
    X,Y=np.meshgrid(np.linspace(-2.85,2.85,nx+1),np.linspace(-12.5,12.5,ny+1))
    Z=powfield(X,Y)
    Z=(Z+.06)*.579284/(Z.max()+.06)-.06
    def pt(i,j):
        x,y,z=X[j,i],Y[j,i],Z[j,i]
        e=(x/2.85)**5
        dx=e*.139*(1+sin(2.62*y+x*.59+.7*cos(y*1.8)))
        dy=(y/12.5)**9*.357*max(0,.611+.62*sin(x*3+y))
        return (x-dx,y-dy,z),(x/5.7+.5,y/25+.5)
    for j in range(ny):
        for i in range(nx):
            coords,st=zip(pt(i,j),pt(i+1,j),pt(i+1,j+1),pt(i,j+1))
            soft.face(coords,'powder',st)
    centers=[(1.70,0),(-1.59,-6.57),(-.11,-8.84),(.06,5.81),(1.40,2.36),(-2.14,-11.59),(.79,7.03),(-1.36,2.94),(-1.89,7.94),(1.49,5.94),(-2.17,10.26),(1.90,-7.36),(1.9,6.34),(.37,6.85),(-.59,-1.65),(-.96,-5.44),(.42,9.66),(.73,.24),(-1.05,4.55),(-1.90,-2.04),(-1.08,-9.28),(-1.13,-4.62)]
    for m,(cx,cy) in enumerate(centers):
        k='blue' if m%2==0 else 'gold'
        r=.183+.017*cos(3.6*m)
        base=.860-r*math.cos(.26*sin(7*m))
        local=Z[(abs(X-cx)<.44)&(abs(Y-cy)<.47)].max()
        if base-r<local+.026:
            r=(.860-local-.026)*.5
            base=.860-r
        tilt=.32+.12*sin(m)
        a=.26*sin(7*m)
        def vert(i,j,h):
            x=i*cos(a)-j*sin(a)
            z=i*sin(a)+j*cos(a)
            return (cx+x*r,cy+z*tilt*r-h, base+z*r+tilt*h),(.5+.49*i,.5+.49*j)
        rr=[]
        for i in range(12):

            ang=i*pi/6
            q=(1 if i%3==0 else .446)
            rr.append(vert(q*1.078*cos(ang),q*sin(ang),0))
        for i in range(12):
            for s in (-1,1):
                ps,ts=zip(rr[i],rr[(i+1)%12],vert(0,0,s*.047))
                shine.face(ps,k,ts,s<0)
    return soft,shine

def surface(part,k,points,holes,proj):
    # Constrained triangulation with holes. The rim contours are shared by both materials.
    from mathutils.geometry import delaunay_2d_cdt
    from mathutils import Vector
    outline=[]
    groups={}
    for i,b in enumerate(holes):
        ids=[]
        for p in b:
            groups[len(points)]=i
            ids.append(len(points))
            points.append(p)
        outline.append(ids)
    vs,ed,faces,orig,_,_=delaunay_2d_cdt([Vector(p[:2]) for p in points],[],outline,0,1e-6)
    assert len(vs)==len(points)
    for f in faces:
        ids=[orig[i][0] for i in f]
        if len(set(groups.get(i,-1) for i in ids))==1 and ids[0] in groups:continue
        ps=[points[i] for i in ids]
        part.face(ps,k,[proj(*p) for p in ps])

def ground(idx):
    from palette import bank_phase,lane_u
    land=Part('land','solid');stone=Part('hard','solid')
    # Positions preserve the collision shoulders. The tight cluster on the third tile
    # fans out slightly so the snow crowns meet the bank independently.
    formations=[
        [(11.40,8.326,1.02,.806),(10.34,-10.68,1.16,.872),(-10.82,4.34,.73,.633),(-12.45,10.84,.89,.732),(11.83,-1.14,.76,.657)],
        [(-11.976,9.51,1.15,.876),(12.91,9.59,.81,.676),(-12.08,5.63,.76,.655),(10.86,-4.51,.73,.63),(-11.891,2.25,1.35,.987)],
        [(11.45,9.22,1.02,.827),(12.01,8.11,1.31,.962),(12.48,7.04,.766,.672),(12.45,-9.75,.82,.686),(-12.449,8.59,.72,.615)]
    ][idx]
    heights=[1.520499,1.532091,1.405474]
    def vv(y):
        t=y/12
        return [y,-y+.28*sin(t*pi*2),y+1.07*sin(t*pi)][idx]
    def raw(x,y):
        s=1 if x>0 else -1
        a=y*pi/12
        b=abs(x)-8.16-bank_phase(x,vv(y))
        edge=math.exp(-((abs(y)-12)/1.5)**2)
        u=.444+.156*sin(2*a-1.4*s+.55*idx)+.085*cos(.76*x+3*a-.56*idx)+.042*cos(x*2+a*4+1.71*idx)
        u=u*(1-edge)+(.533 if s>0 else .307)*edge
        h=1.076+.252*sin(a*2+s*.84+.83*idx)+.142*sin(a*4-.38*s+1.28*idx)+.057*sin(a*7+1.24*s)
        h=h*(1-edge)+(1.275 if s>0 else .815)*edge
        r=math.exp(-(b/(1.122 if b<0 else 1.246))**2)
        return float((u if b>0 else 0)+(h-(u if b>0 else 0))*r) if abs(x)>=5.3 else 0.
    xs=[0,2.6,4.3,5.63,6.37,6.92,7.44,7.91,8.36,8.87,9.6,10.6,12,14,17,20.5,25.5,31]
    peaks=max(raw(s*x,y) for x in xs[5:11] for s in [-1,1] for y in range(-11,12))
    def height(x,y):
        z=raw(x,y)
        if abs(y)==12:return z
        z*=heights[idx]/peaks
        for a,b,d,h in formations:
            t=((x-a)**2+(y-b)**2)/d**2
            z=z+(.242-z)*math.exp(-t**2/.818)
        return z
    pts=[];holes=[]
    for row in range(25):
        for i,x in enumerate([-a for a in xs[:0:-1]]+xs):
            y=row-12
            if row not in (0,24) and abs(x)>10:
                y+=.22*sin(12.7*i+1.75*row+.91*idx)
            if min(((x-a)**2+(y-b)**2)/d**2 for a,b,d,h in formations)<.97:continue
            pts.append((x,y,height(x,y)))
    for i,(a,b,d,h) in enumerate(formations):
        rr=[]
        phase=1.29*i+idx*.8
        for j in range(6):
            row=[]
            for n in range(10):
                t=n/10;ang=tw*t+.35*sin(phase)
                wave=.066*sin(ang*3+phase)+.074*cos(ang*5+.34)+.038*cos(2*ang)
                rr0=[.762,.488,.475,.34,.409,.334][j]
                r=d*rr0*(1+wave)
                if idx==2 and i<3:
                    r=d*.593 if j==0 else r*.877
                x=a+sin(ang)*r+.043*d*sin(phase)*j/5
                y=b-cos(ang)*r*(.865 if idx==2 and i<3 else .974)+.042*d*cos(phase)*j/5
                zmin=.105+(.05 if d<.9 else .015)
                z=zmin+(h-zmin)*[0,0,.317,.60,.616,.849][j]
                if j>=2:z+=d*(.054*sin(4*ang+phase)+.036*cos(2*ang)+.042*cos(ang+phase))
                if j==0:z=height(x,y)
                row.append((t,(x,y,min(h-.028,z))))
            rr.append(row)
        holes.append([p for _,p in rr[0]])
        for j,(v,w) in enumerate(zip([0,.187,.388,.525,.647],[.187,.388,.525,.647,.827])):
            patch(stone if j else land,rr[j],rr[j+1],'rock',v,w)
        fan(stone,rr[5],(a-.071*d,b+.051*d,h),'rock',.827,1)
    surface(land,'land',pts,holes,lambda x,y,z:(lane_u(x),.5+vv(y)/24))
    return land,stone

def cobbles():
    # Clip each cell by the bisectors to its neighbours. Round off the corners
    # with a pair of cuts, maintaining a fire channel at every boundary.
    rng=np.random.default_rng(181)
    rows=[3,4]*8+[3]
    ctr=[]
    for i,n in enumerate(rows):
        y=-11.94+24.51*(i+.5)/len(rows)
        for j in range(n):
            ctr.append((-2.62+5.24*(j+.5)/n+rng.uniform(-.188,.188),y+rng.uniform(-.207,.207)))
    for p in ctr:
        x,y=p
        poly=[(-2.61,-12.08),(2.62,-12.08),(2.62,12.542),(-2.61,12.542)]
        for xx,yy in ctr:
            if (xx,yy)==p:continue
            a,b=xx-x,yy-y
            def sd(t):return (t[0]-x)*a+(t[1]-y)*b-(a*a+b*b)*.5
            out=[]
            for u,v in zip(poly,poly[1:]+poly[:1]):
                d,e=sd(u),sd(v)
                if d<=0:out.append(u)
                if (d>0)!=(e>0):
                    t=d/(d-e)
                    out.append(tuple(i+(j-i)*t for i,j in zip(u,v)))
            poly=out
        pts=[]
        for u,v in zip(poly,poly[1:]+poly[:1]):
            d=math.dist(u,v)
            r=min(.32,rng.uniform(.086,.173)/d)
            if d<.176:
                pts.append((np.array(v)+u)*.5)
            else:
                pts.extend([(1-t)*np.array(u)+t*np.array(v) for t in (r,1-r)])
        while len(pts)<12:
            i=max(range(len(pts)),key=lambda i:math.dist(pts[i],pts[i-1]))
            pts.insert(i,(pts[i]+pts[i-1])*.5)
        while len(pts)>12:
            i=min(range(len(pts)),key=lambda i:math.dist(pts[i],pts[i-1]))
            pts[i]=(pts[i]+pts[i-1])*.5
            del pts[i-1]
        yield np.mean(pts,axis=0),np.array(pts)
def warm():
    ember=Part('embers','embers_shine')
    tile=Part('hard','solid')
    pts=[];holes=[]
    for s in [-1,1]:
        for i in range(52):
            pts.append((2.75*s,-12.5+25*i/51,-.02 if i==0 else -.014+.006*sin(i*1.82+s)))
        for i in range(1,11):
            x=2.75*(i/5.5-1)
            pts.append((x,-12.5 if s<0 else 12.5+.191155*(1-(x/2.75)**6),-.010+.009*sin(5*x) if s<0 else .039))
    rng=np.random.default_rng(1004)
    for idx,(p,v) in enumerate(cobbles()):
        k='tile'+str((idx*7+idx//5+idx//9)%3)
        phase=rng.uniform(0,tw)
        z=.2432228 if idx==32 else rng.uniform(.175,.241)
        rr=[]
        for i in range(3):
            row=[]
            for j,q in enumerate(v):
                l=q-p
                h=(.02+.03*min(1,(2.62-abs(q[0]))*2),.114+.008*sin(5*j+idx),z-.029+.021*sin(1.08*j+idx))[i]
                t=[.914,.848,.669][i]+rng.uniform(-.031,.031)
                a,b=p+l*t
                ang=j*tw/12+phase
                u,w=cos(ang),sin(ang)
                r=[.498,.414,.325][i]
                row.append(((a,b,h),(.5+r*u,.5+r*w)))
            rr.append(row)
        holes.append([q[0] for q in rr[0]])
        for i in range(12):
            j=(i+1)%12
            for a,b in zip(rr,rr[1:]):
                ps,ts=zip(a[i],a[j],b[j],b[i])
                tile.face(ps,k,ts)
            ps,ts=zip(rr[2][i],rr[2][j],((*p,z),(.5,.5)))
            tile.face(ps,k,ts)
    surface(ember,'fire',pts,holes,lambda x,y,z:(x/5.5+.5,(y+12.5)/25.1912))
    return ember,tile
