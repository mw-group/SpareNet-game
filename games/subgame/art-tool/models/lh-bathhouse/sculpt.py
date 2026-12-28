"""A continuous lofted subdivision cage. Dimensions and tailoring in millimetres."""
from math import pi,cos,sin,radians,atan2,exp,sqrt,copysign
import numpy as np
import bpy, bmesh
P=[]; W=[]; F=[]; UV=[]; regions=[]
def pt(x,y,z,w):
    w={k:v for k,v in w.items() if v>0.0001}
    P.append((x,y,z)); W.append({k:v/sum(w.values()) for k,v in w.items()})
    return len(P)-1
def ease(a,b,x):
    v=max(0,min(1,(x-a)/(b-a)))
    return v*v*(3-2*v)
def mix(a,b,t):
    return a*(1-t)+b*t
def bias(a,b,t):
    return {a:1-t,b:t}
def G(x):return exp(-x*x)
def spow(x,p):return copysign(abs(x)**p,x)
def face(ids,uv,region):
    F.append(tuple(ids));UV.append(uv);regions.append(region)
def loft(rings,region,rect,steps=None,start=0,skip=None,columns=None):
    n=len(rings[0])
    x,y,w,h=rect
    if steps is None: steps=range(len(rings))
    if columns is None: columns=range(n+1)
    for j,(lo,hi) in enumerate(zip(rings,rings[1:])):
        assert n==len(hi)==len(lo)
        v,b=[y+h*t/steps[-1] for t in steps[j:j+2]]
        for i in range(n):
            l,r=(i+start)%n,(i+start+1)%n
            if skip and skip(l,j):continue
            s,t=[x+w*u/columns[-1] for u in columns[i:i+2]]
            face([lo[l],lo[r],hi[r],hi[l]],[(s,v),(t,v),(t,b),(s,b)],region)
def border(rings,x0,x1,y0,y1):
    n=len(rings[0])
    return ([rings[y0][x%n] for x in range(x0,x1)]+[rings[y][x1%n] for y in range(y0,y1)]
           +[rings[y1][x%n] for x in range(x1,x0,-1)]+[rings[y][x0%n] for y in range(y1,y0,-1)])
def disk(rings,center,region,rect,axis=(0,2),radii=None,center_override=None):
    x,y,w,h=rect
    def uv(i,r):
        if region=="ear":
            t=rings[list(radii).index(r)].index(i)*pi/6-pi*2/3
            return x+w*(1+cos(t)*r)*.5,y+h*(1+sin(t)*r)*.5
        p=np.array(P[i])[list(axis)]-np.array(center_override or P[center])[list(axis)]
        p=p/np.linalg.norm(p)
        return x+w*(1+p[0]*r)*.5,y+h*(1+p[1]*r)*.5
    n=len(rings[0])
    if radii is None: radii=np.linspace(1,1/len(rings),len(rings))
    for j,lo in enumerate(rings):
        for i,p in enumerate(lo):
            k=(i+1)%n
            ids=[p,lo[k]]
            coords=[uv(t,radii[j]) for t in ids]
            if j+1<len(rings):
                ids.extend([rings[j+1][k],rings[j+1][i]])
                coords.extend([uv(t,radii[j+1]) for t in ids[2:]])
            else:
                ids.append(center);coords.append((x+w/2,y+h/2))
            face(ids,coords,region)
