"""Crown, layered and tapered locks and the cut fibres. Units in mm."""
from rig import *
from portrait import fringe,unpoint

def crown(m,body):
    # The split follows the sagittal contour. At the front, the exact boundary
    # on the portrait is also the leading edge of the crown.
    m.cap={}
    shared={}
    for k,s in sides.items():
        arcs=[]
        edge=[body.pos(a).copy() for a in body.hairline[k]]
        def add(x,y,z,u,t):
            if x<.001 and (y,z) in shared:a=shared[y,z]
            else:
                a=m.add(v(s*x,y,z),'head')
                if x<.001:shared[y,z]=a
            return uv(a,524+271*u,189+177*t)
        for j,(z,x,b,n) in enumerate([(1596,66,99,10),(1617.44,70,101,10),
               (1635.86,71.6,100,10),(1655,69.9,96,10),(1669.68,64.4,90,10)]):
            a=edge[[22,18,17,16,14][j]]
            if j==3:a=mix(edge[16],edge[15],.5)
            y=a[1];z=a[2]
            ring=[]
            for i in range(n+1):
                u=i/n;t=u*1.71
                t1=t-.1392
                p=v(x*cos(t1),5+(b-5)*sin(t1),z)
                p[0]-=(x*cos(.1392)-abs(a[0]))*gauss(u/.158)
                p[1]+=(y-5+(b-5)*sin(.1392))*gauss(u/.24)
                p[0]-=1.8*gauss(u/.19)*sin(pi*u/.36)
                if i==0:p=v(abs(a[0]),y,z)
                if i==n:p[0]=0
                ring.append(add(*p,.49+.51*u,1-(z-1596)/216))
            if j==1:
                # Pick up the intermediate portrait points on the side of the face.
                low=arcs[0]
                chain=low[:1]+[add(abs(edge[i][0]),*edge[i][1:],.49,1-(edge[i][2]-1596)/216) for i in [21,20,19]]+ring[:1]
                for a,b in zip(chain,chain[1:]):m.face(a,b,ring[1])
                m.face(low[0],low[1],ring[1])
                m.band(low[1:],ring[1:])
            elif j:
                if j in [3,4]:
                    a=edge[16 if j==3 else 15]
                    q=add(abs(a[0]),*a[1:],.49,1-(a[2]-1596)/216)
                    m.face(arcs[-1][0],q,arcs[-1][1]);m.face(q,ring[0],ring[1]);m.face(q,ring[1],arcs[-1][1])
                    m.band(arcs[-1][1:],ring[1:])
                else:m.band(arcs[-1],ring)
            arcs.append(ring)
        row=arcs[-1]
        t=1-(row[0][2]-189)/177
        # Arc-length parameterisation across the rounded front of the part.
        points=np.array(edge[:15])
        dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(points,axis=0),axis=1))]
        front=[add(abs(p[0]),*p[1:],.49*d/dist[-1],1-t) for p,d in zip(points[:-1],dist)]
        arcs[-1]=front+row
        for j,(z,x,f,b,n) in enumerate([(1680,59.7,-78,84,21),(1691,52.7,-69,75,19),
                    (1701,43.6,-56.7,63,17),(1709.4,33.6,-42,49,14),
                    (1715.6,22,-26,33,11),(1719,10,-10,19,7)]):
            ring=[]
            for i in range(n+1):
                u=i/n;a=pi*u
                xx=x*sin(a)
                y=(b+f)*.5-(b-f)*.5*cos(a)
                h=z-.86*gauss(xx/4)+1.05*smooth((z-1713)/6)*sin(a)**2
                ring.append(add(xx,y,h,u,1-(z-1596+max(0,z-1669)*.67)/216))
            m.band(arcs[-1],ring)
            arcs.append(ring)
        center=add(0,4,1719.28,.5,0)
        for a,b in zip(arcs[-1],arcs[-1][1:]):m.face(a,b,center)
        m.cap[k]=arcs
    # Ease the last polygonal changes in curvature across the upper cap.
    # The seam and centre part retain the original positions.
    for k in sides:
        for j in range(5,10):
            prev,A,nxt=m.cap[k][j-1:j+2]
            for a in A[1:-1]:
                t=a[1]
                def at(r):
                    u=[b[1] for b in r]
                    pts=np.array([m.pos(b) for b in r])
                    return np.array([np.interp(t,u,col) for col in pts.T])
                target=.5*(at(prev)+at(nxt))
                p=m.pos(a)
                if j<9:p[0]+=.26*(target[0]-p[0])
    # Roll the back of the scalp down behind the ears, tapering into
    # the shadow beneath the nine main falls.
    cord=m.cap['R'][0][2:10]+m.cap['L'][0][10:1:-1]
    drop=[]
    for j in range(11):
        a=pi*(j-5)/10
        p=v(55*sin(a),24+55*cos(a),1538+30*abs(sin(a))**3)
        drop.append(m.add(p,'head'))
    m.tag='nape'
    m.band(remap(cord,845,723,58,False),remap(drop,845,752,58,False))
    m.snapshot('crown')

