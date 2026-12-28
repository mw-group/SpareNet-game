"""Courier topology. Dimensions in mm. Build directly on the deformation cage."""
import numpy as np
from math import *
V=[]; W=[]; F=[]; UV=[]; M=[]; grp=[]
zones={}
def zone(key,x,y,w,h):
    zones[key]=(x,y,w,h)
zone('coat',5,5,541,382)
zone('legR',556,5,226,382)
zone('legL',792,5,227,382)
zone('head',5,397,573,205)
zone('sleeveR',588,397,210,278)
zone('sleeveL',808,397,211,278)
zone('cap',5,612,360,111)
zone('handL',375,612,203,101)
zone('handR',375,723,203,101)
zone('scarf',5,733,360,92)
zone('inside',5,835,360,94)
zone('pony',5,939,156,80)
zone('tail',171,939,194,80)
zone('pouch',375,834,236,131)
zone('lamp',588,685,168,116)
zone('glass',766,685,129,147)
zone('loop',905,685,114,50)
zone('bootR',621,842,193,177)
zone('bootL',824,842,195,177)
zone('soleR',905,745,114,38)
zone('soleL',905,793,114,38)
zone('crown',375,975,236,44)
zone('bagbase',588,811,168,13)
def mix(a,b,f):
    if f<=0:return {a:1.}
    if f>=1:return {b:1.}
    return {a:1-f,b:f}
def vert(p,w):
    V.append(tuple(p));W.append(w if type(w)==dict else {w:1.})
    return len(V)-1
def panel(idx,key,uv,split=True):
    x,y,w,h=zones[key]
    # shortest diagonal on bent strips
    if len(idx)==4 and split:
        a,b,c,d=np.array([V[i] for i in idx])
        if np.sum((a-c)**2)<=np.sum((b-d)**2):sub=((0,1,2),(0,2,3))
        else:sub=((0,1,3),(1,2,3))
        for k in sub:panel([idx[i] for i in k],key,[uv[i] for i in k])
        return
    F.append(tuple(idx)); UV.append([(x+u*w,y+v*h) for u,v in uv]);M.append(int(key=='glass'));grp.append(key)
def strip(a,b,key,va,vb,u=None,skip=(),start=0,n=None,span=(0,1)):
    n=n or len(a)
    u=u if u is not None else np.linspace(*span,n+1)
    for j in range(n):
        i=j+start
        if i%len(a) in skip:continue
        panel([a[i%len(a)],a[(i+1)%len(a)],b[(i+1)%len(b)],b[i%len(b)]],key,
              [(u[j],va),(u[j+1],va),(u[j+1],vb),(u[j],vb)])
def cap(row,key,box=(0,0,1,1),off=0):
    n=len(row);x,y,w,h=box
    uv=[(x+w*(.5+.5*sin(i*tau/n+off)),y+h*(.5-.5*cos(i*tau/n+off))) for i in range(n)]
    for i in range(1,n-1):panel([row[0],row[i],row[i+1]],key,[uv[0],uv[i],uv[i+1]])
def ring(n,rx,ry,z,w,x=0,y=0):
    return [vert((x+rx*sin(tau*i/n),y-ry*cos(tau*i/n),z),w) for i in range(n)]
