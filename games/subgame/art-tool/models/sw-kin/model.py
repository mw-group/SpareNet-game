"""Loft sections in mm. Zipper transitions share vertices at forks.
UV coordinates are in pixels, origin at the top left of the paint atlas."""
from motion import *
class Surface:
    def __init__(self,name):
        self.name=name;self.v=[];self.w=[];self.f=[];self.uv=[]
    def add(self,p,w=None):
        self.v.append(np.array(p)*.001)
        self.w.append({w:1.} if isinstance(w,str) else (w or {}))
        return len(self.v)-1
    def face(self,verts,uv):
        if len(verts)==4:
            a,b,c,d=np.array(self.v)[verts]
            if (b-d)@(b-d)<(a-c)@(a-c):
                verts=verts[1:]+verts[:1];uv=uv[1:]+uv[:1]
        for i in range(1,len(verts)-1):
            self.f.append([verts[0],verts[i],verts[i+1]])
            self.uv.append([uv[0],uv[i],uv[i+1]])
    def sew(self,a,b,ua,ub,skip=()):
        # Open paths with repeated first vertex at the wrap seam
        i=j=0;n=len(a)-1;m=len(b)-1
        while i<n or j<m:
            l=(2*i+1)*m;r=(2*j+1)*n
            if l==r:
                if i not in skip:self.face([a[i],a[i+1],b[j+1],b[j]],[ua[i],ua[i+1],ub[j+1],ub[j]])
                i+=1;j+=1
            elif l<r:
                self.face([a[i],a[i+1],b[j]],[ua[i],ua[i+1],ub[j]])
                i+=1
            else:
                self.face([a[i],b[j+1],b[j]],[ua[i],ub[j+1],ub[j]])
                j+=1
    def band(self,a,b,rect,v1,v2,u1=None,u2=None,skip=()):
        self.sew(loop(a),loop(b),strip(rect,v1,len(a),u1),strip(rect,v2,len(b),u2),skip)
def loop(a):return a+[a[0]]
def strip(rect,h,n,u=None):
    x,y,w,d=rect
    if u is None:u=np.linspace(0,1,n+1)
    return [(x+t*w,y+h*d) for t in u]
def blend(x,y,t):
    if t<=0:return x
    if t>=1:return y
    return {x:1-t,y:t}
def radial_uv(rect,n,r=.49):
    x,y,w,h=rect
    return [(x+w*(.5+r*sin(2*pi*i/n)),y+h*(.5-r*cos(2*pi*i/n))) for i in range(n)]