def hairweight(k,z):
    # Rounded cubic transitions through a chain, preserving the tangent at each joint.
    nodes=['head']+['hair'+k+str(i) for i in range(1,4)]
    u=max(0,(1570-z)/237)
    # Quadratic basis reduces changes of curvature across joint boundaries.
    def radius(d):
        return .75-d*d if d<.5 else .5*max(0,1.5-d)**2
    if u>=3.5:return {nodes[-1]:1}
    w=[radius(abs(u-j)) for j in range(4)]
    w[0]+=radius(u+1)
    w[-1]+=radius(4-u)
    return lerpw('head',dict(zip(nodes,w)),smooth((1610-z)/225))

def lock_weight(z,u):
    side='R' if u<0 else 'L'
    return lerpw(hairweight('Back',z),hairweight(side,z),smooth((abs(u)-.18)/.8))

def relax_curve(line,n=3):
    a=np.asarray(line,float)
    for j in range(n):a[1:-1]=.25*(a[2:]+a[:-2])+.5*a[1:-1]
    return a

def hair(m,body):
    m.tag='crown'
    crown(m,body)
    m.locks=[]
    frames=[pose(name) for name in ("rest","lamp","you","give","stand")]
    def strand(points,radii,angle,u,col,n=14,cut=False):
        # Cubic centreline, with closer stations around face and near the tips.
        m.tag='cut' if cut else 'lock'
        ringlist=[]
        path=relax_curve([spline(points,(len(points)-1)*i/(n-1)) for i in range(n)],2)
        for i,p in enumerate(path):
            t=i/(n-1)
            width,deep=spline(radii,(len(radii)-1)*t)
            if not cut and len(m.locks) in (9,12):
                width*=.45+.55*smooth(t/.22)
                deep*=.57+.43*smooth(t/.23)
            a=spline(angle,(len(angle)-1)*t)*pi/180
            tangent=unit(path[min(n-1,i+1)]-path[max(0,i-1)])
            U=attached(v(cos(a),sin(a),0),tangent)
            V=unit(np.cross(U,tangent))
            w=lock_weight(p[2],u)
            if cut:
                # Ease the broad flyaways into the side fall over a longer
                # arc to avoid a horizontal kink in three-quarter view.
                if col in (1,2):
                    w=lerpw('head',w,smooth((1570-p[2])/(315 if col==1 else 356)))
                ring=[m.add(p+side*width*U,w,(6+64*col+52*j,7+498*t)) for j,side in enumerate([-1,1])]
            else:
                x=526+70*col
                if i==n-1:
                    m.fan(prev[:-1],m.add(p,w,(x+30,636)))
                    break
                # Wide convex outer face, narrower return on the inner surface.
                section=[(-1,-.24),(.04,1),(1,-.24)]
                if len(m.locks) in [1,3,5,7,9,12]:section.append((0,-.84))
                ring=[m.add(p+width*r*U+deep*d*V,w) for r,d in section]
                ring=remap(ring,x,383+253*t,58)
            if i:m.band(prev,ring)
            ringlist.append(ring)
            prev=ring
        # Relax the spine of the lock in both the level and inclined head frames.
        ids=[[a[0] for a in (r if cut else r[:-1])] for r in ringlist]
        if not cut:
            ids.append([len(m.p)-1])
            m.locks.append(ringlist)
        fair(m,ids,frames)

    # Staggered falls behind the neck. The roots nest under the crown,
    # then broaden into the void between the shoulders before separating.
    for i in range(9):
        u=(i-4)/4
        y=abs(u)
        z=[880,711,824,643,793,605,792,670,850][i]
        H=1598-z
        path=[]
        for j in range(9):
            t=j/8
            h=1598-H*t
            spread=58+60*(1-np.exp(-5*t))+27*sin(pi*t)
            x=u*spread+(7+13*t)*sin(t*7+i*.71)*smooth(t*3)
            layer=(1 if i%2==0 else -1)
            # Outer locks are backed by a second fall half a pitch across.
            d=84+86*(1-np.exp(-5*t))+56*t-38*y*y*(1-smooth(t*3))
            d+=6*y**6*gauss(t/.18)+layer*(11+15*smooth(t/.42))+13*sin(8*t+u*1.75)*smooth(t*3)
            path.append((x,d,h))
        strand(path,[(8 if i in (0,8) else 12,5),(24,11),(32,13),(29,10),(24,9),(13,7),(1,3)],
               [-43*u,-19*u,-11*u,12*sin(i),33*sin(4+i)],u*.81,(3*i+2)%7,13)
    # Three different depths of hair on either side, sweeping clear of the eyes.
    for k,s in sides.items():
        strand([(s*x,y,z) for x,y,z in [(34,-69,1670),(56,-62,1631),(69,-40,1585),(76,-16,1539),
              (86,17,1499),(103,42,1453),(128,65,1399),(153,82,1339),
              (166,86,1280),(161,78,1218),(151,75,1150),(151,82,1082),(169,99,1019)]],
               [(3,3),(10,5),(14,7),(14,8),(10,6),(7,5),(1,3)],
               [s*46,s*53,s*37,-s*12,s*18],s,0 if s<0 else 1,20)
        strand([(s*x,y,z) for x,y,z in [(54,31,1619),(70,39,1540),(108,71,1473),(145,101,1413),(179,119,1341),(198,113,1262),(191,121,1184),(185,130,1111),(196,141,1043),(223,159,970),(229,173,890),(215,186,835)]],
               [(6,4),(13,8),(15,9),(12,8),(10,7),(6,4),(1,3)],
               [s*71,s*33,0,-s*22,2],s,5 if s<0 else 6,17)
        strand([(s*x,y,z) for x,y,z in [(55,44,1614),(99,77,1519),(133,119,1435),(158,158,1357),(177,151,1285),(175,182,1191),(164,188,1099),(164,200,1000),(175,216,917),(172,227,855),(158,233,801)]],
               [(5,3),(14,7),(22,11),(18,11),(13,9),(8,6),(1,3)],
               [-s*38,-s*17,4,s*18,s*53],s*.91,4,16)
    m.snapshot('locks')
    for k,s in sides.items():
        strand([(s*x,y,z) for x,y,z in [(31,-77,1667),(48,-71,1639),(58,-64,1607),(66,-55,1575),(72,-42,1544),(79,-26,1515),(88,-6,1483),(101,14,1452)]],
               [(4,0),(7,0),(10,0),(13,0),(9,0)],[s*35,s*19,s*12],s,0,13,True)
        strand([(s*x,y,z) for x,y,z in [(36,-73,1664),(61,-63,1607),(79,-36,1551),(103,6,1498),(134,39,1450),(175,66,1408),(205,93,1354),(217,112,1291),(211,126,1223),(190,140,1152),(193,147,1084),(218,145,1014),(255,141,959)]],
               [(6,0),(17,0),(24,0),(17,0),(13,0)],[s*43,s*21,s*12,-s*17],s,1,22,True)
        strand([(s*x*(.77 if s>0 else 1),y,z) for x,y,z in [(72,40,1542),(133,58,1484),(195,78,1413),(233,101,1315),(250,130,1239),(244,151,1160),(236,170,1080),(245,175,977),(262,179,903),(252,174,852),(218,166,813)]],
               [(6,0),(16,0),(24,0),(30,0),(21,0)],[s*20,2,-s*15],s,2,21,True)
        strand([(s*x,y,z) for x,y,z in [(85,119,1413),(128,153,1346),(152,190,1268),(156,221,1180),(135,247,1106),(92,264,1011),(36,296,919),(24,304,812),(62,269,724),(56,258,654),(43,230,603)]],
               [(11,0),(23,0),(34,0),(36,0),(26,0)],[s*26,3,-s*32],s*.8,3,16,True)

