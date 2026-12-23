"""Distant silhouettes. Each proxy is a single closed genus zero skin.
Reproject the high mesh using rays through its lengthwise frame.
"""
from models import *
from fit_lod import improve
from mathutils.bvhtree import BVHTree
from mathutils import Vector

def raypaint(m,org,dr,base):
    f,t=zip(*m.tri())
    tree=BVHTree.FromPolygons(m.v,f,all_triangles=True)
    loc=V(m.v)[V(f)];tex=V(t);d1=loc[:,1]-loc[:,0];d2=loc[:,2]-loc[:,0]
    normal=np.cross(d1,d2)
    k1=np.cross(d2,normal)/col(dot(normal,normal))
    k2=np.cross(normal,d1)/col(dot(normal,normal))
    # Only the small LOD corner needs projection. The interpolation and pigment
    # lookup are vectorised. Blender's BVH tracer takes one ray per query.
    hits=[tree.ray_cast(Vector(o),Vector(d),4.6) for o,d in zip(org.reshape(-1,3),dr.reshape(-1,3))]
    valid=V([h[2] is not None for h in hits])
    ids=V([h[2] for h in hits if h[2] is not None])
    rel=V([h[0][:] for h in hits if h[2] is not None])-loc[ids,0]
    a,b,c=tex[ids].transpose(1,0,2)
    xy=a+col(dot(rel,k1[ids]))*(b-a)+col(dot(rel,k2[ids]))*(c-a)
    result=base.copy().reshape(-1,3);result[valid]=sample(at.atlas,xy[:,0],xy[:,1])
    return result.reshape(base.shape)
def near(tile,x,y):
    i,j,w,h=tiles[tile]
    return sample(at.atlas,(i+5+x*(w-11))/1023,(j+5+y*(h-11))/1023)
def distant_arch(hi):
    m=Mesh('root-a-far')
    # inside, outside and profiles are fitted independently to keep free headroom
    stages=[
     ((-3.99,-1.23),(-6.05,-1.23),-.14,1.06),
     ((-3.85,2.158),(-6.17,1.67),-.248,1.46),
     ((-3.58,2.89),(-5.52,3.81),-.16,1.07),
     ((-3.04,4.34),(-4.34,5.94),-.032,1.16),
     ((-1.74,5.39),(-2.5,7.39),.097,1.12),
     ((-.60,6.11),(-.546,7.82),.045,1.39),
     ((1.796,5.68),(2.52,7.25),-.144,1.11),
     ((3.236,3.94),(4.43,5.56),-.29,1.18),
     ((3.72,3.241),(5.43,3.17),-.44,1.12),
     ((4.193,.795),(5.946,1.28),-.171,1.05),
     ((4.51,-1.23),(6.03,-1.23),-.03,.94)]
    p=[];u=[];w=[];rows=[]
    for i,(inside,outside,y,dy) in enumerate(stages):
        a=np.insert(V(inside),1,y);b=np.insert(V(outside),1,y)
        o=(a+b)*.5
        p.append(o);u.append(F);w.append(unit(a-b))
        row=[o+F*dy,a,o-F*dy,b]
        if i==1:row[3]=b+[-.27,0,-.47]
        if i==5:row[2]+=[0,.23,0]
        rows.append(m.ring(row))
    s=arc(V(p))
    for i in range(len(rows)-1):bridge(m,rows[i],rows[i+1],'farA',s[i],s[i+1])
    m.cap(rows[0],'farA',[.5,.047],[.12,.036],True)
    m.cap(rows[-1],'farA',[.5,.95],[.14,.04])
    # Spend the last three vertices on the breaks in the arch silhouette.
    for idx,pt in [(2,[-5.42,-.108,5.03]),(3,[-3.14,.202,7.14]),(7,[4.996,-.181,5.07])]:
        a,b=rows[idx][3],rows[idx+1][3]
        t=m.point(pt)
        for key,(ids,xy) in list(m.faces.items()):
            if a not in ids or b not in ids: continue
            m.faces.pop(key)
            start=ids.index(a) if ids[(ids.index(a)+1)%4]==b else ids.index(b)
            A,B,C,D=np.roll(ids,-start)
            uvw=np.roll(xy,-start,axis=0)
            mid=.5*(uvw[0]+uvw[1])
            for tri,uv2 in [([A,t,D],[uvw[0],mid,uvw[3]]),([t,B,C],[mid,uvw[1],uvw[2]]),([t,C,D],[mid,uvw[2],uvw[3]])]:
                m.faces[m.num]=(tri,V(uv2));m.num+=1
    def texture(x,y):
        t=np.interp(y,s,np.arange(len(s)));q=hermite(p,t);a=hermite(u,t);b=unit(hermite(w,t))
        d=polar(a,b,x*tau)
        return raypaint(hi,q+2.28*d,-d,near('gate',(x+.06)%1,y))
    return m,texture

