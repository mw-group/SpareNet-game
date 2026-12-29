# Folded sheet enclosures are developed from their actual side elevations.
# Sections share edges all the way along the toe kick and the slanted fascia.
def house(xs,profile,pattern,ends,insets):
    prev=None
    for j,x in enumerate(xs):
        side=[(x,y,z) for y,z,t in profile]
        if not j or j==len(xs)-1:
            if M.name=='switchgear':
                for k,t in enumerate([black,'bed',dark,None,'band','panel',shade,'bed',light]):
                    patch=[side[k],side[-k-1],side[-k-2],side[k+1]]
                    if k==3:coursed(patch,[.5],['panel','panel'])
                    else:paintquad(patch,t)
            else:
                for k,t in enumerate([black,'bed',dark,'panel',shade,dark]):
                    paintquad([side[k],side[-k-1],side[-k-2],side[k+1]],t)
                flat(side[6:16],'panel')
        if j:
            for i,(y,z,t) in enumerate(profile):
                if t==None:continue
                k=(i+1)%len(side)
                p=[prev[i],side[i],side[k],prev[k]]
                m=pattern(j-1,t) if type(t)==int else t
                if type(t)==int and m and type(m)==list:
                    recess(p,*m)
                else:paintquad(p,m)
        prev=side

def recess(p,face,b=.022,depth=.013,trim1=dark,trim2=light):
    a,b0,c,d=map(V,p)
    x=(b0-a).normalized()
    z=(d-a).normalized()
    nor=x.cross(z).normalized()
    P=[a+(x+z)*b,b0+(-x+z)*b,c-(x+z)*b,d+(x-z)*b]
    q=[v+nor*depth for v in P]
    walls(p,P,trim1)
    walls(P,q,[light if depth<0 else dark,trim2,dark if depth<0 else light,trim2])
    paintquad(q,face)

def coursed(p,heights,textures):
    edge=[(p[0],p[1])]
    for t in heights:edge.append((M.split(p[0],p[3],t),M.split(p[1],p[2],t)))
    edge.append((p[3],p[2]))
    for (a,b),(c,d),tex in zip(edge,edge[1:],textures):
        paintquad([a,b,d,c],tex)
def fascia(p,texture,instruments=(),lamps=(),latches=(),switches=(),handle=False):
    paintquad(p,texture)
    c,A,B,N=frame(p)
    holes=[]
    W=(V(p[1])-V(p[0])).length;H=(V(p[3])-V(p[0])).length
    def center(x,y):return c+A*((x-.5)*W)+B*((.5-y)*H)
    for x,y,r,k in instruments:
        t=center(x,y)
        sp=[(0,r),(.021,r,trim('iron',3,.17,.73)),(.032,r-.006,'bolt'),(.032,r-.021,trim('cord',2)),(.020,r-.021,'iron')]
        holes.append(post(t,B,A,N,36 if r>.1 else 28,sp,'dial' if k else 'gauge')[0])
    for x,y,k in lamps:
        t=center(x,y)
        sp=[(0,.026),(.013,.026,trim('iron',1,.19,.78)),(.013,.015,'bolt'),(.028,.015,k)]
        holes.append(post(t,B,A,N,8,sp,k)[0])
    for x,y,w,h,k in latches:
        a=quad(p,(x-.5)*W,(.5-y)*H,w,h)
        extrude(a,N,[(.015,1,'iron'),(.026,.81,'bolt'),(.039,.81,k)],k)
        holes.append(a)
    for x,y,k,v in switches:
        a=quad(p,(x-.5)*W,(.5-y)*H,.053,.091)
        h=extrude(a,N,[(.014,1,'shadow')])
        q=[u+N*(.011 if (j<2)^v else .035) for j,u in enumerate(h)]
        walls(h,q,'iron')
        t=avg(q)
        cap0=[t+(v-t)*.828+N*.0105 for v in q]
        walls(q,cap0,light if k=='bolt' else region(k,0,.12,.27,.34))
        off=.075+(.67*x+.44*y)% .74
        paintquad(cap0,region(k,off,.14,off+.117,.87))
        holes.append(a)
    if handle:
        t=center(.882,.457);r=.014;hh=.101
        path=[t+B*hh,t+B*hh+N*.023,t+B*(hh-.027)+N*.05,t-B*(hh-.027)+N*.05,t-B*hh+N*.023,t-B*hh]
        q=swept(path,r,8,'bolt',normal=A)
        holes.extend([q[0],q[-1]])
    if texture=='door':
        holes.append(louvers(p, .5,.795,.682,.198,7))
    if holes:pierce(p,holes)

