"""After node blender.mjs make.py, use python3 finish.py for typography and the report."""
from reader import *
from PIL import Image, ImageDraw, ImageFont
from report import write_notes
gl=File('out/sw-moves-hands.glb')
def sheet():
    base='#16232e'; ink='#f6f1e5'; muted='#b1c3cf'; gold='#f6bf7b'
    cool='#a6cdef';warm='#f0b39e';line='#415363';panel='#1c2c39'
    S=2
    width=1600; height=2426
    page=Image.new('RGB',(width*S,height*S),base)
    draw=ImageDraw.Draw(page)
    strips=Image.open('tmp/strips.png').convert('RGBA')
    fit=Image.open('tmp/fit.png').convert('RGBA')
    hands=Image.open('tmp/hands.png').convert('RGBA')
    def label(x,y,words,size,color=ink,anchor='lm',bold=0,tracking=0):
        f=ImageFont.load_default(size=int(size*S))
        a=round(x*S);b=round(y*S);st=round(bold*S)
        if tracking:
            adv=sum(f.getlength(c) for c in words)+(len(words)-1)*tracking*S
            if anchor[0]=='r':a-=adv
            if anchor[0]=='m':a-=adv*.5
            for c in words:
                draw.text((round(a),b),c,color,font=f,anchor='lm',stroke_width=st)
                a+=f.getlength(c)+tracking*S
        else:draw.text((a,b),words,color,font=f,anchor=anchor,stroke_width=st)
    def rect(x,y,w,h,color):
        draw.rectangle((round(x*S),round(y*S),round((x+w)*S)-1,round((y+h)*S)-1),fill=color)
    def rule(x,y,w,color=line):rect(x,y,w,1,color)
    def sample(src,row,i,x,y,w,cw=420,ch=462):
        a,b=420*i+210,462*row+231
        im=src.crop((a-cw//2,b-ch//2,a+cw//2,b+ch//2))
        tw=round(w*S);th=round(w*ch*S/cw)
        im=im.resize((tw,th),Image.Resampling.LANCZOS)
        page.paste(im,(round(x*S-tw/2),round(y*S-th/2)),im.getchannel('A'))
    def mark(x,y,c):
        draw.polygon([(S*x,S*(y-4)),(S*(x+4),S*y),(S*x,S*(y+4)),(S*(x-4),S*y)],fill=c)
    label(40,47,'S W    /    CHARACTER MOTION',15,gold,tracking=2)
    label(37,114,'Left hand',78,ink,bold=1)
    label(41,184,'30 FPS     /     3 ACTIONS     /     UNLIT',15,muted,tracking=1.5)
    label(823,119,'ready',19,muted,'rm')
    for i,(cx,txt) in enumerate(zip([920,1079,1243,1416],['FRONT','SIDE','BACK','THREE QUARTERS'])):
        sample(fit,3,i,cx,108,177)
        label(cx,207,txt,12,muted,'mm',tracking=1.5)
    cues=[
        [('Offer palm','0.45 s'),('Close','0.62 s'),('Draw in','0.85 s'),('Stow','1.10 s')],
        [('Touch','0.45 s'),('Light','0.50 s'),('Lower','0.75 s')],
        [('Catch','0.32 s'),('Pull','0.36 - 0.78 s'),('Release','0.86 s')]]
    for j,(name,(ts,_)) in enumerate(gl.clips.items()):
        top=234+718*j
        rule(36,top,1528,'#647682')
        label(39,top+45,'0'+str(j+1),19,gold,'lm',tracking=1)
        label(97,top+42,name,44,ink,bold=.5)
        label(364,top+45,'%.2f s'%(ts[-1]/30),22,muted)
        a=1558
        for txt,t in reversed(cues[j]):
            label(a,top+45,t,17,ink,'rm')
            a-=ImageFont.load_default(34).getlength(t)/2+12
            label(a,top+45,txt,17,muted,'rm')
            a-=ImageFont.load_default(34).getlength(txt)/2+46
        rect(36,top+85,1528,368,panel)
        label(50,top+171,'SIDE',12,muted,tracking=1)
        label(50,top+342,'3/4',14,muted,tracking=1)
        label(50,top+361,'FRONT',11,muted,tracking=.5)
        label(50,top+476,'SEC',12,muted,tracking=1)
        label(50,top+548,'LEFT',13,cool,tracking=1)
        label(50,top+650,'RIGHT',12,warm,tracking=.7)
        rule(46,top+247,1506,'#3c5060')
        rule(46,top+444,1506,'#3c5060')
        for i,t in enumerate(np.linspace(0,ts[-1]/30,12)):
            x=167.5+121*i
            # All angles and the tracked detail views sample the same GLB times.
            sample(strips,j*4,i,x,top+172,149)
            sample(strips,j*4+3,i,x-9,top+355,164)
            is_hold=[.45<=t<=.62 or 1.04<t<=1.12,.45<=t<=.75,.32<=t<=.86][j]
            if is_hold:mark(x,top+459,gold)
            label(x,top+477,'%.2f'%t,15,gold if is_hold else muted,'mm')
            for r in range(2):
                y=top+547+101*r
                rect(x-58,y-48,116,96,'#293e50' if not r else '#273944')
                sample(hands,j*2+r,i,x,y,116,278,230)
    rule(36,2394,1528)
    page.resize((width,height),Image.Resampling.LANCZOS).save('out/sheet.png')
    page.resize((1000,round(height*1000/width)),Image.Resampling.LANCZOS).save('tmp/layout.png')
if __name__=='__main__':
    write_notes(gl)
    sheet()
