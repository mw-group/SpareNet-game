"""Pepper. Cage drawn as continuous contours, dimensions in millimetres.
All of the branches (including the tufts) replace patches of the surface."""
import numpy as np
from math import sin,cos,radians,pi,sqrt,exp
from collections import Counter,defaultdict
verts=[]; weights=[]; faces=[]; tags=[]; seams=set(); attrib=defaultdict(dict)
def V(p,w='body'):
    verts.append(np.array(p,float))
    weights.append({w:1.} if isinstance(w,str) else w)
    return len(verts)-1
def P(i):return verts[i]
def face(t,*vs):
    faces.append(vs); tags.append(t)
def cut(vs,close=False):
    for a,b in zip(vs,vs[1:]+(vs[:1] if close else [])):seams.add(tuple(sorted((a,b))))
def roll(r,i):return r[i:]+r[:i]
def strip(t,a,b,skip=(),close=True):
    n=len(a);assert n==len(b),(a,b)
    for i in range(n if close else n-1):
        if i not in skip:face(t,a[i],a[(i+1)%n],b[(i+1)%n],b[i])
def fan(t,r,c):
    for i,v in enumerate(r):face(t,v,r[(i+1)%len(r)],c)
def mirror(row,w):
    return [V((x*s,y,z),w) for s,a in [(1,row),(-1,row[-2:0:-1])] for x,y,z in a]
def blend(a,b,t):return {a:1-t,b:t}
def label(t,i,*val):attrib[t][i]=np.array(val,float)
def lr(s):return 'R' if s==1 else 'L'
def unit(x):return x/np.linalg.norm(x)
def patch(rows,a,b,c,d,s=1):
    return ([rows[a][s*j] for j in range(c,d)]+[row[s*d] for row in rows[a:b]]+
            [rows[b][s*j] for j in range(d,c,-1)]+[row[s*c] for row in rows[b:a:-1]])
def excluded(j,windows):
    return {k for a,b,c,d,n in windows if a<=j<b for m in range(c,d) for k in (m%n,(-m-1)%n)}
# Back and brisket, from the underside to the withers. Broken, swept contour of the fleece.
B=[]
rows=[
[(0,-261,412),(92,-275,414),(148,-247,419),(163,-162,414),(150,-66,407),(112,-11,391),(100,46,379),(128,115,393),(156,176,415),(170,280,419),(152,371,425),(97,399,422),(0,397,421)],
[(0,-314,439),(85,-311,423),(153,-258,450),(184,-158,451),(167,-73,428),(161,-20,410),(145,50,425),(178,112,413),(175,173,445),(197,278,457),(176,379,450),(100,423,447),(0,434,440)],
[(0,-335,510),(104,-308,491),(163,-252,510),(181,-172,496),(194,-93,469),(160,-14,498),(178,41,477),(183,106,481),(199,170,478),(193,250,515),(201,343,497),(127,417,500),(0,446,504)],
[(0,-355,578),(88,-322,572),(181,-265,548),(199,-171,588),(181,-90,557),(186,-16,561),(163,42,559),(185,113,562),(198,198,559),(212,268,566),(177,350,568),(103,424,566),(0,441,558)],
[(0,-357,618),(103,-330,621),(166,-268,626),(184,-186,633),(196,-98,614),(164,-22,622),(179,52,623),(165,130,620),(201,203,640),(184,288,639),(175,363,629),(99,411,631),(0,441,631)],
[(0,-382,657),(87,-355,654),(160,-314,665),(186,-231,673),(170,-135,689),(161,-48,688),(142,29,672),(163,117,697),(169,202,682),(182,272,696),(149,336,701),(94,389,688),(0,412,696)],
[(0,-410,677),(80,-393,681),(130,-360,688),(153,-292,701),(152,-217,714),(130,-139,735),(99,-74,744),(113,63,735),(109,134,747),(116,213,753),(104,283,753),(68,330,747),(0,355,745)]]
for k,row in enumerate(rows):
    r=mirror(row,'body'); B.append(r)
    for j,i in enumerate(r):
        a=min(j,24-j)
        y=P(i)[1]
        if k>=4 and a<=6: weights[i]=blend('body','neck',[[.12,.11,.09,.07,.04,.01,0],[.25,.24,.22,.18,.13,.07,.04],[.39,.38,.36,.33,.28,.20,.13]][k-4][a])
        if k==0:
            if a<=4 or a>=8:
                q='fore' if a<=4 else 'hind'
                if a not in (0,12):weights[i]=blend('body',q+lr(1 if j<=12 else -1),.52)
                else:weights[i]={'body':.72,q+'R':.14,q+'L':.14}
