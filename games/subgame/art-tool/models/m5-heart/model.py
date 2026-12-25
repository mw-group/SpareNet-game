"""The Unopened. Model space is right, up from the heart, towards reader."""
import numpy as np
from math import pi, sin, cos, atan2, sqrt
from collections import Counter
V=lambda *a:np.array(a,dtype=float)
def unit(v):return v/np.linalg.norm(v)
def polar(a):return V(cos(a),sin(a))
def smooth(a):return a*a*(3-2*a)

class Mesh:
    def __init__(s,name):
        s.name=name;s.p=[];s.w=[];s.f=[];s.param=[];s.group='';s.joint='body'
    def vert(s,p,param=(),joint=None):
        i=len(s.p);s.p.append(np.array(p,float))
        w=joint or s.joint
        s.w.append({w:1} if type(w)==str else w)
        s.param.append(np.pad(np.atleast_1d(param).astype(float),(0,6-np.size(param))))
        return i
    def face(s,chart,ii,uv,tag=None):
        if len(ii)==4:
            # Use the shorter diagonal on curving surfaces
            p=np.array([s.p[k] for k in ii])
            if np.linalg.norm(p[1]-p[3])<np.linalg.norm(p[2]-p[0]):
                ii=ii[1:]+ii[:1];uv=uv[1:]+uv[:1]
            s.face(chart,ii[:3],uv[:3],tag)
            ii=ii[0:1]+ii[2:];uv=uv[0:1]+uv[2:]
        s.f.append((tuple(ii),chart,np.array(uv,float),tag or chart,s.group))
    def finish(s):
        # Orient each connected component consistently, then by signed volume.
        edges={};touch=[[] for f in s.f];todo=set(range(len(s.f)))
        for i,(idx,*_) in enumerate(s.f):
            for a,b in zip(idx,idx[1:]+idx[:1]):
                e=tuple(sorted((a,b)))
                if e in edges:
                    j,k=edges.pop(e);touch[i].append((j,k==a));touch[j].append((i,k==a))
                else:edges[e]=(i,a)
        if edges:print('boundaries',list(edges.items())[:10])
        assert not edges
        p=np.array(s.p);s.shells=[]
        while todo:
            start=todo.pop();q=[start];flip={start:False};volume=0
            for i in q:
                a,b,c=p[list(s.f[i][0])]
                volume+=(1-2*flip[i])*np.dot(a,np.cross(b,c))
                for j,same in touch[i]:
                    f=flip[i]^same
                    if j in todo:flip[j]=f;todo.remove(j);q.append(j)
                    else:assert flip[j]==f
            for i in q:
                if flip[i]^(volume<0):
                    idx,c,u,t,g=s.f[i];s.f[i]=(idx[::-1],c,u[::-1],t,g)
            s.shells.append(q)
        print(s.name,len(s.f),'triangles,',len(s.shells),'shells',Counter(g for *_,g in s.f))
        return s

def band(m,chart,row,last,uv,old,tag=None,skip=()):
    n=len(row)
    for i in range(n):
        if i in skip:continue
        j=(i+1)%n
        m.face(chart,[last[i],last[j],row[j],row[i]],[old[i],old[j],uv[j],uv[i]],tag)
def disc(m,chart,ring,uv,center=(0,0,0),param=(),tag=None,mid=(0,0)):
    k=m.vert(center,param)
    for i in range(len(ring)):m.face(chart,[ring[i-1],ring[i],k],[uv[i-1],uv[i],mid],tag)

