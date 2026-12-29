# Four falls. Primary contact, separate shoulder and head follow-through, final settle.
# Use actual skinning for clearance (including the shield), not a skeleton capsule.
def init_skin():
    groups=[]
    for m in j['meshes'][0]['primitives']:
        a={k:acc(j,binary,idx) for k,idx in m['attributes'].items()}
        xyz=a['POSITION'][:,[0,2,1]]*[1,-1,1]
        xyz=np.column_stack([xyz,np.ones(len(xyz))])
        groups.append((xyz,a['JOINTS_0'].astype(int),a['WEIGHTS_0']))
    return [np.vstack(x) for x in zip(*groups)]
xyz,jn,wt=init_skin()
soles={s:xyz[(xyz[:,2]<.061)&(xyz[:,0]*s>0),:3]-np.array(r['foot'+side[s]]) for s in side}
def skin(p):
    p.finish()
    mats=[]
    for n in names:
        mat=p.q[n].to_matrix().to_4x4()
        mat.translation=p.p[n]-p.q[n]@r[n]
        mats.append(mat)
    return np.einsum('nijk,nk,ni->nj',np.array(mats) [jn,:3,:],xyz,wt)
def level(q,first,last,dz,w):
    delta=r[last]-r[first]
    v=q@delta
    L=v.length
    h=max(-L*.97,min(L*.97,dz))
    v2=v.xy.normalized()*sqrt(L*L-h*h)
    return q.slerp(swing(v,v2.to_3d()+Z*h)@q,w)
