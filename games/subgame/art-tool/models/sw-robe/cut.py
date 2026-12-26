# In the hero script's frame: right, anterior, up in millimetres.
def remap(m,a,b,key,v0,v1,rev=False):
    """Join unequal spans by advancing the nearer next stitch."""
    i=j=0
    while i<len(a)-1 or j<len(b)-1:
        h=(i+1)/(len(a)-1);l=(j+1)/(len(b)-1)
        f=[a[i]];t=[(i/(len(a)-1),v0)]
        if h<=l+1e-5:
            i+=1;f.append(a[i]);t.append((h,v0))
        if l<=h+1e-5:
            f.append(b[j+1]);t.append((l,v1))
        f.append(b[j]);t.append((j/(len(b)-1),v1))
        if l<=h+1e-5:j+=1
        m.face(f,t,key,rev)
def keep(m,orig,fidx,key):
    for i in fidx:
        m.face(orig.f[i],orig.tex[i],key)
def initcopy(m,orig):
    m.p=[p.copy() for p in orig.p];m.w=orig.w.copy()

# Transfer original UV colours by corresponding triangle index. The input GLB
# splits vertices only at UV seams. Its triangle order is the sculpt order.
copyUV={}
def transfer(m,raw,n,tag,which,wh):
    used=[]
    for i in which:
        f=raw.f[i];idx=n.f[i]
        assert np.max(abs(np.array(raw.p)[f]-n.p[idx]))<.05,(tag,i,f,idx, np.array(raw.p)[f],n.p[idx])
        for a,b in zip(f,idx):m.p[a]=n.p[b].copy();m.w[a]=n.w[b].copy()
        used.append(n.uv[i])
    used=np.array(used)
    mn=used.min((0,1));d=used.max((0,1))-mn
    chart(tag,*wh);copyUV[tag]=(mn,d)
    for i,uv in zip(which,(used-mn)/d):
        m.face(raw.f[i],uv,tag)
sourcepart('sculpt','def portrait','portrait(models')
raw=Model('mask')
portrait(raw)
def locks0():
    sourcepart('detail',None,'locks(models')
    locks(raw)
