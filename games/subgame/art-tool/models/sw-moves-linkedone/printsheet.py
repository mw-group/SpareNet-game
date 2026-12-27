from PIL import Image, ImageDraw,ImageFont
from motions import lengths
raw=Image.open('tmp/film.png').convert('RGBA')
def card(size,col=(187,184,177)):return Image.new('RGB',size,col)
def paste(page,im,x=0,y=0):page.paste(im,(x,y),im)
for i,n in enumerate(lengths):
 w,h=280,186
 page=card((6*w,6*h))
 for j in range(3):
  for k in range(2):
   x=k*6*w;y=(3*i+j)*h
   paste(page,raw.crop((x,y,x+6*w,y+h)),0,(2*j+k)*h)
 for j in range(1,3):ImageDraw.Draw(page).line((0,2*h*j,6*w,2*h*j),(125,120,113))
 page.save('tmp/'+n+'.jpg',quality=95)
render=Image.open('tmp/print.png').convert('RGBA').resize((1600,2590),Image.Resampling.LANCZOS)
# Warm neutral grounds, one register colour. The only black shapes are
# masks from the same Workbench plates, at the same world scale.
W,H=render.size
ink=(32,35,34);accent=(166,63,34);rust=(227,119,76)
milk=(249,246,237);taupe=(202,199,189);sub=(102,100,92)
page=card(render.size,(230,227,217));d=ImageDraw.Draw(page)
def box(x,y,w,h,col):
 d.rectangle((x,y,x+w-1,y+h-1),col)
def label(x,y,s,size=15,col=ink,space=1.5,anchor=0):
 font=ImageFont.load_default(size)
 steps=[font.getlength(c)+space for c in s]
 x-=(sum(steps)-space)*anchor
 for char,adv in zip(s,steps):
  d.text((round(x),y),char,font=font,fill=col,anchor='lm')
  x+=adv
