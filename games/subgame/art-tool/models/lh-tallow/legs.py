bridge=[v(0,d,z,'hips') for d,z in ((-80,807),(0,797),(80,807))]
for sign,side,x0 in [(-1,'L',6),(1,'R',317)]:
    leg,shin,foot=[p+side for p in ('leg','shin','foot')]
    patch('tails'+side,x0,622,x0+299,826)
    prev=[hiprow[(12+sign*i)%24] for i in range(13)]+bridge
    cur=0
    # Fluted fronts. The inside of each tail meets the trouser above the knee
    contour=[(39,91,648),(81,156,631),(108,176,590),(172,169,539),(206,138,578),(233,76,564),(258,2,554),(241,-65,582),(238,-134,543),(188,-169,552),(127,-165,589),(77,-162,533),(53,-124,584),(32,-73,625),(27,0,610),(30,47,624)]
    drops=[]
    for r,t in enumerate([.33,.62,.76,.84,1.]):
        row=[]
        for j,(x,d,z) in enumerate(contour):
            z+=sin(j*2.0+2*sign)*13
            a,b,h=P[prev[j]]
            if r==0:
                x=mix(sign*a,x,.50);d=mix(b,d,.52);z=mix(h,z,.47)
            elif r==1:z+=33;x=mix(106,x,.96);d*=.98
            elif r==2:pass
            elif r==3:z-=8;x=mix(106,x,.9);d*=.90
            else:
                if j>=12:continue
                phi=j*pi/6-pi/4
                x=111+73*sin(phi);d=12+77*cos(phi)
                z=505+16*cos(2*phi)
            w=grad(z,(435,shin),(560,leg),(766,leg),(904,'hips'))
            row.append(v(sign*x,d,z,w))
        if r==3:
            strips=[3,6,11 if sign==-1 else 9]
            strip(prev,row,cur,t,skip=[k for j in strips for k in (j-1,j)])
            for j in strips:
                drops.append([prev[j-1],prev[j],prev[j+1],row[j+1],row[j],row[j-1]])
        else:strip(prev,row,cur,t)
        prev=row;cur=t
    for index,basepoints in enumerate(drops):
        xx=726+50*(index+(0 if sign<0 else 3))
        patch('drop'+side+str(index),xx,244,xx+38,300)
        a,b,c,d,e,f=np.array([P[i] for i in basepoints])
        center=(b+e)*.5
        tang=(c-a)[:2]
        tang/=np.linalg.norm(tang)
        normal=np.array([-tang[1],tang[0]])*sign
        prevdrop=basepoints
        height0=center[2]
        length=[52 if sign<0 else 40,75 if sign>0 else 47,53 if sign<0 else 71][index]
        ua=0
        for n,r,hh,ub in [(4,10,18,.32),(5,15,length-13,.75)]:
            line=[]
            for i in range(n):
                angle=2*pi*(i/n-1.1/6)
                xx,dd=center[:2]+r*(tang*sin(angle)+normal*cos(angle))
                line.append(v(xx,dd,height0-hh,grad(height0,(435,shin),(560,leg))))
            strip(prevdrop,line,ua,ub)
            prevdrop=line;ua=ub
        cap(prevdrop,v(center[0],center[1],height0-length+4,grad(height0,(435,shin),(560,leg))),ua,1.)
    patch('boot'+side,628+(side=='R')*201,622,817+(side=='R')*201,1018)
    prev=prev[8:]+prev[:8]
    cur=0
    for k,(z,xr,depth,dc,t) in enumerate([(447,67,69,8,.08),(372,71,74,-3,.2),(281,57,59,1,.34),(247,67,64,0,.40),(231,72,72,0,.43),(208,61,62,0,.47),(134,54,57,4,.59),(99,63,88,17,.68),(83,80,142,56,.78),(58,86,152,57,.85),(22,84,151,57,.91),(2,81,147,58,.95)]):
        if k==10:continue
        row=[]
        for j in range(10):
            a=j*2*pi/10-pi
            sn,cs=sin(a),cos(a)
            zz=z
            if k in (0,2,3,4,5):zz+=sin(2*a+.7*k)*7+cos(a)*3
            if k==7:zz+=cos(a)*5
            if k==8:zz+=cos(a)*6
            if k==11:zz=0
            x=xr*sn
            d=dc+depth*cs
            if k>=8:
                d=dc+depth*math.copysign(abs(cs)**.7,cs)
                x=xr*math.copysign(abs(sn)**.82,sn)*(1+.15*cs)+.12*d
            w=grad(z,(85,foot),(162,shin),(445,shin),(562,leg))
            row.append(v(sign*(110+x),d,zz,w))
        strip(prev,row,cur,t)
        prev=row;cur=t
    cap(row,v(sign*116,50,0,foot),cur,1.)