def envelope(m):
    m.group='paper'
    xs=[-1.37,-1.18,-.86,-.42,0,.42,.86,1.18,1.37]
    edge=[(x,1.05) for x in xs]+[(1.465,1.016),(1.5,.93),(1.50,.51),(1.493,-.04),(1.50,-.56),(1.50,-.945),(1.47,-1.02),(1.38,-1.05),(.78,-1.05),(.1,-1.05),(-.58,-1.05),(-1.37,-1.05),(-1.468,-1.015),(-1.50,-.947),(-1.48,-.52),(-1.495,.06),(-1.50,.54),(-1.50,.94),(-1.46,1.021)]
    e=np.array(edge);n=len(e);bands=[]
    for j,(s,d,q) in enumerate([(0,0,1.161),(.013,.132,1.065),(.084,.203,.96)]):
        for side in ([-1,1] if j else [1]):
            r=[];uv=[]
            for i,xy in enumerate(e):
                x,y=xy*(1-s/V(1.50,1.05))
                rip=(.012*sin(5*x+2*y)+.007*sin(11*x-7*y)+.009*cos(3*x-2*y))
                dent=-.035*np.exp(-((x+1.32)**2+(y-.22)**2)/.086)-.023*np.exp(-((x-.92)**2+(y+.94)**2)/.04)
                h=d*(1-.23*abs(x*y/1.57)**2)+rip+dent+(.008 if side==1 else 0)
                r.append(m.vert((x+rip*.52,y+.013*cos(3.1*x+.9*y)+rip*.6,h*side),(x,y,side,j)))
                uv.append(xy*(1+(q-1)/V(1.50,1.05)))
            if not j:bands=[(r,uv)]*2;continue
            c='front' if side==1 else 'back'
            old,ouv=bands[side==1]
            band(m,c,r,old,uv,ouv,'paper',range(8) if j==2 and side>0 else ())
            bands[side==1]=(r,uv)
            if side==1 and j==2:anchor=(old,ouv,r,uv)
            if j==2:disc(m,c,r,uv,(0,0,side*.245),(0,0,side,4),'paper')
    # The upper edge folds forward, rolls over the hinge, and returns along
    # the underside all the way into the pocket. Both sides share the hinge.
    m.group='fold'
    out,uo,ins,ui=anchor
    x2=[-1.391,-1.188,-.79,-.255,0,.255,.79,1.188,1.391]
    y2=[.837,.638,.319,-.107,-.234,-.107,.319,.638,.837]
    top=[];bottom=[];gu=[];gd=[]
    for side in [1,-1]:
        rows=[(out if side>0 else ins)[:9]]
        tex=[[V(x,1.175) for x in xs]]
        chart='flap' if side==1 else 'lining'
        for j,t in enumerate([0,.18,.91,1]):
            row=[];uv=[]
            for i,(x0,x1,y1) in enumerate(zip(xs,x2,y2)):
                x=x0*(1-t)+x1*t
                y=(1.043 if side==1 else .983)*(1-t)+y1*t
                h=(.315+.013*cos(4*x)+.008*sin(8*x))+(.054-.017*abs(x))*t
                if side==-1:h-=.068
                if j==0:h-=.029
                if j==3:h-=side*.012
                y+=.014*cos(x*3.1)+.005*sin(6*x+.2)-.016*t
                if 0<i<8 and j==2:y+=.015
                if j in (1,2) and i in (0,8):x+=np.sign(x)*.024
                w=[.15,.78,1.,1.][j]
                row.append(m.vert((x,y,h),(x,y,side,t),{'body':1-w,'lid':w}))
                uv.append(V(x0*(1-t)+x1*t,1.043*(1-t)+y1*t))
            for k in range(8):
                m.face(chart,[rows[-1][k],rows[-1][k+1],row[k+1],row[k]],[tex[-1][k],tex[-1][k+1],uv[k+1],uv[k]],'lid')
            rows.append(row);tex.append(uv)
        if side==1:top=rows;gu=tex
        else:bottom=rows;gd=tex
    for k in [0,8]:
        off=V(-.077 if not k else .077,0)
        for i in range(4):
            a,b=gu[i][k],gu[i+1][k]
            m.face('flap',[top[i][k],top[i+1][k],bottom[i+1][k],bottom[i][k]],[a,b,b+off,a+off],'lip')
    for k in range(8):
        a,b=gu[-1][k],gu[-1][k+1];off=V(0,-.055)
        m.face('flap',[top[-1][k],top[-1][k+1],bottom[-1][k+1],bottom[-1][k]],[a,b,b+off,a+off],'lip')

