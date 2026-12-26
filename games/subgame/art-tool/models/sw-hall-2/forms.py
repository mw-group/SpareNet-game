"""Weighing Gate | metre geometry, atlas coordinates in original JPEG pixels (top down)."""
from math import *
import numpy as np
V=lambda *v: np.array(v,float)
Z=V(0,0,1); X=V(1,0,0); Y=V(0,1,0)
length=np.linalg.norm
unit=lambda v:v/max(length(v),1e-10)
def rot(a,axis=Z):
    a=radians(a); x,y,z=unit(axis)
    K=V([0,-z,y],[z,0,-x],[-y,x,0])
    return np.eye(3)+sin(a)*K+(1-cos(a))*(K@K)
# Discrete cuts, already inset from the frame of each painting.
T={
'cross':(3,811,217,1016), 'plain':(223,811,437,1016),
'pine':(7,5,496,222), 'chest':(770,209,1019,446),'boards':(511,209,762,445),
'timber':(7,233,499,289),'darkwood':(513,82,1019,133),'wood':(512,9,1019,61),
'hide':(510,506,682,685),'sack':(879,506,1020,684),
'lead':(6,506,499,663),'iron':(5,382,308,430),'under':(6,446,309,492),
'chain':(510,700,813,736),'stud':(916,984,1020,1013), 'wire':(512,789,1019,802),
'rope':(510,754,1020,774),'beam':(512,458,1019,495),
}
def project(p,edge=0):
    h=unit(p[(edge+1)%len(p)]-p[edge])
    N=sum((np.cross(v-p[0],w-p[0]) for v,w in zip(p[1:-1],p[2:])),np.zeros(3))
    return (p-p[edge])@np.array([h,unit(np.cross(h,N))]).T
def cut(p,mat,seed=0,edge=0,flip=False,turn=False,fill=False,scale=122,top=False,uv=None):
    a,b,c,d=T.get(mat,mat)
    q=project(p,edge) if uv is None else np.array(uv,float)
    if turn: q=q[:,::-1]
    q=q-q.min(axis=0)
    w,h=q.max(axis=0); w=max(w,1e-6);h=max(h,1e-6)
    f,g=(c-a)/w,(d-b)/h
    m=min(f,g)
    if fill: f,g=min(f,m*1.31,160),min(g,m*1.31,160)
    else: f=g=min(m,scale)
    if m<98 and not fill:
        f,g=min((c-a)/w,103,m*1.26),min((d-b)/h,103,m*1.26)
    if flip:q[:,0]=w-q[:,0]
    return q*V(f,g)+V(a+(c-a-w*f)*((seed*0.618033989+.173)%1),b+(d-b-h*g)*(0 if top else .5))
def stretch(p,u):
    r=project(p)
    D=np.linalg.solve(r[1:]-r[:1],u[1:]-u[:1])
    return np.linalg.svd(D,compute_uv=False)
class Skin:
    def __init__(self,name):
        self.name=name;self.f=[];self.part='';self.spec=[];self.pieces={}
    def face(self,p,mat,reverse=False,**kw):
        p=np.array(p);u=cut(p,mat,**kw)
        if reverse:p=p[::-1];u=u[::-1]
        if len(p)>3:
            # Choose the diagonal which follows the brush grain best on a warped quad.
            trials=[]
            for i in range(2 if len(p)==4 else 1):
                ts=[(i,(i+j)%len(p),(i+j+1)%len(p)) for j in range(1,len(p)-1)]
                loss=1
                for t in ts:
                    a,b=stretch(p[list(t)],u[list(t)]); loss=max(loss,a/max(b,.001))
                trials.append((loss,ts))
            loss,ts=min(trials)
            for t in ts:
                a,b=stretch(p[list(t)],u[list(t)])
                if a/max(b,.001)>1.325 or (b<91 and (mat=='pine' or (mat=='lead' and b<72))):
                    # Unfold a strongly skewed corner separately about its longest edge.
                    tri=p[list(t)];j=np.argmax(length(np.roll(tri,-1,axis=0)-tri,axis=1))
                    self.face(tri,'lead' if mat=='lead' and b<91 else mat,edge=j,seed=kw.get('seed',0),scale=kw.get('scale',122),top=mat=='lead' and np.sum(tri[:,2])>0)
                else:self.add(p[list(t)],u[list(t)],mat)
        else:self.add(p,u,mat)
    def add(self,p,u,m):
        self.f.append((p,u,m,self.part))
        self.pieces[self.part]=self.pieces.get(self.part,0)+1
    def strip(self,a,b,m,seed=0,omit=(),**kw):
        for i in range(len(a)):
            if i in omit:continue
            j=(i+1)%len(a)
            self.face([a[i],a[j],b[j],b[i]],m,seed=seed+i,**kw)
    def bbox(self):
        a=np.vstack([p for p,*_ in self.f]); return np.array([a.min(0),a.max(0)])
