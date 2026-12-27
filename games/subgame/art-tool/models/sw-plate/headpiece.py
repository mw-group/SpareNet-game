"""The retained portrait and the folded rim of the six-sheet cap, in glTF millimetres."""
from form import Cut,loop,charts
from core import *

# Reserve original texel density around the eyes. Compress the nape and neck.
xs=np.linspace(5,396,29)
ys=np.linspace(7,223,14)
us=np.interp(np.arange(29),[0,6,8,9,19,20,22,28],[0,25,34,41,181,188,197,222])/222
vs=np.interp(np.arange(14),[0,3,7,10,11,13],[0,50,105,141,150,160])/160
patches={'face':(0,712),'earR':(1096,1128),'lobeR':(1128,1134),'earL':(1134,1166),'lobeL':(1166,1172)}
def portrait_uv(key):
    a,b=patches[key]
    r=hero.mesh(0)
    source=r['TEXCOORD_0'][r['f'][a:b]].astype(float)*1024
    if key=='face':
        dst=np.stack([np.interp(source[:,:,0],xs,us),np.interp(source[:,:,1],ys,vs)],2)
    else:dst=(source-source.min((0,1)))/np.ptp(source,axis=(0,1))
    return source,dst

def head():
    m=Cut('head')
    P,W,F=old(0)
    weld={}
    for key,(a,b) in patches.items():
        for tri,q in zip(F[a:b],portrait_uv(key)[1]):
            f=[]
            for i in tri:
                loc=tuple(P[i])
                if loc not in weld:weld[loc]=m.pt(loc,dict(zip(bones,W[i])))
                f.append(weld[loc])
            m.face(f,q,key,False,'portrait')
    rim=[weld[tuple(P[i])] for i in [421,*range(425,450,2),*range(393,420,2)]]
    assert len(rim)==28
    # Four pieces below the two wide crown slates. Each upright join has a
    # radial step. The inside edge is set back one gauge under the beaten lip.
    rings=[rim]
    for i in range(6):
        a=[]
        for j in range(28):
            r=(j+3)%7-3
            t=(j-r)*pi/14+r*(pi/4-.026)/3
            s,c=sin(t),cos(t)
            dent=1.8*sin(5*t+.53*i)+1.3*cos(7*t-.6*i)
            lap=6.9*r/3
            if i<=2:
                lap*=.86 if i==0 else 1.
            else:lap*=.86 if i==3 else .32 if i==4 else 0
            radius=lap+dent
            x=sp(s,.875)*([94,109,105,89,101,94][i]+radius)
            z=10-sp(c,.87)*([118,133,125,106,118,106][i]+radius)
            y=[1689,1690,1726,1755,1763,1784][i]
            y-=max(c,0)*[19,19,9,4,4,1][i]
            y+=sin(t*4+.8+i*.14)*[1.2,1.2,2,3,3,2][i]+cos(7*t+.3)*1.4
            if i>=2:y+=2.2*sin(t*3+1.4)
            if i==0:
                y+=3
                if j in (11,17):x*=1.12;z+=6
                if j in (10,18):x*=1.075;z+=4
            if i in (1,2) and j in (11,17):x*=1.055;z+=7
            if i in (1,2) and j in (10,18):x*=1.025;z+=4
            if i in (0,1) and j in (6,7,8,9,19,20,21,22):
                x=np.sign(x)*([101,116][i]-[6,0,0,6][j-6 if j<10 else 22-j])
            if i==5:
                # Low, nearly planar top with a displaced lap running fore to aft.
                x=sp(s,.91)*88+3*sin(t*3)
                z=9-sp(c,.91)*101
                if j in (0,1,13,14):
                    x=3 if j in (0,14) else 14
                y=1782+(6 if 1<=j<=13 else 0)+sin(t*3+.5)*2.3+1.5*cos(5*t)
            if j in (3,25,4,24) and i<=2:
                x+=np.sign(x)*[18,19,9][i]*(1 if j in (3,25) else .78)
            a.append(m.pt([x,y,z],'head'))
        v=[1,.88,.76,.50,.259,.159,0]
        skip=[25,26,27,0,1,2,6,7,8,19,20,21] if i==1 else []
        # A few short temple locks continuing the black hair at the original part.
        if i==0:
            for j in [9,10,11,12,15,16,17,18]:
                q=min(j,27-j)
                S=1 if j<14 else -1
                k=28
                pt=mix(m.p[a[j]],m.p[a[j+1]],.62 if S==1 else .38)
                pt[1]=[1629,1659,1674,1684][q-9]+S*[6,-4,2,1][q-9]
                pt[0]=S*[79,68,52,33][q-9]
                pt[2]=[69,99,113,124][q-9]
                idx=m.pt(pt,'head')
                f=[rings[-1][j],a[j],a[j+1],rings[-1][j+1]]
                st=[(j/k,1),(j/k,.88),((j+1)/k,.88),((j+1)/k,1)]
                for h in range(4):
                    l=(h+1)%4
                    m.face([f[h],f[l],idx],[st[h],st[l],((j+.48)/k,.94)],'tiles',False,'hair')
                skip.append(j)
        m.strip(loop(rings[-1]),loop(a),'tiles',v[i],v[i+1],False,'hair' if i==0 else 'tile',skip)
        rings.append(a)
    # Bridge the two halves of the crown with a real offset, gently sinking
    # the centre and keeping a rounded, blunt contour as the head tips down.
    outer=rings[-1]
    def uv(p):
        x,y,z=m.p[p]
        return (.5+x/186,.5+(z-9)/208)
    def add(f):m.face(f,[uv(h) for h in f],'crown')
    # Six internal points hold the near-flat crown. A broken return runs
    # right across it. Keep the edge loops for the outside silhouette.
    right=[outer[1],m.pt((14,1797,-40),'head'),m.pt((13,1798,52),'head'),outer[13]]
    left=[outer[0],m.pt((3,1786,-40),'head'),m.pt((2,1786,52),'head'),outer[14]]
    for ring,centre in [(outer[1:14]+right[2:0:-1],(54,1796,6)),
                        (outer[14:]+[outer[0]]+left[1:3],(-49,1787,8))]:
        c=m.pt(centre,'head')
        for j,k in zip(ring,ring[1:]+ring[:1]):add([k,j,c])
    for j in range(3):add([right[j],left[j],left[j+1],right[j+1]])
    def apron(J,key):
        n=len(J)-1;back=key=='nape';S=1 if key=='jawL' else -1
        lower=[rings[1][j] for j in J];upper=[rings[2][j] for j in J]
        rows=[lower]
        for i in range(4):
            row=[]
            for h,j in enumerate(J):
                u=h/n
                if back:
                    d=2*u-1
                    x=d*([104,99,99,104][i]+2*sin(j*3))
                    y=(1611+2*sin(h*3.1) if i in (0,3) else 1545+18*d*d+1.5*sin(h*2.6+1))
                    z=(-127 if i in (0,3) else -137)+d*d*(31 if i in (0,3) else 17)+3*sin(h*1.9+.5)
                    if i<2:z+=15
                    w=blend('chest','head',.563 if i in (0,3) else .50)
                else:
                    v=u if S==1 else 1-u
                    x=S*((115 if i in (0,3) else 96)+4*sin(v*pi)+2*v-(15 if i<2 else 0))
                    y=1674-3*v if i in (0,3) else 1585+5*v+3*sin(v*6+S)
                    z=-23+79*v if i in (0,3) else -9+77*v+2*S
                    w='head'
                row.append(m.pt([x,y,z],w))
            rows.append(row)
        rows.append(upper)
        t=[1,.92,.77,.68,.319,0] if back else [1,.96,.76,.675,.133,0]
        side=.082 if back else .145
        label='nape' if back else 'jaw'
        for i in range(5):
            for h in range(n):
                a,b=rows[i],rows[i+1]
                l=side+(1-2*side)*h/n;r=side+(1-2*side)*(h+1)/n
                m.face([a[h],b[h],b[h+1],a[h+1]],[(l,t[i]),(l,t[i+1]),(r,t[i+1]),(r,t[i])],key,False,'lace' if i in (0,4) else label)
        for h in [0,n]:
            x=side if h==0 else 1-side
            for i in [0,1]:
                m.face([rows[i+1][h],rows[i][h],rows[5-i][h],rows[4-i][h]],
                [(h/n,t[4-i]),(h/n,t[5-i]),(x,t[5-i]),(x,t[4-i])],key,h==n,'lace' if i==0 else label)
    apron([25,26,27,0,1,2,3],'nape')
    apron([6,7,8,9],'jawL')
    apron([19,20,21,22],'jawR')
    return m.final()
