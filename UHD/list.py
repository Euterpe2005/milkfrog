import bpy as b,collections
S=b.context.scene
for c in b.data.collections:
 print(c.name,collections.Counter(o.name.split('.')[0] for o in c.objects))
 for o in c.objects:
  if o.type=='MESH' and not '.' in o.name:print(o.name,len(o.data.vertices),o.parent and o.parent.name, list(o.data.color_attributes.keys()),o.active_material and o.active_material.name,tuple(round(x,3) for x in o.active_material.diffuse_color) if o.active_material else None)
print(S.sequence_editor,S.frame_end)
for p in b.data.objects['Mallow | Pose'].data.bones: print(p.name,p.head_local,p.tail_local,p.parent and p.parent.name,p.matrix_local.to_3x3()[:])
