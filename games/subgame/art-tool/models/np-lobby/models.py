"""Metres. Local Z up. Each closed sweep shares exact position indices at every turn."""
from math import cos,sin,pi,atan2,sqrt
from collections import defaultdict
import numpy as np
TAU=pi*2
parts={}
spec={
 'desk':(3,.8,1.12,900),'keys':(1.3,.16,.9,600),'chair':(.85,.85,1.1,700),
 'sofa':(1.7,.85,.95,800),'clock':(.56,.36,2.2,700),'fire':(1.9,.55,1.35,900),
 'lamp':(.46,.46,1.6,400),'table':(.8,.8,.5,300),'plant':(1,1,1.6,700),
 'phone':(.24,.22,.16,500),'bell':(.1,.1,.075,150),'book':(.5,.36,.06,200),
 'trunk':(.9,.5,.5,400),'radio':(.46,.24,.32,300)}
def start(key,name=None,pivot=(0,0,0)):
    global M
    M=Mesh(name or 'np-'+key,pivot)
    parts.setdefault(key,[]).append(M)
class Mesh:
    def __init__(self,name,pivot):
        self.name=name; self.pivot=pivot; self.v=[];self.inds={};self.cuts={};self.faces=[];self.uv=[];self.tex=[]
    def vertex(self,p):
        k=tuple(round(float(a),7) for a in p)
        if k not in self.inds:
            self.inds[k]=len(self.v);self.v.append(k)
        return self.inds[k]
    def face(self,pts,tex,uv):
        inds=[self.vertex(p) for p in pts]
        ids=[i for i,v in enumerate(inds) if v not in inds[:i]]
        if len(ids)<3:return
        self.faces.append([inds[i] for i in ids]);self.uv.append([uv[i] for i in ids]);self.tex.append(tex)
    def inlet(self,face,loop):
        self.cuts.setdefault(face,[]).append([self.vertex(p) for p in loop])
    def flip(self,i):
        self.faces[i].reverse();self.uv[i].reverse()
    def orient(self):
        edges=defaultdict(list)
        for i,f in enumerate(self.faces):
            for a,b in zip(f,f[1:]+f[:1]):
                edges[tuple(sorted((a,b)))].append((i,a>b))
        self.open=sum(len(v)==1 for v in edges.values())
        if any(len(v)>2 for v in edges.values()): print(self.name,'nonmanifold',[(self.v[a],self.v[b]) for (a,b),v in edges.items() if len(v)>2][:5])
        nbs=defaultdict(list)
        for v in edges.values():
            if len(v)==2:
                (i,d),(j,k)=v
                nbs[i].append((j,d==k));nbs[j].append((i,d==k))
        seen={}; count=0; v=np.array(self.v)
        for i in range(len(self.faces)):
            if i in seen:continue
            count+=1;group=[i];seen[i]=False
            for j in group:
                for k,s in nbs[j]:
                    if k not in seen: seen[k]=s^seen[j];group.append(k)
            for j in group:
                if seen[j]:self.flip(j)
            tri=[(f[0],f[k],f[k+1]) for j in group for f in [self.faces[j]] for k in range(1,len(f)-1)]
            t=v[tri];t-=np.mean(t,axis=(0,1))
            vol=np.sum(t[:,0]*np.cross(t[:,1],t[:,2]))
            if vol<0:
                for j in group:self.flip(j)
        self.shells=count
        self.tris=sum(len(f)-2 for f in self.faces)
def quad(a,b,c,d,tex,u=0,v=1,U=1,V=0):
    M.face([a,b,c,d],tex,[(u,v),(U,v),(U,V),(u,V)])
def cap(row,tex,axes=(0,1),rect=(0,1,1,0),ext=None):
    a=np.array(row)[:,axes]
    lo,hi=(a.min(0),a.max(0)) if ext is None else map(np.array,ext)
    u,v,U,V=rect
    uv=(a-lo)/np.maximum(hi-lo,1e-8)*[U-u,V-v]+[u,v]
    M.face(row,tex,uv)
def band(a,b,tex,v=1,V=0,repeat=1,u=0,U=1,close=True):
    n=len(a)
    assert n==len(b)
    for i in range(n if close else n-1):
        j=(i+1)%n
        k=(i*repeat)%n/n
        quad(a[i],a[j],b[j],b[i],tex,u+(U-u)*k,v,u+(U-u)*(k+repeat/n),V)
def rot(n,r,z,cy=0,cx=0,offset=-pi/2,ry=None):
    return [(cx+r*cos(offset+TAU*i/n),cy+(r if ry is None else ry)*sin(offset+TAU*i/n),z) for i in range(n)]
def lathe(n,profile,colors,top,base,repeat=2,offset=-pi/2):
    rings=[rot(n,r,z,offset=offset) for r,z in profile]
    stack(rings,colors,repeat)
    if base:cap(rings[0],base)
    if top:cap(rings[-1],top)
    return rings
def stack(rings,colors,repeat):
    for i,(a,b) in enumerate(zip(rings,rings[1:])):
        t=colors[i]
        if type(t)==str:t=(t,1,0)
        band(a,b,*t,repeat) if len(t)==3 else band(a,b,*t)
def rect(w,d,z,r,cy=0,cx=0,m=1):
    p=[]
    for k,(x,y) in enumerate([(w-r,-d+r),(w-r,d-r),(-w+r,d-r),(-w+r,-d+r)]):
        for i in range(m+1):
            a=(k-1+i/m)*pi/2
            p.append((cx+x+r*cos(a),cy+y+r*sin(a),z))
    return p
