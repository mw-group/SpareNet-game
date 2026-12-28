from forms import *

def splice(m,chart,where,body,left,right,start,end):
    # remove the socket patch and reuse its boundary as the final grip loop
    grid=m.rows[body]
    handle=m.rows[chart]
    ring=handle[where]
    h=len(grid[0])
    ix=lambda i,j:grid[i][j%h]
    cut={frozenset([ix(i,j),ix(i+1,j),ix(i+1,j+1),ix(i,j+1)]) for i in range(start,end) for j in range(left,right)}
    boundary=[ix(start,j) for j in range(left,right)]+[ix(i,right) for i in range(start,end)]+[ix(end,j) for j in range(right,left,-1)]+[ix(i,left) for i in range(end,start,-1)]
    assert len(boundary)==len(ring)
    diff=np.mean(m.coord(ring),0)-np.mean(m.coord(boundary),0)
    best=min((np.roll(boundary[::sg],a) for sg in (-1,1) for a in range(len(boundary))),key=lambda ids:dist(m.coord(ids)+diff-m.coord(ring)).sum())
    if chart=='topbar':best=np.roll(best[::-1],5)
    repl=dict(zip(ring,best))
    m.faces=[(p,[repl.get(i,i) for i in f],k,uv) for p,f,k,uv in m.faces if frozenset(f) not in cut]
    handle[where]=best.tolist()

def precision(m):
    # author to the original attachment-space envelope, limit corrections to the extremities
    v=np.array(m.v)
    bounds={
      'arc':[[-308.1435,-868.426,-525.710],[177.616,431.,249.760]],
      'coach':[[-308.157,-778.688,-525.198],[179.262,680.,123.336]],
      'pistol':[[-58.335,-778.64,-438.668],[177.899,412.,112.]]}[m.name]
    lo,hi=np.min(v,0),np.max(v,0)
    low,high=np.array(bounds)
    v+=np.maximum(0,1-(v-lo)/[32,64,50])**2*(low-lo)
    v+=np.maximum(0,1-(hi-v)/[40,36,25])**2*(high-hi)
    m.v=list(v)

def refine(m):
    coach=m.name=='coach';arc=m.name=='arc'
    # adjust the web and angle the extended index down to the bottom of the lock
    def adjust(chart,xyz,rows=slice(None)):
        for r in m.rows[chart][rows]:
            for i in r:m.v[i]+=xyz
    if arc:
        splice(m,'handle',-1,'drum',-1,1,9,13)
        for i in m.rows['trigger'][0]:
            m.v[i][2]=-6
        adjust('trigger',[0,5,-3],slice(1,2))
        for i in m.rows['handle'][-2]:m.v[i][2]=-18
        adjust('R0',[0,2,-4],slice(3,7))
        adjust('Rpalm',[0,0,-3],slice(4,5))
        # seat rail ferrules on the flat annulus
        for p,f,k,uv in m.faces:
            if k=='rail':
                for i in f:
                    x,y,z=m.v[i]
                    if y in (80,238):
                        r=math.hypot(x,z-65)
                        radius=np.clip(r,44 if y==80 else 41,56)
                        m.v[i]=np.array([x*radius/r,y,(z-65)*radius/r+65])
    elif coach:
        splice(m,'coachgrip',-1,'stock',-1,1,11,13)
        splice(m,'hammer-32',0,'stock',7,8,12,14)
        splice(m,'hammer32',0,'stock',4,5,12,14)
        for s in (-1,1):
            for i in m.rows['hammer'+str(s*32)][1]:
                m.v[i][0]+=s*4
                m.v[i][2]+=6
        for i in m.rows['sight'][0]:
            x,y,z=m.v[i]
            m.v[i][2]=86+abs(x)*.77
        adjust('trigger',[0,5,5],slice(1,3))
        adjust('trigger',[0,1,6],slice(3,None))
        adjust('guard',[0,7,1],slice(2,3))
        adjust('guard',[0,4,3],slice(1,2))
        adjust('R1',[0,-4,0],slice(3,6))
        for i in m.rows['Rpalm'][5]:
            x,y,z=m.v[i]
            if x<39 and z>-60:m.v[i][1]-=7
        for i in m.rows['coachgrip'][1]:
            m.v[i][1]+=4
    
    else:
        splice(m,'handle',-1,'lock',-2,2,1,3)
        splice(m,'topbar',0,'lock',7,9,1,3)
        splice(m,'topbar',-1,'lock',7,9,12,14)
        splice(m,'keel',0,'lock',-1,1,3,5)
        splice(m,'keel',-1,'lock',-1,1,10,12)
        adjust('topbar',[-0.,-11,1],slice(1,2))
        adjust('topbar',[0.,15,0],slice(-2,-1))
        for at,d in [(1,-1),(-2,1)]:
            for i in m.rows['topbar'][at]:
                x,y,z=m.v[i]
                m.v[i][1]+=d*(z-100)*1.5
                m.v[i][2]+=2.2
        adjust('keel',[0.,6,-1],slice(1,2))
        adjust('keel',[0.,-6,0],slice(-2,-1))
        adjust('topbar',[0,0,2.7],slice(2,4))
        adjust('eject',[0,0,-1.75],slice(1,3))
        for v in m.rows['keel'][-2]:
            if m.v[v][2]>7:m.v[v][2]-=2
        # form the rolled foot of the sight to the muzzle
        for i in m.rows['sight'][0]:
            x,y,z=m.v[i]
            m.v[i][2]=86.7-abs(x)*.27
        adjust('sight',[0,1,0],slice(1,None))
        adjust('bead',[0,1,0],slice(1,None))
    
    adjust('Rthumb',[1 if coach else 3,1,-2 if coach else 1],slice(2,None))
    for i in range(1,4):
        adjust('R'+str(i),[1,-1 if i<3 else 1,0],slice(3,6))
    if m.name!='pistol':
        for j in range(4):
            for h,row in enumerate(m.rows['L'+str(j)][1:]):
                for i in row:
                    x,y,z=m.v[i]
                    x-=[0,3,7,9,11,14,16][h]*(1 if coach else .75)
                    y+=([4,1,-1,-4][j])*h/7
                    z+=[-4,0,-4,-12][j]*h/6
                    m.v[i]=np.array([x,y,z])
        for h,r in enumerate(m.rows['Lthumb'][1:]):
            for i in r:
                x,y,z=m.v[i]
                m.v[i][0]+=(12 if coach else 3)*min(1,h/4)
                m.v[i][2]-=2*h/6
    # clear the curled fingertips and the back of the palm
    for i in m.rows['Rpalm'][5]:
        x,y,z=m.v[i]
        if x<26:
            m.v[i][0]+=4
    for i in m.rows['R0'][-2]+m.rows['R0'][-1]:
        m.v[i][1]+=4
    if not arc:
        # end the guard just at the receiver, cut the inner return from the spring
        for i in m.rows['guard'][-2]:
            m.v[i][2]-=4.2 if coach else 3.6
        for i in m.rows['guard'][-1]:
            m.v[i][2]=-15 if coach else 1
        if not coach:
            for row,h in [(-2,-10),(-1,1)]:
                for i in m.rows['guard'][row]:
                    m.v[i][1]-=11 if row==-1 else 0
                    m.v[i][2]=h
        if not coach:
            for i in m.rows['hammer'][0]:
                m.v[i][1]=-54.4
            for i in m.rows['hammer'][1]:
                m.v[i][1]=min(m.v[i][1],-56.5)
    precision(m)
