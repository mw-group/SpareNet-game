"""Assemble Cycles contact prints and write measurements from the same GLB."""
from layout import *
import json
def sheet():
    black='#191d20';marble='#dad8d1';milk='#efeee7'
    muted='#a8b1b0';copper='#ffaf79';ocean='#a0dacc'
    page=Image.new('RGB',(W*2,H*2),marble)
    d=ImageDraw.Draw(page)
    def rect(x,y,w,h,color):d.rectangle((2*x,2*y,2*(x+w)-1,2*(y+h)-1),fill=color)
    def text(x,y,st,size,col,space=0,align='left'):
        font=ImageFont.load_default(size*2)
        w=sum(font.getlength(c)+2*space for c in st)-2*space
        at=x*2-{'left':0,'right':w,'center':w*.5}[align]
        for ch in st:
            d.text((round(at),y*2),ch,fill=col,font=font,anchor='lm')
            at+=font.getlength(ch)+space*2
    def caption(x,y,st):text(x,y,st,12,black,1.8,'center')
    rect(0,0,W,88,black)
    text(28,45,'THE LADLER',37,milk,4.6)
    rect(350,24,1,39,'#636b6b')
    text(378,45,'MOTION STUDY',15,ocean,3)
    text(1570,45,'11 ACTIONS     /     30 FPS     /     2 800 TRIANGLES',14,milk,2,'right')
    rect(0,88,W,416,'#d3d2cc')
    for x,label in [(151,'FRONT'),(566,'PROFILE'),(971,'BACK'),(1283,'THREE QUARTERS')]:
        caption(x,470,label)
    rect(1456,223,112,214,'#b7c0bd')
    caption(1514,470,'6 M')
    views=['FULL','FULL TO EMPTY','FULL','EMPTY','EMPTY TO FULL','FULL','EMPTY','FULL TO EMPTY','EMPTY','EMPTY','FULL']
    for i,(n,dur) in enumerate(lengths.items()):
        y=START+i*ROW
        rect(0,y,W,ROW,['#c4c6c3','#d8d8d2'][i%2])
        rect(0,y,W,39,'#262c2e')
        a=copper if n in attacks else ocean
        text(24,y+20,'%02d'%(i+1),14,a,1)
        text(66,y+19,n,21,milk,.6)
        text(296,y+20,views[i],12,muted,1.5)
        if n in attacks:
            t,u=attacks[n]
            text(792,y+20,'HIT   %.2f - %.2f s'%(t/30,u/30),13,copper,1.5,'center')
            if n.startswith('scoop'):text(950,y+20,'STEP   0.50 m',12,ocean,1.2)
        if n=='killed':text(792,y+20,'THRUST   0.60 - 1.05 s',13,copper,1.5,'center')
        text(1575,y+20,'%.2f s'%(dur/30),17,milk,1.1,'right')
        for j in range(12):
            c=85+130*j
            if j<11:rect(c+65,y+53,1,143,'#b5b8b6' if i%2==0 else '#c9cbc7')
            rect(c-3,y+203,6,2,'#717c7a')
        if n in attacks:
            rect(round(85+1430*t/dur),y+39,round(1430*(u-t)/dur),4,'#bd572c')
    rect(0,SIL,W,H-SIL,milk)
    rect(0,SIL,W,46,black)
    text(23,SIL+24,'READING THE WARNING',15,milk,2.7)
    text(1576,SIL+24,'PLAYER VIEW     /     6 M',14,ocean,1.7,'right')
    for j,title in enumerate(['STANDING','POUR','SCOOP','SCOOP-EMPTY']):
        x=209+j*394
        caption(x,SIL+449,title)
        if j:rect(x-197,SIL+73,1,353,'#cecfc9')
    rect(0,H-47,W,47,black)
    text(25,H-23,'UNLIT     /     BASE COLOR',12,muted,2)
    text(1575,H-23,'12 EVEN SAMPLES PER ACTION',12,muted,1.9,'right')
    plate=Image.open('tmp/exposures.png').convert('RGBA')
    assert page.size==plate.size
    rgb=plate.convert('RGB')
    rgb.paste((0,0,0),(0,SIL*2,W*2,H*2))
    page.paste(rgb,mask=plate.getchannel('A'))
    page=page.resize((W,H),Image.Resampling.LANCZOS)
    page.save('out/sheet.png')
    page.resize((960,round(H*.6)),Image.Resampling.LANCZOS).save('tmp/small.png')
def notes():
    a=json.loads(Path('tmp/report.json').read_text())
    rows=a['rows']
    txt=['# The Ladler','',
        '11 actions at 30 fps, with linear keys for all 22 bones. The accepted skin, bind pose, materials and JPEG are unchanged. The two shells total 2,800 triangles, with 2,760 in the body and 40 in the lead. One 1024 × 1024 JPEG.','',
        '## Contacts','',
        'I sampled the exported skin at 240 Hz. Slip is the greatest displacement of any planted sole vertex, including the game’s 0.50 m of forward travel from 0.60 to 0.80 s. The floor column measures penetration. It excludes the submerged tool during `fill`. Level measures the height range across the flat part of the liquid.','',
        '| Action | Length (s) | Slip (mm) | Floor (mm) | Level (mm) |','|---|---:|---:|---:|---:|']
    for n,t in lengths.items():
        slip,floor,flat=rows[n]
        txt.append(f'| {n} | {t/30:.2f} | {slip:.2f} | {-floor:.2f} | {f"{flat:.3f}" if flat else "—"} |')
    txt+=['','## Strikes','',
        'Peak incoming speed at the bowl centre, measured over the frame ending at contact. Sampling at 240 Hz gave the same peak times.','',
        '| Action | Frame | Time (s) | Speed (m/s) | Reach (m) | Ground gap (mm) |','|---|---:|---:|---:|---:|---:|']
    for n,(frame,speed,subframe,top) in a['peak'].items():
        y,z=a['impact'][n]
        txt.append(f'| {n} | {frame} | {frame/30:.2f} | {speed:.2f} | {y:.3f} | {z:.2f} |')
    txt+=['','## Rig checks','',
        f"Root travel was zero. No limb crossed the trunk in the triangle tests at 60 Hz and 240 Hz around impact. The minimum signed offsets toward the knee and arm poles were {a['bend'][0]*1000:.1f} and {a['bend'][1]*1000:.1f} mm. Both stayed positive. Peak liquid height variation on whole frames was {a['integer']*1000:.4f} mm.",'',
        f"The two scoops and two hurt reactions close within {a['loop']*1000:.3f} mm and {a['period']*1000:.3f} mm/s. The other actions are one-shots. The specified joins, including open → killed → rise, differ by less than 0.001 mm.",'',
        f"At 0.55 s in `fill`, the bowl pivot is {a['dip'][1]:.3f} m forward and {-a['dip'][2]:.3f} m below the feet. The final hood-to-rim gap in `die` is {a['gap']*1000:.2f} mm.",'',
        '## Close-up limitations','',
        'The fixed liquid disc gives the pour a raised white lip but cannot curl into a hanging drip. The fork is fused to the sleeves. In `die` I retract the handle using its existing bone and compensate the bowl scale to let the hood meet the rim. The shaft looks thin at the end in profile.','']
    Path('out/notes.md').write_text('\n'.join(txt))
if __name__=='__main__':sheet();notes()
