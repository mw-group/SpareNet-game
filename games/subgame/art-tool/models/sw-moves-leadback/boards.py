"""Camera positions and framing for the unlit action proofs."""
from bake import *
views={'haul':(28,7),'heave':(58,8),'topple':(67,7),'backfall':(43,11),'shove':(27,9),'hurt':(0,5),
       'open':(25,5),'killed':(46,4),'rise':(34,6),'die':(28,6),'notice':(-8,2)}
def plate(row,a,b,minimum=2.8):
    if a=='hero':
        # Perspective from above the player's trailing shoulder, clearing
        # the 1.80 m head at y=-2.50. Project onto a common proof plane.
        origin=v(.46,-4.65,2.94)
        target=v(0,-.15,1.075)
        d=unit(target-origin);side=unit(np.cross(d,Z));up=np.cross(side,d)
        r=np.stack([side,d,up])
        def project(p):
            q=(p-origin)@r.T
            return np.column_stack([q[:,0]/q[:,1]*5,q[:,1],q[:,2]/q[:,1]*5])
        row=[project(p) for p in row]
        a,b=0,0
    R=rx(b-90)@rz(-a)
    q=np.vstack(row)@R.T
    lo,hi=q.min(0),q.max(0)
    mid=(hi+lo)*.5
    span=max(minimum,*(hi[:2]-lo[:2])*1.075)
    mid[1]=lo[1]+span*.472
    return [(p,a,b,span,R.T@mid) for p in row]
def frames(r,n):return [skin(r.eval(n,t)) for t in np.linspace(0,D[n],12)]
def warnings(r,render):
    rows=[]
    for a,b in [(0,2),('hero',0),(85,3)]:
        cells=[]
        for n,(t0,t1) in warn.items():
            p=skin(r.eval(n,(t0+t1)*.5))
            cells+=plate([p],a,b,3.28)
        rows.append(cells)
    render('warning',rows,410)
def films(r,render,clips,sz=320):
    for n in clips:
        poses=frames(r,n)
        rows=[plate(poses,*view) for view in [(0,3),(90,2),('hero',0),views[n]]]
        render('film-'+n,rows,sz)
    s=skin(r.eval('notice',0))
    render('turn',[[plate([s],a,b,2.69)[0] for a,b in [(0,4),(90,4),(180,4),(39,12),('hero',0)]]],680,'16')
