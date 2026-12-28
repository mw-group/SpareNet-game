"""Control cages and hand drawn sections in mm. Rings share vertices at branches."""
import math
from math import sin,cos,pi,sqrt
import numpy as np
P=[]; W=[]; F=[]; charts={}
def point(x,y,z,w):
    P.append((x,y,z))
    W.append({k:v for k,v in w.items() if v>1e-5})
    return len(P)-1
def smooth(a,b,t):
    s=np.clip((t-a)/(b-a),0,1)
    return s*s*(3-2*s)
def weights(t,*knots):
    for (a,k),(b,l) in zip(knots,knots[1:]):
        if a<=t<=b:
            f=smooth(a,b,t)*.5+.5*(t-a)/(b-a)
            return {k:1-f,l:f}
    return {knots[-1 if t>=knots[-1][0] else 0][1]:1}
def trunk(z):
    return weights(z,(670,'hips'),(790,'spine'),(966,'chest'),(1080,'chest'),(1152,'neck'),(1235,'head')) if not 966<=z<=1080 else {'chest':1}
def strip(name,rows,size,heights=None,start=0,omit=None,us=None):
    n=max(map(len,rows))
    if us is None:us=np.arange(n+1)/n
    if heights is None:
        heights=[0]
        for a,b in zip(rows,rows[1:]):
            d=np.subtract(np.array(P)[a],np.array(P)[b])
            heights.append(heights[-1]+max(np.linalg.norm(d,axis=1).mean(),10))
    dy=np.array(heights)/heights[-1]
    charts[name]=size
    for j in range(len(rows)-1):
        for i in range(n):
            t=i+start
            if omit and omit(t%n,j): continue
            cell=[]; uv=[]
            for u,v in ((i,j),(i+1,j),(i+1,j+1),(i,j+1)):
                r=rows[v]; p=r[(u+start)%len(r)]
                if p in cell:
                    uv[cell.index(p)][0]=(uv[cell.index(p)][0]+us[u])*.5
                    uv[cell.index(p)][2]=u+start+.5
                    continue
                cell.append(p)
                uv.append([us[u],dy[v],u+start,v])
            F.append((cell,uv,name))
def cap(name,r,size):
    charts[name]=size
    xy=np.array(P)[r,:2]
    uv=(xy-xy.min(0))/(xy.max(0)-xy.min(0))
    F.append((r,[[u,v,u,v] for u,v in uv],name))
def side(s):return 'L' if s<0 else 'R'
def roll(r,k):return r[k:]+r[:k]
def sign(t):return -1 if t<0 else 1
H=1705.514602
hz=lambda v:H-(v-20)*1.78
ahead={'head':1}
# Back of skull, cheeks, nose, upper lip and the turning planes of the beard.
# v along face, temple, nape; widths; front centre and cheek profile; ear and occiput.
shapes=[
(327,297,283, 56,[-69,-68,-67,-63,-55,-47,-26],-4, 42),
(325,290,278, 74,[-99,-99,-98,-95,-88,-75,-49],-8, 68),
(312,280,264, 83,[-118,-117,-115,-111,-103,-88,-62],-7, 83),
(289,269,253, 87,[-123,-122,-120,-115,-103,-87,-61],-6, 92),
(273,259,244, 87,[-119,-119,-118,-115,-102,-88,-62],-7, 97),
(255,247,236, 88,[-125,-125,-123,-117,-105,-91,-62],-8,100),
(247,238,228, 89,[-127,-125,-118,-111,-104,-91,-61],-8,103),
(235,226,218, 90,[-141,-139,-127,-112,-106,-93,-62],-8,105),
(224,213,205, 91,[-138,-135,-120,-109,-103,-90,-59],-7,107),
(208,198,199, 93,[-119,-114,-112,-114,-104,-86,-56],-5,109),
(187,180,190, 99,[-112,-110,-109,-109,-101,-91,-63],-5,110),
(166,164,182,105,[-114,-113,-111,-108,-103,-94,-75],-5,109),
(146,148,176,108,[-116,-115,-114,-111,-106,-100,-80],-4,108),
(124,138,170,107,[-117,-116,-115,-113,-108,-98,-75],-3,106),
(114,133,164,102,[-105,-105,-104,-102,-97,-86,-62],-2,102)]
# main trunk from neck to bifurcation. Front and rear contours change across the seams.
def tring(z,w,fy,by,fold=0,bib=0):
    ring=[]
    for i in range(16):
        a=i*pi/8; u=min(i,16-i); g=abs(cos(a)); sn=sin(a)
        x=w*sn
        y=(-fy if u<4 else by)*(g**(.79 if u<4 else .92))
        h=z
        if fold:
            f=sin(5*a+fold*1.3)+.45*sin(3*a+fold)
            y-=cos(a)*f*abs(fold); x+=sn*abs(fold)*f
            h+=abs(fold)*.9*(sin(3*a+fold*.72)+.6*cos(5*a+.3))
        if bib and u<=2:
            y=-fy+[0,5,18][u]
            x=sign(sn)*[0,w*.43,bib][u]
        if z==1116:h+=5-6*abs(sn)
        if u<=2 and z in (755,738,690,637):
            y-={755:6,738:33,690:20,637:10}[z]*(1 if u!=2 else .83)
        if z==964:h+=21*abs(sn)**3;x-=sign(sn)*14*abs(sn)**4
        if z==1140:h-=19*max(0,cos(a))
        if z==1151:h-=14*max(0,cos(a))
        if z==579:h+=28*abs(sn)**2
        ring.append(point(x,y,h,trunk(h)))
    return ring
