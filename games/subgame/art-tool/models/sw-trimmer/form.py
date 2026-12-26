"""Single connected loft. Coordinates in millimetres. UVs in atlas pixels, from top left."""
from motion import *
def blend(a,b,t):
    t=sat(t)
    return {a:1-t,b:t}
class Loom:
    def __init__(self):
        self.pts=[];self.w=[];self.tris=[];self.tex=[];self.parts=[]
        self.data=[]
    def pt(self,p,w,meta=(0,0,0)):
        self.pts.append(np.asarray(p)/1000)
        self.w.append([w.get(n,0) for n in names])
        self.data.append(meta)
        return len(self.pts)-1
    def tri(self,a,b,c,uv,kind):
        self.tris.append((a,b,c)); self.tex.append(uv); self.parts.append(kind)
    def row(self,a,b,box,kind,seam=0):
        # Start the unwrap on the least exposed meridian.
        n=len(a)
        x,y,u,h=box
        def p(t,s):return (x+(u-x)*t/n,y+(h-y)*s)
        for t in range(n):
            i=(seam+t)%n;j=(i+1)%n
            l=[a[i],a[j],b[j],b[i]]
            q=[p(t,0),p(t+1,0),p(t+1,1),p(t,1)]
            V=self.pts
            if None in l: continue
            if norm(V[l[0]]-V[l[2]])>norm(V[l[1]]-V[l[3]]):
                l=l[1:]+l[:1];q=q[1:]+q[:1]
            if None not in l:
                self.tri(*l[:3],q[:3],kind)
                self.tri(l[2],l[3],l[0],[q[2],q[3],q[0]],kind)
    def cap(self,r,center,box,kind,seam=0):
        x,y,u,h=box
        for t in range(len(r)):
            i=(t+seam)%len(r);j=(i+1)%len(r)
            def f(t):return x+(u-x)*t/len(r)
            self.tri(r[i],r[j],center,[(f(t),y),(f(t+1),y),(f(t+.5),h)],kind)
