from workshop import *
def paint():
    V,U=np.mgrid[0:512,0:512]+.5
    u=(U-8)/496;d=(V-141)*200/232
    a=u*2*pi
    x=(u%0.5)*2
    speck=grain(U*.55,d)
    fiber=wash(U/6,d/27,17)
    # Turned lead. A broad reflection with two narrow torn slivers beside it.
    h=x+.013*fiber+.025*np.sin(d*.054)
    glint=123*fog(h-.35,.105)+40*band(h-.312,.032,.023)
    light=52+glint+61*fog(h-.17,.18)+39*fog(h-.79,.07)
    m=speck*.57+fiber*12+8*wash(U*.9,d*.68,16)
    g=light+32+m+22*wash(U/58,d/80,27)
    g+=32*pulse(d+fiber*3+h*93,112,146,11)
    g+=29*band(h-.406,.012,.01)*pulse(d+fiber*9,74,117,9)
    g-=38*band(h-.67,.052,.062)+15*fog(d-44,13)
    for seed,(x1,y1,x2,y2,w,light) in enumerate([
        (45,48,13,131,7,32),(54,44,40,89,4,49),(82,53,89,125,6,30),
        (97,90,71,133,4,-40),(157,56,125,149,12,-36),(164,67,145,111,5,37),
        (176,51,201,112,6,34),(124,121,148,69,5,-27),(85,107,80,141,4,31)]):
        g+=light*swipe(x*248,d,x1,y1,x2,y2,w,51+seed)
    # Ragged paper edge either side.
    edge=np.minimum(h,1-h)
    g=mix(g,228+m*.76+18*fiber,sat((.098-edge)/.037))
    g+=25*band(edge-.047,.012,.014)
    # forged point
    steel=14+light*.35+m*.54+26*band(h-.275,.019,.017)+145*band(edge-.047,.052,.055)
    steel-=14*fog(h-.55,.12)
    steel+=85*band(h-.111,.042,.046)+39*band(h-.88,.035,.03)
    g=mix(g,steel,sat((d-148)*1.35))
    g-=41*band(d-147,1.2,1.3)
    g+=88*band(d-144.5,1.3,1.4)+32*band(d-150.4,1.2,1.2)
    # collar, flared shoulder and the sharp arris around the skirt
    top=117+light*.7+m+19*wash(U/24,d*2)
    top-=63*band(d-19,3.3,1.4)+33*band(h-.69,.1,.09)
    top+=54*band(d-30,2,1.4)
    top=mix(top,17+light*.51+m*.64,sat(18-d))
    top+=59*band(d-12,1.9,1.1)+111*band(d-4,1.3,1.2)
    top-=42*band(d-8,1.8,1.4)
    top+=167*band(d-18,1,1.2)
    g=mix(g,top,sat(38-d))
    g+=98*band(d-38,1.4,1.2)-29*band(d-41,1.4,1.4)
    # small office chop, on the dark face
    g=seal(g,(x-.645)*108,79-d,10,208+m*.68)
    # iron eye
    X=(U-69)*48/116;Y=(V-68)*48/116-24
    distance=abs(X)+abs(Y)*.57
    iron=49+grain(U*.74,V*.62)+28*fog(X+16,6)+29*fog(Y+19,5)
    iron+=106*band(distance-22.8,1.42,1.1)+88*band(abs(Y)-22,1.46,1.3)
    iron-=35*band(abs(Y)+abs(X)-14,2,1)
    iron+=65*band(abs(Y)+abs(X)-15.8,1,1)
    iron+=38*sat(wash(U/2,V/13,44)+.28)
    l=(U-145)/357
    iron=np.where(U>=137,64+38*np.cos(l*6*pi)+grain(U*.42,V*.5)+
        95*band(V-13,3,2)+45*band(V-53,4,2)-32*sat(V-68),iron)
    g=np.where(V<135,iron,g)
    # Three-strand hawser. The pitch repeats at each cord section.
    t=(V-386)/118
    strand=12*u-3*t+.059*wash(U/11,V/17,3)
    p=strand%1.
    core=132+75*fog(p-.33,.322)-50*fog(p-.902,.13)
    core+=21*band(p-.18,.083,.065)
    core+=19*wash(strand*8,V/15,9)+9*wash(strand*22,V/14,11)
    core-=90*fog(t-.655,.104)+45*fog(t-.02,.16)
    core+=39*fog(t-.39,.14)+15*fog(t-.78,.09)
    core+=16*wash(u*5,V/25,31)+10*wash(U/7,V/7)+14*wash(strand*17,V/27,12)
    core+=26*sat(wash(strand*8,V/19,20)-.29)*band(p-.3,.14,.1)
    core-=19*fog(t-.62,.093)
    core-=46*fog(t-.94,.114)+18*fog(t-.67,.17)
    core+=12*wash(strand*15,V/21,24)
    core-=26*sat(wash(u*7,t*2,25)-.1)
    return np.where(V>379,core,g)
