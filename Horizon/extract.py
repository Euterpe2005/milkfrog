import bpy as b,numpy as np
from pathlib import Path
D=Path(__file__).parent
skin=b.data.objects['Mallow • continuous skin']
m=skin.data
v=np.zeros((len(m.vertices),3),np.float32);m.vertices.foreach_get('co',v.ravel())
e=np.empty((len(m.edges),2),np.int32);m.edges.foreach_get('vertices',e.ravel())
for g in skin.vertex_groups:print(g.name,g.index)
w=np.zeros((len(v),len(skin.vertex_groups)),np.float32)
for a in m.vertices:
 for k in a.groups:w[a.index,k.group]=k.weight
np.savez(D/'cache'/'rest.npz',v=v,e=e,w=w,names=list(skin.vertex_groups.keys()))
print(v.min(0),v.max(0))