def tube(points,r,n,tex,vector=(0,0,1),end=None,closed=True,twist=0,local=None):
    rows=[]
    for i,p in enumerate(points):
        t=np.subtract(points[min(i+1,len(points)-1)],points[max(i-1,0)])
        t=t/np.linalg.norm(t)
        if local is not None:t=np.array(local[i],float)
        a=np.cross(t,vector);a/=np.linalg.norm(a)
        b=np.cross(t,a)
        R=r[i] if type(r)==list else r
        rows.append([tuple(np.array(p)+R*(cos(j*TAU/n+twist)*a+sin(j*TAU/n+twist)*b)) for j in range(n)])
    for i,(a,b) in enumerate(zip(rows,rows[1:])):
        band(a,b,tex if type(tex)==str else tex[i])
    if closed:
        for row in [rows[0],rows[-1]]:
            axes=np.argsort(np.ptp(row,axis=0))[-2:]
            cap(row,end or (tex if type(tex)==str else tex[0]),tuple(axes))
    return rows
def finish():
    for key,group in parts.items():
        v=np.array([p for m in group for p in m.v])
        size=spec[key][:3]
        scale=np.array(size)/np.ptp(v,axis=0)
        low=v.min(0);cen=(low+v.max(0))/2
        origin=[0,v[:,1].max(),cen[2]] if key=='keys' else [cen[0],cen[1],low[2]]
        for m in group:
            m.v=(np.array(m.v)-origin)*scale
            m.pivot=(np.array(m.pivot)-origin)*scale if m.name in ('hour','minute','receiver','shade') else np.zeros(3)
            if m.cuts and 'pierce' in globals():pierce(m)
            m.orient()
        total=sum(m.tris for m in group)
        print(key,total,'/',spec[key][-1],'shells',sum(m.shells for m in group),'open',sum(m.open for m in group),'scale',scale.round(3),flush=True)
        if total>spec[key][-1]:print('OVER BUDGET')
def chair(sofa=False):
    start('sofa' if sofa else 'chair')
    ex=.425 if sofa else 0
    # Sections run continuously from the front of one roll around the back into its opposite.
    # x inner, x outer, y inner, y outer, height, elbow bulge
    seq=[(.252,.369,-.391,-.391,.591,.047),
         (.248,.377,-.329,-.33,.624,.052),
         (.255,.364,-.102,-.111,.599,.048),
         (.253,.359,.014,.011,.654,.035),
         (.248,.358,.118,.127,.997,.061),
         (.226,.354,.219,.326,1.058,.052),
         (.143,.261,.25,.406,1.065,.009),
         (0,0,.252,.425,1.1,0)]
    def sec(i,sign):
        a,b,c,d,h,g=seq[i]
        if i==7 and sign==0:a=b=0
        else:a+=ex;b+=ex
        if sofa and i>=4:h-=.15
        if sofa and i==7 and sign!=0:h-=.035
        # join the padded wing into the arm without a separate seam of geometry
        def p(t,f,extra=0,out=0):
            xx=(a*(1-t)+b*t)+extra
            yy=c*(1-t)+d*t+out
            if i==4:
                yy-=.054*sin(pi*f)*f+.029*f
            if i==5: yy+=.029*f
            if i>=6:yy+=.012*f
            if i<=1:yy-=.012*f
            return (xx*sign,yy,.268+(h-.268)*f)
        def bottom(t,z):
            dx=.016 if i<6 else 0
            return ((a*(1-t)+b*t-dx)*sign,c*(1-t)+d*t-.015*(i>=6),z)
        if i>=4:
            s=[p(0,0),p(.04,.24,-.007*(i<6),-.022*(i>=5)),p(.01,.56,-g*.19,-.021*(i>=5)),
               p(0,.82,g*.22,.021*(i==4)),p(.12,.952,.019*(i<6)),p(.47,1,g*.39),p(.85,.972,g*.89),
               p(1,.87,g),p(1,.69,g*.97),p(.99,.38,g*.26),p(1,.1),p(.97,-.158 if not sofa else -.19),bottom(1,.111)]
        else:
            s=[p(0,0),p(.03,.35),p(-.05,.66),p(-.037,.828),p(.11,.963),p(.53,1),p(.96,.956,g*.52),p(1,.759,g),
               p(1,.536,g*.87),p(1,.38,.009),p(1,-.03),bottom(1,.15),bottom(1,.111)]
        if sofa:
            s.pop(10)
        return s
    ids=[(i,1) for i in range(7)]+([(7,1),(7,0),(7,-1)] if sofa else [(7,0)])+[(i,-1) for i in range(6,-1,-1)]
    rows=[sec(i,s) for i,s in ids]
    for k,(a,b) in enumerate(zip(rows,rows[1:])):
        i=min(ids[k][0],ids[k+1][0]);left=k>=len(rows)//2
        back=i>=5
        for j in range(len(a)-1):
            if j<=4:
                tx='tuft' if back else 'vel'
                v,V=[1,.79,.47,.18,.04,0][j:j+2]
            else:
                tx='back' if back else ('green' if i<=2 else 'vel')
                v,V=([0,.058,.165,.32,.62,.95,1] if sofa else [0,.058,.165,.32,.62,.81,.95,1])[j-5:j-3]
            if back:
                if sofa:
                    u,U=[0,.117,.357,1][(k-5)%3:(k-5)%3+2]
                    if k>=8:u,U=[0,.643,.883,1][k-8:k-6]
                else:u,U=(k-5)/4,(k-4)/4
            else:
                u,U=[0,.12,.42,.65,.8,1][i:i+2]
                if left:u,U=U,u
            if i==3:
                # Round the bend where the scroll turns up into the wing.
                def fillet(l):
                    if not (3<=l<=6 if sofa else 2<=l<=9):return None
                    first,last=(b,a) if left else (a,b)
                    t=.64
                    x,y,z=np.array(first[l])*(1-t)+np.array(last[l])*t
                    weight=sin((l-1)*pi/9)
                    y-=weight*(.016 if sofa else .021)*min(1,(l-2)/.99)
                    z+=weight*.012
                    x+=(.01 if x>0 else -.01)*weight
                    return x,y,z
                l=fillet(j);r=fillet(j+1)
                t=(.36 if left else .64)
                mid=u+(U-u)*t
                if l is not None and r is not None:
                    quad(a[j],l,r,a[j+1],tx,u,v,mid,V)
                    quad(l,b[j],b[j+1],r,tx,mid,v,U,V)
                elif r is not None:
                    M.face([a[j],b[j],r],tx,[(u,v),(U,v),(mid,V)])
                    M.face([a[j],r,a[j+1]],tx,[(u,v),(mid,V),(u,V)])
                    M.face([b[j],b[j+1],r],tx,[(U,v),(U,V),(mid,V)])
                elif l is not None:
                    M.face([a[j],l,a[j+1]],tx,[(u,v),(mid,v),(u,V)])
                    M.face([l,b[j],b[j+1]],tx,[(mid,v),(U,v),(U,V)])
                    M.face([l,b[j+1],a[j+1]],tx,[(mid,v),(U,V),(u,V)])
                else:quad(a[j],b[j],b[j+1],a[j+1],tx,u,v,U,V)
            else:quad(a[j],b[j],b[j+1],a[j+1],tx,u,v,U,V)
    # plinth and the welted roll ends
    for s,row in zip([1,-1],[rows[0],rows[-1]]):
        pt=(s*(.25+ex),-.391,.111)
        cap(row+[pt],'scroll',(0,2),(0,1,1,0) if s==1 else (1,1,0,0))
    
    bp=[(.25+ex,-.391,.111),(-.25-ex,-.391,.111)]
    quad(*bp,rows[-1][0],rows[0][0],'cush',0,.96,1,.41)
    plinth=len(M.faces)
    cap([a[-1] for a in rows]+bp[::-1],'vel',rect=(.1,.99,.83,.8))
    cap([a[0] for a in rows],'vel',rect=(.1,.99,.8,.8))
    # Broad loose seat pads, softly crowned.
    for x in ([(-.25-ex)*.5,(.25+ex)*.5] if sofa else [0]):
        w=abs(x)-.007 if sofa else .244
        layers=[rect(w-t,.303-t,z,.066-t*.3,cy=-.117,cx=x,m=2) for z,t in [(.27,.028),(.289,.006),(.36,0),(.408,.014),(.433,.061)]]
        layers=[[(a*(1-.083*max(0,(b+.047)/.234)*(abs(a)>.21)),b,c) for a,b,c in layer] for layer in layers]
        for j,(a,b) in enumerate(zip(layers,layers[1:])):
            for i in range(12):
                v,V=[1,.84,.34,.10,0][j:j+2]
                q=(i+2)%3
                u,U=[0,.14,.86,1][q:q+2]
                quad(a[i],a[(i+1)%12],b[(i+1)%12],b[i],'cush',u,v,U,V)
        cap(layers[0],'vel',rect=(0,.84,1,1));cap(layers[-1],'pillow')
    for s in [-1,1]:
        for t in [-1,1]:
            a=[rot(6,r,z,cy=t*y,cx=s*(x+ex),offset=0) for z,r,x,y in [(0,.032,.308,.31),(.086,.048,.283,.288),(.111,.043,.279,.282)]]
            for i,(b,c) in enumerate(zip(a,a[1:])):
                band(b,c,'leg',*[1,.19,0][i:i+2],3)
            cap(a[0],'wood')
            M.inlet(plinth,a[-1])