def loop(x,y,z,w,d,angle=0):
    return [V(x,y,z)+rot(angle)@V(i*w*.5,j*d*.5,0) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]

def sack(s,x,y,z,w,d,h,lean,n=5,ground=False):
    # A gathered, flattened bag with the flared mouth cut on the bias.
    bot=[];belly=[];neck=[];lip=[]
    for i in range(n):
        a=(i+.5)*2*pi/n-pi*.5
        v=V(.5*w*cos(a),.5*d*sin(a),0)
        bot.append(V(x,y,z-(.30 if ground else -.045*h))+v*.796)
        belly.append(V(x,y,z+h*(.345+.04*sin(a*2)))+v*(1+.04*cos(3*a)))
        neck.append(V(x+lean,y,z+h*.825)+v*.181)
        lip.append(V(x+lean*1.24,y,z+h*(.962+.052*cos(a+.4)))+v*(.43+.06*cos(2*a)))
    s.strip(bot,belly,(511,604,681,686),scale=128,seed=1)
    s.strip(belly,neck,(511,508,681,635),scale=149,seed=6,top=True)
    if ground:
        for i in range(n):
            j=(i+1)%n
            points=[neck[i],neck[j],lip[2 if j==3 else j]]
            if i!=2:points.append(lip[2 if i==3 else i])
            s.face(points,'hide',scale=138,seed=i)
        lip.pop(3)
    else:s.strip(neck,lip,'hide',scale=138,seed=2)
    s.face(lip,(513,619,681,685))
    if not ground:s.face(bot,(512,601,682,683),reverse=True)

def line(s,path,r,m='rope',n=3,far=False,spin=0,seed=0,caps=True,ridge=None):
    # Cross the two end ridges at the far LOD. A closed four-sided spar
    # presents the same broad ribbon to front and side, with no alpha.
    ps=np.array(path); rows=[]
    for i,v in enumerate(ps):
        axis=unit(ps[min(i+1,len(ps)-1)]-ps[max(0,i-1)])
        h=unit(np.cross(Y,axis)); k=np.cross(axis,h)
        if far:
            e=r*(.898*h+.824*k*(1 if i%2 else -1)*(-1 if m=="rope" and seed%2==1 else 1))
            if ridge and ridge[0]==i:e=V(*ridge[1])
            rows.append([v-e,v+e]);continue
        rows.append([v+r*(cos(a)*h+sin(a)*k) for a in (spin+np.arange(n)*2*pi/n)])
    if far:
        for i,(a,b) in enumerate(zip(rows,rows[1:])):
            for j in range(2):
                for p in ([a[j],b[j],a[1-j]],[b[j],b[1-j],a[1-j]]):
                    if not i%2:p=p[::-1]
                    s.face(p,m,reverse=m=="rope" and seed%2==1,seed=seed,scale=105,edge=np.argmax(length(np.roll(p,-1,axis=0)-p,axis=1)))
        return
    for j,(a,b) in enumerate(zip(rows,rows[1:])):
        for i in range(n):
            k=(i+1)%n
            s.face([a[k],b[k],b[i],a[i]],m,seed=seed+i+j,scale=122)
    if caps:
        s.face(rows[0],m,reverse=True);s.face(rows[-1],m)

