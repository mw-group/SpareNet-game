# plum wool, linen, leather
def plum():
    ang=np.arctan2(x,d)
    key=.92+.146*nd+.23*nz-.06*nx+.035*rim
    c=tint([139,79,163],key-.48*ao)
    c=add(c,6*np.sin(ang*6)*np.sin(z*.013)+5*bell(nd-.77,.25))
    c=add(c,cloth(u*61,z))
    return c
def dresspaint():
    a=abs(u)
    c=plum()
    # skirt tucks catch light on one lip and darken at the belt
    ph=u+.065*np.sin(u*4+z*.008)
    pleat=(.5+.5*np.cos(ph*pi))**3
    roll=np.sin(pi*ph)
    pleat2=(.5+.5*np.cos(3*pi*ph))**4
    skirt=ramp(v,5.65,4.9)
    c=add(c,(-23*pleat-6*roll+5*np.cos(2*ph*pi)-18*pleat2*bell(z-568,82))*skirt)
    c=add(c,4*bell(z-424,100)-28*bell(z-600,25)-9*bell(z-655,13)-20*bell(z-770,61)*bell(a-5.8,1.4))
    # lavender scallop, piping and flower border
    y=(z-214)+11*np.cos(u*pi)
    c=add(c,8*bell(y-39,11)-17*bell(y-27,5))
    hem=tint([229,159,220],.84+.14*nd+.15*nz+.05*roll-.095*np.cos(2*pi*u))
    hem=add(hem,32*bell(y-20,3.2)+14*bell(y-5,6)-33*bell(y-14,3))
    c=mix(c,hem,pulse(y-9,14,4))
    c=mix(c,[253,214,233],pulse(y-32,1.9,3.5)*pulse((u*5+.5)%1-.5,.31,.22))
    c=add(c,-37*ramp(v,1.45,.32))
    # use the illustration as curved transfers for the linen apron and sash
    fy=interp(z,[827,775,730,688,660,642,611,571,545,507,478,438,430],[200,284,351,415,460,484,540,605,646,720,797,880,904])
    fx=285+u*interp(z,[55,52,46,43,39],[211,405,605,779,880])
    bx=1261+(a-12)*interp(z,[54,49,42,39,36],[211,405,605,779,880])
    by=fy
    early=sample(np.clip(fx,139,431),np.maximum(fy,425))
    late=sample(np.clip(bx,1143,1379),np.maximum(by,425))
    # isolate the tie, stitched bib, back bow & collar. Keep only cloth pixels.
    front=ramp(a,3.42,3.08)
    back=ramp(a,8.7,9.02)
    refcol=mix(early,late,back)
    R,G,Bb=refcol.T
    islinen=ramp(R,157,206)*ramp(G-Bb,-15,6)
    edge=(ramp(abs(fx-285),147,141)*front+ramp(abs(bx-1261),117,114)*back)
    maskX=interp(fy,[31,82,107,130,121,101,79,69,80,108,122,139,140],[422,435,445,461,475,501,513,533,565,595,635,676,778])
    m=islinen*edge*ramp(fy,786,775)
    m=mix1(m,m*ramp(abs(fx-285)-maskX,0,-4),front)
    m=mix1(m,m*ramp(abs(bx-1261)-interp(fy,[60,101,124,90,78],[428,447,466,481,512]),.1,-4),back)
    m*=ramp(fy,432,445)
    pocket=front*ramp(fy,575,589)*ramp(fy,768,745)*ramp(abs(fx-285),101,90)
    m=np.maximum(m,pocket)
    tie=ramp(fy,489,483)*ramp(abs(fx-285),72,60)*front
    m=np.maximum(m,tie)
    # darker creases visible within bow
    m=np.maximum(m,ramp(abs(fy-560),16,9)*ramp(abs(bx-1261),82,68)*back)
    sash=pulse(z-625,21,4)
    rail=tint([255,220,174],1-.21*bell(z-606,6)-.09*bell(z-645,5)+.054*bell(z-636,3))
    rail=add(rail,cloth(u*65,z)+7*bell(z-610,2)-9*bell(z-617,3))
    # unify wraparound outer belt
    rb=ramp(a,1.5,1.95)*ramp(a,10.26,10.03)
    m=mix1(m,sash,rb*ramp(abs(z-625),58,35))
    refcol=mix(refcol,rail,rb*ramp(abs(z-625),58,35))
    # occlusion and reflected colour along the edge
    rad=(1.0-.16*nx**2-.061*ramp(nd,.6,-.95)+.05*nz-.31*ao-.06*pleat*skirt)
    linen=tint((refcol-[185,130,93])*[1.14,1.18,1.21]+[185,130,93],rad)
    # cast small soft shadow along the pocket and side overlap
    edgeX=interp(fy,[69,103,119,136,131,116,93],[571,603,643,697,743,769,779])
    c=tint(c,1-.34*front*(bell(abs(fx-285)-edgeX,7)*pulse(fy-681,99,7)+bell(fy-782,6)*ramp(abs(fx-285),112,76)))
    c=tint(c,1-.32*bell(fy-499,10)*ramp(abs(fx-285),103,80)*front-.25*bell(z-601,11))
    # Ink along the sash stitching and the side of the pocket
    c=add(c,-13*bell(v-5.97,.164))
    # collar wraps over the top of each shoulder
    lobeF=length((a-1.59)/2.07,(v-12.6)/3.99)
    lobeB=length((12-a-1.69)/2.13,(v-12.56)/3.4)
    lobe=np.minimum(lobeF,lobeB)
    collar=ramp(lobe,1.04,.98)
    c=add(c,-34*bell(lobe-1,.12))
    # terminate the transfer at the straps, which go under the collar
    m*=ramp(v,8.77,8.48)
    c=mix(c,linen,m)
    bandX=abs(a-np.clip(1.45+(v-8)*.137,1.45,1.82))
    bandY=abs(12-a-np.clip(1.10+(v-8)*.174,1.10,1.58))
    p=np.minimum(bandX,bandY)
    topStrap=add(rail,-15*bell(p-.236,.046))
    straps=pulse(p,.29,.089)*ramp(v,8.28,8.68)
    c=mix(c,tint(topStrap,rad),straps)
    c=add(c,-17*bell(v-5.84,.14)-15*bell(v-7.08,.13)*ramp(a,1.7,2.3)*ramp(a,10.05,9.66))
    c=mix(c,[255,239,192],.63*bell(v-6.25,.08)*pulse((u*5+.5)%1-.5,.34,.25)*ramp(a,10,9.7))
    field=tint([255,224,181],.94+.08*nd-.22*ao-.18*bell(v-13,1.0))
    field=add(field,cloth(u*49,z)-18*bell(lobe-.89,.028)+14*bell(lobe-.95,.046))
    c=tint(c,1-.22*bell(lobe-1,.15))
    field=add(field,14*bell(lobe-.92,.064))
    c=mix(c,field,collar)
    knot=sample(285+u*31,interp(v,[492,485,462,446,441],[9.16,9.55,10.81,12,13]))
    maskK=ramp(knot[:,1]-knot[:,0],2,23)*ramp(a,2.12,1.88)*ramp(v,9.16,9.39)
    c=tint(c,1-.22*bell(v-10,1.17)*bell(a,1.68))
    # soft gathered centre
    c=mix(c,tint(knot,.97+.14*nd),maskK)
    r=length(u/.47,(v-11.75)/.87)
    c=add(c,-27*bell(r-1,.27))
    c=mix(c,tint([67,158,146],.76+.36*bell(r,.64)+.046*np.sin(24*u)),ramp(r,1.09,.91))
    return c
