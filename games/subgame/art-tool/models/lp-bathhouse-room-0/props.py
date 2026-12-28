from room import *
def lamp(y,stand):
    x=-3
    base=[]
    if stand:
        base=[(.35,.35,0,.028),(.35,.35,.054,.028,'stone'),(.317,.317,.08,.022,'stone',.68,.98),(.274,.274,.093,.024,'shadow'),(.243,.243,.226,.02,'foot',0,1,'shadow'),(.246,.246,.249,.02,'gold'),(.35,.35,.27,.028,'char')]
    else:base=[(.35,.35,.27,.028)]
    sq(x,y,base+[(.38,.38,.294,.033,'lacquer'),(.38,.38,.326,.033,'shadow',0,.5,None,True),(.355,.355,.35,.025,'edge'),(.33,.33,.35,.033,'rimwood')])
    # Corner stiles with an inset paper panel between them. No faces behind the paper.
    z1,z2=.35,.81
    for i in range(4):
        cs,sn=round(cos(i*pi/2)),round(sin(i*pi/2))
        def point(t,d,z):return (x+cs*t+sn*d,y+sn*t-cs*d,z)
        path=[(-.132,.165),(-.132,.15),(.132,.15),(.132,.165),(.165,.132)]
        for j,(a,b) in enumerate(zip(path,path[1:])):
            q=[point(*a,z1),point(*b,z1),point(*b,z2),point(*a,z2)]
            if j==1:
                # thin muntin lies flush with the paper edge
                for bottom,top in [(z1,.615),(.637,z2)]:
                    lo=(bottom-z1)/.46;hi=(top-z1)/.46
                    face([point(*a,bottom),point(*b,bottom),point(*b,top),point(*a,top)],'paper',[(0,lo),(1,lo),(1,hi),(0,hi)])
                for (d,l),(e,h) in zip([(.15,.615),(.165,.615),(.165,.637)],[(.165,.615),(.165,.637),(.15,.637)]):
                    face([point(a[0],d,l),point(b[0],d,l),point(b[0],e,h),point(a[0],e,h)],'lacquer')
            else:
                heights= [z1,.615,.637,z2] if j in (0,2) else [z1,z2]
                for l,h in zip(heights,heights[1:]):
                    if l==.615:continue
                    face([point(*a,l),point(*b,l),point(*b,h),point(*a,h)],'lattice')
        for z in [z1,z2]:
            face([point(-.132,.15,z),point(-.132,.165,z),point(.132,.165,z),point(.132,.15,z)],'char',rev=z==z2)
    _,p=sq(x,y,[(.33,.33,.81,.033),(.38,.38,.81,.032,'shadow'),(.38,.38,.833,.032,'lacquer'),(.338,.338,.855,.03,'edge'),(.304,.304,.855,.026,'gold')])
    cap(p,'end')
def globe():
    x,y=-2.35,-5.6
    n=20
    # Two printed roundels, each spanning half the circumference
    start=-pi*.10
    p=[(.074,2.216),(.095,2.228,'gold'),(.1,2.25,'lacquer'),(.081,2.26,'gold')]
    for j in range(1,13):
        a=(j/12-.5)*2.45
        p.append((.24*cos(a),2.5+.24*sin(a)/sin(1.225),'globe',(j-1)/12,j/12,2))
    p.extend([(.102,2.75,'gold'),(.095,2.785,'lacquer'),(.062,2.796,'gold')])
    f,t=turned(x,y,n,p,start)
    cap(f,'char',rev=True)
    # cord and knot
    s,e=turned(x,y,6,[(.03,2.796),(.034,2.829,'gold'),(.012,2.847,'cord'),(.012,3.439,'cord')])
    cap(t,'char',[s])
    # Carved cantilever on the top arris of the longitudinal beam.
    p=None
    arc=.18
    for a,b,l,h,w,tex in [
        (-2.776,-2.664,3.11,3.11,.112,'char'),
        (-2.776,-2.664,3.165,3.165,.112,'bronze'),
        (-2.756,-2.674,3.185,3.185,.086,'edge'),
        (-2.733,-2.641,3.317,3.256,.086,'leg'),
        (-2.677,-2.594,3.417,3.331,.086,'leg'),
        (-2.59,-2.532,3.486,3.397,.086,'rimwood'),
        (-2.479,-2.456,3.529,3.439,.086,'rimwood'),
        (-2.409,-2.409,3.54,3.439,.104,'gold')]:
        q=[(a,y-w/2,l),(b,y-w/2,h),(b,y+w/2,h),(a,y+w/2,l)]
        if tex in ('leg','rimwood'):
            length=.11
            ring(p,q,['beam0','shadow','beam2','cedar'],arc,arc+length)
            arc+=length
        elif p:ring(p,q,tex)
        p=q
    end=[(-2.291,z[1],z[2]) for z in q]
    ring(q,end,['kiku','shadow','kiku','cedar'],skip=[1])
    cap(rect(x,y,.118,.104,3.439),'char',[e],rev=True)
    q=[(-2.271,y+(v-y)*.79,3.49+(z-3.49)*.62) for _,v,z in end]
    ring(end,q,'edge');face(q,'end')
def lamps():
    lamp(1.6,False);lamp(4.7,True);globe()

