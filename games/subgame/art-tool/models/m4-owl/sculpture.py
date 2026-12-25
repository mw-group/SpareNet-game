"""Owl retopology and painted chart coordinates. Dimensions in metres.
The contours of the facial shield, bib and flight folds are drafted in
the turnaround's pixel coordinates. Shared point IDs sew the patches."""
import math
import bpy,bmesh
from math import sin,cos,pi
import numpy as np
from mathutils import Vector
from collections import Counter
tau=pi*2
charts={'mask':(5,5,239,140),'nape':(254,5,123,103),
        'bib':(5,155,164,121),'coat':(179,155,116,121),
        'wingR':(305,155,202,121),'wingL':(5,286,202,121),
        'liningR':(217,286,140,121),'liningL':(367,286,140,121),
        'templeR':(387,5,120,65),'templeL':(387,80,120,65)}
P=[]; W=[]; F=[]; T=[]; M=[]; tags=[]; A=[]
def point(p,w):
    P.append(tuple(p));W.append({w:1} if isinstance(w,str) else w)
    return len(P)-1
def facet(tag,pts,coords,vals=None,shine=False):
    if vals is None:vals=[()] * len(pts)
    x,y,w,h=charts[tag]
    uvs=[(x+u*w,y+v*h) for u,v in coords]
    # triangle diagonals follow the bevel, or a specified fan crease
    for j in range(1,len(pts)-1):
        K=[0,j,j+1]
        if len(set(pts[k] for k in K))<3:continue
        F.append([pts[k] for k in K]);T.append([uvs[k] for k in K])
        A.append([np.pad(np.atleast_1d(vals[k]),(0,5-np.size(vals[k]))) for k in K])
        M.append(int(shine));tags.append(tag)
def patch(tag,pts,uv,attr=None,shine=False,flip=False):
    if flip:pts=pts[1:]+pts[:1]
    facet(tag,pts,[uv[k] for k in pts],None if attr is None else [attr[k] for k in pts],shine)
def make():
    me=bpy.data.meshes.new('owl');me.from_pydata(P,[],F);me.update()
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bm.to_mesh(me);bm.free()
    uv=me.uv_layers.new(name='Paper')
    for i,f in enumerate(me.polygons):
        for j,k in zip(f.loop_indices,f.vertices):
            u,v=T[i][F[i].index(k)]
            uv.data[j].uv=(u/512,1-v/512)
        f.material_index=M[i];f.use_smooth=True
    o=bpy.data.objects.new('owl',me);bpy.context.scene.collection.objects.link(o)
    for i,ws in enumerate(W):
        for name,val in ws.items():
            if val>0:(o.vertex_groups.get(name) or o.vertex_groups.new(name=name)).add([i],val,'REPLACE')
    me.update()
    print('vertices',len(P),'triangles',len(F),Counter(tags))
    return o
def name(s):
    return 'R' if s==1 else 'L'
def lerp(a,b,t):
    return tuple(x*(1-t)+y*t for x,y in zip(a,b))
