def bed(used):
    key='bed-used' if used else 'bed'
    p=Part('np-'+key)
    sockets=[]
    for end in [-1,1]:
        head=end==1
        profiles=[]
        xx=[-.5,-.428,-.318,-.17,0,.17,.318,.428,.5]
        arch=[.025,0,.022,.105,.142,.105,.022,0,.025]
        for side in [-1,1]:
            rows=[[],[],[],[]]
            for j,x in enumerate(xx):
                z=(.958+arch[j] if head else .367+arch[j]*.63)
                base=[.123,.123,.155,.154,.139,.154,.155,.123,.123][j]
                for k,h in enumerate([base,.269,z-.029,z]):
                    w=x*(.976 if k==3 else 1)
                    y=end*(.987+side*(.038-(.012 if k==3 else 0)))
                    rows[k].append(p.pt(w,y,h))
            for k in range(3):
                for j in range(8):
                    if k==0 and j in (0,7) and side==-1:continue
                    r,s=rows[k:k+2]
                    u,v=(xx[j]+.5),(xx[j+1]+.5)
                    if k==2:
                        tex='trim';co=turn(.21,u,.69,v)
                    elif j in (0,7):
                        tex='post';co=box(.04,.02 if k==0 else .29,.91,.29 if k==0 else 1)
                    elif head and not k:
                        tex='trim';co=turn(.02,u,.75,v)
                    else:
                        tex='head' if head else 'foot'
                        co=box((u-.072)/.856,0 if head or k==0 else .51,(v-.072)/.856,1 if k==1 else .51)
                    p.q(r[j],r[j+1],s[j+1],s[j],tex,co)
            profiles.append(rows)
        a,b=profiles
        for j in range(8):
            for k in [0,3]:
                if k==0 and j in [0,7]:continue
                p.q(a[k][j],a[k][j+1],b[k][j+1],b[k][j],'board' if k else 'inner',box((xx[j]+.5),.24,(xx[j+1]+.5),.38))
        for j in [0,8]:
            for k in range(3):
                p.q(a[k][j],b[k][j],b[k+1][j],a[k+1][j],'post',box(.21,k*.3,.94,(k+1)*.3))
        for j,s in [(0,-1),(7,1)]:
            sockets.append([a[0][j],a[0][j+1],a[1][j+1],a[1][j]])
            r=[a[0][j],a[0][j+1],b[0][j+1],b[0][j]]
            for z,dx,sz in [(.047,-.012,.022),(0,-.004,.026)]:
                n=[p.pt(s*(.464+dx)+i*sz,end*(.987+k*sz),z) for i,k in [(-1,-1),(1,-1),(1,1),(-1,1)]]
                p.band(r,n,'flute',.93 if z else .43,.43 if z else .04)
                r=n
            p.cap(r)
    for side in (0,1):
        a,b=sockets[side],sockets[side+2]
        for j in range(4):
            k=(j+1)%4
            p.q(a[j],b[j],b[k],a[k],'trim' if j==1 or j==3 else 'inner',turn(.01,0,.96,1))
    # One continuous dressed mattress skin, including the turned sheet and rolled blanket lip.
    Xs=[-.427,-.46,-.484,-.47,-.405,-.25,-.076,.109,.278,.415,.47,.484,.46,.427]
    zs=[-.239,-.222,-.129,-.048,-.014,-.003,0,0,-.004,-.015,-.048,-.129,-.222,-.239]
    us=[0,.018,.048,.096,.163,.282,.437,.6,.731,.842,.91,.956,.983,1]
    rows=[(-.944,.465,.92,'moss',0),(-.891,.522,.988,'moss',.05),(-.59,.534,1,'moss',.23)]
    if used:
        rows.extend([(-.333,.535,1,'moss',.37),(-.231,.555,1,'moss',.49),(-.272,.625,1,'moss',.54),
                     (-.185,.658,1,'moss',.62),(-.035,.616,.99,'moss',.74),(.034,.535,.987,'moss',.95),(.066,.484,.982,'linen',.065),(.122,.463,.975,'linen',.262),(.32,.466,.97,'linen',.42)])
    else:
        rows.extend([(.237,.531,1,'moss',.83),(.255,.557,1,'linen',.01),(.329,.552,1,'linen',.16),(.406,.524,.987,'linen',.32),(.454,.47,.97,'linen',.44)])
    rows+=[(.819,.466,.97,'linen',.92),(.938,.425,.931,'linen',1)]
    for k,(y,z,width,t,v) in enumerate(rows):
        row=[]
        for j,(x,dz) in enumerate(zip(Xs,zs)):
            s=x/.484
            f=max(0,1+dz/.21)
            zz=.2695+(.009 if j in [1,12] else 0) if j in [0,1,12,13] else (.30+(z-.30)*f)
            xx=x*width; yy=y
            if j in (0,13):xx=x
            if used:
                fold=[0,0,.12,.56,.78,.89,1,1,1,.99,1,.44,0,0][k]
                curve=-.251*s+.086*sin(s*4+.6)+.022*cos(8*s+.5)
                yy+=curve*fold
                if k in (3,4,5,6):yy+=([-.39,-.31,-.245,-.181][k-3]-y)*(1 if abs(x)>.44 else 1-f**4)
                zz+=f*fold*(.5 if k==11 else 1)*(.029*cos(s*8-.2*k)+.013*sin(13*s+k)+.025*s)
                if k in [3,4,5,6,7,8]:
                    xx+=.007*f*sin(k+s*3)
                    zz+=f*.022*sin(j*1.22+k*.93)
            if k==0 or k==len(rows)-1:yy-=.018*s*s*(1 if y>0 else -1)
            row.append(p.pt(xx,yy,zz))
        if k:
            oldt,oldv=rows[k-1][-2:]
            for j in range(len(row)):
                l=(j+1)%len(row)
                ta,tb=oldv,v
                if t!=oldt:ta=.001 if t=='linen' else .78
                if j==len(row)-1:
                    p.q(prev[j],prev[l],row[l],row[j],'linen',box(.08,(k-1)/len(rows),.9,k/len(rows)))
                else:p.q(prev[j],prev[l],row[l],row[j],t,box(us[j],ta,us[l],tb))
        else:p.cap(row,'moss',(0,2),(0,0,1,.13))
        prev=row
    p.cap(prev,'linen',(0,2))
    # A single soft pillow. Bias and pinch the corners, then push the centre in for the used bed.
    for k,(r,h) in enumerate([(.705,.472),(1,.523),(.936,.565),(.715,.618),(.35,.633)]):
        ringp=[];uvs=[]
        for j in range(16):
            a=j*2*pi/16
            x=r*sp(sin(a),.51); y=r*sp(-cos(a),.51)
            xx=x*.359;yy=y*.213
            if used:
                xx,yy=xx*.983-yy*.175-.036,yy*.983+xx*.175+.015
            z=h+.031*y*(.06 if not k else 1)-.019*abs(x*y)
            if used:
                z-=(.056 if k==4 else .019 if k==3 else .002)*(1+.23*sin(3*a))
                z+=.011*cos(5*a+1)*r
            if not k:z=.470 if not used else .481
            if k==1:z=max(z,.506)
            ringp.append(p.pt(xx,yy+.68,z))
            uvs.append((x*.5+.5,y*.5+.5))
        if k==0:p.cap(ringp,'linen')
        elif k==1:p.band(old,ringp,'linen',.95,.86)
        else:
            for j in range(16):
                l=(j+1)%16
                p.q(old[j],old[l],ringp[l],ringp[j],'dent' if used else 'pillow',[co[j],co[l],uvs[l],uvs[j]])
        old=ringp;co=uvs
    mid=p.pt(-.02 if used else 0,.666,.512 if used else .64)
    for j in range(16):
        l=(j+1)%16
        p.face([old[j],old[l],mid],'dent' if used else 'pillow',[co[j],co[l],(.5,.5)])
    add(key,p)