locks0()
islands.clear()
def head(m):
    initcopy(m,raw)
    def ix(r,j):return r*28+j%28
    keep={ix(i,j) for i in range(16) for j in range(-5,6)}|set(range(56))|set(range(592,len(m.p)))
    for key,sz in [('face',(189,179)),('crow',(123,48))]:
        sel=[i for i,(f,k) in enumerate(zip(raw.f,raw.group)) if k==key and set(f)<=keep and max([a for a in f if a<560])<448]
        if key=='face':
            # The back of the neck closes separately, preserving most of the map for the portrait.
            sel=[i for i in sel if all((a%28<=5 or a%28>=23) for a in raw.f[i])]
        transfer(m,raw,old['head'],key,sel,sz)
    for i in range(2):
        r=[ix(i,j) for j in range(5,24)]
        if i:m.strip(chart('nape',40,17),last,r,0,1,True,open=True)
        last=r
    for j in range(5,24):
        m.p[ix(1,j)][2]+=15*smooth(min(j-5,23-j)/3)
    # An arched opening rolled over one continuous transverse crown.
    bound=[]
    for s,tip in [(1,613),(-1,620)]:
        # Tuck under the visible locks, behind the temples
        e=[ix(i,5*s) for i in range(1,14)]+[ix(14,5*s),tip,ix(15,5*s)]
        h=[m.pt(v(s*x,y,z),lerp('neck','head',smooth((z-1540)/50))) for x,y,z in
           [(71,27,1562),(77,36,1586),(82,41,1608),(92,34,1622),(100,32,1642),(99,34,1681)]]
        for i,j,a,b in [(0,2,0,1),(2,5,1,2),(5,9,2,3),(9,12,3,4),(12,15,4,5)]:
            nf=len(m.f)
            remap(m,e[i:j+1],h[a:b+1],chart('temple'+str(s),24,50),i/15,j/15,s<0)
            for nf1 in range(nf,len(m.f)):
                m.tex[nf1]=[(on, (i+u*(j-i))/15) for u,t0 in m.tex[nf1] for on in [float(t0>i/15+1e-6)]]
        if s==1:
            # end triangles at the edge of the hairline
            extra=chart('ends',18,16)
        m.face([h[-1],e[-1],ix(15,4*s)],[(0,0),(1,0),(1,1)] if s==1 else [(1,1),(0,0),(0,1)],extra if s==1 else chart('endL',18,16),s<0)
        bound.append([e[0]]+h)
    bound=bound[0]+[ix(15,j) for j in range(4,-5,-1)]+bound[1][::-1]
    # j=0 at the wearer's right, the apex falls on stitch 14
    # y at eyebrow, width, z base, z top, forward flare, offset
    stations=[
        (113,127,1536,1744,18,0),
        (132,134,1545,1761,25,0),
        (135,141,1548,1771,27,0),
        (107,138,1562,1785,14,0),
        (71,137,1570,1792,8,-1),
        (27,130,1565,1798,4,-2),
        (-14,137,1574,1800,0,-3),
        (-54,143,1568,1796,0,-5),
        (-93,132,1564,1781,2,-6),
        (-126,121,1550,1754,0,-4),
        (-151,101,1535,1725,0,0),
        (-170,70,1528,1670,0,1),
        (-182,26,1524,1611,0,0)]
    backR=[];backL=[]
    for row,(y,w,z,top,flare,lean) in enumerate(stations):
        a=[]
        for j in range(29):
            l=abs(14-j);s=1 if j<14 else -1
            x=[0,.128,.247,.359,.46,.551,.632,.70,.758,.802,.834,.878,.929,.982,1][l]
            h=[1,.982,.948,.902,.85,.785,.709,.635,.551,.46,.376,.28,.172,.075,0][l]
            if row>6:
                x=mix(x,sin(l*pi/28)**.89,.72*smooth((row-6)/5))
                h=mix(h,cos(l*pi/28),.93*smooth((row-6)/5))
            zz=mix(z,top,h)
            zz+=18*smooth((row-7)/3)*(1-h)**2
            yy=y+flare*h**2+(6*sin(4*h+s*.6)+4*s)*x
            # Crooked cut, one side fuller, a sagging turn under the ears
            crease=sin(11*h+.39*row+s*1.1)+.5*cos(19*h-.7*row+s)
            xx=lean+s*(x*(w+17*math.exp(-((h-.55)/.25)**2))+(crease*5.1+2*s)*x)
            zz+=x*(s*(5*sin(row*.8+h*2)+3)+4*crease)
            if row<=2:
                yy-=26*(1-h)**2
                xx-=s*[11,8,3][row]*(1-h)**3
                zz+=5*x
            if row==0: xx*=1.06;yy+=11;zz+=5
            if row not in (0,1):
                xx+=s*5*math.exp(-((h-.105-.041*sin(row*.8+s))/.071)**2)
            # The lower folds settle into the stand collar.
            if row>=2:
                xx+=s*x*(-11*h+8*math.exp(-((h-.17)/.116)**2))
            if row>=7:
                yy-=14*math.exp(-((h-.23-.16*sin(x*2))/.109)**2)
            if row>=9:yy+=10*math.exp(-((h-.23-.16*sin(x*2))/.109)**2)
            zz+=[24,23,20,10,4,6,4,4,0,1,0,0,0][row]*(1-h)**3
            yy+=6*(1-h)**3 if row<=2 else 0
            if row==12:
                theta=pi*j/28
                xx=54*cos(theta)-1;yy=-188+2*cos(theta)
                zz=1547+84*sin(theta)
            zz=min(1800,zz)
            weight=lerp(lerp('chest','neck',.32),'head',smooth((zz-1555)/95))
            if row<=1:weight=lerp(weight,'head',smooth((zz-1540)/55))
            a.append(m.pt(v(xx,yy,zz),weight))
        if row==0:
            for i,j,b,c in [(0,6,0,7),(6,7,7,9),(7,15,9,19),(15,16,19,21),(16,22,21,28)]:
                # continuous UV interval per section
                index=len(m.f)
                remap(m,bound[i:j+1],a[b:c+1],chart('lining',206,42),0,1)
                for l in range(index,len(m.f)):
                    m.tex[l]=[(b/28+u*(c-b)/28,r) for u,r in m.tex[l]]
        else:
            vs=[0,.063,.118,.193,.30,.421,.533,.646,.747,.835,.899,.946,1]
            m.strip(chart('cowl',256,154),last,a,vs[row-1],vs[row],False,open=True)
        last=a
        backR.append(a[0]);backL.append(a[-1])
    man=backR+backL[::-1]
    remap(m,[ix(1,j) for j in range(5,24)],man,chart('turn',97,29),0,1,True)
    key=chart('bight',59,46)
    arc=last
    ctr=m.pt(v(-3,-199,1583),lerp('neck','head',.28))
    for i,j in zip(arc,arc[1:]+arc[:1]):
        f=[i,j,ctr]
        m.face(f,[((m.p[vv][0]+56)/112,(m.p[vv][2]-1542)/90) for vv in f],key)
