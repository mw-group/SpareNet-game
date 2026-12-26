"""Long weapon variants, in frame time at 30 Hz. Right, travel, up."""
from field import *
import functools
A,guards,tools=refset()
duration=18.6
guard={n:u.pose(n+'-ready',0) for n,u in guards.items()}
output='out/sw-own-roll.glb'
def grade(t,keys):return curve(t,keys)[0]
def window(t,a,b,c,d):return smooth((t-a)/(b-a))*smooth((d-t)/(d-c))
def take(n,t):
    f=A.pose('roll',t)
    g=guard[n]
    intro=1-smooth(t/3.7)
    end=smooth((t-13.3)/5.3)
    w=intro+end
    f0=A.pose('roll',0)
    hip=f.rot('hips')@slerp(I,f0.rot('hips').T@g.rot('hips'),w)
    h=f.pos('hips')+w*(g.pos('hips')-f0.pos('hips'))
    def change(k):
        return f.rot(k)@slerp(I,f0.rot(k).T@g.rot(k),w)
    # axial wind, preserving the head arc down to the shoulder
    wind={'great':[(0,0),(1,8),(2.8,21),(4.4,19),(6.4,15),(8.6,6),(11,9),(13,13),(15,17),(18.6,0)],
          'maul':[(0,0),(2.1,-9),(4,-6),(5.5,2),(7.5,4),(10,1),(12.7,-4),(14.8,-9),(17,4),(18.6,0)],
          'pole':[(0,0),(2.4,-6),(5,4),(7,8),(10,1),(12,-3),(14,-6),(16,0),(18.6,0)]}
    c=change('chest')@yaw(grade(t,wind[n]))
    out=Frame()
    out.trunk(h,hip,change('spine'),c,change('neck'),change('head'))
    for k,s in sides.items():
        foot='foot'+k; thigh='leg'+k
        u=1-smooth((t-(.63 if s==1 else 2.65))/(3 if s==1 else 2.35))+smooth((t-(10.8 if s==1 else 12.6))/(2.89 if s==1 else 4.25))
        ankle=f.pos(foot)+(g.pos(foot)-f0.pos(foot))*u
        sole=f.rot(foot)@slerp(I,f0.rot(foot).T@g.rot(foot),u)
        # Give the bar space by opening the airborne tuck. Never change contact times.
        if s==-1:
            ankle+=curve(t,[(0,0,0,0),(2.89,0,0,0),(4,-.012,.006,.08),(5.6,-.026,.046,.22),(6.5,-.026,.052,.21),(8,-.023,.075,.108),(9.5,-.018,.142,.027),(10.8,-.01,.152,-.035),(12,0,.105,-.056),(13.5,0,.04,-.022),(16.1,0,0,0)])
        else:
            ankle+=curve(t,[(0,0,0,0),(3,0,0,0),(5.6,.01,.05,.12),(7.5,.02,.083,.11),(9,.016,.135,.055),(10.6,.01,.20,-.054),(11.5,0,.165,-.045),(12.6,0,.062,-.005),(13.55,0,0,0)])
        if n=='pole' and k=='L':
            ankle+=v(0,.006,.031)*window(t,4.4,5.9,6.4,8.1)
        if n=='great' and k=='L':
            ankle+=v(-.079,.046,.031)*window(t,5.9,7.95,8.65,10.8)
        # Roll into the ball of the foot without a last-frame change of knee speed.
        if k=='L' and 14.35<t<16.85:
            v1=window(t,14.35,15.7,16.85,17.)
            y0=g.pos(foot)[1]
            dist=16.85-t
            arrive=y0+3.6*(1-t/18.6)-.072*dist**2
            ankle[1]=mix(ankle[1],arrive,v1)
            ankle[2]=mix(ankle[2],grade(t,[(15.15,.193),(15.7,.166),(16.1,.143),(16.46,.118),(16.85,.08)]),v1)
            sole=slerp(sole,g.rot(foot)@pitch(grade(t,[(15.4,-8),(16.16,6.8),(16.42,6.6),(16.85,0)])),smooth((t-15.41)/.56))
        if k=='R' and 11.1<t<13.69:
            fall=grade(t,[(11.,.51),(11.8,.24),(12.45,.164),(13.08,.144),(13.36,.128),(13.69,.08)])
            ankle[2]=mix(ankle[2],fall,smooth((t-11.1)/1.2))
            sole=sole@pitch(grade(t,[(11.1,0),(12.7,0),(13.15,6),(13.45,2.1),(13.69,0),(14,0)]))
        # recover the original pole from the accepted knee and blend into the new guard
        def outward(p):
            axis=unit(p.pos(foot)-p.pos(thigh))
            v1=p.pos('shin'+k)-p.pos(thigh)
            return unit(v1-axis*(axis@v1))
        pole=mix(outward(f),outward(g),w*w)+s*X*grade(t,[(0,0),(3,0),(6,.13),(9,.17),(11.5,.23),(13.2,.13),(15,0)])
        out.leg(k,ankle,sole,pole)
    return out

