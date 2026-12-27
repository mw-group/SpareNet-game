"""Scale maquettes for the two context pictures only. No scenery is exported."""
import show
from show import Matrix,Vector,emission,stamp,render,turn
import bpy,os,math
from math import radians,sin,cos,pi
from forge import sample,rect,band
def place(k,x,y,z=0,ang=0):
    return stamp(models[k],Matrix.Translation((x,y,z))@Matrix.Rotation(radians(ang),4,'Z'))
def surface(ps,uv,mat=None):
    me=bpy.data.meshes.new('mockup')
    me.from_pydata(ps,[],[list(range(len(ps)))])
    me.update()
    me.materials.append(mat if mat else ink)
    layer=me.uv_layers.new()
    for j,p in enumerate(uv):layer.data[j].uv=p
    return stamp(me,Matrix.Identity(4))
def swatch(ps,t='oxide',coords=None,mat=None):
    return surface(ps,[sample(t,u,v) for u,v in (coords or rect())],mat)
def solid(ps,mat):
    return surface(ps,[(0,0)]*len(ps),mat)
def slab(x,x2,y,y2,z,z2,t='oxide',side='black'):
    a=[(x,y,z2),(x2,y,z2),(x2,y2,z2),(x,y2,z2)]
    b=[(X,Y,z) for X,Y,_ in a]
    for i in range(4):swatch(band(a,b,i),side)
    swatch(a,t);swatch(b,'black')
def paintshift(name,img,lum=1,warm=0,contrast=1):
    mat=emission(name,img)
    tree=mat.node_tree
    tex=next(n for n in tree.nodes if n.type=='TEX_IMAGE')
    output=next(n for n in tree.nodes if n.type=='EMISSION')
    n=tree.nodes.new('ShaderNodeVectorMath');n.operation='MULTIPLY_ADD'
    n.inputs[1].default_value=(contrast*lum,contrast*lum*.965,contrast*lum*.939)
    n.inputs[2].default_value=(warm*1.08,warm,warm*.92)
    tree.links.new(tex.outputs[0],n.inputs[0]);tree.links.new(n.outputs[0],output.inputs[0])
    return mat
def deck(x0,x1,y0,y1,z,nx,ny):
    for i in range(nx):
        for j in range(ny):
            x=x0+(x1-x0)*i/nx; y=y0+(y1-y0)*j/ny
            w=(x1-x0)/nx;d=(y1-y0)/ny
            ps=[(x,y,z),(x+w,y,z),(x+w,y+d,z),(x,y+d,z)]
            k=(i+j*2)%4
            u=.5*(k%2);v=k//2*.5
            if (i+j)%3==1:ps=ps[::-1]
            surface(ps,rect(u,v,u+.5,v+.5),floor)
def block(x0,x1,z0,z1,y,depth=.35,t='oxide'):
    # broad hammered wall panels
    a=[(x0,y,z1),(x1,y,z1),(x1,y,z0),(x0,y,z0)]
    b=[(x,y+depth,z) for x,_,z in a]
    for i in range(4):swatch(band(a,b,i),'black' if i%2==0 else 'rust')
    swatch(a,t)
def pier(x0,x1,y,z=0,h=3.5):
    block(x0,x1,z,h,y,.24,'oxide')
    for i in range(3):
        lo=z+(h-z)*i/3;hi=lo+(h-z)/3
        swatch([(x0,y-.002,lo),(x0,y-.002,hi),(x1,y-.002,hi),(x1,y-.002,lo)],'stud')
def loop(cx,cy,cz,rx,rz,rad,angle=0,mat=None):
    # Iron links continue into the paper sky.
    def v(i,j):
        a=2*pi*i/44; b=2*pi*j/12
        x=(rx+rad*cos(b))*cos(a); y=rad*sin(b)
        return (cx+cos(angle)*x-sin(angle)*y,cy+sin(angle)*x+cos(angle)*y,cz+(rz+rad*cos(b))*sin(a))
    for i in range(44):
        for j in range(12):
            tile=['oxide','oxide','iron','oxide','black','black','oxide','black','rust','oxide','iron','oxide'][j]
            a=(i%4)*.25; u,w=(a,a+.25) if i//4%2==0 else (a+.25,a)
            swatch([v(i,j),v(i+1,j),v(i+1,j+1),v(i,j+1)],tile,rect(u,.07,w,.93),mat)
def distant(x,y,z,a):
    loop(x,y,z,2.46,4.6,.81,a,ash)
    loop(x,y,z+7,2.46,4.6,.81,a+pi/2,ash)
    loop(x,y,z-7,2.46,4.6,.81,a+pi/2,ash)
    for side in (-1,1):
        # galleries circle the two shanks
        for h in [-1,1]:
            xx=x+side*2.36*cos(a);yy=y+side*2.36*sin(a)
            zz=z+h*1.27
            blockpts=[(xx-.14,yy-.837,zz),(xx+.14,yy-.837,zz),(xx+.14,yy-.837,zz+.48),(xx-.14,yy-.837,zz+.48)]
            swatch(blockpts,'gasket',mat=tarnish)
            def pt(j,dh,r=1.09):
                t=j*pi/9
                return (xx+r*cos(t),yy+r*sin(t),zz+dh)
            for j in range(18):
                for jz,thick,r in [(0,.061,1.16),(.172,.012,1.116),(.256,.019,1.116)]:
                    swatch([pt(j,jz,r),pt(j+1,jz,r),pt(j+1,jz-thick,r),pt(j,jz-thick,r)],'black',mat=tarnish)
                swatch([pt(j,0,1.116),pt(j+.06,0,1.116),pt(j+.06,.263,1.116),pt(j,.263,1.116)],'oxide',mat=tarnish)
                swatch([pt(j,0,1.16),pt(j+1,0,1.16),pt(j+1,0,.62),pt(j,0,.62)],'oxide',mat=ash)