def build_head():
    # outline of right face from keel round the bill, up to crown, then cheek
    outer=[(0,468,-.337),(0,420,-.403),(34,385,-.414),(36,351,-.416),
           (29,322,-.409),(0,294,-.387),(0,247,-.354),(0,201,-.318),
           (0,156,-.235),(67,155,-.217),(121,158,-.184),(178,173,-.164),
           (219,206,-.157),(242,245,-.131),(260,279,-.106),(251,330,-.128),
           (234,387,-.147),(202,421,-.189),(164,437,-.238),(91,451,-.303)]
    # indices 0,19..8 on outer perimeter
    contour=[0]+list(range(19,7,-1))
    midpoints=[(0,.000,.844),(.123,.001,.845),(.225,.006,.852),(.302,.00,.870),
            (.366,.006,.925),(.409,.017,1.02),(.420,.009,1.125),(.396,.017,1.19),
            (.381,.014,1.256),(.328,.009,1.295),(.237,-.006,1.342),(.127,-.017,1.378),(0,-.021,1.39)]
    rear=[(0,.207,.821),(.128,.193,.838),(.215,.159,.854),(.282,.125,.89),
          (.328,.137,.958),(.364,.149,1.04),(.346,.161,1.117),(.316,.168,1.185),
          (.282,.169,1.224),(.239,.149,1.268),(.192,.136,1.309),(.111,.149,1.34),(0,.152,1.354)]
    shared={};uv={};mark={};neck={}
    def vert(s,x,y,z,w='head'):
        if x==0 and (y,z) in shared:return shared[(y,z)]
        k=point((s*x,y,z),w)
        if x==0:shared[(y,z)]=k
        return k
    for s in [1,-1]:
        def maskpt(x,v,y,w='head',shift=0):
            k=vert(s,x*.00167,y,1.082+(308-v)*.00178+.034*max(0,1-abs(x)/117)*max(0,min(1,(v-272)/106)),w)
            u=610+s*x
            uv[k]=(u-350)/520,(v-149)/323
            # Small differences between the two lenses in the painting
            mark[k]=(u+shift,v)
            return k
        border=[maskpt(x,v,y,'mouth' if 1<=i<=5 else 'head') for i,(x,v,y) in enumerate(outer)]
        for j,w in enumerate([0,.24,.26,.28,.31,.34,.11]):
            if j:W[border[j]]={'mouth':w,'head':1-w}
        # slightly convex glass recessed in a folded stamp rim
        cx,cy=(115,307) if s==1 else (119,307)
        angles=[-116,-128,-142,-158,-176,-195,-211,-227,-241,-258,-272,-292,-311,-331,-350,-369,-393,-414,-433,-448]
        def base(x,v):
            return -.348+.00051*(x-115)+.0000022*(v-308)**2
        rings=[border]
        for r,d in [(98,-.009),(82,-.022),(73,-.016),(45,-.043)]:
            loop=[]
            for j,a in enumerate(angles):
                x0,v0,y0=outer[j]
                a=a*pi/180
                rr=r
                if j in (2,3,4) and r==98:rr=78 if j!=2 else 86
                if j in (2,3,4) and r==82:rr=69
                if j in (2,3,4) and r==73:rr=60
                x=cx+rr*cos(a);v=cy-rr*sin(a)
                y=base(x,v)+d
                if r==98:
                    y=y*.78+.22*y0
                loop.append(maskpt(x,v,y))
            rings.append(loop)
        c=maskpt(cx,cy,-.405)
        for i,ring in enumerate(rings):
            for j in range(20):
                h=(j+1)%20
                pts=[ring[j],ring[h]]+([c] if i==4 else [rings[i+1][h],rings[i+1][j]])
                patch('mask',pts,uv,mark,i>=3,flip=i==0 and j==1)
        # open folded bill, top break and lower lip
        q=[border[1],maskpt(0,388,-.422,'mouth'),maskpt(0,349,-.468,'mouth'),maskpt(0,321,-.451,'mouth'),border[5]]
        for i in range(4):
            patch('mask',[border[i+1],border[i+2],q[i+1],q[i]],uv,mark)
        # connect mask bevel, temples and folded ear-corners to the nape
        B=[border[i] for i in contour]
        D=[];E=[];H=[]
        for j,k in enumerate(B):
            x,y,z=P[k]
            d=vert(s,abs(x)*.979,y+.028,z+(1.079-z)*.045)
            D.append(d)
            E.append(vert(s,*midpoints[j]))
            H.append(vert(s,*rear[j]))
        # ear is an actual triangular dog-ear crease in the side of the hood
        def ept(x,y,z):return vert(s,x,y,z)
        G=[ept(*lerp((abs(P[a][0]),*P[a][1:]),(abs(P[b][0]),*P[b][1:]),.48)) for a,b in zip(D,E)]
        for j,xyz in {7:(.405,-.064,1.184),8:(.425,-.098,1.25),9:(.365,-.101,1.303),
                      10:(.259,-.105,1.35),11:(.132,-.122,1.368),12:(0,-.132,1.385)}.items():P[G[j]]=(s*xyz[0],*xyz[1:])
        P[E[8]]=(s*.404,.014,1.292)
        P[E[9]]=(s*.403,-.034,1.486)
        P[E[10]]=(s*.258,.008,1.379)
        P[G[9]]=(s*.351,-.127,1.314)
        tag='temple'+name(s);su={};m={}
        for i,(ring,v) in enumerate(zip([B,D,G,E,H],[0,.094,.34,.64,1])):
            for j,k in enumerate(ring):
                uu=[0,.079,.17,.237,.312,.39,.47,.54,.61,.712,.82,.91,1][j]
                su[k]=(uu,v)
                m[k]=(j,i)
            if i:
                prev=[B,D,G,E][i-1]
                for j in range(0 if i==1 else 3,12):
                    patch(tag,[prev[j],prev[j+1],ring[j+1],ring[j]],su,m,flip=j==8)
        # curved posterior shield
        nu={};ns={}
        def nape(k,h):
            x,y,z=P[k];nu[k]=(.5+x/.73,(1.36-z)/.548);ns[k]=(h,)
        for k in H:nape(k,0)
        R=[]
        for j,k in enumerate(H):
            x,y,z=P[k]
            l=vert(s,abs(x)*.63,.242+.014*cos(j*pi/12)-.02*abs(x),1.082+(z-1.082)*.645)
            R.append(l);nape(l,1)
        c=vert(s,0,.299,1.093);nape(c,2)
        for j in range(12):
            patch('nape',[H[j],H[j+1],R[j+1],R[j]],nu,ns)
            patch('nape',[R[j],R[j+1],c],nu,ns)
        neck[s]=D[:4]+[G[3],E[3]]+H[3::-1]
    for k,(x,y,z) in enumerate(P):
        if W[k]=={'head':1} and z<.96:
            t=float(np.clip((.983-z)/.265,0,1))*.86
            W[k]={'head':1-t,'body':t}
    return neck

