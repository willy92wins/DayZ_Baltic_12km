"""Comparar dos visitas con el mismo punto de vista. Sólo originales autenticados de DayZ."""
from pathlib import Path
import base64, json, hashlib, re, sys
F=Path(__file__).resolve().parent
E=F.parent/'evidencia'
T=Path('E:/codex-tmp/baltic-once-2112')
ANTES='5f2400bb41e89610d15d5ac59321351ff1c1c3eba9db13cbd2e3183095b1af95'
DETALLES=[
 ('TO01','V04','Tosno','La consulta','La camilla, el lavabo y el suelo bajo las ruedas.'),
 ('TO01','V03','Tosno','El mostrador','El sentido de las tablas y el parquet en la sala de espera.'),
 ('KR01','V08','Kronstadt','El banco de trabajo','La base de los flotadores, el hierro pintado y la veta en la encimera.'),
 ('SI01','V20','Sillamäe','La cafetera','El manómetro, la chapa envejecida y la pila de platos junto a la caja.'),
 ('SI01','V19','Sillamäe','La entrada al salón','Las baldosas del suelo, las sillas y el pie de la barra.'),
 ('PU01','V24','Pushkin','El hueco de la escalera','La piedra de los peldaños y la cara inferior del piso alto.'),
 ('VO01','V31','Vólosovo','La recepción','La unión entre el pavimento y la mampara del despacho.'),
 ('VO01','V32','Vólosovo','Los cántaros','Los reflejos en el metal y los soportes del tubo.'),
 ('SO01','V35','Sosnovy Bor','El vestuario','La dirección de la madera, las juntas y la ropa colgada.'),
 ('GR01','V39','Cooperativa del este','La báscula','El brillo de la chapa y los bordes del tablero al pasar.'),
 ('AL01','V44','Colmenar del sur','Las piqueras','Los paneles de color, las entradas de las colmenas y las tapas.')
]
def firma(x):return hashlib.sha256(x).hexdigest()
def leer(p):return json.loads(p.read_bytes())
def visita(nombre,mapa):
 assert re.fullmatch('visita[6-9][0-9]',nombre)
 d=E/nombre
 r=leer(d/'prueba.json')
 assert r['mapa']==mapa and r['liberado']and r['estado']=='none' and not r['propio_activo'] and r['cierre']['run_retired']
 tabla=(d/'mision/sites.csv').read_bytes()
 if nombre=='visita61':assert firma(tabla)=='bcaddfe761087061c0f322ffab35ff4a909d684b3d29ffa8f36287ab625a47c4'
 lineas=[s.split(';')for s in tabla.decode('utf-8-sig').splitlines()if s]
 tomas={s[0]:s[1:3]for s in lineas}
 validas=set(r['imagenes']);omitidas=r['prueba']['sin_foto']
 assert len(omitidas)==len(set(omitidas)) and not validas.intersection(omitidas)
 assert len(tomas)==len(lineas) and set(tomas)==validas.union(omitidas)
 # Los puntos que se repitieron se cotejan solo en la visita elegida por el álbum.
 tomas={k:a for k,a in tomas.items()if k in validas}
 assert set(tomas)==validas and (nombre!='visita61'or not omitidas)
 return d,r,tomas
def leer_imagen(sesion,key):
 d,r,t=sesion
 assert re.fullmatch('V[0-4][0-9]',key)and key in t
 a=r['imagenes'][key]
 b=(d/'fotos'/(key+'.jpg')).read_bytes()
 assert a['resolucion']==[1600,900] and a['sha256']==firma(b)and b[:2]==bytes((255,216))
 return a['sha256'],base64.b64encode(b).decode('ascii')
def comparar(caja):
 assert re.fullmatch('entrega[0-9]{2}',caja)
 raiz=T/caja
 assert raiz.resolve()==raiz
 album=leer(raiz/'Baltic-Album.json')
 pin=album['mapa']
 assert pin!=ANTES and pin==leer(raiz/'Baltic-Once.json')['mapa']
 fotos={p['id']:p for k in album['sitios']for p in k['fotos']if p['tipo']=='juego'}
 assert len(fotos)==44
 v0=visita('visita61',ANTES);sesiones={}
 pares=[];ficheros={}
 for ref,key,lugar,titulo,detalle in DETALLES:
  q=fotos[ref+'-'+key]
  st=q['ruta'].split('/')[0]
  if st not in sesiones:sesiones[st]=visita(st,pin)
  v1=sesiones[st]
  assert v0[2][key]==v1[2][key],(key,v0[2][key],v1[2][key])
  assert v1[1]['mundo']==album['mundo']
  nombre='blt_once_'+ref.lower()+'.pbo'
  assert v0[1]['addons'][nombre]!=v1[1]['addons'][nombre]
  a,ini=leer_imagen(v0,key)
  b,fin=leer_imagen(v1,key)
  assert a!=b==q['sha256'] and a not in ficheros and b not in ficheros
  ficheros[a]=ini;ficheros[b]=fin
  pares.append(dict(ref=ref,clave=key,lugar=lugar,titulo=titulo,detalle=detalle,antes=a,despues=b))
 cab=dict(antes=ANTES,despues=pin,fotos=pares)
 assert len(pares)==len(DETALLES) and len({f['ref']for f in pares})==8
 pagina=(F/'comparar_o.html').read_text('utf8')
 for marca,datos in [('__CABECERA__',cab),('__ORIGINALES__',ficheros)]:
  assert pagina.count(marca)==1
  pagina=pagina.replace(marca,json.dumps(datos,ensure_ascii=False,separators=(',',':')))
 out=raiz/'Baltic-Cambios.html'
 if not out.exists():
  with out.open('xb')as g:g.write(pagina.encode('utf8'))
 raw=out.read_bytes()
 assert raw==pagina.encode('utf8')
 img=json.loads(raw.split(b'id="ficheros">')[1].split(b'</script>')[0])
 assert all(firma(base64.b64decode(im,validate=True))==h for h,im in img.items())
 print(out.name,len(pares),'comparaciones de cliente,',len(img),'fotografías verificadas',firma(raw))
if __name__=='__main__':comparar(sys.argv[1])
