from PIL import Image,ImageDraw
from reader import *
d=File('out/sw-moves-hands.glb')
W,H=420,462
for key in ['strips','fit']:
    im=Image.open('tmp/'+key+'.png').convert('RGBA')
    base=Image.new('RGB',im.size,'#233443');base.paste(im,(0,0),im.getchannel('A'))
    if key=='strips':
        for j,(n,(ts,_)) in enumerate(d.clips.items()):
            strip=base.crop((0,H*4*j,12*W,H*4*(j+1)))
            dr=ImageDraw.Draw(strip)
            tracks={}
            for i in range(12):
                for r,(az,el,cx) in enumerate([(-90,2,.405),(0,2,0),(-138,9,.16),(-39,6,.235)]):
                    mat=yaw(az)@pitch(el)
                    def project(t):
                        tip=d.pose(n,t).tip()@mat
                        return ((i+.5)*W+216*(tip[0]-cx),(r+.5)*H-216*(tip[2]-.94))
                    if i==0: path=[project(t) for t in np.linspace(0,ts[-1],60)]
                    else: path=[(x+W,y) for x,y in tracks[r]]
                    tracks[r]=path
                    x,y=project(i*ts[-1]/11)
                    dr.line(path,'#63798b',2);dr.ellipse((x-4,y-4,x+4,y+4),'#f6ae69')
            strip.resize((2400,880),Image.Resampling.LANCZOS).save('tmp/view-'+n+'.png')
    else:base.resize((2016,739),Image.Resampling.LANCZOS).save('tmp/view-fit.png')
