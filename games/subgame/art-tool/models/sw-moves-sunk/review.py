"""Independent animation player and unlit contact sheets. No Blender import."""
from packet import *
import io
from PIL import Image,ImageDraw,ImageFont
from raster import project,render
from functools import lru_cache
from inspect_asset import blender,rotation,mat
test=sys.argv[1] if len(sys.argv)>1 else '4'
ref,raw=parse(here/'refs/sw-sunk.glb')
g,data=parse(out/'sw-moves-sunk.glb')
models=unpack(g,data)
tex=np.asarray(Image.open(io.BytesIO(view(g,data,g['images'][0]['bufferView']))).convert('L')).astype(float)
joints=g['skins'][0]['joints'];names=[g['nodes'][j]['name'] for j in joints]
ib=access(g,data,g['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
tracks={name:{(j,p):x.astype(float) for j,p,t,x in channels(g,data,name)} for name in lengths}
def play(key,t):
    nodes=[dict(q) for q in g['nodes']]
    if key:
        for (i,p),x in tracks[key].items():
            j=int(t);x1=x[j];x2=x[min(j+1,len(x)-1)]
            if p=='rotation' and x1@x2<.9995:
                a=np.arccos(np.clip(x1@x2,-1,1));w=t-j
                nodes[i][p]=(x1*np.sin(a*(1-w))+x2*np.sin(a*w))/np.sin(a)
            else:nodes[i][p]=mix(x1,x2,t-j)
    glob={}
    def walk(i,parent):
        glob[i]=parent@mat(nodes[i])
        for j in nodes[i].get('children',[]):walk(j,glob[i])
    for j in g['scenes'][0]['nodes']:walk(j,np.eye(4))
    world=np.array([glob[i] for i in joints]);T=(world@ib)[:,:3]
    P={}
    for n,m in models.items():
        A=(m.W@T.reshape(len(T),12)).reshape(-1,3,4)
        P[n]=blender(A[:,:,3]+np.einsum('ijk,ik->ij',A[:,:,:3],m.orig))
    return P,dict(zip(names,blender(world[:,:3,3])))
def renderframe(P,w,h,ppm,center,az,el,bg=101,black=False,aa=2,show='wave wake body',ground=-.000005,dist=0):
    return Image.fromarray(render([(models[n],P[n]) for n in show.split()],tex if not black else np.full_like(tex,9),w,h,ppm,center,az,el,bg=bg,ground=ground,dist=dist,aa=aa))
@lru_cache(None)
def font(size,style='sc'):
    return ImageFont.truetype('/System/Library/Fonts/'+{'sc':'Avenir Next.ttc','classic':'Supplemental/Baskerville.ttc','numbers':'Menlo.ttc'}[style],size,index=0)
def text(im,x,y,s,size=16,fill=242,anchor='lm',style='sc'):
    ImageDraw.Draw(im).text((x,y),s,font=font(size,style),fill=fill,anchor=anchor)
def hero(im,ppm,y,z,el,offset=2.5,front=5,dist=0,color=57):
    # Human reference, 1.8 high, .60 wide. Drawn in projection.
    outline=[(0,1.80),(.076,1.766),(.1,1.676),(.081,1.593),(.055,1.565),(.063,1.51),(.216,1.46),(.252,1.409),(.269,1.215),(.30,.899),(.296,.799),(.26,.813),(.217,.928),(.19,1.167),(.162,1.036),(.182,.856),(.157,.486),(.17,.087),(.219,.038),(.217,0),(.096,0),(.062,.49),(0,.815)]
    xyz=np.array([(x,-offset,h) for x,h in outline+[(-x,h) for x,h in outline[::-1]]])
    xy=project(xyz,(0,y,z),front,el,*im.size,ppm,dist)[:,:2]
    ImageDraw.Draw(im).polygon([tuple(q) for q in xy],fill=color)
dims={'hauled':(.35,.36,2.75),'open':(-.16,.36,2.6),'killed':(-.17,.26,2.48),'rise':(-.13,.26,2.48),'peep':(-.47,.077,1.21),
        'reach':(0,.204,1.98),'pull':(.016,.244,1.86),'hurt':(.0,.22,1.67),'die':(0,.233,1.42)}
def filmstrips():
    films=np.load(tmp/('films'+test+'.npz'))
    for h0 in (0,3,6):
        plate=Image.new('L',(2040,3*406),33)
        for j,name in enumerate(list(lengths)[h0:h0+3]):
            y,z,span=dims[name];ty=406*j
            F=films[name]
            text(plate,12,ty+16,name.upper(),16)
            for i,t in enumerate(np.rint(np.linspace(0,lengths[name],12)).astype(int)):
                text(plate,170*i+158,ty+17,str(t),13,208,'rm','numbers')
                for m in range(3):
                    frame=Image.fromarray(F[m,i])
                    if m==2:hero(frame,226/span,y,z,38)
                    plate.paste(frame.resize((169,123),Image.Resampling.LANCZOS),(170*i,31+j*406+m*124))
        plate.save(tmp/('take'+test+'-'+str(h0)+'.png'))
    plate=Image.new('L',(1620,610),38)
    for i,(name,t) in enumerate([('reach',12),('pull',11)]):
        p,_=play(name,t)
        for j,side in enumerate([False,True]):
            q=renderframe(p,810,271,335,(0,0,.307),0,32 if side else 8,bg=229,black=True,show='body',dist=6)
            if side:
                ImageDraw.Draw(q).rectangle((405-151,0,405+151,271),fill=153)
            plate.paste(q,(810*i,34+274*j))
        text(plate,i*810+17,19,name.upper()+'   /   HELD WARNING',16)
    plate.save(tmp/('warnings'+test+'.png'))
if __name__=='__main__':filmstrips()
