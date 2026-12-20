"""Fichas autónomas de dirección de arte. Las posiciones son referencias de barrio."""
from pathlib import Path
from html import escape as e
import csv,io,zipfile,sys,json
F=Path(__file__).parent
def crear(plan,carpeta):
 con=Path(plan).read_text('utf-8-sig')
 sitios={r['ID']:r for r in csv.DictReader(con.splitlines(),delimiter=';')}
 fichas=(F/'encargos20.txt').read_text('utf8').splitlines()
 assert len(fichas)==16
 general="""Diseña y modela para Baltic en DayZ. Busco el realismo sobrio de un pueblo báltico abandonado, legible a pie y desde lejos. Haz el desgaste donde se usa, se moja o se repara cada pieza. Prefiero una reparación que cuente algo a óxido uniforme. Usa referencias de materiales vanilla si encajan, sin redistribuir recursos del juego. Diseña los gráficos y rótulos propios. Usa el idioma local y nada de marcas contemporáneas.

Trabaja en una carpeta independiente con el prefijo indicado. Entrega un ZIP con fuente editable, P3D MLOD, materiales propios, configuración, PBO de desarrollo y una ficha de montaje. Indica clase, dimensiones, pivote, frente, puntos de apoyo, variantes y dependencias. Usa escala en metros, geometría económica, LOD a distancia y colisión sencilla ajustada al volumen útil. Comprueba en una vista cercana, una de conjunto y otra desde atrás el acabado, la escala humana y los huecos de paso. Distingue render y captura en juego.

No cambies el mapa, el terreno ni la malla de IA. No añadas scripts, inventario, loot ni mecánicas. Avísame antes de abrir DayZ. La integración se hará aparte."""
 entrega={};arts=[];cap=[]
 for i,s in enumerate(fichas,1):
  num,key,local,tit,area,tam,idea,kit,fit=s.split('|')
  assert int(num)==i
  d=sitios[key]
  x,z=[d[c+' (m)'] for c in ('X','Z')]
  if key=='L2124':x,z='10548,50','9060,30'
  if key=='L0318':x,z='1281,74','3194,80'
  ref=f'{key} · X {x} · Z {z} m'
  tipo='Pequeño' if tam=='S' else 'Mediano'
  pref='blt_vida_'+num
  fase=['Primera tanda','Barrios y oficios','Calle y trabajo','Paisaje y memoria'][(i-1)//4]
  if i%4==1:cap.append('## '+fase)
  h=f'{num} · {tit} / {local}'
  cuerpo=f"""### {h}

{tipo} · {area} orientativos · {ref}. Es una referencia del sector, no un punto de colocación. Prefijo `{pref}`.

{idea}

**Piezas y acabado**  
{kit}

**Encaje**  
{fit}""".replace('  \n','\n\n')
  cap.append(cuerpo)
  brief=cuerpo.replace('### ','# ',1)+'\n\n## Entrega\n\n'+general+'\n'
  entrega[pref+'.md']=brief.encode('utf8')
  arts.append(f"""<article id="f{num}" data-fase="{(i-1)//4}" data-t="{tam}"><div><b>{num}</b> {e(local)}<small>{tipo}</small></div><h2>{e(tit)}</h2><p>{e(idea)}</p><details><summary>Piezas y colocación</summary><p>{e(kit)}</p><p>{e(fit)}</p><code>{ref}</code></details><footer><span>{e(area)}</span><button onclick="copiar(this)">Copiar encargo</button></footer><textarea readonly hidden aria-label="Encargo {num}">{e(brief)}</textarea></article>""")
 assert len(entrega)==len(arts)==16
 titulo='Baltic · 16 encargos para dar vida al mapa'
 nota='Los cuatro primeros se pueden repartir ya. Cada ficha incluye el encargo completo, las dimensiones orientativas y el espacio que hay que dejar libre. Las coordenadas sirven para conocer el entorno. San Petersburgo y su metro se reservan para la planificación conjunta.'
 md='# '+titulo+'\n\n'+nota+'\n\n## Entrega común\n\n'+general+'\n\n'+'\n\n'.join(cap)+'\n'
 html="""<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Encargos de Baltic</title>
<style>
*{box-sizing:border-box}body{margin:0 auto;width:min(1240px,93%);font:16px/1.53 system-ui;background:#f2eee3;color:#193e37}header{padding:36px 0 8px}header b,article>div,summary,small{font-size:13px;font-weight:650;letter-spacing:.04em}header b{color:#97462a;text-transform:uppercase;letter-spacing:.17em}h1,h2{font-family:Georgia,serif;font-weight:400;margin:12px 0;letter-spacing:-.03em;line-height:1.04}h1{font-size:clamp(38px,6.6vw,82px)}h2{font-size:31px}header p{max-width:780px}article p{font-size:15px;line-height:1.58;margin:6px 0 14px}nav,footer,article>div{display:flex;align-items:center;gap:8px;flex-wrap:wrap}nav{padding:13px 0 18px;border-top:1px solid #b5c3b9}button,a{font:600 14px system-ui;border:1px solid #8d9f92;color:inherit;background:transparent;padding:10px 13px;border-radius:4px;text-decoration:none;cursor:pointer}a{margin-left:auto}button:hover,button[aria-pressed=true],footer button{background:#1b493e;color:#fff}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(345px,100%),1fr));gap:15px;margin-bottom:50px}article{display:flex;flex-direction:column;background:#fffdf6;padding:22px;border-top:4px solid #7d978b;border-radius:3px}article[data-fase="0"]{border-color:#b85532}[hidden]{display:none!important}article>div b{background:#e5eade;padding:4px 8px}article[data-fase="0"] b{background:#f6e1d3;color:#8f401c}small{margin-left:auto;font-weight:500;letter-spacing:0}summary{cursor:pointer;color:#96502f;margin-bottom:15px}code{display:block;font:12px monospace;margin:10px 0 20px}footer{margin-top:auto;border-top:1px solid #dfe1d4;padding-top:14px;justify-content:space-between;font-size:14px}textarea{width:100%;height:220px}button:focus,a:focus{outline:2px solid #bf5b32}
@media print{body{width:100%;background:white}main{display:block}article{break-inside:avoid}nav,button,summary{display:none}details>*{display:block}}
</style><header><b>Baltic / Dirección de arte · 01 — 16</b><h1>Lo que quedó al marcharse</h1><p>"""+nota+"""</p></header><nav>"""+''.join(f'<button aria-pressed="{str(v=="*").lower()}" onclick="filtrar(this,\'{v}\')">{t}</button>' for v,t in [('*','Los 16'),('0','Primeros cuatro'),('S','Pequeños'),('M','Medianos')])+"""<a href="Encargos.zip">Descargar 16 fichas ↓</a></nav><main>"""+''.join(arts)+"""</main>
<script>
function filtrar(b,v){document.querySelectorAll('nav button').forEach(t=>t.setAttribute('aria-pressed',String(t===b)));document.querySelectorAll('article').forEach(a=>a.hidden=!(v==='*'||a.dataset.t===v||a.dataset.fase===v))}
async function copiar(b){const t=b.closest('article').querySelector('textarea');let ok=false;try{await navigator.clipboard.writeText(t.value);ok=true}catch(e){t.hidden=false;t.select();try{ok=document.execCommand('copy')}catch(e){}t.hidden=ok}b.innerText=ok?'Copiado ✓':'Selecciona y copia';setTimeout(()=>b.innerText='Copiar encargo',2000)}
</script></html>"""
 out=io.BytesIO()
 with zipfile.ZipFile(out,'w')as z:
  for n,b in entrega.items():z.writestr(zipfile.ZipInfo(n,(2026,12,20,0,0,0)),b,compress_type=8)
 with zipfile.ZipFile(out)as z:assert not z.testzip() and {n:z.read(n)for n in z.namelist()}==entrega
 from html.parser import HTMLParser
 class P(HTMLParser):
  def __init__(self):super().__init__();self.txt=[];self.live=False
  def handle_starttag(self,t,a):
   if t=='textarea':self.live=True;self.txt.append('')
  def handle_endtag(self,t):
   if t=='textarea':self.live=False
  def handle_data(self,d):
   if self.live:self.txt[-1]+=d
 p=P();p.feed(html);p.close()
 assert [s.encode() for s in p.txt]==list(entrega.values())
 for n,b in {'Encargos.html':html.encode(),'Encargos.md':md.encode(),'Encargos.zip':out.getvalue()}.items():
  p=Path(carpeta)/n
  if not p.exists():p.write_bytes(b)
  assert p.read_bytes()==b
  print(n,len(b))
if __name__=='__main__':crear(sys.argv[1],sys.argv[2])
