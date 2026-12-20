"""Anclas del WRP actual. Los índices antiguos solo son válidos en el WRP al que pertenecían."""
from accesos_hitos import *
TITULOS={'B01':'Casa de la Cultura','U01':'Capitanía de Ust-Luga','U02':'Terminal maderera'}
SERVICIO={
 'B01':'Escalinata principal y rampa hacia la parada, entrada de servicio por el este.',
 'U01':'Frente al golfo, instalaciones de tráfico marítimo y señalización. Lateral hasta el pie de la escala.',
 'U02':'Edificio de control junto al giro. El frente de carga está cerrado. Entradas por los extremos y el patio posterior.'}
def listado(root,sector,parte):
 m=read(root/'Baltic-Tres-Hitos.json')
 prev=read(IN/'Baltic-Hitos.json')
 assert sha(IN/'Baltic-Hitos.json')==OLD['material_entrega']['Baltic-Hitos.json']['sha256']
 assert prev['lotes']==list(LOTES.values()) and prev['mapa']==MAP==m['padre']
 assert prev['registro_m01']=={k:v for k,v in OLD['registro'].items()if k!='solar'}
 w=cargar(sector)
 aux=read(parte/'lugares.json');firmas=read(E/'identidades.json')['edificios']
 estado=read(sector/'pasos.json')
 assert m['mundo']==estado['entrada']==code(w.buf)
 def buscar(q):
  n,=np.flatnonzero(w.obj['ids']==q['id'])
  a=w.obj[n]
  assert w.n[a['model']]==q['path'] and np.array_equal(a['matrix'],q['matrix'])
  return dict(q,indice=int(n),modelo=int(a['model']))
 estacion=buscar(prev['registro_m01'])
 assert estacion['id']==19402512
 loc=read(ANTES/'evidencia/plaza/registro.json') if (ANTES/'evidencia/plaza/registro.json').exists()else None
 if loc is None:
  origen=ANTES/'evidencia'
  pa=[a for a in origen.rglob('registro.json')if sha(a)==prev['entorno_m01']['sha']]
  if pa:loc=read(pa[0])
 if loc is None:
  with zipfile.ZipFile(IN/OLD['archivo_edicion'])as z:
   bb=z.read(prev['entorno_m01']['fuente'])
   assert code(bb)==prev['entorno_m01']['sha']
   loc=json.loads(bb)
 assert code(enc(loc))==prev['entorno_m01']['sha']
 nuevo=[buscar(u)for u in loc]
 assert [u['id']for u in nuevo]==prev['entorno_m01']['id']
 save(root/'registro_plaza.json',nuevo)
 entorno=dict(prev['entorno_m01'],fuente='hitos/registro_plaza.json',sha=sha(root/'registro_plaza.json'))
 lots=[dict(LOTES['M01'],registro=estacion,referencia='Parcela original. Para emplazar, usar el registro de la estación.')]
 for q in read(sector/'registro.json'):
  k=q['ref'];r=buscar(q);u=firmas[k];p=aux[k]
  assert r==q and u['clase']==CLASE[k]and u['nuevo']==m['archivos'][CODE[k]+'.pbo'] and u['modelos'][CODE[k]+'.p3d']['sha256']==q['sha']
  ma=np.asarray(r['matrix'])
  lo,hi=np.asarray(u['modelos'][CODE[k]+'.p3d']['caja'])
  norma=-ma[6:9:2];informes=estado['revision'][k]
  paso=bordes(k,ma)
  accesos=[]
  for s,a in EJES[k].items():
   assert s in informes['suelo']['accesos']
   accesos.append(dict(nombre=s,umbral=paso[s].mean(0),extremos=paso[s][[0,-1]],proyeccion=proyectar(a,ma),cota_suelo=coords(w.h,paso[s].mean(0)),libre_lateral_m=informes['suelo']['accesos'][s]['luz']))
  ficha=dict(id=k,sector=LOTES[k]['sector'],localidad=LOTES[k]['localidad'],nombre=TITULOS[k],programa=SERVICIO[k],registro=r,clase=CLASE[k],pbo=CODE[k]+'.pbo',
    centro=ma[9::2],y=ma[10],ancho=hi[0]-lo[0],fondo=hi[2]-lo[2],altura=hi[1],bajo_apoyo=lo[1],giro_x_hacia_z=BASES[k][3],
    frente_vector=norma,frente_desde_norte=np.degrees(np.arctan2(*norma))%360,
    esquinas=proyectar([[x,z]for x,z in [(lo[0],lo[2]),(lo[0],hi[2]),(hi[0],hi[2]),(hi[0],lo[2])]],ma),accesos=accesos,itinerarios=p['itinerarios'])
  if k=='U02':ficha.update(giro_camion=LOTES[k]['giro_camion'],distancias=informes['maniobra'],frente_cerrado=paso['frente'][[0,-1]])
  lots.append(ficha)
 assert [u['id']for u in lots]==['M01',*IDS]
 hitos=dict(prev,estado='Cuatro edificios integrados. Los tres solares de la entrega previa están ocupados.',unidades=prev['unidades']+' En B01, U01 y U02 el centro es el origen del modelo y las esquinas encierran toda la geometría visual.',lotes=lots,mapa=m['mapa'],mundo=m['mundo'],actualiza=MAP,padre=MAP,integrados=['M01',*IDS],reservados_en_esta_rama=[],registro_m01=estacion,entorno_m01=entorno)
 save(root/'Baltic-Hitos.json',hitos)
 print('Índices',[(d['id'],d['registro']['indice']) for d in lots],flush=True)
 return hitos
if __name__=='__main__':listado(*(Z/p for p in sys.argv[1:]))