def torso():
    # jacket, belt and wrap collar. Open the sides at the armholes.
    rings=[]
    data=[(377,203,128),(400,207,134),(408,233,160),(422,235,161),(464,228,161),
          (520,211,155),(535,201,151),(542,210,161),(559,211,163),(579,210,161),
          (585,201,154),(598,218,167),(617,216,166),(653,206,161),(718,198,159),
          (780,194,157),(846,191,146),(893,185,127),(923,176,104),
          (941,140,89),(950,115,85),(961,93,79),(968,78,72),(979,73,68)]
    for j,(z,a,b) in enumerate(data):
        ring=[]
        for i in range(24):
            t=i*pi/12
            x,y=sin(t),-cos(t)
            phase=sin(3*t+.9)+.6*sin(2*t-.4)
            hem=ease(5,2,j)
            belt=ease(5,7,j)*ease(12,9,j)
            dz=(6*phase+4*x)*belt+(9*(1-abs(y))+3*phase)*hem
            if j in (11,12,13): dz+=phase*(6 if j==13 else 4)
            if j>=18: dz+=-5*abs(x)*ease(22,18,j)
            fold=(cos(8*t+.6+z*.009)*4+sin(5*t-.4-z*.013)*3)
            fold*=.9*ease(5,2,j)+ease(10,12,j)*ease(18,13,j)
            if j>=19 and y<0:dz-= (8 if j<=20 else 5)*G(x/.42)
            # rounded planes at the waist, with a shallow inset alongside the facing
            lap=ease(583,660,z)*ease(965,915,z)*ease(-.2,-.7,y)
            facing=G(((a*x-(z-740)*.49)/36))*lap
            y1=(b+fold+6*facing)*y-5*G((z-580)/210)
            x1=(a+fold)*x-25*x**5*ease(8,12,j)*ease(17,14,j)
            w=bias('hips','chest',ease(490,707,z+dz))
            if j>=21:w=bias('chest','head',[.24,.39,.55][j-21])
            if abs(x)>.84 and 14<=j<=19:
                u=ease(.84,1,abs(x))*(.49 if j==14 else .30 if j==19 else .48)
                w=bias('chest','arm'+('R' if x>0 else 'L'),u)
            ring.append(pt(x1,y1,z+dz,w))
        rings.append(ring)
    loft(rings,'wrap',(6,539,574,243),[0,13,25,31,49,70,76,81,90,98,103,111,120,135,160,184,209,227,239,248,256,266,274,283],6,
         lambda i,j:14<=j<18 and (4<=i<8 or 16<=i<20))
    return rings

def legs(base):
    # Make a saddle between the two inside seams
    saddle=[base[12]]+[pt(0,y,z,{'hips':1}) for y,z in [(71,345),(0,337),(-71,345)]]+[base[0]]
    for s in [1,-1]:
        side='L' if s<0 else 'R'
        a,b='leg'+side,'shin'+side
        rings=[[base[s*i%24] for i in range(13)]+saddle[1:-1]]
        # (height, axis, width, depth, lateral shift, y offset, squareness)
        data=[(349,108,103,119,0,0,.88),(307,113,104,115,0,1,.89),
              (268,115,108,115,0,3,.88),(246,115,109,116,0,3,.89),
              (234,115,105,112,0,3,.91),(224,115,85,93,0,4,.94),
              (209,115,74,81,0,4,1),(205,115,59,62,0,3,1),
              (190,115,54,53,0,2,1),(163,117,52,52,0,4,1),
              (120,119,44,43,0,5,1),(97,119,44,47,0,3,1),
              (82,120,50,72,1,-17,.90),(75,120,57,95,2,-36,.84),
              (59,120,60,103,3,-40,.76),(46,120,58,101,3,-39,.78),
              (43,120,66,113,3,-37,.68),(37,120,68,116,3,-37,.68),
              (21,120,68,116,3,-37,.68),(14.373912476,120,64,112,3,-37,.68)]
        for j,(z,c,rx,ry,dx,dy,e) in enumerate(data):
            ring=[]
            for i in range(16):
                # marry the wide front and back panels to a round leg
                t=mix((i-2)*pi/8,i*pi/12 if i<=12 else pi+(i-12)*pi/4,[.44,.1,0][min(j,2)])
                x=spow(sin(t),e); y=-spow(cos(t),e)
                f=ease(6,2,j)
                fold=f*(3*sin(5*t+z*.026)+4*cos(3*t-z*.025))*ease(-1,0,x)
                dz=(4*x+4*sin(t*3+.3))*ease(7,3,j)
                if j==0: dz-=25*max(0,-x)**2
                if 12<=j<=14:dz+=min(0,y)*[5,7,2][j-12]
                if j<=1:weights=bias('hips',a,ease(399,267,z+dz))
                else:weights=bias(a,b,ease(362,161,z))
                ring.append(pt(s*(c+dx+x*(rx+fold)-y*dx),dy+(ry+fold)*y,z+dz,weights))
            rings.append(ring)
        left=6 if s<0 else 247
        loft(rings,'leg',(left,795,228,223),[0,22,43,62,74,80,90,98,106,115,130,153,165,180,193,201,208,216,220,230,234],14)
        disk([rings[-1]],pt(s*123,-37,data[-1][0],{b:1}),'bottom',(915 if s<0 else 972,919,46,96),(0,1))

