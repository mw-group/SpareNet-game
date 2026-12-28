"""Tailored quad strips. Each strip owns a measured cloth pattern, or chart, for painting."""
from math import sin,cos,sqrt,pi,exp,copysign,atan2
import numpy as np
from collections import defaultdict
P=[]; W=[]; F=[]; sizes={}
def v(p,w):
    P.append(tuple(p)); W.append({w:1} if type(w)==str else w)
    return len(P)-1
def mk(name,w,h):
    sizes[name]=(w,h)
    return name
def face(name,ids,uv):
    F.append((name,tuple(ids),tuple(uv)))
def op(r): return r+[r[0]]
def part(r,a,b):return [r[i%len(r)] for i in range(a,b+1)]
def stitch(name,A,B,y,z,j=0,skip=(),wrap=True,ua=None,ub=None):
    if wrap:A=op(A);B=op(B)
    n=len(A)-1;m=len(B)-1
    ua=ua if ua is not None else [i/n for i in range(n+1)]
    ub=ub if ub is not None else [i/m for i in range(m+1)]
    a=b=0
    while a<n or b<m:
        left=(a+1)/n if a<n else 99;right=(b+1)/m if b<m else 99
        da=left-right<.45/max(n,m); db=right-left<.45/max(n,m)
        ids=[A[a]];uv=[(ua[a],y,j)]
        if da: ids.append(A[a+1]);uv.append((ua[a+1],y,j))
        if db: ids.append(B[b+1]);uv.append((ub[b+1],z,j+1))
        ids.append(B[b]);uv.append((ub[b],z,j+1))
        if a not in skip:face(name,ids,uv)
        a+=da;b+=db
def strip(name,rows,t=None,skip={},wrap=True,cap=None):
    if t is None:t=list(range(len(rows)+(cap!=None)))
    for i,(a,b) in enumerate(zip(rows,rows[1:])):
        stitch(name,a,b,t[i]/t[-1],t[i+1]/t[-1],i,skip.get(i,()),wrap)
    if cap!=None:
        R=rows[-1]; n=len(R); j=len(rows)-1
        for i in range(n):
            face(name,(R[i],R[(i+1)%n],cap),((i/n,t[-2]/t[-1],j),((i+1)/n,t[-2]/t[-1],j),((i+.5)/n,1,j+1)))
def hole(rows,x,y,w,h):
    return (part(rows[y],x,x+w-1)+[r[(x+w)%len(r)] for r in rows[y:y+h]]+
            part(rows[y+h],x+1,x+w)[::-1]+[r[x%len(r)] for r in rows[y+1:y+h+1][::-1]])
