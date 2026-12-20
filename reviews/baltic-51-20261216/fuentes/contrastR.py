from base import *
import subprocess as sp
root=D/'R'
def abrir():
 f=root/'controlR.json'
 if not f.exists():
  cp=sp.run([sys.executable,'-B','-X','utf8','-u',str(D/'verRiosR.py')],cwd=D,stdout=sp.PIPE,stderr=sp.STDOUT,creationflags=sp.CREATE_NO_WINDOW)
  print(cp.stdout.decode('utf8','replace')[-705:],flush=True)
  assert cp.returncode==0
 q=read(f)
 assert q['compilacion']==sha(root/'comparado.json')
 return q
def rioK(comp,mundo):return abrir()['kr']
def casos():return abrir()['orillas']
def huellas():
 r=read(root/'compatibilidadR.json')
 assert r['mundo_R']==sha(root/'baltic_trial.wrp')==r['mundo_Q']
 assert r['alturas_en_los_cruces_identicas']and r['cruces']==17 and len(r['piezas_identicas'])==121
 j0=read(root/'comparado.json');j1=read(D/'M/comparado.json')
 for key,h in r['piezas_identicas'].items():
  name=model(int(key))
  if key in j0:
   p=Path(name).name
   assert sha(root/'native/output'/p)==j0[key]['despues']==j1[key]['despues']==h
  else:assert key not in j1 and code(data(name))==h
 print('Carretera conservada, 121 de 121',flush=True)