def vine(m,name,bone,path,thorn=(),n=6,tint=0):
    m.group=name;m.joint=bone
    pts=np.array(path);t=pts[:,:3];w=pts[:,3]
    # Relax changes of curvature but keep the four curled tips.
    tension=.132 if name.startswith("tail") else .084
    t[1:-1]+=tension*(t[:-2]+t[2:]-2*t[1:-1])
    arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(t,axis=0),axis=1))]
    tang=np.array([unit(a) for a in np.diff(t,axis=0)])
    r=[];uv=[];frames=[]
    for i in range(len(t)):
        axis=unit(tang[max(0,i-1)]+tang[min(i,len(tang)-1)])
        b=unit(np.cross((V(0,0,-1) if not i else v),axis))
        v=unit(np.cross(axis,b))
        frames.append((b,v,axis))
        wi=1.
        if name.startswith('tail'):wi=[.967,.985,1.,1][min(i,3)]
        ra=[];ua=[]
        for j in range(n+1):
            a=2*pi*j/n+pi/2+pi/n
            rad=w[i]*(1+.041*sin(3*a+arc[i]*2.2)+.027*cos(2*a-arc[i]*2))
            off=rad*(b*cos(a)+v*sin(a))
            if j<n:ra.append(m.vert(t[i]+off,(arc[i],cos(a),sin(a),rad,tint,0),{bone:wi,'body':1-wi}))
            ua.append(V(arc[i],j/n))
        r.append(ra);uv.append(ua)
    spikes={}
    for i,dirc,length in thorn:
        aim=unit(V(*dirc))
        j=max(range(n),key=lambda j:np.dot(aim,m.p[r[i][j]]+m.p[r[i][(j+1)%n]]-2*t[i]))
        spikes[i,j]=length
    for i in range(len(t)-1):
        for j in range(n):
            l=(j+1)%n
            ids=[r[i][j],r[i][l],r[i+1][l],r[i+1][j]]
            us=[uv[i][j],uv[i][j+1],uv[i+1][j+1],uv[i+1][j]]
            if (i,j) not in spikes:
                m.face(name,ids,us,'wood');continue
            # The golden growth replaces a patch of the trunk.
            p=np.array([m.p[k] for k in ids]);c=p.mean(0)
            norm=unit(c-.5*(t[i]+t[i+1]));axis=unit(t[i+1]-t[i])
            h=spikes[i,j]
            def shoot(f,d,j):
                return m.vert(c+norm*h*d+axis*(d*d*.32*h)+f,(arc[i],0,0,0,0,j))
            bud=[];uu=[]
            for z in range(4):
                b=unit(p[z]-c);ext=min(.595*h,.85*np.linalg.norm(p[z]-c))
                bud.append(shoot(b*ext,.125,.08));uu.append(.87*us[z]+.13*np.mean(us,0))
            band(m,name,bud,ids,uu,us,'collar')
            # rounded chisel, with a small triangular end and a swept belly
            tip=[];tu=[]
            for z in range(3):
                ang=2*pi*z/3
                vec=(1-cos(ang))*.25
                u=cos(ang)*unit(p[0]-c)+sin(ang)*unit(p[1]-p[3])
                tip.append(shoot(.167*h*u,.865+.132*cos(ang),.905+.095*cos(ang)))
                tu.append(np.mean(us,0)+.121*(cos(ang)*(us[0]-us[2])+sin(ang)*(us[1]-us[3])))
            for i0,i1,k0,k1 in [(0,1,0,1),(1,2,1,1),(2,3,1,2),(3,0,2,0)]:
                f=[bud[i0],bud[i1],tip[k1]];q=[uu[i0],uu[i1],tu[k1]]
                if k0!=k1:f.append(tip[k0]);q.append(tu[k0])
                m.face(name,f,q,'thorn')
            m.face(name,tip,tu,'thorn')
    for i,side in ((0,-1),(-1,1)):
        h=w[i]*.78
        k=m.vert(t[i]+side*frames[i][2]*h,(arc[i],0,0,w[i],tint,0),m.w[r[i][0]])
        for j in range(n):
            m.face(name,[r[i][j],r[i][(j+1)%n],k],[uv[i][j],uv[i][j+1],V(arc[i]+side*h,(j+.5)/n)],'wood')

