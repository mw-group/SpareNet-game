"""Unlit gallery setting, used only for the scale view on the plate."""
import bpy,math
from mathutils import Vector
from math import sin,cos,pi
from forms import Surface

def wash(p,name,strength=1,haze=0,ao=0):
    mat=p.emission(name)
    nt=mat.node_tree; nd=nt.nodes; link=nt.links.new
    col=next(n.outputs[0] for n in nd if n.type=='TEX_IMAGE')
    end=next(n for n in nd if n.type=='EMISSION')
    end.inputs[1].default_value=strength
    if ao:
        contact=nd.new('ShaderNodeAmbientOcclusion')
        contact.samples=6
        contact.inputs['Distance'].default_value=ao
        mix=nd.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.78
        link(col,mix.inputs[1]);link(contact.outputs[1],mix.inputs[2]); col=mix.outputs[0]
    if haze:
        view=nd.new('ShaderNodeCameraData')
        fac=nd.new('ShaderNodeMapRange')
        fac.inputs[1].default_value=5
        fac.inputs[2].default_value=37
        fac.inputs[3].default_value=.002
        fac.inputs[4].default_value=haze
        link(view.outputs[1],fac.inputs[0])
        mix=nd.new('ShaderNodeMixRGB')
        link(fac.outputs[0],mix.inputs[0]);link(col,mix.inputs[1])
        mix.inputs[2].default_value=tuple(q/strength for q in p.rgb((226,217,198)))
        col=mix.outputs[0]
    if name=='flags':
        # Soft contact washes belong to the display floor alone.
        pos=nd.new('ShaderNodeNewGeometry').outputs['Position']
        for at,radii,amount in [((-.04,-3.52,0),(.82,.61,1),.37),
                  ((-.252,-3.437,0),(.253,.328,1),.67),((.134,-3.49,0),(.274,.35,1),.68),
                  ((4.58,-2.52,0),(1.83,1.26,1),.50),((0,.21,0),(8.4,1.08,1),.58)]:
            rel=nd.new('ShaderNodeVectorMath');rel.operation='SUBTRACT';rel.inputs[1].default_value=at
            vec=nd.new('ShaderNodeVectorMath');vec.operation='DIVIDE';vec.inputs[1].default_value=radii
            mag=nd.new('ShaderNodeVectorMath');mag.operation='LENGTH'
            link(pos,rel.inputs[0]); link(rel.outputs[0],vec.inputs[0]);link(vec.outputs[0],mag.inputs[0])
            ramp=nd.new('ShaderNodeMapRange');ramp.interpolation_type='SMOOTHSTEP'
            ramp.inputs[3].default_value=amount;ramp.inputs[4].default_value=0
            link(mag.outputs[1],ramp.inputs[0])
            mix=nd.new('ShaderNodeMixRGB');mix.inputs[2].default_value=p.rgb((31,27,22))
            link(ramp.outputs[0],mix.inputs[0]);link(col,mix.inputs[1]);col=mix.outputs[0]
    link(col,end.inputs[0])
    return mat

class Stage(Surface):
    def __init__(self,p,n,*mats):
        super().__init__()
        self.p=p; self.n=n; self.mats=mats; self.mi=[];self.mat=0
    def face(self,vs,uv):
        super().face(vs,uv)
        self.mi.append(self.mat)
    def finish(self):
        me=bpy.data.meshes.new(self.n)
        me.from_pydata(self.points,[],self.polys)
        me.update()
        for mat in self.mats: me.materials.append(mat)
        lay=me.uv_layers.new()
        for f,uv,m in zip(me.polygons,self.uv,self.mi):
            f.material_index=m
            for li,(u,v) in zip(f.loop_indices,uv):
                lay.data[li].uv=(u/1024,1-v/1024)
        return self.p.obj(self.n,me)
    def panel(self,coords,stamp):
        self.rect([self.v(*v) for v in coords],*stamp)
    def block(self,x,y,z,w,d,h,front,top=None,side=None,under=None):
        # Scenic carpentry, deliberately absent from the exported files
        l,r=x-w/2,x+w/2; a,b=y-d/2,y+d/2; u=z+h
        s=side or front
        self.panel([(l,a,z),(r,a,z),(r,a,u),(l,a,u)],front)
        self.panel([(r,b,z),(l,b,z),(l,b,u),(r,b,u)],front)
        self.panel([(l,b,z),(l,a,z),(l,a,u),(l,b,u)],s)
        self.panel([(r,a,z),(r,b,z),(r,b,u),(r,a,u)],s)
        self.panel([(l,a,u),(r,a,u),(r,b,u),(l,b,u)],top or front)
        self.panel([(r,a,z),(l,a,z),(l,b,z),(r,b,z)],under or s)
    def upright(self,x,y,z,w,d,h,kind=0):
        uv=[(378,70,750,121),(829,197,525,243),(428,72,795,119)][kind]
        x0,x1=x-w*.5,x+w*.5;y0,y1=y-d*.5,y+d*.5
        a,b,c,d=uv
        for l,r in [((x0,y0),(x1,y0)),((x1,y0),(x1,y1)),((x1,y1),(x0,y1)),((x0,y1),(x0,y0))]:
            self.face([self.v(*l,z),self.v(*r,z),self.v(*r,z+h),self.v(*l,z+h)],[(a,d),(a,b),(c,b),(c,d)])
        self.panel([(x0,y0,z+h),(x1,y0,z+h),(x1,y1,z+h),(x0,y1,z+h)],(524,136,577,176))