def net(far):
    s=Skin('sw-net'+('-far' if far else ''))
    s.part='spar'
    line(s,[(-2.4,-.08,-.08),(2.4,-.08,-.08)],.089 if far else .08,'wood',6,far,0)
    s.part='falls'
    falls=[(-2.29,-1.95,3.16),(-1.38,-1.23,2.806),(-.57,-.57,4.09),(.42,.132,4.942),(1.25,1.229,5.223),(2.31,2.157,5.112)]
    for i,(a,b,l) in enumerate(falls):
        line(s,[(a,-.121,-.082),(b,-(.121+.368*l/5),-l)],.054,'rope',3,True,pi/2,i)
    s.part='weft'
    for j,(z,k) in enumerate([(.746,.274),(1.534,.393),(2.285,.402)]):
        a=-2.29+.34*z/3.16
        b=2.31-.153*(z+k)/5.112
        path=[(a,-.12-.073*z+.064,-z),(b,-.12-.073*(z+k)+.064,-z-k)]
        if j==2:
            path.insert(1,(.247,-.32,-2.913))
            line(s,path[:2],.053,'rope',3,True,-pi/2,j)
            line(s,path[1:],.053,'rope',3,True,-pi/2,j)
        else:line(s,path,.053,'rope',3,True,-pi/2,j*7)
    if not far:
        s.part='cradle'
        line(s,[(-.57,-.418,-4.03),(-.396,-.354,-4.781),(1.79,-.371,-5.345),(2.158,-.467,-5.06)],.055,'rope',3,False,pi/2)
        line(s,[(-.567,-.42,-3.611),(.974,-.445,-3.912),(2.199,-.426,-3.955)],.053,spin=pi/2)
        line(s,[(-.605,-.492,-4.3),(2.16,-.508,-4.69)],.052,spin=pi/2)
        s.part='port bag';sack(s,-.119,-.216,-4.876,.983,.416,1.434,-.153,5)
        s.part='stbd bag';sack(s,1.789,-.216,-5.36,.967,.423,1.538,.079,5)
        s.part='crate'
        t=rot(12,Y)
        p,q=[[V(.799,-.207,-4.432)+t@a for a in loop(0,0,z,1.11,.382)] for z in (-.561,.561)]
        for i in range(4):
            k=(i+1)%4
            s.face([p[i],p[k],q[k],q[i]],'cross' if i%2==0 else 'plain',fill=i%2==0,seed=i)
        s.face(p,'chest',reverse=True);s.face(q,'pine')
    else:
        s.part='cradle'
        a=[V(x,y,z) for x,y,z in [(-.563,-.537,-3.714),(.656,-.352,-3.606),(1.471,-.467,-3.855),(2.204,-.377,-3.84)]]
        b=[V(x,y,z) for x,y,z in [(-.608,-.241,-4.835),(-.051,-.274,-5.044),(1.089,-.312,-5.359),(2.075,-.549,-5.178)]]
        l,r=V(-.292,-.014,-3.808),V(2.155,-.015,-5.273)
        for i,m in enumerate(['hide','cross','hide']):
            s.face([b[i],b[i+1],a[i+1],a[i]],m,fill=True)
        s.face([b[0],a[0],l],'hide')
        s.face([a[-1],b[-1],r],'hide')
        for pts,rev in [(a,False),(b,True)]:
            s.face([pts[0],pts[1],l],'hide',reverse=rev)
            s.face([pts[2],pts[3],r],'hide',reverse=rev)
            s.face([pts[1],pts[2],r,l],'pine',reverse=rev)
    return s

