"""Hand lofted low-poly surfaces. All dimensions are metres, Z up."""
from layout import keyboard as layoutkeys
from layout import *
from math import sin,cos,pi,radians,sqrt,hypot,atan2
from mathutils import Vector,Matrix
from mathutils.geometry import delaunay_2d_cdt
import bpy
tau=pi*2
def rot(a):return Matrix.Rotation(radians(a),3,'Z')
def rz(p,a,dx=0,dy=0):
    x,y,z=p
    return (x*cos(a)-y*sin(a)+dx,x*sin(a)+y*cos(a)+dy,z)

class Shape:
    def __init__(self):
        self.v=[];self.f=[];self.t=[]
    def points(self,ps):
        i=len(self.v);self.v.extend([tuple(p) for p in ps])
        return list(range(i,len(self.v)))
    def face(self,inds,key,coords,reverse=False):
        if reverse:inds,coords=inds[::-1],coords[::-1]
        self.f.append(list(inds))
        self.t.extend(uv(key,u,v) for u,v in coords)
    def strip(self,a,b,key,y,Y,us=None,rev=False):
        n=len(a)
        for i in range(n):
            j=(i+1)%n
            u,w=(us[i],us[i+1]) if us is not None else (i/n,(i+1)/n)
            self.face([a[i],a[j],b[j],b[i]],key,[(u,y),(w,y),(w,Y),(u,Y)],rev)
    def flat(self,ring,key,w,h,rev=False):
        self.face(ring,key,[(.5+(-1 if key in ("back","backenv") else 1)*self.v[i][0]/w,.5-self.v[i][1]/h) for i in ring],rev)
    def finish(self,name,mat,bounds):
        mins=list(map(min,zip(*self.v)));maxs=list(map(max,zip(*self.v)))
        self.v=[tuple(l+(x-a)*(r-l)/(b-a) for x,a,b,(l,r) in zip(p,mins,maxs,bounds)) for p in self.v]
        me=bpy.data.meshes.new('hard')
        me.from_pydata(self.v,[],self.f)
        lay=me.uv_layers.new(name='Atlas')
        for item,co in zip(lay.data,self.t):item.uv=co
        assert not me.validate(verbose=True)
        me.update()
        me.shade_smooth()
        me.set_sharp_from_angle(angle=radians(56))
        o=bpy.data.objects.new('hard',me)
        bpy.context.collection.objects.link(o)
        me.materials.append(mat)
        print('MODEL',name,len(me.loop_triangles),len(me.vertices),mins,maxs)
        return o

def book(s,k,L,W,T,mat,offset,stack=True):
    cover='cover'+str(k)
    spine='spine'+str(k)
    A=L/2;B=W/2
    # Each station of the roll describes both boards, the lip of the paper
    # and the moving joint of the spine. The fore-edge has a gentle hollow.
    prof=[(0,.16,.49),(.096,0,.18),(.12,.43,.11),(.18,.49,.052),(.51,.61,0),(.83,.49,.052),(.88,.43,.11),(.904,0,.18),(.965,.035,.30),(1,.16,.49)] if stack else [(0,.10,.48),(.105,0,.19),(.15,.43,.04),(.85,.43,.04),(.895,0,.19),(1,.1,.48)]
    rings=[]
    def to_global(x,y,z):return mat@Vector((x,y,z))+Vector(offset)
    for q,d,b in prof:
        h=.34 if stack else .35
        x=A-d;y=B-d
        m=B-.95
        pts=[(-A+.39,-B+b),(A-.39,-B+b),(x,-m),(x,y-h),(x-h,y),(-x+h,y),(-x,y-h),(-x,-m)]
        if stack:pts.insert(3,(x-(.12 if .13<q<.87 else .01),0));pts.insert(6,(0,y-(.13 if .13<q<.87 else .02)));pts.insert(9,(-x+(.12 if .13<q<.87 else .01),0))
        rings.append(s.points([to_global(u,v,T*(q-.5)) for u,v in pts]))
    def plane(v):
        x,y,z=mat.transposed()@(Vector(s.v[v])-Vector(offset))
        return (.5+x/L,.5-y/W)
    for j,(a,b) in enumerate(zip(rings,rings[1:])):
        y,Y=(1-prof[t][0] for t in (j,j+1))
        for i in range(len(a)):
            ii=(i+1)%len(a)
            face=[a[i],a[ii],b[ii],b[i]]
            if i==0:
                s.face(face,spine,[(0,y),(1,y),(1,Y),(0,Y)])
            elif i==1 or ii==0:
                U,V=(.984,1) if i==1 else (0,.016)
                s.face(face,spine,[(U,y),(V,y),(V,Y),(U,Y)])
            elif .5-abs((y+Y)*.5-.5)>.122:
                p=[]
                side=(i in (2,3,8,9)) if stack else i in (2,6)
                for t,v in enumerate(face):
                    u,w=plane(v)
                    p.append((max(0,min(1, (1-w) if side else u)),max(0,min(1,((y if t<2 else Y)-.115)/.77))))
                page=('page2' if i<(5 if stack else 4) else 'page3') if side else 'page'
                s.face(face,page,p)
            else:
                xy=[]
                for t,v in enumerate(face):
                    u,w=plane(v)
                    q=min(y,1-y) if t<2 else min(Y,1-Y)
                    if i in ((4,5,6,7) if stack else (3,4,5)): w=.014+.014*cos(q*25)
                    else:u=.008+.011*(1+cos(q*25))
                    xy.append((u,w))
                s.face(face,cover,xy)
    return [(rings[0],cover,plane),(rings[-1],("occlude"+str(k) if stack and k!=3 else cover),plane)]
