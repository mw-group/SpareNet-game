"""Run with node blender.mjs make.py.  Construction dimensions in drawing space."""
import sys,os,math,struct,json,collections
from math import pi,sin,cos,exp,sqrt,radians,atan2
import bpy,bmesh,numpy as np
from mathutils import Matrix,Vector,Quaternion
D=os.path.dirname(os.path.abspath(__file__))
os.chdir(D)
os.makedirs("tmp",exist_ok=True)
os.makedirs("out",exist_ok=True)
sys.path.insert(0,D)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=30
scene.view_settings.view_transform='Standard'
scene.view_settings.look='None'
S=1.32/975
def xyz(x,d,h):
    return (x*S,d*S,(992-h)*S)
P=[]; F=[]; uv=[]; zones=[]; groups=[]; tags=[]
area={
 'head':(6,6,568,317,12),
 'trunk':(6,332,568,752,4),
 'arm1':(583,581,793,1018,7),
 'arm-1':(808,581,1018,1018,7),
 'leg1':(583,6,793,566,9),
 'leg-1':(808,6,1018,566,9),
 'ear1':(214,768,316,909,5),
 'ear-1':(330,768,432,909,5),
 'thumb1':(447,768,568,883,4),
 'thumb-1':(447,897,568,1018,4),
 'sole1':(6,768,97,1018,0),
 'sole-1':(111,768,202,1018,0),
 'crown':(216,923,430,1018,0)
}
def vtx(p,group='head',tag=''):
    i=len(P); P.append(p);groups.append(group);tags.append(tag);return i
def face(zone,ids,tex):
    F.append(tuple(ids));uv.append(tex);zones.append(zone)
def uvpt(z,u,v):
    a,b,c,d,_=area[z];return a+(c-a)*u,b+(d-b)*v
def strip(z,A,B,h,k):
    # Rows can change density at the neck.
    n=len(A); m=len(B)
    o=area[z][4]
    if z=='head' and m==16:q=8
    else:q=o
    i=j=0
    while i<n or j<m:
        l=(i+1)*m;r=(j+1)*n
        a=(i+o)%n;b=(j+q)%m
        L=[A[a],B[b]];U=[uvpt(z,i/n,h),uvpt(z,j/m,k)]
        if r<=l:
            j+=1;L.append(B[(j+q)%m]);U.append(uvpt(z,j/m,k))
        if l<=r:
            i+=1;L.append(A[(i+o)%n]);U.append(uvpt(z,i/n,h))
        if None not in L: face(z,L,U)
def cap(z,R,p,h):
    n=len(R);o=area[z][4]
    for i in range(n):
        face(z,[R[(i+o)%n],p,R[(i+o+1)%n]],[uvpt(z,i/n,h),uvpt(z,(i+.5)/n,1),uvpt(z,(i+1)/n,h)])
def flat_cap(z,R,p):
    g=[P[i] for i in R+[p]]
    lo=np.min(g,axis=0);hi=np.max(g,axis=0)
    def coord(i):
        x,y,_=(np.array(P[i])-lo)/(hi-lo+1e-10)
        return uvpt(z,x,y)
    for i,b in enumerate(R):
        f=[R[i-1],p,b]
        face(z,f,list(map(coord,f)))
def soft(x):return min(1,max(0,x))
def bell(x,w):return exp(-(x/w)**2)
def signed(x,p):return math.copysign(abs(x)**p,x)
def row_uv(ts):
    return [t/ts[-1] for t in ts]

# Face loops. Nose bridge, cheek and underside of the jaw are drawn in profile.
# portrait row, radius, front profile at center, profile near tear duct, side, rear.
H=[
 (164,189,925,922,752,651),(199,310,979,976,750,606),
 (245,396,991,986,749,551),(277,426,990,984,744,534),
 (308,437,981,974,742,519),(352,455,978,977,737,507),
 (387,462,982,984,734,503),(420,454,982,974,731,504),
 (453,432,992,969,727,512),(491,364,1026,983,726,527),
 (522,340,1008,981,722,544),(548,326,1009,992,723,559),
 (577,310,1002,990,729,580),(606,291,986,977,737,602),
 (644,242,987,977,752,628),(674,154,957,950,763,651),
 (685,116,875,873,764,662)]
