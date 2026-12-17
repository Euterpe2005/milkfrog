from pathlib import Path
td=Path(__file__).resolve().parent
__file__=str(td.parent/'Pearl/grip.py')
src=(td.parent/'Pearl/grip.py').read_text(encoding='utf-8-sig')
exec(src[:src.index('exec((D/\'grip_geometry')])
geo=(D/'grip_geometry.py').read_text(encoding='utf-8-sig')
geo=geo[:geo.index(' blob(.002,-.108')]+"""
 for a in np.linspace(-.125,-.035,9):
  blob(0,a,.051,.064,.041,.054-(a+.125)*.087)
 for phi in np.linspace(-.67,2.145,32):
  t=max(0,phi+.5)/2.65
  r=.057-.011*t
  w=.067-.009*t
  blob(.0,r*sin(phi),r*cos(phi),w,.033,.044-.019*t,-phi)
  for k in [-1,1]:
   blob(k*.033,r*sin(phi),r*cos(phi)+.003,.031,.029,.04-.017*t,-phi)
"""+geo[geo.index(' # Opposable thumb'):]
geo=geo.replace('iterations=12','iterations=32')
exec(geo.replace('-.014,-.035','-.032,-.035').replace('-.035,-.022','-.042,-.022'))
hero=character(458,0)
hoop=fitring(458)
grip(hero,458)
verify_contact(hero,hoop)
__file__=str(td/'export.py')
exec((td/'export.py').read_text(encoding='utf-8-sig'))