def stack(far):
    s=Skin('sw-stack'+('-far' if far else ''))
    # Rings follow the visible ends of the boxes. The ledge connecting
    # the tiers doubles as the dark joint between courses.
    L=[(-.969,-2.2),(.39,-2.14),(.47,-2.198),(1.754,-2.18),
       (1.80,.072),(1.725,.153),(1.73,1.152),(1.795,1.236),
       (1.75,2.19),(-.202,2.133),(-.28,2.20),(-1.8,2.17),
       (-1.765,.65),(-1.699,.575),(-1.72,-.472),(-1.8,-.544)]
    U=[(-1.80,-2.147),(-.121,-2.20),(-.052,-2.13),(1.762,-2.18),
       (1.72,-.724),(1.80,-.649),(1.787,.829),(1.721,.915),
       (1.80,2.176),(.144,2.20),(.078,2.14),(-1.744,2.19),
       (-1.796,.594),(-1.719,.51),(-1.72,-.958),(-1.781,-1.029)]
    def ring(pts,z):return [V(x,y,z) for x,y in pts]
    if far:
        # Paired straight runs at the same painted crate divisions.
        p=[(-1.77,-2.20),(-.05,-2.20),(1.8,-2.17),(1.78,.025),
           (1.766,2.20),(.097,2.185),(-1.80,2.16),(-1.76,-.034)]
        a,b,c=[ring(p,z) for z in [-.3,1.29,2.60]]
        s.part='stow'
        for lev,(low,high) in enumerate([(a,b),(b,c)]):
            for i,m in enumerate(['cross','cross','plain','plain','cross','plain','plain','cross']):
                if lev==0:m=['plain','cross','plain','cross','plain','cross','plain','plain'][i]
                j=(i+1)%8
                s.face([low[i],low[j],high[j],high[i]],m,fill=True,flip=i%2==1)
        mid=V(0,0,2.6)
        for i in range(8):
            s.face([c[i],c[(i+1)%8],mid],'pine',seed=i,scale=102)
        return s
    s.part='stow'
    a,b=ring(L,-.3),ring(L,1.229)
    c,d=ring(U,1.32),ring(U,2.55)
    # Back of the inset under the overhang, leaving room for the sack.
    for ringpts,z in [(a,-.30),(b,1.229)]:
        ringpts.extend([V(-1.774,-1.396,z),V(-.969,-1.396,z)])
    for i,m in enumerate(['cross','under','plain','plain','under','cross','under','plain','plain',
                          'under','cross','plain','under','plain','under','cross','chest','chest']):
        j=(i+1)%len(a)
        if i==3:
            f,g=b[i]-.269*Z,b[j]-.269*Z
            s.face([a[i],a[j],g,f],'chest',seed=5,scale=108)
            s.face([f,g,b[j],b[i]],'chain',seed=4,scale=130)
            continue
        s.face([a[i],a[j],b[j],b[i]],m,fill=m in ('plain','cross'),seed=i,flip=i%3==0,turn=m in ('under','beam'))
    # Fascia at the head of the inset.
    p=V(-1.776,-2.17,1.229)
    s.face([b[16],p,b[17]],'chest',reverse=True)
    s.face([p,b[0],b[17]],'chest',reverse=True)
    b=b[:17]+[p]
    # Matched corner runs in the waist allow the seams above and below
    # to be staggered without skewing the painted grain.
    for i in range(16):
        j=(i+1)%16
        if i==15:
            s.face([b[i],b[i+1],c[i]],'under')
            s.face([b[i+1],p,c[0],c[i]],'iron')
            s.face([p,b[0],c[0]],'beam')
        else:s.face([b[i],b[j],c[j],c[i]],'beam',seed=i)
    for i,m in enumerate(['cross','under','cross','plain','iron','plain','under','cross','plain','iron','cross','plain','under','cross','under','plain']):
        j=(i+1)%16
        s.face([c[i],c[j],d[j],d[i]],m,fill=m in ('cross','plain'),seed=i,flip=i%3==2,turn=m in ('iron','under'))
    # Continuous lid grid. Two raised loose boards occupy strips of the
    # walk surface. Their undersides and the covered portions are omitted.
    rows=[[d[0],d[1],d[2],d[3]],[d[15],V(-.071,-.87,2.55),V(.007,-.866,2.55),d[4]],
          [d[14],V(-.071,-.784,2.55),V(.007,-.78,2.55),d[5]],
          [d[13],V(.029,.663,2.55),V(.106,.676,2.55),d[6]],
          [d[12],V(.029,.747,2.55),V(.106,.76,2.55),d[7]],[d[11],d[10],d[9],d[8]]]
    for j in range(5):
        s.face([rows[j][1],rows[j][2],rows[j+1][2],rows[j+1][1]],'chest',turn=True)
    for col,beg,end,span in [(0,.26,.49,.30),(2,.59,.39,.275)]:
        def interp(r,t):return (1-t)*r[col]+t*r[col+1]
        l=interp(rows[0],beg);r=interp(rows[5],end)
        def slice_at(row,off):
            u=row[col];v=row[col+1]-u;k=unit(r-l);h=V(k[1],-k[0],0)
            return u+v*((np.dot(l-u,h)+off)/np.dot(v,h))
        cuts=[[row[col],slice_at(row,-span*.5),slice_at(row,span*.5),row[col+1]] for row in rows]
        for j in range(5):
            for i in [0,2]:
                s.face([cuts[j][i],cuts[j][i+1],cuts[j+1][i+1],cuts[j+1][i]],'pine' if j%2==0 else 'beam',seed=col+i*7+j,scale=114,turn=j%2==0)
        lo=[cuts[0][1],cuts[0][2],cuts[5][2],cuts[5][1]]
        hi=[v+.05*Z for v in lo]
        s.face(hi,'timber' if col==0 else 'wood',edge=1,scale=104)
        s.strip(lo,hi,'darkwood')
    stitch(s,'stow')
    s.part='drawstring'
    sack(s,-1.385,-1.79,0,.848,.813,1.17,.076,6,True)
    return s

