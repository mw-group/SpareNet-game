from form import *
def projection(m,N,U,V,C):
    p=(np.array(m.p)-C)@np.array([U,V,N]).T
    t=p[np.array(m.f)]
    x,y,z=t[:,0].T
    dx,dy,dz=(t[:,1]-t[:,0]).T;ex,ey,ez=(t[:,2]-t[:,0]).T
    det=dx*ey-ex*dy
    inv=1./np.where(abs(det)<1.e-10,1,det)
    def depth(u,v,low=-1):
        b=((u-x)*ey-(v-y)*ex)*inv;c=((v-y)*dx-(u-x)*dy)*inv
        return np.max(np.where((b>=0)&(c>=0)&(b+c<=1)&(abs(det)>1e-10),z+b*dz+c*ez,low))
    return depth
def stone(m,id,C,U,V,w,h,thick,n=11):
    N=cross(U,V);dep=projection(m,N,U,V,C)
    m.panel('stone'+str(id),w*2.86,h*2.87)
    # river-worn, skewed bevels on the exposed side only
    row=[];pos=[]
    for j in range(n):
        th=2*pi*j/n
        u=cos(th);v=sin(th)
        d=1+.058*cos(th*3+id*3)+.03*sin(4*th+id)
        x=w*(u*d+.084*u*v);y=h*(v*d-.10*u*u)
        if id==0:x+=.041*v
        z=dep(x*.83,y*.83,low=-.095)
        pos.append((x,y,z))
    center=dep(0,0,.0)+thick
    for r,(rad,bevel) in enumerate([(.84,0),(1,.44),(.835,.84),(.54,.98)] if id==0 else [(.835,0),(1,.5),(.797,.88)]):
        cur=[];uv=[]
        for j,(u,v,z) in enumerate(pos):
            t=2*pi*j/n
            x=rad*u; y=rad*v
            if id==0:z=max(.006 if j==13 else -.018,z)+.008
            d=max(dep(x,y,-.22)+.021,mix(z+.024,center,bevel)+sin(3*t+id)*.009*bevel)
            p=C+U*x+V*y+N*d
            wt=bodyweight(p[2]) if id!=0 else blend('chest','shoulderL',.61)
            cur.append(m.vert(p,wt))
            uv.append((.5+.499*cos(t)*[1,.82,.588,.34][r],.5+.499*sin(t)*[1,.82,.588,.34][r]))
        if r:
            for j in range(n):
                l=(j+1)%n
                m.tri(last[j],last[l],cur[l],luv[j],luv[l],uv[l])
                m.tri(last[j],cur[l],cur[j],luv[j],uv[l],uv[j])
        last=cur;luv=uv
    p=C+N*center
    q=m.vert(p,bodyweight(p[2]) if id else blend('chest','shoulderL',.61))
    for j in range(n):m.tri(cur[j-1],cur[j],q,uv[j-1],uv[j],(.5,.5))
def ridge(m,name,rows,wfun,uvsize,n=1,switch=False,point=False):
    m.panel(name,*uvsize)
    steps=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.array(rows).mean(1),axis=0),axis=1))];steps/=steps[-1]
    for i,row in enumerate(rows):
        t=steps[i]
        if point and i==len(rows)-1:
            q=m.vert(row[0],wfun(row[0],t))
            for j in range(n):m.tri(prev[j],prev[j+1],q,(j/n,y),((j+1)/n,y),(.5,1),switch)
            break
        cur=[m.vert(p,wfun(p,t)) for p in row]
        if i:
            for j in range(n):
                u=(j/n,y);v=((j+1)/n,y);w=((j+1)/n,t);b=(j/n,t)
                m.tri(prev[j],prev[j+1],cur[j],u,v,b,switch)
                m.tri(prev[j+1],cur[j+1],cur[j],v,w,b,switch)
        prev=cur;y=t
