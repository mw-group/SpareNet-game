# Supersample the actual painted mesh into four small elevations per LOD.
projections={}
def bake_distant():
    for k,n in enumerate(names[:4]):
        for s in range(4):
            x=5+87*s;y=5+71*k
            w,h=77,61
            width=[6.59,9.77,9.73,6.03][k] if s%2==0 else [6.53,6.74,7.29,6.06][k]
            height=[7.66,5.96,7.13,4.435][k]+[.54,.54,.54,.93][k]
            if k==2 and s%2:width=7.78
            projections[k,s]=(x,y,width,height)
            scale=max(width,height)
            path='far%d%d'%(k,s)
            a=view(n,path,s*90,0,368,368,scale,(0,0,height*.5-[.61,.61,.61,1.003][k]),False,2)
            yy,xx=np.mgrid[:h*4,:w*4].astype('f')
            c=sample(a,183.5+368*((xx+.5)/(4*w)-.5)*width/scale,183.5+368*((yy+.5)/(4*h)-.5)*height/scale)
            alpha=c[:,:,3:4]/255
            def avg(m):return m.reshape(h,4,w,4,-1).mean((1,3))
            al=avg(alpha);pix=avg(c[:,:,:3]*alpha)/np.maximum(.0001,al)
            valid=(al>.044)
            for i in range(16):
                # extend painted edges before shrinking mip levels
                for axis,step in [(0,1),(0,-1),(1,1),(1,-1)]:
                    shifted=np.roll(valid,step,axis)
                    if axis==0:shifted[0 if step==1 else -1]=False
                    else:shifted[:,0 if step==1 else -1]=False
                    pix=np.where(~valid&shifted,np.roll(pix,step,axis),pix)
                    valid|=shifted
            blur=(np.roll(pix,1,0)+np.roll(pix,-1,0)+np.roll(pix,1,1)+np.roll(pix,-1,1))*.25
            pix[1:-1,1:-1]+=.67*(pix-blur)[1:-1,1:-1]
            paste(x,y,pix)
def distant(k,s,p,dx=0,dz=0):
    x,y,w,h=projections[k,s]
    a,z=unpack(s,p)
    return p,(x+77*sat(.5+(a+dx)/w),y+61*sat(1-(z+[.61,.61,.61,1.003][k]+dz)/h))