def ss(x):return min(1,max(0,x))
def powr(x,p):return copysign(abs(x)**p,x)
def mix(a,b,t):return a+(b-a)*t
def ga(x):return exp(-x*x)
def blend(a,b,t):return {a:1-t,b:t}
def rot(r,i):return r[i:]+r[:i]
def limb(s,l):return l+('R' if s>0 else 'L')
def trunk():
    # Jacket and waist, fitted over baggy breeches. Angles start at the centre front.
    profiles=[
    (.331,.224,.149),(.364,.256,.184),(.364,.300,.227),(.383,.308,.235),(.429,.292,.224),
    (.511,.259,.203),(.580,.23,.182),(.589,.235,.187),(.619,.227,.180),(.632,.214,.171),
    (.695,.201,.169),(.741,.210,.175),(.784,.231,.168),(.837,.219,.143),(.850,.157,.113),
    (.881,.143,.106),(.886,.151,.122),(.916,.141,.113),(.934,.124,.105),(.936,.090,.083),(.958,.094,.084)]
    rows=[]
    for j,(z,rx,ry) in enumerate(profiles):
        row=[]
        for i in range(24):
            a=i*pi/12
            f=max(cos(a),0); bk=max(-cos(a),0);side=abs(sin(a))
            pleat=(.6*cos(10*a+.5)+.4*cos(7*a-.4))
            relief=pleat*[0,0,.011,.013,.012,.010,.004,0,0,0,.004,.001,0,0,0,0,0,0,0,0,0][j]
            x=(rx+relief)*sin(a);y=-(ry+relief)*cos(a)
            zz=z
            if j in (1,2,3,4,5):
                zz+=(-.022*(f**6)+.006*pleat+.004*bk)*[0,.45,1,1,.7,.25][j]
                y-=.015*f**6
            if 6<=j<=9: zz-=.009*f**4
            if 10<=j<=14:
                zz+=([.005,.005,.012,.013,-.002][j-10])*side**5
                if j==13:x+=.013*sin(a)**5
            if 15<=j<=18:
                zz+=.006*sin(a-.4)-.008*f**5
                y-=.018*f
            chest=ss((zz-.387)/.289)
            leg=ss((.463-zz)/.234)*ss((abs(x)+.025)/.155)
            if j<=6:leg=mix(leg,[.60,.52,.49,.44,.29,.07,0][j],f**1.65)
            if j==0:leg=.51
            arm=ss((side-.78)*2)*ss((zz-.675)/.104)*ss((.884-zz)/.05)
            w={'hips':(1-chest)*(1-leg),'chest':chest*(1-arm),limb(1 if x>0 else -1,'leg'):leg,limb(1 if x>0 else -1,'arm'):arm*chest}
            if i==0 and j<=6:w={"hips":(1-chest)*(1-leg),"chest":chest,"legL":.5*leg,"legR":.5*leg}
            w["hips"]=max(0.,1.-sum(t for b,t in w.items() if b!="hips"))
            if j>=16:w=blend("chest","head",[.22,.38,.49,.62,.78][j-16])
            row.append(v((x,y,zz),w))
        rows.append(row)
    # Open armholes, sash knot and neckerchief.
    for side,off in [('bib',-6),('coat',6)]:
        skip={j:{0,1,10,11} for j in [10,11,12]}
        if side=='bib':skip[15]=skip[16]={6,7}
        else:skip[6]=skip[7]={5,6}
        strip(mk(side,390,301),[part(r,off,off+12) for r in rows],
             [0,14,30,39,62,100,128,134,149,155,171,196,223,248,271,276,282,295,304,313,325],skip,False)
    ties(rows)
    for s in [1,-1]:
        sleeve(s,rows)
    legs(rows[0])
    return rows[-1]
def legs(base):
    crotch=v((0,.007,.288),{'hips':.63,'legL':.185,'legR':.185})
    for s in [1,-1]:
        bone=limb(s,'leg')
        rows=[[base[s*i%24] for i in range(13)]+[crotch]]
        # Re-space top edge of the bifurcation below the apron.
        for k in range(13):
            p=rows[0][k]
            a=(k-2.5)*pi/7
            P[p]=(s*(.119+.112*sin(a)) if k not in (0,12) else 0,
                -.139*cos(a) if k not in (0,12) else (-.076 if k==0 else .076),.325 if k in (0,12) else .337)
        # full calf, rolled hem, ankle, apron-toed deck shoes
        prof=[(.294,.107,.118,0),(.258,.116,.117,.007),(.218,.108,.106,.005),
             (.201,.087,.092,0),(.191,.091,.089,0),(.164,.087,.084,0),(.157,.064,.066,0),
             (.127,.063,.065,0),(.133,.083,.087,-.005),(.113,.094,.121,-.03),
             (.087,.102,.14,-.047),(.062,.108,.148,-.050),(.041,.108,.15,-.050),(.032,.111,.152,-.050),(.009,.111,.152,-.050),(0,.102,.142,-.050)]
        for j,(z,rx,ry,y0) in enumerate(prof):
            r=[]
            for i in range(14):
                a=(i-2.5)*pi/7; f=cos(a); sp=sin(a)
                e=.82 if j>=9 else 1.
                dr=.005*sin(4*a+j*1.3) if j in (1,2,3) else 0
                y=y0-(ry+dr)*powr(f,e)
                x=(.122+(.010 if j>3 else .006)+(rx+dr)*powr(sp,e))
                if j>=8:
                    x-=.075*y
                elif j in (0,1,2) and sp<-.72:
                    x+=[-.003,.011,.009][j]*(-sp)**5
                zz=z
                if j in (0,1):zz-=.030*max(0,-sp)**5*(1-.8*j)
                if 2<=j<=5:zz+=.005*sin(2*a+.35)
                if 7<=j<=10:zz+=[.009,.015,.012,.005][j-7]*cos(a*2)+.007*f
                r.append(v((s*x,y,zz),blend('hips',bone,[.587,.85,1][min(j,2)])))
            rows.append(r)
        strip(mk(bone,235,184),[rot(r,10) for r in rows],[0,18,39,57,70,75,87,96,109,119,137,151,163,170,174,182,187])
        mid=v((s*.135,-.050,0),bone)
        r=rows[-1]
        for i in range(14):
            ids=[r[i],r[(i+1)%14],mid]
            face(mk('sole'+bone,67,91),ids,[(.5+(P[k][0]*s-.135)/.24,.5+(P[k][1]+.050)/.304,0) for k in ids])