def torso():
    global collar,waist,armholes,rear
    rows=[]
    # front and back depth independently shaped
    for k,(z,x,f,b,v) in enumerate([
        (1420,116,115,88,0),(1398,186,88,83,.055),(1345,190,119,99,.112),
        (1277,180,133,103,.18),(1220,171,126,102,.234),
        (1130,144,100,100,.332),(1072,138,98,99,.394),
        (1065,145,106,107,.405),(1017,148,113,111,.452),
        (1010,144,109,107,.466),(974,159,122,119,.503),(900,188,143,141,.581)]):
        row=[]
        for i in range(20):
            t=i*pi/10;d=abs(sin(t));xx=x*sin(t)
            zz=z+([-4,12,0,-11][k]*d**4 if k<4 else 0)
            w=mix('spine','chest',(z-1015)/150) if z>=1015 else mix('hips','spine',(z-937)/78)
            if k<=3 and d>.75:
                w=mix('chest','arm'+('R' if xx>0 else 'L'),[0,.39,.42,.17][k]*((d-.75)/.25)**.65)
            yy=-(f if cos(t)>0 else b)*cos(t)
            if k in [1,2,3] and i in (3,7,13,17):
                xx=copysign([0,140,153,148][k],xx)
                yy=copysign([0,51,76,67][k],yy)
            if k==1 and i in (4,5,6,14,15,16):yy*=1.52
            if k==2 and i in (4,5,6,14,15,16):row.append(-1);continue
            if k==4 and i in (8,9,10,11):zz-=39
            if k==0:zz-=18*cos(t)**2+15*cos(t)
            if 5<=k<=9 and i in (9,10):row.append(-1);continue
            row.append(vert((xx,yy,zz),w))
        if k:strip(rows[-1],row,'coat',pv,v,start=10,skip=[3,4,5,6,13,14,15,16] if k in (2,3) else (8,9,10) if 5<=k<=10 else [])
        rows.append(row);pv=v
    collar=rows[0];waist=rows[-1]
    rear=[rows[4][i] for i in (11,10,9,8)]+[rows[k][8] for k in range(5,10)]+[rows[10][i] for i in (8,9,10,11)]+[rows[k][11] for k in range(9,4,-1)]
    armholes={}
    for s in [-1,1]:
        armholes[s]=[rows[r][i*s%20] for r,i in ((2,3),(1,3),(1,4),(1,5),(1,6),(1,7),(2,7),(3,7),(3,6),(3,5),(3,4),(3,3))]
def skirtW(i,k):
    # split follow at center back, more travel at free edges
    side=min(i,20-i)
    blend=[1,1,1,1,1,1,.98,.91,.8,.68,.5][side]
    # ease the front points around the knee instead of carrying them straight up
    front=max(0,1-side/4)**.8
    rear=max(0,(side-5)/5)
    follow=[.39,.74,.904,.94,.95][k]
    follow-=max(0,1-abs(side-4)*.36)*[.07,.089,.145,.21,.225][k]
    follow+=rear*[.04,.067,.05,.043,.048][k]
    follow=follow+([.598,.865,.96,.99,1][k]-follow)*front**.72
    lower=[.093,.081,.20,.422,.48][k]*front
    sidebone='R' if i<=10 else 'L'
    return {'hips':1-follow,'leg'+sidebone:(follow-lower)*blend,'legL' if i<=10 else 'legR':(follow-lower)*(1-blend),'shin'+sidebone:lower}
def skirt():
    global crotch
    W[waist[0]]={'hips':.691,'legL':.155,'legR':.154}
    outer=[waist+[waist[0]]];vlist=[.581,.663,.776,.904,.989,1.]
    for k,(z,rx,ry,g) in enumerate([(825,207,163,.088),(727,231,181,.183),(609,247,191,.265),(526,262,206,.331),(515,261,205,.335)]):
        row=[]
        for i in range(21):
            j=min(i,20-i);s=1 if i<=10 else -1
            t=(j*pi/10+g*(1-j/10))
            fold=(1, -.75,.4,-1,.4,-.75, .95, -.8, .7, -.45, .66)[j]
            f=1+fold*(.014+.013*k)
            zz=z+[0,44,27,21,12,0,-9,24,-12,12,24][j]*(min((k+1)/4,1))**1.8
            q=max(0,1-j/3)
            row.append(vert((s*rx*sin(t)*f,-ry*cos(t)*f+4+k*2+q*[6,21,21,19,19][k],zz),skirtW(i,k)))
        # seam at center back
        a=outer[-1]
        strip(a,row,'coat',vlist[k],vlist[k+1],start=0,n=10,span=(.5,1))
        strip(a,row,'coat',vlist[k],vlist[k+1],start=10,n=10,span=(0,.5))
        outer.append(row)
    inner=[]
    for k in range(6):
        row=[]
        if k==0:
            row=ring(20,178,116,872,'hips')
            W[row[0]]=W[waist[0]]
            row+=[row[0]]
        else:
            for i in range(21):

                p=np.array(V[outer[k][i]])
                p[:2]*=[0,.923,.929,.93,.94,.94][k];p[2]+=[0,-5,0,0,2,4][k]
                if i in [0,20]:p[0]+=copysign(4,p[0])
                row.append(vert(p,skirtW(i,k-1)))
        inner.append(row)
        if k:
            strip(inner[k-1],row,'inside',.73*(k-1)/5,.73*k/5,n=20)
            for i in [0,20]:
                x=.5 if i else 0
                panel([outer[k-1][i],outer[k][i],row[i],inner[k-1][i]],'inside',[(x+.46*(k-1)/5,.894),(x+.46*k/5,.894),(x+.46*k/5,.99),(x+.46*(k-1)/5,.99)])
    strip(inner[-1],outer[-1],'inside',.73,.775,n=20)
    mid=vert((0,0,811),'hips')
    crotch={s:[inner[0][(i*s)%20] for i in range(11)]+[mid] for s in [-1,1]}
