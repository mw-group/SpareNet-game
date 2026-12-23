from loft import *

# Each eye socket, cheek plane, ala and whisker is part of the facial grid.
# Positions in the two orthographic head studies, depth positive towards nape.
def sculpt():
    chart('face',(6,6,395,344))
    chart('locks',(411,6,312,344))
    chart('whiskers',(733,6,285,344))
    chart('earL',(894,360,124,125));chart('earR',(894,495,124,125))
    rows={};data={}
    def pt(x,d,y,s,tx=None,ty=None,idx=0,row=0):
        k=vtx((s*x*.855,(d-1050)*.8,1690-(y-30)*.835))
        data[k]=(x if tx==None else tx,y if ty==None else ty,d,y,s,idx,row)
        return k
    # Forehead and temples, nose, eyes and smile. Inner seven columns of each half.
    # Each point has a separate location on the painting. This keeps the eyes
    # circular on the lids and lets each eyebrow turn around the volume.
    grid=[
    # Front of the dome
    [(0,826,66),(27,832,69),(56,837,71),(84,848,74),(111,866,78),(133,889,86),(149,917,93),(158,941,98)],
    [(0,786,105),(28,788,105),(56,792,104),(87,802,102),(114,818,105),(140,839,113),(157,870,125),(166,902,136)],
    # Upper ridge, proudest part and lower return of the brows
    [(0,764,154),(24,752,138),(53,745,124),(89,754,111),(116,769,109),(140,799,121),(160,844,142),(167,886,162)],
    [(0,753,187),(25,719,167),(54,709,153),(90,720,139),(121,738,143),(146,772,156),(163,816,169),(169,873,192)],
    [(0,751,211),(27,736,196),(54,742,182),(86,751,177),(120,766,174),(146,795,183),(158,836,198),(162,882,221)],
    # Socket, lower lid, crest of the zygoma
    [(0,739,240),(31,768,252),(55,768,231),(82,762,216),(113,775,218),(136,801,232),(150,843,241),(161,893,254)],
    [(0,693,277),(33,748,278),(56,766,261),(83,763,267),(113,782,259),(136,806,248),(151,844,262),(160,896,282)],
    [(0,656,310),(38,689,306),(60,742,291),(88,758,294),(118,767,289),(140,793,282),(155,845,291),(164,899,305)],
    # Nose tip and alae. The outside of the cheek pulls back gently.
    [(0,638,340),(35,653,337),(65,705,321),(89,767,321),(114,784,317),(139,806,308),(153,841,308),(162,897,330)],
    [(0,636,363),(33,662,367),(60,723,346),(88,751,344),(113,780,339),(138,799,326),(155,824,322),(161,887,358)],
    # Moustache, turned corners of the mouth, border of beard
    [(0,676,403),(31,675,395),(62,690,380),(91,712,368),(119,742,357),(150,773,343),(170,813,341),(165,884,386)],
    [(0,689,441),(31,693,438),(62,711,430),(91,749,414),(118,769,391),(146,792,375),(163,838,380),(159,901,420)]]
    # Lift one corner only. On his right the moustache hangs lower.
    dl={3:[0,6,8,15,16,13,7,0],
        4:[0,13,22,28,27,27,17,6],5:[0,16,27,34,31,27,23,10],
        6:[0,16,27,30,29,26,17,9],7:[0,4,5,7,8,8,4,1],
        8:[0,3,3,4,5,6,5,2],9:[0,0,2,7,10,8,6,3],
        10:[0,0,1,7,15,16,14,8],11:[0,2,3,10,15,20,25,14],
        12:[0,4,9,18,25,36,29,21],13:[0,6,13,26,34,45,42,21]}
    def maskpoint(i,r,s,x,d,fy):
        py=fy
        tx=x
        if 4<=r<=6:
            # Move up from a level brow with the lifted cheek, no V at the bridge
            tx=([0,21,52,91,131,164,198,231] if s==-1 else [0,19,54,90,126,154,178,207])[i]
            if r==4:py+=([0,1,4,1,-2,0,3,2] if s<0 else [0,5,5,3,0,0,-4,0])[i]
            if r==5:py+=([0,9,5,-1,1,10,15,14] if s<0 else [0,8,0,-3,-6,-9,-10,0])[i]
            if r==6:py+=([0,14,10,6,6,5,9,6] if s<0 else [0,9,5,-3,-5,-8,-7,0])[i]
        if r in (7,8):
            tx=[0,34,57,79,106,126,151,179][i]
            if i>0 and i<6:py=fy*.76+.24*(243 if s<0 else 239)
        if r in (9,10):tx=[0,36,62,91,116,142,157,181][i]
        if r in (11,12,13):
            tx=[0,32,65,96,125,156,180,195][i]
            if r==13:
                py=([445,445,442,439,435,425,415,421] if s<0 else [445,442,434,419,395,379,384,420])[i]
            if r==12 and s<0:py+=[0,3,3,2,1,0,-6,0][i]
        return tx,py
    # depths and radii of swept hair, sampled around to center back
    curls=[
    [(164,966,120),(174,994,129),(166,1026,118),(157,1050,110),(140,1077,101),(116,1097,91),(80,1114,86),(44,1122,82),(0,1124,81)],
    [(183,947,144),(214,995,121),(247,1053,78),(192,1084,129),(164,1113,139),(142,1130,138),(98,1146,149),(50,1151,154),(0,1154,153)],
    [(198,921,172),(234,976,161),(267,1042,149),(237,1101,171),(205,1142,181),(165,1172,192),(120,1183,195),(53,1160,191),(0,1144,197)],
    [(203,923,195),(244,973,185),(271,1048,186),(255,1111,212),(224,1153,223),(165,1196,228),(113,1191,218),(58,1155,194),(0,1159,205)],
    [(214,920,216),(257,966,202),(297,1050,139),(257,1112,206),(229,1186,212),(182,1231,170),(119,1209,246),(54,1204,242),(0,1190,244)],
    [(202,926,251),(230,994,236),(256,1063,222),(246,1123,263),(210,1190,275),(164,1216,269),(106,1234,283),(48,1220,281),(0,1219,284)],
    [(181,929,283),(192,995,264),(205,1080,256),(245,1138,285),(216,1190,312),(179,1233,297),(97,1244,329),(59,1228,321),(0,1239,324)],
    [(173,931,314),(191,1002,296),(202,1086,292),(246,1127,319),(208,1181,352),(161,1237,337),(101,1234,368),(62,1231,358),(0,1239,359)],
    [(169,934,349),(184,996,331),(194,1082,327),(262,1123,342),(277,1195,293),(163,1201,378),(107,1216,399),(55,1195,396),(0,1222,387)],
    [(165,931,390),(172,995,370),(181,1072,365),(221,1120,370),(217,1170,372),(164,1174,404),(123,1190,429),(82,1168,432),(0,1205,420)],
    [(164,937,424),(168,990,411),(167,1054,401),(212,1093,399),(239,1150,386),(172,1154,436),(125,1168,464),(68,1159,451),(0,1175,448)],
    [(160,946,460),(147,995,444),(138,1046,443),(189,1105,450),(183,1159,442),(157,1174,456),(116,1152,487),(53,1130,469),(0,1148,480)]]
    for r,(front,back) in enumerate(zip(grid,curls),2):
        loop={}
        for s in [-1,1]:
            for i,(x,d,y) in enumerate(front+back):
                if i in (0,16) and s==1:continue
                if 8<=i<16:
                    # Join the banks of the hair in two thick swept waves
                    k=i-8
                    y=[[],[],[129,123,117,111,104,97,89,85],
                       [155,133,104,128,148,144,148,154],
                       [178,153,132,159,181,192,195,191],
                       [198,180,167,188,210,207,218,217],
                       [222,203,197,209,233,224,246,242],
                       [254,235,223,246,261,259,283,281],
                       [283,264,256,277,297,302,329,321],
                       [314,296,292,308,331,338,359,358],
                       [349,331,327,336,352,363,395,396],
                       [390,370,365,367,380,398,429,432],
                       [424,411,405,410,412,436,464,451],
                       [460,444,443,454,451,461,487,469]][r][k]
                    if i==10:x=[0,0,166,238,263,255,247,224,205,202,194,181,167,138][r]
                    if i==11:x=[0,0,157,178,215,240,250,244,249,262,270,242,212,189][r]
                    if i==12:x=[0,0,140,154,200,231,245,250,243,258,288,236,215,180][r]
                    if i==13:
                        d=[0,0,1097,1130,1172,1196,1221,1211,1205,1215,1233,1180,1154,1174][r]
                    if i==12 and r in (9,10):d-=12
                if i==8 and r>=7:
                    x-=16
                    d-=6
                if i==7 and 8<=r<=12:x-=10
                if i==9 and r==7:y-=7
                if i==12 and r==10:x-=18;y-=17
                if i==12 and r==9:x+=10;y-=14
                if i<8:
                    y+=dl.get(r,[0]*8)[i] if s<0 else 0
                    tx,ty=maskpoint(i,r,s,x,d,y)
                    if i==7 and 8<=r<=12:x+=5
                    loop[s*i%32]=pt(x,d,y+15,s,tx,ty,i,r)
                    continue
                # Rounded swept tufts. Leave the back of the pinna visible beneath them.
                if i in (8,9,10,11,12) and r<=7:
                    k=i-8
                    dx=[[0]*5,[0]*5,[1,-4,-6,-5,-8],[2,-7,-20,9,0],
                        [6,5,-16,14,4],[5,6,7,22,8],[-3,-6,6,22,12],[-2,-3,-10,6,6]][r][k]
                    x+=dx
                    y+=[[0]*5,[0]*5,[0]*5,[9,-7,-21,-4,6],[2,-2,-24,-7,3],
                       [2,3,-13,-6,-5],[5,5,-4,-15,-17],[4,5,1,3,2]][r][k]
                    if i==10 and r in (3,4):d+=12
                    if i==12 and r==6:d+=34
                    if i==11 and r==6:d+=24
                if i in (9,10,11,12) and r in (3,4,5,6):
                    x+=[[7,2,-2,0],[15,16,-5,0],[4,14,7,8],[2,11,16,16]][r-3][i-9]
                    y+=[[-6,-7,2,2],[4,-4,7,8],[3,4,0,7],[1,2,-4,-8]][r-3][i-9]
                if i==12 and r in [5,6,7]:x-=16
                if i==11 and r in [5,6,7]:x-=7
                if i==10 and r==5:x+=9
                if i==10 and r==6:x+=9
                if r>=9 and i>=11:
                    d+=7*sin(.9*i+r*.3)
                    if i==12:x+=14
                    if i==13 and r==10:d+=10
                    if i==11 and r==10:y-=12
                    if r==13 and i in [11,13,15]:y+=17;x+=23;d+=11
                if i==8 and r>=12:x-=4
                loop[s*i%32]=pt(x,d,y,s,x,y-15,i,r)
        rows[r]=[loop[i] for i in range(32)]
    rows[1]=[]
    for i in range(16):
        a=i*pi/8
        rows[1].append(pt(abs(85*sin(a)),974-85*cos(a),43,1 if i<8 else -1,None,30,min(i,16-i)*2,1))
    rows[0]=[pt(0,974,30,1,None,15,0,0)]
    def coords(k,u,v):return data[k]
    def face(r):
        h=7 if r>1 else 3
        return rows[r][-h:]+rows[r][:h+1]
    def hair(r):
        h=7 if r>1 else 3
        return rows[r][h:-h+1]
    ys=[0,20,52,85,113,148,183,225,270,300,331,357,391,440]
    yh=[0,22,61,97,128,168,194,232,265,302,336,369,404,443]
    # Insert a short return under the nose and a second one around the lip.
    # The extra courses end in fans on the cheek instead of continuing into
    # the sides of the head, where they would do little for the silhouette.
    def mouth(r):
        y0,y1=ys[r:r+2]
        nodes=([(0,652,384,0,385),(29,685,375,31,373)] if r==11 else
               [(0,703,420,0,418),(31,706,417,32,416),(61,712,406,65,406)])
        n=len(nodes)-1
        mid=[]
        for i in range(-n,n+1):
            x,d,y,tx,ty=nodes[abs(i)]
            if i<0:
                y+=([0,1] if r==11 else [0,5,15])[abs(i)]
                ty+=([0,1] if r==11 else [0,3,12])[abs(i)]
            mid.append(pt(x,d,y+15,1 if i>=0 else -1,tx,ty,abs(i),r+.5))
        a,b=face(r),face(r+1)
        l,h=7-n,7+n
        cols=np.linspace(0,1,15)
        for part in [slice(0,l),slice(h+1,None)]:
            band('face',a[part],b[part],y0,y1,cols[part],cols[part],coords)
        c=cols[l:h+1]
        ym=(y0+y1)*.5
        band('face',a[l:h+1],mid,y0,ym,c,c,coords)
        band('face',mid,b[l:h+1],ym,y1,c,c,coords)
        for j,k,m in [(l-1,l,mid[0]),(h+1,h,mid[-1])]:
            side=[(a[k],k,y0),(a[j],j,y0),(b[j],j,y1),(b[k],k,y1)]
            for one,two in zip(side,side[1:]):
                tr=[one,two,(m,k,ym)]
                emit('face',[pt[0] for pt in tr],[(cols[i],y,*data[v]) for v,i,y in tr])
    for name,get,yr in [('face',face,ys),('locks',hair,yh)]:
        band(name,[rows[0][0]],get(1),yr[0],yr[1],[.5],extra=coords)
        for r in range(1,13):
            if name=="face" and r in (11,12):mouth(r);continue
            band(name,get(r),get(r+1),yr[r],yr[r+1],extra=coords,
                omit=lambda i:name=='locks' and 7<=r<13 and i in [1,2,15,16])
    # Pinch the helix over the bowl, fan to the concha. Ears grow directly from the temples.
    for s,n in [(-1,'L'),(1,'R')]:
        hole=[rows[7][s*i] for i in range(8,11)]+[rows[k][s*10] for k in range(8,14)]+[rows[13][s*9]]+[rows[k][s*8] for k in range(13,7,-1)]
        rim=[];bowl=[];ear={}
        for i,k in enumerate(hole):
            # ellipse axes aligned with the sweep of the ear
            a=2*pi*(i-1)/16
            ca=cos(a);sa=sin(a)
            x=210+47*sa+6*ca
            d=1011+77*sa+16*ca
            y=351-89*ca-9*sa
            rim.append(pt(x,d,y,s))

            ear[k]=(1006+78*sa+16*ca,356-87*ca)
            ear[rim[-1]]=(1004+73*sa+18*ca,356-85*ca)
        for i in range(12):
            a=2*pi*(i/12-1/16)
            ca=cos(a);sa=sin(a)
            bowl.append(pt(209+35*sa+6*ca,997+54*sa+16*ca,352-63*ca-6*sa,s))
            ear[bowl[-1]]=(1003+54*sa+10*ca,356-62*ca)
        center=pt(195,1014,355,s);ear[center]=(1001,356)
        def ec(k,u,y):return ear[k]
        name='ear'+n
        strip(name,[hole,rim,bowl],[0,.25,.63],extra=ec)
        cap(name,bowl,center,.63,1,ec)
    return rows[13]