def arm(torso,s):
    side='L' if s<0 else 'R'
    a,b,c='arm'+side,'fore'+side,'hand'+side
    # ring index 0 is front, 4 is outside, 8 back and 12 armpit
    border0=border(torso,4,8,14,18) if s==1 else border(torso,16,20,14,18)
    rings=[[border0[(14-i)%16] if s==1 else border0[(6+i)%16] for i in range(16)]]
    # cross-sections sweep outwards over the shoulder and gradually bell
    data=[(186,820,96,94,69),(211,801,96,98,48),(233,772,93,100,34),
          (251,734,94,104,25),(266,693,99,109,22),(271,670,103,112,22),
          (273,658,104,113,22),(273,652,101,110,22),(272,655,91,98,22),
          (267,676,59,61,17),(272,655,54,53,13),(280,621,52,51,12),
          (292,570,45,45,12),(304,514,37,38,12),(313,481,36,37,11),
          (318,474,36,35,9)]
    for j,(x,z,r,d,tilt) in enumerate(data):
        ring=[]
        for i in range(16):
            t=i*pi/8;h=sin(t);l=-cos(t);q=radians(tilt)
            fold=(sin(5*t+j*.19)*4+cos(3*t-1.2)*4)*ease(10,7,j)
            line=(3*sin(2*t+.4)+5*cos(3*t+.5))*ease(10,7,j)
            X=x+cos(q)*(r+fold)*h
            Z=z+sin(q)*(r+fold)*h+line
            if j<=10 and h<0:
                innerX=[191,200,206,210,211,210,210,214,222,232,235][j]
                innerZ=[709,699,684,664,639,625,614,611,618,642,632][j]
                mult=-h
                X=mix(x,innerX,mult)
                Z=mix(z,innerZ,mult)+line*(1-mult)
            if j<4:
                Z+=max(0,h)*[-6,8,9,3][j]
                w=bias('chest',a,[.65,.80,.93,1][j])
            elif j<=12: w=bias(a,b,[.24,.46,.56,.60,.61,.61,.68,.86,1][j-4])
            else: w=bias(b,c,[.04,.17,.38][j-13])
            if j<13:
                fore=[0,.035,.13,.27,.43,.52,.56,.57,.57,.54,.64,.77,.95][j]
                u=ease(.65,-.55,l)
                fore=mix([0,.005,.04,.12,.22,.28,.31,.32,.32,.29,.41,.66,.91][j],fore,u)
                w[a]-=fore-w.get(b,0)
                w[b]=fore
            ring.append(pt(s*X,l*(d+fold)*(1-.13*ease(.1,-.9,l)*ease(11,8,j)),Z,w))
        rings.append(ring)
    loft(rings,'arm',(593 if s<0 else 812,539,205,243),
          [0,29,49,70,94,119,133,141,145,152,173,186,205,233,265,282,292],12)
    return rings[-1]