def fall(p,name,t):
    front=name=='out-front';back=name=='out-back'
    curled=name=='out-crouch'
    banked=not(front or back)
    low=1 if curled else 0
    start=Pose();base(start,0,low);relax(start,11*low,18+37*low,3*low,.46);start.finish()
    # t, hip travel, height, pelvis tilt, coat tilt, thigh, shin, boot, upper arm, lower arm, flare
    if front:
        keys=[(0,-.033,.854,3,8,-10,13,0,0,-3,0),
              (.14,.001,.785,5,23,-20,31,8,-17,-41,8),
              (.31,.046,.55,14,36,-16,72,54,-21,-68,20),
              (.414,.174,.421,22,48,13,99,80,-34,-83,26),
              (.50,.279,.425,40,67,34,105,88,-14,-72,33),
              (.626,.49,.09,86,100,84,109,107,36,-47,53),
              (.68,.507,.15,90,88,90,115,117,43,-61,56),
              (.785,.514,.09,89,92,89,94,92,56,-69,57),
              (.87,.514,.09,88,91,89,93,91,56,-70,57)]
    elif back:
        keys=[(0,-.033,.854,3,8,-10,13,0,0,-3,0),
              (.12,-.079,.821,-4,-16,-35,10,0,-13,-37,10),
              (.276,-.216,.604,-18,-19,-63,24,-2,-31,-57,14),
              (.44,-.384,.12,-54,-18,-104,4,-21,-30,-48,25),
              (.50,-.41,.18,-55,-40,-112,-15,-36,-48,-63,19),
              (.605,-.429,.088,-78,-98,-102,-63,-60,-69,-79,21),
              (.675,-.443,.104,-87,-81,-110,-70,-71,-57,-58,27),
              (.775,-.457,.085,-87,-91,-98,-84,-78,-74,-83,23),
              (.87,-.46,.085,-86,-89,-97,-83,-76,-73,-81,23)]
    elif curled:
        keys=[(0,-.144,.61,10,30,-53,45,0,-10,-36,4),
              (.19,-.189,.514,11,41,-69,48,5,4,-47,10),
              (.373,-.212,.227,3,31,-91,41,23,7,-62,11),
              (.50,-.243,.17,-6,23,-89,38,24,9,-77,13),
              (.604,-.255,.12,-11,37,-79,34,22,3,-88,14),
              (.683,-.252,.17,-9,27,-75,44,24,-6,-98,16),
              (.81,-.254,.12,-3,33,-71,38,32,-14,-94,14),
              (.88,-.254,.12,-3,32,-70,36,32,-14,-94,14)]
    else:
        keys=[(0,-.033,.854,3,8,-10,13,0,0,-3,0),
              (.16,-.015,.76,7,10,-29,27,3,-9,-32,9),
              (.36,-.059,.589,0,16,-48,31,7,-12,-57,14),
              (.474,-.091,.31,-2,19,-47,28,12,-15,-64,21),
              (.58,-.129,.12,3,11,-29,22,8,-16,-67,15),
              (.656,-.131,.162,6,8,-33,25,21,-18,-81,17),
              (.805,-.139,.113,6,13,-29,17,15,-22,-91,10),
              (.865,-.139,.113,6,12,-29,16,15,-22,-91,10)]
    f,h,pel,coat,thigh,shin,foot,u,v,spread=curve(t,*keys)
    w=ease(0,.22,t)
    impact=ease(.26,.63,t)
    turn=(-1 if curled else 1)
    if banked:
        x,roll,shoulders=curve(t,(0,.013,1,-1),(.148,.048,4,16),(.31,.138,16,36),(.465,.265,41,57),(.582,.371,84,97),(.67,.403,85,79),(.775,.43,89,87),(.868,.43,88,87))
        if curled:x*=.76
        x*=turn;roll=(roll-1.5*impact)*turn;shoulders=(shoulders+12*impact)*turn
    else:
        x=.013+(.092 if front else -.064)*ease(0,.71,t)
        roll=3*sin(pi*min(1,t/.79))*(-1 if back else 1)
        shoulders=roll*1.8
    if not t:
        p.__dict__.update(start.__dict__);return
    yaw=-10+9*ease(0,.47,t)
    qH=ry(roll)@rz(yaw)@rx(pel)
    qC=ry(shoulders)@rz(yaw-3+5*impact)@rx(coat)
    p.set('hips',qH,pt(x,f,h))
    for bone,k in [('spine',.42),('chest',.77),('chest2',1)]:p.set(bone,qH.slerp(qC,k))
    if front:head=curve(t,(0,-6,0),(.28,-14,5),(.45,-9,9),(.61,-11,64),(.68,-20,70),(.82,-4,68))
    elif back:head=curve(t,(0,-6,0),(.26,14,-4),(.52,27,-14),(.61,19,-12),(.657,-5,-18),(.729,13,-24),(.845,7,-32))
    else:head=curve(t,(0,-6,0),(.33,-2,5),(.54,22,4),(.627,7,9),(.729,11,15),(.856,13,14))
    p.set('neck',qC@ry(turn*19*impact if banked else 0)@rx(head[0]*.45)@rz(head[1]*.55))
    p.set('head',qC@rx(head[0])@rz(head[1])@ry(-turn*7*impact if banked else 0))
    for s in side:
        tag=side[s]
        # During the first phase the player still has purchase on the ground.
        pivot=start.p['foot'+tag]
        p.solve(s,pivot,pt(.26*s,1,0),start.q['foot'+tag],False,13*s)
        blend=ease(.14,.41 if front else .489,t)
        if banked:
            top=turn*s<0
            z=ry(roll)
            a=z@rx(thigh+(-26 if top else 13)*impact)@ry(-s*(3 if top else -1)*impact)
            b=z@rx(shin+(5 if top else 2)*impact)@ry(s*4*impact)
            c=z@rx(foot+(5 if top else -6)*impact)
        else:
            offset=13*s*ease(.14,.375,t)*(1-impact*.86)
            a=rz(s*(11 if front else -11))@rx(thigh+offset-(8 if back and s==1 else 0)*impact)
            b=rz(s*(9 if front else -14))@rx(shin-offset+(12 if back and s==1 else 0)*impact)
            c=rz(s*(26 if front else -12))@rx(foot+4*s*impact)@ry(20*s*impact)
        if back:
            a=a.slerp(rz(-s*13)@rx(-129-4*s),ease(.22,.43,t)*(1-ease(.46,.64,t)))
            # tuck heels back as the seat strikes, then open and let the legs slide out
            shinGoal=curve(t,(.18,0),(.40,-30),(.45,-46),(.53,-57),(.60,-76),(.71,-77),(.87,-89))[0]
            b=b.slerp(rz(-s*12)@rx(shinGoal),ease(.24,.38,t)*(1-ease(.62,.8,t)))
            dz=(a@(r['leg2'+tag]-r['leg1'+tag])).z
            b=level(b,'leg2'+tag,'foot'+tag,-.016-dz+(.025 if s==-1 else 0),ease(.41,.485,t))
        if front:
            c=c@rx(40*ease(.7,.86,t))
            b=level(b,'leg2'+tag,'foot'+tag,.014+.19*math.exp(-((min(t,.87)-.66)/.075)**2),ease(.57,.81,t))
        if banked:
            a=level(a,'leg1'+tag,'leg2'+tag,(-.126 if top else -.01),ease(.43,.61,t))
            b=level(b,'leg2'+tag,'foot'+tag,(-.075 if top else -.012),ease(.43,.61,t))
        for n,q in zip(('leg1','leg2','foot'),(a,b,c)):
            p.set(n+tag,p.q[n+tag].slerp(q,blend))
        shoulder(p,s,7*w+(44*impact if banked and turn*s>0 else 0),2*w)
        if banked:
            top=turn*s<0
            b1=(5 if top else 33)*impact;b2=(13 if top else 19)*impact
            q1=ry(shoulders)@ry(s*b1)@rx(u+(10 if top else -78)*impact)
            q2=ry(shoulders)@ry(s*b2)@rx(v+(-9 if top else -47)*impact)
            hand=ry(shoulders)@rx(v+(-24 if top else -51)*impact)
        elif front:
            q1=rz(s*(spread+11))@rx(u+(27+12*s)*impact)
            q2=rz(s*(17*s))@rx(v-(16+6*s)*impact)
            hand=rz(16)@rx(v-18*impact)@ry(40*s*impact)
        else:
            q1=rz(-s*spread)@rx(u-(9-2*s)*impact)
            q2=rz(-s*(spread+14*s))@rx(v-7*impact)
            hand=rz(-s*31)@rx(v-10*impact)@ry(43*s*impact)
        if banked:
            settle=ease(.36,.577,t)
            q1=level(q1,'arm1'+tag,'arm2'+tag,-.123 if top else .025,settle)
            q2=level(q2,'arm2'+tag,'hand'+tag,-.147 if top else -.018,settle)
            hand=level(hand,'hand'+tag,'fingers1'+tag,.013 if top else -.006,settle)
        else:
            settle=ease(.45,.61,t)
            q1=level(q1,'arm1'+tag,'arm2'+tag,-.074 if front else -.052,settle)
            q2=level(q2,'arm2'+tag,'hand'+tag,-.016 if front else -.023,settle)
            hand=level(hand,'hand'+tag,'fingers1'+tag,-.012,settle)
        for n,q in zip(('arm1','arm2','hand'),(q1,q2,hand)):
            p.set(n+tag,start.q[n+tag].slerp(q,w))
        fingers(p,s,.46-.17*impact)
    p.finish()
    floor=skin(p)[:,2].min()
    shift=-floor*(1 if floor<0 else ease(.36,.61,t))
    p.p={n:v+Z*shift if n!='root' else v for n,v in p.p.items()}