def louvers(p,x,y,w,h,count):
    c,A,B,N=frame(p)
    W=(V(p[1])-V(p[0])).length;H=(V(p[3])-V(p[0])).length
    start=c+A*((x-.5)*W)+B*((.5-y-h*.5)*H)
    step=h*H/count
    rows=[]
    for k in range(count):
        for v,l in [(0,0),(.31,-.021),(.67,-.021),(.866,-.01)]:
            rows.append([start+B*((v+k)*step)+A*(w*W*m)+N*l for m in [-.5,.5]])
    rows.append([start+B*(h*H)+A*(w*W*m) for m in [-.5,.5]])
    # Share each fin's ends with the lips of the recess.
    for j,(a,b) in enumerate(zip(rows,rows[1:])):
        paintquad([a[0],a[1],b[1],b[0]],['iron','shadow','shadow','bolt'][j%4])
    for k in [0,1]:
        for j in range(count):
            # Two sides taper continuously back to the panel surface.
            loop=[v[k] for v in rows[j*4:j*4+5]]
            flat(loop,'iron')
    return [r[0] for r in rows[::4]]+[r[1] for r in rows[::4][::-1]]
def slotted(p):
    paintquad(p,'vent')
    pierce(p,[louvers(p,.5,.5,.902,.873,10)])

def access(p,i):
    fascia(p,'door',[(.371,.235,.099,i%2)],[(.646,.155+.081*k,c) for k,c in enumerate(['wheel','gold',bright[0]])],
           [(.04,y,.028,.122,'iron') for y in [.202,.787]],handle=True)
def breaker(p):
    fascia(p,'breaker',[],[(.34+.16*k,.202,c) for k,c in enumerate(['wheel','gold','teal'])],
           [(.5,.608,.257,.069,'wheel')])
def bank(p,i):
    if i in [1,3]:
        fascia(p,'panel',[(.50,.21,.09,i==1)],[(.17+.33*k,.44,c) for k,c in enumerate(['wheel','gold','teal'])],
               [(.5,.813,.141,.084,'wheel')],[(.31,.615,'bolt',False),(.69,.615,'bolt',True)])
    else:
        fascia(p,'board',[(.26,.268,.131,i==2),(.74,.268,.131,i!=2)],
               [(.26+.48*j+(k-1.5)*.102,.626,['wheel','gold','teal','iron'][(i+j+k)%4]) for j in [0,1] for k in range(4)],
               [],[(.11+.13*k,.849,'wheel' if k==2 else 'bolt',(i+k)%3==1) for k in range(7)])
def keys(p):
    fascia(p,'iron',[],[],[(.246+.254*j,.5,.031,.059,['gold','wheel','bolt'][j]) for j in range(3)])
def switchgear():
    Body('switchgear')
    front=region('door',.16,.45,.8,.59)
    def panel(j,t):
        if t==1:return [lambda p:access(p,j),.017,.021,aqua,dark]
        if t==2:return ['panel' if j%3 else lambda p:coursed(p,[.5],['vent','vent']),.017,.017,shade,dark]
        if t==3:return [rotated('panel'),.017,-.017,shade,dark]
        if t==4:return [breaker if j in (1,2) else slotted,.022,.024,aqua,dark]
        if t==5:return [slotted,.020,.016,shade,dark]
        if t==6:return [rotated('panel'),.019,.015,shade,dark]
    profile=[(-.195,0,black),(-.195,.073,'bed'),(-.195,.145,dark),(-.219,.163,1),
             (-.219,1.326,'band'),(-.219,1.392,4),(-.219,1.86,shade),(-.255,1.90,'bed'),
             (-.300,1.965,light),(-.261,2,3),(.261,2,light),(.3,1.965,'bed'),
             (.28,1.90,shade),(.268,1.86,5),(.268,1.392,'band'),(.268,1.326,2),
             (.268,.163,dark),(.226,.145,'bed'),(.226,.073,black),(.226,0,None)]
    house([-1.2,-.60,0,.6,1.2],profile,panel,'panel',0)
    finish()

def desk():
    Body('desk-control')
    def panel(j,t):
        if t==1:
            return ['panel' if j in (0,4) else slotted,.016,.016,shade,dark]
        if t==2:
            return [lambda p:bank(p,j),.019,.016,bright,dark]
        if t==3:
            return [slotted if j in [1,3] else 'panel',.017,.012,shade,dark]
        if t==4:return [keys if j in [1,3] else 'band',.013,.015,bright,dark]
    profile=[(-.249,0,black),(-.249,.046,'bed'),(-.249,.104,dark),(-.295,.137,1),
         (-.295,.574,shade),(-.322,.618,dark),(-.425,.678,'bed'),(-.45,.733,light),
         (-.433,.763,4),(-.271,.763,light),(-.247,.782,2),(.285,1.079,bright),
         (.329,1.10,'band'),(.421,1.10,light),(.45,1.067,shade),(.45,.719,'bed'),
         (.45,.665,dark),(.407,.605,3),(.407,.137,shade),(.36,.104,'bed'),(.36,.046,black),(.36,0,None)]
    house([-1.30,-.601,-.346,.346,.601,1.30],profile,panel,'panel',0)
    finish()
