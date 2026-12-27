from core import *
copy={}
def portrait(m):
    p,w,f,tex=old(0)
    for a,t in zip(p,w):m.pt(a,t,'hero')
    # Keep the portrait, ear and visible hair charts in source texel space.
    groups=shells(hero.models[0]['f'])
    for key,inds,rect in [
        ('portrait',groups[0],(5,440,322,176)),
        ('fringe',[i for i in groups[1] if i<810 or i>=1172],(5,704,184,25)),
        ('crown',[i for i in groups[1] if 934<=i<1096],(5,738,184,25)),
        ('ear1',groups[2],(198,704,31,27)),('ear2',groups[3],(238,704,31,27)),
        ('part',groups[4],(278,704,26,26)),('tip1',groups[5],(313,704,15,15)),('tip2',groups[6],(313,728,15,15))]:
        chart(key,*rect)
        lo=tex[inds].min((0,1));d=tex[inds].max((0,1))-lo
        copy[key]=lo,d
        # Remove three half-loops on the back of the cranium behind the
        # ear line. Every vertex of the face and every hair lock stays.
        for i in inds:
            tri=f[i].copy();uv=tex[i].copy()
            if key=='portrait':
                for j,idx in enumerate(tri):
                    if idx//28 in (4,6,8) and 8<=idx%28<=20:
                        tri[j]-=28
                        options=tex[np.where(f==tri[j])]
                        uv[j]=min(options,key=lambda a:abs(a[0]-uv[j,0]))
            if len(set(tri))==3:m.face(tri,(uv-lo)/d,key)
    # The two hair boundaries are the inner edges of the rope. A single
    # wound drab roll sits between them, dipping towards the nape.
    k=chart('roll',5,625,322,70)
    def coil(t):
        x=-sin(t);z=cos(t)
        flat=smooth((x-.32)/.61)
        return x,z,1714+17*z-6*x+2.2*cos(3*t)+1.9*sin(5*t),flat
    for i in range(28):
        x,z,Y,flat=coil(i*pi/14)
        p0=m.p[i+418];p1=m.p[i+480]
        p0[1]=max(Y-22+3*flat,m.p[390+i][1]+3)
        p1[1]=min(Y+15-3*flat,m.p[508+i][1]-5)
        p1[0]=.26*p1[0]+.74*x*(95-flat*11)
        p1[2]=.26*p1[2]+.74*(117*z+4)
    # The rope presses the nine raised tips flat against the crown.
    for i in range(536,545):
        q=m.p[i];q[1]-=8+(i%4)*1.6
        q[0]*=.76;q[2]*=.78
    a=list(range(432,446))+list(range(418,432));v=1.
    for row,(r,h,vv) in enumerate([(120,-20,.776),(131,0,.51),(116,23,.235),(0,0,0)]):
        b=[]
        if row==3:b=list(range(494,508))+list(range(480,494))
        else:
            for j in range(24):
                t=2*pi*j/24+pi
                x,z,Y,flat=coil(t)
                phase=10*t+vv*5+.57*sin(3*t)
                groove=cos(phase)*2+sin(3*t+vv)*1.8
                X=x*(r+groove)-flat*(10+3*x)
                Z=(r+21+groove)*z+3+max(z,0)*7
                y=Y+h*(1-.22*flat)+groove*h*.046
                b.append(m.pt((X,y,Z),{'head':1},'roll'))
        m.strip(a,b,k,v,vv,True)
        a=b;v=vv

