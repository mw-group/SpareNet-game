"""Hanging keepsakes. Iron sections are triangular, with the bright bevel up."""
from rig import *

def relics(m):
    L=m.light
    def rod(path,r,weight,normal=Y,loop=False):
        m.tag='iron'
        rows=[]
        for i,p in enumerate(path):
            a=unit(p-path[i-1]) if loop or i>0 else unit(path[1]-p)
            b=unit(path[(i+1)%len(path)]-p) if loop or i<len(path)-1 else a
            side=unit(np.cross(unit(a+b),normal))/max(.48,np.dot(a,unit(a+b)))
            front=unit(np.cross(side,unit(a+b)))
            row=[m.point(p+r*(side*sin(2*pi*j/3)-front*cos(2*pi*j/3)),weight) for j in range(3)]
            if i:m.strip(rows[-1],row,[0])
            rows.append(row)
        if loop:
            m.separate(rows[0]);m.strip(rows[-1],rows[0],[0])
        else:
            m.cap(rows[0]);m.cap(rows[-1])
    bib={'apron':1}
    def chest(x,z,off=0):
        return v(x,(-.586-(3.22-z)*.27 if L else -.708-(3.22-z)*1.036)+off,z)
    rod([chest(0,3.220,.005),chest(0,3.079)],.028,bib,X)
    rod([chest(-.248,3.014),chest(0,3.056),chest(.248,3.014)],.022,bib)
    for s in (-1,1):
        x=.241*s
        rod([chest(x-.121,2.78),chest(x,2.981),chest(x+.121,2.78)],.012,bib)
        m.tag='pan'
        prev=[]
        for z,r in [(2.771,.154),(2.717,.087)]:
            row=[m.point(chest(x+r*cos(j*pi/4),z,.61*r*sin(j*pi/4)),bib) for j in range(8)]
            if prev:m.strip(prev,row,[0,4])
            else:m.cap(row)
            prev=row
        m.cap(row)
    def flank(u,vv,h):
        if L:return v(.529+u,-.446+.32*u+vv-.136*h,2.431-h)
        return v(1.112+.82*u+.394*h+.143*sin(2*h),-.892+.61*u-.914*h-.099*sin(2.5*h)+vv,2.422-h)
    def link(h):
        if L:return {'spine':.72,'hips':.28}
        t=ramp(-.18,0,h)
        return {'belly1':.19*t,'belly2':.095*t,'hips':.21,'spine':.79-.285*t}
    rod([flank(.166*sin(i*pi/6),0,.176*(1-cos(i*pi/6))) for i in range(12)],.028,link(.2),unit(v(-.47,1,-.54)) if not L else Y,True)
    # Leather keeper for the ring
    def extrude(poly,offset,thick,label):
        m.tag=label
        rows=[[m.point(flank(u,offset+q,h),link(h)) for u,h in poly] for q in [0,thick]]
        m.strip(*rows,[0,len(poly)//2]);m.cap(rows[0]);m.cap(rows[1])
    # Attach the top two edges of the keeper tab to the underlying leather.
    # Use interpolated skin weights so the buckle follows the flank as it folds.
    tris=np.array([[f[0],f[j],f[j+1]] for f,t in zip(m.faces,m.labels)
                   if t=='gut' for j in range(1,len(f)-1)])
    vertices=np.asarray(m.pos)[tris]
    def attach(x,z):
        T=vertices[:,:,[0,2]]
        mat=np.transpose(T[:,:2]-T[:,2:3],(0,2,1))
        ab=np.einsum('ijk,ik->ij',np.linalg.pinv(mat),[x,z]-T[:,2])
        w=np.c_[ab,1-ab.sum(1)]
        y=(w*vertices[:,:,1]).sum(1)
        i=np.argmin(np.where(w.min(1)>-1e-5,y,1.e4))
        assert w[i].min()>=-1.e-5
        weights={}
        for j,r in zip(tris[i],w[i]):
            for k,a in m.skin[j].items():weights[k]=weights.get(k,0)+r*a
        return v(x,y[i]-.054,z),weights
    m.tag='loop'
    left,right=(.339,.422) if L else (.813,.914)
    ends=[attach(left,2.631),attach(right,2.641)]
    rows=[]
    for q in [-.033,.0]:
        row=[m.point(p+Y*q,wt) for p,wt in ends]
        row+=[m.point(flank(u,(-.026 if L else -.048)+q,h),link(0)) for u,h in [(.048,-.032),(-.031,-.027)]]
        rows.append(row)
    shoulder=[rows[0][0],rows[1][0],rows[1][1],rows[0][1]]
    fasten=[rows[0][3],rows[1][3],rows[1][2],rows[0][2]]
    mid=[m.point(flank(u,(-.093 if L else -.125)+q,-.096),link(0))
         for u,q in [(-.076,-.032),(-.076,0),(.001,0),(.001,-.032)]]
    m.cap(shoulder);m.strip(shoulder,mid,[0,2]);m.strip(mid,fasten,[0,2]);m.cap(fasten)
    for i,(x,d,h) in enumerate([(-.081,-.127,1.041),(.018,-.101,.854)]):
        def key(a,b):return (x+a+(-.053 if i==0 else .03)*(b-.31),b)
        extrude([key(a,b) for a,b in [(-.038,.314),(.036,.314),(.021,.47),(.021,h-.127),(.088,h-.114),(.092,h-.031),(.014,h-.037),(.012,h),(-.026,h)]],d,.041,'key')
    extrude([(.062,.329),(.191,.357),(.278,.733),(.209,.712),(.148,.794)],-.132,.019,'paper')
    extrude([(.122,.34),(.221,.361),(.309,.628),(.246,.635)],-.171,.02,'paper')