# Sampling windows of the same atlas. None of this scenery is part of the GLBs.
marble=(5,607,118,742)
bleached=(462,748,572,882)
ink=(514,199,812,244)
coal=(31,922,513,948)
silver=(477,133,742,183)
soles=(356,311,646,511)

def architecture(p):
    back=wash(p,'shaft',.89,.72,.88)
    iron=wash(p,'loft',.68,.63,.52)
    s=Stage(p,'Far wall',back,iron)
    for side in range(2):
        for i in range(-4,4):
            for j in range(-2,4):
                a,b=6.4*i,6.4*(i+1);z=-4.8+j*8
                if side==0: coords=[(a,18,z),(b,18,z),(b,18,z+8),(a,18,z+8)]
                else: coords=[(-19,-b,z),(-19,-a,z),(-19,-a,z+8),(-19,-b,z+8)]
                s.panel(coords, (3,3,261,386) if (i+j)%2 else (261,3,3,386))
    for deck in (-6,4.33,11.2):
        s.mat=0
        for i in range(-13,12):
            x=2.3*i
            s.block(x,16.52,deck-.55,2.298,2.95,.55,(4,606,116,645),marble,marble,coal)
            s.block(x,15.3,deck-.12,2.299,.66,.12,(344,609,459,629),bleached)
        for i in range(-3,3):
            x=9*i+1
            s.mat=1
            s.block(x,17.96,deck,2.9,.066,4.1,(14,919,162,952))
            s.mat=0
            for direction in [-1,1]:
                s.block(x+direction*1.65,17.72,deck,.45,.54,4.1,(5,16,35,229),bleached,(98,14,127,225))
            s.block(x,17.62,deck+4.1,4.08,.78,.48,(380,611,648,650),bleached,marble,ink)
        for i in range(-14,12):
            x=i*2.07
            s.mat=1
            s.upright(x,15.12,deck,.19,.21,1.03,2)
            s.block(x+1.035,15.12,deck+.72,1.9,.135,.145,(364,71,832,122),silver)
            s.mat=0
            s.block(x,15.12,deck,.30,.30,.25,marble,bleached)
        for i in range(-2,15):
            s.mat=0
            y=18-i*2.04
            s.block(-17.6,y,deck-.54,2.8,2.04,.54,marble,bleached,marble,ink)
            s.mat=1
            s.upright(-16.35,y,deck,.18,.18,1,0)
            s.block(-16.35,y-1.015,deck+.72,.16,1.87,.15,ink,silver,(374,71,805,119))
    s.finish()

    s=Stage(p,'Gallery',wash(p,'flags',.745,.31,1.22),wash(p,'fascia',.91,.55,.34))
    for j in range(9):
        y=.59-j*1.27
        for i in range(-9,8):
            x=2.11*(i+(j%2)*.5)
            u=(i*3+j*5)%7*114+6
            ends=(u,606,u+114,741)
            s.panel([(x,y-1.27,0),(x+2.11,y-1.27,0),(x+2.11,y,0),(x,y,0)],ends)
    s.mat=1
    for i in range(-12,11):
        x=1.5*i+.75
        s.block(x,.20,0,1.499,.72,.074,(465,612,574,623),(348,619,460,691))
    for direction in (-1,1):
        for i in range(7):
            x=direction*(4.62+i*1.48)
            s.upright(x,.13,.074,.151,.166,.94,2)
            s.block(x+.74*direction,.13,.738,1.34,.14,.129,(411,67,780,119),silver)
            s.block(x,.13,.077,.222,.241,.21,marble,bleached)
    s.finish()

