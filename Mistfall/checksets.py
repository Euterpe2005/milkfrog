"""Conservative camera clearance test on static geometry, including between samples."""
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree

cache = Path(__file__).resolve().parent / "cache"
import sys
from voyage import takes,sets
j=int(sys.argv[1])
start=min(f for f,n,*_ in takes if n==j)
end=min([f for f,n,*_ in takes if n>j]+[8445])
path=np.load(cache/'voyage.npy')[start-2401:end-2401,16:19].astype(float)
tree = cKDTree(path)
step = np.linalg.norm(np.diff(path,axis=0),axis=1)
# The half diagonal of the near plane frustum is smaller than 0.09.
limit = .11 + min(.13,step[step < .3].max()/2)
print("Frames",len(path),"travel",step.sum(),"max step",step.max(),"test radius",limit)
def dot(a,b):return (a*b).sum(-1)
def edge(a,b):
    d=b-a
    s=np.clip(-dot(a,d)/np.maximum(dot(d,d),1e-26),0,1)
    p=a+s[:,None]*d
    return dot(p,p)
def dist2(a,b,c):
    n=np.cross(b-a,c-a)
    nn=dot(n,n)
    inside=(nn>1e-26)
    for x,y in ((a,b),(b,c),(c,a)):
        inside &= dot(np.cross(x,y),n)>=0
    return np.where(inside,dot(n,a)**2/np.maximum(nn,1e-26),
                    np.minimum(np.minimum(edge(a,b),edge(b,c)),edge(c,a)))
for name in [sets[j],'green-'+sets[j]]+(['silverspray'] if j==4 else ['petalraft'] if j==3 else []):
    obj=np.load(cache/(name+'.npz'))
    v=obj['v'];idx=obj['idx']
    if name=='gardenlake':
        from garden import refine
        from koi import remove_plain_lights
        refine(v)
        idx=remove_plain_lights(v,idx)
        idx=idx[~np.isin(v[idx[:,0],9],[71,72])]
    near=set()
    for start in range(0,len(idx),80000):
        tri=v[idx[start:start+80000],:3].astype(float)
        mid=tri.mean(axis=1)
        rad=np.sqrt(((tri-mid[:,None])**2).sum(-1).max(-1))+limit
        mask=tree.query(mid)[0]<=rad
        if not mask.any():continue
        pts=tree.query_ball_point(mid[mask],rad[mask])
        ids=np.concatenate(pts).astype(int)
        subset=np.repeat(tri[mask],[len(p) for p in pts],axis=0)-path[ids,None]
        hit=dist2(*subset.transpose(1,0,2))<limit**2
        near.update(ids[hit]+min(f for f,n,*_ in takes if n==j))
    print(name,len(idx),"near frames",sorted(map(int,near))[:30],flush=True)