def sleeve(s,tor):
    b=limb(s,'arm')
    # Shoulder socket, loop starts at the centre of the underarm.
    ring=rot(hole(tor,s*6-2,10,4,3),2)
    if s<0:ring=ring[:1]+ring[:0:-1]
    # parameter around the arm from the underarm, through back, towards the outside
    def local(d,e,h):
        roll=.53*ss((d-.331)/.087)
        e,h=e*cos(roll)+h*sin(roll),-e*sin(roll)+h*cos(roll)
        d*=.95
        e*=.81
        h*=.90
        return (s*(.220+.520*d+.873*e+.033*ga((d-.164)/.10)),h-.30*d,.8-.87*d+.49*e-.21*h)
    rows=[ring]
    for j,(d,re,rh) in enumerate([(.084,.083,.104),(.145,.079,.093),(.208,.081,.090),
                (.241,.081,.089),(.250,.092,.098),(.266,.094,.10),(.309,.091,.097),
                (.320,.082,.087),(.316,.058,.063),(.355,.048,.052),(.379,.047,.055),
                (.407,.050,.068),(.430,.043,.069),(.452,.034,.064)]):
        row=[]
        for i in range(12):
            a=i*pi/6
            off=.006*sin(3*a+.4) if j in (1,2,3) else 0
            e=-(re+off)*cos(a)
            h=(rh+off)*sin(a)
            dd=d
            if j==0:dd+=.018*cos(a)
            if j>=9:e-=.009*(j-9)/4
            if j==13:
                h=[0,.032,.059,.073,.059,.032,0,-.032,-.059,-.073,-.059,-.032][i]
                e+=[0,0,-.006,0,.006,0,0,0,.006,0,-.006,0][i]
                dd-=.012*sin(a)**2
            if j==0 and i in (9,10):h-=.005
            if j==0:e-=.008*ga((i-10)/1.23)
            row.append(v(local(dd,e,h),blend('chest',b,[.40+.091*ga((i-9)/1.35),.62,.73,.77,.785,.80,.838,.85,.86,.908,.965,1][min(j,11)])))
        rows.append(row)
    # Thumb comes off a window on the forward surface.
    strip(mk(b,198,212),rows,[0,37,63,89,104,110,117,136,141,152,168,178,190,203,212],{11:{8,9},12:{8,9}})
    H=hole(rows,8,11,2,2)
    # ring order from dorsal to palm near wrist
    thumb=[H]
    for d,e,h,rad in [(.411,-.029,-.075,.026),(.43,-.046,-.086,.023),(.453,-.051,-.091,.018)]:
        rr=[]
        for i in range(8):
            a=pi/4-i*pi/4
            tilt=ss((d-.406)/.049)*1.06
            da=rad*cos(a);db=rad*sin(a);into=da*sin(tilt)
            rr.append(v(local(d-da*cos(tilt),e+db*.82-into*.57,h-db*.57-into*.82),b))
        thumb.append(rr)
    strip(mk('thumb'+b,60,45),thumb,[0,22,33,40,46],cap=v(local(.466,-.053,-.092),b))
    R=rows[-1]
    mid=[v(local(.442 if k else .452,-.009,k*.033),b) for k in (-1,0,1)]
    roots=[[R[9],R[8],R[7],mid[0],R[11],R[10]],[mid[0],R[7],R[6],mid[1],R[0],R[11]],
           [mid[1],R[6],R[5],mid[2],R[1],R[0]],[mid[2],R[5],R[4],R[3],R[2],R[1]]]
    for k,r in enumerate(roots):
        h=(k-1.5)*.034; length=[.513,.521,.513,.495][k]; rings=[r]
        for d,e,ry,re in [(.468-.005*abs(k-1.5),-.010,.016,.024),(length-.009,-.019,.014,.018)]:
            rings.append([v(local(d+re*.28*sin(i*pi/3),e+re*sin(i*pi/3),h*1.06-ry*cos(i*pi/3)),b) for i in range(6)])
        strip(mk('digit'+str(k)+b,40,34),rings,[0,15,29,36],cap=v(local(length,-.023,h*1.06),b))
