"""Unlit proof sheet from the delivered GLB. Uses the installed local Python
and Pillow for typesetting only. Geometry and UVs go to a small CPU z-buffer."""
import os,sys,subprocess
os.chdir(os.path.dirname(os.path.abspath(__file__)))
if not os.path.exists('tmp/flat.dylib') or os.stat('tmp/flat.dylib').st_mtime < os.stat('flat.cpp').st_mtime:
    subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib','flat.cpp','-o','tmp/flat.dylib'],check=True,env={**os.environ,'TMPDIR':os.path.abspath('tmp')})
from proof import *
from runtime import *
from motion import dur,hit,warn
from functools import lru_cache
g,buf=read('out/sw-moves-swallower2.glb')
actions={a['name']:a for a in g['animations']}
def at(n,ts):
    return [deform(m) for m in palette(g,buf,actions[n],ts)]
frames={n:at(n,np.linspace(0,dur[n],12)) for n in dur}
paper='#f4f2eb'
ink='#152d33'
dim='#486566'
red='#b94527'
mint='#d9e6de'
line='#b5c6bd'
@lru_cache(None)
def face(size,style):
    f=['Avenir Next.ttc','Georgia.ttf','Menlo.ttc','Georgia Bold.ttf'][style]
    try:return ImageFont.truetype(f,size)
    except OSError:return ImageFont.load_default(size=size)
def letter(board,x,y,s,size,style=0,color=ink,align='lt'):
    ImageDraw.Draw(board).text((x,y),s,fill=color,font=face(size,style),anchor=align)
def rule(d,x,y,x1,y1,c=line,w=1):d.line((x,y,x1,y1),fill=c,width=w)
def game(q,n,t):
    if n in ['open','die','rise','killed'] or (n=='drop' and t>=52.5):return q
    return q+1.1*Z
def triptychs():
    # Hero at (0,-2.5,1.8). Camera rides behind and above his head.
    for n,ps in frames.items():
        w=226;h=252
        board=Image.new('RGB',(w*12,h*3+42),paper)
        d=ImageDraw.Draw(board)
        letter(board,12,8,n+'    /    FRONT    ·    SIDE    ·    ABOVE HERO',20)
        for i,q in enumerate(ps):
            t=dur[n]*i/11
            if i%2:d.rectangle((w*i,42,w*(i+1)-1,42+h*3),fill='#e8ede6')
            for j in range(3):
                pts=game(q,n,t) if j==2 else q
                pic=render(pts,w,h-29,90 if j==1 else 0,hero=j==2,ss=3)
                paste(board,pic,i*w,42+j*h)
                rule(d,i*w,42+(j+1)*h-1,(i+1)*w,42+(j+1)*h-1)
                letter(board,i*w+w//2,42+(j+1)*h-22,'%0.3f s'%(t/30),14,2,dim,'mt')
        board.save('tmp/'+n+'-review.png')
    for j in range(4):
        board=Image.new('RGB',(2712,798*3),paper)
        for i,n in enumerate(list(dur)[j*3:j*3+3]):
            board.paste(Image.open('tmp/'+n+'-review.png'),(0,i*798))
        board.resize((1510,1333),Image.Resampling.LANCZOS).save('tmp/final'+str(j)+'.png')

def make_sheet():
    top=762;row=188
    board=Image.new('RGB',(1600,top+row*12+40),paper)
    d=ImageDraw.Draw(board)
    d.rectangle((0,0,1600,449),fill=mint)
    rule(d,44,39,91,39,red,5)
    letter(board,108,31,'BOSS  01    /    LIGHT',19,0,red)
    letter(board,40,82,'Swallower',61,1)
    letter(board,40,148,'of Weights',61,1)
    letter(board,44,239,'12 MOTIONS    /    30 FPS',16,2,dim)
    q=frames['fly'][0]
    paste(board,render(q,115,130,angle=-16,elev=11,ss=4,scale=19),34,285)
    letter(board,164,326,'12 m',21,1)
    letter(board,164,357,'GAME DISTANCE',14,2,dim)
    for x,w,a,title in [(370,334,0,'FRONT'),(713,194,90,'SIDE'),(915,326,180,'BACK'),(1250,320,-38,'THREE QUARTERS')]:
        pic=render(q,w,356,a,ss=4,scale=58.0)
        paste(board,pic,x,28)
        letter(board,x+w//2,399,title,15,2,dim,'mt')
    rule(d,0,449,1600,449,ink,2)
    letter(board,42,475,'Held warnings',32,1)
    letter(board,1558,485,'FRONT   /   SILHOUETTES',16,2,dim,'rt')
    for i,(n,t) in enumerate(warn.items()):
        q=at(n,[t])[0]
        x=32+256*i
        paste(board,render(q,248,186,black=True,ss=4),x,518)
        letter(board,x+124,718,n,20,0,ink,'mt')
    rule(d,40,top-2,1560,top-2,ink,2)
    # A constant angle per sequence and limited reframing to keep the long
    # fingertip arcs visible. Evenly spaced samples include the final pose.
    camera={'fly':(59,2),'swoop':(46,0),'drop':(-29,-18),'slap':(-22,-6),'slap2':(22,-6),
            'slap3':(36,0),'billow':(-9,-9),'hurt':(-49,0),'open':(28,-4),'killed':(43,0),
            'rise':(-36,0),'die':(29,-7)}
    for j,(n,ps) in enumerate(frames.items()):
        y=top+row*j
        if j%2:d.rectangle((0,y,1599,y+row-1),fill='#eceee6')
        letter(board,42,y+15,'%02d'%(1+j),16,2,red)
        letter(board,83,y+8,n,27,3)
        letter(board,250,y+15,'%.2f s'%(dur[n]/30),17,2,dim)
        if n=='fly':letter(board,1558,y+15,'LOOP     4.2 m/s',16,2,dim,'rt')
        elif n in hit:letter(board,1558,y+15,'HIT     %.2f – %.2f s'%hit[n],16,2,red,'rt')
        elif n in ('open','die'):letter(board,1558,y+15,'SEATED' if n=='open' else 'LYING',16,2,dim,'rt')
        a,e=camera[n]
        sizes=[]
        for q in ps:
            p=np.einsum('nj,ji->ni',q,yaw(a)@pitch(e))
            sizes.append(min(117/np.ptp(p[:,0]),123/np.ptp(p[:,2])))
        for i,(q,s) in enumerate(zip(ps,sizes)):
            x=32+128*i;t=i*dur[n]/330
            scale=min(s,np.median(sizes)*1.095,37)
            pic=render(q,128,134,angle=a,elev=e,ss=4,scale=scale)
            paste(board,pic,x,y+39)
            if i>0:rule(d,x,y+92,x,y+111,line)
        if n in hit:
            start,stop=(round(96+11*128*30*h/dur[n]) for h in hit[n])
            rule(d,96,y+177,1504,y+177,line,1)
            for i in range(12):rule(d,96+128*i,y+174,96+128*i,y+180,dim,1)
            rule(d,start,y+177,stop,y+177,red,4)
        rule(d,40,y+row-1,1560,y+row-1,line)
    letter(board,42,board.height-27,'12 EVEN SAMPLES PER MOTION',14,2,dim)
    letter(board,1558,board.height-27,'RED BARS SHOW HIT WINDOWS',14,2,red,'rt')
    board.save('out/sheet.png')
    board.resize((880,round(board.height*.55)),Image.Resampling.LANCZOS).save('tmp/small.png')
    board.crop((0,0,1600,top)).save('tmp/top.png')
if __name__=='__main__':
    make_sheet()
    if 'quick' not in sys.argv:triptychs()