# diameter in reference units
hu=row_uv([0,36,83,120,155,190,226,258,292,335,369,396,427,455,501,548,596,629])
head=[]
for j,(h,wd,f,f1,side,back) in enumerate(H):
    R=[]
    for i in range(24):
        s=1 if i<=12 else -1
        k=min(i,24-i);a=i*pi/12
        if j in (9,10,11) and k==6:
            R.append(None);continue
        rx=wd/2
        fx=[0,.193,.419,.657,.846,.96,1,.967,.86,.702,.49,.258,0][k]
        x=s*rx*fx
        if k<=6:
            g=[1,1,.91,.80,.60,.34,0][k]
            y=[f,f1][k] if k<=1 else side+g*(f1-side)
            if j>=7 and j<=13 and k in (2,3,4):
                y+=([0,0,0,8,6][k] + (8 if j in (8,9,10) else 0))
            if j>=14 and k>=2:y-=max(0,j-14)*10*sin(a*s)
        else:y=side-(side-back)*sin((k-6)*pi/12)
        t=h
        if j<=9:
            # Sweep crest away from the part, deeply undercut over the left temple.
            roll=bell((x+105)/86,1)*bell(h-276,78)*max(0,cos(a))
            part=bell(x-95,45)*bell(h-239,70)*max(0,cos(a))
            y+=21*roll-23*part
            t+=32*roll+22*part+14*sin(3*a+.5)*bell(h-285,134)
            x+=(-12*bell(h-214,58)+s*(8*sin(a*5+h*.03)+11*cos(h*.046+a*2))*bell(h-330,113))*(.45+fx*.55)
            y+=10*sin(4*a+.025*h)*bell(h-312,159)*cos(a)
            t+=10*bell(h-416,52)*cos(a*3)
            if j==0:t+=8*fx
            if j in (4,5,6): x+=s*bell(h-320,61)*fx**3*(6 if s<0 else 4)
            if j==9 and k==0:y-=5
        if j>=8:
            # Ear socket and nape
            if k in [5,6,7] and j<=12:
                if k==5:y=774+(0 if j>=9 else 17)
                if k==7:y=674
                x=s*([170,182,169] if j==8 else [155-(j-9)*4,157-(j-9)*5,159-(j-9)*2])[k-5]
                t+=(-12 if j==8 else -7)
            if k>6:t-=soft((j-10)/5)*(h-638)*soft((k-6)/3)
            if j>=13:t-=soft((j-12)/3)*soft(k/6)*23
        if j==16:
            t=686-16*soft(k/6)
            x=108*sin(a);y=758+106*cos(a)
        if j==14:
            t+=soft((k-5)/3)*10
        if j==15:
            t-=7*fx
            if k>=3:
                # rounded mandibular angle continuing into nape
                x=s*(77*fx+28*sin(k*pi/12))
                y-=7*sin(k*pi/12)
                t=648+8*bell(k-3,1.9)
            if k<3:t-=5
        # slightly forward of the breastbone
        R.append(vtx((x*.280,(760-y)*.291-7,17+(t-144)*.279),'head','face'))
    if j:strip('head',head[-1],R,hu[j-1],hu[j])
    head.append(R)
