# Visual review scenes only. All dimensions in metres, with the rig's +Y front.
body=orig.meshes[0]
def swatch(name,hexcol):
    return material(name,[255*(int(hexcol[j:j+2],16)/255)**2.2 for j in (0,2,4)])
wood=[swatch('top','b08a62'),swatch('ends','735444'),swatch('side','8f6850')]
china=[swatch('outside','20716c'),swatch('inside','49978d'),swatch('rim','bde1c8'),swatch('base','145350')]
def table(project):
    verts=np.array([(x,y,z) for z in [.0,.36] for x,y in [(-.45,.37),(.45,.37),(.45,.87),(-.45,.87)]])
    faces=[[3,2,1,0],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]]
    meshgeo('table',project(verts),faces,wood[0],mi=[1,0,1,2,1,2],extras=wood[1:])
def vessel():
    ring=[(0,-35),(.035,-35),(.035,-31),(.042,-28),(.059,-14),(.069,4),(.075,32),(.075,35),(.069,35),(.067,15),(.06,-2),(.05,-15),(.031,-25),(0,-25)]
    pts=[];faces=[];ci=[]
    count=48
    for j,(r,z) in enumerate(ring):
        for i in range(count):
            t=2*pi*i/count
            pts.append(v(r*cos(t),r*sin(t),z*.001))
            if j:
                a=j*count+i;b=j*count+(i+1)%count
                faces.append((a-count,b-count,b,a))
                ci.append([3,3,3,3,0,0,0,2,2,1,1,1,1,1][j])
    return np.array(pts),faces,ci
bpts,bfaces,bmi=vessel()
def cup(f,name,t):
    if name=='sit-table':return v(0,.55,.395),I
    if t>111:return bowl(111)
    R=f.rot('gripL')@rest['handL'][1]@rollhand('L',12,-4,23).T
    return f.pos('gripL')-R@OFFSET,R
def figure(name,t,project,withprops=True):
    f=pose(name,t) if current is None else current.pose(name,t)
    meshgeo('body',project(points(body,f)),body['F'],skinmat,body['U'])
    if withprops:
        table(project)
        B,R=cup(f,name,t)
        meshgeo('bowl',project(bpts@R.T+B),bfaces,china[0],mi=bmi,extras=china[1:])
def review(index):
    for name in ['wash','sit-table']:
        w,h=1920,1440
        for j,(az,el) in enumerate([(90,9),(0,20),(-135,23)]):
            for i,t in enumerate(np.linspace(0,150,12)):
                x,y=320*(i%6)+160,240*(2*j+i//6)+120
                project=view(az,el,w,h,x,y,[220,199,172][j],v(0,[.365,.19,.345][j],.47))
                figure(name,t,project)
        render('tmp/'+index+'-'+name,w,h)
    for detail in ['hands','seat']:
        w,h=2200,1600
        for j,(az,el) in enumerate([(12,42),(-84,10),(155,38)]):
            for i,t in enumerate(([0,23,34,75,81,92,98,104,108,114,118,123][j*4:j*4+4] if detail=='hands' else [0,1,2,3])):
                x,y=550*i+275,530*j+265
                if detail=='hands':
                    project=view([11,-42,-30,18,0,-65,20,134,4,84,-38,148][j*4+i], [53,13,25,40,33,16,19,49,23,37,52,39][j*4+i],w,h,x,y,430,v(-.035,.413,.468))
                    figure('wash',t,project)
                else:
                    project=view([0,40,-90,170,12,74,-35,143,-12,90,-45,-150][j*4+i],[9,11,13,8,47,35,34,36,5,6,21,21][j*4+i],w,h,x,y,377,v(0,.11,.434))
                    figure('sit-table' if j<2 else 'wash',0,project,False)
        render('tmp/'+index+'-'+detail,w,h)
current=None
if stage=='diag':
    exec(open('diagnose.py').read())
elif stage in ('bake','review','final'):
    exec(open('bake.py').read())
    exec(open('audit.py').read())
    if stage=='review':
        review('review')
    if stage=='final':
        exec(open('sheet.py').read())
        exec(open('finish.py').read())
else:
    raise ValueError('Use ref, bake, review, diag or final.')
