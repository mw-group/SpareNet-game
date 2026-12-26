"""Unweighted hanging chains. World movement drives the secondary animation."""
from motion import *
from math import asin
cloth=['cape1','cape2','skirtF','skirtB']
def drape(n,t,f,history):
    # Pose history at 2, 3, 4 frames. Do not restart the cloth at the combo cut.
    def prior(delay):
        nt=t-delay/30
        if n=='light2' and nt<0:return history('light1',.58+nt)
        u=ease(t,duration[n]-.139,duration[n])
        return history(n,max(0,mix(nt,t,u)))
    old,mid,last=[prior(i) for i in [2,3,4]]
    speed=(travel(n,t)-travel(n,t-.1))*10
    if n=='run-hit' and t<.1:speed=3.2/.56
    if n=='light2' and t<.13:speed=0.
    for i,name in enumerate(cloth):
        f.attached(name)
        base='chest' if i<2 else 'hips'
        past=[old,last,old,mid][i]
        M=f.rot(base)
        side=1 if i==2 else -1
        wind=(f.pos(base)-past.pos(base))*(15 if i in (0,2) else 8)+speed*Y
        wind=wind*min(1.,4/max(.001,norm(wind)))
        drag=past.rot(base)@Y-M@Y
        outward=unit(side*(M@Y)*v(1,1,0))
        lateral=unit(np.cross(outward,Z))
        # Cape must clear the inclined back, and not wrap around its pivot in turns.
        if i<2:
            rear=-M@Z
            slope=max(0.,rear@outward)
            w=12+55*slope if i==0 else 10+24*slope
            w+=max(-3,-wind@outward*5.1)+(7 if i==1 else 3)*norm(drag)
            w=min(75,w)
        else:
            # Open the panels around the projected thigh, then follow the
            # preceding pose to damp the return as the femur falls away.
            def opening(p):
                normal=unit((p.rot('hips')@Y)*v(1,1,0))*side
                def thigh(k):
                    line=p.pos('shin'+k)-p.pos('leg'+k)
                    return degrees(atan2(line@normal,max(.04,-line[2])))
                return max(0,thigh('R'),thigh('L'))
            w=min(83,9+max(opening(f),.92*opening(past)) + max(0,-wind@outward*3.3))
            if i==3:
                w=max(w,14+1.42*degrees(asin(np.clip(-M[2,1],0,.48))))
            if i==2 and n!='heavy':
                # Let the front panel settle between the thighs as the femur rises.
                if n in ('light1','light2','roll-hit'):
                    u={'light1':ease(t,.25,.341)*ease(t,.571,.463),
                       'light2':ease(t,.19,.272)*ease(t,.566,.451),
                       'roll-hit':ease(t,.315,.184)}[n]
                    outward=unit(mix(outward,v(.69,1,0),u))
                    w=mix(w,63,u)
                if n=='kill':
                    outward=unit(mix(outward,v(.34,1,0),.65*ease(t,.195,.348)*ease(t,.613,.48)))
        drift=side*(.26 if i==1 else .16)*drag-wind*(.071 if i<2 else .045)
        D=unit(sin(radians(w))*outward-cos(radians(w))*Z+float(drift@lateral)*lateral)
        # Ease the attachment along the cloth when the folded thigh lifts the hem.
        offset=0
        if i==2 and n=="light2":offset=.06*ease(t,.263,.316)*ease(t,.485,.443)
        if i==2 and n=="roll-hit":offset=.013*ease(t,.02,.079)*ease(t,.18,.14)
        f.move(name,f.pos(name)+offset*D,axes(D,side*outward))
