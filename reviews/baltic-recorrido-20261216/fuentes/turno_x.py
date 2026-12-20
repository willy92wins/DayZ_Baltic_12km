from pathlib import Path
import json,sys,os
D=Path(__file__).parent.resolve()
orig=Path(os.environ['NATURAL'])/'visitaW';f=D/('visita'+sys.argv[1])
a,b=[json.loads((k/'geo-views.json').read_bytes())for k in (orig,f)]
s=(orig/'enlace.py').read_text('utf8')
key=a['code']
assert key.startswith('dd2e507b5e0e') and s.count(key)==2 and s.count(a['script'])==1 and 'runs[0].get("use_state")' in s
s=s.replace(key,b['code']).replace(a['script'],b['script'])
t=(f/'enlace.py').read_text('utf8')
ini='            reserved=box in'
end='    installed=digest'
assert t[:t.index('            need(box in')]==s[:s.index(ini)] and t[t.index(end):]==s[s.index(end):]
assert key not in s and b['code'] in s
compile(s,'enlace.py','exec')
(f/'enlace.py').write_text(s,'utf8')