def trunk(neck):
    shoulder={};ankle={};rump={}
    # hand set courses at the ridges of three overlapping folded letters
    # x and depth of each gore, the height of the centre and the folded edges
    rows=[
     (.770,[0,.118,.223,.292,.336,.347,.318,.251,.133,0],[-.255,-.236,-.205,-.137,-.076,.032,.13,.206,.25,.265],[0,.01,.013,.016,.024,.026,.017,.017,.014,0]),
     (.737,[0,.109,.218,.297,.341,.353,.331,.253,.139,0],[-.278,-.258,-.225,-.169,-.090,.03,.192,.216,.269,.276],[0,.022,.023,.031,.027,.024,.02,.023,.028,0]),
     (.664,[0,.090,.19,.297,.352,.365,.342,.26,.149,0],[-.341,-.335,-.302,-.199,-.087,.033,.193,.243,.297,.317],[0,.018,.04,.054,.06,.07,.054,.048,.034,0]),
     (.601,[0,.114,.19,.311,.368,.374,.351,.267,.148,0],[-.368,-.356,-.314,-.214,-.091,.036,.159,.258,.302,.338],[0,.003,.03,.046,.05,.05,.047,.047,.029,0]),
     (.529,[0,.095,.194,.315,.355,.382,.356,.278,.146,0],[-.355,-.349,-.288,-.215,-.089,.036,.165,.266,.313,.339],[0,.017,.037,.004,.035,.03,.052,.039,.038,0]),
     (.406,[0,.110,.202,.272,.339,.360,.346,.272,.154,0],[-.327,-.301,-.273,-.21,-.114,.042,.165,.258,.312,.348],[0,.058,.122,.067,.063,.05,.063,.099,.047,0]),
     (.378,[0,.107,.183,.288,.331,.352,.317,.261,.149,0],[-.293,-.274,-.248,-.184,-.098,.047,.153,.234,.297,.316],[0,.047,.106,.04,.046,.03,.04,.072,.044,0]),
     (.315,[0,.114,.202,.264,.305,.315,.282,.225,.134,0],[-.256,-.248,-.207,-.159,-.078,.042,.144,.209,.268,.28],[0,-.019,.020,.067,.02,.018,.042,.057,.04,0]),
     (.227,[0,.086,.169,.221,.252,.259,.24,.195,.109,0],[-.190,-.173,-.14,-.103,-.045,.034,.103,.156,.199,.214],[0,.035,.061,.025,.057,.046,.033,.062,.021,0]),
    ]
    common={}
    # source coordinates on front of design; staggered points make the flap scallops
    px=[[0,72,126,166,184,197],[0,58,119,151,174,190],[0,47,102,150,178,198],[0,56,100,159,181,201],
        [0,42,90,162,177,197],[0,54,95,147,169,195],[0,53,93,149,166,190],[0,65,107,137,153,178],[0,46,90,117,127,145]]
    py=[[470,463,455,451,477,491],[475,475,461,478,489,503],[509,499,499,505,520,532],[539,539,526,527,541,550],
        [582,578,563,573,572,586],[654,620,582,600,618,623],[667,630,601,617,628,634],[702,712,682,648,657,655],[744,725,701,725,681,672]]
    for s in [1,-1]:
        bands=[neck[s]]
        for i,(z,xs,ys,dz) in enumerate(rows):
            ring=[]
            for j,(x,y,d) in enumerate(zip(xs,ys,dz)):
                if x==0 and s==-1:k=common[i,j]
                else:
                    a=[.402,.303,.18,.09,0,0,0,0,0][i]
                    k=point((s*x,y,z+d),{'body':1-a,'head':a})
                    if x==0:common[i,j]=k
                ring.append(k)
            bands.append(ring)
        # eight vertices across the shoulder cutout. No caps below the wings.
        shoulder[s]=[bands[1][4],bands[1][5],bands[1][6],bands[2][6],bands[3][6],
                     bands[4][6],bands[4][5],bands[4][4],bands[3][4],bands[2][4]]
        for tag,lo,hi in [('bib',0,5),('coat',5,9)]:
            uv={};a={}
            for i,ring in enumerate(bands):
                for j,k in enumerate(ring):
                    if tag=='bib' and j<=5:
                        u=[0,.315,.585,.781,.899,1][j]
                        v=[0,.062,.131,.224,.314,.459,.622,.688,.819,1][i]
                        uv[k]=(.5+.5*s*u,v)
                        a[k]=(610+s*px[max(i-1,0)][j],py[max(i-1,0)][j]-int(i==0)*2,j,i)
                    if tag=='coat' and j>=5:
                        uv[k]=(.5+s*[.5,.402,.303,.154,0][j-5],[0,.074,.147,.242,.34,.468,.623,.697,.83,1][i])
                        a[k]=(s*(9-j),i)
            if tag=='bib':
                last=[bands[i][j] for i,j in [(2,0),(2,1),(2,2),(3,2),(4,2),(5,2),(6,2),(6,1),(6,0)]]
                for j,(k,r) in enumerate(zip(last,[0,.24,.39,.42,.48,.564,.65,.78,1])):
                    uv[k]=(.5+.313*s*sin(r*pi),.366-.267*cos(r*pi))
                for h,(rad,src,yd) in enumerate([(.122,64,-.332),(.105,55,-.364),(.083,43,-.378)]):
                    loop=[]
                    for j,angle in enumerate([0,34,54,69,84,100,115,142,180]):
                        th=angle*pi/180
                        co=cos(th);sn=sin(th)
                        x=rad*sn;z=.58+rad*co
                        y=yd+.015*sn*sn+.018*co
                        if j in [0,8] and s==-1:k=common['wax',j,h]
                        else:
                            w=.060+.069*co
                            k=point((s*x,y,z),{'head':max(0,w),'body':1-max(0,w)})
                            common['wax',j,h]=k
                        uv[k]=(.5+.238*s*sn*src/64,.366-.204*co*src/64)
                        a[k]=(612+s*src*sn,540-src*co,sn,4-co)
                        loop.append(k)
                    for j in range(8):
                        patch('bib',[last[j],last[j+1],loop[j+1],loop[j]],uv,a,flip=j==6)
                    last=loop
                if s==1:common['seal']=point((0,-.380,.58),{'head':.062,'body':.938})
                k=common['seal'];uv[k]=(.5,.366);a[k]=(612,540,0,4)
                for j in range(8):
                    patch('bib',[last[j],last[j+1],k],uv,a)
            for i in range(9):
                for j in range(lo,hi):
                    if 2<=i<6 and j<2:continue
                    if i in (1,2,3) and j in (4,5):continue
                    if i in (7,8) and j>=7:continue
                    p,q=bands[i:i+2]
                    patch(tag,[p[j],p[j+1],q[j+1],q[j]],uv,a,flip=(j==1 or j==7))
        # tail fan attaches to the rear, below the last folded course
        rump[s]=[bands[7][9],bands[7][8],bands[7][7],bands[8][7],bands[9][7]]
        ankle[s]=bands[9]
    return shoulder,ankle,rump

