"""Control loops of the finished model. Dimensions here are millimetres."""
import numpy as np
from math import pi,cos,sin,sqrt,atan2
from mathutils import Vector
tau=2*pi
V=[]; W=[]; F=[]; U=[]; K=[]
# Painted layout, in pixels measured from upper left. Coordinates are on texel edges.
atlas={
 'face':(6,6,359,282), 'hair':(377,6,641,282),
 'wrap':(6,300,698,178), 'top':(716,300,178,178),
 'gem':(906,300,106,104),'earR':(906,416,50,62),'earL':(968,416,50,62),
 'skirt':(6,490,660,207),'bodice':(678,490,340,207),
 'sleeveR':(6,709,210,177),'sleeveL':(228,709,210,177),
 'footR':(450,709,218,192),'footL':(680,709,218,192),
 'soleR':(910,709,108,145),'soleL':(910,866,108,146),
 'palmR':(6,898,140,118),'palmL':(158,898,140,118),
 'fingersR':(310,913,196,98),'fingersL':(518,913,196,98),
 'lining':(726,913,172,98)
}
def add(p,w='head'):
    if type(w)==str:w={w:1.}
    W.append({k:v/sum(w.values()) for k,v in w.items() if v>1.e-6})
    V.append(Vector(p))
    return len(V)-1
def face(k,idx,uv):
    assert len(set(idx))==len(idx)
    F.append(list(idx)); U.append(list(uv)); K.append(k)
def row(k,a,b,y,z,skip=(),loop=True,xa=None,xb=None):
    # join loops of possibly differing densities, distributing reductions
    if loop:
        a=a+a[:1]; b=b+b[:1]
    n,m=len(a)-1,len(b)-1
    if xa is None:xa=np.linspace(0,1,n+1)
    if xb is None:xb=np.linspace(0,1,m+1)
    i=j=0
    while i<n or j<m:
        d=(xa[i+1] if i<n else 2)-(xb[j+1] if j<m else 2)
        t=[a[i]]; coords=[(xa[i],y)]
        if d<.48/max(n,m):
            t.append(a[i+1]); coords.append((xa[i+1],y));i+=1
        if d>-.48/max(n,m):
            t.append(b[j+1]); coords.append((xb[j+1],z));j+=1
        t.append(b[j-(d>-.48/max(n,m))]);coords.append((xb[j-(d>-.48/max(n,m))],z))
        if i-1 not in skip:face(k,t,coords)
def cap(k,ring,ctr=None,r=.49,center=(.5,.5),uv=None,w=None):
    if ctr is None:ctr=add(np.mean([V[i] for i in ring],axis=0),w or W[ring[0]])
    if uv is None:uv=[(center[0]+r*sin(tau*i/len(ring)),center[1]-r*cos(tau*i/len(ring))) for i in range(len(ring))]
    for i,a in enumerate(ring):
        face(k,[ring[i-1],a,ctr],[uv[i-1],uv[i],center])
def disk(k,rings,rs,ctr):
    def uv(t,r):return (.5+.49*r*sin(t),.5-.49*r*cos(t))
    for a,b,r,s in zip(rings,rings[1:],rs,rs[1:]):
        n=len(a)
        for i in range(n):
            t=tau*(i-1)/n; u=tau*i/n
            face(k,[a[i-1],a[i],b[i],b[i-1]],[uv(t,r),uv(u,r),uv(u,s),uv(t,s)])
    cap(k,rings[-1],ctr,.49*rs[-1])
def cut(grid,c0,c1,r0,r1):
    return (grid[r0][c0:c1]+[r[c1] for r in grid[r0:r1]]+
            grid[r1][c1:c0:-1]+[r[c0] for r in grid[r1:r0:-1]])
def ring(n,fun,w):
    return [add(fun((i/n-.5)*tau),w if not callable(w) else w((i/n-.5)*tau)) for i in range(n)]
def offset(seq,j):return seq[j:]+seq[:j]
def sign(x):return -1 if x<0 else 1
def power(x,p):return sign(x)*abs(x)**p
def mix(a,b,t):return (1-t)*a+t*b
def sat(x):return max(0,min(x,1))

