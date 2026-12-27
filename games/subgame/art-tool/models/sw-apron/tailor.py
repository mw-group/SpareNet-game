from engine import *
from math import sin,cos,pi
charts={}
copies={}
def chart(n,w,h):
    charts[n]=(w,h)
    return n
def mix(a,b,t):return a*(1-t)+b*t
def clamp(t):return min(1,max(0,t))
def blend(a,b,t):return {a:1-clamp(t),b:clamp(t)}
def side(s):return 'R' if s<0 else 'L'
class Piece:
 def __init__(self,k):
    self.name='apron-'+k
    self.p=[];self.w=[];self.f=[];self.uv=[];self.tags=[]
    self.coords={}
 def pt(self,p,w):
    key=tuple(np.round(p,4))
    if key in self.coords:return self.coords[key]
    i=len(self.p);self.coords[key]=i
    self.p.append(np.array(p,float))
    a=np.zeros(len(allbones))
    if type(w)==str:w={w:1}
    if type(w)==dict:
        for n,v in w.items():a[allbones.index(n)]=v
    else:a=np.array(w)
    a[a<.0001]=0
    assert (a>0).sum()<=4
    self.w.append(a/a.sum())
    return i
 def face(self,f,uv,tag,rev=False):
    if len(f)==4:
        # choose the diagonal with smaller maximum deformation in fitting pass
        for i in [(0,1,2),(0,2,3)]:self.face([f[j] for j in i],[uv[j] for j in i],tag,rev)
        return
    assert len(set(f))==3,(f,tag)
    self.f.append(f[::-1] if rev else f)
    self.uv.append(uv[::-1] if rev else uv)
    self.tags.append(tag)
 def strip(self,a,b,tag,va,vb,rev=False,U=None):
    if U is None:U=np.linspace(0,1,len(a))
    assert len(a)==len(b),(tag,len(a),len(b))
    for j in range(len(a)-1):
        self.face([a[j],a[j+1],b[j+1],b[j]],[(U[j],va),(U[j+1],va),(U[j+1],vb),(U[j],vb)],tag,rev)
 def copy(self,k,which,tag,w,h,func=None):
    m=old[k];W=weights(m)
    f=m['f'][which];U=m['uv'][f];lo=U.min((0,1));sz=U.max((0,1))-lo
    chart(tag,w,h);copies[tag]=[lo.tolist(),sz.tolist()]
    ids={}
    for i in np.unique(f):
        p=m['p'][i].copy()
        if func:p=func(i,p)
        ids[i]=self.pt(p,W[i])
    for tri,t in zip(f,(U-lo)/sz):
        self.face([ids[i] for i in tri],t,tag)
    return ids
 def close(self,r,tag,rev=False,center=None):
    if center is None:
        center=self.pt(np.mean([self.p[i] for i in r],0),np.mean([self.w[i] for i in r],0))
    U=[(.5+.5*cos(i*2*pi/len(r)),.5+.5*sin(i*2*pi/len(r))) for i in range(len(r))]
    for i in range(len(r)):self.face([r[i-1],r[i],center],[U[i-1],U[i],(.5,.5)],tag,rev)
 def finish(self):
    self.p=np.array(self.p);self.w=np.array(self.w);self.f=np.array(self.f);self.uv=np.array(self.uv);self.tags=np.array(self.tags)
    print(self.name,len(self.f),'triangles',len(self.p),'points')