def wing(s,base):
    # Each column is a crease and each row a separate pointed primary.
    # The sheet has a shaped top, a lower painted surface and a rolled edge.
    tag='wing'+name(s);lower='lining'+name(s)
    # small fan around the wrist leading to the long outside points
    profile=[
     [(785,430),(830,397),(889,356),(967,328),(1078,291),(1186,251)],
     [(785,454),(831,442),(895,389),(981,383),(1089,341),(1176,305)],
     [(785,478),(834,479),(881,438),(955,420),(1040,407),(1108,391)],
     [(785,502),(828,498),(882,474),(951,458),(1010,445),(1142,463)],
     [(785,526),(813,523),(861,506),(931,517),(964,486),(1040,493)],
     [(785,550),(802,547),(846,546),(899,554),(938,542),(961,571)],
     [(785,574),(791,570),(834,587),(846,601),(866,599),(875,626)],
     [(785,598),(793,599),(798,617),(801,631),(806,645),(810,657)]]
    # rest position at each pixel; leading edge is curled up, tail edge down
    def xyz(u,v):
        t=(u-767)/420
        slope=(v-430+180*t)/405
        x=.448+1.15*t+.054*slope
        y=-.136-.097*sin(pi*t)+.171*t+(.467+.166*sin(pi*t*.85))*slope
        z=.905+.102*t**1.58-(.555+.060*t)*slope+.029*sin(pi*slope)
        # root section blends into the side of the breast
        w=min(1,max(0,(.755-x)/.252))
        y=y*(1-w)+w*(-.135+.361*(v-430)/168)
        z=z*(1-w)+w*(.857-.269*(v-430)/168)
        return x,y,z
    def joint(x,y,z):
        # most of the bend happens across the inner portion of each letter
        hand=np.clip((x-.602)/.58,0,1)
        b=float(np.clip((1.28-x-.22*y-.237*(z-.78))/.915,0,1));hand*=1-b
        return {'body':b,'wing'+name(s):1-b-hand,'hand'+name(s):hand}
    def vertex(u,v,h):
        x,y,z=xyz(u,v)
        # spread support around the camber rather than curling over the wrist
        return point((s*x,y+h*.73,z+h*.70),joint(x,y+h*.73,z+h*.70))
    # common crease ridges in the two paintings
    cells=[]
    for r in range(7):
        for i in range(5):
            a,b=profile[r],profile[r+1]
            p=[a[i],a[i+1],b[i+1],b[i]]
            if r==6 and i==4:
                cells.append([p[0],p[1],(845,641),p[3]])
                cells.append([p[3],(845,641),p[2]])
            else:cells.append(p)
    # tip curves; polygons proceed from proximal clefts to outer edges
    for r,pts in enumerate([
        [],[(1158,348),(1132,375)],[(1166,415),(1159,440)],
        [(1105,490),(1073,498)],
        [(1090,541),(1057,566),(1028,579),(997,582)],
        [(983,620),(951,635),(923,639),(894,634)],
        [(882,661),(854,668),(830,661)]]):
        if r==6:
            series=[profile[r][-1]]+pts+[profile[r+1][-1]]
            for a,b in zip(series,series[1:]):cells.append([(845,641),a,b])
        elif pts:
            a=profile[r][-1];b=profile[r+1][-1]
            for p,q in zip(pts,pts[1:]+[b]):
                if p!=a and p!=b:cells.append([a,p,q])
    # Map the crease network to two separate sides of the fold
    # ring winding and UV checks keep the triangles on the same side
    alluv={t for p in cells for t in p}
    ridge={t:[.004,.028,.014,-.008,.019,-.009,.013,-.003][r] for r,p in enumerate(profile) for t in p}
    def coord(u,v):
        start=np.interp(u,[717,785,830,889,1186],[399,419,395,354,249])
        end=np.interp(u,[717,810,882,986,1090,1142,1186],[617,666,672,638,557,489,446])
        return (u-717)/470,(v-start)/(end-start)
    sides=[];mt={};uv={}
    # thickness is measured along the sheet normal
    counts=Counter(tuple(sorted([p[i-1],p[i]])) for p in cells for i in range(len(p)))
    hull={k for e,n in counts.items() if n==1 for k in e}
    for side in range(2):
        a={}
        for t in sorted(alluv):
            u,v=t
            h=ridge.get(t,0)*.82
            p=vertex(u,v,h+(.015 if not side else -.015))
            uv[p]=coord(u,v)
            mt[p]=(u,v,0,1 if t in hull else 0)
            a[t]=p
        sides.append(a)
        for p in cells:
            patch([tag,lower][side],[a[t] for t in p],uv,mt)
    for j in [2,3,4,5]:
        a=base[j];v=W[a].get("head",0)*.59
        W[a]={"head":v,"body":1-v}
    # cuffs, fit to the oval opening
    last=base
    base=[last[j] for j in [0,1,2,3,5,6,7,9]]
    high,low=sides
    line=[row[0] for row in profile]
    for k,(u,v) in zip(base,[(717,400),(724,497),(721,615),(707,610),(721,615),(724,497),(717,400),(707,405)]):
        uv[k]=coord(u,v);mt[k]=(790,v+30,0,0)
    for j,idx in enumerate(([0,1,2],[6,5,4])):
        seg=sides[j];ch=[tag,lower][j]
        for h in range(7):
            k=base[idx[0 if h<2 else 1 if h<6 else 2]]
            patch(ch,[k,seg[line[h]],seg[line[h+1]]],uv,mt)
        for h,l in enumerate([2,6]):
            patch(ch,[base[idx[h]],base[idx[h+1]],seg[line[l]]],uv,mt)
    # edge strip charts have explicit length and no overlap with the feather panels
    start,end=line[0],line[-1]
    adj={}
    for e,n in counts.items():
        if n==1:
            a,b=e
            if a in line and b in line:continue
            adj.setdefault(a,[]).append(b);adj.setdefault(b,[]).append(a)
    route=[start]
    while route[-1]!=end:
        route.append(next(t for t in adj[route[-1]] if t not in route))
    edgetag='edge'+name(s)
    charts[edgetag]=(5,417+(s<0)*15,224,6)
    ends=[(base[0],base[6])]+[(high[t],low[t]) for t in route]+[(base[2],base[4])]
    du=np.linalg.norm(np.diff([P[k] for k,_ in ends],axis=0),axis=1)
    du[0]*=2.1;du[-1]*=1.6
    at=np.r_[0,np.cumsum(du)/du.sum()]
    for j,(t,u) in enumerate(ends):
        uv[t]=(at[j],0);uv[u]=(at[j],1)
        if j>0:
            a,b=ends[j-1]
            if j==1 or j==len(ends)-1:
                k,l=(last[9],last[8]) if j==1 else (last[3],last[4])
                uv[k]=(0 if j==1 else 1,.31);uv[l]=(0 if j==1 else 1,.72)
                mt[l]=mt[k]
                tri=[[a,k,t],[k,l,t],[l,u,t],[l,b,u]] if j==1 else [[a,k,t],[a,l,k],[a,u,l],[a,b,u]]
                for p in tri:patch(edgetag,p,uv,mt)
            else:
                patch(edgetag,[a,t,u,b],uv,mt)

