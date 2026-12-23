def produce(x,k):
    # Reverse-turned willow foot to rolled rim. A single uneven crown per fruit.
    y=.079;kind=['apple','orange','pear'][k];n=9
    def fruit(p):
        return tex(p,kind,.5+(p[0]-x)*1.651,.5+(p[1]-y)*1.651)
    for j,(r,z) in enumerate([(.234,1.12),(.301,1.187),(.36,1.321),(.336,1.392),(.29,1.312),(.265,1.479),(.138,1.526)]):
        line=[]
        for i in range(n):
            a=2*pi*i/n
            q=(.4*sin(4*a+1.317*k)+.73*cos(a*3+k*2.97)+.26*sin(4*a))
            rad=r if j<5 else r+.016*q
            h=z+(.017*sin(a*2+k*.9) if j in (2,3) else (.026*q+.011*k if j>=5 else 0))
            line.append((x+cos(a)*rad,y+sin(a)*rad*.969,h))
        if j:
            if j<5:
                for i in range(n):
                    t=[1,.782,.326,.01,.48]
                    quad([old[i-1],old[i],line[i],line[i-1]],'weave',i%5/5,t[j-1],.2,t[j]-t[j-1])
            else:
                # Stretch a panorama across the shoulders of each basket,
                # then project the top course from above.
                for i in range(n):
                    v=.976 if j==5 else .535
                    u=[0,.223,.451,.669,.875,.994,.729,.491,.219,0]
                    quad([old[i-1],old[i],line[i],line[i-1]],kind,u[i],v,u[i+1]-u[i],-.441 if j==5 else -.297)
                B=list(map(fruit,line))
        else:root=line
        old=line
    for i in range(n):
        face([B[i],B[i-1],fruit((x-.024,y+.044,1.541+.011*k))])
    return root
def table():
    start('stall',-.025)
    def rail(w,d,b,z):
        pts=[]
        for i,(x,y) in enumerate(geomring(0,0,w,d,b)):
            pts.append((x,y,z))
            if i in (0,4):
                s=-np.sign(y)
                pts+=[(s*t,y,z) for t in [-1.15,0,1.15]]
        return pts
    for i,(w,d,b,z) in enumerate([(1.532,.776,.134,-.025),(1.542,.789,.124,.095),(1.477,.724,.144,.178),(1.475,.717,.139,.857),(1.523,.778,.138,.945),(1.599,.85,.108,1.007),(1.593,.85,.093,1.12)]):
        r=rail(w,d,b,z)
        if i:
            if i==3:
                for j in range(len(r)):
                    plank=j in [2,3,6,9,10,13]
                    if plank:quad([r[j-1],r[j],prev[j],prev[j-1]],'plank')
                    else:quad([r[j-1],prev[j-1],prev[j],r[j]],'beam',.116,.125,.374,.647)
            else:band(r,prev,'dark' if i in (2,5) else 'beam',.1,.768,True)
        prev=r
    top=r
    def height(x,y):return 2.723+.172*y-.156*(1-(x/1.68)**2)-.123*(1-(y/1.082)**2)
    floorholes=[];canopyholes=[]
    for s in [-1,1]:
        for t in [-1,1]:
            x=1.45*s;y=-.75 if t<0 else .70
            for j,(w,z) in enumerate([(.078,1.12),(.099,1.245),(.062,1.354),(.067,2.21 if t<0 else 2.41),(.098,2.31 if t<0 else 2.504),(.075,0)]):
                q=[(a,b,z if z else height(a,b)-.102) for a,b in rect2(x if j else s*1.41,y if j else t*.683,w,w*.88)]
                if not j:floorholes.append(q)
                elif j==3:
                    for l in range(4):quad([prev[l-1],q[l-1],q[l],prev[l]],'beam',0,.102*l,.392,.41)
                else:band(prev,q,'beam' if j in (1,4) else 'dark',.14,.789,True,1)
                prev=q
            canopyholes.append(q)
    fruitfeet=[produce(x,k) for k,x in enumerate([-.89,.11,1.11])]
    # two broad slabs meet at the waist of the middle basket
    def woodtop(p):return tex(p,'plank',.5+p[1]*.579,.005+abs(p[0]-.03)*.609)
    for sg in [-1,1]:
        hp=[q for q in floorholes+fruitfeet if all(sg*p[0]>0 for p in q)]
        edge=[p for p in top if p[0]*sg>=0]
        if sg<0:edge=edge[edge.index((0,-.85,1.12))+1:]+edge[:edge.index((0,-.85,1.12))+1]
        if sg==1:half=[fruitfeet[1][i%9] for i in [2,1,0,-1,-2]]
        else:half=fruitfeet[1][2:8][::-1]
        
        fill(list(map(woodtop,edge+half)),[list(map(woodtop,q)) for q in hp],axes=(0,1))
    # Waxed canvas on a sloping frame, folded under at the valance
    rows=[]
    def fabric(p,v):
        x=p[0]
        return tex(p,'cloth',.5+x/3.36,v)
    for j in range(5):
        y=1.082-j*.541
        row=[]
        for i in range(13):
            x=-1.68+i*.28
            z=height(x,y)+.026*cos(i*pi)+.015*sin(2.1*i+j)
            row.append((x,y,z))
        if rows:
            for l in range(12):
                quad([rows[-1][l],rows[-1][l+1],row[l+1],row[l]],'cloth',l/12,(j-1)*.246,1/12,.246)
        rows.append(row)
    prev=rows[-1]
    l1=[];l2=[];l3=[]
    for i in range(25):
        x=-1.68+i*.14
        k=[0,.87,1,.87][i%4]
        z=height(x,-1.082)
        l1.append((x,-1.089-.019*k,z-.151-.128*k))
        l2.append((x,-1.013-.018*k,z-.151-.109*k))
        if i%2==0:l3.append((x,-.922,z-.102))
    for i in range(12):
        face([fabric(p,.788) for p in prev[i:i+2]]+[fabric(p,1) for p in l1[2*i:2*i+3][::-1]])
        face([fabric(p,.837) for p in l3[i:i+2]]+[fabric(p,1) for p in l2[2*i:2*i+3][::-1]])
    bridge([fabric(p,1) for p in l1],[fabric(p,.934) for p in l2])
    def under(p):return (p[0],p[1],p[2]-.102)
    back=list(map(under,rows[0]))
    bridge([fabric(p,0) for p in rows[0]],[fabric(p,.065) for p in back])
    ext=back[:]
    for i in [0,-1]:
        a=[p[i] for p in rows];b=list(map(under,a[:-1]))+[l3[i]]
        for j in range(4):
            quad([a[j],a[j+1],b[j+1],b[j]],'cloth',.029,.197*j,.08,.195)
        quad([a[-1],l1[i],l2[i],l3[i]],'cloth',0,.796,.115,.204)
        if i<0:ext+=b[1:-1]+l3[::-1]
        else:others=b[1:-1][::-1]
    def inside(p):return fabric(p,.5-.45*p[1])
    fill(list(map(inside,ext+others)),[list(map(inside,q)) for q in canopyholes],axes=(0,1),extra=[inside(under(r[i])) for r in rows[1:4] for i in [3,6,9]])
    finish()
table()
