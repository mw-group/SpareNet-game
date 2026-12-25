"""Hand-built edge loops. Model space is millimetres, Z up.
A chart's coordinates are continuous across every edge except the cut at its back."""
from math import *
import numpy as np
V=[];W=[];F=[];T=[];labels=[]
def add(p,w='head'):
    V.append(tuple(p))
    W.append({w:1} if type(w)==str else w)
    return len(V)-1
def sat(x):return min(1,max(0,x))
def smooth(x):
    x=sat(x);return x*x*(3-2*x)
def blend(a,b,t):
    t=sat(t)
    return {a:1-t,b:t}
def face(tag,ids,uv):
    if len(ids)==4:
        pts=np.array([V[i] for i in ids])
        d0,d1=[np.linalg.norm(pts[i]-pts[i+2]) for i in range(2)]
        for sub in ([(0,1,2),(2,3,0)] if d0<=d1 else [(0,1,3),(3,1,2)]):
            face(tag,[ids[i] for i in sub],[uv[i] for i in sub])
        return
    F.append(ids);labels.append(tag);T.append(uv)
def line(r,y,us=None):
    n=len(r)
    return [(i,(k/n if us is None else us[k],y)) for k,i in enumerate(list(r)+[r[0]])]
def join(tag,r,s,omit=()):
    i=j=0
    while i<len(r)-1 or j<len(s)-1:
        a=r[i+1][1][0] if i<len(r)-1 else 99
        b=s[j+1][1][0] if j<len(s)-1 else 99
        q=[r[i]]
        skip=(i in omit)
        if a<=b+1e-6:i+=1;q.append(r[i])
        if b<=a+1e-6:j+=1;q.append(s[j])
        q.append(s[j-(b<=a+1e-6)])
        if not skip:face(tag,*zip(*q))
def bridge(tag,r,s,y,z,omit=()):
    join(tag,line(r,y),line(s,z),omit)
def patch(tag,r,s,ur,us):
    for i in range(len(r)):
        j=(i+1)%len(r)
        face(tag,[r[i],r[j],s[j],s[i]],[ur[i],ur[j],us[j],us[i]])
def circle(n,scale=.5):
    return [(.5+scale*sin(t*tau/n),.5-scale*cos(t*tau/n)) for t in range(n)]
def seal(tag,r,uv,c,center=(.5,.5)):
    for i,b in enumerate(r):face(tag,[r[i-1],b,c],[uv[i-1],uv[i],center])
def tip(tag,r,y,z,c):
    for i,a in enumerate(r):
        face(tag,[a,r[(i+1)%len(r)],c],[(i/len(r),y),((i+1)/len(r),y),(.5,z)])
def report(name):
    used=set(i for f in F for i in f)
    print(name,len(used),'verts',len(F),'triangles')
def hp(x,y,d,w='head'):
    # Portrait grid. A forward carriage, with the kerchief cocked left.
    return add((.628*x-9+13*d/750,.595*y-17,1570-(d-10)*.577),w)
