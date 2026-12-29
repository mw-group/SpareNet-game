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
def bank(p):
    # A pair of six-key banks, rotary meter and disconnect.
    coursed(p,[.31,.41,.48,.88],[ 'breaker', 'band', shade,
        region('instruments',.073,.046,.469,.507),region('instruments',.06,.539,.49,.675)])
def access(p):
    coursed(p,[.186,.225],[region('panel',0,.16,1,.56),'band','door'])
def switchgear():
    Body('switchgear')
    front=region('door',.16,.45,.8,.59)
    def panel(j,t):
        if t==1:return [access,.017,.025,aqua,dark]
        if t==2:return ['panel' if j%3 else 'vent',.017,.017,shade,dark]
        if t==3:return [rotated('panel'),.017,-.017,shade,dark]
        if t==4:return ['breaker' if j in (1,2) else region('door',.06,.685,.94,.982),.022,.024,aqua,dark]
        if t==5:return [region('door',.035,.643,.965,.99),.020,.016,shade,dark]
        if t==6:return [rotated('panel'),.019,.015,shade,dark]
    profile=[(-.226,0,black),(-.226,.073,'bed'),(-.226,.145,dark),(-.274,.163,1),
             (-.274,1.326,'band'),(-.274,1.392,4),(-.274,1.86,shade),(-.28,1.90,'bed'),
             (-.300,1.965,light),(-.261,2,3),(.261,2,light),(.3,1.965,'bed'),
             (.28,1.90,shade),(.274,1.86,5),(.274,1.392,'band'),(.274,1.326,2),
             (.274,.163,dark),(.226,.145,'bed'),(.226,.073,black),(.226,0,None)]
    house([-1.2,-.60,0,.6,1.2],profile,panel,'panel',0)
    finish()

def desk():
    Body('desk-control')
    def panel(j,t):
        if t==1:
            return ['panel' if j in (0,4) else region('door',0,.621,1,1),.016,.016,shade,dark]
        if t==2:
            return [('instruments' if j!=2 else region('instruments',1,0,0,1)) if j in [0,2,4] else bank,.019,.016,bright,dark]
        if t==3:
            return ['vent' if j in [1,3] else 'panel',.017,.012,shade,dark]
        if t==4:return [region('instruments',.19,.69,.64,.975) if j in [1,3] else 'band',.013,.015,bright,dark]
    profile=[(-.249,0,black),(-.249,.046,'bed'),(-.249,.104,dark),(-.295,.137,1),
         (-.295,.574,shade),(-.322,.618,dark),(-.425,.678,'bed'),(-.45,.733,light),
         (-.433,.763,4),(-.271,.763,light),(-.247,.782,2),(.285,1.079,bright),
         (.329,1.10,'band'),(.421,1.10,light),(.45,1.067,shade),(.45,.719,'bed'),
         (.45,.665,dark),(.407,.605,3),(.407,.137,shade),(.36,.104,'bed'),(.36,.046,black),(.36,0,None)]
    house([-1.30,-.601,-.346,.346,.601,1.30],profile,panel,'panel',0)
    finish()
