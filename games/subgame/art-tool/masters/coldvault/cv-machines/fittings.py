def tank():
    Body('tank')
    n=48
    # Rolled courses, seam welds and torispherical head
    S=[(0,.8),(.059,.8,trim('iron',6,.9,1)),(.168,.8,trim('bed',6,1,0)),
       (.184,.778,trim('bolt',6)),(.204,.736,trim('iron',12)),(.273,.736,trim('lip',6)),(.30,.745,'iron'),
       (.33,.745,None),(.838,.745,None),(.857,.763,'iron'),(.911,.763,trim('band',6,.07,.326)),
       (.929,.745,'bolt'),(1.351,.745,None),(1.476,.745,None),(1.67,.745,None),
       (1.861,.745,None),(1.986,.745,None),(2.371,.745,None),(2.389,.769,'iron'),
       (2.48,.769,trim('band',6,.07,.326)),(2.496,.752,'bolt'),(2.576,.741,None),(2.635,.718,None),
       (2.703,.67,None),(2.762,.602,None),(2.812,.524,None),(2.845,.431,None),
       (2.872,.336,None),(2.89,.218,None),(2.908,.206,trim('iron',2)),
       (2.908,.277,trim('iron',3)),(2.97,.277,trim('lip',3)),(2.97,.153,trim('iron',3)),
       (3,.136,trim('bolt',2))]
    for k in range(1,len(S)):
        if S[k][2]!=None:continue
        a,b=S[k-1][0],S[k][0]
        v=lambda z: .67+.32*(.84-z)/.54 if z<=.84 else .855-.83*(z-.929)/1.442 if z<2.49 else .52-.49*(z-2.496)/.394
        S[k]=(b,S[k][1],trim('pipe',12,v(a),v(b)))
    holes={k:range(33,39) for k in range(12,16)}
    S=[(p[0]-.070*max(0,p[0]-2.48)/.52,*p[1:]) for p in S]
    R=lathe('z' ,(0,0),n,S,None,'iron',holes)
    for idx in (9,18):
        for j in range(0,n,2):
            patch=rimloop(R,idx,idx+1,j,j+1)
            N=frame(patch)[3]
            if N.dot(avg(patch).xy.to_3d())<0:N=-N
            studs(patch,[(0,0)],.016 if idx==9 else .025,N,0,.015 if idx==9 else .027)
    bolts(R,31,12,.012,.016,0)
    p=rimloop(R,12,16,33,39)
    Q=lathe('y',(0,1.67),20,[(-.744,.237),(-.756,.226,'iron'),(-.756,.17,trim('iron',2)),(-.778,.155,'cord')])
    def boss(poly,j,n):
        # Extend the actual course coordinates into the rolled return.
        coords=[]
        for v0 in poly:
            u=.5+v0.x*.988
            coords.append((u,.855-.83*(v0.z-.929)/1.442))
        M.face(poly,'pipe',coords)
    socket(p,Q[0],boss)
    bolts(Q,1,10,.016,.015,1)
    H=lathe('y',(0,1.67),36,[(-.79,.162),(-.802,.19,'iron'),(-.836,.19,trim('iron',2,.24,.71)),
          (-.852,.181,'bolt'),(-.852,.160,trim('cord',2)),(-.837,.156,'iron')],None,'gauge')
    reduce_rings(Q[-1],H[0],'iron')
    # Bail on the top inspection hatch, swept along an inverted U
    path=[(-.089,0,3),(-.089,0,3.033),(-.077,0,3.05),(-.058,0,3.056),(.058,0,3.056),(.077,0,3.05),(.089,0,3.033),(.089,0,3)]
    loop=swept([(x,y,z-.07) for x,y,z in path],.014,6,'iron')
    pierce(R[-1],[loop[0],loop[-1]])
    finish()

def reel():
    Body('cable-drum')
    n=40
    cheeks=[]
    for sign in [-1,1]:
        # Timber cheeks are single full discs. An open continuous bore runs through the hub.
        spec=[(.4,.081),(.4,.149,trim('iron',2)),(.382,.162,'bolt'),(.382,.577,disk('reel',.27,.962)),
              (.372,.6,'oak'),(.31,.60,trim('oak',5)),(.297,.582,'oak'),(.297,.451,disk('reel',.97,.752))]
        Q=lathe('y',(0,.60),n,[(a*sign,b,*v) for a,b,*v in spec])
        for j in range(0,n,5):
            p=rimloop(Q,2,3,j,j+1)
            h=avg(p);h.x*=1.17;h.z=.60+(h.z-.60)*1.17
            pierce(p,[screw(h,(0,sign,0),.026,.018,1)])
        cheeks.append(Q)
    a,b=cheeks
    bridge(a[0],b[0],trim('shadow',4))
    last=a[-1]
    for k in range(1,25):
        y=lerp(-.297,.297,k/24)
        q=axring('y',(0,.60),y,.47 if k%2 else .451,n) if k<24 else b[-1]
        bridge(last,q,trim('wire',10,((k-1)%16)/16,((k-1)%16+1)/16))
        last=q
    finish()
