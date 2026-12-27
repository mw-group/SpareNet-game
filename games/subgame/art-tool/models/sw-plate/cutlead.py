"""Pattern changes for the heavy coat. Same armholes, anchors and exchange cuts."""
from core import *
# Two opposed half patterns. Offsets for the irregular lower edges, in mm.
parts={
 1:[([0,10,20],[6,-6]),([0,10,15,20],[-7,6,-1]),([0,11,20],[2,-2]),
    ([0,6,12,20],[-12,-2,25]),([0,5,12,20],[5,17,-16]),([0,6,14,20],[6,-3,3])],
 -1:[([0,20],[0]),([0,9,20],[-19,10]),([0,20],[0]),
    ([0,5,10,20],[-6,-29,14]),([0,10,20],[20,-14]),([0,5,12,20],[7,1,-6])]}
lengths=[0,.048,.086,.131,.173,.185,.233,.29,.35,.363,.421,.501,.512,.525,.544,.565,.576,
         .616,.666,.696,.71,.724,.771,.831,.844,.898,.981,1]
def grade(m,fields,arc):
 # Keep a square cross section above the cord. Relief at the inner arm.
 for ii,(B,i,j) in fields.items():
    if abs(B)!=1 or i>17:continue
    x,y,z=m.p[ii]
    t=(j-10)*pi/20;u,l=sin(t),cos(t)
    if i in (2,3):
        if B>0:
            z+=[17,14][i-2]*l**.64
            y+=[3,4][i-2]*l
        else:
            z-=[14,11][i-2]*l**.65
            y+=[2,3][i-2]*smooth((abs(u))/.35)*l
        x+=u*(4 if i==2 else 0)
    if 3<=i<=11:
        if i in [4,5,8,9]:
            row=int(i>5)
            cuts,steps=parts[B][row]
            y+=steps[np.searchsorted(cuts[1:-1],j-.5)]*smooth((1-abs(u))*5)
        if i in (6,7,8,9,10,11):
            x+=u*[3,1,-8,-1,(8 if u>0 else 20),32][i-6]
            if i>=8:x+=u*l**.7*[2,1,5,6][i-8]
            if i in (8,9,10):
                # set in underneath the arm
                x+=u*smooth((abs(u)-.40)/.48)*smooth((1.-abs(u))/.12)*([0,0,0] if u>0 else [18,17,7])[i-8]
    if 12<=i<=17:
        w=[203,222,227,225,212,226][i-12]
        x=w*sp(u,.81)
        if i in (12,13,14,15,16,17) and B>0:
            x=mix(x,m.p[ii][0],smooth((.96-abs(u))/.22))
            if i==16 and j in (17,18,19):x-=9
            if i==16 and j==17:y+=11
            if i in (12,13,14,15) and abs(u)>.81:x-=u*[8,9,3,3][i-12]*smooth((abs(u)-.81)/.14)

        if i==17:
            if j==18:x-=9;y+=6;z+=13
            if j in (0,20):z=-19
            elif B<0:z-=abs(u)**4*23
        if i<17 and B==1 and j>=13:x+=6*smooth((j-12)/3)*l
        if B<0 and i==17 and j>=12:z=max(z,-127)
    m.p[ii]=np.array([x,y,z])
 # Lower pattern, crossed at centre front, lapped front over back at the side.
 # Reuse old points, add a return for the third course.
 for B in (1,-1):
    tag='chest' if B==1 else 'back'
    rows=arc[B]
    dup={i:idx for idx,(bb,i,j) in fields.items() if B==1 and bb==1 and j==10 and i>=18 and idx!=rows[i][10]}
    last=rows[17];oldd=last[10]
    for i in range(18,28):
        if i>=26:
            rows.append([m.pt([0,0,0],'hips') for j in range(21)])
            if B==1:dup[i]=m.pt([0,0,0],'hips')
        r=rows[i]
        level=i-18
        row=3 if i<=21 else 4 if i<=24 else 5
        cuts,steps=parts[B][row]
        turn=i in [21,24,27]
        Y=[901,866,838,838,766,665,665,603,534,534][level]
        width=([242,248,253,238,249,257,242,249,256,241] if B>0 else
               [219,229,239,224,233,249,234,248,266,251])[level]
        depth=([174,186,199,184,196,211,196,205,218,203] if B>0 else
               [141,155,187,172,208,235,220,247,271,256])[level]
        def placepoint(j,idx,extra=False):
            s=1 if j>=10 and not extra else -1
            t=abs(j-10)/10
            F=B>0
            # A broad face terminating in a straight flange at the side.
            x=s*width*np.interp(t,np.arange(11)*.1, [0,.188,.365,.54,.711,.83,.911,.967,.991,1,1.012] if F else
                [0,.199,.386,.558,.706,.827,.915,.968,1,1.018,1.025])
            z=B*depth*np.interp(t,np.arange(11)*.1,[1,1,.991,.966,.924,.837,.685,.452,.234,0,-.306] if F else
                [1,.991,.981,.959,.926,.878,.814,.738,.602,.451,.258])
            step=steps[np.searchsorted(cuts[1:-1],j-.25)]
            sc=[0,.46,1,1,.33,1,1,.29,1,1][level]
            y=Y+sc*(step+4*sin(1.13*j+B+row*.8)+3.6*cos(j*.51+row))
            if turn:y+=1
            n=5*sin(.76*j+.4*row+B)+3*cos(1.8*j+B)
            z+=n*(1-.68*t);x+=s*t*n*.69
            if not F:
                # leave the pocket for the flask behind the left hip
                z-=(1-smooth((j-7)/6))*[1,7,5,5,31,43,43,45,51,51][level]*(1-t**4)
                if j>10 and i in (18,19,20,21):
                    z=max(z,-[109,115,139,124][level]-max(abs(x-124)-31,0)*.43)
                if t>=.8:
                    z=mix(z,-[34,52,71,72,84,90,90,101,109,109][level],smooth((t-.8)/.20))
                    if t<1:z-=16
                    if t>.87:z-=9*smooth((i-17)/4)
                    x-=s*smooth((t-.70)/.29)*[17,23,31,31,38,44,44,54,67,67][level]
                w='skirtB'
            else:
                if j==10:
                    x=(1 if extra else -1)*[14,20,23,23,29,35,35,39,44,44][level]
                    z+=(-20 if extra else 22)
                    if not extra and i==18:x+=22;z-=14
                if j>=11 and j<=14 and i in (18,19):z+=9 if i==18 else 12
                if t>.89:
                    z=mix(z,[1,-4,-15,-15,-23,-29,-29,-34,-40,-40][level] if t<.99 else -[50,72,92,92,99,110,110,123,130,130][level],1)
                    x+=s*(t-.88)*43
                k='L' if s>0 else 'R'
                w=blend('hips',blend('leg'+k,'skirtF',.12 if s>0 and i<=21 else .07),[.675,.70,.70,.70,.86,.86,.86,.94,.94,.94][level])
            m.p[idx]=np.array([x,y,z])
            fields[idx]=(B,i,j)
            m.w[idx]=[weight(w).get(n,0) for n in bones]
        for j,idx in enumerate(r):placepoint(j,idx)
        if B==1:placepoint(10,dup[i],True)
        lbl=('web' if i==18 else 'lap' if turn or i in (22,25) else 'hip' if i<=20 else 'hem')+str(B)
        v0,v1=lengths[i-1:i+1]
        m.strip(last,r,tag,v0,v1,B<0,lbl,[9] if B>0 else [])
        if B>0:
            m.face([last[9],r[9],dup[i],oldd],[(.45,v0),(.45,v1),(.473,v1),(.473,v0)],tag,False,lbl)
            oldd=dup[i]
        last=r