def mix1(a,b,m):return a+(b-a)*m
def sleevepaint():
    ph=u-.17*np.sin(v*.8)
    p=(.5+.5*np.cos(2*pi*ph))**3
    r=(.5+.5*np.cos(pi*ph))**2
    pleats=(p*25-4+11*r)*bell(v-4.7,1.19)+(r*19+p*8)*bell(v-1,1.6)
    c=add(plum(),-pleats-23*bell(v-6,.6)+9*bell(v-3.6,.81))
    hem=tint([162,97,183],.92+.15*nd+.14*nz-.32*ao)
    hem=add(hem,12*bell(v-6.96,.21)-22*bell(v-6.23,.3)-25*bell(v-8,.21))
    hem=mix(hem,[246,184,218],pulse(v-7.53,.082,.135)*pulse((u*3+.5)%1-.5,.30,.22))
    c=mix(c,hem,ramp(v,6.10,6.32))
    # Single flower worked on each sleeve
    X=(u-.95)*55
    Y=(3.64-v)*58
    for t in [-1,1]:
        q=length(((X-t*13)-t*(Y+39)*.85)/15,(Y+39)/11)
        c=add(c,-24*bell(q-1,.23))
        c=mix(c,tint([157,196,101],.98-.18*q*q+.14*bell(Y+39,3)),ramp(q,1.16,.76))
    c=daisy(c,X,Y,36)
    return c
