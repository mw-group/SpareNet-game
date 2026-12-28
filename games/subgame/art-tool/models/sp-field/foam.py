import numpy as np
from numpy import sin,cos,maximum,minimum,exp
from terrain import bell,s,sat,radius
def shore(t,r):
    dt=np.pi/28
    a=np.arange(56)*dt
    u=(t.astype('d')/dt)%56
    k=np.floor(u).astype(int)%56
    beta=(u-np.floor(u))*dt
    return (r-sin(dt)/(sin(dt-beta)/radius(a)[k]+sin(beta)/radius(a)[(k+1)%56])).astype('f')

def ruffle(t,d):
    # A drift of scalloped snow turns over just at the waterline
    sun=.8*cos(t)+.6*sin(t)
    arg=16*t+.54*sin(5*t+.34)+1.18*d
    puff=cos(arg)+.43*cos(11*t+.56+1.58*d)
    size=.326+.022*puff+.026*cos(6*t-.33)
    u=d/size
    gl=.009+.236*bell((u-.89+.49*sun)/1.16)+.076*sun
    gl+=.089*puff-.119*sin(arg)*sin(t-.66)
    gl-=(.222+.105*sun)*s((u-1.12-.274*puff)/1.24)
    gl-=(.297-.209*sun)*s((.51-u)/.95)
    return gl,s((3.18-u)/1.934),puff

def tonal(a):
    # Rose bounce in the shade, through a peach half-tone to clotted cream.
    # This also paints the very last few centimetres of snow on the ice UV.
    from paint import ramp
    return ramp(a,[
        (-1.,[155,132,185]),(-.64,[182,161,209]),(-.4,[200,179,224]),
        (-.26,[216,190,228]),(-.146,[234,197,223]),(-.052,[249,203,214]),
        (.032,[255,207,198]),(.14,[255,212,185]),(.29,[255,226,190]),
        (.46,[255,243,211]),(.66,[255,251,225]),(.92,[255,254,235])])
