"""Odila. Joined cross-sections in drawing coordinates. X right, Y depth, T down.
Every junction uses the actual boundary loop of its parent surface.
"""
import numpy as np, math, bpy, bmesh
from math import sin,cos,pi,exp,sqrt
from mathutils import Vector
import rig
K=1.64/1018
P=[]; W=[]; F=[]; UV=[]; label=[]
boxes={'portrait':(6,6,840,343),'knot':(856,6,162,343),'tunic':(6,359,626,392),'lining':(642,790,376,20),'pen':(642,850,84,52)}
for j,s in enumerate((-1,1)):
    boxes['boot'+str(s)]=(6+j*318,761,308,257)
    boxes['puff'+str(s)]=(642+j*193,359,183,280)
    boxes['palm'+str(s)]=(642+j*193,649,183,101)
    for i in range(4):boxes['digit'+str(s)+str(i)]=(642+96*i,912+j*58,86,48)
    boxes["thumb"+str(s)]=(792+118*j,850,108,52)
# Store the rolled bands lengthwise. The two lining charts retain
# a ten pixel gap even with a reduced chart height.
boxes['bridge']=(736,850,46,52)
for j,s in enumerate((-1,1)):
    boxes['arm'+str(s)]=(642+193*j,760,183,20)
    boxes['rim'+str(s)]=(642+193*j,820,183,20)
def pt(x,y,t,w):
    P.append([x*K,y*K,(1020-t)*K])
    W.append(w if type(w)==dict else {w:1})
    return len(P)-1
def blend(a,b,f):
    f=min(1,max(0,f));return {a:1-f,b:f}
def face(ids,uv,name):
    # choose the shorter diagonal on twisted patches
    if len(ids)==4:
        a,b,c,d=[Vector(P[i]) for i in ids]
        if (d-b).length<(c-a).length:
            ids=ids[1:]+ids[:1];uv=uv[1:]+uv[:1]
    for j in range(2,len(ids)):
        tri=[0,j-1,j]
        F.append([ids[i] for i in tri])
        UV.append([uv[i] for i in tri]);label.append(name)
def join(a,b,name,v,w,omit=(),shift=.5):
    # Unequal loops are zipped by longitude. Shift puts the seam on the back.
    n,m=len(a),len(b)
    A=round(n*shift); B=round(m*shift)
    i=j=0
    while i<n or j<m:
        e=(i+1)*m;f=(j+1)*n
        ids=[a[(i-A)%n]];uv=[(i/n,v)]
        keep=(i-A)%n not in omit
        if e<=f:
            i+=1;ids.append(a[(i-A)%n]);uv.append((i/n,v))
        if f<=e:
            ids.append(b[(j+1-B)%m]);uv.append(((j+1)/m,w))
        ids.append(b[(j-B)%m]);uv.append((j/m,w))
        if f<=e:j+=1
        if keep:face(ids,uv,name)
def fan(r,p,name,v,w,shift=.5):
    n=len(r)
    for i in range(n):
        k=i-round(n*shift)
        face([r[k],r[(k+1)%n],p],[(i/n,v),((i+1)/n,v),(.5,w)],name)
def neck():
    return [pt(43*sin(i*pi/8),-7-43*cos(i*pi/8),289,blend('neck','head',.68)) for i in range(16)]
