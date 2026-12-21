"""Álbum de los once sitios con referencias generadas, renders y fotogramas descargables sin modificar."""
from originales_o import *
from vistas_o import LETRAS
import base64
NOTA={
 'TO01':'En la consulta quedan la camilla, el lavabo y el armario de material sanitario.',
 'KR01':'La torre mira al dique. El taller conserva la red de secado y el banco de trabajo.',
 'PE01':'Los bancales dejan ver la estructura de hierro a través de los cristales rotos.',
 'SL01':'Del vestuario a las duchas se suceden las taquillas numeradas y los bancos de los mineros.',
 'SI01':'La V de KOHVIK se ha soltado del rótulo y ha quedado sobre la marquesina.',
 'PU01':'El pabellón de la escalera asoma a la calle. Arriba quedan los pupitres y la lección de geometría.',
 'NI01':'Las bocas del horno comparten nave con los bastidores para secar la arcilla.',
 'VO01':'La recepción comunica con el lavado por un pasillo al lado de la mampara del despacho.',
 'SO01':'El banco y la estufa reparten el espacio de la sala de vapor.',
 'GR01':'Las dos rampas enlazan con un tablero plano en la entrada a las eras.',
 'AL01':'Entre los dos caballetes se mantiene el paso de tierra del colmenar.'}
DETALLE={
 ('TO01',3):'La sala de curas',('TO01',4):'La placa del dispensario',
 ('KR01',4):'El salvavidas de la fachada',
 ('PE01',4):'Barro cocido y brotes',
 ('NI01',4):'Los portillos del horno', ('PU01',3):'El aula de la planta alta',
 ('VO01',4):'Cántaros y válvula de paso',
 ('SI01',5):'La caja y la taza volcada'}
def fondo():
 from mapa_n import CENSO,HMAP
 assert sha(CENSO)==HMAP
 t=CENSO.read_text('utf-8-sig')
 assert 'world=12288'in t
 b64=t.split("bg.src='data:image/webp;base64,",1)[1].split("'",1)[0]
 assert code(base64.b64decode(b64))=='9195833b55629b14b28a26fdd8526a06b2b7e9ed2f341542bd1e563afeed8608'
 return b64
