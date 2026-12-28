def check_pose(name,frame,ret=False):
    a=next(act for act in dst['animations'] if act['name']==name)
    gltf=deepcopy(dst['nodes'])
    for ch in a['channels']:
        i=ch['target']['node'];sp=a['samplers'][ch['sampler']]
        inp=readacc(dst,db,sp['input']);output=readacc(dst,db,sp['output'])
        gltf[i][ch['target']['path']]=output[np.argmin(abs(inp-frame/30))]
    from mathutils import Quaternion
    result={}
    def visit(i,base):
        n=gltf[i];q=n.get('rotation',[0,0,0,1])
        mat=base@Matrix.LocRotScale(Vector(n.get('translation',[0,0,0])),Quaternion((q[3],*q[:3])),Vector(n.get('scale',[1,1,1])))
        result[i]=mat
        for k in n.get('children',[]):visit(k,mat)
    for k in dst['scenes'][0]['nodes']: visit(k,Matrix.Identity(4))
    bind=readacc(dst,db,dst['skins'][0]['inverseBindMatrices'])
    if ret:return np.array([np.array(result[k]) @ ib.reshape(4,4).T for k,ib in zip(dst["skins"][0]["joints"],bind)])
    convert=Matrix.Rotation(pi/2,4,'X')
    pose(name,frame)
    errors={}
    for i,(idx,b) in enumerate(zip(dst['skins'][0]['joints'],joints(dst))):
        actual=convert@result[idx]@Matrix(bind[i].reshape(4,4).T.tolist())@convert.inverted()
        rot=rig.pose.bones[b]
        expected=rot.matrix@rot.bone.matrix_local.inverted()
        errors[b]=abs(np.array(actual)-np.array(expected)).max()
    return max(errors.values())
print('motion correspondence',max(check_pose(n,int(length*16)) for n,length in result.items()))
pose()