def ties(rows):
    # Neckerchief and belt knots are raised out of open panels.
    for front in (True,False):
        if front:
            start=hole(rows,0,15,2,2); x,y,z=.057,-.145,.88; r=.040; w='chest'
        else:
            start=hole(rows,11,6,2,2);x,y,z=0,.188,.603;r=.034;w=blend('chest','hips',.07)
        rings=[start]
        for off,scale in [(.013,1),(.032,.85),(.043,.56)]:
            ring=[]
            for i in range(8):
                a=pi*(i-1)/4
                ring.append(v((x+(1 if front else -1)*r*scale*sin(a),y+(-off if front else off),z-r*.96*scale*cos(a)),w))
            rings.append(ring)
        strip(mk('knot'+str(int(front)),93,43),rings,[0,24,34,40,46],skip={1:{2,3,6,7}},cap=v((x,y+(-.047 if front else .047),z),w))
        for side in [1,-1]:
            sign=side if front else -side
            petal=[hole(rings,2 if side>0 else 6,1,2,1)]
            if front and sign<0:
                profile=[(.012,-.196,.847,.026,.013),(-.010,-.206,.819,.031,.014),(-.027,-.207,.793,.019,.010)]
                end=(-.042,-.205,.770)
                slope=.80
            elif front:
                profile=[(.110,-.164,.855,.024,.014),(.139,-.148,.837,.029,.015),(.169,-.132,.811,.016,.011)]
                end=(.184,-.120,.79)
                slope=.59
            else:
                profile=[(.045*sign,.227,.588,.027,.016),(.078*sign,.241,.568,.041,.022),(.108*sign,.247,.542,.042,.016)]
                end=(.116*sign,.246,.533)
                slope=.58
            for X,Y,Z,rw,rh in profile:
                rr=[]
                for i in range(6):
                    a=(i-1)*pi/3
                    vertical=side*sin(a)*rw
                    rr.append(v((X+sign*slope*vertical,Y+(1 if front else -1)*rh*cos(a),Z+.845*vertical),w))
                petal.append(rr)
            strip(mk('tie'+str(int(front))+str(sign),60,54),petal,[0,20,38,54,65],cap=v(end,w))
