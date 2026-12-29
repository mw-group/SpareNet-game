"""Contact sheet, validation report and final image format conversion."""
import math,json,subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
from inspect_glb import inspect
tri,loose,world,bad=inspect()
assert bad==0 and world==1
plan=json.load(open('out/plan.json'))
ways={w['name']:w for w in plan['ways']}
lines=plan['sights']
def times(side,k):
    return [ways[f'{side}-{i}-{k}']['time'] for i in range(1,5)]
for k in ('A','B','mid'):
    p=times('police',k);r=times('robbers',k)
    if k=='mid':assert min(p+r)>=8 and max(p+r)<=9
    else:assert 2<=min(r)-max(p)<=max(r)-min(p)<=3
assert max(x['length'] for x in lines)<42 and lines[0]['blind']==0
assert len(plan['rooms'])==12
seq=[
 ('gate','West gate','The right passage drops to the pipe trench.'),
 ('yard','Crane yard','Both ends of the glass bridge are open in play.'),
 ('vault','Vault hall','A   /   The gallery overlooks the drill face.'),
 ('lab','Analysis lab','The route turns right behind the yellow band.'),
 ('turbine','Turbine hall','B   /   The safe sits inside the control cage.'),
 ('tunnel','Pipe tunnel','The ramp climbs 2.5 m to the turbine floor.')]
for key,_,_ in seq:
    subprocess.run(['magick','paintings/'+key+'.png','-resize','1600x900!','-sampling-factor','4:4:4','-quality','97','-strip',f'out/concept-{key}.jpg'],check=True)
def span(a):
    return f'{min(a):.2f}–{max(a):.2f}'
# Graphic plate. Set names outside of the game, screen-space strokes follow actual 3D paths.
ink='#131d23';panel='#1e2931';paper='#f3eee0';muted='#aabdc3';rule='#475862'
gold='#ffbc53';blue='#96dcff';coral='#ff8067';mint='#70f8da';dark='#111c23'
S=2
w,h=1600,4398
sheet=Image.new('RGB',(w*S,h*S),ink)
d=ImageDraw.Draw(sheet)
def font(size,style):
    if style=='mono':return ImageFont.truetype('Menlo.ttc',size*S)
    return ImageFont.truetype('Avenir Next.ttc',size*S,index={'demi':2,'heavy':8,'regular':5,'bold':0}[style])
def pt(p):return tuple(int(round(x*S)) for x in p)
def label(x,y,s,size=18,color=paper,style='demi',anchor='lm'):
    d.text(pt((x,y)),s,fill=color,font=font(size,style),anchor=anchor)
def rect(x,y,X,Y,c):d.rectangle(pt((x,y,X,Y)),fill=c)
def line(a,b,col,width=1):d.line([pt(a),pt(b)],fill=col,width=round(width*S))
def dot(x,y,r,c):d.ellipse(pt((x-r,y-r,x+r,y+r)),fill=c)
def paste(name,x,y,width,height,crop=False):
    im=Image.open(name)
    size=pt((width,height))
    im=ImageOps.fit(im,size,method=Image.Resampling.LANCZOS) if crop else im.resize(size,Image.Resampling.LANCZOS)
    sheet.paste(im,pt((x,y)))
def path(pts,col,width,dash=0):
    if not dash:
        d.line([pt(p) for p in pts],fill=col,width=int(width*S),joint='curve')
        return
    phase=0
    for a,b in zip(pts,pts[1:]):
        length=math.dist(a,b)
        if not length:continue
        def pos(t):return (a[0]+(b[0]-a[0])*t/length,a[1]+(b[1]-a[1])*t/length)
        t=0
        while t<length:
            v=min(length,t+(dash-phase%dash))
            if int(phase/dash)%2==0:line(pos(t),pos(v),col,width)
            phase=(phase+v-t+1e-6)%(2*dash);t=v
def plate(x,y,title,color=paper,size=15):
    length=d.textlength(title,font=font(size,'bold'))/S
    rect(x-length/2-7,y-12,x+length/2+7,y+12,ink)
    label(x,y+1,title,size,color,'bold','mm')