def body():
    b=Surface('body')
    # Each section runs from sternum via +X to spine and back.
    T=[];tv=[]
    for i,(z,w,fr,bk,d,v) in enumerate([
      (881,189,119,140,.714,1),(926,202,124,145,.73,.904),
      (1018,144,97,102,.72,.775),(1090,106,84,77,.73,.659),
      (1200,128,99,79,.74,.494),(1294,162,113,92,.76,.357),
      (1443,183,95,78,.7,.151),(1465,75,60,57,.72,.105),
      (1501,51,52,47,.72,.065),(1548,47,50,44,.71,0)]):
        row=[];tv.append(v)
        for j in range(8):
            t=pi*j/4;u,l=sin(t),cos(t)
            x=w*u;y=-(fr if l>0 else bk)*l;h=z
            if j%2:x=np.sign(x)*d*w
            if i==0:h+=int(37*l)-11*abs(u)
            if i==1:h+=int(21*l)
            if i==5:h+=8*abs(l);x*=1-.09*abs(u)**4
            if i==6:
                h+=18*abs(u)**5
                if j%2:x*=.95;y*=1.14
            if i==7:h-=13*max(0,l)
            wt=blend('hips','spine',smooth((z-980)/190)) if i<=4 else blend('spine','chest',smooth((z-1190)/130))
            if i in (5,6) and abs(u)>.6:
                wt=blend('chest','arm'+('L' if u>0 else 'R'),(.47 if i==5 else .69) if j%2==0 else (.136 if i==5 else .205))
            if i<=1 and abs(u)>.55:
                wt=blend('hips','leg'+('L' if u>0 else 'R'),(.54 if i==0 else .22)*abs(u))
            if i==7:wt=blend('chest','neck',.38)
            if i==8:wt='neck'
            if i==9:wt='head'
            row.append(b.add([x,y,h],wt))
        if i:
            for rear,j in enumerate([6,2]):
                path=lambda r:[r[a%8] for a in range(j,j+5)]
                rect=(5+110*rear,109,100,152)
                us=[0,.15,.5,.85,1]
                b.sew(path(T[-1]),path(row),strip(rect,tv[-2],4,us),strip(rect,v,4,us),[0,3] if i==6 else ())
        T.append(row)
    ends={}
    crotch=b.add([0,-6,826],'hips')
    for k,s in sides.items():
        leg,shin,foot=['leg'+k,'shin'+k,'foot'+k]
        prev=[T[0][j*s%8] for j in range(5)]+[crotch];v0=0
        prev=prev[5:]+prev[:5]
        rect=(5+102*(s==1),271,92,192)
        for i,(z,x,y,w,fr,bk,v) in enumerate([
          (789,97,2,90,105,116,.127),(626,112,-13,105,103,105,.31),
          (515,117,-21,112,119,113,.446),
          (414,116,1,96,95,87,.571),(299,119,3,61,67,60,.714),
          (283,119,2,39,44,42,.743),(118,120,-1,30,35,35,.863),
          (84,120,-12,50,75,69,.908),(48,121,-48,56,148,112,.956),
          (0,121,-48,55,148,110,1)]):
            if i>=3:i+=1
            row=[]
            prof=[(-1,.0),(-.67,.86),(.50,1),(1,.11),(.68,-.84),(-.61,-.92)]
            if i>=9:prof=[(-.82,-.42),(-1,.58),(-.62,.952),(.46,1),(1,.786),(.87,-.18),(.64,-.91),(-.48,-1)]
            for j,(u,l) in enumerate(prof):
                h=z;xx=x+w*u;yy=y-(fr if l>0 else bk)*l
                if i<6:
                    h+=[15,26,-20,19,-14,5][i]*u+([10,-11,14,-25,26,-4][i])*l
                    if j==0:xx=max(9,xx)
                if i>=8:
                    xx+=max(0,-yy)*.12
                    if i==8:h+=16*l
                    if i==9:h+=-10*l
                wt=blend('hips',leg,.83) if i==0 else blend(leg,shin,[0,0,.415,.9,1,1,1][min(i,6)])
                if i>=7:wt=blend(shin,foot,[.21,.9,1,1][i-7])
                row.append(b.add([s*xx,yy,h],wt))
            b.band(prev,row,rect,v0,v)
            prev=row;v0=v
        b.face(row,[(54+102*(s==1)+u*42,490+l*16) for u,l in prof])
        # Sew six sleeve paths around the axilla cut. Sections start underneath.
        prev=[T[5][(j*s)%8] for j in [2,1]]+[T[6][(j*s)%8] for j in [1,2,3]]+[T[5][(3*s)%8]]
        a,e,g=bind(s);a*=1000;e*=1000;g*=1000
        top,lower=unit(e-a),unit(g-e)
        arm,fore='arm'+k,'fore'+k
        rect=(225+66*(s==1),109,56,152);v0=0
        for i,(dist,w,d,v) in enumerate([(85,85,77,.117),(246,60,59,.418),(351,53,49,.59),(422,58,50,.73),(545,43,42,.917),(588,45,45,1)]):
            l=np.linalg.norm(e-a)
            c=a+top*dist if dist<l else e+lower*(dist-l)
            n=unit((1-smooth((dist-273)/148))*top+smooth((dist-273)/148)*lower)
            up=unit(Z-n*n[2]);rear=unit(np.cross(up,n))*s
            row=[]
            for j in range(6):
                angle=pi*j/3
                p=c-up*cos(angle)*w-rear*sin(angle)*d
                if i==0:
                    x,y,h=[(183,23,1275),(233,-29,1317),(268,4,1397),(228,71,1461),(172,116,1392),(160,100,1315)][j]
                    p=V(s*x,y,h)
                if i in (1,3):p+=n*(sin(angle)*13)
                wt=blend('chest',arm,.70 if j in [0,5] else .85) if i==0 else blend(arm,fore,[0,0,.43,.936,1,1][i])
                row.append(b.add(p,wt))
            b.band(prev,row,rect,v0,v)
            prev=row;v0=v
        ends[k]=[b.v[j]*1000 for j in row]
    return b,ends,[1000*b.v[j] for j in T[-1]]
def hands(ends):
    meshes=[]
    for k,s in sides.items():
        a,e,g=bind(s);c=np.mean(ends[k],axis=0)
        q=radial(s)
        for stump in (False,True):
            b=Surface(('stump' if stump else 'knot')+k);meshes.append(b)
            prev=[b.add(p,'fore'+k) for p in ends[k]]
            if stump:
                row=[b.add(c+unit(g-e)*37+(v-c)*.69,'fore'+k) for v in ends[k]]
                b.band(prev,row,(425+46*(s==1),393,36,23),0,1)
                b.face(row,radial_uv((425+46*(s==1),426,36,32),6))
                continue
            v0=0
            for i,(f,r,v) in enumerate([(.31,58,.30),(.68,91,.687),(1,108,1)]):
                row=[]
                target=g*1000-tangent(s)*[112,59,0][i]
                center=[.39*c+.61*target-5*Z,target-6*Z,target][i]
                for j in range(8):
                    t=j*pi/4
                    swell=1+.082*cos(3*t+(1-f)*3.7*s)+.044*sin(2*t)
                    side=-Z*cos(t)-q*sin(t)
                    # Flatten at the shared section. Its eight positions depend only on the knot bone.
                    side-=unit(g-e)*(side@unit(g-e))*(1-f)**2
                    p=center+r*swell*side
                    row.append(b.add(p,blend('fore'+k,'knot'+k,[.48,.992,1][i])))
                b.band(prev,row,(357+80*(s==1),109,70,70),v0,v)
                v0=v;prev=row
    return meshes
