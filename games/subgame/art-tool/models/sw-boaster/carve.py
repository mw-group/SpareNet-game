"""Hand laid out sections. Dimensions below are millimetres."""
from puppet import *
from math import pi
from collections import Counter
def wt(a,b,f):
    return {a:1-f,b:f}
def bodyw(z):
    if z<1180:return wt('hips','spine',smooth((z-1000)/158))
    if z<1490:return wt('spine','chest',smooth((z-1190)/157))
    if z<1555:return wt('chest','neck',smooth((z-1490)/63))
    return wt('neck','head',smooth((z-1554)/46))
class Skin:
    def __init__(self):
        self.V=[];self.W=[];self.F=[];self.U=[];self.tags=[];self.tiles={}
    def vert(self,p,w):
        if type(w)==str:w={w:1}
        self.W.append({k:u for k,u in w.items() if u>1.e-7})
        self.V.append(np.asarray(p,float)*.001)
        return len(self.V)-1
    def tile(self,tag,w,h):
        self.tiles[tag]=(w,h)
        return tag
    def face(self,verts,tag,uv):
        # split on the less stretched diagonal
        if len(verts)>3:
            if len(verts)==4 and norm(self.V[verts[0]]-self.V[verts[2]])>norm(self.V[verts[1]]-self.V[verts[3]])*1.08:
                verts=verts[1:]+verts[:1];uv=uv[1:]+uv[:1]
            for i in range(1,len(verts)-1):
                self.face([verts[0],verts[i],verts[i+1]],tag,[uv[0],uv[i],uv[i+1]])
            return
        self.F.append(tuple(verts));self.tags.append(tag);self.U.append(uv)
    def band(self,a,b,tag,top,bot,start=0,count=None,skip=(),span=(0,1)):
        n=len(a)
        if count is None:count=n
        def u(i):return mix(*span,i/count)
        for j in range(count):
            i=(start+j)%n;k=(i+1)%n
            if i in skip:continue
            self.face([a[i],a[k],b[k],b[i]],tag,[(u(j),top),(u(j+1),top),(u(j+1),bot),(u(j),bot)])
    def cap(self,a,tag,size=32):
        n=len(a);uv=[(.5+.49*cos(2*pi*j/n),.5+.49*sin(2*pi*j/n)) for j in range(n)]
        self.face(a,self.tile(tag,size,size),uv)
    def strip(self,a,b,tag,y0,y1):
        self.band(a,b,tag,y0,y1,count=len(a)-1)
def mainbody(m):
    torso=[]; m.tile('lapels',276,344);m.tile('backcoat',210,290)
    # waistcoat hem through collar. eight intervals across the front
    for i,(z,x,y,b,h) in enumerate([(943,158,112,117,.986),(988,157,107,112,.9),(1043,141,98,99,.805),(1105,129,94,88,.704),(1184,133,102,97,.58),(1256,151,116,100,.46),(1330,158,123,106,.345),(1412,172,113,100,.224),(1485,175,82,78,.135),(1505,100,66,62,.067),(1516,53,52,49,0)]):
        ring=[]
        for j in range(16):
            t=j*pi/8;u=sin(t);q=cos(t);s=1 if j<8 else -1
            k='R' if s==1 else 'L'
            zz=z;xx=x*u;yy=q*(y if q>0 else b)
            if i<=6 and j in [1,15,2,14]:
                xx*=1.08
                yy+=9+10*sin(i*.44)
            if i==0:zz+=25*max(q,0)**4-10*max(-q,0)**2;yy-=max(q,0)*20
            if i in (7,8):
                zz+=abs(u)**4*(9 if i==8 else -10)
                if i==7 and j in (4,12):ring.append(-1);continue
                if j in (3,13): yy+=16
                if j in (5,11): yy-=12
            if i==8:yy+=q*11
            if i==10:zz-=max(q,0)**2*34
            w=bodyw(zz)
            if i in (6,7,8,9) and abs(u)>.45:
                w=wt('chest','shoulder'+k,smooth((abs(xx)-58)/122)*[.28,.74,.84,.35][i-6])
            ring.append(m.vert((xx,yy,zz),w))
        if i:
            skip=(3,4,11,12) if i in [7,8] else ()
            m.band(torso[-1],ring,'lapels',last,h,-4,8,skip)
            m.band(torso[-1],ring,'backcoat',last,h,4,8,skip)
        last=h;torso.append(ring)
    old=ring
    for i,(z,x,y,b) in enumerate([(1554,44,48,47),(1583,45,51,54)]):
        rr=[]
        for j in range(16):
            t=pi*j/8
            rr.append(m.vert((x*sin(t),(y if cos(t)>0 else b)*cos(t),z-16*max(cos(t),0)**3),bodyw(z-8)))
        m.band(old,rr,m.tile('neck',150,60),1-i*.5,.5-i*.5,8);old=rr
    face(m,old)
    saddle=m.vert((0,19,854),'hips')
    for k,s in sides.items():
        idx=lambda j:(s*j)%16
        start=[torso[0][idx(j)] for j in range(9)]+[saddle]
        start=start[2:]+start[:2]
        leg(m,k,s,start)
        armhole=[torso[a][idx(b)] for a,b in [(8,4),(8,3),(7,3),(6,3),(6,4),(6,5),(7,5),(8,5)]]
        sleeve(m,k,s,armhole)
        tails(m,k,s)
    collar(m)