def table():
    start('table')
    n=16
    profiles=[(.29,0),(.304,.043),(.27,.085),(.119,.148),(.081,.190),(.149,.346),(.359,.361),(.366,.447),(.399,.46),(.4,.485),(.386,.50)]
    # A scalloped four-lobed foot is swept up into a turned pedestal.
    profiles.pop(3)
    profiles.pop(7)
    rings=[[(x*(1-lobe),y*(1-lobe),Z) for j,(x,y,Z) in enumerate(rot(n,r,z))
        for lobe in [(.22 if i<=2 else .073 if i<=4 else 0)*(.5-.5*cos(j*pi/2))]] for i,(r,z) in enumerate(profiles)]
    stack(rings,[('trim',1,.61),('trim',.42,.11),('wood',.66,.17),('leg',.96,.06),('hole',.6,.22),('crest',1,0,4),('trim',.83,.14),('trim',.16,.04)],4)
    cap(rings[0],'wood');cap(rings[-1],'disc')
def lamp():
    start('lamp')
    # Scalloped pressings carry the fluting into the silhouette of the foot.
    foot=[]
    for r,z,depth in [(.159,0,.04),(.177,.031,.055),(.163,.065,.09),(.102,.086,.158)]:
        foot.append([(x*(1-depth*(i%2)),y*(1-depth*(i%2)),h) for i,(x,y,h) in enumerate(rot(12,r,z))])
    stack(foot,[('ring',1,.73),('ring',.52,.12),('gold',.7,.12)],6)
    cap(foot[0],'iron')
    stem=lathe(8,[(.076,.119),(.044,.179),(.06,.222),(.028,.297),(.021,1.019),(.045,1.056),(.025,1.096),(.024,1.214)],
          [('gold',.88,.26),'gold',('gold',.68,.16),('gold',.69,.24),'ring','gold',('gold',.51,.82)],None,None)
    annulus(foot[-1],stem[0],(0,0),(0,1),'gold',(-.105,-.105),(.105,.105),(.04,.77,.96,.15))
    start('lamp','shade',(0,0,1.214))
    n=18
    rings=[]
    for i,(r,z,h) in enumerate([(.224,1.174,.037),(.23,1.242,.046),(.208,1.337,.021),(.125,1.506,.004),(.112,1.60,0)]):
        rings.append([(x,y,Z+h*(1-cos(TAU*j/3))/1.5) for j,(x,y,Z) in enumerate(rot(n,r,z))])
    for i,(a,b) in enumerate(zip(rings,rings[1:])):
        band(a,b,'rose',*[1,.77,.51,.12,0][i:i+2],6)
    cap(rings[-1],'gold',rect=(.1,.71,.95,.41))
    annulus(rings[0],rot(8,.024,1.214),(0,0),(0,1),'rose',(-.226,-.226),(.226,.226),(.03,.32,.97,.18))