def desk(p,x,y,turn):
    s=Stage(p,'Reckoning desk',wash(p,'walnut',.94,.06,.45),wash(p,'paper',1.,.04,.32))
    for i in [-1,1]:
        for j in [-1,1]:
            s.upright(i*.825,j*.435,0,.155,.158,.713,0 if i+j==0 else 1)
            s.block(i*.825,j*.435,.065,.171,.17,.059,(475,571,532,594),silver)
    s.block(0,0,.646,1.81,.982,.086,(393,195,844,239),ink,ink)
    s.block(0,0,.732,1.982,1.138,.115,(357,67,882,120),soles,(556,72,866,120),coal)
    s.block(0,0,.847,1.988,1.151,.023,(388,129,870,141),soles,(410,128,671,142))
    # a low pair of calibration weights and the open record book
    s.mat=1
    s.block(.457,-.092,.87,.696,.483,.039,(359,529,642,557),(895,936,1020,1019),(361,528,564,558))
    for x0,y0,r in [(-.621,.226,.158),(-.194,.226,.134),(-.63,-.186,.117)]:
        ring=[]
        for R,z in [(r,.87),(r,.932),(.82*r,.95)]:
            ring.append([s.v(x0+R*cos(a*pi/6),y0+R*sin(a*pi/6),z) for a in range(12)])
        for k,(a,b) in enumerate(zip(ring,ring[1:])):
            for i in range(12):
                j=(i+1)%12
                s.rect([a[i],a[j],b[j],b[i]],454+i*12,530,466+i*12,556 if k==0 else 536)
        s.face(ring[-1],[(977+35*cos(a*pi/6),437-35*sin(a*pi/6)) for a in range(12)])
    ob=s.finish();ob.location=(x,y,0);ob.rotation_euler.z=turn

def hall(p):
    p.cam.data.type='PERSP';p.cam.data.lens=30;p.cam.data.shift_y=-.069
    eye=Vector((4.48,-9.86,2.18))
    aim=Vector((1.18,-.68,2.18))
    p.cam.location=eye
    p.cam.rotation_euler=(aim-eye).to_track_quat('-Z','Y').to_euler()
    architecture(p)
    # The fixed pointer descends in the gap beyond the gallery.
    needle=Stage(p,'The pointer',wash(p,'black steel',.86,.32))
    bottom=[];top=[]
    for j in range(10):
        a=(j+.45)*pi/5
        bottom.append(needle.v(-13.45+.57*cos(a),5.3+.57*sin(a),-4))
        top.append(needle.v(-13.45+.80*cos(a),5.3+.80*sin(a),12))
    for j in range(10):
        k=(j+1)%10
        v=899+(j*26)%85
        needle.face([bottom[j],bottom[k],top[k],top[j]],[(6,v),(6,v+26),(810,v+26),(810,v)])
    needle.finish()
    for i in range(3):
        ob=p.obj('Broken jacks',p.assets[0],((i-1)*3,.12,.074))
        ob.rotation_euler.z=pi if i==1 else 0
    desk(p,4.56,-2.52,-.11)
    ob=p.obj('Plumb light',p.assets[2],(4.89,-2.54,1.80))
    ob.rotation_euler.z=-.973
    player(p,(-.04,-3.52,0),.282)