def arms(m):
    p,w,f,tex=old(2)
    for s,h in sides:
        base=228 if s==1 else 0
        k=chart('mitt'+h,658,440+166*(s>0),105,156)
        # Socket under sleeve, a double fold at the elbow, a turned glove cuff.
        for row,(dist,r,fore,v) in enumerate([(223,42,0,0),(270,44,.032,.111),(309,47,.4,.21),(342,49,.81,.31),(387,48,1,.395),(410,48,1,.46),(428,54,1,.5),(467,50,1,.551),(523,45,1,.613),(588,43,1,.694),(0,0,0,.72)]):
            b=[]
            for j in range(12):
                t=2*pi*j/12
                if row==10:
                    i=base+120+j
                    # Turn the wrist binding in over the hand joint. The
                    # forearm and hand can twist almost half a revolution.
                    b.append(m.pt(p[i],{'fore'+h:.71,'hand'+h:.29},'fist'+h))
                    continue
                d=dist+sin(2*t+row*.83+s)*[0,5,8,6,6,6,6,6,5,4,4][row]
                if not row:d=[189,203,225,232,231,231,234,237,237,234,220,198][j]
                P=home['arm'+h];A=home['fore'+h];B=home['hand'+h]
                C=blend(P,A,min(d,315)/315)+(B-A)*max(0,d-315)/267
                R=r+(1.8*sin(t*3+row*1.7)+1.6*cos(t*2+row))*(row>0)
                # Allow clearance inside the narrower original sleeves.
                if row<2:
                    R-=(.48,.62,1,1,.52,.12,0,0,0,0,.12,.42)[j]
                q=C+vec(s*.643,.766,0)*R*sin(t)+vec(0,0,1)*R*cos(t)
                if row==9:
                    R=43+sin(t*2)*1.5
                    q=B+unit(B-A)*(6+sin(3*t)*2.8)+R*vec(s*.643*sin(t),.766*sin(t),cos(t))
                b.append(m.pt(q,{'arm'+h:1-fore,'fore'+h:fore},'arm'+h))
            if row:m.strip(a[9:]+a[:9],b[9:]+b[:9],k,v0,v,s==1)
            a=b;v0=v
        start=a[0]
        for i in range(base+132,base+228):
            t={'fore'+h:.11,'hand'+h:.89} if i<base+144 else w[i]
            m.pt(p[i],t,'fist'+h)
        offset=442*(s>0)
        for typ,lo,hi in [('fist',240,432),('fingertips',432,442)]:
            take=np.arange(lo+offset,hi+offset);corner=tex[take].min((0,1));span=tex[take].max((0,1))-corner
            if typ=='fingertips':
                key=chart(typ+h,198+32*(s>0),740,23,24);copy[key]=(corner,span)
            else:
                key=k;copy[typ+h]=(corner,span)
            for i in take:
                uv=(tex[i]-corner)/span
                if typ=='fist':uv[:,1]=.72+.28*(1-uv[:,1])
                m.face(f[i]-base-120+start,uv,key)

