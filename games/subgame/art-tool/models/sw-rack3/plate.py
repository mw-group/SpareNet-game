"""An unlit, disposable scale stage. Only imported GLBs supply the two racks."""
from make import *
from timber import SEATS, LEVELS
import random

def mesh(name,pts,faces,mats,index=None,st=None):
    assert all(0<=v<len(pts) for f in faces for v in f)
    me=bpy.data.meshes.new(name)
    me.from_pydata(pts,[],faces)
    o=bpy.data.objects.new(name,me)
    bpy.context.scene.collection.objects.link(o)
    for m in mats: me.materials.append(m)
    if index:
        for p,k in zip(me.polygons,index):p.material_index=k
    if st:
        layer=me.uv_layers.new()
        for p,uv in zip(me.polygons,st):
            for k,(x,y) in zip(p.loop_indices,uv):
                layer.data[k].uv=(x/1024,1-y/1024)
    return o
def flat(c):
    return emit(bpy.data.materials.new('proof'),rgba=rgb(c))
def block(x,z,mats):
    pts=[(x+a,b,z+c) for c in (0,.8) for a,b in [(-.25,-.2),(.25,-.2),(.25,.2),(-.25,.2)]]
    mesh('gauge',pts,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7),(0,1,2,3)],mats,[0,1,0,1,2,3])
def figure(x,y):
    # Quiet contrapposto. Linked, horizontal cross sections from a 7.6 head mannequin.
    inks=[flat((26,25,24)),flat((30,28,26)),flat((23,22,21)),flat((35,33,31))]
    def section(rows,mat=0,N=14):
        pts=[];faces=[]
        for j,(z,xc,yc,w,d) in enumerate(rows):
            for i in range(N):
                a=i*2*math.pi/N
                dx=xc+w*math.sin(a);dy=yc+d*math.cos(a)
                pts.append((x+dx*.98-dy*.199,y+dy*.98+dx*.199,z))
                if j:
                    k=j*N+i
                    q=j*N+(i+1)%N
                    faces.append((k-N,k,q,q-N))
        faces.extend((list(range(N)),list(range(len(pts)-1,len(pts)-1-N,-1))))
        mesh('scale',pts,faces,[inks[mat]])
    section([(.806,0,0,.076,.067),(.846,.007,.003,.137,.107),(.923,.014,-.01,.173,.131),
             (.974,.016,-.014,.17,.137),(1.076,.021,-.011,.142,.108),(1.142,.021,-.008,.145,.105),
             (1.266,.012,0,.178,.119),(1.34,.003,.012,.196,.133),(1.40,0,.014,.216,.115),
             (1.452,-.005,.012,.205,.096),(1.49,-.009,.012,.131,.079),(1.532,-.01,.006,.068,.068),
             (1.601,-.006,.024,.062,.065)])
    section([(1.552,-.012,.068,.044,.054),(1.585,-.012,.054,.073,.091),(1.643,-.012,.038,.089,.108),
             (1.696,-.012,.028,.093,.11),(1.742,-.011,.02,.082,.096),(1.778,-.011,.014,.058,.073),
             (1.798,-.01,.013,.031,.035),(1.8,-.01,.013,.015,.014)],2,20)
    for s in [-1,1]:
        section([(1.626,s*.08-.012,.025,.011,.01),(1.674,s*.092-.012,.019,.012,.019),
                 (1.687,s*.089-.012,.016,.01,.01)],2)
        def side(rows,n=0): section([(z,(a-.024 if a>.22 else (a-.014 if a>.19 else a))*s,b,c,d) for z,a,b,c,d in rows],n)
        lag=-.074 if s==-1 else .074
        side([(0.066,.174,lag,.039,.043),(.137,.17,lag,.034,.044),(.223,.158,lag-.005,.043,.051),
              (.323,.153,lag-.021,.061,.069),(.395,.143,lag-.006,.061,.072),(.466,.138,lag+.012,.052,.061),
              (.521,.136,lag+.025,.059,.066),(.574,.133,lag+.022,.061,.073),(.689,.123,lag*.72,.083,.096),
              (.792,.106,lag*.4,.094,.106),(.875,.087,.0,.092,.116),(.953,.08,.0,.08,.105)],0 if s>0 else 2)
        side([(.001,.189,lag+.052,.056,.121),(.041,.189,lag+.054,.059,.124),(.067,.18,lag+.033,.05,.094),
              (.125,.17,lag,.039,.048)],2)
        side([(.842,.265,-lag+.025,.026,.029),(.89,.263,-lag+.009,.03,.032),(.984,.262,-lag,.041,.046),
              (1.043,.256,-lag-.02,.053,.055),(1.107,.241,-lag-.043,.045,.046),
              (1.173,.229,-lag*.81-.033,.053,.063),(1.262,.224,-lag*.55,.063,.071),
              (1.347,.217,-lag*.27,.072,.079),(1.396,.199,0,.073,.083),
              (1.435,.184,.008,.062,.063),(1.457,.18,.008,.03,.052)],1 if s<0 else 2)
        side([(.705,.258,-lag+.075,.011,.018),(.731,.266,-lag+.065,.024,.038),
              (.784,.271,-lag+.043,.033,.048),(.838,.269,-lag+.033,.03,.037),(.872,.263,-lag+.015,.028,.027)],2)
        side([(.743,.24,-lag+.065,.009,.013),(.782,.239,-lag+.082,.017,.019),
              (.832,.251,-lag+.066,.016,.022)],2)

