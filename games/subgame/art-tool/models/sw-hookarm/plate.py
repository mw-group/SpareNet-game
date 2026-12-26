"""Render all views of the model directly in a single emission pass."""
from moves import *
from studio import Sheet

def plate(models,objects,im,samples):
    w,h=1600,2760
    s=Sheet(models,objects,im,w,h)
    dark=(37,36,34);pale=(231,227,218);ink=(47,45,42);grey=(171,167,161)
    s.rect(-3,-3,w+6,h+6,dark,5)
    s.label(39,41,'THE HOOK ARM',39,pale,'LEFT',1.24)
    s.label(1560,40,'THE WEIGHING GATE    /    RULE  IV',19,pale,'RIGHT',1.27)
    s.rect(-3,79,1606,837,(194,190,182))
    for x,a,tag in [(208,0,'FRONT'),(594,-90,'PROFILE'),(993,180,'BACK'),(1393,-27,'THREE QUARTER')]:
        s.place(x,860,748,a,0 if a!=-27 else -4,mid=True)
        s.label(x,888,tag,16,ink,track=1.28)
    # One lens and the same nominal 520 px viewport for each neutral plate.
    for j,(c,fg) in enumerate([((0,0,0),pale),((123,121,118),pale),((235,232,225),ink)]):
        x=[0,534,1067][j]
        s.rect(x,916,[534,533,534][j],451,c)
        s.place(x+177,1306,363,mid=True,distance=3000)
        s.place(x+412,1306,108.9,mid=True,distance=10000)
        s.label(x+177,1339,'3 M',16,fg)
        s.label(x+412,1339,'10 M',16,fg)
    s.label(40,1394,'RANGE OF MOTION',19,pale,'LEFT',1.2)
    s.label(1560,1394,f'2.00 M    /    {sum(len(m.faces) for m in models):,} TRIANGLES'.replace(',', ' '),17,pale,'RIGHT')
    s.rect(-2,1420,1604,404,grey)
    for x,width,tag,a,text in [(122,199,'high',-8,'LIFT'),(398,358,'span',25,'SPAN'),
             (748,290,'across',-49,'CROSS'),(1077,307,'reach',-39,'REACH'),(1416,284,'twist',-36,'TURN   70°')]:
        s.place(x,1772,324,a,-7,test_pose(tag),fit=width)
        s.label(x,1799,text,16,ink,track=1.2)
    s.rect(-1,1826,1603,273,(197,193,186))
    s.place(550,2053,211,88,-3,test_pose('cast'),fit=987)
    s.place(1339,2053,202,68,-6,test_pose('kneel'),fit=442)
    s.label(550,2078,'CAST    /    7 M',16,ink)
    s.label(1339,2078,'KNEEL',16,ink)
    s.rect(-1,2101,1602,191,(213,210,203))
    for j in range(10):
        s.place(70+j*160,2274,163,39,-2,walk(3.3*j))
    s.label(38,2316,'WALK     /     2.9 M/S',17,pale,'LEFT',1.2)
    s.label(1559,2316,'33 FRAMES    /    30 FPS',17,pale,'RIGHT',1.2)
    s.rect(-1,2340,546,425,(137,134,130))
    s.place(288,4761,2400,-29,0,idle(19))
    s.rect(545,2340,1057,370,(182,178,171))
    for i,t in enumerate([1,22,39,63,80]):
        s.place(649+211*i,2689,322,0,-2,idle(t),mid=True)
    s.label(571,2734,'IDLE    /    90 FRAMES',17,pale,'LEFT',1.2)
    s.label(1572,2734,'3.0 S    /    30 FPS',17,pale,'RIGHT',1.2)
    s.render('out/sheet.png',samples)
