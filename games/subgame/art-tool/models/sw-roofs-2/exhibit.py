"""Set and scale figure for the unlit plate only. All asset geometry
in the plate comes from the corresponding glTF file on disk."""
from studio import *
from craft import uvfit,normal,WOOD,WANE,r,INK as BLACK,TAR
from collections import defaultdict
from functools import lru_cache
from math import pi
import random
@lru_cache(None)
def asset(short,ref=False):
    return meshfile(('refs/' if ref else 'out/')+'sw-roof-'+short+'.glb')
def shade(k):
    return (k+3,k+1,k)
class Stage:
    def __init__(self):self.groups=defaultdict(list);self.things=[]
    def put(self,poly,col,out=None,uv=None,axis=None):
        p=V(poly,float)
        if len(col)>3 and uv is None:uv=uvfit(p,col,axis)
        if out is not None and np.dot(normal(p),out)<0:
            p=p[::-1]
            if uv is not None:uv=uv[::-1]
        for i in range(1,len(p)-1):
            ix=[0,i,i+1]
            if uv is None:self.groups[col].append(p[ix])
            else:self.groups[None].append((p[ix],V(uv)[ix]))
    def all(self):
        meshes=[]
        for k,group in self.groups.items():
            if k is None:
                p,t=zip(*group)
                meshes.append((V(p),V(t),GATE))
            else:meshes.append((V(group),None,k))
        return meshes+self.things
    def beam(self,start,end,width,depth=None,timber=0,up=None):
        a=V(start);b=V(end)
        w=unit(b-a)
        if up is None:up=[0,0,1] if abs(w[2])<.88 else [0,-1,0]
        d=unit(np.cross(w,up))
        h=np.cross(w,d)
        depth=depth or width
        corners=[d*width/2*i+h*depth/2*j for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        for i,c in enumerate(corners):
            e=corners[(i+1)%4]
            col=[(75,621,266,27,0),(65,612,289,36,0),(63,608,272,39,0),(95,616,248,33,180)][i]
            if timber==1:col=[TAR,r(27),WOOD,WANE][i]
            if timber==2:col=[r(9),r(1),r(0),r(13)][i]
            if isinstance(timber,tuple):col=timber
            self.put([a+c,a+e,b+e,b+c],col,c+e,axis=w)
        for x,o in ((a,-w),(b,w)):
            self.put([x+q for q in corners],timber if isinstance(timber,tuple) else (167,610,45,39,0),o)
    def band(self,rows,n=8,colors=None,rot=0):
        def ring(x,y,z,w,d):
            return V([[x+cos(rot+i*2*pi/n)*w/2,y+sin(rot+i*2*pi/n)*d/2,z] for i in range(n)])
        rings=[ring(*row) for row in rows]
        for i,(a,b) in enumerate(zip(rings,rings[1:])):
            for j in range(n):
                k=(j+1)%n
                self.put([a[j],a[k],b[k],b[j]],colors[(i*n+j)%len(colors)])
        self.put(rings[0][::-1],colors[0]); self.put(rings[-1],colors[-1])
    def man(self,x,y):
        # The height of the figure, including the soles, is 1.800 m.
        def ring(rows,value,n=9,ang=.0):
            self.band([(x+a,y+b,z,w,d) for a,b,z,w,d in rows],n,[shade(value),shade(value+1),shade(value+2)],ang)
        for i in (-1,1):
            ring([(i*.145,i*.075+.047,.001,.146,.28),(i*.145,i*.075+.06,.082,.133,.26),(i*.143,i*.075,.145,.12,.145)],20)
            ring([(i*.143,i*.075,.079,.116,.154),(i*.139,i*.068,.24,.13,.17),(i*.123,i*.054,.384,.158,.19),(i*.119,i*.048,.46,.132,.149),(i*.11,i*.062,.535,.166,.17),(i*.092,0,.76,.202,.228),(i*.084,0,.918,.194,.246)],23)
            ring([(i*.147,i*.065,.112,.122,.151),(i*.14,i*.065,.325,.156,.181),(i*.14,i*.062,.35,.162,.19)],21)
            ring([(i*.294,-.002,.793,.067,.078),(i*.307,i*.032,.89,.097,.11),(i*.304,i*.036,.949,.069,.082),(i*.293,i*.036,1.108,.115,.13),(i*.275,i*.02,1.17,.113,.144),(i*.239,.008,1.367,.15,.19),(i*.21,-.006,1.45,.10,.144)],24)
        ring([(0,-.02,.726,.49,.349),(0,-.016,.854,.445,.31),(0,-.01,1.04,.326,.22),(0,-.003,1.235,.442,.255),(0,0,1.39,.548,.283),(0,0,1.463,.401,.242),(0,0,1.509,.12,.153)],24,11)
        ring([(0,0,1.024,.373,.261),(0,0,1.092,.37,.26)],19)
        ring([(0,0,1.398,.523,.326),(0,-.02,1.505,.301,.265),(0,.0,1.548,.18,.196)],27)
        ring([(0,.035,1.505,.134,.14),(0,.044,1.591,.166,.202),(0,.018,1.627,.198,.238),(0,.014,1.735,.205,.227),(0,.01,1.783,.16,.176),(0,.01,1.8,.094,.092)],21)
    def shadow(self,x,y,dx,dy,z,tint):
        self.put([(x+dx*cos(t),y+dy*sin(t),z) for t in np.linspace(0,2*pi,12,endpoint=False)],tint)

def pitch(p):
    a=radians(28)
    return np.stack([p[...,0],p[...,1]*cos(a)-p[...,2]*sin(a),
                     p[...,1]*sin(a)+p[...,2]*cos(a)+height(p[...,0])],-1)
def height(x):return 3.561-.20*(1-(x/4)**2)
def strip(mesh,off,flip):
    # Crop only the supplied field courses which run past the gable.
    p,t,tex=mesh
    p=p.copy()
    x=[];u=[]
    if flip:
        p,t=p[:,::-1],t[:,::-1];p[:,:,0]*=-1
    p+=off
    for tri,uv in zip(p,t):
        if tri[:,0].max()<=-4 or tri[:,0].min()>=4:continue
        q=list(np.column_stack([tri,uv]))
        for sign in (-1,1):
            if tri[:,0].max()<=4 and tri[:,0].min()>=-4:break
            temp=[]
            for i,v in enumerate(q):
                w=q[i-1];start=sign*w[0]<=4;end=sign*v[0]<=4
                if start!=end:temp.append(w+(v-w)*((4*sign-w[0])/(v[0]-w[0])))
                if end:temp.append(v)
            q=temp
        for i in range(2,len(q)):
            a=V([q[0],q[i-1],q[i]])
            x.append(a[:,:3]);u.append(a[:,3:])
    if x:return pitch(V(x)),V(u),tex
def roof(stage,far=False,board=False):
    lod='-far' if far else ''
    for k in [-1,1]:
        if not board:
            edge=asset('edge-'+('a' if k==-1 else 'b')+lod)
            stage.things.append(change(edge,lambda p:pitch(p+[2*k,0,0])))
            hanger=asset('hang'+lod)
            anchor=pitch(V([3.87*k,-.34,-.1]));anchor[2]=3.3
            stage.things.append(change(hanger,lambda p:p+[anchor[0],anchor[1],anchor[2]]))
    if board:
        stage.beam((-4,2.26,4.748),(4,2.26,4.748),6.26,.136,r(1),up=(0,-sin(radians(28)),cos(radians(28))))
        return
    for i,off in enumerate([.0,-1.45,.84,-.698,.0]):
        for j in range(-2,2):
            key=('a','b','b','a','b','a','a')[(i*3+j+2)%7]
            y=.227+1.07*i
            part=strip(asset('slates-'+key,True),(j*4+2+off,y,0),((i+j*2)%3==1))
            if part:stage.things.append(part)
    for x in range(-4,4):
        for y in range(5):
            quad=V([[x,.343+y*1.07,-.022],[x+1,.343+y*1.07,-.022],[x+1,1.413+y*1.07,-.022],[x,1.413+y*1.07,-.022]])
            quad=pitch(quad)
            stage.put(quad,r(23),[0,0,1])
            stage.put(quad,r([24,22,26,23][(x+y*3)%4],180 if y%2 else 0),[0,0,-1])
        for u in (0,):
            stage.beam(pitch(V([x,.344,-.08])),pitch(V([x,5.62,-.08])),.094,.118,1)
    for j in (-1,1):
        stage.beam(pitch(V([j*3.946,.33,-.069])),pitch(V([j*3.946,5.61,-.069])),.112,.165,1)
    for y in [1.51,3.54,5.32]:
        for j in [-1,1]:
            stage.beam(pitch(V([0,y,-.218])),pitch(V([3.91*j,y,-.218])),.157,.17,0)

def rocks(stage):
    rng=random.Random(8847)
    # Large split faces step back on both sides, leaving the roof line legible.
    mats=[(834,870,128,137,0),r(19),r(20),r(21),(152,112,99,80,0),(15,111,112,81,0),(233,341,158,55,0)]
    # A continuous escarpment, folds cut across the joints of the masonry.
    nodes=[(-5.23,4.92,1.23),(-4.68,4.9,2.28),(-4.26,5.11,4.84),(-3.87,5.33,5.81),(-2.82,5.46,6.09),(-2.68,5.59,6.43),(-1.45,5.73,6.67),(-.91,5.8,6.42),(.22,5.37,6.55),(.64,5.29,6.15),(1.82,5.58,6.05),(2.93,5.62,6.11),(3.71,5.59,5.86),(4.16,4.98,5.34),(4.47,4.84,3.71),(5.04,4.79,2.68)]
    def crown(pt):
        x,y,z=pt
        return (x+.139,6.58+(x*.053),z+.16)
    for i,(a,b) in enumerate(zip(nodes,nodes[1:])):
        x,y,z=a;u,v,w=b
        f=(x+.53*(x/5),y-.311,0)
        g=(u+.53*(u/5),v-.311,0)
        stage.put([a,b,crown(b),crown(a)],mats[4+i%3],(0,0,1))
        stage.put([a,b,g,f],mats[[0,0,3,1,0,2,1,6,2,4,0,5,0,3,0][i]],(0,-1,0),axis='x')
        if i==0 or i==len(nodes)-2:
            n=1 if i else -1
            pt=b if i else a
            stage.put([pt,crown(pt),(pt[0]+.5*n,6.53,0),g if i else f],r(2),(n,0,0))
    # Buttresses at the foot shed small chunks onto the yard.
    for sign in (-1,1):
        for i,(x,y,z,w,d) in enumerate([(4.367,4.65,3.45,1.07,1.03),(4.716,4.246,1.61,1.071,1.4),(4.373,3.849,.802,1.17,.94),(4.856,3.49,.34,.608,.45)]):
            a=(sign*(x+.51*w),y-d*.38,.0)
            b=(sign*(x-.53*w),y-d*.47,.0)
            c=(sign*(x+.431*w),y+d*.58,.0)
            e=(sign*(x+.208*w),y+.031,z*.77)
            f=(sign*(x-.234*w),y-.123,z*.9)
            h=(sign*(x-.132*w),y+.25*d,z)
            stage.put([a,b,f,e],mats[(0,3,1,4)[i]],(0,-1,0),axis='x')
            stage.put([a,e,h,c],r((9,0,11,14)[i]),(sign,0,0))
            stage.put([e,f,h],mats[4],(0,0,1))
            stage.put([b,f,h,c],r(9),(-sign,0,0))
    # Masonry coursing on the retaining wall. A shaded shelf runs its length.
    wall=pyramid(Image.open("refs/masonry.jpg"))
    for ix in [-1,0]:
        for iz in range(2):
            y=4.59
            corners=[(4*ix,y,2.36*iz),(4*ix+4,y,2.36*iz),(4*ix+4,y,2.36*iz+2.36),(4*ix,y,2.36*iz+2.36)]
            uv=V([[6,673],[1017,673],[1017,77],[6,77]]) if iz==0 else V([[1017,486],[6,486],[6,6],[1017,6]])
            ix2=[[0,1,2],[0,2,3]]
            stage.things.append((V(corners)[ix2],uv[ix2],wall))
    stage.beam((-4,4.555,.19),(4,4.555,.19),.25,.38,2)
    stage.beam((-4,4.58,4.66),(4,4.58,4.66),.24,.241,0)
def shed(board=False,far=False,outline=False):
    st=Stage()
    roof(st,far,board)
    if not outline:
        rocks(st)
        st.put([(-5.52,4.6,-.01),(5.85,5.53,-.01),(4.98,.17,-.01),(3.85,-.88,-.01),(-4.76,-.71,-.01)],(206,199,189),(0,0,1))
        st.put([(-3.85,4.31,.0),(4.18,4.57,.0),(3.51,1.13,.0),(-3.54,.06,.0)],(178,171,162),(0,0,1))
        st.shadow(-1.132,-1.51,.49,.21,.006,(184,176,165))
        st.shadow(-1.132,-1.51,.29,.12,.009,(142,135,127))
    st.man(-1.132,-1.51)
    for i in (-1,0,1):
        x=3.38*i
        z=height(x)-.183 if not board else 3.181
        st.band([(x,.16,0,.617,.639),(x,.16,.364,.59,.59),(x,.16,.49,.432,.457)],4,[r(1),r(11),r(14),r(9),r(20)],pi/4)
        st.beam((x,.16,.45),(x,.16,z),.236,.245,i%2)
        for h in (.59,z-.26):
            st.beam((x,.16,h),(x,.16,h+.084),.257,.273,TAR)
        for j in (-1,1):
            if j*i>0:continue
            st.beam((x,.16,z-.855),(x+j*.857,.16,z-.1),.15,.168,0)

        if not outline:
            st.beam((x,4.42,.077),(x,4.42,z+2.189),.241,.213,1)
            st.beam((x,.16,z-.93),(x,1.555,z+.661),.16,.156,0)
            st.beam((x,.08,z-.011),(x,4.816,z+2.496),.16,.22,1)
            st.shadow(x,.16,.53,.273,.023,(160,153,144))
    for i in [-1,1]:
        st.beam((0,.19,3.205 if not board else 3.18),(3.81*i,.19,3.385 if not board else 3.18),.197,.173,0)
    return st.all()
