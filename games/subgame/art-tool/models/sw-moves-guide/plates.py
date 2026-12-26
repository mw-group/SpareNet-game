from render import *
from motion import *
from PIL import ImageOps
BASECOLOR=(22,29,35)
BG=(51,60,66)
PAPER=(241,230,211)
GOLD=(226,174,109)
MUTE=(160,174,177)
def label(a,x,y,s,size,color=PAPER,anchor='lm'):
    ImageDraw.Draw(a).text((x,y),s,font=ImageFont.load_default(size=size),anchor=anchor,fill=color)
def rule(a,x,y,w,c):
    ImageDraw.Draw(a).line((x,y,x+w-1,y),fill=c)
def selection(n):
    if n=="talk3":return np.rint(15+np.arange(12)*22.5).astype(int)
    return np.rint(np.linspace(0,round(durations[n]*30),12,endpoint=n in once)).astype(int)
def render_all(m):
    os.makedirs('tmp/strips',exist_ok=True)
    for n in durations:
        print('Screening',n,flush=True)
        data=m.solve(n)
        p=[m.deform(data[j]) for j in selection(n)]
        head=lambda j:m.to_pose(data[j]).transform('head',v(0,-61,1580))
        # Front, profile, player, portrait. In all four views each cell uses exactly the same frame.
        rows=[]
        offset=110 if n=='sway' else 86
        for shot in ['front','side','player','portrait']:
            if shot=='portrait':
                if n not in ('idle','look','up','nod','talk','talk2','talk3','ground-talk','ground-look'):continue
                ims=[m.shot(q,362,400,head(j),226,dist=1100,ss=2,bg=BG) for j,q in zip(selection(n),p)]
                grid(ims,6).save('tmp/strips/'+n+'-face.png')
                continue
            ims=[]
            for q in p:
                if shot=='player':im=m.shot(q,216,226,(38,0,876),1880,dist=(0,-2000,1650),ss=2,bg=BG)
                elif shot=='side':im=m.shot(q,216,226,(0,0,854),1830,angle=90,ss=2,bg=BG)
                else:im=m.shot(q,216,226,(offset,0,854),1830,ss=3,bg=BG)
                ims.append(im)
            rows.append(grid(ims,12))
        plate=Image.new('RGB',(2592,802),BASECOLOR)
        for j,im in enumerate(rows):
            label(plate,12,j*264+19,n+'    /    '+['FRONT','PROFILE','PLAYER    2 m    ·    1.65 m'][j],18,GOLD)
            plate.paste(im,(0,j*264+38))
        plate.save('tmp/strips/'+n+'.png')
def summary():
    for labelid,start in enumerate([0,5,10]):
        files=list(durations)[start:start+5]
        ims=[Image.open('tmp/strips/'+n+'.png').resize((1590,492),Image.Resampling.LANCZOS) for n in files]
        grid(ims,1).save('tmp/set%d.png'%labelid)
def overlay(near,far):
    old=Model('refs/sw-guide-far.glb')
    pair=Image.new('RGB',(1600,1024),BASECOLOR)
    label(pair,36,37,'12 m    /    Contour comparison',28)
    label(pair,1560,37,'Near only',18,(245,146,94),'rm')
    label(pair,1395,37,'Far only',18,(98,190,211),'rm')
    samples=[]
    for k,(n,frame,angle) in enumerate([('idle',0,0),('look',86,-38),('ground-look',202,0),('farewell',46,75)]):
        d=near.solve(n)[frame]
        for row,low in enumerate((old,far)):
            def proj(m):
                return m.shot(m.deform(d),400,425,focus=(70,0,850),span=1935,angle=angle,dist=12000,ss=3,bg=None)
            A=proj(near);B=proj(low)
            a,b=[np.array(i.getchannel(3),'f')/255 for i in [A,B]]
            g=np.minimum(a,b)[:,:,None]
            alpha=np.abs(a-b)[:,:,None]
            color=np.array(A).astype(float)[:,:,:3]*.77
            pixels=g*color+(1-g)*BG
            pixels=mix(pixels,np.where((a>b)[:,:,None],[255,138,67],[68,218,245]),np.minimum(1,alpha*1.8))
            pair.paste(Image.fromarray(pixels.astype('uint8')),(k*400,106+row*467))
            samples.append(float(np.sum(g)/np.maximum(a,b).sum()))
        label(pair,200+k*400,83,n,17,MUTE,'mm')
    label(pair,16,131,'Source',16,PAPER)
    label(pair,16,596,'Revised',16,PAPER)
    pair.save('tmp/overlay.png')
    # Coverage intersection / union across all 84 front projections.
    totals=np.zeros(3)
    for n in farset:
        data=near.solve(n)
        for i in selection(n):
            # 1080 px tall camera, 55 degree vertical field.
            masks=[]
            for m in [near,old,far]:
                im=m.shot(m.deform(data[i]),168,168,(65,0,850),168*(2*12000*math.tan(math.radians(27.5))/1080),dist=12000,ss=4,bg=None)
                masks.append(np.array(im.getchannel(3),float))
            a,b,c=masks
            totals[:2]+=[np.minimum(a,x).sum()/np.maximum(a,x).sum() for x in [b,c]]
            totals[2]+=1
    print('12m',samples,totals[:2]/totals[2],flush=True)
    return totals[:2]/totals[2]
if __name__=='__main__':
    m=Model('out/sw-moves-guide.glb')
    if 'overlay' in sys.argv:overlay(m,Model('out/sw-guide-far.glb'))
    else:render_all(m);summary()