def tail(rump,ankle):
    charts.update(train=(254,118,56,27),trainback=(320,118,57,27))
    # continuous three-leaf folded fan tapering from the rump opening
    shared={}
    for s in [1,-1]:
        def vert(x,y,z,w):
            if x==0 and (y,z) in shared:return shared[(y,z)]
            k=point((s*x,y,z),{'tail':w,'body':1-w})
            if x==0:shared[(y,z)]=k
            return k
        front=[rump[s][:4]];back=[[ankle[s][j] for j in (9,8,7)]]
        for i,(y,top,w) in enumerate([(.361,.379,.38),(.474,.326,.91),(.56,.272,1)]):
            ts=[];bs=[]
            for j,x in enumerate([0,.059,.096,.186]):
                x=x*(1+i*.097)
                z=top-[0,.008,.039,.02][j]
                dy=([0,-.006,-.016,-.019] if i<2 else [0,-.005,-.06,-.039])[j]
                if i==2 and j==3:x+=.025
                ts.append(vert(x,y+dy,z,w))
                if i==0 and j==2:continue
                bs.append(vert(x,y+dy-.008,z-[.086,.037,.026][i],w))
            front.append(ts);back.append(bs)
        # outline of the slightly pointed ends
        tf=[];tb=[]
        for x,y,z in [(0,.592,.235),(.065,.581,.219),(.114,.519,.224),(.237,.55,.226)]:
            tf.append(vert(x,y,z,1));tb.append(vert(x,y-.01,z-.021,1))
        front.append(tf);back.append(tb)
        for t,rows in enumerate([front,back]):
            tag=['train','trainback'][t]
            uv={};marks={}
            for i,row in enumerate(rows):
                for j,k in enumerate(row):
                    a=j/(len(row)-1)
                    uv[k]=(.5+s*a*(.44 if t else .5),[0,.255,.52,.76,.91 if t else 1][i])
                    marks[k]=(s*a,i,0)
                if i:
                    prev=rows[i-1]
                    for j in range(len(prev)-1):
                        if len(prev)==len(row) or j==0:
                            patch(tag,[prev[j],prev[j+1],row[j+1],row[j]],uv,marks)
                        else:
                            patch(tag,[prev[1],prev[2],row[3],row[2],row[1]],uv,marks)
            if t:
                for i,row in enumerate(front):
                    k=row[-1];uv[k]=(.5+s*.5,[0,.255,.52,.76,1][i]);marks[k]=(s,i,1)
                    if i:
                        patch(tag,[front[i-1][-1],k,back[i][-1],back[i-1][-1]],uv,marks)
                for j,k in enumerate(tf):
                    uv[k]=(.5+s*.5*j/3,1);marks[k]=(s*j/3,4,1)
                    if j:patch(tag,[tf[j-1],tf[j],tb[j],tb[j-1]],uv,marks)