flat_cap('crown',head[0],vtx((0,-13,17)))
for s in (1,-1):
    z='ear'+str(s)
    root=[head[j][k*s%24] for j,k in [(8,6),(8,5),(9,5),(10,5),(11,5),(12,5),(12,6),(12,7),(11,7),(10,7),(9,7),(8,7)]]
    Q=root
    for j in range(2):
        R=[]
        for i in range(12):
            a=i*pi/6;size=[1,.84][j]
            ht=508-size*(58*cos(a)+7*sin(a))
            d=728+size*(44*sin(a)+13*cos(a))
            x=([187,205][j]-15*sin(a)+7*cos(a))
            R.append(vtx((s*.28*x,(760-d)*.291-7,17+(ht-144)*.279),'head','ear'))
        strip(z,Q,R,[0,.29][j],[.29,.49][j]);Q=R
    cap(z,Q,vtx((s*53,2,118),'head','ear'),.49)
# neck, shoulder mantle, blouse with gathers, belt, seat and inseam
torso=[
 (173,30,32,-6),(182,31,33,-4),(194,52,50,-2),(215,99,69,1),
 (244,87,77,2),(286,81,82,3),(341,80,76,4),
 (365,85,75,3),(384,91,79,2),(394,83,73,2),
 (400,72,64,1),(419,74,66,0),(460,88,76,1),
 (499,94,83,2),(521,95,81,2)]
tu=row_uv([0,18,46,92,132,172,231,259,282,296,309,331,371,411,438])
body=[]
for j,(h,w,d,cy) in enumerate(torso):
    R=[]
    for i in range(16):
        k=min(i,16-i);s=1 if i<=8 else -1;a=i*pi/8
        x=w*signed(sin(a),.90);y=cy-d*cos(a);t=h
        if j in (4,5) and k==4:
            R.append(None);continue
        if j==2:
            t+=9*max(0,cos(a))**3-8*min(0,cos(a))**2
        if j==3:
            t+=11*cos(a)**2-8*max(0,-cos(a));x*=1-.04*cos(a)**2
            if k in (3,5):x=s*85;y=1+(k-4)*34;t+=4
        if j in (4,5) and k in (3,5):
            x=s*(77 if j==4 else 72);y=cy+(k-4)*[42,43][j-4]
        if j==6 and k in (3,4,5):
            x=s*(74 if k==4 else 70);y=cy+(k-4)*34
            t-=19+10*(k==4)
        if 4<=j<=6:
            y-=max(0,cos(a))**20*[3,10,6][j-4]
            y+=max(0,-cos(a))**4*(5 if j<6 else -5)
        if j==5 and k==0:t+=1
        if j==6 and k==0:y-=3
        if 6<=j<=9:
            r=3.8*sin(5*a+.75*j)+3.5*sin(7*a-.81*j)
            x+=r*sin(a)*.62;y-=r*cos(a)
            t+=5*sin(5*a-.55*j)+3*cos(a*3+.45*j)
        if j==10 or j==11:
            t+=3*cos(a)
        if j>=12:
            y+=3*sin(4*a)*sin(a)
            if k==8:y-=5*(j-12)
            if j==14:
                if k in (0,8):y= -45 if k==0 else 46;t=546
                if k in (1,7):x=s*26;y=-66 if k==1 else 70;t=533
        R.append(vtx((x,y,t),'trunk','body'+str(j)))
    if j:strip('trunk',body[-1],R,tu[j-1],tu[j])
    else:strip('head',head[-1],R,hu[-2],1)
    body.append(R)