tr=[tring(*p) for p in [
(1178,63,68,61),(1151,71,73,67),(1140,91,96,86),
(1116,169,104,99),(1044,177,133,113),(964,159,144,107,0,121),
(891,161,144,110,5,124),(812,173,156,120,-6,135),(780,161,153,111,0,136),
(755,164,160,118,0,143),(738,165,165,119,0,147),(690,177,161,119,1,150),
(637,184,156,126,0,153),(579,188,146,120,0,155)]]
def tshole(i,j):
    if 3<=j<5 and 2<=i%8<6:return True
    if j==9 and i==1:return True
    return False
strip("shirt",tr,(572,313),start=8,omit=tshole)
# continuous throat to jaw. Reduce count along the throat by zippering loops.
def ziprings(name,a,b,size):
    charts[name]=size
    i=j=0;m,n=len(a),len(b)
    while i<m and j<n:
        t,u=(i+1)/m,(j+1)/n
        ids=[a[i]]; uv=[[i/m,0,i/m,0]]
        if t<=u:
            i+=1;ids.append(a[i%m]);uv.append([i/m,0,i/m,0])
        if t>=u:
            ids.append(b[(j+1)%n]);uv.append([u,1,u,1])
        ids.append(b[j]);uv.append([j/n,1,j/n,1])
        if t>=u:j+=1
        F.append((ids,uv,name))
head=[]
for j,(v,sv,bv,r,depth,mid,rear) in enumerate(shapes):
    row=[]
    for k in range(24):
        i=min(k,24-k)
        xdir=1 if k<=12 else -1
        if i<=7:
            frac=[0,.118,.239,.405,.602,.784,.93,1][i]
            x=r*frac
            y=(depth+[mid])[i]
            # bring side arc around the ear, enlarge jaw underneath
            if i==6:y+=13
            ht=v+(sv-v)*[0,0,0,.03,.1,.23,.51,1][i]
            if j==0:ht=v+(sv-v)*frac**2
            if j in (4,5,6):ht-= [0,0,1,4,7,7,3,0][i]*(1 if j==4 else .76)
            if j==6 and i<3:ht-=1
            if j==3 and i==0:y-=1
            if j==6 and i<3:ht+=[3,2,1][i]
            if j==7 and i<3:ht+=1
            if j>=11:
                # A loose S lock flowing over his right brow
                t=(k+12)%24-12
                sweep={11:[1,2,3,2,0,0,0,0,0,0,0,0,0,0,0],
                     12:[6,6,4,6,10,8,-1,-7,4,1,-4,-6,-5,-3,0],
                     13:[2,3,4,5,10,14,10,1,-1,2,-1,0,0,0,0],
                     14:[0]*15}[j][t+7]
                ht+=sweep
                if j in (12,13):
                    y-=(1 if j==13 else .7)*[0,5,12,19,22,25,23,16,17,10,2,3,6,8,0][t+7]
                    if i<6:x+=xdir*(j-12)*5
            if j in (7,8) and i<3:x*=(1.05 if j==7 else .95)
        else:
            a=(i-7)*pi/10
            x=r*cos(a);y=mid+(rear-mid)*sin(a)
            ht=sv+(bv-sv)*sin(a)
            if j>=1:
                bulge=sin(5*a+1.3*j)*sin(pi*(j-1)/14)*4
                x+=bulge*cos(a);y+=bulge*sin(a)
        row.append(point(xdir*x*1.96,y*1.8,hz(ht),{'head':1} if j>0 else {'neck':.24,'head':.76}))
    head.append(row)