def hand(wrist,s):
    side='L' if s<0 else 'R'
    a,b='fore'+side,'hand'+side
    # Handle channel runs along local -Y. Index 0 is the base of the palm, 4 outer edge.
    # Four finger pads share their webs and palm. The radial wrist patch is cut out.
    rings=[]
    for j,(y,r) in enumerate([(-57,31),(-52,43),(-43,50),(-31,46),(-18,51),(-5,46),
                              (9,50),(21,44),(34,44),(42,35),(47,27)]):
        ring=[]
        for i in range(16):
            t=i*pi/8
            x=spow(sin(t),.84);z=-spow(cos(t),.84)
            palm=ease(-.3,.7,x+z*.65)
            rad=mix(r,48-(max(abs(y)-27,0)/30)**2*13,palm)
            h=rad*(1.06 if z<0 else .97)
            dz=(5*G((y+12)/43)+2*x)
            w=bias(a,b,ease(486,432,416+z*h+dz))
            ring.append(pt(s*(326+x*rad+z*2),y,421+z*h*.94+dz,w))
        rings.append(ring)
    # wrist cutout 4x4, thumb from inner palm
    hole=border(rings,6,10,3,7)
    top=[hole[(2-i)%16] for i in range(16)]
    # Locate a regular rim on the knuckles
    for i,k in enumerate(top):
        t=i*pi/8
        P[k]=(s*(322+37*sin(t)),-4-30*cos(t),465-3*abs(cos(t)))
        W[k]=bias(a,b,.76)
    left=488 if s<0 else 701
    loft([wrist,top],'wrist',(left,990,201,28),start=12)
    # Inner bore and rolled knuckle edges join the front end to the back
    for y,r in ([(48,17),(41,14),(-49,14),(-57,17)] if s<0 else [(48,17),(-58,18)]):
        rings.append([pt(s*(322+r*sin(i*pi/8)),y,421-r*cos(i*pi/8),{b:1}) for i in range(16)])
    if s>0:
        disk([rings[-1]],pt(322,-55,422,{b:1}),'fist',(703,946,58,30))
        disk([rings[-2]],pt(322,45,421,{b:1}),'fist',(774,946,58,30))
        loft(rings[-1:]+rings[:1],'fist',(left,795,201,10),start=4)
    loft(rings+[rings[0]] if s<0 else rings[:-1],'fist',(left,795 if s<0 else 805,201,182 if s<0 else 130),[0,13,24,38,51,64,78,90,101,113,125,137,146,172,182,194][:(16 if s<0 else 12)],4,
         lambda i,j: (6<=i<10 and 3<=j<7) or (10<=i<13 and 1<=j<4))
    # thumb sweeps over the index finger
    thumb=[border(rings,10,13,1,4)]
    for j,(x,y,z,rx,ry) in enumerate([(274,-43,433,20,24),(265,-51,421,17,21),(265,-57,407,15,18),(269,-61,396,12,14)]):
        ring=[]
        for i in range(12):
            t=-i*pi/6-pi/4
            ring.append(pt(s*(x+rx*cos(t)*[-.29,-.68,-.97,-.96][j]),y+ry*sin(t),z+rx*cos(t)*[.91,.63,.19,-.23][j],{b:1}))
        thumb.append(ring)
    # orient the sections to follow the web
    loft(thumb,'thumb',(914,795 if s<0 else 857,75,49),start=6)
    disk([thumb[-1]],pt(s*275,-64,390,{b:1}),'thumbtip',(998,795 if s<0 else 857,20,26),(0,1))