def design():
    m=Loom()
    # z front/back, half breadth, y front/back, atlas line. Lower cranium sweeps round under jaw.
    sections=[
    (717,723,95,27,-123,162),(760,762,99,32,-131,150),
    (797,801,91,36,-118,139),(843,845,68,41,-85,127),
    (885,881,58,56,-66,116),(937,927,70,85,-66,102),
    (983,967,92,114,-61,90),(1019,1005,110,139,-49,78),
    (1048,1054,128,151,-33,65),(1072,1100,134,159,-8,53),
    (1083,1143,116,163,22,41),(1085,1165,82,166,49,33),
    (1093,1172,54,172,83,26),(1105,1178,41,191,127,19),
    (1118,1183,36,216,167,12),(1121,1194,37,246,196,5),
    (1100,1207,44,311,200,153),(1103,1216,49,334,201,144),
    (1116,1226,54,345,202,131),(1137,1236,59,351,204,116),
    (1167,1243,65,355,207,96),(1195,1251,70,356,211,80),
    (1210,1259,71,355,217,67),(1228,1269,71,356,224,56),
    (1251,1281,66,349,234,41),(1275,1292,55,336,249,26),
    (1294,1301,36,319,264,14)]
    T=[]
    for i,(zf,zb,w,yf,yb,line) in enumerate(sections):
        r=[]
        for j in range(16):
            if i in (8,9) and j in (4,12):r.append(None);continue
            a=j*pi/8; u=sin(a); d=cos(a); side='R' if u>0 else 'L'
            x=w*u; y=mix(yb,yf,(1+d)*.5); z=mix(zb,zf,(d+1)*.5)
            if i==0:z-=17*abs(d)**5
            if 0<=i<=2:y+=6*max(-d,0)**12-4*sin(a*2)**2
            if 5<=i<=10:
                y+=6*sin(a*2)**2*d+4*max(0,-d)**18
                z-=(10 if i==7 else 4)*u**4
                if i==10:z+=16*u**4
            if 11<=i<=15:
                # long nuchal sinews
                y+=3*max(0,sin(2*a)**2*d)
                z+=u**2*4
            if i>=16:
                # sides of mandible, scooped temples, shallow orbital shelf, no nasal projection
                chin=max(0,d)
                z-=sin(a)**2*[3,9,14,15,11,9,6,6,4,1,0][i-16]
                x*=1+chin**2*[-.34,-.18,-.04,.01,.075,.09,.075,.055,.04,.02,0][i-16]
                y+=sin(2*a)**2*chin*[0,2,6,6,8,10,-3,7,7,3,3][i-16]
                y-=chin**2*[0,0,0,0,0,1,5,0,0,0,0][i-16]
            if i<=5:wt=blend('hips','spine',smooth((z-786)/161))
            elif i<=7:wt=blend('spine','chest',smooth((z-913)/117))
            elif i<=11:wt={'chest':1}
            elif i<=14:wt=blend('chest','neck',[.57,.9,1][i-12])
            else:wt=blend('neck','head',[.32,.86,1][min(2,i-15)])
            if 7<=i<=11:
                q=smooth((abs(x)-31)/81)*[.47,.67,.83,.91,.55][i-7]
                wt={k:v0*(1-q) for k,v0 in wt.items()};wt['shoulder'+side]=q
            r.append(m.pt((x,y,z),wt,(i,0,0)))
        if i:
            if i<=15:m.row(T[-1],r,(308,sections[i-1][-1],507,line),0,8)
            else:m.row(T[-1],r,(5,162 if i==16 else sections[i-1][-1],298,line),1,8)
        T.append(r)
    m.cap(T[-1],m.pt((0,292,1305),{'head':1},(27,0,0)),(5,14,298,5),1,8)
    fork=m.pt((0,-46,684),{'hips':1})
    for k,s in sides.items():
        side=int(s<0)
        ix=lambda j:s*j%16
        # turn under the fork into the two adductors
        prev=[T[0][ix(j)] for j in range(9)]+[fork]
        top=171+side*92
        leg='leg'+k; shin='shin'+k;foot='foot'+k
        t0=238
        for i,(z,x,y,w,f,b,t) in enumerate([
            (686,53,-28,49,63,72,254),(643,61,-9,49,59,63,267),
            (580,68,12,44,51,53,286),(519,69,32,35,40,42,305),
            (473,67,48,31,34,35,320),(444,68,57,34,35,32,330),
            (422,69,63,35,39,31,338),(397,69,59,32,32,30,347),
            (360,66,44,28,28,35,360),(311,65,21,34,31,42,376),
            (261,64,1,33,29,38,392),(200,62,-15,24,23,27,411),
            (129,62,-34,19,19,21,433),(93,62,-42,21,24,23,445),
            (70,62,-45,25,40,31,454),(54,62,-40,32,91,46,466),
            (34,62,-19,38,127,71,481),(16,62,-14,39,126,79,491),
            (0,62,-14,36,118,76,497)]):
            r=[]
            for j in range(10):
                a=(j-.5)*pi/5; u=sin(a);d=cos(a)
                xx=x+w*u; yy=y+d*(f if d>0 else b);zz=z
                if i<3:
                    xx+=max(-u,0)**3*3
                    zz+=((10*max(0,-d)-19*max(-u,0)**2)+8*max(0,u))*(3-i)/3
                if 3<=i<=9:zz-=d*max(0,(i-5))*1.4
                if i>13:
                    # place two vertices across toe, lift instep
                    xx+=max(d,0)*(-4+u*11)
                    yy+=max(d,0)**2*(f*.053)
                    if i<18:zz-=max(d,0)**2*[8,17,9,1][i-14]
                if i<4:wt=blend('hips',leg,[.60,.89,1,1][i])
                elif i<11:wt=blend(leg,shin,smooth((484-z)/126))
                else:wt=blend(shin,foot,smooth((139-z)/86))
                r.append(m.pt((xx*s,yy,zz),wt,(i+1,s*u,d)))
            m.row(prev,r,(top,t0,top+82,t),2+side,9)
            prev=r;t0=t
        m.cap(r,m.pt((s*62,-3,0),{foot:1},(20,0,0)),(top,t0,top+82,507),2+side,9)
        # Connect five lower and five upper shoulder edges to the sleeve
        prev=[T[7][ix(4)],T[7][ix(3)],T[8][ix(3)],T[9][ix(3)],T[10][ix(3)],
              T[10][ix(4)],T[10][ix(5)],T[9][ix(5)],T[8][ix(5)],T[7][ix(5)]]
        opening=np.array([m.pts[n] for n in prev])*1000
        U='arm'+k; F='fore'+k; A=start(U)*1000; E=start(F)*1000;W=start('cut'+k)*1000
        # A counter-curved upper arm. Transition from the acromion to the elbow to the flat bearing.
        t0=5
        for i,(x,y,z,above,below,breadth,t) in enumerate([
            (146,47,1057,50,44,51,20),(168,19,1032,45,39,43,35),
            (193,-7,1006,37,34,35,51),(226,-41,974,32,29,32,71),
            (252,-72,946,28,26,27,88),(270,-84,929,30,27,29,98),
            (276,-73,908,32,29,28,110),(278,-46,883,36,33,21,125),
            (278,-10,846,30,29,15,144),(281,36,802,23,23,23,164),
            (286,65,776,22,22,18,177),(290,84,753,26,26,12,187),
            (290,84,737,21,21,12,197)]):
            r=[]
            D=unit(mix(unit(E-A),unit(W-E),smooth((i-3.5)/3.2)))
            ext=unit(v(s,0,0)-D*D[0]*s) if i>=5 else unit(np.cross(D,Y)*s)
            lateral=s*np.cross(ext,D)
            if i>=9:
                ext=unit(mix(ext,s*X,smooth((i-9)/2)))
                lateral=unit(mix(lateral,Y,smooth((i-9)/2)))
            for j in range(10):
                a=j*pi/5; u=-cos(a);d=sin(a)
                p=v(s*x,y,z)+ext*u*(above if u>0 else below)+lateral*d*breadth
                if i<=1:
                    p=mix(p,mix(opening[j],v(s*193,-7,1006)+ext*u*35+lateral*d*35,(i+1)/3),.82*max(-u,0)**.7)
                if i<4:wt=blend('shoulder'+k,U,smooth((i+.8+.3*u)/3.2))
                else:wt=blend(U,F,smooth((i-3.35)/3.4))
                if i>=9:
                    p=W+hub(k)@v(s*u*[24,24,26,24][i-9],np.clip(d*1.18,-1,1)*[13,15.4,15.4,15.4][i-9],[86,41,0,-16][i-9])
                    wt={F:1}
                r.append(m.pt(p,wt,(i+1,s*u,d)))
            m.row(prev,r,(top,t0,top+82,t),4+side,0)
            prev=r;t0=t
        m.cap(r,m.pt(W-23*hub(k)@Z,{F:1},(14,0,0)),(top,t0,top+82,207),4+side)
        for h,n in [(1,'cut'),(-1,'edge')]:
            blade(m,W,k,s,h,n)
    # Rotate rectangular sleeve and leg charts into the bottom left of the map.
    for t,uv in enumerate(m.tex):
        if m.parts[t] in (2,3,4,5):
            m.tex[t]=[(b,a) for a,b in uv]
    return m
