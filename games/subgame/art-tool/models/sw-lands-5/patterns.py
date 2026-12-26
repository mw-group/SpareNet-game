"""Hand cut forms. Use shared positions at every seam, independent UVs per corner."""

def rect(x,y,r,b):
    # bottom left, bottom right, top right, top left
    return [(x,b),(r,b),(r,y),(x,y)]

def spin(uv,n=1):
    return uv[n:]+uv[:n]

wood=rect(850,689,915,1013)
walnut=rect(761,692,830,1011)
rail=rect(235,838,377,915)
board=rect(234,688,377,821)
door=rect(487,6,633,352)
beam=rect(933,689,1013,1016)

class Form:
    def __init__(self,pts):
        self.p=pts
        self.f=[]
    def face(self,idx,t):
        assert len(idx)==len(t)
        for j in range(1,len(idx)-1):
            self.f.append(([idx[k] for k in (0,j,j+1)],[t[k] for k in (0,j,j+1)]))
    def tri(self,a,b,c,t):
        self.face([a,b,c],t[:3])

def heap(other):
    # The near module has only four boundary points. Return both reliefs to
    # this exact loop, regardless of which way the neighbour is mirrored.
    m=Form([(-2,0,0),(2,0,0),(2,3,0),(-2,3,0)])
    face,tri=m.face,m.tri
    if not other:
        m.p.extend([(-1.91,.72,.24),(-.03,.095,.32),(.41,2.39,.35),(-1.41,2.93,.26),
                    (1.92,.655,.23)])
        # Double doors from the light, tipped armoire in the large plate.
        face([4,5,6,7],[(318,254),(137,312),(76,169),(272,99)])
        # Bowed head and spindles from the other end of that plate.
        face([5,8,2,6],[(292,248),(472,233),(472,6),(219,5)])
        tri(0,1,5,[(236,908),(377,908),(301,842)])
        tri(5,1,8,[(236,758),(376,808),(376,758)])
        tri(8,1,2,walnut)
        tri(0,4,5,[(369,911),(369,838),(236,838)])
        tri(0,3,4,spin(walnut,2))
        tri(4,3,7,[(548,1009),(548,692),(601,697)])
        tri(3,2,7,spin(rail,2))
        tri(7,2,6,[(234,915),(378,863),(314,915)])
        face([0,1,2,3],rect(158,99,471,349))
    else:
        m.p.extend([(-1.94,2.44,.24),(-.53,2.95,.27),(.24,.495,.33),(-1.16,.045,.35),
                    (-.275,2.14,.29),(1.816,1.674,.24),(1.966,2.343,.31)])
        # Door, inverted. Subdivide only the side that bears the drawers.
        a,b,c,d=spin(door,2)
        e=tuple(v*.33+u*.67 for v,u in zip(b,c))
        face([7,6,8,5,4],[a,b,e,c,d])
        face([8,6,1,9],[(391,887),(413,1016),(529,1016),(529,887)])
        face([8,9,10,5],[(916,352),(916,6),(817,6),(817,352)])
        tri(0,7,4,[(934,1015),(1012,994),(994,691)])
        tri(0,4,3,spin(board,2))
        tri(7,1,6,[(235,758),(378,820),(298,759)])
        tri(0,1,7,wood)
        tri(4,5,3,board)
        tri(3,5,2,wood)
        tri(5,10,2,[(236,816),(375,816),(375,779)])
        tri(10,9,2,wood)
        tri(9,1,2,walnut)
        face([0,1,2,3],rect(8,7,333,251))
    return m

def cap():
    m=Form([(x,y,z) for x in (-2,2) for y,z in
            [(0,0),(.144,.35),(.9,-.085),(.9,-1.2)]])
    m.p.extend([(-.38,1.20,-.11),(-.23,.695,-.04)])
    f=m.face
    f([0,1,2,3],spin(wood))
    f([4,5,6,7],spin(wood))
    f([0,4,5,1],spin(beam))
    f([0,4,7,3],spin(beam))
    f([1,9,8,2],[(234,673),(519,621),(527,555),(232,555)])
    # A diagonal cut under the crest follows the turned rail.
    f([1,5,6,9],[(81,175),(465,234),(465,95),(284,123)])
    f([8,9,3,2],spin(rail))
    f([3,9,6,7],spin(beam,1))
    return m