# front, cheek turn, hairline, sides and rear of skull, from crown to mandible
# k from 0 to 14. Extra loops local to the mouth and nose
def head():
    rows=[]
    def row(d,front,side,ext=()):
        assert len(front)==7 and len(side)==8
        coords=dict(enumerate(front+side))
        coords.update(dict(ext))
        r={}
        for s in (-1,1):
            for k,pt in coords.items():
                if s==1 and k in (0,14):continue
                x,y=pt[:2]
                v=pt[2] if len(pt)>2 else d
                # Asymmetric scarf, higher curled fringe on her left
                f=smooth((500-v)/240)*smooth((v-15)/120)*smooth((k-2)/6)*smooth((14-k)/4)
                if s<0:
                    x+=66*f;y+=15*f;v+=31*f
                else:x+=12*f;v-=25*f
                # taper under the mandible, fuller temples and a plump asymmetric kerchief
                v-=smooth((v-583)/195)*(58*exp(-((k-5.65)/2.64)**2)+7*exp(-((k-2.2)/1.7)**2))
                if 5<=k<=8 and d<445 and s>0:
                    # Soft turn of the bangs back to the scarf, no projecting points.
                    fullness=exp(-((d-303)/92)**2)*exp(-((k-6.5)/1.8)**2)
                    x+=21*fullness
                    y-=19*fullness
                if d>=686:
                    x+=8*exp(-((k-3)/2)**2)
                    y+=smooth((d-686)/66)*45*exp(-((k-5)/3.6)**2)
                if 480<d<581 and k<=1:y+=smooth((k-1.85)/-1.73)*9
                if d>=641 and 10<=k<=12:
                    x-=smooth((d-641)/69)*34
                if d<400:
                    bulge=smooth((400-d)/150)*smooth((k-4)/5)
                    x+=bulge*(39 if s<0 else 16)
                    v-=26*bulge*smooth((d-15)/96)
                    y+=bulge*24
                # Carve in below the lobe. The jaw turns toward the neck
                # independently of the short rolled hair at the nape.
                if d>=614 and 6<=k<=9:
                    x=[[199,202,204,259],[184,171,174,241],[151,136,134,182],
                       [118,116,109,148],[90,97,102,120]][[614,641,686,725,752].index(d)][k-6]
                if 581<d<752 and k==5:
                    x+=6*exp(-((d-640)/50)**2)
                if d>641:
                    v+=smooth((d-641)/110)*(7*exp(-((k-1.9)/1.46)**2)-5*exp(-((k-4.6)/2.2)**2))
                    if d==752 and k<5:y-=7*exp(-((k-2)/1.8)**2)
                if d<280:
                    v-=smooth((k-4)/3)*smooth((11-k)/2)*(14*exp(-((d-179)/68)**2))
                    x+=smooth((k-3)/3)*smooth((12-k)/3)*8*exp(-((d-210)/89)**2)
                if k==0 or k==14:x=0
                r[k*s]=hp(s*x,y,v)
        # Short lengths of the temple loops follow the wave in the hair.
        # The ridges return into the cheek in front of each helix.
        if 392<=d<=581:
            for s in (-1,1):
                p,q,t=[np.array(V[r[s*i]]) for i in (5,6,7)]
                j=[392,444,480,505,533,559,581].index(d)
                start=[5.57,5.70,5.84,5.99,6.02,5.94,5.88][j]
                end=[6.74,6.72,6.74,6.79,6.81,6.77,6.72][j]
                swell=[.88,1.,1.,.91,.78,.57,.22][j]
                for i in range(4):
                    k=(6+i*.25)*s
                    u=start+(end-start)*i/3
                    b=q+(u-6)*(t-q if u>=6 else q-p)
                    b+=np.array((s,-.27,.06))*[1,10,6,10][i]*swell
                    if i==0:V[r[k]]=tuple(b)
                    else:r[k]=add(b)
        r[14]=r[-14]
        if d in (51,111,725):
            r={k:v for k,v in r.items() if k%2==0}
        rows.append((d,r))
    row(51,[(0,-175),(29,-175),(60,-174),(92,-170),(127,-156),(153,-139),(177,-117)],
        [(188,-89),(194,-48),(189,15),(162,71),(138,112),(100,148),(60,164),(0,171)])
    row(111,[(0,-269),(45,-275),(88,-274),(134,-269),(180,-253),(209,-230),(237,-206)],
        [(260,-152),(281,-91),(283,-2),(271,79),(224,149),(164,202),(85,230),(0,244)])
    row(175,[(0,-322),(42,-333),(89,-335),(136,-322),(183,-303),(217,-278),(245,-250)],
        [(275,-198),(297,-136),(311,-52),(309,53),(281,149),(210,225),(111,271),(0,291)])
    row(253,[(0,-346),(42,-348),(88,-342),(138,-330),(183,-309),(214,-289),(249,-272)],
        [(288,-232),(322,-154),(339,-52),(343,76),(320,183),(241,271),(131,321),(0,340)])
    row(334,[(0,-343),(45,-343),(87,-336),(137,-327),(177,-308),(206,-281),(231,-242)],
        [(265,-203),(316,-133),(349,-30),(361,94),(344,209),(247,301),(137,349),(0,366)])
    row(392,[(0,-341),(44,-327),(90,-324),(137,-314),(174,-287),(202,-252),(221,-209)],
        [(247,-151),(299,-105),(331,-8),(356,104),(336,223),(234,295),(119,336),(0,354)])
    row(444,[(0,-341),(42,-326),(92,-330),(135,-319),(170,-289),(202,-247),(222,-195)],
        [(233,-117),(252,-33),(286,58),(334,150),(290,240),(197,280),(101,319),(0,330)])
    row(480,[(0,-355),(42,-335),(87,-336),(135,-328),(177,-298),(205,-254),(226,-193)],
        [(233,-106),(246,-22),(270,69),(302,148),(261,232),(176,262),(92,291),(0,296)])
    row(505,[(0,-412,503),(45,-390,509),(85,-343),(135,-339),(177,-315),(210,-256),(228,-187)],
        [(234,-106),(246,-21),(272,72),(302,149),(259,229),(178,262),(96,288),(0,290)],[(.53,(24,-407,504)),(1.44,(63,-357,515))])
    row(533,[(0,-430,531),(46,-400),(88,-346),(136,-340),(177,-314),(207,-252),(227,-186)],
        [(236,-109),(244,-16),(270,77),(297,155),(263,219),(176,252),(91,264),(0,267)],[(.55,(25,-422)),(1.44,(64,-377,536))])
    row(559,[(0,-404,566),(45,-386),(86,-351),(131,-337),(173,-302),(203,-240),(223,-183)],
        [(235,-100),(249,-12),(271,76),(293,153),(260,211),(179,246),(92,253),(0,254)],[(.5,(23,-401,563)),(1.45,(62,-363,557))])
    row(581,[(0,-381),(45,-372),(86,-354),(125,-333),(164,-302),(197,-236),(215,-172)],
        [(226,-102),(241,-20),(261,79),(290,153),(252,201),(173,239),(96,247),(0,249)])
    row(614,[(0,-390,606),(44,-380,605),(83,-354,600),(125,-330,601),(163,-287),(189,-237),(209,-170)],
        [(213,-100),(233,-17),(267,81),(293,144),(242,206),(169,232),(92,244),(0,244)])
    row(641,[(0,-371),(45,-365),(85,-346),(125,-317),(158,-279),(185,-223),(199,-158)],
        [(201,-97),(225,-24),(278,58),(279,133),(222,193),(150,214),(81,228),(0,224)])
    row(686,[(0,-371),(46,-364),(83,-343),(116,-308),(140,-269),(153,-207),(161,-152)],
        [(177,-99),(216,-17),(242,60),(231,125),(205,168),(132,202),(66,209),(0,197)])
    row(725,[(0,-359),(35,-354),(62,-333),(87,-294),(104,-254),(107,-198),(118,-145)],
        [(140,-86),(173,-17),(198,46),(179,110),(149,139),(108,150),(58,160),(0,150)])
    row(752,[(0,-323),(31,-316),(52,-295),(60,-262),(66,-217),(80,-166),(89,-116)],
        [(99,-66),(110,-17),(119,32),(115,76),(99,97),(78,108),(38,118),(0,120)])
    # chart follows anatomical landmarks (cheek, ear, occiput)
    widths=[0,23,46,70,94,118,147,174,196,220,241,263,284,306,328]
    def chart(d,r):
        return [(r[k],(.5+np.sign(k)*np.interp(abs(k),range(15),widths)/656,(d-10)/793)) for k in sorted(r)]
    holes=[]
    def hole(a,b,i,j):
        holes.append((a,b,i,j))
        return ([rows[a][1][k] for k in range(i,j)]+[rows[t][1][j] for t in range(a,b)]+
                [rows[b][1][k] for k in range(j,i,-1)]+[rows[t][1][i] for t in range(b,a,-1)])
    ears=[hole(6,12,-9,-7),hole(6,12,7,9)]
    # wrapping the occipital seam
    def at(d,k):return rows[d][1][k if k<=14 else k-28]
    knots=[at(10,k) for k in range(12,16)]+[at(i,16) for i in range(10,14)]+[at(14,k) for k in range(16,12,-1)]+[at(i,12) for i in range(14,10,-1)]
    holes.extend([(10,14,12,14),(10,14,-14,-12)])
    napes=[hole(12,14,-11,-9),hole(12,14,9,11)]
    # crown
    apex=hp(-17,-17,10)
    q=chart(*rows[0])
    for a,b in zip(q,q[1:]):
        face('head',[a[0],b[0],apex],[a[1],b[1],((a[1][0]+b[1][0])*.5,0)])
    for t in range(len(rows)-1):
        r=rows[t][1]
        omit=[i for i,k in enumerate(sorted(r)) if any(a<=t<b and u<=k<v for a,b,u,v in holes)]
        join('head',chart(*rows[t]),chart(*rows[t+1]),omit)
    for s,h in zip((-1,1),ears):
        ear(s,h)
    locks(napes)
    knot(knots)
    report('head')
    return [rows[-1][1][i] for i in range(-14,14)]