def plants(m):
    for s in [-1,1]:
        flip=lambda path:[(x*s,y,d,w) for x,y,d,w in path]
        right=s==1
        def twist(path,phase):
            return [(x,y+right*(.041*sin(i*.69+phase)-.012),d+r*.055*sin(i*1.4),r) for i,(x,y,d,r) in enumerate(path)]
        # sweep from the back of the letter over the shoulders
        path=[(.052,.259,-.314,.047),(.175,.465,-.319,.081),(.412,.635,-.339,.114),(.72,.683,-.368,.127),(1.039,.572,-.352,.142),(1.333,.345,-.377,.158),(1.597,.049,-.286,.161),(1.699,-.205,-.153,.172),(1.697,-.326,.086,.184),(1.77,-.194,.317,.187),(1.823,.054,.33,.174),(1.849,.297,.337,.159),(1.792,.5,.294,.151),(1.683,.709,.235,.144),(1.624,1.013,.148,.121),(1.425,1.213,.06,.128),(1.059,1.274,.146,.133),(.699,1.307,.078,.126),(.461,1.271,-.042,.116),(.29,1.146,-.172,.10),(.166,1.008,-.301,.082),(.054,.945,-.321,.062),(-.01,1.03,-.344,.032)]
        if right:
            path=path[:-2]+[(.135,.84,-.334,.064),(.196,.743,-.347,.044),(.305,.767,-.34,.029)]
        vine(m,'arch'+str(s),'vine'+str(int(right)),twist(flip(path),.6),[(3,(0,1,-.4),.172),(9,(s,.62,.24),.192)],6,int(right))
        path=[(.041,-1.001,-.249,.053),(.237,-.94,-.322,.097),(.405,-.813,-.312,.118),(.586,-.573,-.367,.145),(.827,-.421,-.36,.165),(1.108,-.412,-.341,.169),(1.396,-.517,-.31,.177),(1.593,-.695,-.22,.18),(1.677,-.821,-.028,.184),(1.667,-.866,.205,.18),(1.556,-.823,.391,.183),(1.383,-.688,.509,.188),(1.172,-.567,.53,.192),(.957,-.536,.509,.186),(.759,-.64,.472,.18),(.60,-.822,.425,.171),(.426,-.976,.355,.17),(.21,-1.04,.235,.149),(-.044,-1.095,.165,.135),(-.303,-1.153,.072,.117),(-.506,-1.201,.035,.085),(-.63,-1.303,.021,.046)]
        if not right:
            path[15:]=[(.577,-.784,.486,.178),(.396,-.951,.509,.171),(.168,-1.065,.541,.165),(-.074,-1.109,.54,.152),(-.325,-1.16,.483,.125),(-.567,-1.206,.475,.098),(-.684,-1.303,.464,.069),(-.681,-1.419,.394,.034)]
        vine(m,'arm'+str(s),'vine'+('2' if right else '3'),twist(flip(path),2.2),[(8,(s,0,.2),.179),(12,(-s*.46,1,.27),.197)],6,int(not right))
    tails=[
    [(-1.263,-.87,.36,.127),(-1.31,-1.093,.279,.162),(-1.414,-1.284,.253,.157),(-1.546,-1.452,.212,.142),(-1.608,-1.657,.149,.134),(-1.55,-1.861,.09,.122),(-1.405,-2.017,.057,.115),(-1.23,-2.157,.063,.099),(-1.136,-2.336,.085,.081),(-1.158,-2.49,.124,.07),(-1.267,-2.592,.172,.058),(-1.392,-2.598,.216,.043),(-1.466,-2.528,.234,.034),(-1.46,-2.44,.233,.025),(-1.392,-2.411,.227,.017)],
    [(-.411,-.996,-.177,.092),(-.56,-1.139,-.258,.15),(-.664,-1.351,-.222,.15),(-.692,-1.582,-.164,.147),(-.608,-1.787,-.075,.139),(-.431,-1.968,.012,.123),(-.295,-2.152,.057,.113),(-.273,-2.372,.101,.099),(-.343,-2.542,.129,.093),(-.477,-2.66,.14,.083),(-.513,-2.794,.132,.075),(-.447,-2.9,.08,.061),(-.327,-2.93,.034,.05),(-.232,-2.87,.009,.038),(-.223,-2.774,.009,.026),(-.289,-2.736,.014,.018)],
    [(.497,-1.013,-.199,.107),(.604,-1.173,-.26,.154),(.615,-1.349,-.196,.144),(.511,-1.527,-.102,.142),(.361,-1.699,.017,.133),(.313,-1.897,.094,.126),(.391,-2.086,.133,.115),(.547,-2.237,.13,.095),(.712,-2.339,.11,.085),(.788,-2.496,.047,.074),(.752,-2.659,-.021,.067),(.65,-2.735,-.086,.056),(.521,-2.71,-.116,.047),(.467,-2.617,-.135,.035),(.509,-2.544,-.143,.018)],
    [(1.272,-.859,.375,.124),(1.282,-1.083,.236,.161),(1.359,-1.274,.238,.156),(1.49,-1.423,.192,.147),(1.536,-1.627,.112,.135),(1.471,-1.835,.012,.124),(1.31,-1.994,-.052,.109),(1.17,-2.146,-.094,.093),(1.128,-2.309,-.122,.08),(1.199,-2.449,-.147,.06),(1.352,-2.502,-.191,.048),(1.463,-2.441,-.212,.037),(1.476,-2.337,-.227,.027),(1.406,-2.285,-.247,.018)]]
    for i,path in enumerate(tails):
        s=-1 if i<2 else 1
        sp=[(3,(s,.13,.23),.161),(6,(-s,.73,.1),.135)] if i in (0,3) else [(4+(i==2),(s,.2,.1),.149)]
        path=[(x+s*(.20 if i in [0,3] else .086)*smooth(min(1,j/10)),y,
               (d*.53+.108 if i in [0,3] else d*.325-.242),max(.021,r)) for j,(x,y,d,r) in enumerate(path)]
        if i in (0,3):
            j=8
            p=np.array(path);path.insert(j,.5625*(p[j-1]+p[j])-.0625*(p[j-2]+p[j+1]))
        vine(m,'tail'+str(i),'end'+str(i),path,sp,5,i in [1,3])