# Width, depth, shoulder height, base centre, lean to right/back, heading,
# shoulder ratio, bail rise, number of sides and arch profile.
loads=[
(2.50,2.01,1.55,  -2.255,-1.26,.121,   -3,-1, -6,.79,.481,6,5),
(1.655,1.175,1.444,  -.046,-.781,.123,    2, 4,  3,.79,.31,4,3),
(1.878,1.061,1.33, -.014,-1.96,.112,   -5,-4,  4,.78,.606,6,3),
(1.868,1.948,1.653,  1.192,-1.198,1.254, 105, 2, -3,.785,.704,6,3),
(2.05,1.286,1.492, -2.435,-.842,2.136,  -3, 1,  6,.77,.373,5,3),
(1.86,1.278,1.46, -.399,-.89,2.001, 8, 6,-12,.787,.644,5,3),
(1.764,1.45,1.129,   1.56,-1.146,2.159, 21, -2, 5,.8,.562,5,3),
(1.496,.84,1.181,  -1.435,-1.967,1.86, -14,-6, 6,.793,.541,5,3),
(2.373,1.604,1.392,-1.835,-1.171,4.125, 8,19,-9,.76,.745,8,5)]
def weight_axes(i):
    w,d,h,x,y,z,a,b,g,r,H,n,bail=loads[i]
    M=rot(a,Y)@rot(-b,X)@rot(g)
    return V(x,y,z),M
def outline(w,d,n):
    if n==4:return loop(0,0,0,w,d)
    if n==5:return [V(a*w,b*d,0) for a,b in [(-.37,-.5),(.5,-.5),(.5,.5),(-.5,.50),(-.50,-.305)]]
    t=.185 if n==6 else .215
    points=[(-.5+t,-.5),(.5-t,-.5),(.5,-.316)]
    if n==8:points+=[(.50,.321),(.34,.50),(-.329,.50),(-.5,.333)]
    else:points+=[(.50,.50),(-.50,.50)]
    points+=[(-.50,-.273)]
    return [V(a*w,b*d,0) for a,b in points]
def load(s,i):
    w,d,h,x,y,z,a,b,g,r,H,n,bail=loads[i]
    base,M=weight_axes(i)
    at=lambda v:base+M@v
    lo=outline(w,d,n)
    bot=[at(v) for v in lo]
    if i in (0,1,2):
        # Pressure has buried the lower rims squarely in the deck.
        for v in bot:v[2]=.108
    top=[at(v*r+Z*h) for v in lo]
    s.part='block'+str(i)
    s.spec.append((s.part,bot+top))
    for j in range(n):
        k=(j+1)%n
        m='lead'
        if j==0 or j==2:
            start=[130,60,195,233,157,34,205,136,275][i]
            if j==2:start=[274,155,30,210,163,221,152,280,106][i]
            m=(start,506, min(500,start+round(length(lo[k]-lo[j])*109)+3),665)
        s.face([bot[j],bot[k],top[k],top[j]],m,seed=i*2+j,top=True,scale=106,flip=(i+j)%3==1)
    s.face(top,(9,513 if i in (0,3) else 533,497,665),seed=i+2,scale=108)
    if i not in (0,1,2):
        for k in range(1,len(bot)-1):
            tri=np.array([bot[0],bot[k+1],bot[k]])
            s.face(tri,'lead',edge=np.argmax(length(np.roll(tri,-1,axis=0)-tri,axis=1)),seed=2+i,scale=101)
    # The lifting eye turns back on itself, with a deep inside arris.
    s.part='bail'+str(i)
    out=w*r*.395; th=max(H*.331,.176)
    arch=[(-1,0),(-.8,1),(.77,1),(1,0)] if bail==3 else [(-1,0),(-.925,.69),(-.577,1),(.55,1),(.936,.701),(1,0)]
    cross=[]
    for j,(xx,zz) in enumerate(arch):
        x0,z0=xx*out,zz*H
        inward=V(-copysign(1,xx),0,0) if zz==0 else V(-xx*.95,0,-zz)
        if bail==3 and zz==1:inward=V(-xx*1.032,0,-1)
        inside=V(x0,0,z0)+inward*th
        p=[V(x0,-th*.52,z0),V(inside[0],-th*.604,inside[2]),V(x0*.91,th*.74,z0*.892)]
        cross.append([at(v+Z*h) for v in p])
    for j,(r1,r2) in enumerate(zip(cross,cross[1:])):
        s.spec.append((s.part+'-'+str(j),r1+r2))
        for k,m in enumerate(['iron','under','iron']):
            l=(k+1)%3
            s.face([r1[l],r2[l],r2[k],r1[k]],m,seed=i+j*8+k,scale=145,top=k!=1)