def ear(s,base):
    # broad helix tips out and forward from behind the cheek
    if s<0:base=[base[(2-i)%16] for i in range(16)]
    ang=[radians(a) for a in (-42,0,42,59,75,91,107,123,139,180,221,237,253,269,285,301)]
    name='ear'+str(s)
    def radial(scale):return [(.5-.5*scale*sin(a),.5-.5*scale*cos(a)) for a in ang]
    def rim(rx,ry,offset):
        r=[]
        for a in ang:
            u=rx*sin(a)*(1+.13*cos(a))+12*cos(a)
            r.append(hp(s*(278+.61*u+offset*.79),-34+.79*u-offset*.61,535-ry*cos(a)))
        return r
    a=rim(73,84,0);b=rim(57,67,24)
    patch(name,base,a,radial(1),radial(.81))
    patch(name,a,b,radial(.81),radial(.66))
    seal(name,b,radial(.66),hp(266*s,-38,539))
def locks(napes):
    def lock(tag,base,path,end,s=1):
        r=base
        for j,(x,y,d,a,h,b) in enumerate(path):
            dest=[]
            for i in range(8):
                c=(i-1)*pi/4;u=cos(c)*h
                dest.append(hp(s*(x-u*sin(radians(a))),y+b*sin(c),d-u*cos(radians(a))))
            bridge(tag,r,dest,j/(len(path)+1),(j+1)/(len(path)+1))
            r=dest
        tip(tag,r,len(path)/(len(path)+1),1,hp(s*end[0],*end[1:]))
    for i,(s,n) in enumerate(zip((-1,1),napes)):
        if s<0:n=[n[(2-j)%8] for j in range(8)]
        lock('curl'+str(s),n,[(268,108,653,-47,65,76),
                              (261,103,692,-73,54,62),
                              (245+4*s,95,717,-94,34,37)],(240+4*s,97,734+2*s),s)
