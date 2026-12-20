"""Copias de juego y edición separadas del taller y de las otras revisiones."""
import plaza as pk
from inventario_r import *
from archivo_k import ficha,validar_directorio
from paquete_k import re
E=pk.EV
OUT=pk.VISO
ANT=pk.A
IN=pk.D0
ALB=pk.MAN
MAP=pk.ID0
def fuente(rt):
 m=read(rt/ALB);ed=read(rt/'edicion.json')
 assert m['mapa']==ed['mapa'] and m['mundo']==ed['mundo']==m['terreno']['wrp']
 assert ANT['mundo']==m['terreno']['base'] and m['terreno']['ajuste_plaza']['bytes_modificados']==1
 assert m['padre']==MAP and sha(IN/pk.ALB)==pk.IDM==sha(pk.KDIR/pk.ALB)
 assert ed['anterior']==ANT['edicion'] and ed['mundo_y_config_y_malla']==3 and ed['contrastados']==3523 and ed['modelos']==1400
 assert ed['hitos']==sha(rt/'Baltic-Hitos.json')
 assert m['malla_sin_regenerar'] and m['malla']==ANT['malla'] and m['zip_releido']
 assert m['fichero']==pk.QNAME+'.zip' and ed['fichero']=='Baltic-Edicion.zip'
 return m,ed
def copia(rt,arte):
 if not __debug__:raise RuntimeError('Usar Python sin -O para validar la entrega')
 m,ed=fuente(rt)
 DEST=validar_directorio(m)
 control={}
 def anadir(p,h,n=None):
  out=DEST/(n or p.name)
  assert out.resolve().parent==DEST.resolve() and out.name not in control and not out.is_symlink()
  if not out.exists():
   b=hashlib.sha256()
   with p.open('rb') as fi,out.open('xb')as fo:
    while data:=fi.read(4<<20):
     if fo.write(data)!=len(data):raise OSError(str(out))
     b.update(data)
   assert b.hexdigest()==h,out
  assert out.stat().st_size==p.stat().st_size and not out.samefile(p)
  control[out.name]=ficha(out)
  assert control[out.name]['sha256']==h,out
  print('Leído',out.name,out.stat().st_size,h[:12],flush=True)
 for n,h in [(m['fichero'],m['mapa']),(ed['fichero'],ed['sha']),('Baltic-Hitos.json',ed['hitos'])]:anadir(rt/n,h)
 for n,h in ANT['material_entrega'].items():
  if n.endswith('.blend')and not n.endswith('_Kingisepp.blend'):anadir(IN/n,h['sha256'])
 assert len([n for n in control if n.endswith('.blend')])==9
 for k in KM:
  sh0=read(E/'escenas'/k/'inspeccion.json')
  anadir(arte/k/(k+'_Kingisepp.blend'),sh0['saved_file_sha256'])
 for p0,dest in [(pk.F0/'EDICION-R.md','EDICION.md'),(pk.F/'Ver-Kingisepp.ps1','Ver-Kingisepp.ps1')]:
  anadir(p0,sha(p0),dest)
 for n in ('registro_plaza.json','registro_kingisepp.json'):anadir(rt/n,sha(rt/n))
 assert len(control)==18
 save(E/'material.json',control)
 print(len(control),'archivos',sum(v['bytes']for v in control.values()))
def archivar(rt,pasos,lote,compar,piso):
 m,ed=fuente(rt);hit=read(rt/'Baltic-Hitos.json')
 assert hit['mapa']==m['mapa'] and hit['mundo']==m['mundo']and hit['integrados']==ANT['integrados'] and not hit['reservados_en_esta_rama']
 assert hit['entorno_m01']['sha']==sha(rt/'registro_plaza.json')
 assert hit['kingisepp']['sha']==sha(rt/'registro_kingisepp.json')
 before=read(IN/'Baltic-Hitos.json')
 for a,b in zip(before['lotes'],hit['lotes'],strict=True):
  for n in ('id','path','sha','matrix'):assert a['registro'][n]==b['registro'][n]
 for folder,names in [(rt,'registro_plaza registro_kingisepp Baltic-Hitos edicion niveles'),(compar,'compatibilidad equivalente seleccion wrp'),(pasos,'obra recorridos vereda paseo lods plantas revision canto'),(piso,'capas')]:
  for n in names.split():put(E/(n+'.json'),(folder/(n+'.json')).read_bytes())
 p=compar/'intervencion'
 ent=read(p/'entrada.json');rec=read(p/'recibo.json');plan=read(p/'sector.json')
 assert ent['input']==rec['entrada'] and rec['codigo']==0 and rec['registro']==sha(p/'binarize.log')
 assert ent['objetos']==24609==read(E/'equivalente.json')['objetos']
 assert rec['salida']==read(E/'equivalente.json')['ahora']
 assert plan['entorno']==9 and len(plan['toca'])==17
 for n in ['entrada.json','sector.json','recibo.json','binarize.log']:put(E/'intervencion'/n,(p/n).read_bytes())
 for n,orig in [('pieza.json',lote/'pieza.json'),('materia.json',pk.T/'barniz1/materia.json'),('motor.log',lote/'native/motor.log')]:
  put(E/'entorno'/n,orig.read_bytes())
 a=read(E/'entorno/pieza.json')
 assert sha(E/'entorno/motor.log')==a['log']and sha(E/'entorno/materia.json')==a['materia']
 put(E/'compilacion.json',(rt/ALB).read_bytes())
 r=read(E/'registro_kingisepp.json');w=m['terreno']
 assert w==read(E/'wrp.json') and w['wrp']==m['mundo']==read(E/'revision.json')['mundo']
 assert w['red']==ANT['terreno']['red']and w['alturas']==ANT['terreno']['alturas']
 assert w['ajuste_plaza']==read(E/'equivalente.json')['indice']and w['ajuste_plaza']['indice']==36427
 assert w['objetos']==2586096 and len(r)==91 and all(s['id']==ALTA0+i for i,s in enumerate(r))
 prev=read(IN/'registro_kingisepp.json')
 assert [a['ref']for a,b in zip(r,prev,strict=True)if a!=b]==list(ADIC)
 for a,b in zip(r,prev):assert a==dict(b,sha=a['sha'])
 g=read(E/'obra.json')['geometria']
 for n,i in [('recorridos',8),('vereda',2),('paseo',17)]:
  q=read(E/(n+'.json'))
  assert q['geometria']==g and len(q['rutas'])==i
  assert max(a['delta']for a in q['rutas'])<.04 and min(a['radio']for a in q['rutas'])>.384
 assert read(E/'recorridos.json')['junta']['max_m']<.005
 assert read(E/'canto.json')['geometria']==g
 for f in ('Baltic-Hitos.json','registro_kingisepp.json','niveles.json'):put(OUT/f,(E/f).read_bytes())
 print('Conservado',m['mapa'],m['mundo'],len(r),w['objetos'],flush=True)
if __name__=='__main__':{'copia':copia,'evidencia':archivar}[sys.argv[1]](*(pk.T/n for n in sys.argv[2:]))
