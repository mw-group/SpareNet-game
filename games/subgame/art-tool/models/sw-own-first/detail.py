from review import *
a=Asset('out/sw-own-first.glb')
for i,ts in enumerate([[.14,.435,.46,.52,.58,.68,.84],[.44,.737,.78,.92,1.015,1.12,1.55],[.2,.388,.42,.465,.592,.841,.86]]):
 n=list(clips)[i];wp=Asset('refs/sw-'+weapons[i]+'.glb')
 im=Image.new('RGB',(7*260,3*315))
 for j,t in enumerate(ts):
    items=scene(a,n,t,wp)
    for k,az in enumerate([90,215,26]):
        pic=render(view(items,az,[0,15,8][k]),260,315,aa=2)
        im.paste(pic,(j*260,k*315))
 im.save('tmp/detail%d.png'%i)