ziprings('jaw',roll(tr[0],8),roll(head[0],12),(387,54))
def earcut(i,j):return (6<=i<8 or 16<=i<18) and 3<=j<8
widths=np.array([23,23,23,23,23,26,23,22,20,17,14,14]+[14,14,17,20,22,23,26,23,23,23,23,23])
strip('face',head,(826,334),[0,24,50,77,101,124,140,157,175,199,227,253,281,310,331],start=12,omit=earcut,us=np.r_[0,np.cumsum(widths)]/sum(widths))
for s in [1,-1]:
    # Ear rim slants from forward facing tragus to recessed back
    border=[head[j][6*s] for j in range(3,9)]+[head[8][7*s]]+[head[j][8*s] for j in range(8,2,-1)]+[head[3][7*s]]
    rows=[border]
    for q in range(2):
        ring=[]
        for i in range(14):
            a=(i-2.5)*pi/7; sn=sin(a); c=cos(a)
            x=186+q*27-(17+q*6)*c+sn*7
            y=-25+(41-q*14)*(-c)+q*5+sn*3
            z=hz(244)+(57-q*6)*sn
            ring.append(point(s*x,y,z,ahead))
        rows.append(ring)
    rows.append([point(237*s,-8,hz(242),ahead)])
    strip('ear'+side(s),rows,(205,86),[0,35,62,100])
# hat from underside of brim to crown. warped perimeter, turned rolled lip and recessed ribbon.
hat=[head[-1]]
for j,(r,h) in enumerate([(181,5),(185,12),(183,18),(171,21),(108,24),(104,29),(101,49),(96,53),(87,80),(65,104),(39,121)]):
    row=[]
    for i in range(24):
        a=i*pi/12
        x=sin(a)*r*1.83
        y=-cos(a)*r*1.76-4
        edge=max(0,(r-108)/77)
        z=hz(147)+h*1.73-y*.273-x*.044+edge*(9*sin(3*a+.25)+8*cos(4*a-.3)-13)
        # compression at tip leaves room for moulded top
        z-=max(0,h-67)*.108
        row.append(point(x-12*h/110,y+max(0,h-52)*.29,z,ahead))
    hat.append(row)
hat[-1]=hat[-1][::2]
ziprings('hatcap',hat[-2],hat[-1],(298,40))
strip('centre',[hat[-1],[point(-12,2,H,ahead)]],(189,42))
hat.pop()
strip('hat',hat,(760,262),[0,78,86,93,105,168,175,197,203,227,256],start=12)
# Legs. The two apron panels wrap out over the trouser front.
crotch=[point(0,y,h,{'hips':1}) for y,h in [(56,557),(-3,555),(-68,557)]]
def legweight(z,s):
    k=side(s)
    return weights(z,(90,'foot'+k),(166,'shin'+k),(295,'shin'+k),(452,'leg'+k),(535,'leg'+k),(664,'hips')) if not (166<=z<=295 or 452<=z<=535) else {('shin' if z<400 else 'leg')+k:1}
