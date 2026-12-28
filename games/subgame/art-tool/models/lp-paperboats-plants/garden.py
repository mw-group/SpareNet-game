from studio import *
import atlas
from atlas import uv
from collections import defaultdict
tau=2*pi
def vec(x,y,z):return np.array([x,y,z],dtype=float)
def radial(a):return vec(cos(a),sin(a),0)
Z=vec(0,0,1)
class Shape:
    def __init__(self,name):
        self.name=name
        self.verts=[]
        self.faces=[]
        self.coords=[]
    def point(self,p):
        self.verts.append(p)
        return len(self.verts)-1
    def face(self,f,tile,coords):
        # explicit UV per corner
        for j in range(2,len(f)):
            self.faces.append([f[i] for i in (0,j-1,j)])
            self.coords.append([uv(tile,*coords[i]) for i in (0,j-1,j)])
    def bridge(self,r,s,key,y,h,skip=-1,turn=False):
        # oriented cylinder strip, with optional hole for a branch
        def xy(u,v):return (v,u) if turn else (u,v)
        n,m=len(r),len(s)
        i=j=0
        while i<n or j<m:
            a=(i+1)*m
            b=(j+1)*n
            ids=[r[i%n]]
            coords=[xy(i/n,y)]
            old=i
            if a<=b:
                i+=1
                ids.append(r[i%n])
                coords.append(xy(i/n,y))
            if b<=a:
                ids.append(s[(j+1)%m])
                coords.append(xy((j+1)/m,h))
            ids.append(s[j%m])
            coords.append(xy(j/m,h))
            if b<=a:j+=1
            if old!=skip:self.face(ids,key,coords)
    def fan(self,r,key,h=0):
        n=len(r)
        self.face(r,key,[(h+.012+.009*cos(tau*i/n),.5+.48*sin(tau*i/n)) for i in range(n)])
    def finish(self):
        # orient each connected closed surface and put the extrema at the game's bounds
        ref,buf,d,idx=readglb('refs/'+self.name+'.glb')
        old=d['POSITION'][:,[0,2,1]]*[1,-1,1]
        v=np.array(self.verts)
        v=(v-v.min(0))/np.ptp(v,axis=0)*np.ptp(old,axis=0)+old.min(0)
        es=defaultdict(list)
        nbrs=defaultdict(list)
        for i,t in enumerate(self.faces):
            for a,b in zip(t,t[1:]+t[:1]):
                es[min(a,b),max(a,b)].append((i,a<b))
        for edge,ab in es.items():
            assert len(ab)==2,(edge,ab)
            (i,x),(j,y)=ab
            nbrs[i].append((j,x==y))
            nbrs[j].append((i,x==y))
        flags={}
        shells=0
        for start in range(len(self.faces)):
            if start in flags:continue
            shells+=1
            flags[start]=False
            part=[start]
            for i in part:
                for j,x in nbrs[i]:
                    if j not in flags:
                        flags[j]=flags[i]^x
                        part.append(j)
                    assert flags[j]==(flags[i]^x)
            vol=sum(np.linalg.det(v[self.faces[i]])*(-1 if flags[i] else 1) for i in part)
            for i in part:
                if flags[i]^(vol<0):
                    self.faces[i].reverse()
                    self.coords[i].reverse()
        print(self.name,len(v),'verts',len(self.faces),'tri',shells,'shells')
        assert len(self.faces)<=limits[self.name]
        mat=ref['materials'][0]['name']
        ob=meshob(ref['nodes'][0]['name'],v.tolist(),self.faces,bpy.data.materials.get(mat) or bpy.data.materials.new(mat))
        me=ob.data
        layer=me.uv_layers.new(name='UVMap')
        layer.data.foreach_set('uv',np.array(self.coords,dtype=np.float32).ravel())
        for f in me.polygons:f.use_smooth=True
        me.update()
        return ob,ref

