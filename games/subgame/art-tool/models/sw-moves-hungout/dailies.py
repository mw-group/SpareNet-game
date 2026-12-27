"""Three views of all the takes, evaluated by interpolating the binary at equal times."""
from review import *
from player import output
from PIL import ImageDraw
def guide(pic,w,h,scale,x0,y0,a,e,d):
    # 1.8 m scale reference, 2.5 m in front of the wash, viewed over its shoulder.
    outline=np.array([[0,1.80],[.055,1.79],[.084,1.75],[.09,1.68],[.074,1.62],[.049,1.58],[.055,1.56],[.18,1.52],[.235,1.48],[.255,1.38],[.268,1.24],[.30,.93],[.26,.89],[.22,1.08],[.18,1.26],[.16,1.18],[.19,.93],[.13,.45],[.13,.10],[.17,0],[.05,0],[.032,.56],[0,.8]])
    contour=np.r_[outline,outline[-2::-1]*[-1,1]]
    points=np.column_stack((contour[:,0],np.full(len(contour),-2.50),contour[:,1]))
    p=project(points,a,e,distance=d)[:,:2]*scale+[w/2,h/2]
    cover=Image.new('L',(w*3,h*3),0)
    dr=ImageDraw.Draw(cover)
    pts=list(map(tuple,np.round(p*3).astype(int)))
    dr.polygon(pts,50);dr.line(pts,210,width=3)
    pic.paste(48,(x0,y0),cover.resize((w,h),Image.Resampling.LANCZOS))
if __name__=='__main__':
    pl=File(output)
    ink(pl,[pl.sample(n,np.array([t/30]))[0][0] for n,t in [('notice',0),('drop',20),('slap',12)]],'c')
    for n in lengths:
        ts=np.linspace(0,lengths[n]/30,12)
        V=pl.sample(n,ts)[0]
        w=240;h=352
        rows=((0,0,0),(90,0,0),(9,16,6))
        film(n,V,pl,'c',ss=2,size=w,rows=rows)
        pic=Image.open('tmp/c'+n+'.png').copy();h=pic.height//3
        a,e,d=rows[2]
        P=project(V,a,e,distance=d)
        zoom=min((h-17)/2.6,(w-6)/(2*abs(P[:,:,0]).max()),(h-18)/(2*abs(P[:,:,1]).max()))
        for i in range(12):guide(pic,w,h,zoom,i*w,2*h,a,e,d)
        pic.save('tmp/c'+n+'.png')
        print(n,flush=True)