def face(m,neck):
    m.tile('mask',249,314);m.tile('occiput',192,154)
    # cheek, orbits and the asymmetrical nose share the forehead's loops
    # z, texture row, breadth, y distances from the bridge to temple and rear radius
    landmarks=[
    (1576,401,48,[101,100,96,88,72,48,17],56),
    (1594,374,58,[119,117,110,94,73,49,15],65),
    (1619,334,66,[113,112,109,100,80,55,14],76),
    (1639,300,69,[121,120,116,107,89,63,12],83),
    (1651,282,70,[123,122,118,111,92,64,10],89),
    (1658,273,72,[158,138,121,113,99,65,10],92),
    (1670,253,75,[167,152,131,115,101,70,9],96),
    (1687,228,77,[154,146,125,116,101,68,8],100),
    (1705,200,78,[141,128,111,111,100,63,6],102),
    (1721,174,77,[129,116,104,102,93,59,4],103),
    (1742,139,76,[120,118,117,114,104,62,3],101),
    (1762,106,75,[116,115,114,111,98,62,3],96),
    (1789,65,68,[103,102,101,98,86,49,1],82),
    (1809,32,51,[77,76,73,69,59,39,0],64),
    (1819,19,34,[49,48,47,44,38,23,0],41)]
    rings=[]
    for i,(z,vv,w,depth,b) in enumerate(landmarks):
        ring=[]
        for j in range(20):
            a=min(j,20-j);s=1 if j<=10 else -1
            if a<=6:
                x=w*[0,.141,.268,.44,.649,.881,1][a]*s
                y=depth[a]
                if 5<=i<=8:x-=3*(max(0,1-a*.4))
            else:
                x=w*s*cos((a-6)*pi/8)
                y=-b*sin((a-6)*pi/8)
            zz=z
            if i<=3:zz+=max(0,1-i*.34)*min(1,a*.22)*23
            if i==5:zz-=max(0,1-a*.65)*7
            if i==6:zz-=max(0,1-a*.45)*5
            if i in [3,4]:zz-=s*min(a,4)*1.1
            if 9<=i<=11 and a<=4:zz+=s*.8*a
            wt0='head' if i>0 else wt('neck','head',.93)
            if i in (10,11) and a in (1,2,3,4,5):wt0=wt('head','back',[.048,.112,.133,.09,.035][a-1])
            ring.append(m.vert((x,y,zz),wt0))
        if i:
            def uv(j,y):
                sign=1 if j<0 else -1
                # compensated portrait projection, open out the sides into sideburns
                widths=np.interp(y,[19,32,65,135,216,280,335,374,401],[47,78,99,112,115,111,98,63,41])
                return ((124+sign*widths*[0,.14,.27,.45,.67,.897,1][abs(j)])/248,(y-14)/390)
            for j in range(-6,6):
                if 2<=i<=13 and j in (-6,5):continue
                m.face([old[j],old[j+1],ring[j+1],ring[j]],'mask',[uv(j,prev),uv(j+1,prev),uv(j+1,vv),uv(j,vv)])
        old=ring;rings.append(ring);prev=vv
    top=m.vert((0,0,1826),'head')
    m.tile('pate',64,64)
    for j in range(20):
        def uv(i):return (.5+.5*sin(pi*i/10),.5+.5*cos(pi*i/10))
        m.face([ring[j],ring[(j+1)%20],top],'pate',[uv(j),uv(j+1),(.5,.5)])
    # underside of jaw flows into throat
    q=rings[0];m.tile('jaw',150,43)
    for j in range(20):
        i=round(j*.8);h=round((j+1)*.8)
        a=[q[(j-10)%20],q[(j-9)%20],neck[(h-8)%16]]
        u=[(j/20,0),((j+1)/20,0),(h/16,1)]
        if i!=h:a.append(neck[(i-8)%16]);u.append((i/16,1))
        m.face(a,'jaw',u)
    for k,s in sides.items():
        # ear cut from the temple and lofted into a rolled outer helix
        base=[rings[i][s*6] for i in range(3,9)]+[rings[i][s*7] for i in range(8,2,-1)]
        coords=[(84,1,1633),(99,8,1646),(110,10,1663),(116,9,1686),(114,5,1703),(99,3,1710),(92,-16,1707),(109,-14,1697),(110,-10,1682),(104,-10,1661),(97,-12,1647),(84,-15,1636)]
        outer=[m.vert((x*s,y,z),'head') for x,y,z in coords]
        tag=m.tile('ear'+k,85,87)
        for j in range(5):
            m.face([base[j],base[j+1],outer[j+1],outer[j]],tag,[(0,1-j*.2),(0,.8-j*.2),(.47,.8-j*.2),(.47,1-j*.2)])
            m.face([outer[j],outer[j+1],outer[10-j],outer[11-j]],tag,[(.47,1-j*.2),(.47,.8-j*.2),(.64,.8-j*.2),(.64,1-j*.2)])
            m.face([outer[11-j],outer[10-j],base[10-j],base[11-j]],tag,[(.64,1-j*.2),(.64,.8-j*.2),(1,.8-j*.2),(1,1-j*.2)])
        for j in (5,11):m.face([base[j],base[(j+1)%12],outer[(j+1)%12],outer[j]],m.tile('earend'+k+str(j),18,15),[(0,0),(1,0),(1,1),(0,1)])
    scalp(m,rings,landmarks)