# lower centreline and inner walls of all four haunches
r=B[0]; mid=[r[0],V((0,-164,448)),V((0,-72,421)),V((0,60,377)),V((0,168,430)),V((0,289,454)),r[12]]
for i in [1,2,4,5]:
    q='fore' if i<3 else 'hind';weights[mid[i]]={'body':.72,q+'R':.14,q+'L':.14}
for s in [1,-1]:
    t='flank'+lr(s)
    u=V((s*86,-66,397),blend('body','fore'+lr(s),.38)); v=V((s*92,173,402),blend('body','hind'+lr(s),.35))
    h=V((s*62,54,360))
    strip(t,[mid[2],u,r[4*s]],[mid[3],h,r[6*s]],close=False,skip=[1])
    strip(t,[mid[3],h,r[6*s]],[mid[4],v,r[8*s]],close=False,skip=[1])
    face(t,h,u,r[4*s],r[5*s]);face(t,h,r[5*s],r[6*s]);face(t,h,r[6*s],r[7*s]);face(t,h,r[7*s],r[8*s],v)
    cut(mid)
    for back,root in enumerate([[r[s],r[2*s],r[3*s],r[4*s],u,mid[2],mid[1],mid[0]],
                              [v,r[8*s],r[9*s],r[10*s],r[11*s],mid[6],mid[5],mid[4]]]):
        q=('hind' if back else 'fore'); bone=q+lr(s);low=q+'low'+lr(s)
        # knee, pastern, cuff and bevelled hoof. Deep notch at the toe.
        legs=[(380,256 if back else -165,103,65,76),(324,311 if back else -161,106,53,58),
              (292,326 if back else -169,106,55,60),(242,329 if back else -154,106,41,44),
              (157,316 if back else -157,104,38,39),(105,308 if back else -170,104,57,54),
              (77,308 if back else -172,104,62,65),(65,298 if back else -184,104,55,62),
              (14,280 if back else -200,104,72,79),(0,280 if back else -200,104,69,78)]
        cut(root,True)
        prev=root
        for k,(z,y,x,rx,ry) in enumerate(legs):
            w=blend(bone,low,[0,.24,.54,.91,1,1,1,1,1,1][k])
            if k==0:w=blend('body',bone,.81)
            ring=[]
            for j in range(8):
                a=j*pi/4
                X=sin(a);Y=-cos(a);Z=z
                if k>=7:
                    X=abs(X)**.77*np.sign(X);Y=abs(Y)**.62*np.sign(Y)
                    if j==0:Y=-.93 if k==7 else -.815
                    if k==7:Z-=Y*7+5
                elif k in [5,6]:
                    Z+=(-Y*11+(4 if j%2==0 else -4))*(1 if k==6 else .45)
                elif k in [1,2] and j==(4 if back else 0):Y*=1.15
                i=V((s*(x+rx*X),y+ry*Y,Z),w)
                ring.append(i)
            cut([prev[6],ring[6]])
            strip(bone,prev,ring)
            prev=ring
        cut(prev,True)
        fan('sole',prev,V((s*x,y,0),low))
# lay in some curling locks cut directly from the coat
tuftlist=[(1,3,3,5,(201,-96,485),(195,-18,412)),(2,4,1,3,(170,-286,549),(201,-252,497)),
          (3,5,3,5,(208,-146,611),(226,-70,567)),(1,3,7,9,(208,174,479),(210,210,403)),
          (2,4,9,11,(207,347,535),(192,418,472)),(4,6,8,10,(200,249,672),(220,325,616))]
windows=[(*q[:4],24) for q in tuftlist]+[(4,6,11,12,24)]
for j in range(6):
    strip('body',B[j],B[j+1],excluded(j,windows))
