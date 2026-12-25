from render import *
from choreography import *
def grid(name,ts=None,views=(0,90,(.68,-5,3.25)),w=250,h=227,span=None,centre=None,path=None,aa=2):
    if ts is None:ts=np.linspace(0,clips[name],12)
    if span==None:span=dict(bellyfall=7.5,notice=6.9,armsweep=6.8,armback=6.8,gulp=6.8,stamp=6.4).get(name,5.3)
    if centre==None:centre=(0,-.61,3.23 if name=='bellyfall' else 2.04)
    im=Image.new('RGB',(w*len(ts),h*len(views)),'#e9e6dc'); d=ImageDraw.Draw(im)
    for i,t in enumerate(ts):
        f=sample(name,t)
        m=int(name=='retch' and t>=78)
        p=deform(f,m)
        for j,a in enumerate(views):
            el=0
            if type(a)==tuple and len(a)==2:a,el=a
            args=dict(angle=a,el=el,span=span,centre=centre)
            if type(a)==tuple:args.update(span=span*1.28)
            paste(im,render(p,m,w,h,aa,**args),i*w,j*h)
            d.text((i*w+3,j*h+3),'%g'%round(t,1),fill='#454034',font=ImageFont.load_default(14))
            d.line((i*w,0,i*w,im.height),fill='#c5c1b7')
            if j<2 and el==0:
                z=round(h*(.5+centre[-1]/span))
                d.line((i*w,z+j*h,i*w+w,z+j*h),fill='#bbb9ac')
    im.save('tmp/'+(path or name)+'.png')
if __name__=='__main__':
    for n in sys.argv[1:]:grid(n)