def gable():
    # The broad torn strip keeps its own UV projection. At the broken
    # outside lip the interior paper and limewash fold onto the same edge.
    outline=[(-4.2,0),(4.2,0),(4.2,3.51),(4.2,4.87),(4.2,7.4),
             (-4.2,7.4),(-4.2,4.88),(-4.2,2.58)]
    frame=[(-2.69,2.35),(-.255,2.52),(-.255,4.6),(-2.69,4.43)]
    window=[(-1.8,2.551),(-1.09,2.601),(-1.09,4.401),(-1.8,4.351)]
    m=Form([(x,y,0) for x,y in outline]+[(.25,9.4,z) for z in (.2,-.2)]
       +[(x,y,z) for z in (.2,-.2) for x,y in frame]+[(x,y,0) for x,y in window])
    for j in (0,1):
        a,b,c,d=range(10+j*4,14+j*4)
        ridge=8+j
        def project(vs, uvs): m.face(vs,[uvs[x] for x in vs])
        p={0:(5,678),1:(221,678),2:(221,434),b:(106,447),a:(45,451),7:(5,446)}
        project([a,0,1,b],p)
        project([0,a,7],p)
        project([b,1,2],p)
        p={3:(220,536),4:(220,421),5:(5,422),6:(5,523),d:(41,541),c:(104,540)}
        project([3,4,c],p)
        project([6,d,5],p)
        # Keep the sheet of pale plaster continuous over the broken lintel.
        project([4,ridge,c],p | {ridge:(118,422)})
        project([ridge,5,d,c],p | {ridge:(118,422)})

        m.face([7,a,d,6],rect(704,365,849,674) if not j else rect(540,408,689,634))
        m.face([b,2,3,c],[(704,580),(848,531),(847,464),(704,480)] if not j else rect(540,399,689,634))
        m.face([a,b,19,18],rect(824,311,909,329))
        m.face([b,c,20,19],spin(rect(651,29,725,323) if not j else rect(502,31,616,337)))
        m.face([c,d,21,20],spin(rect(824,12,903,24),2))
        m.face([d,a,18,21],spin(rect(651,29,725,323),3))
    m.tri(4,8,9,spin(walnut))
    m.tri(5,8,9,spin(wood))
    return m

def mirror():
    # The inside edge meets in a single bead. A full double rim here
    # would consume the whole allowance before either foot was formed.
    m=Form([(s*x,y,z) for s in (-1,1) for x,y,z in
           [(.35,.14,.068),(.35,.14,-.068),(.24,.272,0),
            (.314,1.75,.055),(.314,1.75,-.055),(.216,1.51,0),
            (.286,0,.25),(.286,0,-.25)]]+[(0,.107,0)])
    f=m.face
    for s in (0,8):
        def g(ii,uv): f([s+j for j in ii],uv)
        g([0,2,5,3],rect(980,8,1018,193))
        g([2,1,4,5],rect(930,8,965,193))
        g([1,0,3,4],rect(785,692,830,1011))
        g([0,1,7,6],spin(rail))
        f([s+6,s+0,16],rail[:3])
        f([s+7,s+1,16],rail[:3])
        f([s+6,s+7,16],walnut[:3])
    f([3,11,13,5],rect(231,605,529,552))
    f([4,12,13,5],rect(231,605,529,552))
    f([3,4,12,11],spin(walnut))
    f([0,8,10,2],rect(824,308,910,343))
    f([1,9,10,2],rect(930,302,1014,324))
    f([0,8,16],walnut[:3])
    f([1,9,16],walnut[:3])
    return m

def wardrobe():
    m=Form([(-.514,0,.275),(.514,0,.275),(.55,1.956,.26),(-.55,1.956,.26),
            (-.514,0,-.27),(.514,0,-.27),(.55,2.053,-.30),(-.55,2.053,-.30),(0,2.1,.3)])
    f=m.face
    f([0,1,2,3],rect(8,6,148,520))
    f([5,4,7,6],rect(316,7,530,443))
    f([4,0,3,7],rect(544,8,642,441))
    f([1,5,6,2],rect(658,8,756,441))
    f([3,2,8],[(497,475),(595,475),(546,456)])
    f([8,2,6],[(77,1016),(147,1016),(147,944)])
    f([8,6,7],[(77,1016),(147,944),(7,944)])
    f([8,7,3],[(77,1016),(7,944),(7,1016)])
    f([4,5,1,0],rect(775,926,860,973))
    return m

def build(key):
    m={'heap':lambda:heap(False),'heap-b':lambda:heap(True),'heap-top':cap,
       'gable':gable,'mirror':mirror,'wardrobe-shut':wardrobe}[key]()
    return m.p,m.f