def jacket(m):
    # The shoulder is an annulus, split at the underarms into a trunk and two sleeves.
    k=chart('yoke',5,5,758,224)
    # Three soft felt rolls. Cross sections are drawn in the relaxed stance,
    # then mapped back into bind space. The back and breast share the same
    # rolled edges, including the turn around the outside of each shoulder.
    xx=[0,.126,.253,.381,.514,.634,.748,.849,.925,.97,.995,1.]
    zz=[1,.995,.992,.993,.985,.969,.932,.865,.754,.558,.289,0]
    # width, depth, height, distance down the painted cloth, arm influence
    rows=[
        (60,69,1511,0,0),(67,76,1531,.043,0),(95,89,1533,.092,0),
        (184,103,1531,.155,.085),(272,120,1534,.231,.19),
        (352,139,1537,.304,.25),
        (378,152,1533,.361,.268),(396,166,1521,.411,.284),
        (401,170,1501,.464,.305),(393,162,1481,.514,.323),
        (372,144,1470,.556,.338),
        (391,158,1460,.595,.346),(400,165,1443,.637,.358),
        (399,165,1423,.676,.37),(389,155,1408,.714,.39),
        (364,136,1400,.751,.411),
        (371,147,1393,.784,.429),(377,154,1377,.823,.45),
        (375,154,1357,.869,.48),(363,145,1341,.916,.509),
        (344,126,1332,.96,.548)]
    for row,(width,depth,H,v,wa) in enumerate(rows):
        b=[]
        for j in range(44):
            t=j*pi/22;co=cos(t);si=sin(t);s=1 if j<=22 else -1
            h='L' if s>0 else 'R'
            n=11-abs(j%22-11)
            zsign=1 if co>=0 else -1
            fac=smooth((row-1.45)/3.2)
            fx=blend(abs(si),xx[n],fac)
            fz=blend(abs(co),zz[n],fac)
            x=width*fx;z=depth*fz
            def bell(d,r):return math.exp(-(d/r)**2)
            # Front ties stay parallel. Back ties pull each pillow towards
            # the centre of the spine. Compress without cutting a hard groove.
            strap=np.interp(v,[0,.22,.36,.47,.556,.683,.751,.96],[168,160,151,153,154,154,154,154] if zsign>0 else [168,160,143,100,74,6,-21,-112])
            pinch=bell(x-abs(strap),37)*fac
            trough=bell(x-254,82)*bell(z,107)
            outer=smooth((x-185)/212)
            # The corners droop from the neck, the centres are worn down.
            q=sin(t*5+.41*row)+.69*cos(9*t-.22*row)+.52*sin(7*t+row*.49)
            ripple=sin(t*4-.48*s)+.6*cos(t*7+.62*row)
            sag=outer*(25+6*s+6*ripple)
            crown=smooth((10-row)/4)
            y=H-sag+fac*(3*q+2*ripple+4*bell(x-212,100))
            y-=crown*(23*trough+14*pinch)
            y+=smooth((row-11)/8)*(7*pinch+7*bell(x,100))
            y+=(-1 if co>=0 else 1)*smooth((10-row)/4)*bell(x,115)*(15 if co>0 else 7)
            if row<=4:
                y-=smooth((4.5-row)/2.3)*(7+3*co)
                if row==0:y=1509-2*co
                if row==1:y=1539-19*co
                if row==2:y=1530-22*co+1.6*q
            if 3<=row<=6:
                y-=12*bell(x-44,78)*smooth(co*1.7)*bell(row-3.5,1.43)
                y+=5*bell(x-125,97)*smooth(-co*1.7)
            if row>=16:y-=bell(x,158)*smooth((row-16)/4)*12
            if zsign<0 and 3<=row<=7:
                y-=10*bell(x-45,63)*bell(row-4.8,1.84)
            # Plush facing rolls back under the strap. The strain at the
            # middle of each stack varies a little along the welt.
            z+=fac*fz*(2.8*ripple+1.7*q-10*pinch)
            x+=fac*fx*(2.8*q+2.4*ripple)
            if row>=5:
                z+=fz*(1.8*sin(10*t+.59*row)+1.6*cos(7*t+.25*row))
            if n==0:x=0
            if n==11:z=0
            arm=wa*smooth((x-78)/266)
            sh=.50*smooth((x-62)/210)*(1-arm)
            neck=[.36,.78,.48,.11][row] if row<4 else 0
            W={'chest':1-arm-sh-neck,'shoulder'+h:sh,'arm'+h:arm,'neck':neck}
            ca=1-arm*(1-cos(math.radians(33)));sa=arm*sin(math.radians(33))
            d=ca*ca+sa*sa
            x,y=168+(ca*(x-168)-sa*(y-1455))/d,1455+(ca*(y-1455)+sa*(x-168))/d
            b.append(m.pt((s*x,y,z*zsign),W,'pad'))
        if row:m.strip(a[33:]+a[:33],b[33:]+b[:33],k,v0,v,True)
        a=b;v0=v
    # Turned under-lip. Sit over two swept raglan roots.
    rim=[]
    for j in range(44):
        s=1 if j<=22 else -1;h='L' if s>0 else 'R'
        n=11-abs(j%22-11)
        X,Y,Z=[(0,1315,137),(49,1310,135),(93,1316,125),(135,1318,96),
               (173,1319,74),(216,1331,84),(251,1349,88),(287,1369,91),
               (311,1391,82),(328,1412,61),(339,1422,32),(344,1426,0)][n]
        arm=[0,0,.014,.05,.14,.28,.46,.57,.63,.65,.68,.7][n]
        sh=.35*smooth((n-2)/3)*(1-arm)
        rim.append(m.pt((X*s,Y,Z*(1 if cos(j*pi/22)>=0 else -1)),{'arm'+h:arm,'shoulder'+h:sh,'chest':1-arm-sh},'root'))
    m.strip(a[33:]+a[:33],rim[33:]+rim[:33],k,v0,1,True)
    seams={}
    for s,h in sides:
        seam=[rim[(4*s)%44]]
        for X,Y,Z,arm in [(193,1304,48,.23),(199,1291,0,.28),(193,1304,-48,.23)]:
            seam.append(m.pt((s*X,Y,Z),{'arm'+h:arm,'chest':.67-arm,'shoulder'+h:.33},'pit'))
        seam.append(rim[(18*s)%44]);seams[h]=seam
        # unroll each sleeve at the armpit
        a=seam[2::-1]+[rim[(s*i)%44] for i in range(5,18)]+seam[4:2:-1]
        k=chart('sleeve'+h,455+159*(s>0),239,150,132)
        v0=0
        for ri,(dist,rad,arm,v) in enumerate([(169,78,.65,.215),(193,77,.84,.38),(218,76,.96,.52),(234,77,.99,.634),(249,74,1,.76),(265,72,1,.88),(271,62,1,1)]):
            b=[]
            for i in range(12):
                t=(i-3)*pi/6
                d=dist+sin(2*t+ri*.69+s)*6*(ri<5)
                d+=min(0,sin(t))*(10 if ri==0 else 5)
                if ri<2:d+=max(0,sin(t))*(6-2*ri)
                rad1=rad+3.5*cos(t*3+ri*.91+s)+1.5*sin(4*t)
                if ri==6:rad1=62
                if ri<5:rad1-=4.3+1.2*max(0,3-ri)
                if sin(t)<0:rad1+=sin(t)*5*smooth((6-ri)/2)
                q=blend(home['arm'+h],home['fore'+h],d/315)+vec(s*.643,.766,0)*rad1*sin(t)+vec(0,0,rad1*cos(t))
                # Hold the inset close to the elbow. Ease the outside of the
                # left sleeve when the pole is drawn behind the back.
                phi=smooth((ri-1)/3)*smooth((3-abs(i-8))/2.7) if h=='L' else 0
                turn=arm-.062*phi
                if i==10 and h=='L' and ri==0:q[1]+=6
                if i in [0,1,11] and ri>1:q-=vec(s*.643,.766,0)*(12 if i==0 else 11)*smooth((ri+.24)/2.8)
                if ri<3 and i in (2,3,4,5,6,7,8,9,10):
                    # Fold the upper arm through the underside of the pad.
                    turn-=.076*(1-ri/3)
                    q-=vec(s*.643,.766,0)*max(0,sin(t))*(6-2*ri)
                if row==9:
                    R=43+sin(t*2)*1.5
                    q=B+unit(B-A)*(6+sin(3*t)*2.8)+R*vec(s*.643*sin(t),.766*sin(t),cos(t))
                b.append(m.pt(q,{'arm'+h:turn,'shoulder'+h:(1-turn)*.5,'chest':(1-turn)*.5},'upper'+h))
            m.strip(a,b,k,v0,v,s>0)
            a=b;v0=v
    # Torso from the shared underarm all the way to the rolled hem
    a=[rim[i] for i in range(4)]+seams['L']+[rim[i] for i in range(19,26)]+seams['R'][::-1]+[rim[i] for i in range(41,44)]
    assert len(a)==24
    k=chart('quilt',5,239,440,191)
    v0=0
    for r,(Y,X,F,B,V) in enumerate([
           (1278,183,143,129,.08),(1234,180,138,124,.16),(1202,169,128,115,.225),
           (1169,176,136,123,.295),(1113,177,135,120,.415),(1087,166,123,112,.475),
           (1042,177,129,121,.57),(990,181,130,119,.68),(966,177,121,116,.727),
           (922,191,139,125,.815),(888,199,147,133,.89),(872,195,143,130,.926),
           (854,202,150,136,.962),(839,190,138,128,1)]):
        b=[]
        for i in range(24):
            a0=i*pi/12;s=1 if i<=12 else -1;h='L' if s>0 else 'R'
            n=6-abs(i%12-6)
            front=cos(a0)>0
            tx=[0,.27,.528,.744,.883,.972,1][n];tz=[1,.982,.909,.79,.59,.33,0][n]
            dx=X*tx;dz=(F if front else B)*tz
            corr=sin(3*a0+r*.47)+.55*cos(8*a0-.77*r)
            tuck=(i%2==0)
            dx+=tx*(2*corr-5*tuck)
            dz+=tz*(2*corr-5*tuck)
            # gusset folded in along each side, bounded by continuous cloth
            if n==6:dx-=1*smooth((r-7)/4)
            if n==5:dz-=13*smooth((r-7)/4);dx+=10*smooth((r-7)/4)
            if n==6:dx+=3*smooth((r-7)/4)
            if n in [2,3,4,5] and r<3 and front:dz-=3
            if s<0 and n in [4,5] and r<4 and front:dx-=4
            if s>0 and n in [3,4] and r in [1,2,3] and not front:dx-=3
            if r<=4:
                bias=smooth((5-r)/3.35)
                dx-=tx*(18 if n>=4 else 7)*bias
                dz-=tz*(31 if front else 21)*bias + (8 if n in [3,4,5] else 0)*bias
            if r>=9:
                dx-=smooth((r-8)/4)*tx*(2 if n<5 else 6)
                if not front:dz+=smooth((r-8)/4)*tz*7
            if not front and s==1 and n in [2,3,4] and r>=3:
                dz-=[0,0,0,7,14,16,15,10,9,9,5,3,2,1][r]*[.68,1,.67][n-2]
            if front and r>=7:
                dz+=smooth((r-6)/4)*[1,4,6,12,21,3,0][n]
                dx+=smooth((r-6)/4)*[0,2,9,10,6,0,0][n]
            if 4<=r<=10 and front:
                # ease in the corner towards the high knee
                amount=[.1,.25,.67,1,1,.83,.33][r-4]
                dx+=amount*[0,0,3,6,11,6,3][n]
                dz+=amount*[2,4,7,11,13,6,0][n]
            # Cut the sides nearly straight. Keep the shaped pocket round
            # the flask and the hem allowance over the moving thighs.
            if r<4:
                fullness=[16,18,24,12][r]
                dx+=tx*fullness*[0,.27,.41,.54,.64,.74,.76][n]
                dz+=tz*[3,3,11,3][r]*(1 if front or r<3 else .28)
            if r<=3 and s==1 and n in [4,5,6]:
                dx-=[2,4,7,7][r]*(.8 if n==4 else 1)
            if r<=3 and s==-1 and n in (4,5):
                dx-=[3,4,3,1][r]
            dy=Y+(1.1 if r>9 else 3)*corr+16*smooth((r-6)/5)
            spine=smooth(1-abs(Y-1113)/(125 if Y<1113 else 167))
            W={'spine':spine,'chest' if Y>1113 else 'hips':1-spine}
            if r==0 and n>=4:W.update({'arm'+h:.09*(n-3)/3,'shoulder'+h:.18*(n-3)/3})
            if r>=7:
                t=smooth((1022-Y)/186)
                leg=t*((.065+.15*tx+.4*max(0,n-4)) if front else .19+.38*tx) if n else 0
                cloth=t*(.825-.13*tx-.36*max(0,n-4) if front else .61-.49*tx)
                if not front and s==1 and n in [1,2,3,4]:
                    cloth+=.24*t;leg*=.62
                W={'leg'+h:leg,'hips':1-leg-cloth,'skirtF' if front else 'skirtB':cloth}
            if not front and s==1 and n in [1,2,3,4] and r in [4,5,6,7,8]:
                beta=[.24,.52,.73,.61,.41][r-4]*(.51 if n in [1,4] else 1)
                W={bone:weight*(1-beta) for bone,weight in W.items()}
                W['skirtB']=W.get('skirtB',0)+beta
            b.append(m.pt((s*dx,dy,dz*(1 if front else -1)),W,'waist' if r>=7 else 'body'))
        m.strip(a[18:]+a[:18],b[18:]+b[:18],k,v0,V,True)
        a=b;v0=V