def mushrooms():
    m=Shape('mushroom')
    for small in [False,True]:
        # section positions from root to crown, rice-paper thin lip folds into the gills
        if not small:
            profile=[(10,.197,-.396,-.04,0,0),(10,.351,-.14,-.044,-.02,.141),
                     (10,.382,.135,-.039,-.026,.34),(10,.261,.744,.006,-.004,.749),
                     (10,.247,1.067,.053,-.017,1),
                     (19,.583,.985,.08,-.038,.48),(19,.889,1.068,.095,-.05,1),
                     (19,.986,1.108,.091,-.049,.95),(19,1.017,1.213,.084,-.051,.855),
                     (19,.972,1.446,.061,-.057,.718),(19,.822,1.708,.038,-.063,.54),
                     (19,.59,1.936,-.007,-.072,.342),(19,.313,2.069,-.064,-.094,.17)]
            top=vec(-.105,-.096,2.12)
        else:
            profile=[(8,.10,-.212,.642,.362,0),(8,.138,-.022,.65,.367,.295),
                     (8,.109,.216,.626,.357,.69),(8,.095,.383,.634,.357,1),
                     (8,.272,.358,.647,.365,.72),(8,.318,.373,.652,.367,1),
                     (8,.355,.443,.663,.37,.864),(8,.327,.605,.677,.375,.626),
                     (8,.234,.74,.708,.396,.399),(8,.138,.797,.719,.408,.218)]
            top=vec(.728,.415,.82)
        ig=3 if small else 4
        ic=ig+2
        key='button' if small else 'cap'
        for k,(n,r,z,cx,cy,h) in enumerate(profile):
            ring=[]
            xy=[]
            for i in range(n):
                a=tau*i/n
                theta=a+.016*sin(3*a+.7*k)
                radius=r*(1+.026*sin(3*a+z)+.016*cos(5*a-z)+.01*cos(7*a+z))
                tilt=(-.22*cos(a)-.068*sin(a)) if small else (.166*cos(a-.13)-.172*sin(a))
                dz=(tilt+.046*sin(a*3-.72)+.025*sin(5*a-.3*k))*r*min(1,k/ig)
                ring.append(m.point(vec(cx,cy,z+dz)+radius*radial(theta)))
                xy.append((.5+.5*h*cos(a),.5+.5*h*sin(a)))
            if k==0:
                m.face(ring,'stipe',[(.5+.46*cos(i*tau/n),.056+.05*sin(i*tau/n)) for i in range(n)])
            elif k<=ig:m.bridge(last,ring,'stipe',hh,h)
            elif k<=ic:m.bridge(last,ring,'gill',0 if k==ig+1 else hh,h)
            else:
                for i in range(n):
                    j=(i+1)%n
                    m.face([last[i],last[j],ring[j],ring[i]],key,[prev[i],prev[j],xy[j],xy[i]])
            hh,last,prev=h,ring,xy
        p=m.point(top)
        for i in range(n):
            j=(i+1)%n
            m.face([last[i],last[j],p],key,[prev[i],prev[j],(.5,.5)])
    return m

def norm(a):return a/np.linalg.norm(a)
def run_leaf(m,rows,tip,key,back,mirror=False):
    # ribbons with a raised midrib on each side and a shared edge
    for row0,row1 in zip(rows,rows[1:]+[None]):
        (L,C,R,B),y,w=row0
        last=row1 is None
        if last:l=j=r=b=tip;v=1;t=0
        else:(l,j,r,b),v,t=row1
        for tile,core,crown in [(key,C,j),(back,B,b)]:
            for a,h,sign in [(L,l,-1),(R,r,1)]:
                s=sign*(1 if not mirror else -1)
                f=[core,a,h,crown]
                xy=[(.5,y),(.5+.5*s*w,y),(.5+.5*s*t,v),(.5,v)]
                m.face(f[:3 if last else 4],tile,xy[:3 if last else 4])