def bell():
    start('bell')
    lathe(9,[(.048,0),(.05,.010),(.047,.019),(.038,.042),(.022,.054),(.008,.056),(.009,.068),(.013,.075)],
          ['trim',('bell',1,.89),('bell',.89,.44),('bell',.44,.18),('bell',.18,.02),'gold','ring'],'gold','wood',3)
def plant():
    start('plant')
    lathe(10,[(.151,0),(.17,.051),(.217,.377),(.234,.391),(.232,.443),(.197,.449),(.187,.406)],
          [('pot',1,.78),('pot',.78,.13),('pot',.13,.10),('pot',.1,.03),('pot',.04,0),('pot',.99,.86)],'hole','hole',2,offset=0)
    soil=len(M.faces)-1
    # Closed lanceolate leaves. Each folded rib curves away from the pot on its own arc.
    for i,(ang,R,z,d,w) in enumerate([(8,.495,1.06,.344,.141),(83,.528,1.096,.24,.128),(149,.522,1.05,.318,.144),
        (211,.555,1.01,.262,.127),(282,.477,1.06,.351,.136),(43,.446,1.355,.19,.142),
        (131,.425,1.474,.203,.125),(226,.45,1.306,.232,.127),(319,.459,1.287,.156,.135),
        (320,.29,1.6,.10,.113)]):
        theta=ang*pi/180
        sections=[]
        for j,(t,fac,fz,wt) in enumerate([(0,0,0,.11),(.24,.12,.53,.21),(.42,.275,.86,.79),(.6,.54,1,1),(.76,.775,.865,.95),(.9,.938,.49,.60),(1,1,0,.082)]):
            foot=.075 if i<5 else (.046 if i<9 else .016)
            rr=foot+(R-foot)*fac
            a=theta+.18*sin(ang)*t
            zz=.406+(z-.406)*fz if j<3 else z-d*(1-fz)
            b=np.array([cos(a)*rr,sin(a)*rr,zz])
            g=np.array([-sin(a),cos(a),.23*sin(ang)*sin(pi*t)])
            slope=[1.46,1.36,1.12,.28,-.45,-.81,-1.13][j]
            if i>=9 and j>=3:slope=[.4,-.42,-.98,-1.21][j-3]
            n=np.array([-cos(a)*sin(slope),-sin(a)*sin(slope),cos(slope)])
            if j==0:n=np.array([-cos(a),-sin(a),0]);g[2]=0
            W=wt*w
            sections.append([b+W*g,b+n*(.009+.215*W),b-W*g,b-n*.008])
        for j,(p,q) in enumerate(zip(sections,sections[1:])):
            v,V=[1,.93,.75,.54,.31,.136,0][j:j+2]
            for k in range(4):
                l=(k+1)%4
                quad(p[k],p[l],q[l],q[k],'leaf',abs(k-2)/2,v,abs(k-1)/2,V)
        M.inlet(soil,sections[0]);cap(sections[-1],'leaf',(0,2),(.39,.09,.6,.02))
def props():
    table();lamp();bell();plant();book();trunk();radio();phone();desk();keys();clock();fire()
def book():
    start('book')
    # Folded case and deckled page block, joined at the shoulders.
    data=[(0,.039,.0),(.024,.054,.006),(.078,.06,.01),(.159,.055,.007),(.235,.04,.004)]
    rows=[]
    for x,z,b in [(-x,z,b) for x,z,b in data[:0:-1]]+data:
        v=.18-.006*(abs(x)>.22)
        rows.append([(x,-v,b),(x,-v,b+.012),(x,-v+.012,b+.012),(x,-v+.012,z-.006),(x,-v+.018,z),
                    (x,v-.018,z),(x,v-.012,z-.006),(x,v-.012,b+.012),(x,v,b+.012),(x,v,b)])
    for a,b in zip(rows,rows[1:]):
        u,U=abs(a[0][0])/.235,abs(b[0][0])/.235
        for j,(tx,v,V) in enumerate([('hide',1,.05),('hide',.42,.14),('paper',1,.21),('paper',.21,.03),('page',1,0),('paper',.03,.21),('paper',.21,1),('hide',.14,.42),('hide',.05,1),('hide',1,0)]):
            k=(j+1)%10
            quad(a[j],b[j],b[k],a[k],tx,u,v,U,V)
    for s,row in [(-1,rows[0]),(1,rows[-1])]:
        cap(row[2:8],'paper',(1,2))
        outer=[(.25*s,y*.98,z) for x,y,z in [row[i] for i in [0,1,8,9]]]
        quad(row[0],row[1],outer[1],outer[0],'hide')
        quad(row[8],row[9],outer[3],outer[2],'hide')
        quad(row[9],row[0],outer[0],outer[3],'hide')
        cap([row[1],row[2],row[7],row[8],outer[2],outer[1]],'hide')
        cap(outer,'hide',(1,2))
def trunk():
    start('trunk')
    arr=[(0,.419,.216),(.024,.443,.244),(.068,.45,.25),(.293,.442,.246),(.309,.45,.25),(.373,.447,.248),(.419,.43,.236),(.443,.392,.205)]
    rows=[rect(w,d,z,.041 if z<.4 else .036,m=2) for z,w,d in arr]
    for k,(a,b) in enumerate(zip(rows,rows[1:])):
        v,V=[1,.96,.868,.353,.303,.147,.052,0][k:k+2]
        for i in range(12):
            j=(i+1)%12
            u,U=[0,.049,.951,1][(i+2)%3:(i+2)%3+2]
            tx='case' if i in [0,4,5,6,10,11] else 'side'
            if i in [4,5,6]:
                tx='lid'
            quad(a[i],a[j],b[j],b[i],tx,u,v,U,V)
    cap(rows[-1],'lid');cap(rows[0],'hide')
    handle=tube([(-.15,0,.443),(-.148,0,.464),(-.12,0,.482),(-.076,0,.484),(.076,0,.484),(.12,0,.482),(.148,0,.464),(.15,0,.443)],
        [.022,.022,.016,.017,.017,.016,.022,.022],8,['ring','gold','hide','hide','hide','gold','ring'],(0,1,0),closed=False,
        local=[(0,0,1),(.54,0,.842),(.975,0,.222),(1,0,0),(1,0,0),(.975,0,-.222),(.54,0,-.842),(0,0,-1)])
    M.inlet(84,handle[0]);M.inlet(84,handle[-1])