def feet(ankle):
    # Medial underside closes between the two ankles. Twist ripples
    # across the courses and branches directly into the talons.
    middle=point((0,.014,.181),'body')
    for s in [1,-1]:
        bone='leg'+name(s)
        tag='stock'+name(s);charts[tag]=(5+109*(s<0),448,99,59)
        base=ankle[s]+[middle]
        rows=[base]
        N=len(base)
        angles=[-2.10,-1.65,-1.24,-.78,-.205,.37,.94,1.39,1.795,2.24,3.18]
        for i,(x,y,z,rx,ry,w) in enumerate([
            (.142,-.012,.211,.101,.107,.055),(.149,-.037,.179,.059,.064,.265),
            (.152,-.050,.135,.045,.048,.51),(.168,-.064,.103,.053,.057,.59),
            (.170,-.095,.068,.070,.060,.87)]):
            ring=[]
            for j,a in enumerate(angles):
                t=[0,.26,.56,.66,1][i]
                a=a*(1-t)+(-2.59+j*tau/N)*t
                r=1+(.104 if i in (1,2,3) else .047)*sin(3*a+2.28*i)
                k=point((s*(x+cos(a)*rx*r),y+sin(a)*ry*r,z+.007*cos(3*a+1.85*i)),{'body':1-w,bone:w})
                ring.append(k)
            rows.append(ring)
        for i in range(len(rows)-1):
            for j in range(N):
                ax=j/N;bx=(j+1)/N
                k=(j+1)%N
                p,q=rows[i:i+2]
                facet(tag,[p[j],p[k],q[k],q[j]],[(ax,(i*.18)),(bx,(i*.18)),(bx,(i+1)*.18),(ax,(i+1)*.18)])
        R=rows[-1]
        bottom=point((s*.170,-.081,.006),{bone:.935,"body":.065})
        # Three curved toes, each one continuous with the instep
        for h,(inds,aa,long) in enumerate([([10,0,1],-2.414,1),([1,2,3],-1.39,1.09),([3,4,5],-.36,.96)]):
            tag='toe'+str(h)+name(s)
            charts[tag]=(223+48*(h+3*(s<0)),457,38,50)
            front=Vector((s*cos(aa),sin(aa),0));right=Vector((-s*sin(aa),cos(aa),0))
            piv=Vector((s*.17,-.095,0))
            rings=[[R[inds[0]],R[inds[1]],R[inds[2]],bottom]]
            # angular knuckle, recurve of the thorn
            for i,(t,z,rad,pitch) in enumerate([(.091,.047,.042,.10),(.119,.055,.034,.12),(.145,.057,.027,-.28),(.168,.032,.019,-.89)]):
                t=t*long
                up=Vector((0,0,cos(pitch)))-front*sin(pitch)
                C=piv+front*t+Vector((0,0,z))
                rings.append([point(C+rad*(up*sin(a)+right*cos(a)*.91),bone) for a in [pi,pi/2,0,-pi/2]])
            tip=point(piv+.177*long*front+Vector((0,0,0)),bone)
            for i,row in enumerate(rings):
                for j in range(4):
                    k=(j+1)%4
                    if i<4:
                        p=rings[i+1]
                        facet(tag,[row[j],row[k],p[k],p[j]],[(j/4,i*.19),((j+1)/4,i*.19),((j+1)/4,(i+1)*.19),(j/4,(i+1)*.19)])
                    else:
                        facet(tag,[row[j],row[k],tip],[(j/4,.76),((j+1)/4,.76),((j+.5)/4,1)])
        tag='stock'+name(s)
        # heel fan uses the remaining inside edge strip of the leg chart
        for j in range(5,10):
            facet(tag,[R[j],R[j+1],bottom],[(j/N,.90),((j+1)/N,.90),(.69,1)])
