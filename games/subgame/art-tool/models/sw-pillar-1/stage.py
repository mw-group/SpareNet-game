"""Contact sheets and the two walk-up camera views. All kit instances use
geometry and UVs reconstructed from the delivered glTF, without vertex colours."""
import show as s
import bpy, numpy as np, random
from math import *
from mathutils import Vector,Matrix
from layout import uv
from functools import lru_cache

def place(name,at,rot=(0,0,0),mat=None):
    p,t,v=s.read(name)
    ob=s.obj(name,p,t,v,mat)
    ob.location=at;ob.rotation_euler=tuple(map(radians,rot))
    return ob
def aim(eye,target,lens):
    cam=s.camera
    cam.data.type='PERSP';cam.data.lens=lens
    cam.location=eye
    cam.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    cam.data.clip_start=.035
    cam.data.clip_end=240

def color(c):
    return tuple((((v/255+.055)/1.055)**2.4) for v in c)+(1,)
@lru_cache(None)
def wash(k=1,start=6,stop=27,ao=0,hero=False):
    # All surfaces emit their own pigment. Mist is a camera treatment.
    mat,node,link,ink,surf=s.emission('wash')
    def put(f,i,v):
        if type(v) in [int,float,tuple]:f.inputs[i].default_value=v
        else:link(v,f.inputs[i])
    def calc(op,a,b):
        v=node('Math');v.operation=op
        put(v,0,a);put(v,1,b)
        return v.outputs[0]
    def blend(mode,a,b,f=1.):
        v=node('MixRGB');v.blend_type=mode
        put(v,0,f);put(v,1,a);put(v,2,b)
        return v.outputs[0]
    def limit(a,l,r):
        v=node('MapRange')
        v.clamp=True
        put(v,0,a);put(v,1,l);put(v,2,r)
        return v.outputs[0]
    geo=node('NewGeometry')
    n=node('SeparateXYZ');put(n,0,geo.outputs['Normal'])
    z=n.outputs[2]
    lit=calc('ADD',calc('MULTIPLY',n.outputs[0],-.13),calc('MULTIPLY',z,.20))
    bright=calc('MULTIPLY',calc('ADD',1.,lit),k)
    if hero:
        rim=node('LayerWeight')
        ink=blend('MIX',color((21,19,18)),ink,.25)
        bright=calc('ADD',bright,calc('MULTIPLY',rim.outputs['Facing'],.52))
    if ao:
        o=node('AmbientOcclusion')
        o.samples=4
        put(o,1,ao)
        bright=calc('MULTIPLY',bright,calc('ADD',.18,calc('MULTIPLY',o.outputs['AO'],.82)))
    components=node('SeparateXYZ')
    put(components,0,geo.outputs['Position'])
    X,Y,Z=components.outputs[0],components.outputs[1],components.outputs[2]
    def norm(q,m,d):
        a=calc('DIVIDE',calc('SUBTRACT',q,m),d)
        return calc('MULTIPLY',a,a)
    def occlude(v,opacity):
        return calc('MULTIPLY',bright,calc('SUBTRACT',1.,calc('MULTIPLY',v,opacity)))
    if ao==.83:
        # Pools of light from the upper windows and broad ink shadows.
        cx=calc('ADD',X,calc('MULTIPLY',Y,-.43 if which==1 else .38))
        strip=calc('ABSOLUTE',calc('ADD',cx,.18 if which==1 else -1.6),0.)
        washout=limit(strip,.1,4.6)
        bright=occlude(washout,.86)
        patches=[(-1.07,-2.27,1.08,.40,.88),(1.45,-.34,1.91,.92,.67),(-3.4,1.6,.84,.5,.82),(1.26,1.6,.66,.34,.78)] if which==1 else [(2.18,-1.11,1.1,.4,.91),(-.16,-.3,.89,4.4,.84),(4.,2.7,6.,.57,.71)]
        for a,b,c,d,intensity in patches:
            shadow=limit(calc('ADD',norm(X,a,c),norm(Y,b,d)),1.,0.)
            bright=occlude(calc('MULTIPLY',shadow,shadow),intensity)
        bright=occlude(limit(Y,-2.5,-5.3),.88)
        if which==1:
            # The floor has a socket into which the stone plate is set.
            radius=calc('ADD',norm(X,1.45,1.),norm(Y,-.34,1.))
            socket=calc('LESS_THAN',radius,.94)
            mix=node('MixShader')
            out=next(n for n in mat.node_tree.nodes if n.type=='OUTPUT_MATERIAL')
            put(mix,0,socket);put(mix,1,surf.outputs[0]);put(mix,2,node('BsdfTransparent').outputs[0])
            link(mix.outputs[0],out.inputs[0])
    if ao==.55 and k==.91:
        for elev in ([5.89,10.51] if which==1 else [4.22,9.45]):
            v=limit(Z,elev-1.29,elev)
            w=limit(Z,elev+.22,elev+.14)
            bright=occlude(calc('MULTIPLY',calc('MULTIPLY',v,v),w),.91)
        bright=occlude(limit(Z,.95,.0),.6)
    distance=node('CameraData').outputs['View Distance']
    pigment=blend('MULTIPLY',ink,bright)
    fog=limit(distance,start,stop)
    pigment=blend('MIX',pigment,color((236,226,207)),calc('MULTIPLY',fog,fog))
    if not hero:
        # High light through unseen slits, broken by the courses of the shaft.
        far=limit(distance,6.,15. if which==1 else 14.)
        flame=limit(Z,1.5,8.7)
        haze=calc('ADD',.103,calc('MULTIPLY',flame,.29))
        pigment=blend('MIX',pigment,color((248,240,225)),calc('MULTIPLY',haze,calc('MULTIPLY',far,far)))
    link(pigment,surf.inputs[0])
    return mat
