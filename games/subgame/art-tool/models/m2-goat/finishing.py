"""Final silhouette pass. Tangents at the break of the ear and lip of the curl."""
from sculpt import *
# wrap the cheek forwards, lift the back of the jaw and feather into the temple
for h,row in enumerate(H):
    for s in [-1,1]:
        for j in range(1,6):
            p=P(row[s*j])
            q=exp(-((h-2.04)/1.44)**2)
            p[0]+=s*q*[0,1.8,4,12,6,3][j]
            p[1]-=q*[0,1,6,11,7,1][j]
            if h<=3:
                p[2]+=[0,2,4,4,2,0][j]*(1-h/3)
            if j==5 and h>2:
                p[1]+=6
        if h in (3,4,5):
            P(row[s*3])[1]-=8 if h==4 else 5
            P(row[s*4])[1]-=4
        if h>=6:
            P(row[s*4])[1]-=3
P(739)[2]-=3
P(739)[1]-=2
P(759)[1]-=11
P(699)[1]+=1
P(692)[1]-=3
for s in [-1,1]:
    P(H[1][s])[1]-=4
    P(H[3][s])[2]-=3
    P(H[4][s])[1]-=14
# Open ear, a turned up tip. Carve the cup and roll the front rim.
for k in range(4):
    for j in range(8):
        i=921+k*8+j
        x,y,z=P(i)
        a=pi*j/4
        u=-cos(a)
        p=sin(a)
        X=[153,180,207,222][k]+[0,1,0,0][k]*p-[3,7,7,4][k]*u
        Y=[-432,-438,-437,-421][k]+[21,25,22,15][k]*p-[8,10,9,6][k]*u
        Z=[983,983,992,1017][k]+[28,42,38,25][k]*u
        if j==6:Y+=[13,23,18,8][k]
        if j in [5,7]:Y-=6
        P(i)[:]=(-X,Y,Z)
P(953)[:]=(-231,-414,1041)
# Prick at the root of the bent ear, then drop and scoop in at the toe
for k,(x,y,z,rx,ry,angle) in enumerate([(153,-423,998,29,31,.04),(179,-439,1002,32,33,.52),
        (190,-465,971,33,29,1.24),(190,-484,904,36,25,1.57),(190,-486,871,26,20,1.77)]):
    for j in range(8):
        a=j*pi/4
        u=-cos(a)*rx;v=sin(a)*ry
        P(880+8*k+j)[:]=[x+u*sin(angle),y+v+u*.135,z+u*cos(angle)]
P(920)[:]=[187,-483,856]
# smoother top of the forelock and longer flowing eye line
for i in range(1039,1076):
    x,y,z=P(i)
    p=P(i)
    p[2]+=np.interp(x,[-185,-174,-146,-103,-58,-25,22],[-8,-14,-10,11,15,7,0])
    p[1]+=np.interp(x,[-185,-174,-146,-104,-45,25],[22,19,6,-4,-4,-1])
    if i in (1055,1056):p[1]+=4
for i in [1051,1052,1053,1054]:P(i)[1]-=7
P(1075)[:]=[-185,-487,1084]
# flutter in the goatee, rolled left
for i,q in enumerate([(-20,-599,762),(4,-625,760),(31,-600,760),(5,-572,762),
                      (-8,-601,734),(17,-623,735),(43,-601,737),(18,-579,735),
                      (-3,-608,722),(6,-629,710),(13,-608,698),(5,-586,710),(-28,-619,724)]):
    P(867+i)[:]=q
for i in [865,866,864]:
    P(i)[1]-=10
# Less severe facets at the sides of the wool. The lower tips swing
# down, part way around their roots, so the outline breaks in waves.
for s in [1,-1]:
    for j,v in {
        507:(187,-35,395),512:(185,-273,484),517:(214,-70,565),
        518:(181,156,438),519:(189,224,443),522:(198,201,406),
        523:(197,324,524),524:(150,393,510),527:(183,400,489),
        528:(188,234,663),529:(178,301,661),532:(205,296,638)
    }.items():
        P(j+(0 if s==1 else 30))[:]=np.array(v)*[s,1,1]
    for i in (5,7):
        P(B[0][s*i])[2]-=10
    P(B[0][s*6])[2]+=12
    P(B[1][s*5])[0]+=s*8
    P(B[1][s*7])[0]+=s*3
# smooth the fluffy arc of the tail
for i in range(579,595):
    if i<=586:
        P(i)[1]+=6
        P(i)[2]+=16
        P(i)[0]*=.92
    else:
        P(i)[2]+=6
        P(i)[1]+=10