def scalp(m,rings,landmarks):
    """Continuous occiput, extending the temple loops round behind the ears.
    Radius in mm above the bare head, from the temple to the middle of the nape.
    The extra columns terminate at the ear root and where the hair thins out.
    """
    # The undisplaced points are a measuring surface only. No second skin
    # is created in Blender or sent to the exporter.
    m.bare_head=np.asarray(m.V)[np.asarray(rings)[:,5:16]].copy()
    fullness=[
        # 6  7   8   9  10
        (0,  0,  0,  0,  0),
        (0,  0,  4,  4,  4),
        (0,  3, 16, 14, 12),
        (0,  0, 21, 21, 16),
        (0,  0, 23, 24, 24),
        (0,  0, 22, 21, 21),
        (0,  0, 24, 22, 17),
        (0,  0, 24, 22, 18),
        (0,  0, 25, 20, 15),
        (13,23, 25, 17, 11),
        (24,26, 20, 11,  5),
        (21,24, 16,  5,  1),
        (5,  7,  2,  0,  0),
        (0,  0,  0,  0,  0),
        (0,  0,  0,  0,  0)]
    def tuft(cell,uv,tag,axis):
        # A short ruffle inset into the surface. No separate lock or tip.
        P=np.array([m.V[i]*1000 for i in cell])
        U=np.array(uv)
        inner=[];uv2=[]
        for j,amount in enumerate([.41,.81,1.,.65]):
            p=mix(P.mean(0),P[j],.62)+axis*amount
            inner.append(m.vert(p,'head'))
            uv2.append(mix(U.mean(0),U[j],.41))
        for j in range(4):
            k=(j+1)%4
            m.face([cell[j],cell[k],inner[k],inner[j]],tag,[uv[j],uv[k],uv2[k],uv2[j]])
        m.face(inner,tag,uv2)
    lifted={(1,6,10):v(9,-5,7), (1,8,7):v(7,-9,-2),
            (-1,6.5,11):v(-10,1,7), (-1,7.5,9):v(-8,-8,3)}
    for k,s in sides.items():
        tag=m.tile('temple'+k,65,159)
        rows=[]
        for i,(z,_,w,depth,b) in enumerate(landmarks):
            row={float(j):rings[i][s*j] for j in range(5,11)}
            def shape(j,p,r):
                if not r:return p
                a=(j-6)*pi/8
                d=unit(v(s*cos(a),-sin(a),.43*np.clip((z-1705)/85,-1,1)))
                variation=2.8*sin(1.9*i+4.4*j+1.4*s)+1.6*sin(2.9*j-1.3*i+.8*s)
                return p+d*(r+variation*min(1,r/9))
            for j in range(6,11):
                if j==10 and s<0:continue
                idx=row[j]
                if fullness[i][j-6]:
                    m.V[idx]=shape(j,m.V[idx]*1000,fullness[i][j-6])*.001
            if 2<=i<=12:
                for j in ([5.5,6.5] if 9<=i<=12 else [])+[7.5,8.5,9.5]:
                    if j==5.5:
                        p=v(s*w*.968,(depth[5]+depth[6])*.52,z)
                        p+=v(s,0,.23)*[6,14,12,1][i-9]
                    else:
                        a=(j-6)*pi/8
                        p=v(s*w*cos(a),-b*sin(a),z)
                        r=.5*sum(fullness[i][int(j)-6:int(j)-4])
                        if j==7.5 and 3<=i<=8:r+=10
                        p=shape(j,p,r)
                    row[j]=m.vert(p,'head')
            rows.append(row)
        for i in range(len(rows)-1):
            for j in range(5,10):
                if j==5 and not 1<=i<13:continue
                if j==6 and 3<=i<8:continue
                chart=tag if j==5 else 'occiput'
                def uv(h,a):
                    if j==5:return (a-5,(1809-landmarks[h][0])/215)
                    return (.5+(a-10)*s/8,(landmarks[h][1]-19)/382)
                lo,hi=rows[i],rows[i+1]
                # Triangles terminate each half column without a T-junction.
                for a,b in [(j,j+.5),(j+.5,j+1)]:
                    strip=[(i,a),(i,b),(i+1,b),(i+1,a)]
                    strip=[(h,u) for h,u in strip if u in rows[h]]
                    pts=[rows[h][u] for h,u in strip]
                    uvs=[uv(h,u) for h,u in strip]
                    if len(pts)==4 and (s,a,i) in lifted:tuft(pts,uvs,chart,lifted[s,a,i])
                    elif len(pts)>2:m.face(pts,chart,uvs)
                if j+.5 not in lo or j+.5 not in hi:
                    strip=[(i,j),(i,j+1),(i+1,j+1),(i+1,j)]
                    if j+.5 in lo:strip=[(i,j+.5),(i+1,j+1),(i+1,j)]
                    if j+.5 in hi:strip=[(i,j),(i,j+1),(i+1,j+.5)]
                    m.face([rows[h][u] for h,u in strip],chart,[uv(h,u) for h,u in strip])
