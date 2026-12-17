coll('Studio')
light('Key',(-2,3,4),'fff2d4',190,3,(0,0,1.4))
light('Rim',(2,-2,3),'ffe29d',200,3,(0,0,1.4))
light('Fill',(3,3,2),'d3f4ff',110,3,(0,0,1.4))
box('Floor',(0,0,-.06),(200,200,.1),mat('Floor','788998',.28))
cam=obj('Studio',b.data.cameras.new('Studio'));S.camera=cam
cam.data.lens=60
for fr,loc,t in [(1,(1.6,6.7,1.65),(0,0,1.22)),(2,(.24,1.65,2.2),(0,0,2.09)),(3,(4,3,1.6),(0,0,1.45))]:
 S.frame_set([0,405,360,134][fr]);yy=root.location.y
 cam.location=(loc[0],loc[1]+yy,loc[2]);aim(cam,(t[0],yy,t[2]))
 for a in ['location','rotation_euler']:cam.keyframe_insert(data_path=a,frame=[0,405,360,134][fr])
for o in L.objects:
 if o.type=='LIGHT':o.parent=root
