from studio import *
from ward import inset
regions['rail']=(6,715,87,970)
# Board coordinates as seen when reading. The original text faces Blender +Y.
half=[(44,-246),(73,-223),(186,-223),(200,-211),(200,-185),(185,-173),(180,157),(197,173),(197,195),(181,205),(140,204),(98,216),(62,239),(26,246)]
border=half+[(0,263)]+[(-x,y) for x,y in half[::-1]]
leaf=[(-161,-186),(-117,-181),(-78,-185),(-3,-181),(38,-187),(77,-180),(142,-188),(162,-184),
      (149,-138),(154,-87),(148,-18),(157,47),(151,73),(155,136),(164,168),(86,164),(21,169),
      (-24,165),(-104,171),(-159,165),(-151,118),(-157,57),(-151,26),(-157,-53),(-149,-126)]
post=[(0,144),(16,170),(42,156),(69,84),(108,47),(125,57),(143,39),(176,42),(223,64),(250,57),(289,35),(313,46),(332,39)]
def mount():
    s=Shape('p-note')
    local={}
    def pin(x,y,w):
        k=s.add((-x,-40+y*.294+w*.9558,592+y*.9558-w*.294))
        local[k]=(x,y)
        return k
    def xy(k):return local[k]
    def uv(k):
        x,y=xy(k)
        return (x/404+.5,(y+248)/514)
    # Rolled timber edge and a socket that actually opens onto the post.
    inner=inset(border,10,False)
    outer=[pin(x,y,17) for x,y in border];rear=[pin(x,y,-17) for x,y in border]
    rim=[pin(x,y,29) for x,y in inner];back=[pin(x,y,-29) for x,y in inner]
    s.planar(outer,rim,'paper',uv)
    s.planar(rear,back,'planks',uv)
    s.cap(back,'planks',uv)
    for i in range(1,len(outer)):
        q=[outer[i-1],outer[i],rear[i],rear[i-1]]
        a,b=np.array(border[i-1]),np.array(border[i])
        t=np.linalg.norm(a-b)/370
        s.face(q,'rail',[(0,0),(0,t),(1,t),(1,0)])
    last=None
    for z,r in post:
        # Eight flutes broaden into a splayed moulded foot
        a=s.ring(8,z,r,-50-37*smooth((z-36)/66)-15*smooth((z-275)/75),phase=0)
        if not last:s.cap(a,'stub',lambda k:(s.v[k][0]/290+.5,(s.v[k][1]+50)/290+.5))
        else:s.band(last[2:]+last[:2],a[2:]+a[:2],'stem',q,z/366,repeat=2)
        q=z/366;last=a
    # eight sided capital into the rectangular mortise
    sock=[rear[-1],outer[-1],outer[0],rear[0]]
    s.band(last[2:]+last[:2],sock[1:]+sock[:1],'stem',q,1,repeat=2)
    paper=[]
    for j,(x,y) in enumerate(leaf):
        w=40+3*sin(j*3.45)+(8 if j in (0,7,12,14,19) else 0)
        paper.append(pin(x,y,w))
    s.patch([rim,paper],xy,'paper',uv)
    # The die sits in a cutout in the parchment. Raised irregular rim, sunken stamp.
    rosette=[]
    for r,d in [(37,42),(40,55),(30,64),(24,54)]:
        a=[]
        for j in range(14):
            b=j*TAU/14
            rr=r*(1+.054*cos(5*b+1)+.046*sin(3*b))
            a.append(pin(-98+rr*sin(b),-114+rr*cos(b),d+1.6*sin(b*4)))
        rosette.append(a)
    def die(k):
        x,y=xy(k);return (.5+(x+98)/90,.5+(y+114)/90)
    s.patch([paper,rosette[0]],xy,'paper',uv,'hard-light')
    s.band(rosette[0],rosette[1],'drips',0,.74,'soft')
    s.planar(rosette[1],rosette[2],'seal',die,'soft')
    s.planar(rosette[2],rosette[3],'seal',die,'soft')
    s.cap(rosette[3],'seal',die,'soft')
    return s
def carving(c,x,y,half,w):
    path=curve(*half)
    d=dist(x,y,path)
    hi=dist(x,y-w*.48,path)
    c*=cc(1-.7*ga(d,w))
    c+=mul(ga(hi,w*.43),[108,64,24])
    return c
