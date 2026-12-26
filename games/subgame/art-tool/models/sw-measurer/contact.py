"""Resolve contact of the measuring cord against the actual triangulated hand,
including changing diameters at the two survey knots. All units in mm."""
def solve_grips():
    m,c,l=allm[:3]
    hands={}
    for s in 'LR':
        hand=[i for i,n in enumerate(m.tris) if n in ['hand'+s,'fingers'+s]]
        h_ids,h_faces=np.unique(m.faces[hand],return_inverse=True)
        hands[s]=h_ids,h_faces.reshape(-1,3).tolist()
    ropeIds,ropes=np.unique(c.faces[((c.faces>=320)&(c.faces<356)).all(1)],return_inverse=True)
    ropes=ropes.reshape(-1,3).tolist()
    plane=BVHTree.FromPolygons(l.P.tolist(),l.faces.tolist(),all_triangles=True)
    def tree(p,f):return BVHTree.FromPolygons(p.tolist(),f,all_triangles=True)
    def contact(cross,lo=-12,hi=12):
        if not cross(lo) or cross(hi):
            candidates=[i for i in np.arange(-18,48,1) if cross(i) and not cross(i+1)]
            if not candidates:return 0.
            lo=min(candidates,key=abs);hi=lo+1
        for _ in range(11):
            mid=(lo+hi)/2
            if cross(mid):lo=mid
            else:hi=mid
        return hi+.075
    def slide(name,t,side):
        frame=anim(name,t)
        vertices,tri=hands[side]
        pm=moving(m,frame)[vertices]
        if side=='L':
            d=contact(lambda x:bool(plane.overlap(tree(pm+x*X,tri))))
            off=X*d
            if not d or abs(d)>6.5:
                off=X*np.clip(d,-6,6)
                lift=contact(lambda z:bool(plane.overlap(tree(pm+off+Z*z,tri))),-11,40)
                off=off+Z*lift
            if name=='stay' and t in range(13,30) or name=='stay' and t in range(161,178):
                live=tree(moving(c,frame)[ropeIds],ropes)
                if live.overlap(tree(pm+off,tri)):
                    lift=contact(lambda z:bool(live.overlap(tree(pm+off+Z*z,tri))),0,56)
                    off=off+Z*lift
        else:
            cord=tree(moving(c,frame)[ropeIds],ropes)
            direction=frame['hand'+side][1]@Y
            d=contact(lambda x:bool(cord.overlap(tree(pm+x*direction,tri))),-14,24)
            off=direction*d
        for n in ('hand','fingers'):
            corrections.setdefault((name,t),{})[n+side]=off
    for name,d in lengths.items():
        for t in range(d-1):
            if t==1:continue
            slide(name,t,'R')
            if name=='pull' and 9<=t<=58:
                # The live end meets the back of the curled fingers, varying
                # payout as the thumb rolls towards the viewer.
                frame=anim(name,t)
                ids,tri=hands['L']
                palm=tree(moving(m,frame)[ids],tri)
                p=moving(c,frame)[ropeIds]
                w=c.weight[ropeIds,names.index('gripL'),None]
                shift=frame['gripR'][1][:,0]
                # Positive x shortens the free span
                d=contact(lambda x:bool(palm.overlap(tree(p-x*shift*w,ropes))),-40,70)
                if not d:
                    # At the change of grip the closest contact can be radial.
                    choices=[]
                    for direction in (X,Y,Z,-X,-Y,-Z):
                        q=contact(lambda x:bool(palm.overlap(tree(p-x*direction*w,ropes))),-15,0)
                        if q<0:choices.append((-q,direction))
                    if choices:d,shift=min(choices,key=lambda q:q[0]);d=-d
                corrections[name,t]['gripL']=-shift*d
                del corrections[name,t]['handR'],corrections[name,t]['fingersR']
                slide(name,t,'R')
            else:slide(name,t,'L')
    for name in lengths: corrections[name,0]=corrections['talk',0]
solve_grips()
initial.update(anim('talk',0))