def wreath():
    from mathutils.bvhtree import BVHTree
    tree=BVHTree.FromPolygons(P,F,all_triangles=True)
    charts['briar']=(239,417,193,30)
    N=32;R=8
    rows=[]
    for j in range(N):
        theta=tau*j/N
        x=.221*sin(theta);y=.056-.153*cos(theta)
        z=1.337+.08*cos(theta)
        radial=Vector((sin(theta),-cos(theta),-.29*cos(theta))).normalized()
        up=Vector((0,-.48,.88))
        C=Vector((x,y,z))
        ring=[]
        for k in range(R):
            a=tau*k/R
            r=.034+.004*sin(2*a-theta*8+.3)
            ring.append(point(C+(radial*cos(a)+up*sin(a))*r,'head'))
        rows.append(ring)
    # seat the woven ring following the contour of the skull
    need=[]
    for row in rows:
        dr=[]
        for k in row:
            x,y,z=P[k]
            pt,n,_,d=tree.ray_cast(Vector((x,y,1.68)),Vector((0,0,-1)))
            if pt:dr.append(pt.z-z)
        need.append(max(dr,default=-.07))
    for j,row in enumerate(rows):
        z=max(need[(j+k)%N]-.013*abs(k) for k in range(-4,5))+.008
        for k in row:P[k]=(P[k][0],P[k][1],P[k][2]+z)
    buds={(0,0):.039,(5,1):.057,(8,2):.056,(12,1):.043,(15,0):.053,(18,2):.055,(22,0):.052,(26,1):.047,(29,0):.038}
    leaf={(1,2):1,(3,2):2}
    for j in range(N):
        for k in range(R):
            row=rows[j];nex=rows[(j+1)%N]
            ks=[row[k],nex[k],nex[(k+1)%R],row[(k+1)%R]]
            us=[(j/N,k/R),((j+1)/N,k/R),((j+1)/N,(k+1)/R),(j/N,(k+1)/R)]
            if (j,k) in leaf:
                sprout(leaf[j,k],ks)
            elif (j,k) in buds:
                p=sum((Vector(P[i]) for i in ks),Vector())/4
                t=tau*(j+.5)/N;l=tau*(k+.5)/R
                D=Vector((sin(t)*cos(l),-cos(t)*cos(l)-.24*sin(l),sin(l)-.25*cos(t)*cos(l))).normalized()
                along=Vector((cos(t),sin(t),0))
                tip=point(p+buds[j,k]*D+.019*along,'head')
                for i in range(4):
                    facet('briar',[ks[i-1],ks[i],tip],[us[i-1],us[i],((j+.5)/N,(k+.5)/R)],[(.1,),(.1,),(1.,)])
            else:facet('briar',ks,us)
