import os,sys,json,runpy
e=json.load(open('local.json',encoding='utf-8-sig'));from pathlib import Path
for k in ('UNION_T','TEMP','TMP','PAS_HOME'):e[k]=str(Path(e[k]).resolve(strict=True))
os.environ.update(e)
sys.path[:0]=e['PYTHONPATH'].split(';');sys.argv.pop(0)
runpy.run_path(sys.argv[0],run_name='__main__')
