from form import *
def turn(a):
    a=radians(a)
    return V(cos(a),sin(a),0),V(-sin(a),cos(a),0)
def chest(o,w,d,h,angle,seed):
    a,b=turn(angle)
    # Let the painted nail plates describe the small vertical corner cuts.
    # Project each outside corner along world Y to keep the two footprint extrema.
    left=-1+.16*d*b[0]/(w*a[0]) if seed==0 else -.977
    right=1+.15*d*b[0]/(w*a[0]) if seed==1 else .991
    outline=V([[left,-1],[right,-1],[.96,.95],[-1,1]])
    def hoop(z,f):return ring(V(o)+Z*z,a,b,(w*f,d*f),outline)
    foot=hoop(0,1);edge=hoop(h-.083,1.02);top=hoop(h,.937)
    # all bases sit flush on the floor or the larger crate
    for k,i in enumerate((0,2,3,4)):
        j=link(k,len(top))
        main='crate' if i==0 else 'panel'
        if i==3 and seed==2:main='crate'
        flip=(i+seed)%2
        face([foot[k],foot[j],edge[j],edge[k]],main,rectangle(flip,.031,1-flip,1))
        face([edge[k],edge[j],top[j],top[k]],'ash' if i!=4 else 'lip')
    cap(top,'panel',False,(b,-a))
def bag(o,r,h,lean,angle,seed):
    a,b=turn(angle)
    def line(z,f,stage):
        q=[]
        for i,ang in enumerate(around(6,.24)):
            c,s=cos(ang),sin(ang)
            w=1+.085*sin(23*i+stage*.7+seed)
            height=h*z
            if stage in (3,4,7):height+=.032*sin(i*41+seed)
            if stage==7:w*=.86+.3*cos(i*10)
            q.append(V(o)+lean*(z*z)+Z*height+w*r*f*(a*c+b*s*.87))
        return q
    # Combine the two low folds. Retain all six original seams at the widest
    # point and the uneven shoulder so the highlights still break in place.
    foot=line(0,.839,0)
    belly=line(.322,1.051,2)
    shoulder=line(.592,.952,3)
    def gather(row):
        c=avg(row)
        def fold(i):
            return c+(lerp(row[i],row[i+1],.43)-c)*V(1.22,1.22,1)
        return [fold(0),row[2],fold(3),row[5]]
    knot=gather(line(.822,.291,4))
    tie=line(.882,.269,5)
    center=avg(tie)
    cord_top=[center+(tie[i]-center)*1.13 for i in (0,2,4)]
    seam=[0,.31,.65,1,.69,.35,0]
    for i in range(6):
        j=link(i,6)
        u,v=seam[i:i+2]
        face([foot[i],foot[j],belly[j],belly[i]],'sack',rectangle(u,.632,v,1))
        face([belly[i],belly[j],shoulder[j],shoulder[i]],'sack',rectangle(u,.37,v,.632))
        # Two pairs of pleats come together under the cord.
        m,n=[0,0,1,2,2,3,0][i:i+2]
        uv=rectangle(u,.007,v,.37)
        if m==n:uv[2]=(u+.43*(v-u),.007)
        face([shoulder[i],shoulder[j],knot[n],knot[m]],'sack',uv)
    mouth=line(1,.582,7)
    # Keep all three high points in the frill. The wrap steps from four
    # pleats to three underneath them, widening again at the notched rim.
    rim=[mouth[i] for i in (0,2,3,4,5)]
    for i,(lo,hi) in enumerate(((0,1),(1,2),(2,2),(2,0))):
        j=link(i,4)
        face([knot[i],knot[j],cord_top[hi],cord_top[lo]],strip('wrap',i*.15,.29,.01,.64))
    for i,(lo,hi) in enumerate(((0,1),(1,1),(1,2),(2,2),(2,0))):
        j=link(i,5)
        uv=rectangle()
        points=[cord_top[lo],cord_top[hi],rim[j],rim[i]]
        if i in (2,4):
            points=points[1:]+points[:1]
            uv=uv[1:]+uv[:1]
        face(points,strip('sack',(.0,.144,.216,.288,.36)[i],.332,.26,.011),uv)
    if seed==1:
        c=avg(mouth)-Z*.117
        folds=[(p,q,c) for p,q in cycle(rim)]
    else:
        folds=[(rim[i],rim[j],rim[0]) for i,j in ((1,2),(2,3),(3,4))]
    for i,tri in enumerate(folds):
        face(tri,strip('sack',.14*((0,2,3,4,5)[i]%4),.4,.37,.87),[(0,0),(1,0),(.53,1)])
def crates():
    chest((-.608,.34,0),1.303,.902,.941,-2,0)
    chest((.696,.281,0),1.131,.947,.754,4,1)
    chest((-.674,.345,.941),.718,.659,.562,-14,2)
    bag((-.839,-.473,0),.387,1.081,V(.112,.124,0),-13,1)
    bag((-.062,-.477,0),.329,.892,V(-.115,.059,0),-2,2)
