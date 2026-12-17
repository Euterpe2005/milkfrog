import bmesh
from mathutils import Matrix
# Door-local model units, right-handed coordinate system. +Y towards the inner hall.
pivot=V((.67,-.226,1.773))
major=.148; minor=.020
def hinge(f):
 a=np.load(D.parent/'Horizon/cache/camera.npy')[f-1,19:35].reshape(4,4).copy()
 a[1,3]-=float(np.load(D/('origin%d.npy'%f))[1])
 return Matrix(a.tolist())
def tilt(f):
 return .265 if f==458 else .196
def ring(f):
 return Matrix.Translation(pivot)@Matrix.Rotation(-tilt(f),4,'X')@Matrix.Translation((0,0,-major))
def bottom(f):
 return ring(f)@V((0,0,-major))
def knocker(v,i):
 # Remove only the old fixed loop. Move escutcheon, collar, pin and studs as a unit.
 assert len(v)==16384
 i=i[~np.any((i>=12904)&(i<13672),axis=1)]
 v[11814:12904,2]+=.213
 return i
def part(name,loc,col,metal,rough):
 o=b.context.object;o.name=name
 mt=mat(name,rough,.42,col);nt=mt.node_tree
 bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
 bs.inputs['Metallic'].default_value=metal
 tex=nt.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=58;tex.inputs['Detail'].default_value=5
 coord=nt.nodes.new('ShaderNodeTexCoord');nt.links.new(coord.outputs['Object'],tex.inputs[0])
 bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.0007;bump.inputs['Strength'].default_value=.27
 nt.links.new(tex.outputs[0],bump.inputs['Height']);nt.links.new(bump.outputs[0],bs.inputs['Normal'])
 o.data.materials.append(mt);o.matrix_world=loc
 for p in o.data.polygons:p.use_smooth=True
 return o
def fitring(f):
 H=hinge(f)
 b.ops.mesh.primitive_torus_add(major_radius=major,minor_radius=minor,major_segments=160,minor_segments=32)
 o=part('Moving ring',H@ring(f)@Matrix.Rotation(pi/2,4,'X'),(.48,.205,.050),.834,.288)
 for x in [-.043,.043]:
  b.ops.mesh.primitive_cylinder_add(vertices=56,radius=.032,depth=.022)
  part('Ferrule',H@Matrix.Translation(pivot+V((x,.0,.0)))@Matrix.Rotation(pi/2,4,'Y'),(.278,.11,.032),.72,.24)
 b.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=22,radius=1.)
 part('Socket',H@Matrix.Translation(pivot+V((0,.012,0)))@Matrix.Diagonal((.053,.053,.049,1)),(.25,.093,.023),.72,.27)
 for s0 in [-1,1]:
  for j in range(3):
   ang=s0*(.79+.059*j)
   q=Matrix.Rotation(ang,4,'Y')
   b.ops.mesh.primitive_torus_add(major_radius=minor,minor_radius=.0021,major_segments=32,minor_segments=10)
   part('Chased gold',H@ring(f)@q@Matrix.Translation((0,0,-major))@Matrix.Rotation(pi/2,4,'Y'),(.751,.392,.106),.83,.26)
 return o

