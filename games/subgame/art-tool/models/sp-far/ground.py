def ground_paint(houses):
    snow=paint('snow')
    Y,X=np.mgrid[6.5:-6.5:887j,-12:12:1774j]
    snow=scale(snow,1774,887)
    edge=(1-(np.abs(X/12)**2.6+np.abs(Y/6.5)**2.6)**(1/2.6))
    # Periwinkle bounce on the back slope and a little reflected gold
    # around the foundations. House shadows run away from the valley.
    snow=mix(snow,[169,159,212],.43*smooth((Y-1)/5))
    snow=mix(snow,[193,172,214],.52*(1-smooth(edge/.18)))
    snow=mix(snow,[255,218,212],.73*(1-smooth(edge/.043)))
    snow=trail(snow,X,Y)
    for h in houses:
        contact=h.sdf(X,Y)
        cast=np.minimum.reduce([h.sdf(X-dx,Y-dx*.72) for dx in [.32,.69,1.05,1.51]])
        snow=mix(snow,[132,134,200],.42*(1-smooth((cast+.09)/.56)))
        snow=mix(snow,[108,86,147],.66*np.exp(-np.maximum(0,contact)*2.1))
        snow=mix(snow,[255,235,216],.49*(1-smooth((contact-.01)/.129)))
    Tile('slope',10,820,776,194,snow)
def slope(s,houses):
    # Build a constrained triangulation around the actual foundation loops.
    # The six cutouts are sewn to the walls using the very same vertices.
    perimeter=[]
    def sp(t):return math.copysign(abs(t)**(2/2.6),t)
    for j in range(32):
        a=2*pi*j/32
        perimeter.append(s.vert(12*sp(cos(a)),6.5*sp(sin(a)),-.1))
    pins=perimeter+sum([h.p for h in houses],[])
    edges=[]
    for loop in [perimeter]+[h.p for h in houses]:
        edges.extend([(pins.index(a),pins.index(b)) for a,b in zip(loop,loop[1:]+loop[:1])])
    def add(x,y,z=None):
        dd=np.array([h.sdf(x,y) for h in houses])
        if min(dd)<.29:return False
        if min(math.hypot(x-s.v[i][0],y-s.v[i][1]) for i in pins)<.5:return False
        f=1-(abs(x/12)**2.6+abs(y/6.5)**2.6)**(1/2.6)
        if f<.035:return False
        if z is None:
            z=np.average([h.z for h in houses],weights=np.exp(-dd*1.8))
            z=z*min(1,(f/.49)**.76)+.10*sin(1.6*x+1.5*y)+.07*cos(2.7*x-y)+.12
        pins.append(s.vert(x,y,max(.083,z)))
        return True
    for j in range(25):
        a=2*pi*(j+.13)/25
        r=.89+.028*cos(7*a)
        add(12*sp(cos(a))*r,6.5*sp(sin(a))*r)
    for y,xs in [(-4.35,[-6.7,-4.4,-2,-.5,2.2,4.3,7.5]),(-2.28,[-5.95,-3.7,-1.6,.3,2.45,7.8]),
                 (-.05,[-7.5,-5, .65,3.4]),(2.09,[-8.3,-3.95,-1.35,4.8,7.05]),(4.46,[-4.5,-2.1,1.6,4.5])]:
        for x in xs:add(x,y+.24*sin(x*2.2+y))
    print('Slope pins',len(pins))
    uv=rects['slope']
    verts=[Vector(s.v[k][:2]) for k in pins]
    pts,_,tris,orig,_,_=geometry.delaunay_2d_cdt(verts,edges,[],0,1e-6)
    for tri in tris:
        center=np.mean([pts[i][:] for i in tri],axis=0)
        if min(h.sdf(*center) for h in houses)<-1e-6:continue
        ids=[pins[orig[i][0]] for i in tri]
        s.tri(ids,[uv.uv(s.v[k][0]/24+.5,.5-s.v[k][1]/13) for k in ids])
def hamlet():
    s=Skin('hamlet')
    cottages_paint()
    houses=[Cottage(i,t) for i,t in enumerate(lots)]
    for h in houses:h.build(s)
    ground_paint(houses)
    slope(s,houses)
    return s