def head(throat):
    # Nose, lower orbital pads, ear helices, temples, part, occiput. 
    # Profile lines run across the front, around the ear and back to centre.
    rows=[
    (299,[(0,-105),(16,-103),(31,-98),(45,-89),(57,-78),(65,-64),(69,-50),(66,-33),(60,-19),(55,-5),(52,9),(48,22),(41,33),(32,40),(16,46),(0,48)]),
    (289,[(0,-119),(15,-118),(30,-114),(48,-106),(64,-95),(76,-81),(84,-62),(87,-43),(86,-29),(83,-9),(79,12),(70,32),(58,47),(41,58),(22,63),(0,65)]),
    (274,[(0,-126),(14,-125),(30,-121),(49,-115),(66,-103),(79,-91),(88,-73),(97,-53),(103,-40),(98,-23),(93,7),(88,33),(72,60),(54,77),(29,84),(0,90)]),
    (255,[(0,-130),(15,-128),(30,-122),(48,-116),(67,-108),(82,-96),(92,-79),(99,-60),(103,-46),(102,-27),(112,-4),(111,21),(102,50),(77,81),(40,104),(0,111)]),
    (238,[(0,-126),(12,-126),(23,-128),(42,-121),(62,-113),(80,-100),(92,-82),(97,-61),(103,-46),(106,-25),(119,-7),(127,18),(114,52),(93,88),(46,114),(0,120)]),
    (230,[(0,-145),(11,-141),(23,-131),(38,-123),(58,-114),(78,-105),(92,-87),(99,-63),(108,-43),(103,-20),(120,-4),(130,20),(117,57),(99,93),(53,118),(0,124)]),
    (218,[(0,-154),(14,-148),(24,-134),(33,-125),(56,-117),(75,-107),(90,-91),(99,-66),(112,-43),(104,-20),(117,-4),(131,22),(124,60),(99,101),(53,122),(0,130)]),
    (206,[(0,-151),(13,-145),(22,-131),(34,-123),(56,-118),(75,-107),(90,-91),(99,-67),(113,-43),(110,-20),(124,-2),(133,24),(130,61),(103,102),(57,129),(0,135)]),
    (194,[(0,-135),(13,-131),(25,-127),(41,-127),(59,-120),(75,-110),(88,-90),(98,-66),(109,-42),(121,-18),(136,5),(142,30),(135,69),(109,104),(59,131),(0,139)]),
    (181,[(0,-122),(13,-120),(25,-117),(42,-119),(60,-112),(74,-102),(86,-87),(98,-67),(113,-43),(135,-27),(145,3),(146,35),(140,64),(110,105),(62,132),(0,141)]),
    (161,[(0,-115),(16,-114),(31,-114),(47,-112),(65,-105),(78,-98),(88,-86),(113,-82),(134,-60),(142,-34),(147,-3),(142,34),(133,67),(109,104),(62,124),(0,133)]),
    (138,[(0,-118),(18,-118),(35,-116),(52,-111),(66,-105),(80,-99),(94,-100),(116,-88),(134,-67),(137,-34),(133,-5),(133,29),(122,65),(101,99),(52,116),(0,121)]),
    (113,[(0,-120),(20,-118),(39,-113),(57,-112),(72,-114),(88,-113),(103,-103),(118,-89),(124,-69),(126,-37),(123,-8),(118,27),(107,53),(84,86),(45,103),(0,106)]),
    (90,[(0,-128),(18,-129),(37,-123),(56,-116),(73,-107),(88,-96),(99,-78),(107,-60),(110,-41),(109,-19),(106,1),(100,26),(89,48),(65,72),(36,86),(0,91)]),
    (68,[(0,-121),(19,-121),(38,-115),(56,-103),(72,-89),(85,-71),(90,-51),(91,-32),(90,-16),(89,0),(82,15),(74,34),(63,49),(48,65),(24,74),(0,76)]),
    (54,[(0,-96),(21,-95),(42,-83),(54,-63),(59,-41),(60,-20),(58,-1),(53,18),(47,36),(37,53),(20,64),(0,67)])]
    import headform as hf
    surface=[hf.section(dict(enumerate(throat)),16,1.)]
    ticks=[343,322,303,285,260,239,228,211,195,178,160,136,108,80,53,29,9]
    for k,(t,line) in enumerate(rows):
        r={};h=len(line)-1
        for i in range(h*2):
            q=i if i<=h else i-2*h;j=abs(q)
            if j not in hf.levels[k]:continue
            x,y=line[j];s=1 if q>=0 else -1
            # rise at nape, undersweep of the chin and tilted sculpted wave
            z=t-max(0,min(1,(y+75)/115))*[13,14,11,8,4,2,1,0,0,0,0,0,0,0,0,0][k]
            z+=min(1,max(0,(170-t)/65))*(sin(q*.75+.24)*7+sin(q*1.4)*2.4)
            if k>=8:
                weight=max(0,min(1,(j/h-.55)/.45))
                weight=weight*weight*(3-2*weight)
                z+=([204,188,179,168,158,148,138,127][k-8]-t)*weight
                y+=([139,141,137,130,122,114,104,94][k-8]-line[-1][1])*weight
            if t>=274:z-=max(0,(x-30)/65)*6
            if k in hf.ear and 7<=j<=10:
                x,y,z=hf.ear[k][j-7]
            if k==5 and j==0:z=232
            if k==6 and j==0:y=-155
            if 7<=k<=10 and j<=5:
                # Round the brows, sink the eye corners.
                y-=4*exp(-((x-42)/17)**2-((t-182)/14)**2)
            if k>=13:
                a=pi*j/h
                r0,cy,ry,ct,rt=[(105,-4,117,117,40),(90,1,105,104,45),(72,8,86,89,39)][k-13]
                f=min(1,(k-12)*.49)
                x=x*(1-f)+r0*sin(a)*f
                y=y*(1-f)+(cy-ry*cos(a))*f
                z=z*(1-f)+(ct-rt*cos(a))*f
                if k==15:z-=17*abs(sin(a))
                if k>=13 and cos(a)<0:
                    y-=(-cos(a))**2*6
                    z+=(-cos(a))**1.5*(k-12)*3
                    z+=(-cos(a))**1.3*[5,8,13][k-13]
                if k==14:z-=8*abs(sin(a))
                z-=4*sin(a*3)*cos(a)
            cen=-8*min(1,max(0,(166-t)/70))
            r[i]=pt(x*s+cen,y,z,'head')
        surface.append(hf.section(r,h*2,ticks[k+1]/343))
    # crown connects directly to bun. Rows tilt toward high back of head.
    r=[pt(-5+52*sin(i*pi/8),37-54*cos(i*pi/8),83-28*cos(i*pi/8)+max(0,-cos(i*pi/8))*28,'head') for i in range(16)]
    surface.append(hf.section(dict(enumerate(r)),16,0.))
    hf.bridge_rows(surface)
    print('face',len(P))
    # gathered hair sweeps back from crown, rolls round the axis of knot
    prev=r
    knot=[r]
    # centre depth, t, width, height; ring top leans forward
    for k,(y,t,rx,rz,sl) in enumerate([(53,68,62,41,43),(70,65,76,56,42),(91,66,83,64,42),(115,71,85,67,32),(137,74,76,60,22),(154,73,56,45,14),(165,70,31,25,8)]):
        r=[]
        for i in range(16):
            a=i*pi/8
            dr=1+sin(a*5+.64*k)*.036
            z=t-rz*cos(a)*dr
            bottom=max(0,-cos(a))
            z+=bottom**1.65*([141,142,143,136,123,107,89][k]-t-rz)
            if i==0 and k==2:z=2
            r.append(pt(-4+rx*sin(a)*dr,y-sl*cos(a)+1.5*sin(5*a+k)+bottom**1.65*([100,111,125,139,151,162,168][k]-y-sl),max(2,z),'head'))
        knot.append(r)
        join(prev,r,'knot',k/8,(k+1)/8,(3,) if k==3 else ())
        prev=r
    fan(prev,pt(-4,159,69,'head'),'knot',7/8,1)
    loop=[knot[3][3],knot[3][4],knot[4][4],knot[4][3]]
    hf.stylus(loop)
    hf.glasses()
    print('hair',len(P))