def frame(normal,angle=0):
    n=unit(V(*normal));u=unit(np.cross(V(0,1,0),n));v=np.cross(n,u)
    return np.array([u*cos(angle)+v*sin(angle),v*cos(angle)-u*sin(angle),n])

def leaves(m):
    def leaf(j,base,tip,width,dirc,joint):
        m.group='leaf'+str(j);m.joint=joint
        a=V(*base);b=V(*tip);v=unit(b-a)
        u=unit(np.cross(v,V(*dirc)));n=np.cross(u,v)
        bot=m.vert(a,(0,0,0));top=m.vert(b,(0,1,0))
        rows=[]
        for t,h,wd in [(.32,.061,1.),(.66,.074,.854)]:
            row=[]
            for l,r,z in [(-1,0,0),(0,1,.049),(1,0,.008),(0,-1,-.055)]:
                row.append(m.vert(a*(1-t)+b*t+u*width*(l*wd+.21*sin(t*pi))+n*(h+z+.025*l*(t-.5)),(l,t,r)))
            rows.append(row)
        for s,f in [(1,1),(-1,3)]:
            ch=m.group+str(s)
            for g,h in [(0,f),(f,2)]:
                x0=0 if g else -1;x1=1 if h==2 else 0
                aa,bb=rows
                m.face(ch,[bot,aa[g],aa[h]],[(0,0),(x0,.32),(x1,.32)],'leaf')
                m.face(ch,[aa[g],aa[h],bb[h],bb[g]],[(x0,.32),(x1,.32),(x1*.82,.66),(x0*.82,.66)],'leaf')
                m.face(ch,[bb[g],bb[h],top],[(x0*.82,.66),(x1*.82,.66),(0,1)],'leaf')
    for k,s in enumerate([-1,1]):
        def make(j,base,tip,w,n=(0,0,1),bottom=False):
            def signed(p):return (p[0]*s,p[1],p[2])
            leaf(10*k+j,signed(base),signed(tip),w,signed(n),'vine'+str(2 if j==5 else (3-k) if bottom and j!=3 else k))
        make(0,(1.682,.944,.362),(1.977,.58 if k else .52,.23),.179,(.87,.29,1))
        make(1,(1.126,1.261,.373),(.591 if k else .624,1.436 if k else 1.475,.323),.189,(-.05,.48,1))
        make(2,(1.536,1.213,.258),(1.87,1.189,-.158),.159,(.78,.47,.16))
        make(3,(1.66,-.376,.286),(1.955,-.71 if k else -.743,.345),.153,(.4,-.1,1),True)
        make(4,(.938,-.616,.406),(.792,-1.339,.393),.161,(0,.1,1),True)
        make(5,(.389,-1.13,.234),(.61,-1.501,.281),.144,(-.57,.04,.99),True)
        make(6,(.851,-.332,-.341),(.425,.026,-.323),.162,(.15,.23,-1),True)
        make(7,(1.27,.534,-.331),(1.502,1.014,-.268),.18,(.83,.42,-1))

