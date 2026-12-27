"""Cut and drape the lead. Distances are millimetres, X right on the page, Y up, Z anterior."""
from core import *
charts={'chest':(5,5,285,390),'back':(300,5,310,390),'seat':(620,331,143,64),
        'face':(5,405,222,160),'tiles':(237,405,194,52),
        'crown':(237,467,82,98),'nape':(329,467,102,98)}
for i,(s,k) in enumerate(sides):
 charts.update({'bracer'+k:(620,5+i*163,143,153),'yoke'+k:(5+i*218,575,208,110),
 'hand'+k:(5+i*110,695,100,68),'palm'+k:(225+40*i,695,30,30),
 'post'+k:(441+166*i,405,156,233),'shoe'+k:(441+166*i,648,156,115),
 'sole'+k:(225+40*i,735,30,28),
 'ear'+k:(305,695+i*29,19,19),'lobe'+k:(305+i*19,754,9,9),
 'jaw'+k:(365+i*38,695,28,68)})
charts['lining']=(334,695,21,49)
class Cut:
 def __init__(m,n):
    m.name='plate-'+n;m.p=[];m.w=[];m.f=[];m.uv=[];m.tag=[];m.label=[]
 def pt(m,v,b):
    w=weight(b)
    assert abs(sum(w.values())-1)<1e-5 and np.count_nonzero(list(w.values()))<=4,w
    m.w.append([w.get(key,0) for key in bones])
    m.p.append(np.asarray(v,dtype=float))
    return len(m.p)-1
 def face(m,f,uv,key,rev=False,label=None):
    for it in ([(0,1,2)] if len(f)==3 else ([(0,1,2),(0,2,3)] if np.linalg.norm(m.p[f[0]]-m.p[f[2]]) < np.linalg.norm(m.p[f[1]]-m.p[f[3]]) else [(0,1,3),(1,2,3)])):
        if rev:it=it[::-1]
        m.f.append([f[i] for i in it]);m.uv.append([uv[i] for i in it]);m.tag.append(key);m.label.append(label or key)
 def strip(m,a,b,key,y0,y1,rev=False,label=None,skip=()):
    n=len(a)-1
    for j in range(n):
        if j in skip:continue
        m.face([a[j],b[j],b[j+1],a[j+1]],[(j/n,y0),(j/n,y1),((j+1)/n,y1),((j+1)/n,y0)],key,rev,label)
 def final(m):
    m.p=np.array(m.p);m.f=np.array(m.f);m.w=np.array(m.w);m.uv=np.array(m.uv)
    m.tag=np.array(m.tag);m.label=np.array(m.label)
    dims=np.array([charts[t] for t in m.tag])
    m.tex=(m.uv*dims[:,None,2:]+dims[:,None,:2])/768
    return m
def loop(a):return a+[a[0]]
def cap(m,a,key,reverse=False,label=None):
 # Ring order front to right. Viewed from below, the normal points down.
 p=np.array(m.p)[a][:,[0,2]]
 uv=.015+.97*(p-p.min(0))/np.ptp(p,axis=0)
 # Triangulate snaking from one side of the longest diameter.
 i=0;j=len(a)-1
 while j-i>1:
    if (j-i)%2:tri=[i,i+1,j];i+=1
    else:tri=[i,j-1,j];j-=1
    m.face([a[x] for x in tri],uv[tri],key,reverse,label)
