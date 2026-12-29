"""Site coordinates are exported metres. North is -Z. Boxes specified in plan order x0,x1,z0,z1, bottom,top."""
import json,math
rooms=[]
solids=[]
ramps=[]
parts=[]
doors=[]
def room(name,zh,x,X,z,Z,f,h,theme):
    global ob,zone
    ob='room-'+name
    zone=theme
    rooms.append(dict(name=name,zh=zh,box=[[x,f,z],[X,f+h,Z]],floor=f,height=h,theme=theme))
def box(x,X,z,Z,b=0,t=6,c=None,*,name=None):
    assert min(X-x,Z-z,t-b)>.0999,(ob,x,X,z,Z,b,t)
    s=dict(min=[x,b,z],max=[X,t,Z],object=name or ob)
    solids.append(s)
    parts.append((s,c or zone))
def ramp(x,X,z,Z,axis,start,end,b=-.5,c='slope'):
    s=dict(min=[x,b,z],max=[X,max(start,end),Z],axis=axis,**{'from':start,'to':end},object=ob)
    ramps.append(s)
    parts.append((s,c))
def floor(x,X,z,Z,y=0,c=None,b=-.5):
    box(x,X,z,Z,b,y,c or zone+'floor')
def cover(ident,x,z,w,d,high=False,y=0):
    name='cover-'+('high-' if high else 'low-')+ident
    box(x-w/2,x+w/2,z-d/2,z+d/2,y,y+(1.9 if high else 1),'crate' if high else 'barrier',name=name)
def wallx(x,X,z,Z,l,r,c=None,h=6,top=2.6):
    doors.append(dict(room=ob[5:],centre=[(x+X)/2,0,(l+r)/2],axis='x',width=round(r-l,3),height=top))
    box(x,X,z,l,0,h,c)
    box(x,X,r,Z,0,h,c)
    box(x,X,l,r,top,h,'head')
def wallz(z,Z,x,X,l,r,c=None,h=6,top=2.6):
    doors.append(dict(room=ob[5:],centre=[(l+r)/2,0,(z+Z)/2],axis='z',width=round(r-l,3),height=top))
    box(x,l,z,Z,0,h,c)
    box(r,X,z,Z,0,h,c)
    box(l,r,z,Z,top,h,'head')

# Outboard vehicle traps. The two blast walls point in opposite directions.
for side in (-1,1):
    west=side==-1
    def xx(a,b):return (-b,-a) if west else (a,b)
    def zz(a,b):return (a,b) if west else (-b,-a)
    room('gate' if west else 'canal','西门停车场' if west else '东排水渠',*xx(22,31),-10,10,0,6,'sand' if west else 'clay')
    floor(*xx(22,31),-10,10,c='asphalt' if west else 'clayfloor')
    box(*xx(30,31),-10,10,0,5,'stone' if west else 'rock')
    # slots to offices and pipe / laboratory and loading
    wallz(-10,-9,*xx(22,30),*xx(23,27),h=5)
    wallz(9,10,*xx(22,30),*xx(23,27 if west else 25.8),h=5)
    wallx(*xx(21,22),-10,10,*zz(6.95,9),h=5,top=3.4)
    if west: cover('ticket',-26,-5,2.6,1)
    else: box(22,25.7,3.6,5.15,0,4,'rock')
    cover('kiosk' if west else 'outfall',23.6*side,(3 if west else -3),1.6,2.6,True)
    if west:
        # checkpoint beam and side piers
        box(-22.9,-22,5.7,6.95,0,3.45,'stone')
        box(-26.5,-22,5.7,9,3.45,4,'steel')
        box(-26.5,-26,5.7,6.45,0,3.45,'stone')
        box(-22.8,-22,-8.2,-2.5,3.2,4.1,'steel')
        box(-22.8,-22,-8.2,-7,0,3.2,'stone')
        box(-22.8,-22,-3.7,-2.5,0,3.2,'stone')
    room('switch' if west else 'sluice','门禁弯道' if west else '泄水闸',*xx(13,22),-10,10,0,6,'sand')
    floor(*xx(13,22),-10,10)
    box(*xx(13,21),-10,-9)
    box(*xx(13,21),9,10)
    wallx(*xx(13,14),-9,9,*zz(-8.55,-5.85),top=3.5)
    # broad chamfer-coloured stair cores
    box(*xx(14,17.8),*zz(2,9),0,5,'stone')
    box(*xx(18.6,21),*zz(-9,-3.6),0,5,'stone')
    cover('axle' if west else 'gravel',19.8*side,-.3 if west else .3,1.4,2.6)
    cover('drum' if west else 'fork',15.4*side,-2.3 if west else 2.3,1.6,1.6,True)