def milk(x,y,i):
    col=[0,3,1,3,2,3][i]
    pat='milk'+str(col)
    top='cap'+str(i%2)
    z=.9
    foot,p=turned(x,y,10,[(.037,z),(.046,z+.012,pat,0,.07),(.046,z+.122,pat,.07,.63),(.042,z+.143,pat,.63,.733),(.026,z+.165,pat,.733,.86),(.024,z+.182,pat,.86,1),(.032,z+.188,top,0,.26),(.032,z+.199,top,.26,.8),(.024,z+.207,top,.80,.95)],pi/2)
    cap(p,top,uv=lambda q:(.5+(q[0]-x)*8,.71+(q[1]-y)*3))
    return foot
def towels(x,y,z):
    # Continuous column of soft rolls with a pinched shadow between folds.
    rows=[]
    levels=[0,1,0,2]
    for i,col in enumerate(levels):
        s=z+i*.059
        k='fold'+str(col)
        if i==0:rows.append((.332,.232,s,.027))
        w,h=[(.36,.26),(.356,.255),(.364,.261),(.351,.257)][i]
        rows.extend([(w,h,s+.017,.03,k,0,.32),(w,h,s+.044,.03,k,.32,.77),(w-.028,h-.028,s+.059,.027,k,.77,1)])
    last=None
    for w,h,height,r,*tex in rows:
        b=rect(x,y,w,h,height,r,2)
        if last:
            k,lo,hi=tex
            for i in range(12):
                j=(i+1)%12
                q=[last[i],last[j],b[j],b[i]]
                def uv(t,l):
                    # stripes run continuously over the folded hem
                    s=(t[0]-x)/.323 if i%6==0 else (t[1]-y)/.457
                    return (.5+s,l)
                if i%3:
                    st=[(.01,lo),(.08,lo),(.08,hi),(.01,hi)]
                else:
                    st=[uv(t,lo if m<2 else hi) for m,t in enumerate(q)]
                face(q,k,st)
        else:a=b
        last=b
    cap(b,'terry2')
    return a
def desk():
    x,y=1.95,6.30
    a,p=sq(x,y,[(1.064,.464,0,.026),(1.064,.464,.068,.026,'shadow',.05,.62,None,True),(1.1,.50,.089,.024,'edge'),(1.1,.50,.122,.024,'lacquer'),(1.084,.484,.141,.023,'edge'),(1.084,.484,.785,.023,['cabinet','side','side','side'],0,1,'edge'),(1.11,.51,.802,.022,'shadow'),(1.11,.51,.825,.022,'apron'),(1.158,.552,.84,.03,'shadow'),(1.20,.58,.851,.035,'edge'),(1.20,.58,.884,.035,'rimwood'),(1.166,.546,.9,.028,'rim')])
    holes=[milk(x+a,y+b,i) for i,(a,b) in enumerate([(.40,-.08),(.284,.058),(.166,-.08),(.048,.058),(-.066,-.08),(-.105,.077)])]
    holes.append(towels(x-.35,y,.90))
    cap(p,'desk',holes)
def bucket(x,y,z):
    a,b=turned(x,y,16,[(.125,z),(.136,z+.012,'bucket',0,.068,2),(.159,z+.156,'bucket',.068,.913,2),(.157,z+.17,'bucket',.913,1,2),(.139,z+.17,'rim'),(.116,z+.023,'leg',.67,.05,2)])
    cap(b,'pailin')
    return a
def bench():
    x=-1.95;y=6.2
    legs=[]
    for dx in [-.5,.5]:
        a,b=sq(x+dx,y,[(.07,.36,0,.017),(.07,.36,.036,.017,'shadow'),(.065,.34,.062,.014,'edge'),(.065,.274,.156,.014,'leg',.06,.35,'edge'),(.069,.31,.27,.014,'leg',.35,.65,'edge'),(.085,.36,.332,.014,'leg',.65,.9,'edge'),(.10,.36,.365,.022,'shadow')])
        legs.append(b)
    a,b=sq(x,y,[(1.264,.384,.365,.028),(1.3,.42,.383,.037,'edge'),(1.3,.42,.418,.037,'rimwood'),(1.266,.386,.435,.03,'rim')],2)
    cap(a,'shadow',legs,rev=True)
    cap(b,'bench',[towels(x-.25,y,.435),bucket(x+.35,y,.435)])
def tea():
    x=-3.6;y=3.1
    _,b=sq(x,y,[(.496,.496,.27,.052),(.496,.496,.298,.052,'lacquer'),(.46,.46,.316,.044,'edge'),(.437,.437,.362,.034,'shadow',.1,.5,None,True),(.472,.472,.383,.049,'gold'),(.60,.60,.395,.063,'char'),(.686,.686,.406,.077,'teaedge'),(.70,.70,.43,.082,'lacquer'),(.676,.676,.445,.074,'teaedge')],2)
    p,q=turned(x,y,16,[(.046,.445),(.052,.459,'ivory'),(.052,.473,'cup',0,.098,2),(.077,.485,'cup',.098,.23,2),(.094,.51,'cup',.23,.425,2),(.10,.577,'cup',.425,1,2),(.089,.585,'ivory'),(.084,.563,'ivory',.88,.07)])
    cap(q,'tea')
    cap(b,'tray',[p])