def degrees_of(R):
    d=R[:,1]
    az=degrees(atan2(d[0],d[1]))
    el=degrees(atan2(d[2],norm(d[:2])))
    T=(yaw(az)@pitch(-el)).T@R
    return az,el,degrees(atan2(T[0,2],T[0,0]))
angles={n:degrees_of(g.globalR['gripR']) for n,g in guard.items()}
# Common contact arc in the YZ plane, free of the outside of both knees.
rail=[(2.4,.371,.567),(3,.322,.454),(3.9,.238,.337),(4.8,.115,.309),(5.8,-.055,.303),(6.8,-.172,.308),(7.9,-.221,.322),(9,-.247,.350),(10,-.253,.393),(10.8,-.208,.428),(11.6,-.103,.466),(12.2,.011,.50),(12.6,.083,.539),(13.2,.165,.596)]
def weapon(n,t,f):
    g=guard[n];home=g.pos('gripR')
    az0,el0,tw0=angles[n]
    y,z=curve(t,rail)
    if n=='great':
        x=grade(t,[(0,home[0]),(.84,.43),(1.6,.369),(2.4,.148),(3.7,.050),(5.3,-.04),(6.6,-.108),(8,-.067),(10,.024),(12.6,.092),(13.7,.195),(15,.384),(16.2,.461),(17.5,.406),(18.6,home[0])])
        y,z=curve(t,[(0,*home[1:]),(.65,-.104,.944),(1.26,.241,.91),(1.82,.593,.768),(2.4,.51,.567),(3,.396,.363),(4,.234,.20),(5,.018,.166),(6,-.172,.176),(7,-.287,.24),(8,-.362,.336),(9,-.376,.446),(10,-.317,.536),(11,-.17,.586),(12,.018,.605),(12.6,.172,.632),(13.6,.377,.78),(14.7,.419,.993),(15.7,.331,1.058),(17,-.105,1.024),(18.6,*home[1:])])
        # take the point over the right shoulder, without crossing forward
        az,el,tw=curve(t,[(0,az0,el0,tw0),(.62,166,9,172),(1.28,181,77,204),(1.43,227,84,245),(1.7,270,54,246),(2.4,270,0,203),(5,270,0,217),(7.8,270,0,212),(10,270,0,200),(12.6,270,0,182),(14.5,266,61,229),(15.15,230,85,211),(15.7,179,64,166),(17,166,2,151),(18.6,az0,el0,tw0)])
        reach=grade(t,[(0,.24),(2.35,.159),(12.6,.159),(15.3,.168),(18.6,.24)])
    elif n=='pole':
        x=grade(t,[(0,home[0]),(1,.352),(2.4,.213),(4,.155),(6.65,.014),(8,.056),(10,.115),(13.2,.182),(14.9,.353),(16.2,.411),(18.6,home[0])])
        if t<2.4:y,z=curve(t,[(0,*home[1:]),(1.1,.249,.812),(1.96,.391,.639),rail[0],rail[1]])
        if t>13.2:y,z=curve(t,[rail[-2],rail[-1],(14.8,.363,.808),(16.1,.27,.952),(18.6,*home[1:])])
        az,el,tw=curve(t,[(0,az0,el0,tw0),(1,-41,2,-176),(2.4,-90,0,-180),(13.2,-90,0,-180),(15.2,-48,1,-173),(17,-16,6,-160),(18.6,az0,el0,tw0)])
        z+=grade(t,[(0,0),(1.7,0),(2.4,-.009),(3.1,.009),(4.5,.036),(5.9,.039),(7.7,.038),(8.4,.032),(9.35,.008),(11,0),(12.55,-.012),(13.2,-.038),(14.75,0)])
        y-=.072*window(t,12,13.1,13.85,15.55)
        reach=-grade(t,[(0,.45),(2.4,.405),(4,.376),(6,.31),(8.6,.357),(11,.386),(13.2,.33),(16,.475)])
    else:
        x=grade(t,[(0,home[0]),(1.3,.273),(2.7,.158),(4,.044),(6.5,-.118),(8,-.07),(10,.02),(12.8,.085),(13.8,.12),(15.2,.239),(16.9,.291),(18.6,home[0])])
        if t<2.4:y,z=curve(t,[(0,*home[1:]),(.9,.379,.992),(1.92,.405,.703),rail[0],rail[1]])
        if t>13.2:y,z=curve(t,[rail[-2],rail[-1],(14.3,.292,.659),(15.8,.411,.826),(17.2,.395,1.085),(18.6,*home[1:])])
        az,el,tw=curve(t,[(0,az0+360,el0,tw0),(1,137,20,20),(2.4,99,-10,8),(4,94,-1,2),(7,87,0,0),(9,86,-1,0),(12,92,-8,0),(13.2,99,-16,0),(14.6,110,-22,0),(15.4,121,-14,7),(17,152,18,19),(18.6,az0+360,el0,tw0)])
        y+=.057*window(t,10.25,11.72,12.16,13.18)
        # Let the head carry on down, then pivot about its ground contact.
        low=grade(t,[(2.4,.158),(4,.118),(7,.122),(10,.135),(12,.116),(13.3,.078),(14.05,.00035),(14.53,.00035),(15.4,.153),(16.6,.686)])
        strength=window(t,1.75,2.7,15.4,16.9)
        if strength>0:
            V=tools['maul'].meshes[0][0]
            V=V[V[:,1]>1]
            ang=el
            for _ in range(4):
                mint=(V@(pitch(-ang)@lean(tw))[2]).min()+z
                ang+=degrees((low-mint)/1.3)
            el=mix(el,ang,strength)
        az+=4*window(t,13.5,14.75,15.4,17)
        if 13.23<t<15.56:
            # Pivot around the actual lower rim on landing. Cancel game travel
            # during the short bearing phase, then lift through that same arc.
            anchor=window(t,13.23,14.05,14.53,15.56)
            d=yaw(az)@pitch(-el)@lean(tw)@v(0,1.377,-.126)
            x=mix(x,1.318-d[0],anchor)
            y=mix(y,2.65-d[1]-t*3.6/duration,anchor)
        reach=grade(t,[(0,.171),(2.4,.178),(13.8,.178),(16.5,.16)])
    B=yaw(az)@pitch(-el)@lean(tw)
    if n=='great' and 0<t<2.4:
        # Continuous frame through vertical. Keep the edge clear of the right sleeve.
        dx,dy,dz,ux,uy,uz=curve(t,[(0,*g.globalR['gripR'][:,1],*g.globalR['gripR'][:,2]),(.61,.206,-.962,.17,-.085,-.18,-.98),(1,.101,-.58,.807,.184,-.74,-.62),(1.27,-.024,-.215,.974,.223,-.92,-.24),(1.43,-.14,-.103,.982,.09,-.99,-.085),(1.71,-.568,-.006,.813,-.245,-.93,-.218),(2.05,-.932,0,.36,-.215,-.7,-.61),(2.4,-1,0,0,0,-.391,-.921),(2.5,-1,0,0,0,-.391,-.921)])
        D=unit(v(dx,dy,dz))
        T=unit(np.cross(D,v(ux,uy,uz)))
        B=np.stack([T,D,np.cross(T,D)],axis=1)
    G=v(x,y,z)
    L=G-B[:,1]*reach
    if n!='great':
        grab=window(t,0,2.4,15.35 if n=='maul' else 13.2,17.9 if n=='maul' else 17.65)
        left=curve(t,[(0,*g.pos('gripL')),(1.3,-.14,.47,.824),(3,-.26,.28,.378),(12,-.25,.12,.51),(14.8,-.276,.445,.811),(16.6,-.20,.512,1.073),(18.6,*g.pos('gripL'))])
        L=mix(left,L,grab)
    return G,B,L

