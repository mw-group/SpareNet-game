from verify import *
def review(test=False):
    a=Actor()
    if test:
        tex=np.array(Image.open('tmp/ink.jpg').convert('L'))
        a.tex=tex
    im=Image.new('L',(2000,2240),145)
    m=model()
    def show(id,act,time,dir,up,bg=145):
        p=a.skin(act,time) if act in lengths else m.deformed(pose(act,time))[a.ids]
        review=render(p,a.f,a.uv,a.tex,(500,730),dir,up,bg=bg)
        im.paste(review,(id%4*500,id//4*741))
    show(0,'clings',0,-Z,-Y,224)
    show(1,'clings',0,Z,-Y,12)
    show(2,'turn',0,-Z-.48*Y,-Y)
    show(3,'hang',0,-Y,Z)
    show(4,'clasps',0,-Y,Z,175)
    show(5,'clasps',0,Y-.34*X,Z,175)
    show(6,'clasps',0,X,Z,175)
    show(7,'hug',0,-Y+.43*X,Z)
    show(8,'crawls',0,-Z+.32*X-.5*Y,-Y,25)
    show(9,'crawls',6,-Z,-Y,25)
    show(10,'clings',74,-Z+X*.7-.94*Y,-Y,229)
    show(11,'clings',35,-Z-1.3*X-.74*Y,-Y,229)
    im.save('tmp/page.png')
    p=a.skin('clasps',0)[a.uni]
    for g in np.unique(m.region):
        v=p[m.region==g];print(g,np.round(np.abs(v[:,:2]).max(axis=1).min(),4))
if __name__=='__main__':
    import sys
    review(len(sys.argv)>1)
