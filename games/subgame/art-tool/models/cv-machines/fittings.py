def tank():
    Body('tank')
    n=16
    def red(v,Vv):
        # Alternate the long axis per course, preserving the same soft specular lobe
        bands=[.9,.63,.60,.495,.421,.364,.254,.47,.35,.28,.145,.16,.11]
        def draw(p,j,n):
            def coords(k,val):
                a=mirror((k+3)/4)
                u=bands.index(val)%2
                return (u,.115+.500*a+.205*(val-.47))
            M.face(p,"pipe",[coords(j,v),coords(j+1,v),coords(j+1,Vv),coords(j,Vv)])
        return draw
    S=[(0,.8),(.067,.8,trim('steel',4,.92,.7)),(.173,.799,trim('bed',4,1,0)),
       (.219,.745,trim('steel',4,.56,.21)),(.33,.745,trim('lip',4)),
       (.865,.745,red(.90,.63)),(.915,.759,trim('band',4)),(.947,.745,trim('steel',4,.48,.23)),
       (1.40,.745,red(.60,.495)),(1.71,.745,red(.495,.421)),(1.954,.745,red(.421,.364)),
       (2.396,.745,red(.364,.254)),(2.425,.769,trim('steel',4,.64,.34)),
       (2.516,.764,trim('band',4)),(2.65,.71,red(.47,.35)),(2.79,.582,red(.35,.28)),
       (2.87,.37,red(.28,.145)),(2.894,.218,red(.16,.11)),(2.92,.258,trim('steel',2,.53,.3)),
       (3,.258,trim('lip',2))]
    # Welded manometer boss replaces a patch of the front course.
    R=lathe('z',(0,0),n,S,None,'flange',{8:[11,12],9:[11,12]})
    Q=lathe('y',(0,1.68),8,[(-.754,.209),(-.792,.204,'gold'),(-.836,.174,'steel')],None,'gauge')
    socket(rimloop(R,8,10,11,13),Q[0],ramp('steel',0,1,0,.28,.83))
    finish()

def reel():
    Body('cable-drum')
    n=16
    def wood(r,R):
        def side(p,j,n):
            co=[(abs(b*sin(tau*a/n)),abs(b*cos(tau*a/n))) for a,b in [(j,r),(j+1,r),(j+1,R),(j,R)]]
            M.face(p,'reel',co)
        return side
    def winding(a,b):
        def draw(p,j,n):
            u=j%2
            M.face(p,'wire',[(u,a),(1-u,a),(1-u,b),(u,b)])
        return draw
    s=[(-.40,.083),(-.40,.175,disk('flange',.64,1)),
       (-.392,.586,wood(.312,.986)),(-.31,.60,trim('oak',16)),
       (-.297,.577,trim('oak',16)),(-.297,.465,trim('oak',16,1,0))]
    first=None
    for side in [-1,1]:
        rr=lathe('y',(0,.60),n,[(abs(p[0])*side,*p[1:]) for p in s])
        if not first:first=rr
    bridge(first[0],rr[0],ramp('steel',0,1,0,.97,.75))
    hoops=[first[-1]]+[axring('y',(0,.6),y,.47,n) for y in [-.15,0,.15]]+[rr[-1]]
    for p,q in zip(hoops,hoops[1:]):bridge(p,q,winding(0,1))
    finish()