def head(neck):
    # Soft cheeks, flattened orbital plane, short chin
    planes=[
      (1360,232,-105,-289),(1314,248,-109,-306),(1255,259,-110,-318),
      (1183,264,-106,-320),(1158,265,-103,-320),(1134,266,-100,-320),
      (1109,267,-95,-317),(1071,263,-90,-308),(1026,249,-81,-292),
      (987,222,-65,-268),(958,183,-46,-234),(939,129,-24,-177),
      (933,88,-5,-103)]
    xx=[0,.093,.19,.344,.507,.658,.799,.904,.97,1,1.01]
    yy=[1,.998,.992,.969,.922,.85,.744,.596,.405,.21,0]
    def border(t):return 1320+26*cos(t)+25*sin(t)+5*cos(2*t+.65)
    rows=[]; locks=[]
    vs=[0,.115,.235,.39,.441,.495,.55,.635,.727,.809,.883,.945,1]
    xxuv=np.array([0,.067,.132,.26,.386,.51,.62,.72,.814,.91,1])
    xu=np.r_[(1-xxuv[::-1])*.5,.5+.5*xxuv[1:]]
    # Sections around the head, from temple to centre back.
    top=[(234,-105),(246,-99),(258,-91),(264,-100),(274,-75),(282,-42),(291,-10),(293,36),(287,80),(272,129),(251,176),(228,210),(198,244),(167,266),(132,284),(99,297),(64,302),(32,310),(0,313)]
    mid=[(268,-95),(270,-126),(286,-146),(317,-135),(344,-114),(367,-66),(369,-15),(356,38),(370,78),(358,145),(334,204),(299,241),(269,292),(223,330),(180,347),(141,345),(105,374),(46,390),(0,386)]
    down=[(184,-46),(220,-106),(251,-135),(291,-140),(322,-119),(332,-83),(326,-46),(303,6),(320,70),(295,137),(252,183),(225,230),(202,272),(170,305),(126,321),(107,327),(85,355),(38,368),(0,369)]
    # Curled tips and undercut. The centre wave reaches further down the back.
    curl=[(130,-24,939),(203,-90,896),(232,-134,855),(276,-151,836),(304,-138,843),(315,-113,856),(296,-89,876),(264,19,927),(263,115,920),(216,174,902),(185,203,882),(177,242,859),(168,275,835),(157,311,817),(121,322,799),(91,326,774),(69,348,769),(27,373,753),(0,370,751)]
    end=[(88,-5,933),(193,-67,908),(220,-110,866),(254,-136,828),(278,-131,804),(294,-112,807),(280,-96,823),(238,15,903),(216,116,904),(173,165,895),(142,199,859),(128,231,817),(117,262,774),(103,284,745),(89,291,734),(70,302,715),(52,313,696),(24,324,683),(0,325,681)]
    for j,(z,rx,y0,y1) in enumerate(planes):
        f=[]
        for i in range(-10,11):
            k=abs(i)
            x=sign(i)*rx*xx[k];y=mix(y0,y1,yy[k])
            if k>=8 and 3<=j<=10:
                m=[.03,.18,.51,.76,.81,.61,.24,.02][j-3]
                x=sign(i)*mix(abs(x),[232,254,277][k-8],m)
                y=mix(y,[-204,-183,-149][k-8],m)
            h=z
            if j<=11 and k>=7:
                f0=sat((k-7)/3)
                x*=1-.062*f0
                y-=f0*(46 if j<6 else (24 if j<9 else 31))
            if j<2: h+=(1-j*.65)*(border(atan2(x,-y))-1360)
            if 4<=j<=6 and k<2:
                y-=([23,30,25][j-4])*[1,.541][k]
                h+=[-10,0,11][j-4]
            if j==5 and k==2:y-=5
            if j>8:h+=((j-8)/4)*6*xx[k]
            f.append(add((x,y,h)))
        rows.append(f)
        if j in (4,7):
            # Add two supporting curves above the tip and below the nostrils.
            up=rows[j-1];dn=rows[j]
            ids=[]
            z0,y0=(1166,-326) if j==4 else (1104,-323)
            for k in range(-2,3):
                kk=abs(k)
                ids.append(add((k*20,y0+[0,4,10][kk],z0+(-1 if j==7 else 1)*kk)))
            row('face',up,dn,vs[j-1],vs[j],list(range(7,13))+([0,1,18,19] if j==7 else []),False,xu,xu)
            yx=vs[j-1]+(.59 if j==4 else .24)*(vs[j]-vs[j-1])
            row('face',up[8:13],ids,vs[j-1],yx,loop=False,xa=xu[8:13],xb=xu[8:13])
            row('face',ids,dn[8:13],yx,vs[j],loop=False,xa=xu[8:13],xb=xu[8:13])
            for sg in [-1,1]:
                ii=10+sg*2;oo=ii+sg
                a=ids[0 if sg<0 else -1]
                face('face',[up[ii],up[oo],a],[(xu[ii],vs[j-1]),(xu[oo],vs[j-1]),(xu[ii],yx)])
                face('face',[a,up[oo],dn[oo]],[(xu[ii],yx),(xu[oo],vs[j-1]),(xu[oo],vs[j])])
                face('face',[dn[ii],a,dn[oo]],[(xu[ii],vs[j]),(xu[ii],yx),(xu[oo],vs[j])])
        elif j: row('face',rows[j-1],f,vs[j-1],vs[j],([0,1,18,19] if 6<=j<=8 else []),False,xu,xu)
        hair=[]
        for q in range(1,36):
            k=min(q,36-q); side=1 if q<=18 else -1
            if j<11:
                a=[0,.47,.82,1.02,1.04,1.02,1,1,1,1,1][j]
                b=[0,0,0,0,.03,.07,.14,.35,.61,.84,1][j]
                x,y=[mix(mix(u,v,a),t,b) for u,v,t in zip(top[k],mid[k],down[k])]
                h=z+(max(0,1-j*.36))*(border(atan2(x*side,-y))-1360)
                # shape around ears and wave the outer contour
                wave=sin((z-991)*.021+k*.14+side*.36)
                x+=min(1,j*.56)*(14*wave*sin(k*pi/18)+6*sin(k*.58+side*.9+j*.58)*sin(k*pi/18))
                y+=min(1,j*.55)*(8*wave+7*sin(k*1.24+side*.24+j*.54))
                if k<=5 and j<=8:
                    sideX=abs(V[f[-1]].x);sideY=V[f[-1]].y
                    x=max(sideX+[0,9,20,34,43,48][k],x)
                    y=max(y,sideY+[0,-8,-14,-11,9,19][k])
                if j>=8 and k>=11: h-= ((j-7)/3)**2 * (k-10)*11
                if j>=8 and k<=6: h-=(j-7)*13*sin(k*pi/7)
            elif j==11:x,y,h=curl[k]
            else:x,y,h=end[k]
            if k<=8:
                b=sat((10-k)*.29)
                if j<9:
                    m=sat((6-k)/4)*min(1,(j+1)*.56)
                    y-=m*(57 if j<5 else 39)
                    x-=m*23
                    if k<=4:
                        x=max(x,abs(V[f[-1]].x)+4+k*6)
                        y=min(y,V[f[-1]].y-17*sin(k*pi/5))
                fall=sat((1120-h)/189)
                x-=b*fall*(25+65*sat((1080-h)/147))
                if j>=9:y+=b*fall*38
                if j>=8 and k<=7:h+=sat((980-h)/178)*96
            hair.append(add((side*x,y,h)))
        locks.append([f[-1]]+hair+[f[0]])
        if j:
            vv=[0,.075,.16,.26,.30,.345,.39,.46,.53,.61,.69,.79,.88]
            if j==4:
                locks[j]=locks[j][:5]+locks[j][-5:]
                row('hair',locks[3][:5],locks[j][:5],vv[3],vv[4],loop=False,xa=np.arange(5)/36,xb=np.arange(5)/36)
                row('hair',locks[3][-5:],locks[j][-5:],vv[3],vv[4],loop=False,xa=np.arange(32,37)/36,xb=np.arange(32,37)/36)
            elif j==5:
                row('hair',locks[4][:5],locks[j][:5],vv[4],vv[5],loop=False,xa=np.arange(5)/36,xb=np.arange(5)/36)
                row('hair',locks[4][-5:],locks[j][-5:],vv[4],vv[5],loop=False,xa=np.arange(32,37)/36,xb=np.arange(32,37)/36)
                for k in range(4,32):
                    f=[locks[3][k],locks[3][k+1],locks[5][k+1],locks[5][k]]
                    u=[(k/36,vv[3]),((k+1)/36,vv[3]),((k+1)/36,vv[5]),(k/36,vv[5])]
                    if k==4:f.append(locks[4][4]);u.append((4/36,vv[4]))
                    if k==31:f.insert(2,locks[4][5]);u.insert(2,(32/36,vv[4]))
                    face('hair',f,u)
            else:row('hair',locks[-2],locks[-1],vv[j-1],vv[j],loop=False)
    # Ears grown out from the side of the face
    for side in [-1,1]:
        boundary=cut(rows,18 if side>0 else 0,20 if side>0 else 2,5,8)
        if side<0:boundary=offset(boundary[::-1],-3)
        for i,idx in enumerate(boundary):
            t=tau*(i-1)/10
            V[idx]=Vector((side*(256+27*sin(t)),-177+33*sin(t),1084+59*cos(t)))
        ears=[boundary]
        for xc,yc,zc,rx,rz,b in [(276,-199,1085,31,54,21),(281,-206,1086,25,42,17),(279,-198,1087,14,24,10)]:
            ear=[]
            for i in range(10):
                t=tau*(i-.85)/10
                ear.append(add((side*(xc+rx*sin(t)),yc+b*sin(t),zc+rz*cos(t))))
            ears.append(ear)
        disk('ear'+('R' if side==1 else 'L'),ears,[1,.81,.59,.31],add((side*275,-192,1085)))
    # Sculpt the side curls from the brow, around the pierced ear and beneath the cheek
    temples=[
      [(234,-146),(246,-133),(257,-115),(266,-103),(279,-64)],
      [(248,-147),(265,-142),(282,-129),(303,-111),(319,-71)],
      [(256,-166),(274,-168),(302,-167),(322,-136),(341,-89)],
      [(261,-185),(279,-193),(301,-170),(318,-130),(339,-81),(348,-22)],
      [(267,-171),(279,-175),(305,-153),(321,-122)],
      [(282,-154),(294,-149),(310,-139),(321,-112),(332,-74),(337,-21)],
      [(291,-142),(302,-136),(314,-123),(322,-104),(325,-74),(328,-23)],
      [(291,-138),(303,-129),(307,-111),(308,-93),(309,-67),(311,-27),(316,25)],
      [(281,-149),(293,-138),(297,-117),(295,-94),(295,-61),(290,-22),(301,28)],
      [(234,-135),(250,-149),(268,-142),(278,-117),(275,-81),(272,-27),(275,34)],
      [(193,-103),(209,-136),(235,-140),(252,-123),(256,-97),(250,-50),(252,35)],
      [(156,-88,928),(180,-116,920),(203,-136,912),(227,-128,909),(237,-110,917),(225,-67,933),(207,23,948)],
      [(137,-62,921),(155,-90,912),(180,-110,894),(200,-109,886),(212,-95,897),(201,-56,914),(175,21,930)]]
    for jj,rr in enumerate(locks):
        for i,coord in enumerate(temples[jj],1):
            for sg,vid in [(1,rr[i]),(-1,rr[-1-i])]:
                V[vid]=Vector((sg*coord[0],coord[1],coord[2] if len(coord)>2 else V[vid].z))
    under=[(130,-50,918),(147,-66,912),(162,-73,909),(175,-89,897),(184,-73,909),(161,-47,921),(146,20,924),(144,105,901),(133,154,898),(113,192,864),(98,224,826),(82,244,792),(69,254,777),(58,262,755),(40,275,726),(28,283,708),(19,292,696),(0,294,694)]
    inside=[add((111,-38,925))]+[add((x*(1 if i<=18 else -1),y,z)) for i in range(1,36) for x,y,z in [under[min(i,36-i)-1]]]+[add((-111,-38,925))]
    for v,co in enumerate(V):
        if co.y>=80 and co.z<1110 and 'head' in W[v]:
            wt=sat((1060-co.z)/277)*sat((co.y-65)/109)*.86
            W[v]={'head':1-wt,'chest':wt}
    for j,rr in enumerate(locks):
        for i,v in enumerate(rr):
            a=min(i,len(rr)-1-i)
            if a<10:
                co=V[v]
                q=sat((1230-co.z)/170)
                wt=sat((10-a)/3)*sat((a-1)/4)*q*.29
                W[v]={'head':1-wt,'chest':wt}
                co.x-=sign(co.x)*sat((a-1)/3)*sat((9-a)/3)*sat((co.z-930)/110)*sat((1290-co.z)/130 )*12
    # Comb the back into a low S. Round the underturn of the long central lock.
    for j,rr in enumerate(locks+[inside]):
        if j<2 or j==4:continue
        for idx in range(8,29):
            v=rr[idx];pt=V[v]
            k=min(idx,36-idx)
            t=sat((k-8)/6)
            d=sat((1250-pt.z)/555)
            tip=sat((890-pt.z)/189)
            pt.x+=t*(d*23*sin(d*6.9)+tip*10)
            pt.x+=sign(18-idx)*min(1,abs(idx-18)*.5)*t*d*d*29
            pt.y+=t*(10*sin(d*9+idx*.36)*d-12*tip**2+6*sin(d*16)*d)
            pt.z+=t*(tip*4*sin(idx*1.68+1)-11*sin(3.1*d)**2+12*tip**3)
            if j==13:
                pt.y-=t*4
                pt.z+=t*9
    row('hair',locks[-1],inside,.88,.93,loop=False)
    chin=[inside[-1]]+rows[-1]+[inside[0]]
    # Join the under-chin to the front of the neck, nape to back.
    n=offset(neck,7)
    row('bodice',chin,n[:11],0,.04,loop=False)
    row('hair',inside,n[10:]+n[:1],.93,1,loop=False)
    # Cross wrapped headscarf
    brim=offset(rows[0]+locks[0][1:-1],38)
    outer=[]
    last=-pi
    for i in brim:
        x,y,z=V[i]
        a=atan2(x,-y) if abs(x)>.1 else (0 if y<0 else -pi)
        a=max(last+.021,a) if outer else -pi
        outer.append((a+pi)/tau)
        last=a
    outer+=[1.]
    wraps=[brim]
    def band(a,j):
        lo=border(a)
        mid=1415-20*sin(a+.25)+7*cos(2*a)-4*sin(3*a)
        hi=1498+19*sin(a-.43)+8*cos(2*a)
        h=[lo+9,lo+15,mix(lo,mid,.51),mid-10,mid,mid+9,mix(mid,hi,.48),hi-17,hi,hi+9][j]
        r=[310,323,325,320,307,319,327,318,293,256][j]
        x=sin(a)*(r+4*sin(2*a+j*.31))+max(0,j-4)*(-4)
        y=-(r+8)*cos(a)+6
        return x,y,h
    vs=[0,.043,.115,.254,.387,.442,.49,.68,.845,.941,1]
    for j in range(10):
        if j==1:wraps.append(wraps[-1]);continue
        q=ring(32,lambda a:band(a,j),'head')
        row('wrap',wraps[-1],q,vs[1 if j==2 else j],vs[j+1],skip=range(15,17) if 3<=j<=6 else (),xa=(outer if j==0 else None))
        wraps.append(q)
    # Oval cabochon in its hand-rolled bezel
    jewel=[cut(wraps,15,17,3,7)]
    for rx,rz,y in [(51,61,-336),(46,56,-345),(38,47,-347),(32,40,-357)]:
        jewel.append([add((rx*sin(tau*(i-1)/12),y-rz*cos(tau*(i-1)/12)*.08,1414-rz*cos(tau*(i-1)/12))) for i in range(12)])
    disk('gem',jewel,[1,.84,.735,.626,.488],add((0,-367,1414)))
    crown=[wraps[-1]]
    for r,z,cx,tilt in [(224,1512,-2,28),(234,1544,4,30),(206,1586,12,22),(125,1616,29,10)]:
        crown.append(ring(32,lambda a:(cx+sin(a)*r,8-r*cos(a)*1.045,z+tilt*sin(a-.36)),'head'))
    disk('top',crown,[1,.855,.696,.53,.35],add((41,4,1628.90625)))

