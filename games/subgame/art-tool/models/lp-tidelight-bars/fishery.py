from model import *
def piling(m,side,x):
    # z, half breadth, material coordinate
    profile=[(0,.294,0),(.036,.32,.025),(.182,.265,.085),(.229,.231,.102),(.265,.152,.145),
    (.44,.146,.191),(1.314,.12,.317),(1.339,.141,.331),(1.377,.149,.351),(1.445,.149,.385),
    (1.487,.142,.407),(1.50,.119,.422),(2.45,.109,.527),(2.544,.136,.547),
    (2.69,.148,.589),(2.772,.148,.622),(2.838,.138,.654),(2.855,.118,.663),
    (2.962,.129,.694),(2.986,.186,.707),(3.086,.196,.775),(3.105,.175,.786),
    (3.177,.211,.828),(3.263,.203,.883),(3.343,.143,.947),(3.378,.071,.982)]
    n=12
    prev=None
    holes=[]
    for i,(h,r,t) in enumerate(profile):
        def pt(j,a):
            a-=pi/n
            sc=r
            if i<4:
                sc*=1+.064*cos(a*3+side)+.052*sin(5*a+.5)
            if 4<i<19:sc*=1+.025*sin(3*a+h)
            X=x+side*(.018*sin(h*1.75)-.035*h/3-sc*cos(a))
            y=sc*sin(a)
            z=h
            if i in [2,3]:z+=.022*cos(a+1)+.011*sin(4*a)
            if 6<=i<=11 or 13<=i<=17:z-=.035*sin(a+pi/n+.5)+.009*cos(2*a+2*pi/n)
            return X,y,z
        row=m.ring(n,pt)
        if prev is None:tip(m,row,m.p((x,0,0)),'pile',.008,0)
        else:
            hole=i==9 or i==15
            between(m,prev,row,'pile',last,t,skip=[0] if hole else [])
            if hole:holes.append([prev[0],prev[1],row[1],row[0]])
        prev=row;last=t
    tip(m,row,m.p((x-.051*side,0,3.39)),'pile',last,1)
    return holes
def cross(m,a,b,k):
    # roll UVs along each strand, with a dark underside
    for i in range(4):
        j=(i+1)%4
        v,w=[(.05,.86),(.81,1.),(.91,.07),(.0,.12)][i]
        m.poly([a[i],a[j],b[j],b[i]],[uv(k,0,v),uv(k,0,w),uv(k,1,w),uv(k,1,v)])
def bead(m,opening,k):
    # ring around the short connecting loop then widen to the float shoulder
    old=opening
    p=center([m.verts[j] for j in old])
    root=[]
    for j in old:
        d=m.verts[j]-p
        root.append(m.p(p+V((d.x*.73,d.y*.87,-.048))))
    cross(m,old,root,'rope')
    a=math.atan2(m.verts[root[0]].y-p.y,m.verts[root[0]].x-p.x)
    b=math.atan2(m.verts[root[1]].y-p.y,m.verts[root[1]].x-p.x)
    sign=1 if sin(b-a)>0 else -1
    z=p.z-.17
    r=.132
    for i,(h,w,v) in enumerate([(.117,.426,.865),(.073,.875,.696),(.002,1,.485),(-.081,.816,.298),(-.122,.48,.113)]):
        row=m.ring(8,lambda j,t:(p.x+r*w*cos(a+sign*t),p.y+r*w*sin(a+sign*t),z+h))
        if i==0:
            for j in range(4):
                A,B=root[j],root[(j+1)%4];C,D,E=row[j*2],row[j*2+1],cycle(row,j*2+2)
                u=j/4
                m.poly([A,B,D],[uv(k,u,1),uv(k,u+.25,1),uv(k,u+.125,v)])
                m.poly([A,C,D],[uv(k,u,1),uv(k,u,v),uv(k,u+.125,v)])
                m.poly([B,D,E],[uv(k,u+.25,1),uv(k,u+.125,v),uv(k,u+.25,v)])
        else:between(m,prev,row,k,last,v)
        prev=row;last=v
    tip(m,row,m.p((p.x,p.y,z-.134)),k,last,0)