def annulus(a,b,center,axes,tex,lo,hi,rect=(0,1,1,0)):
    def angles(row):
        return sorted([(atan2(p[axes[1]]-center[1],p[axes[0]]-center[0]),p) for p in row])
    a,b=angles(a),angles(b)
    a.append((a[0][0]+TAU,a[0][1]));b.append((b[0][0]+TAU,b[0][1]))
    i=j=0
    while i<len(a)-1 or j<len(b)-1:
        if j==len(b)-1 or (i<len(a)-1 and a[i+1][0]<b[j+1][0]):
            points=[a[i][1],a[i+1][1],b[j][1]]
            i+=1
        else:
            points=[a[i][1],b[j+1][1],b[j][1]]
            j+=1
        cap(points,tex,axes,rect,(lo,hi))
def radio():
    start('radio')
    # rolled waterfall cabinet, inset dial is part of the face
    shape=[(-.2,0),(.2,0),(.222,.006),(.23,.019),(.23,.037),(.222,.05),(.222,.204),(.213,.245),(.19,.283),(.156,.31),(.111,.32),
           (-.111,.32),(-.156,.31),(-.19,.283),(-.213,.245),(-.222,.204),(-.222,.05),(-.23,.037),(-.23,.019),(-.222,.006)]
    rows=[[(x*s,y,.16+(z-.16)*s) for x,z in shape] for y,s in [(.119,.916),(.104,.99),(-.078,1),(-.094,.966),(-.098,.90)]]
    cap(rows[0],'vents',(0,2))
    for i,(a,b) in enumerate(zip(rows,rows[1:])):
        for j in range(len(a)):
            k=(j+1)%len(a)
            u,U=(j%5)/5,(j%5+1)/5
            if i==1:
                quad(a[j],a[k],b[k],b[j],'trim' if (j in [1,2,3,4,16,17,18]) else 'wood',u,.86,U,.12)
            else:
                v,V=[.93,.74,.46,.26,.06][i:i+2]
                quad(a[j],a[k],b[k],b[j],'trim',u,v,U,V)
    a=rows[-1]
    cx=.23*.9*.53;cz=.16-.32*.9*.17
    phi=[TAU*i/12 for i in range(12)]
    # The edge of the sound box has more turns than the knob. Bridge with a planar face triangulation.
    def dial(r,y):return [(cx+r*cos(p),y,cz+r*sin(p)) for p in phi]
    b=dial(.046,-.098)
    cap(a,'radio',(0,2))
    M.inlet(len(M.faces)-1,b)
    c=dial(.04,-.111);e=dial(.035,-.121)
    band(b,c,'ring',.71,.36,4);band(c,e,'gold',.61,.18,4)
    cap(e,'radio',(0,2),(.675,.804,.855,.536))
def phone():
    start('phone')
    rings=[rect(x,y,z,r,c,m=2) for x,y,z,r,c in [(.085,.1,0,.024,0),(.096,.11,.023,.03,0),(.087,.1,.031,.032,.005)]]
    stack(rings,[('ebony',.95,.65),('black',.36,.08)],4)
    cap(rings[0],'iron')
    def shell(x,y,r,c,z1,z2):
        return [(a,b,z1+(z2-z1)*(.5+(b-c)*.5/y)) for a,b,z in rect(x,y,0,r,c,m=2)]
    r=shell(.067,.086,.024,.007,.033,.096)
    r=[(x,y,min(.096,.037+max(0,y+.079)*.51)) for x,y,z in r]
    band(rings[-1],r,'ebony',.94,.07,4)
    d=shell(.06,.055,.026,-.017,.039,.096)
    for j in range(12):
        k=(j+1)%12
        quad(r[j],r[k],d[k],d[j],'black',j%3/3,.65,(j%3+1)/3,.06)
    # raised Bakelite edge follows the slope
    front=[(x,y-.004,z+.006) for x,y,z in shell(.057,.052,.031,-.017,.039,.096)]
    band(d,front,'black',.62,.12,3);cap(front,'dial',rect=(0,1,1,0))
    # Saddle and both curved ears grow from the top
    rear=37+5
    for s in [-1,1]:
        rows=[]
        for dx in [.009,.008]:
            row=[]
            for side in [-1,1]:
                for i in (range(4) if side==1 else range(3,-1,-1)):
                    y=.065+[-.022,-.011,.011,.022][i]
                    z=.096 if dx==.009 else [.14,.127,.127,.14][i]
                    q=.033+(side*dx)
                    if dx==.009:q*=.696+(y-.038)*.95
                    row.append((s*q,y,z))
            rows.append(row)
        M.inlet(rear,rows[0])
        band(rows[0],rows[1],'black',.93,.09,2)
        a=rows[-1]
        for j in range(3):quad(a[j],a[j+1],a[6-j],a[7-j],'ebony')
    start('phone','receiver',(0,.064,.142))
    path=[(-.081,.064,.098),(-.081,.064,.107),(-.081,.064,.12),(-.078,.064,.134),(-.066,.064,.142),(-.048,.064,.143),
          (0,.064,.144),(.048,.064,.143),(.066,.064,.142),(.078,.064,.134),(.081,.064,.12),(.081,.064,.107),(.081,.064,.098)]
    rad=[.029,.032,.028,.021,.016,.014,.016,.014,.016,.021,.028,.032,.029]
    # quarter-turned section basis keeps the highlight running along the handle
    local=[(sin(t),0,cos(t)) for t in [0,0,.16,.75,1.32,pi/2,pi/2,pi/2,pi-1.32,pi-.75,pi-.16,pi,pi]]
    rows=tube(path,rad,8,'black',(0.,1.,0.),'iron',local=local)
    for j in range(12):
        for i in range(8):
            k=len(M.faces)-98+j*8+i
            if j in [0,11]:M.tex[k]='ebony'
            else:
                M.tex[k]='handset'
                u,U=abs(j-6)/6,abs(j-5)/6
                v,V=abs((i+2)%8-4)/4,abs((i+3)%8-4)/4
                M.uv[k]=[(u,v),(u,V),(U,V),(U,v)]
    wire=tube([(-.1,.064,.098),(-.104,.064,.083),(-.125,.057,.06),(-.131,.044,.033),(-.129,.025,.011),(-.122,-.015,.007),(-.111,-.032,.011),(-.09267,-.033,.016)],
         .00695,5,'black',(0.,1.,0.),closed=False,local=[(0,0,-1),(-.5,0,-.866),(-.65,0,-.76),(-.14,-.44,-.887),(.186,-.914,-.361),(.375,-.895,.244),(.79,-.54,.29),(.90212,0,.43145)])
    M.inlet(96,wire[0]);cap(wire[-1],'ebony',(1,2))