def knot(r):
    # nape knot and a pair of folded, tapered ends; grow out of the kerchief
    def oval(y,rx,rz):
        return [hp(-rx*sin((i-2)*pi/8),y,637-rz*cos((i-2)*pi/8)) for i in range(16)]
    a=oval(283,105,71);b=oval(345,86,53)
    bridge('tie',r,a,0,.28);bridge('tie',a,b,.28,.64,range(8,12))
    seal('cap',b,circle(16),hp(0,363,635))
    for s,j in [(-1,8),(1,10)]:
        base=[a[j],a[j+1],a[j+2],b[j+2],b[j+1],b[j]]
        tag='tail'+str(s)
        for h,(x,y,d,rx,ry) in enumerate([(63,306,760,54,33),(114,316,847,71,32),(139,343,937 if s>0 else 902,49,26)]):
            r=[hp(s*x+rx*sin((i-1.0)*tau/6),y-ry*cos((i-1.0)*tau/6),d+s*rx*sin((i-1)*tau/6)*.32) for i in range(6)]
            bridge(tag,base,r,h*.27,(h+1)*.27);base=r
        tip(tag,r,.81,1,hp(157*s,368,1070 if s>0 else 1017))
def trunk(h):
    # x radius, centre in depth, depth, z, vertical coordinate
    sections=[(63,-14,64,1120,0),(67,-8,65,1073,.14),(93,-5,79,1056,.20),
              (169,2,98,1042,.30),(194,-3,119,996,.43),(184,-14,133,938,.57),
              (154,-8,120,878,.73),(135,-1,103,829,.825),(144,0,116,818,.86),(151,0,124,766,1)]
    rows=[]
    for j,(rx,y,ry,z,v) in enumerate(sections):
        r=[]
        for i in range(16):
            a=(i-8)*pi/8
            c=cos(a);s=sin(a)
            x=rx*s
            yy=y-ry*c
            zz=z
            if j in (3,4,5,6,7):
                x*=1+.013*sin(5*a+j*.7)
                if c>0:yy-=sin(a*4)**2*[0,3,5,6,8,10,6,4][j]
                if j==3:zz+=15*s**2
                if j==5:zz+=11*s**2
                if j in (4,5,6) and abs(s)>.88:
                    x*=[.86,.82,.915][j-4]
                    if j==6:zz+=12
                if j==6:zz+=18*s**2
            if j==0:zz+=21*max(c,0)**2;yy-=8*max(c,0)
            if j<4:zz-=max(c,0)**2*[0,3,12,34][j]
            if j>=7:zz+=5*sin(a*2+.7*j)
            w=blend('neck','head',.23) if j==0 else blend('chest','neck',.69 if j==1 else .27) if j<=2 else blend('spine','chest',smooth((zz-760)/146))
            if abs(x)>101 and 3<=j<=6:
                t=smooth((abs(x)-99)/98)*[.51,.78,.59,.2][j-3]
                w=blend('chest','arm'+('R' if x>0 else 'L'),t)
            r.append(add((x,yy,zz),w))
        if j==0:
            # Return the jaw up into the throat, behind the chin.
            q=[]
            for i in range(16):
                a=(i-8)*pi/8
                c=cos(a)
                q.append(add(((68+11*max(0,c))*sin(a),-17-65*c-74*max(c,0)**2,1138+14*c+7*sin(a)**2),
                             blend('neck','head',.75)))
            bridge('jaw',h,q,0,.61)
            bridge('jaw',q,r,.61,1)
        else:bridge('shirt',rows[-1],r,sections[j-1][4],v,[3,4,11,12] if 4<=j<=6 else [])
        rows.append(r)
    report('shirt')
    for s,i in [(-1,4),(1,12)]:
        q=[rows[3][i+s*b] for b in (-1,0,1)]+[rows[j][i+s] for j in (4,5,6)]+[rows[6][i],rows[6][i-s]]+[rows[j][i-s] for j in (5,4)]
        arm(s,q)
    report('arms')
    skirt(rows[-1])