def clave(k,j):return 'V%02d'%(REFS.index(k)*4+1+j)
def probadas(m,stages):
 fotos={}
 for stage in stages:
  assert re.fullmatch('visita[6-9][0-9]',stage)
  n=E/stage;v=read(n/'prueba.json')
  assert v['mapa']==m['mapa'] and v['mundo']==m['mundo']and v['addons']==m['archivos']
  assert v['estado']=='none'and v['liberado']and not v['propio_activo'] and v['cierre']['run_retired']
  for key,im in v['imagenes'].items():
   assert re.fullmatch('V[0-9]{2}',key)and 1<=int(key[1:])<=44
   k=REFS[(int(key[1:])-1)//4];i=(int(key[1:])-1)%4
   assert sha(n/'fotos'/(key+'.jpg'))==im['sha256']
   fotos[key]=dict(id=k+'-'+key,ruta=stage+'/fotos/'+key+'.jpg',foto=key+'.jpg',tipo='juego',px=im['resolucion'],sha256=im['sha256'],orden=i+1,nombre=LETRAS[k][i],run=v['run'],pies=im['pies'],foco=im['foco'])
 return fotos
def catalogo(caja=None,stages=(),refs=REFS,previa=False):
 if caja:
  m=read(T/caja/MAN)
  assert len(m['archivos'])==38 and m['padre']==MP
  fotos=probadas(m,stages)
  materiales=read(E/('superficies.json'if caja=='entrega01'else'acabado/superficies.json'))
  assert materiales['mapa']==m['mapa'] and materiales['mundo']==m['mundo']
  if not previa:assert set(fotos)=={clave(k,j)for k in REFS for j in range(4)}
 else:m=None;fotos={}
 sitios=[]
 for k in refs:
  ficha1=read(lugar(k)/'ficha.json')
  assert k==ficha1['ref'] and ficha1['zip']==sha(entrega(k))
  if m:assert m['archivos'][pref(k)+'.pbo']==ficha1['pbo']
  tomas=[fotos[clave(k,j)]for j in range(4) if clave(k,j)in fotos]
  for o in ficha1['fotos']:
   if o['tipo']=='modelo':
    a=Path(o['ruta']).stem
    j=int(a[:2]);titulo=a[3:].replace('_',' ').replace('-',' ')
    if 1<=j<=4:titulo=LETRAS[k][j-1]
    o.update(orden=j,nombre=DETALLE.get((k,j),titulo))
   else:o.update(orden=0,nombre='Lámina de partida')
   tomas.append(o)
  plan=read(carpeta(k)/'paso.json')
  modelo=dato(k)
  assert plan['ref']==k and plan['modelo']==modelo['modelo'] and plan['diametro_libre']>=plan['radio']*2
  ficha1['texturas']={clave:sum(n.endswith('.paa')for n in modelo[u]) for clave,u in (('juego','vanilla'),('propias','materiales'))}
  assert ficha1['texturas']['juego']>0
  if m:
   mat=materiales['modelos'][k]
   assert mat['pbo']==ficha1['pbo'] and mat['modelo']==modelo['modelo']
   assert ficha1['tris']==[l['triangulos'] for l in mat['niveles']]
   ficha1['texturas']['porcentaje']=round(mat['niveles'][0]['porcentaje'],1)
   assert 0<ficha1['texturas']['porcentaje']<=100
  ficha1.update(fotos=tomas,texto=NOTA[k],croquis=plan)
  sitios.append(ficha1)
 intro='Nueve edificios, una báscula y un colmenar. Desde las primeras referencias hasta la vista a pie de calle.' if fotos else 'Láminas de referencia y vistas de estudio de los modelos.'
 return dict(edicion=m['mapa'][:8]if m else 'de estudio',mapa=m['mapa']if m else None,mundo=m['mundo']if m else None,sitios=sitios,intro=intro)
def original(k,foto):
 if foto['tipo']=='juego':
  assert re.fullmatch('visita[6-9][0-9]/fotos/V[0-9]{2}[.]jpg',foto['ruta'])
  a=E/foto['ruta']
 else:
  assert valido(foto['foto']);a=lugar(k)/foto['foto']
 raw=a.read_bytes();assert code(raw)==foto['sha256']
 return raw
def pagina(meta):
 plantilla=(F/'galeria_o.html').read_text('utf8')
 textos=[];pins=set()
 for sitio in meta['sitios']:
  for foto in sitio['fotos']:
   k=sitio['ref'];ident=foto['id']
   assert re.fullmatch('[A-Z]{2}01-(?:R|[MV][0-9]{2})',ident)
   assert foto['sha256']not in pins
   pins.add(foto['sha256'])
   a=original(k,foto);b64=base64.b64encode(a).decode('ascii')
   mime={'jpg':'jpeg','png':'png','webp':'webp'}[foto['foto'].split('.')[-1]]
   textos.append(f'<script type="application/octet-stream" id="o-{ident}" data-m="image/{mime}">'+b64+'</script>')
 for key,text in [('@@MAPA@@',fondo()),('@@JSON@@',json.dumps(meta,ensure_ascii=False,allow_nan=False).replace('<',r'\u003c')),('@@ORIGINALES@@','\n'.join(textos))]:
  assert plantilla.count(key)==1
  plantilla=plantilla.replace(key,text)
 assert 'src="http'not in plantilla and 'href="http'not in plantilla
 return plantilla.encode()
def verificar_album(path,meta):
 raw=path.read_bytes()
 emp=re.compile(rb'<script type="application/octet-stream" id="o-([A-Z0-9-]+)" data-m="image/[a-z]+">([A-Za-z0-9/+=]+)</script>')
 originales={p['id']:p['sha256']for s in meta['sitios']for p in s['fotos']}
 fotos={q[1].decode():code(base64.b64decode(q[2],validate=True))for q in emp.finditer(raw)}
 assert originales==fotos and len(fotos)==len(set(fotos.values()))
 print(path.name,len(fotos),'imágenes originales comprobadas',len(raw),code(raw),flush=True)
 return code(raw)
def archivar(path,meta):
 guardar(path.with_suffix('.json'),meta)
 html=pagina(meta)
 poner(path,html)
 return verificar_album(path,meta)
if __name__=='__main__':
 op=sys.argv[1]
 if op=='estudio':
  refs=sys.argv[3:]or REFS
  archivar(T/'visuales01'/(sys.argv[2]+'.html'),catalogo(refs=refs))
 elif op=='previa':archivar(T/'visuales01'/(sys.argv[2]+'.html'),catalogo(sys.argv[3],sys.argv[4:],previa=True))
 elif op=='final':
  meta=catalogo(sys.argv[2],sys.argv[3:])
  archivar(T/sys.argv[2]/'Baltic-Album.html',meta)
 else:raise ValueError(op)