for j in (0,12):cut([r[j] for r in B[:5 if j==12 else 7]])
# pointed lobes between two rows
for s in [1,-1]:
    for k,(a,b,c,d,m,p) in enumerate(tuftlist):
        root=patch(B,a,b,c,d,s)
        ctr=P(B[a+1][s*(c+1)])
        axis=unit(np.array([s*p[0],*p[1:]])-ctr)
        ring=[]
        for j in [0,2,4,6]:
            delta=P(root[j])-np.mean([P(q) for q in root],axis=0)
            ring.append(V(np.array([s*m[0],*m[1:]])+.48*(delta-axis*np.dot(delta,axis)*.44)))
        t='body'
        for j in range(4):
            A,L,C=root[2*j],root[2*j+1],root[(2*j+2)%8];D,E=ring[j],ring[(j+1)%4]
            face(t,A,L,D);face(t,D,L,E);face(t,E,L,C)
        fan(t,ring,V((s*p[0],*p[1:])))
# back closes along saddle
r=B[-1]
backrim=[r[6],V((57,-54,755),blend('body','neck',.12)),V((0,-49,761),blend('body','neck',.12)),V((-57,-54,755),blend('body','neck',.12)),r[-6]]
top=[backrim[2]]+[V(p) for p in [(0,55,759),(0,133,783),(0,214,794),(0,276,784),(0,320,762)]]+[r[12]]
cut(top)
for s in [1,-1]:
    face('body',top[0],top[1],r[7*s],backrim[2-s]);face('body',backrim[2-s],r[7*s],r[6*s])
    strip('body',[r[s*j] for j in range(7,12)],top[1:6],close=False)
    face('body',r[s*11],top[5],top[6])
# tail over the croup
root=patch(B,4,6,11,13)
# starts at bottom right, progresses left then up
cut(root,True);prev=root
for k,(y,z,w,r) in enumerate([(433,735,66,55),(459,797,78,52),(420,891,32,22)]):
    ring=[]
    for i in range(8):
        a=(1-i)*pi/4
        slope=[.64,.32,-.63][k]
        dy=r*cos(a)
        ring.append(V((w*sin(a)+k*3,y+dy*sqrt(1-slope*slope),z-dy*slope),blend('body','tail',[.58,.92,1,1][k])))
    cut([prev[1],ring[1]]);strip('tail',prev,ring);prev=ring
fan('tail',prev,V((6,376,910),'tail'))
# collar follows oblique contours across the neck
base=B[-1][-6:]+B[-1][:7]+backrim[1:-1]
base=roll(base,6)
N=[base];cut(base,True)
for k,(y,z,rx,ry,tilt,wt) in enumerate([
        (-269,730,139,165,53,.52),(-277,739,146,171,54,.56),
        (-311,799,139,162,49,.77),(-315,804,127,150,46,.80),
        (-340,832,118,132,32,.91),(-368,860,124,120,20,.75)]):
    ring=[]
    for j in range(16):
        a=j*pi/8
        w=blend('body','neck',wt) if k<4 else blend('head','neck',wt)
        v=V((rx*sin(a),y-ry*cos(a),z-tilt*cos(a)),w)
        ring.append(v)
    N.append(ring)
    strip('collar' if k in [1,2,3] else 'neck',N[-2],ring,[0,15] if k==2 else [])