def grip(hero,f):
 H=hinge(f);F=H@Matrix.Translation(bottom(f))
 bm=bmesh.new();bm.from_mesh(hero.data);bm.verts.ensure_lookup_table()
 # Single circular cut in the narrow wrist, before any finger branch.
 inv=F.inverted()
 dead=[p for p in bm.verts if p.co.x>.525 and p.co.z>1.25 and p.co.z<1.72 and (inv@p.co).y>-.184]
 bmesh.ops.delete(bm,geom=dead,context='VERTS')
 border=[e for e in bm.edges if e.is_boundary and e.verts[0].co.x>.518 and abs((inv@e.verts[0].co).y+.184)<.024]
 wrist=np.array([list(inv@ed.verts[0].co) for ed in border])
 print('wrist',len(border),wrist.min(0),wrist.max(0),flush=True)
 # Build grouped fingertip pads around the curved bar, with the thumb on the near side.
 palm=bmesh.new()
 def blob(x,y,z,sx,sy,sz,rx=0.,rz=0.):
  T=Matrix.Translation((x,y,z))@Matrix.Rotation(rz,4,'Z')@Matrix.Rotation(rx,4,'X')@Matrix.Diagonal((sx,sy,sz,1))
  bmesh.ops.create_uvsphere(palm,u_segments=24,v_segments=16,radius=1.,matrix=T)
 mid=.5*(wrist.min(0)+wrist.max(0))
 blob(mid[0]*.64,-.157,mid[2]*.72+.014,.060,.086,.059)
 blob(.002,-.108,.053,.062,.089,.055)
 blob(0.,-.058,.054,.068,.068,.048)
 blob(.001,-.021,.064,.065,.055,.042)
 # Three very shallow lobes make the silhouette read as one soft, webbed hand.
 for cx,rad,stop in [(-.040,.027,2.12),(.002,.028,2.28),(.043,.026,2.04)]:
  for phi in np.linspace(-.35,stop,12):
   h=major-sqrt(major**2-cx*cx)
   radius=.047+.004*max(0,cos(phi))
   blob(cx,radius*sin(phi),radius*cos(phi)+h,rad,.029,.026,-phi)
 # Opposable thumb follows the same inner edge as the hand at rest.
 blob(-.046,-.084,.025,.031,.05,.033,-.57,-.13)
 blob(-.051,-.057,.001,.026,.038,.025,-.83)
 blob(-.046,-.035,-.022,.024,.034,.024,-.64)
 blob(-.043,-.014,-.035,.023,.027,.021,-.31)
 mesh=b.data.meshes.new('Touch');palm.to_mesh(mesh);palm.free()
 ob=link('Touch',mesh);b.ops.object.select_all(action='DESELECT');ob.select_set(True);b.context.view_layer.objects.active=ob
 mesh.remesh_voxel_size=.0032;b.ops.object.voxel_remesh()
 mod=ob.modifiers.new('Relax','SMOOTH');mod.factor=.77;mod.iterations=12
 b.ops.object.modifier_apply(modifier=mod.name)
 hand=bmesh.new();hand.from_mesh(ob.data)
 bmesh.ops.delete(hand,geom=[p for p in hand.verts if p.co.y<-.164],context='VERTS')
 # Contact projection on the torus, in the tilted ring's own coordinates.
 A=ring(f).inverted()@Matrix.Translation(bottom(f));B=A.inverted()
 def clamp_to_ring(p):
  w=A@p
  d=hypot(w.x,w.z)
  center=V((w.x*major/d,0.,w.z*major/d));r=w-center
  if r.length<minor+.00042:w=center+r.normalized()*(minor+.00042)
  return B@w
 mp={p:bm.verts.new(F@clamp_to_ring(p.co)) for p in hand.verts}
 for face in hand.faces:bm.faces.new([mp[v] for v in face.verts]).smooth=True
 border2=[bm.edges.get(tuple(mp[t] for t in e.verts)) for e in hand.edges if e.is_boundary]
 bridge=bmesh.ops.bridge_loops(bm,edges=border+border2)
 for face in bridge['faces']:face.smooth=True
 seam=[p for p in bm.verts if p.co.x>.505 and -.253<(inv@p.co).y<-.097 and 1.29<p.co.z<1.73]
 for _ in range(59):bmesh.ops.smooth_vert(bm,verts=seam,factor=.73,use_axis_x=True,use_axis_y=True,use_axis_z=True)
 # Fair the ring of vertices on both sides of the seam, avoiding a bulge during extension.
 def sm(x):
  x=max(0.,min(x,1.))
  return x*x*(3.-2.*x)
 for p in bm.verts:
  if p.co.x<.523 or p.co.z<1.28 or p.co.z>1.78:continue
  u=inv@p.co
  if -.306<u.y<-.045:
   t=u.y+.14
   a=sm((u.y+.306)/.112)*sm((-.045-u.y)/.072)
   a*=.90*sm((u.z+.057)/.052)
   x0=float(mid[0])*.65
   z0=.053+.36*(float(mid[2])-.05)+.024*t
   rx=.061+.66*t*t+.045*t
   rz=.061+.82*t*t-.095*t
   d=hypot((u.x-x0)/rx,(u.z-z0)/rz)
   if d>.67:
    u.x+=(u.x-x0)*(1./d-1.)*a
    u.z+=(u.z-z0)*(1./d-1.)*a
    p.co=F@u
 tint=bm.verts.layers.float_color['Tint']
 for p in bm.verts:
  if p.co.x>.51 and p.co.z>1.29 and p.co.z<1.74:
   u=inv@p.co
   if u.y>-.271:
    t=min(1.,max(0.,(u.y+.233)/.121));t=t*t*(3-2*t)
    p[tint]=(.988*(1-t)+.111*t,.538*(1-t)+.072*t,.018*(1-t)+.034*t,1)
 bmesh.ops.recalc_face_normals(bm,faces=[a for a in bm.faces if any(v.co.x>.517 and v.co.y>.45 for v in a.verts)])
 gaps=sum(e.is_boundary for e in bm.edges if e.verts[0].co.x>.504 and (inv@e.verts[0].co).y>-.24)
 print('Wrist stitched',len(border2),'wrist open edges',gaps,flush=True)
 assert gaps==0
 xyz=np.array([list(A@(inv@p.co)) for p in mp.values()])
 gap=np.hypot(np.hypot(xyz[:,0],xyz[:,2])-major,xyz[:,1])-minor
 print('Ring surface clearance, mm',round(float(gap.min()*1000),3),'within 1mm:',np.sum(gap<.001),flush=True)
 assert gap.min()>-.00001
 bm.to_mesh(hero.data);bm.free();hand.free();b.data.objects.remove(ob,do_unlink=True)
 hero.data.update()

def verify_contact(hero,hoop):
 from mathutils.bvhtree import BVHTree
 b.context.view_layer.update()
 def tree(o):
  temp=bmesh.new();temp.from_mesh(o.data);temp.transform(o.matrix_world)
  t=BVHTree.FromBMesh(temp);temp.free();return t
 hits=tree(hero).overlap(tree(hoop))
 print('Hand/ring triangle intersections',len(hits),flush=True)

