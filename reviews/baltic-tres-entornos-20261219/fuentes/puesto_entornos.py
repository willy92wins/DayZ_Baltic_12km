"""Mismo banco interactivo que M01, limitado a la entrega de los tres entornos."""
import sys,hashlib,json
from pathlib import Path
action,stage,*extra=sys.argv[1:]
assert action in ('start','state','retire','ver','traer','estado')
assert stage in ['visita%02d'%i for i in range(11,31)]
root=Path(__file__).resolve().parents[2]
p=Path('E:/codex-tmp/baltic-entornos-1912')/stage/'banco'
spec=json.loads((p/'geo-views.json').read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
raw=(p/('mini-'+spec['pin'][:12]+'.json')).read_bytes()
assert sha(raw)==spec['pin']
v=json.loads(raw)
assert v['task']=='views' and v['graph']['graph_use']=='B01_U01_U02_ENTORNOS_VISUAL'
assert v['graph']['mod']=='C:\\DayZTest\\mods\\@Baltic_Entornos_'+spec['source'][:12]
assert v['mission']['only_photos'] and v['graph']['reused_navmesh'] and not v['graph']['navigation_generation_bound_to_wrp']
assert set(v['graph']['addons'])=={'baltic_water_v30.pbo','baltic_stream_pilot.pbo','narva_trial.pbo','baltic_harbour.pbo','baltic_logyard.pbo','begunitsy_dk.pbo'}
if action in ('ver','traer'):
 assert not extra
 src=root/'baltic-moskovski-plaza-20261218/fuentes/recoger.py';pin='f6d69522305b757197af68f291b5685f72fc215dd1f2c289e017a0c55493dda8'
elif action=='estado':
 assert not extra
 src=root/'baltic-moskovski-exterior-20261218/fuentes/pasarela.py';pin='36ea9c2e9699dfc4ac01460161db837b90939d8c8b6689b7de900c0dfd26f67c'
else:
 assert extra==[spec['code']]
 src=root/'baltic-moskovski-exterior-20261218/fuentes/relevo_m01.py';pin='bd1563f04b1686a98debc8b8cf9cbeca5534a10031b971a1482eefa1c1b2ab3c'
orig=src.read_bytes()
assert sha(orig)==pin
s=orig.decode('utf-8')
assert s.count('@Baltic_Moskovski_')==1
s=s.replace('@Baltic_Moskovski_','@Baltic_Entornos_')
prev='E:/codex-tmp/baltic-moskovski-1812/taller'
assert s.count(prev)==1
s=s.replace(prev,'E:/codex-tmp/baltic-entornos-1912').replace('V[01][0-9]','V[0123][0-9]')
if extra:
 assert s.count('M01_PLAYER_WALK_AND_VISUAL')==1
 s=s.replace('M01_PLAYER_WALK_AND_VISUAL','B01_U01_U02_ENTORNOS_VISUAL').replace('BalticM01-18-','BalticEntornos-19-').replace('Baltic M01, instancia pruebas','Baltic Entornos, instancia pruebas')
sys.argv=[str(src),stage,action,*extra]
exec(compile(s,str(src),'exec'),dict(__file__=str(src),__name__='__main__'))