def grass(name):
    m=Shape(name)
    # azimuth, tip radius, height, curl, twist, sweep, colour
    if name=='grass0':
        plan=[(-92,1.03,1.53,1.195,-.55,.05,2),(-51,.85,2.75,.929,-.36,-.106,0),
              (-3,.91,2.08,1.127,-.66,-.02,1),(39,.87,1.64,1.113,.34,.024,0),
              (100,.61,2.2,.943,-.32,-.061,1),(137,1.14,1.97,1.091,.42,.074,2),
              (185,.9,2.46,1.071,.87,-.08,0),(218,.92,1.66,1.15,.28,.01,1)]
        root,w0,scale=.225,.115,1
    elif name=='grass1':
        plan=[(-94,.52,1.536,.97,-.51,.09,1),(-30,.53,1.01,1.19,-.42,.05,2),
              (21,.71,1.61,1.024,.56,-.03,0),(89,.746,1.41,1.084,-.24,-.09,2),
              (156,.67,1.28,1.12,-.53,.045,3),(205,.856,1.87,1.032,.46,-.065,0)]
        root,w0,scale=.182,.11,.82
    else:
        plan=[(-102,.38,.76,.95,.25,.042,0),(-39,.43,.507,1.102,-.49,0,2),
              (24,.435,.582,1.069,.53,-.016,1),(75,.512,.805,.906,-.41,.056,2),
              (151,.49,.718,.986,.43,-.056,0),(193,.53,.497,1.197,.75,-.042,1)]
        root,w0,scale=.164,.09,.61
    for i,(ang,R,H,curl,twist,sweep,kind) in enumerate(plan):
        a=radians(ang)
        D=radial(a)
        T=radial(a+pi/2)
        def path(t):
            h=1-t
            r=root+(R-root)*(-.012*3*h*h*t+.362*3*h*t*t+t**3)
            drift=sweep*t*t*sin(t*pi)*1.25+root*sin(radians((i*360/len(plan)-79-ang)))*h**2
            z=-.107+(H+.107)*(.448*3*t*h*h+curl*3*t*t*h+t**3)
            return r*D+drift*T+z*Z
        rows=[]
        ts=[0,.354,.604,.788,.915] if name=='grass0' or i in [1,4] else [0,.305,.505,.678,.821,.93]
        if name=='turf':
            ts=[0,.289,.516,.71,.856] if i in [1,4] else [0,.241,.449,.636,.757,.882]
        for t in ts:
            p=path(t)
            up=norm(path(t+.001)-path(t-.001))
            left=norm(np.cross(up,T))
            wide=np.cross(left,up)
            roll=twist*(.37+.73*sin(t*1.77))+.1*sin(t*4+i*2)
            A=wide*cos(roll)+left*sin(roll)
            B=np.cross(up,A)
            w=w0*np.interp(t,[0,.29,.57,.78,.92],[.75,.976,1.231,.908,.328])*(1+.061*sin(i*6.83))
            if name=="turf": w*=1-.3*max(0,t-.55)*2.8
            h=(.014+.056*(1-t)**.74)*scale
            # B points inwards at the root and upwards at the tip
            line=[m.point(q) for q in [p-w*A,p+h*.75*B,p+w*A,p-h*B]]
            rows.append((line,t,1))
        m.fan(rows[0][0],'stem')
        tip=m.point(path(1))
        run_leaf(m,rows,tip,'reed'+str(kind),'reed'+str([1,3,0,1][kind]),i%3==1)
    return m

