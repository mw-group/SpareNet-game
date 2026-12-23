# Boolean cuts leave a few small, disconnected sections of the original
# paint guides. Crop and repack them independently before sampling.
groups=defaultdict(set)
for j,k in enumerate(tag):groups[k].add(j)
bounds={}
runpart('split.py')
def separate_charts():
    for k,faces in groups.items():
        edge=defaultdict(list)
        for j in faces:
            coords=UV[j]
            for i,a in enumerate(coords):
                b=coords[i-1]
                e=tuple(sorted((tuple(np.round(a,6)),tuple(np.round(b,6)))))
                edge[e].append(j)
        graph=defaultdict(set)
        for ids in edge.values():
            for i in ids:graph[i].update(ids)
        independent=split_turns(faces)
        parts=[{i} for i in sorted(independent)]
        faces.difference_update(independent)
        while faces:
            todo={faces.pop()};piece=set(todo)
            while todo:
                todo=set.union(*(graph[i] for i in todo))&faces
                piece|=todo;faces-=todo
            parts.append(piece)
        dims=np.array(tiles[k])
        for j,piece in enumerate(sorted(parts,key=len,reverse=True)):
            name=k if not j else k+'@'+str(j)
            uv=np.vstack([UV[i] for i in piece])
            corner=np.min(uv,axis=0);size=np.max(uv,axis=0)-corner
            size=np.maximum(size,.00002)
            bounds[name]=(corner,size)
            tiles[name]=tuple(np.maximum(8,np.ceil(dims*size)).astype(int).tolist())
            for h in piece:
                tag[h]=name
                UV[h]=[(p-corner)/size for p in UV[h]]
    print('connected UV islands',len(tiles))
separate_charts()
