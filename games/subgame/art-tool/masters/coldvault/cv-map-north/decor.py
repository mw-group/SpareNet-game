from structure import S
places=[]
def add(model,x,y,z,yaw,note):
    places.append(dict(model=model,x=round(x,4),y=round(y,4),z=round(z,4),yaw=yaw,note=note))
# Yaw degrees from -Z, contact at base centre unless a socket is specified.
for i,model,yaw in [(60,'cabinet',180),(61,'desk-down',90),(72,'safe-cage',90),(73,'crate-low',0),(74,'crate-steel',270),(75,'pallets',0),(110,'bench-lab',0),(111,'fume',90),(112,'bench-lab',180)]:
    a,b=S[i]['min'],S[i]['max']
    add(model,(a[0]+b[0])/2,a[1],(a[2]+b[2])/2,yaw,S[i]['object']+' | match full X/Y/Z extent '+ ' × '.join(str(round(y-x,3)) for x,y in zip(a,b))+' m, fill with a bank as needed')
add('vault-door',-5.5,0,-21.49,180,'Moving leaf and lock only. Axis at y 3.175, radius 2.30. Face into hall. Fixed ring and reinforcement are built in. Keep mechanism behind z -21.21.')
add('door-double',-14.5,0,-16.75,90,'Park open in jamb channels, 3.5 m clear width')
add('door-steel',7.5,0,-17.75,270,'Fully retracted sliding leaf, keep 2.5 m clear')
add('shutter',-25,2.95,-10.1,0,'Rolled above police entrance, leave 2.6 m clear')
add('shutter',25,2.95,-10.1,0,'Rolled above east entrance, leave 2.6 m clear')
add('board',-16.45,1.76,-21.98,180,'Flush pinboard, centre mount, blank papers')
add('extinguisher',-19.94,.43,-10.92,90,'Partition clip')
add('camera',-13.86,4.45,-14.8,303,'Office portal, over reveal, pan into hall')
add('siren',-5.5,6.6,-21.91,180,'Above vault throat')
add('camera',6.85,4.5,-18.91,225,'East portal overlooking goal')
add('extinguisher',29.92,.54,-17.93,270,'East sample corridor wall clip')
add('switchgear',9.4,1.28,-21.97,180,'Shallow wall section only, avoid counter')
# Fluorescent centres are the underside of the fixtures.
tubes=[(-26,3.86,-13,90),(-22,4.02,-19.86,90),(-17.36,3.73,-16.75,0),(-28.99,3.62,-18.58,0),
       (-12,4.82,-16.25,0),(-5.5,6.71,-20.83,90),(-6.6,5.86,-15.4,90),(.55,5.44,-17,0),(4.7,4.95,-16.08,0),
       (-1.9,2.51,-11.6,90),(4.35,2.51,-11.6,90),(1,6.24,-11.8,90),
       (10,3.33,-17.3,0),(12.26,2.99,-12,90),(17.2,2.99,-17.65,90),(19.55,3.64,-20.33,90),
       (24.88,3.57,-18.76,90),(25,3.47,-13.44,90),(29.12,3.36,-15.64,0)]
for x,y,z,yaw in tubes:
    if x in [-5.5,-1.9,4.35,12.26,17.2,24.88]:continue
    add('tube-lamp',x,y,z,yaw,'Green-white twin tube, underside centre, suspend from slab or trunking')
bulbs=[(-29.68,2.62,-11.2,90),(-19.72,2.19,-14.1,90),(-15.35,2.45,-19.11,270),(-9.15,3.14,-20.67,180),(-1.85,3.14,-20.67,180),(-10.24,2.49,-10.32,0),(4.26,2.45,-20.63,270),(6.67,4.95,-11.46,270),(15.97,2.55,-10.27,0),(26.54,2.65,-20.17,270),(22.24,2.22,-14.11,90)]
for x,y,z,yaw in bulbs:add('lamp-cage',x,y,z,yaw,'Warm tungsten, bulb centre, wall bracket')