def clover():
    m=Shape('clover')
    for plant,(sx,sy,ex,ey,H,az,tilt,roll) in enumerate([
            (0,.065,.007,.014,1.366,83,.39,-.091),
            (-.162,-.076,-.564,-.205,.87,127,.295,-.209),
            (.184,.122,.565,.318,.811,19,.313,.115)]):
        rot=radians(az)
        O=vec(ex,ey,H)
        def at(x,y,z):
            return m.point(O+vec(x,y,z+tilt*y+roll*x))
        for k,(t,n,r) in enumerate([(0,5,.062),(.349,5,.047),(.751,5,.039),(1,3,.068)]):
            p=vec(sx+(ex-sx)*t+.066*sin(pi*t)*(-1 if plant==2 else .61),
                  sy+(ey-sy)*t+.043*sin(pi*t)*(1 if plant==2 else -1),-.114+(H+.053)*t)
            line=[m.point(p+r*radial(rot+tau*i/n)) for i in range(n)]
            if k==0:m.fan(line,'stalk')
            else:m.bridge(last,line,'stalk',prev,t,turn=True)
            prev,last=t,line
        ctr=at(0,0,.017)
        seams=[at(*(.067*radial(rot+tau*(i-.5)/3))) for i in range(3)]
        for i in range(3):
            a=rot+tau*i/3
            l,r=seams[i],seams[(i+1)%3]
            m.face([l,last[i],last[i-1]],'back',[(.5,.0),(.61,.13),(.39,.13)])
            length=[.57,.554,.585][(i+plant)%3]*(.937 if plant==2 else 1)
            width=.272*(1+.042*sin(plant*2+i*3))
            lift=[.033,-.008,.053][(i+plant)%3]
            twist=.034*sin((plant+1)*1.3+i*2.27)
            coords={ctr:(.5,0),last[i]:(.5,.036),l:(.389,.07),r:(.611,.07)}
            def pt(x,y,h):
                p=radial(a)*(length*y)+radial(a+pi/2)*(width*x+.021*y*y)
                coords[v:=at(p[0],p[1],h+lift*y+twist*x)]=(.5+.5*x,y)
                return v
            A=pt(0,.323,.036)
            B=pt(0,.676,.07)
            U=pt(0,.3,-.053)
            V=pt(0,.574,-.033)
            W=pt(0,.73,.007)
            split=pt(0,.842,.074)
            def patch(key,*ids):
                m.face(list(ids),key,[coords[j] for j in ids])
            key='lime' if (i+2*plant)%3==1 else 'clover'
            for s,S in [(-1,l),(1,r)]:
                j,k,g,f,d,b=[pt(s*x,y,h) for x,y,h in [
                    (.676,.313,.047),(.953,.534,.079),(1,.752,.105),
                    (.839,.922,.117),(.507,1,.11),(.199,.966,.091)]]
                M=pt(s*.46,.735,.129)
                patch(key,ctr,S,j,A)
                patch(key,A,j,k,B)
                for P,Q in [(B,k),(k,g),(g,f),(f,d),(d,b),(b,split),(split,B)]:
                    patch(key,M,P,Q)
                patch('back',last[i],S,j,U)
                patch('back',U,j,k,V)
                patch('back',V,k,g,W)
                for P,Q in [(g,f),(f,d),(d,b),(b,split)]:
                    patch('back',W,P,Q)
    return m