def close(s,cap,bottom):
    r,k,p=cap
    s.face(r,k,[p(v) for v in r],bottom)

def contact(s,lower,upper):
    # Planar union at a book contact. Keep only the exposed parts of the
    # overhang / shoulder, splitting the side quads wherever the rims meet.
    a=lower[0];b=upper[0];allv=a+b;z=s.v[a[0]][2]
    verts=[Vector(s.v[i][:2]) for i in allv]
    loops=[list(range(len(a))),list(range(len(a),len(allv)))]
    vs,es,fs,vsrc,esrc,fsrc=delaunay_2d_cdt(verts,[],loops,1,0.00001)
    idx=[allv[g[0]] if g else s.points([(v.x,v.y,z)])[0] for v,g in zip(vs,vsrc)]
    cuts={}
    for q,g in enumerate(vsrc):
        if g:continue
        pt=vs[q]
        for loop in loops:
            for a1,b1 in zip(loop,loop[1:]+loop[:1]):
                d=verts[b1]-verts[a1];t=(pt-verts[a1]).dot(d)/d.length_squared
                if not (0<t<1 and (verts[a1]+t*d-pt).length<.0002): continue
                cuts.setdefault((allv[a1],allv[b1]),[]).append((t,idx[q]))
    for (aa,bb),entries in cuts.items():
        cur=0
        for f in s.f:
            if aa in f and bb in f:
                ia=f.index(aa);ib=f.index(bb)
                u,v=Vector(s.t[cur+ia]),Vector(s.t[cur+ib])
                flip=(ia+1)%len(f)!=ib
                j=ib if flip else ia
                for t,m in sorted(entries,reverse=not flip):
                    f.insert(j+1,m);s.t.insert(cur+j+1,tuple(u.lerp(v,t)))
                break
            cur+=len(f)
    for f,g in zip(fs,fsrc):
        if len(g)!=1:continue
        r,k,p=(lower,upper)[g[0]]
        s.face([idx[i] for i in f],k,[p(idx[i]) for i in f],g[0]==1)

def bookpile():
    s=Shape();top=None;z=0
    for k,L,W,T,angle,x,y in pile:
        b,t=book(s,k,L,W,T,rot(angle),(x,y,z+T/2))
        if top:contact(s,top,b)
        else:close(s,b,True)
        top=t;z+=T
    close(s,top,False)
    return s
def bookrow():
    s=Shape()
    x=-15.5
    for k,(L,W,T) in enumerate([(24.15,17,4),(21.15,16,3),(26.15,18,5),(20.15,15,2.6),(23.15,17,4.4),(25.15,18,3.4),(21.15,16,4),(23.15,16,3.7)]):
        a=radians(7 if k==7 else 0)
        m=Matrix.Rotation(a-pi/2,3,'Y')
        b,t=book(s,k,L,W,T,m,(x+T*.5+sin(a)*L*.5,0,L*.5*cos(a)+T*.5*sin(a)),False)
        close(s,b,True);close(s,t,False)
        x+=T+.085
    return s

