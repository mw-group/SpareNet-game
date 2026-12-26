"""Tailor the skirt from the coat waist down. Units in mm, +Y along the road."""
from gesture import *

def tailor(m):
    from sculpt import blend
    # Ease the sleeve under the right arm as the arm swings forward.
    m.P[513]+=v(-17,0,0)
    # Remove the old short peplum and all the thigh panels replaced by the coat.
    keep=[]
    for i,(face,tag) in enumerate(zip(m.F,m.parts)):
        if tag=='coat' and min(face)<32:continue
        if tag=='legR' and min(face)<746:continue
        if tag=='legL' and min(face)<1109:continue
        keep.append(i)
    for k in ('F','U','parts'):setattr(m,k,[getattr(m,k)[i] for i in keep])
    m.P=list(m.P)
    # A rolling, split hem. The cloth turns over the right knee, gathers
    # above the heel and is hooked up on the thigh at the other side.
    # waist parameter, ridge at the hip, finish of each gore
    gores=[
      (0,   (-22,-146,275),  (-22,-284,7)),
      (.6,  (-74,-154,263),  (-74,-261,108)),
      (1,   (-112,-173,282), (-141,-267,134)),
      (1.5, (-156,-143,303), (-187,-244,113)),
      (2,   (-181,-132,284), (-231,-268,10)),
      (2.55,(-208,-93,278),  (-267,-219,3)),
      (3,   (-237,-55,284),  (-327,-178,7)),
      (3.4, (-227,-4,290),   (-314,-109,22)),
      (4,   (-260,68,257),   (-346,-32,1)),
      (4.4, (-246,113,256),  (-314,46,10)),
      (5,   (-259,154,267),  (-337,137,6)),
      (5.45,(-233,186,285),  (-292,198,34)),
      (6,   (-209,206,293),  (-287,251,119)),
      (6.5, (-180,206,304),  (-241,286,158)),
      (7,   (-127,200,316),  (-184,312,180)),
      (7.5, (-98,193,301),   (-121,302,164)),
      (8,   (-39,176,310),   (-70,264,114)),
      (8.2, (-16,159,329),   (-23,211,160)),
      (8.55,(  6,156,343),   (  6,196,235)),
      (9,   ( 65,163,392),   (105,162,352)),
      (10,  (128,149,444),   (145,214,468)),
      (11,  (182,104,458),   (194,207,525)),
      (12,  (211,63,430),    (262,191,553)),
      (12.5,(202,22,392),    (324,157,496)),
      (13,  (201,-23,357),   (343,133,410)),
      (13.4,(197,-59,317),   (311,100,335)),
      (14,  (176,-103,307),  (301,48,195)),
      (14.4,(127,-113,274),  (295,-71,69)),
      (15,  (87,-149,277),   (216,-194,19)),
      (15.5,(40,-139,258),   (112,-184,32)),
      (15.85,(12,-153,268),  (33,-248,3))]
    N=len(gores)
    # Age the planes of the face and tuck in the masseter, keeping the cheek ridge.
    # Main facial loops begin at 230 after unused armhole points are removed.
    idx=[i for i,w in enumerate(m.W) if 'head' in w]
    first=idx[48]
    for j in range(16*5):
        i=j+first;k=abs(j%16-8)
        if k in (2,3,4):
            m.P[i]=m.P[i]+initial['head'][1]@v(-np.sign(j%16-8)*[0,1,2,2,1][j//16],-[1,2,3,3,1][j//16],0)
    # Dress the back boot in the shadow of the slit, keep the hem clear.
    for j in range(16):
        w='skirtB' if j<5 or j>12 else 'skirtF'
        m.W[j+32]=blend('spine',w,.26)
    def section(j,t):
        u,b,c=gores[j]
        a=m.P[32+int(u)];a=mix(a,m.P[32+(int(u)+1)%16],u%1)
        p=mix(a,v(*b),t/.46) if t<=.46 else mix(v(*b),v(*c),(t-.46)/.54)
        if (j<=11 or j>=26) and t>.46:
            p+=v(9*np.sin(j*4.3),12*np.cos(j*2.43),-6)*sin((t-.46)*pi/.54)
        bone='skirtB' if j<=9 or j>=25 else 'skirtF'
        w=blend('hips',bone, .93 if t>.4 else .73)
        if j<=11 or j>=27:w=blend(w,'hips',smooth((t-.62)/.32))
        if 12<=j<=16:w=blend(w,'legR',smooth(t)*.63)
        if 18<=j<=26 and t>=.46:
            # Weights follow the split, over the high knee and down the outside.
            leg_share={.46:[0,0,0,0,0,0,0,23,0],.755:[0,0,0,100,100,85,66,53,17],1.:[0,90,100,100,100,100,92,82,30]}
            w=blend(w,'legL',leg_share[t][j-18]*.01)
        
        return m.add(p,w)
    # Smooth hand-cut seams at the tops of the panels. A single continuous bodice.
    prev=[32+int(g[0]) for g in gores]
    tx=0
    for t in [.205,.46,.755,1.]:
        row=[section(j,t) for j in range(N)]
        for j in range(N):
            k=(j+1)%N
            f=[prev[j],prev[k],row[k],row[j]]
            a,b=j/N,(j+1)/N
            uv=[(a,tx),(b,tx),(b,t),(a,t)]
            if t==.205:
                uv[:2]=[(int(gores[j][0])/16,0),(int(gores[k][0])/16 if k else 1,0)]
                # Use a common chart across the fan of triangles.
                if prev[j]==prev[k]:f.pop(0);uv.pop(0)
            m.face(f,uv,'drape')
        tx=t;prev=row
    # Lower edge of the coat returns inwards. Both legs continue directly from
    # the shadow under the lip, leaving the vent open at the back.
    def tuck(seg,knee,tag):
        n=len(seg)
        for j in range(n-1):
            l=[seg[j],seg[j+1],knee[j+1],knee[j]]
            uv=[(j/(n-1),0),((j+1)/(n-1),0),((j+1)/(n-1),1),(j/(n-1),1)]
            if j==0 and tag=='liningL':
                for tri in [(0,1,3),(1,2,3)]:m.face([l[q] for q in tri],[uv[q] for q in tri],tag)
            else:m.face(l,uv,tag)
    tuck(row[11:18],list(range(748,755)),'liningR')
    tuck(row[18:27],[1118,1117,1116,1115,1114,1113,1112,1111,1110],'liningL')
    # Ease the bunch of trouser cloth running out of the turned-up panel
    # into a wider opening. The fabric flattens over the supporting leg.
    for j in range(10):
        last=m.P[1129+j]
        if j<2 or j==9:continue
        brim=m.P[row[27-j]]
        above=m.P[1109+j]
        below=m.P[1119+j]
        start=mix(brim,last,.25)
        start[2]-=13
        start[0]+=6 if j>=6 else -7
        start[1]+=7
        if j==2:start+=v(-8,12,3)
        m.P[1109+j]=start
        m.P[1119+j]=mix(mix(start,last,.58),below,.35)
        m.W[1109+j]=blend('hips','legL',.94)
        m.W[1119+j]={'legL':1}
    # Inseams gathering back under the dark underside of the fold.
    m.face([754,755,746,747,748],[(.98,.1),(.85,.51),(.55,1),(.17,.74),(.02,.12)],'gussetR')
    m.face([1110,1109,1118],[(0,.3),(.62,1),(1,.14)],'gussetL')
    # Paper packets are separate props. Cross-section follows the bowed fold.
    # Fit the canvas lip onto the actual seam surface. The sheets fan
    # out above it, meeting at a V fold in the middle.
    cloth=np.array([[m.P[f[0]],m.P[f[k]],m.P[f[k+1]]] for f,g in zip(m.F,m.parts) if g in ('coat','drape') for k in range(1,len(f)-1)])
    def packet(key,origin,x,up,n,w):
        a=v(*origin);b=v(*x);d=v(*up);n=unit(v(*n))
        def surface(p):
            aa,bb,cc=cloth.transpose(1,0,2)
            side=np.cross(bb-aa,cc-aa)
            off=(side*(aa-p)).sum(1)
            t=off/np.where(abs(side@n)<1e-7,1.e-7,side@n)
            q=p+t[:,None]*n-aa
            u=(np.cross(q,cc-aa)*side).sum(1)
            h=(np.cross(bb-aa,q)*side).sum(1)
            ok=(u>=0)&(h>=0)&(u+h<=(side*side).sum(1))&(t<60)&(abs(side@n)>1e-6)
            return max(-58,t[ok].max(initial=-58))
        base=np.array([surface(a+q*b) for q in (-.57,0,.57)])
        # The opening bows to the underlying panel. Let the free end of
        # the paper straighten out above it and stagger the folded corners.
        tilt={'breast':-.045,'waist':.17,'field':.065,'backmap':-.1}[key]
        lift=14 if key=='waist' else 11
        verts=[]
        for i,h in enumerate([0.,1.]):
            ring=[]
            for j,(q,z) in enumerate([(-.5,0),(-.12,6),(.5,-1),(.49,-17),(-.13,-12),(-.5,-17)]):
                r=q*(.89+.11*h)
                extra=([.01,-.031,.012,.142,.11,.084][j] if i else .0)
                h0=h+extra+.015
                off=np.interp(q,[-.57,0,.57],base)
                r+=h*(tilt+.11*(j>=3)-.04)
                if j>=3:r*=.94
                depth=mix(off+lift+19,4,h)
                if key=='backmap':depth+=14*(1-abs(q-.12))
                p=a+(h0+tilt*q*h)*d+r*b+n*(depth+z+(3 if j in (0,1,2) else 0))
                ring.append(m.add(p,w))
            verts.append(ring)
        bot,top=verts
        us=[0,.266,.700,.756,.875,.96,1]
        for j in range(6):
            k=(j+1)%6
            m.face([top[j],top[k],bot[k],bot[j]],[(us[j],0),(us[j+1],0),(us[j+1],.69),(us[j],.69)],key)
        m.face(top,[(0,.868),(.38,.85),(1,.874),(1,.974),(.38,1),(0,.969)],key)
        corners=[]
        for i,(sy,z) in enumerate([(-.48,0),(0,0),(0,19),(-.48,22)]):
            corners.append([])
            for q in (-.57,0,.57):
                p=a+sy*d+q*b
                offset=surface(p)
                if key=='breast':pad=13
                elif key=='waist':pad=13
                elif key=='field':pad=14
                else:pad=10
                if i in (0,1):z=offset+pad
                if i==2:z=offset+lift+41-8*abs(q)
                if i==3:z=offset+pad+16+4*(1-abs(q))
                if key=='backmap':z+=15*(1-abs(q-.12))
                if i==0:z-=4
                corners[-1].append(m.add(p+n*z,w))
        # Join the visible return of the pocket directly to the folds.
        # The coat supplies its back. No canvas beneath the papers.
        corners[1]=bot[:3]
        for i in (1,2):
            for j in range(2):
                l=[corners[i][j],corners[i][j+1],corners[i+1][j+1],corners[i+1][j]]
                vs=[0,0,.34,1]
                m.face(l,[(j/2,vs[i]),(j/2+.5,vs[i]),(j/2+.5,vs[i+1]),(j/2,vs[i+1])],'tab'+key)
        for j in (0,2):
            profile=[(0,1),(0,.21),(.49,0),(1,.12),(1,1)]
            # Give each end its own island, separated by eleven texels.
            sideuv=[(.34*x+(.66 if j else 0),y) for x,y in profile]
            m.face([corners[0][j],bot[5-j],bot[j],corners[2][j],corners[3][j]],sideuv,'side'+key)
    packet('breast',(-95,248,552),(94,30,-18),(6,55,96),(-.2,1,-.57),'chest')
    packet('waist',(-80,216,372),(103,-8,-20),(6,-14,86),(-.13,1,.38),blend('hips','skirtF',.63))
    packet('field',(-304,242,202),(62,80,24),(33,-31,105),(-.72,.66,.14),blend('hips','skirtF',.78))
    packet('backmap',(176,-181,139),(-106,-60,-23),(-28,1,88),(.49,-.86,.21),blend('hips','skirtB',.6))
    # Keep a lookup for the sculpt's few anatomical bind-space adjustments.
    m.idmap={i:k for k,i in enumerate(sorted(set(sum(m.F,[]))))}
    m.hem=[m.idmap[i] for i in row]
    m.tidy()