def band(m,id,path,N,width,sign=1,custom=None):
    # cross-grain wraps, tensioned over the protruding stones
    U=X;V=Z;C=O
    dep=projection(m,N,U,V,C)
    rows=[]
    for i,(x,z) in enumerate(path):
        d=unit(np.array(path[min(i+1,len(path)-1)])-np.array(path[max(0,i-1)]))
        row=[]
        for j in [-1,1]:
            l=j*.5*width*(1+.076*cos(1.4*i+id))
            u=x-l*d[1];v=z+l*d[0]
            pt=X*u+Z*v+N*(dep(u,v,0)+.016)
            row.append(pt)
        rows.append(row)
    # lift spans as necessary to keep the underside clear
    edge={
    1:[.227,.257,.31,.38,.457,.476,.444,.401,.348,.269,.173],
    2:[.285,.427,.463,.49,.514,.52,.488,.42,.325,.262],
    3:[.236,.349,.415,.469,.455,.49,.477,.423,.359],
    4:[.263,.387,.47,.50,.48,.489,.526,.497,.386,.278],
    5:[.29,.362,.488,.525,.433,.344,.32,.301,.30]}[id]
    for i,row in enumerate(rows):
        for j,p in enumerate(row):
            p[1]=edge[i]*N[1]
    for _ in range(5):
        off=np.zeros((len(rows),2))
        for i in range(len(rows)-1):
            for f in np.linspace(0,1,8):
                for g in np.linspace(0,1,6):
                    h=min(1-f,g);l=max(0,g-1+f)
                    r=(1-f-h)*rows[i][0]+h*rows[i][1]+(f-l)*rows[i+1][0]+l*rows[i+1][1]
                    diff=dep(r[0],r[2],0)+.011-r@N
                    if diff>0:
                        for b,c in [(0,1-f),(1,f)]:
                            for j,t in [(0,1-g),(1,g)]:
                                off[i+b,j]=max(off[i+b,j],diff*min(1.,t*1.65)*min(1.,c*1.65))
        if off.max()<.0003:break
        for i,row in enumerate(rows):
            for j in range(2):row[j]+=N*(.67*off[i,j]+.33*max(off[i]))
    ridge(m,'band'+str(id),rows,lambda p,t:bodyweight(p[2]),(width*1.5,1.18),switch=N[1]<0)
def load(m):
    for id,x,z,w,h,ang,f,t in [
        (1,.091,.49,.219,.145,.18,-1,.124),
        (2,-.239,.354,.125,.104,-.39,-1,.101),
        (3,-.121,.692,.238,.156,-.21,1,.141),
        (4,.199,.472,.175,.128,.32,1,.113),
        (5,-.103,.301,.168,.102,-.13,1,.10)]:
        stone(m,id,a(x,.313*f,z),(X*cos(ang)+Z*sin(ang))*(-f),-X*sin(ang)+Z*cos(ang),w,h,t)
    N=unit(a(.56,0,.829))
    stone(m,0,a(.419,.01,.838),Y,cross(N,Y),.288,.262,.187,14)
    band(m,1,[(-.393,.592),(-.32,.571),(-.246,.558),(-.19,.523),(-.094,.464),(0,.4),(.08,.369),(.19,.335),(.29,.305),(.378,.29),(.43,.283)],-Y,.092)
    band(m,2,[(-.397,.282),(-.323,.305),(-.245,.32),(-.13,.371),(-.042,.41),(.067,.476),(.18,.548),(.262,.625),(.339,.702),(.424,.749)],-Y,.108)
    band(m,3,[(-.405,.284),(-.316,.321),(-.245,.342),(-.106,.36),(.04,.386),(.133,.417),(.229,.435),(.308,.468),(.365,.484)],Y,.094)
    band(m,4,[(-.39,.841),(-.288,.79),(-.216,.733),(-.135,.686),(-.056,.624),(.044,.532),(.153,.456),(.248,.382),(.313,.34),(.4,.274)],Y,.105)
    band(m,5,[(-.384,.524),(-.293,.549),(-.202,.606),(-.083,.67),(.028,.738),(.138,.781),(.212,.813),(.298,.833),(.4,.839)],Y,.10)
    # cinch over the heavy shoulder
    C=a(.419,.01,.838);U=Y;V=cross(N,Y);dep=projection(m,N,U,V,C)
    rows=[]
    for i,(x,d) in enumerate([(-.35,-.103),(-.36,-.039),(-.342,.076),(-.231,.169),(-.11,.219),(.02,.24),(.158,.223),(.262,.16),(.368,.09),(.382,-.042),(.366,-.111)]):
        row=[]
        for j in [-1,1]:
            v=.045*sin(4*x)-.043+j*.068
            u=x+.018*j*cos(i*.32)
            row.append(C+Y*u+V*v+N*max(d,dep(u,v,-.4)+.026))
        rows.append(row)
    ridge(m,'band0',rows,lambda p,t:blend('chest','shoulderL',.61),(.21,1.33),switch=True)
    join(m,1,4,[(.464,-.048,.281),(.48,.077,.277),(.45,.18,.278)])
    join(m,2,3,[(-.476,-.156,.29),(-.482,-.02,.293),(-.47,.126,.29)],True)
    join(m,1,5,[(-.43,-.249,.65),(-.459,-.218,.87),(-.458,-.072,1.002),(-.46,.096,1.002),(-.482,.266,.90),(-.474,.306,.65)],True,True)
