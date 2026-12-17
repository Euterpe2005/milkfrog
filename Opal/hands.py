import bpy as b,bmesh,numpy as np,sys,time
from mathutils import Euler,Vector as V,Matrix
from math import *
from pathlib import Path
D=Path(__file__).resolve().parent;C=D/'cache'
S=b.context.scene;O=b.data.objects;S.frame_set(1)
S.render.filepath='//Opal/frames/'
root=O['Walk path'];head=O['Expression'];rig=O['Mallow | Pose'];skin=O['Mallow • continuous skin']
eyes=[O['Blink'],O['Blink.001']]
def sm(x):x=max(0,min(1,x));return x*x*(3-2*x)
def active(o):
 b.ops.object.select_all(action='DESELECT');o.select_set(True);b.context.view_layer.objects.active=o
def smooth(v):
 t=np.clip(v,0.,1.);return t*t*(3.-2.*t)
# Round the lower flanks and make the transition across the scapula broad and continuous.
m=skin.data
v=np.empty((len(m.vertices),3),'f4');m.vertices.foreach_get('co',v.ravel())
x,y,z=v.T;ax=np.abs(x)
a=np.load(D.parent/'Horizon'/'cache'/'weights.npz')
arm=a['Reach1']+a['Forearm1']+a['Reach-1']+a['Forearm-1']
bel=smooth((z-.46)/.52)*smooth((1.99-z)/.55)
x*=1.+.061*bel*(1-.27*arm)
y+=.097*(y-.135)*bel*(1-arm)
x+=np.sign(x)*arm*(.013+.013*smooth((1.57-z)/.39))
inter=smooth((.15-y)/.19)*smooth((z-1.15)/.33)*smooth((1.94-z)/.23)
y-=inter*.041*np.exp(-((ax-.425)/.117)**2)
# Taper both wrists into the base of a new palm.
gate=smooth((1.138-z)/.151)*smooth((ax-.49)/.038)*smooth((arm-.47)/.3)
x+=gate*(np.sign(x)*.646-x)*.32
y+=gate*(.149-y)*.28
m.vertices.foreach_set('co',v.ravel());m.update()
for side in [-1,1]:
 k=str(side);palm=bmesh.new()
 def oval(center,r,angle=0):
  mat=Matrix.Translation(V(center))@Matrix.Rotation(angle,4,'Y')@Matrix.Diagonal((*r,1.))
  bmesh.ops.create_uvsphere(palm,u_segments=24,v_segments=16,radius=1,matrix=mat)
 def blob(x,y,z,rx,ry,rz,ang=0):oval((side*(.646+x),.146+y,z),(rx,ry,rz),side*ang)
 blob(0,0,1.014,.07,.071,.098)
 blob(0,0,.958,.078,.067,.097)
 blob(.004,0,.907,.102,.059,.089)
 for xx,zz,splay,width in [(-.060,.832,.17,.0315),(.007,.815,-.021,.033),(.072,.836,-.195,.0298)]:
  blob(xx,-.003,zz,width,.038,.073,splay)
 blob(-.102,.014,.892,.035,.044,.072,.555)
 blob(-.131,.009,.852,.028,.033,.045,.33)
 mesh=b.data.meshes.new('Remesh');palm.to_mesh(mesh);palm.free()
 obj=O.new('Temporary hand',mesh);S.collection.objects.link(obj);active(obj)
 mesh.remesh_voxel_size=.0043;b.ops.object.voxel_remesh()
 mod=obj.modifiers.new('Relax','SMOOTH');mod.iterations=7;mod.factor=.7
 b.ops.object.modifier_apply(modifier=mod.name)
 # Bridge the new palm to the original wrist, preserving a single surface.
 active(skin);bm=bmesh.new();bm.from_mesh(m)
 dead=[p for p in bm.verts if p.co.x*side>.493 and .745<p.co.z<1.015 and p.co.y>-.012 and arm[p.index]>.35] if side==-1 else []
 # Select wrist vertices by group, independent of changed mesh indices.
 dv=bm.verts.layers.deform.active;g=skin.vertex_groups['Forearm'+k].index
 dead=[p for p in bm.verts if p.co.z<1.019 and p[dv].get(g,0)>.51]
 bmesh.ops.delete(bm,geom=dead,context='VERTS')
 edge1=[e for e in bm.edges if e.is_boundary and e.verts[0].co.x*side>.48 and abs(e.verts[0].co.z-1.02)<.057]
 new=bmesh.new();new.from_mesh(obj.data);bmesh.ops.delete(new,geom=[p for p in new.verts if p.co.z>.99],context='VERTS')
 mapping={p:bm.verts.new(p.co) for p in new.verts}
 for face in new.faces:
  nf=bm.faces.new([mapping[p] for p in face.verts]);nf.smooth=True
 edge2=[bm.edges.get(tuple(mapping[u] for u in ed.verts)) for ed in new.edges if ed.is_boundary]
 print('wrist',k,len(edge1),len(edge2),flush=True)
 for p in mapping.values():p[dv][g]=1
 res=bmesh.ops.bridge_loops(bm,edges=edge1+edge2)
 for face in res['faces']:face.smooth=True
 bmesh.ops.recalc_face_normals(bm,faces=list(res['faces']))
 seam=[p for p in bm.verts if .941<p.co.z<1.08 and p.co.x*side>.525]
 for _ in range(20):bmesh.ops.smooth_vert(bm,verts=seam,factor=.61,use_axis_x=True,use_axis_y=True,use_axis_z=True)
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 print('boundary',sum(e.is_boundary for e in bm.edges))
 bm.to_mesh(m);bm.free();new.free();O.remove(obj,do_unlink=True)
active(rig);b.ops.object.mode_set(mode='EDIT')
for s in [-1,1]:
 k=str(s)
 hand=rig.data.edit_bones.new('Wrist'+k);hand.head=(s*.646,.146,.996);hand.tail=(s*.646,.146,.812);hand.parent=rig.data.edit_bones['Forearm'+k]
b.ops.object.mode_set(mode='OBJECT')
for s in [-1,1]:
 k=str(s);rig.pose.bones['Wrist'+k].rotation_mode='XYZ'
 fore=skin.vertex_groups['Forearm'+k];wr=skin.vertex_groups.new(name='Wrist'+k)
 ids=[p.index for p in m.vertices if p.co.z<1.082 and p.co.x*s>.493 and any(g.group==fore.index and g.weight>.32 for g in p.groups)]
 for j in ids:
  t=sm((1.089-m.vertices[j].co.z)/.148)
  fore.add([j],1-t,'REPLACE');wr.add([j],t,'REPLACE')
  c=sm((m.vertices[j].co.z-.914)/.159)
  m.color_attributes['Tint'].data[j].color=(*((1-c)*np.array([.089,.051,.023])+c*np.array([.986,.558,.033])),1.)
print('skin',len(m.vertices),flush=True)
active(skin)
# A broad smooth transition from the back into the arm roots.
for mod in skin.modifiers:
 if mod.type=='SMOOTH':mod.iterations=24
g=skin.vertex_groups.new(name='Soft scapula')
for p in m.vertices:
 x,y,z=p.co;t=sm((abs(x)-.173)/.193)*sm((1.97-z)/.216)*sm((z-1.28)/.224)
 if t>.002:g.add([p.index],t,'REPLACE')
mod=skin.modifiers.new('Shoulder roll-off','SMOOTH');mod.factor=.81;mod.iterations=98;mod.vertex_group=g.name
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(C/'Soft.blend'))