def arms():
 m=Cut('arms')
 ref=hero.mesh(2)
 P,W,F=old(2)
 for side,(s,k) in enumerate(sides):
    # Keep the original fists including the wrist transition and finger weights.
    weld={}
    for key,i,j in [('hand',240,432),('palm',432,442)]:
        fs=F[side*442+i:side*442+j];uv=ref['TEXCOORD_0'][fs].astype(float)
        uv=(uv-uv.min((0,1)))/np.ptp(uv,axis=(0,1))
        for face,q in zip(fs,uv):
            f=[]
            for idx in face:
                loc=tuple(P[idx])
                if loc not in weld:weld[loc]=m.pt(loc,dict(zip(bones,W[idx])))
                f.append(weld[loc])
            m.face(f,q,key+k)
    a=pivot['arm'+k];d1=(pivot['fore'+k]-a)/315;d2=(pivot['hand'+k]-pivot['fore'+k])/267
    U=np.array([s*.642788,.766044,0])
    # Distance along the arm, outside and front radii, development on the map
    rows=[(231,41,40,0),(265,41,41,.084),(296,54,54,.15),(317,64,63,.23),(359,73,69,.348),
          (358,57,54,.39),(398,66,63,.5),(468,54,55,.69),(522,53,52,.816),(519,36,35,.86),(540,37,36,.926),(562,0,0,1)]
    for i,(d,r,h,v) in enumerate(rows):
        if i==7:continue
        ring=[]
        for j in range(12):
            t=(j-3)*pi/6
            u,l=sin(t),cos(t)
            if i==11:
                coords=np.array(list(weld))
                ids=coords[(abs(coords[:,0])-168)*.766-(coords[:,1]-1455)*.643<570]
                theta=np.arctan2((ids-a)@U,ids[:,2]+2)
                ring.append(weld[tuple(ids[np.argmax(np.cos(theta-t))])]);continue
            off=-max(0,l)**2*[43,39,20,16,9,9,4,3,4,4,0,0][i]+sin(3*t+.42*s)*[2,3,5,6,7,7,3,4,7,7,1,0][i]
            D=d+off
            p=a+d1*min(D,315)+d2*max(0,D-315)
            wave=(cos(t*4+.7*s+i*.18)*2+sin(t*3-.28*i)*1.4)
            # Leave the shield side of the left elbow clear at full flexion.
            trim=([0,0,0,3,9,9,2,0,1,0,0][i]*smooth((u+.23)/.89)) if k=='L' else 0.
            p+=U*(r+wave-trim)*u+np.array([0,0,(h+wave-trim)*l])
            w=blend('arm'+k,'fore'+k,[0,.025,.51,.51,.51,1,1,1,1,1,.96,1][i])
            ring.append(m.pt(p,w))
        if i:
            lab=('wrap' if i in (1,2,5,10,11) else 'elbow' if i<5 else 'shell')+k
            m.strip(loop(last),loop(ring),'bracer'+k,prev,v,s<0,lab)
        last=ring;prev=v
 return m.final()
