"""Control cages, in metres and Blender coordinates. UV units are atlas pixels, origin at lower left."""
import numpy as np
from math import sin, cos, pi, atan2
TAU=pi*2
def unit(v):
    return v/np.linalg.norm(v)
class Mesh:
    def __init__(self,name='hard'):
        self.name=name
        self.p=[]
        self.f=[]
        self.uv=[]
    def pt(self,xyz):
        self.p.append(np.array(xyz,float))
        return len(self.p)-1
    def face(self,vs,uvs):
        assert len(vs)==len(uvs)
        for i in range(1,len(vs)-1):
            ids=[0,i,i+1]
            self.f.append(tuple(vs[j] for j in ids))
            self.uv.append([uvs[j] for j in ids])
    def strip(self,a,b,ua,ub):
        # Zip two rings, switching diagonals as the lengths change.
        i=j=0
        n=len(a)-1; m=len(b)-1
        while i<n or j<m:
            if (i+1)*m==(j+1)*n and i<n and j<m:
                d1=np.linalg.norm(self.p[a[i]]-self.p[b[j+1]])
                d2=np.linalg.norm(self.p[a[i+1]]-self.p[b[j]])
                if d1<=d2:
                    self.face([a[i],a[i+1],b[j+1],b[j]],[ua[i],ua[i+1],ub[j+1],ub[j]])
                else:
                    self.face([a[i+1],b[j+1],b[j],a[i]],[ua[i+1],ub[j+1],ub[j],ua[i]])
                i+=1;j+=1
            elif (i+.5)*m<(j+.5)*n and i<n or j==m:
                self.face([a[i],a[i+1],b[j]],[ua[i],ua[i+1],ub[j]])
                i+=1
            else:
                self.face([a[i],b[j+1],b[j]],[ua[i],ub[j+1],ub[j]])
                j+=1
    def ringstrip(self,a,b,x,w,y0,y1):
        self.strip(a+[a[0]],b+[b[0]],[(x+w*i/len(a),y0) for i in range(len(a)+1)],[(x+w*i/len(b),y1) for i in range(len(b)+1)])
    def tip(self,r,v,x,w,y,y2,down=False):
        for i,a in enumerate(r):
            t=[a,r[(i+1)%len(r)],v]
            u=[(x+w*(i+j)/len(r),yy) for j,yy in [(0,y),(1,y),(.5,y2)]]
            if down:t.reverse();u.reverse()
            self.face(t,u)
# rib data: height, radius, lateral motion, breathing aperture, UV height
Z=np.array([-.5268,-.033,.146,.343,.518,.753,1.023,1.29,1.53,1.736,1.935,2.112,2.265,2.364])
R=np.array([1.50,1.235,1.151,.898,.94,1.049,1.086,1.016,.888,.758,.592,.426,.286,.175])
S=np.array([-.38,-.255,-.103,.081,.203,.181,.037,-.118,-.17,-.071,.124,.394,.66,.774])
G=np.array([0,0,0,0,.156,.426,.591,.528,.299,.102,0,0,0,0])
V=np.array([5,19,35,56,74,96,120,144,165,183,200,215,230,241])
N=[2,4,4,4,6,6,6,6,6,6,4,4,2,1]
# tangential and radial positions along the sculpted section
T={6:[0,.066,.233,.485,.747,.928,1],4:[0,.172,.478,.819,1],2:[0,.49,1],1:[.5,1.5]}
H={6:[0,.54,.88,1,.91,.585,0],4:[0,.812,1,.815,0],2:[0,1,0],1:[1,1]}
W=[1,.419,.73,.417]
THORNS=[(0,5,.34,.34,-.14),(1,8,.343,.33,.23),(2,6,.29,.32,-.06),(3,7,.353,.363,.21),
        (4,4,.355,.31,-.16),(5,8,.345,.33,.19),(6,5,.362,.338,-.13),(7,8,.29,.34,-.32)]
def seams(i):
    a=np.arange(8)*pi/4
    amp=np.array([.093,.83,1.25,.84,1.07,1.32,1.,.87])
    off=np.array([.0,-.018,.072,.018,.013,-.065,-.035,-.07])
    return a+S[i]*amp+off*np.sin(pi*i/13)+.054*np.sin(a*3.0+Z[i]*4.4)*np.sin(pi*i/13)