import poles
@functools.lru_cache(None)
def guide(n):
    times=np.linspace(0,18.6,94)
    seq={'R':[],'L':[]}
    for t in times:
        f=take(n,t)
        arms(n,t,f,*weapon(n,t,f),seq)
    return times,{k:poles.solve(seq[k],times) for k in 'RL'}
def arms(n,t,f,G,B,L,seq=None):
    g=guard[n]
    twist=window(t,0,2.3,15.4,18.6)
    for k,s in sides.items():
        sh='shoulder'+k;a='arm'+k;b='fore'+k;h='hand'+k
        aim=G if k=='R' else L
        reach,lift=curve(t,[(0,6,0),(2.5,14,2),(4.5,20,0),(6.6,31,-15),(7.8,23,-15),(9.6,-3,-6),(12,-7,0),(14,7,4),(16.5,15,1),(18.6,6,0)]) if s==1 else curve(t,[(0,10,0),(3,18,0),(5.4,26,4),(7.2,13,2),(8.6,-13,-4),(11,-15,-2),(13,-9,1),(15,9,3),(18.6,10,0)])
        if n=='great' and s==-1:reach=grade(t,[(0,20),(2.4,34),(6,43),(8,27),(10,14),(12,18),(15,36),(17,30),(18.6,20)])
        clav=slerp(local(g,sh),yaw(-s*reach)@lean(-s*lift),twist)
        f.attached(sh,f.rot('chest')@clav)
        f.attached(a)
        start=f.pos(a)
        near=smooth((.32-norm(aim-start))/.15)
        # Wrist flexion shares the tight fold with the elbow
        restFore=rest[b][1]
        palm=-19+near*25
        if n=='great' and k=='L':
            palm+=grade(t,[(0,0),(1.85,48),(3,32),(7,35),(10,42),(12.8,35),(14,18),(15.3,0)])
        wrist=restFore@yaw(palm)@restFore.T
        rel=slerp(local(g,h),wrist,twist)
        if n=='great' and k=='L':
            rel=slerp(rel,restFore@yaw(22)@restFore.T,window(t,0,.38,.54,1.17)+window(t,17.25,17.89,18.1,18.6))
        offset=.267*X+.092*restFore.T@rel@restFore[:,0]
        fix=axes(offset,Y).T
        home=g.pos(b)-g.pos(a)
        home-=unit(g.pos('grip'+k)-g.pos(a))*(home@unit(g.pos('grip'+k)-g.pos(a)))
        if s==1:
            pole=curve(t,[(0,.85,-.8,-.41),(2,1,-.75,0),(4,1,-.25,-.24),(6,1,-.54,.35),(8,1,-.58,.58),(10,1,-.64,.2),(12,1,-.51,-.26),(15,1,-.76,-.33),(18.6,1,-1,0)])
        else:
            pole=curve(t,[(0,-1,-.45,-.96),(3,-1,-.28,-.76),(5,-.67,-.25,.66),(6.7,-.47,.35,1),(8,-1,.11,.46),(10,-1,-.52,.01),(12,-1,-.17,-.5),(15,-1,-.4,-.87),(18.6,-1,-.45,-.96)])
        if k=='R':
            pole+=Z*window(t,4.4,6.1,7.6,9.3)*(.85 if n=='pole' else .36)
        elif n=='great':
            pole=curve(t,[(0,0,0,-1),(1.6,-.48,.65,.36),(3,-.4,.65,.35),(4.5,-.58,.38,.41),(6,-.54,.3,.85),(8,-1,.3,.64),(9,-.88,-.46,.35),(11,-.65,-.91,.07),(13,-.7,-1,-.59),(15,-.68,-.34,-.95),(18.6,0,0,-1)])
        pole=mix(unit(home),pole,window(t,0,2.3,15,18.6))
        if seq is not None:
            seq[k].append(poles.prep(n,k,t,f,G,B,L,aim,start,pole,offset,fix))
            continue
        times,hints=guide(n)
        pole=curve(t,np.column_stack((times,hints[k])))
        recover=smooth((t-16.96)/1.55)+(1-smooth(t/(.68 if n=='great' else .92)))
        if recover>0:
            pole=mix(pole,unit(home),recover)
        if n=='pole' and k=='L':
            pole+=v(-.16,-.24,.31)*window(t,12.85,14,14.51,15.86)
        if n=='maul' and k=='L':
            pole+=v(-.8,-.3,.94)*window(t,11.5,12.92,14.1,15.84)
        if n=='great' and k=='L':
            pole+=v(.2,.84,-.2)*window(t,0,.46,.98,1.69)
            pole+=v(.05,.045,-.068)*window(t,6.8,7.9,8.5,9.5)
        elbow,tar,r1,r2=ik(start,aim,pole,.315,norm(offset),149)
        if n=='great' or n=='maul' and k=='R' and 15.2<t<18.2:
            palmrot=r2@fix@restFore.T@rel
            H=palmrot@rest[h][1][:,0]
            shift=O
            if n=='maul':
                shift=B[:,0]*.29*window(t,15.2,16.43,16.89,18.2)
            elif k=='R':
                shift=-B[:,1]*.5*window(t,.7,1.38,1.63,2.2)
                shift+=v(0,.45,0)*window(t,2.1,2.9,3.8,4.75)
            else:
                shift=-B[:,0]*(.56*window(t,16.6,17.5,18.15,18.6)+.23*window(t,0,.27,.45,1))
                shift+=v(.35,-.42,-.13)*window(t,2.1,2.88,3.65,4.55)
            if norm(shift)>0:
                D=unit(H-shift)
                rotAdj=axes(D,palmrot@rest[h][1][:,1])@rest[h][1].T
                E,W,P1,P2=ik(start,aim-.092*D,elbow-start,.315,.267)
                elbow,r1,r2=E,P1,P2@fix.T
                rel=restFore@P2.T@rotAdj
        if n!='great' and k=='R' and twist<1 and not (n=='maul' and 15.2<t<18.2):
            ax=g.pos(a); end=g.pos('gripR')
            off=.267*X+.092*restFore.T@local(g,h)@restFore[:,0]
            _,_,up,lo=ik(ax,end,unit(home),.315,norm(off))
            corr1=up.T@g.rot(a)@rest[a][1]
            corr2=(lo@axes(off,Y).T).T@g.rot(b)@restFore
            r1=r1@slerp(I,corr1,1-twist)
            rollfix=axes(off,Y).T@corr2@axes(off,Y)
            fix=slerp(I,rollfix,1-twist)@fix
        f.move(a,start,r1)
        f.move(b,elbow,r2@fix)
        f.attached(h,f.rot(b)@rel)
        f.attached('fingers'+k)
        gr='grip'+k
        base=guards[n].base[gr]
        rot=B@base.T
        if k=='L':
            # left palm closes around the bar as it passes the hip
            if n!='great':rot=slerp(f.rot(h)@local(g,gr),rot,window(t,0,2.4,15.35 if n=='maul' else 13.2,17.9 if n=='maul' else 16.7))
        f.attached(gr,rot)
        f.errors[a]=norm(aim-f.pos(gr))
    return f