def skirt():
    m=Surface('skirt');prev=None
    for i,(z,w,d,v) in enumerate([(1062,133,104,0),(921,252,203,.256),(743,303,258,.597),(556,356,295,1)]):
        row=[]
        for j in range(14):
            t=j*pi/7+.015*i
            u,l=sin(t),cos(t)
            r=1+(.045*i/3)*(-1)**j
            h=z+([0,4,12,26][i])*sin(3*t+.6)+(-13*l if i==3 else 0)
            k='leg'+('L' if u>0 else 'R')
            wt=blend('hips','skirt',.2) if i==0 else blend('skirt',k,[0,.16,.77,.96][i]*smooth(abs(u)*3))
            if i>=2 and abs(u)<.2:wt={'skirt':.18,'legL':.41,'legR':.41}
            row.append(m.add([w*r*u,-d*r*l,h],wt))
        row=row[7:]+row[:7]
        if prev:m.band(prev,row,(209,271,134,112),v0,v)
        prev=row;v0=v
    return m

# Crown down. At each station, (x, depth, height offset) runs along
# half of the sculpture, from the bridge of the nose to the occiput.
profiles=[
[(1738,.069,[(0,-76,0),(37,-65,1),(59,-32,-4),(62,17,-6),(46,58,-6),(0,75,-4)]),
 (1695,.257,[(0,-112,-4),(40,-106,0),(70,-70,-8),(86,-1,1),(71,71,-2),(0,98,-4)]),
 (1657,.433,[(0,-114,1),(38,-92,0),(69,-67,0),(110,22,10),(90,92,1),(0,120,-3)]),
 (1619,.61,[(0,-146,-3),(27,-98,0),(68,-82,8),(91,-11,0),(81,85,-1),(0,100,-4)]),
 (1603,.689,[(0,-108,1),(25,-105,0),(57,-77,-1),(100,-27,-13),(66,48,-10),(0,77,-9)]),
 (1573,.81,[(0,-110,7),(32,-94,9),(60,-71,4),(127,-4,-11),(72,32,-16),(0,59,4)]),
 (1538,.925,[(0,-99,-2),(28,-86,1),(47,-58,18),(98,-32,-2),(48,26,22),(0,54,22)])],
[(1738,.066,[(0,-63,0),(43,-57,-3),(61,-29,0),(69,19,1),(50,79,-5),(0,89,0)]),
 (1701,.25,[(0,-100,0),(39,-92,1),(79,-66,1),(94,4,2),(81,82,4),(0,111,0)]),
 (1656,.453,[(0,-106,0),(37,-91,0),(73,-67,4),(99,-17,2),(88,79,-1),(0,113,-4)]),
 (1615,.629,[(0,-125,0),(29,-99,0),(68,-76,13),(84,-8,4),(71,67,-5),(0,92,0)]),
 (1599,.7,[(0,-102,2),(26,-98,0),(57,-63,-3),(72,-2,-4),(55,50,-16),(0,61,-13)]),
 (1542,.918,[(0,-96,0),(30,-86,6),(54,-53,21),(57,-9,22),(44,35,20),(0,53,22)])],
[(1745,.053,[(0,-72,0),(51,-60,-4),(82,-15,-6),(75,40,-3),(47,74,0),(0,88,-1)]),
 (1701,.173,[(0,-140,0),(64,-121,-2),(100,-67,-6),(106,7,-1),(80,80,0),(0,113,1)]),
 (1686,.222,[(0,-155,0),(59,-131,-1),(93,-60,-9),(95,11,-14),(76,76,-8),(0,107,-7)]),
 (1668,.335,[(0,-108,1),(45,-98,4),(83,-62,-2),(87,-6,-4),(71,70,-2),(0,96,1)]),
 (1639,.466,[(0,-112,2),(42,-89,4),(84,-67,1),(105,-13,1),(85,54,-4),(0,90,4)]),
 (1606,.61,[(0,-135,4),(32,-110,7),(85,-80,7),(102,-12,-5),(78,44,0),(0,83,2)]),
 (1589,.69,[(0,-107,5),(35,-101,2),(80,-71,1),(92,-10,-6),(63,45,-4),(0,66,1)]),
 (1544,.873,[(0,-102,-5),(45,-90,1),(74,-55,8),(80,-7,22),(51,33,20),(0,53,24)])]]
