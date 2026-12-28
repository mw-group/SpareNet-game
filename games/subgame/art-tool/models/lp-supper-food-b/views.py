def inspect(m):
    data={k:m.readglb('out/'+k+'.glb') for k in m.order}
    m.preview(data,[(0,0),(180,0),(90,0),(-90,0)],'sides.png',sz=448,cw=355,ch=171,samples=5,img='galley.jpg')
    m.preview(data,[(-37,51),(135,54)],'turn.png',sz=555,cw=392,ch=278,samples=6,img='galley.jpg')
    m.preview(data,[(-15,52),(135,51)],'distance.png',sz=124,cw=114,ch=76,samples=8,img='galley.jpg')
