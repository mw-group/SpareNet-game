"""Bake the two ink paintings into the shared atlas. Coordinates are upper-left pixels."""
import numpy as np

# Sector is a planar projection. One repeat is 45 degrees, not a flattened trapezoid.
X,Y,U,V=512.,1011.,8.9,6.24
lip=(12,12,1012,74)
house=(12,785,318,910)
shade=(12,928,318,1012)
longhouse=(12,660,264,764)
rail=(12,550,200,638)
step=(12,427,129,530)
wood=(12,284,51,406)
link=(879,462,1010,740)
bar=(808,582,858,740)
metal=(968,314,1010,441)
cap=(760,761,1010,1011)
turn=(677,838,737,1011)
pair=(625,904,656,1011)
shank=(747,650,784,742)

def sample(img,x,y):
    x,y=np.broadcast_arrays(x,y)
    x=np.clip(x,0,img.shape[1]-1.001)
    y=np.clip(y,0,img.shape[0]-1.001)
    i=x.astype('i'); j=y.astype('i')
    a=x-i; b=y-j
    return (1-b)*((1-a)*img[j,i]+a*img[j,i+1])+b*((1-a)*img[j+1,i]+a*img[j+1,i+1])

def sat(a):return np.clip(a,0,1)
def smooth(x):
    x=sat(x)
    return x*x*(3-2*x)
def gauss(x): return np.exp(-x*x)
def fade(a,b,t):return a+(b-a)*sat(t)
def fold(a):return 1-np.abs(a%2-1)
def key(u,*pairs):
    return np.interp(u,*zip(*pairs))