def desk():
    start('desk')
    xs=[-.945,-.887,-.706,-.526,-.457,-.229,0,.229,.457,.526,.706,.887,.945]
    def loop(z,w,y,back,curve=0):
        f=lambda t:y+.165*t*t
        g=lambda t:back+curve*t*t
        points=[(t*w,f(t),z) for t in xs]
        points.extend([(w,f(1)+.062,z),(w,g(1)-.051,z)])
        points.extend([(w*t,g(t),z) for t in [.945,.5,0,-.5,-.945]])
        return points+[(-w,g(1)-.051,z),(-w,f(1)+.062,z)]
    rows=[loop(*p) for p in [(0,1.431,-.24,.354),(.055,1.463,-.263,.372),(.141,1.463,-.263,.372),(.173,1.418,-.225,.342),
          (.708,1.417,-.222,.342),(.731,1.417,-.222,.399),(.777,1.417,-.222,.4),(.796,1.417,-.222,.384),
          (.796,1.417,-.222,.046,.09),(.999,1.417,-.222,.046,.09),(1.019,1.464,-.256,.064,.09),
          (1.057,1.495,-.282,.084,.09),(1.104,1.5,-.285,.088,.09),(1.12,1.482,-.264,.071,.09)]]
    # The writing ledge steps in only behind the counter. Keep the front stiles uninterrupted.
    for j,(a,b) in enumerate(zip(rows,rows[1:])):
        for i in range(22):
            k=(i+1)%22
            if i in [0,3,8,11]:tx='flute';u=0;U=1
            elif i<12:
                tx='panel'
                if i in [1,2,9,10]:u=(i-1)%2/2;U=u+.5
                else:u=(i-4)/4;U=u+.25
            elif i in [13,20]:tx='panel';u=0;U=1
            elif i in [15,16,17,18]:tx='wood';u=(i-15)%2/2;U=u+.5
            else:tx='leg';u=0;U=1
            if j<3 or j>=9:
                v,V=([1,.81,.41,.06][j:j+2] if j<3 else [1,.7,.38,.14,.02][j-9:j-7 if j<12 else None])
                tx='trim'
            elif j==7:
                if i in [13,20]:continue
                tx='wood';v,V=.85,.22
            elif 14<=i<=19:
                v,V=[.91,.32,.8,.14,.0,1,.23][j-3:j-1]
                if j in [4,5,6]:tx='trim'
            elif i in (13,20):
                tx='wood'
                if j==6:
                    p=[a[i],a[k],b[k],rows[8][k],b[i]] if i==13 else [a[i],a[k],b[k],rows[8][i],b[i]]
                    cap(p,tx,(1,2),rect=(0,.5,1,.35));continue
                v,V=[1,.45,.44,.39,.37,.32,0][j-3:j-1]
            else:
                v,V=[1,.357,.33,.28,.245,.245,0][j-3:j-1]
            quad(a[i],a[k],b[k],b[i],tx,u,v,U,V)
    cap(rows[0],'wood')
    cap(rows[-1],'counter')
    # A returned foot rail. Attach its collars into the flat of the two outer stiles.
    points=[];dirs=[]
    for s in [-1,1]:
        P=rows[1]
        a,b=P[(0 if s<0 else 11)],P[(1 if s<0 else 12)]
        t=np.subtract(b,a);t/=np.linalg.norm(t)
        n=np.array([t[1],-t[0],0]);c=(np.array(a)+np.array(b))*.5
        c[2]=.098
        if s<0:
            points.extend([c,c+.029*n,c+.091*n,c+.118*n+.022*t])
            dirs.extend([n,n,n,(n+t)/sqrt(2)])
            for x in np.linspace(-1.23,1.23,9):
                points.append((x,-.384+.165*(x/1.46)**2,.098))
                t2=np.array([1,x*.155,0]);dirs.append(t2/np.linalg.norm(t2))
        else:
            points.extend([c+.118*n-.022*t,c+.091*n,c+.029*n,c])
            dirs.extend([(t-n)/sqrt(2),-n,-n,-n])
    handle=tube(points,[.036,.03]+[.024]*13+[.03,.036],8,['ring','gold']+['gold']*12+['gold','ring'],closed=False,local=dirs)
    M.inlet(22,handle[0]);M.inlet(33,handle[-1])
