"""Camera plot for the unlit proof. Units are final sheet pixels."""
from view import *
def photos(obs,M):
    def still(n,x,y,a=0,e=0,size=217,t=0,centre=None):
        f=pose(n,t)
        if n=='plain':
            f.lift(O);f.plain=True
        return f,a,e,x,y,size,O if centre is None else centre,None
    def make(shots,w,h,file,ss=2,cam=None):
        preview(obs,M,shots,w,h,file,ss,cam)
    make([still('open',214,606),still('rest',505,606,90),still('rest',725,606,180),still('open',1016,606,-36,5),still('gap',1430,606,-6)],1600,640,'turn')
    make([still('open',242,238,-6,2,822,centre=v(0,-.34,2.252))],480,414,'cameo')
    make([still('wait',154,197,-6,0,755,centre=v(0,-.28,1.577))],300,414,'slit')
    make([still('plain',410,211,-4,1,1,centre=v(1.23,0,1.05)),still('wait',410,211,-8,1,1,centre=v(0,0,1.05)),still('plain',410,211,9,1,1,centre=v(-1.245,.034,1.05))],820,422,'company',2,(8,1210))
    for d,w,h in [(3,401,477),(10,122,158)]:
        make([still('open',w/2,h/2,0,0,1,centre=v(0,0,1.32))],w,h,'range'+str(d),3,(d,454))
    # calculate a separate centre per stress pose to leave irregular silhouettes intact
    views=[]
    for n,a,e,x,w,h in [('strike',52,7,218,398,348),('prone',40,13,628,376,322),('back',-36,46,1028,366,326),('kneel',-53,6,1416,315,341)]:
        f=pose(n);R=rx(e)@rz(-a)
        p=np.concatenate([deformed(m,f) for m in M])@R.T
        lo,hi=p.min(0),p.max(0)
        s=min(w/(hi-lo)[0],h/(hi-lo)[2])
        origin=R.T@v(.5*(hi[0]+lo[0]),0,lo[2])
        views.append((f,a,e,x,376,s,origin,None))
    make(views,1600,409,'effort')
    for n,l in lengths.items():
        row=[]
        for i in range(10):
            a,e,size={'wait':(-24,4,96),'idle':(-12,3,78),'walk':(52,4,78)}[n]
            row.append(still(n,80+i*160,233,a,e,size,t=i*l/10))
        make(row,1600,252,n,2)