def dress():
    # neck into stand collar, shaped yoke, and gathered bodice
    ch='chest'
    neck=ring(24,lambda a:(79*sin(a),-75*cos(a),919),{ch:.55,'head':.45})
    bod=[neck]
    # ring, depth and dipped collar line
    sections=[(81,76,899,0),(94,87,896,0),(96,90,880,0),(185,143,852,37),
        (211,174,818,43),(217,186,772,45),(211,185,704,16),
        (199,171,649,3),(192,163,625,0),(196,168,617,0),(195,166,603,0)]
    vs=[.088,.14,.171,.213,.373,.474,.60,.73,.87,.928,.954,1]
    for j,(r,d,z,dip) in enumerate(sections):
        ar=[]
        for i in range(24):
            a=tau*(i-12)/24
            x=r*sin(a);y=-d*cos(a);h=z-dip*cos(a)**2
            dist=abs(abs(i-12)-6)
            w=0
            if 3<=j<=6 and dist<=2:
                if j in (4,5) and dist<2: ar.append(None);continue
                if j==6: h+=5*cos(a)**2
                small=[.1,.14,.14,.14][j-3]
                w=[.36,.32,.26,.20][j-3] if dist<2 else small
                if dist==2:x+=[8,0,-2,-4][j-3]
                if dist<2 and j==3:h+=9
                if dist<2 and j==6:h+=14;x-=sign(x)*13
            if 5<=j<=8:
                f=1+[.006,.014,.018,.008][j-5]*cos(14*a)
                x*=f;y*=f
            ar.append(add((x,y,h),{ch:1-w,('armR' if x>0 else 'armL'):w}))
        row('bodice',bod[-1],ar,vs[j],vs[j+1],skip=[4,5,6,7,16,17,18,19] if 4<=j<=6 else [])
        bod.append(ar)
    for side in [-1,1]:
        slot=cut(bod,4 if side<0 else 16,8 if side<0 else 20,4,7)
        if side<0:slot=offset(slot[::-1],-5)
        sleeve(side,slot)
    section=[(194,165,603,0,0),(202,174,588,8,0),(223,192,548,12,1),(244,209,476,12,2),(270,233,381,14,3),(298,253,279,17,5),(307,261,233,20,7),(305,258,218,20,7),(289,243,219,19,7)]
    vs=[0,.045,.156,.343,.566,.813,.921,.964,1.]
    skirt=[bod[-1]]
    for j,(r,d,z,pleat,dip) in enumerate(section[1:],1):
        if j==3:continue
        def pt(a):
            t=10*a+sin(3*a)*.38+.04*j
            dr=pleat*(cos(t)-.23*cos(t*2))
            return sin(a)*(r+dr), -cos(a)*(d+dr),z-dip*cos(t)+2*sin(3*a)
        def weights(a):
            l=sat((534-z)/286)**1.55
            wt=[0,.002,.033,.18,.345,.596,.692,.723,.718][j]*(.28+.72*sat(.65+.51*cos(a)))
            d=sat(.5+1.33*sin(a))
            c=sat((z-382)/200)*(1-wt)
            return {ch:c,'hips':1-c-wt,'legL':wt*(1-d),'legR':wt*d}
        q=ring(40,pt,weights)
        row('skirt',skirt[-1],q,vs[2 if j==4 else j-1],vs[j])
        skirt.append(q)
    # Turn back the hem and divide underside into two trouser openings
    r=skirt[-1]
    seam=[r[20]]+[add((0,y,z),{'hips':.10,'legL':.45,'legR':.45}) for y,z in [(-122,222),(-56,256),(0,259),(56,256),(139,245)]]+[r[0]]
    for side in [-1,1]:
        half=(r[20:]+[r[0]]) if side>0 else r[20::-1]
        half+=seam[-2:0:-1]
        basis=[add((side*(126+85*cos(t)),79*sin(t),242-9*cos(t)),{'leg'+('R' if side>0 else 'L'):.94,'hips':.06}) for t in [tau*(i-4)/16 for i in range(16)]]
        # annular UV, resample the edge with a single side seam
        row('lining',half,offset(basis,-2),0 if side>0 else 1,.44 if side>0 else .56)
        shoe(side,basis)
    head(neck)