# North
room('offices','行政办公室',-31,-14,-23,-10,0,5,'jade')
floor(-31,-14,-23,-10)
box(-31,-30,-23,-10,0,5,'stone')
box(-30,-14,-23,-22,0,5)
wallx(-15,-14,-22,-10,-18.5,-15,h=5)
box(-23,-20,-17.7,-10,0,4,'jade')
box(-28.2,-25.8,-20,-17,0,3.6,'sage')
cover('copy',-17.4,-20,2,2,True)
cover('files',-24.3,-15.5,1.6,2)
# vault & southern hall follow same envelope, with different interiors
def hall(north):
    def zz(a,b):return (-b,-a) if north else (a,b)
    room('vault' if north else 'turbine','金库大厅' if north else '涡轮大厅',-14,7,*zz(10,23),0,7.4,'jade' if north else 'rust')
    floor(-14,7,*zz(10,23))
    box(-14,7,*zz(22,23),0,7.4)
    # flank, balcony with two parapet islands
    ramp(-11,-5,*zz(10,12.8),'x',0,3,b=0)
    box(-5,7,*zz(10,12.8),2.6,3,'steel')
    box(-5,-2.2,*zz(12.45,12.8),3,4,'rail')
    box(.4,3.2,*zz(12.45,12.8),3,4,'rail')
    box(5.9,7,*zz(12.45,12.8),3,4,'rail')
    # concrete headers and vertical ribs
    for a in (-13.8,5.95):
        box(a,a+.95,*zz(10,22),5.5,6.2,'steel')
    if north:
        # machined plug centred in the end wall
        box(-8.7,-2.3,-22,-21.55,0,6.35,'vault')
        box(-12.2,-10.5,-22,-19.7,0,5.2,'sage')
        cover('bullion',-9.6,-16.1,2.2,1.6,True)
        cover('pass',-4,-15.4,3,1.35)
        cover('scanner',1,-19.45,2,2.5,True)
        cover('records',4.7,-14.8,1.8,1.6)
        box(4.5,7,-22,-19.5,0,4.85,'sage')
        for a in (-9.6,-2.3):
            box(a,a+.9,-22,-21,0,6.85,'steel')
        box(-9.6,-1.4,-22,-20.4,6.85,7.4,'sage')
    else:
        # Control cage, with an open face and a single safe
        box(-8.8,-8.4,17.9,20.2,0,3.4,'mesh')
        box(-2.6,-2.2,17.9,20.2,0,3.4,'mesh')
        box(-8.4,-2.6,17.9,22,3,3.4,'steel')
        box(-6.95,-4.05,21,22,0,2.8,'safe')
        box(-12.5,-10.5,20,22,0,5.2,'rust')
        cover('compressor',-11,14.75,2.3,1.4)
        box(-7.05,-4.55,14.6,16.1,0,3.75,'steel')
        cover('pallet',3,15.5,1.75,1.8)
        box(-.65,5.6,18.6,22,0,3.45,'turbine')