def bake(body,trim):
    brush=body[:,:,:3] @ np.array([.24,.67,.09],np.float32)
    parts=trim[:,:,:3] @ np.array([.24,.67,.09],np.float32)
    def paint(s,t):return sample(brush,fold(s)*(brush.shape[1]-1),fold(t)*(brush.shape[0]-1))
    def cut(x,y):return sample(parts,x,y)
    def blade(x,y):return cut(5+870*fold(x),493+108*sat(y))
    def old(x,y):return cut(913+847*fold(x),495+105*sat(y))
    j,i=np.mgrid[.5:1024,.5:1024].astype('f')
    dx=(i-X)/U
    dy=(Y-j)/V
    r=np.hypot(dx,dy)
    a=np.arctan2(dx,dy)/(.25*np.pi)+.5
    t=1-(r-13)/134
    f=fold(a)
    # Uneven wash from different-width pulls of the same loaded brush.
    grit=paint(f*3.3+.05,t*2.4+.55)
    grit2=paint(t*2+.24,f*3+.11)
    d=(grit-76)*.000085+(grit2-78)*.00008
    scuff=paint(.87-f*1.54+.026*t-.007*np.sin(23*t),.88-t*.87)
    wash=paint(.63*f+.06+.05*t,t*.71+.12)
    # Soft horizontal drags across the vertical bristles. Hold back the
    # brightest wash at both mirror lines.
    # Keep the large sweeps legible after the paper wash.
    k2=paint(.054+.932*f+.085*(t-.42)+.007*np.sin(t*21)+d*.4,
             .5+(t-.47)*1.28+(grit2-88)*.00027)
    bristle=paint(f*1.36+.058*t+.012*np.sin(t*14)+d,t+.01)
    drag=paint(1.32*f-.17+.44*t,1.54*t+.12)
    b=.56*k2+.165*bristle+.1*scuff+.085*drag+.09*wash
    feather=smooth(np.minimum(f,1-f)/.145)
    b=fade(.46*b+.27*paint(.51+.43*f,t*.96+.02)+.27*wash,b,feather)
    lum=27+(b-25)*.97+.088*(grit-70)+.082*(grit2-60)
    # Glancing light dies suddenly beneath the rolled rim. The centre picks up
    # reflected skylight, except where the boss occludes it.
    lum+=key(r,(0,-9),(14,-10),(19,2),(39,12),(58,9),(83,-6),(104,3),(125,-4),(146,-19))
    lum=fade(lum,29+(grit-54)*.05, .75*smooth((r-134)/11))
    lum=fade(lum,27+(grit-50)*.05,.88*smooth((19-r)/4.5))
    # Chased grooves, bright on the inner return. Warp and break the leaf
    # using scanned strokes so the two edges don't have a constant width.
    for rad,width,amount in [(43,1.25,.95),(46,1.0,.31),(79,1.38,.96),(134,1.45,.3)]:
        q=(r-rad+(.09*np.sin(f*34+rad)+.002*(grit-77)+.001*(grit2-88)))/width
        weight=sat((grit2*.009+grit*.007)-.15)*sat(1.40-.006*k2)
        lum=fade(lum,28,amount*sat(1.65-2.15*abs(q))*weight)
        lum=fade(lum,142+grit*.44,amount*sat(1.65-3.5*abs(q+.56))*weight)
        lum+=amount*gauss((q-1.0)/.34)*weight*18
    # Preserve a dark rolled-under edge even with minification.
    lum=fade(lum,28+.03*grit,smooth((r-141)/3))
    # The worn return of the lip is visible even where the lip wall is
    # foreshortened to nothing. Follow the lower polygonal boundary.
    chord=r*np.cos(((a*.25*np.pi)%(np.pi/16))-np.pi/32)
    under=146*np.cos(np.pi/32)-chord
    bruise=cut(3+f*1767,299+166*sat(.86-.37*under))
    lum=fade(lum,32+.64*bruise,smooth((2.58-under+.002*grit)/.55)*smooth((under-.17)/.5))
    lum=fade(47,lum,smooth((r-4)/6))
    # Only the distant version uses the tip of this sector.
    lum=fade(lum,33+.18*grit+12*gauss((r-9)/3)+52*gauss((r-11.5)/1.15),smooth((13-r)/1.75))
    art=np.clip(lum,27.5,211)
    def put(rect,fn,margin=9):
        x,y,X,Y=rect
        s=np.s_[max(0,y-margin):Y+margin,max(0,x-margin):X+margin]
        u=sat((i[s]-x)/(X-x));v=sat((j[s]-y)/(Y-y))
        art[s]=fn(u,v)
    def lip_paint(u,v):
        roll=key(v,(0,0),(.08,.055),(.22,.20),(.8,.855),(1,1))
        p=cut(2+1767*u,299+167*roll)
        # Add a broken reflector on the low edge of the roll.
        p=fade(p,cut(35+1684*u,302+19*u),gauss((v-.834)/.049)*sat((p-55)/101))
        return p*1.055+3
    put(lip,lip_paint)
    def facade(u,v,num):
        x0,x1,y0,y1=[(32,542,43,270),(609,1239,36,270),(1310,1743,46,270)][num]
        # Keep the dark coping line and brighten the plaster.
        p=cut(x0+(x1-x0)*u,y0+(y1-y0)*v)
        p=fade(p,36,sat(1-v*36))
        p=fade(p,44,sat(1-np.minimum(u,1-u)*55))
        p=fade(p,49,smooth((v-.87)/.17)*.46)
        return p*(.71 if num==2 else 1.017)
    put(house,lambda u,v:facade(u,v,0))
    put(longhouse,lambda u,v:facade(u,v,1))
    put(shade,lambda u,v:facade(u,v,2))
    put(rail,lambda u,v:cut(9+1115*u,626+211*v)*1.12)
    put(step,lambda u,v:cut(1457+(u-.5)*(495+100*v),627+240*v))
    put(wood,lambda u,v:old(v,u))
    put(bar,lambda u,v:blade(v,u)*(.76+.12*paint(u,v)/140))
    put(metal,lambda u,v:blade(.95-.9*v,.12+.84*u)*.61)
    def clasp(u,v):
        x=2*u-1;y=2*v-1
        # Wrapped brush print of a short shank of forged iron.
        z=np.hypot(x/.727,np.maximum(0,np.abs(y)-.31)/.537)
        theta=np.arctan2(y,x)/(np.pi*2)
        steel=blade(theta*1.8+.2,(z-.58)/.91)
        steel=steel*(.8+.26*x-.24*y)
        steel=fade(steel,83+.32*paint(u,v),smooth((.68-z)/.20))
        steel=fade(steel,29,smooth((z-1.16)/.29))
        steel=fade(steel,blade(v*.45,.5+x*1.44)*.71,
            smooth((.44-abs(x))/.125)*smooth((abs(y)-.23)/.17)*smooth((1.17-y)/.29))
        return steel*1.11
    def shank_paint(u,v):
        # The side of a link, bitten into by its neighbour.
        p=blade(v,.93*u+.025)
        q=paint(u,v)
        p=fade(p,36+.11*q,smooth((v-.64+.09*u)/.32))
        p=fade(p,31+.07*q,gauss((v-.07-.18*(u-.5)**2)/.052))
        p+=gauss((v-.152-.18*(u-.5)**2)/.042)*(.33*q+12)
        return .77*p+.09*q
    put(shank,shank_paint)
    put(link,clasp)
    put(pair,lambda u,v:clasp(u,fold(v*2)))
    def boss(u,v):
        rad=np.hypot(u-.5,v-.5)*2
        p=paint(u,v)
        scuff=paint(v*1.6,u*1.6)
        p=30+.23*p+.13*scuff
        p=fade(p,28,.87*smooth((.58-rad)/.19))
        p=fade(p,29,gauss((rad-.78)/.035))
        p=fade(p,88+.71*scuff,gauss((rad-.829)/.024))
        return fade(p,27,.80*smooth((rad-.875)/.07))
    put(cap,boss)
    def lathe(u,v):
        p=old(v,u)
        p=fade(p,blade(.82,u),sat(gauss((v-.15)*17)+gauss((v-.84)*16)))
        return p*key(v,(0,.5),(.13,1.27),(.2,.54),(.24,1.1),(.7,.92),(.76,.36),(.84,1.3),(1,.44))
    put(turn,lathe)
    # Slightly warm neutral ink, no cold channels. Values in display sRGB.
    g=np.clip(art,27,243)
    delta=np.interp(g,[27,57,136,218,247],[1.9,3.8,6.5,7.0,4])
    return np.clip(np.stack((g+delta,g,g-delta*1.12),-1),0,255).astype('uint8')

if __name__=='__main__':
    from PIL import Image
    def read(s):return np.array(Image.open('art/'+s+'.jpg'),np.float32)
    Image.fromarray(bake(read('body'),read('trim'))).save('tmp/atlas.jpg',quality=96,subsampling=0)