def arm(s,base):
    name='R' if s>0 else 'L'
    t='arm'+name
    # centre follows upper arm, bulge and roll, olecranon, brachioradialis, wrist
    # tube axis is (.60,0,-.80); upper tangent is (.80,0,.60)
    sections=[
    (195,994,0,76,84,.075),(221,965,4,77,78,.16),(238,934,1,83,87,.216),
    (247,912,1,78,83,.26),(263,902,2,62,65,.306),
    (266,884,0,77,78,.34),(285,864,-1,77,76,.396),(294,854,-1,56,56,.43),
    (306,834,-1,47,44,.476),(333,800,-1,52,53,.56),(363,765,-4,48,47,.642),
    (398,716,-11,34,34,.744),(425,678,-16,29,32,.822)]
    start=0
    for j,(x,z,y,rx,ry,v) in enumerate(sections):
        w=blend(t,'fore'+name,smooth((j-5.75)/4.9)) if j<11 else blend('fore'+name,'hand'+name,.14 if j==11 else .54)
        if not j:continue
        loop=[]
        for i in range(10):
            a=(i-1)*tau/10
            u=rx*cos(a);b=ry*sin(a)
            shift=sin(3*a+.8*j)*[4,8,8,7,6,4,3,4,3,3,2,1,0][j]
            xx=x+.8*u+.6*shift
            zz=z+.6*u-.8*shift
            if j<3:xx+=cos(a)*5;zz-=5*max(-cos(a),0)
            if j==1:zz+=26*max(cos(a),0)**1.4;xx-=9*max(cos(a),0)
            if j<=4:
                under=max(0,-cos(a))
                xx+=under*[0,32,31,25,10][j];zz+=under*[0,5,-5,-4,0][j]
                w=blend('chest',t,[0,.73,.91,.948,.978][j]-under*[0,.29,.216,.158,.119][j])
            if j==5:w=blend('chest',t,.989-.058*max(0,-cos(a)))
            if s>0 and j>=8:
                shift=[.32,.76,1,.64,.14][j-8]
                b+=13*shift;zz-=12*shift
                xx-=26*shift
            loop.append(add((xx*s,y+b,zz),w))
        if j==1:
            # Another shoulder loop rounds the cap and gives the gathers room
            # to open out over the deltoid. Continue the original skin gradient.
            ring=[]
            for i,(a,b) in enumerate(zip(base,loop)):
                th=tau*(i-1)/10
                c=cos(th);h=sin(th)
                q=np.array(V[a])*.47+np.array(V[b])*.53
                q+=np.array((s*5*c,15*h,13*max(0,c)+4*c))
                weight=.47*W[a].get(t,0)+.53*W[b][t]-.036*max(-c,0)
                ring.append(add(q,blend('chest',t,weight)))
            bridge(t,base,ring,start,.084)
            base=ring;start=.084
        bridge(t,base,loop,start,v)
        base=loop;start=v
    first=len(V)
    hand(s,base)
    if s<0:
        # Keep a little pronation in the gesturing hand so its open palm
        # will read against the sky as well as in the conversation pose.
        from mathutils import Quaternion,Vector
        axis=Vector((-.60,-.075,-.80)).normalized()
        pivot=Vector((-424.7,-15.8,678.5))
        for i in range(first-20,len(V)):
            f=1 if i>=first else .74 if i>=first-10 else .32
            rot=Quaternion(axis,radians(61*f))@Quaternion((0,1,0),radians(17*f))
            V[i]=tuple(pivot+rot@(Vector(V[i])-pivot))