def board(u,v,show):
    x=(u-.5)*404;y=v*514-248
    X=abs(x)
    s=speck(u*2,v)
    d=dist(x,y,border,True)
    # Root wood and cross-grain rails
    g=.98+.18*wave(13*u+v*4)+.08*s
    c=sample('oak',u,v)*cc(.72+.24*v+.04*s)
    z=abs(y+6)
    c*=cc(1-.58*ga(z-161,13))
    rail=sample('oak',.55+(y%80)/375,u)*cc(g*.8)
    if not show:
        # Gilt brass nail heads and a shaped cross brace, keyed into two outer boards
        a=X-.06*y
        dist1=abs(a-129)
        beam=sample('oak',.05+dist1/132,v)
        c*=cc(1-.62*ga(dist1-17,11))
        beam*=cc(1-.44*ga(dist1-16,3))
        beam+=mul(ga(dist1-12,2.4),[72,43,25])
        c=mix(c,beam,smooth((21-dist1)/4))
    c=mix(c,rail,smooth((z-165)/4))
    c=fillet(c,z-175,4.8,g*.88)
    if not show:
        c=fillet(c,z-201,3.4,g*.96)
        for a in (-1,1):
            for b in (-1,1):
                c=button(c,x-152*a,y-(185*b-6),9)
                c=button(c,x-132*a-b*8,y-109*b,7)
    c=carving(c,X,y,[(6,179),(49,232),(80,186),(147,186)],8)
    c=carving(c,X,y,[(6,-222),(59,-178),(92,-221),(142,-191)],6)
    # Crest line: rubbed chamfer and a dark cut just below it
    c*=cc(1-.55*ga(d-14,3.4))
    c+=mul(ga(d-9,3.4)*g,[85,51,28])+mul(ga(d-2,5),[32,20,9])
    c=flame(c,x,y-211,62)
    c=button(c,x,y+212,13)
    # Chipped varnish, kept away from the paper
    c+=mul(ga(d-8,3)*cl(2*speck(u*5,v*3)-.67),[64,50,29])
    for xx,yy,L in [(152,186,7),(-71,209,6),(-112,-209,15),(39,-220,6),(114,-188,8)]:
        c+=mul(ga(x-xx,L)*ga(y-yy-.32*(x-xx),1.3),[107,75,55])
        c*=cc(1-.49*ga(x-xx,L)*ga(y-yy-.32*(x-xx)-2,1))
    if show:
        # Wisps on the two narrow stiles
        c=carving(c,X,y,[(164,-148),(141,-103),(198,-22),(165,35)],5)
        c=carving(c,X,y,[(165,35),(147,66),(187,98),(161,154)],5)
        # paper is fitted against a hand-cut closed loop
        mask=np.zeros_like(x,bool)
        for (a,b),(e,f) in zip(leaf,leaf[1:]+leaf[:1]):
            if f!=b:mask^=((y>b)!=(y>f))&(x<a+(e-a)*(y-b)/(f-b))
        dl=dist(x,y,leaf,True)
        c*=cc(1-.79*ga(dl,9))
        page=sample('letter',x/314+.5,(y+181)/348,.004)
        page=page*[1.04,1.065,1.12]
        page*=cc(1-.2*ga(dl-2,5)-.28*ga(dl,2))
        page+=mul(ga(dl-6,2.3),[25,19,12])
        page*=cc(1-.69*ga(np.hypot(x+98,y+119)-36,9))
        page=button(page,x,y-143,15)
        c=mix(c,page,cl(.5+np.where(mask,dl,-dl)/1.65))
    return c
@tile('paper')
def paper(u,v):return board(u,v,True)
@tile('planks')
def planks(u,v):return board(u,v,False)
@tile('rail')
def rail(u,v):
    c=sample('oak',u*.205,v)*.74
    return c+mul(ga(abs(u-.5)-.42,.045),[54,28,10])
@tile('stub')
def stub(u,v):
    return sample('oak',u,v)*cc(.55+.12*wave(np.hypot(u-.5,v-.5)*68))
@tile('stem')
def turned(u,v):
    y=v*366
    t=u*TAU
    c=sample('oak',.013+u*.976,v)*cc(.75+.29*wave(t*2)+.07*speck(u,v))
    light=.87+.36*wave(t*2)+.15*np.sin(t*7)
    c*=cc(np.interp(y,[0,16,29,51,75,106,125,140,162,194,238,272,290,338,365],[.5,.91,1.23,1.18,.94,.56,1.1,.72,.54,.91,1.26,.95,.65,.84,.44]))
    c+=mul(ga(y-38,4)+ga(y-74,5)+.6*ga(y-256,8),[68,32,12])
    for z,w in [(18,8),(104,6),(125,14),(278,6),(313,12)]:
        c=fillet(c,y-z,w,light)
    c+=mul(ga(u-.22,.064)*ga(y-229,31),[64,31,19])
    c=flame(c,(u-.5)*209,y-217,56)
    # The post flares out in the footprint. Short chisel cuts catch a gold rim.
    a=abs((u*4)%1-.5)
    c=fillet(c,y-47-11*(1-2*a)**2,3.5,light*.93)
    c+=mul(ga(a-.48,.065)*ga(y-63,18),[62,33,18])
    return c
