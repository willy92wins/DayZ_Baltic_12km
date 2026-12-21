"""Índice portátil de modelado de Baltic, con los ZIP originales integrados y el replanteo móvil de cada solar."""
from reparto_n import ALT,REFS,VIEJOS,sha,presente
from pathlib import Path
import base64,struct,io,json,zipfile,csv,math,sys
CLAVE='dd44270aef24ef85f162bc7c3668de27634d1dedfecc6cb63d3dcefad5336c8f'
def bloque(z,b,n):
 f=z.getinfo(n);pos=f.header_offset
 assert b[pos:pos+4]==b'PK\x03\x04'and f.compress_type==zipfile.ZIP_STORED
 offset=pos+30+sum(struct.unpack_from('<HH',b,pos+26))
 assert b[offset:offset+f.file_size]==z.read(n)
 return [offset,offset+f.file_size]
def guia(t):
 ps=[];geom=[];nombre='Entrada'
 for k in t.decode().splitlines():
  a=k.split()
  if not a:continue
  if a[0]=='o':nombre=a[1]
  if a[0]=='v':ps.append([float(x)for x in a[1:4]])
  if a[0]=='f'and nombre in ('Entrada','Terreno'):
   ix=[int(f.split('/')[0])-1 for f in a[1:]]
   assert len(ix)==3 and min(ix)>=0 and max(ix)<len(ps)
   geom.append(ix)
 assert geom
 return [ps[:max(max(i)for i in geom)+1],geom]
def dc(x):return float(x.replace(',','.'))
def crear(src,salida):
 p=src/'Baltic-Reparto.zip'
 b=p.read_bytes()
 assert sha(b)==CLAVE
 registros=[]
 with zipfile.ZipFile(io.BytesIO(b))as z:
  index=json.loads(z.read('Archivos.json'));assert index['alturas']==ALT
  filas={v[2]:v for v in list(csv.reader(z.read('Lista.csv').decode('utf-8-sig').splitlines(),delimiter=';'))[1:]}
  assert len(filas)==14
  for s in index['encargos']:
   ref=s['ref'];f=filas[ref]
   pos=bloque(z,b,s['ruta'])
   raw=z.read(s['ruta'])
   assert sha(raw)==s['sha256']
   with zipfile.ZipFile(io.BytesIO(raw))as r:
    assert not r.testzip()
    def leer(n):return r.read(ref+'/'+n)
    q=json.loads(leer('Cotas.json'))
    pl=json.loads(leer('Solar.json'))
    assert q['ciudad']==f[3]and q['titulo']==f[4] and q['fase']==f[1].strip()
    assert q['alturas']==ALT and q['id']==ref and len(q['pasos'])==2
    assert abs(q['ancho']-dc(f[5]))<.00001 and abs(q['fondo']-dc(f[6]))<.00001
    assert max(abs(u-dc(v)) for u,v in zip(q['xyz'],f[9:12]))<.00051
    pasos=[{k:j[k]for k in ('nombre','origen','hacia','lateral','largo','luz','desnivel','mayor','lado')}for j in q['pasos']]
    assert all(abs(j['luz']-dc(f[12+i]))<.00001 for i,j in enumerate(pasos))
    solar=leer('Solar.obj');union=leer('Uniones/'+ref+'.obj')
    assert sha(solar)==s['solar'] and sha(union)==s['pasos']
    brief=leer('Encargo.md').decode('utf8').strip()
    assert pl['ref']==ref
    parrafos=[t.strip()for t in brief.split('##',1)[0].split('\n\n')if t.strip()]
    assert len(parrafos)>=3 and ref in parrafos[0]
    general=' '.join(parrafos[2:])
    if ref in VIEJOS:
     inicio='Revisa el modelo en curso de '+q['ciudad']+' ('+ref+'). Comprueba sus dos accesos sobre el solar del ZIP y ajusta solo lo pendiente. Conserva el trabajo ya hecho.'
    else:
     extra=' Incluye una vista interior a la altura de los ojos, con la salida opuesta y las puertas en las posiciones de la guía.' if ref not in ('GR01','AL01') else ' Muestra el paso y los dos apoyos a la altura de un jugador.'
     inicio=('Crea para Baltic un modelo original de «'+q['titulo']+'», en '+q['ciudad']+' ('+ref+'). Adjunto el ZIP del solar.\n\n'
     'Primero genera referencias fotorrealistas del mismo objeto desde el frente, el costado, la trasera y una vista de tres cuartos. Conserva forma, detalles y materiales entre perspectivas.'+extra+
     ' Busca una estética postsoviética y posapocalíptica del Báltico, con desgaste creíble, reparaciones locales y una silueta propia.\n\n'
     'Usa esas referencias para modelar a escala real en low poly. Reserva los polígonos para silueta, perfiles y zonas cercanas al jugador. Reutiliza materiales vanilla de DayZ por ruta donde encajen, sin incluir archivos del juego en la entrega. Da prioridad al paso libre, las colisiones fieles y el contacto con el suelo.')
    intro=(inicio+'\n\nAbre Abrir.html en la carpeta extraída. Usa Solar.obj y Uniones/'+ref+'.obj como guías en metros. El eje Y es vertical. Comprueba los dos perfiles en Cotas.json. Excluye del modelo exportado las guías de trabajo. '+q['notas']+'\n\n'+brief)
    registros.append(dict(id=ref,n=int(f[0]),fase=s['estado'],ciudad=q['ciudad'],titulo=q['titulo'],ancho=q['ancho'],fondo=q['fondo'],alto=dc(f[7]),giro=dc(f[8]),xyz=q['xyz'],detalle=f[-1],caracter=general,apoyo=q['notas'],pasos=pasos,terreno=guia(solar),union=guia(union),instrucciones=intro,zip=pos,hash=s['sha256']))
  tabla=bloque(z,b,'Lista.csv')
 assert [v['id']for v in registros]==REFS
 assert [v['n']for v in registros]==list(range(1,12))+[0]*3
 fichas=json.dumps(dict(items=registros,tabla=tabla),ensure_ascii=False,allow_nan=False,separators=(',',':')).replace('<',r'\u003c')
 web=PAGINA.replace('GEOMETRIA_BALTIC',fichas).replace('ARCHIVO_BALTIC',base64.b64encode(b).decode('ascii')).encode('utf-8')
 assert b'ARCHIVO_BALTIC'not in web and b'GEOMETRIA_BALTIC'not in web
 presente(salida,web)
 print('Taller',len(registros),len(web),sha(web))

from taller_ui_n import PAGINA
if __name__=='__main__':crear(Path(sys.argv[1]),Path(sys.argv[2]))