hall(True)
hall(False)
room('lab','分析实验室',7,31,-23,-10,0,5,'jade')
floor(7,31,-23,-10)
box(30,31,-23,-10,0,5,'rock')
box(7,30,-23,-22,0,5)
wallx(7,8,-22,-10,-19,-16.5,h=5)
# research benches and darkroom
box(19,22,-18.5,-10,0,4.6,'sage')
box(12.3,15.4,-22,-15.7,0,4.6)
box(26.8,30,-22,-19,0,4.6)
box(23.75,28.3,-16.75,-15.5,0,3.7,'jade')
box(15.4,19,-18.4,-17,3.1,3.65,'steel')
box(8,19,-12.7,-11.3,3.1,3.65,'steel')
box(23.75,26,-22,-15.5,3.7,4.1,'steel')
cover('sink',28,-12.2,2.1,1.35)
cover('cooler',17.6,-13.65,1.45,2.5,True)
cover('counter',9.6,-19.7,2.2,1.45)
# South pipe trench. The trench itself has a continuous bent floor and lintel.
room('tunnel','输水管隧道',-31,-14,10,23,-2.5,5.5,'rust')
# separate trough ramps
ramp(-27,-23,10,15,'z',0,-2.5,b=-3,c='slope')
floor(-27,-21,15,20,-2.5,'rustfloor',b=-3)
ramp(-21,-16,15,20,'x',-2.5,0,b=-3)
floor(-16,-14,15,20,b=-3)
box(-16,-14,17.8,20,0,2.75,'rust')
box(-31,-27,10,23,-3,4,'rock')
box(-27,-14,20,23,-3,4,'rust')
box(-23,-14,10,15,-3,4,'rust')
# ceiling across sunken bend
box(-27,-23,10,13,2.75,3.2,'steel')
box(-27,-23,13,15,1.35,3.2,'steel')
box(-27,-21,15,20,.75,3.2,'steel')
box(-21,-19,15,20,1.35,3.2,'steel')
box(-19,-14,15,20,2.75,3.2,'steel')
cover('pipe',-25.65,18.7,1.7,1.25,y=-2.5)
room('dock','装卸月台',7,31,10,23,0,5.5,'rust')
floor(7,31,10,23)
box(30,31,10,23,0,5,'rock')
box(7,30,22,23,0,5)
wallx(7,8,10,22,16.25,19,h=5,top=3.3)
box(18,21.7,10,17,0,5)
box(10.6,13.6,15.35,22,0,4.35,'steel')
box(27.6,30,15.5,22,0,4,'clay')
cover('freight',24.5,13.7,2.5,1.45,True)
cover('strap',23.2,20,2.8,1.3)
cover('winch',15.5,12,2,1.7)
# Central courtyard and two switch ramps
room('yard','龙门吊场',-13,13,-10,10,0,6.6,'sand')
floor(-13,13,-10,10)
for side in [-1,1]:
    def zz(a,b):return (-b,-a) if side<0 else (a,b)
    box(-13,3,*zz(9,10),0,6.6)
    box(6.2,13,*zz(9,10),0,6.6)
    doors.append(dict(room='yard',centre=[4.6,3,9.5*side],axis='z',width=3.2,height=2.65))
    box(3,6.2,*zz(9,10),0,3,'sand')
    box(3,6.2,*zz(9,10),5.65,6.6,'head')
    ramp(-4.5,1.5,*zz(6.2,9),'x',0,3,b=0)
    box(1.5,6.2,*zz(6.2,9),2.6,3,'steel')
    box(5.5,6.2,*zz(7.45,9),0,2.6,'steel')
    box(6.2,7,*zz(8.4,9),0,6.6,'stone')
    box(-10.5,-9.4,*zz(8.25,9),0,6.6,'stone')
    box(-13,13,*zz(7.95,10),6.6,7.1,'steel')
    # crane shoes
    box(-8.1,-6.65,*zz(4.25,5.55),0,1.2,'steel')
    box(-7.9,-6.85,*zz(4.4,5.4),1.2,5.65,'signal')
