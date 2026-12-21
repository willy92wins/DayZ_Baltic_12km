from pathlib import Path
import os,json,hashlib,sys
D0=Path('E:/codex-tmp/baltic-4hitos-2012/historial')
sys.path.insert(0,str(D0))
from privado import W,D,git,gt,head,registrar,verificado
PREF='reviews/baltic-once-20261221/'
T=Path('E:/codex-tmp/baltic-once-2112')
INICIO='28b98c57268aad59059d90a65caea4ef768932d7'
def rev(n):
 return hashlib.sha256((W/n).read_bytes()).hexdigest()
def medir():
 nombres=[q.decode() for q in git(W,'diff','--name-only','-z') .split(b'\0')if q]
 return {n:rev(n)for n in nombres}
def pre(items=()):
 f=T/'ajenos.json'
 a=verificado()
 if not f.exists():
  assert head()==INICIO
  base=medir()
  assert len(base)==17 and set(base)>={'HANDOFF.md','ACTIVE-WORK.md'}
  with f.open('x')as g:json.dump(base,g)
 protect=json.loads(f.read_text())
 assert not set(items)&protect.keys() and all(q.startswith(PREF)and '..'not in q for q in items)
 ac={n:v for n,v in medir().items()if n not in items}
 assert protect==ac or(set(ac)==set(protect)and [k for k in ac if ac[k]!=protect[k]and k not in ('HANDOFF.md','ACTIVE-WORK.md')]==[])
 print('Archivos previos',len(ac),'modificados',[k for k in ac if ac[k]!=protect[k]],'HEAD',head(),flush=True)
 return a
def poner(asunto,partes):
 items=[PREF+f for f in partes]
 a=pre(items)
 for n in items:
  p=W/n
  assert p.resolve()==p and 0<p.stat().st_size<2000000,n
  b=p.read_bytes()
  assert b'\0'not in b
  t=b.decode('utf-8-sig')
  if n.endswith('.py'):compile(t,n,'exec')
  if n.endswith('.json'):json.loads(t)

 before=medir()
 propios={k:rev(k)for k in items}
 registrar('Baltic | '+asunto,items)
 assert not gt(W,'diff','--cached','--name-only') and {q:v for q,v in before.items()if q not in items}==medir() and all(rev(q)==h for q,h in propios.items())
 assert all(git(W,'show','HEAD:'+n)==(W/n).read_bytes()for n in items)
if __name__=='__main__':
 if sys.argv[1]=='antes':pre()
 else:
  assert sys.argv[1]=='registrar' and len(sys.argv)>3
  poner(sys.argv[2],sys.argv[3:])
  print(head())