def legs(s):
    side='R' if s==1 else 'L';a='leg'+side;b='shin'+side;c='foot'+side
    base=crotch[s]; row=base[2:]+base[:2]
    # roll of trousers, knee, boot collar, shaft, ankle
    vs=[
        (812,91,74,79,0,.068),(764,91,80,89,1,.13),(663,96,67,68,2,.207),
        (552,99,64,67,-7,.302),(502,100,62,68,-12,.354),(473,100,60,62,-7,.39),
        (419,100,66,65,1,.447),(404,100,56,55,5,.468),
        (393,100,58,60,6,.481),(387,100,73,73,5,.493),(375,100,75,75,5,.511),
        (311,100,69,71,9,.596),(301,100,72,73,9,.609),(294,100,61,63,9,.625),
        (240,100,54,57,9,.703),(187,100,49,53,6,.776),(169,100,53,56,5,.8),
        (150,100,46,50,5,.831),(138,100,51,55,4,.847),(109,100,52,59,1,.90),
        (99,100,48,59,-2,.917),(88,100,49,66,-8,.94),(75,100,54,76,-17,1)]
    pv=0
    for k,(z,x,r,d,y,v) in enumerate(vs):
        if k in (1,5,8,10,12,14,16,18,20,21):continue
        rr=[]
        for i in range(10):
            t=i*pi/5
            w=mix('hips',a,.65 if k==0 else .91) if k<2 else mix(a,b,(563-z)/113) if z>172 else mix(b,c,(166-z)/82)
            offset=(5*sin(t+.4) if k in (5,6,7,15,16,17) else (-5*cos(t)+2*sin(2*t) if 8<=k<=13 else 0))
            if k==0:offset+=17*min(0,sin(t))
            rr.append(vert(((x+r*sin(t))*s,y-d*cos(t),z+offset),w))
        bridge(row,rr,'leg'+side,pv,v,9 if k==0 else 8,8)
        row=rr;pv=v
    pv=0
    for k,(z,x0,r,f,yback,v) in enumerate([(67,102,59,-146,61,.244),(56,104,62,-179,63,.43),(37,105,64,-188,65,.60),(29,105,63,-186,65,.69),(20,105,67,-191,69,.757),(10,105,67,-191,69,.904),(0,105,64,-187,67,1)]):
        rr=[]
        for i in range(10):
            t=tau*i/10
            yy=(yback+f)/2-(yback-f)/2*copysign(abs(cos(t))**.86,cos(t))
            xx=x0+r*copysign(abs(sin(t))**.68,sin(t))*(1+.105*cos(t))-.061*(yy+67)
            zz=z+(2*cos(t) if k<3 else (1 if k==6 and i in (3,9) else 0))
            rr.append(vert((xx*s,yy,zz),c))
        strip(row,rr,'boot'+side,pv,v,start=8)
        pv=v;row=rr
    cap(row,'sole'+side)