def mantle(m,fields,arc):
 # Slab, folded gusset and two lower turns. Positions in the upper arm's frame.
 for s,k in sides:
    j=0 if s<0 else 20
    base=[arc[1][i][j] for i in range(8,1,-1)]+[arc[-1][i][j] for i in range(3,8)]
    last=base;prev=0
    origin=pivot['arm'+k];d1=(pivot['fore'+k]-origin)/315
    U=np.array([s*.642788,.766044,0])
    # Longitudinal sections from the front welt over the crown of the shoulder
    # to the back welt. Keep the centre roof line planar all the way to the lip.
    rows=[
     [(67,-3,119),(65,44,108),(38,93,70),(12,101,0)],
     [(100,0,131),(113,49,123),(109,108,79),(89,113,0)],
     [(141,0,139),(160,49,132),(173,119,85),(164,122,0)],
     [(177,0,146),(200,56,143),(231,127,99),(240,129,0)],
     [(177,0,131),(199,50,129),(225,116,88),(236,114,0)],
     [(127,0,105),(126,47,92),(125,72,57),(123,85,0)],
     [(165,0,86),(167,39,75),(171,68,44),(176,79,0)],
     [(207,0,94),(218,51,85),(237,99,56),(245,108,0)],
     [(207,0,79),(218,45,71),(235,87,45),(242,93,0)],
     [(189,0,68),(197,37,56),(205,61,32),(211,70,0)],
     [(218,0,72),(233,48,63),(253,77,39),(261,87,0)],
     [(227,0,76),(247,54,69),(275,89,51),(286,96,0)],
     [(226,0,61),(246,46,56),(273,78,41),(284,81,0)]]
    inner=[
     [(144,-114,0),(112,-72,64),(85,-39,103)],
     [(161,-142,0),(131,-108,78),(113,-59,128)],
     [(175,-89,0),(157,-62,57),(133,-32,97)],
     [(191,-117,0),(173,-91,83),(167,-64,144)],
     [(191,-102,0),(173,-78,74),(167,-56,131)],
     [(168,-52,0),(155,-42,41),(134,-26,83)],
     [(200,-61,0),(182,-49,38),(167,-31,69)],
     [(231,-81,0),(212,-67,57),(200,-44,87)],
     [(231,-66,0),(212,-55,47),(200,-37,73)],
     [(211,-53,0),(190,-41,30),(180,-25,55)],
     [(256,-62,0),(238,-56,34),(219,-29,58)],
     [(274,-78,0),(252,-66,37),(231,-40,62)],
     [(274,-63,0),(252,-53,30),(231,-32,49)]]
    for i,v in enumerate([.13,.231,.325,.45,.485,.515,.547,.675,.71,.736,.832,.951,1]):
        a=[]
        for j,idx in enumerate(base):
            jj=min(j,12-j);back=j>6
            D,r,z=rows[i][jj-3] if jj>=3 else inner[i][jj]
            if back:
                D+=min(jj,6-jj)*[0,1,4,5,5,2,3,5,5,6,7,11,11][i]
                z+=min(jj,6-jj)*[1,1,1,2,2,1,2,2,2,3,4,5,5][i]
            if jj not in [0,6]:D+=3*sin(j*2.14+s)*s
            if i>=10 and jj<3 and s>0:r+=6
            z=(z if not back else -z)
            p=origin+d1*D+U*r+[0,0,z]
            fac=[.22,.41,.5,.5,.5,.73,.82,.82,.82,.917,.984,.984,.984][i]
            if jj<3:fac=[.125,.213,.333,.436,.436,.585,.74,.82,.82,.92,.985,.985,.985][i]
            if jj==6 and i==0:fac=.36
            if i in (6,7,8):fac=.917
            if jj<3:
                # two soft, vertical tucks inside the armhole
                path=[[(163,1316,-4),(174,1347,49),(192,1391,97)],
                      [(171,1264,-5),(180,1297,69),(192,1330,125)],
                      [(180,1322,-5),(188,1346,54),(200,1374,107)],
                      [(184,1240,-5),(189,1267,83),(211,1297,141)],
                      [(195,1248,-5),(199,1275,73),(218,1302,128)],
                      [(209,1316,-4),(215,1337,41),(224,1365,75)],
                      [(211,1266,-6),(217,1282,38),(231,1313,61)],
                      [(185,1217,-6),(194,1242,48),(219,1262,75)],
                      [(197,1216,-6),(202,1241,38),(221,1262,60)],
                      [(191,1195,-6),(201,1211,24),(217,1240,47)],
                      [(197,1180,-6),(204,1204,22),(224,1237,51)],
                      [(191,1160,-6),(197,1189,34),(215,1218,59)],
                      [(205,1166,-6),(206,1194,26),(220,1221,46)]]
                x1,y1,z1=path[i][jj]
                if s>0 and jj in (1,2) and i in (7,8):
                    x1+=6
                    y1+=6
                    if not back:z1-=8
                if s>0 and i>=10 and jj<=1:
                    x1+=6;y1+=7
                    if back:z1-=5
                if back:z1=-z1-11;y1-=jj*6
                if i==6 and jj==1 and not back:x1-=3 if s>0 else 2;y1+=9
                if i==6 and jj==0:y1+=7
                if i==8 and jj==1 and not back:x1-=2;y1-=4
                if s>0 and i in (7,8) and jj==1 and not back:x1-=6;y1+=5;z1+=6
                pt=np.array([s*x1,y1,z1])
                fac=[.11,.245,.358,.5,.5,.69,.917,.917,.917,.959,.984,.984,.984][i]
                tr=stand(-2)[bones.index('arm'+k)]
                p=np.linalg.solve(mix(np.eye(3),tr[:3,:3],fac),pt-fac*tr[:3,3])
            a.append(m.pt(p,blend('chest','arm'+k,fac)));fields[a[-1]]=(s*2,i,j)
        lbl='yokefold' if i in (0,1,5,6,9,10) else 'slab' if i<=4 else 'sleeve'
        m.strip(last+last[:1],a+a[:1],'yoke'+k,prev,v,s<0,lbl+k)
        prev=v;last=a
 for fi,(face,key) in enumerate(zip(m.f,m.label)):
    if key.startswith('slab') and any(fields[q][2]<3 or fields[q][2]>9 for q in face):m.label[fi]='gusset'+key[-1]
