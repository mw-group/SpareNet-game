# Molded polycarbonate shield, including returns on all four edges.
# The outer and inner faces are separate areas of one atlas.
glass={}
for inside in (0,1):
    rect=(548,777) if not inside else (789,965)
    for j in range(3):
        t=j/2
        for i in range(17):
            a=(i-8)*pi/16
            s=sin(a);c=cos(a)
            r=3.7*inside
            x=(67-r-1.4*t-1.3*(1-t)*s**8)*s
            y=777-c*(103-51*t)-21*t*(1-c)+r*c*.75
            v=109-42*c-t*(30+23*c)+r*c*.72
            glass[i,j,inside]=pt(x,y,v,'head',s,c,i/16,t)
            if i and j:
                ij=[(i-1,j-1),(i,j-1),(i,j),(i-1,j)]
                patch(tuple(glass[k,l,inside] for k,l in ij),
                      tuple((lerp(*rect,k/16),1018-137*l/2) for k,l in ij),'glass'+str(inside))
edge=[(k,0) for k in range(17)]+[(16,1)]+[(k,2) for k in reversed(range(17))]+[(0,1)]
for i,ij in enumerate(edge):
    nextij=edge[(i+1)%len(edge)]
    patch(tuple(glass[(*v,k)] for v,k in [(ij,0),(ij,1),(nextij,1),(nextij,0)]),
          ((976,881+i*3.8),(1018,881+i*3.8),(1018,884.8+i*3.8),(976,884.8+i*3.8)),'rim')
# Mic, speaker and antenna. Tangent plane follows the shoulder strap.
for h,(z,rx,dep,tv) in enumerate([(-20,12,10,715),(-16,16,13,723),(13,16,13,768),(19,13,11,780),(21,9,7,788)]):
    ring=[]
    for i,s,c in circle(10):
        x=rx*sp(s,.47);y=-dep*sp(c,.44)
        ring.append(pt(65+x-z*.21,711.9+y+x*.53-z*.58,217+z+x*.21+y*.40,'chest2',s,c,x,z))
    if h:stitch(prev,ring,(804,940),old,tv,'mic')
    else:socket=ring
    prev=ring;old=tv
tip(prev,pt(60,696,238,'chest2',0,0,0,22),(804,940),788,796,'mic',seam=5)
for h,z in enumerate((170,194)):
    ring=[]
    for i,s,c in circle(6):
        ring.append(pt(84+s*3-(z-170)*.23,727-c*3,z,'chest2',s,c))
    if not h:tip(ring,pt(84,727,168,'chest2'),(950,1018),714,708,'aerial',seam=3)
    else:
        stitch(prev,ring,(950,1018),714,789,'aerial')
        bridge(ring,socket,(950,1018),789,796,'aerial')
    prev=ring
report('equipped')