def cloth_pass(n,t,f):
    src=A.pose('roll',t);g=guard[n]
    gate=window(t,0,3.4,14.45,18.6)
    for k in cloth:
        par=bones[k][0]
        rel=slerp(local(g,k),local(src,k),gate)
        f.attached(k,f.rot(par)@rel)
        if k=='skirtF' and n!='pole':
            gather=grade(t,[(0,0),(2.7,0),(4.33,32),(6.8,39),(8.48,45),(9,39),(10.05,20),(12,0)])
            f.attached(k,lean(15*window(t,6.2,8.35,8.94,10.6) if n=='great' else 0)@pitch(gather)@f.rot(k))
        if k in ('cape1','cape2','skirtB'):
            length=norm(bones[k][2]-bones[k][1])
            base=unit(bones[k][2]-bones[k][1])
            d=f.rot(k)@base
            if k=='cape1':
                f.d[k]=(f.pos(k)+.006*window(t,7.6,8.33,8.72,9.33)*Z,f.rot(k))
            z=f.pos(k)[2]
            if k.startswith('cape'):
                # Gather the hem to the left during shoulder contact. The second
                # link fans out later, staying outside the loaded back.
                behind=0 if k=='cape1' else .55
                d=unit(d+X*grade(t-behind,[(0,0),(6.8,0),(8.4,-.46),(9.55,-1.25),(10.45,-1.19),(11.8,-.69),(14.3,0)]))
            else:
                d=unit(d-X*grade(t,[(0,0),(10.5,0),(12,.33),(13.2,.77),(15.8,0)]))
            # Rounded contact constraint, with no extra bone translation.
            lower=(-.002-z)/length
            height=min(1,max(d[2],lower)+.025*smooth(1-abs(d[2]-lower)/.10))
            flat=unit(d* v(1,1,0))
            vec=flat*sqrt(max(0,1-height**2))+Z*height
            old=f.rot(k)@base
            axis=np.cross(old,vec)
            M=np.array([[0,-axis[2],axis[1]],[axis[2],0,-axis[0]],[-axis[1],axis[0],0]])
            f.d[k]=(f.pos(k),(I+M+M@M/(1+old@vec))@f.rot(k))
def pose(n,t):
    if t<1.e-6 or t>18.599999:return guard[n]
    f=take(n,t)
    arms(n,t,f,*weapon(n,t,f))
    cloth_pass(n,t,f)
    return f
