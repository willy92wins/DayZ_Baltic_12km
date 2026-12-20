from conservar51 import *
import ast,collections
pub=Path(r'E:\codex-tmp\baltic-51-1612\publicar\S').parent
def guardar(nombre,src=None):
 q=D/nombre if src is None else src
 assert q.is_file()and D in q.resolve().parents
 return copy(q,R/'fuentes'/nombre)
def fuentes():
 # Las entradas de autoría y las dependencias reales importadas por cada etapa.
 files='''arbolN trasplantesN3 arcenesN editaN tallerN finoN calidadN juntarN continuaN riosN mundoQ paqueteN edicionN tosN4 tosN5
 bordesP5 editaP paqueteP edicionP finalP cajaP rematarP riosP editaQ2 paqueteQ edicionQ riosQ remateQ
 paqueteR edicionR editaR2 editaRtig paqueteRE edicionRE leerR juntarR krR6 verKFinal controlesR contrastR verRiosR censoR camarasR
 sBrazos sPiezas sBTaller sBLector sAcabado sCControl sArcenes sMundo sUnir sOrillasODOL sMaterial sOjos sCantos sParcelas sCauce sDonantes paqueteS edicionS
 tCauce tEntrada tTaller tTierra tMezcla tLeer tBanda tUnir paqueteT edicionT seccionesR seccionesS seccionesT plantaR plantaS plantaT visitaR visitaS visitaT conservarRS'''.split()
 todo=[n for n in files if (D/(n+'.py')).is_file()]
 seen=set()
 while todo:
  n=todo.pop()
  if n in seen:continue
  p=D/(n+'.py')
  if not p.is_file():continue
  seen.add(n)
  if n=='base':
   # La base K queda donde estaba. La revisión ya admite la copia temporal en E.
   guardar('base-rst.py',p)
  else:guardar(p.name)
  for q in ast.walk(ast.parse(p.read_bytes())):
   keys=[q.module] if isinstance(q,ast.ImportFrom) else ([v.name for v in q.names]if isinstance(q,ast.Import)else [])
   for name in keys:
    if name and (D/(name+'.py')).exists()and name not in seen:todo.append(name)
 print('Fuentes',len(seen),flush=True)
 for q in ['camarasS.json','camarasT.json','orientacionR.json','orientacionS.json','otrosR.json','bosqueN3.json','tosv1.npy','censoR.json','planta51.html','ver_plantaR.cjs','ver_plantaS.cjs','verCompleto.cjs','pasos_report.py','informe_coche.py','ver_coche.cjs']:
  guardar(q)
 for n in 'N25 N25c Napa Nfino P25f Q25f R25f Rk anilloR focosR/Rfinal S/lecho3 S/origen S/codos1 S/codos2 S/franja2 S/franja3 S/franja4 S/franja5 Sc/aportes T/aportes T/plantas T/plan'.split():
  f=D/n
  assert f.is_dir()
  for p in f.rglob('*'):
   if p.is_file()and p.suffix in ('.npy','.npz','.json'):guardar(p.relative_to(D))
 for q in ('S/cobertura.json','S/sitios.json','Sc/plan.json'):guardar(q)
 print('Entradas base',flush=True)
def recibos():
 for n in 'N0 N P Q R Rtig Rf Ssu2 Sb Sc Sd S T'.split():
  f=D/n;dst=R/'evidencia'/n
  if (f/'native.log').exists():copy(f/'native.log',dst/'native.log')
  for p in f.glob('*.json'):
   if p.name.startswith('Riberas51-')or p.name=='notas.json':continue
   copy(p,dst/p.name)
  if n in 'RST':
   for p in (f/'pesos').glob('*.png'):copy(p,dst/p.name)
   for p in (f/'project').rglob('riberas51*'):
    if p.suffix in ('.paa','.rvmat'):copy(p,dst/p.name)
 print('Registros',flush=True)
def edicion(n):
 base=pub/n
 f=base/('Riberas51-'+n+'.zip')
 q=read(D/n/f.with_suffix('.json').name)
 assert q==read(f.with_suffix('.json'))and q['mapa']==read(D/n/'Baltic-Riberas51.json')['mapa']
 assert len(q['modelos'])=={'R':718,'S':767,'T':767}[n]
 dst=R/'edicion'/f.name
 if not dst.is_file():
  copy(f,dst)
 assert sha(dst)==q['sha256']
 copy(D/n/dst.with_suffix('.json').name,dst.with_suffix('.json'))
 print('Edición',n,sha(dst)[:12],flush=True)
if __name__=='__main__':
 for op in sys.argv[1:]:
  if op=='fuentes':fuentes()
  elif op=='recibos':recibos()
  elif op in ['R','S','T']:edicion(op)
  else:raise KeyError(op)
