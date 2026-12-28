run('export')
setup()
for i,a in enumerate([0,90,180,270,42,135]):
 shot('check'+str(i),a,3 if i<4 else 13,680,620,2.26 if len(F)>2300 else 1.73)
shot('portrait',24,3,620,530,.63,(0,-.19,1.55))
run('motion')
if 'quick' not in args:run('sheet')