for s in [1,-1]:
    k=side(s)
    rr=[[tr[-1][i*s] for i in range(9)]+crotch]
    # The triangle fan at the crotch is avoided by turning every other loop into the inseam.
    for j,(z,x0,y0,rx,fy,by) in enumerate([
        (520,94,-4,91,104,103),(441,98,-10,88,99,87),
        (405,101,-13,87,94,82),(391,101,-13,85,90,81),
        (372,101,-12,81,86,78),(347,103,-6,86,86,81),
        (310,102,0,79,74,81),(286,101,3,68,68,69),
        (279,101,3,85,82,84),(261,101,4,89,86,87),(215,101,3,88,85,86),
        (203,101,2,83,79,83),(194,101,2,72,74,76),
        (151,101,0,67,75,75),(124,101,-4,72,107,79),(104,102,-3,78,165,81),
        (80,103,0,82,192,84),(53,103,0,82,196,85),(44,103,0,85,201,89),
        (13,103,0,85,200,89),(0,103,0,80,196,84)]):
        row=[]
        for i in range(12):
            a=(i-1)*pi/6
            sn,c=sin(a),cos(a)
            x=x0+rx*sn;y=y0-c*(fy if c>0 else by);h=z
            if j<=3:
                if i in (0,1,2,3,11):
                    x=[5 if j==0 else 9+j,95,169,184,0,0,0,0,0,0,0,9 if j==0 else 18][i]
                    y=[-147,-158,-141,-78,0,0,0,0,0,0,0,-63][i]+j*6
                    if i==1:h-=6
                    if i==0:h+=3
                    if i==2:x+=j*4
                    if j==3:y+=8
                if i==8:x=30-j*.5
                if i==9:x=12
                if i==10:x=10
            if 4<=j<=7:
                shift=sin(a*3+j*1.9+s*.22)
                x+=sn*shift*4;y-=c*shift*5
                h+=6*sin(a+1.4*j)+3*shift
                if i in (1,2,0):y-=[7,-5,3,1][j-4]
            if 8<=j<=12:
                h+=5*sin(a-.72)+2*sin(3*a+.14)
                x+=sn*2*cos(3*a+j*.78)
            if j>=13:
                if c>0.01:
                    flat=[.94,.91,.75,.58,.52,.5,.5,.53][j-13]
                    y=y0-fy*c**flat
                    x=x0+rx*sign(sn)*abs(sn)**flat
                    if j>=15:
                        y-= 7*abs(sn)**2
                        x+=10*c
                    if j==14:h-=3*c
                else:
                    y=y0+by*abs(c)**.79
                    x=x0+rx*sn*.93
                if j>=16:
                    if j in [16,17,18]:h+=4*cos(2*a)+2*cos(a)
                    elif j>18:h+=6*max(0,cos(2*a+pi))**2+max(0,c-.75)*23
            row.append(point(x*s,y,h,legweight(z,s)))
        rr.append(row)
    strip('leg'+k,rr,(246,369),[0,43,86,110,121,136,154,174,189,200,213,239,250,258,284,304,339,361,379,388,405,414],start=10)
    cap('sole'+k,rr[-1],(90,146))