# Redistribute the back edges into a folded lip, terminating at the armholes.
def backfold():
    corner={}
    for idx in range(len(F)-1,-1,-1):
        f=F[idx]
        if any(body[5][i] in f for i in (6,7,8,9,10)) and any(body[6][i] in f for i in (6,7,8,9,10)):
            F.pop(idx);uv.pop(idx);zones.pop(idx)
    z='trunk'
    for i in range(5,12):
        corner[i]=[(body[5][i],uvpt(z,(i-4)/16,tu[5]))]
        if i not in (5,11):
            for a,b in ((.35,7),(.53,-2)):
                p=np.array(P[body[5][i]]);q=np.array(P[body[6][i]])
                m=p+(q-p)*a
                m[1]+=b
                corner[i].append((vtx(tuple(m),'trunk','backfold'),uvpt(z,(i-4)/16,(172+a*59)/438)))
        corner[i].append((body[6][i],uvpt(z,(i-4)/16,tu[6])))
    def patch(*points):
        ids,chart=zip(*(corner[i][j] for i,j in points))
        face(z,ids,chart)
    for i in range(6,10):
        for k in range(3):patch((i,k),(i,k+1),(i+1,k+1),(i+1,k))
    for b,i in ((5,6),(11,10)):
        patch((b,0),(i,0),(i,1))
        patch((b,0),(i,1),(i,2),(b,1))
        patch((b,1),(i,2),(i,3))
backfold()
# Sleeves. Angle between shoulder and arm resolves through one continuous armhole.
sleeve=[
# height,x,y,radius x,radius y, obliquity
 (271,99,3,25,41,48),(301,105,5,24,40,30),(338,110,9,27,40,14),
 (362,113,10,26,37,5),(380,118,7,31,40,0),(400,120,3,34,38,0),
 (416,121,-2,29,34,-4),(436,124,-8,34,38,-6),(453,125,-12,34,38,-5),
 (467,126,-15,29,31,-5),(474,126,-16,22,24,-4),(502,127,-20,22,24,-3),
 (507,127,-21,16,18,-2),(522,129,-24,16,20,-2),
 (538,131,-25,17,24,1),(553,132,-25,17,24,1),
 (567,131,-26,15,22,2),(577,126,-27,12,19,3),(585,123,-29,8,16,1)]
au=row_uv([0,35,73,111,140,163,189,208,234,255,272,288,321,335,354,371,388,403,416,427,437])
for s in (1,-1):
    z='arm'+str(s)
    Q=[body[j][k*s%16] for j,k in [(5,3),(4,3),(3,3),(3,4),(3,5),(4,5),(5,5),(6,5),(6,4),(6,3)]]
    rings=[]
    for j,(h,cx,cy,w,d,tilt) in enumerate(sleeve):
        R=[]
        for i in range(10):
            a=i*pi/5
            if j==14 and i==9:R.append(None);continue
            r=0;t=h-tilt*sin(a)
            if 2<=j<=9:
                r=3.3*sin(3*a+.91*j+s)+2.2*cos(5*a+.66*j)
                if j==3 or j==6:r-=4*max(0,cos(a))
                t+=5*cos(2*a-.72*j+s)+3.7*cos(a+.55*j)
            x=cx+(w+r)*sin(a)+11*bell(j-4.5,3.3)+3*bell(j-14,5);y=cy-(d+r)*cos(a)
            if j==0:
                # Roll down from the shoulder cap
                x=[98,111,118,118,111,98,85,80,80,84][i]
                t=[277,245,227,228,245,277,307,319,321,307][i]
            if j==1:x+=3*sin(a);t+=3+3*max(0,-sin(a))
            if j>=13:
                x+=3*cos(a)
                if j>=16:
                    t-=4*max(-cos(a),0)+1.5*sin(a)
                    x-=max(0,cos(a))*3
                if i in (0,8) and 13<=j<=15:
                    x=cx+(1 if i==0 else -15);y=cy+(-22 if i==0 else -3)
                if i==9 and j in (13,15):
                    x=cx-10;y=cy-16
                if j>=16:
                    x-=1.42*(j-15)
                    t+=1.3*cos(a)
                    if j==17:t+=4*sin(a)
                    if j==18:
                        y=cy-16.9*cos(a)
                        t+=5.0*sin(a)+.3*cos(a)
            R.append(vtx((s*x,y,t),z,'sleeve'+str(j)))
        if j==1:
            # ease over the sleeve head
            E=[]
            for i in range(10):
                a=pi*i/5
                m=np.array(P[R[i]])*.39+np.array(P[Q[i]])*.61
                m[0]+=s*max(0,sin(a))**2*4.3
                m[1]-=1.7*cos(a)
                m[2]-=max(0,sin(a))*4
                E.append(vtx(tuple(m),z,'sleevecap'))
            strip(z,Q,E,au[j],51/437)
            strip(z,E,R,51/437,au[j+1])
        else:strip(z,Q,R,au[j],au[j+1])
        Q=R;rings.append(R)
    cap(z,Q,vtx((s*118,-32,592),z,'finger'),au[-2])
    zn='thumb'+str(s)
    Q=[rings[j][i] for j,i in ((13,9),(13,0),(14,0),(15,0),(15,9),(15,8),(14,8),(13,8))]
    for j,(cx,cy,h,w) in enumerate([(112,-45,544,9),(108,-47,561,7.5)]):
        R=[]
        for i in range(8):
            a=i*pi/4
            x=cx+w*(.68*sin(a)-.56*cos(a))
            y=cy+w*(-.73*sin(a)-.42*cos(a))
            t=h+w*(-.73*cos(a))
            R.append(vtx((s*x,y,t),z,'thumb'))
        strip(zn,Q,R,[0,.39][j],[.39,.72][j]);Q=R
    cap(zn,Q,vtx((s*108,-48,569),z,'thumb'),.72)
