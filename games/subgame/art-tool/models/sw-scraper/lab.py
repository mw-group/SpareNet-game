from motion import *
from survey import hits,describe,Counter
from proof import render
from PIL import Image
from types import SimpleNamespace
def dress(o,f):
    return SimpleNamespace(p=f.skin(o),f=o.f,uv=o.uv)
def test(a,b,f):
    pa=f.skin(a);pb=f.skin(b)
    own=hits(pa,a.f)
    cross=hits(pa,a.f,pb,b.f)
    return Counter((str(a.zone[i]),str(a.zone[j])) for i,j in own), Counter(str(a.zone[i]) for i,j in cross)
def strip(objs):
    a,b,c=objs
    tex=np.asarray(Image.open("tmp/wash.jpg"))
    img=Image.new('RGB',(1800,6*320),(171,166,161))
    for i,(name,N) in enumerate(lengths.items()):
        err=Counter();peak={};own=Counter();cross=Counter();zmin=[];clash=[]
        for t in times(name):
            f=evaluate(name,t)
            for n,v in f.errors.items():
                if v:
                    err[n]+=1;peak[n]=max(peak.get(n,0),v)
            p=f.skin(a)
            zmin.append(p[:,2].min())
        for j in range(12):
            f=evaluate(name,j*N/12)
            body=dress(a,f);pack=dress(b,f)
            x,y=test(a,b,f);own+=x;cross+=y
            if x:clash.append((j,x))
            p=render([body,pack],tex,38 if j<6 else 83,6,300,320,ss=1)
            img.paste(p,(300*(j%6),320*(2*i+j//6)),p)
        print(name,err,peak,own,cross,'zmin',round(min(zmin),1),'clash',clash)
    img.save('tmp/moves.png')
if __name__=='__main__':strip(allskins())
def stress(objs):
    a,b,c=objs
    tex=np.asarray(Image.open("tmp/wash.jpg"))
    sheet=Image.new('RGB',(1650,1440),(165,160,154))
    for i,(name,f,angle) in enumerate(extremes(objs)):
        print(name,test(a,b,f),f.errors,'tip',f.pt('bladeL',bones['bladeL'][2]).round(),'min',f.skin(a)[:,2].min().round())
        for j,ang in enumerate([angle,angle-90]):
            p=render([dress(a,f),dress(b,f)],tex,ang,7,550,360,ss=1)
            sheet.paste(p,(550*(i%3),360*(2*(i//3)+j)),p)
    sheet.save('tmp/hard.png')