def leggings(m):
    # Narrow seat and front gusset
    k=chart('seat',456,381,153,49)
    for r,(Y,X,F,B) in enumerate([(1007,134,83,88),(946,142,81,93),(891,152,81,98)]):
        b=[]
        for j in range(16):
            t=pi*j/8;h='L' if j<8 else 'R'
            l=[0,.07,.24][r]*smooth(abs(sin(t))*3)
            b.append(m.pt((X*sin(t),Y+abs(sin(t))*r*5,(F if cos(t)>0 else B)*cos(t)),{'hips':1-l,'leg'+h:l},'seat'))
        if r:m.strip(a,b,k,(r-1)/2,r/2,True)
        a=b
    seat=b
    cr=m.pt((0,832,0),{'hips':1},'seat')
    oldp,oldw,oldf,olduv=old(3)
    for s,h in sides:
        k=chart('leg'+h,338+160*(s>0),440,151,323)
        a=[cr]+[seat[(i*s)%16] for i in range(9)]
        v0=0
        # Rows spiral in opposite directions through the collapsed knee folds
        rows=[(836,70,78,0,.41,.056),(769,66,77,0,.768,.124),(661,69,80,7,1,.222),
              (554,70,76,13,.78,.325),(523,59,69,16,.57,.36),
              (494,72,66,13,.24,.392),(466,57,58,6,.09,.424),(447,64,60,3,0,.446),
              (434,51,53,-1,0,.46),(414,56,57,-4,0,.484),(384,55,56,-7,0,.516),
              (345,53,55,-11,0,.558),(244,39,46,-10,0,.65),(157,34,39,-6,0,.716),
              (135,44,45,-8,0,.75),(110,40,51,-2,0,.78)]
        for r,(Y,X,D,Z,l,v) in enumerate(rows):
            if r>=3:r+=1
            b=[]
            for j in range(10):
                t=(j-2.5)*pi/5
                a0=t+.06*sin(r*1.93+s)*smooth((11-r)/2)
                crinkle=sin(2*t+1.64*r)+.57*cos(3*t-.8*r+s)
                R=1+crinkle*(.062 if 1<=r<=8 else .021)
                x=(91 if r<4 else 87)+X*sin(a0)*R
                y=Y+crinkle*(11 if r<8 else 3.5)
                z=Z+D*cos(a0)*R
                if j==0 and r==0:y-=28
                if r in (1,2) and j in [1,2,3,4]:
                    if r==2:l=.947
                    else:l=.721
                elif r==1:l=.768
                elif r==2:l=1
                W={'leg'+h:l,('hips' if r<=2 else 'shin'+h):1-l}
                if r>13:
                    foot=[.055,.20,.56][r-14]
                    W={'foot'+h:foot,'shin'+h:1-foot}
                b.append(m.pt((x*s,y,z),W,'pants'+h if r<=8 else 'wrap'+h))
            if r==11:
                # Draw the knot out of the rear surface. Two hanging tabs split
                # from the end. No buried caps at either root.
                for i in range(10):
                    if i==7:continue
                    m.strip([a[i],a[(i+1)%10]],[b[i],b[(i+1)%10]],k,v0,v,s>0,i/10,(i+1)/10,False)
                knot(m,s,h,[a[7],a[8],b[8],b[7]])
            else:m.strip(a,b,k,v0,v,s>0)
            a=b;v0=v
        # Soft toe box turns over the old outsole and heel
        offset=0 if s<0 else 276
        for row,(idx,v) in enumerate([(257,.82),(269,.898),(281,.947),(293,.972),(305,1)]):
            b=[]
            for i in range(12):
                j=offset+idx+(i-1)%12
                q=oldp[j].copy()
                if row==0:q[1]+=4*cos((i-3)*pi/6);q[2]-=4
                if row==1:q[1]-=2.8*sin(i*2.1)
                b.append(m.pt(q,oldw[j],'shoe'+h))
            if row==0:m.strip(a,b,k,v0,v,s>0)
            else:
                for i in range(12):
                    j=(i+1)%12
                    m.face([a[i],a[j],b[j],b[i]],[(i/12,v0),((i+1)/12,v0),((i+1)/12,v),(i/12,v)],k,s>0)
            v0=v;a=b
        key=chart('sole'+h,263+25*(s>0),739,17,25)
        lo=offset+305
        for f in oldf[(oldf.min(1)>=lo)&(oldf.max(1)<lo+12)]:
            m.face([a[(i-lo+1)%12] for i in f],np.array([[(s*oldp[i,0]-31)/119,(oldp[i,2]+72)/280] for i in f]),key)