# shorts, knee, socks and continuous boot
bridge=[vtx((0,y,h),'trunk','bridge') for y,h in [(-16,552),(16,552)]]
leg=[
 (557,50,2,47,70),(600,51,2,46,64),(618,52,2,46,62),
 (625,52,2,49,65),(643,52,2,49,64),(651,52,2,35,43),
 (665,52,1,33,39),(688,53,-3,32,36),(709,54,-1,29,34),
 (735,55,3,29,35),(742,55,4,32,37),(767,56,6,33,39),
 (793,56,7,31,38),(839,57,6,25,30),(883,57,3,20,24),
 (904,57,1,22,26),(918,57,0,21,26),
 (925,57,-3,27,31),(937,57,-16,31,49),
 (952,57,-38,33,71),(962,57,-41,35,79),(975,57,-41,35,79),
 (981,57,-41,37,81),(990,57,-41,36,80)]
lu=row_uv([0,32,78,98,110,131,148,166,191,213,241,251,276,303,350,398,419,434,450,477,517,534,548,556,566])
for s in (1,-1):
    z='leg'+str(s)
    Q=[body[-1][i*s%16] for i in range(9)]+bridge[::-1]
    # 8 outside sectors, three beneath the crotch
    n=11
    for j,(h,cx,cy,w,d) in enumerate(leg):
        R=[]
        for i in range(n):
            # split ring initially offset by two sectors
            a=2*pi*(i-1.25)/n
            if j==0:a=2*pi*(i-1.37)/n
            t=h
            x=cx+w*sin(a);y=cy-d*cos(a)
            if j<5:
                t+=1.6*sin(a+.5)+1.5*sin(3*a+s)
                y+=2.8*sin(4*a+s)
                if j<2 and i in (9,10):x+=2
            elif j<10:
                y-=2*max(0,cos(a))**4
                x+=1.7*sin(2*a+.4*j)
            elif j<17:
                t+=1.5*cos(a)+1.2*sin(2*a)
            if j>=16:
                c=cos(a)
                y=cy-d*signed(c,.80)
                if j<=18:t-=max(0,c)**3*[6,10,10][j-16]
                if j>=18:
                    if j>=19:t+=max(0,-c)*[5,2,0,0,0][j-19]
                    if j==19:t+=4*max(0,c)**3-7*bell(y+48,23)
                    if j==20:t+=1.6*max(0,c)**2
                    if j==21:t-=.7*max(0,c)**3
                    if j==23:t=992-3*max(0,c)**5-3*bell(y+8,22)
                xx=w*signed(sin(a),.86)*(.93+.14*c)
                x=cx+xx-.113*y
            R.append(vtx((s*x,y,t),z,'leg'+str(j)))
        if j==5:
            # Turn the wool under at the shorts hem.
            M=[]
            for i in range(n):
                p,q=[np.array(P[g[i]]) for g in [Q,R]]
                m=.74*p+.26*q
                m[2]+=4.5
                M.append(vtx(tuple(m),z,'turnup'))
            strip(z,Q,M,lu[j],138/566)
            strip(z,M,R,138/566,lu[j+1])
        elif j==19:
            mid=[]
            for i in range(n):
                a=2*pi*(i-1.25)/n
                p,q=[np.array(P[g[i]]) for g in [Q,R]]
                m=p+.52*(q-p)
                m[0]+=s*1.7*sin(a)
                m[1]+=5*max(0,cos(a))**4
                m[2]-=4*max(0,cos(a))**2
                mid.append(vtx(tuple(m),z,'instep'))
            strip(z,Q,mid,lu[j],495/566)
            strip(z,mid,R,495/566,lu[j+1])
        else:strip(z,Q,R,lu[j],lu[j+1])
        Q=R
    flat_cap('sole'+str(s),Q,vtx((s*61,-36,992),z,'sole'))
