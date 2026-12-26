"""Sub-centimetre contact offsets found on the triangulated hand in each pose."""
def solve_grips():
    m,c,l=allm[:3]
    hands={}
    for s in 'LR':
        hand=[i for i,n in enumerate(m.tris) if n in ['hand'+s,'fingers'+s]]
        ids,faces=np.unique(m.faces[hand],return_inverse=True)
        hands[s]=ids,faces.reshape(-1,3).tolist()
    def tree(p,f):return BVHTree.FromPolygons(p.tolist(),f,all_triangles=True)
    cord=c.faces[((c.faces>=c.start)&(c.faces<c.stop)).all(1)].tolist()
    def solve(name,t):
        frame=anim(name,t)
        live=tree(moving(c,frame),cord)
        pm=moving(m,frame)
        for s in 'RL':
            idx,tri=hands[s]
            hand=pm[idx]
            def cross(v):return live.overlap(tree(hand+v,tri))
            h=frame['hand'+s][1]@Y
            candidates=[]
            if s=='R':
                directions=[h,-h,-Y,Y,Z,-Z,-X,X]
            else:
                directions=[X,Z,Y,-Y,-X,-Z]
            if name=='pull' and 9<=t<=58:
                directions=[-Y,h,Y,-X,X,-h,Z,-Z] if s=='L' else [h,-h,-Y,Y,Z,-Z,-X,X]
            touching=cross(O)
            for j,vec in enumerate(directions):
                # If clear, move inward until contact, otherwise ease out.
                sign=1 if touching else -1
                for dist in (2.,5.,9.,14.,20.,28.,36.,48.,65.):
                    if candidates and dist>min(candidates,key=lambda q:q[0])[0]*2+6:break
                    if bool(cross(sign*vec*dist))==bool(touching):continue
                    lo=0.;hi=dist
                    for _ in range(11):
                        mid=.5*(lo+hi)
                        if bool(cross(sign*mid*vec))==bool(touching):lo=mid
                        else:hi=mid
                    off=vec*(sign*hi+.085)
                    near=corrections.get((name,t-1),{}).get('hand'+s,O)
                    score=norm(off)+norm(off-near)*.67
                    candidates.append((score,off))
                    break
                if j==0 and candidates and candidates[0][0]<10:break
            off=min(candidates,key=lambda q:q[0])[1] if candidates else O
            if name=='pull' and 9<=t<=58:print('grip',t,s,off.round(1))
            for n in ('hand','fingers'):
                corrections.setdefault((name,t),{})[n+s]=off
    for name,d in lengths.items():
        for t in range(d-1):
            if t==1:continue
            solve(name,t)
    for name in lengths:corrections[name,0]=corrections['talk',0]
solve_grips()
initial.update(anim('talk',0))