def leg(m,k,s,old):
    A='leg'+k;B='shin'+k;C='foot'+k
    tag=m.tile('trouser'+k,192,406)
    # knee break, cuff and instep
    for i,(z,x,y,w,d,b) in enumerate([
        (865,89,1,79,91,80),(795,90,1,78,86,73),
        (590,88,6,61,62,66),(548,87,6,64,70,58),(507,87,12,58,68,56),
        (461,87,5,54,57,53),(405,87,-4,56,52,61),(300,88,-4,49,49,55),
        (252,87,0,48,43,45),(243,87,1,54,51,51),(198,87,1,52,50,52),
        (196,87,0,33,34,36),(138,87,0,29,30,34),(93,87,0,32,35,36)]):
        ring=[]
        for j in range(10):
            t=(j-2.15)*pi/5;a=cos(t);l=-sin(t)
            xx=x+w*a; yy=y+(d if l>0 else b)*l;zz=z
            if i<2:
                zz+=(1-i*.6)*(15*max(-l,0)**2+17*max(-a,0)**3)
                xx+=4*max(-a,0)
            if i in (2,3,5,8,9,10,11):zz+=a*[-6,9,-12,6,6,6,6][[2,3,5,8,9,10,11].index(i)]*s
            if i in (4,6,7):xx+=a*(5*cos(3*t+i))
            weight=wt('hips',A,[.55,.91,1][i]) if i<3 else wt(A,B,smooth((590-z)/141))
            if i in (0,1):
                yy+=max(-l,0)**2*(14 if i==1 else 13)
                if i==0 and j in (6,7,8,9,0,1):zz-=25
                if i==0 and j in (6,7,8):zz-=29
            if i in (3,4,5):yy+=max(-l,0)**2*14
            if i>=11:weight=wt(B,C,smooth((144-z)/64))
            if 5<=i<=10:
                yy+=s*[18,34,27,15,12,7][i-5]
                xx+=[7,12,8,5,4,3][i-5]
                yy-=l*6
            if i<2:
                yy+=max(-l,0)**1.5*17
            ring.append(m.vert((s*xx,yy,zz),weight))
        h=[.095,.173,.431,.491,.544,.61,.685,.802,.862,.875,.934,.95,.975,1][i]
        m.band(old,ring,tag,0 if i==0 else prev,h,9)
        old=ring;prev=h
    # horizontal shoe lasts, flared out into distinct heel and slender toe
    tag=m.tile('oxford'+k,187,94)
    sizes=[(37,45,51,84),(40,104,61,66),(48,210,64,38),(49,217,64,18),(46,211,61,0)]
    for i,(w,front,rear,z) in enumerate(sizes):
        ring=[]
        for j in range(10):
            a=[.55,.94,1,.89,.68,0,-.68,-.89,-1,-.94][(j-1)%10]
            # custom last from heel to toe round outside and back
            a=[.21,.77,1,.85,.52,0,-.52,-.85,-1,-.77][j]
            l=[.92,.68,.18,-.68,-1,-1,-.61,.15,.63,.92][j]
            if i>=1:
                a=[.18,.83,1,.85,.69,-.58,-.88,-.98,-.92,-.46][j]
                l=[1,.73,.39,0,-1,-1,.01,.36,.69,.94][j]
            yy=(front if l>0 else rear)*l
            zz=z
            if i==0:zz+=6*l
            if i==1:zz-=max(l,0)*13
            if i>=2:zz+=max(l,0)**5*(31 if s>0 else 21)+max(-l,0)**2*(0 if i==4 else 4)
            if i==4 and j in (3,6):zz+=9
            if i==4 and j in (4,5):yy=-55
            xx=87+w*a-7*max(l,0)**2
            ring.append(m.vert((s*xx,yy,zz),wt(C,'toe'+k,smooth((yy-109)/77))))
        h=[.091,.322,.637,.813,1][i]
        m.band(old,ring,tag,0 if not i else prev,h,5)
        old=ring;prev=h
    m.cap(ring,'sole'+k,62)