def ring(a):return a+[a[0]]
def portrait(m):
    # Preserve every face vertex & the cut of the hero's fringe. Cap replaces crown.
    raw=old[0]
    F=raw['f'];U=raw['uv']
    mid=U[F[:712],0].mean(1)
    for tag,cond,w,h in [('face',(mid>99)&(mid<302),196,210),('nape1',mid<=99,38,82),('nape2',mid>=302,38,82)]:
        m.copy(0,np.flatnonzero(cond),tag,w,h)
    def hair(i,p):
        if i in (538,542,543,475,456,474,457,504,485):p[0]*=.857
        if i in (727,733,541,726,732):p[0]*=.736
        if i==727:p[0]=-75;p[1]=61
        if 509<=i<=537:
            p[2]=min(p[2],1715-p[1]*.112)
        return p
    ix=m.copy(0,np.r_[712:878,1172:1214],'fringe',241,54,hair)
    # bridge two small ear roots exposed when the old ears are removed
    def edges(group):
        ed=Counter(tuple(sorted((a,b)))for f,k in zip(m.f,m.tags) if k in group for a,b in zip(f,f[1:]+f[:1]))
        return [pair for pair,c in ed.items() if c==1]
    for s in (-1,1):
        ed=[(a,b)for a,b in edges(['face','nape1','nape2']) if all(1620<m.p[i][2]<1680 and s*m.p[i][0]>64 for i in (a,b))]
        if ed:
            ids=sorted(set(sum(ed,())),key=lambda i:atan2(m.p[i][2]-1651,m.p[i][1]))
            m.close(ids,chart('ear'+side(s),12,15),s<0)
    top=[ix[j] for j in [523]+list(range(525,538))+list(range(509,523))]
    # from nape around towards the right of frame
    a=top
    for k,(x,y,dy,z,slope,t) in enumerate([(114,140,-4,1712,-.125,.29),(108,133,-3,1775,-.055,.77),(96,117,-4,1790,-.025,1)]):
        b=[]
        for j in range(28):
            l=j*pi/14
            r=1+.016*sin(5*l+.3*k)+.009*sin(9*l)
            xx=x*r*sin(l)-k*1.6;yy=y*r*cos(l)+dy
            zz=z+slope*yy+2.8*sin(2*l+.4*k)-xx*.026
            b.append(m.pt([xx,yy,zz],'head'))
        if k==0:base=b
        m.strip(ring(a),ring(b),chart('hat',242,47),0 if not k else prev,t,True)
        a=b;prev=t
    m.close(a,chart('crown',83,94),True,m.pt([-15,-10,1800],'head'))
    flaps={}
    for s in (-1,1):
        # broad asymmetrically cut ear leathers
        a=[base[s*j] for j in range(10,3,-1)]
        for k,t in enumerate([.38,.74,1.]):
            b=[]
            for j,(x,y,z) in enumerate([(62,-76,1578),(69,-62,1564),(77,-37,1570),(86,-8,1583),(88,29,1604),(84,59,1617),(73,84,1625)]):
                q=m.p[base[s*(10-j)]]
                p=mix(q,np.array([s*x,y,z+3*s]),t)
                p[0]+=s*[15,7,0][k]*(1+.22*sin(j*3+s))
                p[1]+=s*3*t
                b.append(m.pt(p,'head'))
            m.strip(a,b,chart('flap'+side(s),73,70),0 if not k else v,t,s>0)
            a=b;v=t
        flaps[s]=a[:2]
    a=flaps[-1]
    path=[(-56,-82,1567),(-40,-89,1556),(-17,-95,1548),(0,-96,1546),(17,-95,1548),(40,-89,1556),(56,-82,1567)]
    for i,(x,y,z) in enumerate(path+[(0,0,0)]):
        b=[m.pt([x,y-4,z+8],'head'),m.pt([x,y+5,z-6],'head')] if i<7 else flaps[1]
        m.strip(a,b,chart('chin',77,11),i/8,(i+1)/8)
        if i==3:knot=b
        a=b
    

# Local axes at arm seam. u is the outside, v points to back.
def arm(s,d,u,v):
    return home['arm'+side(s)]+[s*(.766044*d+.642788*u),v,-.642788*d+.766044*u]