def setting(image):
    rng=random.Random(68)
    texmat=bpy.data.materials.new('proof stone')
    texmat.use_nodes=True
    tex=texmat.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image=image
    emit(texmat,tex)
    # The same atlas has two complete stone trims and a pale sheet of lead.
    pts=[]; faces=[]; st=[]
    def quad(p,u,v,r,t):
        i=len(pts)
        pts.extend(p)
        faces.append([i,i+1,i+2,i+3])
        st.append([(u,v),(r,v),(r,t),(u,t)])
    # A deep cleft with two broad, dark recesses just behind the rack.
    edges=[(-10,-1.2),(-6.66,-1.22),(-6.43,-.67),(-5.84,-.53),(-5.2,-.61),
           (-4.99,.11),(-4.66,.26),(-4.43,.7),(-2.67,.88),(-2.43,.94),(.79,1.0),(.92,.82),
           (3.34,.85),(4.25,.54),(4.43,.11),(5.25,-.23),(5.44,-.58),(6.8,-.41),(10.5,.45)]
    for k,((xa,ya),(xb,yb)) in enumerate(zip(edges,edges[1:])):
        # Vertical, hewn breaks. Use different lengths of the rising dry brush.
        foreground=xa>4.24 or xb<-4.42
        u=rng.randrange(8,90)
        half=max(64,min(385-u,int((xb-xa)*134+22)))
        r=u+half
        if k%3:u,r=r,u
        z=5.98
        v=rng.choice([906,929,897,945]) if not foreground else rng.choice([969,1000,959,984])
        t=790
        p0=(xa,ya,-.15);p1=(xb,yb,-.15)
        p2=(xb+.34*math.sin(k+1),yb+.23,z)
        p3=(xa+.34*math.sin(k),ya+.23,z)
        quad([p0,p1,p2,p3],u,v,r,t)
        quad([p3,p2,(p2[0],p2[1],12),(p3[0],p3[1],12)],u,t,r,827)
    # Stone landing. A pale channel glimpsed past its edge is the source of the underlight.
    course=[-11,-8.4,-6.9,-5.28,-4.14,-3.06,-1.83,-.91,.44,2.05,2.97,4.22,6.64,8.35,12]
    steps=[[(u,1.6,0) for u in course]]
    for row in range(1,4):
        people=[]
        for u in course:
            x=u+rng.uniform(-.35,.35)
            y=[0,-.61,-1.91,-2.75][row]-.04*x+rng.uniform(-.14,.14)
            people.append((x,y,0 if row<3 else rng.uniform(-.036,0)))
        steps.append(people)
    for k,layer in enumerate(steps[1:]):
        for i,(a,b) in enumerate(zip(layer,layer[1:])):
            c,d=steps[k][i+1],steps[k][i]
            l=rng.randrange(10,210);r=l+rng.randrange(156,280)
            v=rng.randrange(132,218)
            if (i+k)%2:l,r=r,l
            quad([a,b,c,d],l,v,r,27)
            for ta,tb in ((a,b),(a,d)):
                x1,y1,z1=ta
                x2,y2,z2=tb
                dx,dy=(y2-y1)*.018,-(x2-x1)*.014
                quad([(x1,y1,z1+.002),(x2,y2,z2+.001),(x2+dx*.52,y2+dy*.52,z2+.001),(x1+dx,y1+dy,z1+.002)],612,46,819,50)
            if k==2:
                e,f=[(x,y,-.23) for x,y,z in (a,b)]
                quad([e,f,b,a],7 if i%2 else 376,984,377 if i%2 else 10,805)
                quad([(e[0],-10,-.22),(f[0],-10,-.22),f,e],10,710,492,531)
    mesh('quay',pts,faces,[texmat],st=st)
    # Fixed shadows used only to ground the scale demonstration.
    def contact(x,y,w,d,c):
        ring=[]
        for i in range(16):
            a=i*math.pi/8
            scale=rng.uniform(.79,1.12)
            ring.append((x+w*math.cos(a)*scale,y+d*math.sin(a)*scale,.004))
        mesh('contact',ring,[list(range(len(ring)))],[flat(c)])
    contact(-3.84,.14,.43,.58,(33,31,29))
    contact(3.84,.14,.43,.58,(33,31,29))
    contact(0,.32,.18,.14,(33,31,29))
    # Plane the measuring blocks exactly to the registered bearing surfaces.
    mats=[flat((155,153,149)),flat((113,112,110)),flat((126,124,122)),flat((180,177,171))]
    for x in SEATS:
        for z in LEVELS: block(x,z,mats)
    figure(2.59,-.98)
    contact(2.59,-.94,.42,.208,(33,31,29))