def sleeve(m,k,s,old):
    U='arm'+k;F='fore'+k;H='hand'+k
    A,E=bones[U][1:];W=bones[F][2]
    tag=m.tile('sleeve'+k,184,322)
    for i,(dist,above,below,w,h) in enumerate([
        (30,67,52,66,.065),(88,69,51,66,.15),
        (225,51,51,47,.44),(272,55,46,49,.52),(307,48,40,44,.60),
        (353,55,41,46,.71),(414,54,47,54,.85),(444,65,61,64,.92),
        (478,72,65,66,.977),(470,39,33,35,1),(529,29,28,28,1.12),(582,23,21,24,1.23)]):
        center=(A+(E-A)*dist/315 if dist<315 else E+(W-E)*(dist-315)/267)*1000
        direction=unit((E-A) if dist<315 else W-E)
        d,u,b=basis(direction,Y,s)
        ring=[]
        for j in range(8):
            t=pi*j/4
            c=cos(t);l=sin(t)
            p=center+b*c*(above if c>0 else below)+u*l*w
            if i in (0,1):p+=d*(max(0,-c)*(61 if i==0 else 31))
            if i==0:p+=b*max(c,0)**4*11 + d*max(c,0)**3*6
            if i in (0,1):
                p+=s*X*(34 if i==0 else 28)*max(-c,0)**2
            if i in (3,4,5):p+=d*(l*7*s)+u*7*sin(t*3+i)
            if i in (7,8):p+=d*(15*c+6*l+sin(j*14.5+1)*[11,29][i-7])
            weight=wt('shoulder'+k,U,[.32,.76,1][i]) if i<3 else wt(U,F,smooth((dist-165)/285))
            if i>=10:weight=wt(F,H,smooth((dist-544)/77))
            ring.append(m.vert(p,weight))
        if i>8:
            m.band(old,ring,m.tile('wrist'+k,103,92),[0,.16,.58][i-9],[.16,.58,1][i-9],4)
        else:m.band(old,ring,tag,0 if not i else prev,h,4)
        old=ring;prev=h
    hand(m,k,s,old,W*1000,basis(W-E,Y,s))