def finish(arm):
    me=bpy.data.meshes.new('body')
    me.from_pydata(P,[],F)
    me.update()
    o=bpy.data.objects.new('body',me);bpy.context.collection.objects.link(o)
    lay=me.attributes.new('cloth','INT','FACE')
    uv=me.uv_layers.new()
    for k,poly in enumerate(me.polygons):
        name=label[k];x,y,w,h=boxes[name]
        lay=me.attributes['cloth']
        lay.data[k].value=list(boxes).index(name)
        for l,(a,b) in zip(poly.loop_indices,UV[k]):
            if name in ('knot','pen','bridge','arm1','arm-1'):a,b=b,a
            uv.data[l].uv=((x+w*a)/1024,1-(y+h*b)/1024)
        poly.use_smooth=True
    bm=bmesh.new()
    bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
    print('mesh',len(P),len(F),'open edges',sum(not e.is_manifold for e in bm.edges))
    bm.to_mesh(me);bm.free();me.update()
    for b in arm.data.bones:o.vertex_groups.new(name=b.name)
    for i,ws in enumerate(W):
        for b,w in ws.items():
            if w>.0001:o.vertex_groups[b].add([i],w,'REPLACE')
    rig.bind(o,arm)
    return o
def build(arm):
    throat=neck()
    head(throat)
    if 'coat' in globals():coat(throat)
    return finish(arm)