def arms(m):
 for s in (-1,1):
    S=side(s);off=442*(s==1)
    # join directly to original bare knuckles
    ids=m.copy(2,np.arange(312,432)+off,'fist'+S,82,36)
    m.copy(2,np.arange(432,442)+off,'digits'+S,27,27)
    q=old[2];uv=q['uv'];ind=np.unique(q['f'][off+312:off+336])
    ind=ind[uv[ind,1]>uv[ind,1].max()-1]
    end=[ids[j] for j in sorted(ind,key=lambda i:uv[i,0])]
    a=None
    # upper underlap / broad elbow cut / three staggered scarf joints / overhand lip
    for k,(d,r,v,extra,fore,hand,t) in enumerate([
        (219,38,6,0,0,0,0),(261,38,6,0,.055,0,.085),
        (290,58,7,0,.165,0,.14),(318,60,8,0,.51,0,.222),
        (347,62,7,0,.80,0,.301),(362,59,7,0,.92,0,.332),
        (410,61,5,0,1,0,.445),(449,55,4,0,1,0,.53),(463,55,4,0,1,0,.56),
        (544,48,0,0,.9,.10,.756),(557,51,0,0,.78,.22,.785),
        (591,50,-2,0,.34,.66,.85),(639,58,-5,34,0,1,1)]):
        b=[]
        for j in range(12):
            l=pi*(j-6)/6;u=cos(l);y=sin(l)
            R=r+sin(l*3+k*.53)*2+cos(l*5-s*k*.31)*1.4
            z=d+4.4*sin(l*2+.37*k+1.4*s)+extra*u
            if k<2:z-=max(0,-y)*[32,9][k]
            b.append(m.pt(arm(s,z,u*R-2*hand,v+y*(R+hand*3)),{'arm'+S:1-fore-hand,'fore'+S:fore,'hand'+S:hand}))
        b=ring(b)
        if a:m.strip(a,b,chart('cuff'+S,156,201),prev,t,s>0)
        a=b;prev=t
    m.strip(a,end,chart('lip'+S,86,11),0,1,s>0)