def join(m,id,b,path,left=False,shoulder=False):
    def ends(n):
        vs=np.unique(np.array(m.f)[np.array(m.tags)=='band'+str(n)])
        return vs[:2] if left else vs[-2:]
    r=ends(id);q=ends(b)
    rows=[r]
    for i,c in enumerate(path):
        p=a(*c);d=Z*.045
        if shoulder:
            d=unit(a(.98,0,[.89,.44,.21,-.21,-.45,-.61][i]))*.05
        rows.append([m.vert(p+t*d,blend('chest','shoulderR',.82) if shoulder else bodyweight((p+t*d)[2])) for t in [-1,1]])
    rows.append(q)
    m.panel('band'+str(9 if shoulder else id+6),.14,1.12 if shoulder else .43)
    for i,(r,q) in enumerate(zip(rows,rows[1:])):
        lo=i/(len(rows)-1);hi=(i+1)/(len(rows)-1)
        m.tri(*r,q[0],(0,lo),(1,lo),(0,hi),not left)
        m.tri(r[1],q[1],q[0],(1,lo),(1,hi),(0,hi),not left)
def hair(m):
    # paths down the front, outer slope of the far shoulder, nape
    def lock(id,part,path,thick=.018,n=2):
        rows=[];side=1 if part!='C' else -1
        for j,(x,y,z,width,bank) in enumerate(path):
            c=a(x,y,z);b=radians(bank)
            d=(X*cos(b)+Y*sin(b))*side
            o=(X*sin(b)-Y*cos(b))*side
            w=width*.5
            row=[c+w*d*(2*u/n-1)+o*thick*(1-abs(2*u/n-1))*(width>.06) for u in range(n+1)]
            rows.append(row)
        # low sections hang vertically as the crown tilts
        def skin(p,t):
            # Neighbouring blades share a displacement field to slide together in wind.
            x,y,z=p
            if part=='C':return blend('chest','grassC',.64*smooth((1.14-z)/.45))
            side=smooth((-x-.21)/.175)
            influence=smooth((1.16-z)/.27)
            w={'head':(1-side)*(1-influence),'chest':side*(1-influence*.61),'grass'+part:influence*(1-.39*side)}
            return w
        length_=np.sum(np.linalg.norm(np.diff(np.array(path)[:,:3],axis=0),axis=1))
        ridge(m,'hair'+str(id),rows,skin,(max(p[3] for p in path)*1.49,length_*1.17),n,True,True)
    lock(0,'A',[(-.144,-.314,1.148,.072,-22),(-.19,-.393,1.093,.139,-35),(-.208,-.443,.964,.158,-34),(-.224,-.439,.805,.164,-27),(-.236,-.414,.64,.163,-12),(-.232,-.485,.49,.176,-24),(-.187,-.55,.34,.165,6),(-.189,-.579,.214,.148,12),(-.26,-.628,.102,.122,6),(-.406,-.685,.029,0,4)])
    lock(1,'B',[(-.042,-.32,1.143,.069,13),(.025,-.419,1.077,.122,24),(.062,-.483,.936,.14,23),(.082,-.481,.787,.118,18),(.089,-.477,.69,.102,9),(.13,-.535,.564,.069,16),(.16,-.568,.435,0,13)])
    lock(2,'A',[(-.121,-.385,1.14,.051,-9),(-.135,-.465,1.074,.122,-20),(-.139,-.496,.961,.145,-13),(-.15,-.507,.833,.114,-12),(-.182,-.51,.716,.103,-14),(-.15,-.53,.565,.054,7),(-.097,-.56,.444,0,12)])
    lock(3,'B',[(-.051,-.407,1.135,.035,-10),(-.033,-.504,1.067,.077,8),(-.005,-.536,.954,.095,15),(.035,-.543,.84,.067,26),(.029,-.518,.696,0,20)])
    lock(4,'A',[(-.232,-.261,1.125,.078,-63),(-.296,-.309,1.013,.136,-58),(-.307,-.315,.858,.13,-56),(-.35,-.307,.732,.117,-40),(-.357,-.338,.552,.10,-32),(-.358,-.472,.422,.104,-24),(-.329,-.511,.252,.069,-18),(-.381,-.585,.089,0,-24)])
    lock(5,'B',[(.021,-.287,1.15,.067,38),(.118,-.334,1.098,.089,49),(.161,-.362,.999,.126,51),(.169,-.367,.878,.118,38),(.214,-.357,.79,.108,24),(.275,-.428,.715,.087,14),(.314,-.485,.554,0,32)])
    lock(6,'C',[(-.119,-.087,1.15,.111,-9),(-.129,.049,1.095,.17,-23),(-.134,.16,1.008,.178,-19),(-.23,.293,.917,.169,-29),(-.282,.46,.824,.159,24),(-.31,.511,.666,.134,26),(-.319,.457,.516,.108,24),(-.355,.438,.315,.077,29),(-.36,.483,.058,0,15)])
    lock(7,'C',[(-.192,-.075,1.112,.11,20),(-.257,.041,1.027,.143,39),(-.306,.17,1.019,.139,28),(-.401,.35,.907,.129,45),(-.433,.402,.787,.116,52),(-.468,.409,.594,.096,39),(-.417,.375,.402,0,18)])
    lock(8,'C',[(.021,-.086,1.149,.061,0),(.047,.017,1.075,.127,2),(.01,.167,1,.131,-12),(-.018,.275,.92,.12,-4),(-.032,.424,.868,.078,8),(-.043,.508,.803,0,3)])
    lock(9,'A',[(-.246,-.475,.757,.056,-25),(-.264,-.48,.61,.074,-24),(-.297,-.546,.462,.074,-8),(-.28,-.579,.334,.073,-21),(-.316,-.579,.20,.06,-34),(-.505,-.565,.028,0,-25)],.009,1)
    lock(10,'C',[(-.248,.495,.836,.063,7),(-.221,.571,.719,.085,15),(-.255,.559,.588,.092,23),(-.255,.508,.419,.054,28),(-.267,.514,.16,0,8)],.012,1)
    lock(11,'A',[(-.11,-.547,.468,.044,2),(-.102,-.592,.29,.081,6),(-.135,-.625,.134,.074,12),(-.209,-.692,.057,.071,19),(-.312,-.735,.019,0,24)],.011,1)
    lock(13,'A',[(-.368,-.217,.977,.053,-54),(-.436,-.275,.873,.081,-43),(-.46,-.33,.757,.118,-33),(-.459,-.31,.552,.077,-8),(-.512,-.278,.453,.058,-19),(-.579,-.227,.337,0,0)],.014,2)
    lock(14,'A',[(-.245,-.234,1.076,.074,-67),(-.344,-.144,1.062,.123,-38),(-.449,-.105,1.041,.144,-66),(-.562,-.095,.975,.168,-61),(-.609,-.091,.867,.099,-62),(-.714,-.102,.717,0,-55)],.018,2)
    lock(15,'C',[(-.274,.014,1.094,.078,14),(-.339,.071,1.081,.065,35),(-.504,.166,1.028,.131,29),(-.591,.255,.928,.121,31),(-.611,.335,.786,.11,36),(-.649,.391,.56,.071,26),(-.722,.412,.452,0,15)],.014,2)
    lock(16,'A',[(-.457,-.173,1.058,.082,-54),(-.532,-.186,1.038,.071,-30),(-.639,-.208,1.011,.074,-35),(-.772,-.223,.914,0,2)],.009,1)
    lock(17,'C',[(-.41,.397,.933,.047,27),(-.45,.478,.857,.07,14),(-.492,.484,.665,.061,16),(-.536,.468,.452,.039,29),(-.53,.458,.249,0,19)],.008,1)
    lock(18,'A',[(-.197,-.363,1.15,.066,4),(-.234,-.426,1.116,.082,-21),(-.282,-.465,.969,.091,-31),(-.306,-.48,.79,.065,-22),(-.339,-.496,.603,0,-11)],.01,1)
    lock(19,'B',[(.102,-.228,1.139,.079,39),(.163,-.22,1.081,.081,59),(.183,-.175,.989,.119,74),(.193,-.147,.9,.113,74),(.24,-.257,.78,0,48)],.011,2)
    lock(20,'A',[(-.357,-.191,1.083,.05,-28),(-.416,-.201,1.084,.047,-15),(-.512,-.255,1.075,.052,-14),(-.633,-.306,1.019,0,-14)],.009,1)
    lock(21,'C',[(-.128,.097,1.115,.048,-26),(-.164,.236,1.041,.074,-14),(-.155,.365,.931,.096,-3),(-.142,.543,.832,.079,16),(-.114,.59,.586,0,11)],.01,1)
    lock(22,'A',[(-.407,-.325,.919,.055,-25),(-.461,-.36,.872,.095,-29),(-.542,-.361,.76,.101,-36),(-.561,-.295,.637,.087,-24),(-.618,-.285,.464,.053,-6),(-.682,-.283,.412,0,3)],.011,2)
    lock(23,'A',[(-.608,-.015,1.013,.09,-72),(-.699,-.003,.875,.122,-69),(-.753,-.028,.747,.101,-49),(-.852,-.079,.624,0,-53)],.012,2)
    lock(24,'A',[(-.245,-.214,1.15,.046,-65),(-.312,-.261,1.131,.074,-47),(-.405,-.276,.999,.089,-35),(-.513,-.326,.95,.087,-15),(-.585,-.346,.85,.063,2),(-.681,-.329,.738,0,15)],.009,2)
    lock(26,'C',[(-.028,.017,1.125,.048,13),(-.004,.133,1.051,.08,-21),(.061,.24,.989,.11,-33),(.148,.259,.914,.096,-33),(.196,.344,.888,0,-20)],.01,2)
    lock(27,'C',[(-.362,.024,1.108,.05,-16),(-.458,.123,1.093,.094,11),(-.575,.187,1.039,.11,19),(-.726,.255,.931,.093,38),(-.807,.311,.818,.048,44),(-.875,.33,.651,0,19)],.01,2)