def side(s):return 'R' if s==1 else 'L'
def coat(throat):
    rings=[throat]
    # Collar falls over the front of the yoke. Short shoulder seams free the puff.
    # t, breadth, front, back, slope in front, flare of pleats, paint row
    rows=[(312,44,49,38,3,0,20),
          (320,62,69,56,11,0,35),
          (342,97,87,72,14,0,59),
          (385,106,106,78,6,0,93),
          (446,97,96,74,-6,0,133),
          (482,81,78,65,0,0,162),
          (497,81,76,66,0,0,175),
          (536,100,82,86,0,1.6,205),
          (594,117,96,103,0,3.4,245),
          (679,134,114,126,0,8,303),
          (753,160,134,150,0,10,358),
          (776,165,140,154,1,11,379),
          (780,154,128,143,0,10,392)]
    v=0
    for k,(z,r,f,b,slope,d,h) in enumerate(rows):
        loop=[]
        for i in range(24):
            a=pi*i/12
            fold=d*(.76*cos(8*a+.31*sin(a*3))-.4*cos(a*6)+.1*sin(3*a))
            fold*=min(1,abs(sin(a))*2.6+(1-cos(a))*.4)
            x=(r+fold)*sin(a);y=-cos(a)*((f if cos(a)>0 else b)+fold)
            t=z+slope*cos(a)+d*.14*cos(8*a+.6)-d*.55*sin(a)**2
            if k==2:t-=6*sin(a)**2
            if k in (3,4):t+=4*sin(a)**2
            if k==4:
                t-=19*sin(a)**6
                x*=1-.093*sin(a)**6
            if k==3 and i in [5,6,7,17,18,19]:loop.append(-1);continue
            if k==0:w=blend('neck','chest',.24)
            elif k==1:w=blend('neck','chest',.68)
            elif k in (2,3,4):
                w=blend('chest','arm'+side(np.sign(x)),(.385 if k!=4 else .26)*min(1,max(0,(abs(x)-58)/34)))
                if k==4:w['spine']=.1;w['chest']-=.1
            elif k==5:w=blend('chest','spine',.64)
            elif k==6:w=blend('spine','hips',.12)
            elif k==7:w=blend('spine','hips',.43)
            elif k==8:w=blend('spine','hips',.86)
            elif k==9:w=blend('hips','leg'+side(np.sign(x)),abs(sin(a))*.16)
            else:
                l=.5+min(.5,max(-.5,x/94))
                w={'hips':.69,'legR':.31*l,'legL':.31*(1-l)}
            loop.append(pt(x,y,t,w))
        omit=[4,5,6,7,16,17,18,19] if k in (3,4) else ()
        join(rings[-1],loop,'tunic',v,h/392,omit)
        v=h/392;rings.append(loop)
    # The dark lining joins to stockings along a dividing seam between knees
    print('coat',len(P))
    mid=pt(0,0,740,'hips')
    for s in [-1,1]:
        a=[rings[-1][s*i] for i in range(13)]+[mid]
        leg(s,a)
    print('shoes',len(P))
    for s in [-1,1]:
        a=[rings[j][s*i] for j,i in [(4,4),(3,4),(3,5),(3,6),(3,7),(3,8),(4,8),(5,8),(5,7),(5,6),(5,5),(5,4)]]
        sleeve(s,a)