def stem_point(k,i,j):
    n=N[i]
    t=T[n][j]
    if i==13:
        a=(k+j+.5)*pi/4+S[i]
        return [-.075+R[i]*cos(.095)*sin(a),-R[i]*cos(a),Z[i]-.095*R[i]*sin(a)]
    ang=seams(i)
    gap=lambda l:G[i]*W[l%8//2] if l%2==0 else 0
    a=ang[k]+gap(k)
    b=ang[(k+1)%8]+(TAU if k==7 else 0)-gap(k+1)
    if i in (5,6,7,8):
        if k==0:b+=.062
        if k==1:a+=.062
        if k==6:b-=.064
        if k==7:a-=.064
    theta=a+(b-a)*t
    u=k+t
    z=Z[i]+.034*sin(u*pi/2+Z[i]*3.2)*sin(pi*i/13)
    h=H[n][j]
    if k%2!=0:h=H[n][-j-1]
    if i<=1:
        if i==0: theta=(k+t-.5)*pi/4
        if i==1: theta=(k+t)*pi/4+S[i]+.085*sin(pi*u/2)
    taper=min(1,max(0,(2.39-z)*1.24))
    root=max(0,1-(Z[i]+.035)/.36)
    depth=(.3+.09*(1-cos(u*pi))+root*.03)*taper+.065
    if i==0: depth=.45
    if gap(k)>0 or gap(k+1)>0:
        # cool valleys and a rolled lip framing the hot interior
        d=.5-.5*cos(u*pi)
        goal=np.interp(z,[.3,.5,.8,1.1,1.42,1.6,1.8],[.52,.55,.61,.627,.56,.462,.315])
        depth=depth*d+(1-d)*(R[i]-goal)
    thick=.049*sin(k*2.93-z*3.35+.5)+.042*sin(k*1.52+z*4.14)
    if i in range(1,13):
        # Keep the eight valleys clear of the letters through the whole turn.
        floor=np.interp(z,[0,.32,.5,.76,1.1,1.43,1.72,2,2.27],[.77,.51,.563,.68,.69,.61,.445,.274,.13])
        depth=min(depth,R[i]-floor)
    r=R[i]+thick*h*taper*min(i,1)-(1-h)*depth
    if i==2:
        z+=.031*h
        r-=.047*(1-h)
    if i==1:
        r+=.026*h-.064*(1-h)
    centre=-.065*max(0,(z-1.48)/.86)**2
    return [centre+r*sin(theta),-r*cos(theta),z]
def ribs():
    m=Mesh()
    rows={}; tex={}; weld={}
    for k in range(8):
        for i,n in enumerate(N):
            row=[];uv=[]
            for j in range(n+1):
                p=stem_point(k,i,j)
                key=tuple(np.round(p,6))
                if key not in weld:weld[key]=m.pt(p)
                row.append(weld[key])
                uv.append((5+128*(k//2)+59*((k%2)+j/n),V[i]))
            rows[k,i]=row;tex[k,i]=uv
    for k in range(8):
        for i in range(13):
            a,b=rows[k,i],rows[k,i+1]
            u,v=tex[k,i],tex[k,i+1]
            if i==THORNS[k][1]:
                for l,r in [(0,2),(4,6)]:
                    m.strip(a[l:r+1],b[l:r+1],u[l:r+1],v[l:r+1])
                root=a[2:5]+b[2:5][::-1]
                thorn(m,root,*THORNS[k])
            else:m.strip(a,b,u,v)
    crown(m,[rows[k,13][0] for k in range(8)])
    return m
def thorn(m,root,k,i,length,lift,swirl):
    c=np.mean([m.p[v] for v in root],0)
    out=unit(c*[1,1,0])
    # Roll the rectangular patch into a six-sided shoulder before growing the hook.
    for j,v in enumerate(root):
        t=(j-1)*TAU/6-pi/2
        m.p[v][2]=.47*m.p[v][2]+.53*(c[2]+.151*sin(t))
        m.p[v]+=.017*out
    side=np.array([-out[1],out[0],0])
    radial=unit(out+swirl*side)
    side=np.array([-radial[1],radial[0],0])
    up=np.array([0,0,1])
    last=root;v=323
    # ease out from bark into a recurved cat-claw
    for u,h,sz,angle,v2 in [(.425,.066,.111,.37,338),(.789,.322,.094,.897,355),(.979,.696,.056,1.365,372)]:
        ring=[]
        for j in range(6):
            t=(j-1)*TAU/6-pi/2
            offset=sz*(cos(t)*side+sin(t)*(cos(angle)*up-sin(angle)*radial))
            ring.append(m.pt(c+radial*length*u+up*lift*h+offset))
        m.ringstrip(last,ring,389,118,v,v2)
        last=ring;v=v2
    m.tip(last,m.pt(c+radial*(.873*length)+lift*up+.016*side),389,118,v,386)
def crown(m,base):
    last=base;v=253
    for x,z,r,tilt,v2 in [(-.036,2.491,.141,.54,263),(.041,2.588,.117,.99,273),(.153,2.661,.104,1.404,283),
                          (.262,2.658,.09,1.863,291),(.344,2.606,.071,2.4,298),(.368,2.542,.05,3.06,304),(.331,2.476,.04,3.92,309)]:
        new=[]
        for k in range(8):
            t=(k+.5)*pi/4+S[-1]+(v2-253)*.011
            new.append(m.pt([x+r*cos(tilt)*sin(t),-r*cos(t),z-r*sin(tilt)*sin(t)]))
        m.ringstrip(last,new,389,118,v,v2)
        last=new;v=v2
    m.tip(last,m.pt([.278,0,2.475]),389,118,v,313)
def post():
    m=Mesh('hard-light')
    pole=m.pt([0,0,.2])
    last=None
    for z,r,v in [(.49,.40,268),(.757,.535,285),(1.118,.56,318),(1.429,.48,346),(1.72,.277,365)]:
        ring=[]
        for i in range(12):
            a=(i-1.5)*pi/6
            ring.append(m.pt([r*sin(a),-r*cos(a),z]))
        if last is None:m.tip(ring,pole,5,374,v,253,True)
        else:m.ringstrip(last,ring,5,374,prev,v)
        last=ring;prev=v
    m.tip(last,m.pt([0,0,2]),5,374,prev,386)
    return m
# fold the body around a dorsal and ventral crease. s is positive toward Blender -Y.
sections=np.array([
# s, keel, spine, half-beam, bottom and top chamfers
[-.36,.071,.14,.018,.018,.013],
[-.245,-.002,.095,.029,.019,.016],
[-.16,-.033,.065,.034,.017,.012],

[.067,-.07,.065,.045,.017,.019],
[.159,-.044,.1,.043,.017,.014],
[.221,.012,.132,.04,.011,.016],
[.269,.062,.134,.035,.012,.013],
[.297,.073,.115,.022,.008,.008]])
def bird():
    m=Mesh()
    uv=lambda s,z:(6+(s+.36)*282,403+(z+.07)*282)
    for index,(s,low,high,r,d,e) in enumerate(sections):
        ring=[m.pt([r*x,-s,z]) for x,z in [(0,low),(1,low+d),(1,high-e),(0,high),(-1,high-e),(-1,low+d)]]
        if index==0:
            us=[(17+9*x,490+(z-.1)*308) for x,z in [(0,low),(1,low+d),(1,high-e),(0,high),(-1,high-e),(-1,low+d)]]
            m.p=m.p[:-6]
            ring=[m.pt([r*x,-s,z]) for x,z in [(1,low),(1,high),(-1,high),(-1,low)]]
            us=[(17+9*x,490+(z-.1)*308) for x,z in [(1,low),(1,high),(-1,high),(-1,low)]]
            m.face(ring[::-1],us[::-1])
        elif index==1:
            for tr in [[0,1,6],[0,6,5],[0,5,4],[1,7,6],[1,2,7],[2,8,7],[2,3,8],[3,9,8],[3,4,9],[3,0,4]]:
                ids=[(last+ring)[i] for i in tr]
                if tr in ([3,0,4],[1,2,7]):
                    m.face(ids,[(51,483),(51,501),(128,492)])
                else:m.face(ids,[uv(-m.p[v][1],m.p[v][2]) for v in ids])
        else:
            for j in range(6):
                ids=[last[j],last[(j+1)%6],ring[(j+1)%6],ring[j]]
                m.face(ids,[uv(-m.p[v][1],m.p[v][2]) for v in ids])
        last=ring
    tip=m.pt([0,-.36,.091])
    for j in range(6):
        ids=[last[j],last[(j+1)%6],tip]
        m.face(ids,[uv(-m.p[v][1],m.p[v][2]) for v in ids])
    return m
# plan coordinates in x and glTF z. Pleats run out from the hinge.
wing_plan=np.array([[0,-.12],[.12,-.17],[.46,.02],[.367,.081],[.317,.085],[.217,.14],[0,.13]])
def wing():
    m=Mesh()
    loops=[]
    for s in [-1,1]:
        ring=[m.pt([x,-y,.00082*o+s*.00518]) for (x,y),o in zip(wing_plan,[0,-1,1,-1,1,-1,0])]
        uv=[(221+x*300,456+y*300) for x,y in wing_plan]
        for tr in [[0,1,2],[0,2,3],[0,3,4],[0,4,5],[0,5,6]]:
            ids=tr if s<0 else tr[::-1]
            m.face([ring[i] for i in ids],[uv[i] for i in ids])
        loops.append(ring)
    for j in range(7):
        a,b=loops
        i=(j+1)%7
        m.face([a[i],a[j],b[j],b[i]],[(204,483),(40,483),(40,501),(204,501)])
    return m
# Eight broad courses compress the caged heart down to a single skin.
LOD=[(-.5268,1.50,4,397,0),(.015,1.254,8,405,0),(.335,.921,8,414,0),
     (1.017,1.135,8,440,0),(1.565,.932,8,460,-.01),(2.05,.54,6,478,-.033),
     (2.374,.212,4,491,-.079),(2.563,.15,4,497,.023),(2.647,.12,3,503,.24)]
def distant(full):
    m=Mesh()
    for j,(z,r,n,v,dx) in enumerate(LOD):
        ring=[]
        for k in range(n):
            a=TAU*(k/n-.125)
            radius=r*(1+.031*sin(5*a+z*4) if j in [1,2,3,4] else 1.)
            p=[dx+radius*sin(a),-radius*cos(a),z]
            if j==0:p=[[0,-1.5,z],[1.5,0,z],[0,1.5,z],[-1.5,0,z]][k]
            if j==7:p=[dx+r*cos(1.)*sin(a),-r*cos(a),z-r*sin(1.)*sin(a)]
            if j==8:
                b=TAU*(k/3-1/4)
                p=[dx+r*cos(1.94)*sin(b),-r*cos(b),z-r*sin(1.94)*sin(b)]
            ring.append(m.pt(p))
        if not j:
            m.face(ring[::-1],[(436+23*sin(k*pi/2),401+3.3*cos(k*pi/2)) for k in range(4)][::-1])
        else:
            m.ringstrip(last,ring,371,136,prev,v)
        last=ring;prev=v
    m.tip(last,m.pt([.363,.0,2.488]),371,136,503,507)
    # One vertex per silhouette thorn. Sculpt from the facet under the claw.
    anchor=len(full.p)-57-19*8
    centers=np.array(m.p)[np.array(m.f)].mean(1)
    for k in range(8):
        branch=np.array(full.p[anchor+k*19:anchor+k*19+19])
        point=branch[-1].copy()
        back=branch[:6].mean(0)
        score=np.linalg.norm((centers-back)*[1.,1.,1.27],axis=1)
        idx=int(score.argmin())
        centers[idx]=99
        point[2]-=.043
        point[:2]*=.982
        # keep the exposed lip as fine as the source allows at 60m
        v=m.pt(point)
        f=m.f[idx];uv=m.uv[idx]
        u=371+136*((atan2(point[0],-point[1])/TAU+.125)%1)
        z=np.interp(point[2],[l[0] for l in LOD],[l[3] for l in LOD])
        top=np.array([u,z])
        mid=np.mean(uv,0)
        top[0]+=round((mid[0]-u)/136)*136
        top=np.clip(.837*top+.163*mid,[371.6,403],[506.4,500])
        for j in range(3):
            tri=[f[j-1],f[j],v]
            coords=[uv[j-1],uv[j],top]
            if j==0:
                m.f[idx]=tuple(tri);m.uv[idx]=coords
            else:m.face(tri,coords)
    return m