def build(obj):
    tor=torso()
    legs(tor[0])
    for s in [-1,1]: hand(arm(tor,s),s)
    if 'head' in globals():head(tor[-1])
    ids=sorted(set(i for f in F for i in f)); order={i:j for j,i in enumerate(ids)}
    me=bpy.data.meshes.new('soft')
    me.from_pydata([P[i] for i in ids],[],[[order[i] for i in f] for f in F])
    me.update()
    uv=me.uv_layers.new(name='Paint')
    for poly,c in zip(me.polygons,UV):
        for i,t in zip(poly.loop_indices,c):uv.data[i].uv=(t[0]/1024,t[1]/1024)
    bm=bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    print('Nonmanifold',sum(1 for e in bm.edges if not e.is_manifold))
    for _ in range(3):
        # relax the angular changes at the shoulder sockets, wrist and hair crown
        relax={}
        for p in bm.verts:
            x,y,z=p.co
            zones=set(regions[f.index] for f in p.link_faces)
            fac=0
            if 'arm' in zones and z>730:fac=.46
            if 'arm' in zones and z>853:fac=.57
            if 'hair' in zones and z>1250 and z<1394 and len(zones)==1:fac=.26
            if 'ear' in zones and 'face' in zones:fac=.35
            if 'wrist' in zones or 'thumb' in zones:fac=.33
            if zones=={'face'} and y<-142 and 985<=z<=1070:fac=.19
            if zones=={'fist'} and z>437:fac=.15
            if fac:
                relax[p]=p.co.lerp(sum((e.other_vert(p).co for e in p.link_edges),p.co*0)/len(p.link_edges),fac)
        for p,co in relax.items():p.co=co
    bm.to_mesh(me);bm.free()
    me.update()
    me.calc_loop_triangles()
    print('vertices',len(ids),'tris',len(me.loop_triangles),'vol',sum(p.area for p in me.polygons))
    names=[g.name for g in obj.vertex_groups]
    obj.data=me
    for name in names:
        if name not in obj.vertex_groups:obj.vertex_groups.new(name=name)
    weights=np.array([[W[i].get(name,0) for name in names] for i in ids])
    # Relax joint blends across the underarm and hip, keeping the outer cuffs firm
    a,b=np.array([e.vertices[:] for e in me.edges]).T
    u=np.r_[a,b];v=np.r_[b,a]
    xyz=np.array([P[i] for i in ids])
    x,y,z=xyz.T
    fac=np.where(((z>640)&(z<933)&(abs(x)>140)),np.where((abs(x)<240)&(z>675),.62,.2),0)
    fac=np.where(((z>294)&(z<388)&(abs(x)<225)),.48,fac)
    for _ in range(3):
        dst=np.zeros_like(weights)
        np.add.at(dst,u,weights[v])
        weights+=fac[:,None]*(dst/np.bincount(u)[:,None]-weights)
    for v,row in enumerate(weights):
        row[row.argsort()[:-4]]=0
        row[row<.001]=0
        row/=row.sum()
        for i in np.where(row>0)[0]:
            obj.vertex_groups[names[i]].add([v],row[i],'REPLACE')
    for f in me.polygons: f.use_smooth=True
    for v in me.vertices:v.co*=.001
    me.update()

def change(lo,hi,region,rect,columns=None):
    x,y,w,h=rect
    coord=lambda f:f if columns is None else np.interp(f,np.linspace(0,1,len(columns)),columns)/columns[-1]
    i=j=0
    while i<len(lo) or j<len(hi):
        a,b=(i+1)/len(lo),(j+1)/len(hi)
        ids=[lo[i%len(lo)]]
        uvs=[(x+w*coord(i/len(lo)),y)]
        if a<=b:
            i+=1;ids.append(lo[i%len(lo)]);uvs.append((x+w*coord(a),y))
        if b<=a:
            ids.append(hi[(j+1)%len(hi)]);uvs.append((x+w*coord(b),y+h))
        ids.append(hi[j%len(hi)]);uvs.append((x+w*coord(j/len(hi)),y+h))
        if b<=a:j+=1
        face(ids,uvs,region)