def leg(s,border):
    name='boot'+str(s)
    # Planted outsole. Toebox softens into tongue on the third and fourth rows.
    L=side(s)
    rows=[(746,36,41,32,0),(792,35,40,33,26),(834,33,33,34,48),
          (868,28,28,30,65),(867,38,41,37,75),(883,38,41,35,91),
          (912,36,46,36,118),(928,39,78,40,143),
          (937,45,118,42,169),(950,48,140,42,191),(973,49,148,43,209),
          (991,48,149,42,223),(994,51,153,45,230),(1015,50,152,45,248)]
    prev=border;v=0
    for k,(z,r,f,b,h) in enumerate(rows):
        loop=[]
        for i in range(12):
            a=pi*i/6
            c=cos(a);d=sin(a)
            if k<8:
                x=r*d;y=-c*(f if c>=0 else b)
            else:
                x=r*np.sign(d)*abs(d)**.68*(1.13+.115*c-.095*(1-c**2))
                y=(b-f)*.5-(b+f)*.5*np.sign(c)*abs(c)**.84
            t=z
            if k in [4,5]:t+=-3*c+1.5*d
            if k in [7,8,9]:t+=max(c,0)*[1,0,0][k-7]
            if k in [11,12,13]:
                t-=6*exp(-((y+29)/25)**2)
                if k==13:t=1020 if y<-62 or y>0 else 1009
            if k<=2:y-=max(0,7-k*2)
            x0=54+min(1,max(0,(z-780)/150))*5
            w=blend('leg'+L,'shin'+L,[.16,.47,.83,.98][k] if k<=3 else 1)
            if k>=4:w=blend('shin'+L,'foot'+L,min(1,max(.025,(z-877-y*.19)/76)))
            loop.append(pt((x+x0-.108*y)*s,y+.108*x,t,w))
        if k==0:
            # begin the underside at the forward seam
            # centre the 12-point stocking on the opening
            # meridian nearest the skirt centre faces the opposite leg
            ring=loop[-2:]+loop[:-2]
            join(border,ring,'lining',0 if s==1 else .75,.25 if s==1 else 1,shift=0)
        else:join(prev,loop,name,v,h/257)
        prev=loop;v=h/257
    fan(prev,pt(s*63,-52,1019,'foot'+L),name,v,1)
def sleeve(s,border):
    L=side(s)
    name='puff'+str(s)
    # sleeve cap, tucked under roll, elbow, cuff
    rows=[(121,392,54,58,.21,0,41),(144,400,56,60,.49,0,74),(151,421,49,51,.65,0,96),
          (149,434,37,39,.64,0,113),(169,479,34,35,.55,0,153),
          (179,497,36,36,.55,-1,169),(185,506,33,33,.55,-2,181),
          (217,550,30,32,.52,-6,221),(215,553,39,39,.51,-6,232),
          (237,588,36,37,.46,-10,267),(238,587,24,25,.43,-10,280)]
    prev=border;v=0
    for k,(cx,z,r,d,sn,cy,h) in enumerate(rows):
        loop=[]
        n=12 if k in (0,1) else 10
        for i in range(n):
            a=i*2*pi/n
            b=sin(a)
            fold=(1+(.08*cos(a*5+.7*k))*(k<3))
            x=cx+r*fold*sqrt(1-sn**2)*b
            t=z-r*fold*sn*b
            if k<4:
                x=[113,138,153,151][k]+[16,23,30,30][k]*b
                t=[390,399,420,443][k]-[60,52,38,25][k]*b
                x+=.036*r*cos(5*a+k*.7)*(k<3)
                if b<0:
                    f=(-b)**1.7
                    x+=f*([107,116,123,131][k]-x)
                    t+=f*([442,452,462,471][k]-t)
            else:
                x+=[8,9,8,8,9,7,7][k-4]
                t-=4*(1+b)*.5
                if k==6:t+=2
            y=cy-d*fold*cos(a)
            if k<=3:
                w=blend('chest','arm'+L,[.56,.73,.86,.91][k]+.06*b)
            elif k<=7:w=blend('arm'+L,'fore'+L,[.316,.50,.619,.948][k-4])
            else:w=blend('fore'+L,'hand'+L,[.03,.31,.49][k-8])
            loop.append(pt(s*x,y,t,w))
        join(prev,loop,name,v,h/280)
        v=h/280;prev=loop
    hand(s,prev)