def sprout(h,start):
    tag='blade'+str(h);charts[tag]=(442+(h-1)*37,417,28,30)
    center=sum((Vector(P[i]) for i in start),Vector())/4
    tip=Vector((.017 if h==1 else .224,-.084 if h==1 else -.061,1.546 if h==1 else 1.569))
    long=(tip-center).normalized()
    width=Vector((long.z,-.25 if h==1 else .32,-long.x)).normalized()
    normal=long.cross(width).normalized()
    # follow the cyclic order of the opening in the woven strip
    rows=[start]
    for t,rx,ry in [(.24,.019,.012),(.52,.037 if h==1 else .044,.018),(.82,.023 if h==1 else .029,.013)]:
        p=center.lerp(tip,t)+Vector((0,-sin(pi*t)*.028,0))
        ring=[point(p+dx*width*rx+dy*normal*ry,'head') for dx,dy in ((-1,0),(0,-1),(1,0),(0,1))]
        if len(rows)==1:
            # match the stem and leaf corners
            choices=[(sum(math.dist(P[a],P[b]) for a,b in zip(row,start)),i,d) for d in (1,-1) for i in range(4) for row in [[ring[(i+d*j)%4] for j in range(4)]]]
            _,shift,direction=min(choices)
        rows.append([ring[(shift+direction*j)%4] for j in range(4)])
    pointend=point(tip,'head')
    for i,row in enumerate(rows):
        for j in range(4):
            h=(j+1)%4
            a=j/4;b=(j+1)/4
            z0=i*.265;z1=(i+1)*.265
            if i<3:facet(tag,[row[j],row[h],rows[i+1][h],rows[i+1][j]],[(a,z0),(b,z0),(b,z1),(a,z1)])
            else:facet(tag,[row[j],row[h],pointend],[(a,z0),(b,z0),((a+b)/2,1)])
def clean():
    used=sorted(set(i for f in F for i in f))
    idx={k:i for i,k in enumerate(used)}
    P[:]=[P[k] for k in used]
    W[:]=[W[k] for k in used]
    F[:]=[[idx[i] for i in f] for f in F]