box(-8.15,-6.6,-6.9,6.9,5.65,6.75,'signal')
box(-7.98,-6.77,-6.5,6.5,6.75,7.05,'steel')
box(-8.45,-6.3,-2.6,-.35,4.9,5.65,'steel')
box(-7.75,-7,-1.8,-1.1,3.9,4.9,'head')
cover('hoist',-8.8,1,2.25,2.6)
cover('diesel',-2.4,-2.8,2.3,2.25,True)
cover('sling',2.3,3.5,2.3,1.45)
cover('mixer',9,-3.6,2.25,2.6,True)
cover('chock',10,2.9,2.2,1.35)
room('bridge','玻璃天桥',3,6.2,-9,9,3,3,'steel')
box(3,6.2,-6.2,6.2,2.6,3,'steel')
box(3,6.2,-9,9,5.65,6,'steel')
for x in (3,5.9):
    box(x,x+.3,-6.2,6.2,3,3.92,'glass')
    for z in (-6.2,-2.25,1.95,5.9):
        box(x,x+.3,z,z+.3,3.92,5.65,'steel')
# Faceted rock caps over solid perimeter walls, outside the playable vertical range.
for side in ('lab','canal','dock','tunnel','offices','vault'):
    ob='room-'+side
    for name,x,X,z,Z,y,Y in [
        ('lab',30,31,-23,-10,5,9.7),('canal',30,31,-10,10,5,8.6),
        ('dock',30,31,10,23,5,9.3),('tunnel',-31,-27,10,23,4,7.1),
        ('lab',7,29.7,-23,-22,5,8.3),('offices',-30,-14,-23,-22,5,7.6),
        ('vault',-14,6.7,-23,-22,7.4,10.3)]:
        if name==side:box(x,X,z,Z,y,Y,'ridge')
# Prevent accidental interpenetrations before the mesh step.
for i,(a,c) in enumerate(parts):
    for b,d in parts[:i]:
        if all(min(hi,hi2)-max(lo,lo2)>1.e-5 for lo,hi,lo2,hi2 in zip(a['min'],a['max'],b['min'],b['max'])):
            raise ValueError((a,b))
spawns={k:[[x*s,0,z*s,90 if s==-1 else -90] for x,z in [(29,-.7),(29,.7),(27.7,-.7),(27.7,.7)]] for k,s in [('police',-1),('robbers',1)]}
goals=[dict(name='A',room='vault',centre=[-5.5,0,-20.4],radius=1.25,drillSeconds=35,removableBy='police'),dict(name='B',room='turbine',centre=[-5.5,0,19.9],radius=1.25,drillSeconds=35,removableBy='police')]
doors.append(dict(room='tunnel',centre=[-15,0,16.4],axis='x',width=2.8,height=2.75))
goals[0].update(strong=[-3.6,3,-11.8],risky=[-3.3,0,-17.3],entrances=['lab','bridge','offices'])
goals[1].update(strong=[-6.1,0,16.7],risky=[-1.6,0,17.2],entrances=['dock','bridge','tunnel'])
plan=dict(doors=doors,player={'radius':.35,'height':1.8,'eye':1.65,'crouchEye':1.05,'jump':1,'speed':5},rooms=rooms,spawns=spawns,goals=goals,solids=solids,ramps=ramps,ways=[],middle=[0,0,0],axes='metres; +Y up, +X east, -Z north; yaw degrees clockwise from north')
if __name__=='__main__':
    print(len(parts))
    with open('tmp/nav.in','w') as f:
        print(len(parts),file=f)
        for a,c in parts:
            print(*a['min'],*a['max'],a.get('axis','b'),a.get('from',0),a.get('to',0),file=f)
        for team,ls in spawns.items():
            for x,y,z,_ in ls: print(x,y,z,file=f)
        for goal in goals: print(*goal['centre'],file=f)
        for goal in goals:
            for role in ['strong','risky']: print(*goal[role],file=f)
        for door in doors: print(*door['centre'],file=f)
