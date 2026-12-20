from fotogramas import *
import csv
LUGARES={
'M':'Cinco frentes de calle, 15 bloques y dos casas de madera. Los patios comunican el mercado, el paseo de abedules y la cabecera ferroviaria.',
'B':'Once casas a ambos lados de la pista. La tienda, la bomba y la parada abren un claro en la curva. El granero y los huertos señalan la salida.',
'U':'Nueve casas entre el ferrocarril y el golfo. La taberna ordena el cruce y un camino baja al varadero sin rellenar la orilla.',
'P':'Un patio de madera en la cota alta. La calle de carga deja un espacio de giro hacia el pórtico y una salida a pie hacia el golfo.'}
NOTAS={
 41:'La calle entra en diagonal. Las fachadas de una, dos y tres alturas se abren al patio por detrás de la primera manzana.',
 42:'El paso entre los garajes comunica la trasera del mercado con la calle oeste. La caja y el palé quedan junto al muro.',
 43:'Los abedules separan el paseo de la calzada. Hay huecos entre los grupos para entrar a los bloques y cruzar entre calles.',
 44:'El quiosco queda de lado en la llegada a la plaza. Desde aquí se puede continuar hacia los andenes o cortar por los patios.',
 45:'El espacio de grava junto a los topes queda libre para la terminal M01. Al oeste se abre la salida hacia la plaza.',
 46:'Las casas de madera se orientan al camino y dejan detrás los gallineros, los cobertizos y la leña.',
 47:'La cerca dobla hacia el huerto para dejar despejado el portón. Cada rampa tiene un paso de 3,8 m. El gallinero queda a otros 1,86 m del borde del paso.',
 48:'La tienda, el tablón y la bomba forman el centro del pueblo. La parada queda al otro lado de la pista.',
 49:'Las ramas bajas se han apartado de la vía. El buzón y la valla marcan la entrada a la casa de la esquina.',
 50:'El edificio se apoya en el lado del ferrocarril que da al pueblo.',
 51:'El camino baja entre cercas abiertas, árboles y talleres. El caserío sigue la pendiente hacia la costa.',
 52:'La bomba queda en el cruce de la taberna, con acceso por el lado abierto de la valla.',
 53:'El claro entre la cerca y la costa corresponde a U01. El camino pasa por fuera de la futura capitanía y continúa hacia el golfo.',
 54:'Tres cascos quedan varados en este tramo. El cuarto está más al este. El hueco entre los árboles deja ver la salida al agua.',
 55:'La garita y el taller preceden a la explanada. Los vehículos quedan en los márgenes de la entrada de carga.',
 56:'Las pilas de madera y los contenedores quedan a los lados. Bajo la cubierta hay dos grupos de carga y un paso central.',
 57:'El apeadero sirve al barrio de pescadores. La rampa y el porche quedan a la izquierda de la farola. En Moskovski, la terminal de cabecera tendrá un edificio propio.',
 58:'B01 queda en la hierba detrás de los bancos. El pórtico de la casa de cultura mirará a la curva y al centro de reunión.',
 59:'La parcela U02 queda detrás de las trozas. El hueco está dimensionado para un pórtico fijo con una cabina en el extremo norte.',
 60:'El vestíbulo M01 irá frente al final de las vías. La fachada del reloj se orientará al andén y el acceso lateral dará a la plaza.'}
CAMBIOS={
 41:'La alineación de las farolas se confunde junto al arranque de la calle. Una se trasladó a la acera opuesta.',
 42:'El patio estaba muy despejado. La revisión agrupa la papelera, una caja y un palé junto a los garajes.',
 43:'Un abeto pequeño tocaba el encuentro entre la acera y la esquina del bloque. También se ajustaron los abedules del bulevar.',
 44:'Se retiró una de las dos papeleras vecinas y se llevó al patio de garajes.',
 45:'El testero de la manzana dominaba la vista desde los topes. Se añadió vegetación fuera de la reserva de la terminal.',
 46:'Se ajustaron las ramas junto al camino de entrada y la separación de algunos árboles de parcela.',
 47:'El extremo de la cerca cruzaba la salida del granero. Se giró hacia el huerto y se apartó el heno de la salida trasera.',
 48:'Se ajustó el frutal de la curva y se incorporó la entrada retranqueada de la tienda al cálculo de los itinerarios.',
 49:'Las ramas de la izquierda atravesaban la vista del jugador al caminar por la pista.',
 50:'El tronco del primer plano ocultaba una parte de la estación. La toma nueva mira a lo largo del andén desde el pie de la rampa.',
 51:'Se ajustaron los abedules del camino de la colina y el cruce de la costa.',
 52:'Se revisaron las copas junto a la curva de la taberna y las cercas.',
 53:'Esta vista sirve de referencia para la futura capitanía y la señal del puerto.',
 54:'Un abeto cerca de la bajada a la orilla se trasladó para abrir el paso de las barcas.',
 55:'Se comprobó el asiento de los dos vehículos sobre el terreno inclinado de la entrada.',
 56:'El cobertizo estaba vacío. Se ocuparon dos laterales con tablones, cajas y palés conservando el paso central.'}