def stamp(x,y,r,title,c=gold):
    dot(x,y,r+2,ink);dot(x,y,r,c)
    label(x,y+1,title,round(r*1.22),ink,'heavy','mm')
# Header
rect(48,41,57,135,gold)
label(77,57,'SITE  04     /     DESERT RESEARCH STATION',19,gold,'mono')
label(74,109,'CANYON VAULT',62,paper,'heavy')
label(1552,70,'TACTICAL BLOCKOUT     /     4 v 4',23,paper,'bold','rm')
label(1552,113,'62 × 46 m    /    1 m GRID    /    Y UP',18,muted,'mono','rm')
line((48,163),(1552,163),rule,2)

# Plan, true orthographic projection
cx,cy=563,597
sc=16
paste('renders/top.png',cx-528,cy-403.33,1056,806.66)
label(51,211,'01    SITE PLAN',16,muted,'mono')
label(1045,211,'N',17,paper,'bold','rm')
d.polygon([pt(t) for t in [(1061,201),(1054,219),(1061,215),(1068,219)]],fill=paper)
def xy(p):return (cx+p[0]*sc,cy+p[-1]*sc)
def route(name,col,width=4,dash=0):
    pp=list(map(xy,ways[name]['points']))
    path(pp,dark,width+3,dash);path(pp,col,width,dash)
for k in ('cross-north','cross-south'):route(k,mint,3.8,9)
path([xy((4.5,-8)),xy((4.5,8))],dark,7,9);path([xy((4.5,-8)),xy((4.5,8))],mint,4,9)
for k in ('north','south','middle'):route(k,paper,4.3)
for i in (0,2):
    p=list(map(xy,lines[i]['points']))
    path(p,ink,5);path(p,gold,2.6)
    for x,y in p:dot(x,y,6,dark);dot(x,y,4,gold)
for goal in plan['goals']:
    x,y=xy(goal['centre']);stamp(x,y,18,goal['name'])
for team,c in (('police',blue),('robbers',coral)):
    for p in plan['spawns'][team]:
        x,y=xy(p[:3]);dot(x,y,7.5,ink);dot(x,y,5,c)
for x,z,title in [(-20,-14,'OFFICES'),(.35,-20.5,'VAULT HALL'),(16,-20.75,'LAB'),(-28.6,-5.7,'GATE'),(-16,3.93,'SWITCH'),(-3,-3.84,'YARD'),(6.55,-4,'BRIDGE'),(16,-4.22,'SLUICE'),(27.65,5.72,'CANAL'),(-19.25,20.56,'PIPE TUNNEL'),(.5,20.2,'TURBINE HALL'),(18.8,20.15,'DOCK')]:
    plate(*xy((x,z)),title)
plate(*xy((-27.45,2.35)),'POLICE',blue);plate(*xy((27.32,-2.49)),'ROBBERS',coral)
x,y=xy((0,0));dot(x,y,9,dark);dot(x,y,6,gold);dot(x,y,3,dark)
# Sidebar
line((1103,190),(1103,1002),rule)
L=1132
label(L,204,'MOVEMENT',18,muted,'mono')
for i,(title,col,dash) in enumerate([('Main routes',paper,0),('Gallery links and bridge',mint,9),('Longest tested sights',gold,0)]):
    y=251+i*40
    path([(L,y),(L+69,y)],col,4,dash)
    if i==2:
        for x in (L,L+69):dot(x,y,5,gold)
    label(L+90,y,title,21)
line((L,370),(1552,370),rule)
label(L,405,'FIRST ARRIVAL    /    SECONDS',18,muted,'mono')
for i,(t,c) in enumerate([('SITE',muted),('POLICE',blue),('ROBBERS',coral),('LEAD',gold)]):
    label([L,L+198,L+324,1551][i],451,t,16,c,'mono','rm' if i else 'lm')