P(595)[:]=[4,370,899]
# Ease the angle between adjacent ring sections while keeping the tips
for _ in range(2):
    prev=np.array(verts)
    for i in list(range(880,920))+list(range(921,953))+list(range(1039,1075))+list(range(863,879)):
        k=.17 if 880<=i<920 else .125
        verts[i]=prev[i]*(1-k)+k*prev[list(adj[i])].mean(axis=0)
# Give tail a clean taper. A shorter terminal hook to the beard.
P(595)[:]=[3,379,924]
P(875)[:]=[-8,-609,724]
P(876)[:]=[-1,-625,716]
P(877)[:]=[7,-607,699]
P(878)[:]=[-1,-591,715]
P(879)[:]=[-29,-620,725]
P(1056)[:]=[-97,-581,1031]
P(1051)[2]-=7
P(1039)[2]-=4

# Spend the last loops where they read in silhouette. Keep a shallow cleft
# between the toes and paint the dark roll at the base instead of modelling it.
def erase(filt):
    for j in range(len(faces)-1,-1,-1):
        if filt(faces[j],tags[j]):faces.pop(j);tags.pop(j)
for start in [176,257,341,422]:
    r=list(range(start+72,start+80))
    prev=list(range(start+56,start+64))
    t=next(t for f,t in zip(faces,tags) if start+64 in f)
    erase(lambda f,t: any(start+64<=v<start+72 or v==start+80 for v in f))
    for v in r:
        p=P(v)
        p[0]=(p[0]-104*np.sign(p[0]))*1.018+104*np.sign(p[0])
        p[1]=p[1]+(-2 if v in (r[1],r[7]) else 0)
    strip(t,prev,r);cut([prev[6],r[6]])
    face('sole',r[7],r[0],r[6]);face('sole',r[0],r[1],r[2])
    face('sole',r[0],r[2],r[4],r[6])
    face('sole',r[2],r[3],r[4]);face('sole',r[4],r[5],r[6])
# Two more cross sections in the barber's curl
erase(lambda f,t:879 in f)
prev=list(range(875,879))
for i,p in enumerate([(0,-608,716),(13,-630,707),(26,-608,698),(13,-587,707)]):
    P(875+i)[:]=p
for line in [[(-8,-614,716),(-8,-631,704),(-9,-615,690),(-9,-598,704)],
             [(-19,-622,724),(-25,-636,716),(-36,-624,709),(-25,-612,716)]]:
    cur=[V(p,'head') for p in line]
    strip('beard',prev,cur)
    cut([prev[-1],cur[-1]])
    prev=cur
P(879)[:]=[-35,-634,740]
cut([prev[-1],879])
fan('beard',prev,879)
# tail sweeps around and up
erase(lambda f,t:595 in f)
prev=list(range(587,595))
for i in prev:
    P(i)[1]+=17
    P(i)[2]-=21
    P(i)[0]*=1.5
ring=[]
for j in range(8):
    a=(1-j)*pi/4
    ring.append(V((5+sin(a)*29,423+cos(a)*13,900+cos(a)*16),'tail'))
strip('tail',prev,ring)
cut([prev[1],ring[1],595])
P(595)[:]=[2,382,910]
fan('tail',ring,595)
# A cheek curl on either side, part of the head. The inflow between the
# nape and the ears on both sides turns into a thick backward flick.
for s in [1,-1]:
    r=patch(H,1,3,6,8,s)
    r=roll(r,1)
    erase(lambda f,t:H[2][7*s] in f)
    cut(r,True)
    edge=[V([s*x,y,z],'head') for x,y,z in
          [(141,-331,859),(129,-283,911),(153,-337,946),(170,-378,898)]]
    taper('mane',r,edge)
    tip=V((163*s,-259,875),'head')
    cut([r[0],edge[0],tip])
    fan('mane',edge,tip)
# Belly. Pull two folds from the waist, each with a curved edge.
for s in [1,-1]:
    r=patch(B,0,2,5,7,s)
    erase(lambda f,t:B[1][6*s] in f)
    e1=[V([s*x,y,z]) for x,y,z in
       [(169,-5,379),(182,79,387),(201,77,457),(190,3,455)]]
    taper('body',r,e1)
    e2=[V([s*x,y,z]) for x,y,z in
       [(160,40,356),(172,86,365),(197,86,401),(187,35,396)]]
    strip('body',e1,e2)
    tip=V([s*175,108,334])
    fan('body',e2,tip)