def rose(m,k,paint):
    s=2*k-1;m.group='rose'+str(k);m.joint='vine'+str(k)
    basis=frame((s*.27,.35 if k==0 else .24,1),.17 if k else -.23)
    base=V(1.341*s,1.056-.045*k,.479)
    def point(p,h):return base+np.r_[p,h]@basis
    n=20;angles=np.arange(n)*2*pi/n
    r=.51 if not k else .485
    edge=paint.rho(k+1,angles)
    rows=[]
    for i,(rad,ht,amp) in enumerate([(.51,-.122,.027),(.91,-.062,.027),(1,.005,.056),(.79,.107,.051),(.44,.177,.041)]):
        ring=[];uv=[]
        for j,a in enumerate(angles):
            u=polar(a);ch=sin(5*a+.6*i+k)+.43*sin(3*a-2*i)
            z=ht+ch*amp
            xy=(rad*(edge[j]/300+.055*ch))*u*r
            f=rad
            if i==3:f=.776+.061*cos(4*a+.4*k)
            if i==4:f=.424+.068*sin(3*a+2.1*k)
            if i==1:f=.976
            pp=f*edge[j]*u*.978
            ring.append(m.vert(point(xy,z),(*pp,rad,i,k)))
            uv.append(u*[.46,.86,1,.75,.396][i])
        if i:
            c=m.group+('B' if i<3 else 'F')
            band(m,c,ring,rows[-1][0],uv,rows[-1][1],'sepals' if i<3 else 'petal')
        rows.append([ring,uv])
    disc(m,m.group+'B',*rows[0],point((0,0),-.126),(0,0,0,-1,k),'sepals')
    disc(m,m.group+'F',*rows[-1],point((0,0),.16),(0,0,0,5,k),'petal')

def keepsake(m):
    m.group='billet';m.joint='vine3'
    basis=frame((.006,.065,-1),.35)
    a=V(-.323,-.503,-.536)
    rows=[]
    for i,(r,d) in enumerate([(.966,-.047),(1,.009),(.954,.043)]):
        ring=[];uv=[]
        for x,y in [(1,.849),(.886,1),(-.886,1),(-1,.849),(-1,-.851),(-.886,-1),(.886,-1),(1,-.851)]:
            ring.append(m.vert(a+V(.379*x*r,.266*y*r,d)@basis,(x*r,y*r,i)))
            uv.append(V(x,y)*[.815,1,.892][i])
        if i:band(m,'mini'+str(i),ring,rows[-1][0],uv,rows[-1][1],'billet')
        rows.append([ring,uv])
    for i in [0,2]:disc(m,'mini'+str(1+(i==2)),*rows[i],a+V(0,0,[-.052,0,.063][i])@basis,(0,0,i),'billet')

