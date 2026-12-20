from pathlib import Path
import json
s=Path('relieve.html').read_text('utf8')
for k,file in [('__VERTEX__','relieve.vert'),('__FRAGMENT__','relieve.frag')]:
 s=s.replace(k,json.dumps(Path(file).read_text('utf8')))
d=json.loads(Path('ventanas_final.json').read_bytes())
Path('Baltic-Paisaje.html').write_text(s.replace('__VISTAS__',json.dumps(d,ensure_ascii=False,separators=(',',':'))),'utf8')