def bob(s,locate,weight):
    def pt(x,d,z):return s.point(locate(x,d,z),weight)
    # The eye is pierced through the head of the casting. No nested torus.
    rings=[]
    def lathe(n,r,d):
        return [pt(-r*cos(i*2*pi/n),48+d,r*sin(i*2*pi/n)) for i in range(n)]
    top=[pt(x,48,z) for x,z in [(-14,7),(0,14),(14,7),(14,-7),(0,-14),(-14,-7)]]
    outside=[];inside=[]
    # On the flying version the top is sewn directly to the final five cord
    # vertices, at identical positions and weights. Both mating caps are absent.
    if weight:
        join=[pt(8*cos(t*2*pi/5),0,8*sin(t*2*pi/5)) for t in range(5)]
    for j,z in enumerate([7,-7]):
        crown=([join[2],join[1]] if j==0 else [join[3],join[4]]) if weight else [pt(-10,0,z),pt(10,0,z)]
        a=[top[0 if j==0 else 5],pt(-24,24,z),*crown,pt(24,24,z),top[2 if j==0 else 3]]
        b=[pt(x,d,z) for x,d in [(-12,24),(0,12),(12,24),(0,36)]]
        c=top[1 if j==0 else 4]
        tex={idx:(69+116*x/48,68+116*(y/48-.5)) for idx,(x,y) in zip(a+b,[(-14,48),(-24,24),(-10,0),(10,0),(24,24),(14,48),(-12,24),(0,12),(12,24),(0,36)])}
        tex[c]=(69,130)
        # Use a shallow fan on top of the two sloping cheeks.
        for ids in [[a[0],a[1],b[0]],[a[1],a[2],b[1],b[0]],[a[2],a[3],b[1]],
                    [a[3],a[4],b[2],b[1]],[a[4],a[5],b[2]],[a[5],c,b[3],b[2]],[c,a[0],b[0],b[3]]]:
            s.poly(ids,[tex[k] for k in ids])
        outside.append(a);inside.append(b)
    for w,loop,vt,vb in [(5,outside,10,58),(4,inside,71,126)]:
        for i in range(w):
            j=(i+1)%len(loop[0]);u=145+357*i/w;v=145+357*(i+1)/w
            if weight and w==5:
                if i==2:continue
                if i==3:
                    s.poly([loop[0][i],loop[0][j],loop[1][j],loop[1][i],join[0]],[(u,vt),(v,vt),(v,vb),(u,vb),(u-10,(vt+vb)/2)])
                    continue
            s.poly([loop[0][i],loop[0][j],loop[1][j],loop[1][i]],[(u,vt),(v,vt),(v,vb),(u,vb)])
    def link(a,b,d,e):
        # Unwrap the round sections starting on the silhouette seam.
        n=len(a);m=len(b);i=j=0
        while i<n or j<m:
            pair=[(a[i%n],i/n,d),(b[j%m],j/m,e)]
            if i==n or (j<m and (2*j+1)*n<=(2*i+1)*m):
                j+=1;pair.append((b[j%m],j/m,e))
            else:
                i+=1;pair.append((a[i%n],i/n,d))
            s.poly([p[0] for p in pair],[(8+496*t,141+y*232/200) for _,t,y in pair])
    neck=lathe(6,21,17);rim=lathe(8,37.5,38);steel=lathe(6,12,148)
    link(top,neck,0,17);link(neck,rim,17,38);link(rim,steel,38,148)
    tip=pt(0,248,0)
    for i in range(6):
        s.poly((steel[i],steel[(i+1)%6],tip),[(8+496*t/6,141+232*y/200) for t,y in ((i,148),(i+1,148),(i+.5,200))])