def globe():
    s=Shape()
    tilt=radians(21)
    def vec(t):return Vector((sin(t),0,cos(t)))
    C=Vector((0,0,18.5))
    axis=vec(tilt);east=vec(tilt+pi/2);north=Vector((0,1,0))
    # Revolution around the polar axis, longitude seam over the dateline.
    N=22;M=14
    pole1,pole2=s.points([C+axis*11,C-axis*11])
    phase=radians(31)
    for j in range(1,M):
        th=j*pi/M
        ring=s.points([C+11*(cos(th)*axis+sin(th)*(sin(a)*east-cos(a)*north)) for a in (tau*i/N-pi+phase for i in range(N))])
        if j>1:s.strip(ring,last,'world',j/M,(j-1)/M)
        if j==1 or j==M-1:
            for i in range(N):
                s.face([ring[i],ring[(i+1)%N],pole1 if j==1 else pole2],'world',[(i/N,j/M),((i+1)/N,j/M),((i+.5)/N,0 if j==1 else 1)],j>1)
        last=ring
    # Meridian with rounded shoulders, returned at the two bearings.
    cross=[(-.65,-.78),(-.43,-1.06),(.43,-1.06),(.65,-.78),(.65,.78),(.43,1.06),(-.43,1.06),(-.65,.78)]
    angles=[21,29,40,51,62,73,84,95,106,117,128,139,150,163,176,184,192,201]
    rings=[]
    for i,ang in enumerate(angles):
        a=radians(ang)
        # Miter joints at both ends of the arc.
        D=vec(a);X=vec(a+pi/2);end=(int(i==len(angles)-1)-int(i==0))
        rings.append(s.points([C+(12.55+d)*D+y*north+end*d*X for d,y in cross]))
    for j,(a,b) in enumerate(zip(rings,rings[1:])):
        for i in range(8):
            if i==3 and angles[j]==176:hole=[a[i],a[i+1],b[i+1],b[i]];continue
            ii=(i+1)%8
            u,v=(angs/180-21/180 for angs in (angles[j],angles[j+1]))
            s.face([a[i],a[ii],b[ii],b[i]],'brass',[(u,i/8),(u,(i+1)/8),(v,(i+1)/8),(v,i/8)],True)
    for idx,sign in [(0,-1),(-1,1)]:
        r=rings[idx];t=tilt+(pi if idx else 0)
        for j,(rad,sc) in enumerate([(11.69,.78),(11.06,.85)]):
            R=s.points([C+rad*vec(t)+d*sign*vec(t+pi/2)*sc+y*north*sc for d,y in cross])
            s.strip(r,R,'stud',j*.5,(j+1)*.5,rev=sign<0)
            r=R
        s.face(r,'stud',[(.5+d*.5,.84+y*.09) for d,y in cross],sign<0)
    # The foot and the upright are turned from the same piece of wood.
    n=16
    lathe=[(7.65,0,1),(8.2,.37,.935),(8.14,1.26,.774),(7.42,1.68,.69),(7.15,2.31,.56),(6.62,2.6,.50),(3.85,3.05,.365),(2.12,4.10,.245),(1.95,4.72,.143),(1.15,4.90,.057)]
    for j,(radius,z,v) in enumerate(lathe):
        b=s.points([(radius*sin(tau*i/n),-radius*cos(tau*i/n),z) for i in range(n)])
        if j==0:s.flat(b,'plate',16.4,16.4,True)
        else:s.strip(a,b,'wood',lathe[j-1][2],v)
        a=b
    h=sorted(hole,key=lambda i:(atan2(s.v[i][0],-s.v[i][1])+tau) % tau)
    for j in range(4):
        b=h[j];c=h[(j+1)%4]
        start=j*4
        for i in range(start,start+4):
            s.face([a[i],a[(i+1)%16],b],'wood',[(i/16,.057),((i+1)/16,.057),((start+2)/16,0)])
        s.face([a[(start+4)%16],c,b],'wood',[((start+4)/16,.057),(min(.996,(start+6)/16),0),((start+2)/16,0)])
    return s

def rect(w,h,r,n):
    return [(sx*(w*.5-r)+r*cos(i*pi/2+j*pi/(2*n)),sy*(h*.5-r)+r*sin(i*pi/2+j*pi/(2*n))) for i,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))) for j in range(n+1)]
def deck(s,r,holes,key,w,h):
    pool=[];loops=[]
    for ring in [r]+holes:
        loops.append(list(range(len(pool),len(pool)+len(ring))))
        pool.extend(ring)
    vs,es,fs,orig,_,sources=delaunay_2d_cdt([Vector(s.v[i][:2]) for i in pool],[],loops,1,0.000001)
    for f,sr in zip(fs,sources):
        if len(sr)==1:
            ids=[pool[orig[q][0]] for q in f]
            s.face(ids,key,[(s.v[v][0]/w+.5,.5-s.v[v][1]/h) for v in ids])