def shoe(side,basis):
    suf='R' if side>0 else 'L'
    bone='leg'+suf
    loops=[offset(basis,8)]
    vs=[0,.19,.32,.407,.448,.49,.56,.669,.748,.815,.868,.933,1]
    lastv=0
    for j,(z,r,f,b,bump) in enumerate([
        (194,79,74,74,0),(148,72,68,66,0),(124,70,68,64,0),
        (124,82,86,79,0),(118,86,90,84,0),(101,92,135,91,4),
        (91,96,158,95,6),(68,102,176,104,7),(39,101,182,104,6),
        (35,105,181,107,6),(15,104,182,104,5),(0,95,173,95,4)]):
        if j in [4,8]:continue
        def form(t):
            x=r*power(sin(t),.87)*(1+.067*cos(t))
            y=(b-f)/2-(b+f)/2*power(cos(t),.9)
            h=z
            if j in (1,2,3,4,5):h-=[0,1,7,7,6,1][j]*cos(t)
            if 5<=j<=7:h-=[5,4,5][j-5]*cos(t)
            return side*(127+x-y*.055+bump),y,h
        q=ring(16,form,bone)
        row('foot'+suf,loops[-1],q,lastv,vs[j+1]);lastv=vs[j+1]
        loops.append(q)
    cap('sole'+suf,offset(q,8))