# Simplify the nearly flat nape
erase(lambda f,t: any(i in H[4][9:12] for i in f))
strip('face',H[3][9:12],H[5][9:12],close=False)
for s in (-1,1):
    face('face',H[3][8*s],H[4][8*s],H[3][9*s])
    face('face',H[3][9*s],H[4][8*s],H[5][9*s])
    face('face',H[5][9*s],H[4][8*s],H[5][8*s])
cut([H[3][10],H[5][10]])
P(1121)[0]-=2
# Let the beard swing clear of the near hoof when she reaches the ground.
for i,j,dz in [(867,5,-2),(871,14,-5),(875,19,-6),(1121,22,-7),(1125,23,-7)]:
    for k in range(i,i+4):
        P(k)[:]+=[j,(-1 if i in [867,871] else -4),dz]
P(879)[:]=[-11,-633,724]
P(1127)[2]+=2
for i in range(1129,1137):
    P(i)[1]+=9
    P(i)[2]-=2
P(595)[:]=[0,387,921]
for s in [1,-1]:
    off=1137 if s>0 else 1142
    for j,q in enumerate([(135,-324,868),(130,-292,909),(138,-346,932),(157,-365,898),(177,-273,883)]):
        P(off+j)[:]=np.array(q)*[s,1,1]
    off=1147 if s>0 else 1156
    for j,q in enumerate([(151,0,392),(142,77,385),(193,83,435),(204,12,440),
                          (152,32,353),(143,76,360),(185,80,378),(193,37,381),(170,96,339)]):
        P(off+j)[:]=np.array(q)*[s,1,1]
for s in [1,-1]:
    off=1137 if s>0 else 1142
    for j,q in enumerate([(145,-325,866),(138,-282,914),(147,-340,932),(163,-371,904),(170,-276,897)]):
        P(off+j)[:]=np.array(q)*[s,1,1]
    off=1147 if s>0 else 1156
    P(off+8)[:]=[s*173,97,350]
    P(off+4)[2]-=5
    P(off+5)[2]-=1
    P(off+1)[2]-=4
    P(off+1)[1]-=4
    P(off+2)[2]+=4
    P(off+6)[2]-=7
    P(off+5)[1]-=13
    P(off+7)[1]-=6
# Unfold the inner edge and comb the fringe out over the brow.
P(1056)[:]=[-92,-593,1027]
P(1049)[:]=[-78,-589,1034]
P(1048)[0]+=3
P(1055)[1]-=1.5
P(1051)[1]-=7
P(1052)[1]-=6
P(1053)[1]-=5
P(1057)[2]-=5
P(1058)[1]-=6
P(1059)[1]-=7
P(1064)[1]-=5
P(1065)[1]-=4
# Keep a sliver of red visible between curl and bell
P(875)[:]=[22,-611,711]
P(1121)[:]=[10,-616,709]
P(1125)[:]=[-1,-624,719]
P(1127)[:]=[-14,-628,710]
P(879)[:]=[-12,-631,735]
for i in [*range(867,880),*range(1121,1129)]:
    x,y,z=P(i)
    P(i)[2]+=min(15,max(0,(765-z)*.24))
    P(i)[0]-=min(4,max(0,(765-z)*.06))
# turn the outer side of the wave over
P(800)[:]=[21,-582,1030]
P(820)[:]=[31,-570,1062]
P(1041)[:]=[17,-608,1039]
P(1042)[:]=[29,-600,1068]
P(1043)[:]=[18,-589,1092]
P(1040)[2]-=8
P(1064)[2]-=4
P(1065)[2]-=6
P(1066)[2]-=7
P(1075)[:]=[-181,-499,1083]
# round the ear tips
P(920)[:]=[183,-487,853]
for j in (912,919,913): P(j)[2]-=6
for j in (917,915,916): P(j)[2]-=6
for j in range(945,953):
    h=j-945
    P(j)[0]-=abs(3-h)*1.85
P(953)[:]=[-232,-411,1044]
# more spring to the toes
for a in [176,257,341,422]:
    for k in range(8):
        i=a+72+k
        if k in [1,7]:
            P(i)[0]+=np.sign(P(i)[0])*(-3 if k==1 else 3)
            P(i)[1]+=4
        if k==0:
            P(i)[1]-=2
            P(i)[2]=6.5
        if k in [3,5]:P(i)[1]-=2
