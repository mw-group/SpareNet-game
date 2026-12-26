"""Pillar carpentry. All dimensions are metres. UV addresses here are atlas pixels
measured down from the top edge of the supplied scan."""
from math import sqrt
import numpy as np
from mathutils import Vector

class Surface:
    def __init__(self):
        self.points=[]; self.polys=[]; self.uv=[]
    def v(self,*p):
        self.points.append(tuple(p))
        return len(self.points)-1
    def face(self,vs,uv):
        assert len(uv)==len(vs)
        self.polys.append(list(vs))
        self.uv.append(list(uv))
    def rect(self,vs,x0,y0,x1,y1):
        self.face(vs,[(x0,y1),(x1,y1),(x1,y0),(x0,y0)])
    def proj(self,vs,center,ppu,up=(0,0,1),turn=False,mirror=False):
        # Unfold locally before placing, so even oblique end cuts keep the brush scale.
        p=np.array([self.points[i] for i in vs])
        n=np.cross(p[1]-p[0],p[2]-p[0]); n/=np.linalg.norm(n)
        r=np.cross(up,n); r/=np.linalg.norm(r)
        a=np.stack([r,-np.cross(n,r)],axis=1)
        c=p@a
        c-=(c.max(0)+c.min(0))*.5
        if mirror: c[:,0]*=-1
        if turn: c=c[:,::-1]
        self.face(vs,c*np.array(ppu)+center)