def stage(s,far):
    s.part='stage'
    # Split and splayed plank ends at the front of the collapsed ramp.
    ends=[(-3.60,-2.25,.162),(-2.33,-2.52,.11),(-1.48,-2.36,.109),(-.70,-2.482,.095),(.027,-2.59,.108),(1.37,-2.29,.132),(2.405,-2.36,.106),(3.6,-2.075,.214)]
    ends=[ends[i] for i in (0,1,4,6,7)]
    if far:ends=[ends[i] for i in (0,3,7)]
    prev=None
    for i,(x,y,h) in enumerate(ends):
        row=[V(x,y,-.3),V(x,y,h),V(x,-.004,h*.944),V(x,-.004,-.3)]
        if i==0:s.face(row,'darkwood',edge=1)
        if prev:
            for j,tex in enumerate(['wood','pine']):
                s.face([prev[j],row[j],row[j+1],prev[j+1]],tex,seed=i,turn=False,scale=102)
        prev=row
    s.face(row,'timber',reverse=True,edge=1)
def weights(far):
    s=Skin('sw-weights'+('-far' if far else ''))
    if far:
        farhill(s)
        return s
    stage(s,False)
    for i in range(len(loads)):load(s,i)
    chain(s)
    return s

def chain(s):
    s.part='chain'
    path=np.array([(-1.501,-.581,5.858),(-1.689,-1.348,5.825),(-1.986,-2.07,4.87),
                   (-2.236,-2.312,4.03),(-2.372,-2.412,3.206),(-2.462,-2.403,2.36),
                   (-2.434,-2.439,1.62),(-2.477,-2.446,.816),(-2.579,-2.45,.218),(-3.257,-2.468,.184)])
    rows=[]
    for i,v in enumerate(path):
        t=unit(path[min(len(path)-1,i+1)]-path[max(0,i-1)])
        y=unit(np.cross(t,X if i<8 else Z))
        x=np.cross(y,t)
        rows.append([v+.162*(x*cos(a)+y*sin(a)) for a in pi/6+np.arange(3)*2*pi/3+(i%2)*.78])
    for i,(r,q) in enumerate(zip(rows,rows[1:])):
        for j in range(3):
            k=(j+1)%3
            s.face([r[k],q[k],q[j],r[j]],'iron' if i==7 and j==0 else 'stud' if length(r[k]-q[k])<1.0 and i not in (6,7) else 'chain',seed=i,scale=105)
    s.face(rows[0],'iron',reverse=True)
    s.face(rows[-1],'iron')