for j,(k,t) in enumerate([('mid','Yard'),('A','A   Vault'),('B','B   Turbine')]):
    y=494+j*44
    p,r=min(times('police',k)),min(times('robbers',k))
    label(L,y,t,20)
    for x,n,c in [(L+198,p,paper),(L+324,r,paper),(1551,r-p,gold)]:label(x,y,f'{n:.3f}',19,c,'mono','rm')
line((L,620),(1552,620),rule)
label(L,652,'SIGHT SURVEY    /    METRES',18,muted,'mono')
for j,(t,ray) in enumerate(zip(['Standing and crouched','Jump apex','Mixed heights'],[lines[0],lines[2],lines[3]])):
    label(L,699+j*40,t,20)
    label(1552,699+j*40,f"{ray['length']:.2f}",21,paper,'mono','rm')
line((L,816),(1552,816),rule)
label(L,854,'DRILL    /    35 s',21,gold,'bold')
label(L,898,'Robbers can enter each hall from the',19,paper,'regular')
label(L,929,'east or the upper gallery. Police can',19,paper,'regular')
label(L,960,'remove a drill and retreat west.',19,paper,'regular')
# Orientation images
label(48,1032,'02    UNLIT MODEL',18,muted,'mono')
label(1552,1032,f'{tri:,} TRIANGLES     /     12 ROOMS     /     27 COVER OBJECTS',17,muted,'mono','rm')
for j,(name,cap) in enumerate([('front','SOUTH   /   FRONT'),('west','WEST   /   SIDE'),('back','NORTH   /   BACK'),('axon','SOUTHWEST   /   THREE-QUARTER')]):
    x=48+j*380
    rect(x,1064,x+364,1392,panel)
    hh=round(364*(1100 if name=='axon' else 860)/1440)
    if name=='west':
        im=Image.open('renders/west.png')
        im=im.crop((275,0,1165,860)).resize((334*S,323*S),Image.Resampling.LANCZOS)
        sheet.paste(im,pt((x+15,1066)))
    else:paste('renders/'+name+'.png',x,1228-hh/2,364,hh)
    label(x,1419,cap,16,paper,'mono')
line((48,1464),(1552,1464),rule,2)
label(48,1512,'03    PLAYER VIEW',19,muted,'mono')
label(1552,1512,'EYE HEIGHT   1.65 m',17,muted,'mono','rm')
for j,(k,cap,sub) in enumerate(seq):
    yy=1546+j*467
    c=(gold,gold,mint,mint,coral,coral)[j]
    label(48,yy+10,f'{j+1:02}',23,c,'mono')
    label(96,yy+10,cap.upper(),22,paper,'bold')
    label(789,yy+10,'UNLIT',16,muted,'mono','rm')
    label(811,yy+10,sub,18,paper,'regular')
    label(1552,yy+10,'CONCEPT',16,muted,'mono','rm')
    paste('renders/'+k+'.png',48,yy+38,741,417)
    paste('out/concept-'+k+'.jpg',811,yy+38,741,417)
label(48,4367,'CV     /     RESEARCH STATION',16,muted,'mono')
label(1552,4367,'BLOCKOUT  +  LIGHTING STUDIES',16,muted,'mono','rm')
sheet.resize((w,h),Image.Resampling.LANCZOS).save('out/sheet.png')
# The numeric report is derived from this export.
alltimes=[]
for side in ('police','robbers'):
    for i in range(4):
        t=[times(side,k)[i] for k in ('mid','A','B')]
        alltimes.append(f"| {side.title()} {i+1} | "+' | '.join(f'{v:.3f}' for v in t)+' |')
lane=[]
for k,name in [('north','Offices to lab via A'),('middle','Gate to canal via centre'),('south','Trench to dock via B'),('cross-north','Centre to A via north ramp'),('cross-south','Centre to B via south ramp'),('skybridge','A to B via bridge'),('robbers-gallery-A','Canal to A via yard centre and gallery'),('robbers-gallery-B','Canal to B via yard centre and gallery')]:
    lane.append(f"| {name} | {ways[k]['length']:.2f} | {ways[k]['time']:.2f} |")
