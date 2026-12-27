"""Flat atlas, type, and turnarounds rendered together in Workbench."""
W,H=1600,1512
paper=swatch('paper','f4f4ee')
edge=swatch('hairline','cad1c9')
field=swatch('field','e9efea')
shadow=swatch('footprint','dae0d9')
accent=swatch('jade','126763')
ink=swatch('ink','1a3437')
grey=swatch('slate','506760')
wood=[swatch('top','c3a889'),swatch('ends','997d68'),swatch('side','ac9075')]
def artwork(P,c,z=-4):
    coords=np.array([((x-W/2)/500,(H/2-y)/500,z) for x,y in P])
    meshgeo('print',coords,[tuple(range(len(P)))],c)
def rect(x,y,w,h,c,z=-4.5):
    artwork([(x,y+h),(x+w,y+h),(x+w,y),(x,y)],c,z)
def label(x,y,size,text,c=ink,pos='LEFT',spacing=1):
    d=bpy.data.curves.new('caption','FONT')
    d.body=text
    d.size=size/500
    d.align_x=pos
    d.align_y='CENTER'
    d.space_character=spacing
    d.materials.append(c)
    obj=bpy.data.objects.new(text,d)
    sc.collection.objects.link(obj)
    obj.location=((x-W/2)/500,(H/2-y)/500,4)
def print_pose(n,t,az,el,cx,cy,s):
    # Align the projected bounds. Keep all views of a strip locked.
    project=view(az,el,W,H,cx,cy,s,v(0,.365,.437))
    if abs(az)!=90:
        v0=current.pose(n,t)
        p=points(body,v0)
        corners=np.array([(x,y,z) for x in (-.45,.45) for y in (.37,.87) for z in (0,.36)])
        bounds=project(np.r_[p,corners])[:,:2]*500
        dx,dy=v(cx-W/2,H/2-cy)-.5*(bounds.min(0)+bounds.max(0))
        project=view(az,el,W,H,cx+dx,cy-dy,s,v(0,.365,.437))
    a=np.linspace(0,2*pi,64,endpoint=False)
    base=project(np.array([(.44*cos(q),.13+.288*sin(q),0) for q in a]))
    base[:,2]=-3
    meshgeo('seat',base,[tuple(range(64))],shadow)
    figure(n,t,project)
def sheet():
    rect(0,0,W,H,paper,-6)
    rect(0,0,W,379,field,-5)
    rect(42,38,38,4,accent)
    label(94,40,18,'SW     /     CHARACTER MOTION',accent,spacing=1.15)
    label(39,94,62,'Bowl wash')
    label(43,145,23,'Two seated actions     /     30 fps',grey)
    for az,x,caption in [(0,104,'FRONT'),(90,202,'SIDE'),(180,301,'BACK'),(43,412,'3/4')]:
        project=view(az,0,W,H,x,251,80,v(0,0,.898))
        meshgeo('rest',project(body['P']),body['F'],skinmat,body['U'])
        label(x,345,15,caption,grey,'CENTER',1.14)
    rect(489,35,1,311,edge)
    for j,(az,el,t,caption) in enumerate([(40,25,22,'Wipe'),(-42,18,95,'Turn'),(-135,25,115,'Withdrawal')]):
        x=671+352*j
        print_pose('wash',t,az,el,x,170,244)
        label(x,345,20,caption+'    /    '+format(t/30,'.2f')+' s',accent,'CENTER')
    for k,n in enumerate(['sit-table','wash']):
        y=379+558*k
        rect(43,y+24,42,35,accent)
        label(64,y+41,22,'0'+str(k+1),paper,'CENTER')
        label(103,y+40,40,n)
        label(1557,y+42,22,('LOOP' if not k else 'ONCE')+'     /     5.00 s',accent,'RIGHT',1.05)
        rect(43,y+79,1514,1.25,edge)
        for i,t in enumerate(np.linspace(0,150,12)):
            col=i%6;row=i//6
            x=170+252*col
            top=y+86+233*row
            print_pose(n,t,90,10,x,top+100,193)
            label(x,top+214,17,format(t/30,'.2f')+' s',grey,'CENTER')
        rect(43,y+553,1514,1,edge)
    render('out/sheet',W,H,'32')
sheet()
