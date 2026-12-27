from core import *
def dress(m):
    p=m.p
    def bend(a,b,move):
        d=p[b]-p[a];n=np.linalg.norm(d)
        gauge=np.clip(n,12.4,17.6)
        p[move]+=d*(gauge/n-1)*(1 if move==b else -1)
    for B in [1,-1]:
        rows=m.arc[B]
        for i in (4,20,23,26):
            for j,(a,b) in enumerate(zip(rows[i],rows[i+1])):
                bend(a,b,b)
        # Pinch the ends of the steps into the seam allowance.
        for i,breaks in [(20,[6,12] if B==1 else [5,10]),(23,[5,12] if B==1 else [10])]:
            for j in breaks:
                for h in [i,i+1]:
                    a,b=rows[h][j:j+2]
                    delta=(p[b]-p[a])*[.31,0,.31]
                    p[b]-=delta;p[a]+=delta
    cut={v:i for i,v in m.fields.items()}
    for B in (2,-2):
        for i in (3,7,11):
            for j in range(12):
                a,b=cut[B,i,j],cut[B,i+1,j]
                bend(a,b,b)
    for B in [1,-1]:
        for j,(a,b) in enumerate(zip(m.arc[B][8],m.arc[B][9])):
            d=p[a]-p[b]
            if np.linalg.norm(d)>17.85:
                n=np.linalg.norm(d)
                p[a]-=d*((n-17.75)/n)

def returns(m):
    from form import Cut
    from cutlead import lengths
    # The forward sheets turn back inside the side slit, hiding the daylight
    # at three-quarter angles. Share the face colour along the original seam.
    g=Cut('body')
    g.p=list(m.p);g.w=list(m.w)
    uv=m.uv.copy()
    mask=(m.tag=='chest')[:,None]
    f=uv[:,:,0]
    ext=np.clip((uv[:,:,1]-.616)/.05,0,1)*.038
    uv[:,:,0]=np.where(mask,f+ext*np.clip((.5-f)*2,-1,1),f)
    g.f=m.f.tolist();g.uv=uv.tolist();g.tag=m.tag.tolist();g.label=m.label.tolist()
    for j,s in [(0,-1),(20,1)]:
        for r in range(17,28):
            a=m.arc[1][r][j]
            if r==17:
                last=a;edge=a;L=j/20
                continue
            if r in (21,24,27):
                m.p[a][0]+=s*6
                m.p[a][2]+=13
            pt=m.p[a].copy()
            pt[0]-=s*[19,21,24,24,29,36,36,41,47,47][r-18]
            pt[2]+=[8,7,3,3,13,6,6,16,14,14][r-18]
            b=g.pt(pt,dict(zip(bones,m.w[a])))
            m.fields[b]=(1,r,j+s)
            l=j/20-.038*s
            verts=[last,a,b,edge]
            q=[(L,lengths[r-1]),(l,lengths[r]),(j/20,lengths[r]),(j/20,lengths[r-1])]
            if r==18:verts.pop();q.pop()
            g.face(verts,q,'chest',s<0,('web' if r==18 else 'lap' if r in (21,22,24,25,27) else 'hip' if r<21 else 'hem')+'1')
            last=a;edge=b;L=l
    g.final();m.__dict__.update(g.__dict__)

def waist(M):
    b=M[1]
    for h,(B,r,j) in b.fields.items():
        if B==1 and 8<=r<=14:
            # Fold the belly back above the waist cord when the torso curls.
            a=smooth((6-abs(j-9))/4)*[0,.12,.215,.39,.28,.10,.03][r-8]
            b.w[h]*=1-a;b.w[h,bones.index('hips')]+=a
        if B==-1 and r>=24 and j<3:
            q=smooth((r-24)/2)*smooth((3-j)/2.7)
            b.p[h]-=[q*28,q*5,q*19]
            if j==1 and r in (26,27):b.p[h]+=[0,-6,-2]
        if B==-1 and r>=26 and j in (3,4):b.p[h]+=[3,-5,4]
        if B==-1 and j==7 and r==25:b.p[h]+=[-4,4,-6]
        if B==-1 and j==1 and r in [26,27]:b.p[h]+=[-4,6,-6]
        if B==-1 and r>=25 and j in (5,6):b.p[h]+=[-6,5,-14]

def gusset(m):
    for base,s in [(41,-1),(293,1)]:
        for h in range(base,base+36):
            r=(h-base)//12
            m.p[h][0]=mix(s*89,m.p[h][0],[.884,.856,.943][r])
            m.p[h][2]*=[.902,.883,.936][r]
            a=([.208,.291,.245] if s>0 else [.084,.07,.04])[r]
            m.w[h]*=1-a;m.w[h,bones.index('hips')]+=a
def darts(m):
    for h,(B,r,j) in m.fields.items():
        if B!=1: continue
        if 10<=r<=13:
            a=smooth((j-12)/4)*smooth((20-j)/3)
            m.p[h]+=np.array([[0,0,0], [14,0,19], [18,0,19],[0,0,0]][r-10])*a
            if r==10:m.p[h][0]-=a*5
        if r==18 and 10<=j<=14 and h!=399:
            a=[-.073,.34,.258,.16,0][j-10]
            m.w[h]*=1-a;m.w[h,bones.index('skirtF')]+=a

def elbow(m):
    # Flatten the inside turn of the left elbow. The outer shield edge doesn't move.
    for h,d in {373:[1,2,1],360:[3,7,4],371:[3,4,4],395:[3,0,3],407:[2,0,2],383:[2,2,3],372:[2,2,2]}.items():
        m.p[h]+=d

def hem(m):
    # Account for the small increase in standing width as the legs part.
    for h,(side,row,j) in m.fields.items():
        if side==1 and row>=25 and j in (0,20):
            m.p[h][0]-=np.sign(m.p[h][0])*(2 if row==25 else 6)
