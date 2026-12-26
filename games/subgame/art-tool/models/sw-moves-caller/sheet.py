"""Typeset the change of pose at full height on a 1600 px plate."""
from preview import *
from pathlib import Path
ink='#202524';muted='#565c58';accent='#973825';paper='#f4f1e9'
hair='#c4bfb1';wash='#e8e4d9'
def write():
    W,H=1600,3750
    im=Image.new('RGB',(W,H),paper);d=ImageDraw.Draw(im)
    def label(x,y,txt,size=18,col=ink,anchor='lm',bold=0):
        d.text((x,y),txt,font=font(size),fill=col,anchor=anchor,stroke_width=bold,stroke_fill=col)
    def line(x,y,z,hue=hair,weight=1):
        d.line((x,y,z,y),fill=hue,width=weight)
    def centre(t,x,y):
        paste(im,t,x-t.width/2,y-t.height/2)
    def diamond(x,y,r):
        d.polygon([(x,y-r),(x+r,y),(x,y+r),(x-r,y)],fill=accent)
    line(41,28,1559,ink,3)
    label(44,84,'The Caller',69,ink,bold=1)
    label(1555,69,'MOTION PLATE    /    08 ACTIONS',21,accent,'rm')
    label(1555,102,'24 joints     /     30 fps     /     Unlit',21,muted,'rm')
    line(41,141,1559,ink)
    # Four Blender emission views and the bell before / after at 10 metres.
    turn=Image.open('tmp/turn.png').convert('RGBA')
    for j,(x,txt) in enumerate(zip([173,490,800,1110],['Front','Side','Back','Three quarters'])):
        piece=turn.crop((j*792,0,(j+1)*792,1312))
        piece=piece.crop(piece.getbbox())
        piece=piece.resize((round(piece.width*503/piece.height),503),Image.Resampling.LANCZOS)
        centre(piece,x,422)
        label(x,701,txt,19,muted,'mm')
    d.line((1294,178,1294,704),fill=hair,width=1)
    label(1435,209,'10 m',30,ink,'mm')
    for j,t in enumerate((45,48)):
        proj=project([clips['call'][t]],12,7,10000)[0]
        small=draw(proj,140,215,0,-230,.094,aa=4)
        centre(small,1373+125*j,510)
        label(1373+125*j,637,['1.50 s','1.60 s'][j],19,muted,'mm')
    label(1435,701,'Call',19,muted,'mm')
    d.rectangle((0,739,1599,1136),fill=wash)
    line(41,739,1559,ink)
    label(42,779,'Silhouettes',30,ink)
    label(1555,779,'CALL     /     HELD WARNING AT 1.50 s',18,accent,'rm')
    tests=[('call',0,66,'Idle'),('notice',8,60,'Notice'),('call',45,82,'Warning'),('call',48,79,'Release'),
           ('call',126,76,'Empty'),('choke',23,12,'Cough'),('hurt',5,40,'Hurt'),('open',66,5,'Open')]
    for j,(n,t,az,txt) in enumerate(tests):
        x=135+190*j
        p=project([clips[n][t]],az,0)[0]
        c=(p[:,0].min()+p[:,0].max())/2
        v=draw(p,187,273,c,-224,.127,aa=4,black=True)
        centre(v,x,940)
        if j==2:diamond(x-56,1102,5)
        label(x,1102,txt,19,accent if j==2 else ink,'mm')
    y=1137
    note=['Eyes, then horn','Three pulls   /   Two calls','From call at 1.10 s','Neck withdrawn','To the edge of the stool','From open   /   Thrust at 0.60 s','From killed to idle','One last breath']
    for j,(n,duration) in enumerate(lengths.items()):
        line(41,y,1559,ink if j==0 else '#9e9a8f')
        label(45,y+30,'%02d'%(j+1),19,accent)
        label(88,y+28,n,31,ink)
        label(281,y+31,'%.2f s'%(duration/30),19,muted)
        label(1556,y+31,note[j],19,muted,'rm')
        frames=even(n)
        az,el,dist=[(-36,7,None),(33,3,None),(14,10,3700),(38,3,None),(-14,8,3950),
            (36,5,None),(-18,9,None),(-13,8,None)][j]
        # Keep the seat registered for all twelve moments, except the fall which is reframed.
        if n=='die':
            cells=[]
            for k,fr in enumerate(frames):
                v=project([fr],az,el,dist)[0]
                lo=v[:,:2].min(0);hi=v[:,:2].max(0)
                cx,cy=(lo+hi)/2
                scale=min(218/1780,119/(hi-lo)[0])
                cy=hi[1]-105/scale
                cells.append(draw(v,125,224,cx,cy,scale,aa=5))
        else:cells=sequence(frames,125,224,az,el,dist,aa=5,fill=.952)
        for k,v in enumerate(cells):
            x=41+126.5*(k+.5)
            centre(v,x,y+162)
        y+=292
    line(41,y,1559,ink)
    label(44,y+46,'Last pose',28)
    label(45,y+89,'die   /   2.40 s',20,muted)
    end=sequence([clips['die'][-1]],914,246,-3,3,aa=4)[0]
    centre(end,810,y+128)
    label(1555,y+212,'12 samples per action',18,muted,'rm')
    line(41,H-22,1559,ink,3)
    im.save('out/sheet.png')
    im.resize((920,round(920*H/W)),Image.Resampling.LANCZOS).save('tmp/sheet.jpg',quality=95)
if __name__=='__main__':write()