lead={k:min(times('robbers',k))-min(times('police',k)) for k in ['A','B']}
slopes=[math.degrees(math.atan(abs(s['from']-s['to'])/(s['max'][i]-s['min'][i]))) for s in plan['ramps'] for i in [0 if s['axis']=='x' else 2]]
mw=min(d['width'] for d in plan['doors'])
mh=min(d['height'] for d in plan['doors'])
assert max(slopes)<=32 and mw>=1.4 and mh>=2.4
report=f"""# Canyon Vault

A 62 × 46 m four-on-four blockout. West is −X, north is −Z, and Y is up. Yaw is clockwise in degrees from north. The origin is the yard centre on the main floor. The gallery and bridge are at +3 m and the pipe trench at −2.5 m.

## Build

- Blender 5.1 • {tri:,} triangles • 12 room meshes • 16 low covers at 1 m and 11 high covers at 1.9 m.
- {loose} edge-connected shells counted within objects. Welding coincident positions across the entire export gives {world} closed shell with {bad} unmatched or non-manifold edges. Cover shares cut edges with the floor. Rebuild after moving it to close the old footprint.
- One embedded 1024 × 1024 high-quality JPEG, one unlit Base Color material, reused paint swatches with 10 px or more of padding per side, 1 m grid. The file includes normals and UVs.
- Run `node blender.mjs make.py` from the project directory. It rebuilds the walk survey, mesh, atlas, renders and deliverables using the six saved source paintings in `paintings/`.

## Opening runs

A 0.35 m radius, 1.8 m tall walker searched the solid bounds and ramp planes on a 10 cm grid. Paths were straightened with clearance tests. Times use 3D distance at 5 m/s without jumps, acceleration or the 35 s drill. Arrival means reaching the centre point. Each side has four starts in JSON order.

| Start | Yard (s) | A (s) | B (s) |
|---|---:|---:|---:|
{chr(10).join(alltimes)}

First police arrival leads by **{lead['A']:.2f} s at A** and **{lead['B']:.2f} s at B**. All start pairings give a 2–3 s lead. Yard arrivals span {span(times('police','mid')+times('robbers','mid'))} s.

| Walk through points in plan.json | Metres | Seconds |
|---|---:|---:|
{chr(10).join(lane)}

The three full lanes connect spawn 1 on each side. Both halls have a direct east approach, an upper entrance off the yard and a west police return. All {len(plan['doors'])} thresholds passed. The narrowest is {mw:.2f} m and the lowest is {mh:.2f} m. Maximum ramp slope is {max(slopes):.2f}°. A second check against the GLB triangles confirmed floor support and headroom along all {len(ways)} polylines at intervals of 2.5 cm or less.

## Sight checks

The search reached {lines[0]['nodes']:,} walking positions. All had sight to another reachable standing player 2–9 m away. The longest-ray search used {lines[0]['samples']:,} locations on a 40 cm grid with extra boundary samples. Equal-height maxima were refined locally at 10 cm. A narrow unsampled angle could be longer.

| Eye height above floor | Longest clear segment |
|---|---:|
| Standing 1.65 m | {lines[0]['length']:.2f} m |
| Crouched 1.05 m | {lines[1]['length']:.2f} m |
| Jump apex 2.65 m | {lines[2]['length']:.2f} m |
| Mixed heights | {lines[3]['length']:.2f} m |

All four measured rays also cleared the GLB triangles. Standing sight runs diagonally across the crane yard. The jump ray runs from offices down to the trench. The JSON includes both endpoints and the hold positions. At A the gallery parapet protects a defender while the floor beside the low case exposes both flanks. At B the breaker protects the cage approach while the turbine aisle is exposed. Both pairs of positions passed visibility checks to the corresponding goal.

## Playtest concerns

The upper rotation is long on foot. I would test how often players use the gallery before shortening it. The bridge panes above the sill are open for play, and the paintings add glazing and ceilings. Collision uses conservative boxes for the turbine and cliff silhouettes. The drill timing and police removal are gameplay metadata for the host game.
"""
Path('out/notes.md').write_text(report)
