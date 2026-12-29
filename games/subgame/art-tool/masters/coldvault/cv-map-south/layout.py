"""Loose asset handoff, in exported metres. yaw is clockwise from -Z."""
def placements(plan,lamps,cool):
 out=[]
 def add(model,x,y,z,yaw,note):
  out.append(dict(model=model,x=round(x,4),y=round(y,4),z=round(z,4),yaw=yaw,note=note))
 covers={41:('switchgear',90),93:('pump',0),95:('pallets',0),124:('crate-steel',0),134:('crate-steel',180),135:('barrier',0),136:('cable-drum',180)}
 for i,(name,yaw) in covers.items():
  b=plan['solids'][i];a,l,c=b['min'];d,h,f=b['max']
  add(name,(a+d)/2,l,(c+f)/2,yaw,'%s. Keep world X × Z footprint %.3g × %.3g m and top %.3g m above base.'%(b['object'],d-a,f-c,h-l))
 # Mounts sit clear of circulation and of the taped drill circle
 add('camera',-7.98,2.81,18.28,137,'Control cage, under the west lintel return. Aim down at the drill pad.')
 add('siren',-5.5,3.18,17.79,0,'Centre on the cage header. Keep the entrance clear.')
 add('extinguisher',-3.39,1.07,21.84,0,'On wall outside the drill circle.')
 add('pipe-straight',-10.04,4.7,21.74,90,'High pressure header. Run 3.6 m east-west over the service gap.')
 add('pipe-valve',-9.51,4.7,21.49,0,'Handwheel facing the hall, spindle to the header.')
 add('ducts',-2.8,5.14,21.64,90,'High return air, 6 m run over the cage.')
 add('pipe-straight',2.33,4.13,21.72,90,'Return pipe over the built-in generator casing. Limit length to 5.7 m.')
 add('ladder',6.23,0,21.71,0,'Maintenance access beside the east end. Limit width to 0.6 m and rise to 3.45 m.')
 add('camera',6.82,4.1,19.34,-56,'Machine hall, high on the dock jamb.')
 add('extinguisher',6.84,1.1,15.23,-90,'Dock approach on east wall.')
 add('pipe-straight',-26.79,-.34,17.52,0,'Horizontal return along west wall of sump. Limit length to 4.55 m.')
 add('pipe-straight',-26.79,-.75,17.52,0,'Lower feed above cover. End before the descent.')
 add('pipe-valve',-26.5,-.34,16.92,90,'Operator wheel to east. Centre on upper return.')
 add('pipe-bend',-26.72,-.34,19.78,0,'Upper return elbow into south wall.')
 for x in (15.925,20.60,25.275):
  add('shutter',x,0,21.91,0,'Closed loading bay in front of steel backing, 4.1 m clear span, 3.15 m head.')
 add('camera',21.84,3.64,16.62,129,'On the corner of the dispatch pier, above traffic.')
 add('siren',19.82,3.81,17.14,180,'Dispatch apron warning unit.')
 add('extinguisher',13.75,1.07,16.15,90,'Under the observation windows.')
 add('scrub',29.76,0,14.93,80,'Tuft on silt at the end of the retaining wall.')
 add('scrub',22.21,0,3.32,0,'Dry grass at the foot of the outfall.')
 add('scrub',29.79,0,-7.78,41,'Against the east canal wall, clear of the exit.')
 add('scrub',29.71,0,6.24,16,'In the silt margin outside the drain.')
 add('ladder',22.16,0,2.59,90,'West retaining wall access, clear of starting lane.')
 add('pipe-straight',22.23,3.15,-1.46,0,'Run high along the west wall. Keep clear of the ladder and portal. Limit to 7 m.')
 add('camera',24.36,3.31,8.83,0,'Under the header, looking north up the flume.')
 # positions are housing centres. The softer point sources are offset below them for the bake
 mounts=[
 (-25.65,2.66,11.45,0),(-23.13,.82,14.2,-90),(-24.5,.66,17.14,90),
 (-21.7,.19,19.86,0),(-17.91,2.66,17.06,90),(-15.24,2.19,15.13,180),
 (-5.55,2.9,19.53,0),(-11.65,3.86,19.85,0),(-3.96,6.12,15.3,0),
 (-9.5,3.27,10.13,180),(1.86,4.5,21.83,0),(4,2.51,11.82,0),
 (5.3,5.4,11.81,90),(-12.17,3.02,14.69,90),(-7.63,4.9,21.84,0),
 (7.54,3.21,17.65,90),(11.92,2.34,15.2,0),(20.5,3.14,21.53,0),
 (24.37,2.49,9.51,0),(25,2.49,-9.54,0),(24.81,2.71,3.46,0)]
 for i,((x,y,z,yaw),(_,_,_,_,c)) in enumerate(zip(mounts,lamps)):
  tube=c==cool
  add('tube-lamp' if tube else 'lamp-cage',x,y,z,yaw,('Cool green-white service tube. ' if tube else 'Warm amber guard light. ')+('Suspend from the roof frame.' if i in (8,12,13) else 'Align housing to nearest soffit or wall.'))
 return out
