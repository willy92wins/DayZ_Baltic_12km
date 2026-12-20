"""Cuaderno autocontenido. Cada lámina enlaza la referencia y el modelo 3D del mismo ZIP."""
from campo20 import EV,PLAN,read,sha,code,outdata,F,Path,zipfile,re,json
import io
from lotes20 import pieza
from html import escape
from PIL import Image
import base64
OUT=PLAN.parent.parent/'Baltic-Cuatro-Hitos'
VIDA=Path('E:/DayZ-Baltic-Archive/entregas/2026-12-20/Vida')
NOTA=[
 'En la línea de nueve buzones, el cuarto se sujeta con un remiendo. Los pájaros han ocupado una de las cajas.',
 'El cono de aviso cuelga sobre un tablero de señales. El ZIP también trae una manga cilíndrica alternativa.',
 'Una puerta recuperada en el extremo derecho y dos bancos bajo la cubierta. Los dos accesos dan al paseo.',
 'El carro aún lleva las sacas. El buzón de pie y el carro cargado se pueden situar por separado.',
 'Un banco se ha soltado del carrusel. Quedan las huellas de los tornillos y una abrazadera de reparación.',
 'En el panel de lámparas quedan cinco fichas de latón. Los anclajes arrancados se ven bajo la tabla.',
 'El cuaderno ha quedado abierto, junto al lápiz. La grulla se distingue en la cara interior de la puerta.',
 'De las dos incisiones en espiga cae la resina. Un cubo tiene una costura. Al lado quedan la caja y el útil de corte.',
 'Una sábana cuelga junto a los rodillos del escurridor. La tina, la tabla y los caballetes forman un solo conjunto.',
 'La plantilla sigue apoyada detrás de la piedra. Solo tres pétalos están tallados. La variante terminada se incluye en el ZIP.']
def imagen(data):
 with Image.open(io.BytesIO(data))as im:
  im.thumbnail((1440,1440),Image.Resampling.LANCZOS)
  dst=io.BytesIO()
  im.convert('RGB').save(dst,'WEBP',quality=90,method=4)
 return 'data:image/webp;base64,'+base64.b64encode(dst.getvalue()).decode('ascii')
def leer(i):
 d=read(pieza(i));f=d['ficha'];p=VIDA/f['path'];c='Land_BLT_Vida_%02d'%i
 assert sha(p)==f['zip'] and p.parent==VIDA and f['pre']=='blt_vida_%02d'%i
 clases=[c]+{10:[c+'_cargado'],11:[c+'_ASIENTO',c+'_VALLA',c+'_VALLA']}.get(i,[])
 modelos=[d['modelos'][n]for n in clases];nf=sum(d['formas'][m]['triangulos']['V'] for m in modelos)
 with zipfile.ZipFile(p)as z:
  entradas=[q for q in z.namelist()if not q.endswith('/')]
  n={Path(a).stem.lower():a for a in entradas if a.lower().endswith('.png')}
  claves=['referencia','frente'if i==8 else'conjunto',{7:'nido',8:'placa'}.get(i,'detalle'),{8:'dorso',10:'reverso',13:'dorso',16:'acabada'}.get(i,'trasera')]
  tit=['Referencia generada','Modelo 3D','Detalle',{8:'Variante cilíndrica',16:'Tallado completo'}.get(i,'Reverso')]
  for k,h in f['blend'].items():assert code(z.read(k))==h
  pub,=[k for k in entradas if k.lower().endswith('.pbo')]
  b=z.read(pub);assert code(b)==f['pin']
  vanilla=sorted({q.decode('ascii').lower().replace('\\','/')for q in re.findall(rb'(?i)dz[\\/][a-z0-9._/\\-]+\.paa',b)})
  for v in vanilla:assert (Path('P:/')/v).is_file()
  pics=[];files={}
  for k,t in zip(claves,tit):
   data=z.read(n[k]);pics.append((t,imagen(data)));files[n[k]]=code(data)
  rec=dict(i=i,zip=p.name,sha=f['zip'],bytes=p.stat().st_size,entradas=len(entradas),pbo=f['pin'],imagenes=files,clases=clases,triangulos=nf,texturas_dz=vanilla,modelos=len(d['modelos']),autor=next(iter(f['blend'])))
 print(i,nf,len(vanilla),p.stat().st_size,flush=True)
 return f,p,pics,rec
