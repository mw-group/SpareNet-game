"""Colour layers in the local frames of the comb, hair and garments."""
import numpy as np
from math import pi
from motion import base,vec

def clip(q):return np.clip(q,0,1)
def tint(a,b,q):return a+(b-a)*clip(q)

def wet_paper(s):
    # Diffusion inside a single pool of diluted ink. Keep a little of the
    # tooth and the brush end in the original swatch on top of the wash.
    a=s[:624,:624].copy()
    for r in (12,17):
        for axis in [0,1]:
            A=a.swapaxes(axis,0)
            c=np.pad(A,((r+1,r),(0,0)),mode='reflect').cumsum(axis=0)
            a=((c[2*r+1:]-c[:-2*r-1])/(2*r+1)).swapaxes(axis,0)
    return a*.39+s[:624,:624]*.61

def fibres(t,h):
    # Clumps divide into a few tapered strands of different lengths.
    k=t+0.19*np.sin(2.05*t+h*.7)+.09*np.sin(3.1*t-h*.38)
    a=np.sin(h*2.7+.75*t+.8*np.cos(t*3+h))
    broad=7*np.cos(t)+4*np.sin(t*2.1+.4)
    dry=clip((np.cos(4*k+h*.35)-.58)*3)*clip(a*1.5+.38)
    fine=clip((np.sin(6.9*k+.23*h+1.1)-.83)*8)*clip(.6-a)
    groove=clip((np.sin(2.38*t+.58*h)-.47)*2.5)
    return broad+dry*24+fine*13-groove*6

def dark_hair(key,u,v,x,y,z,original,swatch,grain,l,paper):
    a,b,c=((np.stack([x,y,z],1)-base['face'][:3,3]-vec(-2,-9,-9))@base['face'][:3,:3]).T
    line=0.
    if key.startswith('lock'):
        q=int(key[-1])
        phase=2*pi*(3*u+.14*np.sin(5*v+q)+.14*v)
        texture=fibres(phase,2*v+q)
        deep=clip(.4+v*4)*clip(1.6-v*1.5)
        hair=10+deep*(6+texture*1.21+8*l+54*np.tanh(swatch/130))
    elif key.startswith('bun'):
        # Winding runs around the knot, with slight irregularity at each turn.
        phase=2*pi*(4.2*v+.9*u+.2*np.sin(2*pi*u+2*v)+.09*np.cos(4*pi*u-4*v))
        deep=clip((1.06-v)*4.5)*clip((v+.03)*4)
        hair=10+(9+fibres(phase,u*6)*1.25+7*l+37*np.tanh(swatch/112))*deep
        if key=='bun_b':return 12+.13*swatch
        center=.59+.32*(u-.68)+.007*np.sin(30*u)
        rise=clip((u-.50)/.126)*clip((.937-u)/.154)
        fray=.85+.14*np.sin(u*90)+.12*np.sin(196*u)+.004*grain
        line=clip((.027*fray-abs(v-center))/.012)*rise
    else:
        # Sweep from the temples into the knot. The same head-space field
        # continues across the sides and crown of the portrait UV island.
        arc=np.arctan2(a, .65*(c-86)-.77*(b-9))
        d=(b*.65+c*.76)/56
        twist=arc+(.21*np.sin(d*1.48+arc)+.16*d+.04*np.sin(arc*5+d))
        t=11*twist
        # Let the reference brush follow the updo instead of spanning it.
        px=abs((twist*(2/pi)+1.17)%2-1)
        py=clip(d*.229+.12)
        stroke=paper[(1230-585*py).astype(int),(12+374*px+222*py).astype(int)]
        lock_tone=clip((stroke-19)/136)
        sweep=clip(.52+.55*np.sin(t*.62+d*2+.3*np.cos(t*1.5)))
        hair=20+7*l+fibres(t,d)*.71+lock_tone*39+sweep**3*12+grain*.31
        hair*=.73+.27*clip((c+12)/66)
        hair*=1-.35*clip((b-56)/39)*clip((c-93)/46)
        # Transition from the portrait above the hairline and behind the ears.
        border=147-.0092*a*a+3*np.sin(.117*a)
        behind=clip((b-6)/18)*clip((c+3)/14)
        coverage=np.maximum(clip((c-border)/15),behind)
        if key=='top':coverage=1.
        if key=='hair':
            temples=clip((c-70-.17*b)/17)*clip((-b+18)/30)
            coverage=np.maximum(coverage,temples)
        hair=tint(original,hair,coverage)
        # A single dry stroke following the upper turn of the crown.
        path=[(-83,5,136),(-83,-2,157),(-77,-12,163),(-62,-18,177),
              (-44,-18,184),(-33,-19,186),(-19,-27,187),(2,-30,187),(22,-25,187)]
        points=np.stack([a,b,c],1)
        dist=np.full_like(a,100.)
        for start,end in zip(path,path[1:]):
            tangent=np.subtract(end,start)
            residual=points-start
            f=clip((residual@tangent)/np.dot(tangent,tangent))
            dist=np.minimum(dist,np.linalg.norm(residual-f[:,None]*tangent,axis=1))
        w=3.8+.54*np.sin(.19*a+.1*c)+.4*np.sin(b*.52)+grain*.035
        taper=clip((18-a)/56)*clip((c-143)/25)
        line=clip((w-dist)/2.6)*taper*(.83+.21*np.sin(.42*a+.27*c)+.10*np.cos(.21*c))
    return tint(np.maximum(hair,8),221+grain*.36,line*.97)