cut([r[8] for r in N]);cut(N[-1],True)
# head. Coordinates run up the jaw, bridge, orbital shelf and crown.
rows=[
[(0,-630,796),(36,-617,802),(62,-577,815),(80,-524,824),(94,-466,837)],
[(0,-671,832),(41,-659,833),(68,-616,838),(80,-554,852),(109,-514,855),(133,-462,865),(144,-403,874),(137,-340,876),(115,-282,885),(65,-247,896),(0,-229,902)],
[(0,-681,856),(47,-669,857),(76,-624,865),(86,-567,885),(116,-533,894),(142,-478,908),(152,-414,913),(149,-343,917),(122,-282,923),(68,-247,926),(0,-232,930)],
[(0,-694,889),(34,-685,888),(69,-633,891),(81,-575,916),(115,-548,926),(141,-493,942),(154,-417,953),(149,-347,960),(120,-289,959),(65,-248,963),(0,-238,966)],
[(0,-662,916),(39,-632,914),(60,-587,922),(81,-576,948),(120,-552,955),(140,-498,972),(152,-424,988),(146,-354,991),(118,-298,993),(66,-259,995),(0,-249,995)],
[(0,-594,949),(40,-583,952),(61,-582,961),(88,-569,979),(119,-545,989),(139,-500,1007),(148,-430,1026),(140,-365,1029),(112,-306,1031),(63,-275,1032),(0,-264,1034)],
[(0,-583,1001),(37,-580,1003),(65,-574,1014),(87,-562,1023),(117,-540,1035),(137,-495,1044),(137,-441,1053),(130,-377,1060),(108,-326,1060),(60,-291,1061),(0,-280,1062)],
[(0,-577,1049),(32,-576,1054),(60,-565,1057),(85,-552,1064),(104,-526,1070),(118,-489,1078),(120,-443,1083),(111,-391,1084),(89,-349,1084),(52,-318,1084),(0,-308,1085)],
[(0,-546,1087),(27,-544,1090),(48,-536,1090),(68,-526,1092),(85,-504,1098),(94,-475,1104),(96,-442,1106),(90,-404,1107),(72,-375,1107),(40,-354,1106),(0,-348,1106)]]
H=[]
for j,row in enumerate(rows):
    if j==0:
        r=[V(p,'head') for p in row[:-1]]+N[-1][2:15]+[V((-x,y,z),'head') for x,y,z in row[-2:0:-1]]
        # chin closes against throat with an opening for the curled goatee
        for s in [1,-1]:
            face('jaw',r[s*2],r[s*3],r[s*4],N[-1][s])
        root=r[-2:]+r[:3]+[N[-1][1],N[-1][0],N[-1][-1]]
    else:r=mirror(row,'head')
    H.append(r)
    if j:strip('face',H[-2],r,excluded(j-1,[(3,6,5,7,20)])|({17,18,19,0} if j in (7,8) else set()))
cut([r[10] for r in H]);cut(H[0],True)
def taper(t,prev,ring):
    for i in range(len(ring)):
        a,b,c=prev[i*2],prev[i*2+1],prev[(i*2+2)%len(prev)]
        d,e=ring[i],ring[(i+1)%len(ring)]
        face(t,a,b,d);face(t,b,c,e);face(t,b,e,d)
