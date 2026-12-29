# Charts in native texels. 20 px between rectangular domains, including the small end caps.
charts={'body':(16,16,4064,1800),'pump':(16,1840,1384,1088),'barrel':(1424,1840,2656,586),'tube':(1424,2450,2656,478)}
sizes=dict(butt=(244,675),face=(228,374),well=(762,320),well1=(132,187),well2=(132,187),
           bore=(225,265),boreend=(78,78),tube1=(86,86),tube2=(160,160),clamp=(276,506),
           pumpin=(560,140),bow=(942,280),trigger=(280,232),bolt=(681,416),carrier=(554,299),
           blade=(275,252),blade1=(105,72),blade2=(100,140),leaf=(294,670),leaf1=(339,133),leaf2=(305,127))
for i in range(5):
    sizes['case%d'%i]=(465,450)
    sizes['primer%d'%i]=(161,161)
    sizes['crimp%d'%i]=(155,155)
for l in ('bolt','carrier','trigger','bow'):
    sizes[l+'1']=sizes[l+'2']=(80,72)
def pack_uv():
    rects=[(16,2952,4100,4100)]
    for key,(dx,dy) in sorted(sizes.items(),key=lambda a:-max(a[1])):
        w,h=dx+20,dy+20
        avail=[(min(c-a-w,d-b-h),b,a) for a,b,c,d in rects if c-a>=w and d-b>=h]
        if not avail:raise ValueError(key)
        _,y,x=min(avail)
        charts[key]=(x,y,dx,dy)
        new=[]
        for a,b,c,d in rects:
            if c<=x or d<=y or a>=x+w or b>=y+h:new.append((a,b,c,d))
            else:
                if a<x:new.append((a,b,x,d))
                if b<y:new.append((a,b,c,y))
                if c>x+w:new.append((x+w,b,c,d))
                if d>y+h:new.append((a,y+h,c,d))
        rects=[q for q in set(new) if not any(r!=q and r[0]<=q[0] and r[1]<=q[1] and r[2]>=q[2] and r[3]>=q[3] for r in new)]
pack_uv()