def hand(m,k,s,old,W,basis0):
    D,U,B=basis0
    tag=m.tile('palm'+k,112,95)
    def vertex(d,y,b,wt0=None):
        if wt0 is None:wt0=wt('hand'+k,'fingers'+k,smooth((d-84)/46))
        return m.vert(W+D*d+U*y+B*b,wt0)
    rings=[]
    for i,(d,w,thick) in enumerate([(30,34,20),(62,40,18),(91,40,15)]):
        a=[vertex(d,w*sin(j*pi/4),thick*cos(j*pi/4)) for j in range(8)]
        m.band(old,a,tag,i/3,(i+1)/3,6,skip=(1,2) if i==1 else ())
        old=a;rings.append(a)
    # the thumb grows from the thenar eminence
    prev=[rings[0][j] for j in (1,2,3)]+[rings[1][j] for j in (3,2,1)]
    tag=m.tile('thumb'+k,50,68)
    thumb=[(79,52,-8,12),(102,47,-13,11),(130,49,-23,8)] if s>0 else [(77,51,-11,13),(92,50,-24,11),(100,37,-32,9)]
    for i,(d,u,b,r) in enumerate(thumb):
        a=[vertex(d,u+r*sin(j*pi/3+pi/6),b+r*cos(j*pi/3+pi/6),wt('hand'+k,'grip'+k,[.27,.68,1][i])) for j in range(6)]
        m.band(prev,a,tag,i/3,(i+1)/3)
        prev=a
    m.cap(prev,'nail'+k,14)
    # split the metacarpal row at the index. folded group of three, one free
    mid=vertex(93,16,0)
    for digit,start in enumerate([[old[1],old[2],old[3],mid],[old[0],old[1],mid,old[3],old[4],old[5],old[6],old[7]]]):
        a=start;n=len(a)
        if digit==0:
            path=[(118,31,-3,10,11),(150,29,-6,10,10),(177,31,-6,8,8)] if s<0 else [(119,24,-5,12,11),(143,26,-16,10,10),(155,26,-29,8,8)]
        else:
            path=[(113,-14,-7,24,14),(111,-12,-26,23,12),(85,-11,-38,22,10)] if s<0 else [(116,-14,-8,26,13),(130,-16,-26,23,11),(123,-17,-42,21,9)]
        tag=m.tile(('fist' if digit else 'index')+k,84 if digit else 46,63)
        for i,(d,u,b,r,w) in enumerate(path):
            theta=([.65,1.93,2.84] if s<0 else [.4,1.12,2.05])[i] if digit else (0 if s<0 else [.15,.65,1.22][i])
            a2=[]
            for j in range(n):
                t=j*2*pi/n
                a2.append(vertex(d+w*sin(theta)*cos(t),u+r*sin(t),b+w*cos(theta)*cos(t),('hand'+k if digit else 'fingers'+k)))
            m.band(a,a2,tag,i/3,(i+1)/3)
            a=a2
        m.cap(a,('knuckle' if digit else 'tip')+k,19)
def tails(m,k,s):
    # coat flows off either edge of the seat
    t=m.tile('vent'+k,116,217)
    for i,(z,width) in enumerate([(1120,0),(1005,0),(886,0),(737,0),(620,0)]):
        ring=[]
        for j,(x,y) in enumerate([(122,80),(157,56),(173,-7),(155,-74),(99,-108),(20,-126)]):
            if i==0:x*=.90;y*=.97
            if i==1:x+=7
            if i>=2:
                x+=[93,73,66,80,132,198][j]+(i-2)*[17,9,19,0,8,4][j]
                y+=[76,53,48,62,57,59][j]+(i-2)*[9,10,2,0,-10,-15][j]
            zz=z
            if i==0:zz+=[-4,28,58,26,49,10][j]
            if i>=2:zz+=[0,5,12,79,80,75][j]
            if i==4:zz+=[76,-49,65,7,57,-27][j]+s*22
            if i==0:w='spine'
            elif i==1:w=wt('hips','spine',.22)
            else:w=wt('skirtF' if j<3 else 'skirtB','cape2' if i>=3 else 'cape1',j*.13)
            ring.append(m.vert((s*x,y,zz),w))
        if i:m.strip(last,ring,t,(i-1)*.25,i*.25)
        last=ring
def collar(m):
    tag=m.tile('collar',188,54)
    for i in range(3):
        a=[]
        for j in range(13):
            t=pi*(.145+1.71*j/12)
            q=cos(t)
            a.append(m.vert((sin(t)*[98,96,130][i],(q*[102,93,95][i])+5,[1520,1541,1572][i]-max(q,0)**3*38+8*sin(j*.65)),wt('chest','neck',.17*i)))
        if i:m.strip(last,a,tag,1-(i-1)/2,1-i/2)
        last=a