def head(neck):
    # Face from jaw undercut to hairline. Cheeks full below eye line.
    rows=[part(neck,-6,6)]
    A=[0,.126,.265,.412,.592,.791,1.038,1.292,pi/2]
    prof=[(.953,.173,.171),(.981,.241,.246),(1.030,.296,.291),
          (1.080,.318,.309),(1.116,.320,.314),(1.156,.318,.314),
          (1.219,.315,.305),(1.275,.314,.299),(1.335,.309,.296)]
    for j,(z,rx,ry) in enumerate(prof,1):
        ring=[]
        for i in range(-8,9):
            a=A[abs(i)]*(-1 if i<0 else 1)
            x=rx*sin(a)
            y=-ry*max(0,cos(a))**.82
            y+=.005-.017*ga((z-1.09)/.054)*ga((abs(x)-.20)/.079)
            y-=.007*ga(x/.13)*ga((z-1.03)/.07)
            zz=z-.009*cos(a)**4*ga((z-.97)/.045)
            if j==9:
                zz=[1.32,1.349,1.375,1.391,1.371,1.336,1.318,1.297,1.24][i] if i>=0 else [0,1.316,1.32,1.328,1.329,1.326,1.315,1.298,1.24][-i]
            if j==8:zz-=.062*(abs(i)/8)**3
            if j==7:zz-=.037*(abs(i)/8)**3
            ring.append(v((x,y,zz),blend('chest','head',.92) if j==1 else 'head'))
        rows.append(ring)
    skip={0:set(),3:{0,1,14,15},4:{0,1,7,8,14,15},5:{0,1,7,8,14,15}}
    strip(mk('face',486,247),rows,[0,31,63,93,117,136,155,183,211,247],skip,False)
    nose=[hole(rows,7,4,2,2)]
    for y,w,h in [(-.327,.034,.024),(-.345,.026,.019),(-.352,.017,.012)]:
        nose.append([v((w*sin((i-1)*pi/4),y,1.114-h*cos((i-1)*pi/4)),'head') for i in range(8)])
    strip(mk('nose',98,44),nose,[0,13,25,31,40],cap=v((0,-.356,1.114),'head'))
    for s in (-1,1):
        root=hole(rows,14 if s>0 else 0,3,2,3)
        if s<0:root=rot(root[::-1],7)
        ears=[root]
        for x,y,w,h in [(.327,-.073,.056,.065),(.337,-.106,.053,.062),(.336,-.135,.045,.051),(.335,-.142,.033,.038),(.334,-.128,.022,.026)]:
            rr=[]
            for i in range(10):
                a=(i-1)*pi/5
                rr.append(v((s*(x+w*sin(a)+.007*-cos(a)),y+.74*w*sin(a),1.093-h*cos(a)),'head'))
            ears.append(rr)
        strip(mk('ear'+str(s),131,71),ears,[0,23,36,48,56,64,76],cap=v((s*.334,-.126,1.091),'head'))
    # Rear locks in two tiers, with a little twist.
    rear=[part(neck,6,18)]
    for j,(z,r,d) in enumerate([(.951,.186,.168),(.968,.245,.213),(.985,.30,.276),(1.06,.333,.315),(1.125,.345,.353),(1.17,.339,.351),
                                 (1.182,.366,.387),(1.201,.381,.396),(1.236,.382,.396),(1.284,.354,.370),(1.340,.323,.339)],1):
        R=[rows[j][-1] if j<=9 else None]
        for i in range(25):
            if i in (0,24) and j<=9:
                if i==24:R.append(rows[j][0])
                continue
            a=pi*i/24;mid=sin(a)**.4
            phase=pi*i/2
            curl=cos(phase)
            bend=.11*sin((j-3)*.65)*mid if j<=6 else .10*sin((j-7)*.68)*mid
            a+=bend
            depth=[0,.006,.020,.019,.017,.012,.008,.017,.023,.021,.014,.008][j]
            dist=depth*(-curl)*(.5+.5*mid)
            zz=z+.009*sin(a*5)*mid
            if j<=3:zz+=.012*curl*mid
            if 6<=j<=9:zz+=[.018,.027,.028,.022][j-6]*curl*mid
            if j in (7,8,9):
                zz+=[.030,.038,.05][j-7]*ga((min(i,24-i)-2)/1.24)
                dist+=.044*ga((min(i,24-i)-2)/1.28)
            xx=(r+dist)*cos(a)
            yy=(d+dist)*sin(a)
            p=v((xx,yy,zz),'head')
            if i==0:R[0]=p
            else:R.append(p)
        rear.append(R)
    strip(mk('nape',435,185),rear,[0,26,45,69,93,114,126,140,149,160,179,203],wrap=False)
    # Swept forelocks. Each crest is drawn from tip to crown.
    # Lower contour from left temple across the brow to right temple.
    knots=[(-.309,0,1.24),(-.362,-.059,1.203),(-.407,-.113,1.257),(-.346,-.146,1.201),
           (-.291,-.172,1.222),(-.328,-.20,1.233),(-.368,-.226,1.26),(-.303,-.244,1.248),
           (-.247,-.247,1.25),(-.232,-.298,1.248),(-.27,-.335,1.266),(-.190,-.338,1.25),
           (-.118,-.321,1.29),(-.098,-.347,1.294),(-.126,-.365,1.275),(-.042,-.357,1.279),
           (.034,-.331,1.309),(.111,-.309,1.332),(.177,-.294,1.311),(.208,-.281,1.275),
           (.247,-.247,1.253),(.30,-.225,1.218),(.389,-.176,1.233),(.38,-.096,1.222),(.309,0,1.24)]
    # A little asymmetric parting above the right eyebrow
    fringe=[rows[9]]
    for j,t in enumerate([0,.24,.58,.85,1]):
        rr=[rows[9][0] if j==0 else (rear[10][-1] if j<=2 else rear[11][-1])]
        for i,(x,y,z) in enumerate(knots[1:-1],1):
            # Sweep roots towards the part while leaving space between the turned tips.
            angle=[-90,-82,-75,-69,-62,-56,-52,-46,-41,-35,-31,-25,-19,-14,-11,-3,6,19,29,37,46,55,63,75,90][i]*pi/180
            radius=max(.349,min(.401,sqrt(x*x+y*y)))
            x=radius*sin(angle); y=-radius*cos(angle)
            a=(i-12)*pi/24
            a+=.149*cos(a)**2
            at=1.338+.101*cos(a)+.017*sin(a)
            fold=-cos(i*pi/2)
            if 16<=i<=20:fold=-cos((i-17)*pi/2)
            add=[0,.034,.034,.014,0][j]*(.87+.61*fold)
            X=mix(x,.341*sin(a),t)+add*sin(a)
            Y=mix(y,-.345*cos(a),t)-add*cos(a)
            Z=mix(z,at,t)
            rr.append(v((X,Y,Z),'head'))
        rr.append(rows[9][-1] if j==0 else (rear[10][0] if j<=2 else rear[11][0]))
        fringe.append(rr)
    # Cut collapsed boundary cells at the temples into triangles.
    for j,(ra,rb) in enumerate(zip(fringe,fringe[1:])):
        ts=[0,.22,.42,.70,.89,1]
        stitch('fringe',ra,rb,ts[j],ts[j+1],j,wrap=False)
    mk('fringe',480,119)
    band=fringe[-1][:-1]+rear[-1][:-1]
    toque(band)