def hand(s,q):
    n='R' if s>0 else 'L'
    tag='hand'+n
    def pt(x,y,z):
        return add((s*x,y,z),tag)
    # palm proud of wrist, rolls slightly forward, thumb edge turned toward centre
    def palm(x,y,z,width,thick,bend):
        p=[]
        for j in range(10):
            a=(j-1)*tau/10
            h=cos(a)*thick
            dy=sin(a)*width
            p.append(pt(x+.89*h+.32*dy,y+dy-.27*h,z+bend*h-.04*dy))
        return p
    a=palm(437,-23,654,46,32,.46)
    b=palm(450,-25,621,55,33,.32)
    bridge(tag,q,a,0,.29)
    bridge(tag,a,b,.29,.66,[7,8])
    # broad, rounded opposable thumb
    r=[a[7],a[8],a[9],b[9],b[8],b[7]]
    for j,(x,y,z,w) in enumerate([(410,-91,622,20),(402,-105,599,18),(397,-111,579,15)]):
        l=[pt(x-w*cos((i+.5)*tau/6),y-w*.74*sin((i+.5)*tau/6)+w*.27*cos((i+.5)*tau/6),z+w*.66*sin((i+.5)*tau/6)+w*.32*cos((i+.5)*tau/6)) for i in range(6)]
        bridge('thumb'+n,r,l,j*.27,(j+1)*.27);r=l
    tip('thumb'+n,r,.81,1,pt(395,-112,567))
    # fluted knuckle row leads into four relaxed fingers
    def node(j,k):
        dx=(1 if k else -1)*(15 if j in (0,4) else 21)
        y=(j-2)*24
        return pt(455+.29*y+dx,-25+y-dx*.21,599+dx*.18+2*(j-1.6)**2)
    out=[node(j,1) for j in range(5)];ins=[node(j,0) for j in range(5)]
    c=out[1:]+ins[::-1]+[out[0]]
    bridge(tag,b,c,.66,1)
    for j in range(4):
        r=[out[j],out[j+1],ins[j+1],ins[j]]
        length=[72,80,73,57][j]; y=(j-1.5)*24
        for k in range(2):
            x=455+.29*y+[1,-7][k]
            l=[pt(x+u*(15-k*3),-25+y*(1.13+.19*k)+v*(10-k)-2.7*u,599+2*(j-1.1)**2-length*(.42+.42*k)-u*(4+3*k)) for u,v in [(1,-1),(1,1),(-1,1),(-1,-1)]]
            bridge('digit'+n+str(j),r,l,k*.406,(k+1)*.406)
            r=l
        tip('digit'+n+str(j),r,.812,1,pt(437+.29*y,-25+y*1.36,599+2*(j-1.1)**2-length))
