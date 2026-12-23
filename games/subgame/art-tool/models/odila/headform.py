"""Retopology guides, followed by the nib and the reading glasses.
Distances are in drawing units. One unit measures 1.611 mm."""
from math import sin, cos, pi
from sculpt import pt,face,join,fan

# Longer intervals on the crown, the neck and the gently rounded cranium.
# More meridians meet at the eye sockets, nose and helix.
levels=[
    [0,2,4,6,8,10,13,15],
    [0,2,4,6,8,10,12,14,15],
    [0,2,4,5,6,7,8,10,13,15],
    [0,2,4,5,6,7,8,9,10,11,12,13,14,15],
    [0,1,2,4,6,7,8,9,10],
    [0,1,2,3,5,7,8,9,10,11,12,13,14,15],
    [0,1,2,3,4,5,6,7,8,9,10],
    [0,1,2,3,5,7,8,9,10,11,12,13,14,15],
    [0,1,2,3,4,5,6,7,8,9,10],
    [0,2,3,4,5,6,7,8,9,10,11,12,13,14,15],
    [0,2,4,5,6,7,8,9,10],
    [0,2,4,6,8,9,10,11,12,13,14,15],
    [0,2,4,6,7,8,9,10],
    [0,2,4,6,8,10,11,12,13,14,15],
    [0,2,4,6,8,10,13,15],
    [0,2,3,4,6,8,10,11]]
# Curved sweep of the ear, lobe low and forward. The rear edge
# rolls in to meet the lower wave of the coiffure behind the ear.
ear={
 2:[(94,-58,266),(98,-41,263),None,(96,4,263)],
 3:[(100,-62,252),(109,-45,251),(114,-31,249),(106,-8,247)],
 4:[(103,-63,237),(117,-45,241),(126,-26,239),(109,-7,235)],
 5:[(103,-65,229),(118,-47,228),(131,-23,229),(114,-6,226)],
 6:[(102,-66,217),(116,-48,215),(134,-20,217),(119,-1,214)],
 7:[(101,-67,205),(114,-49,203),(134,-20,205),(122,-1,203)],
 8:[(100,-68,194),(112,-49,192),(130,-23,194),(126,-2,194)],
 9:[(102,-69,181),(113,-48,181),(122,-29,184),(134,-1,181)]}
def section(r,n,v):
    return [(r[i%n],(i/n+.5,v)) for i in range(-n//2,n//2+1) if i%n in r]

def strip(a,b):
    # Zipper across the two arc-length partitions. At the back the
    # longer vertical edges also accept an intermediate temple vertex.
    i=j=0
    while i+1<len(a) or j+1<len(b):
        da=sum(p[1][0] for p in a[i:i+2]) if i+1<len(a) else 10
        db=sum(p[1][0] for p in b[j:j+2]) if j+1<len(b) else 10
        poly=[a[i]]
        if da<db+1.e-6:
            i+=1;poly.append(a[i])
        if db<da+1.e-6:
            poly.append(b[j+1])
        poly.append(b[j])
        if db<da+1.e-6:j+=1
        face([p[0] for p in poly],[p[1] for p in poly],'portrait')

def bridge_rows(rows):
    for i in range(len(rows)-1):
        a,b=rows[i:i+2]
        if a[0][1][0]<.01 and b[0][1][0]<.01:
            strip(a,b);continue
        centre=lambda z:[p for p in z if .1666<p[1][0]<.8334]
        strip(centre(a),centre(b))
        if a[0][1][0]>.01:continue
        c=rows[i+2]
        for sign in [-1,1]:
            # The five intervals spanning half the back terminate at q=10.
            start,end,mid=(a[:6],c[:6],b[0]) if sign<0 else (a[-6:][::-1],c[-6:][::-1],b[-1])
            strip(start[:-1],end[:-1])
            for p,l in [(start[-2],start[-1]),(end[-2],start[-2]),(end[-1],end[-2])]:
                face([mid[0],p[0],l[0]],[mid[1],p[1],l[1]],'portrait')

def stylus(loop):
    # Polished rosewood socket, flared ferrule, flat spade-shaped nib.
    v=0
    for x,r,d,w in [(87,9.5,9.4,.15),(117,8,8,.45),(123,8.2,8.3,.52),
                    (129,6,4.1,.60),(141,10,3.9,.74),(154,4,3.2,.913)]:
        row=[]
        for i in range(6):
            a=pi*(i/3-1)
            row.append(pt(x+.436*r*cos(a),95+.186*(x-87)+d*sin(a),52-.487*(x-87)+.90*r*cos(a),'head'))
        join(loop,row,'pen',v,w,shift=0)
        loop=row;v=w
    fan(loop,pt(161,109,16,'head'),'pen',v,1,shift=0)

def glasses():
    # Triangular rolled section with the broad bevel facing forward.
    # Leave an opening in the band for each joint, then grow the bridge
    # and both temples from those actual edges. No overlapping geometry.
    ports={}
    for s in [-1,1]:
        rows=[];count=18
        for i in range(count):
            a=i*2*pi/count
            row=[]
            for dr,dy in [(-3.05,-1.35),(3.05,-3.25),(3.05,3.25)]:
                r=22.7+dr
                x=47+r*cos(a)
                z=217.5-r*sin(a)
                # Continuous bevel following the high cheek into the bridge.
                depth=[124,125,127.3,130.7,134.5,138.8,142.6,146.7,151.15,
                       152.8,150.9,145.6,139.7,134.4,129.6,126,124.3,123.45]
                y=-depth[i]+(dr-3.05)*(.48*cos(a)-.12*sin(a))
                row.append(pt(s*x,y+dy,z,'head'))
            rows.append(row)
        for i,row in enumerate(rows):
            other=rows[(i+1)%count]
            for j in range(3):
                k=(j+1)%3
                if j==1 and i in [0,8]:
                    a,b=(row,other) if i==0 else (other,row)
                    ports[s,i]=[a[j],b[j],b[k],a[k]]
                    continue
                a,b=i/count,(i+1)/count
                c,d=j/3,(j+1)/3
                face([row[j],other[j],other[k],row[k]],[(a,c),(b,c),(b,d),(a,d)],'rim'+str(s))
    # Bottom front, top front, top back, bottom back, looking head-on.
    offsets=[(-1,1),(-1,-1),(1,-1),(1,1)]
    prev=ports[-1,8]
    for i,(x,y,t) in enumerate([(-12,-155,204),(0,-156.45,201),(12,-155,204),(21,-152,211)]):
        row=ports[1,8] if i==3 else [pt(x,y+3.18*j,t+3.12*k,'head') for j,k in offsets]
        join(prev,row,'bridge',i/4,(i+1)/4,shift=0);prev=row
    for s in [-1,1]:
        prev=ports[s,0];v=0
        for x,y,t,sn,cs,w in [(83,-120,210,.48,.88,.12),(94,-105,205,.84,.54,.32),
                              (105,-82,195,.94,.34,.67),(123,-48,180,.95,.31,.94)]:
            row=[pt(s*(x-3.16*j*sn),y+3.16*j*cs,t+3.13*k,'head') for j,k in offsets]
            join(prev,row,'arm'+str(s),v,w,shift=0)
            prev=row;v=w
        fan(prev,pt(122*s,-44,179.6,'head'),'arm'+str(s),v,1,shift=0)