def chin(row,neck):
    # Rear jaw narrows into the top fold of the rollneck. Front flows out into the beard.
    chart('nape',(894,630,124,42))
    lower=[]
    for i in range(13):
        s=1 if i<6 else -1
        p=verts[row[round(6+i/12*20)]]
        q=verts[neck[round(3+i/12*10)]]
        lower.append(vtx(.56*p+.44*q+[s*(19 if i in (1,3,9,11) else 0),12 if 2<i<10 else -7,(-8 if i%2 else 0)],mixw('head','neck',.28)))
    band('nape',row[6:27],lower,0,.55)
    band('nape',lower,neck[3:14],.55,1)
    root=row[-6:]+row[:7]+[lower[0]]+neck[3::-1]+neck[-1:-4:-1]+[lower[-1]]
    rings=[root]
    # One uninterrupted beard. The two sinuous valleys are designed into
    # the sections, with the side locks falling back as they enter the tie.
    root_x=[239,263,294,323,354,387,419,451,484,515,544,575,599]
    root_y=[415,425,435,439,442,445,445,442,434,419,395,379,384]
    paint={k:(tx,ty) for k,tx,ty in zip(root,root_x,root_y)}
    def lock(z,front,back,col):
        line=[]
        for j,(x,d,tilt) in enumerate(front+back):
            p=(x,-d,z+tilt)
            k=vtx(p,mixw('chest','head',.32+.68*smooth(z,932,1255)))
            if j<len(front):paint[k]=col[j]
            line.append(k)
        rings.append(line)
    lock(1291,
        [(-143,179,3),(-143,230,0),(-133,256,-2),(-106,268,-3),(-78,247,-5),
         (-62,282,-5),(-22,300,-1),(21,291,6),(44,260,10),(74,275,16),
         (111,261,21),(137,237,22),(144,180,14)],
        [(129,151,5),(98,133,-17),(51,130,-35),(0,133,-42),(-46,130,-37),(-92,135,-24),(-129,153,-6)],
        [(191,466),(214,468),(247,473),(282,475),(329,480),
         (360,480),(397,476),(446,471),(483,463),(516,459),(553,454),(592,447),(623,439)])
    lock(1234,
        [(-155,205,0),(-158,243,-3),(-150,279,-6),(-118,294,-5),(-75,271,3),
         (-60,313,7),(-20,334,8),(26,330,8),(57,291,4),(93,303,6),
         (132,283,9),(161,251,8),(157,212,2)],
        [(134,166,-6),(97,151,-12),(46,149,-18),(0,146,-23),(-46,147,-20),(-92,152,-15),(-132,171,-10)],
        [(172,543),(198,543),(227,544),(264,546),(314,550),
         (347,543),(399,537),(453,532),(495,533),(531,535),(582,538),(623,538),(662,536)])
    lock(1170,
        [(-134,221,-2),(-125,265,1),(-98,297,2),(-65,303,5),(-36,294,6),
         (0,330,-1),(38,337,-4),(74,318,-10),(93,290,-6),(119,275,-4),
         (138,252,4),(137,211,5)],
        [(110,189,1),(73,174,-5),(27,172,-4),(-26,171,-5),(-76,181,-5),(-113,192,-5)],
        [(187,614),(221,611),(263,610),(289,611),(328,610),
         (378,617),(444,622),(511,623),(552,620),(602,611),(632,606),(648,599)])
    lock(1108,
        [(-71,235,3),(-71,273,5),(-47,299,1),(-17,311,-5),(4,297,-8),
         (31,323,-6),(65,306,1),(88,276,5),(89,243,7)],
        [(71,215,4),(35,201,0),(-1,193,2),(-34,202,3),(-57,214,4)],
        [(285,690),(298,688),(331,690),(381,693),(418,700),
         (452,694),(493,688),(535,680),(566,674)])
    # Gather. A wrapped cord and a short brush with a turned end
    for z,w,front,back,off,n,mid in [
        (1051,36,-299,-232,10,10,3),(1023,31,-297,-235,10,8,2),
        (989,48,-326,-230,2,8,2),(953,36,-330,-246,-6,6,2),
        (922,17,-307,-267,0,6,2)]:
        loop=[]
        for i in range(n):
            a=(i-mid)*2*pi/n
            p=(off+w*sin(a),(back+front)/2-(back-front)*.5*cos(a),z)
            loop.append(vtx(p,mixw('chest','head',.32+.68*smooth(z,932,1255))))
            if z==1051 and i<7:
                paint[loop[-1]]=(419+40*sin(a),771+sin(a)*2)
        rings.append(loop)
    def guide(k,u,v):return paint.get(k,(419,450+v))
    # Chart runs down the rear left. Keep the courses aligned at the grooves.
    ys=[0,48,110,170,240,297,346,395,432,468]
    for j in range(9):
        au=[12,12,12,11,8,6,4,4,4,4]
        def uv(k):
            n=len(rings[k]); split=au[k]
            return np.r_[np.linspace(0,.725,split+1),np.linspace(.725,1,n-split+1)[1:]]
        band('whiskers',close(rings[j]),close(rings[j+1]),ys[j],ys[j+1],uv(j),uv(j+1),extra=guide)
    band('whiskers',close(rings[-1]),[vtx((22,-269,902),mixw('chest','head',.32))],ys[-1],485,uv(9),[.5],guide)