def blade(m,W,k,s,h,n):
    # Round tang, narrow neck, swollen shoulder, long hollow grind.
    shape=np.array([(0,-30),(18,-25),(29,-10),(30,8),(26,28),(42,66),(53,121),
             (50,255),(35,437),(21,534),(10,576),(-3,600),(-2,199),(-2,37),(-20,24),(-31,4),(-24,-17)],float)
    number=(2 if s<0 else 0)+(1 if h<0 else 0)
    height=355+40*number
    M=hub(k)@lean(-s*h*15)
    sheets=[]; uv=[]
    for side in range(2):
        pts=[];coords=[]
        for x,z in shape:
            y=h*(16-15.45*smooth((z-121)/78)+side*15)
            pts.append(m.pt(W+M@v(s*h*x,y,-z),{n+k:1},(x,z,16+15*side)))
            coords.append((9+side*254+.38*(z+30),height+11+.29*x))
        # Simple fan at pivot then ruled strips to the tips
        for tri in [(0,1,16),(16,1,2),(16,2,15),(15,2,3),(15,3,14),(14,3,4),(14,4,13),
                    (13,4,5),(13,5,6),(13,6,12),(12,6,7),(12,7,8),(12,8,11),(11,8,9),(11,9,10)]:
            m.tri(*[pts[j] for j in tri],[coords[j] for j in tri],6+number)
        sheets.append(pts);uv.append(coords)
    # Attach the thickness to the outside face as a narrow continuous turn
    c=np.array(uv[1])
    tang=c-np.roll(c,1,axis=0)
    ng=tang[:,::-1]*[-1,1]/np.linalg.norm(tang,axis=1)[:,None]
    c2=c+1.46*(ng+np.roll(ng,-1,axis=0))
    for j in range(len(shape)):
        l=(j+1)%len(shape)
        a,b=sheets
        m.tri(a[j],b[j],b[l],[c2[j],c[j],c[l]],6+number)
        m.tri(a[j],a[l],b[l],[c2[j],c2[l],c[l]],6+number)
