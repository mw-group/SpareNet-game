"""Optional two-camera motion review. No part of it is stored in the GLB."""
import os, sys, math, json, subprocess
from pathlib import Path
import numpy as np
from glb import File,SPEEDS
from layouts import views

angles=[-9,-52,-62,-33,13,-37,-30,-30,-67,3,36,-45,36,-45,-4,70,-33,8,1,-11,-19]
# Tall and wide gestures need more space in the static camera.
def take(path):
    import bpy
    from render import printsheet
    a=File(path)
    Path('tmp/reel').mkdir(exist_ok=True)
    keep=set(bpy.context.scene.objects)
    for j,clip in enumerate(a.doc['animations']):
        name=clip['name']
        count=len(a.get(clip['samplers'][0]['input']))
        for k in range(2):
            dest='tmp/reel/'+name+str(k)
            angle,el=(angles[j],6 if name!='glad-2' else 13) if not k else (180,34)
            px=608 if not k else 240
            panels=[(name,i,angle,el) for i in range(count)]
            printsheet(path,panels,math.ceil(math.sqrt(count)),px,px,dest,4 if not k else 3,distance=7 if k else None,film=True)
            for ob in list(bpy.context.scene.objects):
                if ob not in keep:bpy.data.objects.remove(ob,do_unlink=True)
            for db in [bpy.data.meshes,bpy.data.materials,bpy.data.cameras]:
                for data in list(db):
                    if not data.users:db.remove(data)
            print('Reel',name,k,flush=True)

def review():
    from PIL import Image,ImageDraw,ImageFilter
    import finish as design
    from finish import font,ink,red,muted,crystal
    path='out/sp-moves.glb'
    a=File(path)
    bg=Image.new('RGB',(1152,648),'#ffeddc')
    design.board=bg;design.draw=ImageDraw.Draw(bg)
    design.sky(0,648,1,257)
    d=design.draw
    d.rectangle((678,0,1152,648),fill='#FFF2DD')
    for y in range(4,648,16):
        d.line((688,y,688,y+7),fill='#EDC5AC',width=2)
    for x in range(748,1085,15):
        d.line((x,271,x+7,271),fill='#DEBCAA',width=2)
    d.line((748,271,1086,271),fill='#EACDBB',width=1)
    crystal(766,82,19,red)
    d.text((800,80),'MARMALADE',font=font(20,8),anchor='lm',fill=red)
    d.text((916,558),'GAME VIEW    /    7 M',font=font(16,8),anchor='mm',fill=muted)
    clips={c['name']:c for c in a.doc['animations']}
    order=list(views)
    order[11],order[12]=order[12],order[11]
    out=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1152x648','-r','30','-i','pipe:0','-an','-c:v','libx264','-threads','4','-preset','fast','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart','preview.mp4'],stdin=subprocess.PIPE)
    def atlas(name,k):
        p='tmp/reel/'+name+str(k)
        w,h,cols,panels,info=json.loads(Path(p+'.json').read_text())
        pic=Image.open(p+'.png').convert('RGBA')
        def frame(i,board,cycle):
            x=i%cols*w;y=i//cols*h
            tile=pic.crop((x,y,x+w,y+h))
            b=tile.getbbox()
            if not b or min(b[0],b[1],w-b[2],h-b[3])<=1:print('Check edges',p,i,b)
            scale,dx,dy,lift,ox,oy,foot=info[i]
            x0,y0=(35,16) if not k else (796,286)
            if not k and name in SPEEDS:
                # Track the ground in game space through a planted stride.
                theta=math.radians(angles[list(views).index(name)])
                d=ImageDraw.Draw(board,'RGBA')
                for j in range(60):
                    lateral=math.sin(j*10.41)*.94
                    ahead=(j*.983-(cycle*n+i)*SPEEDS[name]/30+2)%4-2
                    z=ahead*math.cos(theta)-lateral*math.sin(theta)
                    x=x0+ox+scale*(lateral*math.cos(theta)-ahead*math.sin(theta))
                    y=y0+oy+scale*math.sin(math.radians(6))*z
                    size=3+4*math.cos(j*5.2)**2
                    fade=min(1,(x-18)/130,(650-x)/130,(y-505)/52,(627-y)/36)
                    if fade>0:
                        d.ellipse((x-size,y-2,x+size,y+1),fill=(143,105,160,round(67*fade)))
                        d.ellipse((x-size*.7,y,x+size*.7,y+2),fill=(255,248,231,round(194*fade)))
            px=int(x0+.62*ox+.38*foot)
            py=int(y0+oy)
            if name in ('fall-back','fall-front','up','up-front','throw-big','dodge','slide'):
                py=round(.64*py+.36*(y0+b[3]+lift))
            sx=scale*(.275 if name in ('slide','fall-back','up','fall-front','up-front') else .20)
            sy=scale*(.105 if k else .031)
            r,q=round(2.9*sx),round(2.9*sy)
            yy,xx=np.mgrid[-q:q+1,-r:r+1]
            dist=(xx/sx)**2+(yy/sy)**2
            alpha=(.24*np.exp(-dist*.53)+.21*np.exp(-1.9*dist))*math.exp(-max(0,lift/scale)*4.2)
            board.paste((102,65,107),(px-r,py-q,px+r+1,py+q+1),Image.fromarray(np.uint8(alpha*255)))
            board.paste(tile,(x0,y0),tile)
        return frame
    for j,name in enumerate(order):
        c=clips[name];e=c['extras']
        n=len(a.get(c['samplers'][0]['input']))-1
        loops=e['loop']
        count=math.ceil(54/n) if loops else 1
        master=bg.copy()
        d=ImageDraw.Draw(master)
        d.text((1087,81),f'{j+1:02d} / 21',font=font(17,'mono'),anchor='rm',fill=muted)
        d.text((744,155),name,font=font(62,'round'),anchor='lm',fill=ink)
        detail=f"{n/30:.1f} s   /   "+('LOOP' if loops else 'ONCE')
        if 'speed' in e:detail+=f"   /   {e['speed']:.1f} m/s"
        if 'release' in e:detail+=f"   /   RELEASE F{round(e['release']*30):02d}"
        d.text((748,220),detail,font=font(17,8),anchor='lm',fill=muted)
        front,back=atlas(name,0),atlas(name,1)
        for repeat in range(count):
            for f in range(n if loops else n+1):
                board=master.copy()
                front(f,board,repeat);back(f,board,repeat)
                d=ImageDraw.Draw(board)
                d.line((0,644,1152,644),width=7,fill='#F3D4C4')
                d.line((0,644,int(1152*(j+(repeat+f/n)/count)/21),644),width=7,fill=red)
                if f==round(n*.25) and not repeat:
                    board.save('tmp/reel/proof-'+name+'.png')
                data=board.tobytes()
                out.stdin.write(data)
        if not loops and name not in ('fall-front','fall-back'):
            for _ in range(8):out.stdin.write(data)
    out.stdin.close()
    if out.wait():raise RuntimeError('Review encode failed')

if __name__=='__main__':review()
