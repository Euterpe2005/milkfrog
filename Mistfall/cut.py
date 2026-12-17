"""Named camera beats, and the few points where a separate setup is needed."""
import numpy as np
from voyage import C
from director import set_inner,set_cameras
# A change of shot name on the edit sheet need not mean cutting the camera.
outer_marks={
 2401:'Vermilion sails',2633:'Silk and rigging',2833:'Beyond the flotilla',
 3073:'The meridian',3265:'Celestial instrument',3517:'Fleet under the observatory',
 3745:'Festival of light',3985:'Under the crossing',4201:'The painted town',
 4465:'Paper and flame',4621:'Following the lanterns',
 4897:'Lotus pond',5065:'Damselfly',5281:'Falling petals',5461:'Cherry bough',5665:'Koi in moonlight',5857:'Moon garden',
 6097:'The thousand steps',6349:'Split current',6577:'The threshold',6817:'Stone stairs',
 6949:'Cliff temple',7141:'Sanctuary',7273:'Above the gilded roof',
 7441:'Sea of clouds',7705:'Breaching',7921:'Across the cloud bank',8173:'Into the sun'}
inner=[(1117,1285,'At the spillway',[]),(1453,1609,'Barges at first light',[]),
       (1845,2053,'Lanterns over the palace',[]),(2557,2765,'In the wake of the giant',[])]
def refine(base):
 set_inner(base)
 return base
def cameras():
 base=np.zeros((6044,19),'f4')
 set_cameras(base)
 assert np.isfinite(base).all() and np.all(np.linalg.norm(base[:,12:15],axis=1)>.999)
 return base
def cuts():return sorted(outer_marks.items())
# Outgoing handles end on these first frames of the next setup.
changes={313:19,406:15,498:20,5281:32,5665:24,5857:27,6349:28,6577:26,6949:24,9073:30}
crossings={2401:31,3745:37,4897:33,6097:37,7441:43,8445:49}
if __name__=='__main__':np.save(C/'voyage.npy',cameras())