def head(id,neck):
    m=Surface('head'+'ABC'[id])
    rect=(5+170*id,5,162,94)
    def uv(n,v):
        u=[0,.064,.13,.21,.357,.5,.643,.79,.87,.936,1] if n==10 else [0,.10,.22,.365,.5,.635,.78,.90,1]
        return strip(rect,v,n,u)
    rows=[];vs=[]
    top=m.add([0,8,[1755,1752,1764][id]],'head')
    for i,(z,v,coords) in enumerate(profiles[id]):
        row=[]
        ids=range(-5,5) if id!=2 or i not in [0,1,2,7] else [-5,-4,-3,-1,0,1,3,4]
        for j in ids:
            x,y,h=coords[abs(j)]
            if len(ids)==8 and abs(j)==3:
                x2,y2,h2=coords[2]
                x=(x+x2)*.5;y=(y+y2)*.5
            row.append(m.add([x*np.sign(j),y,z+h],'head'))
        rows.append(row);vs.append(v)
    rows.append([m.add(p,'head') for p in neck[4:]+neck[:4]]);vs.append(1)
    for i,row in enumerate(rows):
        U=uv(len(row),vs[i])
        if i==0:
            for j in range(len(row)):
                m.face([top,row[j],loop(row)[j+1]],[(.5*(U[j][0]+U[j+1][0]),5),U[j],U[j+1]])
        else:
            p=rows[i-1]
            m.sew(loop(p),loop(row),uv(len(p),vs[i-1]),U,[0,9] if id==1 and i in (1,2) else ())
    if id==1:
        # Extrude the eight edges of the rear opening into a tied bun.
        prev=[rows[i][j] for i,j in [(0,0),(0,1),(1,1),(2,1),(2,0),(2,-1),(1,-1),(0,-1)]]
        rect=(425,468,82,39)
        row=[m.add([-58*sin(j*pi/4),141-19*cos(j*pi/4),1716+56*cos(j*pi/4)],'head') for j in range(8)]
        m.band(prev,row,rect,0,.52)
        pole=m.add([0,189,1734],'head')
        for j in range(8):
            u=strip(rect,.52,8)
            m.face([row[j],row[(j+1)%8],pole],[u[j],u[j+1],(425+82*(j+.5)/8,507)])
    def split(a,b,p):
        mid=m.add(p,'head')
        for h in range(len(m.f)):
            tri=m.f[h]
            if a in tri and b in tri:
                l=tri.index(a);r=tri.index(b)
                ua,ub=m.uv[h][l],m.uv[h][r]
                uq=tuple((np.array(ua)+ub)*.5)
                tr=tri.copy();uv=m.uv[h].copy()
                tr[r]=mid;uv[r]=uq
                tri[l]=mid;m.uv[h][l]=uq
                m.face(tr,uv)
    if id==0:
        for sign in (-1,1):
            # Swept temples. Stagger the locks on the windward side.
            j=5+sign*3
            split(rows[1][j],rows[2][j],V(92*sign,18,1666))
            split(rows[2][j],rows[3][j],V(96*sign,19,1638))
            split(rows[4][j],rows[5][j],V(sign*112,2,1571))
            m.v[rows[2][j]]=V(sign*119+10,61,1651+sign*4)/1000
            m.v[rows[5][j]]=V(sign*136+7,14,1565+sign*6)/1000
    if id==2:
        for sign in (-1,1):
            # Break at the lower ear
            j=5+sign*3
            split(rows[5][j],rows[6][j],V(97*sign,-10,1586))
            m.v[rows[6][j]]=V(82*sign,-15,1579)/1000
    nose=rows[[3,3,5][id]][5]
    low=rows[[4,4,6][id]][5]
    for sign in (-1,1):
        j=5+sign
        for which in [0,1]:
            a,b=(nose,rows[[3,3,5][id]][j]) if not which else (nose,rows[[2,2,4][id]][5]) if sign<0 else (nose,low)
            p=(m.v[a]+m.v[b])*500
            if not which:
                p[1]-=[6,5,12][id];p[2]-=4
            else:
                p[1]-=[4,3,9][id] if sign<0 else 0;p[2]+=sign*1
            split(a,b,p)
    if id==1:
        # Remove the centre of the opening extruded into the bun.
        unused=next(iter(set(range(len(m.v)))-set(sum(m.f,[]))))
        m.v.pop(unused);m.w.pop(unused)
        m.f=[[j-(j>unused) for j in tri] for tri in m.f]
    return m
def kin():
    b,e,n=body()
    return [b,*[head(i,n) for i in range(3)],skirt(),*hands(e)]
