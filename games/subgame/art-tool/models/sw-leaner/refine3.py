p='form.py';s=open(p).read().replace('x*=1.05','x*=1.05').replace('if k>=5 and i<=7:','if i==1 and k==6:x-=1.2\n            if k>=5 and i<=7:')
s=s.replace('    m.weights()','''    m.weights()
    # Flexion behind the knee is distributed through the bag of cloth
    for idx,(x,y,h) in enumerate(m.v):
        side='L' if x>0 else 'R'
        if m.tag[idx] in ('pants','shin') and h<=748:
            influence=sm((y+37)/72)
            alpha=lerp(sm((h-558)/139),sat((h-502)/258),influence)
            hip=m.w[idx].get('hips',0)
            if h<600 and abs(x)<50:
                hip+=.26*sm((50-abs(x))/39)*sm((605-h)/20)
            m.w[idx]={'hips':hip,'leg'+side:(1-hip)*(1-alpha),'shin'+side:(1-hip)*alpha}''')
open(p,'w').write(s)
p='motion.py';s=open(p).read()
s=s.replace('v(.339+.014*z,.052-.058*l,-.414+.009*z)','v(.301+.014*z,.082-.054*l,-.458+.009*z)').replace('6+9*p,1.45','6+9*p,.99')
s=s.replace('v(.337+.023*ea,.022-.186*ea,-.406+.025*abs(ea))','v(.327+.018*ea,.058-.186*ea,-.429+.023*abs(ea))').replace('1.5 if s>0','1.08 if s>0')
s=s.replace('.816+z','.854+z').replace('-.075+.051*a','-.108+.045*a')
s=s.replace('v(.19*s,.19,-.481)','v(.267*s,.146,-.455)').replace('v(.353*s,-.362,-.133)','v(.385*s,-.342,.028)')
s=s.replace('(.207*Z','(.221*Z').replace('73,86,0','55,84,0')
open(p,'w').write(s)
