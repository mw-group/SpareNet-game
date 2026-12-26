p='form.py';s=open(p).read()
s=s.replace('h-= [0','h-=[0').replace('h-=[0,8,24]','h-=[0,11,37]').replace('20*max(u,0)**2-7*max(v,0)','27*max(u,0)**2-9*max(v,0)').replace('([21,18,12] if s>0 else [1,2,4])','([32,24,11] if s>0 else [1,4,3])')
s=s.replace('if i<3:y*=1.07','if i<3:y*=1.10').replace('y=-89+.21*(h-182)-.17*(x-167)','y=-82+.18*(h-188)-.06*(x-167)+[23,3,0,4][i]*(1 if j==1 else .4)')
s=s.replace('d=ds[k];h=h0','d=ds[k];h=h0\n            if i<4 and k in (3,4,5):x-=1.6')
s=s.replace('h+=3*sin(j*2.84+i*.72)','h+=4.1*sin(j*2.84+i*.72)').replace('x+=6;d-=6;h+=5','x+=3;d-=6;h+=5').replace('x+=7;h-=7','x+=6;h-=4').replace('h-=4;d-=7','h-=8;d-=6')
s=s.replace('fw=450+s*x','if i>11:\n                h-=2.2*(i-11); x*=1-.082*(i-12)\n                if i==14:d=-28+(d+28)*.8\n            fw=450+s*x')
s=s.replace('(0,-26,13)','(0,-26,5)').replace('fx=358+s*([247,238,225][i]+u*[9,8,4][i])','fx=358+s*([245,237,222][i]+u*[6,5,3][i])').replace('([247,238,226][i]+u*[8,7,3][i])','([245,237,224][i]+u*[6,5,2][i])')
s=s.replace('x=[219,218][i]+u*[13,10][i]','x=[220,218][i]+u*[13,8][i]').replace('y=[-84,-95][i]+v*[14,11][i]','y=[-84,-95][i]+v*[14,9][i]').replace('h=[529,555][i]','h=[529,556][i]')
s=s.replace('[14,11,4][i]','[13,10,3][i]').replace('[10.6,9.6,8.1][i]','[10.6,9.5,7.6][i]').replace('[4,8,9][i]','[4,8,7][i]').replace('h=[558,577,589][i]-[1,0,5,13][j]','h=[558,577,589][i]-[3,0,6,15][j]')
s=s.replace('x=267+22*u','x=266+19*u').replace('x=266+28*u','x=265+25*u')
s=s.replace('if i==13:h-=3*u','if i==13:h-=3*u').replace('h=921-i*3 if v>0 else 894+5*i+1.6*(4-j)','h=921-i*3 if v>0 else 894+6*i+1.6*(4-j)').replace('y=-[99,103,106,109,110][j]','y=-[99,103,106,109,110][j]')
s=s.replace('                u=[1,1,1,.88,-1,-1,-1,-1,-1,-.62,.68,1][j]\n                v=[.16,-.37,-.88,-1,-1,-.37,.16,.64,1,1,1,.64][j]\n','').replace('                u=[1,1,.7,-.65,-1,-1,-1,-1,-.64,.65,1,1][j]\n                v=[0,-.52,-1,-1,-.52,0,.52,1,1,1,1,.52][j]\n','')
open(p,'w').write(s)
p='paint.py';s=open(p).read()
s=s.replace('v[collar]=at(A,361+.54*x[collar],141+.55*(h[collar]-133))*.7','''collar_t=sm(-35,6,y)
    throat=at(A,361+x*.69,143+(h-132)*.62)*.78
    nape=at(A,1326-.68*x,112+.33*(h-114))*.88
    v[collar]=lerp(throat,nape,collar_t)[collar]''')
s=s.replace('energy=.94*rim+.10*nz-.06*nx+.085*dry+.12*chop\n    stroke=sm(.74,.92,energy)','''# Suppress stray samples at the tips where the opposite hand curls
    finger=sm(504,541,h)*sm(606,591,h)*sm(187,214,abs(x))
    knuckle=grain(y/12,h/15)*10+15*nz+11*texture+9*nx
    v=lerp(v,np.where(x<0,34+.64*knuckle,122+knuckle),finger*.77)
    # build up ink at the left shoulder, keep the ground plane on the right free of detail
    dome=sm(74,102,x)*sm(220,132,h+28*texture*.28)*sm(205,144,x)
    v*=1-.60*dome
    polish=sm(-122,-144,x)*sm(-235,-204,x)*sm(152,177,h)*sm(316,245,h)*sm(-37,-64,y)
    v=lerp(v,np.maximum(v,221+5*texture+5*dry),.83*polish)
    hair=sm(48,32,h)*head
    # Thin grazing strokes. Largely dry over the crown and the bunched trousers.
    bristle=.06*dry+.096*chop+.029*texture
    energy=.985*rim+.065*nz-.028*nx+bristle
    energy-=.17*hair
    energy-=.043*sm(195,121,h)
    stroke=sm(.879,1.046,energy)
    crest=sm(.52,.92,rim)*sm(.27,.05,abs(ny))*sm(.38,.73,nz+.44)*sm(-.6,.21,chop)
    stroke=np.maximum(stroke,.66*crest)
    stroke*=1-.4*hair''')
open(p,'w').write(s)