def skirt(base):
    parts=[(744,143,119,.05),(681,180,150,.18),(593,202,172,.36),(475,226,193,.576),(371,268,211,.77),(259,305,237,.962),(264,285,217,1)]
    v=0
    for j,(z,w,d,end) in enumerate(parts):
        r=[]
        for i in range(28):
            a=(i-14)*pi/14
            c=cos(a);u=sin(a)
            p=sin(a*10+.9+.09*j)+.39*sin(7*a-1.4)+.19*sin(5*a+j*.31)
            b=a+.032*sin(4*a+j*.4)+.014
            amt=[3,7,8,11,16,22,21][j]*p
            x=(w+amt)*sin(b)-[0,1,2,0,1,5,5][j]
            y=14-(d+amt)*cos(b)-max(c,0)*10
            zz=z+(j+.1)*1.7*(sin(3*a-.65)+.45*p)+sin(a+.7)*6
            if j==0:zz-=7*sin(a*3)
            rwt=smooth((x+123)/246)
            k=smooth((zz-280)/195)
            if zz>609:
                wg=blend('hips','spine',smooth((zz-667)/137))
            else:
                wg={('leg'+n):k*t for n,t in zip('LR',[1-rwt,rwt])}
                if k<1:wg.update({('shin'+n):(1-k)*t for n,t in zip('LR',[1-rwt,rwt])})
                else:
                    t=smooth((zz-488)/129)
                    wg={k:v*(1-t) for k,v in wg.items()}
                    wg['hips']=t
            r.append(add((x,y,zz),wg))
        bridge('apron',base,r,v,end)
        base=r;v=end
    # Returned hem. The underside narrows around the two stocking legs.
    mid=[add((0,y,335),{'shinL':.5,'shinR':.5}) for y in [-95,-8,87]]
    for s in (-1,1):
        # front to back around outside
        loop=[r[(14+s*j)%28] for j in range(15)]+mid[::-1]
        boot(s,loop)
    report('boots')
