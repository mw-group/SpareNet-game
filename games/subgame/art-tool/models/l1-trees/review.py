"""Use the same camera transform for each LOD (never fit the models independently)."""
from math import cos,sin,radians,tan
from PIL import Image,ImageDraw,ImageFont
import numpy as np
import proof,sculpt
from measure import read
cream='#fff6e7'
ink='#365945'
def load(name,folder='out'):
    p,t,g,buf=read(folder+'/'+name+'.glb')
    a=g['meshes'][0]['primitives'][0]['attributes']
    s=sculpt.Model(name)
    s.p=p
    s.f=t
    s.uv=buf(a['TEXCOORD_0'])[t]
    s.uv[:,:,1]=1-s.uv[:,:,1]
    return s
def label(img,xy,text,size=18,fill=ink,anchor='lm'):
    ImageDraw.Draw(img).text(xy,text,fill,font=ImageFont.load_default(size=size),anchor=anchor)
def shrub(s=None,save='revision/shrub.png'):
    s=s or sculpt.build('bush')
    tile=344
    img=Image.new('RGB',(tile*4,1360),cream)
    label(img,(22,29),'FLOWERING BUSH     /     Eight silhouettes and the painted surface',23)
    for j in range(8):
        a=j*45
        x,y=tile*(j%4),645*(j//4)+62
        for row,tilt in enumerate([9,19]):
            pic=proof.draw(s,a,tile-14,tilt,ss=3)
            pic=pic.crop(pic.getbbox())
            if not row:
                black=Image.new('RGBA',pic.size,'black')
                black.putalpha(pic.getchannel('A'))
                pic=black
            img.paste(pic,(x+(tile-pic.width)//2,y+276+row*329-pic.height),pic)
        label(img,(x+tile//2,y+302),str(a)+'°',16,anchor='mm')
    img.save(save)
def scale():
    # Small-angle scale at 60 m with the camera at player eye level.
    return 960/(120*tan(radians(55/2)))
def proj(s,ang):
    a=radians(ang)
    p=np.array(s.p)
    z=1.55
    x,y,h=p.T
    dist=60+x*sin(a)+y*cos(a)
    q=np.stack([(x*cos(a)-y*sin(a))*60/dist,dist-60,z+(h-z)*60/dist],1)
    m=sculpt.Model(s.name)
    m.p=q;m.uv=s.uv;m.f=s.f
    return m
def mask(s,ang,ss=6):
    m=proj(s,ang)
    return proof.draw(m,0,132,0,ss,scale(),pivot=[0,-3.62,0])
def score(n,f):
    a=np.float64(n.getchannel('A'))/255;b=np.float64(f.getchannel('A'))/255
    c=np.minimum(a,b);na=a-c;fa=b-c
    pic=np.stack([c*37+na*237+fa*10,c*57+na*90+fa*173,c*49+na*29+fa*215],2)
    pic+=(1.-(a+b-c))[:,:,None]*np.array([255,246,231])
    return Image.fromarray(np.uint8(np.clip(pic,0,255))),c.sum()/(a+b-c).sum()
def pine(f=None,save='revision/steps.png'):
    near=load('pine')
    orig=sculpt.Model('pine-far')
    with np.load('revision/previous-pine.npz') as old:
        orig.p,orig.uv,orig.f=old['p'],old['uv'],old['f']
    f=f or sculpt.build('pine-far')
    dst=Image.new('RGB',(1392,1060),cream)
    label(dst,(30,36),'MOUNTAIN PINE     /     Silhouette comparison at 60 m',25)
    label(dst,(1364,36),'960 px high    /    55° vertical field of view    /    1.55 m eye height',17,anchor='rm')
    label(dst,(30,81),'Shared silhouette',17,'#253931')
    label(dst,(204,81),'Near only',17,'#dd5418')
    label(dst,(325,81),'Far only',17,'#0985aa')
    label(dst,(1364,81),'Overlap measures the shared area as a percentage of the combined area.',16,anchor='rm')
    dr=ImageDraw.Draw(dst)
    dr.line((30,109,1362,109),fill='#c99448',width=2)
    for j,h in enumerate(['Near','Far','Old overlay','New overlay']):
        label(dst,(126+133*j,148),h,17,anchor='mm')
    label(dst,(785,148),'Before and after   /   150%',17,anchor='mm')
    label(dst,(1183,148),'Diagonals   /   150%',17,anchor='mm')
    means=[]
    for i,ang in enumerate([0,90,180,270]):
        y=283+i*217
        label(dst,(22,y),str(ang)+'°',17)
        for a in [ang,ang+45]:
            n,o,b=[mask(s,a) for s in (near,orig,f)]
            p1,q1=score(n,o);p2,q2=score(n,b)
            means.append([q1,q2])
            print(a,'overlap before/after',round(q1*100,2),round(q2*100,2))
            if a==ang:
                for j,pic in enumerate([n,b,p1,p2]):
                    x=126+133*j
                    dst.paste(pic,(x-66,y-66),pic if j<2 else None)
                    if j>=2:label(dst,(x,y+80),'%.1f%%'%(100*(q1,q2)[j-2]),16,anchor='mm')
                positions=[704,866]
            else:
                positions=[1098,1268]
                label(dst,(962,y),str(a)+'°',17)
            for x,im in zip(positions,[p1,p2]):
                zoom=im.crop((34,4,98,128)).resize((96,186),Image.Resampling.NEAREST)
                dst.paste(zoom,(x-48,y-93))
        if i<3:dr.line((30,y+108,1362,y+108),fill='#e1c8a7')
    print('four cardinal views',np.mean(means[::2],axis=0))
    print('eight views',np.mean(means,axis=0))
    dst.save(save)
if __name__=='__main__':
    import sys
    if 'bush' in sys.argv: shrub(load('bush') if 'out' in sys.argv else None)
    if 'pine' in sys.argv: pine(load('pine-far') if 'out' in sys.argv else None)