def thread(s,loops,pitches):
    n=len(loops[0])
    def coords(t):
        return [(8+496*t,386+118*j/n) for j in range(n+1)]
    for i,count in enumerate(pitches):
        s.grid(loops[i],loops[i+1],coords(0),coords(count/12))
    for loop in ([loops[0]] if n==5 else [loops[0],loops[-1]]):
        s.poly(loop,[(202+9*cos(j*2*pi/n),435+9*sin(j*2*pi/n)) for j in range(n)])

def coil(s):
    # One uninterrupted winding: tail at palm, bight through the eye, five laid turns.
    path=[(0,43,-21),(-26,-46,86),(-8,-121,98),(0,-144,91),(0,-144,49)]
    rings=[];pitches=[4,3,1,2,2]
    for i in range(36):
        t=i/35;a=i*2*pi/7+.34*sin(2*pi*t)+.07*sin(4*pi*t)
        rad=100-11*t+2*sin(t*9)
        path.append((rad*sin(a),-(82-10*t)*cos(a)+7-38*t,53-98*t+32*(cos(a)-1)))
        if i:pitches.append(3)
    for k,p in enumerate(path):
        if k<=5:
            a=Vector(path[max(k-1,0)]);b=Vector(path[min(k+1,len(path)-1)])
            t=((b-Vector(p)).normalized()+(Vector(p)-a).normalized()).normalized()
            N=Vector((1,0,0)) if k<5 else Vector((t.y,-t.x,0))
            B=N.cross(t).normalized()
            N=t.cross(B).normalized()
            r=9.65 if k<3 or k==5 else 8.35
        else:
            i=k-5;t=i/35;a=i*2*pi/7+.34*sin(2*pi*t)+.07*sin(4*pi*t)
            N=Vector((sin(a),-cos(a),.32*cos(a))).normalized()
            B=Vector((0,.32,1)).normalized()
            r=9.8
        section=[]
        for j in range(3):
            angle=(j/3)*2*pi+pi
            section.append(s.point(Vector(p)+r*(cos(angle)*N+sin(angle)*B)))
        rings.append(section)
    thread(s,rings,pitches)
def armature(origin):
    skeleton=bpy.data.armatures.new('sw-line')
    arm=bpy.data.objects.new('sw-line',skeleton)
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active=arm;arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    last=skeleton.edit_bones.new('root')
    last.head=(0,0,0);last.tail=(0,0,.15)
    for i in range(11):
        b=skeleton.edit_bones.new('line%d'%i if i<10 else 'bob')
        b.head=xyz(origin+Vector((0,0,.30*i)))
        b.tail=xyz(origin+Vector((0,0,.30*i+(.30 if i<10 else .248))))
        b.parent=last
        b.use_connect=i>0
        b.inherit_scale='NONE'
        last=b
    bpy.ops.object.mode_set(mode='OBJECT')
    return arm
def plumb():
    origin=rest_grip();print('Fist',origin)
    mat=material('Washi_Plumb',paint())
    arm=armature(origin)
    s=Surface('held')
    bob(s,lambda x,d,z:(x,-120-d,70+z),None)
    coil(s)
    held=s.build(mat)
    line=Surface('line')
    rings=[]
    for k in range(11):
        # Each joint owns its starting loop. The terminal loop belongs to the bob.
        rings.append([line.point(origin*1000+Vector((8*cos(j*2*pi/5),8*sin(j*2*pi/5),300*k)),'line'+str(k) if k<10 else 'bob') for j in range(5)])
    thread(line,rings,[12]*10)
    extended=line.build(mat,arm,5)
    s=Surface('bob')
    bob(s,lambda x,d,z:origin*1000+Vector((x,z,3000+d)),'bob')
    flying=s.build(mat,arm,5)
    glb('sw-plumb',[held,extended,flying],mat,arm)
    return held