def paint_hair(img,m):
    rng=np.random.default_rng(107)
    chosen=xyz_img("refs/guide-face.jpg")
    def cap(x,y,z,i,j):
        a=np.abs(x)/.302
        h=662-(z-1506)/.302;d=1140+y/.302
        # Comb over the crown, parallel to the parting at each root, then
        # down around the ear. q measures distance across the brush strokes.
        pitch=np.arctan2((z-1588)/130,(-y+5)/99)
        q=pitch*94+19*np.sin(2*pitch)*a/221+16*np.cos(a/54+pitch)-.14*a
        q+=1.1*np.sin(a/16+q/19)+.48*np.sin(a/6+q/8)
        val=34+1.8*np.sin(q*.29)+1.3*np.sin(q*1.9)+2*np.cos(q*3.87)+2*np.cos(q*.67)
        val+=5*gauss((q-120)/68)+4*gauss((q-242)/65)
        val+=8*gauss((a-92-21*np.sin(q/15))/51)
        val+=6*gauss((a-184)/38)
        val+=3*np.sin(a*.033+q*.14)
        for i in range(150):
            r=rng.uniform(-9,320)
            val+=gauss((q-r)/rng.uniform(.26,1.52))*rng.uniform(-12,16)*gauss((a-rng.random()*221)/74)
        val+=gauss((a-2)/3.1)*(57+26*np.sin(3*q)+7*np.sin(q))*smooth((189-pitch*94)/60)
        val+=gauss((a-11)/11)*9*smooth((194-q)/100)
        # two broken catches on the crown
        val+=gauss((q-157-7*np.sin(.03*a)) / 3.5)*gauss((a-110)/89)*(22+15*np.sin(.19*a))
        val+=gauss((q-148-6*np.sin(.034*a)) / 1.25)*gauss((a-143)/79)*(33+13*np.sin(.31*a))
        val+=gauss((q-112-.09*a)/5)*gauss((a-182)/75)*(13+8*np.sin(.23*a))
        val+=gauss((q-118-.08*a)/2)*gauss((a-160)/88)*(12+8*np.sin(.11*a))
        # The sheen breaks into warm strokes on the outer turn.
        plate=sample(chosen,263+112+35*np.cos(q*.021)+.225*a,5+(.63*q+.21*a))
        brush=np.minimum(plate[...,0],78)
        val=mix(val,brush,.47*smooth((a-28)/105))
        val+=gauss((a-229)/7)*gauss((h-225)/100)*(14+9*np.cos(h*.24))
        col=np.maximum(23,val)[...,None]*v(1.05,.961,.914)
        root=fringe(chosen,a,np.maximum(28,h),d)
        col=blend(col,root,smooth((h+13)/112)*smooth((1150-d)/56))
        col=blend(col,v(38,34,32),smooth((d-1220)/95)*smooth((1624-z)/26)*.83)
        # Part reflected light follows the comb around the temple, broken
        # by little transparent touches sampled from the chosen ink painting.
        # Glancing light across the outer curve. Break the brush edge in
        # the direction of growth, and let it disappear above the ears.
        sweep=y+5*np.sin(1.6*pitch+.043*a)+2.2*np.sin(q*.21+.06*a)
        hit=gauss((sweep-7)/16)*smooth((z-1627)/53)
        dry=.5+.26*np.cos(.161*q+.023*a)+.14*np.sin(.61*q+.22*a)+.11*np.cos(.16*a)
        hit*=.37+.63*gauss((z-1702)/23)
        col+=v(34,29,24)*(hit*(.65+dry*.58))[:,None]
        for shift,wd in ((8,2.8),(12,1.7),(-4,1.8)):
            fleck=gauss((sweep-shift-3.1*np.sin(.064*a+shift))/wd)
            col+=v(21,18,14)*(fleck*hit*dry)[:,None]
        return col
    bake_faces(m,'crown',cap,img)
    u,t=pixels(842,720,64,35)
    shade=37-5*t+2*np.sin(77*u+2*t)+2*np.cos(143*u-t)
    img[720:755,842:906]=shade[...,None]*v(1.05,.961,.914)
    # The seven washes share the dark root value but the brush follows a
    # different wave on each fall. Their edges meet in shadow on the return.
    for n in range(7):
        left=524+70*n
        u,t=pixels(left,381,62,257)
        q=u+.039*np.sin(5*t+4*u+n)+.019*np.cos(11*t+3*u+n)+.004*np.sin(23*t+11*u)
        val=35+3*np.cos(21*q)+2*np.cos(38*q-1)+2*np.sin(89*q)
        val+=gauss((q-.25)/.13)*(8+5*np.sin(t*7+n))+3*np.sin(t*15+n)
        val+=gauss((q-.79)/.117)*(6+6*np.cos(t*6+n))
        for j in range(89):
            val+=rng.uniform(-13,18)*gauss((q-rng.random())/rng.uniform(.003,.022))*gauss((t-rng.random())/rng.uniform(.127,.49))
        val+=gauss((t-.44+.17*np.cos(n+7*u))/.23)*6
        for j in range(30):
            x=rng.choice([.067,.19,.49,.61,.87])+rng.uniform(-.034,.034)
            y=rng.uniform(.08,.97)
            val+=gauss((q-x)/rng.uniform(.006,.016))*gauss((t-y)/rng.uniform(.07,.22))*rng.uniform(4,39)
        val+=gauss((q-.52)/.019)*gauss((t-.51+.28*sin(n))/.18)*22
        if n in (0,1,5,6):
            val+=18*gauss((q-.51)/.061)*gauss((t-.34)/.16)
            val+=26*gauss((q-.75)/.026)*gauss((t-.61)/.19)
        ref=sample(chosen,410+89*u+21*np.sin(t*5+n),4+208*t)
        val+=.49*(np.clip(ref[...,0],21,78)-47)
        if n in (4,5,6):
            edge=.015+.005*np.sin(t*7+2.4)
            arc=gauss((t-.36-.11*cos(n))/.26)
            val+=gauss((u-edge)/.031)*arc*(49+21*np.cos(122*t+n))
            val+=gauss((u-edge-.031)/.013)*arc*(52+26*np.cos(177*t))
        if n in (0,1):
            val=mix(43.5+4*np.sin(39*q)+2.7*np.cos(72*q),val,smooth((t-.108)/.29))
        else:val=mix(37,val,smooth(t/.18))
        # A broken warm edge, narrowed and lost in the ends.
        edge=.346+.024*np.sin(7*t+n)+.006*np.sin(22*t+5*n)
        val+=gauss((q-edge)/.020)*(25+12*np.cos(t*127+n))*gauss((t-.42-.14*sin(n))/.19)
        val+=gauss((q-edge-.017)/.011)*(18+12*np.sin(t*133+n))*gauss((t-.57)/.14)
        img[381:638,left:left+62]=np.maximum(20,val)[...,None]*v(1.06,.974,.94)
    cut=np.zeros((512,256,4))
    for j in range(4):
        u,t=pixels(j*64,0,64,512)
        region=cut[:,64*j:64*(j+1)]
        region[:,:,:3]=v(54,48,43)
        for i in range([9,12,8,11][j]):
            w=rng.uniform(.51,.91) if j else rng.uniform(.51,.83)
            x=rng.uniform(-16,16)+rng.uniform(-6,6)*np.sin(t*rng.uniform(4,6)+rng.uniform(0,6))
            x+=rng.uniform(-1.1,1.1)*np.sin(t*8+i)
            life=rng.uniform(.46,.997)
            if not j:x=x*.76+6-9*t+3*np.sin(i+5*t)
            amt=sat(w*(1-.6*t)+.52-np.abs(u*64-32-x))*smooth((life-t)*12)*smooth(20*t)
            ink=v(58,50,45)+rng.uniform(-7,23)
            if j and i%4==0:ink=v(161,149,130) if j>1 else v(79,69,62)
            if not j:
                ink=v(94,74,61)+rng.uniform(-16,19)
                amt=sat(.92*amt)
            visible=amt>region[:,:,3]/255
            region[visible,:3]=ink;region[visible,3]=255*amt[visible]
    return cut


