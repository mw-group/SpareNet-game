def piping():
    for name in ['pipe-straight','pipe-bend','pipe-valve']:
        Body(name)
        bend=name=='pipe-bend';valve=name=='pipe-valve'
        n=32 if valve else 24
        L=.75 if valve else 1.5
        def section(d,r):
            if bend:
                a=d/.75
                return ring((-.525+.75*sin(a),.525-.75*cos(a),.30),r,n,(0,0,1),(sin(a),-cos(a),0))
            return axring('x',(0,.30),d-L,r,n)
        D=.75*pi/2 if bend else 2*L
        def end(k):
            def sec(d,r):
                if bend:
                    a=0 if k==1 else pi/2
                    return ring((-.525+.75*sin(a)+k*d*cos(a),.525-.75*cos(a)+k*d*sin(a),.3),r,n,(0,0,1),(sin(a),-cos(a),0))
                return section(d if k==1 else D-d,r)
            I=sec(0,.218);A=sec(0,.300);B=sec(.066,.300)
            C=sec(.066,.263);E=section(.09 if k==1 else D-.09,.25)
            bridge(I,A,trim('seat',8,.03,.71))
            bridge(A,B,trim('lip',2))
            bridge(B,C,trim('iron',4,.23,.58));bridge(C,E,trim('iron',4,.47,.84))
            for j in range(1,n,n//8):
                h=(j+1)%n
                p=[B[j],B[h],C[h],C[j]]
                N=V((k,0,0)) if k==1 or not bend else V((0,-1,0))
                # Through-drilled pattern continues right through the flange
                front=[I[j],I[h],A[h],A[j]]
                u=N.orthogonal().normalized();v=N.cross(u)
                rear=ring(avg(p),.0127,6,u,v)
                first=[s-N*.066 for s in rear]
                bridge(first,rear,trim('shadow',1))
                pierce(p,[rear]);pierce(front,[first])
            return I,E
        I,A=end(1);J,B=end(-1)
        steps=16 if bend else (2 if valve else 4)
        inn=[I]+[section(D*i/steps,.218) for i in range(1,steps)]+[J]
        for i,(p,q) in enumerate(zip(inn,inn[1:])):bridge(p,q,trim('shadow',8,.07,.93))
        def paint(p,q,u,v):
            def mapper(p,j,n):
                a=j/(n//2);b=(j+1)/(n//2)
                if j>=n//2:a=2-a;b=2-b
                M.face(p,'pipe',[(u,a),(u,b),(v,b),(v,a)])
            bridge(p,q,mapper)
        if bend or not valve:
            outer=[A]+[section(.09+(D-.18)*i/steps,.25) for i in range(1,steps)]+[B]
            for i,(p,q) in enumerate(zip(outer,outer[1:])):
                k=8 if bend else 1
                paint(p,q,(i%k)/k,(i%k+1)/k)
        else:
            # Spindle inclined 33.75 degrees into the aisle
            angle=3*tau/n
            N=V((0,-sin(angle),cos(angle)));T=V((0,cos(angle),sin(angle)));X=V((1,0,0))
            C=V((0,0,.30))
            s=[(-.359,.25),(-.336,.273,'iron'),(-.285,.273,trim('band',2)),
               (-.277,.258,'iron'),(-.24,.263,'teal'),(-.202,.282,'teal'),(-.128,.299,'teal'),
               (0,.30,'teal'),(.128,.299,'teal'),(.202,.282,'teal'),(.24,.263,'teal'),
               (.277,.258,'iron'),(.285,.273,'iron'),(.336,.273,trim('band',2)),(.359,.25,'iron')]
            for i in range(4,11):
                x,r,t=s[i];s[i]=(x,r,ramp('teal',s[i-1][0]*1.39+.5,x*1.39+.5))
            R=lathe('x',(0,.30),n,s,holes={i:range(7) for i in range(5,9)})
            # fix opening symmetric about station 3
            paint(A,R[0],.06,.37);paint(R[-1],B,.64,.97)
            q=post(C,X,T,N,22,[(.312,.189),(.335,.182,'teal'),(.35,.195,'iron'),(.392,.195,trim('band',2)),
                    (.392,.122,trim('teal',2,.35,.61)),(.41,.112,'teal'),(.443,.091,'teal'),(.46,.082,'teal'),
                    (.46,.061,'iron'),(.498,.065,'gold'),(.498,.038,'bolt'),(.56,.038,'steel'),(.582,.071,'wheel')])
            socket(rimloop(R,5,9,0,7),q[0],trim('teal',2,.28,.46))
            bolts(q,3,11,.022,.027)
            last=ring(C+.594*N,.072,18,X,T);hub=[last,ring(C+.648*N,.072,18,X,T)]
            # Match hub segmentation through a regular conical reducer.
            reduce_rings(q[-1],last,'wheel')
            bridge(*hub,'wheel',skip=[j for i in range(3) for j in range(i*6,i*6+2)])
            h=post(C,X,T,N,18,[(.648,.072),(.662,.063,'wheel'),(.662,.052,'iron')])
            nut=post(C,X,T,N,6,[(.662,.039),(.687,.039,'bolt'),(.699,.029,'steel')],'bolt')
            reduce_rings(h[-1],nut[0],'iron')
            w=42
            wheel=[ring(C+(.629+.030*sin(i*tau/10))*N,.301+.031*cos(i*tau/10),w,X,T) for i in range(10)]
            for i in range(10):
                bridge(wheel[i],wheel[(i+1)%10],trim('wheel',4 if w%4==0 else 3,mirror((i-2)/5),mirror((i-1)/5)),
                     [j for k in range(3) for j in [k*14+1,k*14+2]] if i in [4,5] else ())
            for i in range(3):
                p=rimloop(wheel,4,6,i*14+1,i*14+3);a=(i*14+2)*tau/w
                D0=X*cos(a)+T*sin(a);E=N.cross(D0)
                q0=rimloop(hub,0,1,6*i,6*i+2)
                waist=ring(C+.615*N+.127*D0,.024,6,E,N)
                socket(q0,waist,'wheel')
                endloop=ring(C+.626*N+.246*D0,.024,8,E,N)
                reduce_rings(waist,endloop,'wheel')
                socket(p,endloop,'wheel')
        finish()
def reduce_rings(a,b,t):
    i=j=0;n=len(a);m=len(b)
    while i<n or j<m:
        p=[a[i%n]];r=[b[j%m]]
        if (i+1)*m<=(j+1)*n:
            p.append(a[(i+1)%n]);i+=1
        else:r.append(b[(j+1)%m]);j+=1
        M.face(p+r[::-1],t,[(0,.33),(.33,.49),(.21,.62)])
def duct():
    Body('ducts')
    def sec(x,r,b=.023):return [(x,u,v) for u,v,z in plan(0,.3,x,2*r,2*r,b)]
    # X-break on the zinc sheet. Keep the apex and creases in geometry.
    def folded(p,side):
        c,A,B,N=frame(p)
        P=[V(v).lerp(c,.072)+N*.010 for v in p]
        walls(p,P,'iron')
        Q=[v.lerp(c,.086)+N*.005 for v in P]
        n=8
        co=[(0,1),(0,0),(1,0),(1,1)]
        for j in range(4):
            k=(j+1)%4
            def tc(j,f):return tuple(.5+(v-.5)*f for v in co[j])
            M.face([P[j],P[k],Q[k],Q[j]],'duct',[co[j],co[k],tc(k,.91),tc(j,.91)])
            mid=c+N*.033
            M.face([Q[j],Q[k],mid],'duct',[tc(j,.91),tc(k,.91),(.5,.5)])
    prev=None
    for i,x in enumerate([-1.5,-.75,0,.75,1.5]):
        sp=[(-.058,.263),(-.04,.285),(-.04,.30),(-.015,.30),(-.015,.289),(.015,.289),(.015,.30),(.04,.30),(.04,.285),(.058,.263)]
        if i==0:sp=[(0,.244),(0,.3),(.04,.3),(.04,.285),(.058,.263)]
        if i==4:sp=[(-.058,.263),(-.04,.285),(-.04,.30),(0,.3),(0,.244)]
        for k,(d,r) in enumerate(sp):
            q=sec(x+d,r)
            if prev is None:begin=q
            else:
                for j in range(8):
                    l=(j+1)%8
                    p=[prev[j],prev[l],q[l],q[j]]
                    if k==0 and not j%2:folded(p,j)
                    elif k==0:paintquad(p,'steel')
                    elif j%2:paintquad(p,dark)
                    else:
                        paintquad(p,'iron' if r<.3 else ('lip' if k==2 and i else 'bolt'))
                        if (i in [0,4] and k==(1 if not i else 4)) or (0<i<4 and k==5):
                            N=V((1 if not i else -1,0,0)) if i in [0,4] else frame(p)[-1]
                            studs(p,[(-.16,0),(.16,0)],.014,N,0,.011)
            prev=q
    for i in range(8):
        nxt=prev if i==7 else sec(-1.125+.375*i,.244)
        walls(begin,nxt,'shadow');begin=nxt
    finish()