def baubles(m):
    def lathe(name,c,profile,n,w='chest',rot=I,cap=(True,True),tex=(78,66)):
        tag=m.tile(name,*tex)
        for i,(r,z) in enumerate(profile):
            ring=[m.vert(c+rot@v(r*sin(t),r*cos(t),z),w) for t in np.arange(n)*2*pi/n]
            if i==0 and cap[0]:m.cap(ring,name+'Top',28)
            if i:m.band(last,ring,tag,1-(i-1)/(len(profile)-1),1-i/(len(profile)-1),n//2)
            last=ring
        if cap[1]:m.cap(last,name+'Inside',32)
    assert len(m.V)==1459, "Check the ribbon and cup weld indices"
    cup=v(-53,168,1143)
    M=lean(-24)@pitch(21)
    lathe('teacup',cup,[(23,-34),(36,-22),(49,30),(37,30),(27,-10)],9,bodyw(1143),M,tex=(103,89))
    for i,(x,z) in enumerate([(-54,17),(-71,21),(-78,1),(-64,-17),(-47,-18)]):
        a=pi*i/4
        ring=[m.vert(cup+M@v(x-sin(a)*cos(t)*8,sin(t)*8,z+cos(a)*cos(t)*8),bodyw(1143)) for t in np.arange(4)*pi*.5]
        if i:m.band(last,ring,m.tile('handle',35,49),(i-1)/4,i/4)
        last=ring
    lathe('pawn',v(111,137,1356),[(24,-46),(25,-34),(13,-29),(9,3),(19,10),(11,17),(17,32),(9,45)],6,'chest',lean(10),tex=(64,86))
    lathe('bell',v(92,184,1198),[(32,-75),(32,-66),(22,-54),(16,-29),(7,-21),(7.5,6)],7,'belt',lean(3),tex=(75,74))
    lathe('knob',v(128,120,1056),[(15,-32),(14,-16),(29,-6),(34,11),(21,30)],6,bodyw(1064),pitch(57),tex=(68,60))
    lathe('thimble',v(-130,128,1282),[(21,-21),(20,-13),(15,20)],6,bodyw(1282),lean(22),tex=(49,39))
    # a bowl tapering into a narrow handle
    for i,(z,r,depth) in enumerate([(-67,10,6),(-47,23,12),(-25,17,10),(-12,7,7),(60,7,7),(69,11,6)]):
        ring=[m.vert(v(-63,141,1358)+lean(-9)@v(r*sin(t),depth*cos(t),z),'chest') for t in np.arange(4)*pi*.5]
        if i:m.band(last,ring,m.tile('spoon',47,94),(i-1)/5,i/5)
        last=ring
    m.cap(ring,'spoonTop',12)
    def token(tag,cen,xy,rot,w,thick,tex):
        x0,y0=np.min(xy,axis=0);x1,y1=np.max(xy,axis=0)
        for i in range(2):
            q=[m.vert(cen+rot@v(x,thick*(1-2*i),z),w) for x,z in xy]
            if i:m.band(last,q,m.tile(tag+'edge',73,10),0,1)
            uv=[((x-x0)/(x1-x0),(y1-z)/(y1-y0)) for x,z in xy]
            chart=m.tile(tag+('rev' if i else ''),*tex)
            for ind in ([list(range(1,7)),[0,1,6,7]] if tag=='key' else [[0,1,2,3]]):
                m.face([q[j] for j in ind],chart,[uv[j] for j in ind])
            last=q
    token('label',v(13,148,1042),[(-50,25),(50,25),(50,-25),(-50,-25)],lean(-8),bodyw(1042),7,(86,42))
    token('key',v(62,125,1438),[(-7,-54),(-7,5),(-20,22),(-11,40),(13,42),(21,20),(7,6),(7,-40)],lean(10),'chest',7,(34,66))
    # Split ribbon ties, sewn to a particular vertex, ending at a rim edge.
    # The dark edging and central silver strands are in the colour map.
    for i,(start,mid,edge) in enumerate([
       (114,(126,106,1423),(1570,1569)), # pawn
       (127,(67,107,1492),(1697,1698)),  # broken key
       (124,(-98,121,1452),(1684,1685)), # spoon
       (110,(-134,116,1324),(1660,1659)),# thimble
       (95,(-71,143,1215),(1482,1481)),  # cup
       (50,(119,105,1103),(1635,1641)),  # knob
       (48,(10,131,1096),(1686,1687)),   # drawer plate
       (81,(75,145,1238),(1611,1612))]): # bell
        tag=m.tile('cord'+str(i),18,49)
        q=unit(m.V[edge[1]]-m.V[edge[0]])
        if i==5:q=X
        a,b=[m.vert(mid+q*l*6.5,m.W[start]) for l in [-1,1]]
        m.face([start,a,b],tag,[(.5,0),(0,.42),(1,.42)])
        if i==6:
            # fork into two narrower tapes
            a2=m.vert((-23,148,1074),'hips')
            b2=m.vert((43,148,1089),'hips')
            m.face([a,edge[0],a2],tag,[(0,.42),(0,1),(.37,.95)])
            m.face([b,b2,edge[1]],tag,[(1,.42),(.63,.95),(1,1)])
        else:
            m.face([a,b,edge[1],edge[0]],tag,[(0,.42),(1,.42),(1,1),(0,1)])
    # The lapels fold outward from the front seam into a pair of notched wings.
    for s,inner,outer,waist in [(1,98,114,82),(-1,110,124,94)]:
        tag=m.tile('revere'+str(s),78,132)
        def pt(x,y,z):return m.vert((s*x,y,z),bodyw(z))
        a,b,c,d=[pt(*q) for q in [(147,106,1432),(179,101,1413),(147,119,1384),(178,118,1368)]]
        e=pt(150,107,1301)
        m.face([outer,a,b,c],tag,[(0,.03),(.62,0),(1,.08),(.51,.21)])
        m.face([outer,c,e,inner],tag,[(0,.03),(.51,.21),(.60,.61),(0,.55)])
        m.face([inner,e,waist],tag,[(0,.55),(.60,.61),(0,1)])
        m.face([c,d,e],tag,[(.51,.21),(1,.26),(.60,.61)])
    # Stitch handle ends to the porcelain rim and foot and compact the stream.
    rep={1504:1484,1507:1483,1520:1474,1521:1475}
    keep=[i for i in range(len(m.V)) if i not in rep]
    ind={p:i for i,p in enumerate(keep)}
    m.V=[m.V[i] for i in keep];m.W=[m.W[i] for i in keep]
    m.F=[tuple(ind[rep.get(j,j)] for j in f) for f in m.F]
def chair(m):
    # grain follows the line from one tenon to the next
    def local(x,y,z):return pitch(-20)@v(x,y,z)+321*Z
    def piece(name,path,width,depth,axis,tex,ends=(1,1)):
        tag=m.tile('wood'+name,*tex)
        for i,c in enumerate(path):
            d=unit(path[-1]-path[0])
            u=axes(d,axis)[:,1];b=np.cross(d,u)
            q=[]
            for l,r in [(-1,-1),(1,-1),(1,1),(-1,1)]:
                p=c+u*width*l*.5+b*depth*r*.5
                if name.startswith('foot') and not i:p[2]=c[2]
                if name.startswith('foot') and i:p[2]=321+p[1]*.36397-49
                q.append(m.vert(p,'root'))
            if i:m.band(last,q,tag,(i-1)/(len(path)-1),i/(len(path)-1))
            if (i==0 and ends[0]) or (i==len(path)-1 and ends[1]):m.cap(q,'end'+name+str(i),17)
            last=q
    # board and projecting top rail
    piece('seat',[local(0,0,-46),local(0,0,0)],410,356,X,(251,38))
    m.tiles['endseat1']=(164,137);m.tiles['endseat0']=(88,74)
    for k,s in sides.items():
        for j in [1,-1]:
            a=local(s*168,141*j,-51)
            b=local(s*187,159*j,-350)
            b[2]=-.06*1000+110*(j+1)*.5
            piece('foot'+k+str(j),[b,a],39,40,X,(55,126),(1,0))
        piece('post'+k,[local(s*166,-151,4),local(s*175,-114,554)],39,38,X,(51,190),(0,0))
        piece('stretcher'+k,[local(s*179,-125,-199),local(s*176,124,-199)],24,24,X,(37,88),(0,0))
    for j in [-1,0,1]:
        piece('rail'+str(j),[local(j*79,-149,2),local(j*81,-109,577-abs(j)*5)],28,23,X,(40,176),(0,0))
    piece('crown',[local(-216,-118,610),local(-112,-111,628),local(0,-106,635),local(112,-111,628),local(216,-118,610)],108,53,pitch(-20)@Z,(128,182))
    piece('bar',[local(-153,-153,-227),local(153,-153,-227)],22,21,Z,(38,95),(0,0))
def build():
    a,b=Skin(),Skin()
    mainbody(a);baubles(a);chair(b)
    return a,b