head(models['head'])

# The hands are carried through with their bind positions and weights intact.
sourcepart('sculpt','def gauntlet','gauntlet(models')
hands=Model('gloves')
before=islands.copy()
gauntlet(hands)
islands=before
def arms(m):
    initcopy(m,hands)
    for k,s in sides.items():
        for name,sz in [('fist',(99,75)),('palm',(34,32))]:
            tag=name+k
            transfer(m,hands,old['arms'],tag,[i for i,lab in enumerate(hands.group) if lab==tag],sz)
        U,line=limb(k,s)
        first=0 if k=='R' else 228
        for i,(d,w,r,t0) in enumerate([(234,44,43,0),(263,43,42,.091),(302,41,41,.19),(324,44,43,.25),(338,52,51,.31),(356,51,51,.36),(393,52,51,.45),(440,47,45,.585),(503,37,41,.75),(534,35,38,.85),(554,39,42,.93)]):
            a=[]
            for j,t in ring(12):
                off=-max(0,cos(t))**2*max(0,45-18*i)+sin(2*t)*3
                wr=1+.027*cos(4*t+.43*i+s)+.018*sin(3*t-1.3)
                p=line(d+off)+U*w*sin(t)*wr+Y*r*cos(t)*wr
                idx=first+i*12+j
                if i>1 and i<10:m.p[idx]=p;m.w[idx]=armw(k,d)
                if i==10:
                    # Last cuff ring returns into the original wrist.
                    new=m.pt(m.p[idx].copy(),m.w[idx])
                    for face in m.f:
                        if idx in face:face[face.index(idx)]=new
                    m.p[idx]=p
                a.append(idx)
            if i==2:continue
            if i:m.strip(chart('cuff'+k,141,165),last,a,tprev,t0,s<0,9)
            last=a;tprev=t0
        m.strip('cuff'+k,a,[len(m.p)-12+j for j in range(12)],.93,1,s<0,9)
arms(models['arms'])