def cloth_edge(k,u,v,p,dist,ink,grain,brush):
    x,y,z=p.T
    # Reserve paper for a sliver on the crest. A normal-based rim on
    # the whole outside-facing panel reads as a white sleeve in profile.
    scatter=grain*.07+np.sin(z*.074+x*.031)*1.28+.52*np.sin(z*.17)
    if k.startswith('sleeve'):
        crest=np.interp(v,[0,.11,.24,.348,.425,.51,.64,.74,.86],
                          [.425,.44,.505,.525,.5,.485,.493,.56,.64])
        upper=clip((.36-v)/.035)
        lower=clip((v-.46)/.12)*clip((.89-v)/.035)
        line=np.abs((u-crest+.022)*480+scatter)
        edge=clip((10+scatter-line)/9)*upper*clip((v-.01)/.07)*clip((.33-v)/.18)
        edge+=.29*clip((37-line)/34)*upper
        # Trailing edge of the cuff, seen against the open air below the elbow.
        fall=clip((.026-abs(.856-v+scatter*.0017))/.018)*clip((u-.405)/.14)*clip((.75-u)/.08)
        edge=np.maximum(edge,np.maximum(clip((19-line)/15)*.23,fall*.83)*lower)
        edge*=clip((24-dist)/13)*clip((abs(x)-180)/40)
        # Catch the fold along the bottom of the open cuff.
        tip=clip((.018-abs(v-.863+.0008*scatter))/.01)*clip((u-.555)/.058)*clip((.782-u)/.053)
        edge=np.maximum(edge,.84*tip*clip((18-dist)/14))
        edge+=.24*clip((10-dist+scatter)/6)*clip((v-.43)/.15)*clip((.9-v)/.09)
    elif k=='skirts':
        t=np.minimum(u,1-u)
        crest=np.interp(v,[0,.28,.43,.53,.65,.78,.88,1],[.249,.253,.25,.244,.207,.205,.21,.25])
        crest=np.where(x>0,np.interp(v,[.04,.42,.6,.8,1],[.208,.208,.21,.249,.25]),crest)
        line=np.abs((t-crest-0.005)*1110+scatter)
        edge=clip((13+scatter-line)/9)*clip((23-dist)/16)*clip((z-65)/95)*clip((abs(x)-134)/30)*clip((.6-v)/.17)
    else:
        edge=.35*clip((10-dist+scatter)/7)*clip((z-769)/70)
    side=np.where(x<0,.98,.82)
    broken=clip(.24+.54*brush+.17*np.sin(.094*z+.06*y)+grain*.006)
    return tint(ink,240+grain*.35,edge*side*broken)