def distant_hook(hi):
    m=Mesh('root-b-far')
    # Stagger the silhouette vertices on successive turns of the helix.
    # This keeps the contour rounding past the joins even with only 22 vertices.
    times=V([0,1.53,3.085,4.79,6.51,8.53,10.49])
    path=hermite(hookpath,times)
    path[1:-1,:2]*=1.062
    path[:,3]*=1.29
    tube=Shoot(m,'farB',path,3,ref=Z,spin=.415,ushift=-.07,flute=0,vspan=(0,.954))
    for i,row in enumerate(tube.rows):
        if i==0: continue
        for j,index in enumerate(row):
            s=times[i]+[.346,-.354,0][j] * (1 if i<6 else 1.65)
            center=hermite(hookpath,s)
            T=unit(hermite(hookpath,s+.01)[:3]-hermite(hookpath,s-.01)[:3])
            U=ortho(T,m.v[index]-tube.p[i])
            m.v[index]=center[:3]*[1.051,1.051,1]+U*center[3]*(1.28 if i<6 else 1.75)
    tube.end([-.981,-.307,7.744],'farB')
    m.cap(tube.rows[0],'farB',[.48,.053],[.3,.045],True)
    m.fit([[-1.494,-2.525,-1.532],[2.049,1.877,8.527]])
    improve(hi,m,6.3,niter=8)
    def texture(x,y):return near('spiral',(x+.09)%1,y)
    return m,texture
def distant_wall(hi):
    m=Mesh('root-c-far')
    top=[(-3.585,3.05),(-2.83,3.691),(-2.026,3.76),(-1.83,2.95),(-1.35,3.902),(-.376,4.45),(-.02,3.05),(.772,4.06),(1.57,3.426),(1.764,3.083),(2.45,4.091),(3.512,4.672)]
    ground=[(-3.76,-1.202),(-1.44,-1.17),(1.246,-1.156),(3.41,-1.181)]
    for side in [1,-1]:
        tile='farC' if side==1 else 'farD'
        gp=m.ring([[x,side*(-.71+.15*sin(x*3)),z] for x,z in ground])
        tp=m.ring([[x,side*(-.44-.17*cos(x*3)+.043*sin(x*5)),z] for x,z in top])
        def panel(ids,tile,rev):
            m.face(ids,tile,[(.028+.947*(m.v[k][0]+3.76)/7.29,.02+.96*(m.v[k][2]+1.202)/5.9) for k in ids],rev)
        i=j=0
        while i<len(ground)-1 or j<len(top)-1:
            if j==len(top)-1 or (i<len(ground)-1 and ground[i+1][0]<top[j+1][0]):
                panel([gp[i],gp[i+1],tp[j]],tile,side<0);i+=1
            else:
                panel([gp[i],tp[j+1],tp[j]],tile,side<0);j+=1
        if side==1:front=gp+tp[::-1]
        else:back=gp+tp[::-1]
    for i in range(len(front)):
        y=.1 if i in range(1,len(ground)) else .63
        m.face([front[i],front[i-1],back[i-1],back[i]],'farC',[(.65,y),(.38,y),(.38,y+.226),(.65,y+.226)])
    def texture(x,y,sgn):
        xx=(x-.028)/.947;zz=(y-.02)/.96
        origin=np.stack((xx*7.29-3.76,0*x-2*sgn,zz*5.9-1.202),-1)
        return raypaint(hi,origin,origin*0+[0,sgn,0],near('wall' if sgn==1 else 'wallback',xx,zz))
    m.fit([[-3.77,-.848,-1.202],[3.538,.788,4.693]])
    old=V(m.v)
    improve(hi,m,5.85,niter=6)
    m.v=list(mix(old,V(m.v),V([.305,.5,.15])))
    m.fit([[-3.77,-.848,-1.202],[3.538,.788,4.693]])
    return m,lambda x,y:texture(x,y,1),lambda x,y:texture(x,y,-1)
def distant_tree(hi):
    m=Mesh('tree-far')
    r1=m.ring([[0,-.473,-.43],[.389,.236,-.43],[-.388,.225,-.43]])
    r2=m.ring([[.106,-.274,2.086],[.296,.174,2.291],[-.282,.233,2.042]])
    r3=m.ring([[.016,-.287,3.281],[.426,.214,3.567],[-.389,.324,3.296]])
    r4=m.ring([[-.14,-1.339,4.435],[1.27,.06,4.596],[-.276,1.347,4.605],[-1.457,.03,4.328]])
    bridge(m,r1,r2,'farT',0,.256)
    ids=bridge(m,r2,r3,'farT',.256,.436)
    bridge(m,r3,r4,'farT',.436,.715)
    cone(m,r4,m.point([-.278,.175,5.403]),'farT',.715,1)
    m.cap(r1,'farT',[.53,.084],[.26,.055],True)
    for i,front,back in [(0,[1.961,-.622,3.564],[1.155,-.539,4.195]),(2,[-1.766,.456,2.856],[-1.08,.203,3.566])]:
        f,_=m.faces.pop(ids[i]);a,b,c,d=f
        p=m.point(front);q=m.point(back)
        # Splay the tip and lift its crest to pick up the side clouds.
        m.face([a,b,p],'farT',[(.01,.224),(.273,.225),(.157,.641)])
        m.face([b,c,q,p],'farT',[(.273,.243),(.343,.404),(.465,.88),(.571,.608)])
        m.face([c,d,q],'farT',[(.33,.395),(.59,.39),(.64,.88)])
        m.face([d,a,p,q],'farT',[(.713,.436),(.844,.235),(.93,.640),(.82,.881)])
    m.fit([[-1.766,-1.35,-.431],[1.972,1.35,5.403]])
    rest=V(m.v)
    improve(hi,m,1.85,niter=9)
    m.v=list(mix(rest,V(m.v),col(V([.31,.31,.31,.22,.32,.21,.18,.35,.55,.55,.63,.98,.73,.8,.84,.92,.64,.68]))))

    def texture(x,y):
        return mix(near('trunk',x,y*2.74),near('cloud',x,sat((y-.246)/.613)),col(smooth((y-.318+.026*np.sin(tau*x*3))/.07)))
    return m,texture