# arms, cuffs, turning forearm and palm 
for s in [1,-1]:
    k=side(s)
    join=[tr[4][2*s]]+[tr[3][i*s] for i in range(2,7)]+[tr[4][6*s]]+[tr[5][i*s] for i in range(6,1,-1)]
    for i,p in enumerate(join):
        W[p]={'chest':.88,'arm'+k:.12}
    rows=[join]
    for j,(cx,cy,cz,rad,deep,angle,t) in enumerate([
       (204,0,1049,98,104,41,.08),(241,1,1005,92,94,39,.26),
       (274,1,966,83,87,37,.46),(284,0,945,90,89,43,.57),
       (308,0,912,71,71,41,.80),(313,0,900,87,87,38,.87),
       (329,-1,883,91,89,38,1),(362,-4,840,85,83,37,1.26),
       (368,-5,831,63,64,36,1.32),(399,-10,787,56,56,35,1.59),
       (445,-17,721,41,46,32,2),(464,-19,688,47,57,25,2.24),
       (478,-20,651,43,62,10,2.50)]):
        row=[]; ang=math.radians(angle)
        for i in range(12):
            a=i*pi/6
            sn,c=sin(a),cos(a)
            x,y,h=cx,cy,cz
            bump=0; cross=0
            if j in (1,2,3,4):
                bump=5*cos(a*3+1.8*j)
                cross=6*sin(a*2+j+.5)
            if 5<=j<=8:cross=3.5*sin(a*2+.38)
            dist=(rad+bump)*sn
            y-=(deep+bump)*c
            if j==0:
                h-=max(-sn,0)*6
                dist+=max(sn,0)*(-9)+max(0,-sn)*18
                x+=max(0,-sn)*16; h-=max(0,-sn)*12
            if j==1:dist+=max(0,-sn)*11; x+=max(0,-sn)*6
            if j==12:
                # turn into four knuckle loops
                dist=[1,31,40,41,38,32,0,-29,-35,-37,-36,-30][i]

                y=cy+[-62,-56,-27,4,33,58,62,58,33,4,-27,-56][i]
                h+=max(0,y+5)*.21
            x+=cos(ang)*dist+cross*sin(ang)
            h+=sin(ang)*dist-cross*cos(ang)
            w=weights(t,(-.21,'chest'),(.29,'arm'+k),(.67,'arm'+k),(1.42,'fore'+k),(1.84,'fore'+k),(2.25,'hand'+k)) if not (.29<t<.67 or 1.42<t<1.84) else {('arm' if t<1 else 'fore')+k:1}
            row.append(point(s*x,y,h,w))
        rows.append(row)
    strip('arm'+k,rows,(260,325),[0,45,84,116,131,154,162,176,208,221,253,296,318,343],start=9,omit=lambda i,j:i in (10,11) and j in (11,12))
    hand={'hand'+k:1}
    thumb=[[rows[11][10],rows[11][11],rows[11][0],rows[12][0],rows[13][0],rows[13][11],rows[13][10],rows[12][10]]]
    for j,(x,y,z,r) in enumerate([(415,-80,669,23),(403,-91,637,19)]):
        ring=[]
        for i in range(8):
            a=i*pi/4-.81
            u=cos(a);v=sin(a)
            ring.append(point(s*(x+r*(v*.73-u*.7)),y+r*(-v*.72-u*.66),z+r*(u*.54-v*.2),hand))
        thumb.append(ring)
    thumb.append([point(408*s,-92,621,hand)])
    strip('thumb'+k,thumb,(77,50))
    # Two banks of phalanges sharing inner walls at their root
    palm=rows[-1]
    inside=[palm[0]]+[point(477*s,y,z,hand) for y,z in [(-48,650),(-15,650),(18,655)]]+[palm[6]]
    for m in range(4):
        row=[inside[m],palm[m+1],palm[m+2],inside[m+1],palm[10-m],palm[11-m]]
        digit=[row];y=[-62,-30,3,36][m]
        length=[68,77,69,55][m]
        for j in range(2):
            ring=[]
            for i in range(6):
                a=i*pi/3
                u=sin(a);v=cos(a)
                rr=[14,13][j]-(m==3)*1
                x=[480,469][j]+(1 if j==0 else 3)*m
                ring.append(point((x+u*rr*1.65)*s,y-v*rr-(j>0)*2,652-length*(.49 if j==0 else .86)-u*(5 if j==0 else 10),hand))
            digit.append(ring)
        digit.append([point((457+3*m)*s,y-3,652-length-4,hand)])
        strip('digit'+k+str(m),digit,(64,47))
# The projecting carrot starts in the mouth of the pocket. Splayed fan of leaves
# are modelled in the same shell with a channel down the centre.
root=[[tr[10][1],tr[10][2],tr[9][2],tr[9][1]]]
for x,y,z,r,d in [(98,-185,762,26,18),(105,-184,810,33,23),(109,-183,826,27,21),(112,-182,834,15,12),(115,-182,850,28,16),(119,-182,869,41,17),(122,-182,900,44,13)]:
    ring=[]
    for i in range(8):
        a=(i-.99)*pi/4
        u=sin(a);v=cos(a)
        px=x+r*u
        py=y-d*v
        pz=z-u*r*.22
        if z>=850:
            pz-=abs(u)**2*(z-845)*.5
            px+=.1*(z-845)
            py+=cos(4*a)*5*v
            if z==900:
                pz+=(-12 if i in [0,2,4,6] else 22 if i in [1,5] else 10)
                px+=12*u
                py-=4*v
        ring.append(point(px,py,pz,trunk(z)))
    root.append(ring)