def leggings(m):
    for j in range(3):
        b=[]
        for k in range(20):
            l=k*pi/10
            z=[1056,977,866][j]+[0,4,15][j]*(abs(sin(l))-.5)
            u=sin(l);v=-cos(l)
            x=[131,131,146][j]*u
            y=[76,76,85][j]*v+[1,3,6][j]
            if j==2:
                x*=1.08-.08*u*u
                y-=copysign(12*(1-abs(u))**4,y)
            lg=[0,.075,.48][j]
            if j==2 and k in (0,10):z-=36
            w=blend('hips','leg'+side(x),lg)
            if j<2 and y>0:w=blend('hips','skirtB',.4 if j==0 else .27)
            if k in (0,10) and j==2:w={'hips':1-lg,'legR':lg/2,'legL':lg/2}
            b.append(m.pt([x,y,z],w))
        if j:m.strip(ring(a),ring(b),chart('seat',155,49),.42 if j==2 else 0,.42 if j==1 else 1,True)
        a=b
    gusset=m.pt([0,-7,799],{'hips':.16,'legL':.42,'legR':.42})
    for s in [-1,1]:
        S=side(s)
        a=[b[(s*j)%20] for j in range(11)]+[gusset]
        # gather surplus cloth in long compressed diagonal folds just below knee
        for k,(z,x,y,rx,ry,bias,w) in enumerate([
          (786,87,1,70,79,6,0),(683,90,-9,76,81,-12,0),
          (569,89,-10,72,74,17,.16),(525,87,-14,69,73,1,.47),
          (485,86,-9,74,78,-10,.76),(454,89,1,63,68,9,.94),
          (427,90,4,72,75,5,1),(399,88,7,62,64,-6,1),
          (383,88,9,54,56,-4,1),(337,88,10,52,56,0,1),
          (232,86,9,40,46,-5,1),(170,87,5,39,44,5,1),(141,87,5,45,47,5,1)]):
            row=[]
            for i in range(12):
                l=(i-5)*pi/6;u=cos(l);v=sin(l)
                fold=(.65*sin(l*3+.85*k+s)+.46*cos(5*l-.8*k))*[5,6,6,5,7,4,6,6,3,2,2,4,2][k]
                xx=x+(rx+fold)*u; yy=y+(ry+fold)*v*(.88 if k<=5 else .96)
                zz=z+bias*u+sin(3*l+k+s)*(3 if k>7 else 6)
                if k==0:
                    xx=max(xx,6);zz-=29*(max(0,-u)**3)
                wg=blend('leg'+S,'shin'+S,w)
                if k<2:wg=blend('hips','leg'+S,[.718,1][k])
                if k>=11:wg=blend('shin'+S,'foot'+S,[.11,.43][k-11])
                row.append(m.pt([xx*s,yy,zz],wg))
            key=chart('trews'+S,109,118) if k<8 else chart('puttee'+S,97,78)
            v2=([0,.2,.41,.62,.72,.805,.875,.937,1] if k<8 else [0,.07,.23,.64,.87,1])
            ii=k if k<8 else k-8
            m.strip(ring(a[3:]+a[:3]),ring(row[3:]+row[:3]),key,v2[ii],v2[ii+1],s>0)
            a=row if k<12 else row[3:]+row[:3]
        # 12 stations, one continuous carved shoe, flared welt and arch lift
        sole=[(42,-207),(65,-155),(56,-81),(51,-27),(53,43),(35,72),(-31,72),(-52,38),(-47,-29),(-58,-95),(-65,-169),(-42,-210)]
        vs=[0,.156,.34,.58,.66,.74,1]
        for k in range(6):
            row=[]
            for i,(xx,yy) in enumerate(sole):
                v=i*pi/6-pi/3
                r=[.86,.92,.93,.95,1,.98][k]
                x=xx*r;y=yy*r
                z=[116,80,52,40,37,0][k]
                if k==0:
                    x=cos(v)*49;y=-9+sin(v)*70
                    z+=8*sin(v)
                if k==1:
                    y+=max(0,-yy-55)*.23;z+=min(17,(yy+100)*.07)
                if k==2:z+=6*max(0,-yy-135)/75
                if k==3:z=45
                if k==4:z=40
                if k==5:z=14 if i in (2,9) else (5 if i in (0,11) else 0)
                w=blend('foot'+S,'toe'+S,clamp((-y-114)/62))
                if k==0:w=blend('shin'+S,'foot'+S,.72)
                row.append(m.pt([s*(x+87-yy*.024),y,z],w))
            m.strip(ring(a),ring(row),chart('clog'+S,155,62),vs[k],vs[k+1],s>0)
            a=row
        u=[(.5+xx/140,(yy+211)/286) for xx,yy in sole]
        for i in range(5):
            f=[i,i+1,10-i,11-i]
            m.face([a[j] for j in f],[u[j] for j in f],chart('sole'+S,30,65),s>0)