def trousers(m):
    # Closed crotch gusset and slimmer creased knees, cut into the shoe opening.
    for i,(z,w,f,b) in enumerate([(1056,139,90,92),(898,151,77,99)]):
        a=[]
        for j,t in ring(20):
            x=w*sins(t,.9);y=(f if cos(t)>0 else b)*coss(t,.9)
            k='R' if x>0 else 'L'
            a.append(m.pt(v(x,y,z-i*16*abs(cos(t))**3),lerp('hips','leg'+k,i*.32*smooth(abs(x)/64))))
        if i:m.strip(chart('seat',146,32),root,a,0,1,False,5)
        root=a
    bridge=m.pt(v(0,3,842),'hips')
    for k,s in sides.items():
        last=[root[j*s%20] for j in range(11)]+[bridge]
        pants=chart('trouser'+k,134,205);shoe=chart('shoe'+k,152,94)
        for i,(z,x,y,w,f,b,q) in enumerate([
            (818,90,0,76,91,94,.078),(734,92,1,70,86,82,.15),
            (569,89,14,67,69,67,.29),
            (516,87,15,62,62,61,.35),(476,88,8,59,55,59,.41),
            (411,88,-3,61,52,66,.5),(323,88,-9,51,43,59,.6),
            (253,89,-8,43,41,46,.70),(219,89,-7,49,45,51,.766),
            (189,88,-8,39,39,42,.82),(163,88,-6,46,47,43,.88),
            (142,88,-6,37,40,39,.93),(124,88,-4,42,46,45,1),
            (112,88,-4,47,53,51,.104),(82,89,2,46,84,60,.315),
            (59,90,39,51,140,102,.56),(35,91,56,56,148,122,.715),
            (17,91,56,56,150,126,.861),(0,91,56,54,147,124,1)]):
            a=[]
            for j,_ in ring(12):
                t=(j-2)*pi/6;u,l=sin(t),cos(t)
                zz=z;xx=x+w*u;yy=y+(f if l>0 else b)*l
                if i<13:
                    wave=sin(3*t+s+i*1.2)+.45*cos(5*t-i*2.2)
                    amp=[4,3,6,6,3,4,3,3,4,5,3,4,1,1][i]
                    xx+=u*amp*wave;yy+=l*amp*wave
                    zz+=(cos(t*2+s+i*1.04)*.55+sin(t-s+i*1.6))*amp*1.8
                    zz+=max(0,-u)**2*(-33 if i==0 else 0)
                    xx=max(7,xx)
                else:
                    # cloth vamp, flattened toe, outer seam and a pitched heel block
                    if i>=14:
                        xx=x+w*sins(t,.74)*(1+.13*l)+max(l,0)*(i-13)*2.25
                        yy=y+(f if l>0 else b)*coss(t,.76)
                        zz-=max(0,l)**2*[5,16,6,2,0][i-14]
                    if i==18:zz+=max(0,l-.71)*25
                    if k=='L' and i>=15:
                        e=smooth((49-yy)/65)
                        zz+=e*[5,-3,-1,0][i-15]
                        xx+=u*e*([0,3,4,3][i-15])
                    if i==13:zz+=3*sin(t+1)
                if i<2:weights=lerp('hips','leg'+k,[.76,1][i])
                elif i<=10:weights=lerp('leg'+k,'shin'+k,smooth((590-zz)/145))
                else:weights=lerp(lerp('shin'+k,'foot'+k,smooth((164-z)/86)),'toe'+k,smooth((yy-89)/99))
                a.append(m.pt(v(s*xx,yy,zz),weights))
            m.strip(pants if i<=12 else shoe,last,a,0 if i in (0,13) else pq,q,s<0,11)
            pq=q;last=a
        m.cap('sole'+k,last,s<0,34,70)
trousers(models['legs'])

def finishedSleeve(m,k,s,arc):
    U,line=limb(k,s)
    prev=arc
    for i,(d,w,h,vt) in enumerate([(151,81,80,.15),(187,86,83,.31),(222,81,79,.54),(251,87,85,.73),(267,84,82,.82),(270,71,68,.91),(253,61,60,1)]):
        a=[]
        for j in range(16):
            t=(j-3)*pi/8
            l,u=cos(t),sin(t)
            fold=sin(5*t+.67*s+.19*i)+.57*cos(3*t-.56*s+.31*i)
            off=[5,7,9,11,10,10,7][i]*sin(t*3+.67*s)-max(0,l)**2*[4,17,30,46,59,59,56][i]
            p=line(d+off)+U*u*(w+5*fold)+Y*l*(h+5*fold)
            a.append(m.pt(p,armw(k,d,u)))
        m.strip(chart('sleeve'+k,182,102),prev,a,lp if i else 0,vt,s<0,12)
        prev=a;lp=vt

