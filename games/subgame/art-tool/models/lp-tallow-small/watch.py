from studio import *
def lantern():
    s=Shape('p-lantern')
    last=None
    for z,r,v in [(2420,11,0),(2439,31,.16),(2455,22,.29),(2462,55,.39),(2486,123,.67),(2497,144,.77),(2516,143,1)]:
        a=s.ring(6,z,r)
        if last:s.band(last,a,'skirt',q,v,repeat=6)
        else:s.cap(a,'skirt',lambda k:(s.v[k][0]/27+.5,s.v[k][1]/300+.04))
        last=a;q=v
    # Transitions from six-sided mouldings into the inset panes.
    def pane_ring(z,r,g):
        a=[]
        for i in range(6):
            t=i*TAU/6
            a.append(s.add(polar(t,r,z)))
            for p in (.065,.935):
                x,y,_=np.array(polar(t,g,z))*(1-p)+np.array(polar(t+TAU/6,g,z))*p
                a.append(s.add((x,y,z)))
        return a
    low=pane_ring(2527,136,119)
    high=pane_ring(2773,177,154)
    def join(p,edge,band,v,w):
        for i in range(6):
            a,b,c,d=[p[(3*i+j)%18] for j in range(4)]
            e,f=edge[i],edge[(i+1)%6]
            s.face([e,a,b],band,[(0,v),(0,w),(.09,w)])
            s.face([e,b,c,f],band,[(0,v),(.09,w),(.91,w),(1,v)])
            s.face([f,c,d],band,[(1,v),(.91,w),(1,w)])
    join(low,last,'skirt',1,.94)
    for i in range(18):
        j=(i+1)%18
        a=[low[i],low[j],high[j],high[i]]
        k=i%3
        if k==1:s.face(a,'window' if i%6==1 else 'glow',[(0,0),(1,0),(1,1),(0,1)],'hard-light')
        else:
            u=.5 if k==0 else 0
            s.face(a,'brim',[(u,0),(u+.5,0),(u+.5,1),(u,1)])
    last=s.ring(6,2784,176)
    join(high,last,'roof',.08,0)
    q=.08
    for z,r,h,g,v in [(2822,200,2795,163,.18),(2845,199,2816,171,.28),(2835,156,2823,127,.4)]:
        a=[s.add(polar(i*pi/6,g if i%2 else r,h if i%2 else z)) for i in range(12)]
        s.band(last,a,'roof',q,v,repeat=6);last=a;q=v
    for z,r,v in [(2868,95,.64),(2912,58,.84),(2922,70,.89),(2934,63,.95),(2943,30,1)]:
        a=s.ring(6,z,r);s.band(last,a,'roof',q,v,repeat=6);last=a;q=v
    # Forged eye with an open centre. The lower two and upper two arcs
    # are welded to the hood and the hanging rod at the cut-outs in its rim.
    eye=[]
    for i in range(12):
        t=TAU*(i-.5)/12
        eye.append([s.add((r*sin(t),y,2992-r*cos(t))) for r,y in [(43,-8),(43,8),(27,8),(27,-8)]])
    for i in range(12):
        for j in range(4):
            if i in (0,6) and j==0:continue
            a,b=eye[i],eye[(i+1)%12]
            k=(j+1)%4
            f=[a[j],b[j],b[k],a[k]]
            s.face(f,'link',[(i/12,j/4),((i+1)/12,j/4),((i+1)/12,(j+1)/4),(i/12,(j+1)/4)])
    foot=[eye[0][0],eye[1][0],eye[1][1],eye[0][1]]
    # Align six points (front first) with a rectangular tenon
    for ids,uv in [
        ([last[0],last[1],foot[1]],[(.5,0),(1,0),(1,1)]),
        ([last[0],foot[1],foot[0]],[(.5,0),(1,1),(0,1)]),
        ([last[5],last[0],foot[0]],[(0,0),(.5,0),(0,1)]),
        ([last[1],last[2],foot[2],foot[1]],[(0,0),(1,0),(1,1),(0,1)]),
        ([last[2],last[3],foot[2]],[(0,0),(.5,0),(0,1)]),
        ([last[3],foot[3],foot[2]],[(.5,0),(1,1),(0,1)]),
        ([last[3],last[4],foot[3]],[(.5,0),(1,0),(1,1)]),
        ([last[4],last[5],foot[0],foot[3]],[(0,0),(1,0),(1,1),(0,1)])]:
        s.face(ids,'rim',uv)
    last=[eye[7][0],eye[6][0],eye[6][1],eye[7][1]];q=0
    for z,r,v in [(3045,14,.06),(3064,14,.14),(3075,9,.19),(3400,9,1)]:
        a=[s.add((r*x,r*y,z)) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        s.band(last,a,'rod',q,v,repeat=2);last=a;q=v
    s.cap(last,'rod',lambda i:(.5+s.v[i][0]/45,.89+s.v[i][1]/100))
    return s

def iron(u,v):
    a=sample('blue',u,v)
    return a*np.array([.98,1.04,1.06])+mul(.35+speck(u,v)*.18,[21,19,13])
def arch(u,v,c):
    # Arched iron tracery with warm brass catching the candlelight.
    x=abs(u-.5)
    d=np.minimum(.49-x,.943-v-.15*(x/.49)**2.6)
    k=iron(u,v)*cc(.73+.35*wave(7*u-2*v))
    k+=mul(ga(d+.027,.012),[127,78,37])
    c=mix(k,c*cc(1-.61*ga(d,.066)),smooth(d*120))
    c+=mul(ga(d-.013,.004),[68,26,8])
    c=fillet(c,v-.018,.035,.99+.29*wave(u*11))
    c*=cc(1-.43*ga(v-.06,.057))
    return c
@tile('window')
def window(u,v):
    return arch(u,v,sample('candle',.08+.84*u,v)*[1.14,1.11,1.28]+[8,3,7])
@tile('glow')
def glow(u,v):
    x=abs(u-.5)
    c=sample('glass',.08+u*.85,v)
    c=mix(c,[251,137,31],.54)
    c*=cc(.69+.43*ga(v-.4,.37)+.18*ga(x,.33))
    c+=mul(ga(x,.32)*ga(v-.39,.24),[68,79,35])
    c+=mul(ga(u-.12-.03*np.sin(v*12),.031),[40,35,16])
    return arch(u,v,c)
@tile('brim')
def upright(u,v):
    x=u-.5
    c=iron(u,v)*cc(.57+.22*np.sin(x*6.28)+.27*ga(x,.28))
    c+=mul(ga(abs(x)-.425,.096)*ga(v-.5,.51),[151,81,20])
    c+=mul(ga(x+.08,.065),[55,44,30])
    c=fillet(c,x,.053,.65+.33*wave(v*11))
    return c*cc(1-.47*ga(abs(v-.5)-.5,.06))
@tile('roof')
def dome(u,v):
    x=u-.5
    c=iron(u,v)*cc(.48+.9*ga(v-.42,.32)+.12*speck(u,v))
    c+=mul(ga(x+.28,.13)*ga(v-.49,.19),[35,31,24])
    c+=mul(ga(v-.11,.044),[73,34,14])
    k=.84+.28*wave(7*u+v*8)+.1*speck(u,v)
    c=fillet(c,abs(x)-.463,.038,k)
    c=fillet(c,v-.242,.056,k)
    c=fillet(c,v-.926,.057,k)
    c=fillet(c,v-.823,.022,k*.77)
    # The chandler's stamp nested in a scroll
    path=curve((0,.36),(.091,.487),(.26,.52),(.31,.46))+curve((.31,.46),(.36,.407),(.256,.398),(.265,.443))
    d=dist(abs(x),v,path)
    c=mix(c,[37,18,19],ga(d,.023))
    c=mix(c,mul(k,[234,151,51]),smooth((.015-d)*145))
    c=flame(c,x,(v-.609)*1.25,.364)
    c+=mul(ga(v-.276,.014)*cl(.5+speck(u*5,v)),[68,54,35])
    c+=mul(ga(v-.369+u*.57,.005)*ga(x+.28,.079),[105,82,61])
    c+=mul(ga(v-.717+x*.32,.007)*ga(x-.33,.058),[54,48,57])
    return c
@tile('skirt')
def skirt(u,v):
    x=u-.5
    c=iron(u,v)*cc(.63+.34*wave(6*u))
    k=.78+.32*wave(5*u)+.2*wave(15*u)
    c=fillet(c,abs(x)-.44,.068,k)
    c=fillet(c,v-.169,.19,k)
    c=fillet(c,v-.83,.085,k)
    c+=mul(ga(v-.96,.033),[123,59,16])
    return c
@tile('link')
def link(u,v):
    c=sample('gold',abs(2*u-1),v)*cc(.9+.24*np.sin(u*23)+.15*np.sin(u*51))
    return c*cc(.73+.85*ga(v-.78,.06)+.4*ga(v-.18,.045))
@tile('rod')
def rod(u,v):
    c=iron(u,v)*cc(.75+.29*np.cos(u*4*pi))
    c+=mul(ga(u-.33,.054),[48,31,11])
    for y in (.03,.14,.82):c=fillet(c,v-y,.032,.82+.21*np.cos(u*4*pi))
    return c