def bridge(a,b,key,va,vb,starta=0,startb=0,xs=(0,1)):
    n=len(a);m=len(b);i=j=0
    def pos(f):return xs[0]+(xs[1]-xs[0])*f
    while i<n or j<m:
        u=(i+1)/n;v=(j+1)/m
        ids=[a[(i+starta)%n]];uv=[(pos(i/n),va)]
        first=u<=v+.00001;second=v<=u+.00001
        if first:i+=1;ids.append(a[(i+starta)%n]);uv.append((pos(i/n),va))
        if second:ids.append(b[(j+1+startb)%m]);uv.append((pos((j+1)/m),vb))
        ids.append(b[(j+startb)%m]);uv.append((pos(j/m),vb))
        if second:j+=1
        panel(ids,key,uv)
def sleeve(s):
    side='R' if s==1 else 'L';a,b,c=['arm'+side,'fore'+side,'hand'+side]
    row=armholes[s];pv=0
    for k,(t,r,d,v) in enumerate([(41,72,72,.109),(113,66,65,.228),(240,54,58,.41),(280,51,54,.466),(302,57,54,.506),(330,53,56,.552),(373,59,58,.61),(475,46,48,.78),(486,54,56,.8),(541,55,56,.901),(551,50,51,.923),(550,32,34,.957),(568,28,29,1)]):
        rr=[]
        for i in range(10):
            th=i*tau/10
            xx=205+.574*t+.819*r*sin(th)
            y=-d*cos(th)-max(t-300,0)*.074
            z=1370-.819*t+.574*r*sin(th)
            if k==0:
                z+=14*max(0,sin(th))
                xx-=11*max(0,sin(th))
                y*=.956
            if k in (2,3,4,5):z+=7*sin(th*2+.9*k)
            w=mix('chest',a,.73+.25*sin(th)) if k==0 else mix(a,b,(t-241)/119) if t<470 else mix(b,c,(t-531)/71)
            rr.append(vert((s*xx,y,z),w))
        bridge(row,rr,'sleeve'+side,pv,v,9 if k==0 else 8,8)
        row=rr;pv=v
    hand(s,row,c)
def hand(s,row,c):
    key='hand'+c[-1]
    def p(x,d,y):
        return vert((s*(532+.534*d+.846*x),-20+y,903-.846*d+.534*x),c)
    # palm, thumb opening at inner edge. fingers share web edges
    pv=0
    for k,(dist,width,thick,v) in enumerate([(25,35,24,.16),(55,40,21,.34),(76,38,17,.47)]):
        rr=[]
        for i in range(10):
            t=tau*i/10
            if k==2:
                x=[9.5,28.5,38,38,19,0,-19,-38,-38,-19][i]
                y=[-16,-13,-8,11,16,18,16,11,-9,-16][i]
                if i==0:x=0
                if i==1:x=19
                d=dist-abs(x)*.18
            else:
                x=width*sin(t);y=-thick*cos(t);d=dist
            if s==1 and k>0:
                xx=556 if k==1 else 565
                zz=861 if k==1 else 841
                if k==1 and i==8:rr.append(-1);continue
                rr.append(vert((xx+x,-16+y*.88,zz+x*.152),c))
                continue
            if k==1 and i==8:rr.append(-1);continue
            rr.append(p(x,d,y))
        strip(row,rr,key,pv,v,start=2,span=(0,.682),skip=[7,8] if k>0 else [])
        if k==0:r1=rr
        if k==1:r2=rr
        pv=v;row=rr
    thumb=[r1[7],r1[8],r1[9],r2[9],row[9],row[8],row[7],r2[7]]
    for j,(x,d,y,w) in enumerate([(-46,51,-13,14),(-56,66,-20,11),(-61,78,-21,7)]):
        rr=[]
        for l in range(4):
            ud=-1 if l<2 else 1
            fb=1 if l in (0,3) else -1
            if s==1:
                a,b,h=[(517,-39,853),(532,-58,853),(558,-71,847)][j]
                rr.append(vert((a+w*ud*.14-fb*w*[.81,.79,.52][j],b+fb*w*[.48,-.27,-.76][j]+ud*w*.13,h-ud*w*.89-fb*w*.08),c))
            else:
                rr.append(p(x+ud*w*.43,d+ud*w*.88,y+fb*w*.82))
        bridge(thumb,rr,key,.01+j*.118,.01+(j+1)*.118,0,0,(.737,1))
        thumb=rr
    cap(thumb,key,(.765,.45,.18,.045))
    for j in range(4):
        ring0=[row[i%10] for i in [8+j,9+j,6-j,7-j]]
        prev=ring0
        length=([68,77,71,53][j] if s==-1 else [56,60,56,46][j])
        for k in range(4):
            rr=[]
            for l in range(4):
                sign=1 if l in (1,2) else -1; front=1 if l<2 else -1
                x=(j-1.5)*(19+(k+1)*(0 if s==1 else 1.44))+sign*[8.4,7.8,6.7,4.5][k]
                d=73-abs(j-1.5)*3
                if s==-1:
                    d+=length*[.363,.65,.91,1.025][k]
                    y=[-2,0,6,11][k]-front*[10,8.8,7,4.3][k]-(1.5-j)*3
                else:
                    yy=[-22,-41,-59,-61][k]-front*[10,4,-5,-5][k]
                    z=[820,813,824,834][k]+front*[3,9,6,4][k]+abs(j-1.5)*3
                    rr.append(vert((566+x+k*1.56-.84*j,yy,z),c))
                    continue
                rr.append(p(x,d,y))
            strip(prev,rr,key,.583+.063*k,.583+.063*(k+1),span=(j*.25,j*.25+.2))
            prev=rr
        cap(prev,key,(j*.25,.932,.14,.067))
