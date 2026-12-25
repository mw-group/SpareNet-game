# all measurements in mm in the fencer's working frame
def portrait(m):
    n=28
    angles=[0,8,17,29,43,59,75,90,104,117,129,141,154,167,180]
    face=chart('face',395,218)
    hair=chart('crow',334,132)
    loops=[]
    # lower jaw rising to tragus, mouth, alae, glabella
    sections=[(1477,46,51,55,0),(1536,49,58,58,0),(1554,53,73,62,0),
      (1560,56,103,67,0),(1574,59,106,72,0),(1586,61,103,76,0),
      (1598,63,110,80,0),(1607,65,107,84,0),(1617,67,107,87,4),
      (1627,68,108,89,23),(1645,71,107,94,13),(1658,72,105,96,6),
      (1673,72,112,97,2),(1690,73,110,98,0)]
    for i,(z,rx,yf,yb,nose) in enumerate(sections):
        a=[]
        for j,_ in ring(n):
            t=radians(angles[min(j,n-j)])*(1 if j<=14 else -1)
            u=sin(t);l=cos(t); front=max(l,0)
            x=rx*u;y=(yf if l>=0 else yb)*l
            zz=z
            if i>=2:
                zz+=([9,27,21,14,8,6,4,1]+[0]*6)[i-2]*(1-front**3)
                if l>0:
                    x*=1+(.22 if i>7 else .19)*front**2
                    y+=(9.5 if i>=8 else 6)*sin(2*t)**2
                    y+=nose*front**80
                    if i==9 and min(j,n-j)==1:y-=3;zz-=5
                    if i==8 and min(j,n-j)==1:y+=4
                    if i in [10,11]:y-=[3,7][i-10]*math.exp(-((abs(x)-32)/18)**2)
                    if i in (6,7):y-=5*(1-front**15)
                if i==13:
                    zz+=13*math.exp(-((x+24)/20)**2)*front-4*abs(u)**4-29*max(-l,0)**2
                    y+=3*front
            w=lerp('chest','neck',smooth((z-1480)/67)) if z<1548 else lerp('neck','head',smooth((z-1548)/39))
            a.append(m.pt(v(x,y,zz),w))
        if i:m.strip(face,loops[-1],a,(i-1)/13,i/13,True,14,[6,7,20,21] if i in (11,12) else [])
        loops.append(a)
    prev=a
    for i,(rx,ry,z) in enumerate([(90,114,1674),(100,118,1700),(97,114,1729),(78,92,1759),(47,60,1775),(20,23,1786)]):
        a=[]
        for j,t in ring(n):
            f=cos(t)
            h=sin(9*t+i*.4)+.55*cos(13*t-i*.4)
            r=1+.051*h
            tilt=[.005,.03,.10,.19,.34,.6][i]
            zz=z+[1,.78,.44,.15,0,0][i]*(17*f-27*abs(sin(t))**2-66*max(-f,0)**1.6)
            zz+=h*[12,8,7,6,6,3][i]+sin(t*3+.1)*5
            if i==0:
                zz+=8-22*max(sin(t),0)*max(f,0)+16*math.exp(-((sin(t)+.27)/.34)**2)*max(f,0)
                if j in (4,23):zz-=26
                if j in (6,7,8,20,21,22):zz=max(zz,1686)
                if j in (1,2,25):zz-=10
            p=v(rx*r*sin(t+tilt)-max(0,i-2)*5,(ry+(13 if f>0 and i==0 else 0))*r*cos(t+tilt)-i*3,zz)
            if i==1 and abs(sin(t))>.8:p[2]=max(p[2],1699)
            if i==1 and f>.5:p[1]=max(p[1],m.p[prev[j]][1]+5)
            if i==0:
                p[1]=max(p[1],m.p[prev[j]][1]+12) if f>.15 else p[1]
                if f<-.5:p[1]=min(p[1],m.p[prev[j]][1]-12)
            a.append(m.pt(p,'head'))
        for j,t in ring(n):
            k=(j+1)%n
            quad=[prev[j],prev[k],a[k],a[j]]
            q=(j+14)%28
            tex=[(q/n,i/6),((q+1)/n,i/6),((q+1)/n,(i+1)/6),(q/n,(i+1)/6)]
            if (i in (2,4) and (j+i//2)%3==0 and not (i==2 and j in (2,8,26))) or (i==5 and j in (0,7,21)):
                p=sum(m.p[b] for b in quad)/4
                H=unit(v(p[0],p[1],0));s=1 if p[0]>0 else -1
                tip=p+H*(23 if i==2 else 23)+v(s*(10+6*sin(j*12)),-5,(11+9*sin(j*37) if i==4 else -11+9*sin(j*65)))
                if i==5:tip=v(p[0]+14,p[1]-9,1800-3*(j%5))
                r=m.pt(tip,'head')
                for k0 in range(4):
                    k1=(k0+1)%4
                    m.face([quad[k0],quad[k1],r],[tex[k0],tex[k1],((q+.5)/n,(i+.5)/6)],hair,True)
            else:m.face(quad,tex,hair,True)
        prev=a
    m.cap('crest',prev,True,48,48)
    for s in (1,-1):
        key=chart('ear'+str(s),49,58)
        last=[loops[i][j*s%n] for i,j in ((11,6),(12,6),(12,7),(12,8),(11,8),(10,8),(10,7),(10,6))]
        for i,(x,y,w,h) in enumerate([(81,4,17,22),(91,4,11,17)]):
            a=[m.pt(v(s*(x+5*sin(t)),y+w*cos(t)-7*sin(t),1651+h*sin(t)),'head') for j,t in ring(8)]
            m.strip(key,last,a,i/2,(i+1)/2,s<0)
            last=a
        m.cap('outer'+str(s),a,s<0,22,28)
portrait(models['head'])

def trunk(m):
    n=28
    skirt=chart('skirt',478,165);waist=chart('waist',374,86)

    levels=[
    (732,226,166,182),(805,211,162,164),(904,198,145,153),(982,180,128,133),
    (1024,161,112,114),(1031,165,117,119),(1045,171,122,124),(1064,161,112,113),
    (1093,171,123,121),(1116,166,116,117),(1150,159,114,114),
    ]
    ls=[]
    for i,(z,w,f,b) in enumerate(levels):
        a=[]
        for j,t in ring(n):
            u,l=sin(t),cos(t);s=1 if u>=0 else -1; k='R' if s>0 else 'L'
            U,L=abs(u),abs(l);B=max(0,-l);F=max(0,l)
            x=w*sins(t,.9);y=(f if l>0 else b)*coss(t,.92);zz=z
            wave=(sin(8*t-.32)+.5*cos(13*t+.3)+.6*sin(5*t+1))
            if i<=4:
                drape=[1,.77,.49,.28,.1][i]
                zz+=drape*(12*sin(3*t)-11*cos(t*4))-8*u
                if i==0:
                    zz+=-23+21*sin(j*75)+19*sin(5*t)+12*U**7-39*sin(t*3+.36)+24*u
                    if j in (0,14,7,21):zz+=42
                    if j in (3,17,13,25):zz-=45
                    if j in (2,12,26,16):zz-=64
                if i==1:zz=max(zz,ls and m.p[ls[0][j]][2]+23)
                x+=drape*(6+8*wave*u);y+=drape*(l*13*wave-8)
                y+=F**.68*U*(45+13*(s<0))*[1,1,.88,.46,0][i]
                x+=u*U*(10 if s<0 else 6)*[1,.9,.46,.19,0][i]
                g=smooth((1018-zz)/117)
                # The two flaps take independent rotations and follow each thigh toward the sides
                thigh=lerp('legL','legR',smooth(.5+x/92))
                clothwt=lerp('skirtB','skirtF',smooth(.5+y/130))
                weights=lerp('hips',lerp(clothwt,thigh,.17+.80*U**1.55),g)
            elif i<=10:
                zz+=-8*u+5*sin(2*t)
                if i>=8:
                    y+=wave*l*[7,9,7][i-8];x+=wave*u*8
                    zz+=sin(t*4+.5)*9
                weights=lerp('hips','spine',smooth((z-1042)/120))
                if i==10:
                    zz=1199+70*U**4
                    if min(j,n-j) in (6,7,8):
                        t={6:-pi/3,7:-pi/2,8:-2*pi/3}[min(j,n-j)]
                        U0,line=limb(k,s)
                        x,y,zz=line(133)+U0*66*sin(t)+Y*66*cos(t)
                        weights=lerp('chest','arm'+k,.42 if min(j,n-j)==6 else .61)
            a.append(m.pt(v(x,y,zz),weights))
        if i:
            if i<=4:key=skirt;r=[.05,.31,.57,.85,1]
            else:key=waist;r={4:0,5:.062,6:.151,7:.238,8:.42,9:.586,10:1}
            m.strip(key,ls[-1],a,r[i-1],r[i],True,7,fray=65 if i==1 else 0)
        ls.append(a)
    wrapshoulders(m,ls[-1])
def limb(k,s):
    A,E=[a*1000 for a in bones['arm'+k][1:]]
    W=bones['fore'+k][2]*1000
    U=v(s*.642788,0,.766044)
    def line(d):return mix(A,E,d/315) if d<=315 else mix(E,W,(d-315)/267)
    return U,line
def armw(k,d,u=0):
    if d<176:return lerp('shoulder'+k,'arm'+k,smooth((d+30+17*u)/146))
    if d<490:return lerp('arm'+k,'fore'+k,smooth((d-255)/120))
    return lerp('fore'+k,'hand'+k,smooth((d-536)/81))
def sleeve(m,seam,k,s):
    U,line=limb(k,s)
    prev=seam
    key=chart('sleeve'+k,169,100)
    for i,(d,rx,ry) in enumerate([(204,80,71),(244,83,76),(266,75,70),(257,59,55)]):
        i+=3
        a=[]
        for j,_ in ring(12):
            t=(j-5)*pi/6
            # first corner is underneath and to the rear
            u=sin(t);l=cos(t)
            r=sin(5*t+i*.6)*.068+.05*sin(3*t)
            off=[3,4,8,15,10,8,4][i]*sin(t*3+.6)-max(0,l)**2*[0,0,0,8,27,45,44][i]
            p=line(d+off)+U*rx*u*(1+r)+Y*ry*l*(1+r)
            a.append(m.pt(p,armw(k,d,u)))
        m.strip(key,prev,a,(i-3)/4,(i-2)/4,s<0)
        prev=a
trunk(models['body'])

def lower(m):
    key=chart('hips',268,58)
    loops=[]
    for i,(z,w,f,b) in enumerate([(1056,139,90,92),(892,157,80,105)]):
        a=[]
        for j,t in ring(20):
            x=w*sins(t,.9);y=(f if cos(t)>0 else b)*coss(t,.89)
            k='R' if x>0 else 'L'
            a.append(m.pt(v(x,y,z-abs(cos(t))**3*14*(i==1)),lerp('hips','leg'+k,[0,.25][i]*smooth(abs(x)/50))))
        if i:m.strip(key,loops[-1],a,0,1,False,5)
        loops.append(a)
    bridge=[m.pt(v(0,y,z),'hips') for y,z in [(0,841)]]
    for k,s in sides.items():
        prev=[loops[-1][j*s%20] for j in range(11)]+bridge
        key=chart('pant'+k,176,166);band=chart('shin'+k,136,104);shoe=chart('boot'+k,163,91)
        for i,(z,x,y,w,d,b) in enumerate([
          (839,90,0,83,103,106),(787,92,0,78,95,91),(689,93,4,78,87,85),
          (605,92,9,69,81,77),(564,88,14,81,79,74),(532,86,17,74,76,72),
          (509,87,17,65,65,66),(480,88,6,80,76,71),(455,88,3,69,60,68),
          (432,88,-2,76,69,72),(412,88,-6,53,50,59),(396,88,-6,59,54,65),
          (361,89,-9,57,53,64),(315,89,-9,51,46,57),(238,89,-10,38,42,43),
          (181,88,-10,34,39,37),(171,88,-8,45,47,46),(142,88,-6,40,51,47),
          (102,88,-1,40,58,55),(79,89,4,46,92,62),(59,89,38,50,141,104),
          (33,89,56,54,146,125),(19,89,56,56,150,127),(0,89,56,54,147,125)]):
            a=[]
            if i==13:continue
            for j,t0 in ring(12):
                t=(j-5)*2*pi/12+pi/2
                u=sin(t);l=cos(t);h=sin(4*t+i*.85+1.5*s)
                zz=z;xx=x+w*u;yy=y+(d if l>0 else b)*l
                if i<11:
                    zz+=(11*h+11*cos(t+i*1.7+s))*(1 if i<9 else .25)
                    if i>2 and i<10:
                        xx+=u*6*h;yy+=l*7*sin(3*t+1.8*i)
                    if i==0:zz-=max(0,-u)**2*22
                    xx=max(6,xx)
                elif i<18:
                    zz+=7*sin(t+s*i*.42)
                else:
                    q=max(0,l)
                    if i>18:
                        xx=x+w*sins(t,.8)*(1+.15*l)+q*(i-18)*2.9
                        yy=y+(d if l>0 else b)*coss(t,.78)
                        zz-=q**2*[0,4,13,3,0,0][i-18]
                    if i==23:zz+=max(0,l-.73)*22
                if i<3:weights=lerp('hips','leg'+k,[.65,.93,1][i])
                elif i<14:weights=lerp('leg'+k,'shin'+k,smooth((594-zz)/150))
                else:weights=lerp(lerp('shin'+k,'foot'+k,smooth((159-z)/87)),'toe'+k,smooth((yy-92)/94))
                a.append(m.pt(v(s*xx,yy,zz),weights))
            if i<=10:q=key;v0=i/11;v1=(i+1)/11
            elif i<=15:q=band;v0=([0,1,2,2,3][i-11])/4;v1=v0+.25
            else:q=shoe;v0=(i-16)/8;v1=(i-15)/8
            m.strip(q,prev,a,v0,v1,s<0,11)
            prev=a
        m.cap('sole'+k,prev,s<0,43,91)
lower(models['legs'])

def gauntlet(m):
    for k,s in sides.items():
        U,line=limb(k,s)
        key=chart('wrap'+k,133,156);hand=chart('fist'+k,125,85)
        for i,(d,w,r) in enumerate([(234,44,43),(260,43,43),(296,41,42),(318,43,42),(345,42,42),(375,47,47),(402,49,49),(430,45,46),(476,38,41),(522,31,35),(562,27,32),(583,27,31),(604,29,35),(624,32,39),(645,34,43),(663,35,44),(684,39,43),(700,34,39),(711,22,32)]):
            a=[]
            for j,t in ring(12):
                u=sin(t);l=cos(t)
                if i>=12:u=sins(t,.72);l=coss(t,.72)
                bend=max(0,-u)*max(0,.55+l)*[0,0,0,0,0,0,0,0,0,0,0,0,.26,.78,1,.77,.2,0,0][i]
                dx=w*u-17*bend+3*max(0,u)**2*(i>=13)
                dy=r*l+7*bend+(min(i-13,2)*3 if i>13 else 0)
                off=(sin(2*t)*3 if i<11 else 0)-max(0,l)**2*max(0,45-18*i)
                if i>13:off+=l*min(10,2*(i-13))
                if i>=12:
                    dx*=.96;dy*=.99
                    # metacarpals fan toward the first knuckles and roll under the palm
                    if i>=14:dx+=6*max(0,u)*sin(pi*(i-14)/4)
                    if j in [0,11,10]:
                        jj=[0,11,10].index(j)
                        dx+=[[0,0,1],[-5,-3,-2],[-6,-5,-3],[-5,-7,-6],[0,-5,-5],[0,1,1],[0,0,0]][i-12][jj]
                        dy+=[[2,3,2],[6,4,2],[11,9,4],[8,7,2],[-2,-3,-1],[0,0,0],[0,0,0]][i-12][jj]
                    if j in (0,6):dx-=max(0,i-12)*1
                    off-=max(0,-l)**2*max(0,i-14)*2
                    off+=max(0,u)*min(5,2*(i-12))
                p=line(d+off)+U*dx+Y*dy
                a.append(m.pt(p,armw(k,d,u)))
            if i:
                if i<=10:m.strip(key,prev,a,(i-1)/10,i/10,s<0,9)
                else:m.strip(hand,prev,a,(i-11)/8,(i-10)/8,s<0,9)
            prev=a
        m.cap('palm'+k,a,s<0,39,37)
gauntlet(models['hands'])