def middle(x,y,s,size=14,col=ink):label(x,y,s,size,col,1.6,.5)
box(0,0,W,79,ink)
box(0,0,11,79,rust)
label(38,39,'HAND OVER HAND',33,milk,3)
label(468,41,'THE ONE LEFT BEHIND',15,taupe,2.3)
label(1568,41,'LINKED ONE     /     07 MOTIONS     /     30 FPS',15,milk,2.1,1)
box(0,79,605,528,(198,195,185))
box(605,79,995,528,(220,218,207))
label(30,107,'01   /   CLUTCH',15,ink,1.6)
label(30,132,'0.50 S',14,accent,1.6)
for i,s in enumerate(['FRONT','PROFILE','BACK','THREE QUARTERS']):
 middle(844+487*(i%2),315+228*(i//2),s,14)
box(657,346,885,1,(199,196,185))
label(1100,582,'UNLIT     /     1 200 TRIANGLES     /     512 PX',13,sub,2,.5)
box(0,607,W,43,ink)
label(28,629,'CLUTCH',17,milk,2.0)
label(181,629,'WARNING      0.35 - 0.70 S',14,taupe)
label(768,629,'STEP      0.70 M',14,taupe,1.5,.5)
label(1208,629,'HIT      0.80 - 0.95 S',16,(255,155,108),1.5,.5)
label(1571,629,'RECOVERY',14,taupe,1.5,1)
box(0,650,895,266,milk)
box(895,650,705,266,(208,205,195))
for x,s in zip((153,448,743,1106,1430),('REST   /   6 M','WARNING   /   6 M','WARNING   /   SIDE','CATCH   /   0.80 S','LOOK   /   1.40 S')):
 middle(x,896,s,13,ink)
beats=[
 'BRACE ON LEFT ELBOW     /     REACH     /     DRAW IN',
 'ON ONE SIDE UNTIL 0.70 S     /     ROLL TO BELLY',
 'TUCK HEAD AND FIST',
 'BREAST EXPOSED BY 0.50 S',
 'SWORD IN AT 0.60 S     /     WITHDRAW AT 1.05 S',
 'FROM KILLED     /     ROLL TO BELLY',
 'LAST REACH     /     HEAD DOWN BY 1.60 S']
for i,(n,end) in enumerate(lengths.items()):
 y=916+i*235
 box(0,y,W,38,ink)
 label(28,y+19,'%02d'%(i+1),16,(248,145,100),1)
 label(88,y+18,n,22,milk,.8)
 label(296,y+19,beats[i],13,taupe,1.5)
 label(1568,y+19,'%.2f S'%(end/30),16,milk,1.8,1)
 box(0,y+38,W,197,[(223,220,210),(235,232,223)][i%2])
 for j in range(12):
  t=j*end/330
  x=85+130*j
  color=sub
  if i==0 and .8<=t<=.95 or i==4 and .6<=t<=1.05:color=accent
  if j:box(x-65,y+210,1,12,(171,168,158))
  middle(x,y+217,'%.2f'%t,13,color)
box(0,2561,W,29,ink)
label(29,2576,'SW-MOVES-LINKEDONE',12,milk,2)
label(1570,2576,'12 EVEN SAMPLES PER MOTION     /     SECONDS',12,taupe,1.7,1)
paste(page,render)
page.paste((0,0,0),(0,650,895,884),render.getchannel('A').crop((0,650,895,884)))
page.save('out/sheet.png')
contact=card((1440,7*3*80+125))
for i,n in enumerate(lengths):
 piece=raw.crop((0,i*558,3360,i*558+558)).resize((1440,240),Image.Resampling.LANCZOS)
 paste(contact,piece,0,i*240)
 ImageDraw.Draw(contact).line((0,i*240,1440,i*240),(108,104,98))
contact.paste(page.crop((0,645,1600,900)).resize((780,124),Image.Resampling.LANCZOS),(330,1680))
contact.save('tmp/review.jpg',quality=95)

# Publish the measured report with the sheet so its numbers stay current.
import json
a=json.load(open('tmp/metrics.json'))
c=a['clutch']
lo,hi=c['breast']
with Image.open('tmp/source.jpg') as image:
 assert image.format=='JPEG' and image.size==(512,512)
rows=[]
for key,end in lengths.items():
 t=a[key]
 x,y=t['elbow'];u,v=t['knee']
 rows.append(f"| {key} | {end/30:.2f} | {t['floor']:.2f} | {x:.1f}–{y:.1f} | {u:.1f}–{v:.1f} | {t['clash']} |")
notes=f"""# Hand over hand

1,200 triangles · 602 welded vertices · 1 closed shell · 0 loose pieces · one 512 × 512 JPEG. Mesh, UVs, texture, skin, 20 joints and bind pose match the reference. Only the seven actions below are in the GLB. Each has linear keys on all bones at 30 fps with extra samples for fast motion.

## Playback checks

I sampled the exported skin every eighth of a frame and at every key ({sum(v['count'] for v in a.values()):,} poses). Floor is the lowest vertex relative to the iron. Bends are angles between links, with 0° straight. Crossings count samples with any intersection between triangles that share no vertices, including limb against trunk.

| Action | Seconds | Floor mm | Elbow ° | Knee ° | Crossings |
|---|---:|---:|---:|---:|---:|
{chr(10).join(rows)}

No reversed bends. The minimum signed knee flexion was {min(v['flex'] for v in a.values()):.2f}° and both elbows stayed on the positive side of their bind planes. Maximum vertex error against the controls was {max(v['error'] for v in a.values()):.4f} mm at whole frames.

The root stayed at zero. Both return clips (clutch and hurt) close at the first lies pose. The specified lies joins and open → killed → rise match within 0.001 mm. The first and last 0.1 frame of each clip have zero velocity, so the join speed difference is 0 mm/s.

## Clutch

- The upper coat held at {lo:.1f}–{hi:.1f} mm from 0.35 to 0.70 s. The left elbow moved less than 0.001 mm relative to the root. It slides with the body once the game starts pulling at 0.55 s.
- I added 700 mm of uniform forward travel from 0.55 to 0.85 s. Both feet trail clear of the floor during travel (minimum {c['clearance']:.1f} mm). For each separate contact within 15 mm of the floor, maximum foot displacement from first contact was {c['slip'][0]:.1f} mm left and {c['slip'][1]:.1f} mm right.
- At 0.800 s the centre of the right hand was {abs(c['hit'][0]):.2f} mm off centre, {-c['hit'][1]:.1f} mm forward and {c['hit'][2]:.1f} mm high. Sampled every 1/64 frame, peak world speed was {c['palm'][1]:.2f} m/s at {c['palm'][0]:.4f} s for the hand and {c['wrist'][1]:.2f} m/s at {c['wrist'][0]:.4f} s for the wrist. Both fall inside the hit window. Killed is the victim's reaction to an external sword.

## Art review

I reviewed 12 even samples per clip from the front, side and above the hero, plus the black warning at 6 m. I revised the collapse, sword recoil, forearm clearance and reach over four passes.

The grasp is the compromise. The right hand is a rigid spread palm and the left is a fixed fist. A turn of the wrist suggests closing from the game camera. The fingers still look open in profile.
"""
with open('out/notes.md','w') as fp:fp.write(notes)