def label(sc,body,width,height,sz):
    f=bpy.data.curves.new('caption','FONT')
    f.body=body
    f.size=sz
    f.space_character=1.08
    f.align_x='LEFT'
    f.align_y='CENTER'
    o=bpy.data.objects.new('caption',f)
    sc.collection.objects.link(o)
    f.materials.append(flat((37,34,31)))
    o.rotation_euler[0]=math.pi*.5
    path=tmp/'text.png'
    view(sc,path,width,height,width,0,0,(width*.5-2,0,0),0,10)
    bpy.data.objects.remove(o,do_unlink=True)
    return readpng(path)
def sheet(near,far):
    W,H=1600,2340
    paper=(222,219,210)
    canvas=np.full((H,W,4),[*[v/255 for v in paper],1],np.float32)
    def panel(x,y,w,h,*args):
        path=tmp/'panel.png'
        view(sc,path,w,h,*args)
        canvas[y:y+h,x:x+w]=readpng(path)
    ob,img=load(near)
    sc=setup()
    setting(img)
    panel(0,0,W,1030,10.62,21,-2.85,(.08,0,2.27),13.05,12)
    ob,img=load(near)
    sc=setup()
    panel(42,1126,832,548,8.28,0,0,(0,0,2.45),0,12)
    panel(912,1126,120,548,1.194,90,0,(0,0,2.45),0,12)
    panel(1060,1126,508,548,7.58,55,28,(0,0,2.15),18,10)
    panel(32,1695,936,615,10.22,-28,-15,(0,0,2.62),14,12)
    ob,img=load(far)
    sc=setup()
    panel(1020,1754,538,316,8.9,0,0,(0,0,2.45),0,12)
    panel(1020,2070,538,258,11.92,149,7,(0,0,2.45),0,10)
    ob.hide_render=True
    sc.camera.data.clip_end=2000
    canvas[1055:1115,52:512]=label(sc,'sw-rack3',460,60,37)
    canvas[1690:1750,1040:1500]=label(sc,'sw-rack3-far',460,60,34)
    canvas[1113:1114,55:1545,:3]=.49
    canvas[1753:1754,1042:1545,:3]=.49
    savepng(out/'sheet.png',canvas)