def farhill(s):
    # The two landing levels on the left share a ridge. Keep the negative
    # space between the fallen weight and the upright mass on the left.
    s.part='left'
    def band(a,b,mat='lead',n=0):
        for i in range(len(a)):
            j=(i+1)%len(a)
            s.face([a[i],a[j],b[j],b[i]],mat,seed=i*3+n,scale=104,top=mat=='lead')
    a=[V(x,y,-.30) for x,y in [(-3.55,-2.42),(-1.042,-2.56),(.934,-2.552),(.901,-.34),(-1.15,-.31),(-3.576,-.182)]]
    b=[V(*q) for q in [(-3.351,-2.145,1.73),(-1.194,-2.584,1.695),(.675,-2.142,1.467),(.642,-.158,1.506),(-1.147,-.079,1.665),(-3.291,-.303,1.558)]]
    d=[V(*q) for q in [(-3.14,-1.314,3.514),(-1.758,-2.481,3.432),(.332,-1.295,3.706),(.599,-.312,3.316),(-1.36,-.05,3.376),(-3.462,-.253,3.51)]]
    band(a,b,n=3);band(b,d,n=1)
    base,M=weight_axes(8)
    lo=[V(*q) for q in [(-2.988,-1.646,4.586),(-.837,-1.939,4.348),(-.549,-.517,3.735),(-2.649,-.33,3.723)]]
    hi=[base+M@v for v in loop(0,0,1.392,1.688,1.178)]
    s.face([d[0],d[1],lo[1],lo[0]],(11,552,499,664))
    s.face([d[1],d[2],lo[1]],'lead')
    s.face([d[2],d[3],lo[2],lo[1]],'lead')
    s.face([d[3],d[4],lo[2]],'lead')
    s.face([d[4],d[5],lo[3],lo[2]],'lead')
    s.face([d[5],d[0],lo[0],lo[3]],'lead')
    band(lo,hi,n=1)
    s.face(hi,(7,539,493,662))
    s.part='crown'
    def grip(i,l,w,d):
        base,M=weight_axes(i)
        h=loads[i][2]
        low=[base+M@V(x,y,h) for x,y in [(-w*.5,-d*.51),(w*.5,-d*.51),(0,.55*d)]]
        high=[base+M@V(x,y,h+l) for x,y in [(-w*.42,-d*.445),(w*.42,-d*.445),(0,.48*d)]]
        if i==8:
            s.strip(low,high,(134,551,300,661))
            s.face(high,'iron')
        else:
            s.face([low[0],low[1],high[1],high[0]],(134,551,300,661))
            s.face([low[1],low[2],high[1]],'lead')
            s.face([high[0],high[1],low[2]],'lead')
            s.face([low[2],low[0],high[0]],'lead')
    grip(8,.744,1.295,.42)
    s.part='base'
    a,b,c,d=[V(*x) for x in [(1.005,-2.466,-.3),(3.254,-2.31,-.3),(3.222,-.011,-.3),(.967,-.333,-.3)]]
    e,f,g,h=[V(*x) for x in [(1.4,-2.131,2.154),(2.87,-1.833,1.531),(3.022,-.48,1.514),(1.346,-.113,2.13)]]
    s.face([a,b,f,e],'lead',edge=3,top=True,seed=3)
    s.face([b,c,g,f],'lead')
    s.face([c,d,h,g],'lead',edge=1,top=True,seed=4)
    s.face([d,a,e,h],'lead')
    s.face([e,f,g,h],'lead',edge=1)
    s.part='tilted'
    base,M=weight_axes(6)
    lo=[base+M@v for v in loop(0,0,0,1.768,1.35)]
    hi=[base+M@v for v in loop(0,0,1.129,1.402,1.152)]
    band(lo,hi,n=5)
    s.face(hi,(4,538,497,665));s.face(lo,'lead',reverse=True)
    s.part='bar'
    grip(6,.565,1.033,.41)
    s.part='side iron'
    line(s,[(2.829,-1.139,.891),(3.473,-1.041,.666)],.34,'lead',far=True)
    s.part='guy'
    line(s,[(-1.695,-1.249,5.819),(-2.391,-2.487,3.455)],.168,'chain',far=True,ridge=(1,(-.113,.096,-.041)))
    line(s,[(-2.391,-2.48,3.455),(-2.599,-2.484,.09)],.168,'chain',far=True,ridge=(0,(-.11,-.10,.033)))

def stitch(s,part):
    # Connect lid cuts to the adjacent boards without a change of texture.
    tris=[(p,u,m,n) for p,u,m,n in s.f if n==part]
    vertices=np.unique(np.vstack([p for p,*_ in tris]),axis=0)
    s.f=[t for t in s.f if t[3]!=part];s.pieces[part]=0;s.part=part
    while tris:
        p,u,m,n=tris.pop()
        for j in range(3):
            k=(j+1)%3;l=(k+1)%3;v=p[k]-p[j]
            t=(vertices-p[j])@v/(v@v)
            hit=np.where((t>1e-5)&(t<1-.00001)&(length(vertices-p[j]-t[:,None]*v,axis=1)<1e-6))[0]
            if len(hit):
                a=vertices[hit[0]];b=u[j]+t[hit[0]]*(u[k]-u[j])
                tris.append((np.array([p[j],a,p[l]]),np.array([u[j],b,u[l]]),m,n))
                tris.append((np.array([a,p[k],p[l]]),np.array([b,u[k],u[l]]),m,n))
                break
        else:s.add(p,u,m)
