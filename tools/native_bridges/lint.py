"""Run the installed validator with its sibling modules, using the GIS Python."""
from pathlib import Path
import runpy,sys
p=Path('X:/BALTIC_WORKSPACE/DayZ-Modding-Knowledge-Pack/tools/dayz-script-validator/scripts/script_validator.py')
sys.path.insert(0,str(p.parent));sys.argv=[str(p),str(Path(__file__).resolve().parent)]
runpy.run_path(str(p),run_name='__main__')