def vault(cx,y,base,rx,rz,w):
    # rolled edge of the inside of the link
    def pt(i,r,off):
        a=i*pi/24
        return (cx+(rx+r)*cos(a),y+off,base+(rz+r)*sin(a))
    for i in range(24):
        p,q=pt(i,.09,.134),pt(i+1,.09,.134)
        swatch([p,q,(q[0],q[1],3.84),(p[0],p[1],3.84)],'oxide',rect(.2,.13,.49,.98))
        for r,s,off,p,t in [(0,w,0,0,'oxide'),(-.02,0,.06,0,'iron'),(-.02,-.02,.06,.52,'black'),(w,w+.24,0,.06,'black')]:
            swatch([pt(i,r,off),pt(i+1,r,off),pt(i+1,s,p),pt(i,s,p)],t,rect(.65 if i%2 else .13,0,.13 if i%2 else .65,1))
        x,_,z=pt(i+.5,w*.39,0)
        rivet(x,y-.027,z,.04)
def rivet(x,y,z,r):
    swatch([(x-r,y,z+r),(x+r,y,z+r),(x+r,y,z-r),(x-r,y,z-r)],'step0',rect(.021,.201,.091,.676))
def camera(eye,look,lens):
    c=show.cam
    c.data.type='PERSP';c.data.lens=lens
    c.location=eye
    c.rotation_euler=(Vector(look)-Vector(eye)).to_track_quat('-Z','Y').to_euler()

def man(x,y):
    # A single anonymous scale silhouette, hand-cut outline in the plane of the camera.
    eye=show.cam.location
    dx,dy=eye.x-x,eye.y-y
    l=math.hypot(dx,dy)
    def person(pts):
        solid([(x-u*dy/l,y+u*dx/l,z) for u,z in pts],charcoal)
    person([(-.105,1.54),(-.111,1.627),(-.136,1.593),(-.118,1.704),(-.147,1.68),(-.099,1.753),(-.136,1.745),(-.039,1.784),(-.046,1.8),(.026,1.776),(.073,1.79),(.106,1.742),(.147,1.706),(.119,1.7),(.142,1.634),(.114,1.646),(.108,1.574),(.055,1.501),(.04,1.46),(-.066,1.46)])
    person([(-.112,1.559),(.121,1.543),(.162,1.498),(.23,1.471),(.254,1.39),(.208,1.32),(.17,1.214),(.147,1.065),(.18,.995),(.158,.954),(.211,.763),(.123,.777),(.07,.738),(.018,.752),(-.066,.69),(-.06,.749),(-.16,.65),(-.144,.708),(-.277,.642),(-.218,.791),(-.242,.812),(-.201,.956),(-.19,1.138),(-.25,1.323),(-.254,1.43),(-.183,1.484)])
    person([(-.186,1.468),(-.265,1.435),(-.307,1.326),(-.294,1.301),(-.32,1.147),(-.32,1.086),(-.299,.956),(-.28,.93),(-.279,.848),(-.243,.799),(-.197,.815),(-.199,.909),(-.23,.949),(-.227,1.065),(-.241,1.13),(-.18,1.304)])
    person([(.176,1.449),(.252,1.428),(.298,1.294),(.284,1.277),(.326,1.113),(.314,1.081),(.317,.938),(.296,.928),(.31,.854),(.285,.798),(.234,.803),(.222,.878),(.244,.923),(.216,1.052),(.232,1.126),(.154,1.307)])
    for k in [-1,1]:
        person([(k*(a+(.026 if k<0 else 0)),h) for a,h in [(-.024,.857),(.164,.854),(.169,.631),(.15,.54),(.179,.504),(.183,.431),(.16,.355),(.177,.301),(.158,.173),(.168,.083),(.201,.063),(.221,.029),(.21,0),(.075,.003),(.06,.064),(.065,.094),(.073,.179),(.046,.281),(.047,.383),(.031,.415),(.049,.485),(.02,.57)]])
