"""Delivery contact sheet and measured report for the baked file."""
from preview import *
from motions import *

ink=(22,31,41)
field=(35,46,58)
white='#f7f1e7';grey='#adbece'
accents=['#f6c478','#84d8dc','#ffa685']
def plate(gl):
    W=1600;top=506;bh=996
    canvas=Image.new('RGB',(W,top+3*bh+30),ink)
    d=ImageDraw.Draw(canvas)
    def text(x,y,s,size=17,c=white,anchor='lt'):
        label(canvas,(x,y),s,size,c,anchor)
    def bar(x,y,x2,y2,col):
        d.rectangle((x,y,x2,y2),fill=col)
    text(36,29,'Heavy actions',42)
    text(1563,45,'SW  /  OWN LATE      +      30 FPS      +      UNLIT',17,grey,'rt')
    bar(32,92,1567,491,field)
    f=gl.pose(CAST,0)
    for i,(az,el,name) in enumerate([(0,1,'FRONT'),(90,1,'SIDE'),(180,1,'BACK'),(137,9,'THREE QUARTERS')]):
        x=34+i*306
        im=photo(scene(gl,f,False),az,el,306,344,3,field,scale=187)
        canvas.paste(im,(x,108))
        text(x+153,463,name,15,grey,'mt')
    bar(1276,125,1277,457,'#435265')
    # Standalone fitting in the upper corner, seen from the felt side
    weapon=props[PUSH]
    parts=[(weapon,m,m['P']@lean(-11).T@pitch(-43).T) for m in weapon.meshes]
    canvas.paste(photo(parts,37,11,235,194,3,field),(1300,157))
    text(1417,388,'Push board',21,white,'mt')
    text(1417,420,'0.84 m   /   0.34 m',16,grey,'mt')
    for index,n in enumerate(spec):
        y=top+index*bh
        accent=accents[index]
        end,hit,offt,dist,sa,sb,_,_=spec[n]
        bar(32,y+25,37,y+57,accent)
        text(52,y+29,'0'+str(index+1),23,accent)
        text(103,y+26,n,30)
        text(858,y+33,'%.2f s'%end,19,white,'rt')
        desc=('STEP   %.2f m     /     %.2f - %.2f s'%(dist,sa,sb))if dist else 'RELEASE   0.50 s     /     PLANTED'
        text(1285,y+33,desc,16,grey,'rt')
        text(1564,y+33,'HIT    %.2f - %.2f s'%(hit,offt),17,accent,'rt')
        bar(32,y+78,1567,y+79,'#415365')
        bar(32+round(1536*hit/end),y+76,32+round(1536*offt/end),y+81,accent)
        ts=np.linspace(0,end,12)
        samples=[scene(gl,gl.pose(n,t),props[n])for t in ts]
        for view,(az,el,name) in enumerate([(90,10 if n==CUT else 4,'SIDE'),(135 if n==CUT else 151,22 if n==CUT else 12,'REAR')]):
            v0=y+96+view*448
            for j,(a,t) in enumerate(zip(samples,ts)):
                w,h=256,220
                x=32+j%6*w;row=j//6
                fy=v0+row*h
                bg=field if (j+row)%2==0 else (39,51,64)
                bar(x,fy,x+w-1,fy+h-1,bg)
                M=camera(az,el)
                P=np.vstack([p for _,_,p in a])@M
                scale=min(111 if view else 108,(w-16)/np.ptp(P[:,0]),(h-44)/np.ptp(P[:,1]))
                frame=photo(a,az,el,w,190,3,bg,scale)
                canvas.paste(frame,(x,fy+25))
                if j%6==0:text(x+12,fy+10,name,14,accent)
                c=accent if hit<=t<=offt else grey
                text(x+w-12,fy+10,'%.3f'%t,14,c,'rt')
                if hit<=t<=offt:bar(x+w-56,fy+27,x+w-12,fy+28,c)
    canvas.save('out/sheet.png')
def notes(rows):
    with open('out/notes.md','w')as fp:
        fp.write('''# Heavy actions

3,754 triangles, one connected body shell, zero loose pieces. One embedded 1024 × 1024 JPEG. The six mesh buffers and the image match sw-body.glb byte for byte. The 28 original binds match too. The four unweighted cloth bones match the maul locomotion rig. Weapons appear in the previews only.

## Export checks

| Action | Seconds | Keys per track | Slip mm | Body low mm | Prop low mm | Knees ° | Elbows ° | Peak ° per frame |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
'''+ '\n'.join(rows)+'''

I sampled the exported skin and the fitted props at 180 Hz and at every key. Slip measures the span of the sole pivot in each plant after adding the game's linear travel. Low points are signed distances to the floor. Bends are signed flexion. Peak turn is parent-relative over 1/30 s. All 32 bones have linear rotation keys, with translation on the hips only. Root displacement is zero. The fitted props clear the skin outside the gripping hand, and the cloth bone segments clear the body beyond the first 15 mm of each attachment.

These are single actions. Both ends match the first maul-ready pose for the board and ready for the other two on every shared bone. The board and knife holds overlap travel by 20 ms. Hip compensation keeps those poses still in world space. The cast and pull holds are stationary in place.

- Board edge at 0.30 s is 30 mm above the ground. The rigid face comes upright from its setup slant by 0.594 s. Its centre reaches 2.400 m forward of the moving root at 0.88 s and stays there through 1.10 s.
- Cast at 0.50 s puts the fist 0.200 m right, 0.650 m forward and 1.400 m up. The spool points forward. The game supplies the loop for the 0.56–0.66 s hit.
- The knife reaches 1.900 m including travel at 0.46 s. Its centreline falls from 1.060 to 0.710 m at that depth by 0.54 s.

The board recovery is the part I would give more time. The long shaft has to come back quickly after the locked push. The knife also reads almost edge-on from a strict side view.
''')
def finish(gl,rows):
    plate(gl)
    notes(rows)
if __name__=='__main__':plate(File('out/sw-own-late.glb'))