def farhouse(k):
    sethouse(k)
    start(names[k]+'-far')
    ax=A+(.064 if k==0 else .028)
    dy=D+(.073 if k==0 else .036)
    def pt(s,p):return distant(k,s,p)
    bottom=[(x,y,-.6) for x,y in rect2(0,0,ax,dy)]
    plate=[(x,y,H) for x,y,h in bottom]
    def underneath(p):return distant(k,0,p,0,(p[1]+dy)*.09+.55)
    # the lamp standards share a buried return with the station foundation
    if k==2:
        cuts=[]
        for sg in (-1,1):
            x=sg*ax;cx=sg*4.60;cy=-3.60
            a=(x,-dy,-.6);b=(x-sg*.241,-dy,-.6);c=(x-sg*.241,-dy,-.101);d=(x,-dy,-.101)
            lo=[(cx+u*sg,cy+v,-.10) for u,v in [(.117,.115),(-.117,.115),(-.117,-.115),(.117,-.115)]]
            r=[(lo[i][0],lo[i][1],-.589) for i in (3,2)]+[lo[1],lo[0]]
            for i in range(4):
                bandfar([a,b,c,d][i-1],[a,b,c,d][i],r[i],r[i-1],k)
            bandfar(r[0],r[1],lo[2],lo[3],k)
            face([underneath(q) for q in (r[1],lo[1],lo[2])])
            face([underneath(q) for q in (r[0],lo[0],lo[3])])
            mid=[(p[0],p[1],2.45) for p in lo]
            tip=[(cx+(p[0]-cx)*1.52,cy+(p[1]-cy)*1.52,3.043) for p in lo]
            for i in range(4):
                for u,v in [(lo,mid),(mid,tip)]:
                    face([distant(k,0,p,(p[1]-cy)*.19) for p in (u[i-1],u[i],v[i],v[i-1])])
            face([distant(k,0,p,0,(p[1]-cy)*.095) for p in tip])
            cuts.append([b,c,d])
        base=[bottom[0],cuts[0][0],cuts[1][0]]+bottom[1:]
        face(list(map(underneath,base)))
    else:face(list(map(underneath,bottom)))
    ridge=[(q*R,0,peak+.072+dip(q*R)+.204*q**12) for q in [-1,-.77,0,.77,1]]
    if k==2:
        ridge=[ridge[0],ridge[2],(.937,0,6.01),(1.32,0,6.015),ridge[-1]]
        pin=[ridge[2],(1.11,-.151,5.871),ridge[3],(1.11,.151,5.871)]
        crown=[(.631,0,6.845),(1.101,-.176,6.68),(1.669,0,6.792),(1.101,.176,6.68)]
        for index in range(4):
            face([pt(0,p) for p in [pin[index-1],pin[index],crown[index],crown[index-1]]])
        face([pt(0,p) for p in crown])
    for s in [0,2]:
        r=-1 if s==0 else 1
        ll=bottom[s];rr=bottom[s+1];a,b=plate[s],plate[s+1]
        wall=[ll,rr,b,a]
        if k==2 and s==0:wall=cuts[0][::-1]+cuts[1]+[b,a]
        face([pt(s,p) for p in wall])
        xs=[-R,-R*.55,0,R*.55,R]
        if s==0 and k==2:xs=[-R,-.24,.825,1.91,2.799,3.682,R]
        vals=[(x,r*(E+.07),roofZ(x,r*E)-.013) for x in xs]
        foot=[(.971*x,r*(E-.14),z-.366) for x,y,z in vals]
        q=[ll,rr,b,a]
        upper=[a,b][::(-r)]
        fill([pt(s,p) for p in upper+foot[::-1]],axes=(0,1))
        bridge([pt(s,p) for p in vals],[pt(s,p) for p in foot])
        openings=[]
        if s==2:
            stk=[(x,y,roofZ(x,y)) for x,y in rect2(XC,YC,.377,.377)]
            openings=[[pt(s,p) for p in stk]]
            last=stk
            for rad,z in ([(.394,HC)] if k==2 else [(.339,HC-.235),(.421,HC)]):
                new=[(x,y,z+.056*(x-XC)) for x,y in rect2(XC+(-.059 if k==0 else .043),YC,rad,rad)]
                for i in range(4):
                    face([distant(k,2,p,.097*(p[1]-YC)) for p in (last[i-1],last[i],new[i],new[i-1])])
                last=new
            face([distant(k,2,p,0,.157*(p[1]-YC)-.09) for p in last])
        top=ridge[:3]+[pin[1 if s==0 else 3]]+ridge[3:] if k==2 else ridge
        fill([pt(s,p) for p in top+vals[::-1]],openings,axes=(0,1))
        if s==0:ends=[[],[]]
        for j in (0,1):ends[j].append((vals[-j],foot[-j]))
    for j,s in enumerate((3,1)):
        v,a=ends[j][0];w,b=ends[j][1]
        t=ridge[-j]
        front=0 if j==0 else 1
        back=3-front
        g=[bottom[front],bottom[back],plate[back],plate[front]]
        if k==2:g+=[cuts[j][2]]
        face([pt(s,p) for p in g])
        f,u=plate[front],plate[back]
        m=(f[0],0,peak-.494)
        face([pt(s,p) for p in (f,u,m)])
        for q in [(f,m,t,v,a),(u,m,t,w,b)]:
            fill([pt(s,p) for p in q],axes=(1,2))
    finish()
def bandfar(a,b,c,d,k):
    face([distant(k,0,p,0,.85+(p[1]+4)*.21) for p in (a,b,c,d)])
def farhut():
    start('hut-far',-1)
    n=12
    for j,(r,z) in enumerate([(2.36,-1),(2.32,1.849),(2.981,1.857),(2.63,2.527)]):
        seq=[]
        for i in range(n):
            a=2*pi*(i-.5)/n
            seq.append((r*sin(a),-r*cos(a),z+(.282*exp((cos(a)-1)*9)+.06*sin(4*a) if j else 0)))
        if j==0:face([distant(3,0,p,0,1.12+.039*p[1]) for p in seq])
        else:
            for i in range(n):
                s=((i+1)//3)%4
                face([distant(3,s,p) for p in (seq[i-1],seq[i],old[i],old[i-1])])
        old=seq
    small=[(-.132+.381*sin((i-.5)*pi/2),-.381*cos((i-.5)*pi/2),3.75) for i in range(4)]
    for s in range(4):
        face([distant(3,s,p) for p in [old[(3*s+i)%12] for i in [-1,0,1,2]]+[small[(s+1)%4],small[s]]])
    top=[(x,y,4.178) for x,y,z in small]
    for i in range(4):face([distant(3,i,p) for p in (top[i],top[(i+1)%4],small[(i+1)%4],small[i])])
    face([distant(3,0,p,0,p[1]*.2) for p in top])
    finish()
if not 'draft' in args:
    bake_distant()
    for k in range(3):farhouse(k)
    farhut()
    save('tmp/briar.jpg',atlas)
    image.filepath=os.path.abspath('tmp/briar.jpg');image.reload()
if 'distant' in args:
    for j,n in enumerate(names[:4]):
        q=[]
        for a in [24,202]:
            for lod in (n,n+'-far'):
                tag=lod+str(a)
                q.append(view(lod,tag,a,8,552,378,[12,12.7,13.3,8.25][j],(0,0,[3.65,2.65,3.01,2.][j])))
        show(n+'-lod',np.concatenate([np.concatenate(q[:2],1),np.concatenate(q[2:],1)],0))