def timbers(s):
    # Each stave is lofted between two independently broken arrises.
    # The high side of the split peels away. The shallow flats are for
    # old end grain and the freshly pulled-out fibres get the brighter strip.
    # x limits at floor & nominal head, front and back planes, head heights L to R
    records=[
      (-1.465,-.936,-1.467,-1.02,-.193,.198,
       [0,.117,.288,.408,.736,1], [3.061,3.301,2.62,3.077,2.741,2.78],
       [3.16,3.021,2.79,2.957,2.631,2.687]),
      (-.899,-.343,-.959,-.471,-.098,.192,
       [0,.235,.494,.795,1],[2.504,2.193,2.24,2.60,2.246],
       [2.56,2.316,2.085,2.479,2.392]),
      (-.311,.253,-.275,.275,-.20,.188,
       [0,.311,.428,.71,.818,1],[2.771,2.396,2.945,2.54,3.333,2.825],
       [2.701,2.589,2.89,2.862,3.06,3.085]),
      (.296,.845,.347,.787,-.189,.098,
       [0,.175,.407,.567,.714,1],[2.96,3.24,2.89,3.6,3.124,3.37],
       [3.01,3.103,3.064,3.442,3.04,3.18]),
      (.88,1.46,.853,1.471,-.185,.199,
       [0,.173,.285,.508,.856,1],[3.204,2.978,3.315,2.519,2.94,2.663],
       [3.174,2.986,3.088,2.887,2.86,2.809])]
    # grain origin along the trunk, left/right limits across the grain, density
    front=[(379,118,70,103),(878,10,58,-70),(507,179,135,112),
           (375,237,191,96),(846,70,119,-115)]
    back=[(834,71,120,-105),(875,12,58,-68),(483,175,134,99),
          (374,71,117,121),(399,118,70,118)]
    # lock all side joins to the same ruled planes as the top cuts
    def edge(i,b,z):
        q=records[i]; t=z/max(q[7]+q[8])
        return q[b]+(q[2+b]-q[b])*t
    for i,(x0,x1,_,__,fy,by,tt,fz,bz) in enumerate(records):
        foot=[]; crown=[]
        for b,(y,zs) in enumerate(((fy,fz),(by,bz))):
            # Slightly non-square cuts in plan, keeping broad faces planar
            j=[.009,-.008,.004,-.008,.004][i]*(-1 if b else 1)
            foot.append([s.v(x0,y,0),s.v(x1,y+j,0)])
            row=[]
            for k,(t,z) in enumerate(zip(tt,zs)):
                if b and k not in (0,len(tt)-1):
                    t+=(.042,-.019,.021,-.048)[k-1]*(-1 if i%2 else 1)
                x=edge(i,0,z)*(1-t)+edge(i,1,z)*t
                fold=max(0,z-min(zs)-.14)*(.185 if k%2 else .092)
                if k in (0,len(tt)-1): fold*=.58
                row.append(s.v(x,y+j*(x-x0)/(x1-x0)+(1-2*b)*fold,z))
            crown.append(row)
        a,b=foot[0]; c,d=foot[1]
        s.proj([c,d,b,a],(320+59*i,928),80,up=(0,1,0))
        for side in (0,1):
            lo,hi=foot[side]; row=crown[side]
            u,v0,v1,den=(back if side else front)[i]
            def ink(ids,raw=False):
                if side: ids=ids[::-1]
                if raw:
                    # lengthwise grain where a chip is pared away
                    k=(i+ids[1]+side)%3
                    u0=(658,982,633)[k]
                    # The pull along a tooth runs toward the bleached end of the same stave
                    corners=np.array([s.points[v] for v in ids])
                    dims=np.ptp(corners,axis=0)
                    d=min(137,37/dims[0],114/dims[2])
                    if side and i==0:
                        s.proj(ids,(647,274),118,turn=True)
                        return
                    m=min(679 if k!=1 else 1010,u0+.5*d*dims[2])
                    s.face(ids,[(m+d*(z-corners[:,2].max()),274+d*(x-.5*(corners[:,0].max()+corners[:,0].min()))) for x,y,z in corners])
                else:
                    s.face(ids,[(u+den*z,v0+(v1-v0)*(x-x0)/(x1-x0))
                              for x,y,z in (s.points[n] for n in ids)])
            # cut out protruding splinters before triangulating the root of the fork
            line=list(reversed(row))
            while len(line)>2:
                picks=[]
                for k in range(1,len(line)-1):
                    p,q,r=[s.points[t] for t in line[k-1:k+2]]
                    h=q[2]-p[2]-(p[2]-r[2])*(q[0]-p[0])/(p[0]-r[0])
                    if h>0.015: picks.append((h,k))
                if not picks: break
                h,k=max(picks)
                ink(line[k-1:k+2],h>.17 or (i==0 and side and h>.025))
                del line[k]
            # the valley may run deep so triangulate from the lowest root
            k=min(range(len(line)),key=lambda t:s.points[line[t]][2])
            ink([lo,hi,line[k]])
            for h in range(len(line)-1):
                ink([hi if h<k else lo,line[h],line[h+1]])
        notch=None
        for r,vs in enumerate([[c,a,crown[0][0],crown[1][0]],[b,d,crown[1][-1],crown[0][-1]]]):
            if (i,r) in [(0,0),(4,1),(3,1)]:
                zcut={0:2.75,4:2.378,3:2.841}[i]
                notch=s.v(edge(i,r,zcut),(.025 if i==0 else -.071),zcut)
                for triad in ([vs[0],vs[1],notch],[vs[1],vs[2],notch],[vs[0],notch,vs[3]]):
                    s.proj(triad,(590+27*i-40*r,219),102,turn=True,mirror=(i+r)%2)
            else:
                s.proj(vs,(590+27*i-40*r,219),102,turn=True,mirror=(i+r)%2)
        for k in range(len(tt)-1):
            fr,ba=crown
            A,B,C,D=fr[k],fr[k+1],ba[k+1],ba[k]
            # The grain runs from the high point down into the split, not across it
            pairs=([A,B,C],[C,D,A]) if (i+k)%2 else ([A,B,D],[B,C,D])
            if notch is not None:
                if i==0 and k==0:
                    pairs=([A,B,notch],[notch,B,C],[notch,C,D])
                elif i!=0 and k==len(tt)-2:
                    pairs=([A,B,notch],[A,notch,D],[D,notch,C])
            for n,ids in enumerate(pairs):
                pale=(k+2*i+n)%4
                s.proj(ids,[(309,234),(307,160),(307,319),(977,344)][pale],78,
                       up=(0,1,0),mirror=k%2)
    # Two battered chocks, tapped into opposing slots. The four bearing
    # edges of the timbers define the exact span. Neither stick goes through a post.
    for i,z,dz,yy in [(0,.887,.322,-.2),(2,1.831,-.301,.2)]:
        h=.204 if i==0 else .215
        y0,y1=(yy,-.128) if i==0 else (.125,yy)
        shape=[(0,0,.026),(1,0,.0003),(1,.69,.028),(1,1,.081),(0,1,.0003)]
        if i==2: shape.pop(2)
        rows=[]
        for side,y in enumerate([y0,y1]):
            row=[]
            for k,(b,t,cut) in enumerate(shape):
                zz=z+dz*b+h*t+(.042*t if b else 0)
                xx=edge(i+2 if b else i,1-b,zz)+(1-2*b)*(cut+(.034 if side==b else 0))
                row.append(s.v(xx,y,zz))
            rows.append(row)
            s.proj(row[::-1] if side else row,(492+28*side,151),141,
                   up=(-dz,.0,.655),mirror=side)
        for k in range(len(shape)):
            j=(k+1)%len(shape)
            ids=[rows[0][j],rows[0][k],rows[1][k],rows[1][j]]
            s.proj(ids,((588,148) if k==len(shape)-2 else (607,223)),131,up=(0,1,0))

