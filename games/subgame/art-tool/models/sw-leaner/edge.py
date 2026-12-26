p='paint.py'
s=open(p).read().replace('rim,head,shade=d.T','rim,head,shade,ax,ay,az=d.T')
s=s.replace('    v=lerp(v,np.maximum(v,239','''    # A few strokes placed specifically for the lean. Use normals in the loaded pose
    # so that the glancing ribbon remains visible on both front and back.
    leanedge=sm(.27,.076,abs(ay+.028*dry))
    outer=sm(.32,.84,rim)
    trousers=sm(411,460,h)*sm(746,696,h)*sm(100,132,abs(x))*sm(203,167,abs(x))
    thrust=sm(166,228,abs(x))*sm(468,530,h)*sm(604,584,h)
    boundary=sm(.34,.81,ax*np.sign(x))
    outer=np.maximum(outer,boundary*np.maximum(trousers,thrust))
    scratch=sm(-.48,.20,grain(x/13+y/16,h/23)+.17*dry+.23*texture)
    coverage=leanedge*outer*(.12+.88*scratch)
    stroke*=1-.48*sm(240,341,h)*sm(887,811,h)
    stroke=np.maximum(stroke,coverage*sm(72,114,h)*sm(905,870,h)*.97)
    # Dry, cresting edge on the hair and back of the head
    stroke*=1-.78*hair
    cap=sm(23,9,h+3*dry+3*chop)*sm(.10,.65,nz-.35*nx)*sm(-.55,.38,pen+.43*dry)
    stroke=np.maximum(stroke,cap)
    # shadow on the underside of the rope
    v*=1-.115*sm(276,330,h)*sm(474,420,h)*sm(200,135,abs(x))
    v=lerp(v,np.maximum(v,239''')
s=s.replace('    extra=np.column_stack((np.array(m.v)[ix],N,np.array(m.tex)[ix]))','''    import motion
    _,pose=motion.skinning(m,ix)
    loaded=pose(P,motion.idle(8))
    a,b,c=loaded[F].transpose(1,0,2)
    normals=np.zeros_like(P)
    q=np.cross(b-a,c-a);q/=np.maximum(1e-12,np.linalg.norm(q,axis=1)[:,None])
    for i in range(3):np.add.at(normals,F[:,i],q)
    normals/=np.maximum(1e-12,np.linalg.norm(normals,axis=1)[:,None])
    extra=np.column_stack((np.array(m.v)[ix],N,np.array(m.tex)[ix],normals))''')
open(p,'w').write(s)
p='sheet.py';s=open(p).read().replace('1024²','1024 x 1024').replace('scale=793,focus=(.285,-.29,1.444)','scale=770,focus=(.30,-.29,1.462)').replace('4*0','0')
open(p,'w').write(s)