def keys():
    start('keys')
    xs=[-.593,-.2965,0,.2965,.593]
    front=-.116
    # Eight open trays carved back into one board
    for z in [.069,.388]:
        for left,right in zip(xs,xs[1:]):
            def corners(inset,low,hi,y):
                return [(left+inset,y,z+low),(right-inset,y,z+low),(right-inset,y,z+hi),(left+inset,y,z+hi)]
            a=corners(0,0,.319,front);b=corners(.022,.106,.297,front);c=corners(.03,.114,.289,-.101);e=corners(.03,.114,.289,-.022)
            for i in range(4):
                k=(i+1)%4
                quad(a[i],a[k],b[k],b[i],'slot' if not i else 'leg' if i%2 else 'trim',0,1,1,0)
            band(b,c,'trim',.88,.34,4)
            band(c,e,'hole',.37,.95,4)
            cap(e,'hole',(0,2))
            x=(left+right)/2
            hook=tube([(x,-.116,z+.038),(x,-.139,z+.03),(x,-.15,z+.038),(x,-.15,z+.063)],.010,4,'gold',(1.,0.,0.),'gold',closed=False,twist=pi/4,local=[(0,-1,0),(0,-1,0),(0,-.3,.954),(0,0,1)])
            M.inlet(len(M.faces)-25,hook[0])
            # solid, visible tip
            ids=M.faces[-4:]
            cap([M.v[i[3]] for i in ids],'gold')
    # mitred stiles into the arched fascia
    a=[(x,front,.069) for x in xs]+[(.593,front,.388)]+[(x,front,.707) for x in xs[::-1]]+[(-.593,front,.388)]
    def outline(w,y,base,z,arch):
        return [(x/.593*w,y,base) for x in xs]+[(w,y,.388)]+[(x/.593*w,y,z+arch*(1-(x/.593)**2)) for x in xs[::-1]]+[(-w,y,.388)]
    b=outline(.637,-.139,.022,.771,.101)
    c=outline(.65,-.117,0,.797,.103)
    e=outline(.649,-.024,0,.797,.103)
    f=outline(.619,0,.024,.776,.101)
    for i in range(12):
        j=(i+1)%12
        if i in [4,5,10,11]:quad(a[i],a[j],b[j],b[i],'flute',0,1,.5,0)
        elif i<4:quad(a[i],a[j],b[j],b[i],'trim',i/4,.1,(i+1)/4,.73)
        else:quad(a[i],a[j],b[j],b[i],'crest',(i-6)/4,1,(i-5)/4,0)
    stack([b,c,e,f],[('trim',.28,.05),('wood',.55,.91),'trim'],4)
    cap(f,'wood',(0,2))
def clock():
    start('clock')
    # Breakfront plinth to recessed pendulum well to the arched bonnet
    def shell(w,d,z,fw,y,arch=0):
        p=[(-w+.038,-d,z),(-fw,-d,z),(-fw+.017,y,z),(fw-.017,y,z),(fw,-d,z),(w-.038,-d,z),(w,-d+.036,z),(w,d-.028,z),
           (w-.028,d,z),(-w+.028,d,z),(-w,d-.028,z),(-w,-d+.036,z)]
        return p
    prof=[(.272,.168,0,.168,-.168),(.28,.171,.043,.168,-.171),(.28,.171,.103,.168,-.171),(.253,.154,.132,.162,-.154),
        (.249,.15,.455,.162,-.15),(.266,.16,.478,.168,-.16),(.266,.16,.529,.168,-.16),
        (.225,.128,.56,.146,-.128),(.218,.124,.59,.146,-.062),(.218,.124,1.382,.146,-.062),(.227,.13,1.438,.146,-.13),(.257,.151,1.468,.168,-.151),
        (.258,.156,1.54,.168,-.156),(.249,.137,1.566,.168,-.137),(.249,.137,2.006,.168,-.137),(.28,.161,2.024,.168,-.161),(.28,.161,2.071,.168,-.161),(.261,.143,2.094,.168,-.143)]
    rows=[shell(*p) for p in prof]
    def arch(row,ht):
        b=[]
        for j,p in enumerate(row):
            x,y,z=p
            b.append((x,y,z+ht*max(0,1-(x/.21)**2)))
            if j in [2,8]:
                for t in ([-.081,0,.081] if j==2 else [.15,.081,0,-.081,-.15]):
                    b.append((t,y,z+ht*max(0,1-(t/.21)**2)))
        return b
    crown=[arch(r,h) for r,h in zip(rows[14:],[.11,.105,.105,.106])]
    for i,(a,b) in enumerate(zip(rows,rows[1:])):
        if i>=14:break
        for j in range(12):
            k=(j+1)%12
            if i==13:
                if j in range(5):continue
                if j==8:
                    cap([a[8],a[9]]+crown[0][11:18][::-1],'wood',(0,2));continue
            if i in [3,8,13]:
                t='wood'
                if j==2:t='panel' if i==3 else 'pend'
                elif j in [0,4]:t='flute'
                elif j in [1,3]:t='leg'
                quad(a[j],a[k],b[k],b[j],t)
            else:
                v,V={0:(.95,.68),1:(.58,.15),2:(.14,.03),4:(1,.68),5:(.68,.22),6:(.21,.05),7:(.96,.56),9:(.7,.48),10:(.86,.63),11:(.62,.23),12:(.23,.04)}[i]
                quad(a[j],a[k],b[k],b[j],'trim',0,v,1,V)
    pts=rows[13][:6]+crown[0][:9][::-1]
    cap(pts,'clock',(0,2),ext=((- .211,1.566),(.211,2.116)))
    stack(crown,[('trim',1,.74),('trim',.74,.23),('trim',.23,0)],4)
    top=crown[-1]
    for p,q in [(2,16),(6,12)]:
        if p==2:fan=[top[i] for i in [1,2,16,17,18,19,0]]
        else:fan=[top[i] for i in [7,6,12,11,10,9,8]]
        for j in range(1,len(fan)-1):
            tri=[fan[0],fan[j],fan[j+1]]
            cap(tri,'wood',axes=(0,1),rect=(.18,.9,.54,.21))

    for i in range(2,6):
        quad(top[i],top[i+1],top[17-i],top[18-i],'wood',(i-2)/4,1,(i-1)/4,0)
    cap(rows[0],'wood')
    cz=1.566+.550*.46
    for name,y,h,w in [('minute',-.173,.145,.0075),('hour',-.145,.101,.010)]:
        start('clock',name,(0,y,cz))
        p=[(-.009,-.018),(-.018,-.007),(-.017,.01),(-w,.024),(-w,.057),(-w*1.38,h*.78),(-.0062,h),(.0062,h),(w*1.38,h*.78),
            (w,.057),(w,.024),(.017,.01),(.018,-.007),(.009,-.018)]
        a=[(x,y-.007,cz+z) for x,z in p];b=[(x,y+.007,cz+z) for x,z in p]
        cap(a,'iron',(0,2),(.26,.91,.81,.38));cap(b,'iron',(0,2))
        if name=='minute':
            post=tube([(0,y+.007,cz),(0,-.152,cz)],.011,8,'iron',(1.,0.,0.),closed=False)
            M.inlet(1,post[0])
        band(a,b,'iron',.41,.79,2)
