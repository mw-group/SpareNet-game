# Formed shield and its two pressed hinge plates. The two faces share the
# same contour, meeting at a rolled return. The knuckles replace the end faces.
glass={}
N=24
J=6
def lens_uv(i,j,k):
    return lerp(*( (548,777) if not k else (789,965) ),i/N),1018-137*j/J
for inside in (0,1):
    for j,t in enumerate([0,.065,.275,.50,.725,.935,1]):
        for i in range(N+1):
            d=min(i,N-i)
            a=(i-N/2)*pi/N
            s=sin(a);c=cos(a)
            r=4.6*inside
            x=(67-r-1.4*t-1.3*(1-t)*s**8)*s
            y=777-c*(103-51*t)-21*t*(1-c)+r*c*.82
            v=109-42*c-t*(30+23*c)+r*c*.82
            if d<=2:
                # Seat for the metal pivot
                x=(1 if i>N/2 else -1)*(65.7-r+(.1 if d==1 else 0))
                y=785-12*d-13*t+7*t*(d==2)
                v=117-4*d-36*t
            elif d==3:
                x=sp(s,0)*(63-r*.985)
                vdelta=inside*2.02
                y=746-3*t
                v=98-38*t+vdelta
            glass[i,j,inside]=pt(x,y,v,'head',s,c,i/N,t)
            if i and j and (inside or not (i<=2 or i>=N-1) or j==1 or j==J):
                ij=[(i-1,j-1),(i,j-1),(i,j),(i-1,j)]
                patch(tuple(glass[k,l,inside] for k,l in ij),
                      tuple(lens_uv(k,l,inside) for k,l in ij),'glass'+str(inside))
for q in [0,N-2]:
    path=[(0,1),(1,1),(2,1),(2,2),(2,3),(2,4),(2,5),(1,5),(0,5),(0,4),(0,3),(0,2)]
    old=[glass[q+i,j,0] for i,j in path]
    olduv=[lens_uv(q+i,j,0) for i,j in path]
    sig=-1 if q==0 else 1
    for radp,deep,size in [(10.6,65.9,.88),(10,68.6,.69),(8.5,69,.56),(7.1,68.25,.46),(6.2,70.5,.37),(4.9,71,.26)]:
        arr=[];uv=[]
        for j in range(12):
            a=(j-1)*pi/6;u=sin(a);v=cos(a)
            arr.append(pt(sig*deep,766.5+sig*u*radp,94.9+radp*v,'head',sig,0,(q+1+u*size)/N,.5-.34*size*v))
            uv.append(lens_uv(q+1+u*size,3-2*size*v,0))
        for j in range(12):patch((old[j-1],old[j],arr[j],arr[j-1]),(olduv[j-1],olduv[j],uv[j],uv[j-1]),'glass0')
        old=arr;olduv=uv
    # use the original middle vertex as the crown
    h=glass[q+1,3,0];verts[h]=(sig*71.7,766.5,94.9)
    for j in range(12):patch((old[j-1],old[j],h),(olduv[j-1],olduv[j],lens_uv(q+1,3,0)),'glass0')
edge=[(k,0) for k in range(N+1)]+[(N,j) for j in range(1,J)]+[(k,J) for k in reversed(range(N+1))]+[(0,j) for j in reversed(range(1,J))]
for i,ij in enumerate(edge):
    nxt=edge[(i+1)%len(edge)]
    patch(tuple(glass[(*v,k)] for v,k in [(ij,0),(ij,1),(nxt,1),(nxt,0)]),
          tuple((u,881+136*j/len(edge)) for u,j in [(976,i),(1018,i),(1018,i+1),(976,i+1)]),'rim')
# Shoulder radio with an integral strain relief and aerial. The speaker surround
# is built front to rear, making room for the aerial on the upper return.
def mic_pt(x,y,z):
    return pt(65+x-z*.21,710.6+y+x*.53-z*.58,217+z+x*.21+y*.40,'chest2',x/16,-y/13,x,z)
# contour in front plane. Angular pitch concentrates vertices at the bends.
mic=[]
for i,s,c in circle(16):
    mic.append((sp(s,.48),-sp(c,.48)))
def micuv(q,size):return 872+q[0]*size*68,755+q[1]*size*40
bands=[]
for h,(w,l,dep,r) in enumerate([(10.1,11.8,-14,.44),(11.9,13.4,-15.5,.52),(13.2,14.9,-15.5,.59),(13.8,16,-13.6,.65),(15.5,17.6,-13.1,.70),(16.5,19,-10,.75),(16.5,19,7,.84),(15.5,18.2,10,.88),(12.2,15,12,.94)]):
    row=[mic_pt(s*w,dep,c*l-(2 if h<4 else 0)) for s,c in mic]
    uv=[micuv(q,r) for q in mic]
    bands.append((row,uv))
    if h:
        for j in range(16):
            k=(j+1)%16
            if h==6 and j in (0,1):continue
            patch((prev[j],prev[k],row[k],row[j]),(old[j],old[k],uv[k],uv[j]),'mic')
    else:
        center=mic_pt(0,-14,-2)
        for j in range(16):patch((row[j-1],row[j],center),(uv[j-1],uv[j],(872,755)),'mic')
    old=uv;prev=row
# seam to the back
cen=mic_pt(0,12.5,0)
for j in range(16):
    patch((row[j-1],row[j],cen),tuple((983+30*s,767+24*c) for s,c in [mic[j-1],mic[j],(0,0)]),'case')
last=[bands[h][0][i] for h,i in [(5,0),(5,1),(5,2),(6,2),(6,1),(6,0)]]
for h,(z,r) in enumerate([(-20,5.25),(-23,5.25),(-25,3.35),(-46,3.15),(-49,2.95)]):
    rr=[mic_pt(8+r*sin((j-1)*pi/3),-1-r*cos((j-1)*pi/3),z) for j in range(6)]
    stitch(last,rr,(950,1018),740-5.6*h,740-5.6*(h+1),'aerial')
    last=rr
tip(last,mic_pt(8,-1,-50),(950,1018),712,708,'aerial',seam=3)
report('equipped')
# Ribbed cable, with ferrules, following the edge of the front plate.
lead=[(65,706,239.45,3.85),(65,706,243,4.1),(65,704,248,3.1),(65.2,701,252,2.54),
      (66,699,263,2.75),(68,695,284,2.75),(71,693.5,306,2.75),
      (74,698,324,2.75),(75,702,337,2.75),(76,702,343,3.1),(76,704 if lite else 705.4,346,3.5),(76,704 if lite else 707.3,348,3.4)]
for h,(xc,yc,v,r) in enumerate(lead):
    ring=[pt(xc+r*s,yc-r*c,v,'chest2',s,c,0,v) for j,s,c in circle(6)]
    if not h:tip(ring,pt(xc,yc,238.93,'chest2'),(952,1014),v,239,'lead',seam=3)
    else:stitch(prev,ring,(952,1014),old,v,'lead')
    old=v;prev=ring
tip(ring,pt(76,704 if lite else 708.5,349,'chest2'),(952,1014),348,350,'lead',seam=3)