def seal(m,stage,pa):
    # Each piece is a closed volume. The growing fault proceeds through the
    # rolled rim and the inner stamp. New fracture faces take their own UVs.
    m.joint='lid';m.group='gold'
    def rim(a):
        return (pa.rho(0,np.array([a]))[0]/290.)*polar(a)
    def gild(p,h,off=V(0,0),edge=0,ring=0):
        x,y=p
        if stage==3 and y<-.18:
            return m.vert((.506*x+off[0],.506*y+off[1],.24+h+.006*cos(8*x-4*y)),(*p,h,edge,ring),'body')
        return m.vert((.506*x+off[0],.506*y+off[1],.381+h-.027*y+.005*cos(8*x-4*y)+off[0]*.23),(*p,h,edge,ring))
    def sides(a,b,chart):
        n=len(a);length=np.r_[0,np.cumsum([np.linalg.norm(m.p[a[(j+1)%n]]-m.p[a[j]]) for j in range(n)])]
        for i in range(n):
            j=(i+1)%n;x,y=length[i:i+2]
            m.face(chart,[a[i],a[j],b[j],b[i]],[(x,0),(y,0),(y,.12),(x,.12)],'amber')
    if stage==0:
        n=26
        rows=[]
        for i,(r,h) in enumerate([(1,0),(1.017,.089),(.912,.168),(.77,.106)]):
            ring=[];uv=[]
            for a in np.arange(n)*2*pi/n:
                p=r*rim(a)
                if i==3:p=.753*polar(a)
                ring.append(gild(p,h,ring=i));uv.append(p*[.95,1.088,1,.99][i])
            if i:band(m,'face0',ring,rows[-1][0],uv,rows[-1][1],'seal')
            rows.append([ring,uv])
        # side strip and back disk
        m.f=m.f[2*n:]
        sides(rows[0][0],rows[1][0],'edge0')
        disc(m,'under0',*rows[0],(0,0,.383),(0,0,0,0,0),'amber')
        disc(m,'face0',*rows[-1],(0,0,.481),(0,0,.116,0,4),'seal')
        return
    def piece(key,line,mid,offset,slip,small=False):
        # one outline, with a separate lip around broken facets
        ps=np.array([p for p,_ in line])
        n=len(ps);rings=[]
        for j in range(3):
            row=[];uv=[]
            for u,(p,isrim) in enumerate(line):
                d=p-mid
                f=[1,1,.883][j]
                real=mid+f*d
                edge=(0 if isrim==2 else (1 if j<2 else 0))
                h=[.0,.085,.112][j]
                if isrim:h+=(.049 if j==2 else .012 if j==1 else 0)
                elif j==2:h+=.006*cos(u*18)
                row.append(gild(real,h,offset,edge,j))
                uv.append(mid+([1,1.025,.87][j])*d)
            if j==2:band(m,key,row,rings[1][0],uv,rings[1][1],'seal')
            rings.append((row,uv))
        sides(rings[0][0],rings[1][0],key+'E')
        for j in [0,2]:
            tag='seal' if j else 'amber'
            h=(.137 if small else .108) if j else 0.
            k=gild(mid,h,offset,0,3 if j else 0)
            ids,uv=rings[j]
            for i in range(n):m.face(key+('' if j else 'B'),[ids[i-1],ids[i],k],[uv[i-1],uv[i],mid],tag)
    if stage==1:
        a=1.22;b=4.41
        crack=[V(.109,.66),V(.196,.47),V(-.091,.113),V(.067,-.047),V(-.176,-.294),V(-.098,-.412),V(-.283,-.67)]
        for j in range(2):
            t=np.linspace(a,b,14) if not j else np.linspace(b,a+2*pi,14)
            line=[(rim(x),1 if i in (0,13) else 2) for i,x in enumerate(t)]
            line+=[(p,0) for p in (crack if j else crack[::-1])]
            piece('crack'+str(j),line,V(-.488 if not j else .512,.09 if not j else -.09),V((2*j-1)*.019,.006-.016*j),0)
    if stage==2:
        center=V(-.059,.038)
        angles=[.12,1.22,2.03,3.22,4.41,5.286]
        def fault(a,i):
            d=rim(a)-center;normal=V(-d[1],d[0])*(-1 if i%2 else 1)
            return [(center+d*.39+normal*.061,0),(center+d*.66-normal*.071,0)]
        for i,a in enumerate(angles):
            j=(i+1)%6;b=angles[j]+(2*pi if not j else 0)
            line=[(center,0)]+fault(a,i)
            line+=[(rim(t),1 if k in (0,3) else 2) for k,t in enumerate(np.linspace(a,b,4))]
            line+=fault(b,j)[::-1]
            piece('chip'+str(i),line,center*.4+.603*polar((a+b)*.5),(.028+.007*cos(i*4))*polar((a+b)*.5),0)
    if stage==3:
        for i,(a,b) in enumerate([(.245,.816),(2.186,2.985),(4.02,4.455),(5.361,5.712)]):
            line=[(rim(t),1 if j in [0,3] else 2) for j,t in enumerate(np.linspace(a,b,4))]
            line+=[(.72*polar(b-.02),0),((.71-.067*sin(i))*polar((a+b)*.5-.05),0),(.73*polar(a+.08),0)]
            piece('rem'+str(i),line,.824*polar((a+b)*.5),V(.019*cos(a),-.017),0,True)

def sculpt(paint):
    body=Mesh('letter')
    envelope(body);plants(body);leaves(body)
    for i in [0,1]:rose(body,i,paint)
    keepsake(body)
    for p in body.p:
        if p[2]>.53:p[2]=.53+(p[2]-.53)*.756
        if p[2]<-.395:p[2]=-.395+(p[2]+.395)*.72
    meshes=[body.finish()]
    for i in range(4):
        w=Mesh('wax-'+str(i));seal(w,i,paint);meshes.append(w.finish())
    print(sum(len(m.f) for m in meshes),'total triangles')
    return meshes