# beard
cut(root,True);prev=root
for k,(x,y,z,rx,ry) in enumerate([(0,-590,780,32,45),(6,-582,751,26,28),(9,-590,718,29,21),(-9,-603,688,16,15)]):
    n=8 if k==0 else 4
    ring=[V((x+rx*sin(2*pi*j/n-pi/2),y-ry*cos(2*pi*j/n-pi/2),z+(1 if j==0 else -1)*max(k-2,0)*12),'head') for j in range(n)]
    if k==1:taper('beard',prev,ring)
    else:strip('beard',prev,ring)
    cut([prev[-1 if k==0 else (6 if k==1 else 3)],ring[3*n//4]])
    prev=ring
fan('beard',prev,V((-40,-616,707),'head'))
# ears, one open and cupped, one folded down
for s in [1,-1]:
    root=patch(H,3,6,5,7,s)
    # bottom anterior, bottom centre, bottom rear, two behind, upper rear, upper middle, upper front, two in front
    root=roll(root,1)
    cut(root,True)
    prev=root
    t='ear'+lr(s)
    table=([(161,-418,995,36,22,0),(181,-426,1006,52,24,0),(201,-445,1027,43,20,0),(221,-447,1053,25,17,0)] if s<0 else
           [(160,-421,996,32,26,.03),(182,-446,982,41,30,.52),(188,-464,951,40,28,1.12),(188,-471,899,40,25,1.43),(189,-466,864,28,20,1.74)])
    for k,(x,y,z,rx,ry,angle) in enumerate(table):
        ring=[]
        for j in range(8):
            a=j*pi/4
            u=-cos(a)*rx;v=sin(a)*ry
            if s<0 and j==6:v*=.21
            if s<0 and j in (5,7):v*=1.22
            if s<0:v-=u*.42
            ring.append(V((s*(x+u*sin(angle)),y+v,z+u*cos(angle)),blend('head',t,[.18,.56,.87,1,1][k])))
        if k==0:
            ii=[0,1,3,4,5,6,8,9,10]
            for h in range(8):
                a,b=ii[h:h+2];j=(h+1)%8
                face(t,prev[a],prev[(a+1)%10],ring[j],ring[h])
                if b-a==2:face(t,prev[a+1],prev[b%10],ring[j])
        else:strip(t,prev,ring)
        cut([prev[0],ring[0]]);prev=ring
    fan(t,prev,V((-229,-446,1084) if s<0 else (185,-461,846),t))
# crest of skull between horn roots
r=H[-1]
sk=[r[0]]+[V(p,'head') for p in [(0,-497,1116),(0,-437,1125),(0,-388,1118)]]+[r[10]]
cut(sk)
for s in [1,-1]:
    face('face',sk[0],sk[1],r[s],);face('face',sk[1],r[2*s],r[s]);face('face',sk[1],r[3*s],r[2*s])
    face('face',sk[3],r[8*s],r[7*s]);face('face',sk[3],r[9*s],r[8*s]);face('face',sk[3],sk[4],r[9*s])
    root=[r[s*j] for j in range(3,8)]+sk[3:0:-1]
    cut(root,True)
    t='horn'+lr(s);prev=root
    # sweep back, splay out, then hook down
    dat=([(65,-446,1134,40),(94,-408,1168,43),(127,-364,1188,41),(153,-299,1212,33),(175,-230,1217,25),(192,-166,1200,16),(202,-123,1171,10),(207,-101,1147,0)] if s>0 else
         [(62,-441,1133,34),(82,-417,1161,32),(108,-376,1177,26),(128,-336,1171,17),(142,-310,1150,10),(149,-301,1128,0)])
    for k,(x,y,z,rad) in enumerate(dat[:-1]):
        direction=unit(np.array(dat[k+1][:3])-np.array(dat[max(0,k-1)][:3]))
        if k==0:direction=unit(np.array([.23,.27,1]))
        i=unit(np.cross(direction,[1,0,0]));j=unit(np.cross(i,direction))
        ring=[]
        n=8 if k<2 else 6
        for h in range(n):
            a=2*pi*h/n
            p=np.array([x,y,z])+rad*(j*sin(a)-i*cos(a))
            ring.append(V((p[0]*s,*p[1:]),'head'))
        if k==2:
            for h,(a,b) in enumerate(zip([0,1,3,4,5,7],[1,3,4,5,7,8])):
                face(t,prev[a],prev[(a+1)%8],ring[(h+1)%6],ring[h])
                if b-a==2:face(t,prev[a+1],prev[b%8],ring[(h+1)%6])
        else:strip(t,prev,ring)
        for h,id in enumerate(ring):label(t,id,k,h/n)
        cut([prev[0],ring[0]]);prev=ring
    tip=V((s*dat[-1][0],*dat[-1][1:3]),'head')
    fan(t,prev,tip);label(t,tip,len(dat)-1,0)
# swept lock grown from the brow
root=patch(H,6,8,-3,1)
cut(root,True)
prev=roll(root,2)
for k,(x,y,z,rx,rz,angle) in enumerate([(-29,-600,1058,62,59,0),(-58,-627,1053,55,50,.46),(-103,-620,1033,38,40,1.12),(-147,-589,1031,27,29,1.57),(-176,-577,1044,16,19,1.94)]):
    n=12 if k==0 else 6
    ring=[]
    for h in range(n):
        a=h*2*pi/n
        ring.append(V((x+rx*sin(a)*cos(angle),y-rx*sin(a)*sin(angle),z-rz*cos(a)),'head'))
    if k==1:taper('crest',prev,ring)
    else:strip('crest',prev,ring)
    cut([prev[0],ring[0]]);prev=ring
fan('crest',prev,V((-185,-566,1063),'head'))
if __name__=='__main__':
 print('points',len(verts),'tris',sum(len(f)-2 for f in faces),Counter(tags))
 edges=Counter(tuple(sorted((a,b))) for f in faces for a,b in zip(f,f[1:]+f[:1]))
 print('edge defects',[(edge,c) for edge,c in edges.items() if c!=2][:15])
 print('min edges',sorted([(round(np.linalg.norm(P(a)-P(b)),1),(a,b)) for a,b in edges])[:12])
 print('bounds',np.min(verts,0),np.max(verts,0))
# The bail links the bell directly into the stitched strap
prev=patch(N,2,3,-1,1)
cut(prev,True)
prev=roll(prev,1)
for k,(y,z,r,tilt) in enumerate([(-471,708,15,.04),(-484,681,14,.75),(-488,665,38,.97),(-498,638,54,1),(-504,605,51,1),(-508,580,34,1)]):
    n=6 if k<2 else 8
    ring=[]
    for j in range(n):
        a=2*pi*j/n
        ring.append(V((sin(a)*r,y+tilt*r*cos(a),z-r*cos(a)*sqrt(1-tilt**2)),blend('body','neck',.63)))
    if k==2:
        seq=[0,1,2,4,5,6,8]
        for j in range(6):
            a,b=seq[j:j+2]
            face('bell',prev[j],prev[(j+1)%6],ring[b%8],ring[a])
            if b-a>1:face('bell',ring[a],ring[a+1],ring[b%8])
    else:strip('bell',prev,ring)
    cut([prev[0],ring[0]])
    prev=ring
fan('bell',prev,V((0,-508,569),blend('body','neck',.63)))
# turn the planes of the tips outward. The far lip rolls under the near one.
for s in [1,-1]:
    for k,(a,b,c,d,m,p) in enumerate(tuftlist):
        start=503+k*5+(30 if s<0 else 0)
        r=patch(B,a,b,c,d,s)
        cen=np.mean([P(i) for i in r],axis=0)
        t=unit(P(r[2])+P(r[4])-P(r[0])-P(r[6]))
        u=unit(P(r[6])+P(r[4])-P(r[2])-P(r[0]))
        n=unit(np.cross(t,u))*s
        h=P(start+4)
        if k==5:h[:]=[s*222,288,627]
        if k==3:h[:]=[s*198,204,393]
        if k==0:h[:]=[s*192,-26,403]
        if k==1:h[:]=[s*195,-265,481]
        if k==2:h[:]=[s*218,-65,570]
        if k==4:h[:]=[s*166,413,468]
        center=cen*.63+h*.37+n*[24,34,19,21,24,30][k]
        new=unit((h-cen)+n*130)
        axis=unit(np.cross(n,new))
        def rot(v):
            c=np.dot(n,new)
            return c*v+np.cross(axis,v)*sqrt(1-c*c)+axis*(np.dot(axis,v)*(1-c))
        for j in range(4):
            d=P(r[2*j])-cen
            verts[start+j]=center+rot(d-n*np.dot(d,n))*.50
for i,pos in enumerate([(-24,-608,701),(-9,-627,687),(-1,-604,672),(-14,-586,687),(-47,-620,688)]):
    verts[875+i]=np.array(pos,float)
# forelock follows curve of skull
for i in range(1039,1076):
    if i>=1047:
        x,y,z=P(i)
        P(i)[1]+=max(0,(-x-80)*.42)
        P(i)[2]+=max(0,(-x-99)*.14)
for i in range(921,954):
    x,y,z=P(i)
    P(i)[0]=-(154+(abs(x)-159)*1.06)
for i in range(503,563):
    x=P(i)[0]
    P(i)[0]=np.sign(x)*(abs(x) if abs(x)<212 else 212+min(15,(abs(x)-212)*.51))
# refine the ear cup and temple
for j,row in enumerate(H):
    for m in [5,6,7,8]:
        for s in [-1,1]:
            if m<len(row)//2:
                P(row[m*s])[0]*=1-.088*min(1,j*.54)
for i in range(921,954):
    x,y,z=P(i);k=(i-921)//8
    P(i)[0]=-(132+(abs(x)-139)*1.08)
    P(i)[1]-=[22,27,29,25,23][k]
    P(i)[2]-=[10,12,16,19,22][k]
for i in range(880,921):
    x,y,z=P(i);k=(i-880)//8
    P(i)[0]-=[11,7,0,1,0,0][k]
    P(i)[2]-=[2,2,5,8,10,10][k]
    P(i)[1]-=[8,12,15,17,17,17][k]
# curl up at the ends of the toes
for i,w in enumerate(weights):
    x,y,z=P(i)
    if z<=14 and abs(abs(x)-104)<.5 and (y<-240 or (190<y<235)):
        P(i)[2]+=9
        P(i)[1]+=11
# contact shadow under the beard
for i in range(859,880):
    P(i)[2]+=max(0,(787-P(i)[2])*.15)
# open up bell UV
cut(list(range(1082,1088)),True)
for i in range(867,880):P(i)[0]+=max(0,(765-P(i)[2])*.36)
# lift forelock away from one eyebrow, round out the wave, turn back at peak
for i,delta in [(H[6][1],34),(H[6][0],12),(H[7][1],16),(H[8][1],7),(H[6][-1],-5),(H[6][-2],-8)]:
    P(i)[2]+=delta
for i,d in enumerate([[0,0,0],[0,-2,14],[0,0,19],[0,9,13],[1,15,10],[1,19,8],[0,22,6],[0,16,6],[0,12,0],[0,8,-5],[0,0,-8],[0,0,-4]]):verts[1039+i]+=d
for i in range(1051,1076):
    x,y,z=P(i)
    P(i)[2]+=np.interp(-x,[10,60,105,160,185],[20,-10,-8,3,14])+((z-1040)*.13 if x>-120 else 0)
    P(i)[1]+=np.interp(-x,[10,60,105,160,185],[24,10,10,7,3])
# give ears a rounded lower edge
for j in range(921,954):
    k=(j-921)//8
    P(j)[2]+=[-7,-14,-11,-4,-5][k]
    if k<4:
        h=(j-921)%8
        P(j)[0]-=([4,8,9,0][k] if h in (0,1,7) else -4)
        P(j)[1]+=[14,21,31,24][k]
        if h in (2,6):P(j)[2]-=5
    else:P(j)[1]+=18
for j in range(880,921):
    k=(j-880)//8
    P(j)[0]+=[0,1,0,1,0,-2][k]
    P(j)[1]+=[6,9,9,3,-1,-6][k]
# break up the rear and chest contours
for i in range(503,563):
    x,y,z=P(i);k=((i-503)%30)//5
    P(i)[0]*=[.96,.97,.99,1,1,1][k]
    if k==5:P(i)[2]+=4
for i in range(563,596):
    if i>=579:
        P(i)[0]*=1.07
        P(i)[1]+= (6 if i>=587 else -7)
        P(i)[2]+= (1 if i>=587 else 20)
P(595)[1]-=1
for i in list(range(168))+list(range(503,563)):
    x,y,z=P(i)
    if z>397:
        P(i)[0]*=1-.062*np.exp(-((z-427)/62)**2)
    if y>315:P(i)[1]-=np.exp(-((z-424)/68)**2)*22
# redefine the hoof cleft and pastern
for i in list(range(176,337))+list(range(341,502)):
    x,y,z=P(i)
    if z==292 or z==324:
        P(i)[1]=np.interp(z,[292,324],[321,307] if y>0 else [-165,-164])+(y-( (326 if y>0 else -169) if z==292 else (311 if y>0 else -161)))*.90
# Finish sculpt. Fair the transition into the larger locks and pin their tips.
adj=defaultdict(set)
for f in faces:
    for a,b in zip(f,f[1:]+f[:1]):
        adj[a].add(b);adj[b].add(a)
for i in list(range(168))+list(range(503,563)):
    x,y,z=P(i)
    if y>130:P(i)[0]*=1-.115*np.exp(-((z-695)/69)**2)
for i in [528,529,531,558,559,561]:
    P(i)[0]*=1.046
for _ in range(2):
    inp=np.array(verts)
    for i,nb in adj.items():
        k=0
        if 24<=i<144:k=.135
        if 503<=i<563:k=.065 if (i-503)%5==4 else .17
        if 571<=i<595:k=.16
        if 692<=i<699:k=.18
        if 699<=i<839:k=.08
        if 859<=i<879:k=.125
        if 880<=i<920 or 921<=i<953:k=.21
        if 1039<=i<1075:k=.195
        if k:verts[i]=inp[i]*(1-k)+k*inp[list(nb)].mean(axis=0)
for i in [H[6][1],H[6][0],H[7][1],H[8][1]]:P(i)[0]-=7
P(1075)[0]+=5
P(1075)[2]-=3
# shoulder of the tail
for i in range(587,595):
    P(i)[1]-=2
    P(i)[2]-=4
P(595)[2]+=9
P(945)[2]-=2
for i in [997,1032]:
    cen=np.mean(verts[i:i+6],axis=0)
    for j in range(i,i+6):verts[j]=cen+(P(j)-cen)*1.064
# seams to the tips of the tapered sections
cut([676,865]);cut([878,879])
for start,n in [(912,8),(945,8),(1069,6),(997,6),(1032,6),(1112,8)]:
    cut([start,start+n])
cut([588,595])
