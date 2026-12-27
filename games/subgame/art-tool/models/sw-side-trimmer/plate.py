"""A 1600 px motion plate. All models sampled from the published file."""
from review import *
from steps import flights
from PIL import ImageFont
from math import tan,radians
from functools import lru_cache

W,H=1600,2300
a=GLB(TARGET)
paper=Image.new('RGB',(W,H))
ink=(34,34,31)
chalk=(245,241,228)
orange=(195,79,42)
copper=(248,150,105)
small='Avenir.ttc'
roman='Georgia.ttf'
ital='Georgia Italic.ttf'
mono='Menlo.ttc'
rng=np.random.default_rng(682)
def field(x,y,w,h,c,grain=1.1):
    if not grain:
        paper.paste(c,(x,y,x+w,y+h))
        return
    z=rng.normal(0,grain,(h,w))
    for ratio,amount in [(3,.4),(17,.37),(59,.23)]:
        noise=Image.fromarray(rng.normal(0,grain*amount,(max(h//ratio,2),max(2,w//ratio))).astype('f'))
        z+=np.asarray(noise.resize((w,h),Image.Resampling.BICUBIC))
    paper.paste(Image.fromarray(np.asarray(np.clip(z[:,:,None]+np.array(c),0,255),'uint8')),(x,y))

@lru_cache(None)
def face(font,size):return ImageFont.truetype(font,size)
def label(s,x,y,size=16,font=small,spacing=0,colour=ink,align='mid',vert=False):
    s=str(s)
    k=4
    f=face(font,int(k*size))
    w=int(f.getlength(s)+k*spacing*len(s)+k*size*3)
    out=Image.new('L',(w,k*size*3))
    dr=ImageDraw.Draw(out)
    if spacing:
        cur=k*size
        for ch in s:
            dr.text((cur,k*size*.4),ch,255,font=f)
            cur+=f.getlength(ch)+spacing*k
    else:dr.text((k*size,k*size*.4),s,255,font=f)
    out=out.crop(out.getbbox())
    out=out.resize((round(out.width/k),round(out.height/k)),Image.Resampling.LANCZOS)
    if vert:out=out.transpose(Image.Transpose.ROTATE_90)
    u=int(round(x-out.width*dict(left=0.,mid=.5,right=1.)[align]))
    v0=int(round(y-.5*out.height))
    paper.paste(colour,(u,v0,u+out.width,v0+out.height),out)

def line(x1,y1,x2,y2,c,width=1):
    ImageDraw.Draw(paper).line((x1,y1,x2,y2),c,width=width)
def arrow(cx,y,d):
    raw=Image.new('L',(320,128))
    t=ImageDraw.Draw(raw)
    t.line((24,64,291,64),255,11)
    t.line([(238,19),(294,64),(238,109)],255,11,joint='curve')
    if d==1:raw=raw.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    paper.paste(copper,(cx-40,y-16,cx+40,y+16),raw.resize((80,32),Image.Resampling.LANCZOS))
def put(tile,x,y):
    # The clear border catches any accidental clipping before typesetting.
    b=tile.getchannel('A').getbbox()
    if min(b[0],b[1],tile.width-b[2],tile.height-b[3])==0:print('edge',x,y,tile.size,b,flush=True)
    paper.paste(tile,(round(x),round(y)),tile)
def model(p,sz,az,scale,base,xc=None,aa=3,black=False):
    projected=view(p,az,0)
    if xc==None:xc=(projected[:,0].min()+projected[:,0].max())/2
    center=view(np.eye(3),az,0)@np.array([xc,(sz[1]/2-base)/scale,0])
    im=draw(p,a.F,a.UV,a.atlas,sz,(az,0),scale,center,aa)
    return silhouette(im) if black else im

def title():
    field(0,0,W,110,ink,.6)
    label('The Trimmer',45,52,62,roman,0,chalk,'left')
    line(485,26,485,84,(126,119,101))
    label('LATERAL FOOTWORK',520,56,18,small,3.4,chalk,'left')
    label('30 FPS     /     0.44 s     /     4 STEPS',1551,56,17,mono,.3,chalk,'right')
    field(0,110,W,560,(222,218,206),1.55)
    p=a.pose('scurries-left',4.85)
    for x,w,ang,title in [(12,380,0,'FRONT'),(392,380,90,'SIDE'),(772,380,180,'BACK'),(1152,430,-41,'THREE QUARTERS')]:
        tile=model(p,(w,507),ang,380,494,aa=3)
        put(tile,x,111)
        label(title,x+w/2,639,15,small,2.6)
    line(40,606,1559,606,(155,150,135))
    print('Turnaround',flush=True)
def strip(name,d,y):
    field(0,y,W,62,ink,.6)
    arrow(77,y+31,d)
    label(name,143,y+29,33,ital,0,chalk,'left')
    label('+' if d<0 else '−',1156,y+31,20,mono,0,copper)
    label('X',1173,y+31,20,mono,0,copper)
    label('0.88 m    /    2.0 m/s',1550,y+31,18,mono,.7,chalk,'right')
    start=y+62
    field(0,start,W,225,(235,231,219),1.)
    field(0,start+225,W,201,(211,208,197),1.)
    field(0,start+426,W,196,(193,193,182),1.)
    label('FRONT',23,start+99,13,small,2.4,vert=True)
    label('SIDE',23,start+325,13,small,2.4,vert=True)
    label('HERO VIEW',23,start+522,13,small,2.4,vert=True)
    line(46,start+191,1581,start+191,(176,170,152))
    line(46,start+413,1581,start+413,(153,149,132))
    for i in range(12):
        t=i*DURATION/12
        p=a.pose(name,t)
        x=46+i*128
        front=model(p,(128,192),0,137,190,0,aa=3)
        put(front,x,start)
        for k in sides:
            if any(b<t<c for b,c in flights(k,d)):continue
            cx=round(x+64-137*a.loc('foot'+k)[0])
            line(cx-7,start+192,cx+7,start+192,orange,3)
        label('%03d ms'%round(t*1000/30),x+64,start+210,12,mono,0,(88,84,74))
        put(model(p,(128,195),90,137,186,.201,aa=3),x,start+226)
        put(hero(p,a,(128,196),3,zoom=.943),x,start+426)
    print(name,flush=True)
def footer():
    y=2038
    field(0,y,1130,H-y,(234,229,214),1.25)
    field(1130,y,470,H-y,(174,179,171),1.)
    line(0,y,1599,y,ink,2)
    label('STEP SILHOUETTES',36,y+29,15,small,2.1,ink,'left')
    label('scurries-left',396,y+28,19,ital)
    label('scurries-right',913,y+28,19,ital)
    line(566,y+48,566,H-24,(160,156,142))
    for j,(name,d) in enumerate(ACTIONS.items()):
        samples=sorted((b+c)/2 for k in sides for b,c in flights(k,d))
        for i,t in enumerate(samples):
            p=a.pose(name,t)
            im=model(p,(134,199),0,137,190,0,aa=3,black=True)
            put(im,29+536*j+134*i,y+47)
    label('GAME DISTANCE',1365,y+29,15,small,2.1)
    p=a.pose('scurries-right',1.96)
    for x,d in [(1254,2),(1421,5),(1527,8)]:
        scale=332/(2*tan(radians(30))*d)
        im=draw(p,a.F,a.UV,a.atlas,(186,192),(0,12),scale,(0,.10,.65),4)
        put(im,x-93,y+227-im.getchannel('A').getbbox()[3])
        label(str(d)+' m',x,y+245,15,mono)
if __name__=='__main__':
    title()
    for j,(n,d) in enumerate(ACTIONS.items()):strip(n,d,670+j*684)
    footer()
    paper.save('out/sheet.png')