def head(neck):
    # cheeks, jaw and forehead
    hd={'head':1}
    data=[(985,104,117,-14),(997,137,150,-11),(1019,168,173,-6),(1046,188,190,0),
          (1074,201,200,2),(1099,208,205,3),(1114,211,208,4),(1131,212,208,5),
          (1160,211,205,6),(1196,209,201,8),(1231,204,194,10)]
    # clock around the fringe starting above the nose
    hairline=[1268,1248,1284,1275,1262,1247,1240,1168,1187,1188,1175,1108,1068,1044,1040,1021,1025,1020,1016,
              1022,1028,1033,1033,1048,1078,1108,1174,1189,1185,1166,1233,1247,1251,1274,1284,1280]
    drop=[1226,1205,1267,1265,1237,1223,1225,1157,1184,1188,1173,1104,1065,1040,1030,1018,1017,1017,1012,
          1019,1020,1020,1026,1048,1078,1108,1171,1189,1185,1153,1222,1224,1237,1260,1273,1251]
    rings=[]
    for j,(z,Ra,Rb,cy) in enumerate(data):
        ring=[]
        for i in range(36):
            a,b=Ra,Rb; k=min(i,36-i)
            deg=(0,5,12,21,31,42,54,65,78)[k] if k<9 else k*10
            t=radians(deg)*(1 if i<=18 else -1)
            x=sin(t);y=-cos(t)
            changeZ=min(0,hairline[i]-1231)
            q=ease(4,10,j) if k<11 else j/10
            if k>=11:q=(z-985)/246
            Z=z+changeZ*q
            if j==10:Z=hairline[i]
            if k in (7,8,9,10) and j<10:
                Z=z+min(0,(hairline[i]-z-(10-j)*9))*(j>=8)
            
            if k>=11:
                # low nape follows the jaw
                rt=ease(10,13,k)
                a=mix(a,np.interp(Z,[985,1010,1050,1100,1160],[104,158,190,209,211]),rt)
                b=mix(b,np.interp(Z,[985,1010,1050,1100,1160],[117,160,192,206,212]),rt)
            X=a*x
            Y=b*y+cy
            if k>=12:
                # stretch the buried nape rows between neck and hairline
                height=hairline[i]-985
                amount=ease(72,31,height)
                Z=mix(Z,985+height*j/10,amount)
                Y=mix(Y,104+5.5*j,amount)
                X=mix(X,(104+5.6*j)*x,amount)
                Y-=abs(X)*.13*amount
            if k<=7:
                Y-=6*G((abs(X)-109)/59)*G((Z-1100)/46)
                Y+=6*G((abs(X)-79)/34)*G((Z-1155)/42)
                Y-=G(X/19)*G((Z-1115)/20)*18
                Y+=G(X/59)*G((Z-1059)/29)*5
            ring.append(pt(X,Y,Z,bias('chest','head',[.68,.80,.91,.98,1][min(j,4)])))
        rings.append(ring)
    col=[0,22,51,83,118,155,193,226,253,269,280,287,295,302,309,316,323,330,338]
    change(neck[12:]+neck[:12],rings[0][18:]+rings[0][:18],'chin',(6,6,677,14),[338-c for c in col[::-1]]+[338+c for c in col[1:]])
    steps=[0,24,56,90,120,150,172,194,232,270,308]
    loft(rings,'face',(6,20,677,313),steps,18,lambda i,j:4<=j<8 and i in (8,9,26,27),
           [338-c for c in col[::-1]]+[338+c for c in col[1:]])
    for s in [-1,1]:
        ring=border(rings,8 if s==1 else 26,10 if s==1 else 28,4,8)
        if s<0:ring=ring[2::-1]+ring[:2:-1]
        ear=[ring]
        # rim and concha
        for j,(w,h,depth) in enumerate([(32,55,8),(33,52,24),(21,33,31),(13,20,23)]):
            loop=[]
            for i in range(12):
                t=radians(i*30-120)
                u=w*cos(t)*(1+.15*sin(t))+7*sin(t)
                v=h*sin(t)
                loop.append(pt(s*(220+u*.79+depth*.54),u*.47-depth*.85,v+1119,hd))
            ear.append(loop)
        disk(ear,pt(s*227,-18,1118,hd),'ear',(857 if s<0 else 942,186,76,144),(1,2),[1,.78,.64,.45,.3],(220,0,1119))
    # Single sculpted cap, from scalloped locks through the crown to the towel.
    cap=[rings[-1]]
    for j in range(8):
        row=[]
        for i in range(36):
            a,b=Ra,Rb; k=min(i,36-i)
            x,y,z=P[rings[-1][i]]
            t=atan2(x,10-y)
            f=ease(8,4,k)
            base=drop[i]
            L=[0,.058,.17,.33,.53,.72,.88,1][j]
            Z=mix(base,1399,L)
            if k<7:
                Z=mix(Z,[base,base+18,base+49,1316+(base-1224)*.32,1350+(base-1224)*.18,1373,1390,1399][j],f)
            if j==0:Z+=ease(6,9,k)*5
            shift=sin(L*pi)*(.15*sin(t*2-.42)+.15)
            if k<=6:
                shift=mix(shift,[-.12,-.19,-.12,-.18,-.23,-.16,.04][k]*sin(L*pi*.96)* (1 if i<18 else -1),f)
            if i in (0,35,34,33,32,31):shift=[-.19,-.185,-.135,-.06,.04,.095][-i%36]*sin(L*pi*.95)
            groove=cos(2.094*(i-.5))
            if i in (2,6,31,34):groove=-1.55
            if i in (0,1,4,32):groove=1
            if i==35:groove=.4
            if j<2:
                r=sqrt(x*x+(y-10)**2)+(14 if j==0 else 24)+f*9+groove*(3+j*2)
                if k>10:r-=6
            else:
                r=np.interp(Z,[990,1050,1120,1190,1250,1290,1320,1350,1377,1392,1399],
                          [134,199,229,238,235,222,215,194,165,140,106])
                r+=(7*groove+f*11)*ease(1396,1300,Z)
            if i in (35,0,1,2,3,4,5,31,32,33,34):
                # asymmetrical sweep along the tapered ends of the fringe
                shift+=({35:-.021,0:.012,1:.077,2:.076,3:.04,4:.09,5:.055,31:-.077,32:-.042,33:-.015,34:-.018})[i]*ease(.56,0,L)
            if k>=7:
                shift-=.19*sin(L*pi)*sin(t)*ease(10,16,k)
            X=r*sin(t+shift)
            Y=10-r*cos(t+shift)
            if j>=6:
                X=mix(X,(144 if j==6 else 99)*spow(sin(t),.72),.9)
                Y=mix(Y,(134 if j==6 else 77)*-spow(cos(t),.72),.94)
            row.append(pt(X,Y,Z,hd))
        cap.append(row)
    # rounded crown flow
    for j in range(2,8):
        for i,p in enumerate(cap[j]):
            X,Y,Z=P[p]
            radial=sqrt(X**2+(Y-9)**2)
            R=np.interp(Z,[1000,1090,1170,1230,1270,1310,1340,1360,1380,1390,1399],[146,209,233,236,232,221,209,195,169,148,96])
            ratio=mix(1,R/radial,.64*ease(1080,1260,Z))
            P[p]=(X*ratio,(Y-9)*ratio+9,Z)
    extra=[]
    for i,p in enumerate(cap[4]):
        a,b,c,d=(np.array(P[row[i]]) for row in cap[3:7])
        extra.append(pt(*((b+c)*.55-(a+d)*.05),hd))
    cap.insert(5,extra)
    loft(cap,'hair',(6,345,1012,181),[0,17,35,61,91,108,125,154,172,184],18)
    towel(cap[-1])
def towel(base):
    hd={'head':1}
    rings=[]
    for j,(w,d,z) in enumerate([(129,89,1403),(139,98,1414),(139,98,1427),(132,92,1436),
                                  (124,86,1439),(133,91,1445),(134,92,1459),(128,88,1469),(116,78,1474)]):
        ring=[]
        for i in range(20):
            t=i*pi/10
            X=w*spow(sin(t),.53)-j*.55
            Y=-d*spow(cos(t),.53)+j*1.15
            Z=z+(1.9*sin(t*3+.4)-1.3*cos(2*t))*(0 if j==8 else 1)
            ring.append(pt(X,Y,Z,hd))
        rings.append(ring)
    change(base[18:]+base[:18],rings[0][10:]+rings[0][:10],'cloth',(695,6,323,18))
    loft(rings,'cloth',(695,24,323,149),[0,14,27,39,47,58,74,87,99],10)
    disk([rings[-1]],pt(-4,8,1474,hd),'cloth',(695,186,150,143),(0,1))