def neck():
    global neckrow,scarfedge
    scr=[]
    row=collar;pv=1
    for k,(z,rx,ry,y,v) in enumerate([(1421,125,118,-11,.9),(1438,139,134,-11,.762),(1454,136,131,-12,.593),(1463,124,117,-12,.524),(1475,131,118,-11,.433),(1497,116,95,-10,.266),(1495,71,67,-14,.177),(1486,49,47,-14,.111),(1502,48,51,-17,0)]):
        n=16
        rr=[]
        for i in range(n):
            t=tau*i/n
            zz=z-([17,19,16,15,16,12,7,0,0][k])*cos(t)+[1,5,7,8,8,4,1,0,0][k]*sin(t+.25*k)
            w=mix('chest','neck',[.04,.06,.14,.2,.3,.41,.55,.77,.78][k]) if k<7 else mix('neck','head',.24 if k==7 else .62)
            rr.append(vert((rx*sin(t),y-ry*cos(t),zz),w))
        if k==1:strip(row,rr,'scarf',pv,v,start=8,skip=(1,2))
        else:bridge(row,rr,'scarf',pv,v,len(row)//2,n//2)
        scr.append(rr)
        row=rr;pv=v
    neckrow=row
    scarfedge=[scr[0][1],scr[1][1],scr[1][2],scr[1][3],scr[0][3],scr[0][2]]
# face cross sections at the height of each landmark in portrait.png
# cheek width at hairline, brow/nose, eye sockets, temple, side & back waves
profiles=[
 (729,35,-103,-102,-99,-92,-81,-57, 82,-16,53,64),
 (692,43,-114,-113,-110,-103,-89,-62, 79,-30,54,66),
 (642,56,-115,-114,-110,-98,-84,-52, 102,-33,82,90),
 (612,61,-120,-118,-114,-103,-84,-50, 109,-31,91,104),
 (582,65,-118,-115,-111,-104,-88,-50, 109,-24,97,113),
 (559,67,-138,-131,-113,-108,-91,-49, 116,-33,104,115),
 (536,69,-135,-122,-114,-110,-95,-50, 119,-38,110,120),
 (495,73,-119,-114,-111,-106,-92,-53, 123,-42,116,116),
 (452,72,-113,-108,-104,-102,-87,-57, 121,-36,115,111),
 (402,72,-118,-114,-111,-106,-90,-57, 112,-33,111,105),
 (352,78,-115,-115,-112,-107,-88,-55, 107,-31,104,98),
 (305,81,-111,-111,-109,-104,-87,-51, 101,-29,99,92)]
axis=[0,25,51,102,151,195,224,255,289,346,392,427,460,497,534]
hu=[.5-i/1068 for i in axis[:0:-1]]+[.5+i/1068 for i in axis]
def head():
    global hairline
    row=neckrow; pv=1;hr=[]
    for k,(yp,rx,cy,ny,fy,ey,ty,sy,hx,hy,by,hb) in enumerate(profiles):
        z=1760.42-(yp-6)*.347
        rr=[]
        half=[(rx*f,yy) for f,yy in zip([0,.132,.27,.527,.79,1.],[cy,ny,fy,ey,ty,sy])]
        # deep cheek surround, face-framing locks and rear silhouette
        curl=sin(k*.97+.25)
        half.extend([(rx+7,sy+2),(rx+14,sy-11+curl*8),(hx-12,hy-33),(hx,hy),(hx-2,hy+33),
                     (.82*hx,by*.63),(.56*hb,by*.899),(.29*hb,by*.965),(0,by)])
        for i in range(28):
            j=min(i,28-i)
            x,y=half[j]
            zz=z
            if j>5:zz+=sin(j*1.6+k*.38)*min(7,k+2)
            if k<2:zz-=min(j/6,1)*[5,6][k]
            if k==11:zz-=(j/14)*22+7
            if k==10:zz-=(j/14)*14+5
            if j in (7,8,9): x+=3*sin(k+i*.54)
            if k>=10:
                f=.47 if k==10 else .89
                x=x*(1-f)+f*101*sin(j*pi/14)
                y=y*(1-f)-f*(106*cos(j*pi/14)+10)
                zz=zz*(1-f)+(1645+12*(k-11)-9*(1-cos(j*pi/14)))*f
            if k==2 and i==14:rr.append(-1);continue
            rr.append(vert((x if i<=14 else -x,y,zz),'head'))
        v=(yp-305)/470
        if k:strip(row,rr,'head',pv,v,hu,start=14,skip=(13,14) if k in (2,3) else ())
        else:
            # graduated UV width around the jaw
            mark=len(UV)
            bridge(row,rr,'head',pv,v,8,14)
            for j in range(mark,len(UV)):
                for q,idx in enumerate(F[j]):
                    if idx in rr:
                        u=round((UV[j][q][0]-5)/573*28)
                        UV[j][q]=(5+573*hu[u],UV[j][q][1])
        pv=v;row=rr;hr.append(rr)
    hairline=[hr[r][i] for r,i in ((1,14),(1,13),(2,13),(3,13),(3,14),(3,15),(2,15),(1,15))]
    # rising band, broad projecting peak, sloping crown
    pv=1
    for k,(rx,f,b,zc,tilt,v) in enumerate([(106,120,97,1658,20,.929),(107,181,93,1652,8,.813),(108,180,94,1662,9,.736),(107,122,95,1683,18,.601),(122,139,105,1692,20,.498),(136,151,119,1711,19,.361),(126,136,112,1734,15,.221),(83,92,79,1751,8,0)]):
        n=20;rr=[]
        for i in range(n):
            t=i*tau/n;co=cos(t)
            y=-(f if co>0 else b)*co-6
            zz=zc-tilt*(1-co)/2
            if k in (1,2):
                proj=max(0,(co-.38)/.62)**.72
                y=-6-((120 if co>0 else b)*co+(f-120)*proj)
                zz=1665+9*(k-1)-18*(1-co)/2-11*proj
            rr.append(vert((rx*sin(t),y,zz),'head'))
        bridge(row,rr,'cap',pv,v,len(row)//2,10)
        row=rr;pv=v
    top=vert((0,-10,1760.42),'head')
    for i in range(20):
        def c(j):return (.5+.5*sin(j*pi/10),.5-.5*cos(j*pi/10))
        panel([row[i],row[(i+1)%20],top],'crown',[c(i),c(i+1),(.5,.5)])
def extra():
    # handbag with bevelled corners on deep leather bellow
    prev=None
    for k,(y,x,z,rad,v) in enumerate([(138,99,92,16,1),(186,105,97,23,.813),(205,96,89,17,.691)]):
        row=[vert((36+a,y-abs(a)*.00084*abs(a),1071+b-.032*a),mix('spine','chest',.44)) for a,b in [(-x+rad,z),(x-rad,z),(x,z-rad),(x,-z+rad),(x-rad,-z),(-x+rad,-z),(-x,-z+rad),(-x,z-rad)]]
        if k:strip(prev,row,'pouch',pv,v)
        else:bridge(rear,row,'bagbase',0,1)
        prev=row;pv=v
    def bu(id):
        x,y,z=V[id];return (.31-(x-36)*.0031,.301-(z-1071+.032*(x-36))*.00325)
    for i in range(1,7):
        ids=[row[0],row[i],row[i+1]];panel(ids,'pouch',[bu(i) for i in ids])
    # scarf end draping over coat
    for k,(x,y,z,r,d,v) in enumerate([(78,-129,1393,31,12,.105),(76,-141,1365,36,14,.23),(83,-146,1256,38,14,.68),(93,-132,1191,43,13,.942),(94,-130,1181,38,10,1)]):
        rr=[vert((x+a*r,y+b*d+a*5,z-7*a),'chest') for a,b in [(-1,0),(-.8,-.92),(.05,-1.22),(.87,-.95),(1,.18),(.76,.86),(-.74,.84)]]
        if k:
            for i in range(7):panel([row[i],row[(i+1)%7],rr[(i+1)%7],rr[i]],'tail',[(pv,i/7),(pv,(i+1)/7),(v,(i+1)/7),(v,i/7)])
        else:
            mark=len(F);bridge(scarfedge,rr,'tail',0,v)
            for j in range(mark,len(F)):
                UV[j]=[(171+(y-939)/80*194,939+(x-171)/194*80) for x,y in UV[j]]
        row=rr;pv=v
    cap(row,'pouch',(.674,.005,.27,.177))
    for k,(x,y,z,r,d,v) in enumerate([(0,102,1542,23,18,.082),(0,120,1528,30,23,.177),(2,158,1501,54,40,.404),(10,169,1462,45,31,.704),(-6,154,1428,26,23,.895),(-24,137,1420,11,11,1)]):
        rr=[vert((x+sin(i*pi/4)*r,y-cos(i*pi/4)*d*(.5 if k<2 else 1),z-cos(i*pi/4)*d*(.92 if k<2 else .28)),'head') for i in range(8)]
        if k:strip(row,rr,'pony',pv,v)
        else:strip(hairline,rr,'pony',0,v)
        row=rr;pv=v
    cap(row,'pouch',(.69,.38,.23,.115))
def lantern():
    # six lacquered stiles share edges with the six panes
    for k,(z,r,v) in enumerate([(473.31375,10,1),(481.6,17,.949),(489.7,16,.907),(503,43,.804),(509,50,.743),(515,56,.7),(523,55,.649),(526,45,.6),(528.1368,34.212,.552),(698.1658,34.212,.452),(700,48,.405),(706,55,.36),(714.5,55,.31),(720,47,.275),(743,20,.132),(749.6,24,.101),(759,16,.041),(768,8.3,0)]):
        rr=[]
        n=6 if r<=22 else 12
        for i in range(n):
            t=(i//2-.5)*pi/3+(1 if i%2 else -1)*(.123 if 7<=k<=10 else .19) if n==12 else (i-.5)*pi/3
            rx,ry=(33.9494/cos(.123),33.5006/cos(pi/6-.123)) if k in (8,9) else (r*.99162,r*1.038)
            cx,cy=(559.95288,-49.9994) if k in (8,9) else (560.00862,-50.40799)
            rr.append(vert((cx+sin(t)*rx,cy-cos(t)*ry,z),'lamp'))
        if k==0:cap(rr,'pouch',(.692,.246,.25,.069))
        elif k==9:
            for i in range(12):
                g=i%2==1;u=i//2
                x0,x1=(u%3/3+.032,(u%3+1)/3-.032) if g else (i/12,(i+1)/12)
                y0,y1=(u//3*.5+.031,(u//3+1)*.5-.031) if g else (v,pv)
                panel([row[i],row[(i+1)%12],rr[(i+1)%12],rr[i]],'glass' if g else 'lamp',[(x0,y1),(x1,y1),(x1,y0),(x0,y0)])
        else:bridge(row,rr,'lamp',pv,v)
        row=rr;pv=v
    cap(row,'pouch',(.69,.56,.23,.058))
    loops=[]
    # route handle into the outside edges of the grip
    pts=[(527,-43,821),(517,-48,811),(522,-50,803),(527,-50,787),(541,-50,776),(559,-50,772.9),(577,-50,776),(594,-50,783),(603,-49,791),(609,-47,801),(609,-41,811),(607.5,-37,824.3)]
    for i,(x,y,z) in enumerate(pts):
        dx,_,dz=np.subtract(pts[min(i+1,len(pts)-1)],pts[max(0,i-1)])
        th=atan2(dz,dx)
        mixval=[1,.83,.56,.38,.18,0,0,.51,.73,.93,.96,1][i]
        rr=[]
        for j in range(4):
            a=(j+.5)*pi/2
            rr.append(vert((x-sin(th)*6.9*cos(a),y+6.9*sin(a),z+cos(th)*6.9*cos(a)),mix('lamp','handR',mixval)))
        loops.append(rr)
    global loopsR
    loopsR=[loops[0],loops[-1]]
    for i in range(len(loops)-1):strip(loops[i],loops[i+1],'loop',i/(len(loops)-1),(i+1)/(len(loops)-1),span=(.17,.83))
def build():
    torso();skirt()
    for s in [-1,1]:legs(s);sleeve(s)
    neck();head();extra();lantern()
    assert all(i>=0 for f in F for i in f)
    # The tips close at the knuckles.
    cap(loopsR[0],'loop',(.0,.01,.09,.98))
    cap(loopsR[1],'loop',(.91,.01,.09,.98))
    # round the shoulder and control pinching when reaching across torso
    adj=[set() for i in V]
    for tri in F:
        for i in tri:adj[i].update(set(tri)-{i})
    for k in range(3):
        points=np.array(V,dtype=float)
        for i,(x,y,z) in enumerate(points):
            if abs(x)<130 or z<1228 or z>1416 or y>88:continue
            side='R' if x>=0 else 'L'
            h=np.mean(points[sorted(adj[i])],axis=0)
            amount=.34 if k==0 else .214
            V[i]=tuple(points[i]+(h-points[i])*amount)
            if z>1244:
                bone='arm'+side
                a=W[i].get(bone,0);b=np.mean([W[p].get(bone,0) for p in adj[i]])
                W[i]=mix('chest',bone,.6*a+.4*b)
    
    # Soften the base of the thumbs, leave webs intact.
    hoop_ids=set(i for g,face in enumerate(F) if grp[g]=='loop' for i in face)
    for rep in range(2):
        pos=np.asarray(V)
        for i,(x,y,z) in enumerate(pos):
            if z<790 or z>891 or abs(x)<480:continue
            if W[i].get('handR',0)+W[i].get('handL',0)<.98:continue
            if i in hoop_ids:continue
            amount=.36 if z>843 and abs(x)<540 else .078
            V[i]=tuple((1-amount)*pos[i]+amount*np.mean(pos[sorted(adj[i])],axis=0))
    # Prevent slivers at the nose, brim and rounded hem.
    p=np.array(V,float)
    edges=np.array([(i,j) for i in range(len(p)) for j in adj[i] if i<j])
    for step in range(30):
        a,b=edges.T; d=p[a]-p[b]; lengths=np.linalg.norm(d,axis=1)
        mask=lengths<8.04
        if not mask.any():break
        delta=d[mask]*(.48*(8.05/lengths[mask,None]-1.))
        np.add.at(p,a[mask],delta);np.add.at(p,b[mask],-delta)
    V[:]=list(map(tuple,p))
if __name__=='__main__':
    build()
    from collections import Counter
    c=Counter(tuple(sorted((f[i-1],f[i]))) for f in F for i in range(3))
    print(len(V),len(F),Counter(c.values()),len(set(range(len(V)))-set(sum((list(f) for f in F),[]))))
    for (i,j),n in c.items():
        if n!=2:print(i,j,n,np.round(V[i],1))