def jpg(p):return 'data:image/jpeg;base64,'+base64.b64encode(p.read_bytes()).decode('ascii')
def coser(doc,a,b,pdf,archivo):
 def escena(q):
  img=Path(q['foto'])
  assert sha(img)==q['sha']
  return dict(id=q['id'],nombre=q['nombre'],loc=q['loc'],feet=q['feet'],target=q['target'],jpg=jpg(img),pie=NOTAS[int(q['id'][1:])])
 assert len(set(q['id']for q in b))==len(b)
 entrada=dict(**doc,sinopsis=LUGARES,lupa=VENTANA,cambios={'V'+str(k):v for k,v in CAMBIOS.items()},anterior=[escena(x)for x in a],nueva=[escena(x)for x in b],
  pdf='data:application/pdf;base64,'+base64.b64encode(pdf.read_bytes()).decode('ascii'))
 contenido=json.dumps(entrada,ensure_ascii=False,separators=(',',':'),allow_nan=False).replace('</','<\\/')
 modelo=(R/'fuentes/visor.html').read_text('utf8')
 assert modelo.count('__DATOS__')==1
 doc_html=modelo.replace('__DATOS__',contenido)
 put(archivo,doc_html.encode('utf8'))
 # Releer cada foto y la ficha tal y como quedan en el documento sin conexión.
 texto=archivo.read_text('utf8').split('id="raw">')[1].split('</script>')[0]
 real=json.loads(texto)
 for item,lista in (('nueva',b),('anterior',a)):
  for d,t in zip(real[item],lista,strict=True):
   assert d['id']==t['id']and code(base64.b64decode(d['jpg'].split(',')[1]))==t['sha']
 assert code(base64.b64decode(real['pdf'].split(',')[1]))==sha(pdf)
 print(archivo.name,archivo.stat().st_size)
def fotos(t,letra,raiz):
 for a in t['tomas']:
  file=Path(a['foto'])
  assert sha(file)==a['sha'] and a['estable']
  put(raiz/letra/(a['id']+'.jpg'),file.read_bytes())
def registros(a,letra):
 simple=[]
 for t in a['tomas']:
  obj={k:v for k,v in t.items()if k!='foto'}
  obj['archivo']=letra+'/'+t['id']+'.jpg'
  simple.append(obj)
 return {**a,'tomas':simple}
def album(a,b,raiz,salida):
 import edicion
 visita={'A':registros(a,'A'),'B':registros(b,'B')}
 ruta=salida/'Baltic-Fotos.zip'
 with zipfile.ZipFile(ruta,'x')as z:
  for clave,u in visita.items():
   for q in u['tomas']:
    data=(raiz/q['archivo']).read_bytes()
    assert code(data)==q['sha']
    edicion.tar(q['archivo'],data,z,True)
  edicion.tar('visitas.json',enc(visita),z)
  edicion.tar('LEEME.txt',('B incluye las vistas de la revisión '+b['mapa'][:8]+'. A documenta la primera pasada '+a['mapa'][:8]+'. V57 enseña el andén desde otro ángulo que V50. Los originales conservan el encuadre y los indicadores de DayZ.\n').encode('utf-8'),z)
 with zipfile.ZipFile(ruta)as z:
  r=json.loads(z.read('visitas.json'))
  assert len(z.infolist())==sum(len(v['tomas'])for v in visita.values())+2
  for x in r.values():
   for q in x['tomas']:assert code(z.read(q['archivo']))==q['sha']
 return visita
def completo(a,b,root,salida):
 doc=read(root/'plano.json');salida.mkdir(parents=True,exist_ok=True)
 assert doc['mapa']==b['mapa']and b['mundo']==doc['mundo']
 assert set(t['id']for t in a['tomas'])=={'V'+str(k)for k in range(41,57)}
 assert set(t['id']for t in b['tomas'])=={'V'+str(k)for k in range(41,61)if k!=50}
 for p in doc['fichas']:
  assert set(p['fotos'])<=set(t['id']for t in b['tomas'])
 fotos(a,'A',TMP/'galeria');fotos(b,'B',TMP/'galeria')
 pdf=salida/'Baltic-Hitos.pdf'
 coser(doc,a['tomas'],b['tomas'],pdf,salida/'Baltic-Atlas.html')
 v=album(a,b,TMP/'galeria',salida)
 save(salida/'Baltic-Visitas.json',v)
 save(salida/'Baltic-Hitos.json',read(root/'hitos.json'))
 for r in b['tomas']:
  put(salida/'fotos'/(r['id']+'.jpg'),Path(r['foto']).read_bytes())
if __name__=='__main__':
 completo(read(TMP/'pruebaA/tomas.json'),read(TMP/'pruebaB/tomas.json'),TMP/'banco',Path(sys.argv[1]))