def habit(m):
    # Continuous over both shoulders, the underarms meet on a three-stitch gusset
    # and each hem folds back over itself. Front and back skirts separate below hip level.
    levels=[(279,250,172,178),(304,251,171,177),(389,240,168,174),(510,230,171,173),
            (652,222,167,171),(769,216,158,168),(874,202,152,157),(950,191,140,146),
            (1008,168,120,125),(1019,175,126,128),(1046,174,123,126),(1080,171,123,126),
            (1088,164,114,118),(1106,176,126,130),(1165,173,126,123),(1234,182,131,126),(1304,193,134,133)]
    vs=[0,.025,.10,.21,.34,.449,.544,.613,.667,.682,.706,.737,.752,.775,.83,.903,1]
    rings=[]
    F=chart('habit',281,401);B=chart('chalk',337,459)
    for i,(z,w,f,b) in enumerate(levels):
        a=[]
        for j in range(34 if i<6 else 32):
            t=(j%32)*pi/16
            u,l=sin(t),cos(t);U,L=abs(u),abs(l)
            s=1 if u>=0 else -1;k='R' if s>0 else 'L'
            front=l>0
            if j in (8,24,32,33):
                front=j in (8,24)
                if j>=32:s=1 if j==32 else -1;u=s;U=1;l=L=0;k='R' if s>0 else 'L'
            # A pleat is cut across the grain at the left hip.
            d=min(j%16,16-j%16) if j<32 else 8
            g=[1,.994,.9,.78,.67,.58,.49,.39,.08,.04,.04,.04,.07,.48,.55,.45,.32][i]
            ang=sin(2*t-.64+s*.3)
            x=w*math.copysign(U**.99,u)
            y=(f if front else -b)*L**.81
            wav=(sin(t*9+.48+z*.002)+.4*cos(t*15-z*.003)) if j<32 else 0
            pleat=[3,9,-17,8,2,10,-8,5,0][d] if not front else [2,12,-5,8,-14,8,-9,4,0][d]
            if 9<=i<=12:g=0
            x+=g*(u*(5*wav+4*sin(t*5))+(4*ang+3*sin(z*.004)))
            y+=(1 if front else -1)*g*(L*(pleat*1.71+7*wav)+24*U**2*L**.6)
            zz=z-6*u+5*sin(2*t+.4)
            if i<6:
                split=[1,.97,.89,.74,.54,.30][i]
                if d>4:
                    y+=(1 if front else -1)*split*[0,8,21,34,55][d-4]
                    x-=s*split*[0,0,3,11,24][d-4]
                zz+=split**3*((11*sin(5*t+.7)+5*cos(j*4.73)+8*wav)+21*U**5+9*l)
                zz+=5*ang
            if 7<=i<=14 and front:y+=L**1.3*[8,10,11,10,9,7,4,1][i-7]
            if front and i<=5:
                x+=smooth((738-z)/310)*53*max(0,1-d/4)*(1 if j<8 else .21)
            if i<=8:
                thigh=lerp('legL','legR',smooth(.5+(x-(25 if front and d==0 else 0))/74))
                shin=lerp('shinL','shinR',smooth(.5+x/96))
                drape=smooth((1014-z)/151)
                leg=lerp(thigh,shin,smooth((550-z)/260)*.235)
                fold=lerp('skirtB','skirtF',smooth(.5+y/145))
                fw=[.66,.26,.09,.06,.09,.10,.11,.12,.085][d]
                if front and d==0:fw=.53+.34*smooth((644-z)/338)
                if not front:
                    # The unbroken rear plane follows the rear skirt bone with a soft bias at each side.
                    fw=1
                    if i<6:
                        fold='skirtB'
                        # Pronounced bias in the train. The right half bellows over the tucked heel.
                        depth=[414,412,400,376,334,249][i]
                        base=[298,297,277,241,203,169][i]
                        g0=[.55,.715,.9,.94,1,1,.99,.86,.68][d] if s>0 else [.55,.37,.19,.06,0,0,0,0,0][d]
                        y=-mix(base,depth,g0)-7*wav
                        y+=[0,0,11,-4,2,0,0,2,4][d]
                        if s==1 and d>=3:y-=[4,7,13,23,39,25][i]
                        if s<0 and d>=6 and i in (4,5):y-=12
                        x*=1-.10*smooth((794-z)/390)
                        if d>=6:
                            x=s*([193,211,222][d-6]+6*smooth((735-z)/380))
                            if s<0:y+=[0,0,3][d-6]
                            else:y-=[0,12,18][d-6]
                        zz+=((1+.1*s)*58*U**3+15*s*L)*smooth((719-z)/388)
                    else:
                        fw=1-.59*U**3
                        if i==6:y-=24*U**3+14*L
                else:
                    if i>=6:fw*=.92
                    if i<=5:
                        if d>=5:x+=s*9*smooth((z-365)/190)
                        # Shape a long overlapping front return at the slit
                        x+=s*[0,0,0,0,0,2,5,8,14][d]
                        y-=smooth((899-z)/334)*[0,0,0,0,4,14,40,83,144][d]
                        fold='skirtF'
                        if d in (0,1):y+=46*smooth((850-z)/238)
                    if 6<=i<=7:
                        fw=mix(fw,.38,U**2)
                        x*=1+.131*U**2
                        y+=14*L
                
                if i==6 and front:drape=1
                if i==7 and front:drape=.44
                weight=lerp('hips',lerp(leg,fold,fw),drape)
                if not front:
                    weight=lerp(weight,'cape2',.08*(1-U)*drape)
                    weight=lerp(weight,'cape1',([.16,.17,.20,.20,.19,.17,.12,.04,0][i] if s>0 else .08)*drape)
            else:
                weight=lerp('hips','spine',smooth((z-1064)/137))
                weight=lerp(weight,'chest',smooth((z-1146)/184))
                if i>=13:
                    if front:y+=16*L*([.5,1,.5,0][i-13])
                    zz+=g*12*sin(t*4+.3)
                    if not front:
                        weight=lerp(weight,lerp('cape1','cape2',.46*smooth((1250-z)/166)),.22*smooth((z-1094)/235)*L**2)
                if i>=15:zz+=U**3*(18 if i==15 else 22)
                if i==16 and d>=7:
                    G,line=limb(k,s)
                    t0=-pi/2+(1 if front else -1)*(8-d)*pi/8
                    x,y,zz=line(122)+G*74*sin(t0)+Y*76*cos(t0)
                    weight=lerp('chest','arm'+k,.60 if d==8 else .44)
            if front and 6<=i<=13:
                weight=lerp(weight,'skirtF',L**2*[.066,.41,.49,.46,.33,.18,.082,0][i-6])
            a.append(m.pt(v(x,y,zz),weight))
        rings.append(a)
        def panel(r,back):
            return ([r[32] if len(r)>32 else r[8]]+r[9:24]+[r[33] if len(r)>32 else r[24]]) if back else r[24:32]+r[:9]
        if i:
            for bkey,back in [(B,True),(F,False)]:
                m.strip(bkey,panel(rings[i-1],back),panel(a,back),vs[i-1],vs[i],True,open=True)
    # Fold the back around to the slit. New rows continue the original surface.
    for s in (1,-1):
        col=32 if s>0 else 33
        jamb=[rings[i][col] for i in range(6)]+[rings[6][8*s%32]]
        title=chart('gore'+str(s),94 if s==1 else 73,181)
        for j in range(3):
            p=[]
            for i in range(6):
                edge=rings[i][col]
                x,y,z=m.p[edge].copy()
                w=m.w[edge]
                u=(j+1)/3
                f=m.p[rings[i][8*s%32]]
                x=mix(x,f[0]+s*(3+8*sin(i*1.8)),u*.78)+s*(12 if j==0 else 18 if j==1 else 8)
                y=mix(y,max(y+62,f[1]-[95,80,59,40,30,22][i]),u)
                z-=u*([35,33,19,5,0,0][i]+6*s)
                limbname='R' if s==1 else 'L'
                w=lerp(w,'shin'+limbname,[.36,.64,.81][j]*smooth((766-z)/342))
                w=lerp(w,'leg'+limbname,[.33,.61,.96][j])
                p.append(m.pt(v(x,y,z),w))
            vs=[0,.051,.225,.435,.674,.863,1]
            for i in range(6):
                f=[jamb[i],p[i],p[i+1] if i<5 else jamb[-1]]
                uv=[(j/3,vs[i]),((j+1)/3,vs[i]),((j+1)/3,vs[i+1]) if i<5 else (.5,1)]
                if i<5:f.append(jamb[i+1]);uv.append((j/3,vs[i+1]))
                m.face(f,uv,title,s<0)
            jamb=p+[jamb[-1]]
    waist=rings[-1]
    base=[]
    for j in range(56):
        h=min(j,56-j);s=1 if j<=28 else -1;k='R' if s>0 else 'L'
        if h<=7 or h>=21:
            base.append(waist[(s*(h if h<=7 else h-12))%32])
        else:
            G,line=limb(k,s);t=(h-10)*pi/8
            p=line(122)+G*74*sin(t)+Y*76*cos(t)
            base.append(m.pt(p,armw(k,122,sin(t))))
    # At the shoulder: j7 seam to j21 seam including one underarm point
    for k,s in sides.items():
        arc=[base[s*j%56] for j in range(7,22)]+[waist[s*8%32]]
        finishedSleeve(m,k,s,arc)
    prev=base
    for i in range(5):
        a=[]
        for j in range(56):
            h=min(j,56-j);s=1 if j<=28 else -1;k='R' if s>0 else 'L'
            back=h>14;d=min(h,28-h)
            c=d*pi/28;u=sin(c);l=cos(c)
            g=1 if not back else -1
            # Rolled leading edge of the capelet. Shoulder seam slopes to centre.
            x=[0,31,61,89,118,145,171,190,212,236,261,285,305,319,325][d]
            y=[167,161,158,153,147,138,132,126,121,119,114,104,80,43,0][d]
            zz=[1311,1317,1324,1337,1348,1359,1364,1366,1363,1365,1379,1408,1440,1468,1477][d]
            if back:
                y+=max(0,15-d*.94)
                zz+=max(0,26-d*4)
            A=v(s*x,g*y,zz)
            x=[0,24,48,71,94,116,136,155,171,185,198,209,221,228,230][d]
            y=[138,134,129,124,117,109,102,94,87,80,74,66,53,31,0][d]
            zz=[1380,1386,1391,1399,1412,1427,1442,1454,1464,1476,1488,1502,1516,1528,1535][d]
            if back:
                y+=max(0,16-d*1.1)
                zz+=max(0,8-d)
            C=v(s*x,g*y,zz)
            D=mix(A,C,[0,0,.236,.63,1][i])
            if i==0:
                D+=v(-s*14*u,-g*22*l,16-29*smooth((d-8)/5))
            if i==2:D+=v(s*10*u,g*9*l,4+u*5)
            if i==3:D+=v(s*9*u,g*8*l,6+u*6)
            wobble=5*sin(j*1.38+.32*i)+3*cos(j*.78+.27*i)
            D+=v(s*u*wobble,g*l*wobble,7*sin(3*c+s*.7+i*.45)*l+3*sin(j*1.56+i*.26))
            D[2]-=u**8*[1,2,3,9,18][i]
            baseW=lerp('chest','cape1',(.42 if back else 0)*l*l)
            weight=lerp(baseW,'shoulder'+k,smooth((d-2)/9)*[.83,.85,.83,.68,.52][i])
            weight=lerp(weight,'arm'+k,smooth((d-5)/7)*[.98,.98,.92,.66,.19][i])
            a.append(m.pt(D,weight))
        vs=[0,.35,.45,.58,.78,1]
        m.strip(chart('fall',502,93),prev,a,vs[i],vs[i+1],True,14)
        prev=a
    for i,(w,f,b,z,df,db) in enumerate([
        (165,141,165,1515,110,105),(180,161,189,1536,108,96),
        (183,162,206,1559,102,77),(165,144,186,1547,64,50),
        (136,119,146,1547,28,24),(82,86,98,1533,4,9),
        (72,78,83,1507,0,0)]):
        a=[]
        for j,t in ring(32):
            u,l=sin(t),cos(t);h=abs(l);k='R' if u>0 else 'L'
            x=w*sins(t,.91);y=(f if l>0 else b)*coss(t,.84)
            zz=z-(df if l>0 else db)*h**2.2
            amp=[.97,1,.88,.8,.36,.13,0][i]
            x+=amp*(6*sin(2*t+i*.5)+4*cos(4*t))
            y+=amp*(6*cos(4*t+.45*i)+3*sin(2*t))
            zz+=amp*(7*sin(3*t+i*.46)+8*cos(5*t+i*.44)+13*u*l-8*u)
            if i in (2,3):zz+=11*abs(u)**4+12*max(0,-l)**3+16*max(0,u)**4
            # Loose standing rim curving around the outside of the hood
            d=min(j,32-j)
            if d<=8 and i in (1,2,3,4):
                arr=[
                   [(6,174,1435),(49,171,1448),(82,164,1460),(111,157,1472),(136,146,1493),(161,124,1516),(175,89,1530),(182,48,1529),(181,5,1522)],
                   [(8,172,1482),(49,174,1491),(84,172,1500),(114,170,1515),(139,163,1535),(167,138,1559),(185,99,1577),(188,52,1577),(182,4,1570)],
                   [(5,140,1529),(42,150,1540),(77,153,1559),(107,154,1578),(138,155,1594),(168,132,1595),(182,93,1596),(178,47,1589),(166,3,1568)],
                   [(3,115,1541),(34,120,1542),(69,129,1546),(94,140,1558),(119,139,1562),(149,122,1544),(151,79,1540),(145,40,1547),(135,0,1542)]]
                x,y,zz=arr[i-1][d]
                if j>16:
                    x=-x+4
                    zz+=(-2+6*sin(d*.44))*min(1,d*.44)
                    if i==1:zz+=max(0,d-4)*8.4
                if i in (1,2,3):
                    zz-=8*max(0,sin(t))
            weight=lerp('chest','shoulder'+k,.23*amp*abs(u)**3)
            if l<0:weight=lerp(weight,'cape1',.21*amp*h*h)
            else:weight=lerp(weight,'neck',(.12 if i<3 else .31 if i<6 else 0)*h*h)
            a.append(m.pt(v(x,y,zz),weight))
        key=chart('collar',341,105)
        vs=[0,.12,.26,.412,.577,.71,.89,1]
        if not i:remap(m,prev[14:]+prev[:15],a[8:]+a[:9],key,0,.12,True)
        else:m.strip(key,prev,a,vs[i],vs[i+1],True,8)
        prev=a