root.append([point(126,-182,927,trunk(923))])
ziprings("stem",root[0],root[1],(101,22))
strip("carrot",root[1:],(162,127))
# Articulation pass. More skin above the inseam follows the thigh than the seat.
# Ease the inside of the flexion arcs for the imported linear skin.
def blend(a,b,t):
    return {k:a.get(k,0)*(1-t)+b.get(k,0)*t for k in set(a)|set(b)}
def ramp(a,b,t):return max(0,min(1,(t-a)/(b-a)))
def shape():
    for p,(X,y,z) in enumerate(P):
        x=abs(X); s=sign(X); k=side(s)
        if z>1140:continue
        if 'arm'+k in W[p] or 'fore'+k in W[p]:
            # shift material out of the armpit, leaving room for the arm to hang at the side
            along=.595*(x-192.5)-.804*(z-1061)
            out=.804*(x-192.5)+.595*(z-1061)
            extent=ramp(33,105,along)*ramp(418,285,along)
            push=extent*ramp(60,-82,out)*27
            x+=push*.82; z+=push*.58
            if along<142:
                t=ramp(172,266,x+max(0,along-82)*.65)
                W[p]={'chest':1-t,'arm'+k:t}
            elif along<318:
                alpha=ramp(134,310,along)
                W[p]={'arm'+k:1-alpha,'fore'+k:alpha}
        elif z<1000 and x<218:
            x-=14*ramp(723,821,z)*ramp(995,902,z)*ramp(113,165,x)
            if y<0 and z>360:
                amt=ramp(376,527,z)*ramp(895,746,z)
                y*=(1-.17*amt)
            if z<791 and z>=181:
                hip=ramp(0,-106,y)
                crease=ramp(0,57,y)
                leg=ramp(709+76*hip,529-83*hip,z)
                spread=7+43*ramp(343,422,z);part=ramp(-spread,spread,X)
                knee=ramp(436+98*crease,312-92*crease,z) * (.74+.26*ramp(42,70,x)) if z>425 else ramp(436+98*crease,312-92*crease,z)
                if z<308:leg=1
                wt=blend(trunk(z),blend({'legL':1},{'legR':1},part),leg)
                if z<541:
                    wt=blend(wt,{'shin'+k:1},knee)
                if z<215:wt={'shin'+k:1}
                W[p]={a:q for a,q in wt.items() if q>1e-6}
                y-=14*crease*ramp(285,348,z)*ramp(452,383,z)
        P[p]=(x*s,y,z)
shape()
for p,(x,y,z) in enumerate(P):
    if (abs(x)-192.5)*.595-(z-1061)*.804 <=142 and 923<z<1137 and abs(x)>115 and y>-148:
        t=ramp(100,335,abs(x)+.25*(1048-z)-.15*y)
        W[p]={"chest":1-t,"arm"+side(x):t}
