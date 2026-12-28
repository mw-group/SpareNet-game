if 'stress' in args:
    # temporary pose only, after glTF serialization
    scene.frame_set(1)
    rotate('arm1.R',(0,1,0),51)
    rotate('arm2.R',(0,1,0),43)
    rotate('hand.R',(1,0,0),-21)
    rotate('arm1.L',(0,1,0),-30)
    rotate('arm2.L',(1,0,0),-42)
    rotate('leg1.L',(1,0,0),-37)
    rotate('leg1.R',(1,0,0),24)
    rotate('leg2.R',(1,0,0),30)
    rotate('ear1.R',(0,1,0),-10)
    rotate('jaw',(1,0,0),14)
    bpy.context.view_layer.update()
    checks()
    for i,angle in enumerate([0,56,-145]):
        a=render('stress'+str(i),angle,3,800,800,1.52,(0,0,.69))
        savepic('tmp/poseproof%d.png'%i,flat(a))
elif 'emote' in args:
    scene.frame_set(1)
    rig.animation_data.action=None
    for name in ('open','blink','grin','pout','scream','tongue'):
        if 'single' in args and name not in args:continue
        print('TEST',name)
        expression(name)
        checks()
        pic=render('emote_'+name,0,0,856,560,.775,(0,-.12,.876))
        savepic('tmp/test_'+name+'.png',flat(pic))
        if name in ('tongue','pout','scream'):
            pic=render('profile_'+name,-52,3,570,461,.512,(0,-.236,.847))
            savepic('tmp/proof_'+name+'.png',flat(pic))
elif 'static' in args or 'inspect' in args:
    for i,a in enumerate([0,90,180,-50,-90,36,148]):
        if 'one' in args and i>0:break
        raw=render('turn'+str(i),a, [0,0,0,7,0,10,35][i],648,800,1.47)
        savepic('tmp/check%d.png'%i,flat(raw))