def legs():
 m=Cut('legs')
 soles=old(3)[0]
 soles=soles[soles[:,1]<35]
 # Saddle cut shared at the crotch, two continuous legs into the shoes.
 for i,(y,r,f,b,v) in enumerate([(1056,139,90,92,0),(891,148,83,98,1)]):
    a=[]
    for j in range(20):
        t=j*pi/10;x=r*sp(sin(t),.93);z=(f if cos(t)>0 else b)*sp(cos(t),.93)
        k='L' if x>0 else 'R'
        a.append(m.pt([x,y-i*10*cos(t)**4,z],blend('hips','leg'+k,[0,.3][i]*smooth(abs(x)/65))))
    if i:m.strip(loop(last),loop(a),'seat',prev,v)
    last=a;prev=v
 root=a
 bridge=m.pt([0,842,-6],'hips')
 for s,k in sides:
    last=[root[j*s%20] for j in range(11)]+[bridge]
    prev=0
    # trousers, pressed knee, shin, instep and the original sole profile
    rows=[(832,90,2,74,88,93,.071),(735,89,0,71,83,83,.156),(675,89,4,65,78,73,.235),
    (611,89,6,68,72,72,.309),(579,88,8,62,61,64,.356),
    (581,88,7,76,78,75,.39),(534,87,10,76,81,75,.47),(486,87,9,79,84,76,.547),
    (478,87,8,66,68,64,.575),(414,88,-1,71,71,76,.66),
    (332,88,-7,65,66,75,.77),(213,88,-8,55,57,63,.903),
    (158,88,-5,62,60,63,.964),(158,88,-6,46,46,47,1),
    (126,88,-3,46,49,48,.103),(102,88,-1,46,58,55,.2),
    (79,89,4,46,92,62,.35),(64,91,38,51,110,104,.5),
    (53,91,50,54,133,116,.625),(33,91,56,56,146,125,.755),
    (19,91,56,57,150,127,.852),(0,91,56,55,147,125,1)]
    # Parameterize with the inner seam at j=-1
    last=last[-1:]+last[:-1]
    for i,(y,x,z,r,f,b,v) in enumerate(rows):
        if i==2:continue
        a=[]
        for j in range(12):
            t=(j-3)*pi/6;u=sin(t);l=cos(t)
            wave=.64*sin(3*t+.4*s+i*.24)+cos(5*t-1.1*i+s)*.5
            ripple=[4,4,7,7,2,2,3,3,2,4,4,3,3,1,2,1,0,0,0,0,0,0][i]
            X=x+(r+ripple*wave)*u
            Y=y+ripple*(wave+.7*sin(3*t+s))*(2 if i<4 else 1)
            Z=z+((f if l>0 else b)+ripple*wave)*l
            if i==0:Y-=37*max(-u,0)**2
            if i==3:Y+=21
            if i==4:Y+=12*max(0,-l)**2
            if i in (4,5,6,7,8):
                Y+=max(l,0)*[18,18,6,-9,-9][i-4]-max(-l,0)*[21,21,14,10,10][i-4]
            if i in (12,13):Y-=14*l*l+5*l
            if i>=16:
                X=x+r*sp(u,.79)*(1+.12*l)+max(l,0)**2*(4 if i<20 else 7)
                Z=z+(f if l>0 else b)*sp(l,.77)
                Y-=[5,7,7,3,0,0][i-16]*max(l,0)**2
                if i>=19:
                    X=[91,120,141,147,134,116,89,62,44,35,42,61][(j-3)%12]
                    Z=[202,187,141,56,-17,-56,-69,-56,-17,56,141,187][(j-3)%12]
                    if i==20:X+=np.sign(X-90)*2;Z+=4*l
                    if i==21:Y+=max(0,l-.7)*20;Z+=max(l,0)
                if i==18:Z+=10*max(0,l)
            if i<2:w=blend('hips','leg'+k,[.79,1][i])
            elif i<=12:w=blend('leg'+k,'shin'+k,[0,0,0,.30,.74,.94,.965,.998,1,1,1,1,1][i])
            else:w=blend(blend('shin'+k,'foot'+k,smooth((170-y)/85)),'toe'+k,smooth((Z-83)/114))
            point=np.array([s*max(7,X),Y,Z])
            if i>=19:
                # Match every point along the three existing sole boundary loops.
                point=soles[np.argmin(np.linalg.norm(soles-point,axis=1))]
            a.append(m.pt(point,w))
        key=('post' if i<=13 else 'shoe')+k
        label=('cloth' if i<=5 or i in (13,14,15,16) else 'knee' if i<=8 else 'shin' if i<13 else 'foot')+k
        m.strip(loop(last),loop(a),key,0 if i==14 else prev,v,s<0,label)
        prev=v;last=a
    cap(m,last,'sole'+k,s>0)
 return m.final()