# Shoulder twist correction. The two sleeves use the same fitted distribution.
def shoulder_fit():
    weights={
        (120, -79, 1117): 0.02613,
        (156, -49, 1115): 0.13039,
        (169, 0, 1115): 0.07506,
        (156, 41, 1115): 0.02957,
        (120, 72, 1117): 0.0,
        (125, -101, 1044): 0.19142,
        (125, 82, 1044): 0.01235,
        (118, -126, 971): 0.29542,
        (137, -67, 981): 0.20847,
        (145, 0, 985): 0.07335,
        (137, 44, 981): 0.05884,
        (204, -104, 1049): 0.52751,
        (238, -90, 1078): 0.60204,
        (262, -52, 1100): 0.60676,
        (271, 0, 1107): 0.54271,
        (262, 52, 1100): 0.44989,
        (238, 90, 1078): 0.1547,
        (204, 104, 1049): 0.13227,
        (182, 90, 1014): 0.07861,
        (168, 52, 990): 0.04241,
        (164, 0, 981): 0.18213,
        (168, -52, 990): 0.31343,
        (182, -90, 1014): 0.50753,
        (250, -92, 1004): 0.87392,
        (278, -76, 1030): 0.80136,
        (302, -47, 1058): 0.81608,
        (313, 1, 1071): 0.74516,
        (300, 47, 1057): 0.63141,
        (277, 78, 1031): 0.4815,
        (250, 96, 1004): 0.37609,
        (223, 87, 982): 0.22327,
        (202, 47, 972): 0.14318,
        (195, 1, 970): 0.34002,
        (200, -47, 971): 0.45474,
        (222, -85, 983): 0.74303,
        (284, -82, 969): 0.90584,
        (308, -76, 994): 0.99047,
        (331, -45, 1016): 0.99027,
        (336, 1, 1017): 0.90986,
        (330, 42, 1005): 0.81472,
        (313, 78, 988): 0.68793,
        (284, 92, 969): 0.56926,
        (255, 74, 954): 0.43296,
        (235, 42, 943): 0.46601,
        (225, 1, 933): 0.35951,
        (235, -45, 932): 0.60611,
        (260, -72, 947): 0.85212,
        (316, -80, 982): 1.0,
        (336, -43, 999): 1.0,
        (348, 0, 1002): 0.9741,
    }
    for i,(x,y,z) in enumerate(P):
        t=weights.get((round(abs(x)),round(y),round(z)))
        if t is not None:
            t=.86*t+.14*W[i].get("arm"+side(x),0)
            W[i]={"chest":1-t,"arm"+side(x):t}
shoulder_fit()
# Turn in the tops of the three carrot leaves, and scallop the cut between them.
for row,stops in zip(root[-3:-1],[
    [(94,871),(118,873),(138,859),(157,857),(138,859),(118,873),(94,871),(77,878)],
    [(101,887),(122,914),(139,875),(164,877),(139,875),(122,914),(101,887),(78,898)]]):
    for p,(x,z) in zip(row,stops):
        P[p]=(x,P[p][1],z)
P[root[-1][0]]=(121,-182,891)
for row in root[-4:]:
    for p in row: W[p]=trunk(871)
# Relax the sleeve contour and turn the palms in slightly. The inside thumb
# and the little finger break the silhouette when viewed straight on.
def finish():
    for p,(x,y,z) in enumerate(P):
        s=sign(x); a=abs(x)
        if 620>z>520 and a>300:
            z+=.21*(600-z)
        if a>322 and z<805:
            # axis passes through wrist and centre of palm
            b=ramp(805,660,z)*math.radians(29)
            c=445+ramp(733,665,z)*28
            a,y=(a-c)*cos(b)+(y+18)*sin(b)+c,-(a-c)*sin(b)+(y+18)*cos(b)-18
            # gentle bend and more rounded phalanges
            a+=ramp(730,656,z)*(6+18*ramp(450,382,a))
            y-=ramp(731,665,z)*ramp(455,397,a)*35
        if z==1121 and y==-96:z+=5
        if 1070<z<1114 and 237<a<284:
            a-=4
            z-=ramp(1060,1108,z)*8
        if 882<z<928 and 220<a<263:
            a+=ramp(927,895,z)*8
            z+=ramp(925,902,z)*6
        P[p]=(s*a,y,z)
finish()
# Ease the back of the ear lobe and the flare at the top of the carrot.
for p,(x,y,z) in enumerate(P):
    if abs(abs(x)-172.32)<.04 and abs(z-1255.44)<.1:P[p]=(x+sign(x)*3,y,z-1)
for p in root[4]:
    x,y,z=P[p]
    P[p]=(112+1.35*(x-112),-169+1.38*(y+169),z+.8)
for p in root[3]:
    x,y,z=P[p]
    P[p]=(x,y,z-3)
for i in [2,3,4]:
    p=root[1][i]
    x,y,z=P[p]
    P[p]=(x+4*(i==3),y,z+(4 if i==3 else 1))
