"""¿Permite el WRP seguir usando las mismas dos referencias sin regenerar el resto?"""
import plaza as pk
from sector_k import *
def evaluar(root,prueba,lote):
 info=read(pk.VENTANA/'seleccion.json')
 for j in ('nuevos','cambios'):assert len(info[j])==len(read(pk.VENTANA/'intervencion/sector.json')[j])
 assert info['lotes']==['mod4','ext4'] and info['obra']=='terreno5'
 altas=read(prueba/'obra.json')['nuevos']
 cambios=[j['ref']for i,j in zip(info['nuevos'],altas,strict=True)if i!=j]
 assert cambios==list(ADIC)
 for i,j in zip(info['nuevos'],altas):
  if i!=j:assert dict(i,sha=j['sha'])==j
 ex=root/'conjunto'
 for q in altas:
  if q['ref'] not in COMP:continue
  name=Path(q['path']).name
  path=(lote if q['ref']in ADIC else pk.PLAZA)/'native/output'/name
  u=ex/'native/output'/name;u.parent.mkdir(exist_ok=True,parents=True)
  if not u.exists():u.hardlink_to(path)
  assert u.samefile(path) and sha(u)==q['sha']
 for a in (lote/'project'/PREFIJO).iterdir():
  if a.suffix in ('.paa','.rvmat'):
   u=ex/'project'/PREFIJO/a.name;u.parent.mkdir(exist_ok=True,parents=True)
   if not u.exists():u.hardlink_to(a)
   assert u.samefile(a)
 info.update(lotes=['mod4',str(ex)],nuevos=altas)
 save(root/'seleccion.json',info)
 a=ens.Mundo(MAPA)
 assert code(a.buf)==ANT['mundo']
 old=pk.VENTANA/'intervencion'
 h0=read(old/'recibo.json')
 assert h0['entrada']==sha(old/WRP) and h0['salida']==sha(old/'nativo/output'/WRP)
 result=compilar(root/'intervencion',a,info,True)
 h1=read(root/'intervencion/recibo.json')
 assert h1['entrada']==h0['entrada']
 area=read(root/'intervencion/sector.json')
 before=read(old/'sector.json')
 dif={k:[a,before['modelos'][k]]for k,a in area['modelos'].items()if a!=before['modelos'][k]}
 assert set(dif)=={q['path']for q in altas if q['ref']in ADIC}
 print('WRP sector',h0['salida'],h1['salida'])
 ok=h1['salida']==h0['salida']
 save(root/'compatibilidad.json',dict(entrada=h0['entrada'],edificios=2,modelos=len(area['modelos']),sustituciones=dif,antes=h0['salida'],ahora=h1['salida'],identico=ok,base=pk.A['mundo'],control=sha(old/'sector.json'),nuevo=sha(root/'intervencion/sector.json'),objetos=read(root/'intervencion/entrada.json')['objetos']))
 cotejar(root)
def cotejar(root):
 # Binarize puede devolver en otro orden las instancias de una tesela. Verificar todas por ID.
 clave=read(root/'compatibilidad.json')
 a,b=[ens.Mundo(p/'intervencion/nativo/output'/WRP) for p in (pk.VENTANA,root)]
 assert [code(q.buf)for q in (a,b)]==[clave['antes'],clave['ahora']]
 from canonico_r import comparar
 assert len(a.obj)==clave['objetos']
 from celda_r import calcular,CAMBIO
 if a.secciones['first']==b.secciones['first']:
  info=comparar(a,b)
 else:
  info=comparar(a,b,CAMBIO)
  meta=calcular(root,a,b)
  info.update(indice=meta['ajuste_plaza'],actual=meta['wrp'])
 print('Equivalencia por tesela y por ID',len(a.obj),len(a.n),info['por_id'])
 save(root/'equivalente.json',dict(**clave,**info,conservar=pk.A['mundo'] if 'actual'not in info else None))
if __name__=='__main__':evaluar(*(pk.T/q for q in sys.argv[1:]))
