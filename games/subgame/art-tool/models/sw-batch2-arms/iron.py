from brush import *
import forge as F
from math import tau
def plane(b,sole):
    x=b.x;y=b.y
    shade=b.ink*.85+18*noise(x*19+y*3,y*4,10)+11*b.flow
    if sole:
        z=201+shade*.53+17*go(y+.25*x+.06*b.wash,.77,.07)
        z-=b.dab(.39,.25,.6,.08,.13,.44)*18+17*b.dab(.67,.68,.38,.03,.25)
        z+=21*b.dab(.45,.44,.59,.083,.16,.36)
        z-=31*go(x+.17*y+.06*b.rag,.94,.12)
        # impressed button
        u=(x-.5);v=(y-.33)*2
        r=sqrt(u*u+v*v)+.003*b.fine
        z=mix(z,92+35*b.wash-312*v,go(.103-r,0,.014))
        z+=stripe(r,.118,.009,.011)*(24+v*266)
        z-=stripe(r,.097,.01,.013)*69
        z+=stripe(r,.076,.009,.012)*(22-v*467)
        z+=stripe(r,.063,.009,.012)*34
        z+=b.dab(.475,.308,.021,.006)*42
        return z
    z=113+shade+22*go(y+.5*x,.82,.065)-27*stripe(x,.5,.21,.18)
    z-=38*band(y,.06,.64,.06)*stripe(x,.61,.16,.19)
    for c in [(-40+70)/240,(61+70)/240]:
        r=sqrt((x-.5)**2+4*(y-c)**2)+.019*b.rag
        z-=go(.205-r,0,.094)*66
        z-=stripe(r,.158,.016,.018)*47
        z+=stripe(r,.191,.008,.017)*58
    return z
def wall(b):
    x=b.x;y=b.y
    y1=y+.018*b.rag+.019*b.grit
    t=2*abs(x-.5)
    z=76+52*go(x,.5,.016)+b.ink*.91+16*b.flow+6*b.fiber
    z+=18*go(.3-t,0,.03)+24*stripe(x,.156,.024,.013)
    z-=22*go(t,.842,.013)
    z=mix(z,57+b.ink+9*b.flow,go(t,.906,.07))
    z+=22*stripe(y1,.33,.12,.07)
    z-=33*go(y1,.56,.22)
    z+=21*stripe(y1,.67,.034,.048)
    z-=42*stripe(y1,.814,.027,.043)
    z=mix(z,148+36*b.grit+30*b.flow+28*b.wash,go(y1,.867,.032))
    z=mix(z,238+.42*b.ink,go(y1,.918,.021)*go(b.flow+.65*b.grit,-.67,.42))
    z=mix(z,178+b.ink+27*b.flow,go(.137-y1,0,.07))
    z=mix(z,241+b.ink*.42,go(.036-y1,0,.047)*go(b.wash,-.52,.37))
    z+=stripe(x+.006*b.rag,.5,.009,.009)*49
    z+=stripe(x+.004*b.rag,.108,.008,.011)*67*go(b.cloud+.33*b.rag,.02,.44)
    z+=stripe(x+.003*b.rag,.897,.01,.016)*95*go(b.wash+.59*b.rag,-.05,.37)
    rng=np.random.default_rng(74)
    for i in range(57):
        a,c=rng.random(2);w=rng.uniform(.002,.016)
        z+=b.dab(a,c,w,w*3,rng.uniform(-3,3),.78)*rng.choice([-48,-29,49,73])
    return z