def fair(m,ids,frames):
    # Limit changes of heading on the centreline. Each correction is
    # pulled back through the actual skin matrices, leaving width untouched.
    x=np.array([np.mean([m.p[i] for i in row],0) for row in ids])
    w=[m.w[row[0]] for row in ids]
    R=np.array([[sum(a*f.d[n][1] for n,a in b.items()) for b in w] for f in frames])
    d=np.array([[sum(a*f.delta(n) for n,a in b.items()) for b in w] for f in frames])
    y=x.copy()
    for it in range(51):
        q=np.einsum('fnij,nj->fni',R,y)+d
        u=np.diff(q,axis=1)
        norm=np.linalg.norm(u,axis=2,keepdims=True)
        u/=norm
        offset=u[:,1:]-u[:,:-1]
        ang=np.linalg.norm(offset,axis=2,keepdims=True)
        if ang.max()<.257:break
        amount=np.maximum(0,ang-.212)/np.maximum(ang,1.e-6)
        delta=offset*amount*np.minimum(norm[:,1:],norm[:,:-1])*.36
        y[1:-1]+=np.einsum('fnij,fni->nj',R[:,1:-1],delta)/np.maximum(1.,(amount>0).sum(0))
    for row,vv in zip(ids,y-x):
        for i in row:m.p[i]+=vv