def daisy(color):
    m=Shape('flower'+str(color))
    profile=[(.0,.0,-.105,.083),(.078,-.018,.445,.064),
             (.079,-.011,.564,.064),(.019,.021,.837,.058),
             (-.021,.033,.959,.056),(-.079,.068,1.246,.052),
             (-.063,.05,1.53,.057),(-.001,.006,1.816,.093)]
    phase=radians(-6)
    for k,(x,y,z,r) in enumerate(profile):
        n=9 if k==7 else 6
        ring=[m.point(vec(x,y,z)+radial((i-.5)*tau/n+phase)*r) for i in range(n)]
        if k==0:m.fan(ring,'stem')
        else:
            slot={2:0,4:3}.get(k,-1)
            m.bridge(last,ring,'stem',h,(z+.105)/2.155,slot,True)
            if slot>=0:
                s=1 if slot==0 else -1
                j=slot+1
                base=[last[slot],ring[slot],ring[j],last[j]] if s>0 else [ring[slot],ring[j],last[j],last[slot]]
                rows=[(base,0,.185)]
                arch=vec(x+.048*s,y,z-.067)
                def center(t):
                    p=arch+vec(.649*s*t,-.159*t*s+.034*sin(t*pi)*s,
                                    .378*t+.058*sin(t*pi*1.76)+.064*t**3)
                    return p
                for t,w,b in [(.187,.092,.029),(.409,.147,.045),(.666,.136,.043),(.842,.092,.029)]:
                    up=norm(center(t+.002)-center(t-.002))
                    side=norm(np.cross(Z,up))
                    roll=s*(.712+.175*sin(t*4.7)-.103*t)
                    A=side*cos(roll)+np.cross(up,side)*sin(roll)
                    B=np.cross(up,A)
                    v=center(t)
                    line=[m.point(q) for q in [v-w*A,v+b*B,v+w*A,v-b*.77*B]]
                    rows.append((line,t,w/.147))
                run_leaf(m,rows,m.point(center(1)),'leaf','leafB',s<0)
        last=ring
        h=(z+.105)/2.155
    def head(a,d,w,z):
        x,y,_=radial(a)*d+radial(a+pi/2)*w
        return m.point(vec(x-.016,y-.028,z+.252*y-.052*x))
    count=9
    theta=[phase+tau*(i-.5)/count for i in range(count)]
    lower=[head(a,.191,0,1.897) for a in theta]
    m.bridge(ring,lower,'stem',h,1,turn=True)
    upper=[head(a,.243,0,2.037) for a in theta]
    seam=[head(a-pi/count,.309,0,2.003+.018*sin(a*5)) for a in theta]
    top='silk'+str(color)
    bot='silkB'+str(color)
    for i,a in enumerate(theta):
        # join each petal root directly to its two neighbours
        m.face([upper[i-1],seam[i],upper[i]],top,[(.369,.002),(.198,.191),(.621,.005)])
        m.face([lower[i-1],seam[i],lower[i]],bot,[(.47,.007),(.797,.141),(.61,.035)])
        root=(seam[i],upper[i],seam[(i+1)%count],lower[i])
        xy={root[0]:(.185,.19),root[1]:(.5,0),root[2]:(.815,.19),root[3]:(.5,0)}
        raiseby=[.053,-.025,.033,-.012,.059,-.015,.046,-.017,.057][i]
        roll=.12*sin(a*4+2.5)
        size=1+.032*sin(a*5+.9)
        def petal(d,w,z,u,v):
            drift=.035*v*v+.013*sin(i*1.7)*v*v
            p=head(a,d*(1+(size-1)*v),w+drift,z+roll*w+raiseby*v)
            xy[p]=(.5+.5*u,v)
            return p
        def patch(tile,*f):
            m.face(f,tile,[xy[p] for p in f])
        for d,w,z,b,tw,t in [(.409,.143,2.009,.062,.821,.394),
                              (.536,.179,2.068,.072,1,.638),
                              (.635,.139,2.11,.053,.727,.861)]:
            ring=(petal(d,-w,z,-tw,t),petal(d,0,z+b,0,t),
                  petal(d,w,z,tw,t),petal(d,0,z-b,0,t))
            for tile,cx in [(top,1),(bot,3)]:
                for side in [0,2]:
                    patch(tile,root[cx],root[side],ring[side],ring[cx])
            root=ring
        tip=petal(.701,0,2.098,0,1)
        for side,s in [(0,-1),(2,1)]:
            p=petal(.684,.077*s,2.11,.396*s,.96)
            for tile,cx in [(top,1),(bot,3)]:
                patch(tile,root[cx],root[side],p,tip)
    middle=[head(a,.174,0,2.168+.008*sin(a*3)) for a in theta]
    crown=head(0,0,0,2.227)
    key='gold'+str([0,1,1,2][color])
    def disc(i,r=1):
        return (.5+.5*r*cos(theta[i]),.5+.5*r*sin(theta[i]))
    for i in range(count):
        j=(i+1)%count
        m.face([upper[i],upper[j],middle[j],middle[i]],key,[disc(i),disc(j),disc(j,.58),disc(i,.58)])
        m.face([middle[i],middle[j],crown],key,[disc(i,.58),disc(j,.58),(.5,.5)])
    return m