def horizon(s):
    # Pinch two crests into sharp edges to retain the split under the triangle budget.
    crest=[(-1.461,3.164),(-.672,2.342),(.181,3.216),(.345,2.742),(.646,3.6),(1.462,2.761)]
    a,b=(s.v(crest[k][0],0,crest[k][1]) for k in (2,4))
    rows=[]
    for side,sign in enumerate([-1,1]):
        bottom=[s.v(x,sign*y,0) for x,y in [(-1.463,.194),(.013,.193),(1.463,.191)]]
        top=[a if k==2 else b if k==4 else s.v(x,sign*y,z-.058*side) for k,((x,z),y) in enumerate(zip(crest,([.193,.143,0,.196,0,.188],[.193,.193,0,.144,0,.196])[side]))]
        rows.append((bottom,top))
        l,m,r=bottom
        # Paired loops follow the dominant strokes of the near model.
        loops=([l,m,top[1]],[m,r,top[3]],[l,top[1],top[0]],
               [m,top[3],top[1]],[r,top[5],top[3]],
               [top[1],top[3],top[2]],[top[3],top[5],top[4]])
        grain=([[[413.0, 119.66], [413.0, 68.0], [527.785, 91.974]],
                [[404.0, 68.0], [404.0, 118.75], [538.358, 79.62]],
                [[852.136, 116.351], [678.828, 68.0], [618.0, 116.226]],
                [[442.0, 166.588], [612.007, 181.845], [587.206, 135.0]],
                [[432.0, 118.31], [608.704, 118.266], [607.488, 68.0]],
                [[889.0, 254.0], [909.715, 293.357], [934.262, 285.652]],
                [[907.0, 254.0], [907.955, 295.33], [950.114, 265.161]]],
               [[[553.916, 91.975], [442.0, 68.0], [442.0, 119.66]],
                [[857.537, 79.622], [726.0, 118.75], [726.0, 68.0]],
                [[607.844, 181.129], [547.016, 133.0], [378.0, 181.251]],
                [[624.62, 135.0], [649.422, 181.836], [483.0, 166.481]],
                [[566.776, 130.0], [567.992, 180.319], [395.0, 180.354]],
                [[924.122, 286.831], [897.224, 293.51], [877.0, 254.0]],
                [[931.553, 264.86], [886.945, 295.374], [886.0, 254.0]]])
        for face,uv in zip(loops,grain[side]):
            s.face(face[::-1] if side else face,uv)
    (l,h),(m,n)=rows
    for k in range(2):
        s.proj([m[k],m[k+1],l[k+1],l[k]],(391,925),90,up=(0,1,0))
    for k in range(5):
        ids=list(dict.fromkeys([h[k],h[k+1],n[k+1],n[k]]))
        if k==0: s.proj(ids,(977,345),61,up=(1,0,0))
        else: s.proj(ids,(315,216),109,up=(1,0,0))
    for ids in [[m[0],l[0],h[0],n[0]],[l[2],m[2],n[5],h[5]]]:
        s.proj(ids,(712 if ids[0]==m[0] else 740,104),[98,82],turn=True)