def torso(m):
    # the surface runs from hem through shoulder to the sleeve cut
    fronts={};yokes={};N=16
    from lap import lap
    starts=[(40*i-130)/.948 for i in range(7)];widths=[20/.948]*7
    border=[-157]+[x for a,w in zip(starts,widths) for x in (a,a+w)]+[147,157]
    for g,name in [(-1,'front'),(1,'back')]:
        chart(name,165 if g==-1 else 182,170 if g==-1 else 186)
        rows=[]
        Z=[1390,1345,1300,1245,1160,1095,1020]
        for k,z in enumerate(Z):
            b=[]
            for j in range(N+1):
                h=j/8-1;r=abs(h);s=side(h)
                width=[151,154,157,159,163,165,167][k]
                xx=width*h
                if k==6 and j in (8,9,10):xx=[0,30,48][j-8]
                y=([130,134,134,133,135,141,138] if g<0 else [120,124,125,125,131,129,132])[k]
                y-=([37,38,38,36,33,29,24][k])*r**2.7
                y+=sin(5*h+g)*2+sin(z*.01+h)*1.5
                if g>0 and 4<=k<=6:
                    y-=clamp((xx-60)/52)*[3,16,17][k-4]
                zz=z+sin(5*h+g*.4)*(2 if k==0 else 1)
                if g>0 and k==6:zz+=25*clamp((xx-52)/58)
                if g>0 and k==5:zz+=16*clamp((xx-52)/58)
                if g<0 and k in [1,2,3,4]:
                    xx=mix(xx,border[j],[.54,1,1,.55][k-1])
                    y=134-33*(abs(xx)/157)**2.7+sin(5*xx/157-1)*2+sin(13+xx/157)*1.5
                    if k in (2,3) and 0<j<15:
                        i=(j-1)//2
                        zz=1314-8*i-(110-70*i/6 if k==3 else 0)
                if k==0:zz-=5*r
                if k<7:
                    ch=[1,1,1,.84,.32,.08,0][k];sp=[0,0,0,.16,.60,.52,.08][k]
                    w={'chest':ch,'spine':sp,'hips':1-ch-sp}
                    if g>0 and k>=5:
                        t=clamp((xx-62)/50)
                        w=blend('hips','skirtB',.91+.09*t) if k==6 else {'hips':.2-.1*t,'spine':.33-.23*t,'skirtB':.47+.33*t}
                    if g>0 and k==4:
                        t=.33*clamp((xx-38)/72)
                        w={'hips':.09,'spine':.60-t,'chest':.31,'skirtB':t}
                    if k==6 and g==-1:w={'hips':.795,'skirtF':.205}
                    if k==3 and g<0:w={'chest':1}
                b.append(m.pt((xx,g*y,zz),w))
            v=(1390-z)/370
            if k:
                for j in range(N):
                    f=[rows[-1][j],rows[-1][j+1],b[j+1],b[j]]
                    coords=[]
                    for id in f:
                        X,Y,Zz=m.p[id]
                        W=np.interp(Zz,Z[::-1],[167,165,163,159,157,154,151])
                        coords.append((clamp(X/W*.5+.5),clamp((1390-Zz)/370)))
                    m.face(f,coords,name,g<0)
            rows.append(b);prev=v
        fronts[g]=rows
        # return the raw edge of the split back into the dark inner leather
        for s in [-1,1]:
            a=[row[0 if s==-1 else -1] for row in rows]
            b=[]
            for i,id in enumerate(a):
                p=m.p[id]+[s*(0 if i<7 else -4),-g*16,0]
                b.append(m.pt(p,m.w[id]))
            m.strip(a,b,chart('edge'+name+side(s),12,223),0,1,s*g>0,U=[(1390-z)/977 for z in Z])
            fronts[g,s]=b
        lap(m,g,name,rows)
        # upper yoke, bridge over both shoulders with a sculpted scooped neck
        a=rows[0];urows=[a]
        for k,(z,dy,width,t) in enumerate([(1404,124,154,.105),(1440,109,163,.335),(1475,87,172,.58),(1501,55,177,.805),(1515,0,181,1)]):
            b=[]
            for j in range(17):
                q=j-8;s=1 if q>0 else -1;r=abs(q)/8
                x=width*r
                y=(dy-(20 if k!=4 else 0)*r*r)
                zz=z+(12 if g==1 and k!=4 else 0)*(1-r)
                zz-=(20*r**2+6*r) * min(1,k/2)
                if abs(q)<=4 and k>=2:
                    phi=q*pi/8
                    a0=(k-1)/3
                    x=mix(x,76*abs(sin(phi)),a0)
                    y=mix(y,(79 if g<0 else 73)*cos(phi),a0)
                    zz=mix(zz,1518-(12 if g<0 else -2)*cos(phi),a0)
                    if k==4 and abs(q)==4:y=0
                if k==4 and abs(q)>4:zz-=max(0,r-.5)*20
                if k>=2 and g<0:
                    zz-=min(1,(k-1)/3)*30*max(0,1-abs(q)/4)
                    y+=min(1,(k-1)/3)*15*max(0,1-abs(q)/4)
                if k>=2 and abs(q)<4:
                    # A round bound neckline with enough vertical depth for the tape
                    f=(1-cos(q*pi/8))
                    if g<0:
                        zz=[1457+17*f,1471+28*f,1491+24*f][k-2]
                        y=[103-44*f,98-56*f,88-78*f][k-2]
                    if g>0:
                        zz=[1481,1501,1520][k-2]+4*f
                        if k<4:y+=7
                if 4<=abs(q)<=6 and k<=3:y+=6
                if abs(q) in (4,5):zz+=4
                gain=clamp((x-72)/107)*min(1,(k+.4)*.29)
                w={'chest':1-gain*.77,'shoulder'+side(s):gain*.57,'arm'+side(s):gain*.2}
                b.append(m.pt([s*x,y*g,zz],w))
            m.strip(a,b,chart('yoke'+name,141,67),t0 if k else 0,t,g>0)
            t0=t;a=b;urows.append(a)
        yokes[g]=urows
    for s in [-1,1]:
        S=side(s);u=0 if s<0 else -1
        # side gussets
        sides=[]
        for n in range(2,7):
            l=fronts[-1,s][n];r=fronts[1,s][n]
            b=[l]
            for j in range(1,7):
                t=j/7;p=mix(m.p[l],m.p[r],t)
                p[0]=s*([174,170,163,168,176][n-2]-15*abs(2*t-1)**2+3*sin(3.2*j+n))
                p[2]+=sin(t*pi)*[8,2,-4,6,-8][n-2]
                w=mix(m.w[l],m.w[r],t)
                b.append(m.pt(p,w))
            b.append(r)
            t=clamp((1300-m.p[l][2])/280)
            if n>2:m.strip(a,b,chart('side'+S,75,96),t0,t,s>0)
            a=b;t0=t;sides.append(a)
        # inner lip becomes the actual edge of arm hole
        for g in (-1,1):
            a=[fronts[g][j][u] for j in range(3)];b=fronts[g,s][:3]
            # inner lip becomes the actual edge of arm hole
        # bind raglan sleeves into opening; ordered from armpit over shoulder
        hole=sides[0][3::-1]+fronts[-1,s][1::-1]+[r[u] for r in yokes[-1]]+[r[u] for r in yokes[1][-2::-1]]+fronts[1,s][:2]+sides[0][-1:3:-1]
        assert len(set(hole))==len(hole)
        a=hole; t0=0
        for k,(d,rad,rad2,t,w) in enumerate([(72,83,85,.17,.27),(108,74,76,.29,.48),(149,64,64,.426,.72),(176,62,62,.56,.856),(199,66,66,.66,.931),(218,64,63,.74,.976),(244,66,67,.855,1),(266,69,70,1,1)]):
            b=[]
            for j in range(len(hole)):
                frac=(j+.5)/len(hole)
                l=2*pi*frac-pi
                U=cos(l);V=sin(l)
                f=sin(l*5+.15*k+1.1*s)*3.5+2*cos(l*7-.39*k)
                dist=d+(6*sin(3*l+s+.43*k)+4*cos(4*l-.22*k))*min(1,k/3)
                if k>=6:dist-=max(0,-V)*[14,21][k-6]
                if k<2:dist+=max(0,-U)*[23,9][k]
                p=arm(s,dist,U*(rad+f),4+V*(rad2+f))
                if k<=1:p[2]+=max(0,U)*[15,6][k]
                if k<3:
                    cap=max(U,0)**2
                    p[0]-=s*[21,10,3][k]*cap
                    p[2]-=[24,8,0][k]*cap
                wg={'arm'+S:w,'shoulder'+S:(1-w)*.65,'chest':(1-w)*.35}
                b.append(m.pt(p,wg))
            m.strip(ring(a),ring(b),chart('sleeve'+S,164,98),t0,t,s>0)
            a=b;t0=t
        # narrow turn-back of shirt where the cuff overlaps
        b=[]
        for id in a[:-1]:
            p=m.p[id]-np.array([s*9,0,-8])
            u=(p-home['arm'+S])@np.array([s*.64279,0,.76604])
            p-=np.array([s*.64279*u,p[1]-6,.76604*u])*.092
            b.append(m.pt(p,m.w[id]))
        m.strip(a,ring(b),chart('welt'+S,94,9),0,1,s>0)
    # Each thong curls through a small knot and the tail tucks back down.
    # Start at the raw edge so it's fixed to the side lacing.
    for s in [-1,1]:
        for n,z in enumerate([1095,1020]):
            tag=chart('knot'+str(n)+side(s),34,22)
            u=0 if s<0 else -1
            a=[fronts[-1][5+n][u],fronts[-1,s][5+n]]
            root=m.p[a[0]].copy()
            for j,(dx,dy,dz,rx,ry,rz) in enumerate([
                (13,8,7,2,8,0),(23,17,-6,0,5,9),(17,30,-7,-5,2,8),
                (7,22,-16,-5,6,1),(14,8,-28,6,4,2),(11,14,-40-6*n,7,-1,-2)],1):
                b=[]
                for i in (-1,1):
                    P=root+np.array([s*(dx+i*rx),dy+i*ry,dz+i*rz])
                    b.append(m.pt(P,m.w[a[0]]))
                m.strip(a,b,tag,(j-1)/6,j/6,s<0)
                a=b
    # relax the raglan cut across the deltoid
    for _ in range(4):
        adj=defaultdict(set)
        for a,b,c in m.f:adj[a].update((b,c));adj[b].update((c,a));adj[c].update((a,b))
        p=np.array(m.p)
        for i,(x,y,z) in enumerate(p):
            if z<1270 or abs(x)<159:continue
            d=.57*clamp((abs(x)-159)/42)*clamp((303-abs(x))/46)*clamp((z-1270)/66)
            m.p[i]=mix(p[i],np.mean(p[list(adj[i])],0),d)
    # pull in the chest at the inner arm, including its loop attachments
    for i,(x,y,z) in enumerate(m.p):
        if z<1140 or z>1420 or abs(x)>208:continue
        fall=clamp((z-1140)/71)*clamp((1420-z)/48)*clamp((208-abs(x))/52)
        m.p[i][1]*=1-.14*fall
        m.p[i][0]*=1-.052*fall
    # Narrow blind-stitched belt loops, sewn horizontally across both ends.
    # Shape the bow lengthways. Each end uses the actual vertices of the board.
    for i in range(7):
        top,base=[fronts[-1][j][2*i+1:2*i+3] for j in [2,3]]
        key=chart('loop'+str(i),15,max(22,54-i*5))
        def bow(t,d):
            return [m.pt(mix(m.p[l],m.p[r],t)+[0,-d,0],'chest')for l,r in zip(top,base)]
        if i<6:
            a=top;v=0.
            h=110-70*i/6
            for t,d in ([(14/h,12-i*.7),(.34,18.7-i*1.15),(.66,18.1-i*1.12),(1-14/h,11-i*.72),(1,0)] if i<4 else [(.27,12.9-i*.72),(.73,12.6-i*.72),(1,0)]):
                b=bow(t,d)
                m.strip(a,b,key,v,t,True)
                a=b;v=t
        else:
            # Two torn ends curled apart
            p,q=[m.p[j] for j in top]
            b=[m.pt(p+[0,-12,-14],'chest'),m.pt(q+[-3,-10,-11],'chest')]
            c=[m.pt(p+[-7,-17,-31],'chest'),m.pt(q+[-8,-16,-23],'chest')]
            m.strip(top,b,key,0,.24,True)
            m.strip(b,c,key,.24,.5,True)
            p,q=[m.p[j] for j in base]
            b=[m.pt(p+[3,-12,7],'chest'),m.pt(q+[3,-11,13],'chest')]
            c=[m.pt(p+[8,-19,-16],'chest'),m.pt(q+[8,-16,-5],'chest')]
            m.strip(base,b,key,1,.8,True);m.strip(b,c,key,.8,.52,True)
def build():
    pieces=[]
    for n,f in [('head',portrait),('body',torso),('arms',arms),('legs',leggings)]:
        m=Piece(n);f(m);m.finish();pieces.append(m)
    return pieces