def case(s,w,h,r,n,side,back,profile):
    # u starts at the right rear shoulder and goes around counterclockwise
    orig=rect(w,h,r,n)
    dist=[0]
    for p,q in zip(orig,orig[1:]+orig[:1]):dist.append(dist[-1]+hypot(p[0]-q[0],p[1]-q[1]))
    for j,(d,z,slope,v) in enumerate(profile):
        ring=s.points([(x,y,z+(y/h)*slope) for x,y in rect(w-2*d,h-2*d,max(.17,r-d),n)])
        if j==0:s.flat(ring,back,w,h,True)
        else:s.strip(old,ring,side,profile[j-1][-1],v,[u/dist[-1] for u in dist])
        old=ring
    return ring

def phone():
    s=Shape()
    r=case(s,12.6,25,1.85,4,'pside','back',[(.55,0,0,1),(.21,.09,0,.91),(.04,.23,0,.77),(0,.97,0,.33),(.08,1.13,0,.22),(.25,1.27,0,.10),(.42,1.33,0,0)])
    s.flat(r,'phone',11.76,24.16)
    return s

def keyboard():
    s=Shape();w,h=46,17
    shell=case(s,w,h,1.25,1,'kside','backkeys',[(.44,0,0,1),(.03,.27,0,.81),(0,.76,.31,.38),(.21,.96,.38,.14),(.52,1.02,.40,0)])
    holes=[]
    for u,v,ww,hh,lab,col in layoutkeys():
        x=u-w/2;y=h/2-v
        for j,(inset,z) in enumerate([(.074,1.02),(.36,2.045)]):
            a=ww/2-inset;b=hh/2-inset
            r=s.points([(x+xx,y+yy+j*.035,z+(y+yy)*.40/h) for xx,yy in [(-a,-b),(a,-b),(a,b),(-a,b)]])
            if j==0:holes.append(r)
            else:
                for i in range(4):
                    m=(i+1)%4;idx=[last[i],last[m],r[m],r[i]]
                    s.face(idx,'keys',[(.5+s.v[l][0]/w,.5-s.v[l][1]/h) for l in idx])
                s.flat(r,'keys',w,h)
            last=r
    deck(s,shell,holes,'keys',w,h)
    return s
def calc():
    s=Shape();w,h=13,20
    shell=case(s,w,h,1.24,3,'cside','backcalc',[(.58,0,0,1),(.18,.16,0,.84),(0,.46,.08,.71),(0,1.31,.62,.38),(.10,1.55,.68,.20),(.30,1.72,.74,.08),(.49,1.75,.74,0)])
    holes=[]
    for u,v,ww,hh,lab,col in calculator():
        x=u-w/2;y=h/2-v
        for j,(d,z) in enumerate([(.105,1.75),(.195,2.265),(.334,2.445)]):
            r=s.points([(x+a,y+b,z+(y+b)*.74/h) for a,b in rect(ww-2*d,hh-2*d,.535-d*.62,1)])
            if j==0:holes.append(r)
            else:
                for i in range(8):
                    m=(i+1)%8;idx=[last[i],last[m],r[m],r[i]]
                    s.face(idx,'calc',[(.5+s.v[l][0]/w,.5-s.v[l][1]/h) for l in idx])
            last=r
        s.flat(r,'calc',w,h)
    deck(s,shell,holes,'calc',w,h)
    return s
def envelope():
    s=Shape();w=25;h=17
    r=case(s,w,h,.58,2,'edge','backenv',[(.38,0,0,1),(.074,.12,0,.78),(0,.31,0,.50),(.134,.5,0,.24),(.4,.56,0,0)])
    # irregular pooled wax and raised, burnished lip
    N=13
    for j,(R,z) in enumerate([(2.37,.595),(2.29,.87),(1.92,1.05),(1.66,.91)]):
        p=[]
        for i in range(N):
            a=tau*i/N
            rad=R+(sin(a*5)*.137+cos(a*3)*.082)*(1 if j<2 else .24)
            p.append((rad*cos(a),rad*sin(a)-1.6,z+.021*sin(a*4)))
        ring=s.points(p)
        if j==0:deck(s,r,[ring],'letter',w-.8,h-.8)
        else:
            for i in range(N):
                m=(i+1)%N;idx=[last[i],last[m],ring[m],ring[i]]
                s.face(idx,'wax',[(.5+s.v[l][0]/5.24,.5-(s.v[l][1]+1.6)/5.24) for l in idx])
        last=ring
    s.face(ring,'wax',[(.5+s.v[l][0]/5.24,.5-(s.v[l][1]+1.6)/5.24) for l in ring])
    return s

