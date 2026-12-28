"""Final silhouette and pose corrections on the numbered construction loops."""
import numpy as np
def shape(m):
    V,W,S,mix,blend=m.V,m.W,m.smooth,m.mix,m.blend
    # Share the jaw rotation through the band collar.
    for i in range(709,745):
        x,d,y=V[i]
        W[i]=blend(W[i],{'head':1},S(305,282,y)*.45)
    for i in range(370,382):
        W[i]=mix('head','neck',.24)
    for i in range(288,312):
        W[i]=mix('head','neck',.18)
    # Shape the waist, leaving room for the low arms in sad.
    for i in range(745,969):
        x,d,y=V[i]
        r,j=divmod(i-745,16)
        side='R' if x>0 else 'L'
        l=min(j,16-j)
        V[i][0]*=1-.10*S(345,435,y)*S(590,500,y)*S(42,77,abs(x))
        if l in (3,4,5) and r==3:
            V[i][2]-=10
            V[i][0]*=.95
            W[i]=mix('chest','arm'+side,.32)
        if d<0 and r>=8:
            V[i][1]+=S(0,-56,d)*S(512,565,y)*S(656,593,y)*12
        if r>=8 and x!=0:
            f=[.01,.10,.19,.24,.4,.60][r-8]
            W[i]=mix('hips','leg'+side,f)
    for side,s in [('R',1),('L',-1)]:
        for i in range(m.groups['arm'+side],m.groups['hand'+side]):
            r,j=divmod(i-m.groups['arm'+side],10)
            x,d,y=V[i]
            a=(j+.5)*np.pi/5
            off=[20,20,21,19,24,24,24,24,19,13,12,12][r]
            off*=.31+.69*(max(0,-np.sin(a))**1.8)
            V[i]+=[s*off*.82,0,-.57*off]

        for i in range(m.groups['hand'+side],m.groups['hand'+side]+96):
            V[i]+=[s*14,-1,-6]
        for i in range(m.groups['leg'+side],m.groups['leg'+side]+220):
            x,d,y=V[i]
            r,j=divmod(i-m.groups['leg'+side],10)
            if r==0:
                V[i][1]*=.86
                W[i]=mix('hips','leg'+side,.77)
            if r<13:

                g=S(680,840,y)
                wt=S(704,789,y)*(1-S(-17,15,d))+g*S(-17,15,d)
                if r in range(1,12):W[i]=mix('leg'+side,'shin'+side,wt)
                if d>0:
                    V[i][1]*=1-.23*S(650,719,y)*S(860,805,y)
        for i in range(970+(0 if s==1 else 45),1015+(0 if s==1 else 45)):
            r,j=divmod(i-970-(0 if s==1 else 45),9)
            u=min(j,7-j) if j<8 else 0
            x,d,y=V[i]
            V[i][1]+=[-1,-5,-7,-10,-12][r]
            V[i][0]*=.96
    for side,s in [('R',1),('L',-1)]:
        # Blend a moving slit edge into the apron belt.
        for i in range(970+(0 if s==1 else 45),1015+(0 if s==1 else 45)):
            r,j=divmod(i-970-(0 if s==1 else 45),9)
            u=min(j,7-j) if j<8 else 0
            x,d,y=V[i]
            if u==0:
                V[i][0]+=[2,5,10,12,13][r]*s
            f=[.025,.205,.505,.66,.67][r]
            W[i]=mix('hips','leg'+side,f)
            V[i][1]-=[1,8,14,12,10][r]*(1-.066*u*u)
        st=m.groups['leg'+side]
        for i in range(st,st+10):
            j=i-st
            V[i][2]+=8+6*(j in (0,8,9))
            V[i][0]+=s*3*(j in (0,8,9))
            W[i]=mix('hips','leg'+side,.76 if j in (1,2,3,4,5,6,7) else .54)
        for i in range(st+10,st+20):
            if i-st in [10,19,18]:
                W[i]=mix('hips','leg'+side,.92)
                V[i][0]+=s*3
                V[i][2]+=4
    for i in [953,961,1060]:
        V[i][2]-=14
        W[i]={'hips':.65,'legR':.175,'legL':.175}
    for i in [937,945]:
        V[i][2]-=6
    for side,s in [('R',1),('L',-1)]:
        st=m.groups['arm'+side]
        for i in range(st,st+90):
            r,j=divmod(i-st,10)
            if r==8:V[i][2]+=2
            if r<4:
                a=(j+.5)*np.pi/5
                t=np.sin(a)
                V[i][0]=s*([129,144,156,164][r]+[34,34,34,30][r]*t)
                V[i][2]=[383,406,425,436][r]-[27,27,25,21][r]*t+1.8*np.sin(a*2+.5+r)
            if r==8:V[i]+=[s*2,0,2.5]
            if r==4:V[i][2]+=8
            if r==5:V[i][2]+=2
    for i in range(809,873):
        W[i]=blend(W[i],{'hips':1},[.31,.75,.85,.94][(i-809)//16])
    W[969]={'hips':1}
    for i in [973,974,1018,1019]:
        V[i][1]-=4
        V[i][2]+=5
    for i in [32,40]:V[i][2]=164
    for i in [56,64]:V[i][2]=172
    for i in [8,16]:V[i][2]=155
    for j in range(9,16):
        V[j][1]+=2
        V[j][2]+=1
        V[j+24][1]-=1.5
        V[j+382][1]+=3
        V[j+382][2]-=4
    for j in [448,449]:
        V[j][2]+=2
    V[425][1]-=4
    V[1014][0]-=2.3
    V[1059][0]+=2.3
    for side,s in [('R',1),('L',-1)]:
        st=m.groups['arm'+side]
        # Grade around the armhole to keep sleeve volume under axial rotation.
        for i in range(st+10,st+20):
            W[i]=mix('chest','arm'+side,.92)
        for j,i in enumerate([764,748,749,750,766,782,798,797,796,780]):
            k=i if s>0 else i+16-2*((i-745)%16)
            a=(j+.5)*np.pi/5
            W[k]=mix('chest','arm'+side,.13787+.11561*np.sin(a)+.01347*np.cos(a))
            W[st+j]=mix('chest','arm'+side,.70415+.14787*np.sin(a)+.13870*np.cos(a))