def toque(base):
    # Pleated crown, accentuating the middle puff.
    rows=[base]
    for j,(z,rx,ry,pleat,h) in enumerate([
      (1.397,.35,.353,0,.050),(1.416,.354,.354,0,.049),(1.492,.345,.348,0,.039),
      (1.506,.342,.346,0,.039),(1.508,.367,.363,.008,.038),
      (1.539,.405,.394,.017,.033),(1.592,.425,.407,.024,.027),
      (1.65,.410,.390,.023,.018),(1.703,.36,.348,.022,.011),
      (1.735,.282,.276,.018,.009),(1.753,.174,.175,.009,.005),(1.76,.088,.087,.004,.002)]):
        r=[]
        n=48 if j<=9 else (24 if j==10 else 12)
        for i in range(n):
            a=(i/n-.25)*pi*2
            c=cos(a);s=sin(a)
            f=cos(12*a)
            az=a+.042*sin(a*3+.4)+.014*cos(a*5+j*.3)
            depth=pleat*(f+.39*cos(3*a)+.25*sin(a*5))
            xx=(rx+depth)*sin(az)-.013*ss((j-4)/5)
            yy=-(ry+depth)*cos(az)+.018*ss((j-2)/8)
            zz=z+h*c+.015*s*(1-j/13)
            if j>=4:zz+=pleat*(-.48*f+.30*sin(5*a+.7))*(1 if j<7 else -.76)+.016*ga(a/.41)*ga((j-8)/2)
            r.append(v((xx,yy,zz),'head'))
        rows.append(r)
    cap=v((-.009,.02,1.763),'head')
    for r in [*rows[4:],[cap]]:
        for i in r:
            x,y,z=P[i];P[i]=(x,y,min(z,1.769))
    P[cap]=(-.009,.02,1.77197265625)
    strip(mk('toque',704,222),[rot(r,3*len(r)//4) for r in rows],[0,8,17,42,49,58,74,93,112,134,157,181,206,231],cap=cap)
def create():
    head(trunk())
    for i,(x,y,z) in enumerate(P):
        if z>.93:
            P[i]=(x*.965,y,z+.031*ss((z-.93)/.11)*ss((1.49-z)/.27))
    # Round out the seams and planes along the jaw, crown, sleeves and the ends of the locks.
    neighbors=defaultdict(set);regions=defaultdict(set)
    for n,f,uv in F:
        for i,j in zip(f,f[1:]+f[:1]):
            if i!=j:neighbors[i].add(j);neighbors[j].add(i)
            regions[i].add(n)
    for step in range(2):
        cp=list(P)
        for i,r in regions.items():
            x,y,z=cp[i]
            k=0
            if 'fringe' in r:k=.29
            if 'nape' in r:k=.23
            if 'face' in r and z<1.091:k=.27
            if 'toque' in r and z>=1.53:k=.14
            if 'toque' in r and len(r)>1:k=.29
            if 'nose' in r or any(q.startswith('ear') for q in r):k=0.
            if any(q.startswith('arm') for q in r) and z>.67:k=.21
            if r=={'bib'} or r=={'coat'}:
                if .730<z<.86:k=.16
            if k and z<1.76:
                mean=np.mean([cp[j] for j in neighbors[i]],axis=0)
                P[i]=tuple(np.array(cp[i])*(1-k)+mean*k)
    # Weld repeated endpoints along the tucked edges of fringe strips.
    ids=sorted({i for name,f,u in F for i in f})
    tab={x:j for j,x in enumerate(ids)}
    fs=[]
    for name,f,u in F:
        k=[i for i in range(len(f)) if f[i]!=f[i-1]]
        if len(k)<3:continue
        fs.append((name,[tab[f[i]] for i in k],[u[i] for i in k]))
    return np.array([P[i] for i in ids]),[W[i] for i in ids],fs,sizes
if __name__=='__main__':
    p,w,f,d=create()
    print(len(p),sum(len(r)-2 for _,r,_ in f),sum((w+11)*(h+11) for w,h in d.values()))
    edges=defaultdict(list)
    for n,r,_ in f:
        for i,j in zip(r,r[1:]+r[:1]):edges[tuple(sorted([i,j]))].append(n)
    print('nonmanifold',[(e,n) for e,n in edges.items() if len(n)!=2][:40])
