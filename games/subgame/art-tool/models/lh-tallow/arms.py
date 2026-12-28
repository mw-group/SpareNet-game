def localarm(sign,l,h,d,w,off=0):
    # h is perpendicular to the bone on the outside of the sleeve
    return v(sign*(215+.57358*l+.81915*h+off),d+max(0,l-300)*.109,1370-.81915*l+.57358*h,w)
for sign,side,x0 in [(-1,'L',580),(1,'R',805)]:
    arm,fore,hand=[p+side for p in ('arm','fore','hand')]
    patch('sleeve'+side,x0,312,x0+213,610)
    prev=[rib[r][(12+j*sign)%24] for j,r in [(6,2),(5,2),(4,2),(4,1),(4,0),(5,0),(6,0),(7,0),(8,0),(8,1),(8,2),(7,2)]]
    prev=prev[:1]+prev[:0:-1]
    cur=0
    for k,(l,r,t) in enumerate([(94,70,.136),(184,62,.298),(266,62,.475),(304,59,.546),(345,64,.62),(427,59,.755),(437,76,.79),(493,76,.90),(502,62,.927),(508,41,.96),(538,39,1)]):
        if k==8:continue
        row=[]
        for j in range(10 if k<9 else 8):
            a=2*pi*j/(10 if k<9 else 8)-pi
            h=r*cos(a);d=r*sin(a)
            dist=l
            if k in (2,3,4):
                h+=5*sin(2*a+k)+3
                d+=4*sin(a*3+k)
                dist+=cos(a+.5)*9*(-1 if k==3 else 1)
            if k in (6,7,8):
                dist+=7*sin(a+.2)+2*cos(3*a)
                h+=2*cos(a*3)
            w=grad(l,(190,arm),(302,fore),(500,fore),(615,hand)) if l>360 else grad(l,(234,arm),(370,fore))
            if k==0:
                w=blend(w,'chest',(.35-.15*cos(a)) if sign==1 else (.3825-.0935*cos(a)))
                h+=17-8*cos(a)
            if k==1:
                w=blend(w,'chest',.18 if sign==1 else .25)
                h+=12
            row.append(localarm(sign,dist,h,d,w,((6.5-14.5*cos(a)) if sign==1 and k==0 else 6.46-30.78*cos(a) if k==0 else -1.38*(1-cos(a)) if k==1 and sign<0 else 0)))
        strip(prev,row,cur,t)
        prev=row;cur=t
    # Palm, with a loop for the thumb and shared webs between four digits
    xbase=6 if sign<0 else 317
    patch('palm'+side,xbase,838,xbase+142,1018)
    def palm(l,u,t,w):
        return localarm(sign,l,.78*u+.626*t+clip((l-568)/125)*13-clip((l-625)/116)**2*6,.78*t-.626*u+5*clip((l-568)/91),w)
    cur=0
    prev=prev[4:]+prev[:4]
    palms=[]
    for k,(l,half,thick,b) in enumerate([(568,35,28,.27),(600,49,29,.57),(626,54,24,.82),(645,53,18,1.)]):
        row=[]
        for j in range(10):
            i=min(j,9-j)
            u=half*[.96,.51,.04,-.46,-.97][i]
            f=thick*(.50 if i in (0,4) else (1 if i==2 else .9))
            if j>=5:f=-f
            if k==3:f=(10 if j<5 else -10)
            dist=l+[ -14,-3,3,2,-4 ][i]*k/3
            row.append(palm(dist,u,f,grad(l,(505,fore),(617,hand))))
        strip(prev,row,cur,b,skip=[4] if k in (1,2) else [])
        prev=row;cur=b;palms.append(row)
    patch('thumb'+side,xbase+154,838,xbase+213,1018)
    p=[palms[r][i] for r,i in [(0,4),(1,4),(2,4),(2,5),(1,5),(0,5)]]
    cur=0
    for l,u,t,rad,b in [(620,-70,0,16,.39),(646,-84,4,15,.72),(666,-85,9,12,.93)]:
        row=[palm(l-rad*cos(j*pi/3+.52)*.71,u-rad*cos(j*pi/3+.52)*.72,t+rad*sin(j*pi/3+.52),hand) for j in range(6)]
        strip(p,row,cur,b);cur=b;p=row
    cap(p,palm(675,-83,9,hand),cur,1)
    for i in range(4):
        # Each digit grows out of a quad at the palm
        p=[prev[i],prev[i+1],prev[8-i],prev[9-i]]
        x=xbase+225+(i%2)*44;y=838+(i//2)*96
        patch('finger'+side+str(i),x,y,x+32,y+84)
        cur=0
        length=[63,88,105,93][i]
        root=[635,645,648,645][i]
        for k,(a,r,b) in enumerate([(.32,12,.30),(.72,10.5,.70),(.935,8.7,.92)]):
            l=root+length*a
            u=[40,14,-13,-40][i]+a*[26,9,-9,-24][i]
            t=-a*a*21+[-7,1,6,13][i]*a
            row=[palm(l,u+h*r*.91,t+f*r*.92,hand) for h,f in [(1,1),(-1,1),(-1,-1),(1,-1)]]
            strip(p,row,cur,b);p=row;cur=b
        cap(p,palm(l+10,u-1,t-5,hand),cur,1)