def finish(m):
    P,W,F,UV,A,K=map(np.array,(m.pts,m.w,m.tris,m.tex,m.data,m.parts))
    print('counts',len(P),len(F),'extent',P.min(0),P.max(0),'atlas',UV.min((0,1)),UV.max((0,1)))
    assert len(F)<=2400
    neighbors=[set() for p in P];edges={}
    for i,face in enumerate(F):
        for a,b in zip(face,np.roll(face,-1)):
            neighbors[a].add(b);neighbors[b].add(a)
            edges.setdefault((min(a,b),max(a,b)),[]).append((i,a<b))
    assert all(len(e)==2 for e in edges.values())
    # consistently orient the five shells
    adj=[[] for f in F]
    for (i,a),(j,b) in edges.values():
        adj[i].append((j,a==b));adj[j].append((i,a==b))
    done=set()
    for i in range(len(F)):
        if i in done:continue
        flags={i:False}; queue=[i]
        for j in queue:
            for l,flip in adj[j]:
                if l not in flags: queue.append(l); flags[l]=flags[j]^flip
                else:assert flags[l]==flags[j]^flip
        done.update(queue)
        ids=np.array(queue)
        for j in queue:
            if flags[j]: F[j]=F[j,::-1]; UV[j]=UV[j,::-1]
        a,b,c=P[F[ids]].transpose(1,0,2)
        if (a*np.cross(b,c)).sum()<0:
            F[ids]=F[ids,::-1];UV[ids]=UV[ids,::-1]
    # Relax cape of the shoulders, sockets and the transition into the fork.
    keep=np.max(W[:,[names.index(n) for n in names if n.startswith(('cut','edge'))]],axis=1)
    for it in range(3):
        Q=P.copy();D=W.copy()
        for i,(x,y,z) in enumerate(Q):
            if abs(x)>.195 or keep[i]>.27 or z<.57 or z>1.17 or (y>.156 and z>1.085):continue
            b=list(neighbors[i])
            strength=.34 if 1.002<z<1.15 and abs(x)>.064 or .66<z<.789 else .105
            P[i]=mix(Q[i],Q[b].mean(0),strength)
            if .64<z<.826 or 1<z<1.152:
                W[i]=mix(D[i],D[b].mean(0),.38)
        W[np.arange(len(W))[:,None],W.argsort()[:,:-4]]=0
        W/=W.sum(1)[:,None]
    # Spread the small loops along the back of the skull and tendon surfaces.
    edges=np.array(list(edges))
    for n in range(85):
        a,b=edges.T; dif=P[a]-P[b];length=np.linalg.norm(dif,axis=1)
        small=np.where(length<.01204)[0]
        for e in small:
            i,j=edges[e]
            d=P[i]-P[j]; ds=norm(d)
            if ds<.01204:
                q=d*(.01205/ds-1)*.5
                P[i]+=q;P[j]-=q
    return P,W,F,UV,A,K
def skin(P,W,f):
    return (np.einsum('nj,jik,nk->ni',W,f.matrices(),np.column_stack((P,np.ones(len(P)))),optimize=True))
if __name__=='__main__':
    P,W,F,UV,A,K=finish(design())
    f=stand()
    print(f.error)
    p=skin(P,W,f)
    print(p.min(0),p.max(0))
    for k in range(10):
        a,b,c=UV[K==k].transpose(1,0,2)
        det=np.linalg.det(np.stack((b-a,c-a),axis=1))
        print(k,len(a),int(np.abs(det).sum()*.5),min(det),max(det),min(a[:,1]),max(a[:,1]))