def make_net(wide):
    m=Sculpt('hard')
    H=3.5 if wide else 1
    N=14 if wide else 4
    anchors=[piling(m,s,s*H) for s in [-1,1]]
    # construct the openwork from a half-edge graph, with one throat per connection
    P={}; links={};edges={}
    def spot(key,p):
        P[key]=V(p);links[key]=[]
    def tie(i,j,k='cord'):
        edges[i,j]=k;links[i].append(j);links[j].append(i)
    sockets={}
    for y in range(5):
        for x in range(N+1-y%2):
            t=(x+.5*(y%2))/N
            sag=sin(pi*t)**1.15
            X=(t*2-1)*(H-.272)
            z=1.401+.327*y-(.062+.015*y)*sag+.016*sin(1.7*x+1.4*y)*sag
            Y=.057*sag*sin(3.8*t+.43*y)+.009*cos(3*x+4*y)
            spot((x,y),(X,Y,z))
            if x and y in (0,4):tie((x-1,y),(x,y),'rope')
            if y:
                for i in ([x,x+1] if y%2 else [x-1,x]):
                    if (i,y-1) in P:tie((x,y),(i,y-1))
            if x in (0,N) and y in (2,4):tie((x,y),(x,y-2))
            if x in (0,N) and y in (0,4):
                hole=anchors[int(x==N)][y//4]
                k=('post',x,y)
                spot(k,center([m.verts[i] for i in hole]));sockets[k]=hole
                tie((x,y),k,'rope')
            if y==0:
                spot(('buoy',x),(X,Y,z-.11))
                tie((x,y),('buoy',x),'rope')
    ends={}
    for i,J in links.items():
        if len(J)<2:continue
        v=P[i]
        T=sorted(J,key=lambda j:math.atan2(P[j].z-v.z,P[j].x-v.x))
        def radius(j):
            if j[0]=='buoy':return .022
            return .033 if edges.get((i,j),edges.get((j,i)))=='rope' else .0195
        front=[];back=[];uvs=[]
        for l,j in enumerate(T):
            k=cycle(T,l+1)
            d1=P[j]-v;d2=P[k]-v
            a=math.atan2(d1.z,d1.x);b=math.atan2(d2.z,d2.x)
            delta=(b-a)%tau
            phi=a+delta*.5
            w1=radius(j);w2=radius(k)
            R=min(.069,(w1+w2)*.5/max(sin(delta*.5),.1))
            off=(w1-w2)*.5/cos(delta*.5) if abs(cos(delta*.5))>.2 else 0
            dx,dz=R*cos(phi)-off*sin(phi),R*sin(phi)+off*cos(phi)
            if i[1]==2 and i[0] in (0,N) and abs(dz)<.012:
                dx*=1.49
            h=.026 if max(w1,w2)>.02 else .017
            front.append(m.p(v+V((dx,-h,dz))))
            back.append(m.p(v+V((dx,h,dz))))
            uvs.append(uv('cord',.5+dx*5,.5+dz*6.2))
        if len(T)>2:
            m.poly(front,uvs);m.poly(back,uvs)
        for l,j in enumerate(T):
            ends[i,j]=[front[l-1],front[l],back[l],back[l-1]]
    for (i,j),k in edges.items():
        a=ends[i,j]
        if j[0]=='buoy':bead(m,a,'red' if j[1]%2 else 'gold')
        elif j[0]=='post':
            b=sorted(sockets[j],key=lambda p:(m.verts[p].y,m.verts[p].z))
            b=[min(sockets[j],key=lambda q:(m.verts[p]-P[i]-m.verts[q]+P[j]).length) for p in a]
            assert len(set(b))==4
            cross(m,a,b,k)
        else:
            b=ends[j,i]
            cross(m,a,[b[1],b[0],b[3],b[2]],k)
    m.fit((-H-.32,-.32,0),(H+.32,.32,3.39))
    return m