# front and back patterns. Each row is a physical break in the cut, not a separate cylinder.
stations=[
# level   width   front    back     developed length
(1506,  73,  72, 76,  0),
(1540, 116, 106,110, .048),
(1530, 151, 131,135, .086),
(1481, 181, 145,148, .131),
(1444, 192, 156,152, .173),
(1447, 188, 138,134, .185),
(1385, 196, 145,139, .233),
(1318, 202, 150,144, .290),
(1255, 203, 154,152, .35),
(1257, 186, 137,134, .363),
(1180, 183, 131,135, .421),
(1086, 178, 127,128, .501),
(1082, 156, 103,113, .512),
(1069, 183, 132,130, .525),
(1051, 188, 134,132, .544),
(1026, 182, 131,128, .565),
(1024, 169, 119,118, .576),
(982,  192, 135,137, .616),
]
def jscale(u):return .73*u+.27*math.asin(max(-1,min(1,u)))*2/pi
def body():
 m=Cut('body');rims={};arc={};fields={}
 for B in (1,-1):
    front=B==1;tag='chest' if front else 'back'
    rows=[]
    for i,(y,w,ff,bb,v) in enumerate(stations):
        a=[]
        for j in range(21):
            if j in (0,20) and (i<=2 or 8<=i<=17) and not front:
                a.append(rims[i,j]);continue
            t=(j-10)*pi/20;u,l=sin(t),cos(t);h=abs(u);s=1 if u>=0 else -1;k='L' if s>0 else 'R'
            power=.86 if i>2 else .98
            X=w*sp(u,power)
            Y=float(y);Z=B*(ff if front else bb)*sp(l,.81)
            a1=.65*sin(5*t+.6+i*.25)+.4*cos(9*t-i*.14+s*.3)
            if 3<=i<=7:
                # Armhole extends from side of raised collar to the underarm gore.
                Z=B*(abs(Z)+[64,105,95,122,83][i-3]*h**6)
                X=mix(X,w*jscale(u),.85)
                Y+=h**5*[25,11,-6,0,-2][i-3]
            if i==1:Y+=11*h**2-14*l**2
            if i==2:Y+=10*h**2-6*l**2
            if i in (1,2):Y+=smooth((h-.52)/.43)*(20 if i==1 else 18)
            if i==3:Y-=l**2*(15 if front else 6)
            if i in (4,5):Y-=l*(25 if front else 10)+9*sin(5*t+.6)
            if i==6:Y-=l*24
            if i in (7,8,9):Y+=l*(7*sin(t*7+B)+12*u-12+8*sin(t*3))
            if i<=11 and i>0:
                Z+=B*l*(6*a1-9*sin(9*t+.2*B)+2*sin(i*.6+t*8))
                X+=u*(4*a1)
                Y+=3*a1
            if 3<=i<=11:
                X*=1-[0,.03,.03,.086,.129,.174,.183,.112,.036][i-3]*(.72+.28*h)
                if front:
                    Z-=[9,21,21,28,31,29,29,22,0][i-3]*l**.51
                    if 5<=i<=9:Z-=9*h**3
                if i in (6,7):Z*=1-.12*h**3
            if 11<=i<=17:Y+=u*7-6*l+4*sin(4*t+.4)
            if i>=17:
                X*=1+.085*smooth((928-Y)/365)
                # broad vertical mallet facets and stepped laps
                dent=(7*a1+5*sin(11*t+B)+3*cos(17*t+.6))
                Z+=B*l*dent
                X+=u*dent*.64
                if not front and X>38:Z=max(Z,-136-max(0,abs(X-124)-28)*.36)
            if i==2 and not front:Z-=15*l**2;Y-=4*l**2
            if i==1 and not front:Z-=8*l**2
            if i==17 and front:
                Z+=l*29
                Y+=9*l
            if i in [1,2] and not front:
                Y+=5*l**2
            if i<=9:
                wt='chest'
                if i==0:wt=blend('chest','neck',.25)
                if i==9:wt=blend('spine','chest',.5)
            elif i<=11:wt=blend('spine','chest',.5)
            elif i<=16:
                wt=blend('hips','spine',[.96,.76,.45,.13,.04][i-12])
                if front and i<16:wt=blend(blend(blend(wt,'chest',.16),'hips',.32),'spine',.075)
                if i==16 and front and j>=14:
                    X+=11*smooth((j-13)/4)
                    Z+=6*l
                    if j>=17:Y-=11
                if i==12 and not front:Y-=5
            elif front:
                wt=blend(blend('hips','skirtF',.38),'leg'+k,.075 if s<0 else .16 if j>=17 else .226)
                if j>=17:Y+=12
                if s>0:
                    wt=blend(wt,'hips',.16)
                    if 13<=j<=16:
                        X+=13
                        wt=blend(wt,'legL',.09)
                    if j>=17:wt=blend(wt,'legL',.079)
            else:wt='skirtB'
            a.append(m.pt([X,Y,Z],wt));fields[a[-1]]=(B,i,j)
            if j in (0,20):rims[i,j]=a[-1]
        if i:
            tag2=('neck' if i<=2 else 'bib' if i<=4 else 'lap' if i in (5,9,12) else 'breast' if i<=8 else 'belly' if i<=11 else 'belt' if i<=16 else 'web')
            m.strip(last,a,tag,prev,v,not front,tag2+str(B))
        rows.append(a);prev=v;last=a
    # Keep the panel indices in pattern.json stable when cutting the lower sheets.
    for i in range(18,26):
        a=[m.pt([0,0,0],'hips') for j in range(21)]
        for j,h in enumerate(a):fields[h]=(B,i,j)
        if front:fields[m.pt([0,0,0],'hips')]=(B,i,10)
        rows.append(a)
    arc[B]=rows
 offsets={266:(0,0,6),267:(0,-6,0),268:(0,0,-6),353:(0,-12,0)}
 for i,(B,r,j) in fields.items():
    if i in offsets:m.p[i]+=offsets[i]
    def pull(name,amount):
        w=np.array(m.w[i])*(1-amount)
        w[bones.index(name)]+=amount
        m.w[i]=w
    if B==1 and r==15 and 13<=j<=16:
        m.p[i][1]+=9*smooth((j-12)/2)
        m.p[i][2]+=5*smooth((j-12)/2)*smooth((19-j)/2)
    if B==1 and 12<=r<=15:pull('hips',.16)
    if i==329:pull('legL',.075)
    if i==335:m.w[i]=m.w[356].copy()
    if B==1 and r==11 and j in (0,1,2,18,19,20):
        m.p[i][0]+=8*np.sign(j-10)*smooth((abs(j-10)-7)/2)
        m.p[i][1]+=4
    if B==-1 and 12<=r<=16:
        t=[.05,.25,.51,.87,1][r-12]
        w=blend(blend('chest','spine',.5),'hips',t)
        m.w[i]=[w.get(n,0) for n in bones]
 from cutlead import grade,mantle
 grade(m,fields,arc)
 mantle(m,fields,arc)
 m.fields=fields;m.arc=arc
 from cutlead import ease
 ease(m)
 return m.final()
