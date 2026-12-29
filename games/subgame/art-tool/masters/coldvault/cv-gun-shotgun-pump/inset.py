# The blind milled pocket is part of the receiver loft. Trace parallel closed
# curves in its local side plane, then stitch them into the original boundary.
def pocket(p,rows,m,ts):
    edge=[r[19*m] for r in rows[:-1]]+rows[-1][19*m:16*m:-1]+[r[16*m] for r in rows[::-1][:-1]]+rows[0][16*m:19*m]
    def sd(y,z):
        a=abs(y-129)-64;b=abs(z-48)-4
        return max(hypot(max(a,0),max(b,0))+min(max(a,b),0)-8,(56-y+(z-48)*.76)/1.256)
    def chart(y,z):
        # On the side flats the transverse chart follows the height of the section
        return (bu(y),lerp(z,[32,42,53,63],[perim[k] for k in (19,18,17,16)]))
    border={r[j]:(bu(p.v[r[j]][1]),ts[j]) for j in range(16*m,19*m+1) for r in rows}
    def poly(r):
        p.face(r,'body',[border.get(i,chart(p.v[i][1],p.v[i][2])) for i in r])
    prev=[]
    steps=[(1.48,0),(.87,.065),(.31,.38),(-.33,1.11),(-.94,1.48),(-1.61,1.56)]
    if level==2:steps=flow(steps,3)
    for k,(dist,cut) in enumerate(steps):
        r=[]
        for i0,i1 in zip(edge,edge[1:]+edge[:1]):
            _,y,z=p.v[i0];_,ey,ez=p.v[i1]
            # shoulder arcs require more runs than the broad central flats
            stepsize=detail(6,3.7,1.55) if min(y,ey)<76 or max(y,ey)>180 else detail(18,15,5)
            n=ceil(hypot(ey-y,ez-z)/stepsize)
            vs=[]
            for j in range(n):
                dy=y-129+(ey-y)*j/n;dz=z-48+(ez-z)*j/n
                lo=0;hi=1
                for _ in range(19):
                    f=(lo+hi)*.5
                    if sd(129+dy*f,48+dz*f)>dist:hi=f
                    else:lo=f
                vs.append(p.pt((-21+cut,129+dy*f,48+dz*f)))
            r+=vs
            if k==0:
                for j in range(1,len(vs)):poly([i0,vs[j-1],vs[j]])
        if k:
            for j in range(len(r)):poly([prev[j-1],prev[j],r[j],r[j-1]])
        else:
            loc=0
            for i0,i1 in zip(edge,edge[1:]+edge[:1]):
                _,y,z=p.v[i0];_,ey,ez=p.v[i1]
                stepsize=detail(6,3.7,1.55) if min(y,ey)<76 or max(y,ey)>180 else detail(18,15,5)
                n=ceil(hypot(ey-y,ez-z)/stepsize)
                poly([i0,i1,r[(loc+n)%len(r)],r[loc+n-1]])
                loc+=n
        prev=r
    mid=p.pt((-21+1.56,129,48))
    for j in range(len(prev)):poly([prev[j-1],prev[j],mid])