def panel(pts,key,mat,u=0,v=0,r=1,b=1):
    tx=[uv(key,a,1-y) for a,y in [(u,1-b),(r,1-b),(r,1-v),(u,1-v)]]
    return s.obj('set dressing',pts,[(0,1,2,3)],[(x,1-y) for x,y in tx],mat)
def block(x,y,z,w,d,h,k='shade',mt=None):
    v=[(x+dx*w*.5,y+dy*d*.5,z+t*h) for t in [0,1] for dx,dy in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    for j,f in enumerate([(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7),(3,2,1,0)]):
        pts=[v[i] for i in f]
        if max(w,d)<h and j<=3:pts=pts[1:]+pts[:1]
        panel(pts,'sun' if j==4 and k!='dressed' else k,mt or s.paint,0,0,min(1,max(w,d,h)/4.7),1)
def course(y,z,a=-6,b=6,step=.0):
    # gallery edge on the far wall
    for i in range(6):
        x=a+(i+.5)*(b-a)/6
        block(x,y,z,(b-a)/6,.74,.32,'dressed',wash(.64,6,28))
        block(x-(b-a)/12,y-.25,z+.319,.14,.14,.8,'post',wash(.67,6,30))
    block((a+b)/2,y-.25,z+1.07,b-a,.14,.103,'post',wash(.7,6,30))
    block((a+b)/2,y-.25,z+.74,b-a,.08,.064,'shade',wash(.74,6,30))
def floor(xmin,xmax,ymin,ymax):
    # Staggered ashlar laid on the flat, with the same palette as the wall.
    rng=random.Random(668)
    for j in range(ceil((ymax-ymin)/1.08)):
        y=ymin+1.08*j
        x=xmin
        while x<xmax-.001:
            w=min((1.2 if j%2 and x==xmin else rng.uniform(1.7,2.5)),xmax-x)
            h=min(1.08,ymax-y)
            v=rng.choice([.001,.125,.249,.375,.499,.623,.748,.872])
            tile=wash(rng.choice([.81,.97,.89,1.03]),5,19,.83)
            panel([(x,y,0),(x+w,y,0),(x+w,y+h,0),(x,y+h,0)],'dressed',tile,v,.001,v+.123,.998)
            x+=w

def wall(y,mid,off=0):
    for i in range(-1,2):
        for j in range(3):
            key='shaft-b' if (j==1 and i!=0) else 'shaft'
            place(key,(mid+4*i,y,6*j+off),mat=wash(.91,4,24 if which==1 else 23,.55))

def man(origin,yaw):
    # Unadorned 1.8 m scale figure in short coat, scarf, breeches and boots.
    R=Matrix.Rotation(radians(yaw),3,'Z')
    def body(rows,ink=.26,n=12):
        V=[];F=[];uvs=[]
        def vt(a,b):
            x,y=uv('shade',a*.41+.31,b)
            return x,1-y
        for i,(h,x,y,w,d) in enumerate(rows):
            for j in range(n):
                t=tau*j/n
                p=R@Vector((x+w*cos(t),y+d*sin(t),h))+Vector(origin)
                V.append(p[:])
                if i:
                    a=(i-1)*n+j;b=(i-1)*n+(j+1)%n
                    F.append([a,b,b+n,a+n])
                    uvs.extend([vt(r/(len(rows)-1),abs(1-l*2/n)) for r,l in [(i-1,j),(i-1,j+1),(i,j+1),(i,j)]])
        for ids in [list(range(n))[::-1],list(range(len(V)-n,len(V)))]:
            F.append(ids);uvs.extend([vt(.3,.4)]*n)
        return s.obj('scale',V,F,uvs,wash(ink*1.85,14,25,.35,True))
    for i in [-1,1]:
        o=i*.093
        body([(0,.196*i,o+.057,.067,.138),(.057,.196*i,o+.06,.069,.143),(.085,.196*i,o+.04,.061,.128),(.14,.164*i,o,.056,.073),(.19,.16*i,o,.069,.083),(.224,.16*i,o,.061,.070),(.32,.156*i,o,.074,.094),(.39,.15*i,o,.08,.094),(.40,.15*i,o,.085,.098),(.443,.15*i,o,.084,.092)],.44)
        body([(.395,.15*i,o,.066,.079),(.465,.145*i,o+.022,.087,.096),(.50,.142*i,o+.021,.073,.091),(.553,.136*i,o+.016,.091,.094),(.602,.134*i,o+.019,.107,.114),(.648,.131*i,o+.016,.101,.11),(.786,.105*i,o*.63,.111,.135),(.946,.093*i,0,.096,.13)],.28)
        body([(.738,.344*i,-.006-o,.025,.039),(.787,.342*i,-.008-o,.041,.06),(.863,.34*i,-.005-o,.043,.056),(.897,.325*i,-.003-o,.035,.048),(.99,.308*i,-.01-o,.055,.067),(1.073,.30*i,-.025-o,.060,.065),(1.126,.289*i,-.025-o,.056,.06),(1.20,.259*i,-.018-o,.07,.084)],.45)
        body([(1.085,.294*i,-.02-o,.069,.075),(1.152,.28*i,-.03-o,.075,.085),(1.19,.279*i,-.012-o,.071,.079),(1.25,.262*i,-.012-o*.94,.09,.087),(1.385,.22*i,-.004-o*.54,.095,.105),(1.44,.204*i,0,.088,.099),(1.475,.187*i,0,.051,.084)],.34)
    body([(.706,-.009,-.037,.265,.20),(.742,-.008,-.027,.25,.193),(.949,0,-.012,.207,.157),(1.012,0,0,.18,.133),(1.074,0,0,.171,.131),(1.115,0,.006,.193,.14),(1.237,0,.008,.211,.154),(1.36,0,.009,.24,.156),(1.434,0,.003,.26,.141),(1.487,0,0,.123,.10),(1.55,0,.01,.064,.064)],.32)
    body([(1.024,0,-.005,.19,.144),(1.045,0,-.005,.192,.147),(1.097,0,.003,.186,.143)],.72)
    body([(1.28,0,-.12,.061,.046),(1.381,0,-.068,.17,.129),(1.469,0,-.016,.21,.162),(1.54,0,.002,.148,.119),(1.57,0,.008,.096,.092)],.20)
    body([(1.536,0,.063,.062,.068),(1.585,0,.043,.079,.092),(1.636,0,.047,.091,.103),(1.681,0,.039,.096,.101),(1.752,0,.027,.081,.097),(1.79,0,.026,.059,.065)],.67)
    body([(1.537,0,-.027,.061,.057),(1.608,0,-.003,.096,.085),(1.674,0,.014,.113,.108),(1.72,0,.021,.109,.115),(1.77,0,.022,.086,.098),(1.80,0,.018,.045,.06)],.10)
    for i in range(13):
        t=i*tau/13
        h=1.55+.047*sin(i*14)+.063*max(0,sin(t))
        body([(h,.114*cos(t),.012+.107*sin(t),.001,.001),(1.68,.095*cos(t),.009+.094*sin(t),.028,.031),(1.736,.082*cos(t),.014+.089*sin(t),.023,.02)],.17,5)

def view(index,test=False):
    global which
    which=index
    wash.cache_clear()
    s.init(860 if test else 1600,860 if test else 1600,4 if test else 15)
    s.scene.world=bpy.data.worlds.new('paper')
    s.scene.world.color=color((239,231,215))[:3]
    s.scene.world.use_nodes=True
    s.scene.world.node_tree.nodes.get('Background').inputs[0].default_value=color((238,230,213))
    s.scene.render.film_transparent=False
    if index==1:
        aim((-.84,-6.85,1.72),(-.12,.15,2.20),33)
        floor(-9,9,-7.2,6.7)
        wall(6.7,0)
        for side in [-1,1]:
            for x in [4.7,.7,-3.3]:
                for k in range(3):
                    place('shaft' if k==0 else 'shaft-b',(5.97*side,x+.05,k*6),(0,0,-side*90),wash(.63,6,21))
        for offset in [0,4.62]:
            for x in [-3.65,0,3.65]:
                place('frame',(x,6.43,6.05+offset),mat=wash(.86,5,29)).scale=(.49,.74,.86)
                panel([(x+a,6.47,6.05+offset+h) for a,h in [(-1.13,0),(1.13,0),(1.13,3.28),(-1.13,3.28)]],'steel',wash(.39,5,26))
                place('cord',(x+1.29,6.13,6.9+offset),mat=wash(.9,5,29))
            for side in [-1,1]:
                block(5.69*side,.7,5.89+offset,.7,12,.32,'dressed',wash(.71,6,24))
                block(5.4*side,.7,6.91+offset,.12,12,.12,'shade',wash(.78,6,25))
                for i in range(8):
                    block(5.4*side,6.1-i*1.58,6.21+offset,.13,.13,.8,'post',wash(1.,6,24))
        course(6.2,5.89)
        course(6.2,10.51)
        place('frame',(-1.11,1.67,0),(0,4,0),wash(1.,8,21,.55))
        place('cord',(.65,1.67,1.085),mat=wash(.92,8,21))
        for i in range(3):place('needle' if i else 'needle-tip',(1.93,-.34,.4+8*i),mat=wash(.94,8,28))
        place('hollow',(1.45,-.34,0),mat=wash(.96,8,22,.25))
        man((-1.07,-2.27,0),-21)
    else:
        aim((-2.42,-7.46,2.18),(.82,.0,1.98),35)
        floor(-.51,8,-6.4,2.63)
        wall(2.63,3)
        for i in range(3):place('needle',(-2.39,-.16,-6+8*i),mat=wash(.89,9,26))
        for i in range(6):
            a=57.5-i*1.95
            place('prop',(.31-.104*i,-2.28+.78*i,.16*cos(radians(a))),(0,-a,180),wash(1.13,8,22,.5))
        for i in range(8):
            place('nought' if i<7 else 'nought-new',(1.45+i*.746,2.63,1.6+(i-7)*.071),mat=wash(.94,9,26))
        man((2.18,-1.11,0),-7)
        course(2.20,4.22,-3,12)
        for i in range(3):
            for x in (-5,11):
                place('shaft',(x,2.63,6*i),mat=wash(.75,5,24))
        for x in (1,5,9):
            place('frame',(x,2.38,4.44),mat=wash(.82,5,28)).scale=(.41,.74,.81)
            panel([(x+a,2.4,4.44+h) for a,h in [(-.94,0),(.94,0),(.94,3.11),(-.94,3.11)]],'steel',wash(.35,5,28))
        for x in (-5,-1,3,7,11):
            for i in range(2):
                place('shaft',(x,2.63,-6-6*i),mat=wash(.77,6,26))
        for k in range(3):
            for j in range(3):
                place('shaft-b' if j==2 else 'shaft',(-7,4*k-6,-8+j*6),(0,0,90),wash(1,-2,15))
        for i in range(6):
            block(-.59,-2.93+i, -.21,.24,.99,.25,'post',wash(1.,8,20,.58))
        block(3.63,-2.1,-.53,8.2,9.4,.49,'shade',wash(.86,4,20,.32))
    s.shoot('view'+str(index))