def fire():
    start('fire')
    # Hard stone sill, hand-cut voussoirs and firebrick throat on the same shell
    def body(w,d,z,cy=.037,bevel=.065):return rect(w,d,z,bevel,cy)
    ledge=[body(*r) for r in [(.92,.25,0,0),(.948,.275,.035,0),(.948,.275,.124,0),(.924,.251,.15,0)]]
    for i,(a,b) in enumerate(zip(ledge,ledge[1:])):
        for j in range(8):
            k=(j+1)%8
            u,U=(0,1) if j in [7,3,1,5] else (.03,.12)
            v,V=[.753,.72,.546,.509][i:i+2]
            quad(a[j],a[k],b[k],b[j],'rock',u,v,U,V)
    cap(ledge[0],'rock')
    def wall(z,w,y):return body(w,(.24-y)*.5,z,(.24+y)*.5,.061)
    lower=wall(.15,.866,-.138);upper=wall(1.127,.819,-.13)
    for j in range(7):
        u,U=(.18,.39) if j in [0,2,4,6] else (0,1)
        quad(lower[j],lower[j+1],upper[j+1],upper[j],'rock',u,1,U,0)
    # Recessed semi-elliptic arch with slightly widened central wedge
    def stones(r,h,y,z0=.15):
        a=[(r,y,z) for z in [z0,.36,.559]]
        for k in range(1,10):
            t=k*pi/9
            a.append((r*cos(t),y,.559+h*sin(t)))
        return a+[(-r,y,.36),(-r,y,z0)]
    rings=[stones(.65,.543,-.138),stones(.639,.532,-.161),stones(.616,.514,-.192),
           stones(.48,.368,-.192),stones(.45,.34,-.165),stones(.45,.34,-.129),stones(.45,.34,.196)]
    # front plane annulus
    a=rings[0]
    for j in range(2):
        s=[1,-1][j]
        bottom=lower[0 if s>0 else 7];top=upper[0 if s>0 else 7]
        r=a if s>0 else a[::-1]
        cap([bottom,top]+r[:5][::-1],'rock',(0,2),rect=(0,1,.75,0))
    cap([upper[0],upper[7]]+a[4:10][::-1],'rock',(0,2),rect=(0,.5,1,0))
    for i,(a,b) in enumerate(zip(rings,rings[1:])):
        for j in range(len(a)-1):
            if i==2:quad(a[j],a[j+1],b[j+1],b[j],'stone')
            elif i==5:quad(a[j],a[j+1],b[j+1],b[j],'brick',0,.94,1,.67)
            else:
                v,V=[(.8,.59),(.49,.08),(1,0),(.09,.19),(.22,.89)][i]
                quad(a[j],a[j+1],b[j+1],b[j],'stone',.08,v,.91,V)
    cap(rings[-1],'brick',(0,2))
    # cover sill around the sides and through the mouth, no faces below the jambs
    for j in range(7):quad(ledge[-1][j],ledge[-1][j+1],lower[j+1],lower[j],'rock',0,.44,1,.28)
    pts=[ledge[-1][7],ledge[-1][0],lower[0]]+[r[0] for r in rings]+[r[-1] for r in rings[::-1]]+[lower[7]]
    deck=len(M.faces)
    cap(pts,'rock')
    mantel=[upper,body(.846,.197,1.151,.047),body(.884,.217,1.195,.03),body(.926,.243,1.208,.013),body(.95,.253,1.238,.012),body(.95,.253,1.317,.012),body(.928,.233,1.35,.012)]
    for i,(a,b) in enumerate(zip(mantel,mantel[1:])):
        for j in range(8):
            k=(j+1)%8
            v,V=[1,.84,.67,.53,.34,.18,.018][i:i+2]
            if i==4 and j==7:quad(a[j],a[k],b[k],b[j],'wood',0,.76,1,.15)
            else:quad(a[j],a[k],b[k],b[j],'trim',0,v,1,V)
    cap(mantel[-1],'counter')
    posts=[]
    for s in [-1,1]:
        x=.30*s
        foot=tube([(x,.097,.15),(x,.097,.192),(x,.076,.217),(x,-.067,.217),(x,-.094,.184),(x,-.094,.15)],
           [.021,.021,.019,.019,.021,.022],6,'iron',(1.,0.,0.),closed=False)
        M.inlet(deck,foot[0]);M.inlet(deck,foot[-1])
        posts.append(len(M.faces)+6+(4 if s<0 else 1))
        pillar=tube([(x,-.147,.15),(x,-.147,.236),(x,-.147,.344),(x,-.147,.368),(x,-.147,.391)],
           [.023,.023,.023,.032,.022],6,['iron','iron','gold','ring'],(1.,0.,0.),closed=False)
        M.inlet(deck,pillar[0]);cap(pillar[-1],'gold')
    for z in [.262,.316]:
        l=.3-.023*cos(pi/6)
        rail=tube([(-l,-.147,z),(l,-.147,z)],.010,6,'iron',(0.,0.,1.),closed=False)
        M.inlet(posts[0],rail[0]);M.inlet(posts[1],rail[1])
    for y,z,w,r,rotat in [(-.045,.293,.357,.056,-.003),(.078,.304,.375,.062,-.006),(.016,.398,.319,.054,.008)]:
        tube([(-w,y-rotat,z),(-w+.045,y-rotat,z),(.1,y,z+.009),(w,y+rotat,z)], [r*.94,r,r*.98,r*.89],8,'hole',(0.,0.,1.),'log')