def sleeve(side,slot):
    suf='R' if side>0 else 'L'
    bone='arm'+suf; key='sleeve'+suf
    def vec(x,y,z):return Vector((x*side,y,z))
    ax=vec(.44,-.105,-.892).normalized()
    e=vec(-ax.z,0,.44).normalized()
    f=vec(.0,1,.0); f=(f-ax*f.dot(ax)).normalized()
    c=vec(220,0,800)
    def centre(l):
        return c+ax*l+e*(.000128*l*l-.00064*max(0,l-326)**2)+vec(0,0,-sat(l/156)*(1-sat((l-258)/182))*23)
    # 14 section edges at the open shoulder, eased to a round bell cuff
    prev=slot
    vs=[0,.09,.204,.39,.645,.804,.907,.945,.973,1]
    lastv=0
    for j,(l,r,w) in enumerate([(38,71,.49),(80,72,.61),(137,70,.812),(211,69,.903),(267,78,.962),(300,90,1),(303,86,1),(319,87,1),(331,76,1)]):
        if j==5:continue
        q=[]
        for i in range(14):
            a=tau*(i-2)/14
            rad=r+(1.6*cos(6*a+.42*j) if j>=3 else 0)
            p=centre(l)+rad*(e*cos(a)+f*sin(a)*.987)
            if j<=2:p+=vec([41,43,22][j]*max(0,-cos(a)),0,0)
            if j==0:
                p=p*.62+V[slot[i]]*.38
                p+=vec(17*sat(.55-cos(a)),0,6*sat(.45-cos(a)))
            p.z-=sat((l-133)/140)*(17+23*cos(a))
            if j==1:p+=vec(10*sat(.6-cos(a)),0,0)
            w1=w+[-.16,-.069,-.041,-.022,-.01,0,0,0,0][j]*sat(.5-cos(a))
            w1+=[.028,.041,.026,.011,-.03,0,-.034,-.021,-.011][j]*sat(cos(a))
            q.append(add(p,{bone:w1,'chest':1-w1}))
        row(key,prev,q,lastv,vs[j+1]);lastv=vs[j+1]
        prev=q
    # Build a palm with four individual fingertip loops, plus a thumb from a side opening.
    # e1 across the knuckles, e2 points to the back of the hand
    e1=f*.916+e*.4; e2=e*.916-f*.4
    def xyz(l,t,u):
        r=centre(l)+e1*t+e2*u
        r.z-=sat((408-l)/86)*(17+.34*(r-centre(l)).dot(e))
        return r
    key='palm'+suf
    palm=[offset(prev,-2)]
    vs=[0,.09,.27,.51,.745,1]
    for j,(l,h,d) in enumerate([(333,50,45),(349,54,49),(367,61,47),(388,64,39)]):
        q=[]
        for i in range(14):
            a=tau*(i-3)/14
            q.append(add(xyz(l,h*power(sin(a),.88),d*power(cos(a),.88)),bone))
        row(key,palm[-1],q,vs[j],vs[j+1],skip=[11,12,13] if j in [2,3] else [])
        palm.append(q)
    # Across each knuckle the two sides join in a soft cleft
    q=[]; coords=[]
    for i in range(9):
        t=(i-4)*15
        a=add(xyz(409-abs(i-3)*2,t,17+(4-abs(i-4))*2),bone)
        q.append(a); coords.append((i/18,1))
    for i in range(8,-1,-1):
        t=(i-4)*15
        q.append(add(xyz(408-abs(i-3)*2,t,-17-(4-abs(i-4))*2),bone))
    row(key,palm[-1],q,vs[4],1)
    key='fingers'+suf
    def finger(slot,p0,along,wide,deep,i,ra,rb,le,rot=0):
        last=slot
        vs=[0,.39,.68,.89]
        for j,(k,m) in enumerate([(.31,.975),(.698,.908),(.91,.67)]):
            p=p0+along*le*k-deep*le*k*k*.17
            q=[]
            for u in range(6):
                a=(u-1)*tau/6+rot
                q.append(add(p+wide*(sin(a)*ra*m)+deep*(cos(a)*rb*m),bone))
            if i==4 and j==0:
                last=min([offset(rr,z) for rr in [last,last[::-1]] for z in range(len(rr))],key=lambda rr:sum((V[rr[round(8*u/6)]]-V[q[u]]).length for u in range(6)))
            row(key,last,q,vs[j],vs[j+1],xa=np.linspace(.21*i,.21*i+.16,len(last)+1),xb=np.linspace(.21*i,.21*i+.16,len(q)+1))
            last=q
        z=add(p0+along*le*1.04-deep*le*.19,bone)
        for u in range(6):face(key,[last[u],last[(u+1)%6],z],[(.21*i+.16*u/6,.89),(.21*i+.16*(u+1)/6,.89),(.21*i+.08,1)])
    for i in range(4):
        j=i*2
        r=[q[j],q[j+1],q[j+2],q[15-j],q[16-j],q[17-j]]
        p=np.mean([V[v] for v in r],axis=0)
        finger(r,Vector(p),(ax+e1*(i-1.5)*.091-e2*.12-e*.103).normalized(),e1,e2,i,15 if i<3 else 14.8,20,[57,64,58,48][i])
    slot=cut([r+r[:1] for r in palm],11,14,2,4)
    t=Vector(np.mean([V[v] for v in slot],axis=0))
    finger(offset(slot,3),t-e1*21-ax*4,(ax*.53-e1*.82-e2*.23).normalized(),e1*.6+ax*.79,e2,4,18,21,61)
dress()