# The shade and suspension have the same triangular section. Cropped corners
# become the iron ribs. Below the paper is a folded, returned iron hem.
tri=np.array([[-.2,-.2],[.2,-.045],[-.045,.2]])
def lamp(s,far=False):
    def triangle(z,scale):
        return [s.v(x,y,z) for x,y in tri*scale]
    def ring(z,scale,clip):
        out=[]
        for i,a in enumerate(tri):
            for b in (tri[i-1],tri[(i+1)%3]):
                pt=(a+(b-a)*clip/np.linalg.norm(b-a))*scale
                out.append(s.v(*pt,z))
        return out
    def cable(z,flat):
        return [s.v(-flat,-flat,z),s.v(.02,-.02,z),s.v(-.02,.02,z)]
    cord=cable(.6,.020)
    if far:
        A,B,C=cord
        D=s.v(.02,-.02,2.2); E=s.v(-.02,.02,2.2)
        for ids in ([A,B,D],[B,C,E],[B,E,D],[C,A,E],[E,A,D]):
            s.proj(ids,(941,743),154)
        foot=triangle(0,1)
        s.proj(foot[::-1],(395,950),127,up=(0,1,0))
        for i in range(3):
            j=(i+1)%3
            s.face([foot[i],foot[j],cord[j],cord[i]],[(81,511),(178,523),(149,400),(139,399)])
        return
    top=cable(2.2,.006)
    for i in range(3):
        j=(i+1)%3
        s.proj([cord[i],cord[j],top[j],top[i]],(941,743),154)
    low=triangle(0,.93)
    sill=triangle(.031,1.)
    lip=triangle(.071,.953)
    inner=triangle(0,.54)
    s.proj(inner[::-1],(263,932),211,up=(0,1,0))
    for k in range(3):
        j=(k+1)%3
        s.proj([low[j],low[k],inner[k],inner[j]],(600,217),244,up=tuple(Vector(s.points[low[k]])+Vector(s.points[low[j]])))
    for i in range(3):
        j=(i+1)%3
        s.proj([low[i],low[j],sill[j],sill[i]],(374+33*i,912),296)
        s.proj([sill[i],sill[j],lip[j],lip[i]],(484 if i!=1 else 505,580),390 if i!=1 else 371)
    hoops=[ring(*row) for row in [
        (.095,.944,.047),(.425,.426,.088),(.46,.462,.087)]]
    for i in range(3):
        j=(i+1)%3
        a=hoops[0]
        s.proj([lip[i],a[2*i+1],a[2*i]],(602,137),218)
        s.proj([lip[i],lip[j],a[2*j],a[2*i+1]],(695-82*i,137),235)
    for level,(a,b) in enumerate(zip(hoops,hoops[1:])):
        for k in range(6):
            j=(k+1)%6
            ids=[a[k],a[j],b[j],b[k]]
            if level==0:
                if k%2:
                    if k==3:
                        s.proj(ids,(135,468),135,mirror=True)
                    else:
                        s.proj(ids,(135,468),130,mirror=k==1)
                else: s.proj(ids,(248+41*k,957),372,turn=True)
            else:
                s.proj(ids,(582,220),408)
    neck=triangle(.528,.216)
    socket=triangle(.561,.205)
    a=hoops[-1]
    for i in range(3):
        j=(i+1)%3
        s.proj([a[2*i],a[2*i+1],neck[i]],(587,154),346)
        s.proj([a[2*i+1],a[2*j],neck[j],neck[i]],(644-27*i,151),346)
        s.proj([neck[i],neck[j],socket[j],socket[i]],(421+42*i,580),487)
        s.proj([socket[i],socket[j],cord[j],cord[i]],(601+21*i,141),438)