def boot(s,loop):
    n='R' if s==1 else 'L'
    parts=[(318,62,62,-4,0),(248,67,64,-1,.138),(235,85,79,-3,.19),
           (174,81,79,-6,.36),(163,66,71,-9,.40),(139,70,98,-33,.49),
           (112,83,144,-70,.64),(82,90,156,-71,.75),(36,93,157,-72,.88),(0,91,155,-72,1)]
    v=0
    for j,(z,rx,ry,off,end) in enumerate(parts):
        r=[]
        for i in range(10):
            a=i*tau/10
            cx=cos(a);sx=sin(a)
            def flatten(x):return copysign(abs(x)**.8,x)
            xx=rx*(sx if j<6 else flatten(sx)*(1+.105*cx))
            yy=off-ry*(cx if j<6 else flatten(cx))
            zz=z
            if 2<=j<=4:zz+=7*cos(a*2+.5*s)
            if j==5:zz+=8*cx
            if j==6:zz+=11*cx
            x=(99+xx-yy*.13+max(0,j-4)*1.2)*s
            w=blend('shin'+n,'foot'+n,smooth((171-zz)/85))
            r.append(add((x,yy,zz),w))
        if j==0:join('under'+n,line(loop,0,np.interp(range(19),[0,2,5,7,9,12,14,16,18],[0,.14,.275,.375,.46,.565,.665,.8,1])),line(r,1))
        else:bridge('boot'+n,loop,r,v,end)
        loop=r;v=end
    seal('sole'+n,r,circle(10),add((105*s,-56,0),'foot'+n))
def spade():
    # root coordinates match old crossbar, socket and offset cutting wing
    def pt(x,y,z):
        # Match the original root component's blade depth and grip extremes.
        wing=min(0,y+39)*.3478
        return add((353.61445+x*.929143,-106+y+wing,z*.996377-1.407),'root')
    rows=[]
    for j,(z,rx,ry,off) in enumerate([(-20,44,11,-21),(11,46,12,-19),(271,56,13,-16),(284,25,18,-14),(436,19,18,-10),(814,17,17,-4),(1085,20,19,0)]):
        r=[]
        for i in range(8):
            a=i*pi/4
            x=sin(a)*rx;y=off-cos(a)*ry
            if j<3:
                x=rx*[0,.62,.62,1,1,0,-.92,-1][i]
                y=off+[-ry,-ry,-65,-65,ry,ry,ry,-ry][i]
            elif j==3:
                x=rx*[0,.6,.95,1,.63,0,-1,-.91][i]
                y=off+ry*[-1,-.94,-.53,.14,.9,1,.65,-.56][i]
            r.append(pt(x,y,z))
        rows.append(r)
        if j:bridge('iron',rows[-2],r,[1,.96,.61,.56,.41,.196][j-1],[.96,.61,.56,.41,.196,0][j-1])
        else:seal('edge',r,circle(8),pt(35,-21,-20))
    r=rows[-1]
    # continuous T fork
    a,b,c=pt(0,-22,1105),pt(0,0,1125),pt(0,22,1105)
    for s in (-1,1):
        q=[r[(s*i)%8] for i in (0,1,2,3,4)]+[c,b,a]
        for j,x in enumerate([35,75]):
            l=[pt(s*x,-(19+2*j)*cos(i*pi/4),1104-(21+2*j)*sin(i*pi/4)) for i in range(8)]
            bridge('grip'+str(s),q,l,j*.395,(j+1)*.395)
            q=l
        tip('grip'+str(s),l,.79,1,pt(83*s,0,1104))
def sculpt():
    trunk(head());spade()
    report('spade')