def ease(m):
 for idx,(B,i,j) in m.fields.items():
    x,y,z=m.p[idx]
    sg=np.sign(x)
    if abs(B)==1 and 7<=i<=10:
        h=abs(j-10)
        x+=sg*smooth((h-4)/5)*([4,12,8,2] if sg>0 else [4,12,7,1])[i-7]
        if i>=8:
            y+=smooth((h-3)/6)*[23,23,15][i-8]
            if i in (8,9):z+=B*6*smooth((h-2)/5)*smooth((10-h)/2)
    if abs(B)==2:
        q=min(j,12-j)
        if q<=2:
            if i<6:
                x+=sg*[9,9,7,5,3,1][i]*[1,.8,.3][q]
                y+=[22,21,19,20,20,8][i]*[1,.78,.22][q]
            if i in (9,10,11,12):
                x+=sg*([0,2,6,6] if sg<0 else [0,0,0,0])[i-9]*[1,.72,0][q]
                y+=[0,2,4,4][i-9]*[1,.5,0][q]
        if q>=3 and i in (1,2,3,4,7,8,10,11,12):
            lay=1 if i in (3,4) else .66 if i==2 else .3 if i==1 else 0
            x+=sg*lay*(4+(q-3)*6)
            y-=lay*(23+9*(q-3)/3)
            if i in (7,8):
                x+=sg*(14+1*(q-3));y-=19;z+=np.sign(z)*max(0,6-q)*2
            if i in (10,11,12):
                amt=.45 if i==10 else 1
                x+=sg*amt*((16 if j==9 else 11)+3*(q-3));y-=amt*(15 if j==9 else 18);z+=amt*np.sign(z)*max(0,6-q)*3
        if q>=3 and 1<=i<=4:
            w=blend('chest','arm'+('L' if sg>0 else 'R'),[.22,.46,.582,.582,.582][i])
            m.w[idx]=[w.get(n,0) for n in bones]
            if q>=5:y+=lay*13
            if q==6 and i in (3,4):x-=sg*8;y-=2
        if q in (1,2) and i in (3,4):
            x+=sg*(-4 if q==1 else -12)
            y-=8 if q==1 else 31
            z+=np.sign(z)*(10 if q==1 else 8)
    m.p[idx]=np.array([x,y,z])
    if abs(B)==2 and min(j,12-j)>=3 and i>=6:
        # Along the arm, increasing the clearance at the lip.
        over=[.04,.45,.86,1][min(j,12-j)-3]
        L=[6,17,17,19,25,35,35][i-6]
        R=[1,1,1,1,1,6,6][i-6]
        m.p[idx]+=np.array([sg*(.766*L+.643*R),-.643*L+.766*R,np.sign(z)*(6-min(j,12-j))*3.6])*over