def knot(m,s,h,a):
    key=chart('tie'+h,618+77*(s>0),381,69,49)
    def loop(points):return [m.pt((s*(87+x),y,z),{'shin'+h:1},'tie'+h) for x,y,z in points]
    b=loop([(19,422,-74),(-18,419,-73),(-16,394,-68),(16,393,-68)])
    c=loop([(18,407,-98),(-19,405,-96),(-17,389,-85),(17,387,-86)])
    # j=7 is lateral, j=8 medial. Fold back through the knot.
    m.strip(a,b,key,0,.22,s>0)
    # Rim of the knot before the fork
    mid=loop([(0,402,-98),(0,389,-85)])
    for i in [1,3]:
        m.strip([b[i],b[(i+1)%4]],[c[i],c[(i+1)%4]],key,.22,.41,s>0,i/4,(i+1)/4,False)
    for i in [0,2]:
        m.strip([b[i],b[i+1]],[c[i],mid[i//2],c[i+1]],key,.22,.41,s>0,i/4,(i+1)/4,False)
    for j,(head,d) in enumerate([([c[0],mid[0],mid[1],c[3]],1),([mid[0],c[1],c[2],mid[1]],-1)]):
        x=d*(26+s*4);Y=340+s*d*6
        tail=loop([(x+10,Y,-95-d*5),(x-10,Y-6,-97-d*5),(x-10,Y-3,-84-d*5),(x+10,Y+3,-82-d*5)])
        if j:head=head[2:]+head[:2];tail=tail[2:]+tail[:2]
        m.strip(head,tail,key,.41,.88,s>0,j/2,(j+1)/2)
        m.face(tail,[(j/2,.88),(j/2+.125,.88),(j/2+.125,1),(j/2,1)],key,s>0)

def make():
    parts=[]
    for k,fn in zip(['head','body','arms','legs'],[portrait,jacket,arms,leggings]):
        m=Part(k);fn(m);parts.append(m.finish())
    return parts
