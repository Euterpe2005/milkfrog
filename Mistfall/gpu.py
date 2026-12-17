"""Run the local 3.13 renderer in Blender's discrete GPU context."""
from pathlib import Path
import runpy,sys,os
folder=Path(__file__).resolve().parent
sys.path.extend([str(Path(os.environ["LOCALAPPDATA"])/"Programs/Python/Python313/Lib/site-packages")])
sys.path.insert(0,str(folder))
sys.argv=sys.argv[sys.argv.index('--')+1:]
sys.argv[0]=str(folder/(sys.argv[0]+'.py'))
runpy.run_path(sys.argv[0],run_name='__main__')