def haft(b):
    x=b.x;y=b.y
    v=x+.009*b.rag
    # steel shanks curved back into turned fruitwood
    d=minimum(y,1-y)+b.rag*.003
    z=43+b.ink*.81+22*b.flow+15*b.fiber+18*band(v,.32,.69,.05)
    z+=stripe(v,.182,.052,.038)*50+stripe(v,.765,.059,.052)*91
    z-=stripe(v,.58,.049,.03)*23
    z=mix(z,192+.78*b.ink,stripe(d,.028,.015,.009)*go(b.fiber+.41*b.rag,-.55,.42))
    z-=stripe(d,.052,.008,.009)*46
    z+=stripe(d,.235,.013,.011)*41
    z+=stripe(d,.27,.007,.01)*92
    z+=stripe(x,.77,.023,.033)*go(.25-d,0,.12)*64
    t=x+.012*sin(21*y+x*21)+.012*b.wash+.016*b.flow
    wood=39+b.ink*.63+10*b.fiber+12*noise(t*66,y*8,23)+8*b.flow
    wood+=go(sin(t*tau),.62,.22)*26+go(sin(t*tau),.94,.09)*20
    wood+=band(t,.67,.85,.043)*22
    wood+=stripe(t,.74,.035,.047)*48*go(b.wash,-.38,.54)
    wood+=22*stripe(d,.318,.026,.011)
    wood-=stripe(d,.341,.005,.006)*41
    wood+=stripe(d,.348,.003,.005)*32
    z=mix(z,wood,go(d,.286,.006))
    z=mix(z,15+9*b.rag,stripe(d,.283,.008,.009))
    return z
def build():
    a=Sheet(44)
    a.cut('sole',5,5,160,318,plane,True)
    a.cut('deck',175,5,160,318,plane,False)
    a.cut('grip',345,5,162,318,haft)
    a.cut('belly',5,333,502,174,wall)
    sew(a,'belly','belly',1,10);sew(a,'grip','grip',1,7)
    b=F.Body('iron',a);s=F.Body('sole',a)
    shape=[(0,-70),(39,-70),(53,-65),(59,-48),(60,5),(57,43),(50,80),(38,113),(23,141),(10,159),(0,170)]
    shape=shape+[(-x,y) for x,y in shape[9:0:-1]]
    ar=np.array(shape+[shape[0]])
    xs=np.r_[0,np.cumsum(np.linalg.norm(np.diff(ar,axis=0),axis=1))];xs/=xs[-1]
    prev=None
    for j,(scale,z,t) in enumerate([(.86,70,0),(.971,82,.149),(1,133,.73),(.998,151,.87),(.946,160,1)]):
        row=[]
        for x,y in shape:
            X=x*scale;Y=scale*(y-40)+40
            if j==0:Y=y*.88 if y<=0 else y*.78
            Z=z+(max(0,y-76)*.26 if j==1 else max(0,y-106)*.095 if j==2 else 0)
            row.append(b.vert(X,Y,Z))
        if not j:deck=row
        else:b.bridge(prev,row,'belly',last,t,xs)
        prev=row;last=t
    sole=[s.vert(*b.v[i]) for i in row]
    uv=lambda x,y,z:(x/120+.5,(y+70)/240)
    s.planar(sole,'sole',uv)
    lower=[(-40,70,16,0),(-40,61,15,0),(-42,55,10,-21),(-55,35,8.5,-23),(-60,20,9.5,0),(-54,6,11,45),(-40,0,13,90),(-30,0,14,90),(0,0,17,90)]
    path=lower+[(18-y,z,r,180-theta) for y,z,r,theta in lower[-2::-1]]
    path[-1]=(61,70,16,180);path[-2]=(61,61,15,180)
    last=None
    for m,(y,z,r,angle) in enumerate(path):
        t=angle*pi/180
        row=[b.vert(r*sin(i*tau/8),y-r*cos(i*tau/8)*cos(t),z-r*cos(i*tau/8)*sin(t)) for i in range(8)]
        u=[0,.032,.057,.13,.19,.23,.282,.36,.5,.64,.718,.77,.81,.87,.943,.968,1][m]
        if last is not None:b.bridge(last,row,'grip',ht,u)
        else:base=row
        ht=u;last=row
    # Integral sockets on a single top skin with both footprints cut out.
    p=b.vert(0,b.v[deck[4]][1],70)
    bottom=deck[:5]+[p]+deck[16:]
    upper=[p]+deck[4:17]
    for q,h,table in [(bottom,base,[0,1,2,2,3,4,5,6,6,7]),(upper,[row[(4-i)%8] for i in range(8)],[0,1,2,2,3,3,4,4,4,5,5,6,6,7])]:
        for j,v in enumerate(q):
            k=(j+1)%len(q)
            f=[v,q[k],h[table[k]]]
            if table[j]!=table[k]:f.append(h[table[j]])
            b.planar(f,'deck',uv)
    return [b.fix(),s.fix()]
