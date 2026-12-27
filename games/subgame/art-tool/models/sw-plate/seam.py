"""Adjustments to the cut after fitting the accepted garments."""
from core import *
def square(m):
    for h,(side,r,j) in m.fields.items():
        if abs(side)==1 and 5<=r<=10:
            s=np.sign(j-10)
            h0=min(j,20-j)
            u=smooth((abs(j-10)-2)/4)
            if r<10:
                a=[2,9,17,24,21][r-5]
                gain=[.08,.35,.89,1,1][min(h0,4)]
                if r==9 and s>0:
                    gain=[0,.14,.33,.58,.62,.66][min(h0,5)]
                dx=a*gain*u
            else:
                dx=([0,1,5,15,21,22] if s<0 else [1,3,0,4,5,5])[min(h0,5)]*u
            if s<0 and r in (7,8,9):
                dx*=[1,.9,.48,.81,1][min(h0,4)]
            # Roll the broadened faces under the arms, leaving room in
            # the actual arm sockets for the old and new forearms.
            shift=dx
            if h0>=2 and r<=8:m.p[h,2]-=side*dx*.38
            if h0>=3 and r==9:m.p[h,2]-=side*dx*.21
            if r>=9 and (h0>2 or s<0):shift-=dx*[.18,.35,.5,.64,.58,.41][min(h0,5)]
            if side<0 and s>0 and r>=6:shift-=dx*.27
            if s>0 and h0<4 and r>=6:shift=dx*(.12 if r>7 else .58)
            if s>0 and r==10 and h0<4:shift=0
            if s>0 and r==8 and h0==3:shift+=dx*.34
            if s<0 and r==8 and h0==3:shift+=3
            if side==1 and r==7 and j in (18,19,20):
                shift=dx
                if h0==2:m.p[h,2]+=dx*.38
            m.p[h,0]+=s*shift
        if side==-2 and r in (2,3,4) and j in (1,11):
            m.p[h,0]-=4 if r<4 else 2
def panel(m):
    # The two free edges of the centre slit are already turned over.
    # Cut a wide inward box pleat between them. Keep the seam edges welded.
    from form import Cut
    g=Cut('body')
    for key in ['p','w','f','uv','tag','label']:setattr(g,key,list(getattr(m,key)))
    top=m.arc[1][17][10]
    b=[top]*5
    oldv=0.
    for i,r in enumerate(range(18,28)):
        l=[q for q,d in m.fields.items() if d==(1,r,10) and q!=m.arc[1][r][10]][0]
        h=m.arc[1][r][10]
        if r>18:
            m.p[l,0]-=9
            m.p[l,2]-=9 if r==19 else 12
        f=i/9
        row=[l]
        y=(m.p[l,1]+m.p[h,1])*.5
        for j in range(1,4):
            if j==1:
                x=-86-54*f;z=128+8*f
                w=m.w[l]*.87;w[bones.index('skirtF')]+=.13
            if j==2:
                x=-4;z=112+8*f
                w=(m.w[l]+m.w[h])*.305;w[bones.index('skirtF')]+=.39
            if j==3:
                x=112+32*f;z=137+24*f
                w=m.w[h]*.87;w[bones.index('skirtF')]+=.13
            y1=y+(-2 if r in (21,24) else 8) if r<26 else (565 if r==26 else 549)
            if r in (21,24):z-=10
            if r==27:z-=12
            if r==18:
                x,z=[(-50,119),(-3,111),(43,128)][j-1]
            if r in (20,23,26) and j==1:
                y1+=20;z-=10
            if r in (21,24,27) and j==3:
                z+=-3 if r==21 else 10
                y1-=7
            if r==19 and j==3:x=93;z=142
            a=g.pt((x,y1,z),dict(zip(bones,w)))
            row.append(a);m.fields[a]=(3,r,j)
        row.append(h)
        v=[.137,.21,.279,.327,.459,.622,.69,.823,.949,1][i]
        for j in range(4):
            vtx=[b[j],row[j],row[j+1],b[j+1]]
            tx=[(j/4,oldv),(j/4,v),((j+1)/4,v),((j+1)/4,oldv)]
            if not i:vtx.pop();tx.pop();tx[0]=(.5,0)
            g.face(vtx,tx,'lining',False,'lining')
        oldv=v;b=row
    g.final();m.__dict__.update(g.__dict__)
    # Offsets and four-bone weights from the fit of the pleat.
    for k,(d,q) in json.loads(Path('folds.json').read_text()).items():
        h=int(k)
        m.p[h]+=d
        m.w[h,[bones.index(j) for j in ('hips','legR','legL','skirtF')]]=np.array(q)/sum(q)
def clearance(M):
    b,l=M[1],M[3]
    # Ease the trousers at the raised right thigh. Leave every metal vertex
    # and the entire exchange loop at the original weights.
    l.w[53:65]*=.69
    l.w[53:65,bones.index('hips')]+=.31
    # Relieve the turn where the upper sleeve folds inside the shoulder.
    for h,d in {1234:[0,-6,-6],1235:[0,-8,-6],1236:[5,-25,-11],
            1248:[0,-3,0],1249:[-14,-9,-3],1260:[0,-2,0],1261:[-10,-2,0]}.items():
        b.p[h]+=d
    # Uniformise the weight gradients at the most highly loaded edges.
    for h,weights in json.loads(Path("gauge.json").read_text()).items():
        b.w[int(h)]=[weights.get(k,0.) for k in bones]
    b.p[226,2]+=3
    b.p[227,2]+=1.7
    b.p[718,0]+=8
    b.p[737,0]+=4
    b.p[738,0]+=4
    b.p[225,0]-=1.6
    b.p[390]+=[0,-6.2,6.2]
    # Final millimetre corrections to the sleeve turns and the adjoining panels.
    for h,offset in json.loads(Path("tucks.json").read_text()).items():
        b.p[int(h)]+=offset
    # The outer corners can carry the width while the crease under the
    # moving arm stays recessed for a shield or either set of sleeves.
    b.p[211,0]-=8
    b.p[212]+=[-20,0,5]
    b.p[733]+=[19,0,-8]