def room():
    camera((.34,-6.05,2.18),(-.175,.62,1.075),33)
    deck(-3.5,3.5,-2.5,2.5,0,4,3)
    # deep window reveal, forged sill
    for x0,x1,lo,hi in [(-3.6,-2.87,0,3.7),(-2.87,-1.62,0,1),(-2.87,-1.62,2.16,3.7),(-1.62,-.62,0,3.7),(-.62,3.38,3.21,4),(3.38,3.71,0,4)]:
        block(x0,x1,lo,hi,2.5)
    for x in [-2.99,-1.62,-.766,3.38]:pier(x,x+.144,2.426)
    slab(-2.99,-1.47,2.01,2.55,.905,1,'iron','stud')
    slab(-2.99,-1.48,2.35,2.59,2.13,2.229,'oxide','rail2')
    for i in [0,1]:place('irongallery',.38+i*2,2.44)
    vault(1.38,2.405,1.43,2.012,1.64,.36)
    for k in [-1,1]:
        x=3.5*k
        for j in range(4):
            y=2.5-1.25*j
            ps=[(x,y,3.4),(x,y-1.25,3.4),(x,y-1.25,0),(x,y,0)]
            swatch(ps,'oxide',[(0,0),(0,1),(1,1),(1,0)])
            swatch([(x-.02*k,y,0),(x-.02*k,y-1.25,0),(x-.02*k,y-1.25,.17),(x-.02*k,y,.17)],'stud')
    place('flower',-2.23,2.243,1)
    place('bareboards',-2.57,.29,0,89)
    place('strawmat',-1.423,.18,0,83)
    place('felt',1.972,.658,0,7)
    place('hatch',3.45,.343,0,-90)
    place('hatchleaf',3.45,.963,0,-90)
    distant(5.5,16.8,2.13,.87)
    man(.297,-.244)
    render(1600,900,'room',6)

def tower():
    camera((4.44,-9.7,3.385),(-.42,0,2.12),32.5)
    deck(-4.5,4.5,-5,-1.5,0,6,3)
    deck(-.12,4.5,-1.5,3.5,0,3,4)
    place('ironsteps',-1.02,0)
    place('ironsteps',-2.997,0,1.8,180)
    slab(-3.926,-.107,1.5,3.5,1.57,1.796,'oxide','stud')
    deck(-3.926,-.107,1.5,3.5,1.8,3,2)
    slab(-3.926,-2.064,-3.5,-1.5,3.376,3.6,'iron','stud')
    for x in [-3.016,-1.016]:place('irongallery',x,3.48,1.8)
    for x in [-3.83,-.22]:
        pier(x-.094,x+.094,2.963,-4,1.57)
    # lower and upper jaws of the bearing
    for z0,z1 in [(-.06,1.28),(1.58,2.62)]:
        block(.53,2.968,z0,z1,-.44,.874,'oxide')
        slab(.494,3.002,-.49,.446,z1-.142,z1,'iron','stud')
        slab(.506,2.996,-.47,.445,z0,z0+.108,'oxide','rust')
        for k in [.68,2.834]:pier(k-.092,k+.092,-.477,z0+.085,z1-.13)
        for k in [1.16,1.78,2.4]:rivet(k,-.461,z0+.262,.055)
    for i,c in enumerate('abc'):place('pad-'+c,1.105+.64*i,-.446,1.28)
    loop(1.758,.023,5.44,.914,3.053,.347,.1)
    distant(-4.42,16.8,3.71,-.675)
    distant(-14.03,13.2,-1,.53)
    man(-1.591,-2.48)
    render(1600,900,'tower',6)

def scenes(imports):
    global models,ink,floor,charcoal,ash,slate,tarnish
    models=imports
    ink=models['felt'].materials[0]
    jpg=next(n.image for n in ink.node_tree.nodes if n.type=='TEX_IMAGE')
    floor=paintshift('floor',bpy.data.images.load(os.path.abspath('refs/iron.jpg')),.87,.09)
    ash=paintshift('ash',jpg,.67,.383)
    tarnish=paintshift('steel',jpg,.44,.265)
    slate=emission('slate',value=(132,125,118))
    charcoal=emission('carbon',value=(29,27,25))
    contact()
    room()
    shadow.inputs[1].default_value=(-1.591,-2.48,0)
    tower()


def contact():
    # Contact ink at the feet of the silhouette, in the maquette floor only.
    global shadow
    nt=floor.node_tree
    old=next(n for n in nt.nodes if n.type=='EMISSION')
    v=nt.nodes.new('ShaderNodeNewGeometry')
    shadow=nt.nodes.new('ShaderNodeVectorMath');shadow.operation='SUBTRACT'
    nt.links.new(v.outputs['Position'],shadow.inputs[0])
    shadow.inputs[1].default_value=(.297,-.244,0)
    squish=nt.nodes.new('ShaderNodeVectorMath');squish.operation='MULTIPLY'
    nt.links.new(shadow.outputs[0],squish.inputs[0]);squish.inputs[1].default_value=(2.3,3.4,2)
    d=nt.nodes.new('ShaderNodeVectorMath');d.operation='LENGTH'
    nt.links.new(squish.outputs[0],d.inputs[0])
    ramp=nt.nodes.new('ShaderNodeMapRange')
    nt.links.new(d.outputs['Value'],ramp.inputs[0])
    ramp.inputs[1].default_value=.28;ramp.inputs[2].default_value=1.29
    ramp.inputs[3].default_value=.22;ramp.inputs[4].default_value=1
    nt.links.new(ramp.outputs[0],old.inputs[1])