def grass(m):
    # Fans share a basal hem and arc out radially from the sod
    rng=np.random.default_rng(4881)
    class Hem:
        p=m.p[:54]
        f=m.f[:72]
    projection_base=lambda P:projection(Hem,P,cross(Z,P),Z,O)
    for i in range(17):
        th=(i+.3)*2*pi/17
        if i in (11,12,0):continue
        g=5 if i%3!=1 else 4
        phi=.155*rng.uniform(.76,1.02)
        def point(u,r,z):
            t=th+(u*2-1)*phi
            return a(cos(t)*r,sin(t)*r*.86,z)
        m.panel('tuft'+str(i),.216,.222)
        r=.727+.057*sin(7*th)+.041*cos(5*th)
        r=max(.744,r)
        def base_r(u):
            V=point(u,1,0);P=unit(V);dep=projection_base(P)
            return max(.68,(max(dep(0,h,-.2) for h in [0,.016,.032,.045])+.025)/length(V))
        prev=[]
        for j in range(g+1):
            u=j/g
            v=m.vert(point(u,base_r(u),.002),{'root':1})
            prev.append(v)
        sway=.157*sin(4*th+.7)
        for j in range(g):
            u=j/g;v=(j+1)/g
            h=rng.uniform(.063,.196)*(1.21 if i in [0,7,9,16,4] else .88)
            if i in [3,16,10]:h*=.69
            if i in (1,2,3,4,9,14,15,16):h=min(h,.117+.009*sin(2*j+i))
            if i==7:h=min(h,.184)
            b=rng.uniform(.024,.079)
            l=m.vert(point(u+.019+sway*.45,base_r(u)+b*.6,h*.65),{'root':1})
            q=m.vert(point(v-.02+sway*.45,base_r(v)+b*.6,h*.65),{'root':1})
            t=m.vert(point((u+v)/2+sway+.07*sin(3*j+i)+(.082 if i==7 and j==1 else 0),base_r((u+v)/2)+b*1.66,h),{'root':1})
            m.tri(prev[j],prev[j+1],l,(u,0),(v,0),(u+.023,.55))
            m.tri(prev[j+1],q,l,(v,0),(v-.022,.55),(u+.023,.55))
            m.tri(l,q,t,(u+.023,.55),(v-.022,.55),((u+v)/2,1))
def knot(m):
    # tuck the loose turn under the shoulder sling
    def pair(name,front=False):
        ids=np.unique(np.array(m.f)[np.array(m.tags)==name])
        return ids[:2] if front else ids[-2:]
    m.panel('band10',.161,.326)
    r=pair('band0');q=pair('band3')
    middle=[m.vert((m.p[x]+m.p[y])*.5+Y*.047,{'chest':1}) for x,y in zip(r,q)]
    for j,(u,v) in enumerate(zip([r,middle],[middle,q])):
        lo=j*.5
        m.tri(*u,v[0],(0,lo),(1,lo),(0,lo+.5),True)
        m.tri(u[1],v[1],v[0],(1,lo),(1,lo+.5),(0,lo+.5),True)
    r=pair('band0',True);q=pair('band2')
    m.panel('band11',.15,.098)
    m.tri(*r,q[0],(0,0),(1,0),(0,1))
    m.tri(r[1],q[1],q[0],(1,0),(1,1),(0,1))
