from workshop import *
@model
def dine():
    n=36
    rings=[]
    for z,r,depth,twist in [(0,.562,.048,.067),(.48,.544,.03,.018),(.709,.526,.008,0),(.747,.509,.002,0),(.76,.476,0,0)]:
        loop=[]
        for i in range(n):
            a=2*pi*i/n;f=a*9
            k=cos(f)+.23*sin(f)+.1*sin(3*a)
            dr=depth*k
            h=z+depth*(.27-.245*cos(f)+.025*sin(4*a))
            loop.append(((r+dr)*cos(a+twist),(r+dr)*sin(a+twist),h))
        rings.append(loop)
    # top and tucked edge
    for a,b,v0,v1 in zip(rings,rings[1:],[0,.64,.917,.972],[.64,.917,.972,1]):
        band(a,b,'hem',v0,v1,3)
    face(C,rings[-1]);face(D,rings[0])
@model
def setting():
    cx=-.015;cy=-.019
    pl=lathe(19,[(0,.088),(.014,.139),(.027,.149),(.028,.128),(.014,.097)],[C,G,None,None],(C,None),cx,cy)
    for i,a in enumerate(pl[2:]):
        if i<2:
            b=pl[i+3]
            for j in range(19):face('china',[a[j-1],a[j],b[j],b[j-1]],bounds=(cx-.149,cy-.149,cx+.149,cy+.149))

    # folded service napkin, a mitred corner turned back
    def nap(x,y,z):
        return (cx+.925*x-.38*y,cy+.38*x+.925*y,z)
    prof=[(-.046,.014),(.046,.014),(.055,.026),(.043,.04),(.017,.042),(.007,.055),(-.041,.051),(-.055,.031)]
    rings=[[nap(x,y,h) for x,h in prof] for y in [-.079,.079]]
    from joinery import puncture
    puncture(pl[-1],[[rings[0][0],rings[0][1],rings[1][1],rings[1][0]]],lambda p:face('china',p,bounds=(cx-.149,cy-.149,cx+.149,cy+.149)),(0,1))
    band(*rings,[C,C,C,C,'roseband','damask',C,C],wrap=0,mode=1,skip=[0])
    for p in rings:face(C,p,ax=(0,2))
    # opaque cut lead crystal, stem and solid foot
    lathe(10,[(0,.038),(.012,.036),(.02,.009),(.054,.008),(.063,.029),(.092,.048),(.14,.044),(.14,.031),(.09,.026)],[G,'crystal',G,'crystal','crystal',('crystal',0,.26,1,1),G,('crystal',0,0,1,.76)],('crystal','crystal'),.181,.122)
    def silver(x,seq, fork):
        rings=[]
        for y,w,dx,z in seq:
            rings.append([(x+dx+i*w*.5,y,z+j*.006) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]])
        for i,(a,b) in enumerate(zip(rings,rings[1:])):
            mat=(B,.466,.084+i*.25,.891,.334+i*.25) if i<3 else ('crystal',.389,.327,.766,.715)
            band(a,b,[mat,mat,'prongs' if fork and i==len(rings)-2 else mat,mat],wrap=0)
        for a in [rings[0],rings[-1]]:face(G,a,ax=(0,2))
    silver(-.209,[(-.154,.024,0,.007),(-.14,.035,0,.006),(-.103,.026,0,.006),(-.007,.013,0,.008),(.03,.017,0,.017),(.046,.041,0,.014),(.095,.042,0,.01)],True)
    silver(.162,[(-.16,.019,0,.006),(-.15,.028,0,.006),(-.112,.021,0,.006),(-.027,.015,0,.008),(-.012,.03,-.007,.007),(.054,.024,-.005,.006),(.079,.013,0,.006)],False)
@model
def candle():
    # single lathed section from the foot to the well in the spent wax
    prof=[(0,.055),(.012,.065),(.027,.06),(.032,.039),(.058,.018),(.09,.016),(.111,.028),(.134,.021),(.15,.026),(.157,.044),(.17,.046),(.176,.024),(.188,.021),(.38,.019),(.364,.0065)]
    rings=[circ(8,z,r,ang=0) for z,r in prof]
    for i in [-2]:
        rings[i]=[(x,y,z-.004*(1+cos(3*j))) for j,(x,y,z) in enumerate(rings[i])]
    skin(rings,[B,G,B,B,B,B,G,B,B,G,B,G,'wax',C],(D,D),1)
@model
def stool():
    # Four branches grow out of the octagonal spindle.
    rings=lathe(8,[(.046,.044),(.128,.057),(.17,.067),(.208,.039),(.321,.049)],[None,G,U,U],(D,None),ang=-pi/8)
    band(rings[0],rings[1],U,skip=(0,2,4,6))
    for i in range(0,8,2):
        a=i*pi/4
        root=[rings[0][i],rings[0][i+1],rings[1][i+1],rings[1][i]]
        paths=[root]
        for x,z,w,h,dx in [(.103,.085,.023,.026,.009),(.145,.031,.019,.010,.021),(.148,0,.022,0,.023)]:
            paths.append([((x+dx*s)*cos(a)-w*k*sin(a),(x+dx*s)*sin(a)+w*k*cos(a),z+h*s) for k,s in [(-1,-1),(1,-1),(1,1),(-1,1)]])
        skin(paths,[A,A,G],(None,D))
    a=circ(12,.369,.165)
    seat_transition(rings[-1],a,('turned',.15,.05,.7,.84))
    b=circ(12,.432,.19);c=circ(12,.5,.157)
    band(a,b,'mossband',.016,.61,4)
    band(b,c,'mossband',.61,.96,4)
    face(M,c)
