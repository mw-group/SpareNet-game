p='motion.py'
s=open(p).read().replace('-.137-.018*a,.086+.042*a,.866','-.155-.018*a,.105+.042*a,.851').replace('12+3*u,13+d','13+3*u,15+d').replace('13+4*j,13.5+h','15+4*j,16+h').replace('23+4*r,23+3*r','24+4*r,25+3*r').replace('12+4*e-2*w','16+4*e-2*w').replace('-.108+.045*a','-.113+.045*a').replace('13+2*m,14-2*u','15+2*m,17-2*u').replace('16+2.6*n,15+2.5*j','18+2.6*n,18+2.5*j')
open(p,'w').write(s)
p='form.py';s=open(p).read().replace('    m.weights()','''    # mass rising behind his left ear
    for i,p in enumerate(m.v):
        x,y,h=p
        if m.tag[i] in ('body','sleeve'):
            dome=sm((x-38)/52)*sm((200-x)/59)*sm((202-h)/82)
            p[2]-=19*dome
            p[1]+=14*dome*sm((y+51)/80)
    m.weights()''');open(p,'w').write(s)
p='paint.py'
s=open(p).read().replace('stroke=np.maximum(stroke,.72*accent*sm(-.02,.49,chop)*digit)','''stroke=np.maximum(stroke,.54*accent*sm(-.02,.49,chop)*digit)
    stroke*=1-.42*digit
    # Frayed edge, with a narrower break over the cloth at the waist
    cloth=sm(246,326,h)*sm(768,667,h)*sm(221,148,abs(x))
    stroke*=1-cloth*(.31+.48*sm(-.5,.53,-chop+.32*dry))
    stroke*=1-.35*hair
    stroke=np.maximum(stroke,sm(.68,.93,rim)*sm(-.05,.42,texture+chop)*sm(.30,.13,abs(ny))*sm(200,225,h)*.68)
    stroke*=1-.20*sm(346,369,h)*sm(478,416,h)*sm(205,150,abs(x))''')
open(p,'w').write(s)