def build():
 from headpiece import head
 M=[head(),body(),arms(),legs()]
 from darts import refit
 from laps import gusset
 gusset(M[3])
 for m in M[1:]:refit(m)
 # Local tucks at the waist, flask pocket and sleeve openings (millimetres).
 for i,d in json.loads(Path("pattern.json").read_text()).items():M[1].p[int(i)]+=d
 from laps import dress
 from laps import waist,darts
 waist(M)
 darts(M[1])
 dress(M[1])
 refit(M[1],150)
 M[1].p[782]+=[0,0,3.6]
 M[1].p[801]+=[0,0,3]
 from laps import returns,hem
 hem(M[1])
 from laps import elbow
 elbow(M[2])
 returns(M[1])
 # Small local displacements on the finished coat, retaining the fitted weights.
 for i,d in json.loads(Path("ease.json").read_text()).items():M[1].p[int(i)]+=d
 from seam import square,panel,clearance
 square(M[1])
 panel(M[1])
 clearance(M)
 return M
if __name__=='__main__':
 from collections import Counter
 for m in build():
    e=Counter((i,j) for tri in m.f for i,j in zip(tri,np.roll(tri,1)))
    print(m.name,len(m.p),len(m.f),Counter(e.values()),len([1 for i,j in e if (j,i) not in e]),m.uv.min(),m.uv.max())
    a,b,c=m.p[m.f].transpose(1,0,2)
    print('degenerate',sum(np.linalg.norm(np.cross(a-b,c-b),axis=1)<1))