def exportar():
 cards=[];lista=[];archivos=[];total=0
 for i in range(7,17):
  f,p,pics,rec=leer(i);archivos.append(rec)
  n=escape(f['nom']);pl=escape(f['place']);num='%02d'%i
  total+=rec['bytes']
  nav=f'<a href="#o{num}"><b>{num}</b> {pl}</a>';lista.append(nav)
  figs=''.join(f'<figure><button class="foto" data-n="{num} · {n}" aria-label="Ampliar {t.lower()}"><img alt="{n} · {t.lower()}" loading="lazy" src="{img}"></button><figcaption>{t}</figcaption></figure>'for t,img in pics)
  tt=' · '.join(escape(Path(v).stem.removesuffix('_co'))for v in rec['texturas_dz'])
  if not tt:tt='Atlas propio. Sin ruta PAA directa de DZ detectada en el paquete.'
  clase=' · '.join(escape(v.replace('Land_BLT_Vida_',''))for v in rec['clases'])
  cards.append(f'''<article id="o{num}"><div class="cab"><div><p class="tag">{num} &nbsp; / &nbsp; {pl}</p><h2>{n}</h2></div><a class="zip" href="{p.as_uri()}">Abrir ZIP local &nbsp;↗</a></div>
  <div class="grid">{figs}</div><div class="pie"><p>{NOTA[i-7]}</p><p class="cifra">{rec['triangulos']:,} triángulos · LOD 1</p></div>
  <details><summary>Materiales y montaje</summary><dl><dt>Texturas de DayZ</dt><dd>{tt}</dd><dt>Montaje en el mapa</dt><dd>Clases Land_BLT_Vida_ con los sufijos {clase}</dd><dt>Fuente</dt><dd>{escape(rec['autor'])} · {rec['modelos']} modelos P3D</dd><dt>SHA-256 del ZIP</dt><dd><code>{rec['sha']}</code></dd></dl></details></article>'''.replace(f"{rec['triangulos']:,}",f"{rec['triangulos']:,}".replace(',','.')))
 css=(F/'oficios.css').read_text('utf8');js=(F/'oficios.js').read_text('utf8')
 html=f'''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Baltic · Diez oficios</title>
 <style>{css}</style><body><main id="arriba"><header><div class="banda"><strong>BALTIC</strong><span>12 KM &nbsp; / &nbsp; CUADERNO 02</span><span>20.12.2026</span></div>
 <h1>Diez oficios</h1><p>Del correo de las dachas al taller del restaurador. La primera imagen de cada ficha es la referencia multivista generada para el encargo. Le siguen tres vistas de estudio del modelo 3D.</p>
 <small>Las capturas de DayZ se revisan aparte. Los recuentos corresponden al montaje elegido en el primer nivel de detalle. Los ZIP completos se abren desde el disco E.</small></header>
 <nav>{''.join(lista)}</nav>{''.join(cards)}<footer><a href="#arriba">Volver al índice ↑</a><span>10 archivos de producción · {total/2**20:.1f} MiB</span></footer></main>
 <dialog aria-label="Vista ampliada"><div><button id="anterior" aria-label="Anterior">←</button><span id="nombre"></span><button id="siguiente" aria-label="Siguiente">→</button><button id="cerrar" aria-label="Cerrar">×</button></div><img alt=""></dialog><script>{js}</script></body></html>'''
 outdata(EV/'encargos/album.json',(json.dumps(archivos,ensure_ascii=False,indent=2)+'\n').encode())
 print(outdata(OUT/'Oficios.html',html.encode()),len(html),total)
if __name__=='__main__':exportar()