def handpaint(thumb):
    s=.9+.082*nz+.106*nd+.072*rim-.24*ao
    c=tint([255,186,140],s)
    if thumb:return add(c,9*bell(v-1.9,.6)-8*bell(v,.4))
    c=add(c,-42*bell(v-9,.43)+10*bell(v-10.15,1))
    # shaded separations; fingers follow the curved ends of the mitt
    lateral=60*np.sin(u*pi/5)
    w=ramp(v,10.4,12.53)
    for k in [-26,6,36]:
        ds=lateral-k-(v-12)*1.6
        c=add(c,(-58*bell(ds,4)+12*bell(ds-8,6))*w*ramp(v,13.95,13))
    c=add(c,-27*bell(u-4,.48)*bell(v-10.5,1.4))
    c=mix(c,[255,131,104],.23*bell(v-13,1.12))
    c=add(c,10*bell(v-10.5,.97)*bell(u,1.75))
    c=add(c,-15*bell(v-9.2,.37)+5*bell(v-11,.31)*np.cos(lateral*.21))
    c=mix(c,[255,207,164],.68*bell(v-12.58,.39)*bell(u+.1,1.32)*(.5+.5*np.cos((lateral-16)*.2)))
    return c
def footpaint():
    a=abs(u)
    tight=tint([65,51,71],.87+.13*nd+.12*nz-.45*ao)
    tight=add(tight,2.7*np.sin(u*39)-18*bell(v-2,.4)-16*bell(v,.79))
    f=.91+.13*nd+.25*nz-.105*nx-.39*ao
    c=tint([168,78,47],f)
    c=add(c,11*bell(v-3.2,.32)-17*bell(v-4.27,.3))
    # burnished toecap
    c=add(c,43*bell(v-5.41,.5)*bell(u+.43,1.05)+17*bell(v-4.89,.65)*bell(u+.84,.25))
    c=add(c,13*bell(v-5.6,.21)-20*bell(v-6.86,.28))
    c=add(c,-19*bell(a-2.48,.1)+17*bell(a-2.37,.08))
    c=add(c,-23*bell(a-5.55,.11)+12*bell(a-5.68,.11)+9*bell(a-6,.51))
    shoe=mix(tight,c,ramp(v,2.45,2.80))
    # opening & strap
    y=v-3.16-.55*np.cos(a*1.35)
    r=length(a/2.35,y/.87)
    shoe=mix(shoe,tint(tight,.76),ramp(r,1,.88))
    shoe=add(shoe,19*bell(r-1.04,.09))
    line=v-3.2-.38*np.cos(a*1.35)
    strap=add(tint([180,90,49],f),10*bell(line,.14)-28*bell(line-.29,.08))
    shoe=mix(shoe,strap,pulse(line,.32,.11)*ramp(a,2.99,2.5))
    shoe=add(shoe,11*bell(v-3.02,.09)*ramp(a,2.3,2.8))
    # brass stud
    sx=(d-54)*1.03; sy=(z-97)*1.14
    r=length(sx,sy)+240*(u<0)
    shoe=tint(shoe,1-.47*bell(r-20,7))
    shoe=mix(shoe,metal(sx,sy,21),ramp(r,23,19))
    shoe=mix(shoe,[249,178,111],pulse(v-6.7,.08,.14)*pulse((u*3+.5)%1-.5,.31,.19))
    sole=add(tint([97,50,39],.92+.07*nd+.1*nz),37*bell(v-7.21,.13)-22*bell(v-7.77,.17))
    return mix(shoe,sole,ramp(v,6.94,7.11))
def limbpaint(key):
    if 'sleeve' in key:return sleevepaint()
    if 'hand' in key or 'thumb' in key:return handpaint('thumb' in key)
    if 'foot' in key:return footpaint()
    if 'sole' in key:
        r=length(u,v)
        c=add([110,56,41],26*bell(r-.85,.034)-18*bell(r-.76,.041)+10*bell(r,.5))
        return add(c,-29*pulse((v*5+.5-.49*abs(u))%1-.5,.12,.085)*ramp(r,.74,.61))
    return tint([79,41,96],.96-.37*ao-.17*v)
