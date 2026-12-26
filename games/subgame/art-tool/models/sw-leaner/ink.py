p='paint.py';s=open(p).read().replace('122+knuckle),finger*.77','98+knuckle),finger*.56')
s=s.replace('    v*=1-.60*dome','''    v*=1-.68*dome
    # keep pigment in the turn of the dark shoulder, which has no profile in the study
    shoulder=sm(120,158,x)*sm(229,149,h+8*texture+5*dry)*sm(-.05,.77,nx)
    fibre=at(A,462+.58*(x-155)+.18*y,151+.63*(h-125)+.11*y)
    v=lerp(v,np.minimum(v,.76*fibre+9*texture),shoulder*.95)
    # contact ink in the bends of fingers and toe pads
    digit=sm(526,547,h)*sm(610,590,h)*sm(185,220,np.abs(x))
    v*=1-.39*digit*sm(.25,.96,abs(ny))
    v+=digit*(13*grain(y/7,h/16)+23*sm(.65,.99,abs(nx))*sm(-.35,.3,chop))
    sole=sm(895,918,h)*sm(.32,.75,-nz)
    v=lerp(v,77+19*grain(x/23,y/35)+12*texture+6*dry,sole)''')
s=s.replace('stroke*=1-.4*hair','''stroke*=1-.24*hair
    # A second, narrower load of chalk skips across the side planes
    stroke=np.maximum(stroke,sm(.75,.96,rim)*sm(.35,.15,abs(ny)+.063*dry)*sm(-.9,-.19,chop+.21*dry))
    pen=grain((x-.48*y)/14,(y+.48*x)/22)
    top=sm(28,10,h+4*pen-3*dry)*sm(-.55,.35,.5*nx+.8*nz+pen*.6)
    stroke=np.maximum(stroke,top)
    lights=sm(145,96,h+8*chop+5*dry)*sm(51,86,x)*sm(.88,.985,nz+.045*dry+.12*chop)
    stroke=np.maximum(stroke,lights)
    # broken accents across the glancing surfaces of the knuckles and feet
    accent=sm(.84,.96,nx*np.sign(x)+.07*dry+.14*chop)
    stroke=np.maximum(stroke,.72*accent*sm(-.02,.49,chop)*digit)''')
open(p,'w').write(s)