def hand(s,prev):
    start=len(P)
    name='palm'+str(s);L=side(s);w='hand'+L
    v=0;rings=[prev]
    # heel, ball of thumb, scalloped knuckles
    for k,(cx,z,r,d,cy,v1) in enumerate([(250,606,22,29,-13,.31),(257,627,23,36,-15,.67),(261,645,17,35,-16,1)]):
        loop=[]
        for i in range(10):
            # Flatten the two sides towards the knuckle seam
            a=i*pi/5
            x=cx+r*sin(a);y=cy-d*cos(a);t=z-6*sin(a)
            if k==2:
                x=cx+[0,14,17,16,12,0,-13,-15,-16,-15][i]
                y=cy+[-38,-35,-18,0,17,34,17,0,-18,-35][i]
                t=z+[2,1,2,1,-3,-8,0,3,5,4][i]
            if k==1 and i==9: x-=3;y-=4
            loop.append(pt(s*x,y,t,w if k else blend('fore'+L,w,.84)))
        join(prev,loop,name,v,v1,(8,9) if k==1 else ())
        prev=loop;v=v1;rings.append(loop)
    b=[rings[1][8],rings[1][9],rings[1][0],rings[2][0],rings[2][9],rings[2][8]]
    prev=b
    for k,(cx,cy,z,r) in enumerate([(231,-45,634,12),(222,-48,654,10),(223,-48,664,7)]):
        loop=[]
        for i in range(6):
            a=pi*i/3-.43
            loop.append(pt(s*(cx-r*cos(a)*.87),cy-r*sin(a),z-r*cos(a)*.48,w))
        join(prev,loop,'thumb'+str(s),[0,.38,.71][k],[.38,.71,.89][k])
        prev=loop
    fan(prev,pt(s*224,-47,669,w),'thumb'+str(s),.89,1)
    # four rounded fingers grow out of a shared web
    b=rings[3]
    for k in range(4):
        prev=[[b[0],b[1],b[2],b[8],b[9]],[b[2],b[3],b[7],b[8]],[b[3],b[4],b[6],b[7]],[b[4],b[5],b[6]]][k]
        name='digit'+str(s)+str(k)
        cx=[261,262,262,260][k];cy=[-43,-25,-7,10][k];h=[52,59,54,43][k]
        for j,(dx,p,r) in enumerate([(1,.32,9),(-4,.72,8),(-11,.94,6.6)]):
            loop=[]
            for i in range(5):
                a=i*2*pi/5+[0,.9,.9,1.03][k]
                x=cx+dx+r*sin(a)*(1.25 if j==0 else 1)
                t=[647,648,645,640][k]+h*p+r*sin(a)*[0,.31,.6][j]
                y=cy-r*cos(a)*.91+(k-1.5)*p*1.2
                loop.append(pt(s*x,y,t,w))
            join(prev,loop,name,[0,.33,.67][j],[.33,.67,.90][j],shift=0)
            prev=loop
        fan(prev,pt(s*(cx-16),cy+(k-1.5),[647,648,645,640][k]+h,w),name,.9,1,shift=0)
    for i in range(start,len(P)):
        P[i][0]+=s*K*7