def pad(k):
    s=Shape()
    # Slightly splayed folios. The loose edge of the top leaf doubles back
    # to the gummed edge so that the whole pad is a single closed manifold.
    side='leaf'+str(k);p='pad'+str(k)
    for j,(z,angle,sz) in enumerate([(.05,3,9.84),(.16,3,10),(.74,3,10),(.84,1,9.84),(.90,1,10.04),(1.53,1,10.04),(1.67,-1.27,9.90),(1.78,-1.27,10.08),(2.34,-1.27,10.08),(2.45,-3.06,9.89),(2.56,-3.06,10),(3.16,-3.06,10),(3.22,-3.06,9.93)]):
        pts=rect(sz,sz,.26,1)
        r=s.points([rz((x,y,z),radians(angle)) for x,y in pts])
        if j==0:s.flat(r,'under'+str(k),10.51,10.51,True)
        else:
            for i in range(8):
                a=(i+1)%8
                u,v=(0,1) if i%2 else (.956,1)
                s.face([old[i],old[a],r[a],r[i]],side,[(u,V),(v,V),(v,1-(z-.05)/3.17),(u,1-(z-.05)/3.17)])
        old=r;V=1-(z-.05)/3.17
    # top of block, ends at the fold
    def at(x,y,z):return rz((x,y,z),radians(-3.06))
    def uvp(q):
        x,y,z=rz(s.v[q],radians(3.06))
        return .5+x/10,.5-y/10
    def paint(f,slot,rev=False):s.face(f,slot,[uvp(q) for q in f],rev)
    edge=[r[3],r[0]];s.v[r[3]]=at(-4.965,3.48,3.23);s.v[r[0]]=at(4.965,3.48,3.23)
    paint(r[4:8]+[edge[1],edge[0]],'under'+str(k))
    # profile from underneath the free corner, around to the upper surface
    low=edge
    yy=[2.4,.36,-1.7,-3.22,-4.12,-4.64]
    def curl(y,t):
        a=(3.48-y)/8.12
        return 3.24+.52*a+.27*a*a+(.15+.48*t*t)*a**5
    rows=[edge]
    for j,y in enumerate(yy):
        row=s.points([at((t*2-1)*(4.965-.10*(j==5)),y+(.45*t**3*max(0,(-y-3)/1.64)**2),curl(y,t)) for t in [0,.5,1]])
        for a,b in ([(0,2)] if j==0 else [(0,1),(1,2)]):
            f=[low[a],low[b if j else 1],row[b]]+([row[1]] if not j else [])+[row[a]]
            paint(f,'under'+str(k))
        rows.append(row);low=row
    top=[]
    for y in [3.48]+yy:
        top.append(s.points([at((t*2-1)*(4.965-.10*(y==yy[-1])),y+.45*t**3*max(0,(-y-3)/1.64)**2,curl(y,t)+.104) for t in [0,.5,1]]))
    rear=s.points([at(x,4.965,3.34) for x in (4.71,-4.71)])
    paint([rear[0],rear[1]]+top[0],p)
    for q in range(1,len(top)):
        for i in range(2):
            paint([top[q][i],top[q][i+1],top[q-1][i+1],top[q-1][i]],p)
    def lip(a,b,c,d):
        s.face([a,b,c,d],side,[(0,.09),(1,.09),(1,0),(0,0)])
    # follow boundary CCW
    for j in range(6):
        lip(rows[j][0],rows[j+1][0],top[j+1][0],top[j][0])
        lip(rows[j+1][-1],rows[j][-1],top[j][-1],top[j+1][-1])
    for j in range(2):lip(low[j],low[j+1],top[-1][j+1],top[-1][j])
    lip(r[1],r[2],rear[1],rear[0])
    for f in [[edge[1],r[1],rear[0],top[0][-1]],[edge[0],top[0][0],rear[1],r[2]]]:
        s.face(f,side,[(.2,.09),(1,.08),(.98,0),(.2,0)])
    # The adhesive is on the -Y edge in the original. Keep the ink upright
    # when reflecting the profile, and put the turn-up at the far right.
    s.v=[(x,-y,z) for x,y,z in s.v]
    u,v,w,h=slots[p]
    s.t=[(a,2-(2*v+h)/1024-b) if u<=a*1024<=u+w and v<=(1-b)*1024<=v+h else (a,b) for a,b in s.t]
    return s
def notes():return pad(0)
def notes2():return pad(1)
