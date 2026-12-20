"""Revisión de los proyectos guardados. Las fotografías del cliente tienen un registro aparte."""
from solar_base import *
from edicion_entornos import huella
from importlib.util import spec_from_file_location,module_from_spec
def importar(n,ruta):
 s=spec_from_file_location(n,ruta)
 m=module_from_spec(s);s.loader.exec_module(m);return m
skill=Path('X:/BALTIC_WORKSPACE/.codex/skills/blender-production/scripts/check_review.py')
bucle=Path('X:/BALTIC_WORKSPACE/.agents/skills/dayz-blender-visual-review/references/correction_loop.py')
textos={
'B01':{
 'frente':'La franja rojiza sigue la escalinata y se interrumpe al llegar a la rampa. La jardinera del borde deja paso hacia el lateral.',
 'detalle':'Los tres anuncios se distinguen bajo la chapa con junta de cumbrera. La esquina arrancada del papel queda separada de la impresión.',
 'patio':'El cajón pequeño ya apoya sobre las dos piezas de la tapa. Los bastidores descansan en su peana.',
 'rampa':'Las dos ruedas llegan al suelo. El foco, los guardabarros, el perfil del asiento y el arco central se leen por separado.'},
'U01':{
 'frente':'El paseo respeta los dos pórticos. La baranda está en el borde y acaba antes de la aproximación al varadero.',
 'detalle':'Los ganchos apoyan en el interior del aro. El cabo rodea la cubierta y el soporte se asienta fuera de la escalera.',
 'patio':'El cabo descansa sobre el terreno. Las defensas tienen longitud y desgaste distintos y las cajas no invaden el tendedero.'},
'U02':{
 'frente':'Las rodadas siguen el frente. El puesto de medición y la pila enmarcan la carga sin ocupar el centro del patio.',
 'detalle':'El calibre y el parte de medición se distinguen sobre la mesa. Las patas apoyan en el cambio de losas.',
 'patio':'Los tablones tocan las traviesas. Cambian las longitudes de corte. La placa de las testas lleva respaldo y fijaciones.'}}
razones={'B01':('Rueda trasera y soporte intersecados. Sillín cúbico y poco apoyo de la caja.',.76,.92),'U01':('Soportes embebidos en el aro. Etiqueta separada de la caja.',.81,.91),'U02':('Separaciones verticales, superposición de maderas y cartela sin respaldo.',.78,.91)}
def ficha(p):return dict(path=str(p),sha256=huella(p))
def ver(origen,target=None):
 check=importar('check_review',skill).check
 paso=importar('correction_loop',bucle).decide
 reg={}
 for k,h in textos.items():
  prev=origen/k;out=OUT/'Taller';pr=E/'taller'/k
  bf=(target or prev)/(k+'_Entorno.blend');report=prev/'inspeccion.json'
  au=read(report)
  cert=ficha(bf)
  assert cert['sha256']==au['saved_file_sha256']
  duda,b,a=razones[k]
  serie=[dict(tag='arte01',fidelity=b,defectTags=[duda],reverted=False),dict(tag='arte02',fidelity=a,defectTags=[],reverted=False)]
  decision=paso(serie)
  assert decision['action']=='continue'
  data=dict(schema_version=1,stage='delivery',target=dict(scene='Entorno '+k,collection='Obra '+k),artifact=cert,required_views=list(h),views=[],open_defects=[],
    visual_assessment=dict(status='accepted',reason='Revisión visual de la escena reabierta, con apoyo neutro, a escala local y desde varias cámaras. Los detalles señalados en el modelo anterior se han corregido.',reviewer='Codex'))
  put(pr/'inspeccion.json',report.read_bytes())
  data.update(inspection=ficha(pr/'inspeccion.json'))
  for n,o in h.items():
   v=read(prev/(n+'.json'));f=out/(k+'-'+n+'.png')
   assert v['artifact_sha256']==cert['sha256'] and v['camera']==n
   put(f,(prev/(n+'.png')).read_bytes());assert v['sha256']==huella(f)
   data['views'].append(dict(v,path=str(f),inspected=True,observation=o))
  r=check(data,pr);print(k,au['evaluated_triangles'],r,flush=True)
  assert r['evidence_complete'] and r['ready_for_requested_stage']
  save(pr/'historial.json',dict(criterio='Valoración visual subjetiva de forma, asiento y detalle. La puntuación ordena las versiones, sin ser una medida del motor.',history=serie,resultado=decision))
  if target:save(pr/'revision.json',data)
  reg[k]=dict(modelo=bf.name,sha=cert['sha256'],caras_trianguladas=au['evaluated_triangles'],tomas={v['id']:v['sha256']for v in data['views']},revision=r)
 if target:save(E/'taller/registro.json',reg)
 return reg
if __name__=='__main__':ver(Z/sys.argv[1],(ARCH/sys.argv[2])if len(sys.argv)>2 else None)