# Work the waist hollow into a soft point
for s in [1,-1]:
    i=1147 if s>0 else 1156
    for j,q in enumerate([(155,3,393),(142,83,394),(188,85,444),(198,7,449),
                          (151,43,370),(149,75,375),(184,79,400),(189,36,398),(164,102,351)]):
        P(i+j)[:]=np.array(q)*[s,1,1]
    # Subtler break at the cheek
    i=1137 if s>0 else 1142
    P(i+4)[:]=[s*165,-281,903]
    P(i+2)[:]=[s*149,-333,944]
    P(i+3)[:]=[s*161,-364,909]
    P(i+1)[:]=[s*141,-277,920]
    P(i)[:]=[s*141,-318,872]
    # Round the hip silhouette, give more width at the level of the knees
    P(B[4][s*10])[0]+=7*s
    P(B[5][s*10])[0]+=10*s
    P(B[5][s*9])[0]+=6*s
    P(B[1][s*9])[2]-=8
    P(B[0][s*9])[2]-=7
    P(B[0][s*10])[1]+=14
    P(B[1][s*10])[1]+=12
    P(B[0][s*11])[1]+=6
    P(B[4][s*4])[0]+=6*s
    P(B[4][s*2])[0]+=6*s
# rump and tail
P(595)[:]=[5,391,930]
for j in range(587,595):
    P(j)[1]+=(5 if j not in [591,592,593] else -7)
    P(j)[2]+=7
for j in range(1129,1137):
    P(j)[2]+=2
for s in (1,-1):
    i=1137 if s>0 else 1142
    P(i)[:]=[s*146,-325,867]
    P(i+1)[:]=[s*139,-282,914]
# Slant the open ear, cup it toward the muzzle. Let the far rim roll outward.
for j in range(921,953):
    k=(j-921)//8
    h=(j-921)%8
    p=P(j)
    p[2]+=[-2,-6,0,4][k]+[0,1,3,-2][k]*(-cos(h*pi*.25))
    if k==3:
        p[0]+=4
        p[1]-=3
        if h in (0,1,7):p[2]-=13
    if k==2:p[0]+=2
    if k<3 and h in (3,4,5):
        p[2]-=6
P(953)[:]=[-234,-412,1040]
for j in range(888,920):
    k=(j-888)//8
    h=(j-888)%8
    p=P(j)
    p[2]+=[6,9,1,4][k]+[1,4,1,4][k]*cos(h*pi*.25)
    p[0]+=[-3,-2,0,0][k]+[0,-3,-1,0][k]*cos(h*pi*.25)
    p[1]+=[-5,-9,-6,-8][k]
    if k>0 and h==6:p[1]+=4
P(920)[:]=[195,-493,854]
# ease abrupt changes in tangent at the toe of the bend
P(916)[:]+=[-3,0,3]
P(912)[:]+=[-1,0,3]
for j in [*range(888,896),*range(896,904)]:
    if (j-888)%8 in [3,4,5]:P(j)[2]+=3
# Clearances on the inside of the fold as the ear flicks in hop
for i,p in [(888,(164,-444,971)),(889,(167,-421,981)),(895,(167,-464,979)),
            (896,(163,-474,946)),(897,(170,-456,958)),(903,(168,-489,953)),
            (912,(169,-492,872)),(916,(212,-489,865)),(920,(192,-492,854))]:
    P(i)[:]=p
P(1063)[0]+=3
P(1063)[2]+=3
P(1069)[2]+=3
P(1075)[0]+=6
P(1069)[:]=[-175,-515,1036]
P(1070)[:]=[-177,-526,1045]
P(1071)[:]=[-175,-525,1059]
P(1072)[:]=[-171,-515,1066]
P(1073)[:]=[-167,-503,1057]
P(1074)[:]=[-168,-504,1042]
P(1075)[:]=[-183,-493,1079]
# Curl of the outer locks follows the contour of the ribcage.
for s in [1,-1]:
    off=0 if s>0 else 30
    for j,q in [(517,(216,-53,577)),(522,(198,215,415)),(527,(182,398,523)),(532,(203,311,649)),
                (528,(191,224,657)),(529,(177,297,664)),(524,(161,385,499)),(523,(194,328,511))]:
        P(off+j)[:]=np.array(q)*[s,1,1]
    # a more generous continuous front and a scallop in the cheek
    P(B[2][s])[1]-=9
    P(B[3][s])[1]-=11
    P(B[4][s])[1]-=9
    P(H[2][5*s])[0]+=s*3
    P(H[2][4*s])[0]+=s*4
    P(H[1][4*s])[0]+=s*4
    P(H[3][4*s])[0]+=s*3
P(B[2][0])[1]-=18
P(B[3][0])[1]-=14
P(B[4][0])[1]-=6