def player(p,loc,rot):
    # A back view at human scale. Each ring carries its own balance and axis
    # so the near heel bears the weight, with the far foot just ahead.
    s=Stage(p,'Keeper, 1.80 m',
            wash(p,'black weave',.225,0,.185),
            wash(p,'wool',.352,0,.215),
            wash(p,'oiled leather',.195,0,.12),
            wash(p,'binding',.60,0,.075))
    def cloth(rings,mat=0,n=15,grain=1,lean=0):
        s.mat=mat
        rows=[]
        for k,(z,x,y,w,d) in enumerate(rings):
            row=[]
            for i in range(n):
                a=2*pi*i/n
                f=1+grain*(.034*sin(5*a+k*1.53)+.027*cos(7*a+.32*k))
                row.append(s.v(x+cos(a)*w*f,y+d*sin(a)*f,z+lean*cos(a)+grain*.006*sin(3*a+.31*k)))
            rows.append(row)
        for k,(a,b) in enumerate(zip(rows,rows[1:])):
            for i in range(n):
                j=(i+1)%n
                u=35+316*i/n
                s.face([a[i],a[j],b[j],b[i]],[(u+k*6,920+18*cos(2*pi*f/n)) for u,f in ((u,i),(u+1,j),(u+14,j),(u+13,i))])
        for f in [rows[0][::-1],rows[-1]]:
            s.face(f,[(231+18*cos(2*pi*i/n),925+16*sin(2*pi*i/n)) for i in range(n)])
    for b in (-1,1):
        foot_y=.126 if b==-1 else -.037
        foot_x=.203*b if b==-1 else .17*b
        cloth([(.008,foot_x+.016*b,foot_y+.062,.077,.148),
               (.039,foot_x+.016*b,foot_y+.061,.079,.147),
               (.077,foot_x+.018*b,foot_y+.059,.073,.135),
               (.118,foot_x,foot_y,.064,.075),
               (.166,foot_x,foot_y,.066,.078),
               (.25,foot_x*.97,foot_y,.083,.092),
               (.346,foot_x*.94,foot_y+.006,.082,.092),
               (.403,foot_x*.91,foot_y+.014,.074,.08)],2)
        cloth([(.334,foot_x*.94,foot_y+.005,.085,.094),
               (.355,foot_x*.94,foot_y+.007,.092,.097),
               (.399,foot_x*.91,foot_y+.015,.088,.097)],1,13,1,b*.018)
        cloth([(.381,foot_x*.91,foot_y+.014,.067,.079),
               (.445,foot_x*.87,foot_y+.042,.097,.086),
               (.478,foot_x*.88,foot_y+.045,.079,.082),
               (.532,foot_x*.85,foot_y+.052,.095,.095),
               (.57,foot_x*.84,foot_y+.041,.101,.099),
               (.604,foot_x*.82,foot_y+.022,.084,.089),
               (.71,.134*b,.03,.115,.124),
               (.839,.096*b,.008,.116,.129),
               (.971,.087*b,0,.097,.119)],0,14,1.4,.018*b)
    cloth([(.710,.003,-.011,.267,.174),
           (.738,.004,-.012,.265,.171),
           (.856,.004,-.01,.218,.135),
           (1.033,.009,0,.17,.117),
           (1.091,.011,-.01,.172,.122),
           (1.18,.012,-.015,.194,.138),
           (1.323,.011,.01,.211,.148),
           (1.413,.01,.023,.233,.146),
           (1.505,.007,.023,.19,.117),
           (1.552,.01,.026,.096,.087)],1,24,1.12,-.013)
    cloth([(1.01,.009,.001,.184,.128),(1.049,.01,.002,.185,.136),
           (1.084,.01,0,.182,.128)],2,19,.39,.018)
    cloth([(1.06,.008,0,.187,.131),(1.078,.008,0,.185,.132)],3,19,.26,.018)
    for side in [-1,1]:
        x0=.007
        elbow=.279*side+x0
        x=.302*side+x0; y=.077*side-.005
        cloth([(.939,x,y,.047,.055),(1.036,x+.003*side,y-.021,.061,.066),
               (1.114,elbow+.02*side,-.016,.077,.074),
               (1.159,elbow+.012*side,-.021,.056,.064),
               (1.225,elbow,-.014,.084,.081),
               (1.365,.238*side+x0,.014,.086,.094),
               (1.439,.21*side+x0,.023,.084,.084),
               (1.478,.198*side+x0,.022,.058,.069)],0,13,1.23,.013*side)
        cloth([(.928,x,y,.057,.058),(.973,x,y-.007,.059,.064),
               (1.095,elbow+.021*side,-.019,.073,.08)],2,12,.77,.009*side)
        cloth([(1.066,elbow+.023*side,-.012,.076,.079),
               (1.095,elbow+.021*side,-.019,.077,.079)],1,12,.5,.013*side)
        cloth([(.789,x,y+.014,.029,.039),(.83,x,y+.016,.039,.055),
               (.874,x+.005*side,y,.046,.059),(.928,x,y,.039,.041),
               (.972,x,y,.042,.044)],2,11,.55)
        cloth([(.815,x-.024*side,y+.06,.014,.018),
               (.859,x-.031*side,y+.048,.021,.025),(.89,x,y+.037,.015,.018)],2,9,.35)
    # The cowl falls in one long asymmetric fold over the left shoulder.
    cloth([(1.252,-.052,-.134,.036,.035),
           (1.343,-.039,-.115,.139,.078),
           (1.432,.006,-.023,.261,.188),
           (1.484,.013,.008,.268,.183),
           (1.538,.008,.009,.185,.141),
           (1.58,.006,.023,.122,.109)],0,22,1.3,.032)
    cloth([(1.471,.004,.013,.185,.147),
           (1.513,.009,.008,.182,.168),
           (1.549,.006,.012,.154,.143),
           (1.592,.004,.016,.124,.118)],1,19,.92,-.028)
    cloth([(1.526,.004,.053,.085,.097),
           (1.62,.01,.059,.109,.124),
           (1.706,.01,.047,.11,.126),
           (1.754,.006,.041,.092,.107),
           (1.787,.008,.035,.059,.074),
           (1.795,.008,.032,.024,.026)],2,20,.70)
    for i in range(11):
        a=pi+i*pi/10
        x=.012+.108*cos(a);y=.044+.121*sin(a)
        cloth([(1.515+.026*cos(i*3.63),x-.018,y-.011,.009,.009),
               (1.621+.015*sin(i),x,y,.036,.031),
               (1.697,x*.91,y+.008,.032,.03),
               (1.75,x*.73,y+.016,.013,.014)],2 if i%3 else 0,7,.61)
    ob=s.finish();ob.location=loc;ob.rotation_euler.z=rot