habit(models['body'])
def corrections():
    m=models['body']
    def touch(rows,cols,key,t):
        for i in rows:
            for j in cols:
                k=i*34+j
                m.w[k]=lerp(m.w[k],key,t)
    touch((6,7),(1,2,3),'legR',.085)
    touch((6,7),range(24,29),'legL',.085)
    touch((2,3,4),(0,),'legR',.42)
    touch((0,1,2),(0,1),'legL',.085)
    touch((0,1,2),(9,10,11,12,13,14,32),'footR',.21)
    touch(range(4),(33,),'cape1',.21)
    for j in (574,580):
        for k in range(j,j+4):m.w[k]=lerp(m.w[k],'cape1',.21)
corrections()

def settle(m,head):
    # At the base of the hood, carry some of the neck turn into the bias seam.
    for i in range(7):
        for j,t in ring(32):
            ix=1122+32*i+j
            h=abs(cos(t))
            a=[.08,.27,.59,.81,.86,.93,.28][i]
            w=lerp('neck','head',[.025,.062,.08,.13,.061,.02,.01][i])
            m.w[ix]=lerp(m.w[ix],w,a)
    for i in range(5):
        for j in range(56):
            ix=842+i*56+j
            d=min(j%28,28-j%28)
            factor=smooth((d-5)/7)*[.14,.28,.33,.38,.35][i]
            k='R' if j<28 else 'L'
            m.w[ix]=lerp(m.w[ix],'shoulder'+k,factor)
settle(models['body'],models['head'])
for idx0 in (1276,1277,1278):models["body"].p[idx0][2]-=9
if 'drape' not in args:
    for i,(offset,weights) in json.load(open('drape.json')).items():
        m=models['body']
        m.p[int(i)]+=offset
        m.w[int(i)]=blend((1,weights))