print('Tally',len(P),len(F),sum(len(f)-2 for f in F),flush=True)
# create final surface with the authored UV corners
mesh=bpy.data.meshes.new('body')
mesh.from_pydata([xyz(*p) for p in P],[],F)
mesh.update()
obj=bpy.data.objects.new('body',mesh);scene.collection.objects.link(obj)
bpy.context.view_layer.objects.active=obj;obj.select_set(True)
tex=mesh.uv_layers.new(name='Colour')
for poly,data in zip(mesh.polygons,uv):
    poly.use_smooth=True
    for li,(u,v) in zip(poly.loop_indices,data):
        tex.data[li].uv=(u/1024,1-v/1024)
bm=bmesh.new();bm.from_mesh(mesh)
print('Non manifold',len([e for e in bm.edges if not e.is_manifold]))
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
# Choose diagonals once so the surface used for painting is the surface in the file.
bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
bm.to_mesh(mesh);bm.free()
mesh.update()
def check_geom(pos):
    from mathutils.bvhtree import BVHTree
    faces=[tuple(p.vertices) for p in mesh.polygons]
    tree=BVHTree.FromPolygons(pos,faces,all_triangles=True)
    err=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(faces[i])&set(faces[j])]
    def lab(i):
        return '/'.join(str(k)+'-'+tags[k] for k in faces[i])
    print('Crossings',len(err),[(lab(i),lab(j)) for i,j in err[:40]])
    return len(err)
check_geom([v.co for v in mesh.vertices])
print('Bounds',np.array(P).min(axis=0),np.array(P).max(axis=0))
bpy.context.view_layer.update()
for mod in ['paint','action','glb','render']:
    exec(compile(open(mod+'.py').read(),mod+'.py','exec'))
if 'reimport' in args:
    exec(compile(open('reimport.py').read(),'reimport.py','exec'))
with open('out/notes.md','w',encoding='utf8') as file:
    file.write(f"""# Winter guest

- `body` stands 1.32 m tall. {stats[0]:,} triangles, {stats[1]} closed shell, 0 detached pieces.
- One 1024 × 1024 base colour JPEG, quality 98. The 13 UV islands have at least 12 px of space between them.
- {stats[2]} bones, up to 3 weights per vertex, 30 fps. Loop `stand` and `walk`. The 1.2 s walk covers 0.96 m at 0.8 m/s. Play `turn` and `bow` once. Hold the last frame of `turn` for the 70° rightward gaze.

The fingers share a silhouette and look a little stiff from the palm side. The hair loses some definition just behind the ears.
""")
